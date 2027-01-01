"""Povrch vyvezeného světa: trávník, cesty, dlažba, zdivo, dřevo a tašky místo jednobarevných ploch.

Location dostane z Godotu jednu síť, jejíž plochy mají jen barvu. dress() ji nepřestavuje, jen k ní přidá detail:

* **Země** (dlaždice 1 × 1 m) – z barev políček se složí mapa terénu. Hranice políček se rozvlní a trávník, hlína a
  dlažba se prolnou podle výšky kresby (stébla přerůstají přes okraj cesty), takže čtverce zmizí a rozmístění zůstane.
* **Zdi, střechy, dřevo** – plochy se roztřídí podle barvy, sklonu a velikosti a dostanou dlaždici ze surface_art.py.
* **Zastínění a hrany** – země tmavne u pat zdí a stromů, zdi u země; hrany kvádrů jsou otřené a světlejší.

Barvy vrcholů (vrstva Color) zůstávají, scény je dál smějí číst i měnit.
"""
from __future__ import annotations

import bpy
import numpy as np

from . import kit

FOLDER = kit.WORK / "surface"
METERS = 1024 * 0.00675         # hrana malované dlaždice (surface_art.METERS)
KINDS = ("grass", "dirt", "cobble", "sand", "snow")          # povrchy země
#: Kde kamera vidí ostré pixely a odkud už se kresba vyhlazuje (m): dál by se drobné pixely mihotaly.
SHARP, SMOOTH = 5.0, 12.0


# ---- pomůcky pro uzly --------------------------------------------------------------------------------------------

class Net:
    """Krátký zápis uzlů materiálu: každá metoda vrátí výstupní zásuvku."""

    def __init__(self, tree) -> None:
        self.nodes, self.links = tree.nodes, tree.links

    def node(self, kind: str, **values):
        node = self.nodes.new(kind)
        for key, value in values.items():
            setattr(node, key, value)
        return node

    def feed(self, socket, value) -> None:
        if isinstance(value, bpy.types.NodeSocket):
            self.links.new(value, socket)
        elif isinstance(value, (int, float)) and hasattr(socket.default_value, "__len__"):
            socket.default_value = (value,) * len(socket.default_value)
        else:
            socket.default_value = value

    def math(self, op, a, b=None, c=None, clamp=False):
        node = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for socket, value in zip(node.inputs, (a, b, c)):
            if value is not None:
                self.feed(socket, value)
        return node.outputs[0]

    def vec(self, op, a, b=None, scale=None, value=False):
        node = self.node("ShaderNodeVectorMath", operation=op)
        for socket, item in zip(node.inputs, (a, b)):
            if item is not None:
                self.feed(socket, item)
        if scale is not None:
            self.feed(node.inputs["Scale"], scale)
        return node.outputs["Value" if value else "Vector"]

    def attr(self, name: str, output: str = "Color"):
        return self.node("ShaderNodeAttribute", attribute_name=name).outputs[output]

    def split(self, socket):
        return self.node_link("ShaderNodeSeparateXYZ", socket)

    def node_link(self, kind, socket):
        node = self.node(kind)
        self.links.new(socket, node.inputs[0])
        return node.outputs

    def mix(self, a, b, w):
        node = self.node("ShaderNodeMix", data_type="VECTOR")
        self.feed(node.inputs["Factor"], w)
        sockets = [s for s in node.inputs if s.type == "VECTOR" and s.enabled]
        for socket, value in zip([s for s in sockets if s.name in "AB"], (a, b)):
            self.feed(socket, value)
        return next(s for s in node.outputs if s.enabled)

    def step(self, value, low, high, a=0.0, b=1.0):
        """Plynulý přechod a → b mezi low a high."""
        node = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for socket, item in zip(node.inputs, (value, low, high, a, b)):
            self.feed(socket, item)
        return node.outputs[0]

    def image(self, image, uv, interpolation="Linear", extension="REPEAT"):
        node = self.node("ShaderNodeTexImage", image=image, interpolation=interpolation, extension=extension)
        self.links.new(uv, node.inputs[0])
        return node.outputs


def tile_image(name: str):
    path = FOLDER / f"{name}.png"
    if not path.exists():
        raise FileNotFoundError(f"Chybí malovaný povrch {path.name}: spusť build.py bez --no-prepare.")
    image = bpy.data.images.load(str(path), check_existing=True)
    image.colorspace_settings.name = "Non-Color"
    image.alpha_mode = "CHANNEL_PACKED"
    return image


def _crisp(net: Net, name: str, uv, far):
    """Dlaždice zblízka ostrá, zdálky vyhlazená (bez mihotání). Vrací (násobek barvy, výška)."""
    image = tile_image(name)
    near, soft = net.image(image, uv, "Closest"), net.image(image, uv, "Linear")
    color = net.mix(near["Color"], soft["Color"], far)
    return net.vec("SCALE", color, scale=1 / (128 / 255)), soft["Alpha"]


def _far(net: Net):
    depth = net.node("ShaderNodeCameraData").outputs["View Z Depth"]
    return net.step(depth, SHARP, SMOOTH)


# ---- materiály ---------------------------------------------------------------------------------------------------

def land_material(maps: dict, origin, size):
    """Země: barva a druh povrchu z mapy terénu, kresba z dlaždic, prolnutí podle výšky kresby."""
    mat = kit._new_material("FilmLand")
    net = Net(mat.node_tree)
    uv = net.node("ShaderNodeUVMap", uv_map="FilmUV").outputs[0]
    place = net.vec("DIVIDE", net.vec("SUBTRACT", uv, (*origin, 0)), (*size, 1))
    tile = net.vec("SCALE", net.node("ShaderNodeUVMap", uv_map="FilmTile").outputs[0], scale=1 / METERS)
    far = _far(net)
    look = lambda name: net.image(maps[name], place, extension="EXTEND")
    green, hard, kind, shade = look("green"), look("hard"), look("kind"), look("shade")
    parts = net.node_link("ShaderNodeSeparateColor", kind["Color"])
    grass, grass_h = _crisp(net, "grass", tile, far)
    dirt, dirt_h = _crisp(net, "dirt", tile, far)
    # tráva se střídá se dvěma měřítky, aby se dlaždice v dálce neopakovala
    turned = net.vec("ADD", net.vec("SCALE", net.vec("MULTIPLY", uv, (-1, 1, 1)), scale=0.31 / METERS), (0.37, 0.61, 0))
    broad = net.image(tile_image("dirt"), turned)["Color"]
    broad = net.vec("ADD", net.vec("SCALE", broad, scale=1.1), (0.45, 0.45, 0.45))
    ground, ground_h = dirt, dirt_h
    for name, socket in (("cobble", "Green"), ("sand", "Blue")):
        if not maps["has"].get(name):
            continue
        layer, height = _crisp(net, "snow" if name == "sand" and maps["has"].get("snow") else name, tile, far)
        w = net.step(net.math("ADD", parts[socket], net.math("MULTIPLY", net.math("SUBTRACT", height, ground_h), 0.35)), 0.42, 0.58)
        ground, ground_h = net.mix(ground, layer, w), net.mix(ground_h, height, w)
    edge = net.math("ADD", parts["Red"], net.math("MULTIPLY", net.math("SUBTRACT", ground_h, grass_h), 0.42))
    w = net.step(edge, 0.44, 0.56)
    lawn = net.vec("MULTIPLY", net.vec("MULTIPLY", green["Color"], grass), broad)
    bare = net.vec("MULTIPLY", hard["Color"], ground)
    # pod přerostlým okrajem trávy je hlína ve stínu
    lip = net.step(edge, 0.56, 0.8, 0.72, 1.0)
    color = net.mix(lawn, net.vec("SCALE", bare, scale=lip), w)
    color = net.vec("MULTIPLY", color, net.vec("SCALE", shade["Color"], scale=1.25))
    # scéna smí políčka přebarvit (Color): přičte se rozdíl proti původní barvě
    delta = net.vec("SUBTRACT", net.attr("Color", "Vector"), net.attr("Color0", "Vector"))
    color = net.vec("MAXIMUM", net.vec("ADD", color, delta), (0, 0, 0))
    kit._finish(mat, kit._lit(mat, color))
    return mat


def wall_material(kind: str):
    """Zdi, střechy, dřevo, skála: barva z vrcholů × dlaždice, otřené hrany, vlhko a mech u země."""
    name = f"FilmWall_{kind}"
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = kit._new_material(name)
    net = Net(mat.node_tree)
    uv = net.node("ShaderNodeUVMap", uv_map="FilmUV").outputs[0]
    detail, height = _crisp(net, kind, net.vec("SCALE", uv, scale=1 / METERS), _far(net))
    color = net.vec("MULTIPLY", net.attr("Color", "Vector"), detail)
    border = net.node("ShaderNodeAttribute", attribute_name="Edge")
    e = net.split(border.outputs["Vector"])
    near = net.math("MINIMUM", net.math("MINIMUM", e["X"], e["Y"]), net.math("MINIMUM", e["Z"], border.outputs["Alpha"]))
    width = {"wood": 0.012, "leafy": 0.0, "roof": 0.0}.get(kind, 0.02)
    if width:
        worn = net.math("ADD", width, net.math("MULTIPLY", net.math("SUBTRACT", height, 0.45), width * 2.2))
        color = net.vec("SCALE", color, scale=net.step(net.math("SUBTRACT", near, worn), -0.002, 0.004, 1.3, 1.0))
        color = net.vec("SCALE", color, scale=net.step(near, 0.0, 0.16, 0.9, 1.0))
    rise = net.attr("Rise", "Fac")
    foot = net.math("SUBTRACT", rise, net.math("MULTIPLY", height, 0.3))
    if kind in ("masonry", "rock"):
        color = net.mix(net.vec("MULTIPLY", color, (0.66, 0.8, 0.56)), color, net.step(foot, 0.0, 0.5))
    color = net.vec("SCALE", color, scale=net.step(rise, -0.05, 0.9, 0.7, 1.0))
    kit._finish(mat, kit._lit(mat, color))
    return mat


# ---- rozbor sítě -------------------------------------------------------------------------------------------------

def _srgb(c):
    c = np.clip(c, 0, None)
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055) * 255


def _ground_kind(c) -> np.ndarray:
    """Druh země podle barvy (sRGB 0..255): index do KINDS."""
    r, g, b = np.moveaxis(np.asarray(c, float), -1, 0)
    top, low = np.max(c, -1), np.min(c, -1)
    kind = np.full(r.shape, 1)
    kind[(g >= r * 0.99) & (g > b * 1.2)] = 0
    kind[(top - low) < 30] = 2
    kind[(r > 165) & (r - b > 45) & (g > r * 0.76)] = 3
    kind[low > 196] = 4
    return kind


def _wall_kind(c, wide, tall, slope) -> np.ndarray:
    """Druh plochy podle barvy (sRGB), rozměrů skupiny a sklonu: 0 = beze změny, jinak index do WALLS."""
    r, g, b = np.moveaxis(np.asarray(c, float), -1, 0)
    top, low = np.max(c, -1), np.min(c, -1)
    big = (wide > 1.15) & (tall > 0.95)
    kind = np.zeros(r.shape, int)
    grey = (top - low) < 42
    kind[grey] = 1
    kind[grey & (big | (wide > .55) & (tall > 1.6)) & (slope < 0.3)] = 2
    kind[(r > g * 1.12) & (g > b * 1.02) & (r - b > 24) & (top < 215)] = 3
    kind[(g > r * 1.08) & (g > b * 1.12) & (top < 190)] = 5
    kind[(slope > 0.25) & (slope < 0.94) & (wide > 0.9) & (tall > 0.7) & (kind != 5) & (low < 190)] = 4
    kind[(kind == 0) & (top - low < 90) & (low > 90)] = 1                # omítka
    return kind


WALLS = ("plain", "rock", "masonry", "wood", "roof", "leafy")


def _blur(a, radius: float):
    """Rozmazání třemi průchody klouzavého průměru (blízké Gaussovu)."""
    n = max(1, int(round(radius)))
    for _ in range(2):
        for axis in (0, 1):
            pad = np.pad(a, [(n + 1, n) if k == axis else (0, 0) for k in range(a.ndim)], mode="edge")
            run = np.cumsum(pad, axis=axis, dtype=np.float64)
            size = a.shape[axis]
            high = np.take(run, np.arange(size) + 2 * n + 1, axis=axis)
            a = (high - np.take(run, np.arange(size), axis=axis)) / (2 * n + 1)
    return a


def _noise(shape, cell: float, rng, octaves: int = 2):
    out, weight = np.zeros(shape), 1.0
    for _ in range(octaves):
        ny, nx = int(shape[0] / cell) + 3, int(shape[1] / cell) + 3
        grid = rng.uniform(-1, 1, (ny, nx))
        fy, fx = np.arange(shape[0])[:, None] / cell, np.arange(shape[1])[None] / cell
        iy, ix = fy.astype(int), fx.astype(int)
        ty, tx = fy - iy, fx - ix
        ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
        out += weight * ((grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty)
                         + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty)
        cell, weight = max(2.0, cell / 2), weight / 2
    return out


def _image(name: str, data, color: bool = False):
    h, w = data.shape[:2]
    image = bpy.data.images.new(name, w, h, alpha=False, is_data=not color)
    full = np.ones((h, w, 4), np.float32)
    full[..., :3] = np.clip(data, 0, 1)
    image.pixels.foreach_set(full.ravel())
    image.pack()
    return image


class Land:
    """Mapa terénu místa: druh, barva a výška země po políčkách a jemné mapy pro materiál a rozptyl drobností.

    kind_at(x, y), height_at(x, y), edge_at(x, y) – dotazy po polích bodů (světové souřadnice)."""

    def __init__(self, tri, color, spots, shift, seed: int = 5) -> None:
        """tri = plošky země (n×3×3, světové souřadnice), color = jejich barvy (lineární), spots = body překážek (n×3)."""
        size = np.ptp(tri[:, :, :2], axis=1).max(1)
        small = size < 1.6
        core = tri[small][:, :, :2] if small.any() else tri[:, :, :2]
        frac = np.array(shift[:2]) % 1.0
        low = np.floor(core.min((0, 1)) - frac) - 26 + frac
        high = np.ceil(core.max((0, 1)) - frac) + 26 + frac
        self.origin, self.cells = low, np.minimum((high - low).round().astype(int), 420)
        nx, ny = self.cells
        total, count, height = np.zeros((ny, nx, 3)), np.zeros((ny, nx)), np.full((ny, nx), -1e6)
        middle = tri.mean(1)
        i, j = np.floor(middle[:, 0] - low[0]).astype(int), np.floor(middle[:, 1] - low[1]).astype(int)
        ok = small & (i >= 0) & (j >= 0) & (i < nx) & (j < ny)
        np.add.at(total, (j[ok], i[ok]), color[ok])
        np.add.at(count, (j[ok], i[ok]), 1)
        np.maximum.at(height, (j[ok], i[ok]), middle[ok, 2])
        self.tiled = count > 0
        for k in np.flatnonzero(~small):                             # velké plochy okolí: vyplní políčka, která chybí
            a, b, c = tri[k, :, :2]
            x0, y0 = np.maximum(np.floor(tri[k, :, :2].min(0) - low), 0).astype(int)
            x1, y1 = np.minimum(np.ceil(tri[k, :, :2].max(0) - low), (nx, ny)).astype(int)
            if x1 <= x0 or y1 <= y0:
                continue
            px, py = np.meshgrid(np.arange(x0, x1) + .5 + low[0], np.arange(y0, y1) + .5 + low[1])
            side = lambda p, q: (q[0] - p[0]) * (py - p[1]) - (q[1] - p[1]) * (px - p[0])
            s1, s2, s3 = side(a, b), side(b, c), side(c, a)
            inside = ((s1 >= -1e-6) & (s2 >= -1e-6) & (s3 >= -1e-6)) | ((s1 <= 1e-6) & (s2 <= 1e-6) & (s3 <= 1e-6))
            view = (slice(y0, y1), slice(x0, x1))
            take = inside & ~self.tiled[view] & (height[view] < tri[k, :, 2].mean())
            total[view][take], count[view][take] = color[k], 1
            height[view][take] = tri[k, :, 2].mean()
        self.found = count > 0
        mean = total / np.maximum(count, 1)[..., None]
        if not self.found.all():
            fill = _blur(mean * self.found[..., None], 6) / np.maximum(_blur(self.found.astype(float), 6), 1e-3)[..., None]
            mean = np.where(self.found[..., None], mean, fill)
            level = np.median(height[self.found]) if self.found.any() else 0.0
            height = np.where(self.found, height, level)
        self.height = height
        self.corner = np.repeat(height[..., None], 4, -1)                # výška v rozích políčka (jihozápad, JV, SZ, SV)
        for k in range(3):
            v = tri[ok, k]
            dx, dy = v[:, 0] - low[0] - i[ok], v[:, 1] - low[1] - j[ok]
            real = (np.abs(dx - .5) > .3) & (np.abs(dy - .5) > .3)
            slot = np.clip(np.round(dx), 0, 1).astype(int) + 2 * np.clip(np.round(dy), 0, 1).astype(int)
            self.corner[j[ok][real], i[ok][real], slot[real]] = v[real, 2]
        self.kind = _ground_kind(_srgb(mean))
        self.mean = mean
        self._maps(spots, np.random.default_rng(seed))

    def _maps(self, spots, rng) -> None:
        ny, nx = self.kind.shape
        self.ppm = ppm = 12 if max(nx, ny) <= 130 else 8 if max(nx, ny) <= 260 else 6
        shape = (ny * ppm, nx * ppm)
        y, x = (np.arange(n)[s] / ppm for n, s in ((shape[0], np.s_[:, None]), (shape[1], np.s_[None])))
        wx = np.clip(x + _noise(shape, ppm * 1.1, rng) * .3, 0, nx - .001).astype(int)
        wy = np.clip(y + _noise(shape, ppm * 1.1, rng) * .3, 0, ny - .001).astype(int)
        kind = self.kind[wy, wx]

        def smooth_color(mask, radius):
            weight = np.maximum(mask.astype(float), 1e-4)
            cell = _blur(self.mean * weight[..., None], 1) / _blur(weight, 1)[..., None]
            own = np.where(mask[..., None], self.mean, cell)
            return _blur(own[wy, wx], radius)

        lawn = self.kind == 0
        green = smooth_color(lawn, ppm * 1.1) if lawn.any() else smooth_color(~lawn, ppm)
        hard = smooth_color(~lawn, ppm * .22) if (~lawn).any() else green * (1.25, .92, .8)
        soft = lambda mask: _blur(mask.astype(float), ppm * .22)
        bare = soft(kind != 0)
        bare += _blur((_noise(shape, ppm * 1.6, rng, 3) > .95).astype(float), ppm * .2) * .55      # vyšlapaná místa v trávě
        kinds = np.stack((np.clip(bare, 0, 1), soft(kind == 2), soft(kind >= 3)), -1)
        # stín u pat zdí, kamenů a stromů
        spot = np.zeros(shape)
        if len(spots):
            i = np.floor((spots[:, 0] - self.origin[0]) * ppm).astype(int)
            j = np.floor((spots[:, 1] - self.origin[1]) * ppm).astype(int)
            ok = (i >= 0) & (j >= 0) & (i < shape[1]) & (j < shape[0])
            i, j, z = i[ok], j[ok], spots[ok, 2]
            above = z - self.height[j // ppm, i // ppm]
            ok = (above > .08) & (above < 2.6)
            spot[j[ok], i[ok]] = 1
        self.solid = _blur(spot, ppm * .1) > .12
        near = np.clip(_blur(self.solid.astype(float), ppm * .22) * 1.5, 0, 1)
        wide = np.clip(_blur(self.solid.astype(float), ppm * .8) * 1.6, 0, 1)
        dark = (1 - .5 * near) * (1 - .34 * wide)
        dark *= 1 + .09 * _noise(shape, ppm * 3.2, rng, 3)
        shade = np.stack((dark, dark * (1 + .03 * wide), dark * (1 + .1 * wide)), -1)
        self.edge = np.clip(_blur((kind != 0).astype(float), ppm * .7), 0, 1)           # 0 = uprostřed louky, 1 = na cestě
        self.near, self.wide, self.bare = near, wide, bare
        self.patch, self.patch2 = _noise(shape, ppm * 2.4, rng, 2), _noise(shape, ppm * 3.4, rng, 2)     # porost ve skupinách
        self.maps = {"green": _image("land_green", _srgb(green) / 255, True), "hard": _image("land_hard", _srgb(hard) / 255, True),
                     "kind": _image("land_kind", kinds), "shade": _image("land_shade", shade * .8),
                     "has": {name: bool((self.kind == k).any()) for k, name in enumerate(KINDS)}}
        self.maps["has"]["sand"] = self.maps["has"]["sand"] or self.maps["has"]["snow"]
        self.green = green

    def _pick(self, grid, x, y):
        j = np.clip(((np.asarray(y) - self.origin[1]) * self.ppm).astype(int), 0, grid.shape[0] - 1)
        i = np.clip(((np.asarray(x) - self.origin[0]) * self.ppm).astype(int), 0, grid.shape[1] - 1)
        return grid[j, i]

    def kind_at(self, x, y):
        """Druh země (index do KINDS)."""
        j = np.clip((np.asarray(y) - self.origin[1]).astype(int), 0, self.cells[1] - 1)
        i = np.clip((np.asarray(x) - self.origin[0]).astype(int), 0, self.cells[0] - 1)
        return self.kind[j, i]

    def surface_at(self, x, y):
        """Přesná výška země (i na svahu) v bodech x, y."""
        fx, fy = np.asarray(x) - self.origin[0], np.asarray(y) - self.origin[1]
        i, j = np.clip(fx.astype(int), 0, self.cells[0] - 1), np.clip(fy.astype(int), 0, self.cells[1] - 1)
        u, v, c = np.clip(fx - i, 0, 1), np.clip(fy - j, 0, 1), self.corner[j, i]
        return (c[:, 0] * (1 - u) + c[:, 1] * u) * (1 - v) + (c[:, 2] * (1 - u) + c[:, 3] * u) * v

    def height_at(self, x, y):
        j = np.clip((np.asarray(y) - self.origin[1]).astype(int), 0, self.cells[1] - 1)
        i = np.clip((np.asarray(x) - self.origin[0]).astype(int), 0, self.cells[0] - 1)
        return self.height[j, i]


def _components(edges, count: int) -> np.ndarray:
    """Souvislé části: edges = dvojice (klíč hrany, ploška). Vrací číslo části pro každou plošku."""
    label = np.arange(count)
    key, face = edges
    _, group = np.unique(key, axis=0, return_inverse=True)
    group = group.ravel()
    for _ in range(40):
        low = np.full(group.max() + 1, count)
        np.minimum.at(low, group, label[face])
        new = label.copy()
        np.minimum.at(new, face, low[group])
        new = new[new]
        if (new == label).all():
            break
        label = new
    return label


def dress(stage, obj, shift, trunks=()) -> Land | None:
    """Přidá vyvezenému světu (FILMWORLD) povrchy. trunks = paty stromů a kamenů (kvůli stínu na zemi)."""
    mesh = obj.data
    n, faces = len(mesh.vertices), len(mesh.polygons)
    if not faces or len(mesh.loops) != faces * 3:
        return None
    co = np.empty(n * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    matrix = np.array(obj.matrix_world, np.float64)
    co = co.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3]
    loops = np.empty(faces * 3, np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    layer = mesh.color_attributes["Color"]
    raw = np.empty(len(layer.data) * 4, np.float32)
    layer.data.foreach_get("color", raw)
    raw = raw.reshape(-1, 4)
    domain = layer.domain
    corner = raw if domain == "CORNER" else raw[loops]
    tri = co[loops].reshape(-1, 3, 3)
    color = corner.reshape(-1, 3, 4)[:, :, :3].mean(1).astype(float)
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    area = np.linalg.norm(normal, axis=1)
    normal /= np.maximum(area, 1e-12)[:, None]
    local = tri - np.array(shift)
    at_corner = np.abs(local[:, :, :2] - np.round(local[:, :, :2])).max(2) < 3e-3
    at_middle = np.abs(local[:, :, :2] - np.floor(local[:, :, :2]) - .5).max(2) < 3e-3
    whole = at_corner.all(1) | (at_corner.sum(1) == 2) & at_middle.any(1)                 # svahy jsou z plošek kolem středu políčka
    size = np.ptp(tri[:, :, :2], axis=1).max(1)
    tone = _srgb(color)
    # bílé podložky hluboko pod místem (ve hře je zakrývá mlha) nejsou země
    deep = (tone.min(1) > 245) & ((size > 20) | (local[:, :, 2].max(1) < local[:, :, 2].max() - 40))
    apron = (size > 4) & (normal[:, 2] > .8) & (tone[:, 1] >= tone[:, 0] * .95) & (tone[:, 1] > tone[:, 2] * 1.2)
    land = ((whole & (normal[:, 2] > .3)) | apron) & ~deep
    if not land.any():
        return None
    # překážky: body na plochách, které nejsou země
    rest = np.flatnonzero(~land & ~deep & (area > 1e-6))
    rng = np.random.default_rng(3)
    many = np.clip((area[rest] * 14).astype(int) + 1, 1, 60)
    pick = np.repeat(rest, many)
    a, b = rng.random(len(pick)), rng.random(len(pick))
    flip = a + b > 1
    a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
    spots = tri[pick, 0] + a[:, None] * (tri[pick, 1] - tri[pick, 0]) + b[:, None] * (tri[pick, 2] - tri[pick, 0])
    if len(trunks):
        spots = np.concatenate((spots, trunks))
    ground = Land(tri[land], color[land], spots, shift)

    uv = np.zeros((faces, 3, 2), np.float32)
    edge = np.full((faces, 3, 4), 9.0, np.float32)
    uv[land] = tri[land][:, :, :2]
    # srázy (břehy, okraje teras) mají kresbu promítnutou z boku, jinak by se po nich roztekla
    drawn = uv.copy()
    steep = np.flatnonzero(land & (normal[:, 2] < .74))
    side = np.stack((-normal[steep, 1], normal[steep, 0], np.zeros(len(steep))), 1)
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    drawn[steep] = np.stack([np.einsum("ijk,ik->ij", tri[steep], axis) for axis in (side, np.cross(normal[steep], side))], -1)
    index = np.zeros(faces, np.int32)
    others = np.flatnonzero(~land)
    t, nor = tri[others], normal[others]
    flat = np.abs(nor[:, 2]) > .94
    along = np.stack((-nor[:, 1], nor[:, 0], np.zeros(len(nor))), 1)
    along[flat] = (1, 0, 0)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    # podélná osa má jednotný směr (jinak by se kresba na protilehlých ploškách téže roviny zrcadlila)
    up = np.cross(nor, along)
    up[flat] = (0, 1, 0)
    u, v = np.einsum("ijk,ik->ij", t, along), np.einsum("ijk,ik->ij", t, up)
    offset = np.einsum("ij,ij->i", t[:, 0], nor)
    plane = np.concatenate((np.round(nor * 40), np.round(offset * 50)[:, None], np.round(_srgb(color[others]) / 4)), 1).astype(np.int64)
    _, plane = np.unique(plane, axis=0, return_inverse=True)
    _, point = np.unique(np.round(t.reshape(-1, 3) * 400).astype(np.int64), axis=0, return_inverse=True)
    point = point.reshape(-1, 3)
    ends = np.concatenate([point[:, [i, (i + 1) % 3]] for i in range(3)])
    key = np.concatenate((np.sort(ends, 1), np.tile(plane.ravel(), 3)[:, None]), 1)
    part = _components((key, np.tile(np.arange(len(others)), 3)), len(others))
    lows, highs = np.full((len(others), 2), 1e9), np.full((len(others), 2), -1e9)
    for axis, value in ((0, u), (1, v)):
        np.minimum.at(lows[:, axis], part, value.min(1))
        np.maximum.at(highs[:, axis], part, value.max(1))
    lows, highs = lows[part], highs[part]
    span = highs - lows
    kind = _wall_kind(_srgb(color[others]), span[:, 0], span[:, 1], np.abs(nor[:, 2]))
    kind[(kind == 2) & flat] = 1
    # léta dřeva běží podél delší strany; malé kusy si dlaždici posunou, ať nemají všechny stejnou kresbu
    turn = (kind == 3) & (span[:, 0] > span[:, 1])
    jitter = np.random.default_rng(9).random((len(others), 2))[part] * METERS * np.isin(kind, (1, 3))[:, None]
    pu, pv = np.where(turn[:, None], v, u) + jitter[:, :1], np.where(turn[:, None], u, v) + jitter[:, 1:]
    uv[others] = np.stack((pu, pv), -1)
    edge[others] = np.stack((u - lows[:, :1], highs[:, :1] - u, v - lows[:, 1:], highs[:, 1:] - v), -1)
    index[others] = kind
    index[land] = len(WALLS)
    index[deep] = 0
    rise = np.full((faces, 3), 5.0, np.float32)
    x, y, z = (t[:, :, k] for k in range(3))
    base = np.minimum.reduce([ground.height_at(x + dx, y + dy) for dx in (-.4, .4) for dy in (-.4, .4)])
    rise[others] = np.clip(z - base, 0, 5)
    rise[others[flat]] = 5.0

    mesh.uv_layers.new(name="FilmUV").data.foreach_set("uv", uv.ravel())
    mesh.uv_layers.new(name="FilmTile").data.foreach_set("uv", drawn.ravel())
    mesh.color_attributes.new("Edge", "FLOAT_COLOR", "CORNER").data.foreach_set("color", edge.ravel())
    mesh.attributes.new("Rise", "FLOAT", "CORNER").data.foreach_set("value", rise.ravel())
    mesh.color_attributes.new("Color0", "FLOAT_COLOR", domain).data.foreach_set("color", raw.ravel())
    mesh.materials.clear()
    for name in WALLS:
        mesh.materials.append(stage.toon if name == "plain" else wall_material(name))
    mesh.materials.append(land_material(ground.maps, ground.origin, ground.cells))
    mesh.polygons.foreach_set("material_index", index)
    mesh.update()
    return ground

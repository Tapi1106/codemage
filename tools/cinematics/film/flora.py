"""Filmová zeleň: kvalitnější stromy, keře a kameny na místech ze hry a drobnosti, které kolem kamery zarostou zem.

* model(stage, "tree_0") – filmová varianta herního modelu (flora_sculpt.py); vybírá ji poloha, takže les není z klonů.
* Meadow – tráva, květiny, kapradí, listí a oblázky podle mapy terénu (surface.Land): hustší u krajů cest a u zdí, nic
  na cestě. Kreslí se jen to, co kamera vidí, kousek před objektivem se tráva sama skloní, aby nezakryla záběr,
  a pod nohama postav se rozestoupí.
"""
from __future__ import annotations

import bpy
import numpy as np
from mathutils import Vector

from . import kit
from .surface import Net

FOLDER = kit.WORK / "flora"
SHARP, SMOOTH = 6.0, 14.0             # odkud se kresba listí vyhlazuje (m), aby se v dálce nemihotala
#: Kolik variant má který herní model (jméno-0 … jméno-n) a zda má zjednodušenou podobu do dálky (jméno-far).
VARIANTS = {**{f"{kind}_{k}": 3 for kind in ("tree", "autumn_tree", "conifer") for k in range(3)}, "bush": 4, "rock": 3, "rock_big": 3,
            "orchard_tree_0": 2, "orchard_tree_1": 2}
FAR = tuple(name for name in VARIANTS if name.startswith(("tree", "autumn", "conifer", "bush")))


def ready() -> bool:
    return (FOLDER / "flora.png").exists()


# ---- materiály a sítě --------------------------------------------------------------------------------------------

def _atlas(name: str = "flora"):
    image = bpy.data.images.load(str(FOLDER / f"{name}.png"), check_existing=True)
    image.alpha_mode = "CHANNEL_PACKED"
    return image


def _material(name: str, atlas: str = "flora", leaf: bool = False, tinted: bool = False, cut: bool = False):
    """Atlas nasvícený světlem scény. leaf = normály koruny platí z obou stran listu, cut = výřez podle průhlednosti (drahý,
    jen pro pár drobností), tinted = barva z atributu Tint."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = kit._new_material(name)
    net = Net(mat.node_tree)
    uv = net.node("ShaderNodeUVMap", uv_map="UVMap").outputs[0]
    far = net.step(net.node("ShaderNodeCameraData").outputs["View Z Depth"], SHARP, SMOOTH)
    image = _atlas(atlas)
    near, soft = net.image(image, uv, "Closest", "EXTEND"), net.image(image, uv, "Linear", "EXTEND")
    color = net.mix(near["Color"], soft["Color"], far)
    if tinted:
        color = net.vec("MULTIPLY", color, net.node("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="Tint").outputs["Vector"])
    else:                                                    # každý strom má trochu jiný odstín
        lot = net.node("ShaderNodeObjectInfo").outputs["Random"]
        tint = net.mix((0.86, 0.92, 0.95), (1.12, 1.06, 0.98), lot)
        color = net.vec("MULTIPLY", color, tint)
    lit = kit._lit(mat, color, "leaf" if leaf or tinted else "solid")
    alpha = None
    if cut:
        smooth = net.step(soft["Alpha"], 0.2, 0.62)
        alpha = net.math("ADD", net.math("MULTIPLY", near["Alpha"], net.math("SUBTRACT", 1.0, far)), net.math("MULTIPLY", smooth, far))
    kit._finish(mat, lit, alpha)
    return mat


def _corner_normals(points, quads):
    """Hladké normály po rozích (průměr ploch u bodu) – balvany z dílny mají jemnou síť."""
    corner = points[quads]
    flat = np.cross(corner[:, 2] - corner[:, 0], corner[:, 3] - corner[:, 1])
    total = np.zeros_like(points)
    for k in range(4):
        np.add.at(total, quads[:, k], flat)
    total /= np.maximum(np.linalg.norm(total, axis=1, keepdims=True), 1e-9)
    return total[quads]


def mesh(name: str, tinted: bool = False):
    """Síť filmového modelu (sdílí ji všechny instance)."""
    key = f"film_{name}"
    done = bpy.data.meshes.get(key)
    if done:
        return done
    data = np.load(FOLDER / f"{name}.npz")
    points, quads, uv = data["vertices"].astype(np.float32), data["faces"], data["uv"]
    if name.startswith("rock"):                               # dílna bossů: cm, y dolů, hloubka d
        points = np.stack((points[:, 0], -points[:, 2], -points[:, 1]), 1) * 0.01
        normals = _corner_normals(points, quads)
        look = np.zeros(len(quads), np.int32)
        materials = [_material(f"FilmStone_{name}", name)]
    else:
        normals, look = data["normals"], data["look"]
        materials = [_material("FilmGrass", tinted=True)] if tinted else [_material("FilmBark"), _material("FilmLeaf", leaf=True, cut=True), _material("FilmFoliage", leaf=True)]
    result = bpy.data.meshes.new(key)
    result.vertices.add(len(points))
    result.vertices.foreach_set("co", points.ravel())
    result.loops.add(len(quads) * 4)
    result.loops.foreach_set("vertex_index", quads.astype(np.int32).ravel())
    result.polygons.add(len(quads))
    result.polygons.foreach_set("loop_start", np.arange(len(quads), dtype=np.int32) * 4)
    result.polygons.foreach_set("loop_total", np.full(len(quads), 4, np.int32))
    for mat in materials:
        result.materials.append(mat)
    if len(materials) > 1:
        result.polygons.foreach_set("material_index", look.astype(np.int32))
    result.update(calc_edges=True)
    result.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    result.normals_split_custom_set(normals.reshape(-1, 3).astype(np.float32))
    return result


def variant(name: str, at) -> str:
    """Která varianta modelu stojí na místě at: rozhodne poloha, takže je v každém filmu stejná."""
    n = VARIANTS[name]
    return f"{name}-{int(abs(at[0] * 73.13 + at[1] * 37.71) * 10) % n}"


def library(stage, name: str):
    """Kolekce s filmovým modelem (jméno i s variantou)."""
    key = "film:" + name
    found = stage._library.get(key)
    if found is None:
        found = stage._library[key] = bpy.data.collections.new(key)
        obj = bpy.data.objects.new(key, mesh(name))
        obj.hide_viewport = True                              # paprsky scén (vfx.ground_ray…) dál vidí jednoduchý herní model
        found.objects.link(obj)
    return found


def split(name: str, spots, anchors, near: float) -> dict:
    """Rozdělí instance modelu na varianty: {jméno varianty: pole čísel}. Dál než near od všech kotev je zjednodušená."""
    spots = np.asarray(spots, float)
    far = np.zeros(len(spots), bool)
    if name in FAR and len(anchors):
        gap = np.min([np.linalg.norm(spots[:, :2] - np.array(tuple(a))[:2], axis=1) for a in anchors], 0)
        far = gap > near
    names = np.array([f"{name}-far" if f else variant(name, p) for p, f in zip(spots, far)])
    return {key: np.flatnonzero(names == key) for key in np.unique(names)}


# ---- drobnosti na zemi -------------------------------------------------------------------------------------------

#: Jména modelů drobností. Tráva se vlní a barví podle trávníku, ostatní věci mají vlastní barvu a vrhají stín.
GRASS = [f"{k}-{i}" for k, n in (("short", 3), ("tuft", 4), ("tall", 4), ("dry", 3)) for i in range(n)]
DECOR = [f"{k}-{i}" for k, n in (("flower_white", 3), ("flower_yellow", 3), ("flower_violet", 3), ("fern", 4), ("litter", 4),
                                 ("pebbles", 4), ("mushroom", 3), ("stump", 3)) for i in range(n)]
#: Střední barva stébla v atlasu (lineární): tou se dělí barva trávníku, aby trs ladil se zemí pod sebou.
BLADE = np.array([kit.linear(v) for v in (100, 118, 46)])


class _Layer:
    """Jedna sada bodů, na které geometry nodes postaví modely. Každý snímek dostane jen body, které kamera vidí."""

    def __init__(self, stage, name: str, models: list[str], room: int, shadow: bool, tinted: bool) -> None:
        self.room = room
        shelf = bpy.data.collections.new("meadow_" + name)
        for index, item in enumerate(models):
            shelf.objects.link(bpy.data.objects.new(f"{name}_{index:03d}", mesh(item, tinted)))
        points = bpy.data.meshes.new("meadow_" + name)
        points.vertices.add(room)
        for key, kind in (("rot", "FLOAT_VECTOR"), ("scale", "FLOAT_VECTOR"), ("Tint", "FLOAT_VECTOR"), ("kind", "INT"), ("on", "BOOLEAN")):
            points.attributes.new(key, kind, "POINT")
        self.points = points
        self.obj = stage.add("meadow_" + name, points, shadow=shadow)
        group = bpy.data.node_groups.new("FilmMeadow_" + name, "GeometryNodeTree")
        group.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        group.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        nodes, links = group.nodes, group.links
        source, out = nodes.new("NodeGroupInput"), nodes.new("NodeGroupOutput")
        info = nodes.new("GeometryNodeCollectionInfo")
        info.inputs["Collection"].default_value = shelf
        info.inputs["Separate Children"].default_value = info.inputs["Reset Children"].default_value = True
        place = nodes.new("GeometryNodeInstanceOnPoints")
        place.inputs["Pick Instance"].default_value = True
        links.new(source.outputs[0], place.inputs["Points"])
        links.new(info.outputs[0], place.inputs["Instance"])
        for attribute, kind, socket in (("rot", "FLOAT_VECTOR", "Rotation"), ("scale", "FLOAT_VECTOR", "Scale"),
                                        ("kind", "INT", "Instance Index"), ("on", "BOOLEAN", "Selection")):
            read = nodes.new("GeometryNodeInputNamedAttribute")
            read.data_type = kind
            read.inputs["Name"].default_value = attribute
            links.new(read.outputs["Attribute"], place.inputs[socket])
        links.new(place.outputs[0], out.inputs[0])
        modifier = self.obj.modifiers.new("meadow", "NODES")
        modifier.node_group = group
        modifier.show_viewport = False                        # paprsky scén drobnosti nevidí

    def show(self, co, rot, scale, kind, tint=None) -> None:
        n = min(len(co), self.room)

        def full(values, width, dtype):
            out = np.zeros((self.room, width), dtype)
            out[:n] = np.reshape(values, (-1, width))[:n]
            return out.ravel()
        data = self.points
        data.vertices.foreach_set("co", full(co, 3, np.float32))
        data.attributes["rot"].data.foreach_set("vector", full(rot, 3, np.float32))
        data.attributes["scale"].data.foreach_set("vector", full(scale, 3, np.float32))
        data.attributes["kind"].data.foreach_set("value", full(kind, 1, np.int32))
        data.attributes["Tint"].data.foreach_set("vector", full(np.ones((n, 3)) if tint is None else tint, 3, np.float32))
        on = np.zeros(self.room, bool)
        on[:n] = True
        data.attributes["on"].data.foreach_set("value", on)
        data.update()


class Meadow:
    """Drobnosti na zemi místa. Location ji staví sama (place.meadow); scéna do ní obvykle nesahá.

    density = násobek hustoty (0 = nic), breeze = síla větru, když si o vítr neřekla scéna (nature.GrassWind),
    reach = jak daleko od kamery tráva roste (m), clear(at, radius) = vysekané místo."""

    PER_METER = 34                    # trsů trávy na m² v těsné blízkosti kamery

    def __init__(self, stage, land, grass=None, trees=(), density: float = 1.0, reach: float = 24.0, seed: int = 11) -> None:
        self.stage, self.land, self.reach, self.density, self.breeze = stage, land, reach, density, 0.3
        self.old, self.wind, self._mown = grass, None, False
        self.rest = None
        if grass is not None:
            grass.hide_render = True                          # herní stébla nahradí trsy, síť zůstává kvůli scénám
            self.rest = _coords(grass)
        rng = np.random.default_rng(seed)
        self.grass = self._sow_grass(rng)
        self.decor = self._sow_decor(rng, np.array([tuple(p) for p in trees], float).reshape(-1, 3))
        self.layers = _Layer(stage, "grass", GRASS, 9000, False, True), _Layer(stage, "decor", DECOR, 2600, True, False)
        stage.finishers.append(self)

    # ---- osev -------------------------------------------------------------------------------------------------
    def _spots(self, rng, per_meter: float):
        """Náhodné body na zemi místa, jen kde země opravdu je."""
        nx, ny = self.land.cells
        n = int(nx * ny * per_meter)
        p = rng.random((n, 2)) * (nx, ny) + self.land.origin
        j, i = (p[:, 1] - self.land.origin[1]).astype(int), (p[:, 0] - self.land.origin[0]).astype(int)
        return p[self.land.found[j, i]]

    def _pack(self, rng, p, kind, size, tint=None) -> dict:
        land = self.land
        return {"co": np.column_stack((p, land.surface_at(p[:, 0], p[:, 1]))).astype(np.float32), "kind": kind.astype(np.int32),
                "size": size.astype(np.float32), "turn": rng.uniform(0, 6.283, len(p)).astype(np.float32),
                "rank": rng.random(len(p)).astype(np.float32), "tint": tint, "gone": np.ones(len(p), np.float32)}

    def _sow_grass(self, rng) -> dict:
        land = self.land
        p = self._spots(rng, self.PER_METER)
        x, y = p.T
        edge, wall = land._pick(land.edge, x, y), land._pick(land.wide, x, y)
        kind0 = land.kind_at(x, y)
        lawn = land._pick(land.bare, x, y) < .42 + .16 * rng.random(len(p))
        keep = lawn & (kind0 == 0) & ~land._pick(land.solid, x, y)
        p, x, y, edge, wall = p[keep], x[keep], y[keep], edge[keep], wall[keep]
        patch = land._pick(land.patch, x, y)                   # louka má místa nízká a místa, kde tráva přerostla
        border = np.clip(np.maximum(1.9 * edge, 1.3 * wall), 0, 1)
        lush = patch * .55 + border * .9 + rng.normal(0, .22, len(p))
        stay = rng.random(len(p)) < np.clip(.42 + .5 * lush, .2, 1)
        p, lush, border = p[stay], lush[stay], border[stay]
        pick = rng.random(len(p))
        tall, tuft, dry = lush > .82, lush > .25, pick > .975
        kind = np.where(dry, 11 + rng.integers(0, 3, len(p)), np.where(tall, 7 + rng.integers(0, 4, len(p)),
                        np.where(tuft, 3 + rng.integers(0, 4, len(p)), rng.integers(0, 3, len(p)))))
        size = rng.uniform(.72, 1.18, len(p)) * np.where(tall, .9, 1)
        green = land._pick(land.green, p[:, 0], p[:, 1])
        tint = green / BLADE * rng.uniform(.84, 1.2, (len(p), 1)) * (1 + rng.normal(0, .05, (len(p), 3)))
        tint = np.where(dry[:, None], tint * .35 + .55, tint)
        return self._pack(rng, p, kind, size, np.clip(tint, .05, 3).astype(np.float32))

    def _sow_decor(self, rng, trees) -> dict:
        land = self.land
        p = self._spots(rng, 5.0)
        x, y = p.T
        edge, wall, solid = land._pick(land.edge, x, y), land._pick(land.wide, x, y), land._pick(land.solid, x, y)
        kind0, patch = land.kind_at(x, y), land._pick(land.patch2, x, y)
        lawn, lot = (kind0 == 0) & (edge < .4), rng.random(len(p))
        rim = (edge > .3) & (edge < .75)
        shade = np.zeros(len(p))                               # blízkost stromů: tam roste kapradí a leží listí
        if len(trees):
            for block in range(0, len(p), 4096):
                part = slice(block, block + 4096)
                gap = np.sqrt(((p[part, None] - trees[None, :, :2]) ** 2).sum(-1)).min(1)
                shade[part] = np.clip(1.6 - gap / 1.5, 0, 1)
        color = np.clip((patch * 1.5 + 1.5), 0, 2.999).astype(int)             # druh květin drží pohromadě ve skupinách
        kind = np.full(len(p), -1)
        flower = lawn & (lot < np.clip(.55 * (patch - .25), .015, .5)) & (shade < .7)
        kind[flower] = (color * 3 + rng.integers(0, 3, len(p)))[flower]
        fern = lawn & (kind < 0) & (lot < .2 * shade + .06 * (wall > .35)) & ~solid
        kind[fern] = 9 + rng.integers(0, 4, len(p))[fern]
        lot = rng.random(len(p))
        litter = (kind < 0) & (kind0 <= 2) & (lot < .5 * shade + .1 * rim * (len(trees) > 0))
        kind[litter] = 13 + rng.integers(0, 4, len(p))[litter]
        stones = (kind < 0) & (lot > 1 - (.4 * rim + .5 * (wall > .25) * (kind0 != 0) + .1 * (kind0 == 1)))
        kind[stones] = 17 + rng.integers(0, 4, len(p))[stones]
        shroom = (kind < 0) & lawn & (shade > .75) & (lot < .56) & (lot > .5)
        kind[shroom] = 21 + rng.integers(0, 3, len(p))[shroom]
        keep = (kind >= 0) & ~(solid & (kind >= 9) & (kind < 13))
        p, kind = p[keep], kind[keep]
        return self._pack(rng, p, kind, rng.uniform(.75, 1.2, len(p)))

    def clear(self, at, radius: float, edge: float = .4) -> None:
        """Vyseká drobnosti v kruhu (stejně jako nature.mow)."""
        for item in (self.grass, self.decor):
            gap = np.linalg.norm(item["co"][:, :2] - np.array((at[0], at[1])), axis=1)
            item["gone"] *= np.clip((gap - radius) / max(edge, 1e-3), 0, 1).astype(np.float32)

    # ---- každý snímek -----------------------------------------------------------------------------------------
    def _read_mown(self) -> None:
        """Scéna si mohla v trávě vysekat místo přímo v síti place.grass (stébla stlačená na zem): vyseká se i tady."""
        self._mown = True
        self._under_props()
        if self.rest is None:
            return
        rest, now = self.rest, _coords(self.old)
        if rest.shape != now.shape or not len(rest):
            return
        tall = np.ptp(rest[:, :, 2], axis=1)
        down = (np.ptp(now[:, :, 2], axis=1) < .3 * tall) & (tall > .02)
        if not down.any():
            return
        spot = rest[:, :, :2].mean(1)
        low = spot.min(0)
        size = np.ceil((spot.max(0) - low) / .25).astype(int) + 1
        cell = ((spot - low) / .25).astype(int)
        cut, total = np.zeros(size), np.zeros(size)
        np.add.at(cut, tuple(cell[down].T), 1)
        np.add.at(total, tuple(cell.T), 1)
        for item in (self.grass, self.decor):
            at = ((item["co"][:, :2] - low) / .25).astype(int)
            inside = ((at >= 0) & (at < size)).all(1)
            a, b = at[inside].T
            item["gone"][inside] *= (cut[a, b] < .5 * np.maximum(total[a, b], 1)) | (cut[a, b] == 0)

    def _under_props(self) -> None:
        """Kde scéna položila na zem vlastní plochu (jezírko, desku, koberec), tam nic neprorůstá ani neleží."""
        for obj in self.stage.scene.collection.all_objects:
            if obj.type != "MESH" or not 2 < len(obj.data.vertices) < 3000 or obj.name.startswith(("film", "FILM")):
                continue
            size = obj.dimensions
            if size.z > .3 or not .8 < max(size.x, size.y) < 30 or min(size.x, size.y) < .4:
                continue
            tri = _coords(obj)
            if not len(tri) or np.ptp(tri[:, :, 2]) > .3:
                continue
            top = tri[:, :, 2].max()
            if abs(top - float(self.land.height_at(*tri[0, 0, :2]))) > .5:
                continue
            for item in (self.grass, self.decor):
                co = item["co"]
                near = np.flatnonzero(((co[:, :2] > tri.min((0, 1))[:2]) & (co[:, :2] < tri.max((0, 1))[:2])).all(1) & (co[:, 2] < top + .02))
                for a, b, c in tri[:, :, :2]:
                    p = co[near, :2]
                    s = [(q[0] - o[0]) * (p[:, 1] - o[1]) - (q[1] - o[1]) * (p[:, 0] - o[0]) for o, q in ((a, b), (b, c), (c, a))]
                    item["gone"][near[(np.min(s, 0) > -.02) | (np.max(s, 0) < .02)]] = 0

    def _feet(self) -> np.ndarray:
        notes = self.stage._notes
        spots = [(*record["pos"][:2], .34) for record in notes.get("actors", {}).values() if "pos" in record]
        spots += [(*record["pos"][:2], .7) for record in notes.get("creatures", {}).values() if record.get("pos")]
        return np.array(spots, np.float32).reshape(-1, 3)

    def _visible(self, item: dict, heights: np.ndarray, reach: float, thin: bool):
        """Body v záběru: čísla, násobek výšky (sklonění před objektivem, zmenšení do dálky) a vzdálenost."""
        cam = self.stage.cam
        at = np.array(tuple(cam.matrix_world.translation), np.float32)
        right, up, forward = (np.array(tuple(a), np.float32) for a in self.stage.camera_axes())
        wide = np.tan(cam.data.angle / 2)
        high = wide * self.stage.scene.render.resolution_y / self.stage.scene.render.resolution_x
        v = item["co"] - at
        z = v @ forward
        near = np.flatnonzero((z > .15) & (z < reach) & (item["gone"] > .02))
        v, z = v[near], z[near]
        side = np.abs(v @ right) < z * wide * 1.06 + .4
        near, v, z = near[side], v[side], z[side]
        lift = v @ up
        seen = (lift > -z * high * 1.1 - .55) & (lift < z * high * 1.1 + .1)
        near, z, lift = near[seen], z[seen], lift[seen]
        grow = item["gone"][near].copy()
        if thin:                                               # do dálky řidší: trs se zmenšuje, neproblikne
            amount = np.clip(1.08 - z / reach, 0, 1) ** 1.15 * self.density
            grow *= np.clip((amount - item["rank"][near]) / .14, 0, 1)
        else:
            grow *= np.clip((reach - z) / 2.5, 0, 1) * (self.density > 0)
        # tráva těsně před objektivem nesmí přerůst spodní okraj obrazu
        tall = heights[item["kind"][near]] * item["size"][near] * grow
        limit = -z * high * np.clip(1.02 - z * .16, -.4, 1) - lift
        grow *= np.where(z < 6, np.clip(limit / np.maximum(tall * max(.2, abs(up[2])), 1e-3), 0, 1), 1)
        feet = self._feet()
        for x, y, r in feet:
            gap = np.hypot(item["co"][near, 0] - x, item["co"][near, 1] - y)
            grow *= np.clip(.25 + (gap - r * .55) / (r * .7), .12 if thin else 0, 1)
        shown = grow > .16
        return near[shown], grow[shown]

    def finish(self, stage) -> None:
        if not self._mown:
            self._read_mown()
        if not hasattr(self, "heights"):
            self.heights = [np.array([max(v.co.z for v in mesh(name).vertices) for name in names], np.float32) for names in (GRASS, DECOR)]
        index, grow = self._visible(self.grass, self.heights[0], self.reach, True)
        item = self.grass
        co, size = item["co"][index], item["size"][index]
        way, strength, gust = (0.94, 0.33), self.breeze, 9.0
        if self.wind is not None:
            way, strength, gust = self.wind.dir, self.wind.strength, self.wind.gust
        phase = (co[:, 0] * way[0] + co[:, 1] * way[1]) / gust * 6.283
        cross = co[:, 1] * way[0] - co[:, 0] * way[1]
        t = stage.time
        wave = .55 + .45 * np.sin(phase - t * 2.2) + .25 * np.sin((phase - t * 2.2) * 2.3 + cross * .7 + t * .9)
        push = (wave + .14 * np.sin(t * 8.0 + cross * 13 + phase * 3)) * .42 * strength
        push = np.clip(push, -.2, 1.1)
        rot = np.stack((-way[1] * push, way[0] * push, item["turn"][index]), 1)
        scale = np.stack((size * (.5 + .5 * grow), size * (.5 + .5 * grow), size * grow), 1)
        self.layers[0].show(co, _tilt(rot), scale, item["kind"][index], item["tint"][index])
        item = self.decor
        index, grow = self._visible(item, self.heights[1], self.reach * .9, False)
        size = (item["size"][index] * grow)[:, None] * np.ones(3)
        rot = np.stack((np.zeros(len(index)), np.zeros(len(index)), item["turn"][index]), 1)
        self.layers[1].show(item["co"][index], rot, size, item["kind"][index])


def _tilt(rot) -> np.ndarray:
    """Otočení kolem svislé osy a pak sklon po větru → Eulerovy úhly XYZ (instance se nejdřív točí, pak naklání)."""
    ax, ay, turn = rot.T
    angle = np.sqrt(ax * ax + ay * ay) + 1e-9
    x, y = ax / angle, ay / angle
    s, c = np.sin(angle), np.cos(angle)
    k = 1 - c
    m = np.empty((len(rot), 3, 3), np.float32)
    m[:, 0, 0], m[:, 0, 1], m[:, 0, 2] = c + x * x * k, x * y * k, y * s
    m[:, 1, 0], m[:, 1, 1], m[:, 1, 2] = x * y * k, c + y * y * k, -x * s
    m[:, 2, 0], m[:, 2, 1], m[:, 2, 2] = -y * s, x * s, c
    ct, st = np.cos(turn), np.sin(turn)
    col0 = m[:, :, 0] * ct[:, None] + m[:, :, 1] * st[:, None]
    col1 = m[:, :, 1] * ct[:, None] - m[:, :, 0] * st[:, None]
    return np.stack((np.arctan2(col1[:, 2], m[:, 2, 2]), np.arcsin(np.clip(-col0[:, 2], -1, 1)), np.arctan2(col0[:, 1], col0[:, 0])), 1)


def _coords(obj) -> np.ndarray:
    """Trojúhelníky sítě ve světě (n×3×3)."""
    data = obj.data
    co = np.empty(len(data.vertices) * 3, np.float32)
    data.vertices.foreach_get("co", co)
    loops = np.empty(len(data.loops), np.int32)
    data.loops.foreach_get("vertex_index", loops)
    matrix = np.array(obj.matrix_world, np.float32)
    co = co.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3]
    return co[loops[:len(loops) // 3 * 3]].reshape(-1, 3, 3)

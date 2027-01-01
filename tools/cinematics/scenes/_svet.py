"""Společné kulisy filmů intro_world a return_home: Vesnice Proměnných se starým kamenným mostem a věž
mistryně Ady v prologu.

Místa jsou skutečná (film.world.Location). Vývoz z Godotu nenese stromy, keře a kameny (ve hře se kreslí
dávkově přes MultiMesh), proto je tu zasadíme podle stejné herní mapy (world.txt, prologue.txt) a stejných
pravidel jako grid_world.gd (model podle znaku, natočení a velikost podle seed = x*31 + z*17, žádný strom
těsně u cesty). Navíc jen filmové obohacení: kouř z komínů, ptáci, prach a světlušky, rozsvícená okna,
lucerny a hvězdy.

Okna a sklo luceren se najdou v sloučené síti světa podle barvy (žluté sklo z modelů domů a luceren),
roztřídí se po domech a každý dům dostane vlastní materiál, záři a světlo – světla tak jdou zhasínat
a rozsvěcet jedno po druhém.
"""
from __future__ import annotations

import math

import bpy
import numpy as np
from mathutils import Vector

from film import fx, kit
from film.timeline import clamp, key, noise, rand, ramp
from film.world import Location

V = Vector

#: Vesnice Proměnných: políčko (20, 27) s poloměrem 120 m (vyvezené místo village@20_27).
VILLAGE = ("village", 20, 27)
#: Roh sektoru vesnice v mapě světa (game/data/maps/world.json).
ORIGIN = (242, 1309)
#: Prolog stojí v kulisách daleko od vesnice.
PROLOGUE_OFFSET = (600.0, 0.0, 0.0)

#: Kamenný most přes řeku severně od vsi (world.bridges.json: world_001) – oblouky a hladina.
ARCH = V((63.1, 71.2))
ARCH_TOP = 52.44
WATER = 51.71
#: Kudy kamera letí: proti proudu je sever, po proudu (k vesnici) jih.
RIVER_DIR = V((-0.256, -0.967))

#: Sklo oken a luceren v modelech (lineární barvy z glTF).
WINDOW_GLASS = (0.62, 0.34, 0.14)
LANTERN_GLASS = ((1.0, 0.64, 0.11), (0.64, 0.41, 0.07))

#: Herní znaky stromů, keřů a kamenů a jejich modely (grid_world.gd OBJECTS).
FLORA = {"T": "tree", "Y": "conifer", "A": "autumn_tree", "k": "bush", "r": "rock", "R": "rock_big"}
ROADSIDE = set("=cspPB")
WALKWAY = set("=csp")
HOUSES = set("HJVF")


def tile(x: float, z: float, h: float = 0.0) -> Vector:
    """Políčko mapy vesnice → filmové souřadnice."""
    return V((x + 0.5, -(z + 0.5), h))


def _read_map(name: str) -> list[str]:
    return (kit.GAME / "data" / "maps" / name).read_text(encoding="utf-8").split("\n")


class Probe:
    """Výška terénu pod bodem (paprsek shora na vyvezený svět). Musí se zeptat dřív, než přibudou stromy."""

    def __init__(self, st: kit.Stage, objects) -> None:
        bpy.context.view_layer.update()
        self.scene, self.objects = st.scene, set(objects)
        self.dg = bpy.context.evaluated_depsgraph_get()

    def hit(self, x: float, y: float, top: float = 140.0):
        hit, loc, normal, _, obj, _ = self.scene.ray_cast(self.dg, V((x, y, top)), V((0, 0, -1)))
        if not hit:
            return None, None
        return loc, obj

    def z(self, x: float, y: float, top: float = 140.0, default: float = 0.0) -> float:
        loc, _ = self.hit(x, y, top)
        return loc.z if loc is not None else default

    def water(self, x: float, y: float) -> bool:
        _, obj = self.hit(x, y)
        return obj is not None and obj.name.startswith("FILMWATER")


def plant(st: kit.Stage, rows: list[str], cell_to_film, probe: Probe, box, origin=(0, 0), wind: float = 0.7,
          skip=None, wind_near=None) -> list:
    """Zasadí stromy, keře a kameny podle mapy. box = (x0, z0, x1, z1) v políčkách mapy rows."""
    x0, z0, x1, z1 = box
    planted = []

    def char(x: int, z: int) -> str:
        if 0 <= z < len(rows) and 0 <= x < len(rows[z]):
            return rows[z][x]
        return "."

    for z in range(max(0, z0), min(len(rows), z1)):
        row = rows[z]
        for x in range(max(0, x0), min(len(row), x1)):
            ch = row[x]
            kind = FLORA.get(ch)
            if kind is None:
                continue
            if skip and skip(x, z):
                continue
            near = [char(x + dx, z + dz) for dz in (-1, 0, 1) for dx in (-1, 0, 1)]
            if kind in ("tree", "autumn_tree", "conifer") and any(
                    c in ROADSIDE or 0xE190 <= ord(c[0]) < 0xE197 for c in near if c):
                continue
            gx, gz = x - origin[0], z - origin[1]
            seed = (gx * 31 + gz * 17) & 0x7FFFFFFF
            name = f"{kind}_{seed % 3}" if kind in ("tree", "autumn_tree", "conifer") else kind
            at = cell_to_film(x, z)
            loc, obj = probe.hit(at.x, at.y)
            if loc is None or obj.name.startswith("FILMWATER"):
                continue
            size = 0.72 + (seed % 5) * 0.05
            scale = [size, size, size]
            if kind in ("tree", "autumn_tree"):
                walk = [char(x + dx, z + dz) for dz in range(-2, 3) for dx in range(-2, 3) if dx or dz]
                if any(c in WALKWAY for c in walk):
                    scale[2] *= 1.4
            planted.append(st.model(name, (at.x, at.y, loc.z), rot=float(seed % 360), scale=tuple(scale)))
    if wind and planted:
        # vítr jen u stromů blízko kamery: tisíce kývajících se instancí by zbytečně zdržovaly každý snímek
        sway = [p for p in planted if "rock" not in p.name and (wind_near is None or any(
            (V(p.location).xy - V((x, y))).length < r for x, y, r in wind_near))]
        if sway:
            st.wind(sway, wind)
    return planted


def glow_material(name: str, warm) -> bpy.types.Material:
    """Stínovaný materiál ze hry, který jde rozsvítit: uzel "on" (0..1) přimíchá teplou záři."""
    mat = kit._new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    albedo = nodes.new("ShaderNodeAttribute")
    albedo.attribute_name = "Color"
    lit = kit._lit(mat, albedo.outputs["Color"])
    on = nodes.new("ShaderNodeValue")
    on.name = "on"
    on.outputs[0].default_value = 0.0
    hot = nodes.new("ShaderNodeRGB")
    hot.outputs[0].default_value = warm
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(on.outputs[0], mix.inputs["Factor"])
    links.new(lit, mix.inputs["A"])
    links.new(hot.outputs[0], mix.inputs["B"])
    kit._finish(mat, mix.outputs["Result"])
    return mat


def sky_material(name: str = "FilmStars") -> bpy.types.Material:
    """Svítící body bez mlhy (hvězdy): barva a průhlednost z vrcholů, přičítá se."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = kit._new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Color"
    glow = nodes.new("ShaderNodeEmission")
    links.new(attr.outputs["Color"], glow.inputs["Color"])
    links.new(attr.outputs["Alpha"], glow.inputs["Strength"])
    clear = nodes.new("ShaderNodeBsdfTransparent")
    both = nodes.new("ShaderNodeAddShader")
    links.new(clear.outputs[0], both.inputs[0])
    links.new(glow.outputs[0], both.inputs[1])
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(both.outputs[0], out.inputs["Surface"])
    mat.surface_render_method = "BLENDED"
    return mat


class Light:
    """Jedno světlo vesnice (okna domu, lucerna, krystal obelisku): materiál, záře a bodové světlo."""

    def __init__(self, st, at, normal, kind: str, mats=(), lamp=None, power: float = 0.0, glow: float = 0.5,
                 color="amber", size: float = 0.9) -> None:
        self.at, self.kind, self.mats = V(at), kind, list(mats)
        self.normal = V(normal) if normal is not None else V((0, 0, 0))
        self.lamp = lamp
        self.power = power if lamp is None else (lamp.data.energy if not power else power)
        if lamp is not None:
            lamp.data.energy = self.power
        self.glow = fx.Glow(st, self.at + self.normal * 0.18, color, size, glow)
        self.glow_power = glow
        self.level = 1.0
        self.order = 0.0

    def set(self, w: float) -> None:
        self.level = w = clamp(w, 0.0, 1.5)
        for mat in self.mats:
            mat.node_tree.nodes["on"].outputs[0].default_value = min(1.0, w)
        if self.lamp is not None:
            self.lamp.data.energy = self.power * w
            self.lamp.hide_render = w <= 0.01
        self.glow.power = self.glow_power * w


def flicker_out(t: float, start: float, seed: int, length: float = 0.55) -> float:
    """Světlo dohasíná: dvakrát zakolísá a zhasne. 1 před start, 0 po start + length."""
    if t < start:
        return 1.0
    x = (t - start) / length
    if x >= 1.0:
        return 0.0
    shake = 0.55 + 0.45 * math.cos(x * math.pi * (5 + 3 * rand(seed, 3)))
    return max(0.0, (1 - x) ** 1.6 * shake)


def flicker_on(t: float, start: float, seed: int, length: float = 0.5) -> float:
    """Světlo naskočí: zajiskří, krátce přestřelí a usadí se."""
    if t < start:
        return 0.0
    x = (t - start) / length
    if x >= 1.0:
        return 1.0
    return clamp(x * 1.8, 0, 1.25) * (0.8 + 0.2 * math.sin(x * math.pi * (4 + 3 * rand(seed, 5))))


class Smoke:
    """Kouř z komínů: obláčky se rodí v pevném rytmu, stoupají, větrem se stáčejí, rostou a řídnou.

    Všechno je funkce času, takže snímky vycházejí stejně v každém běhu.
    """

    def __init__(self, st, sources, puffs: int = 14, life: float = 6.0, wind=(0.55, 0.25), color="ash") -> None:
        self.sources = [V(s) for s in sources]
        self.puffs, self.life, self.wind = puffs, life, V((wind[0], wind[1], 0))
        self.cloud = fx.Cloud(st, len(self.sources) * puffs, additive=False, name="smoke")
        self.cloud.obj.data.materials[0] = kit.flat_material("FilmFlatBlend", blended=True)
        self.base = np.array(kit.col(color), dtype=np.float32)
        self.strength = 1.0

    def update(self, t: float) -> None:
        cloud, n = self.cloud, self.puffs
        for s, src in enumerate(self.sources):
            for i in range(n):
                k = s * n + i
                phase = (t / self.life + i / n + rand(s, 21)) % 1.0
                age = phase * self.life
                drift = self.wind * age * (0.5 + 0.5 * phase) + V((noise(t * 0.4 + k, 31) * 0.25 * age,
                                                                    noise(t * 0.4 + k, 32) * 0.25 * age, 0))
                pos = src + drift + V((0, 0, age * 0.55 - 0.08 * age * age * 0.3))
                cloud.pos[k] = tuple(pos)
                cloud.size[k] = (0.12 + 0.16 * age) * self.strength
                color = self.base.copy()
                color[3] = 0.42 * (1 - phase) ** 1.5 * min(1.0, phase * 6) * self.strength
                cloud.color[k] = color


class Birds:
    """Hejno ptáků: každý pták jsou dvě křídla, která mávají; hejno letí po oblouku."""

    def __init__(self, st, count: int = 9, color="night") -> None:
        self.count = count
        self.cloud = fx.Cloud(st, count * 2, additive=False, name="birds")
        self.cloud.paint(color)
        self.start, self.end, self.height, self.span = V((0, 0, 0)), V((1, 0, 0)), 0.0, 1.0
        self.visible = True

    def route(self, start, end, height: float = 0.0, span: float = 4.0) -> None:
        self.start, self.end, self.height, self.span = V(start), V(end), height, span

    def update(self, st, t: float, u: float) -> None:
        right, up, _ = st.camera_axes()
        for b in range(self.count):
            lag = rand(b, 41) * 0.12
            w = clamp(u - lag)
            spot = self.start.lerp(self.end, w) + V((0, 0, math.sin(w * math.pi) * self.height))
            spot += V(((rand(b, 42) - 0.5) * self.span, (rand(b, 43) - 0.5) * self.span,
                       (rand(b, 44) - 0.5) * self.span * 0.35 + noise(t * 0.7 + b, 45) * 0.4))
            flap = math.sin(t * (9 + 3 * rand(b, 46)) + b)
            size = 0.11 if self.visible else 0.0
            for side in (-1, 1):
                k = b * 2 + (side + 1) // 2
                self.cloud.pos[k] = tuple(spot + right * side * size * 1.3 + up * flap * size * 0.8 * abs(side))
                self.cloud.size[k] = size


class Motes:
    """Vznášející se drobné částice (prach ve slunci, pyl, světlušky). Funkce času, bez stavu."""

    def __init__(self, st, count: int, center, extent, colors=("cream",), size: float = 0.02,
                 additive: bool = True, seed: int = 0) -> None:
        self.cloud = fx.Cloud(st, count, additive=additive, name="motes")
        self.count, self.center, self.extent = count, V(center), V(extent)
        self.size, self.seed = size, seed
        palette = fx.colors(colors)
        self.colors = palette[[int(rand(i, seed + 7) * len(palette)) % len(palette) for i in range(count)]]
        self.strength = 1.0

    def update(self, t: float, blink: bool = False, avoid=None, clear: float = 1.6) -> None:
        """avoid: poloha kamery – částice blíž než clear se skryjí (zblízka by byly velké ostré čtverce)."""
        for i in range(self.count):
            r = [rand(i, self.seed + j) - 0.5 for j in range(3)]
            p = self.center + V((r[0] * self.extent.x, r[1] * self.extent.y, r[2] * self.extent.z))
            p += V((noise(t * 0.3 + i * 1.7, self.seed + 11) * 0.6, noise(t * 0.3 + i * 2.3, self.seed + 12) * 0.6,
                    noise(t * 0.25 + i * 0.9, self.seed + 13) * 0.35))
            self.cloud.pos[i] = tuple(p)
            level = self.strength
            if avoid is not None and (p - avoid).length < clear:
                level = 0.0
            if blink:
                level *= clamp(0.5 + 0.9 * math.sin(t * (1.3 + rand(i, self.seed + 4)) + i * 2.1))
            self.cloud.size[i] = self.size * (0.6 + 0.4 * rand(i, self.seed + 5)) * (1.0 if level > 0.02 else 0.0)
            color = self.colors[i].copy()
            color[3] = level
            self.cloud.color[i] = color


class Stars:
    """Hvězdy na kopuli kolem bodu; strength 0..1."""

    def __init__(self, st, center, count: int = 420, radius: float = 520.0) -> None:
        mesh = bpy.data.meshes.new("stars")
        verts, faces = [], []
        rng = np.random.default_rng(5)
        for i in range(count):
            a = rng.uniform(0, math.tau)
            h = math.asin(rng.uniform(0.06, 0.98))
            d = V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
            s = radius * rng.uniform(0.0012, 0.0032)
            side = d.cross(V((0, 0, 1))).normalized() if abs(d.z) < 0.99 else V((1, 0, 0))
            upv = side.cross(d).normalized()
            c = d * radius
            base = len(verts)
            verts += [tuple(c - side * s - upv * s), tuple(c + side * s - upv * s), tuple(c + side * s + upv * s),
                      tuple(c - side * s + upv * s)]
            faces.append((base, base + 1, base + 2, base + 3))
        mesh.from_pydata(verts, [], faces)
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.layer, self.count = layer, count
        self.twinkle = rng.uniform(0, math.tau, count)
        self.tone = rng.uniform(0.5, 1.0, count)
        self.obj = st.add("stars", mesh, sky_material(), at=V(center), shadow=False)
        self.mesh = mesh

    def update(self, t: float, strength: float) -> None:
        self.obj.hide_render = strength <= 0.01
        if strength <= 0.01:
            return
        level = strength * self.tone * (0.75 + 0.25 * np.sin(t * 2.2 + self.twinkle))
        data = np.ones((self.count, 4, 4), dtype=np.float32)
        data[:, :, 0] = 0.85
        data[:, :, 1] = 0.9
        data[:, :, 3] = level[:, None] * 2.2
        self.layer.data.foreach_set("color", data.ravel())
        self.mesh.update()


def ring_mesh(name: str, inner: float = 0.82, segments: int = 40):
    verts, faces = [], []
    for j in range(segments):
        b = math.tau * j / segments
        verts += [(math.cos(b) * inner, math.sin(b) * inner, 0), (math.cos(b), math.sin(b), 0)]
    for j in range(segments):
        a, c = j * 2, ((j + 1) % segments) * 2
        faces.append((a, a + 1, c + 1, c))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    return mesh


class Ripples:
    """Soustředné kroužky na hladině (dopad kapky)."""

    def __init__(self, st, count: int = 4, tag: str = "a") -> None:
        self.rings = []
        for i in range(count):
            mat = kit.flat_material(f"FilmRipple{tag}{i}", additive=True, fixed=(*kit.col("ice")[:3], 0.0))
            obj = st.add(f"ripple{tag}{i}", ring_mesh(f"ripple{tag}{i}"), mat, shadow=False)
            obj.hide_render = True
            self.rings.append((obj, mat))

    def update(self, at, age0: float, scale: float = 1.0) -> None:
        for i, (obj, mat) in enumerate(self.rings):
            age = age0 - i * 0.22
            show = 0 <= age < 2.6
            obj.hide_render = not show
            if not show:
                continue
            obj.location = (at[0], at[1], at[2] + 0.004 * scale)
            r = (0.03 + age * 0.32) * scale
            obj.scale = (r, r, 1)
            mat.node_tree.nodes["alpha"].outputs[0].default_value = 0.6 * (1 - age / 2.6) ** 1.5


class Rune:
    """Zářící runa Jazyka Stvoření z drobných čtverečků, natočená ke kameře, se svatozáří a ohonem jisker."""

    def __init__(self, st, index: int = 3) -> None:
        self.points = fx.rune(index, seed=11)
        self.cloud = fx.Cloud(st, len(self.points), additive=True, name="rune")
        self.cloud.paint("ice")
        self.halo = fx.Glow(st, (0, 0, 0), "cyan", 0.5, 0.0)
        self.core = fx.Glow(st, (0, 0, 0), "white", 0.18, 0.0)
        self.trail = fx.Particles(st, 500, additive=True, gravity=0.15, drag=1.8)
        self.at, self.size, self.level, self._last = V((0, 0, 0)), 0.16, 0.0, None

    def update(self, st, t: float) -> None:
        right, up, _ = st.camera_axes()
        spin = math.sin(t * 1.7) * 0.25
        r2 = (right * math.cos(spin) + up * math.sin(spin) * 0.15).normalized()
        cell = self.size / 7
        for k, (x, y) in enumerate(self.points):
            p = self.at + r2 * ((x - 2) * cell) + up * ((y - 3) * cell)
            self.cloud.pos[k] = tuple(p)
            self.cloud.size[k] = cell * 0.48 * (1.0 if self.level > 0.02 else 0.0)
        self.cloud.color[:, 3] = self.level
        self.halo.at, self.core.at = self.at.copy(), self.at.copy()
        self.halo.power = 0.4 * self.level
        self.halo.size = self.size * 2.0
        self.core.power = 0.9 * self.level
        self.core.size = self.size * 0.9
        if self.level > 0.05 and self._last is not None:
            moved = (self.at - self._last).length
            n = int(min(12, 2 + moved * 40))
            self.trail.emit(n, tuple(self.at), speed=0.12, color=["ice", "cyan", "white"], size=self.size * 0.07,
                            life=1.1, jitter=self.size * 0.15)
        self._last = self.at.copy() if self.level > 0.05 else None



class Village:
    """Vesnice Proměnných ve filmu: herní místo, stromy, světla, kouř, ptáci."""

    def __init__(self, st: kit.Stage, flora_box=(-50, -75, 125, 112), max_lamps: int = 24,
                 wind_near=((37, 9, 28), (21, -15, 22), (63, 71, 25))) -> None:
        self.st = st
        self.place = place = Location(st, VILLAGE[0], VILLAGE[1:3], light=False, max_lamps=max_lamps)
        self.probe = probe = Probe(st, place.objects)
        self.world = next(o for o in place.objects if o.type == "MESH" and o.name.startswith("FILMWORLD"))
        self.rows = _read_map("world.txt")
        ox, oz = ORIGIN
        x0, y0, x1, y1 = flora_box                     # filmové x, y
        box = (ox + int(x0), oz + int(-y1), ox + int(x1), oz + int(-y0))
        self.trees = plant(st, self.rows, lambda x, z: tile(x - ox, z - oz), probe, box, origin=(0, 0),
                           wind_near=wind_near)
        self.lights: list[Light] = []
        self._windows()
        self._lanterns()
        self.chimneys = self._chimneys()
        self.smoke = Smoke(st, self.chimneys)
        self.birds = Birds(st)

    # ---- světla ------------------------------------------------------------------------------
    def _windows(self) -> None:
        me = self.world.data
        attr = me.color_attributes.get("Color")
        if attr is None:
            return
        polys = len(me.polygons)
        starts = np.empty(polys, dtype=np.int32)
        me.polygons.foreach_get("loop_start", starts)
        values = np.empty(len(attr.data) * 4, dtype=np.float32)
        attr.data.foreach_get("color", values)
        values = values.reshape(-1, 4)[:, :3]
        if attr.domain == "POINT":
            loops = np.empty(len(me.loops), dtype=np.int32)
            me.loops.foreach_get("vertex_index", loops)
            face = values[loops[starts]]
        else:
            face = values[starts]
        glass = np.all(np.abs(face - np.array(WINDOW_GLASS)) < 0.025, axis=1)
        lantern = np.zeros(polys, dtype=bool)
        for c in LANTERN_GLASS:
            lantern |= np.all(np.abs(face - np.array(c)) < 0.025, axis=1)
        centers = np.empty(polys * 3, dtype=np.float32)
        me.polygons.foreach_get("center", centers)
        normals = np.empty(polys * 3, dtype=np.float32)
        me.polygons.foreach_get("normal", normals)
        matrix = np.array(self.world.matrix_world)
        centers = centers.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3]
        normals = normals.reshape(-1, 3) @ matrix[:3, :3].T
        index = np.zeros(polys, dtype=np.int32)
        self.groups = []
        for mask, kind, cell, warm in ((glass, "window", 3.2, (1.6, 1.05, 0.45, 1)),
                                       (lantern, "lantern", 1.2, (1.9, 1.3, 0.5, 1))):
            ids = np.nonzero(mask)[0]
            clusters: list[list[int]] = []
            seeds: list[np.ndarray] = []
            for i in ids:
                c = centers[i]
                for k, s in enumerate(seeds):
                    if abs(c[0] - s[0]) < cell and abs(c[1] - s[1]) < cell and abs(c[2] - s[2]) < 4:
                        clusters[k].append(i)
                        break
                else:
                    seeds.append(c)
                    clusters.append([i])
            for members in clusters:
                mat = glow_material(f"FilmGlass_{kind}_{len(self.groups)}", warm)
                me.materials.append(mat)
                slot = len(me.materials) - 1
                index[members] = slot
                at = V(tuple(centers[members].mean(axis=0)))
                normal = V(tuple(normals[members].mean(axis=0)))
                normal = normal.normalized() if normal.length > 0.2 else V((0, 0, 0))
                self.groups.append((kind, at, normal, mat))
        if self.groups:
            me.polygons.foreach_set("material_index", index)
            me.update()
        for kind, at, normal, mat in self.groups:
            if kind == "window":
                lamp = self.st.lamp(at + normal * 0.9 + V((0, 0, -0.2)), "amber", 14.0, radius=0.4)
                lamp.data.use_shadow = False
                self.lights.append(Light(self.st, at, normal, kind, [mat], lamp, glow=0.32, color="amber", size=0.75))
            else:
                self.lights.append(Light(self.st, at, None, kind, [mat], None, glow=0.55, color="yellow", size=0.6))

    def _lanterns(self) -> None:
        """Světla ze hry (lucerny, výheň, krystaly obelisků, oltář): přidá k nim záři a napojí je na lucerny."""
        for item, lamp in zip(sorted(self.place.lights, key=lambda i: (V(i["at"]) - self.place.player).length),
                              self.place.lamps):
            at = V(item["at"])
            r, g, b = item["color"][:3]
            blue = b > r
            purple = blue and r > 0.6
            near = [l for l in self.lights if l.kind == "lantern" and (l.at - at).length < 1.2]
            if near:
                near[0].lamp, near[0].power = lamp, lamp.data.energy
                continue
            color = "orchid" if purple else ("cyan" if blue else ("orange" if g < 0.6 else "amber"))
            kind = "crystal" if blue else "fire"
            self.lights.append(Light(self.st, at, None, kind, [], lamp, glow=0.6 if blue else 0.5, color=color,
                                     size=1.1 if blue else 0.9))

    def _chimneys(self) -> list[Vector]:
        """Komíny: nejvyšší bod modelu domu (domy ze hry mají komín na hřebeni)."""
        ox, oz = ORIGIN
        spots = []
        for z in range(oz - 110, oz + 102):
            row = self.rows[z]
            for x in range(ox - 40, ox + 141):
                if row[x] not in HOUSES:
                    continue
                c = tile(x - ox, z - oz)
                best = None
                for i in range(-6, 7):
                    for j in range(-6, 7):
                        p = self.probe.z(c.x + i * 0.27, c.y + j * 0.27)
                        if best is None or p > best.z:
                            best = V((c.x + i * 0.27, c.y + j * 0.27, p))
                if best is not None and best.z > 52.5:
                    spots.append(best + V((0, 0, 0.15)))
        return spots

    def order_lights(self, origin, reverse: bool = False) -> list[Light]:
        """Světla podle vzdálenosti od bodu (s drobným rozptylem, aby to nebyla dokonalá vlna)."""
        origin = V(origin)
        for i, light in enumerate(self.lights):
            light.order = (light.at - origin).xy.length + rand(i, 77) * 5.0
        return sorted(self.lights, key=lambda l: l.order, reverse=reverse)

    def all(self, w: float) -> None:
        for light in self.lights:
            light.set(w)

    def life(self, t: float, smoke: float = 1.0) -> None:
        self.smoke.strength = smoke
        self.smoke.update(t)


class Prologue:
    """Věž mistryně Ady (prolog): herní místo, stromy z mapy a les za jejím okrajem."""

    def __init__(self, st: kit.Stage, offset=PROLOGUE_OFFSET) -> None:
        self.place = place = Location(st, "prologue", offset=offset, light=False)
        self.offset = V(offset)
        probe = Probe(st, place.objects)
        rows = _read_map("prologue.txt")
        rows = [r for r in rows if r]
        width, height = max(len(r) for r in rows), len(rows)
        self.trees = plant(st, rows, lambda x, z: self.offset + tile(x, z), probe, (0, 0, width, height),
                           origin=(0, 0), wind=0.8)
        # les za okrajem mapy (ve hře ho tvoří herní okraj ze stromů a mlha) a vzdálené kopce
        extra = []
        center = self.offset + V((width / 2, -height / 2, 0))
        for i in range(260):
            a = rand(i, 61) * math.tau
            r = 17 + rand(i, 62) ** 0.7 * 48
            p = center + V((math.cos(a) * r * 1.15, math.sin(a) * r, 0))
            if -1 < p.x - self.offset.x < width + 1 and -height - 1 < p.y - self.offset.y < 1:
                continue
            kind = ("tree_%d", "conifer_%d", "tree_%d", "autumn_tree_%d")[int(rand(i, 63) * 4) % 4] % (i % 3)
            size = 0.8 + rand(i, 64) * 0.6
            extra.append(st.model(kind, (p.x, p.y, 0.0), rot=rand(i, 65) * 360, scale=size))
        st.wind(extra, 0.6)
        self.trees += extra
        for i, (name, a, r, s) in enumerate((("far_hills_0", 20, 170, 3.0), ("far_mountain_1", 75, 230, 3.4),
                                             ("far_hills_1", 140, 180, 3.0), ("far_mountain_0", 200, 240, 3.6),
                                             ("far_hills_0", 250, 175, 3.2), ("far_mountain_2", 310, 235, 3.4))):
            p = center + V((math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, -1.0))
            st.model(name, tuple(p), rot=a + 90, scale=s)


# ---- světlo a nálada ----------------------------------------------------------------------------
#: Slunce ve hře svítí od jihozápadu (village.json: sun.from = (-0.63, -0.567, 0.53)).
SUN_AZIMUTH = math.degrees(math.atan2(-0.567, -0.63))


def golden(st: kit.Stage, height: float = 14.0, warmth: float = 0.0) -> None:
    """Zlatá hodinka: nízké teplé slunce od jihozápadu, fialové stíny, oranžový opar u obzoru."""
    st.sun(SUN_AZIMUTH, height, kit.mix("peach", "orange", 0.25 + 0.4 * warmth), 1.05,
           kit.mix((0.36, 0.30, 0.44), (0.30, 0.22, 0.36), warmth))
    st.rimlight(SUN_AZIMUTH, max(4.0, height - 4), kit.mix("amber", "orange", warmth), 0.35)
    st.sky(kit.mix("peach", "salmon", 0.3 + 0.5 * warmth), kit.mix("sky", "denim", 0.4 + 0.4 * warmth),
           kit.mix("tan", "salmon", 0.4 * warmth))
    st.fog(0.8, 25.0, 260.0, kit.mix("tan", "salmon", 0.35 + 0.4 * warmth))
    st.grade((1.0, 0.95, 0.88))
    st.backlight(150.0, "amber", 0.8, 3.0)


def dusk(st: kit.Stage, w: float) -> None:
    """Po západu slunce (w = 0) až do modré noci (w = 1): žádné přímé slunce, světlo dělají lampy."""
    st.sun(SUN_AZIMUTH, -8.0, "salmon", 0.0, kit.mix((0.30, 0.22, 0.38), (0.07, 0.08, 0.17), w))
    st.rimlight(SUN_AZIMUTH + 180, 30.0, "ice", 0.0)
    st.sky(kit.mix("salmon", "navy", 0.25 + 0.75 * w), kit.mix("denim", "black", 0.2 + 0.7 * w),
           kit.mix("dusk", "abyss", w))
    st.fog(0.85, 30.0, 300.0, kit.mix("dusk", "abyss", 0.35 + 0.6 * w))
    st.grade(kit.mix((1.0, 0.9, 0.95), (0.75, 0.82, 1.0), w))
    st.backlight(90.0, "ice", 0.4 * (1 - w), 2.0)


def dawn(st: kit.Stage, w: float = 0.0) -> None:
    """Svítání u věže: nízké broskvové slunce, chladné stíny, ranní opar. w 0 → 1 = rozednívá se."""
    st.sun(SUN_AZIMUTH, 9.0 + 8 * w, kit.mix("salmon", "peach", 0.5 + 0.5 * w), 1.0,
           kit.mix((0.24, 0.24, 0.40), (0.36, 0.34, 0.46), w))
    st.rimlight(SUN_AZIMUTH, 10.0, "peach", 0.4)
    st.sky(kit.mix("salmon", "peach", w), kit.mix("navy", "sky", 0.35 + 0.5 * w), kit.mix("dusk", "mist", w))
    st.fog(0.85, 10.0, 90.0, kit.mix("dusk", "peach", 0.4 + 0.4 * w))
    st.grade(kit.mix((0.85, 0.85, 1.0), (1.0, 0.96, 0.92), w))
    st.backlight(150.0, "peach", 0.8, 3.0)


# ---- společná trasa kamery: po řece pod obloukem mostu a vzhůru nad krajinu ----------------------------
def river_flight(u: float, height: float = 70.0) -> tuple[Vector, Vector, float]:
    """Kamera nad hladinou proti... po proudu: u 0 → 0.45 nízko nad vodou až pod oblouk, 0.45 → 1 vzhůru.

    Vrací (poloha, kam se dívá, zorný úhel). Oblouk mostu je v u = 0.42; vesnice leží na jih-jihozápad.
    """
    start = ARCH - RIVER_DIR * 13.0                 # na sever od mostu
    beyond = ARCH + RIVER_DIR * 11.0
    village = V((16.0, -14.0))
    low = WATER + 0.34
    if u <= 0.42:
        w = u / 0.42
        p2 = start.lerp(ARCH, w)
        z = low + 0.25 * (1 - w) ** 2
        look = p2 + RIVER_DIR * 6.0
        return V((p2.x, p2.y, z)), V((look.x, look.y, low + 0.05)), 62.0
    w = (u - 0.42) / 0.58
    climb = w * w * (3 - 2 * w)
    p2 = ARCH.lerp(beyond, min(1.0, w * 1.6)) + (village - beyond) * 0.32 * climb
    lift = clamp((w - 0.1) / 0.9)
    z = low + (height - low) * (lift ** 1.7) * (0.6 + 0.4 * climb)
    ahead = p2 + RIVER_DIR * 8.0
    look2 = ahead.lerp(village, clamp(w * 1.3) ** 1.2)
    look_z = low + (54.0 - low) * climb
    return V((p2.x, p2.y, z)), V((look2.x, look2.y, look_z)), 62.0 - 10.0 * climb

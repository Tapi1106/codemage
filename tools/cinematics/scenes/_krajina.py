"""Průlet otevřeným světem: krajina mezi vesnicí a městem z mapy hry, bez jediného střihu.

Svět hry je jedna mapa (game/data/maps/world.*) a filmové souřadnice vesnice platí pro celou: x = sloupec − 242,
y = 1309 − řádek. Podrobné kusy (film.world.Location, vyvezené z Godotu) leží podél trasy kamery a staví se, až když
je potřebuje kreslený snímek; za kamerou zase zmizí, aby se film vešel do paměti. Zbytek světa až k obzoru dělá Far:
hrubý terén a jednoduché hranaté stromy ze stejné mapy (stejné výšky, barvy i místa stromů).

  land = Land(st, [Piece("village", (20, 27), 120, 0, 33), Piece("city", (85, 195), 95, 44, 110, CITY)])
  frame(): land.update(t)          # před kamerou; kusy, které t nepotřebuje, nejsou v paměti
  ground(x, y)                     # výška země kdekoliv ve světě, bez paprsků a bez načtených kusů
"""
from __future__ import annotations

import math
from functools import lru_cache

import bpy
import numpy as np
from mathutils import Vector

from film import fx, kit
from film.timeline import clamp
from film.world import Location

V = Vector
#: Roh sektoru vesnice v mapě světa; sektor města je od něj posunutý o CITY.
ORIGIN = (242, 1309)
CITY = (18.0, 933.0, 0.0)
#: Kam až sahá krajina v dálce (filmové x0, y0, x1, y1), krok sítě a jak hluboko se schová pod podrobný kus.
FAR_BOX, FAR_STEP, SINK = (-240, -330, 640, 1240), 4, 5.0
TREES = {"Y": 0, "T": 1, "A": 2}
#: Sklo oken a luceren v modelech (lineární barvy z glTF).
WINDOW_GLASS = ((0.62, 0.34, 0.14),)
#: Rozsvícená okna domů ve městech (tools/art/kingdom_models.py, klíč window) – ve hře jen žlutá barva; zhasnutá budou mít barvu skla.
CITY_GLASS = ((0.888, 0.552, 0.150), (0.807, 0.546, 0.144), (0.913, 0.645, 0.195))
LANTERN_GLASS = ((1.0, 0.64, 0.11), (0.64, 0.41, 0.07))
#: Políčka, kde žlutá barva není sklo: pole, záhony, seno a okolí.
FIELDS = "\uE1AA\uE1AB\uE1AC\uE19A\uE199\uE1AFy.,*d_"


# ---- mapa světa -----------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def heights() -> np.ndarray:
    raw = (kit.GAME / "data" / "maps" / "world.heights").read_bytes()
    w, h = int.from_bytes(raw[4:6], "little"), int.from_bytes(raw[6:8], "little")
    return np.frombuffer(raw[8:8 + w * h * 2], "<i2").reshape(h, w).astype(np.float32) / 100.0


@lru_cache(maxsize=1)
def tiles() -> np.ndarray:
    """Znaky mapy světa jako čísla (kódy znaků), [řádek, sloupec]."""
    text = (kit.GAME / "data" / "maps" / "world.txt").read_text(encoding="utf-8").replace("\r", "").rstrip("\n")
    rows = text.split("\n")
    return np.array([[ord(c) for c in row] for row in rows], np.uint16)


def whole_panes(me, pick: np.ndarray, at: np.ndarray) -> np.ndarray:
    """Střed celé tabule místo středu trojúhelníku: plošky se společným rohem dostanou stejné místo, a tak zhasnou najednou."""
    spots = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", spots)
    spots = np.round(spots.reshape(-1, 3) * 50).astype(np.int64)
    root = list(range(len(pick)))

    def find(k: int) -> int:
        while root[k] != k:
            root[k] = root[root[k]]
            k = root[k]
        return k

    seen: dict = {}
    for k, face in enumerate(pick):
        for v in me.polygons[int(face)].vertices:
            other = seen.setdefault(tuple(spots[v]), k)
            root[find(k)] = find(other)
    _, group = np.unique([find(k) for k in range(len(pick))], return_inverse=True)
    count = np.bincount(group)
    return np.stack([np.bincount(group, at[:, i])[group] / count[group] for i in range(3)], 1).astype(np.float32)


def ground(x: float, y: float) -> float:
    """Výška země (u řeky hladiny) v místě filmu."""
    grid = heights()
    u, v = x + ORIGIN[0], ORIGIN[1] - y
    i, j = int(clamp(math.floor(u), 0, grid.shape[1] - 2)), int(clamp(math.floor(v), 0, grid.shape[0] - 2))
    a, b = clamp(u - i), clamp(v - j)
    top = grid[j, i] * (1 - a) + grid[j, i + 1] * a
    low = grid[j + 1, i] * (1 - a) + grid[j + 1, i + 1] * a
    return float(top * (1 - b) + low * b)


def spot(x: float, y: float, up: float = 0.0) -> Vector:
    return V((x, y, ground(x, y) + up))


# ---- krajina v dálce --------------------------------------------------------------------------------------
class Far:
    """Hrubý terén světa a hranaté stromy až k obzoru. Pod načtenými kusy se terén zanoří a stromy nestojí."""

    def __init__(self, st: kit.Stage, box=FAR_BOX, step: int = FAR_STEP) -> None:
        self.st = st
        x0, y0, x1, y1 = box
        self.xs, self.ys = np.arange(x0, x1 + 1, step), np.arange(y0, y1 + 1, step)
        grid = heights()
        cols = np.clip(self.xs + ORIGIN[0], 0, grid.shape[1] - 1)
        rows = np.clip(ORIGIN[1] - self.ys, 0, grid.shape[0] - 1)
        self.z = grid[np.ix_(rows, cols)].copy()
        nx, ny = len(self.xs), len(self.ys)
        gx, gy = np.meshgrid(self.xs, self.ys)
        self.points = np.stack([gx, gy, self.z], axis=-1).reshape(-1, 3).astype(np.float32)
        a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None, :]).ravel()
        faces = np.stack([a, a + 1, a + nx + 1, a + nx], axis=1)
        self.mesh = _mesh("far_land", self.points, faces)
        color = self._colors(rows, cols, step)
        _corner_colors(self.mesh, np.repeat(color, 4, axis=0))
        self.land = st.add("far_land", self.mesh, st.toon, shadow=False)
        self.woods = None
        char = tiles()
        lo, hi = max(0, ORIGIN[1] - y1), min(char.shape[0], ORIGIN[1] - y0)
        left, right = max(0, x0 + ORIGIN[0]), min(char.shape[1], x1 + ORIGIN[0])
        part = char[lo:hi, left:right]
        where = [np.argwhere(part == ord(c)) for c in TREES]
        self.kind = np.concatenate([np.full(len(w), k) for w, k in zip(where, TREES.values())])
        cells = np.concatenate(where)
        row, col = cells[:, 0] + lo, cells[:, 1] + left
        self.trees = np.stack([col - ORIGIN[0] + 0.5, ORIGIN[1] - row - 0.5, grid[row, col] - 0.15], 1).astype(np.float32)
        self.seed = (col * 31 + row * 17) % 1009

    def _colors(self, rows, cols, step: int) -> np.ndarray:
        """Barva každé plošky: průměr políček mapy světa, která přikrývá."""
        image = bpy.data.images.load(str(kit.GAME / "data" / "maps" / "world_map.png"))
        w, h = image.size
        pixels = np.empty(w * h * 4, np.float32)
        image.pixels.foreach_get(pixels)
        bpy.data.images.remove(image)
        pixels = pixels.reshape(h, w, 4)[::-1, :, :3]                       # řádek 0 = sever, sRGB 0..1
        total = 0.0
        for dj in range(0, step, 2):
            for di in range(0, step, 2):
                total = total + pixels[np.clip(rows[:-1] - 1 - dj, 0, h - 1)][:, np.clip(cols[:-1] + di, 0, w - 1)]
        srgb = total / (len(range(0, step, 2)) ** 2)
        color = np.ones((srgb.shape[0] * srgb.shape[1], 4), np.float32)
        color[:, :3] = fx._linear(srgb.reshape(-1, 3))
        return color

    def hide_under(self, covers) -> None:
        """covers = množiny políček 8 × 8 m, na kterých stojí načtené podrobné kusy."""
        taken = set().union(*covers) if covers else set()
        points = self.points.copy()
        if taken:
            cell = np.floor(points[:, :2] / 8.0).astype(int)
            inside = np.array([(i, j) in taken for i, j in map(tuple, cell)])
            # jen vnitřek: krajní řada políček zůstane, aby mezi kusem a dálkou nebyla díra
            grid = inside.reshape(len(self.ys), len(self.xs))
            inner = grid.copy()
            for axis, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
                inner &= np.roll(grid, by, axis)
            points[inner.ravel(), 2] -= SINK
            points[(grid & ~inner).ravel(), 2] -= 0.4
        self.mesh.vertices.foreach_set("co", points.ravel())
        self.mesh.update()
        cell = np.floor(self.trees[:, :2] / 8.0).astype(int)
        free = np.array([(i, j) not in taken for i, j in map(tuple, cell)]) if taken else np.ones(len(cell), bool)
        self._plant(free)

    def _plant(self, free) -> None:
        if self.woods is not None:
            old = self.woods.data
            bpy.data.objects.remove(self.woods)
            bpy.data.meshes.remove(old)
        at, kind, seed = self.trees[free], self.kind[free], self.seed[free]
        points, faces, colors, base = [], [], [], 0
        for k, (shape, quads, tones) in enumerate(_TREE_SHAPES):
            own = np.flatnonzero(kind == k)
            if not len(own):
                continue
            size = (0.8 + (seed[own] % 7) * 0.06)[:, None, None]
            turn = (seed[own] % 4) * 0.4
            c, s = np.cos(turn), np.sin(turn)
            body = shape[None] * size
            x = body[:, :, 0] * c[:, None] - body[:, :, 1] * s[:, None]
            y = body[:, :, 0] * s[:, None] + body[:, :, 1] * c[:, None]
            points.append((np.stack([x, y, body[:, :, 2]], -1) + at[own][:, None, :]).reshape(-1, 3))
            faces.append((quads[None] + base + (np.arange(len(own)) * len(shape))[:, None, None]).reshape(-1, 4))
            tone = tones[None] * (0.86 + 0.28 * ((seed[own] * 7 % 11) / 10.0))[:, None, None]
            colors.append(np.repeat(tone.reshape(-1, 3), 4, axis=0))
            base += len(own) * len(shape)
        mesh = _mesh("far_woods", np.concatenate(points).astype(np.float32), np.concatenate(faces))
        rgba = np.ones((len(mesh.loops), 4), np.float32)
        rgba[:, :3] = np.concatenate(colors)
        _corner_colors(mesh, rgba)
        self.woods = self.st.add("far_woods", mesh, self.st.toon, shadow=False)


def _mesh(name: str, points: np.ndarray, faces: np.ndarray):
    """Síť ze čtyřúhelníků rovnou z polí (statisíce plošek přes from_pydata trvají desítky vteřin)."""
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", np.asarray(points, np.float32).ravel())
    mesh.loops.add(len(faces) * 4)
    mesh.loops.foreach_set("vertex_index", np.asarray(faces, np.int32).ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(len(faces), dtype=np.int32) * 4)
    mesh.update(calc_edges=True)
    return mesh


def _corner_colors(mesh, rgba: np.ndarray) -> None:
    mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER").data.foreach_set("color", rgba.astype(np.float32).ravel())


def _tier(low: float, high: float, wide: float, top: float):
    """Komolý jehlan bez dna: 8 vrcholů, 5 stěn."""
    points = [(sx * wide, sy * wide, low) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    points += [(sx * top, sy * top, high) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return points, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]


def _shape(tiers, colors):
    points, faces, tones = [], [], []
    for (low, high, wide, top), color in zip(tiers, colors):
        p, f = _tier(low, high, wide, top)
        faces += [tuple(i + len(points) for i in quad) for quad in f]
        points += p
        tones += [color] * 5
    return np.array(points, np.float32), np.array(faces, np.int32), np.array(tones, np.float32)


#: Barvy korun jsou z modelů hry (conifer, tree, autumn_tree); tvar je jen silueta do dálky.
_TREE_SHAPES = [
    _shape(((0.3, 1.5, 0.75, 0.42), (1.3, 2.7, 0.55, 0.06)), ((0.016, 0.045, 0.03), (0.022, 0.06, 0.036))),
    _shape(((0.0, 0.8, 0.12, 0.12), (0.7, 2.1, 0.8, 0.62)), ((0.05, 0.03, 0.017), (0.062, 0.088, 0.016))),
    _shape(((0.0, 0.8, 0.12, 0.12), (0.7, 2.0, 0.75, 0.58)), ((0.05, 0.03, 0.017), (0.20, 0.062, 0.018))),
]


# ---- podrobné kusy ------------------------------------------------------------------------------------------
class Piece:
    """Jedno vyvezené místo na trase: od které do které vteřiny filmu může být vidět."""

    def __init__(self, name: str, spot, radius: int, start: float, end: float, offset=(0.0, 0.0, 0.0)) -> None:
        self.name, self.spot, self.radius, self.start, self.end, self.offset = name, spot, radius, start, end, offset
        self.place, self.cover, self.glass, self.extra = None, set(), None, []

    def build(self, st: kit.Stage, land: "Land") -> None:
        self.place = place = Location(st, self.name, self.spot, self.radius, light=False, lamps=False, offset=self.offset)
        bpy.context.view_layer.update()
        cells = [np.floor(_points(o)[::7, :2] / 8.0).astype(int) for o in place.objects
                 if o.type == "MESH" and o.name.startswith("FILMWORLD")]
        self.cover = {tuple(c) for c in np.unique(np.concatenate(cells), axis=0)} if cells else set()
        self.glass = land.lights.dress(self)

    def remove(self) -> None:
        for obj in [*self.place.objects, *self.place.flora.objects.values(), *self.extra]:
            data = obj.data
            bpy.data.objects.remove(obj)
            if isinstance(data, bpy.types.Mesh) and not data.users:
                bpy.data.meshes.remove(data)
        self.place, self.glass, self.extra = None, None, []


def _points(obj) -> np.ndarray:
    co = np.empty(len(obj.data.vertices) * 3, np.float32)
    obj.data.vertices.foreach_get("co", co)
    matrix = np.array(obj.matrix_world, np.float32)
    return co.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3]


class Lights:
    """Všechna okna a lucerny světa: jeden materiál, který svítí podle pořadí, a měkké záře kolem nich.

    lit    – podíl oken, která svítí (0..1; lucerny svítí všechny, když je lit > 0),
    front  – vlna zhasínání: jak daleko od center už je tma (m); None nebo záporné = nic nehasne."""

    def __init__(self, st: kit.Stage, center=(103.0, 736.0), halos: int = 900) -> None:
        self.st, self.center, self.lit, self.front, self.level = st, np.array(center, np.float32), 0.0, -99.0, 1.0
        self.mat = self._material()
        self.soft = fx.Soft(st, halos, shape="glow", blend="add", manual=True, near=0.5, max_screen=0.5, name="halos")
        st.tickers.remove(self.soft)
        self.count, self.groups = halos, {}

    def _material(self):
        mat = kit._new_material("FilmGlassWorld")
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        albedo = nodes.new("ShaderNodeAttribute")
        albedo.attribute_name = "Color"
        lit = kit._lit(mat, albedo.outputs["Color"])
        info = nodes.new("ShaderNodeAttribute")
        info.attribute_name = "lamp"                       # x = náhoda okna, y = pořadí zhasínání (m), z = lucerna
        split = nodes.new("ShaderNodeSeparateXYZ")
        links.new(info.outputs["Vector"], split.inputs[0])
        for name, value in (("share", 0.0), ("front", -99.0), ("level", 1.0)):
            node = nodes.new("ShaderNodeValue")
            node.name, node.outputs[0].default_value = name, value
        share = kit._math(nodes, links, "ADD", nodes["share"].outputs[0], split.outputs["Z"])
        on = kit._math(nodes, links, "LESS_THAN", split.outputs["X"], share)
        left = kit._math(nodes, links, "MULTIPLY", kit._math(nodes, links, "SUBTRACT", split.outputs["Y"],
                                                              nodes["front"].outputs[0]), 0.5, clamp=True)
        on = kit._math(nodes, links, "MULTIPLY", on, left)
        on = kit._math(nodes, links, "MULTIPLY", on, nodes["level"].outputs[0])
        hot = nodes.new("ShaderNodeRGB")
        hot.outputs[0].default_value = (1.75, 1.12, 0.46, 1)
        mix = nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        links.new(on, mix.inputs["Factor"])
        links.new(lit, mix.inputs["A"])
        links.new(hot.outputs[0], mix.inputs["B"])
        kit._finish(mat, mix.outputs["Result"])
        return mat

    def dress(self, piece: Piece) -> np.ndarray:
        """Najde sklo v kusu světa, dá mu společný materiál a vrátí shluky: poloha, náhoda, pořadí, lucerna."""
        found = []
        for obj in piece.place.objects:
            if obj.type != "MESH" or not obj.name.startswith("FILMWORLD"):
                continue
            me = obj.data
            polys = len(me.polygons)
            starts = np.empty(polys, np.int32)
            me.polygons.foreach_get("loop_start", starts)
            attr = me.color_attributes.get("Color")
            values = np.empty(len(attr.data) * 4, np.float32)
            attr.data.foreach_get("color", values)
            values = values.reshape(-1, 4)[:, :3]
            if attr.domain == "POINT":
                loops = np.empty(len(me.loops), np.int32)
                me.loops.foreach_get("vertex_index", loops)
                face = values[loops[starts]]
            else:
                face = values[starts]
            window = np.zeros(polys, bool)
            lantern = np.zeros(polys, bool)
            for c in WINDOW_GLASS:
                window |= np.all(np.abs(face - np.array(c)) < 0.025, axis=1)
            city = np.zeros(polys, bool)
            for c in CITY_GLASS:
                city |= np.all(np.abs(face - np.array(c)) < 0.012, axis=1)
            window |= city
            if city.any():
                totals = np.empty(polys, np.int32)
                me.polygons.foreach_get("loop_total", totals)
                spots = np.repeat(city, totals)
                if attr.domain == "POINT":
                    spots = np.unique(loops[spots])
                values[spots] = np.array(kit.col("denim")[:3], np.float32) * 0.55
                attr.data.foreach_set("color", np.concatenate([values, np.ones((len(values), 1), np.float32)], 1).ravel())
            for c in LANTERN_GLASS:
                lantern |= np.all(np.abs(face - np.array(c)) < 0.025, axis=1)
            pick = np.flatnonzero(window | lantern)
            if not len(pick):
                continue
            centers = np.empty(polys * 3, np.float32)
            me.polygons.foreach_get("center", centers)
            matrix = np.array(obj.matrix_world, np.float32)
            at = centers.reshape(-1, 3)[pick] @ matrix[:3, :3].T + matrix[:3, 3]
            grown = np.isin(tiles()[np.clip((ORIGIN[1] - at[:, 1]).astype(int), 0, tiles().shape[0] - 1),
                                    np.clip((at[:, 0] + ORIGIN[0]).astype(int), 0, tiles().shape[1] - 1)],
                            [ord(c) for c in FIELDS])        # klasy a seno mají stejnou žlutou jako sklo lucerny
            pick, at = pick[~grown], at[~grown]
            at = whole_panes(me, pick, at)
            cell = np.round(at / np.where(lantern[pick], 0.8, 1.4)[:, None]).astype(np.int64)
            key = cell[:, 0] * 73856093 ^ cell[:, 1] * 19349663 ^ cell[:, 2] * 83492791
            chance = ((key * 2654435761) % 10007) / 10007.0
            order = np.linalg.norm(at[:, :2] - self.center, axis=1) + 9.0 * (((key * 97) % 1013) / 1013.0)
            info = np.zeros((polys, 3), np.float32)
            info[:, 0] = 2.0
            info[pick] = np.stack([chance, order, lantern[pick].astype(np.float32)], 1)
            me.attributes.new("lamp", "FLOAT_VECTOR", "FACE").data.foreach_set("vector", info.ravel())
            me.materials.append(self.mat)
            slot = np.zeros(polys, np.int32)
            slot[pick] = len(me.materials) - 1
            me.polygons.foreach_set("material_index", slot)
            me.update()
            _, first = np.unique(key, return_index=True)
            found.append(np.concatenate([at[first], chance[first, None], order[first, None],
                                         lantern[pick][first, None]], 1))
        return np.concatenate(found).astype(np.float32) if found else np.zeros((0, 6), np.float32)

    def update(self, pieces) -> None:
        nodes = self.mat.node_tree.nodes
        nodes["share"].outputs[0].default_value = self.lit
        nodes["front"].outputs[0].default_value = self.front
        nodes["level"].outputs[0].default_value = self.level
        lamps = [p.glass for p in pieces if p.glass is not None and len(p.glass)]
        cam = np.array(tuple(self.st.cam.matrix_world.translation), np.float32)
        at, size, color = np.zeros((self.count, 3), np.float32), np.zeros(self.count, np.float32), np.zeros((self.count, 4), np.float32)
        if lamps and self.lit > 0.0 and self.level > 0.0:
            all_ = np.concatenate(lamps)
            on = (all_[:, 3] < self.lit + all_[:, 5]) * np.clip((all_[:, 4] - self.front) * 0.5, 0, 1) * self.level
            all_, on = all_[on > 0.01], on[on > 0.01]
            near = np.argsort(np.linalg.norm(all_[:, :3] - cam, axis=1))[:self.count]
            n = len(near)
            at[:n], lantern = all_[near, :3], all_[near, 5]
            size[:n] = 0.55 + 0.5 * lantern
            color[:n, :3] = np.array(kit.col("amber")[:3], np.float32)
            color[:n, 3] = on[near] * (0.22 + 0.3 * lantern)
        self.soft.show(at, size, color)
        self.soft.draw(self.st)


class Land:
    """Celá krajina filmu: podrobné kusy podle času a dálka kolem nich."""

    def __init__(self, st: kit.Stage, pieces, center=(103.0, 736.0)) -> None:
        self.st, self.pieces = st, list(pieces)
        self.far, self.lights, self._shown = None, Lights(st, center), None

    @property
    def loaded(self) -> list:
        return [p for p in self.pieces if p.place is not None]

    def update(self, t: float) -> None:
        """Připraví kusy pro snímek v čase t. Snímky, které se nekreslí, nic nestaví (póza postav svět nepotřebuje)."""
        if not self.st.drawn(t):
            return
        want = [p for p in self.pieces if p.start <= t < p.end]
        if self.far is None:
            self.far = Far(self.st)
        for piece in self.loaded:
            if piece not in want:
                piece.remove()
        for piece in want:
            if piece.place is None:
                piece.build(self.st, self)
        if self._shown != want:
            self._shown = want
            self.far.hide_under([p.cover for p in want])

    def shine(self) -> None:
        """Okna a záře; volá se až po postavení kamery."""
        self.lights.update(self.loaded)


# ---- dráha kamery ---------------------------------------------------------------------------------------------
class Track:
    """Hladká dráha: body v čase [(t, (x, y, z)), …] proloží křivka a zaoblí ji klouzavý průměr (soft vteřin),
    takže se rychlost ani směr nikde nezlomí. Mezi body prochází těsně kolem, ne přesně skrz."""

    RATE = 96

    def __init__(self, keys, soft: float = 0.45) -> None:
        times = np.array([k[0] for k in keys], float)
        values = np.array([tuple(k[1]) if hasattr(k[1], "__len__") else (k[1],) for k in keys], float)
        self.start = times[0]
        grid = np.arange(times[0], times[-1] + 1e-6, 1.0 / self.RATE)
        slopes = np.zeros_like(values)
        if len(times) > 2:
            gap = np.diff(times)[:, None]
            secant = np.diff(values, axis=0) / gap
            slopes[1:-1] = (secant[:-1] * gap[1:] + secant[1:] * gap[:-1]) / (gap[1:] + gap[:-1])
            slopes[0], slopes[-1] = secant[0], secant[-1]
        i = np.clip(np.searchsorted(times, grid, side="right") - 1, 0, len(times) - 2)
        span = (times[i + 1] - times[i])[:, None]
        x = (grid - times[i])[:, None] / span
        line = ((2 * x ** 3 - 3 * x ** 2 + 1) * values[i] + (x ** 3 - 2 * x ** 2 + x) * span * slopes[i]
                + (-2 * x ** 3 + 3 * x ** 2) * values[i + 1] + (x ** 3 - x ** 2) * span * slopes[i + 1])
        reach = int(soft * 3 * self.RATE)
        if reach > 1:
            weight = np.exp(-0.5 * (np.arange(-reach, reach + 1) / (soft * self.RATE)) ** 2)
            weight /= weight.sum()
            # za konci pokračuje přímka, aby zaoblení koncové body nestáhlo dovnitř
            head = line[0] + (line[0] - line[1]) * np.arange(reach, 0, -1)[:, None]
            tail = line[-1] + (line[-1] - line[-2]) * np.arange(1, reach + 1)[:, None]
            full = np.concatenate([head, line, tail])
            line = np.stack([np.convolve(full[:, c], weight, "valid") for c in range(full.shape[1])], 1)
        self.line = line

    def __call__(self, t: float):
        x = clamp((t - self.start) * self.RATE, 0, len(self.line) - 1)
        i = min(int(x), len(self.line) - 2)
        p = self.line[i] + (self.line[i + 1] - self.line[i]) * (x - i)
        return V(p) if len(p) == 3 else float(p[0])


class Route:
    """Trasa letu: kontrolní body s výškou nad zemí a rychlostí. Časy si spočítá sama z délky dráhy.

    Bod je (x, y, výška nad zemí, rychlost m/s[, {"look": (x, y, výška nad zemí), "name": "brána"}]). Kam bod sám
    neurčí, tam se kamera dívá dopředu po dráze a tím víc dolů, čím výš letí. route.at["brána"] = čas průletu bodem."""

    def __init__(self, points, start: float, ahead: float = 1.1, soft: float = 0.4) -> None:
        self.at, keys, t, last = {}, [], start, None
        extra = []
        for x, y, up, speed, *more in points:
            more = more[0] if more else {}
            here = V((x, y, ground(x, y) + up))
            if last is not None:
                t += (here - last[0]).length / max(0.05, (speed + last[1]) / 2)
            if "name" in more:
                self.at[more["name"]] = t
            keys.append((t, tuple(here)))
            extra.append((up, more))
            last = (here, speed)
        self.start, self.end, self.keys = start, t, keys
        self.pos = Track(keys, soft)
        looks = []
        for (time, here), (up, more) in zip(keys, extra):
            if "look" in more:
                x, y, high = more["look"]
                looks.append((time, (x, y, ground(x, y) + high)))
                continue
            there = self.ahead(time, more.get("ahead", ahead))
            gap = V((there.x - here[0], there.y - here[1]))
            down = math.radians(min(more.get("down", 13.0), 2.0 + 0.55 * up))
            looks.append((time, (there.x, there.y, here[2] - gap.length * math.tan(down))))
        self.look = Track(looks, soft)

    def ahead(self, t: float, by: float) -> Vector:
        """Bod dráhy o by vteřin dál; za koncem pokračuje stejným směrem."""
        if t + by <= self.end:
            return self.pos(t + by)
        a, b = self.pos(self.end - 0.1), self.pos(self.end)
        return b + (b - a) * ((t + by - self.end) / 0.1)

    def bank(self, t: float, most: float = 9.0) -> float:
        """Náklon do zatáčky ve stupních: jako dron, podle bočního zrychlení."""
        d = 0.35
        a, b, c = self.pos(t - d), self.pos(t), self.pos(t + d)
        v, w = (b - a).xy / d, (c - b).xy / d
        speed = (v.length + w.length) / 2
        if speed < 0.2:
            return 0.0
        side = (v.x * w.y - v.y * w.x) / (speed * d)               # + = zatáčí doleva
        return -most * math.tanh(side / 9.0)

"""Hranaté mraky a 3D logo CodeMage ze stejných pixelů jako písmo hry.

Písmena vycházejí z předlohy herního písma (tools/art/font.py): každý pixel je zlatý kvádr s černou linkou kolem celého
nápisu. Nápis se umí složit z jisker: každá kostka přiletí jako světlo (Logo.update s časy příletu) a na místě ztuhne.
"""
from __future__ import annotations

import ast
import math

import bpy
import numpy as np
from mathutils import Vector

from film import creature, fx, kit
from film.timeline import clamp, rand
from scenes._krajina import _corner_colors, _mesh

V = Vector
_CUBE = np.array([(x, y, z) for z in (-.5, .5) for y in (-.5, .5) for x in (-.5, .5)], np.float32)
#: Stěny krychle: dole, nahoře, vpředu (−y), vzadu, vlevo, vpravo; pořadí vrcholů míří ven.
_SIDES = np.array([(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], np.int32)


def glyphs(text: str) -> dict:
    """Předlohy písmen textu ze zdroje písma hry (bez importu, Blender nemá Pillow)."""
    source = (kit.ROOT / "tools" / "art" / "font.py").read_text(encoding="utf-8")
    for node in ast.parse(source).body:
        if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "G":
            return {k.value: ast.literal_eval(v) for k, v in zip(node.value.keys, node.value.values)
                    if isinstance(k, ast.Constant) and k.value in text}
    raise RuntimeError("V tools/art/font.py chybí předlohy písmen (G).")


def _boxes(points: np.ndarray, sizes: np.ndarray):
    """Kvádry na místech points (N×3) o velikostech sizes (N×3): vrcholy a stěny."""
    n = len(points)
    verts = (_CUBE[None] * sizes[:, None, :] + points[:, None, :]).reshape(-1, 3)
    faces = (_SIDES[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4)
    return verts.astype(np.float32), faces


class Logo:
    """Nápis CodeMage. at = střed nápisu, čelo míří k −y (ke kameře, která se dívá na sever)."""

    def __init__(self, st: kit.Stage, at, cell: float = 0.62, depth: float = 1.5, text: str = "CodeMage", line: float = 0.17) -> None:
        self.st, self.at, self.cell = st, V(at), cell
        shapes = glyphs(text)
        cells, left = [], 0
        for index, letter in enumerate(text):
            for row, bits in enumerate(shapes[letter]):
                cells += [(left + col, 6 - row, index) for col, bit in enumerate(bits) if bit == "#"]
            left += max(len(bits) for bits in shapes[letter]) + 1
        grid = np.array(cells, np.float32)
        self.width = (left - 1) * cell
        self.letter = grid[:, 2].astype(int)
        self.home = np.stack([(grid[:, 0] + 0.5) * cell - self.width / 2, np.zeros(len(grid)),
                              (grid[:, 1] - 3.0) * cell], 1).astype(np.float32)
        self.count = len(self.home)
        have = {(int(x), int(y)) for x, y, _ in cells}
        size = np.tile(np.array((cell * 1.002, depth, cell * 1.002), np.float32), (self.count, 1))
        self.size, self.hull = size, size + 2 * line
        verts, faces = _boxes(self.home, size)
        self.mesh = _mesh("logo", verts, faces)
        self.colors = np.ones((self.count, 6, 4), np.float32)
        gold = np.array([kit.col(c)[:3] for c in ("orange", "amber", "yellow", "cream")], np.float32)
        for i, (x, y, _) in enumerate(cells):
            level = clamp((y + 2) / 8.5) * (len(gold) - 1.001)
            low = int(level)
            front = gold[low] + (gold[low + 1] - gold[low]) * (level - low)
            if (x, y + 1) not in have:
                front = front * 0.35 + gold[3] * 0.75                 # světlá horní hrana jako v herním písmu
            elif (x, y - 1) not in have:
                front = front * 0.72
            self.colors[i, :, :3] = front * 0.30
            self.colors[i, 2, :3] = front
            self.colors[i, 1, :3] = front * 0.75
            self.colors[i, 0, :3] = front * 0.16
        _corner_colors(self.mesh, np.repeat(self.colors.reshape(-1, 4), 4, axis=0))
        self.obj = st.add("logo", self.mesh, kit.flat_material("FilmFlatSolid"), shadow=False)
        lines, back = _boxes(self.home, self.hull)
        self.line = _mesh("logo_line", lines, back[:, ::-1])
        self.line_obj = st.add("logo_line", self.line, creature._line_material(), shadow=False)
        self.halo = fx.Glow(st, tuple(self.at), "amber", 1.0, 0.0)
        self.sparks = fx.Soft(st, self.count, shape="glow", blend="add", manual=True, near=0.6, max_screen=0.4, name="logo_sparks")
        self.visible = False

    def update(self, t: float, arrive: np.ndarray, start: np.ndarray, flight: float = 2.4, shine: float | None = None) -> None:
        """arrive = kdy která kostka dosedne, start = odkud letí (svět), shine = kdy nápisem přejede odlesk."""
        x = np.clip((t - (arrive - flight)) / flight, 0.0, 1.0)
        smooth = x * x * (3 - 2 * x)
        home = self.home + np.array(tuple(self.at), np.float32)
        lift = np.sin(np.pi * smooth) * 5.0 * (0.4 + 0.6 * np.array([rand(i, 91) for i in range(self.count)]))
        swirl = (1 - smooth)[:, None] * np.stack([np.sin(t * 2.1 + np.arange(self.count)), np.cos(t * 1.7 + np.arange(self.count) * 1.3),
                                                  np.zeros(self.count)], 1) * 1.6
        at = start + (home - start) * smooth[:, None] + swirl
        at[:, 1] -= lift
        grow = np.clip(x * 8, 0, 1) * (0.55 + 0.45 * np.clip((x - 0.80) / 0.2, 0, 1))       # letí jako malé zlaté kostky
        after = np.clip((t - arrive) / 0.35, 0, 1)
        pop = grow * (1 + 0.35 * np.sin(np.pi * after) * (after < 1))
        spin = (1 - smooth) * 5.0
        self.visible = bool((x > 0).any())
        for mesh, size in ((self.mesh, self.size), (self.line, self.hull)):
            edge = size * pop[:, None]
            edge[:, 1] *= 0.42 + 0.58 * np.clip((x - 0.80) / 0.2, 0, 1)                  # za letu krychle, v nápisu hluboký kvádr
            body = _CUBE[None] * edge[:, None, :]
            c, s = np.cos(spin)[:, None], np.sin(spin)[:, None]
            turned = np.stack([body[:, :, 0] * c - body[:, :, 1] * s, body[:, :, 0] * s + body[:, :, 1] * c, body[:, :, 2]], -1)
            mesh.vertices.foreach_set("co", (turned + at[:, None, :]).astype(np.float32).ravel())
            mesh.update()
        hot = np.exp(-np.maximum(0.0, t - arrive) * 3.2) * (t >= arrive)
        if shine is not None:
            wave = self.home[:, 0] + self.home[:, 2] * 0.6 - (-self.width * 0.75 + (t - shine) * self.width * 1.5)
            hot = np.maximum(hot, np.exp(-(wave / (self.cell * 2.2)) ** 2) * 0.9)
        color = self.colors.copy()
        color[:, :, :3] += (1.35 - color[:, :, :3]) * (hot[:, None, None] * np.array((0.2, 0.6, 1.0, 0.2, 0.4, 0.4), np.float32)[None, :, None])
        self.mesh.color_attributes["Color"].data.foreach_set("color", np.repeat(color.reshape(-1, 4), 4, axis=0).ravel())
        for obj in (self.obj, self.line_obj):
            obj.hide_render = not self.visible
        fly = np.clip(x * 6, 0, 1) * np.clip(1 - (t - arrive) / 0.4, 0, 1)
        glow = np.ones((self.count, 4), np.float32)
        glow[:, :3] = kit.col("yellow")[:3]
        glow[:, 3] = fly * 0.32
        self.sparks.show(at.astype(np.float32), np.full(self.count, self.cell * 1.7, np.float32), glow)

    def hide(self) -> None:
        self.obj.hide_render = self.line_obj.hide_render = True
        self.sparks.show(np.zeros((self.count, 3), np.float32), np.zeros(self.count, np.float32), np.zeros((self.count, 4), np.float32))
        self.halo.power = 0.0


class Cubes:
    """Uletělá světla: malé zlaté kostky s černou linkou a slabou září, stejné jako kostky loga."""

    def __init__(self, st: kit.Stage, count: int) -> None:
        self.count = count
        zero = np.zeros((count, 3), np.float32)
        verts, faces = _boxes(zero, zero)
        self.mesh, self.line = _mesh("light_cubes", verts, faces), _mesh("light_cubes_line", verts, faces[:, ::-1])
        gold = np.array([kit.col(c)[:3] for c in ("amber", "yellow", "cream")], np.float32)
        side = np.ones((6, 4), np.float32)
        side[:, :3] = (gold[0] * 0.45, gold[2] * 1.1, gold[1] * 1.05, gold[0] * 0.8, gold[0] * 0.8, gold[0] * 0.95)
        _corner_colors(self.mesh, np.repeat(np.tile(side, (count, 1)), 4, axis=0))
        self.objs = [st.add("light_cubes", self.mesh, kit.flat_material("FilmFlatSolid"), shadow=False),
                     st.add("light_cubes_line", self.line, creature._line_material(), shadow=False)]
        self.glow = fx.Soft(st, count, shape="glow", blend="add", manual=True, near=0.6, max_screen=0.12, name="light_cubes_glow")
        self.hide()

    def show(self, at: np.ndarray, size: np.ndarray, spin: np.ndarray) -> None:
        """at = středy (N×3), size = hrany, spin = natočení (rad); chybějící kostky zůstanou schované."""
        n = min(len(at), self.count)
        places, edge, turn = np.zeros((self.count, 3), np.float32), np.zeros(self.count, np.float32), np.zeros(self.count, np.float32)
        places[:n], edge[:n], turn[:n] = at[:n], size[:n], spin[:n]
        c, s = np.cos(turn)[:, None], np.sin(turn)[:, None]
        for mesh, scale in ((self.mesh, 1.0), (self.line, 1.24)):
            body = _CUBE[None] * (edge * scale)[:, None, None]
            turned = np.stack([body[:, :, 0] * c - body[:, :, 1] * s, body[:, :, 0] * s + body[:, :, 1] * c, body[:, :, 2]], -1)
            mesh.vertices.foreach_set("co", (turned + places[:, None, :]).astype(np.float32).ravel())
            mesh.update()
        for obj in self.objs:
            obj.hide_render = not bool((edge > 0).any())
        color = np.ones((self.count, 4), np.float32)
        color[:, :3] = kit.col("amber")[:3]
        color[:, 3] = 0.26 * (edge > 0)
        self.glow.show(places, edge * 2.6, color)

    def hide(self) -> None:
        for obj in self.objs:
            obj.hide_render = True
        self.glow.show(np.zeros((self.count, 3), np.float32), np.zeros(self.count, np.float32), np.zeros((self.count, 4), np.float32))


class Clouds:
    """Hranaté mraky: každý je pár plochých kvádrů. spots = [(x, y, z, velikost, od, do)]; mimo od–do mrak není."""

    def __init__(self, st: kit.Stage, spots, drift=(0.9, 0.25), seed: int = 0) -> None:
        self.st, self.drift = st, V((*drift, 0.0))
        points, sizes, owner = [], [], []
        for k, (x, y, z, big, *_span) in enumerate(spots):
            wide = big * (0.8 + 0.5 * rand(k, seed + 1))
            points.append((x, y, z))
            sizes.append((wide, wide * 0.62, big * 0.24))
            owner.append(k)
            for j in range(3 + int(rand(k, seed + 2) * 3)):
                a, b, c = rand(k * 9 + j, seed + 3), rand(k * 9 + j, seed + 4), rand(k * 9 + j, seed + 5)
                w = wide * (0.30 + 0.34 * c)
                points.append((x + (a - 0.5) * wide * 0.95, y + (b - 0.5) * wide * 0.55, z + big * (0.02 + 0.20 * c)))
                sizes.append((w, w * 0.72, big * (0.20 + 0.16 * a)))
                owner.append(k)
        self.points, self.sizes, self.owner = np.array(points, np.float32), np.array(sizes, np.float32), np.array(owner)
        self.span = np.array([(s[4], s[5]) if len(s) > 5 else (-1e9, 1e9) for s in spots], np.float32)
        verts, faces = _boxes(self.points, self.sizes)
        self.mesh = _mesh("clouds", verts, faces)
        white = np.ones((len(faces), 4), np.float32)
        white[:, :3] = np.array(kit.mix("white", "ice", 0.25)[:3], np.float32) * 0.92
        _corner_colors(self.mesh, np.repeat(white, 4, axis=0))
        self.obj = st.add("clouds", self.mesh, st.toon, shadow=False)

    def update(self, t: float, fade: float = 1.6) -> None:
        born, gone = self.span[self.owner, 0], self.span[self.owner, 1]
        size = np.clip((t - born) / fade, 0, 1) * np.clip((gone - t) / fade, 0, 1)
        size = size * size * (3 - 2 * size)
        self.obj.hide_render = not bool((size > 0).any())
        if self.obj.hide_render:
            return
        points = self.points + np.array(tuple(self.drift), np.float32) * t
        verts, _ = _boxes(points, self.sizes * size[:, None])
        self.mesh.vertices.foreach_set("co", verts.ravel())
        self.mesh.update()

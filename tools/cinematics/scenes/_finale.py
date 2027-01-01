"""Společné rekvizity závěrečných filmů (act2_gate, ending, post_credits).

Grimoár s pohyblivými deskami a listem, těžké dveře se světlem za nimi, runy ze světla (jazykově neutrální,
žádný kód), kurzor a pomocníci pro kameru. Vše z kvádrů v herní paletě, ať film drží tvář hry.
Dílna (film/*) se tu nemění; co v ní chybí (rodičovství kvádrů, paprsek k zemi), dělá tento modul přes bpy.
"""
from __future__ import annotations

import math

import bpy
import numpy as np

from film import fx, kit
from film.timeline import clamp, ease, lerp

V = kit.Vector
M = kit.Matrix


# ---- drobnosti -------------------------------------------------------------------------------------

def empty(st, name: str, parent=None, at=(0, 0, 0)):
    obj = bpy.data.objects.new(name, None)
    obj.parent, obj.location = parent, at
    st.scene.collection.objects.link(obj)
    return obj


def block(st, size, at, color, parent=None, lit: bool = True, shadow: bool = True):
    """Kvádr z palety (střed dole) zavěšený pod rodiče; at je v souřadnicích rodiče."""
    obj = st.box(size, (0, 0, 0), color, lit=lit)
    obj.parent, obj.location = parent, at
    obj.visible_shadow = shadow
    return obj


def ground_at(st, x: float, y: float, top: float, depth: float = 60.0) -> float | None:
    """Výška první plochy pod bodem (x, y, top) – terén, oltář, schod. None = nic."""
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    hit, where, *_ = st.scene.ray_cast(graph, V((x, y, top)), V((0, 0, -1)), distance=depth)
    return where.z if hit else None


def path(t: float, points: list, kind: str = "inout"):
    """Plynulý průlet bodů [(čas, Vector), …] po Catmull-Romově křivce (kamera bez zlomů)."""
    if t <= points[0][0]:
        return V(points[0][1])
    if t >= points[-1][0]:
        return V(points[-1][1])
    for i in range(len(points) - 1):
        t0, t1 = points[i][0], points[i + 1][0]
        if t <= t1:
            u = ease((t - t0) / (t1 - t0), kind) if len(points) == 2 else (t - t0) / (t1 - t0)
            p0 = V(points[max(0, i - 1)][1])
            p1, p2 = V(points[i][1]), V(points[i + 1][1])
            p3 = V(points[min(len(points) - 1, i + 2)][1])
            u2, u3 = u * u, u * u * u
            return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)
    return V(points[-1][1])


def glide(t: float, start: float, end: float, kind: str = "inout") -> float:
    """Čas průletu přemapovaný náběhem: celý průlet zpomalí na začátku i na konci."""
    return start + (end - start) * ease((t - start) / (end - start), kind) if end > start else end


# ---- runy ze světla -------------------------------------------------------------------------------

def glyph_mesh(name: str, lines: int, per_line: int, width: float, height: float, seed: int = 0,
               rows=None, ragged: bool = True):
    """Řádky vymyšlených run (fx.rune) jako plošky v rovině XY, střed v počátku, kouká k +Z.

    Žádné písmo ani kód: jen tvary 5×7, které čtenář pozná jako „zápis kouzla“.
    """
    cell = min(width / (per_line * 6.2), height / (lines * 9.5))
    verts, faces = [], []
    line_h = height / lines
    for line in range(lines if rows is None else len(rows)):
        count = per_line if rows is None else rows[line]
        if ragged and rows is None:
            count = max(2, per_line - int((seed * 7 + line * 3) % 3))
        x0 = -width / 2
        y0 = height / 2 - line_h * (line + 0.5) + 3.5 * cell
        for k in range(count):
            for (px, py) in fx.rune(seed * 97 + line * 13 + k, 7 + seed):
                cx, cy = x0 + (k * 6.2 + px) * cell, y0 - py * cell
                base = len(verts)
                s = cell * 0.46
                verts += [(cx - s, cy - s, 0), (cx + s, cy - s, 0), (cx + s, cy + s, 0), (cx - s, cy + s, 0)]
                faces.append((base, base + 1, base + 2, base + 3))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts or [(0, 0, 0)] * 3, [], faces or [(0, 1, 2)])
    return mesh


class Glyphs:
    """Svítící runy přilepené na plochu (stránka, dveře). power 0..n se mění každý snímek."""

    def __init__(self, st, name: str, mesh, color="yellow", parent=None, at=(0, 0, 0)):
        self.mat = kit.flat_material(f"FilmGlyph_{name}", additive=True, fixed=(*kit.col(color)[:3], 1.0))
        self.obj = st.add(f"glyph_{name}", mesh, self.mat, shadow=False)
        self.obj.parent, self.obj.location = parent, at
        self.power = 1.0
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.obj.hide_render = self.power <= 0.005
        self.mat.node_tree.nodes["alpha"].outputs[0].default_value = self.power


def ink(st, name: str, mesh, color="umber", parent=None, at=(0, 0, 0)):
    """Runy jako inkoust (nesvítí, stínují se se stránkou)."""
    kit.paint(mesh, color)
    obj = st.add(f"ink_{name}", mesh, st.toon, shadow=False)
    obj.parent, obj.location = parent, at
    return obj


def rune_points(index: int, size: float, seed: int = 7) -> list:
    """Body jedné runy kolem středu (x doprava, z nahoru), velikost = výška runy v metrech."""
    cell = size / 7
    return [((px - 2) * cell, (3 - py) * cell) for px, py in fx.rune(index, seed)]


class PalmRune:
    """Runa ze světla nad dlaní: vykreslí se tečkami natočenými ke kameře, kolem měkká záře."""

    def __init__(self, st, index: int, color="yellow", halo="amber", size: float = 0.16, seed: int = 7):
        self.points = rune_points(index, 1.0, seed)
        self.cloud = fx.Cloud(st, len(self.points) * 2, additive=True, name=f"rune{index}")
        self.glow = fx.Glow(st, (0, 0, 0), halo, 0.3, 0.0)
        self.st, self.color, self.size = st, color, size
        self.at, self.power, self.spin, self.wobble = V((0, 0, 0)), 0.0, 0.0, 0.0
        st.tickers.insert(0, self)               # před Cloud.tick, ať se plošky postaví ze stejného snímku

    def tick(self, st) -> None:
        right, up, forward = st.camera_axes()
        n = len(self.points)
        spin = math.radians(self.spin)
        c, s = math.cos(spin), math.sin(spin)
        cell = self.size / 7 * 0.55
        rgb = np.array(kit.col(self.color), dtype=np.float32)
        for i, (px, pz) in enumerate(self.points):
            jitter = self.wobble * math.sin(st.time * 23 + i * 1.7) * 0.25
            x, z = (px * c) * self.size, (pz + jitter) * self.size
            p = self.at + right * x + up * z + forward * (px * s * self.size)
            self.cloud.pos[i] = tuple(p)
            self.cloud.size[i] = cell * min(1.0, self.power * 1.5)
            self.cloud.color[i] = rgb * min(2.0, self.power)
            self.cloud.color[i, 3] = min(2.0, self.power)
            # měkčí dvojník (záře každé tečky)
            self.cloud.pos[n + i] = tuple(p - forward * 0.002)
            self.cloud.size[n + i] = cell * 2.2 * min(1.0, self.power)
            self.cloud.color[n + i] = rgb * 0.25
            self.cloud.color[n + i, 3] = 0.25 * min(1.0, self.power)
        self.glow.at = self.at
        self.glow.power = 0.55 * self.power
        self.glow.size = self.size * 2.4


# ---- grimoár --------------------------------------------------------------------------------------

class Grimoire:
    """Kniha kouzel z kvádrů: desky v barvě vína se zlatým kováním, krémové stránky, runy.

    Leží v rovině XY, hřbet podél místní osy Y v x = 0, otevřená kniha se rozkládá do ±X, stránky k +Z.
    close 0 = otevřená naplocho, 1 = zavřená (pravá deska překlopená doleva nahoru).
    turn 0..1 = list z pravé strany se otáčí doleva (prohne se, jak má papír).
    """

    W, H, T, P = 0.22, 0.30, 0.014, 0.022          # stránka (šířka, výška), deska, blok stránek

    def __init__(self, st, cover="wine", trim="gold", glow="yellow", left_text: bool = True,
                 right_text: bool = True, leaf_text: bool = False, glowing: bool = True, seed: int = 1) -> None:
        W, H, T, P = self.W, self.H, self.T, self.P
        cw, ch = W + 0.014, H + 0.02
        self.st = st
        self.root = empty(st, "grimoire")
        top = T + P
        # levá polovina (pevná)
        block(st, (cw, ch, T), (-cw / 2, 0, 0), cover, self.root)
        block(st, (W, H, P), (-W / 2 - 0.003, 0, T), "cream", self.root)
        block(st, (W - 0.012, H - 0.006, 0.003), (-W / 2 - 0.003, 0, T + P - 0.0025), "white", self.root)
        block(st, (0.03, ch, T + 0.004), (0, 0, -0.002), cover, self.root)                    # hřbet
        for gy in (-ch / 2 + 0.03, ch / 2 - 0.03):
            block(st, (0.034, 0.012, T + 0.008), (0, gy, -0.004), trim, self.root)
        self._corners(st, self.root, -1, -0.0016)
        # pravá polovina na pantu
        self.hinge = empty(st, "grim_hinge", self.root, (0, 0, top))
        block(st, (cw, ch, T), (cw / 2, 0, -top), cover, self.hinge)
        block(st, (W, H, P), (W / 2 + 0.003, 0, -P), "cream", self.hinge)
        block(st, (W - 0.012, H - 0.006, 0.003), (W / 2 + 0.003, 0, -0.0025), "white", self.hinge)
        self._corners(st, self.hinge, 1, -top - 0.0016)
        # znak na přední desce (venku, zespodu otevřené knihy): kosočtverec a paprsky
        emblem = empty(st, "grim_emblem", self.hinge, (cw / 2, 0, -top - 0.0022))
        emblem.rotation_euler = (math.pi, 0, math.radians(45))
        block(st, (0.07, 0.07, 0.003), (0, 0, 0), trim, emblem)
        block(st, (0.044, 0.044, 0.004), (0, 0, 0.0005), "amber", emblem)
        block(st, (0.02, 0.02, 0.005), (0, 0, 0.001), "cream", emblem, lit=False)
        # list, který se dá otočit (dvě části: u hřbetu a volný okraj, který se prohne)
        self.leaf = empty(st, "grim_leaf", self.root, (0, 0, top + 0.0012))
        block(st, (W / 2, H - 0.008, 0.0016), (W / 4 + 0.003, 0, 0), "white", self.leaf)
        self.leaf_mid = empty(st, "grim_leaf_mid", self.leaf, (W / 2 + 0.003, 0, 0))
        block(st, (W / 2, H - 0.008, 0.0016), (W / 4, 0, 0), "white", self.leaf_mid)
        self.leaf_used = leaf_text
        # runy
        self.glyphs = []
        if glowing:
            if left_text:
                self.glyphs.append(Glyphs(st, f"L{seed}", glyph_mesh(f"gl{seed}", 7, 5, W * 0.72, H * 0.78, seed),
                                          glow, self.root, (-W / 2 - 0.003, 0, top + 0.0008)))
            if right_text:
                self.glyphs.append(Glyphs(st, f"R{seed}", glyph_mesh(f"gr{seed}", 7, 5, W * 0.72, H * 0.78, seed + 1),
                                          glow, self.hinge, (W / 2 + 0.003, 0, 0.0008)))
        self.inks = []
        self.leaf_ink = None
        if leaf_text:
            self.leaf_ink = [ink(st, f"lf{seed}a", glyph_mesh(f"lfa{seed}", 7, 2, W * 0.34, H * 0.78, seed + 3,
                                                             ragged=False), "plum", self.leaf, (W / 4 + 0.012, 0, 0.0022)),
                             ink(st, f"lf{seed}b", glyph_mesh(f"lfb{seed}", 7, 2, W * 0.34, H * 0.78, seed + 4,
                                                             ragged=False), "plum", self.leaf_mid, (W / 4 - 0.01, 0, 0.0022))]
        self.matrix = M.Identity(4)
        self.close, self.turn = 0.0, 0.0
        self.leaf.hide_render = not leaf_text
        st.tickers.append(self)

    def _corners(self, st, parent, side: int, z: float) -> None:
        """Zlaté rohy a lem na vnější straně desky (side -1 levá, 1 pravá)."""
        W, H = self.W + 0.014, self.H + 0.02
        x0 = side * W / 2
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = x0 + sx * (W / 2 - 0.022), sy * (H / 2 - 0.022)
                block(st, (0.044, 0.044, 0.003), (cx, cy, z - 0.0015), "gold", parent)
        block(st, (0.006, H - 0.07, 0.002), (x0 + side * (W / 2 - 0.012), 0, z - 0.001), "gold", parent)

    def place(self, at, yaw: float = 0.0, pitch: float = 0.0, roll: float = 0.0, scale: float = 1.0) -> None:
        """Kde kniha je: at = střed hřbetu, yaw kolem svislé osy, pitch naklopení (hřbet zůstává vodorovně)."""
        self.matrix = (M.Translation(V(at)) @ M.Rotation(math.radians(yaw), 4, "Z")
                       @ M.Rotation(math.radians(pitch), 4, "Y") @ M.Rotation(math.radians(roll), 4, "X")
                       @ M.Scale(scale, 4))

    def world(self, local) -> V:
        return self.matrix @ V(local)

    def right_edge(self, along: float = 0.0) -> V:
        """Vnější okraj pravé desky (svět) – kam sahá ruka, když knihu zavírá. along -1..1 podél hřbetu."""
        a = math.pi * self.close
        r = self.W + 0.014
        top = self.T + self.P
        return self.world((r * math.cos(a), along * self.H / 2, top + r * math.sin(a) - (self.T + self.P) * 0.5))

    def left_edge(self, along: float = 0.0) -> V:
        return self.world((-(self.W + 0.014), along * self.H / 2, self.T * 0.5))

    def page_point(self, u: float, v: float, side: int = 1) -> V:
        """Bod na stránce: u 0..1 od hřbetu k okraji, v -1..1 podél hřbetu, side 1 pravá / -1 levá."""
        return self.world((side * (0.003 + u * self.W), v * self.H / 2, self.T + self.P + 0.002))

    def tick(self, st) -> None:
        self.root.matrix_world = self.matrix
        self.hinge.rotation_euler = (0, -math.pi * clamp(self.close), 0)
        turn = clamp(self.turn)
        self.leaf.rotation_euler = (0, -math.pi * max(turn, clamp(self.close)), 0)      # neotočený list se zavře s deskou
        self.leaf_mid.rotation_euler = (0, 0.75 * math.sin(math.pi * turn) * (1 - 0.4 * turn), 0)


class Door:
    """Těžké dvoukřídlé dveře z prken s železným kováním v otvoru zdi.

    at = střed prahu, facing = kam se dveře otevírají (stupně, 0 = +X). open_left/right 0..1 = křídlo dokořán.
    Za dveřmi svítí denní světlo (plocha + lampa), daylight 0..1.
    """

    def __init__(self, st, at, facing: float, width: float = 3.6, height: float = 3.0, frame="slate",
                 light_depth: float = 2.6, light_size=(4.0, 3.0), limits=(1.0, 1.0)) -> None:
        self.st, self.width, self.height = st, width, height
        self.root = empty(st, "door")
        self.root.location = V(at)
        self.root.rotation_euler = (0, 0, math.radians(facing - 90))
        half = width / 2
        self.hinges = []
        for side in (-1, 1):
            hinge = empty(st, f"door_hinge{side}", self.root, (side * half, 0, 0))
            leaf_w = half - 0.02
            planks = 5
            for k in range(planks):
                w = leaf_w / planks
                x = -side * (w * (k + 0.5) + 0.01)
                color = "bark" if k % 2 == 0 else "umber"
                block(st, (w - 0.012, 0.12, height - 0.04), (x, 0, 0.02), color, hinge)
            for z in (0.45, height * 0.5, height - 0.55):                       # železné pásy
                block(st, (leaf_w * 0.96, 0.15, 0.13), (-side * leaf_w * 0.5, 0, z), "slate", hinge)
                for k in range(4):
                    block(st, (0.05, 0.17, 0.05), (-side * leaf_w * (0.15 + 0.23 * k), 0, z + 0.04), "ash", hinge)
            ring = empty(st, f"door_ring{side}", hinge, (-side * (leaf_w - 0.28), -0.1, height * 0.42))
            block(st, (0.16, 0.03, 0.03), (0, 0, 0.14), "gold", ring)
            block(st, (0.16, 0.03, 0.03), (0, 0, -0.02), "gold", ring)
            block(st, (0.03, 0.03, 0.16), (-0.07, 0, -0.02), "gold", ring)
            block(st, (0.03, 0.03, 0.16), (0.07, 0, -0.02), "gold", ring)
            self.hinges.append(hinge)
        # kamenný rám
        for side in (-1, 1):
            block(st, (0.34, 0.5, height + 0.2), (side * (half + 0.17), 0.05, 0), frame, self.root)
        block(st, (width + 0.68, 0.56, 0.36), (0, 0.05, height), frame, self.root)
        block(st, (width + 0.2, 0.6, 0.06), (0, 0.06, -0.04), "dusk", self.root)
        # runy na nadpraží (vytesané, slabě svítí)
        self.lintel = Glyphs(st, "lintel", glyph_mesh("lintel", 1, 9, width * 0.8, 0.22, 4, ragged=False), "orchid",
                             self.root, (0, -0.23, height + 0.18))
        self.lintel.obj.rotation_euler = (math.radians(90), 0, 0)
        self.lintel.power = 0.6
        # denní světlo za dveřmi
        quad = kit.quad_mesh("daylight", -light_size[0] / 2, -0.2, light_size[0] / 2, light_size[1])
        self.light_mat = kit.flat_material("FilmDaylight", additive=True, fixed=(*kit.col("white")[:3], 1.0))
        self.limits = limits
        self.halo = fx.Glow(st, V(at), "cream", 2.6, 0.0)
        self.halo_at = V(at)
        self.light_plane = st.add("daylight", quad, self.light_mat, shadow=False)
        self.light_plane.parent, self.light_plane.location = self.root, (0, light_depth, 0)
        self.light_plane.rotation_euler = (0, 0, math.pi)
        self.sun_lamp = st.lamp((0, 0, 0), "cream", 0.0, radius=1.2)
        self.sun_lamp.parent, self.sun_lamp.location = self.root, (0, 1.2, height * 0.55)
        self.open_left = self.open_right = 0.0
        self.daylight = 0.0
        st.tickers.append(self)

    def leaf_point(self, side: int, u: float, z: float, front: float = -0.08) -> V:
        """Bod na křídle (svět): side -1 levé / 1 pravé, u 0..1 od pantu k ose dveří, z výška, front = líc."""
        bpy.context.view_layer.update()
        hinge = self.hinges[0 if side < 0 else 1]
        self.tick(self.st)
        bpy.context.view_layer.update()
        return hinge.matrix_world @ V((-side * u * (self.width / 2 - 0.02), front, z))

    def tick(self, st) -> None:
        self.hinges[0].rotation_euler = (0, 0, math.radians(105 * self.limits[0] * clamp(self.open_left)))
        self.hinges[1].rotation_euler = (0, 0, -math.radians(105 * self.limits[1] * clamp(self.open_right)))
        self.light_plane.hide_render = self.daylight <= 0.01
        self.light_mat.node_tree.nodes["alpha"].outputs[0].default_value = 2.2 * clamp(self.daylight)
        gap = max(clamp(self.open_left), clamp(self.open_right))
        self.halo.power = 0.9 * self.daylight * min(1.0, gap * 3)
        self.halo.at = self.root.matrix_world @ V((0, 1.6, self.height * 0.5))
        self.sun_lamp.data.energy = 900.0 * self.daylight


class Cursor:
    """Blikající svítící čárka na prázdné stránce – náznak, že se bude psát dál. Jazykově neutrální."""

    def __init__(self, st, color="cream") -> None:
        mesh = bpy.data.meshes.new("cursor")
        mesh.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], [], [(0, 1, 2, 3)])
        self.mat = kit.flat_material("FilmCursor", additive=True, fixed=(*kit.col(color)[:3], 1.0))
        self.obj = st.add("cursor", mesh, self.mat, shadow=False)
        self.glow = fx.Glow(st, (0, 0, 0), "amber", 0.05, 0.0)
        self.matrix, self.power = M.Identity(4), 0.0
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.obj.matrix_world = self.matrix
        self.obj.hide_render = self.power <= 0.01
        self.mat.node_tree.nodes["alpha"].outputs[0].default_value = 1.6 * self.power
        self.glow.at = self.matrix.translation
        self.glow.power = 0.35 * self.power


# ---- živé prostředí --------------------------------------------------------------------------------

class Smoke:
    """Kouř z komína: chuchvalce stoupají, rostou, větrem se stáčejí a mizí. Počítá se z času, ne krokováním."""

    def __init__(self, st, at, count: int = 26, life: float = 6.0, rise: float = 0.9, wind=(0.5, 0.15, 0.0),
                 size: float = 0.35, grow: float = 0.45, color="mist", alpha: float = 0.55, seed: int = 0) -> None:
        self.cloud = fx.Cloud(st, count, additive=False, name="smoke")
        self.at, self.count, self.life, self.rise = V(at), count, life, rise
        self.wind, self.size, self.grow, self.alpha, self.seed = V(wind), size, grow, alpha, seed
        self.rgb = np.array(kit.col(color), dtype=np.float32)
        self.visible = True
        st.tickers.insert(0, self)

    def tick(self, st) -> None:
        from film.timeline import noise
        t = st.time
        for i in range(self.count):
            age = (t + i * self.life / self.count) % self.life
            k = age / self.life
            drift = V((noise(t * 0.3 + i, self.seed) * 0.3, noise(t * 0.3 + i, self.seed + 1) * 0.3, 0)) * age * 0.4
            p = self.at + V((0, 0, self.rise * age)) + self.wind * age * (0.4 + k) + drift
            self.cloud.pos[i] = tuple(p)
            self.cloud.size[i] = (self.size + self.grow * age) * (1.0 if self.visible else 0.0)
            self.cloud.color[i, :3] = self.rgb[:3]
            self.cloud.color[i, 3] = self.alpha * min(1.0, k * 6) * (1 - k) ** 1.3


class Birds:
    """Hejno ptáků v dálce: tělo a dvě mávající křídla z tmavých čtverečků."""

    def __init__(self, st, center, count: int = 6, radius: float = 14.0, height: float = 12.0, speed: float = 0.35,
                 size: float = 0.22, color="night", seed: int = 3) -> None:
        self.cloud = fx.Cloud(st, count * 3, additive=False, name="birds")
        self.center, self.count, self.radius, self.height = V(center), count, radius, height
        self.speed, self.sz, self.seed = speed, size, seed
        self.cloud.paint(color)
        st.tickers.insert(0, self)

    def tick(self, st) -> None:
        from film.timeline import rand
        right, up, _ = st.camera_axes()
        t = st.time
        for i in range(self.count):
            a = t * self.speed + i * 0.45 + rand(i, self.seed) * 0.3
            r = self.radius * (0.8 + 0.4 * rand(i, self.seed + 1))
            p = self.center + V((math.cos(a) * r, math.sin(a) * r * 0.6, self.height + 1.5 * math.sin(t * 0.7 + i)))
            flap = math.sin(t * 9 + i * 1.3)
            s = self.sz * (0.8 + 0.4 * rand(i, self.seed + 2))
            self.cloud.pos[i * 3] = tuple(p)
            self.cloud.size[i * 3] = s * 0.45
            for j, side in ((1, -1), (2, 1)):
                self.cloud.pos[i * 3 + j] = tuple(p + right * side * s * 1.1 + up * flap * s * 0.7)
                self.cloud.size[i * 3 + j] = s * 0.5


class Fireflies:
    """Světlušky: blikající tečky, které líně krouží nad trávou."""

    def __init__(self, st, center, count: int = 60, spread=(12, 12, 1.6), color="glow", size: float = 0.035,
                 seed: int = 9) -> None:
        self.cloud = fx.Cloud(st, count, additive=True, name="fireflies")
        rng = np.random.default_rng(seed)
        self.base = np.array(center, dtype=np.float32) + (rng.random((count, 3)).astype(np.float32) - 0.5) \
            * np.array(spread, dtype=np.float32) * np.array((1, 1, 0), dtype=np.float32)
        self.base[:, 2] += rng.random(count).astype(np.float32) * spread[2] + 0.3
        self.phase = rng.random(count).astype(np.float32) * 10
        self.rgb = np.array(kit.col(color), dtype=np.float32)
        self.size, self.power = size, 1.0
        st.tickers.insert(0, self)

    def tick(self, st) -> None:
        t = st.time
        ph = self.phase
        wander = np.stack([np.sin(t * 0.4 + ph) * 0.6, np.cos(t * 0.33 + ph * 1.3) * 0.6,
                           np.sin(t * 0.7 + ph * 0.7) * 0.25], axis=1).astype(np.float32)
        self.cloud.pos[:] = self.base + wander
        blink = np.clip(np.sin(t * 2.1 + ph * 3.0) * 1.4 - 0.2, 0, 1).astype(np.float32)
        self.cloud.size[:] = self.size * (0.4 + 0.6 * blink) * (self.power > 0.01)
        self.cloud.color[:, :3] = self.rgb[:3]
        self.cloud.color[:, 3] = blink * self.power * 1.6

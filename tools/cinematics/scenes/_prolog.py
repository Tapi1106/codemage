"""Společné kulisy prologu pro filmy ada_wake a first_spell.

Místo je skutečná herní scéna prologue (Location). Vývoz z Godotu v ní nemá stromy, keře a kameny z okraje
mapy ani les za hranicí (hra je kreslí dávkami s dohledem), proto je sem doplníme přesně podle mapy
game/data/maps/prologue.txt a pravidel game/scripts/world/grid_world.gd a region_backdrop.gd (stejné modely,
varianty, natočení a měřítka). Navíc jen filmové obohacení: tráva a květiny, záře luceren, prach ve světle,
padající listí a ptáci v dálce. Rozmístění budov, cest a předmětů zůstává.
"""
from __future__ import annotations

import math

import bpy
import numpy as np

from film import fx, kit
from film.timeline import clamp, noise, rand
from film.world import Location

V = kit.Vector
MAP = kit.GAME / "data" / "maps" / "prologue.txt"
ROADSIDE = "=cspPB"
WALKWAY = "=csp"
GRASS = ".,"
CAM_HEIGHT = 8.129 - 0.0         # herní kamera nad hráčem (follow_camera.gd: vzdálenost 11, sklon ~46°)
CAM_BACK = 7.778
GAME_FOV = 66.0                  # svislých 40° hry při 16:9 = vodorovně ~66°


def cell(x: int, z: int, h: float = 0.0) -> V:
    """Střed políčka mapy (sloupec x, řádek z) ve filmových souřadnicích."""
    return V((x + 0.5, -(z + 0.5), h))


def game_view(spot) -> tuple[V, V]:
    """Kde stojí herní kamera nad hráčem na místě spot a kam se dívá."""
    spot = V(spot)
    return spot + V((0, -CAM_BACK, CAM_HEIGHT)), spot + V((0, 0, 0.35))


class Prologue:
    """Postaví prolog a jeho živé prostředí. tick(t) volá scéna v každém frame()."""

    def __init__(self, st: kit.Stage, lit: bool = True, grass_near=None) -> None:
        self.st = st
        self.place = place = Location(st, "prologue")
        self.rows = MAP.read_text(encoding="utf-8").replace("\r", "").rstrip("\n").split("\n")
        self.size = (max(len(r) for r in self.rows), len(self.rows))
        bpy.context.view_layer.update()
        self._depsgraph = bpy.context.evaluated_depsgraph_get()
        self.trees = []
        self._map_props()
        self._backdrop()
        self._grass(grass_near)
        # světla ze hry: lampa + záře, aby šla rozsvěcet a mihotat
        self.lights = []
        for item in place.lights:
            at = V(item["at"])
            lamp = min(place.lamps, key=lambda obj: (obj.location - at).length) if place.lamps else None
            amber = item["color"][2] < 0.5
            kind = "lantern" if amber else ("altar" if item["color"][0] > 0.6 else "rune")
            glow = fx.Glow(st, at, "amber" if amber else ("orchid" if kind == "altar" else "cyan"),
                           0.42 if amber else 0.7, 0.0)
            self.lights.append({"at": at, "lamp": lamp, "glow": glow, "kind": kind, "power": lamp.data.energy if lamp else 0,
                                "on": 1.0 if lit else 0.0})
        self.lanterns = [light for light in self.lights if light["kind"] == "lantern"]
        st.wind(self.trees, 1.0)
        self.dummy = fx.Relief(st, "enemies/dummy", 1.0)
        dummy_at = place.find("dummy")
        self.dummy.at(dummy_at[0] if dummy_at else cell(13, 11), 90.0)
        self.motes = fx.Particles(st, 500, additive=True, gravity=0.02, drag=0.4, name="motes")
        self.leaves = fx.Particles(st, 160, additive=False, gravity=-0.35, drag=1.2, name="leaves")
        self.birds = fx.Cloud(st, 9, additive=False, name="birds")
        self.birds.paint("night")

    # ---- stavba ------------------------------------------------------------------------------
    def ground_z(self, x: float, y: float) -> float:
        """Výška herního terénu (první zásah shora)."""
        hit, loc, *_ = self.st.scene.ray_cast(self._depsgraph, V((x, y, 30.0)), V((0, 0, -1)))
        return loc.z if hit else 0.0

    def char(self, x: int, z: int) -> str:
        if 0 <= z < len(self.rows) and 0 <= x < len(self.rows[z]):
            return self.rows[z][x]
        return " "

    def _crowds_road(self, x: int, z: int) -> bool:
        return any(self.char(x + dx, z + dz) in ROADSIDE for dz in (-1, 0, 1) for dx in (-1, 0, 1))

    def _near_walkway(self, x: int, z: int) -> bool:
        return any(self.char(x + dx, z + dz) in WALKWAY for dz in range(-2, 3) for dx in range(-2, 3) if dx or dz)

    def _map_props(self) -> None:
        """Stromy, keře a kameny z mapy (grid_world.gd: _batch, seed = x·31 + z·17)."""
        w, h = self.size
        for z, row in enumerate(self.rows):
            for x, ch in enumerate(row):
                kind = {"T": "tree", "Y": "conifer", "k": "bush", "r": "rock"}.get(ch)
                if not kind:
                    continue
                if kind in ("tree", "conifer") and self._crowds_road(x, z):
                    continue
                seed = x * 31 + z * 17
                name = f"{kind}_{seed % 3}" if kind in ("tree", "conifer") else kind
                sc = 0.72 + (seed % 5) * 0.05
                scale = [sc, sc, sc]
                offset = V((0, 0, 0))
                if x == 0 or z == 0 or x == w - 1 or z == h - 1:
                    variation = ((x * 29 + z * 17) % 13) / 12.0
                    if kind in ("tree", "conifer"):
                        scale = [s * (0.84 + 0.48 * variation) for s in scale]
                    offset = V((variation - 0.5, -(0.5 - variation), 0)) * 0.26
                if kind == "tree" and self._near_walkway(x, z):
                    scale[2] *= 1.4
                at = cell(x, z) + offset
                at.z = self.ground_z(at.x, at.y)
                holder = self.st.model(name, at, float(seed % 360), tuple(scale))
                if kind != "rock":
                    self.trees.append(holder)

    def _backdrop(self) -> None:
        """Les za hranicí mapy (region_backdrop.gd, rodina „forest“): smrky 8–20 m za okrajem, keře hned za ním."""
        w, h = self.size
        corners = [(0.0, 0.0), (w, 0.0), (w, h), (0.0, h)]
        index = 0
        for edge in range(4):
            ax, az = corners[edge]
            bx, bz = corners[(edge + 1) % 4]
            length = math.hypot(bx - ax, bz - az)
            dx, dz = (bx - ax) / length, (bz - az) / length
            ox, oz = dz, -dx                       # ven z mapy (mapa: x doprava, z dolů)
            count = math.ceil(length / 3.0)
            for i in range(count + 1):
                px, pz = ax + dx * length * i / count, az + dz * length * i / count
                for ring, (near, far, model, base) in enumerate(((8.0, 13.0, "conifer", 2.2), (13.0, 26.0, "conifer", 2.65),
                                                                  (0.8, 6.5, "bush", 1.0))):
                    index += 1
                    out = near + (far - near) * rand(index, 31)
                    along = (rand(index, 32) - 0.5) * 3.0
                    x = px + ox * out + dx * along
                    z = pz + oz * out + dz * along
                    at = V((x, -z, 0))
                    at.z = self.ground_z(at.x, at.y) - 0.05
                    if model == "conifer":
                        name = f"conifer_{int(rand(index, 33) * 3) % 3}" if ring else "tree_%d" % (int(rand(index, 34) * 3) % 3)
                        scale = base * (0.72 + 0.63 * rand(index, 35))
                    else:
                        name, scale = ("bush" if rand(index, 36) > 0.25 else "rock"), 0.65 + 1.25 * rand(index, 37)
                    holder = self.st.model(name, at, rand(index, 38) * 360, scale)
                    if model == "conifer" or name == "bush":
                        self.trees.append(holder)

    def _grass(self, near) -> None:
        """Trsy trávy a květiny na travnatých polích: popředí pro nízké záběry. near = [(střed, poloměr, hustota)]."""
        verts, faces, colors = [], [], []
        palette = ["leaf", "moss", "lime", "leaf", "moss"]
        flowers = ["yellow", "cream", "pink", "white", "orchid"]
        rng = np.random.default_rng(42)

        def tuft(base: V, height: float, color: str, width: float) -> None:
            for blade in range(3):
                angle = rng.uniform(0, math.tau)
                lean = V((math.cos(angle), math.sin(angle), 0)) * height * rng.uniform(0.15, 0.45)
                side = V((-math.sin(angle), math.cos(angle), 0)) * width
                foot = base + V((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), -0.02))
                start = len(verts)
                verts.extend([foot - side, foot + side, foot + lean + V((0, 0, height))])
                faces.append((start, start + 1, start + 2))
                colors.extend([kit.col("forest" if color != "lime" else "moss"), kit.col("forest"), kit.col(color)])

        def flower(base: V) -> None:
            stem = rng.uniform(0.12, 0.26)
            color = flowers[rng.integers(len(flowers))]
            s = 0.035
            top = base + V((0, 0, stem))
            start = len(verts)
            verts.extend([top + V((-s, -s, 0)), top + V((s, -s, 0)), top + V((s, s, 0)), top + V((-s, s, 0))])
            faces.append((start, start + 1, start + 2, start + 3))
            colors.extend([kit.col(color)] * 4)
            tuft(base, stem * 0.8, "moss", 0.01)

        areas = near or []
        w, h = self.size
        for z in range(h):
            for x in range(w):
                ch = self.char(x, z)
                if ch not in GRASS:
                    continue
                center = cell(x, z)
                density = 7 if ch == "," else 4
                for c, radius, extra in areas:
                    d = (center.xy - V(c).xy).length
                    if d < radius:
                        density += int(extra * (1 - d / radius))
                for _ in range(density):
                    base = center + V((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), 0))
                    base.z = 0.0
                    if rng.random() < 0.08:
                        flower(base)
                    else:
                        tuft(base, rng.uniform(0.1, 0.24), palette[rng.integers(len(palette))], rng.uniform(0.015, 0.03))
        mesh = bpy.data.meshes.new("grass")
        mesh.from_pydata(verts, [], faces)
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        corner = []
        for face in faces:
            corner.extend(colors[i] for i in face)
        layer.data.foreach_set("color", np.array(corner, dtype=np.float32).ravel())
        obj = self.st.add("grass", mesh, self.st.toon, shadow=False)
        obj.visible_shadow = False

    # ---- každý snímek ------------------------------------------------------------------------
    def tick(self, t: float, focus=None, motes: float = 1.0, birds=True) -> None:
        """Mihotání luceren, prach ve světle kolem focus, listí a ptáci."""
        for index, light in enumerate(self.lights):
            on = clamp(light["on"])
            flicker = 1.0 + 0.08 * noise(t * 6.0 + index * 3.1, 50 + index) + 0.04 * noise(t * 17 + index, 70)
            if light["kind"] != "lantern":
                flicker = 1.0 + 0.18 * math.sin(t * 2.2 + index)
            if light["lamp"]:
                light["lamp"].data.energy = light["power"] * on * flicker * light.get("boost", 1.0)
            light["glow"].power = 0.55 * on * flicker * light.get("boost", 1.0)
            light["glow"].size = (0.42 if light["kind"] == "lantern" else 0.6) * (0.85 + 0.3 * on) * light.get("swell", 1.0)
        if focus is not None and motes > 0:
            f = V(focus)
            if st.pulse(2):
                self.motes.emit(max(1, int(3 * motes)), f + V((0, 0, 0.9)), speed=0.12, color=["cream", "yellow", "peach"],
                                size=0.012, life=4.5, spread=(1, 1, 0.6), push=(0.12, 0.05, 0.03), jitter=2.4)
            if st.pulse(9):
                self.leaves.emit(1, f + V((-2.5 + 5 * rand(int(t * 24), 3), 2.5, 4.0)), speed=0.3,
                                 color=["leaf", "moss", "lime", "gold"], size=0.035, life=6.0, spread=(1, 1, 0.3),
                                 push=(0.6, -0.2, 0), jitter=1.5)
        cam = np.array(tuple(self.st.cam.matrix_world.translation), dtype=np.float32)
        for cloud in (self.motes, self.leaves):           # nic nesmí prolétnout těsně před objektivem
            near = np.linalg.norm(cloud.pos - cam, axis=1) < 1.2
            cloud.base[near] = 0.0
        self.birds.size[:] = 0.0
        if birds:
            for i in range(self.birds.count):
                phase = t * 0.9 + i * 0.37
                row, side = divmod(i, 2)
                lead = V((-30 + t * 3.2, 34.0, 15.0 + 0.6 * math.sin(t * 0.7)))
                offset = V((-1.1 * (i // 2 + 1), (1 if side else -1) * 0.9 * (i // 2 + 1), 0)) if i else V((0, 0, 0))
                self.birds.pos[i] = lead + offset + V((0, 0, 0.12 * math.sin(phase * 7)))
                self.birds.size[i] = 0.12 + 0.05 * abs(math.sin(phase * 7))

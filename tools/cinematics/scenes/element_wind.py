"""Vítr – vize při odemčení živlu. Jasný den, plující mraky, vlny v trávě, listí ve spirále; kamera letí s větrem.

Místo: louka jižně od Oltáře Sebe v prologu. Vítr fouká od východu k západu podél řeky, učeň mu stojí v cestě a dívá se po
něm, k Adině věži a ke dvěma cvičným figurínám. Obě stojí s učněm v jedné přímce, protože vítr zasáhne i cíl za prvním.

   0,0–5,6   LET S VĚTREM: z výšky nad korunami dolů k řece a nízko nad trávou, kterou předbíhají vlny, až za učně.
   5,6–8,6   TVÁŘ: zavřené oči, kolem hlavy obkrouží jediný list. Učeň ho najde pohledem, nastaví dlaň a list nad ní zůstane.
   8,6–11,4  OKO VÍRU (nadhled z pravé strany, kamera se otáčí proti víru a stoupá): tráva se položí do kruhů, listí kolem
             se zvedá ze země; učeň zvedá dlaň i hůl, hůl je od kamery odvrácená.
  11,4–16,2  VÍR – vrchol (podhled zepředu, oblet zleva doprava): vítr učně zvedne, rozpaží do V k nebi (nejdřív volná dlaň,
             pak hůl), tři prameny listí stoupají, mraky se otáčejí s nimi. Na konci se vír stáhne do hole a učeň dosedne.
  16,2–19,2  JEDINÝ PORYV: úder holí zepředu zprava (hůl má učeň na odvrácené straně), kamera pak jede s poryvem podél
             řady: projde první figurínou a zasáhne i druhou.
  19,2–22,0  KLID: listí se snáší, jeden list dosedne učni do dlaně, úsměv; vítr ho vezme a kamera ho sleduje k nebi.

Kamera nikdy nestojí na straně hole (vlevo od učně), aby hůl ani předloktí nekryly tvář; kolem figurín je kamera na
severní straně řady (jih je u řeky, sever u věže – kamera stojí na dlažbě, ne ve věži).
Lint (--dry): bez chyb; jediné varování „hit mimo obraz" v pátém záběru je záměr – kamera odjede s poryvem k figurínám
a dozvuk úderu (zpětný ráz) už učně neukazuje.
"""
import math

import bpy
import numpy as np

from film import fx, kit, nature, vfx
from film.props import Target
from film.puppet import Actor
from film.timeline import clamp, ease, key, lerp, noise, path, ramp, rand
from film.world import Location
from scenes._logo import Clouds, _boxes

V, TAU = kit.Vector, math.tau

META = {
    "id": "element_wind", "duration": 22.0, "order": 506,
    "title": {"cs": "Vítr", "en": "Wind"},
    "trigger": "element:wind",
    "locations": ["prologue"],
    "captions": [(17.0, 20.6, "Vítr zasáhne i cíl za prvním.", "Wind hits the target behind the first.")],
    "sound": {"music": {"file": "mountains.ogg", "gain": 0.5, "fade_in": 1.0, "fade_out": 1.6}},
}

#: Začátky záběrů.
FLY, FACE, EYE, STORM, STRIKE, CALM, END = 0.0, 5.6, 8.6, 11.4, 16.2, 19.2, 22.0
HOME = V((18.3, -12.6, 0.0))                 # kde učeň stojí
DUMMIES = (V((13.5, -11.5, 0.0)), V((9.6, -10.606, 0.0)))
LINE = (DUMMIES[0] - HOME).normalized()      # učeň → první → druhá figurína
FACING = math.degrees(math.atan2(LINE.y, LINE.x))
WIND = np.array((-0.995, 0.10), np.float32)  # od východu k západu
LIFT = 12.1                                  # vítr učně zvedne
GATHER = 14.9                                # vír se začne stahovat do hole
RELEASE = 17.3                               # poryv opustí hůl
SPEED = 8.5                                  # rychlost poryvu (m/s)
AWAKE = 6.55                                 # učeň otevře oči
PUFF = 21.0                                  # vítr vezme list z dlaně


def local(x: float, y: float, z: float) -> kit.Vector:
    """Bod v soustavě učně: x dopředu, y doleva."""
    return HOME + LINE * x + V((-LINE.y, LINE.x, 0.0)) * y + V((0, 0, z))


def around(angle: float, far: float, z: float) -> kit.Vector:
    a = math.radians(angle)
    return HOME + V((math.cos(a) * far, math.sin(a) * far, z))


def front(t: float) -> float:
    """Jak daleko od hole je čelo poryvu."""
    return SPEED * max(0.0, t - RELEASE)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---- louka -----------------------------------------------------------------------------------------------------------

class Meadow:
    """Tráva z mapy, hustší než ve hře (tatáž stébla ještě dvakrát vedle sebe). Vlny běží po větru, kolem učně se stébla položí
    do kruhů a poryv v trávě nechá brázdu. Ohnutá stébla zesvětlají, takže je vlna vidět i z výšky."""

    def __init__(self, st, grass, rows) -> None:
        self.level, self.swirl, self.reach = 1.0, 0.0, 1.0
        old = grass.data
        co = np.zeros(len(old.vertices) * 3, np.float32)
        old.vertices.foreach_get("co", co)
        loops = np.zeros(len(old.loops), np.int32)
        old.loops.foreach_get("vertex_index", loops)
        layer = old.color_attributes["Color"]
        tint = np.zeros((len(old.vertices) if layer.domain == "POINT" else len(old.loops)) * 4, np.float32)
        layer.data.foreach_get("color", tint)
        tint = tint.reshape(-1, 4)
        if layer.domain == "POINT":
            tint = tint[loops]
        blades, tint = co.reshape(-1, 3)[loops].reshape(-1, 3, 3), tint.reshape(-1, 3, 4)
        world = np.array(grass.matrix_world, np.float32)
        blades = blades @ world[:3, :3].T + world[:3, 3]
        every, tints = [blades], [tint]
        for shift in ((0.31, 0.17), (-0.19, 0.28)):
            more = blades.copy()
            more[:, :, 0] += shift[0]
            more[:, :, 1] += shift[1]
            keep = np.array([y < 0 and -y < len(rows) and 0 <= x < len(rows[0]) and rows[int(-y)][int(x)] in ".,"
                             for x, y, _ in more.mean(axis=1)])
            every.append(more[keep])
            tints.append(tint[keep])
        self.rest, self.tint = np.concatenate(every).reshape(-1, 3), np.concatenate(tints).reshape(-1, 4)
        shape = self.rest.reshape(-1, 3, 3)
        self.high = self.rest[:, 2] - np.repeat(shape[:, :, 2].min(axis=1), 3)
        root = np.repeat(shape.mean(axis=1), 3, axis=0)[:, :2]
        off = root - np.array(HOME[:2], np.float32)
        self.far = np.hypot(off[:, 0], off[:, 1]) + 1e-3
        self.out, self.angle = off / self.far[:, None], np.arctan2(off[:, 1], off[:, 0])
        way = np.array(LINE[:2], np.float32)
        self.along, self.aside = off @ way, off @ np.array((-way[1], way[0]), np.float32)
        self.phase = root @ WIND / 6.0 * TAU
        self.cross = root @ np.array((-WIND[1], WIND[0]), np.float32)
        self.mesh = bpy.data.meshes.new("louka")
        self.mesh.from_pydata(self.rest.tolist(), [], np.arange(len(self.rest)).reshape(-1, 3).tolist())
        self.mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        st.add("louka", self.mesh, st.toon, shadow=False)
        grass.hide_render = True
        st.tickers.append(self)

    def tick(self, st) -> None:
        t = st.time
        ph = self.phase - t * 4.4
        wave = np.clip(0.50 + 0.62 * np.sin(ph + 0.6 * np.sin(self.cross * 0.8 + t * 0.7)) + 0.16 * np.sin(ph * 2.3 + self.cross), 0.05, None)
        flutter = 0.10 * np.sin(t * 11.0 + self.cross * 13.0 + self.phase * 3.0)
        calm = 1.0 - min(1.0, self.swirl) * np.exp(-(self.far / (self.reach * 1.3)) ** 2)
        push = WIND[None] * ((wave + flutter) * self.level * calm)[:, None]
        if self.swirl > 0.01:                                 # kruhy kolem učně, po směru víru
            power = self.swirl * np.exp(-(self.far / self.reach) ** 4)
            ring = 0.85 + 0.55 * np.sin(self.angle * 3 + self.far * 1.9 + t * 6.0) + flutter
            turn = np.stack([self.out[:, 1], -self.out[:, 0]], 1) + self.out * 0.35
            push += turn * (power * ring)[:, None]
        blast = t - LIFT
        if 0 < blast < 1.6:                                   # vítr se opře do země a rozběhne se od něj kruh
            push += self.out * (1.7 * (1 - blast / 1.6) * np.exp(-((self.far - 6.5 * blast) / 0.9) ** 2))[:, None]
        run = front(t)
        if run > 0:                                           # brázda za poryvem se zvolna narovnává
            gap = self.along - run
            trail = np.where(gap > 0, np.exp(-(gap / 0.5) ** 2), np.exp(np.minimum(gap, 0) / 2.6)) * (self.along > -0.3)
            push += np.array(LINE[:2], np.float32)[None] * (2.0 * np.exp(-(self.aside / 0.9) ** 2) * trail)[:, None]
        size = np.hypot(push[:, 0], push[:, 1])
        push *= (np.minimum(size, 1.7) / (size + 1e-6))[:, None]
        size = np.minimum(size, 1.7)
        co = self.rest.copy()
        co[:, :2] += push * (self.high * 0.62)[:, None]
        co[:, 2] -= self.high * 0.30 * size * size / 1.7
        self.mesh.vertices.foreach_set("co", co.ravel())
        color = self.tint.copy()
        color[:, :3] *= (0.92 + 0.55 * np.clip(size - 0.45, 0, 1.0) * np.clip(self.high / 0.12, 0.25, 1))[:, None]
        self.mesh.color_attributes["Color"].data.foreach_set("color", color.ravel())
        self.mesh.update()


# ---- listí a vzduch --------------------------------------------------------------------------------------------------

class Storm:
    """Listí víru a poryvu: leží v trávě → zvedne se → stoupá ve třech pramenech → stáhne se k holi → letí ve šroubovici po
    přímce. Mezi listím běží světlé prameny vzduchu."""

    COUNT = 780

    def __init__(self, st) -> None:
        self.soft = fx.Soft(st, self.COUNT, "leaf", "lit", manual=True, near=1.5, max_screen=0.045, flutter=1.3, name="storm")
        self.air = fx.Trails(st, 900, "mix", near=0.6, name="air")
        self.r = r = np.random.default_rng(21).random((self.COUNT, 7)).astype(np.float32)
        names = np.array([kit.col(c) for c in ("lime", "leaf", "gold", "amber", "lime", "glow")], np.float32)
        self.color = names[(r[:, 6] * len(names)).astype(int) % len(names)]
        self.color[:, :3] *= 1.25
        self.arm = np.arange(self.COUNT) % 3
        far, a = 0.9 + 6.0 * np.sqrt(r[:, 0]), r[:, 1] * TAU
        self.lie = np.stack([HOME.x + np.cos(a) * far, HOME.y + np.sin(a) * far, 0.05 + 0.1 * r[:, 2]], 1)
        self.wake = EYE + 0.15 + far * 0.32 + r[:, 3] * 0.9
        self.soft.param[:] = r[:, 2]

    @staticmethod
    def helix(arm, h, t: float):
        """Pramen víru: úhel a poloměr ve výšce h."""
        return arm * TAU / 3 + h * 0.62 - t * 2.5, 1.25 + 0.13 * h + 0.010 * h * h

    def update(self, t: float, tip) -> None:
        r = self.r
        self.air.clear()
        self.soft.visible = EYE <= t < CALM
        if not self.soft.visible:
            return
        top = key(t, [(EYE, 0.7), (STORM, 1.8), (STORM + 3.2, 15.0), (GATHER, 15.0), (STRIKE, 2.2)], "sine")
        rise = (r[:, 4] + 0.13 * t) % 1.0
        h = 0.25 + rise * top
        angle, far = self.helix(self.arm, h, t)
        angle = angle + (r[:, 5] - 0.5) * 0.75
        far = far * (0.92 + 0.35 * r[:, 2])
        spin = np.stack([HOME.x + np.cos(angle) * far, HOME.y + np.sin(angle) * far, h], 1)
        up = smooth((t - self.wake) / 1.5)
        pos = self.lie * (1 - up[:, None]) + spin * up[:, None]
        edge = np.clip(np.minimum(rise, 1 - rise) * 14, 0, 1) * up + (1 - up)
        size = (0.045 + 0.040 * r[:, 2]) * edge
        pull = clamp((t - GATHER) / (STRIKE + 0.7 - GATHER))
        if pull > 0:                                          # stahuje se k hlavici hole
            w = smooth(pull * 1.7 - 0.7 * r[:, 3])
            a = self.arm * TAU / 3 + r[:, 1] * 2.0 - t * 6.5
            near = 0.16 + 0.30 * r[:, 0]
            ball = np.array(tuple(tip), np.float32) + np.stack([np.cos(a) * near, np.sin(a) * near, (r[:, 5] - 0.5) * 0.5], 1)
            pos = pos * (1 - w[:, None]) + ball * w[:, None]
            size = size * (1 - w) + 0.036 * w * (r[:, 4] < 0.5)
        run = front(t)
        if run > 0:
            s = run - 3.4 * r[:, 0] ** 1.4
            wide = 0.24 + 0.22 * r[:, 2] + 0.05 * np.clip(run - s, 0, 3)
            pos = self._drill(np.maximum(s, 0), self.arm * TAU / 3, wide, t)
            size = (0.045 + 0.035 * r[:, 2]) * np.clip(s * 2.0, 0, 1)
        self.soft.show(pos.astype(np.float32), size.astype(np.float32), self.color)
        self.soft.rot[:] = r[:, 0] * TAU + t * (2.0 + 3.0 * r[:, 4]) * np.sign(r[:, 3] - 0.5)
        self.soft.age[:] = t * (0.8 + 0.8 * r[:, 1])
        self._ribbons(t, top, pull, run)

    @staticmethod
    def _drill(s, turn, wide, t: float):
        """Bod šroubovice poryvu: s metrů od hole, wide od osy."""
        a = turn + s * 1.9 - t * 9.0
        start, side = np.array(HOME + V((0, 0, 1.0)) + LINE * 0.8, np.float32), np.array((-LINE.y, LINE.x, 0), np.float32)
        pos = start + np.array(LINE, np.float32) * s[:, None] + side * (np.cos(a) * wide)[:, None]
        pos[:, 2] += np.sin(a) * wide
        return pos

    def _ribbons(self, t: float, top: float, pull: float, run: float) -> None:
        tone = np.array(kit.mix("white", "ice", 0.35)[:3], np.float32)
        power = ramp(t, EYE + 0.9, STORM + 1.0) * (1 - pull) ** 2
        if run <= 0 and power > 0.01:
            for k in range(9):                                # kus šroubovice, který stoupá
                span = 0.30 + 0.12 * (k % 3)
                low = ((k * 0.37 + t * 0.20) % (1.0 + span)) - span
                u = np.linspace(low, low + span, 26)
                h = 0.2 + np.clip(u, 0, 1) * top
                a, far = self.helix(k % 3 + 0.5, h, t)
                far = far * (1.0 + 0.10 * (k % 4))
                pts = np.stack([HOME.x + np.cos(a) * far, HOME.y + np.sin(a) * far, h], 1)
                fade = np.sin(np.linspace(0, math.pi, 26)) * ((u > 0) & (u < 1)) * power
                self.air.line(pts, 0.03 + 0.10 * fade, np.concatenate([np.tile(tone, (26, 1)), (0.62 * fade)[:, None]], 1))
        elif run > 0:
            for k in range(6):
                s = np.linspace(max(0.0, run - 4.2 + 0.4 * k), run, 30)
                pts = self._drill(s, k * TAU / 6, (0.16 + 0.07 * (k % 3)) * np.linspace(1.5, 0.25, 30), t)
                fade = np.linspace(0, 1, 30) ** 0.8
                self.air.line(pts, 0.04 + 0.12 * fade, np.concatenate([np.tile(tone, (30, 1)), (0.85 * fade)[:, None]], 1))


class Streaks:
    """Dlouhé pruhy větru, které v prvním záběru předbíhají kameru."""

    def __init__(self, st) -> None:
        self.air = fx.Trails(st, 400, "mix", near=0.9, name="streaks")

    def draw(self, t: float, power: float) -> None:
        self.air.clear()
        if power <= 0.01:
            return
        tone = np.array(kit.mix("white", "ice", 0.3)[:3], np.float32)
        for k in range(9):
            pace, lane = 7.0 + 2.5 * rand(k, 3), -14.2 + 5.5 * (rand(k, 4) - 0.35)
            head = 33.0 - ((t * pace + 30 * rand(k, 5)) % 30.0)
            x = np.linspace(head + 3.6, head, 22)
            z = 0.75 + 1.7 * rand(k, 6) + 0.16 * np.sin(x * 1.1 + k) + np.clip(x - 24, 0, 9) * 0.45
            y = lane + 0.28 * np.sin(x * 0.8 + k * 2)
            fade = np.sin(np.linspace(0, math.pi, 22)) * power * clamp((33.0 - head) / 3) * clamp((head - 4.0) / 3)
            self.air.line(np.stack([x, y, z], 1), 0.015 + 0.05 * fade, np.concatenate([np.tile(tone, (22, 1)), (0.55 * fade)[:, None]], 1))


class Leaf:
    """Jediný list, který učně najde: obkrouží mu hlavu a zůstane nad dlaní; na konci mu do ní dosedne a odletí k nebi."""

    def __init__(self, st) -> None:
        half = [(0.0, -0.50, 0.0), (0.18, -0.32, 0.03), (0.30, -0.08, 0.07), (0.25, 0.16, 0.08), (0.12, 0.38, 0.05), (0.0, 0.56, 0.07)]
        verts, faces, colors = [], [], []
        for side in (1, -1):
            for (x0, y0, z0), (x1, y1, z1) in zip(half, half[1:]):
                faces.append(tuple(range(len(verts), len(verts) + 4)))
                verts += [(0, y0, z0 * .25), (0, y1, z1 * .25), (x1 * side, y1, z1), (x0 * side, y0, z0)]
                colors.append("lime" if side > 0 else "leaf")
        faces.append(tuple(range(len(verts), len(verts) + 4)))
        verts += [(-0.02, -0.80, 0.05), (0.02, -0.80, 0.05), (0.024, -0.48, 0.0), (-0.024, -0.48, 0.0)]
        colors.append("moss")
        mesh = bpy.data.meshes.new("list")
        mesh.from_pydata([V(v) * 0.26 for v in verts], [], faces)
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        for poly, name in zip(mesh.polygons, colors):
            for loop in poly.loop_indices:
                layer.data[loop].color = tuple(1.3 * c for c in kit.col(name)[:3]) + (1.0,)
        self.obj = st.add("list", mesh, st.toon)
        self.at = HOME + V((0, 0, 1.5))

    def put(self, at, yaw: float, roll: float, pitch: float) -> None:
        self.at, m, r = V(at), kit.Matrix, math.radians
        self.obj.matrix_world = m.Translation(self.at) @ m.Rotation(r(yaw), 4, "Z") @ m.Rotation(r(roll), 4, "Y") @ m.Rotation(r(pitch), 4, "X")


class Sky(Clouds):
    """Hranaté mraky, které plují po větru; ve víru se otáčejí kolem učně a rozestoupí se nad ním."""

    def turn(self, t: float, spin: float, apart: float) -> None:
        points = self.points + np.array(tuple(self.drift), np.float32) * t
        middle = np.stack([points[self.owner == k].mean(axis=0) for k in range(self.owner.max() + 1)])
        off = middle[:, :2] - np.array(HOME[:2], np.float32)
        far = np.hypot(off[:, 0], off[:, 1]) + 1e-3
        a = np.arctan2(off[:, 1], off[:, 0]) - spin * np.exp(-far / 160.0)
        wide = np.sqrt(far ** 2 + (apart * 55.0) ** 2)
        move = np.stack([np.cos(a) * wide - off[:, 0], np.sin(a) * wide - off[:, 1], np.zeros(len(far))], 1)
        verts, _ = _boxes((points + move[self.owner]).astype(np.float32), self.sizes)
        self.mesh.vertices.foreach_set("co", verts.ravel())
        self.mesh.update()


# ---- stavba ----------------------------------------------------------------------------------------------------------

def surround(st, rows) -> None:
    """Řídký les a kopce za okrajem mapy; pruh, kterým přilétá kamera, zůstane volný."""
    trees, wide = [], len(rows[0])
    for z in range(-10, len(rows) + 10):
        for x in range(-12, wide + 14):
            n = (x + 40) * 97 + z * 31
            if (-1 <= x <= wide and -1 <= z <= len(rows)) or rand(n, 1) > 0.42 or (x > 24 and 12 <= z <= 20):
                continue
            kind = f"conifer_{int(rand(n, 2) * 2.99)}" if rand(n, 3) < 0.45 else f"tree_{int(rand(n, 2) * 2.99)}"
            obj = st.model(kind, (x + rand(n, 4), -(z + rand(n, 5)), 0.0), 360 * rand(n, 6), 0.85 + 0.6 * rand(n, 7))
            if max(-x, x - wide, -z, z - len(rows)) < 5:
                trees.append(obj)
    st.wind(trees, 2.2)
    for name, azimuth, far, size in (("far_hills_0", 15, 120, 1.3), ("far_mountain_0", 62, 170, 1.0), ("far_hills_1", 105, 115, 1.2),
                                     ("far_mountain_1", 150, 165, 1.1), ("far_hills_0", 196, 110, 1.2), ("far_mountain_2", 238, 170, 1.0),
                                     ("far_hills_1", 285, 115, 1.2), ("far_mountain_0", 330, 175, 1.0)):
        a = math.radians(azimuth)
        st.model(name, (13 + math.cos(a) * far, -10.5 + math.sin(a) * far, -0.6), azimuth + 180, size)


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    rows = [r for r in (kit.GAME / "data" / "maps" / "prologue.txt").read_text(encoding="utf-8").splitlines() if r]
    surround(st, rows)
    bpy.context.view_layer.update()
    place.flora.sway(1.7, HOME, 40.0, wind=tuple(WIND))
    nature.mow(place.grass, HOME, 0.28, 0.35)
    st.meadow = Meadow(st, place.grass, rows)
    spots = []
    for k in range(34):
        a, far = TAU * (k + 0.6 * rand(k, 11)) / 17, 75 + 150 * rand(k, 12)
        spots.append((HOME.x + math.cos(a) * far, HOME.y + math.sin(a) * far, 24 + 0.16 * far + 16 * rand(k, 13), 15 + 17 * rand(k, 14)))
    st.clouds = Sky(st, spots, drift=(-2.4, 0.3), seed=5)
    nature.CloudShadows(st, size=15.0, coverage=0.36, speed=5.5, direction=tuple(WIND), amount=0.55, seed=2)
    nature.Birds(st, (12.0, 10.0, 0.0), height=15.0, radius=34.0, count=5, seed=4)
    pond = next(o for o in place.objects if o.type == "MESH" and o.name.startswith("FILMWATER"))
    nature.WaterLife(st, pond, HOME, 20.0, rings=0, glints=70)
    st.blown = vfx.Leaves(st, extent=(13, 13, 5), count=80, colors=("lime", "leaf", "gold", "amber"), wind=(-4.2, 0.4, 0.1), fall=0.25,
                          size=0.055, seed=8)
    st.falling = vfx.Leaves(st, center=HOME + V((0, 0, 2.2)), extent=(9, 9, 5), count=70, colors=("lime", "leaf", "gold", "amber"),
                            wind=(-0.55, 0.1, 0.0), fall=0.55, size=0.06, seed=9)
    st.storm, st.streaks, st.leaf = Storm(st), Streaks(st), Leaf(st)
    st.dummies = [Target(st, at, FACING + 180, model="dummy") for at in DUMMIES]
    st.struck = set()
    for at in DUMMIES:
        vfx.Impact(st, "wind", at + V((0, 0, 1.0)), RELEASE + ((at - HOME).length - 0.8) / SPEED)

    # ---- učeň
    st.hero = hero = Actor(st, "hero", seed=6).at(HOME, FACING)
    hero.do(0, "expression", eyes="closed", mouth="neutral", brows=(0.1, 0.0))
    hero.do(0, "pose", lean=-3, nod=0.15, blend=0.05)
    hero.do(AWAKE, "expression", eyes="wide", mouth="o", brows=(0.6, -0.1))
    hero.do(AWAKE + 0.9, "expression", eyes="open", mouth="smile", brows=(0.35, 0.0))
    hero.do(EYE, "expression", eyes="wide", mouth="o", brows=(0.6, -0.2))
    hero.do(EYE + 1.4, "expression", eyes="open", mouth="smile", brows=(0.2, 0.2))
    hero.do(STORM + 0.2, "pose", crouch=0.28, lean=5, blend=0.4)                    # vítr se do něj opře, zapře se
    hero.do(LIFT, "pose", lean=-7, heels=1.0, blend=0.5)
    hero.do(LIFT, "expression", eyes="wide", mouth="open", brows=(0.8, -0.2))
    hero.do(LIFT + 1.4, "expression", eyes="happy", mouth="grin", brows=(0.5, 0.0))
    hero.do(STRIKE - 0.45, "pose", crouch=0.35, lean=6, blend=0.3)
    hero.do(STRIKE - 0.6, "expression", eyes="open", mouth="neutral", brows=(-0.4, 0.8))
    hero.do(STRIKE + 0.05, "pose")
    hero.do(RELEASE - 1.1, "cast", DUMMIES[0], form="heavy", length=2.2, strength=0.88)
    hero.do(CALM, "expression", eyes="open", mouth="smile", brows=(0.3, 0.0))
    hero.do(CALM + 1.3, "expression", eyes="happy", mouth="grin", brows=(0.4, 0.0))

    # ---- světlo: jasné dopoledne, slunce od jihozápadu, sytá obloha
    st.sun(232, 40, (1.0, 0.93, 0.78), 1.55, (0.27, 0.33, 0.44), 1.08)
    st.rimlight(40, 24, "white", 0.35)
    st.sky((0.60, 0.80, 0.90), (0.055, 0.22, 0.58), (0.19, 0.46, 0.80))
    st.fog(0.55, 25.0, 260.0, (0.52, 0.72, 0.84))
    st.contrast(0.01, 0.86)
    st.painted_clouds(0.0)
    st.grade((1.0, 1.02, 1.0))
    st.hero_light(key=1.2, rim=1.3, fill=1.2)


# ---- snímek ----------------------------------------------------------------------------------------------------------

def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    st.streaks.draw(t, 1.0 - ramp(t, 4.6, FACE))
    st.blown.visible = t < FACE
    st.falling.visible = t >= CALM
    st.storm.update(t, st.hero.staff_top())
    st.clouds.turn(t, 0.95 * ramp(t, STORM, STRIKE + 0.4, "sine"), ramp(t, STORM + 0.6, GATHER + 0.6))
    m = st.meadow
    m.level = key(t, [(0, 1.15), (FACE, 1.0), (EYE, 0.8), (STORM, 0.7), (STORM + 1.5, 1.25), (STRIKE, 0.9), (CALM, 0.55), (END, 0.8)], "sine")
    m.swirl = key(t, [(EYE, 0.0), (EYE + 1.3, 0.9), (STORM + 1.0, 1.25), (GATHER, 1.2), (RELEASE - 0.2, 0.0)], "sine")
    m.reach = key(t, [(EYE, 0.8), (STORM, 3.2), (STORM + 2.0, 5.5), (GATHER, 5.5), (STRIKE, 2.0)], "sine")
    shoot(st, t)
    st.fade(max(1 - ramp(t, 0.0, 0.7, "sine"), ramp(t, END - 0.6, END - 0.05, "sine")), "white")


def act(st, t: float) -> None:
    hero = st.hero
    # --- vznášení: rozjede se zvolna, nahoře se pohupuje, dosedne měkce
    hop = key(t, [(LIFT, 0.0), (LIFT + 1.7, 1.35), (GATHER, 1.6), (STRIKE - 0.35, 0.0)], "sine")
    hop += 0.07 * math.sin(t * 2.6) * clamp(hop)
    hero.set(hop=max(0.0, hop))
    up = V((0, 0, hop))

    # --- ruce
    palm = local(0.48, -0.06, 0.86) if t >= CALM else local(0.36, -0.20, 0.98)
    if FACE + 1.2 <= t < EYE or t >= CALM + 0.1:
        hero.set(reach_b=tuple(palm), hand_b="open", wrist_b=(0, 82))
    elif EYE <= t < LIFT:                                     # hůl a dlaň jdou vzhůru, vítr za nimi
        w = ramp(t, EYE + 0.5, EYE + 1.9)
        hero.set(reach_b=tuple(local(0.30, -0.28 - 0.18 * w, 0.95 + 0.42 * w)), hand_b="open")
        hero.set(reach_a=tuple(local(0.22 - 0.12 * w, 0.32 + 0.22 * w, 0.72 + 0.45 * w)), staff_plant=False)
    elif LIFT <= t < STRIKE - 0.3:                            # rozpaží do V k nebi: nejdřív volná dlaň, pak hůl
        wb, wa, sway = ramp(t, LIFT, LIFT + 1.1, "sine"), ramp(t, LIFT + 0.5, LIFT + 1.7, "sine"), 0.05 * math.sin(t * 2.1)
        close = ramp(t, GATHER + 0.2, STRIKE - 0.4, "sine")  # vír se stahuje: obě ruce jdou k holi před tělo
        hero.set(reach_b=tuple(local(lerp(0.30, 0.06, wb) + 0.14 * close, lerp(-0.46, -0.58, wb) + 0.26 * close,
                                     lerp(1.37, 1.50, wb) + sway - 0.22 * close) + up), hand_b="open")
        hero.set(reach_a=tuple(local(lerp(0.10, 0.06, wa) + 0.14 * close, lerp(0.54, 0.60, wa) - 0.28 * close,
                                     lerp(1.17, 1.48, wa) - sway - 0.20 * close) + up), staff_plant=False)
    elif t < CALM:                                            # hůl zůstane v ruce až do úderu, ať se neopře o zem a neškubne
        hero.set(staff_plant=False)
    drift_leaf(st, t, palm)

    # --- pohled
    head = HOME + V((0, 0, 1.28))
    if t < AWAKE - 0.1:
        hero.watch(head + LINE * 5 + V((0, 0, 0.3)))
    elif t < EYE or t >= CALM:
        hero.watch(st.leaf.at)
    elif t < STORM:
        hero.watch(around(FACING + 70 * math.sin((t - EYE) * 1.5), 2.2, 1.0 + 1.3 * ramp(t, EYE + 0.6, STORM)))
    elif t < GATHER:
        hero.watch(HOME + LINE * 5 + V((0, 0, 1.6 + 2.6 * ramp(t, STORM, LIFT + 1.2))) + up)
    else:
        hero.watch(DUMMIES[0] + V((0, 0, 1.0)))

    # --- figuríny
    for k, dummy in enumerate(st.dummies):
        if k not in st.struck and front(t) >= (DUMMIES[k] - HOME).length - 0.8:
            st.struck.add(k)
            dummy.hit(LINE, 1.0 if k == 0 else 0.9)


def drift_leaf(st, t: float, palm) -> None:
    leaf, hero = st.leaf, st.hero
    leaf.obj.hide_render = not (FACE <= t < EYE or t >= CALM)
    if t < EYE:                                               # obkrouží hlavu zezadu, zastaví se před očima a sjede nad dlaň
        w = ramp(t, FACE, AWAKE + 0.9, "sine")
        a = math.radians(FACING) - 0.5 + 5.2 * (1 - w)
        ring = HOME + V((math.cos(a), math.sin(a), 0)) * lerp(0.80, 0.52, w) + V((0, 0, 1.28 + 0.16 * math.sin(t * 3.1)))
        hover = palm + V((0.07 * math.cos(t * 4), 0.07 * math.sin(t * 4), 0.24 + 0.03 * math.sin(t * 5)))
        leaf.put(ring.lerp(hover, ramp(t, AWAKE + 0.5, AWAKE + 1.5)), math.degrees(a) + 90 + t * 60, 28 * math.sin(t * 5.2),
                 24 * math.sin(t * 3.9 + 1))
    elif t >= CALM:                                           # kolébá se dolů, dosedne do dlaně, vítr ho vezme
        w = clamp((t - CALM) / 1.35)
        side, tilt = math.sin(w * 8.5) * 0.20 * (1 - w), 34 * math.cos(w * 8.5) * (1 - w)
        rest = hero.hand_world("b") + LINE * 0.07 + V((0, 0, 0.10))
        right = V((LINE.y, -LINE.x, 0.0))                     # list přilétá z pravé strany učně, mimo tvář
        at = (palm + right * (0.48 * (1 - w) + side) + LINE * (0.06 * side) + V((0, 0, 0.11 + 0.46 * (1 - w)))).lerp(
            rest, ramp(t, CALM + 0.7, CALM + 1.35))
        fly = t - PUFF
        if fly > 0:                                           # vzhůru a doprava od učně, ne přes obličej
            o = path(fly, [(0, (0, 0, 0)), (0.3, (0.08, 0.16, 0.18)), (0.65, (0.18, 0.48, 0.85)), (1.0, (0.10, 0.75, 1.9))])
            at = rest + LINE * o[0] + right * o[1] + V((0, 0, o[2]))
            tilt = 40 * math.sin(fly * 9)
        leaf.put(at, 40 - 30 * w + max(0.0, fly) * 320, tilt + 6 - 38 * w, 12 * (1 - w) + 0.6 * tilt)   # v dlani napříč, plochou ke kameře


def shoot(st, t: float) -> None:
    hero = st.hero
    shake = V((noise(t * 0.8, 3), noise(t * 0.7, 8), noise(t * 0.9, 12) * 0.6))
    st.focus(None)
    if t < FACE:
        # po větru: přes koruny k řece, nízko nad trávou za učně; u něj kamera zpomalí
        at = V(path(t, [(0.0, (34.0, -18.0, 7.2)), (1.7, (27.6, -16.7, 4.9)), (3.0, (23.4, -15.5, 1.9)), (4.1, (21.3, -15.3, 1.18)),
                        (FACE, (20.2, -15.6, 1.08))]))
        look = V((13.0, -11.0, 1.2)).lerp(HOME + V((-0.9, 0.6, 1.30)), ramp(t, 2.0, 4.8, "sine"))
        st.camera(at + shake * 0.03, look, key(t, [(0, 62), (2.6, 58), (FACE, 46)], "sine"),
                  roll=key(t, [(0, 0), (1.8, -5), (3.6, 3), (FACE, 0)], "sine"))
    elif t < EYE:
        w = ease((t - FACE) / (EYE - FACE), "sine")
        at = around(FACING + 24 - 8 * w, 2.85 - 0.30 * w, 1.22)
        st.camera(at + shake * 0.012, HOME + V((-0.16, 0.05, 1.20)), 40)
        st.focus((hero.head_world() - at).length, 2.0)
    elif t < STORM:
        # shora z pravé strany (hůl je vlevo, od kamery): kruhy v trávě; kamera se otáčí proti víru a stoupá
        w = ease((t - EYE) / (STORM - EYE), "sine")
        st.camera(around(FACING - 55 + 75 * w, 2.5 + 0.7 * w, 4.4 + 2.2 * w), HOME + V((0, 0, 0.5)), 58)
    elif t < STRIKE:
        # podhled zepředu: oblet zleva doprava, kamera nikdy na boku, aby rozpažená ruka nekryla tvář
        w = ease((t - STORM) / (STRIKE - STORM), "sine")
        far = key(t, [(STORM, 3.3), (LIFT + 0.6, 3.6), (GATHER, 8.2), (STRIKE, 6.6)], "sine")
        z = key(t, [(STORM, 0.35), (LIFT + 0.5, 0.45), (GATHER + 0.3, 3.4), (STRIKE, 2.4)], "sine")
        aim = key(t, [(STORM, 1.15), (LIFT + 1.4, 2.5), (GATHER, 3.7), (STRIKE, 1.6)], "sine")
        st.camera(around(FACING + lerp(40.0, -12.0, w), far, z) + shake * 0.03, HOME + V((0, 0, aim)),
                  key(t, [(STORM, 52), (GATHER, 66), (STRIKE, 58)], "sine"))
    elif t < CALM:
        # úder zepředu zprava, pak jízda s poryvem po severní straně řady: první figurína → druhá
        w = ramp(t, RELEASE - 0.3, RELEASE + 1.0, "sine")
        at = local(2.6, -2.4, 1.05).lerp(local(6.9, -5.3, 1.65), w)
        look = local(0.1, 0.05, 1.0).lerp(local(7.2, 0.3, 0.85), w)
        st.camera(at + shake * 0.025, look, 44 + 12 * w)
    else:
        w = ease((t - CALM) / (END - CALM), "sine")
        at = around(FACING + 18 + 8 * w, 3.1 - 0.30 * w, 1.18)
        look = HOME + V((-0.12, 0.02, 1.14 + 2.6 * ramp(t, PUFF + 0.1, END + 0.15, "in")))
        st.camera(at + shake * 0.012, look, 42)
        st.focus((hero.head_world() - at).length, 2.4)

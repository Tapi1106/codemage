"""Nástup Hydry – Bažina Polí, aréna boss_r5. Zelené šero, mlha nad vodou, nízko nad obzorem velký jantarový měsíc a jeho odraz.

Hráč má pochopit, že Hydra je řada: hlavy jdou jedna po druhé, vždycky ve stejném pořadí – kdo ho zná, ví, která přijde teď.
Pravidlo se ve filmu ukáže pětkrát (mizející kameny, světla pod hladinou, vynoření, řev, výpady) a popáté už učeň ví dřív než hlava.
Tůň v severozápadním rohu arény tu přechází v otevřený mokřad za hranicí hřiště. Kamery stojí na jihovýchodní straně osy
učeň – Hydra: ona je vždycky vlevo vzadu proti měsíci, on vpředu.

   0,0–6,4   MOKŘAD: jeřáb shora k vodě; na ostrůvku v dálce stojí učeň a skočí na první kámen.
   6,4–10,2  PO KAMENECH: kamera těsně nad vodou před ním couvá na břeh. Skok, skok, skok.
  10,2–14,1  PÝCHA: poslední skok na břeh. Učeň stojí hrdě čelem k nám, vlevo za ním leží v řadě všechny tři kameny – a ten první
             se potopí. Žbluňk, učeň zpozorní a otočí se.
  14,1–20,0  Z VODY: dva zbylé kameny a kruhy po třetím, za nimi učeň na břehu. Nakloní hlavu. Zmizí druhý – trhne sebou.
             Zmizí poslední – o krok couvne a světlušky zhasnou. Kameny mizí ve stejném pořadí jako pak chodí hlavy.
  20,0–24,6  PŘES RAMENO: od hlavice hole se ostrost přesune na hladinu – tři kruhy v řadě a pod nimi tři světla.
  24,6–30,4  VYNOŘENÍ: jízda nad hladinou zleva doprava, před každou další hlavou je volné místo.
  30,4–37,6  ŘEV: podhled proti měsíci, pomalý oblet. Tělo se zvedne z vody a hlavy zařvou zleva doprava.
  37,6–39,8  UČEŇ: sprška a vítr, zapře se, a pak se rozběhne pryč od vody.
  39,8–42,7  NA MÍSTĚ BOJE: učeň doběhne na P, od tůně k němu míří hrboly v bahně a u B vyrazí tři krky.
  42,7–46,3  PRVNÍ, DRUHÁ: výpad vlevo, výpad vpravo, dva úskoky.
  46,3–48,2  TVÁŘ: učeň se otočí ke třetí hlavě dřív, než se pohne.
  48,2–49,9  TŘETÍ: napřáhne se a vyrazí. Tma přijde těsně před dopadem – hra pak zvedne Hydru z vody u B.
"""
import math

import bpy
import numpy as np

from film import kit, nature, rigs, vfx
from film.creature import Creature
from film.fx import Glow, Soft
from film.puppet import Actor
from film.timeline import ease, key, noise, path, ramp, rand, spline
from film.world import Location
from scenes.boss_two_headed_wolf import Moon, direction, once, paint_faces

V = kit.Vector

META = {
    "id": "boss_hydra", "duration": 50.0, "order": 104,
    "title": {"cs": "Hydra", "en": "The Hydra"},
    "trigger": "boss:hydra",
    "locations": ["boss_r5"],
    "captions": [
        (0.9, 5.2, "Hladina Bažiny Polí je až příliš klidná.", "The water of the Array Swamp lies far too still."),
        (42.8, 46.1, "Hydra útočí hlavou za hlavou.", "The Hydra strikes one head after another."),
        (46.35, 49.6, "Kdo zná pořadí, ví, která přijde teď.", "Know the order, and you know which comes next."),
    ],
    "sound": {"music": {"file": "boss_hydra.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.0}},
}

#: Začátky záběrů.
CRANE, HOPS, PRIDE, DEPTH, RINGS, RISE = 0.0, 6.4, 10.2, 14.1, 20.0, 24.6
ROAR, SPRAY, BURST, STRIKES, KNOW, LUNGE = 30.4, 37.6, 39.8, 42.7, 46.3, 48.2
DARK = 49.78                          # tma, pár snímků před dopadem třetí hlavy
RING_AT = (21.3, 22.2, 23.1)          # kruhy na hladině
HEAD_AT = (25.5, 26.9, 28.3)          # hlavy prorazí hladinu
VOICE_IN = 1.5                        # první tlama se otevře tak dlouho po začátku řevu
THROATS = (0.0, 0.55, 1.0)            # další hrdla, přesně jako hlas v sound/voices.py
HIT = (44.15, 45.45, 49.86)           # dopady výpadů
SNAP_IN = 1.2                         # od začátku výpadu do dopadu
REAR = 2.35                           # o kolik déle se napřahuje třetí hlava
WATER = -0.35                         # hladina tůně ze hry; stejnou výšku má mokřad za ní
LAIR = V((-1.2, 2.1, WATER))          # kde se Hydra vynoří
SHORE = V((2.45, -5.05, 0.0))         # kam učeň dojde
ISLET = V((-2.1, -1.75, 0.0))         # ostrůvek, odkud učeň vyskočí
STONES = (V((-.68, -2.35, 0)), V((.65, -2.75, 0)), V((1.75, -3.3, 0)))     # kameny zleva doprava
BANKSIDE = V((2.25, -4.55, 0.0))      # kam doskočí
LEAPS = ((4.70, 5.18, ISLET, STONES[0]), (7.40, 7.86, STONES[0], STONES[1]), (9.05, 9.51, STONES[1], STONES[2]),
         (10.80, 11.30, STONES[2], BANKSIDE))
SINK_AT = (12.6, 16.0, 17.75)        # kdy který kámen zmizí
NEAR = V((10.5, -8.9, 0.0))           # odkud u B dosáhne na učně
MOON = (112.0, 7.5, 5.4)
TONES = ("lime", "amber", "orchid")   # barvy očí zleva doprava


# ------------------------------------------------------------------------------------------------------------ mokřad
class Wetland:
    """Mokřad za severozápadním rohem: roh hrazení a svah za ním klesnou pod vodu a hladina tůně pokračuje k obzoru."""

    @staticmethod
    def corner(x, y) -> bool:
        """Políčka rohu, která jsou ve hře lem keřů kolem tůně."""
        return (-.1 < x < 1.02 and -4.02 < y < .1) or (-1.02 < y < .1 and -.1 < x < 4.02)

    def __init__(self, st, place) -> None:
        for obj in place.objects:
            if obj.type != "MESH" or not obj.name.startswith("FILMWORLD"):
                continue
            mesh = obj.data
            co = np.zeros(len(mesh.vertices) * 3, np.float32)
            mesh.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            x, y, z = co[:, 0], co[:, 1], co[:, 2]
            away = np.degrees(np.arctan2(y + 8, x - 10.5)) % 360
            outer = (x < -.5) | (x > 21.5) | (y > .5) | (y < -16.5)
            lake = outer & (away > 97) & (away < 214)
            co[lake, 2] = np.minimum(z[lake], -1.3)
            rest = outer & ~lake & (z > -3)
            co[rest, 2] = np.maximum(co[rest, 2], -.15)
            for poly in mesh.polygons:
                px, py, pz = poly.center
                if pz < .6 and self.corner(px, py):
                    for i in poly.vertices:
                        co[i, 2] = min(co[i, 2], -1.3)
            pond = (x > -1.1) & (x < 3.95) & (y > -3.95) & (y < 1.1) & (co[:, 2] < .6)      # zbytky břehu uvnitř tůně
            co[pond, 2] = np.minimum(co[pond, 2], -1.3)
            spit = (x > -1.1) & (x < 1.05) & (y > -5.1) & (y < -3.9) & (co[:, 2] < .6)       # cíp břehu, který by zakryl první kámen
            co[spit, 2] = np.minimum(co[spit, 2], -1.3)
            # vývoz mapy má v počátku souřadnic naskládané neumístěné stromy; tady by stály uprostřed hladiny
            stray = (np.abs(x) < 2.4) & (np.abs(y) < 2.4) & ((z > .02) | (x < .95) | (y > -.95))
            co[stray, 2] = np.minimum(z[stray], -1.3) - np.where(z[stray] > .02, 9.0, 0)
            mesh.vertices.foreach_set("co", co.ravel())
            mesh.update()
        self.moved = []
        for obj in place.flora.objects.values():            # keře v rohu ustoupí rákosu
            for v in obj.data.vertices:
                if (v.co.x < 1.0 and v.co.y > -6.1) or (v.co.y > -1.0 and v.co.x < 5.2):
                    v.co.z = -40.0
                for (x, y), new in (((2.5, -2.5), (5.3, -.9)), ((4.5, -5.5), (7.4, -3.4))):
                    if abs(v.co.x - x) < .6 and abs(v.co.y - y) < .6:       # dva stromy by stály mezi učněm a Hydrou
                        self.moved.append((obj.data, v.index, tuple(v.co)))
                        v.co.x, v.co.y = new
        level = WATER - .004
        mesh = bpy.data.meshes.new("mokrad")
        mesh.from_pydata([(-190, -60, level), (12, -60, level), (12, 190, level), (-190, 190, level)], [], [(0, 1, 2, 3)])
        st.add("water_mokrad", mesh, place.water_material, shadow=False)


    def trees_back(self) -> None:
        """Na místě boje už stojí stromy přesně jako ve hře."""
        for mesh, index, at in self.moved:
            mesh.vertices[index].co = at
            mesh.update()


class Reeds:
    """Rákos v trsech: stvoly se kloní po větru a uhýbají tomu, co se děje na vodě – push(místo, síla) je odfoukne od něj."""

    def __init__(self, st, clumps, seed: int = 0) -> None:
        verts, faces, colors, root, bend, reach = [], [], [], [], [], []
        n = 0
        for cx, cy, radius, count in clumps:
            for _ in range(count):
                n += 1
                a, r = math.tau * rand(n, seed + 1), radius * math.sqrt(rand(n, seed + 2))
                x, y = cx + r * math.cos(a), cy + r * math.sin(a)
                high, turn = 1.15 + .75 * rand(n, seed + 3), math.tau * rand(n, seed + 4)
                lean = V((math.cos(turn), math.sin(turn), 0)) * (.10 + .22 * rand(n, seed + 5))
                spike = rand(n, seed + 6) < .42
                parts = [([(0.0, .026), (.5, .024), (1.0, .014 if spike else .007)], ("moss", "leaf", "forest", "moss")[n % 4])]
                if spike:
                    parts.append(([(.80, .045), (.985, .040)], "umber"))
                for shape, color in parts:
                    first = len(verts)
                    for h, w in shape:
                        q = lean * h * h * high
                        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                            verts.append((x + q.x + sx * w, y + q.y + sy * w * .6, WATER - .25 + h * high))
                            root.append((x, y))
                            bend.append(h * h)
                            reach.append(high)
                    for s in range(len(shape) - 1):
                        for i in range(4):
                            j, base = (i + 1) % 4, first + s * 4
                            faces.append((base + i, base + j, base + 4 + j, base + 4 + i))
                            colors.append(kit.col(color))
                    faces.append(tuple(first + (len(shape) - 1) * 4 + i for i in range(4)))
                    colors.append(kit.col(color))
        self.rest, self.root = np.array(verts, np.float32), np.array(root, np.float32)
        self.bend, self.high = np.array(bend, np.float32), np.array(reach, np.float32)
        self.mesh = bpy.data.meshes.new("rakos")
        self.mesh.from_pydata(verts, [], faces)
        paint_faces(self.mesh, colors)
        st.add("rakos", self.mesh, st.toon)
        self.waves, self.gale = [], 0.0
        st.tickers.append(self)

    def push(self, at, power: float, t: float, length: float = 2.2) -> None:
        self.waves.append((at.x, at.y, power, t, length))

    def tick(self, st) -> None:
        t, r = st.time, self.root
        sway = .055 * np.sin(t * 1.3 + r[:, 0] * .8 + r[:, 1] * .5) + .03 * np.sin(t * 2.9 + r[:, 0] * 3.1)
        off = np.stack((sway - .03, .6 * sway), 1)
        for x, y, power, t0, length in self.waves:
            age = t - t0
            if not 0 < age < length * 2.5:
                continue
            d = r - np.array((x, y), np.float32)
            far = np.linalg.norm(d, axis=1, keepdims=True)
            late = np.clip((age - far * .16) / .35, 0, 1)
            fall = np.exp(-np.clip(age - far * .16 - .35, 0, None) / (length * .4))
            off += d / (far + .2) * power * np.exp(-far / 4.0) * late * late * (3 - 2 * late) * fall
        if self.gale > .001:                                # vítr řevu: od Hydry ven, chvěje se
            d = r - np.array((LAIR.x, LAIR.y), np.float32)
            far = np.linalg.norm(d, axis=1, keepdims=True)
            off += d / (far + .2) * self.gale * (.42 + .08 * np.sin(t * 11 + r[:, :1] * 5)) * np.exp(-far / 11.0)
        size = np.linalg.norm(off, axis=1, keepdims=True)
        off = off / np.maximum(size, 1e-5) * np.minimum(size, .75) * (self.bend * self.high)[:, None]
        co = self.rest.copy()
        co[:, :2] += off
        co[:, 2] -= .5 * (off ** 2).sum(1) / np.maximum(self.high, .1)
        self.mesh.vertices.foreach_set("co", co.ravel())
        self.mesh.update()


class Stone:
    """Kámen (nebo ostrůvek) ve vodě: nepravidelný osmihran s plochým vrškem ve výšce břehu. Pod nohou se zhoupne, v čase sink zmizí."""

    def __init__(self, st, at, radius: float, seed: int, colors=("ash", "dusk", "slate"), sink: float = 1e9) -> None:
        verts, faces, tones, n = [], [], [], 8
        for size, z in ((.80, 0.0), (1.0, -.09), (1.10, -.5), (.9, -1.2)):
            for k in range(n):
                a = math.tau * (k + .35 * rand(k, seed)) / n
                far = radius * size * (.88 + .24 * rand(k, seed + 1))
                verts.append((far * math.cos(a), far * math.sin(a), z))
        faces.append(tuple(range(n)))
        tones.append(kit.col(colors[0]))
        for ring in range(3):
            for k in range(n):
                q = (k + 1) % n
                faces.append((ring * n + k, (ring + 1) * n + k, (ring + 1) * n + q, ring * n + q))
                tones.append(kit.col(colors[0] if ring == 0 else colors[1 + (k + seed) % 2]))
        mesh = bpy.data.meshes.new("kamen")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, tones)
        self.obj, self.at, self.sink, self.steps = st.add("kamen", mesh, st.toon, at), at, sink, []
        self.last = 1e9
        st.tickers.append(self)

    def dip(self, t: float) -> float:
        """O kolik ho v čase t stlačí váha učně (metry dolů, dozní zhoupnutím)."""
        return sum(.05 * math.sin(min((t - at) * 9, 60)) * math.exp(-(t - at) * 3.2) for at in self.steps if t > at)

    def tick(self, st) -> None:
        t = st.time
        gone = key(t, [(self.sink, 0.0), (self.sink + .22, .03), (self.sink + .34, .0), (self.sink + 1.05, 1.25, "in")])
        self.obj.location = (self.at.x, self.at.y, self.at.z - gone - self.dip(t))
        self.obj.rotation_euler = (.10 * min(gone, 1), .16 * min(gone, 1), 0)
        self.obj.hide_render = t > min(self.sink + 1.05, self.last)


class Hopper(Actor):
    """Učeň, který umí přeskočit z bodu do bodu: při skoku (leaps) letí chodidla s ním – jedno napřed, druhé dotahuje."""
    leaps, _leap, _took = (), None, None

    def _feet_step(self, stage, here, dt, now, reset, hop) -> None:
        leap = next((one for one in self.leaps if one[0] <= now < one[1]), None)
        if reset:
            self._leap = None
        elif leap or self._leap:
            if leap and leap is not self._leap:
                self._leap, self._took = leap, {side: foot.pos.copy() for side, foot in self.feet.items()}
            start, end, _, goal = self._leap
            x = min(1.0, (now - start) / (end - start))
            for side, foot in self.feet.items():
                w = ramp(x, 0, .82) if side > 0 else ramp(x, .16, 1.0)
                there, foot.yaw = self._home(side, goal.xy, self.yaw, 0.0)
                foot.pos, foot.planted = self._took[side].lerp(there, w), True
                foot.h = (4.5 if side > 0 else 2.5) * math.sin(math.pi * x)
            self._landed, self._moving, self._clock, self._vel = now, False, 0.0, kit.Vector((0.0, 0.0))
            if not leap:
                self._leap = None
        super()._feet_step(stage, here, dt, now, reset, hop)


class Pads:
    """Lekníny: osmihranné listy na hladině, které se zhoupnou, když pod nimi projde kruh."""

    def __init__(self, st, spots) -> None:
        self.items, self.waves = [], []
        for n, (x, y, r) in enumerate(spots):
            rim = [(r * math.cos(a), r * math.sin(a), 0.0) for a in (math.radians(20 + 40 * k) for k in range(9))]
            mesh = bpy.data.meshes.new("leknin")
            mesh.from_pydata([(0, 0, .012), *rim], [], [(0, k + 1, k + 2) for k in range(8)])
            paint_faces(mesh, [kit.col(("leaf", "moss", "leaf", "forest")[(k + n) % 4]) for k in range(8)])
            self.items.append((st.add("leknin", mesh, st.toon, (x, y, WATER + .02), shadow=False), x, y, n))
        st.tickers.append(self)

    def push(self, at, power: float, t: float) -> None:
        self.waves.append((at.x, at.y, power, t))

    def tick(self, st) -> None:
        t = st.time
        for obj, x, y, n in self.items:
            up, tip = .006 * math.sin(t * 1.1 + n), .02 * math.sin(t * .9 + n * 2)
            for wx, wy, power, t0 in self.waves:
                far = math.hypot(x - wx, y - wy)
                age = t - t0 - far / 1.5
                if 0 < age < 3:
                    swing = power * math.sin(age * 7) * math.exp(-age * 1.6) / (1 + .5 * far)
                    up, tip = up + .06 * swing, tip + .35 * swing
            obj.location = (x, y, WATER + .025 + up)
            obj.rotation_euler = (tip, tip * .6, n * 1.3)


class Glitter:
    """Odraz měsíce: sloupec ležatých proužků na hladině, vždycky přesně pod měsícem. Pohyb vody je roztřepe."""
    COUNT = 150

    def __init__(self, st) -> None:
        self.power, self.stir = 1.0, 0.0
        n = self.COUNT
        self.mesh = bpy.data.meshes.new("odlesk")
        self.mesh.from_pydata([(0, 0, -50)] * (n * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(n)])
        self.mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        st.add("odlesk", self.mesh, kit.flat_material("FilmGlitter", additive=True), shadow=False)
        self.r = np.random.default_rng(4).random((n, 5)).astype(np.float32)
        st.tickers.append(self)

    def tick(self, st) -> None:
        t, r, cam = st.time, self.r, st.cam.matrix_world.translation
        way = np.array((st.moon.way.x, st.moon.way.y), np.float32)
        way /= np.linalg.norm(way)
        side = np.array((-way[1], way[0]), np.float32)
        # vzdálenost podle úhlu pod obzorem: na obraze jsou proužky rozložené rovnoměrně od obzoru k divákovi
        drop = .012 + .30 * ((np.arange(self.COUNT) + r[:, 0]) / self.COUNT) ** 1.6
        dist = max(.15, cam.z - WATER) / drop
        wide = math.tan(math.radians(st.moon.radius)) * dist * (.30 + .75 * r[:, 3]) * (1 + .5 * self.stir)
        off = (r[:, 2] - .5) * dist * .075 * (1 + 2.5 * self.stir) + np.sin(t * (.6 + r[:, 1]) + r[:, 2] * 20) * dist * .010 * (1 + 3 * self.stir)
        shine = .55 + .45 * np.sin(t * (1.1 + 1.4 * r[:, 4]) + r[:, 1] * 30)
        half, deep = wide * .5 * shine, np.minimum(dist * .035, .8) * (.4 + .6 * r[:, 4])
        mid = np.array((cam.x, cam.y), np.float32) + dist[:, None] * way + off[:, None] * side
        across, along = half[:, None] * side, deep[:, None] * way
        flat = np.stack((mid - across - along, mid + across - along, mid + across + along, mid - across + along), 1).reshape(-1, 2)
        co = np.concatenate((flat, np.full((len(flat), 1), WATER + .012)), 1).astype(np.float32)
        self.mesh.vertices.foreach_set("co", co.ravel())
        alpha = np.clip(self.power * (.35 + .65 * r[:, 1]) * shine, 0, 1)
        color = np.concatenate((np.tile(np.array((.55, .385, .165)), (self.COUNT, 1)), alpha[:, None]), 1).astype(np.float32)
        self.mesh.color_attributes["Color"].data.foreach_set("color", np.repeat(color, 4, axis=0).ravel())
        self.mesh.update()


class Mounds:
    """Bahno se před učněm zvedá: řada hrbolů od tůně k místu, kde Hydra vyrazí."""

    def __init__(self, st, points, start: float, end: float) -> None:
        self.items = []
        for k, at in enumerate(points):
            size = .85 + .4 * rand(k, 6)
            obj = st.box((size, size * .8, .46), at, ("umber", "bark")[k % 2], 40 * rand(k, 7))
            for v in obj.data.vertices:                       # kvádr seříznutý nahoře: hrbol, ne bedna
                if v.co.z > .1:
                    v.co.x, v.co.y = v.co.x * .5, v.co.y * .5
            self.items.append((obj, at, start + (end - start) * k / max(1, len(points) - 1)))
        st.tickers.append(self)

    def tick(self, st) -> None:
        for obj, at, when in self.items:
            up = key(st.time, [(when - .12, 0.0), (when + .16, 1.0, "out"), (when + .5, .8), (when + 1.1, .22), (when + 3, .18)])
            obj.hide_render = up < .01
            obj.scale = (.7 + .3 * up, .7 + .3 * up, max(.01, up))
            obj.location = (at.x, at.y, at.z - .02)


class AmberMoon(Moon):
    """Měsíc nízko nad mokřadem: jantarový, s měkkou září v oparu."""

    def __init__(self, st, *where) -> None:
        super().__init__(st, *where)
        data = self.obj.data.color_attributes["Color"].data
        color = np.zeros(len(data) * 4, np.float32)
        data.foreach_get("color", color)
        color = color.reshape(-1, 4)
        color[:, :3] *= (1.22, .86, .44)
        data.foreach_set("color", color.ravel())
        self.halo.strength = .35
        self.aura = Glow(st, color="amber", size=60.0, power=.3)

    def tick(self, st) -> None:
        super().tick(st)
        self.aura.at = st.cam.matrix_world.translation + self.way * 380
        self.aura.size = 380 * math.tan(math.radians(self.radius)) * 2.6


# ------------------------------------------------------------------------------------------------------------- Hydra
class Hydra(Creature):
    """Hydra, jejíž každá hlava má vlastní úderný bod (strikes): při výpadech za sebou se krky jeden druhému nepletou do cíle.

    sunk 1 = ocas visí pod hladinou (jinak leží na „zemi“, tedy na vodě, a prozradil by ji dřív než hlavy)."""

    def __init__(self, *args, **kw) -> None:
        super().__init__(*args, **kw)
        self.strikes: dict[int, kit.Vector] = {}
        self._attack = {"arc": (4, 0, 16)}
        self.sunk = 1.0
        self._floors = {ch["name"]: ch.get("ground", 0.0) for ch in self.chains}

    def _solve_chain(self, ch, t, dt, c) -> None:
        if self.sunk > 0:
            ch["ground"], c = self._floors[ch["name"]] - 60 * self.sunk, c.copy()
            c["limp"] = 2 * self.sunk
        else:
            ch["ground"] = self._floors[ch["name"]]
        super()._solve_chain(ch, t, dt, c)

    def _solve_neck(self, h, t, dt, c) -> None:
        keep, side = self.strike, h["side"]
        self.strike = self.strikes.get(next(n for n, x in enumerate(self.heads) if x is h), keep)
        if not side:                       # prostřední krk by se při vynoření překlopil zdola nahoru v jediném snímku: přejde bokem
            h["side"] = 3.0 * max(0.0, 1 - abs(h["c"]["dive"] - 1 / 1.4) / .42)
        super()._solve_neck(h, t, dt, c)
        self.strike, h["side"] = keep, side


def roaring() -> dict:
    """Řev celé řady: nádech, tělo se vzepře z vody a hrdla se otevřou zleva doprava. Každé drží, dokud zní jeho hlas."""
    s = VOICE_IN
    out = {"shift_u": [(0, 0), (.7, -4), (1.7, -11, "inout"), (6.5, -8), (9, -11)],
           "squash": [(0, 0), (s - .2, .12), (s + .15, -.08, "in2"), (s + 1.2, -.05), (7.5, -.04), (9, 0)],
           "lean": [(0, 0), (s - .2, 6), (s + 1.1, -7, "inout"), (7.5, -5), (9, 0)],
           "fan": [(0, 0), (s - .2, 3), (s + 1.2, 15, "inout"), (7.5, 13), (9, 0)],
           "tail": [(0, 0), (1.3, -18), (2.6, 26), (4.2, 12), (6, 24), (9, 0)],
           "tremble": [(0, 0), (s, 0), (s + .5, .35), (6.5, .4), (8.5, 0)],
           "glow": [(0, 0), (s - .2, .2), (s + 1.2, 1), (7, .8), (9, .2)]}
    for k, (throat, held) in enumerate(zip(THROATS, (6.1, 3.7, 6.3))):
        o, e, out_ = s + throat, s + throat + held, k - 1
        out |= {
            f"coil@{k}": [(0, 0), (o - .95, .06), (o - .28, .62), (o + .06, 0, "in2"), (9, 0)],
            f"head_pitch@{k}": [(0, 0), (o - .95, 2), (o - .28, 18), (o + .08, -26, "in2"), (o + .3, -19, "out"), (o + 1.3, -27), (e - 1, -22), (e + .5, 0), (9.5, 0)],
            f"head_up@{k}": [(0, 0), (o - .28, -5), (o + .08, 11, "in2"), (o + .3, 8, "out"), (o + 1.3, 8), (e - .8, 6), (e + .6, 0), (9.5, 0)],
            f"head_fwd@{k}": [(0, 0), (o - .28, -5), (o + .08, 12, "in2"), (o + .3, 8, "out"), (o + 1.5, 7), (e - .8, 6), (e + .6, 0), (9.5, 0)],
            f"head_yaw@{k}": [(0, 0), (o, 0), (o + 1.4, out_ * 9), (o + 2.9, out_ * -4), (e, out_ * 6), (9.5, 0)],
            f"head_roll@{k}": [(0, 0), (o, 0), (o + .5, 5), (o + 1.4, -5), (o + 2.6, 4), (e, 0), (9.5, 0)],
            f"jaw@{k}": [(0, 0), (o - .3, .12), (o - .06, .16), (o + .14, 1.1, "out"), (o + .5, .95), (o + 1.6, 1.08), (e - .9, .95), (e, .15), (9.5, 0)]}
    return rigs.act(9.5, out, [(s, "roar", "head0", 1.0)], hold=True, stagger=0, real=True, blend=1.6)


def snap(k: int) -> dict:
    """Výpad jedné hlavy: stáhne se do esa, ostatní jí uhnou, sklapne na úderném bodě a krk ji vrátí."""
    s = SNAP_IN
    out = {f"coil@{k}": [(0, 0), (.3, .3), (s - .42, .9), (s - .3, .95, "linear"), (s - .22, .8, "in"), (s, 0, "linear"), (2.6, 0)],
           f"reach@{k}": [(0, 0), (s - .3, 0), (s - .22, .1, "in"), (s, 1, "linear"), (s + .12, 1), (s + .45, .5, "inout"), (s + .95, 0), (2.6, 0)],
           f"jaw@{k}": [(0, 0), (.45, .2), (s - .3, .7), (s - .15, 1.05), (s - .03, 1), (s + .03, .05, "in"), (s + .4, .1), (s + .8, .3), (2.6, .05)],
           f"head_roll@{k}": [(0, 0), (s, 0), (s + .1, 9, "out"), (s + .22, -7), (s + .36, 4), (s + .55, 0)],
           f"head_pitch@{k}": [(0, 0), (s - .5, 8), (s, 8, "in"), (s + .3, -8, "out"), (2.6, 0)],
           "squash": [(0, 0), (s - .5, .1), (s - .3, .12, "linear"), (s, -.07, "in"), (s + .12, .05, "out"), (s + .6, 0)],
           "shift_f": [(0, 0), (s - .5, -6), (s - .3, -7, "linear"), (s, 7, "in"), (s + .15, 4, "out"), (2.6, 0)],
           "lean": [(0, 0), (s - .5, -6), (s - .3, -7, "linear"), (s, 9, "in"), (s + .16, 4, "out"), (2.6, 0)],
           "tail": [(0, 0), (s - .5, -20), (s, 28, "in"), (s + .5, -6), (2.6, 0)],
           "glow": [(0, 0), (s - .4, .2), (s, .3, "in"), (2.6, 0)]}
    for other in {0, 1, 2} - {k}:
        out[f"head_fwd@{other}"] = [(0, 0), (s - .4, -7), (s + .1, -9), (2.4, 0)]
        out[f"head_up@{other}"] = [(0, 0), (s - .3, 5), (s + .1, 6), (2.4, 0)]
    return rigs.act(2.6, out, [(s, "impact", f"head{k}", .8)], stagger=0, real=True, blend=.9)


def rear(k: int = 2) -> dict:
    """Třetí se napřahuje dlouho a vysoko, první dvě se skloní k zemi a dívají se. Pak vyrazí."""
    h, s = REAR, REAR + SNAP_IN
    out = {f"coil@{k}": [(0, 0), (h - .9, 0), (h - .1, .55), (h + .6, .92), (s - .3, .97, "linear"), (s - .22, .8, "in"), (s, 0, "linear"), (s + 1, 0)],
           f"reach@{k}": [(0, 0), (s - .3, 0), (s - .22, .1, "in"), (s, 1, "linear"), (s + 1, 1)],
           f"head_up@{k}": [(0, 0), (h - .9, 0), (h + .4, 16), (s - .3, 18), (s, 0, "in")],
           f"head_pitch@{k}": [(0, 0), (h - .9, 0), (h - .1, -12), (h + .6, 6), (s, 4, "in"), (s + 1, 4)],
           f"jaw@{k}": [(0, .05), (h - .4, .1), (h + .3, .55), (s - .3, .8), (s - .15, 1.1), (s + 1, 1.1)],
           "squash": [(0, 0), (h, .04), (s - .4, .13), (s, -.07, "in"), (s + 1, 0)],
           "shift_f": [(0, 0), (h, -4), (s - .3, -9), (s, 7, "in"), (s + 1, 5)],
           "lean": [(0, 0), (h, -4), (s - .3, -9), (s, 9, "in"), (s + 1, 6)],
           "fan": [(0, 0), (h, 5), (s, 10)],
           "tail": [(0, 0), (h, 10), (s - .3, -26), (s, 20, "in")],
           "glow": [(0, 0), (h - .4, .1), (s - .3, .4), (s + 1, .4)]}
    for other in {0, 1, 2} - {k}:
        out[f"head_up@{other}"] = [(0, 0), (h - .8, -6), (h + .3, -32), (s + 1, -34)]
        out[f"head_fwd@{other}"] = [(0, 0), (h - .8, 2), (h + .3, 6), (s + 1, 4)]
        out[f"head_pitch@{other}"] = [(0, 0), (h + .3, 10), (s + 1, 10)]
    return rigs.act(s + 1, out, [], stagger=0, real=True, blend=.6)


# ------------------------------------------------------------------------------------------------------------ stavba
def plant(st) -> None:
    """Za mokřadem a za hrazením stojí tytéž podzimní stromy, které hra rozesela kolem arény, a za nimi kopce."""
    n = 0
    for azimuth in np.arange(-150, 215, 6.5):                # protější břeh a okolí arény ve dvou řadách
        for row in range(2):
            n += 1
            a = azimuth + 5 * (rand(n, 3) - .5) + 3 * row
            wet = 97 < a % 360 < 214
            at = V((10.5, -8.0, 0)) + direction(a, 0) * ((58 if wet else 21) + 13 * row + 8 * rand(n, 4))
            st.model(f"autumn_tree_{n % 3}", (at.x, at.y, -.6 if wet else -.2), 360 * rand(n, 6), (2.6 if wet else 1.7) * (.75 + .5 * rand(n, 5)))
    for k, (x, y, s) in enumerate([(-9.5, 13.0, 1.9), (-12.0, 10.2, 1.5), (13.0, 9.0, 2.0), (-15.5, -2.5, 2.1), (-10.5, -10.5, 1.8), (16.0, 14.0, 2.2)]):
        st.model(f"autumn_tree_{k % 3}", (x, y, -.5), 77 * k, s)     # ostrůvky v mokřadu
        st.model("bush", (x + .8, y - .5, -.45), 40 * k, 1.6)
    for name, azimuth, far, size in (("far_hills_0", 118, 135, 1.5), ("far_hills_1", 165, 140, 1.7), ("far_hills_0", 215, 130, 1.5),
                                     ("far_hills_1", 70, 135, 1.6), ("far_hills_0", 20, 130, 1.5), ("far_hills_1", 290, 140, 1.7)):
        st.model(name, V((10.5, -8.0, -2.0)) + direction(azimuth, 0) * far, azimuth + 90, size)


CLUMPS = [(-1.7, -4.6, .4, 10), (4.4, -2.9, .28, 8), (-2.6, -5.0, .6, 16), (-5.0, -2.4, .7, 16), (-5.6, 2.2, .8, 18), (4.2, 1.6, .7, 16),
          (2.9, 4.3, .6, 12), (-3.4, 7.2, .8, 14), (6.9, 1.7, .7, 14), (-4.2, -6.2, .8, 16), (1.9, 6.6, .7, 12), (-6.5, 4.4, .9, 16)]
PADS = [(2.75, -2.75, .24), (3.3, -1.6, .20), (-3.0, -3.0, .30), (-.3, -3.4, .22), (2.2, 1.6, .28), (-2.4, 3.2, .3), (3.0, .2, .22), (-3.6, -.6, .26)]
MOUNDS = [(4.7, -2.7), (5.6, -2.95), (6.5, -3.3), (7.4, -3.75), (8.2, -4.2), (9.0, -4.65), (9.8, -5.05), (10.4, -5.45)]


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r5")
    st.wetland = Wetland(st, place)
    plant(st)
    st.moon = AmberMoon(st, *MOON)
    st.glitter = Glitter(st)
    st.life = nature.alive(st, place, "dusk", clouds=False, birds=False, leaves=False, motes=False, water=False, radius=22.0)
    st.reeds = Reeds(st, CLUMPS, seed=3)
    st.pads = Pads(st, PADS)
    st.flies = vfx.Motes(st, (1.0, -3.0, .75), (13, 12, 1.6), 46, "fireflies", lights=0, seed=5)
    st.flies_far = vfx.Motes(st, (9.0, -11.0, 1.0), (14, 9, 1.8), 26, "fireflies", lights=0, seed=9)
    st.mist = vfx.GroundFog(st, (-3.0, 6.0, WATER), (46, 34, 1.0), 70, color=(.50, .62, .50), density=.26, size=.5, length=6.0,
                            wind=(.20, -.10, 0.0), seed=4)

    # ---- cesta přes vodu: ostrůvek a tři kameny
    st.islet = Stone(st, ISLET, .85, 5, ("moss", "umber", "bark"))
    st.islet.last = PRIDE                                     # dál by stál uprostřed záběru s Hydrou
    st.stones = [Stone(st, at, (.60, .52, .52)[k], 2 + 3 * k, sink=SINK_AT[k]) for k, at in enumerate(STONES)]
    for k, stone in enumerate(st.stones):
        stone.steps = [LEAPS[k][1]]
    st.plops = [vfx.Splash(st, z=WATER, seed=31 + k) for k in range(4)]
    st.blub = [vfx.Ripples(st, spots=[(at.x + dx, at.y + dy, WATER) for dx, dy in ((0, 0), (.13, .07), (-.12, .05), (.03, -.14))], count=6,
                           rate=1.1, size=.26, seed=40 + k) for k, at in enumerate(STONES)]
    st.fizz = Soft(st, 160, "drop", "mix", size=[(0, .4), (.3, 1.0), (.9, 1.1), (1, 0)], alpha=[(0, .8), (.9, .8), (1, 0)],
                   colors=["white", (.72, .92, .84)], near=.5, seed=12, name="bublinky")

    # ---- Hydra: v mokřadu čeká pod hladinou, u B pak vyrazí ze země
    st.hydra = hydra = Hydra(st, "hydra", seed=8, surface="water").at(LAIR, facing=-63)
    hydra.puddle = False
    burst_in = hydra.acts["arrive"]                           # tělo pod zemí výš než ve hře: krky jsou vidět hned pod hlavami
    burst_in = {**burst_in, "tracks": {**burst_in["tracks"], "shift_u": [(0, -100), (.35, -49), (1.45, -43), (2.05, 7), (2.4, -2), (2.8, 0)]}}
    hydra.acts = {**hydra.acts, "arrive": burst_in, "roaring": roaring(), "snap0": snap(0), "snap1": snap(1), "third": rear()}
    hydra.do(0.0, "emerge", at=HEAD_AT)
    hydra.do(ROAR + .05, "roaring")
    st.lights = [Glow(st, color=tone, size=.8, power=0.0) for tone in TONES]
    st.splashes = [vfx.Splash(st, z=WATER, seed=11 + k) for k in range(4)]
    st.rings = [vfx.Splash(st, z=WATER, seed=21 + k) for k in range(3)]
    st.bubbles = vfx.Ripples(st, spots=[tuple(LAIR)], count=9, rate=.55, size=.45, seed=5)
    st.spray = Soft(st, 1100, "drop", "mix", size=[(0, 1.0), (1, .8)], alpha=[(0, .9), (.85, .9), (1, 0)],
                    colors=["white", (.80, .95, .90), (.50, .80, .74)], gravity=-7.5, stretch=.05, near=.7, seed=9, name="sprska")
    st.haze = Soft(st, 90, "smoke", "lit", size=[(0, .5), (.4, 1.0), (1, 1.5)], alpha=[(0, 0), (.2, .20), (.6, .13), (1, 0)],
                   colors=[(.74, .86, .76)], gravity=-.25, drag=1.4, near=1.5, max_screen=.7, seed=10, name="vodni_prach")
    st.mounds = Mounds(st, [V((x, y, 0)) for x, y in MOUNDS], BURST + .15, BURST + 1.35)
    st.mud = vfx.Dust(st, "umber", ground=0.0, seed=3)
    st.clods = Soft(st, 260, "chunk", "lit", size=[(0, 1), (1, .8)], alpha=[(0, 1), (.85, 1), (1, 0)], colors=["umber", "bark", "umber"], gravity=-9.8,
                    spin=300, ground=0.02, near=.7, seed=14, name="hroudy")

    # ---- učeň: přes vodu po kamenech, hrdý postoj, žbluňknutí za zády; po řevu na své místo, dva úskoky a pohled dopředu
    p = place.player
    st.hero = hero = Hopper(st, "hero", seed=5).at(ISLET, -20)
    hero.leaps = LEAPS
    land, plop = LEAPS[3][1], SINK_AT[0] + .72
    hero.do(land + .15, "expression", eyes="open", brows=(.5, 0), mouth="smile")
    hero.do(land + .65, "expression", eyes="happy", brows=(.6, 0), mouth="smile")
    hero.do(land + .60, "pose", lean=-5, crouch=0, nod=.25, shrug=.10, blend=.45)
    hero.do(plop + .10, "expression", eyes="wide", brows=(.7, -.2), mouth="neutral")
    hero.do(plop + .12, "pose", lean=0, shrug=.20, blend=.18)
    hero.do(plop + .42, "turn_to", 126)
    hero.do(DEPTH, "expression", eyes="open", brows=(.3, -.3), mouth="neutral")
    hero.do(DEPTH + .75, "pose", head=13, lean=4, blend=.45)
    hero.do(SINK_AT[1] + .45, "expression", eyes="wide", brows=(.8, -.6), mouth="o")
    hero.do(SINK_AT[1] + .45, "pose", lean=-6, crouch=.10, shrug=.35, blend=.16)
    hero.do(SINK_AT[1] + 1.15, "pose", lean=2, crouch=.04, shrug=.15, blend=.4)
    hero.do(SINK_AT[2] + .45, "pose", lean=-6, crouch=.08, shrug=.35, blend=.22)
    hero.do(SINK_AT[2] + .55, "walk_to", SHORE, speed=.95, face="keep")
    hero.do(SINK_AT[2] + 1.45, "turn_to", 112)
    hero.do(RINGS, "expression", eyes="open", brows=(.4, -.45), mouth="neutral")
    hero.do(RINGS + .2, "pose", lean=9, crouch=.12, blend=.7)
    hero.do(RING_AT[1] + .3, "expression", eyes="wide", brows=(.6, -.5))
    hero.do(HEAD_AT[0] + .3, "pose", lean=-5, crouch=.08, blend=.4)
    hero.do(ROAR + 1.7, "pose", lean=-8, crouch=.2, shrug=.5, blend=.5)
    hero.do(SPRAY, "expression", eyes="half", brows=(-.6, .5), mouth="frown")
    hero.do(SPRAY, "pose", lean=9, crouch=.24, shrug=.6, blend=.2)
    hero.do(SPRAY + 1.05, "expression", eyes="wide", brows=(.7, -.6), mouth="o")
    hero.do(SPRAY + 1.05, "pose", lean=-4, crouch=.12, blend=.3)
    hero.do(SPRAY + 1.4, "run_to", V((5.4, -8.2, 0)), speed=2.9)
    hero.do(BURST, "place", V((8.2, -9.9, 0)), -48)
    hero.do(BURST, "pose", lean=8, blend=.05)
    hero.do(BURST + .02, "run_to", V((p.x, p.y, 0)), speed=2.8, prepare=False, then=90)
    hero.do(BURST + 1.5, "pose", lean=0, crouch=.12, blend=.4)
    hero.do(BURST + 1.7, "expression", eyes="wide", brows=(.6, -.4), mouth="neutral")
    hero.do(HIT[0] - .35, "pose", lean=-7, crouch=.32, tilt=-6, blend=.18)
    hero.do(HIT[0] - .30, "step", (-.10, -.70), speed=2.1, prepare=False)
    hero.do(HIT[0] + .55, "pose", lean=2, crouch=.16, blend=.4)
    hero.do(HIT[1] - .35, "pose", lean=-7, crouch=.32, tilt=6, blend=.18)
    hero.do(HIT[1] - .30, "step", (.10, .70), speed=2.1, prepare=False)
    hero.do(HIT[1] + .5, "pose", lean=2, crouch=.14, blend=.4)
    hero.do(HIT[1] + .5, "expression", eyes="open", brows=(.3, -.3), mouth="neutral")
    hero.do(KNOW + .7, "turn_to", 74)
    hero.do(KNOW + .75, "expression", eyes="open", brows=(-.5, .7), mouth="frown")
    hero.do(KNOW + .9, "pose", lean=7, crouch=.26, blend=.5)
    hydra.strikes = {0: V((9.72, -11.45, .30)), 1: V((10.95, -11.25, .30)), 2: V((p.x + .02, p.y + .25, 1.12))}
    hydra.do(BURST + 2.95, "walk_to", NEAR, speed=1.8, facing=-90)
    hydra.do(HIT[0] - SNAP_IN, "snap0")
    hydra.do(HIT[1] - SNAP_IN, "snap1")
    hydra.do(HIT[2] - SNAP_IN - REAR, "third")


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    stones(st, t)
    water(st, t)
    mud(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(1.0 if t >= DARK else 1 - ramp(t, 0.0, 0.9, "sine"))


#: Do kdy učně vede hop(); pak se už otáčí a chodí sám.
PROUD = SINK_AT[0] + 1.1


def act(st, t: float) -> None:
    hero, hydra = st.hero, st.hydra
    if once(st, "k B", t, BURST):
        hydra._active, hydra._queue = [], [q for q in hydra._queue if q[0] > t]
        hydra.place(V((st.place.boss_spawn.x, st.place.boss_spawn.y, 0)), -90)
        hydra.surface = "mud"
        hydra.do(BURST + 1.0, "arrive")                       # až tady: dřív naplánovaný příchod by ji schoval i v mokřadu
        st.wetland.trees_back()
    hydra.visible = HEAD_AT[0] - .4 < t < SPRAY or t >= BURST + 1.0
    hydra.sunk = 1 - ramp(t, BURST + 2.5, BURST + 3.3)       # v mokřadu by ocas čouhal ze spodního kraje obrazu
    # --- kam se učeň dívá: voda → kruh po kruhu → hlava po hlavě → výpady → a potřetí dopředu
    if t < PROUD:
        hop(st, t)
    if t < LEAPS[3][1] + .3:
        hero.watch(next((there for _, end, _, there in LEAPS if t < end - .1), BANKSIDE + V((-.2, -2.0, 1.0))))
    elif t < SINK_AT[0] + .85:
        hero.watch(V((1.9, -8.7, 1.45)))
    elif t < RING_AT[0] + .25:                                # místo po prvním → druhý → poslední → voda před ním
        k = sum(t > at for at in (SINK_AT[1] - .1, SINK_AT[2] - .25))
        hero.watch(STONES[k] + V((0, 0, -.2)) if t < RINGS - .7 else LAIR + V((1.6, 1.2, .3)))
    elif t < HEAD_AT[0]:
        hero.watch(hydra.water_at(max(0, sum(t > at + .25 for at in RING_AT) - 1)))
    elif t < ROAR:
        hero.watch(hydra.head(sum(t > at + .15 for at in HEAD_AT[1:])))
    elif t < SPRAY + 1.3:
        hero.watch(hydra.head(1) if t < SPRAY else LAIR + V((0, 0, 2.4)))
    elif t < BURST + .9:
        hero.watch(None if t < BURST else V((9.0, -5.0, .3)))
    elif t < HIT[0] - .75:
        hero.watch(hydra.head(1) if hydra.head(1).z > .4 else V((10.5, -5.5, .5)))
    elif t < HIT[0] + .55:
        hero.watch(hydra.head(0))
    elif t < KNOW + .55:
        hero.watch(hydra.head(1))
    else:
        hero.watch(hydra.eye(2))
    if SPRAY - .5 < t < SPRAY + 1.0:                          # rukáv před tvář: sprška (paže je nahoře už při střihu)
        w = ramp(t, SPRAY - .5, SPRAY - .1) * (1 - ramp(t, SPRAY + .75, SPRAY + 1.0))
        hero.set(arm_b=(46 * w, 95 * w, 12, 30 * w))
    aim = ramp(t, KNOW + 1.0, KNOW + 1.6)
    if aim > .01:                                             # hůl míří ke třetí hlavě
        hero.set(arm_a=(16 + 42 * aim, 70 - 34 * aim, 16 - 4 * aim), staff_rot=30 * aim)

    # --- Hydra: hlavy sledují učně, při řevu hledí nad něj
    if t < HEAD_AT[2] + 1.2:
        hydra.watch(V((3.0, -9.0, 1.0)))
    elif ROAR + .6 <= t < BURST:
        hydra.watch(None)
    else:
        hydra.watch(hero.chest_world())
    if t < HEAD_AT[0]:
        for h in hydra.heads:
            h["blink"] = 1.0


def hop(st, t: float) -> None:
    """Skoky po kamenech: podřep s rukou dozadu, odraz, let obloukem, dopad do kolen a vyrovnání."""
    hero, at, air = st.hero, ISLET, 0.0
    low = swing = 0.0
    for k, (start, end, here, there) in enumerate(LEAPS):
        low += key(t, [(start - .55, 0), (start - .14, .50), (start + .05, 0, "in"), (end - .06, .06), (end + .10, .46, "out"), (end + .55, 0)])
        swing += key(t, [(start - .55, 0), (start - .14, -34), (start + .20, 52, "out"), (end, 40), (end + .22, 12), (end + .6, 0)])
        if t < start:
            continue
        x = min(1.0, (t - start) / (end - start))
        at, air = here.lerp(there, x), (.40 if k < 3 else .46) * 4 * x * (1 - x)
        if x >= 1 and k < 3:
            at = at - V((0, 0, st.stones[k].dip(t)))
    way = LEAPS[min(3, sum(t > end + .35 for _, end, _, _ in LEAPS))]
    d = way[3] - way[2]
    hero.at(at, math.degrees(math.atan2(d.y, d.x)) if t < LEAPS[3][1] + .3 else -95)
    if LEAPS[0][0] - .7 < t < LEAPS[3][1] + .7:
        hero.set(hop=air, crouch=low, lean=16 * low, arm_b=(swing, 14 + .25 * abs(swing), 10 + .35 * abs(swing), 0), staff_plant=False)


def stones(st, t: float) -> None:
    """Voda kolem kamenů: kroužky po dopadu, bublinky tam, kde kámen zmizel."""
    for k, at in enumerate(STONES):
        if once(st, f"doskok{k}", t, LEAPS[k][1]):
            st.plops[k].fire(at + V((.42, -.30, 0)), .32)
            st.pads.push(at, .7, t)
            st.reeds.push(at, .12, t, 1.4)
        sink = SINK_AT[k]
        if once(st, f"potopi{k}", t, sink + .72):
            st.plops[k].fire(at, .75 if k == 0 else .5)
            st.pads.push(at, .9, t)
        st.blub[k].visible = sink < t < RINGS
        st.blub[k].strength = ramp(t, sink + .5, sink + .9) * (1 - .55 * ramp(t, sink + 2.5, sink + 5))
        if sink + .6 < t < min(sink + 6.5, RINGS) and st.pulse(3 if t < sink + 2 else 7):
            st.fizz.emit(3 if t < sink + 2 else 2, at + V((0, 0, WATER + .015)), velocity=(0, 0, .10), speed=.03, size=.045, life=.7, jitter=(.17, .17, .01))


def water(st, t: float) -> None:
    """Všechno, co dělá voda: světla pod hladinou, kruhy, proražení, crčení a tříšť řevu."""
    hydra = st.hydra
    for k, at in enumerate(RING_AT):
        glow, spot = st.lights[k], hydra.water_at(k)
        glow.at = spot + V((0, 0, .02))
        rise = ramp(t, at - .25, at + .7) * (1 - ramp(t, HEAD_AT[k] - .1, HEAD_AT[k] + .25))
        glow.power = (.55 if t < RISE else .30) * rise * (1 + .12 * math.sin(t * 2.2 + k)) if t < ROAR else 0.0
        glow.size = (.55 if t < RISE else .30) + .35 * rise
        if once(st, f"kruh{k}", t, at):
            st.rings[k].fire(spot, 1.0 + .25 * k)
            st.reeds.push(spot, .30, t, 2.0)
            st.pads.push(spot, .8, t)
        if once(st, f"kruh2{k}", t, at + 1.05):
            st.rings[k].fire(spot, .7)
        if once(st, f"hlava{k}", t, HEAD_AT[k] + .02):
            hydra.after(lambda k=k: burst(st, hydra.water_at(k), 1.7 + .25 * k, k), st.splashes[k])
            st.reeds.push(spot, .55, t, 2.4)
            st.pads.push(spot, 1.6, t)
        if HEAD_AT[k] + .1 < t < HEAD_AT[k] + 3.6 and st.pulse():            # z brady a z krku crčí voda
            w = 1 - (t - HEAD_AT[k] - .1) / 3.5
            hydra.after(lambda k=k, w=w: drip(st, k, w), st.spray)
    if once(st, "setreseni", t, HEAD_AT[2] + 1.62):
        hydra.after(lambda: st.spray.emit(110, hydra.head(2), speed=3.4, spread=(1, 1, .7), velocity=(0, 0, .8), size=.026, life=1.1, jitter=.25), st.spray)
    voice = ROAR + .05 + VOICE_IN
    st.bubbles.visible = RINGS - 1.0 < t < ROAR
    st.bubbles.strength = ramp(t, RINGS + .6, RINGS + 2.0) * (1 - ramp(t, HEAD_AT[2], HEAD_AT[2] + 1.0))
    spot = hydra.water_at(min(sum(t > at + .3 for at in HEAD_AT), 2))
    st.bubbles.spots = np.array([(spot.x + dx, spot.y + dy, WATER) for dx, dy in ((0, 0), (.22, .1), (-.2, -.12), (.06, -.24), (-.14, .22))], np.float32)
    # tělo se zvedá z vody, pak každé hrdlo vytlačí vlastní vějíř tříště
    roar = ramp(t, voice, voice + .5) * (1 - ramp(t, voice + 5.6, voice + 7.4)) if t < BURST else 0.0
    st.reeds.gale = roar * (.8 + .2 * noise(t * 2.1, 6))
    st.glitter.stir = ramp(t, RING_AT[0], RING_AT[2]) * .4 + .6 * roar
    if t >= BURST:
        return
    tick = int(t * 24 + .5)
    if ROAR + .4 < t < ROAR + 1.7 and st.pulse(2):
        a = math.tau * rand(tick, 40)
        st.spray.emit(26, LAIR + V((1.1 * math.cos(a), .9 * math.sin(a), .1)), velocity=(0, 0, 2.2), speed=1.0, size=.03, life=1.0, jitter=.3)
    if ROAR + 1.5 < t < SPRAY and st.pulse():
        hydra.after(lambda: [st.spray.emit(2, hydra.head(k) + V((0, 0, -.2)), velocity=(0, 0, -.3), speed=.5, size=.024, life=1.0, jitter=.25)
                             for k in range(3)], st.spray)
    for k, throat in enumerate(THROATS):
        if once(st, f"hrdlo{k}", t, voice + throat):
            across = direction(24, 0) * (-1.55, .2, 1.65)[k]
            at = LAIR + across + V((.15, -.95 if k == 1 else -.35, 0))
            burst(st, at, 3.2, k, high=1.55)
            burst(st, LAIR + across * 1.5 + V((-.3, .9, 0)), 2.6, (k + 1) % 4, high=1.5)
            st.pads.push(at, 2.2, t)
    way = (SHORE - LAIR).normalized()
    if voice < t < voice + 5.2 and st.pulse():                               # tříšť, kterou řev žene od Hydry k břehu
        st.spray.emit(9, LAIR + V((0, 0, 1.4)) + way * .9, velocity=way * 4.6 + V((0, 0, 1.1)), speed=2.0, spread=(1, 1, .7), size=.02, life=1.1, jitter=(.9, .5, .6))
        if st.pulse(3):
            st.haze.emit(1, LAIR + V((2.6 * (rand(tick, 3) - .5), .5, .35)), velocity=way * .8, speed=.5, size=.85, life=2.6, jitter=.3)
    if SPRAY <= t < SPRAY + 1.0 and st.pulse():                              # a tady na učně dopadá
        st.spray.emit(16, SHORE - way * 1.6 + V((0, 0, 1.35)), velocity=way * 5.0 + V((0, 0, .2)), speed=.9, size=.018, life=.8, jitter=(.8, .5, .5))


def burst(st, at, size: float, k: int, high: float = 1.0) -> None:
    """Voda vystřelí nahoru: korunka ze Splash a nad ní vyšší vějíř kapek."""
    st.splashes[k].fire(at, size)
    st.spray.emit(int(75 * high), V((at.x, at.y, WATER + .08)), velocity=(0, 0, 3.1 * high), speed=1.9 * high, spread=(1, 1, .8), size=.034 + .012 * (high > 1.2), life=1.5, jitter=(.22, .22, .02))


def drip(st, k: int, w: float) -> None:
    hydra = st.hydra
    st.spray.emit(1 + int(3 * w), hydra.mouth(k) + V((0, 0, -.12)), velocity=(0, 0, -.4), speed=.25, size=.024, life=.9, jitter=.16)
    at = hydra.head(k).lerp(hydra.water_at(k), .4)
    if at.z > WATER + .2:
        st.spray.emit(1 + int(3 * w), at, velocity=(0, 0, -.5), speed=.3, size=.022, life=.9, jitter=.2)


def mud(st, t: float) -> None:
    """Pevná zem u B: hrboly, proražení tří krků a dva výpady do bláta."""
    hydra, b = st.hydra, st.place.boss_spawn
    for k, (_, spot, when) in enumerate(st.mounds.items):
        if once(st, f"hrbol{k}", t, when):
            st.mud.burst(spot + V((0, 0, .1)), .3, .8)
            st.clods.emit(12, spot + V((0, 0, .2)), velocity=(0, 0, 2.6), speed=1.4, spread=(1, 1, .5), size=.06, life=1.1, jitter=.2)
    for k, at in enumerate((BURST + 1.62, BURST + 2.15, BURST + 2.7)):
        if once(st, f"z bahna{k}", t, at):
            spot = V((b.x + (k - 1) * .95, b.y - .3, .05))
            st.mud.burst(spot, .4, 1.2)
            st.clods.emit(34, spot, velocity=(0, 0, 4.2), speed=2.3, spread=(1, 1, .6), size=.075, life=1.6, jitter=.2)
    if once(st, "hrbet", t, BURST + 2.95):
        st.mud.burst(V((b.x, b.y - .8, .05)), 1.0, 1.6)
        hydra.puddle = True
    for k in (0, 1):
        if once(st, f"rana{k}", t, HIT[k]):
            spot = V((hydra.strikes[k].x, hydra.strikes[k].y, .05))
            st.mud.burst(spot, .3, 1.1)
            st.clods.emit(30, spot, velocity=(0, -.6, 2.7), speed=2.0, spread=(1, 1, .5), size=.06, life=1.2, jitter=.14)


# ------------------------------------------------------------------------------------------------------ světlo a kamera
#: Slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, světla postav.
DUSK = dict(sun=(205, 15, (1.0, .74, .44), 1.35, .85), shade=(.075, .125, .105), rim=(112, 20, "gold", .45),
            sky=((.36, .30, .12), (.075, .17, .13), (.016, .055, .062)), fog=(.80, 9.0, 70.0, (.13, .17, .10)), grade=(1.0, 1.0, .97), figure=(.8, 1.4, .8))
GLOAM = dict(sun=(112, 15, (1.0, .82, .50), 1.3, .72), shade=(.050, .100, .092), rim=(205, 18, "teal", .45),
             sky=((.30, .25, .095), (.048, .125, .105), (.010, .036, .046)), fog=(.82, 8.0, 62.0, (.10, .14, .085)), grade=(.98, 1.0, .97), figure=(.7, 1.4, .8))
LOOK = {CRANE: DUSK,
        HOPS: {**DUSK, "sun": (288, 25, (1.0, .78, .50), 1.3, .85), "rim": (124, 22, "gold", .7), "moon": (133.0, 7.5, 6.0)},
        PRIDE: {**DUSK, "sun": (238, 25, (1.0, .78, .50), 1.3, .85), "rim": (100, 22, "gold", .7), "moon": (92.0, 7.0, 5.0)},
        DEPTH: {**GLOAM, "sun": (100, 24, (1.0, .80, .48), 1.3, .76), "rim": (300, 24, "peach", .5)},
        RINGS: {**GLOAM, "moon": (118.0, 9.0, 5.4)},
        RISE: {**GLOAM, "moon": (104.0, 9.5, 6.2)},
        ROAR: {**GLOAM, "moon": (110.0, 14.0, 10.0), "shade": (.045, .092, .092)},
        SPRAY: {**GLOAM, "sun": (128, 24, (1.0, .82, .50), 1.3, .72)},
        BURST: {**GLOAM, "sun": (35, 24, (1.0, .84, .54), 1.2, .72), "moon": (113.0, 10.0, 6.5), "rim": (200, 30, "mint", .5)},
        STRIKES: {**GLOAM, "moon": (113.0, 12.0, 7.5), "rim": (200, 30, "mint", .55)},
        KNOW: {**GLOAM, "sun": (18, 24, (1.0, .84, .54), 1.3, .72), "rim": (205, 25, "teal", .5)},
        LUNGE: {**GLOAM, "moon": (113.0, 13.0, 8.5), "rim": (200, 30, "mint", .55)}}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    if getattr(st, "lit", None) == shot:
        return
    st.lit, look = shot, LOOK[shot]
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.ground_mist(.22, WATER, 2.2, 10.0, 34.0)
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    *way, st.moon.radius = look.get("moon", MOON)
    st.moon.way = direction(*way)
    st.contrast(.004, .80)
    st.painted_clouds(.45)


def track(t: float):
    """Kde by učeň při přeskakování byl bez výskoků (pro vedení kamery)."""
    at = ISLET
    for start, end, here, there in LEAPS:
        if t > start:
            at = here.lerp(there, min(1.0, (t - start) / (end - start)))
    return at


def shoot(st, t: float) -> None:
    hero, hydra = st.hero, st.hydra
    breath = V((noise(t * .7, 3), noise(t * .6, 8), noise(t * .8, 12) * .6))
    shot = shot_of(t)
    st.flies.visible = st.flies_far.visible = shot in (CRANE, HOPS, PRIDE, DEPTH, RINGS)
    st.flies.strength = 1 - ramp(t, SINK_AT[2] + .5, RINGS + .1)                 # nad vodou zhasnou dřív, než se cokoli pohne
    st.flies_far.strength = 1 - .85 * ramp(t, SINK_AT[2] + .7, RINGS + .2)
    if shot == PRIDE:                                         # pozornost patří kameni, ne světlušce před učněm
        st.flies.strength = st.flies_far.strength = .12
    st.glitter.power = 0.0 if shot in (DEPTH, SPRAY, KNOW) else 1.0
    st.focus(None)
    if shot == CRANE:
        w = ease(t / (HOPS + .5), "sine")
        at = V(path(w, [(0.0, (12.6, -17.6, 5.9)), (.5, (9.0, -13.0, 3.3)), (1.0, (5.5, -8.3, 1.35))]))
        st.camera(at + breath * .02, V(path(w, [(0.0, (2.6, -5.2, .3)), (.5, (1.4, -3.4, .7)), (1.0, (-.7, -1.6, 1.15))])), 56 - 4 * w)
    elif shot == HOPS:
        w = ease((t - HOPS) / 5.6, "sine")                      # rozjetá zůstane i přes střih
        at = V(path(w, [(0.0, (3.10, -3.50, .17)), (.2, (3.45, -4.10, .62)), (.5, (4.15, -5.20, .92)), (1.0, (5.35, -6.10, 1.30))]))
        near = sum((track(t + .06 * n) for n in range(-7, 8)), V((0, 0, 0))) / 15           # kamera skoky nekopíruje, jen je předvídá
        st.camera(at + breath * .012, near + V((.26 * w, .38 * w, .92 + .10 * w)), 66 - 6 * w)
        st.focus((st.hero.head_world() - at).length, 4.0)
    elif shot == PRIDE:                                       # skoro v ose doskoku: všechny tři kameny leží volně vedle něj
        w = ease((t - PRIDE) / (DEPTH - PRIDE), "sine")
        at = V((1.40, -8.70, 1.75)).lerp(V((1.34, -8.40, 1.75)), w)
        st.camera(at + breath * .012, at + direction(89.5, -9.5), 52)
    elif shot == DEPTH:                                       # kameny vedle sebe zprava doleva, jak mizí; nad nimi učeň
        w = ease((t - DEPTH) / (RINGS - DEPTH), "sine")
        at = V((2.92, 2.15, .80)).lerp(V((2.84, 1.90, .78)), w)
        st.camera(at + breath * .01, at + direction(248.0, -3.0), 51)
    elif shot == RINGS:
        w = ramp(t, RINGS + .75, RINGS + 1.9)
        at = V((4.05, -6.75, 1.98)).lerp(V((3.90, -6.5, 2.22)), ease((t - RINGS) / (RISE - RINGS), "sine"))
        st.camera(at + breath * .01, V((.2, -.4, .85)).lerp(V((-.75, 1.5, -.1)), w), 46)
        st.focus(key(t, [(RINGS + .7, (hero.staff_top() - at).length), (RINGS + 1.8, 8.8, "inout")]), 2.2)
    elif shot == RISE:
        at = LAIR + V(spline(t, [(RISE, (-1.75, -4.2, .37)), (RISE + 2.0, (-.75, -4.85, .51)), (RISE + 3.8, (.35, -5.3, .69)), (ROAR, (.9, -6.3, .79))], True))
        look = LAIR + V(spline(t, [(RISE, (-.75, -.2, .45)), (RISE + 1.4, (-.62, -.2, .47)), (RISE + 1.85, (-.5, -.2, .85)), (RISE + 2.3, (-.4, -.2, 1.22)),
                                 (RISE + 3.2, (.0, -.1, 1.36)), (RISE + 4.8, (.05, 0, 1.45)), (ROAR, (0, 0, 1.55))], True))
        st.camera(at + breath * .012, look, key(t, [(RISE, 54), (ROAR, 52)]))
    elif shot == ROAR:
        w = ease((t - ROAR) / (SPRAY - ROAR), "sine")
        at = LAIR + direction(297 - 15 * w, 0) * (6.9 - .5 * w)
        at.z = .52 - .1 * w
        look = LAIR + V((.12, 0, key(t, [(ROAR, 1.6), (ROAR + 2.2, 2.35), (SPRAY, 2.4)])))
        st.camera(at + breath * .02 + hydra.jolt(.02), look, 65 - 2 * w)
    elif shot == SPRAY:
        at = V((3.35, -2.5, .72)).lerp(V((3.45, -2.3, .82)), ramp(t, SPRAY, SPRAY + 1.5, "sine"))
        st.camera(at + breath * .02, V((2.55, -5.05, 1.12)).lerp(V((3.1, -5.5, 1.0)), ramp(t, SPRAY + 1.2, BURST)), 44)
        st.focus((hero.head_world() - at).length, 2.2)
    elif shot == BURST:
        w = ease((t - BURST) / (STRIKES - BURST), "sine")
        at = V((12.6, -15.4, .95)).lerp(V((12.35, -14.9, .85)), w)
        st.camera(at + breath * .015 + hydra.jolt(.03), V((9.9, -8.6, 1.15)).lerp(V((10.2, -8.0, 1.55)), w), 58)
    elif shot == STRIKES:
        at = V((14.95, -15.25, .95)).lerp(V((14.65, -15.5, 1.0)), ease((t - STRIKES) / (KNOW - STRIKES), "sine"))
        st.camera(at + breath * .015 + hydra.jolt(.04), V((10.6, -9.6, 1.62)), 65)
    elif shot == KNOW:
        at = V((11.75, -10.6, 1.18)).lerp(V((11.6, -10.95, 1.16)), ease((t - KNOW) / (LUNGE - KNOW), "sine"))
        st.camera(at + breath * .01, hero.head_world() + V((0, 0, -.02)), 46)
        st.focus((hero.head_world() - at).length, 2.2)
    else:
        w = ramp(t, LUNGE, DARK, "sine")
        at = V((12.0, -15.0, .80)).lerp(V((11.75, -14.5, .74)), w)
        st.camera(at + breath * .012, V((10.6, -9.6, 1.95)).lerp(V((10.7, -10.2, 1.9)), w), 56)

"""Další stránka – krátká scéna po závěru (spouštěč "post_credits", hned po filmu "ending").

O pár hodin později, noc v prologu: na Oltáři Sebe (políčko 20, 8) leží otevřený grimoár a nikdo u něj není. Hraje jen kniha, vítr
a jedna světluška. Světluška si sedne tam, kde písmo uprostřed řádku končí. Vítr ji sfoukne, zhasí svíčky a otočí list. Na čistou
stránku se světluška vrátí, dvakrát blikne na začátku prvního řádku a odletí – a na stejném místě ve stejném rytmu začne blikat
kurzor. Další stránka je na hráči. Kurzor je jediný znak na čisté dvojstraně.

Vítr fouká od východu přes louku k oltáři (WIND), proto list letí zprava doleva a plameny se kloní doleva.

   0,0–5,8   LOUKA V NOCI: z černé od měsíce nad lesem jeřáb dolů k oltáři a Adině věži.
   5,8–10,4  PŘÍLET: kolem oltáře obloukem za světluškou, sedne na knihu.
  10,4–14,2  ZBLÍZKA NA STRÁNCE: světluška dojde po řádku tam, kde písmo končí, a rozhlédne se.
  14,2–17,4  VÍTR: z trávy v mýtině s listím nízko k oltáři, nad ním měsíc.
  17,4–20,4  SVÍČKY: zpředu přes knihu, oba plameny lehnou a skoro zhasnou, stužka vlaje, světlušku to odnese.
  20,4–24,2  OŘÍZKA: z mírného nadhledu, listy se chvějí, spodní dva dosednou zpátky, horní nabere vítr.
  24,2–29,0  OBRAT: list se převalí přes hřbet doleva, stín běží s ním, roh dolehne poslední.
  29,0–32,8  KLID: z výšky čistá dvojstrana, plameny se zvednou.
  32,8–37,6  NÁVRAT: světluška sedne na začátek prvního řádku, dvakrát blikne a odletí.
  37,6–44,0  KURZOR: na témže místě třikrát svislá čárka, při třetím zhasnutí tma.

Stav (31. 12.): --dry a lint bez nálezů, stilly všech záběrů prohlédnuté (kamera nikde neprochází stromem: řada stromů na
východním okraji mýtiny u x ≈ 25,5 je hustá). Rychlý náhled celého filmu dělá hlavní agent.
"""
import math

import bmesh
import bpy
import numpy as np

from film import fx, kit, nature
from film.creature import _line_material
from film.timeline import clamp, ease, key, noise, path, pulse, ramp, rand, spline
from film.world import Location

from scenes import _finale as fin

V, M = kit.Vector, kit.Matrix

META = {
    "id": "post_credits", "duration": 44.0, "order": 410,
    "title": {"cs": "Další stránka", "en": "The Next Page"},
    "trigger": "post_credits",
    "locations": ["prologue"],
    "captions": [
        (1.4, 5.2, "O pár hodin později už všichni spí.", "A few hours later, everyone is asleep."),
        (10.7, 14.0, "Jen příběh v grimoáru nekončí.", "Only the story in the grimoire goes on."),
        (29.3, 32.7, "Další stránka je ještě prázdná.", "The next page is still blank."),
    ],
    "sound": {"music": {"file": "village.ogg", "gain": 0.42, "fade_in": 2.0, "fade_out": 2.5}},
}

#: Začátky záběrů.
MEADOW, ARRIVE, WALK, GUST, CANDLES, EDGES, TURN, CALM, RETURN, CURSOR = 0.0, 5.8, 10.4, 14.2, 17.4, 20.4, 24.2, 29.0, 32.8, 37.6
END = 44.0
BLINKS = (39.0, 40.4, 41.8)          # kdy se kurzor rozsvítí, pokaždé na BLINK vteřin
BLINK = 0.72
FLIPS = (24.5, 28.1)                 # list se otáčí
WIND = V((-0.93, 0.37, 0.0))         # kam fouká
ALTAR = V((20.5, -8.5, 0.0))
BOOK = V((20.5, -8.623, 1.152))      # střed knihy na desce oltáře
FLAMES = [V((20.5 + side * 0.49, -8.32, 1.472)) for side in (-1, 1)]


def tone(value: str, k: float = 1.0) -> tuple:
    """Barva herního modelu (#rrggbb) v lineárním prostoru."""
    return tuple(kit.linear(int(value[i:i + 2], 16)) * k for i in (1, 3, 5))


PAPER, PAPER_OLD, COVER = tone("#efe2c0"), tone("#e4d2a6"), tone("#6b2f2a")


# ---- pomůcky -------------------------------------------------------------------------------------------------------

def sheet(st, name: str, verts, faces, colors, material=None, shadow: bool = True):
    """Síť s barvou po ploškách."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    layer.data.foreach_set("color", np.array([(*c[:3], 1.0) for f, c in zip(faces, colors) for _ in f], np.float32).ravel())
    return st.add(name, mesh, material or st.toon, shadow=shadow)


def move(obj, points: np.ndarray) -> None:
    obj.data.vertices.foreach_set("co", points.astype(np.float32).ravel())
    obj.data.update()


def cube(size, at=(0, 0, 0)):
    """Vrcholy a plošky kvádru se středem v at."""
    sx, sy, sz = (s / 2 for s in size)
    verts = [(at[0] + x, at[1] + y, at[2] + z) for z in (-sz, sz) for y in (-sy, sy) for x in (-sx, sx)]
    return verts, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def clear_model(place) -> None:
    """Z herního oltáře odebere nehybnou knihu a plameny svíček: na jejich místě hrají pohyblivé."""
    for obj in place.objects:
        if obj.type != "MESH":
            continue
        box = [obj.matrix_world @ V(c) for c in obj.bound_box]
        if max(p.x for p in box) < 20.0 or min(p.x for p in box) > 21.0 or max(p.z for p in box) < 1.4:
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        gone = []
        for face in bm.faces:
            c = obj.matrix_world @ face.calc_center_median()
            book = abs(c.x - ALTAR.x) < 0.37 and -8.86 < c.y < -8.39 and 1.156 < c.z < 1.32
            flame = 1.485 < c.z < 1.6 and any((c.xy - f.xy).length < 0.05 for f in FLAMES)
            if book or flame:
                gone.append(face)
        if gone:
            print("post_credits: z oltáře odebráno plošek", len(gone))
            bmesh.ops.delete(bm, geom=gone, context="FACES")
            bm.to_mesh(obj.data)
        bm.free()


# ---- kniha ---------------------------------------------------------------------------------------------------------

class Tome:
    """Otevřený grimoár místo knihy na herním oltáři: stejná velikost i barvy, ale bloky z vrstev papíru a listy, které se ohýbají.

    Místní osy: x doprava od hřbetu, y nahoru po stránce, z vzhůru. s = vzdálenost po listu od hřbetu, v = po výšce stránky.
    turn 0..1 převrátí horní list doleva; lifts[i] nadzvedne volný okraj i-tého listu (0 = horní).
    """

    W, H, BASE = 0.318, 0.401, 0.018
    HUMP = [(0.0, 0.010), (0.018, 0.032), (0.055, 0.047), (0.12, 0.051), (0.21, 0.047), (0.318, 0.040)]
    N, ROWS, LAYERS = 18, 6, 9

    def __init__(self, st) -> None:
        self.st = st
        self.matrix = M.Translation(BOOK)
        w, h = self.W, self.H
        self.xs, self.zs = (np.array(c) for c in zip(*self.HUMP))
        self.arc = np.concatenate(([0.0], np.cumsum(np.hypot(np.diff(self.xs), np.diff(self.zs)))))
        self.reach = float(self.arc[-1])
        parts = []
        for size, at, color in (((2 * w + 0.045, h + 0.045, 0.014), (0, 0, 0.007), COVER),):
            parts.append((*cube(size, at), color))
        for sx in (-1, 1):
            for sy in (-1, 1):
                parts.append((*cube((0.05, 0.05, 0.017), (sx * (w - 0.001), sy * h / 2, 0.0078)), kit.col("gold")))
        verts, faces, colors = [], [], []
        for vs, fs, color in parts:
            base = len(verts)
            verts += vs
            faces += [tuple(base + i for i in f) for f in fs]
            colors += [color] * len(fs)
        self._blocks(verts, faces, colors)
        obj = sheet(st, "tome", verts, faces, colors)
        obj.matrix_world = self.matrix
        self.inks = []
        self._write("left", [6, 6, 5, 6, 6, 4, 6], -1)
        # horní list s posledními řádky, pod ním dva, které se jen zachvějí
        self.leaves = [self._leaf(i) for i in range(3)]
        self.lifts = [0.0, 0.0, 0.0]
        self.turn = 0.0
        self.ink = self._write("leaf", [6, 5, 6, 3], 0)
        self.ribbon = self._ribbon()
        self.flap = 0.0
        st.tickers.append(self)

    # stavba
    def top(self, x):
        return np.interp(np.abs(x), self.xs, self.zs) + self.BASE - 0.004

    def _blocks(self, verts, faces, colors) -> None:
        """Dva bloky stránek: v ořízce i zepředu jsou vidět vrstvy, každá o vlásek jinak dlouhá."""
        shades = [PAPER, tuple(c * 0.74 for c in PAPER_OLD), PAPER_OLD, tuple(c * 0.82 for c in PAPER)]
        for side in (-1, 1):
            for k in range(self.LAYERS):
                shade = shades[(k * 7 + (side > 0)) % 4]
                trim = 0.0035 * rand(k, 11 + side) if k < self.LAYERS - 1 else 0.0
                y = self.H / 2 - 0.0025 * rand(k, 21 + side)
                low, high = k / self.LAYERS, (k + 1) / self.LAYERS
                rows = []
                for x in self.xs:
                    x = min(x, self.W - trim)
                    z = float(np.interp(x, self.xs, self.zs)) - 0.004
                    rows.append((x, self.BASE - 0.004 + z * low, self.BASE - 0.004 + z * high + (0.004 if k == self.LAYERS - 1 else 0.0)))
                base = len(verts)
                for x, z0, z1 in rows:
                    verts += [(side * x, -y, z0), (side * x, -y, z1), (side * x, y, z0), (side * x, y, z1)]
                n = len(rows)
                quads = []
                for i in range(n - 1):
                    a, b = base + i * 4, base + i * 4 + 4
                    quads += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a + 1, b + 1, b + 3, a + 3)]
                e = base + (n - 1) * 4
                quads.append((e, e + 2, e + 3, e + 1))
                faces += quads if side > 0 else [q[::-1] for q in quads]
                colors += [shade] * len(quads)

    def _leaf(self, index: int):
        n, m = self.N + 1, self.ROWS + 1
        faces, colors = [], []
        for layer in (0, 1):
            for i in range(n - 1):
                for j in range(m - 1):
                    a = layer * n * m + i * m + j
                    quad = (a, a + m, a + m + 1, a + 1)
                    faces.append(quad if layer == 0 else quad[::-1])
                    colors.append(PAPER if (layer == 0) else tuple(c * 0.97 for c in PAPER))
        rim = tuple(c * 0.42 for c in PAPER_OLD)
        k = n * m
        for i in range(n - 1):
            a, b = i * m, (i + 1) * m
            faces += [(a, a + k, b + k, b), (a + m - 1, b + m - 1, b + m - 1 + k, a + m - 1 + k)]
            colors += [rim, rim]
        for j in range(m - 1):
            a = (n - 1) * m + j
            faces.append((a, a + k, a + 1 + k, a + 1))
            colors.append(rim)
        obj = sheet(self.st, f"leaf{index}", np.zeros((2 * k, 3)), faces, colors)
        obj.matrix_world = self.matrix
        return obj

    def _write(self, name: str, rows: list, side: int):
        """Runy inkoustem. side -1 = levý blok, 1 = pravý, 0 = na horním listu (hýbe se s ním)."""
        mesh = fin.glyph_mesh(f"tome_{name}", 7, 6, self.reach * 0.74, self.H * 0.80, 5 + side, rows=rows)
        kit.paint(mesh, tuple(c * 0.8 for c in tone("#3d1f4d")))
        flat = np.zeros(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", flat)
        flat = flat.reshape(-1, 3)
        # řádky začínají nahoře vlevo (u levé stránky vlevo u okraje, u pravé u hřbetu)
        s = flat[:, 0] + self.reach * 0.37 + self.reach * 0.13
        v = flat[:, 1]
        obj = self.st.add(f"ink_{name}", mesh, self.st.toon, shadow=False)
        obj.matrix_world = self.matrix
        if side:
            x = s if side > 0 else s - self.reach
            move(obj, np.stack([x, v, self.top(x) + 0.0012], axis=1))
        else:
            obj["sv"] = 1
            self.ink_sv = (s, v)
        return obj

    def _ribbon(self):
        faces = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(12)]
        faces += [f[::-1] for f in faces]
        red, gold = tone("#b5402f"), kit.col("gold")
        colors = [gold if i % 12 >= 10 else red for i in range(24)]
        obj = sheet(self.st, "ribbon", np.zeros((26, 3)), faces, colors)
        obj.matrix_world = self.matrix
        return obj

    # tvar listu
    def curve(self, s, v, turn: float, lift: float, order: int):
        """Kde leží body (s, v) listu: úhel tečny podél listu se sčítá od hřbetu. Vrací polohy a normály líce."""
        s, v = np.asarray(s, np.float64), np.asarray(v, np.float64)
        steps = 48
        grid = (np.arange(steps) + 0.5) / steps * self.reach
        ds = self.reach / steps
        k = grid / self.reach                                              # 0 hřbet, 1 okraj
        slope = np.arctan2(np.diff(self.zs), np.diff(self.xs))
        rest = slope[np.clip(np.searchsorted(self.arc, grid) - 1, 0, len(slope) - 1)]
        eps = 0.0014 * (3 - order)
        rows = np.linspace(-self.H / 2, self.H / 2, 13)
        xs, zs, angles = [], [], []
        for row in rows:
            corner = 0.5 - row / self.H                                    # 1 = roh blíž k divákovi
            # zprvu vede volný okraj, v půli je list napjatý a do dosednutí se okraj opožďuje; bližší roh táhne o chlup napřed
            lead = 0.34 * (1 - turn * 2.0) * (k - 0.35)
            a = clamp_np(turn + (lead + 0.10 * (corner - 0.5)) * math.sin(math.pi * clamp(turn)) ** 0.8)
            a = a * a * (3 - 2 * a) * 0.35 + a * 0.65
            theta = rest * (1 - a) + (math.pi - rest) * a
            theta = theta + lift * (0.45 + 0.55 * corner) * smooth(0.30, 1.0, k) * (1 - a)
            x = np.concatenate(([0.0], np.cumsum(np.cos(theta)) * ds))
            z = np.concatenate(([0.0], np.cumsum(np.sin(theta)) * ds)) + self.top(0.0)
            z = np.maximum(z, self.top(x)) + eps
            xs.append(x)
            zs.append(z)
            angles.append(np.concatenate((theta[:1], (theta[1:] + theta[:-1]) / 2, theta[-1:])))
        xs, zs, angles = np.array(xs), np.array(zs), np.array(angles)
        fi = np.clip(s / ds, 0, steps - 1e-6)
        fj = np.clip((v + self.H / 2) / self.H * 12, 0, 12 - 1e-6)
        i, j = fi.astype(int), fj.astype(int)
        u, w = fi - i, fj - j

        def pick(table):
            return ((table[j, i] * (1 - u) + table[j, i + 1] * u) * (1 - w) + (table[j + 1, i] * (1 - u) + table[j + 1, i + 1] * u) * w)
        x, z, angle = pick(xs), pick(zs), pick(angles)
        return np.stack([x, v, z], axis=-1), np.stack([-np.sin(angle), np.zeros_like(angle), np.cos(angle)], axis=-1)

    def page(self, s: float, v: float, side: int = 1, up: float = 0.004) -> V:
        """Bod na stránce ve světě: s 0..1 od hřbetu k okraji, v -1..1 zdola nahoru."""
        x = side * s * self.W
        return self.matrix @ V((x, v * self.H / 2, float(self.top(x)) + up))

    def tick(self, st) -> None:
        n, m = self.N + 1, self.ROWS + 1
        s = np.repeat(np.linspace(0.004, self.reach, n), m)
        v = np.tile(np.linspace(-self.H / 2 + 0.002, self.H / 2 - 0.002, m), n)
        for index, obj in enumerate(self.leaves):
            turn = clamp(self.turn) if index == 0 else 0.0
            at, normal = self.curve(s, v, turn, self.lifts[index], index)
            move(obj, np.concatenate((at + normal * 0.0005, at - normal * 0.0005)))
        at, normal = self.curve(*self.ink_sv, clamp(self.turn), self.lifts[0], 0)
        move(self.ink, at + normal * 0.0012)
        self.ink.hide_render = self.turn >= 0.999
        self._wave(st.time)

    def _wave(self, t: float) -> None:
        """Stužka: leží na desce a přes hranu oltáře visí dolů; ve větru (flap) se zvedne a vlaje."""
        points, at, angle = [], np.array((0.03, -self.H / 2 - 0.004, 0.004)), 0.0
        for i in range(13):
            hang = clamp((i - 4) / 2.0)
            drop = math.radians(88) * hang * (1 - 0.72 * self.flap)
            swing = self.flap * hang * (0.5 * math.sin(t * 9.0 - i * 0.75) + 0.2 * math.sin(t * 15 - i * 1.3))
            side = -self.flap * hang * 1.0
            points += [at + np.array((-0.011, 0, 0)), at + np.array((0.011, 0, 0))]
            step = np.array((math.sin(side) * 0.9, -math.cos(drop) * math.cos(side), -math.sin(drop) + swing))
            at = at + step / np.linalg.norm(step) * 0.028
        move(self.ribbon, np.array(points))


def clamp_np(x):
    return np.clip(x, 0.0, 1.0)


def smooth(a: float, b: float, x):
    x = np.clip((x - a) / (b - a), 0.0, 1.0)
    return x * x * (3 - 2 * x)


# ---- svíčky --------------------------------------------------------------------------------------------------------

class Candle:
    """Plamen svíčky z plošek: kloní se po větru a zmenšuje se. burn 0..1, bend -1..1 (doleva záporně)."""

    def __init__(self, st, at, seed: int) -> None:
        self.at, self.seed, self.burn, self.bend = V(at), seed, 1.0, 0.0
        faces = []
        for ring in range(3):
            faces += [(ring * 4 + k, ring * 4 + (k + 1) % 4, ring * 4 + 4 + (k + 1) % 4, ring * 4 + 4 + k) for k in range(4)]
        self.shells = []
        for name, color, size in (("vnejsi", kit.mix("amber", "orange", 0.35), 1.0), ("jadro", kit.mix("yellow", "cream", 0.5), 0.6)):
            mat = kit.flat_material(f"FilmFlame_{name}", fixed=(*[c * 1.5 for c in color[:3]], 1.0))
            self.shells.append((sheet(st, f"flame_{name}{seed}", np.zeros((16, 3)), faces, [color] * len(faces), mat, shadow=False), size))
        self.lamp = st.lamp(self.at + V((0, 0, 0.09)), kit.mix("amber", "orange", 0.3), 0.0, radius=0.03)
        self.halo = fx.Glow(st, self.at, kit.mix("amber", "orange", 0.3)[:3], 0.3, 0.0)
        st.tickers.append(self)

    def tick(self, st) -> None:
        t = st.time
        alive = self.burn * (1 + 0.10 * noise(t * 7, self.seed) + 0.05 * noise(t * 17, self.seed + 3))
        bend = self.bend + 0.10 * noise(t * 2.3, self.seed + 9)
        for obj, size in self.shells:
            obj.hide_render = self.burn < 0.03
            points = []
            for height, radius in ((0.0, 0.016), (0.03, 0.029), (0.065, 0.019), (0.118, 0.0005)):
                h = height * (0.35 + 0.65 * alive) * (0.55 + 0.45 * size) * (1 - 0.25 * abs(bend))
                push = bend * h * 1.5 * (h / 0.11 + 0.25)
                r = radius * size * (0.5 + 0.5 * alive)
                for k in range(4):
                    a = k * math.pi / 2 + 0.4
                    points.append((self.at.x + push * -WIND.x + r * math.cos(a), self.at.y - 0.012 * (size < 1) + push * -WIND.y + r * math.sin(a),
                                   self.at.z + h))
            move(obj, np.array(points))
        self.lamp.data.energy = 1.5 * alive
        self.halo.at, self.halo.size, self.halo.power = self.at + V((bend * 0.03, 0, 0.05)), 0.26, 0.30 * alive


# ---- světluška -----------------------------------------------------------------------------------------------------

class Firefly:
    """Světluška z kvádrů s černou linkou: jediná herečka filmu. at = kde stojí, yaw = kam kouká, glow = zadeček, air = letí (křídla)."""

    PARTS = [((0.62, 0.42, 0.36), (0.10, 0, 0.42), "plum"), ((0.40, 0.46, 0.40), (0.58, 0, 0.50), "wine"),
             ((0.16, 0.10, 0.06), (0.86, 0.16, 0.76), "night"), ((0.16, 0.10, 0.06), (0.86, -0.16, 0.76), "night")]

    def __init__(self, st) -> None:
        self.at, self.yaw, self.pitch, self.roll = V((0, 0, -5)), 0.0, 0.0, 0.0
        self.glow, self.air, self.scale, self.look, self.gait = 1.0, 1.0, 0.040, 0.0, 0.0
        self.root = fin.empty(st, "svetluska")
        self.head = fin.empty(st, "svetluska_hlava", self.root, (0.36, 0, 0.44))
        line = _line_material()

        def part(size, at, color, parent, material=None, edge: float = 0.05):
            verts, faces = cube(size, at)
            obj = sheet(st, "svetluska_dil", verts, faces, [kit.col(color)] * 6, material, shadow=material is None)
            obj.parent = parent
            if edge:
                verts, faces = cube([s + 2 * edge for s in size], at)
                hull = sheet(st, "svetluska_linka", verts, [f[::-1] for f in faces], [(0, 0, 0)] * 6, line, shadow=False)
                hull.parent = parent
            return obj
        part((0.66, 0.46, 0.38), (0.02, 0, 0.44), "plum", self.root)
        part((0.44, 0.50, 0.44), (0.20, 0, 0.06), "wine", self.head)
        self.eyes = []
        for side in (-1, 1):
            part((0.10, 0.17, 0.24), (0.41, side * 0.15, 0.09), "white", self.head, edge=0.03)
            self.eyes.append(part((0.06, 0.09, 0.14), (0.46, side * 0.14, 0.09), "night", self.head, edge=0))
            feeler = part((0.05, 0.05, 0.34), (0.26, side * 0.14, 0.42), "night", self.head, edge=0)
            feeler.rotation_euler = (math.radians(-side * 14), math.radians(16), 0)
        self.tail_mat = kit.flat_material("FilmFireflyTail", fixed=(0.6, 0.9, 0.2, 1.0))
        self.tail = part((0.52, 0.44, 0.40), (-0.54, 0, 0.42), "glow", self.root, self.tail_mat)
        self.legs = [part((0.07, 0.07, 0.30), (x, side * 0.24, 0.14), "night", self.root, edge=0) for x in (-0.16, 0.06, 0.26) for side in (-1, 1)]
        wing_mat = kit.flat_material("FilmFireflyWing", blended=True, fixed=(0.62, 0.74, 0.95, 0.62))
        self.wings = []
        for side in (-1, 1):
            verts = [(0.10, 0, 0), (0.02, side * 0.62, 0), (-0.55, side * 0.72, 0), (-0.72, side * 0.34, 0), (-0.20, 0, 0)]
            wing = sheet(st, "svetluska_kridlo", verts, [(0, 1, 2, 3, 4)], [kit.col("ice")], wing_mat, shadow=False)
            wing.parent, wing.location = self.root, (0.10, side * 0.10, 0.66)
            self.wings.append(wing)
        self.lamp = st.lamp((0, 0, 0), kit.mix("glow", "yellow", 0.45), 0.0, radius=0.01)
        self.halo = fx.Soft(st, 2, "glow", "add", manual=True, near=0.12, max_screen=0.7, name="svetluska_zare")
        st.tickers.insert(0, self)

    def tail_world(self) -> V:
        return self.at + V((-math.cos(math.radians(self.yaw)) * 0.54, -math.sin(math.radians(self.yaw)) * 0.54, 0.42)) * self.scale

    def tick(self, st) -> None:
        t = st.time
        r = math.radians
        self.root.matrix_world = (M.Translation(self.at) @ M.Rotation(r(self.yaw), 4, "Z") @ M.Rotation(r(self.pitch), 4, "Y")
                                  @ M.Rotation(r(self.roll), 4, "X") @ M.Scale(self.scale, 4))
        self.head.rotation_euler = (0, r(-6 * math.sin(t * 1.7)), r(self.look))
        for side, wing in zip((-1, 1), self.wings):
            beat = math.sin(t * 2 * math.pi * 9.3) * 48 + 20                    # 9 máchnutí za vteřinu: na 24 snímcích se nezastaví
            fold = 6 + 5 * math.sin(t * 5) ** 6
            wing.rotation_euler = (r(side * (beat * self.air + fold * (1 - self.air))), 0, r(side * 38 * (1 - self.air)))
        for index, leg in enumerate(self.legs):
            leg.rotation_euler = (0, r(24 * math.sin(self.gait * 6.28 + index * 2.4) * (1 - self.air) + 30 * self.air), 0)
        level = clamp(self.glow, 0.0, 1.5)
        dark, bright = np.array(kit.mix("moss", "night", 0.45)[:3]), np.array(kit.mix("glow", "yellow", 0.35)[:3]) * 1.5
        self.tail_mat.node_tree.nodes["color"].outputs[0].default_value = (*(dark + (bright - dark) * min(1.0, level)), 1.0)
        tail = self.tail_world()
        self.lamp.location = tail + V((0, 0, 0.012))
        self.lamp.data.energy = 0.045 * level
        rgb = kit.mix("glow", "yellow", 0.4)[:3]
        self.halo.show(np.array([tuple(tail)] * 2, np.float32), np.array((0.05, 0.16), np.float32),
                       np.array([(*rgb, 0.55 * level), (*rgb, 0.16 * level)], np.float32))


# ---- měsíc ---------------------------------------------------------------------------------------------------------

def direction(azimuth: float, height: float) -> V:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


class Moon:
    """Velký hranatý měsíc s krátery (stejný jako nad mýtinou Dvouhlavého Vlka), jede s kamerou v nekonečnu."""

    FAR = 430.0
    CRATERS = [(-0.38, 0.30, 0.25), (0.28, 0.44, 0.15), (0.10, -0.10, 0.20), (-0.50, -0.30, 0.15), (0.50, -0.02, 0.11), (0.30, -0.52, 0.22),
               (-0.10, -0.62, 0.10), (-0.05, 0.68, 0.10)]

    def __init__(self, st) -> None:
        self.way, self.radius = direction(140, 20), 7.0
        verts, faces, colors = [], [], []

        def disc(x, y, r, n, color, z, turn=0.0) -> None:
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts.extend((x + r * math.cos(turn + k * math.tau / n), y + r * math.sin(turn + k * math.tau / n), z) for k in range(n))
            colors.append(color)
        disc(0, 0, 1.0, 24, (0.70, 0.64, 0.48), 0.0)
        disc(0.05, 0.05, 0.90, 20, (0.80, 0.75, 0.58), 0.002)
        for k, (x, y, r) in enumerate(self.CRATERS):
            disc(x, y, r, 7 + k % 3, (0.52, 0.49, 0.41), 0.004, k * 0.7)
            disc(x + 0.12 * r, y - 0.12 * r, r * 0.72, 7 + k % 3, (0.62, 0.58, 0.47), 0.006, k * 0.7)
        mat = bpy.data.materials.new("FilmMoon")                               # svítí sám a mlha na něj nesahá
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        self.obj = sheet(st, "mesic", verts, faces, colors, mat, shadow=False)
        self.stars = kit._Stars(st, count=260)
        self.stars.strength = 0.8
        st.tickers += [self, self.stars]

    def tick(self, st) -> None:
        size = self.FAR * math.tan(math.radians(self.radius))
        face = (-self.way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.obj.matrix_world = M.Translation(st.cam.matrix_world.translation + self.way * self.FAR) @ face @ M.Scale(size, 4)


# ---- stavba --------------------------------------------------------------------------------------------------------

def plant(st) -> None:
    """Les za hranou mapy: tytéž herní stromy v několika řadách, ať louka nekončí prázdnem."""
    n = 0
    for gap, step, size in ((2.6, 2.3, 1.25), (5.4, 2.8, 1.6), (9.0, 3.2, 2.0), (13.5, 3.8, 2.3)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        for ax, ay, bx, by in ((x0, y1, x1, y1), (x1, y1, x1, y0), (x1, y0, x0, y0), (x0, y0, x0, y1)):
            length = math.hypot(bx - ax, by - ay)
            for k in range(int(length / step)):
                n += 1
                w = (k + 0.7 * rand(n, 3)) * step / length
                x, y = ax + (bx - ax) * w + 1.4 * (rand(n, 4) - 0.5), ay + (by - ay) * w + 1.4 * (rand(n, 5) - 0.5)
                st.model(f"conifer_{n % 3}", (x, y, 0.0), 360 * rand(n, 6), size * (0.85 + 0.35 * rand(n, 7)))
    for name, azimuth, far, size in (("far_hills_0", 60, 130, 1.5), ("far_hills_1", 115, 140, 1.7), ("far_hills_0", 165, 130, 1.6),
                                     ("far_hills_1", 215, 140, 1.6)):
        st.model(name, V((13, -10, -1.0)) + direction(azimuth, 0) * far, azimuth + 90, size)


class Litter:
    """Listí, které nese poryv: rozprostřené po dráze záběru, letí po větru a točí se. Mimo poryv není."""

    def __init__(self, st, count: int = 46) -> None:
        self.count = count
        self.soft = fx.Soft(st, count, shape="leaf", blend="lit", manual=True, near=0.35, max_screen=0.09, name="listi")
        self.rgb = np.array([kit.col(("leaf", "gold", "amber", "moss", "lime")[k % 5]) for k in range(count)], np.float32)
        st.tickers.insert(0, self)

    def tick(self, st) -> None:
        t = st.time
        at, size = np.zeros((self.count, 3), np.float32), np.zeros(self.count, np.float32)
        side = V((-WIND.y, WIND.x, 0))
        for k in range(self.count):
            start = 13.6 + 5.2 * rand(k, 1)                                    # kdy lístek mine oltář
            age = t - start
            if not -2.6 < age < 2.2:
                continue
            speed = 3.4 + 1.6 * rand(k, 2)
            p = (ALTAR + WIND * (speed * age) + side * (3.4 * (rand(k, 3) - 0.5) + 0.25 * math.sin(t * 2.1 + k))
                 + V((0, 0, 0.55 + 1.35 * rand(k, 4) + 0.22 * math.sin(t * 2.7 + k * 1.9))))
            at[k], size[k] = tuple(p), 0.042 * (0.7 + 0.6 * rand(k, 5)) * min(1.0, (age + 2.6) * 3, (2.2 - age) * 3)
        self.soft.show(at, size, self.rgb)
        r = np.array([rand(k, 6) for k in range(self.count)], np.float32)
        self.soft.rot[:] = r * 6.3 + t * (2.0 + 3.0 * r)
        self.soft.age[:] = t * (0.8 + r)
        self.soft.param[:] = r


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    clear_model(place)
    plant(st)
    st.moon = Moon(st)
    place.flora.sway(0.8, ALTAR, 30.0, wind=(WIND.x, WIND.y))
    nature.mow(place.grass, ALTAR, 0.9)
    st.grass = nature.GrassWind(st, place.grass, direction=(WIND.x, WIND.y), strength=0.5)
    st.lamps = [(lamp, lamp.data.energy) for lamp in place.lamps]
    st.flicker = nature.LampFlicker(st, [lamp for lamp in place.lamps if (lamp.location - ALTAR).xy.length > 1.0], 0.5, halo=0.8)
    st.violet = min(place.lamps, key=lambda lamp: (lamp.location - ALTAR).xy.length)
    st.book = Tome(st)
    st.candles = [Candle(st, at, seed) for seed, at in enumerate(FLAMES)]
    st.crystal = fx.Glow(st, (20.5, -8.193, 1.66), "orchid", 0.55, 0.0)
    st.fly = Firefly(st)
    st.flies = nature.vfx.Motes(st, (18.5, -7.5, 1.0), (15, 12, 1.6), 46, "fireflies", seed=4)
    st.litter = Litter(st)
    st.cursor = Caret(st, st.book)


class Caret:
    """Kurzor: krátká svislá čárka na začátku prvního řádku. Svítí jen on, papír kolem lehce zezlátne."""

    def __init__(self, st, book) -> None:
        self.at = book.page(0.17, 0.72, 1, 0.0035)
        verts, faces = cube((0.0065, 0.040, 0.0012))
        self.mat = kit.flat_material("FilmCaret", fixed=(1.0, 0.86, 0.50, 1.0))
        self.obj = sheet(st, "kurzor", verts, faces, [kit.col("cream")] * 6, self.mat, shadow=False)
        self.obj.location = self.at
        self.lamp = st.lamp(self.at + V((0, 0, 0.035)), kit.mix("amber", "cream", 0.3), 0.0, radius=0.02)
        self.power = 0.0
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.obj.hide_render = self.power < 0.02
        self.mat.node_tree.nodes["alpha"].outputs[0].default_value = clamp(self.power)
        self.lamp.data.energy = 0.012 * self.power


# ---- světlo --------------------------------------------------------------------------------------------------------

MOONLIT = (0.62, 0.78, 1.0)
NIGHT = dict(sun=(196, 42, MOONLIT, 1.35, 0.50), shade=(0.050, 0.070, 0.150), rim=(120, 22, "ice", 0.40),
             sky=((0.125, 0.155, 0.27), (0.045, 0.070, 0.16), (0.012, 0.022, 0.070)), fog=(0.75, 9.0, 60.0, (0.060, 0.085, 0.165)),
             grade=(0.96, 0.99, 1.04), moon=(137, 21.0, 7.0))
#: U knihy: papír nesmí svítit jako ve dne, teplo dávají svíčky.
PAGE = {**NIGHT, "sun": (196, 40, MOONLIT, 1.25, 0.34), "shade": (0.055, 0.070, 0.135)}
COLD = {**PAGE, "sun": (28, 34, MOONLIT, 1.35, 0.42)}          # po sfouknutí: měsíc zprava, list vrhá stín doleva před sebe
LOOK = {MEADOW: {**NIGHT, "moon": (133, 10.0, 7.0)}, ARRIVE: NIGHT, WALK: PAGE, GUST: NIGHT, CANDLES: PAGE, EDGES: COLD, TURN: COLD, CALM: PAGE, RETURN: PAGE, CURSOR: PAGE}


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
    st.grade(look["grade"])
    *way, st.moon.radius = look["moon"]
    st.moon.way = direction(*way)
    st.contrast(0.004, 0.84)
    st.painted_clouds(0.35)


# ---- hra světlušky -------------------------------------------------------------------------------------------------

def act(st, t: float) -> None:
    fly, book = st.fly, st.book
    fly.look, fly.pitch, fly.roll, fly.gait = 0.0, 0.0, 0.0, 0.0
    fly.glow = 0.85 + 0.15 * math.sin(t * 2.6)
    line = [book.page(0.17 + 0.58 * w, 0.03, 1, 0.006) for w in (0.0, 1.0)]    # poslední, nedopsaný řádek
    stop = line[0].lerp(line[1], 0.60)
    if t < WALK:                                                               # přílet a dosednutí
        way = [(4.6, V((22.5, -11.6, 0.55))), (6.2, V((21.9, -10.4, 0.95))), (7.3, V((21.35, -9.5, 1.40))), (8.2, V((20.62, -9.12, 1.52))),
               (8.9, V((20.40, -8.86, 1.40))), (9.6, line[0] + V((0.0, 0, 0)))]
        fly.at = V(path(t, [(a, tuple(b)) for a, b in way]))
        ahead = V(path(t + 0.1, [(a, tuple(b)) for a, b in way])) - fly.at
        fly.air = 1.0 - ramp(t, 9.5, 9.75)
        turn = math.degrees(math.atan2(ahead.y, ahead.x)) if ahead.length > 0.004 else 0.0
        fly.yaw = turn if t < 9.2 else turn * (1 - ramp(t, 9.2, 9.7))
        fly.at += V((0, 0, 0.025 * math.sin(t * 5.2))) * fly.air * (1 - ramp(t, 8.8, 9.5))
        fly.pitch = -14 * fly.air
    elif t < CANDLES:                                                          # po řádku k poslednímu znaku
        walk = key(t, [(10.7, 0.0), (11.7, 0.52, "inout"), (12.0, 0.52), (12.6, 1.0, "inout")])
        fly.at, fly.air, fly.yaw, fly.gait = line[0].lerp(stop, walk), 0.0, 0.0, walk * 5
        fly.look = key(t, [(11.7, 0), (11.85, -24), (12.0, -24), (12.2, 0), (12.8, 0), (13.05, 34), (13.5, 34), (13.75, -30)])
        fly.yaw = key(t, [(12.9, 0), (13.4, -30)])
    elif t < EDGES:                                                            # drží se, pak ji vítr sebere
        grip = t - CANDLES
        away = ramp(t, 18.7, 20.3, "in")
        fly.at = stop + V((-0.05, 0.01, 0)) * ramp(t, 17.9, 18.6) + V((-1.9, 0.55, 0.75)) * away
        fly.at.z += 0.05 * math.sin(math.pi * clamp((t - 18.7) / 0.6)) * (t > 18.7)
        fly.yaw = 0 + 620 * away
        fly.pitch = key(t, [(17.5, 0), (18.0, -16), (18.7, -28)]) + 5 * math.sin(t * 31) * (grip > 0.4)
        fly.roll = 380 * away
        fly.air = ramp(t, 18.5, 18.8)
        fly.glow *= 1 - 0.5 * ramp(t, 18.0, 18.6)
    elif t < RETURN:
        fly.at = V((0, 0, -5))
        fly.glow = 0.0
    else:                                                                      # vrátí se na čistou stránku
        first = book.page(0.17, 0.72, 1, 0.006)
        way = [(32.4, V((20.0, -8.95, 1.62))), (33.3, V((20.42, -8.90, 1.43))), (34.0, V((20.72, -8.66, 1.36))), (34.7, first)]
        leave = [(36.75, first), (37.1, first + V((0.03, -0.02, 0.05))), (37.7, first + V((0.30, -0.10, 0.28))), (38.3, first + V((0.8, -0.2, 0.7)))]
        route = way if t < 36.0 else leave
        fly.at = V(path(t, [(a, tuple(b)) for a, b in route]))
        ahead = V(path(t + 0.1, [(a, tuple(b)) for a, b in route])) - fly.at
        fly.air = 1.0 - ramp(t, 34.6, 34.85) + ramp(t, 36.55, 36.75)
        turn = math.degrees(math.atan2(ahead.y, ahead.x)) if ahead.length > 0.004 else -20.0
        fly.yaw = turn if t < 34.2 else key(t, [(34.2, turn), (34.7, -55)]) if t < 34.7 else key(t, [(34.7, -55), (36.8, -55), (37.2, -18)])
        fly.look = key(t, [(34.9, 0), (35.1, 22), (35.35, 22), (35.6, 0)])
        fly.at += V((0, 0, 0.012 * math.sin(t * 6))) * fly.air * (t < 34.3)
        fly.glow = key(t, [(34.7, 0.9), (34.95, 0.06), (35.10, 0.06), (35.22, 1.25), (35.75, 1.25), (35.87, 0.06), (36.10, 0.06), (36.22, 1.25), (36.75, 1.25),
                           (37.1, 0.9)])


# ---- kamera --------------------------------------------------------------------------------------------------------

def travel(t: float, start: float, end: float, points: list) -> V:
    """Plynulý průjezd kamery body rozloženými rovnoměrně po záběru."""
    n = len(points) - 1
    return V(path(t, [(start + (end - start) * i / n, tuple(p)) for i, p in enumerate(points)]))


def shoot(st, t: float) -> None:
    book, fly, B = st.book, st.fly, BOOK
    breath = V((noise(t * 0.6, 3), noise(t * 0.5, 8), 0.6 * noise(t * 0.7, 12)))
    shot = shot_of(t)
    st.flies.visible = shot in (MEADOW, ARRIVE, GUST, CALM)
    st.focus(None)
    if shot == MEADOW:
        # nad řadou stromů na východním okraji, mezerou u (25,5; -12,6) dolů a kolem koruny stromu u (23,5; -12,5)
        at = travel(t, -0.6, 6.4, [V((27.6, -16.8, 6.6)), V((25.4, -12.6, 4.3)), V((22.9, -10.6, 2.3))])
        look = travel(t, -0.6, 6.4, [V((17.2, -5.2, 9.6)), V((18.6, -6.2, 5.4)), V((19.9, -8.1, 1.3))])
        st.camera(at + breath * 0.02, look, fov=48)
    elif shot == ARRIVE:
        at = travel(t, 5.4, 10.8, [V((23.0, -11.4, 1.25)), V((21.9, -11.0, 1.60)), V((20.9, -10.2, 1.82))])
        look = V(spline(t, [(5.4, (21.0, -8.9, 1.25)), (7.6, (20.75, -8.75, 1.32)), (10.8, (20.55, -8.62, 1.22))]))
        st.camera(at + breath * 0.012, look, fov=40)
        st.focus((fly.at - at).length, 3.2)
    elif shot == WALK:
        at = travel(t, 10.0, 14.6, [B + V((0.36, -0.36, 0.17)), B + V((0.42, -0.27, 0.155)), B + V((0.46, -0.18, 0.16))])
        st.camera(at + breath * 0.002, fly.at.lerp(book.page(0.42, 0.05), 0.35) + V((0, 0, 0.018)), fov=36)
        st.focus((fly.at - at).length, 5.0)
    elif shot == GUST:
        # jen uvnitř mýtiny: řada stromů na východním okraji (x ≈ 25,5) je hustá a za ní stojí další
        at = travel(t, 14.0, 17.6, [ALTAR - WIND * 4.0 + V((0.1, -0.9, 0.50)), ALTAR - WIND * 2.9 + V((0.1, -0.75, 0.90)), ALTAR - WIND * 1.9 + V((0, -0.55, 1.55))])
        look = travel(t, 14.0, 17.6, [ALTAR + V((-1.2, 0.6, 1.5)), ALTAR + V((-0.3, 0.1, 1.40)), B + V((0, 0.05, 0.10))])
        st.camera(at + breath * 0.02, look, fov=50, roll=key(t, [(14.2, -3), (17.4, 1.5)]))
    elif shot == CANDLES:
        at = travel(t, 17.0, 20.8, [B + V((-0.78, -1.36, 0.33)), B + V((-0.64, -1.39, 0.36)), B + V((-0.46, -1.41, 0.40))])
        st.camera(at + breath * 0.004, B + V((0.12, 0.24, 0.19)), fov=52)
        st.focus((fly.at - at).length if t < 18.9 else (B + V((0.1, 0.1, 0.1)) - at).length, 5.0)
    elif shot == EDGES:
        at = travel(t, 20.0, 24.6, [B + V((0.34, -0.50, 0.21)), B + V((0.52, -0.37, 0.20)), B + V((0.62, -0.18, 0.22))])
        look = travel(t, 20.0, 24.6, [B + V((0.12, -0.14, 0.06)), B + V((0.26, -0.10, 0.065)), B + V((0.27, -0.02, 0.08))])
        st.camera(at + breath * 0.002, look, fov=40)
        st.focus((look - at).length, 5.0)
    elif shot == TURN:
        at = travel(t, 23.8, 29.4, [B + V((0.10, -0.92, 0.22)), B + V((0.02, -0.88, 0.42)), B + V((-0.12, -0.74, 0.66))])
        st.camera(at + breath * 0.004, B + V((0.0, 0.03, 0.11 - 0.05 * ramp(t, 25, 29))), fov=52)
        st.focus((B - at).length, 7.0)
    elif shot == CALM:
        at = travel(t, 28.6, 33.2, [B + V((0.85, -1.15, 1.15)), B + V((0.70, -1.35, 1.45)), B + V((0.50, -1.6, 1.80))])
        st.camera(at + breath * 0.008, B + V((-0.03, 0.12, 0.0)), fov=44)
    elif shot == RETURN:
        spot = book.page(0.17, 0.72)
        at = travel(t, 32.4, 38.0, [spot + V((0.10, -0.42, 0.20)), spot + V((0.16, -0.34, 0.16)), spot + V((0.19, -0.29, 0.145))])
        st.camera(at + breath * 0.002, spot + V((0.02, 0, 0.022)), fov=38)
        st.focus((spot - at).length, 5.0)
    else:
        spot = st.cursor.at
        w = ease((t - CURSOR) / (END - CURSOR), "inout")
        at = spot + V((0.13 - 0.05 * w, -0.33 + 0.07 * w, 0.40 - 0.09 * w))
        st.camera(at + breath * 0.0015, spot + V((0.075 - 0.03 * w, -0.045 + 0.02 * w, 0)), fov=38)
        st.focus((spot - at).length, 7.0)


# ---- snímek --------------------------------------------------------------------------------------------------------

def frame(st, t: float) -> None:
    light(st, t)
    # vítr: nejdřív louka, pak oltář, pak kniha
    gust = key(t, [(13.8, 0.0), (14.9, 1.0), (23.5, 0.85), (28.2, 0.0)])
    st.grass.strength = 0.45 + 0.9 * gust
    blow = key(t, [(16.6, 0.0), (17.6, 0.8), (18.5, 1.0), (22.0, 0.9), (26.5, 0.55), (29.4, 0.0)])
    for i, candle in enumerate(st.candles):
        candle.bend = -blow * (0.9 + 0.25 * noise(t * 5.0, 30 + i))
        candle.burn = key(t, [(16.8, 1.0), (18.6, 0.30), (20.4, 0.16), (28.6 + 0.35 * i, 0.16), (30.6 + 0.35 * i, 1.0)])
    st.violet.data.energy = 3.0 + 0.4 * math.sin(t * 1.6)
    st.crystal.power = 0.28 + 0.04 * math.sin(t * 1.6)
    # kniha
    book = st.book
    book.flap = key(t, [(16.9, 0.0), (17.9, 0.85), (22.5, 0.9), (27.0, 0.4), (29.4, 0.0)]) * (0.86 + 0.14 * noise(t * 4, 60))
    shiver = lambda seed, speed: 0.5 + 0.5 * math.sin(t * speed + seed) * (0.7 + 0.3 * noise(t * 3.1, seed))      # noqa: E731
    top = key(t, [(17.6, 0.0), (18.6, 0.18), (20.4, 0.16), (21.4, 0.34), (22.2, 0.20), (23.2, 0.62), (24.2, 0.95), (25.4, 0.0)])
    second = key(t, [(20.6, 0.0), (21.5, 0.30), (22.2, 0.14), (22.9, 0.36), (23.7, 0.0)])
    third = key(t, [(21.0, 0.0), (21.7, 0.16), (22.4, 0.0)])
    book.lifts = [top * (0.72 + 0.28 * shiver(1, 11.0)), second * (0.6 + 0.4 * shiver(2, 13.0)), third * (0.6 + 0.4 * shiver(3, 15.0))]
    book.turn = key(t, [(FLIPS[0], 0.0), (FLIPS[0] + 1.5, 0.42, "in"), (FLIPS[1], 1.0, "out")])
    # kurzor: světluščin rytmus, tatáž čárka na témže místě
    st.cursor.power = max(ramp(t, b, b + 0.06) * (1 - ramp(t, b + BLINK, b + BLINK + 0.08)) for b in BLINKS)
    act(st, t)
    shoot(st, t)
    st.fade(max(1.0 - ramp(t, 0.0, 1.6, "out"), ramp(t, BLINKS[-1] + BLINK, BLINKS[-1] + BLINK + 0.5)), "black")

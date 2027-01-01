"""Jazyk Stvoření – závěrečný film po dohrání (spouštěč "ending"). Nejslavnostnější film hry, 88 s.

Oblouk: noc → světla se vracejí → zlatý den.
Úvodní film (intro_world) skončil tím, že okna zhasla a jejich světla uletěla k nebi. Tady se vracejí domů.
Malý kluk, který ve vesnici chytí první vrácené světlo, je pak u Adiny věže hrdinův učedník.

   0,0– 6,5  SÍŇ, NOC: jeřáb od hvězd dolů uličkou k hrdinovi a velmistrovi; lucerny jen doutnají, mistři stojí kolem.
   6,5–11,5  HRDINA: podívá se na dlaň, otevře ji a rozkvete runa – Mistrovské dílo. Zlaté světlo mu padne do tváře.
  11,5–16,0  VELMISTR přes hrdinovo rameno: užasne, usměje se, ukloní se. (titulek: Rada uznává dílo)
  16,0–21,0  DESKA: runa odletí do Mistrovské desky, vlna světla rozžehne lucerny a obelisky, mistři jásají.
  21,0–26,0  VZHŮRU: podhled na hrdinu, sloup světla stoupá ke hvězdám a hvězdy se dají do pohybu.
  26,0–33,0  KRAJINA Z VÝŠKY: světla padají z nebe jako tichý déšť na temnou krajinu. (titulek: světla se vracejí)
  33,0–39,5  VESNICE: temná náves, lidé vzhlížejí; světla dosedají do oken a ta se jedno po druhém rozsvěcejí.
  39,5–45,5  KLUK: první světlo si sedne do dětských dlaní, rozzáří mu tvář.
  45,5–52,5  U ADINY VĚŽE, zlatý den: hrdina jde s klukem přes dlažbu, Ada mává. (titulek: tady to začalo)
  52,5–58,5  LEKCE: hrdina klekne, otevře dlaň, nad ní táž runa. Kluk zírá.
  58,5–65,5  PRVNÍ POKUS: kluk sevře prsty moc brzy, znak zhasne, kluk sklopí hlavu.
  65,5–69,5  HRDINA počká a povzbudí ho. (titulek: zkus to znovu)
  69,5–75,0  DRUHÝ POKUS: runa se dotvoří a drží, úžas a smích.
  75,0–79,5  ADA ve dveřích: ruka na srdce, kývne; hrdina jí to vrátí.
  79,5–88,0  OBĚ RUNY stoupají nad věž, kamera s nimi k obloze; údolím svítí okna. (titulek: předej dál) Do tmy.

Stav (31. 12.): všech 15 záběrů prošlo stilly (--scale 0.5) a lintem z --dry; rychlý náhled celého filmu dělá hlavní agent.
Zbývá prohlédnout v pohybu: vzlet díla k desce (16,5–18,3 s), rozsypání dětské runy (62,3 s) a vzlet obou run (81,2 s).
"""
from __future__ import annotations

import math

import numpy as np

from film import fx, kit, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, lerp, noise, ramp, rand
from film.timeline import path as _path
from film.world import Location

from scenes import _krajina as kraj
from scenes._logo import Cubes, _boxes

V = kit.Vector

META = {
    "id": "ending", "duration": 88.0, "order": 400,
    "title": {"cs": "Jazyk Stvoření", "en": "The Language of Creation"},
    "trigger": "ending",
    "locations": [("council_hall", 20, 14, 26), "prologue", ("village", 8, 12, 60)],
    "captions": [
        (12.4, 15.8, "Rada uznává tvé Mistrovské dílo.", "The Council recognises your Masterwork."),
        (27.6, 31.6, "Světla se vracejí, jedno po druhém.", "The lights are coming back, one by one."),
        (40.6, 44.2, "Svět má nového mága.", "The world has its new mage."),
        (66.0, 69.4, "Nevadí. Zkus to znovu.", "That's all right. Try again."),
        (81.4, 85.6, "Co ses naučil, předej dál.", "Pass on what you have learned."),
    ],
    "sound": {"music": {"file": "village.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 2.5}},
}

#: Začátky záběrů.
CRANE, WORK, MASTER, BOARD, UP = 0.0, 6.5, 11.5, 16.0, 21.3
LAND, SQUARE, KID = 26.0, 33.0, 39.5
WALK, LESSON, FAIL, CALM, AGAIN, ADA, RISE = 45.5, 52.5, 58.5, 65.5, 69.5, 75.0, 79.5
SHOTS = (CRANE, WORK, MASTER, BOARD, UP, LAND, SQUARE, KID, WALK, LESSON, FAIL, CALM, AGAIN, ADA, RISE)
END = META["duration"]

#: Síň a prolog stojí stranou krajiny (ta má souřadnice mapy světa, viz _krajina.py).
HALL, PRO = V((3000, 0, 0)), V((3000, 600, 0))
FLOOR = 43.26
H, E, DESK = (HALL + V((x, y, FLOOR)) for x, y in ((31.6, -14.5), (33.5, -14.5), (36.5, -14.5)))
CROWN = DESK + V((-0.1, -0.35, 2.75))      # kde se dílo rozzáří nad Mistrovskou deskou
LAUNCH, DOCK = 16.5, 18.3                  # runa opustí dlaň a dosedne nad desku
#: Vesnice Proměnných: náves se studnou, kluk stojí u ní.
CENTER = (21.0, -15.0)
KIDSPOT = (21.9, -16.5)
CATCH = 42.1                               # světlo dosedne do dětských dlaní
#: U Adiny věže (souřadnice mapy prologu).
HK, KK, ADASPOT = (PRO + V(p) for p in ((12.35, -9.3, 0), (13.5, -9.3, 0), (13.5, -6.6, 0)))
BROKEN, WHOLE = 62.3, 72.7                 # první znak se rozsype, druhý se dotvoří
LIFT = 81.2                                # obě runy opustí dlaně

#: Runa, která se předává: kosočtverec s jiskrou uvnitř. Tatáž je Mistrovské dílo i první kouzlo kluka.
SIGN = ("...#...",
        "..#.#..",
        ".#.#.#.",
        "#.###.#",
        ".#.#.#.",
        "..#.#..",
        "...#...")


# ---- runa z kostek světla -----------------------------------------------------------------------------------
class Sigil:
    """Znak složený ze svítících kostek. form 0..1 = jak daleko je složený, burst = sekundy od rozsypání (kostky padají)."""

    def __init__(self, st, seed: int, size: float = 0.27) -> None:
        cells = [(c - 3, 3 - r) for r, row in enumerate(SIGN) for c, ch in enumerate(row) if ch == "#"]
        cells.sort(key=lambda p: -math.hypot(*p))              # skládá se od okraje k jiskře uprostřed
        self.n, self.cells, self.size = len(cells), np.array(cells, np.float32), size
        self.at, self.form, self.power, self.burst = V((0, 0, -50)), 0.0, 0.0, 0.0
        self.turn, self.floor, self.shine = 0.0, -1e9, 1.0
        verts, faces = _boxes(np.zeros((self.n, 3), np.float32), np.ones((self.n, 3), np.float32))
        self.unit = verts.reshape(self.n, 8, 3)
        self.mesh = kraj._mesh(f"sigil{seed}", verts, faces)
        far = np.clip(np.hypot(self.cells[:, 0], self.cells[:, 1])[:, None] / 2.2, 0, 1)
        gold = np.array(kit.col("amber")[:3]) * 0.7 + np.array(kit.col("yellow")[:3]) * 0.5
        tone = np.array(kit.col("cream")[:3]) * (1 - far) + gold * far
        color = np.ones((self.n, 6, 4), np.float32)
        for side, shade in enumerate((0.55, 1.15, 1.3, 0.6, 0.75, 0.75)):
            color[:, side, :3] = tone * shade * 1.25
        kraj._corner_colors(self.mesh, np.repeat(color.reshape(-1, 4), 4, axis=0))
        self.obj = st.add(f"sigil{seed}", self.mesh, kit.flat_material("FilmFlatSolid"), shadow=False)
        self.glow = fx.Glow(st, (0, 0, 0), "amber", 0.3, 0.0)
        self.lamp = st.lamp((0, 0, 0), kit.mix("amber", "yellow", 0.4), 0.0, radius=0.12)
        self.a = np.array([rand(i, seed) for i in range(self.n)], np.float32) * math.tau
        self.b = np.array([rand(i, seed + 1) for i in range(self.n)], np.float32)
        st.tickers.insert(0, self)

    def tick(self, st) -> None:
        shown = self.power > 0.004 and (self.form > 0.001 or self.burst > 0)
        self.obj.hide_render = not shown
        self.glow.power, self.lamp.data.energy = 0.0, 0.0
        if not shown:
            return
        t, cell = st.time, self.size / 7
        late = np.arange(self.n) / self.n * 0.55
        w = np.clip((self.form - late) / 0.45, 0, 1)
        w = w * w * (3 - 2 * w)
        right, _, _ = st.camera_axes()
        yaw = math.atan2(right.y, right.x) + math.radians(self.turn)
        side = np.array((math.cos(yaw), math.sin(yaw), 0.0), np.float32)
        home = self.cells[:, :1] * cell * side + self.cells[:, 1:] * cell * np.array((0, 0, 1), np.float32)
        swirl = self.a + t * 2.4 + (1 - w) * 3.0
        radius = (self.size * (0.55 + 0.6 * self.b))[:, None]
        cloud = np.stack([np.cos(swirl), np.sin(swirl), np.sin(self.a * 3 + t * 1.6) * 0.8 - 0.25], 1) * radius
        at = home * w[:, None] + cloud * (1 - w)[:, None]
        grow = np.clip(self.form * 6 - late * 3, 0, 1) * (0.55 + 0.45 * w)
        if self.burst > 0:                                     # rozsypané kostky padají, dosednou a zhasnou
            s = self.burst
            out = np.stack([np.cos(self.a), np.sin(self.a), 0 * self.a], 1) * (0.35 * (0.4 + self.b))[:, None]
            at = at + out * s
            at[:, 2] += 0.5 * self.b * s - 2.6 * s * s
            at[:, 2] = np.maximum(at[:, 2], self.floor - self.at.z + cell * 0.5)
            grow = grow * np.clip(1.5 - 1.1 * s - 0.4 * self.b, 0, 1)
        at = at + np.array(tuple(self.at), np.float32)
        body = self.unit * (cell * 0.92 * grow * min(1.0, self.power * 1.6))[:, None, None]
        turn = yaw + (1 - w) * (3.0 + self.a)
        c, s = np.cos(turn)[:, None], np.sin(turn)[:, None]
        verts = np.stack([body[:, :, 0] * c - body[:, :, 1] * s, body[:, :, 0] * s + body[:, :, 1] * c, body[:, :, 2]], -1)
        self.mesh.vertices.foreach_set("co", (verts + at[:, None]).astype(np.float32).ravel())
        self.mesh.update()
        level = self.power * (0.25 + 0.75 * float(w.mean())) * (1.0 if self.burst <= 0 else clamp(1 - 1.4 * self.burst))
        self.glow.at, self.glow.size, self.glow.power = self.at, self.size * 2.3, 0.35 * level
        self.lamp.location = self.at + V((0, -0.05, 0.05))
        self.lamp.data.energy = 3.6 * level * self.shine


class Beam:
    """Sloup světla nad deskou: tři svislé stuhy a jiskry, které v něm stoupají ke hvězdám."""

    def __init__(self, st) -> None:
        self.trails, self.power, self.height = fx.Trails(st, 120, near=0.4, name="beam"), 0.0, 0.0
        self.sparks = fx.Soft(st, 900, shape="glow", blend="add", colors=["cream", "yellow", "amber"], near=0.5,
                              max_screen=0.06, turbulence=0.35, size=[(0, 0.5), (0.2, 1), (1, 0.8)],
                              alpha=[(0, 0), (0.08, 1), (0.75, 0.9), (1, 0)], seed=5, name="rising")
        st.tickers.insert(0, self)

    def tick(self, st) -> None:
        self.trails.clear()
        if self.power <= 0.01:
            return
        z = np.linspace(0, 1, 16)
        points = np.stack([np.full(16, CROWN.x), np.full(16, CROWN.y), CROWN.z - 1.2 + z * (self.height + 1.2)], 1)
        for width, tone, level in ((2.6, "amber", 0.10), (1.0, "yellow", 0.20), (0.32, "cream", 0.55)):
            color = np.tile(np.array(kit.col(tone), np.float32), (16, 1))
            color[:, 3] = (level * self.power * np.clip(z * 9, 0, 1) * (1 - z) ** 0.8
                           * (0.94 + 0.06 * math.sin(st.time * 2.2 + width)))
            self.trails.line(points, width, color)


# ---- stavba -------------------------------------------------------------------------------------------------
def build(st: kit.Stage) -> None:
    st.hall = Location(st, "council_hall", (20, 14), 26, offset=HALL, light=False)
    st.pro = Location(st, "prologue", offset=PRO, light=False)
    st.land = kraj.Land(st, [kraj.Piece("village", (8, 12), 60, LAND - 0.1, WALK)], CENTER)
    # prolog je malá mapa: kopce kolem dokola zakryjí holý obzor za lesem (jen u věže, ze síně by svítily přes hradbu)
    st.hills = []
    for name, azimuth, far, size in (("far_hills_0", 20, 120, 1.6), ("far_mountain_1", 66, 190, 2.4), ("far_hills_1", 104, 130, 1.7),
                                     ("far_mountain_0", 140, 200, 2.5), ("far_hills_0", 178, 125, 1.6), ("far_hills_1", 230, 135, 1.6),
                                     ("far_hills_0", 285, 130, 1.6), ("far_mountain_2", 335, 200, 2.4)):
        a = math.radians(azimuth)
        st.hills.append(st.model(name, PRO + V((13 + math.cos(a) * far, -9 + math.sin(a) * far, -1.2)), azimuth + 90, size))
    st.pro.sway(0.9, PRO + V((13, -8, 0)), 30.0)
    st.stars = kit._Stars(st)
    st.tickers.append(st.stars)

    cast_hall(st)
    cast_village(st)
    cast_tower(st)

    # světla síně: vlna od desky je rozžehne jedno po druhém
    st.torches = []
    near = sorted(st.hall.lights, key=lambda item: (V(item["at"]) - st.hall.player).length)[:len(st.hall.lamps)]
    for lamp, item in zip(st.hall.lamps, near):
        at, cold = V(item["at"]), item["color"][2] > 0.8
        st.torches.append((lamp, lamp.data.energy, fx.Glow(st, at, "ice" if cold else "amber", 0.8 if cold else 0.55, 0.0),
                           DOCK + 0.1 + (at - DESK).xy.length / 8.5))
    st.desk_lamp = st.lamp(CROWN + V((-0.6, -0.4, -0.2)), kit.mix("amber", "yellow", 0.3), 0.0, radius=0.5)
    st.pro_lamps = [(lamp, lamp.data.energy) for lamp in st.pro.lamps]
    st.pro_glow = [fx.Glow(st, item["at"], "amber" if item["color"][2] < 0.5 else ("ice" if item["color"][0] < 0.6 else "orchid"),
                           0.5, 0.0) for item in st.pro.lights]
    # vesnice: teplé světlo z oken na zemi a lidech, rozsvítí se s vlnou
    st.town_lamps = [(st.lamp((x, y, kraj.ground(x, y) + 2.0), kit.mix("amber", "orange", 0.35), 0.0, radius=0.3),
                      math.hypot(x - CENTER[0], y - CENTER[1]))
                     for x, y in ((17.2, -11.6), (24.6, -12.2), (15.2, -14.6), (17.0, -19.6), (24.4, -19.4), (27.4, -13.6), (27.0, -19.8))]
    st.kid_lamp = st.lamp((0, 0, 0), kit.mix("amber", "yellow", 0.35), 0.0, radius=0.08)
    st.first, st.first_cube = fx.Glow(st, (0, 0, 0), "amber", 0.34, 0.0), Cubes(st, 1)

    st.work, st.first_rune = Sigil(st, 3), Sigil(st, 9, 0.22)
    st.beam = Beam(st)
    st.wave = vfx.Shockwave(st, "yellow")
    for k in range(3):
        st.wave.fire(V((DESK.x - 0.4, DESK.y - 0.3, FLOOR)), 17.0 - 3 * k, time=DOCK + 0.06 + 0.32 * k, length=2.4,
                     power=0.5 - 0.12 * k, thickness=0.05)
    st.dust = fx.Soft(st, 260, shape="glow", blend="add", colors=["yellow", "cream", "amber"], buoyancy=0.05, turbulence=0.12,
                      near=0.6, max_screen=0.02, alpha=[(0, 0), (0.2, 0.7), (0.7, 0.6), (1, 0)], seed=11, name="gold_dust")
    st.lights = fx.Soft(st, 1700, shape="glow", blend="add", manual=True, near=0.9, max_screen=0.10, name="home_lights")      # už rozsvícená okna v dálce
    st.back = Cubes(st, 1700)                                   # vracející se světla: tytéž kostky, které v úvodu uletěly
    st.homes = homes()
    st.leaves = vfx.Leaves(st, center=PRO + V((13, -10, 0)), extent=(18, 18, 6), count=26, colors=("leaf", "lime", "gold"),
                           wind=(0.7, 0.35, 0.0), seed=8)
    st.pollen = vfx.Motes(st, PRO + V((13, -9, 1.0)), (11, 11, 2.0), 90, "pollen", seed=4)


def homes() -> np.ndarray:
    """Kam se světla vracejí: skutečné domy z mapy světa (x, y, z, vzdálenost od návsi), dvě až tři okna na dům."""
    kinds = [ord(c) for c in "HJVFK"] + [0xE197, 0xE198, 0xE19B, 0xE19C, 0xE1A1, 0xE1A2, 0xE1A3, 0xE1A4, 0xE1A7, 0xE1A8, 0xE1A9]
    row, col = np.nonzero(np.isin(kraj.tiles(), kinds))
    x, y = col - kraj.ORIGIN[0] + 0.5, kraj.ORIGIN[1] - row - 0.5
    far = np.hypot(x - CENTER[0], y - CENTER[1])
    out = []
    for i in np.flatnonzero((far > 24) & (y > -120) & (y < 1050) & (x > -230) & (x < 420)):
        if far[i] > 500 and rand(i, 94) > 0.35:                    # vzdálené město: jen část oken, jinak je z něj chuchvalec
            continue
        for k in range(1 if far[i] > 150 else 2):
            px, py = x[i] + (rand(i, 31 + k) - 0.5) * 6, y[i] + (rand(i, 41 + k) - 0.5) * 6
            out.append((px, py, kraj.ground(px, py) + 1.4 + 2.5 * rand(i, 51 + k), far[i]))
    for i in range(760):                                       # samoty a osady v krajině: v mapě světa je domů málo
        px, py = -60 + 200 * rand(i, 91), -60 + 320 * rand(i, 92)
        far_ = math.hypot(px - CENTER[0], py - CENTER[1])
        if far_ > 58:
            out.append((px, py, kraj.ground(px, py) + 1.2 + 2.0 * rand(i, 93), far_))
    order = np.argsort([rand(i, 77) for i in range(len(out))])
    return np.array(out, np.float32)[order][:1650]


# ---- herci --------------------------------------------------------------------------------------------------
def cast_hall(st) -> None:
    """Hrdina před velmistrem, mistři a mistryně po obou stranách uličky."""
    st.hero = hero = Actor(st, "hero", seed=5).at(H, 0)
    st.master = master = Actor(st, "npc_elder", seed=4).at(E, 180)
    hero.do(0, "watch", master)
    master.do(0, "watch", hero)
    hero.do(0, "expression", mouth="neutral")
    # dílo v dlani
    hero.do(7.0, "expression", eyes="half", mouth="neutral")
    hero.do(8.3, "expression", eyes="open", brows=(0.6, -0.2), mouth="smile")
    hero.do(11.6, "watch", master)
    master.do(11.7, "expression", eyes="wide", brows=(1.6, -0.3), mouth="o")
    master.do(12.5, "expression", eyes="open", brows=(0.7, -0.3), mouth="smile")
    master.do(12.6, "talk", length=2.0, strength=0.8)
    master.do(14.5, "bow", length=2.0, strength=0.55)
    hero.do(15.4, "nod", length=0.9)
    # runa odletí k desce, všichni se za ní otočí
    master.do(17.0, "turn_to", -35)
    master.do(DOCK + 0.2, "expression", eyes="wide", brows=(1.2, -0.2), mouth="smile")
    hero.do(DOCK + 0.1, "gasp", strength=0.7)
    hero.do(DOCK + 1.6, "expression", eyes="wide", brows=(1.4, -0.4), mouth="smile")
    master.do(UP + 0.3, "expression", eyes="open", brows=(1.0, -0.3), mouth="smile")
    st.council = []
    spots = (("npc_teacher", 30.1, -12.2), ("npc_monk", 28.5, -12.0), ("town_scholar", 26.8, -12.3), ("npc_guard", 25.0, -12.1),
             ("npc_smith", 29.0, -16.8), ("npc_knight", 27.3, -16.9), ("town_noble", 25.6, -16.7), ("npc_messenger", 24.0, -16.9))
    for i, (name, x, y) in enumerate(spots):
        at = HALL + V((x, y, FLOOR))
        one = Actor(st, name, seed=21 + i).at(at, math.degrees(math.atan2(H.y - at.y, H.x + 0.6 - at.x)))
        one.do(0, "watch", hero)
        one.do(LAUNCH + 0.6 + 0.2 * rand(i, 3), "watch", lambda: st.work.at)
        one.do(DOCK + 0.5 + 1.1 * rand(i, 4), ("cheer", "gasp", "nod")[(i * 2 + i // 4) % 3])
        one.do(DOCK + 0.4 + rand(i, 5), "expression", eyes="wide", brows=(1.2, -0.3), mouth="smile")
        one.do(DOCK + 2.6 + rand(i, 6), "watch", CROWN + V((0, 0, 9)))
        st.council.append(one)


def cast_village(st) -> None:
    """Temná náves: lidé vyšli z domů a dívají se k nebi. Kluk (pozdější učedník) chytí první světlo."""
    st.kid = kid = Actor(st, "child", scale=0.72, seed=3)

    def ground(x, y):
        return V((x, y, kraj.ground(x, y)))

    kid.do(0, "place", ground(*KIDSPOT), -55)
    kid.do(0, "pose", staff=None)
    kid.do(0, "watch", ground(24.5, -21.0) + V((0, 0, 9)))
    st.folk = []
    for i, (name, x, y, face, scale) in enumerate((
            ("npc_baker", 18.6, -14.6, -30, 1), ("town_woman", 19.7, -13.4, -50, 1), ("town_old", 17.6, -17.9, 10, 1),
            ("town_man", 23.9, -14.0, -90, 1), ("npc_merchant", 18.0, -12.7, -40, 1), ("town_farmer", 24.9, -15.2, -120, 1),
            ("town_maid", 19.0, -18.6, 20, 0.68), ("town_lady", 23.3, -16.2, 170, 1))):
        one = Actor(st, name, seed=41 + i, scale=scale)
        one.do(0, "place", ground(x, y), face)
        one.do(0, "pose", staff=None)
        one.do(0, "watch", ground(*CENTER) + V((3 * rand(i, 2) + 1, -4 * rand(i, 3) - 2, 11)))
        one.do(SQUARE + 1.6 + 2.2 * rand(i, 4), "gasp", strength=0.7)
        one.do(SQUARE + 2.4 + 2.2 * rand(i, 4), "expression", eyes="wide", brows=(1.4, -0.4), mouth="smile")
        one.do(SQUARE + 4.6 + 1.2 * rand(i, 5), ("wave", "cheer", "laugh")[i % 3])
        one.do(CATCH + 0.5 + 0.4 * rand(i, 6), "watch", kid)
        one.do(CATCH + 1.3 + rand(i, 7), ("laugh", "nod")[i % 2])
        st.folk.append(one)
    kid.do(SQUARE + 2.0, "expression", eyes="wide", brows=(1.6, -0.5), mouth="o")
    kid.do(KID - 0.2, "watch", lambda: st.first.at)
    kid.do(CATCH + 0.7, "expression", eyes="wide", brows=(1.5, -0.4), mouth="smile")
    kid.do(CATCH + 1.9, "laugh", length=1.7, strength=0.7)


def cast_tower(st) -> None:
    """Zlatý den u Adiny věže: příchod, lekce, první pokus, druhý pokus."""
    hero, kid = st.hero, st.kid
    st.ada = ada = Actor(st, "ada", seed=2).at(ADASPOT, -90)

    def spot(x, y):
        return PRO + V((x, y, 0))

    def over_palms():
        return palms(kid) + V((0, 0, 0.13))

    hero.do(WALK, "place", spot(13.25, -15.0), 95)
    hero.do(WALK + 0.06, "walk_to", [spot(12.6, -12.6), spot(12.2, -10.7), HK], speed=1.02, then=0)   # cvičná figurína stojí na (13,5; −11,5)
    kid.do(WALK, "place", spot(13.85, -14.6), 95)
    kid.do(WALK, "expression", eyes="open", mouth="smile")
    kid.do(WALK + 0.06, "run_to", [spot(14.3, -12.6), spot(14.2, -10.8), KK], speed=1.75, then=-110)
    kid.do(WALK, "watch", ada)
    kid.do(WALK + 3.7, "watch", hero)
    kid.do(WALK + 4.0, "wave", length=1.6)
    kid.do(WALK + 5.6, "turn_to", 180)
    hero.do(WALK, "expression", mouth="smile")
    hero.do(WALK, "watch", kid)
    hero.do(WALK + 1.2, "watch", ada)
    hero.do(WALK + 2.9, "watch", kid)
    ada.do(0, "watch", kid)
    ada.do(0, "expression", mouth="smile")
    ada.do(WALK + 1.3, "wave", length=2.2)
    hero.do(LESSON - 0.45, "kneel", length=1.1)
    # lekce
    kid.do(LESSON + 0.5, "watch", hero)
    kid.do(54.4, "watch", lambda: st.work.at)
    kid.do(54.7, "expression", eyes="wide", brows=(1.8, -0.4), mouth="o")
    kid.do(56.6, "expression", eyes="wide", brows=(1.2, -0.3), mouth="smile")
    kid.do(57.2, "watch", hero)
    hero.do(53.7, "watch", lambda: st.work.at)
    hero.do(54.6, "talk", length=1.6, strength=0.6, manner="still")
    hero.do(56.4, "watch", kid)
    hero.do(57.3, "nod", length=0.8)
    # první pokus
    kid.do(FAIL, "watch", over_palms)
    kid.do(59.2, "expression", eyes="open", brows=(-0.4, 0.7), mouth="neutral")
    kid.do(60.6, "expression", eyes="wide", brows=(1.0, 0.0), mouth="grin")
    kid.do(BROKEN + 0.1, "expression", eyes="wide", brows=(1.4, -0.6), mouth="o")
    kid.do(63.3, "expression", eyes="sad", brows=(0.6, -1.0), mouth="frown")
    kid.do(63.3, "pose", lean=7, nod=-0.35, shrug=0.35, blend=0.7, length=5.4)
    hero.do(FAIL, "watch", over_palms)
    hero.do(BROKEN + 0.5, "watch", kid)
    # hrdina počká a povzbudí ho
    hero.do(CALM, "expression", eyes="open", brows=(0.7, -0.6), mouth="smile")
    hero.do(66.1, "talk", length=2.0, strength=0.8, manner="still")
    kid.do(66.2, "watch", hero)
    hero.do(68.4, "nod", length=0.9)
    kid.do(68.8, "nod", length=0.7)
    # druhý pokus
    kid.do(AGAIN, "watch", over_palms)
    kid.do(AGAIN, "expression", eyes="half", brows=(-0.5, 0.6), mouth="neutral")
    kid.do(71.5, "expression", eyes="open", brows=(0.4, 0.0), mouth="neutral")
    kid.do(WHOLE, "expression", eyes="wide", brows=(2.0, -0.3), mouth="o")
    kid.do(WHOLE + 0.9, "expression", eyes="happy", brows=(1.4, 0.0), mouth="grin")
    kid.do(WHOLE + 0.9, "watch", hero)
    hero.do(AGAIN, "watch", over_palms)
    hero.do(WHOLE + 0.7, "watch", kid)
    # Ada
    ada.do(ADA + 0.2, "expression", eyes="open", brows=(0.8, -0.5), mouth="smile")
    ada.do(ADA + 0.6, "shift_weight")
    ada.do(ADA + 2.4, "expression", eyes="happy", brows=(0.6, -0.3), mouth="smile")
    ada.do(ADA + 2.5, "nod", length=1.0)
    hero.do(ADA + 0.5, "watch", ada)
    hero.do(ADA + 3.3, "nod", length=0.9)
    # runy stoupají
    hero.do(RISE - 0.9, "stand", length=1.3)
    hero.do(RISE + 0.1, "watch", kid)
    kid.do(RISE - 0.5, "watch", lambda: st.first_rune.at)
    ada.do(RISE, "watch", lambda: st.first_rune.at)
    ada.do(RISE, "expression", eyes="open", mouth="smile")
    hero.do(LIFT + 0.8, "watch", lambda: st.first_rune.at)
    kid.do(LIFT + 0.4, "expression", eyes="wide", brows=(1.6, -0.2), mouth="grin")


def path(t: float, points) -> V:
    """Dráha z bodů (Vector i n-tice): timeline.path počítá jen s n-ticemi čísel."""
    return V(_path(t, [(when, tuple(p)) for when, p in points]))


def ahead(actor, forward: float, side: float, height: float) -> V:
    """Bod před postavou: side + = k její levé ruce (a)."""
    a = math.radians(actor.yaw)
    return actor.pos + V((math.cos(a) * forward - math.sin(a) * side, math.sin(a) * forward + math.cos(a) * side, height))


def palms(kid) -> V:
    """Střed obou dětských dlaní."""
    return (kid.hand_world("a") + kid.hand_world("b")) / 2


def cup(kid, height: float, gap: float = 0.07, forward: float = 0.27) -> None:
    """Dětské dlaně vedle sebe před hrudí, obrácené vzhůru."""
    kid.set(reach_a=ahead(kid, forward, gap, height), reach_b=ahead(kid, forward, -gap, height), hand_a="open", hand_b="open",
            wrist_a=(-10, 75), wrist_b=(-10, 75))


def offer(hero, height: float, forward: float = 0.46, side: float = -0.16) -> None:
    """Hrdinova volná ruka s dlaní vzhůru (druhá drží hůl)."""
    hero.set(reach_b=ahead(hero, forward, side, height), hand_b="open", wrist_b=(-10, 75))


# ---- děj ----------------------------------------------------------------------------------------------------
def frame(st: kit.Stage, t: float) -> None:
    show(st, t)
    st.work.power = st.first_rune.power = st.work.burst = st.first_rune.burst = 0.0
    st.beam.power = 0.0
    if t < LAND:
        act_hall(st, t)
    elif t < WALK:
        act_village(st, t)
    else:
        act_tower(st, t)
    light(st, t)
    shoot(st, t)
    lamps(st, t)
    st.fade(max(1 - ramp(t, 0.0, 1.8, "sine"), ramp(t, END - 1.9, END - 0.15, "sine"),
                ramp(t, WALK - 0.45, WALK - 0.05) if t < WALK else 1 - ramp(t, WALK, WALK + 0.7)))


def show(st, t: float) -> None:
    """Kdo je v kterém ději na place."""
    hall, square, tower = t < LAND, SQUARE <= t < WALK, t >= WALK
    st.hero.visible = hall or tower
    st.kid.visible = square or tower
    st.master.visible, st.ada.visible = hall, tower
    for one in st.council:
        one.visible = hall
    for one in st.folk:
        one.visible = square
    st.leaves.visible = st.pollen.visible = tower
    for obj in st.hills:
        obj.hide_render = not tower


def act_hall(st, t: float) -> None:
    hero, work = st.hero, st.work
    if 7.4 <= t < DOCK:
        offer(hero, 0.74 + 0.26 * ramp(t, LAUNCH - 0.45, LAUNCH + 0.1) - 0.40 * ramp(t, LAUNCH + 0.5, DOCK))
    sky = CROWN + V((-1.5, -0.5, 1.5 + 4.0 * ramp(t, UP + 0.4, UP + 2.4)))
    if 6.9 < t < 11.5:
        hero.watch(hero.hand_world("b") + V((0, 0, 0.16 * ramp(t, 8.0, 9.4))))
    elif t > LAUNCH:
        hero.watch(work.at if t < UP else sky)
    if 11.5 < t < 14.4:
        st.master.watch(work.at if t < 12.9 else hero)
    elif t > LAUNCH:
        st.master.watch(work.at if t < UP else sky)
    hand = hero.hand_world("b") + V((0, 0, 0.27 + 0.015 * math.sin(t * 2.0)))
    work.form, work.power = ramp(t, 8.1, 10.6, "sine"), ramp(t, 8.0, 8.8)
    work.turn = 14 * math.sin(t * 0.9)
    fly = ramp(t, LAUNCH, DOCK, "sine")
    if t >= LAUNCH:
        if not hasattr(st, "left"):
            st.left = hand.copy()
        middle = (st.left + CROWN) / 2 + V((-0.2, -0.9, 1.1))
        hand = st.left * (1 - fly) ** 2 + middle * (2 * fly * (1 - fly)) + CROWN * fly ** 2
        work.turn += 360 * ease(fly)
    work.at, work.size = hand, 0.27 + 0.95 * ramp(t, LAUNCH + 0.5, DOCK + 0.5, "back")
    work.shine = 1.0 + 7.0 * fly
    # sloup světla a jiskry ke hvězdám
    st.beam.power = ramp(t, DOCK + 0.9, DOCK + 2.4) * (0.8 + 0.2 * ramp(t, UP, UP + 2))
    st.beam.height = 4 + 60 * ramp(t, DOCK + 0.9, DOCK + 4.0, "in")
    if t > DOCK + 0.7:
        st.beam.sparks.emit(st.count(120 if t < UP else 216), tuple(CROWN + V((0, 0, -0.6))), velocity=(0, 0, 4.6), speed=0.9,
                            spread=(1, 1, 1.4), size=0.055, life=4.5, jitter=(0.35, 0.35, 0.8))
    if t > DOCK:
        st.dust.emit(st.count(48), tuple((H + E) / 2 + V((0, 0, 0.6))), velocity=(0, 0, 0.35), speed=0.08, size=0.028, life=5.0,
                     jitter=(3.5, 2.2, 0.7))


def act_village(st, t: float) -> None:
    if t > KID - 0.4:
        rise = ramp(t, KID, KID + 1.4)
        dip = 0.03 * math.exp(-((t - CATCH - 0.12) / 0.15) ** 2)       # ruce pod světlem trochu klesnou
        cup(st.kid, 0.30 + 0.12 * rise - dip, 0.075, 0.24 + 0.05 * rise)


def act_tower(st, t: float) -> None:
    hero, kid, work, rune = st.hero, st.kid, st.work, st.first_rune
    # hrdinova dlaň: ukáže znak, při pokusech ustoupí stranou a nechá ho slabě svítit
    aside = key(t, [(FAIL - 0.6, 0.0), (FAIL + 0.4, 1.0), (CALM, 1.0), (CALM + 0.8, 0.0), (AGAIN, 0.0), (AGAIN + 0.8, 1.0),
                    (ADA, 1.0), (ADA + 0.8, 0.0)])
    if 53.3 < t:
        if t < LIFT + 1.4:
            offer(hero, 0.44 - 0.10 * aside + 0.42 * ramp(t, RISE - 0.8, RISE + 0.5) + 0.42 * ramp(t, LIFT - 0.7, LIFT), 0.50)
        work.form, work.power = ramp(t, 53.9, 56.0, "sine"), ramp(t, 53.8, 54.4) * (1 - 0.38 * aside)
        work.at, work.size, work.shine = hero.hand_world("b") + V((0, 0, 0.22 + 0.015 * math.sin(t * 2.0))), 0.25, 1.0
        work.turn = 14 * math.sin(t * 0.8)
    # dětské dlaně: první pokus sevře moc brzy, druhý vydrží
    if 59.0 < t < 63.4 or 69.9 < t < LIFT + 1.6:
        close = key(t, [(BROKEN - 0.32, 0.0), (BROKEN, 1.0, "in"), (BROKEN + 0.5, 1.0), (BROKEN + 1.1, 0.3), (64.5, 0.0)])
        cup(kid, 0.38 + 0.33 * ramp(t, LIFT - 1.0, LIFT), 0.075 - 0.055 * close)
        if close > 0.5:
            kid.set(hand_a="fist", hand_b="fist")
    rune.floor, over = PRO.z + 0.03, palms(kid) + V((0, 0, 0.17 + 0.012 * math.sin(t * 2.3)))
    if 59.7 < t < BROKEN + 1.7:
        if t < BROKEN:
            st.crumbs = over
        rune.at, rune.burst = st.crumbs, max(0.0, t - BROKEN)
        rune.form, rune.power, rune.turn = 0.62 * ramp(t, 59.7, 62.2, "sine"), ramp(t, 59.7, 60.3), 10 * math.sin(t * 1.3)
    elif t > 66:
        rune.at, rune.turn = over, 12 * math.sin(t * 0.9 + 1)
        rune.form = 0.62 * ramp(t, 70.3, 71.9, "sine") + 0.38 * ramp(t, 71.9, WHOLE + 0.1, "sine")
        rune.power = ramp(t, 70.3, 70.9) + (0.5 * math.exp(-(t - WHOLE) * 1.6) if t >= WHOLE else 0.0)
    if WHOLE < t < WHOLE + 2:
        st.dust.emit(st.count(24), tuple(rune.at), velocity=(0, 0, 0.25), speed=0.35, size=0.014, life=1.4, jitter=0.05)
    if ADA + 0.7 < t < RISE + 0.6:                                      # ruka na srdce
        st.ada.set(reach_b=st.ada.chest_world() + ahead(st.ada, 0.20, 0.05, 0) - st.ada.pos, hand_b="open", wrist_b=(20, 0))
    # vzlet obou run: stoupají spolu a krouží kolem sebe
    if t >= LIFT:
        if not hasattr(st, "gone"):
            st.gone = (work.at.copy(), rune.at.copy())
        s = t - LIFT
        climb = 0.55 * s * s if s < 2.0 else 2.2 + 2.2 * (s - 2.0)
        w = ramp(t, LIFT, LIFT + 1.8, "sine")
        for one, start, phase in ((work, st.gone[0], math.pi), (rune, st.gone[1], 0.0)):
            swirl, wide = phase + 1.25 * max(0.0, s - 0.4) * ramp(s, 0.0, 2.0), 0.55 + 0.05 * climb
            ring = PRO + V((12.95 + math.cos(swirl) * wide, -9.3 - 0.1 * climb + math.sin(swirl) * 0.7 * wide, start.z))
            one.at = start.lerp(ring, w) + V((0, 0, climb))
            one.size = (0.25 if one is work else 0.22) + 0.5 * ramp(s, 0.6, 3.4)
            one.power, one.shine = 1.15, 1.0 + 3 * ramp(s, 0.5, 3)
            st.dust.emit(st.count(12), tuple(one.at), velocity=(0, 0, 0.4), speed=0.15, size=0.03, life=2.4, jitter=0.08)


# ---- světlo -------------------------------------------------------------------------------------------------
NIGHT = dict(sun=(150, 38, (0.62, 0.78, 1.0), 1.3, 0.16), shade=(0.024, 0.034, 0.092), rim=(330, 24, (0.62, 0.8, 1.0), 0.32),
             sky=((0.030, 0.050, 0.125), (0.010, 0.020, 0.062), (0.003, 0.007, 0.028)), fog=(0.85, 10, 70, (0.012, 0.022, 0.060)),
             grade=(0.86, 0.92, 1.04), figure=(1.0, 1.0, 1.0), clouds=0.25, stars=1.0)
#: Síň po dosednutí díla: tatáž noc, ale stíny se prohřejí odrazem světla od kamene.
LIT = dict(NIGHT, shade=(0.130, 0.098, 0.130), rim=(330, 24, (1.0, 0.72, 0.36), 0.5), grade=(1.0, 0.96, 0.97), figure=(1.5, 1.4, 1.6))
WIDE = dict(NIGHT, sun=(150, 38, (0.62, 0.78, 1.0), 1.3, 0.08), fog=(0.72, 90, 1050, (0.014, 0.024, 0.062)),
            shade=(0.014, 0.022, 0.064), clouds=0.3)
TOWN = dict(NIGHT, sun=(150, 38, (0.62, 0.78, 1.0), 1.3, 0.09), fog=(0.6, 30, 260, (0.013, 0.022, 0.060)), shade=(0.017, 0.025, 0.070))
GOLD = dict(sun=(219, 27, (1.0, 0.76, 0.47), 1.65, 1.05), shade=(0.19, 0.17, 0.26), rim=(39, 22, (1.0, 0.8, 0.6), 0.25),
            sky=((0.95, 0.62, 0.40), (0.62, 0.54, 0.55), (0.19, 0.33, 0.58)), fog=(0.5, 16, 190, (0.80, 0.58, 0.44)),
            grade=(1.02, 1.0, 0.96), figure=(1.1, 1.0, 1.0), clouds=0.65, stars=0.0)
SUNSET = dict(sun=(219, 12, (1.0, 0.55, 0.30), 1.5, 0.95), shade=(0.17, 0.145, 0.26), rim=(39, 22, (1.0, 0.62, 0.4), 0.35),
              sky=((0.98, 0.46, 0.25), (0.46, 0.29, 0.38), (0.080, 0.125, 0.30)), fog=(0.55, 16, 190, (0.60, 0.34, 0.30)),
              grade=(1.02, 0.97, 0.97), figure=(1.1, 1.2, 1.0), clouds=0.7, stars=0.0)
EVENING = dict(sun=(219, 5, (1.0, 0.45, 0.28), 1.1, 0.5), shade=(0.095, 0.092, 0.205), rim=(39, 22, (0.8, 0.6, 0.8), 0.35),
               sky=((0.74, 0.31, 0.22), (0.23, 0.165, 0.30), (0.030, 0.050, 0.150)), fog=(0.6, 16, 190, (0.30, 0.19, 0.25)),
               grade=(0.97, 0.94, 1.0), figure=(1.0, 1.2, 1.0), clouds=0.6, stars=0.75)


def light(st, t: float) -> None:
    if t < LAND:
        a, b, w = NIGHT, LIT, ramp(t, DOCK, DOCK + 2.6)
    elif t < SQUARE:
        a, b, w = WIDE, WIDE, 0.0
    elif t < WALK:
        a, b, w = TOWN, LIT, 0.55 * ramp(t, SQUARE + 1.0, KID + 1.0)
    elif t < RISE + 1:
        a, b, w = GOLD, SUNSET, 0.35 * ramp(t, FAIL, ADA, "sine") + 0.65 * ramp(t, ADA, RISE + 1, "sine")
    else:
        a, b, w = SUNSET, EVENING, ramp(t, RISE + 1, END - 2.0, "sine")
    m = {name: lerp(a[name], b[name], w) for name in a}
    azimuth, height, color, power, gain = m["sun"]
    st.sun(azimuth, height, color, power, m["shade"], gain)
    st.rimlight(*m["rim"])
    horizon, middle, top = m["sky"]
    st.sky(horizon, top, middle)
    st.fog(*m["fog"])
    st.grade(m["grade"])
    st.contrast(0.004 if t < WALK else 0.010, 0.95 if t < WALK else 0.86)
    st.painted_clouds(m["clouds"])
    key_, rim, fill = m["figure"]
    st.hero_light(mood="golden_morning" if t >= WALK else ("moonlit" if w < 0.4 else "firelit"), key=key_, rim=rim, fill=fill)
    st.stars.strength, st.stars.moon = m["stars"], 0.9 if t < WALK else 0.0


def town_front(t: float) -> float:
    """Vlna rozsvěcení ve vsi běží od hradeb dovnitř k návsi: dál než tolik metrů už svítí."""
    return key(t, [(SQUARE - 1.5, 62.0), (SQUARE + 4.2, 3.0), (KID + 1.6, -12.0)], "linear")


def lamps(st, t: float) -> None:
    """Lampy míst svítí jen tam, kde se hraje."""
    for k, (lamp, base, glow, when) in enumerate(st.torches):
        on, beat = ramp(t, when, when + 0.7, "out"), (0.94 + 0.06 * noise(t * 5, k)) * (t < LAND)
        lamp.data.energy, glow.power = base * (0.10 + 1.25 * on) * beat, (0.05 + 0.75 * on) * beat
    st.desk_lamp.data.energy = 260.0 * ramp(t, DOCK - 0.3, DOCK + 0.9) * (t < LAND)
    dusk = ramp(t, ADA, END - 3)
    for lamp, base in st.pro_lamps:
        lamp.data.energy = base * (0.35 + 0.9 * dusk) * (t >= WALK)
    for k, glow in enumerate(st.pro_glow):
        glow.power = (0.12 + 0.5 * dusk) * (0.94 + 0.06 * noise(t * 4, k + 9)) * (t >= WALK)
    front = town_front(t)
    for lamp, far in st.town_lamps:
        lamp.data.energy = 46.0 * clamp((far + 4 - front) / 5) * (SQUARE <= t < WALK)
    kid_light(st, t)
    home_lights(st, t)


def kid_light(st, t: float) -> None:
    """První světlo: snese se klukovi do dlaní a rozzáří mu tvář."""
    big = st.first
    big.power = st.kid_lamp.data.energy = 0.0
    if not KID - 0.5 < t < WALK:
        st.first_cube.hide()
        return
    w = clamp((CATCH - t) / 4.0)
    at = palms(st.kid) + V((0.35 * math.sin(w * 6.5) * w + 0.5 * w, -0.45 * math.sin(w * 4.4) * w - 0.3 * w, 0.10 + 2.9 * w ** 1.25))
    pop = math.exp(-(t - CATCH) * 1.8) if t >= CATCH else 0.0
    big.at = at
    big.size, big.power = 0.24 + 0.16 * pop, 0.45 + 0.3 * pop + 0.04 * math.sin(t * 3)
    st.first_cube.show(np.array([tuple(at)], np.float32), np.array([0.06], np.float32), np.array([0.6 + 1.5 * (t - CATCH)], np.float32))
    st.kid_lamp.location = at + V((0.05, -0.05, 0.02))
    st.kid_lamp.data.energy = 1.2 + 2.2 * ramp(t, CATCH - 1.2, CATCH + 0.3) + 1.5 * pop


def home_lights(st, t: float) -> None:
    """Uletělá světla padají z nebe a sedají si do oken; večer u věže svítí i osady za lesem."""
    if not st.drawn(t):
        return
    n, warm = st.lights.count, np.array(kit.col("amber")[:3], np.float32) * 0.6 + np.array(kit.col("yellow")[:3], np.float32) * 0.4
    if t < LAND or WALK <= t < RISE:
        st.lights.show(np.zeros((0, 3), np.float32), np.zeros(0, np.float32), np.zeros((0, 4), np.float32))
        st.back.hide()
        return
    if t >= RISE:
        st.back.hide()
        n = 60
        a = np.array([math.radians(35 + 110 * rand(i // 6, 61)) + 0.05 * rand(i, 64) for i in range(n)])
        r = np.array([62 + 40 * rand(i // 6, 62) + 5 * rand(i, 65) for i in range(n)])
        at = np.stack([PRO.x + 13 + np.cos(a) * r, PRO.y - 9 + np.sin(a) * r, [1.2 + 3.5 * rand(i, 63) for i in range(n)]], 1)
        level = np.clip((t - RISE - 1.0 - 4.5 * np.array([rand(i, 66) for i in range(n)])) / 0.8, 0, 1)
        size = np.full(n, 0.55)
    else:
        far = t < SQUARE
        if far:                                                         # nejdřív se rozsvítí obzor, vesnice pod kamerou naposled
            goal, chance = st.homes[:, :3], (np.arange(len(st.homes)) * 0.6180339) % 1.0
            land = 27.4 + 5.0 * np.clip(1 - st.homes[:, 3] / 900.0, 0, 1) + 2.6 * chance
            speed, high = 9.0 + 9.0 * chance, 12.0
        else:
            piece = next((p for p in st.land.loaded if p.glass is not None), None)
            if piece is None:
                return
            glass = np.concatenate([piece.glass] * 5)[:st.back.count]          # do každého okna se vrací víc kostek, jako jich v úvodu vyletělo
            k = np.arange(len(glass), dtype=np.float32)
            extra = k >= len(piece.glass)
            glass[:, 3] = np.where(extra, np.abs(np.sin(k * 3.7)), glass[:, 3])
            glass[:, 4] += np.where(extra, 5.0 * np.sin(k * 5.1), 0.0)
            goal, chance = glass[:, :3], glass[:, 3]
            times = np.linspace(SQUARE - 1.5, KID + 1.6, 200)
            land = np.interp(-glass[:, 4], [-town_front(x) for x in times], times)
            speed, high = 2.6 + 1.6 * chance, 5.0
        seed, age = chance * 37.0, t - land
        before = np.maximum(0.0, -age)
        at = np.array(goal, np.float32, copy=True)
        drift = np.minimum(before, 4) * 0.35
        at[:, 0] += np.sin(before * 0.9 + seed) * drift + (0.12 * speed if far else 0.25) * before
        at[:, 1] += np.cos(before * 0.8 + seed * 1.7) * drift - (0.0 if far else 0.35) * before
        at[:, 2] += before * speed
        glint = np.exp(-np.maximum(0, age) * 2.4)
        level = np.where(age < 0, np.clip(1.4 - before / high, 0, 1), 0.72 + 0.5 * glint if far else glint)
        level = level * (0.88 + 0.12 * np.sin(t * 3 + seed))
        cam = np.array(tuple(st.cam.matrix_world.translation), np.float32)
        away = np.linalg.norm(at - cam, axis=1)
        edge = np.maximum(0.15, 0.011 * away) * (1.0 + 0.3 * np.sin(seed)) * np.clip((away - 1.5) / 2, 0, 1)      # velikost i otáčení jako v úvodu
        edge = np.where(age < 0, edge * np.clip(level * 1.6, 0, 1), edge * np.clip(1 - age / 0.35, 0, 1))        # v okně kostka zmizí a zůstane světlo
        st.back.show(at.astype(np.float32), edge.astype(np.float32), age * 1.5 + seed)
        size = (np.clip(0.0095 * away, 0.45, 2.4) if far else 0.17) * (0.8 + 0.5 * chance)
        level = np.where(age < 0, 0.0, level)
        if not far:
            level = np.where(extra, 0.0, level)
        size = np.where(level > 0.01, size, 0.0)
    color = np.ones((len(at), 4), np.float32)
    color[:, :3], color[:, 3] = warm, level
    st.lights.show(at[:n].astype(np.float32), size[:n].astype(np.float32), color[:n])


# ---- kamera -------------------------------------------------------------------------------------------------
def landscape(st, t: float, shown: bool) -> None:
    """Krajina světa a okna vesnice; mimo své záběry se jen schová."""
    if shown:
        st.land.lights.lit, st.land.lights.level, st.land.lights.front = 1.0, 1.0, town_front(t)
    else:
        st.land.lights.lit = 0.0
    if shown or st.land.loaded:
        st.land.update(t)
    for obj in (st.land.far.land, st.land.far.woods) if st.land.far else ():
        if obj is not None:
            obj.hide_render = not shown


def shoot(st, t: float) -> None:
    hero, kid, ada = st.hero, st.kid, st.ada
    sway = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = max(s for s in SHOTS if s <= t + 1e-6)
    end = next((s for s in SHOTS if s > shot), END)
    w = ease((t - shot) / (end - shot), "sine")
    st.focus(None)
    landscape(st, t, shot in (LAND, SQUARE, KID))
    if shot == CRANE:
        # od hvězd dolů mezi mistry až za hrdinova záda
        at = path(t, [(0.0, H + V((-15.5, -1.6, 7.0))), (3.6, H + V((-9.5, -1.9, 3.3))), (6.5, H + V((-3.6, -2.4, 1.5)))])
        look = path(t, [(0.0, H + V((3.0, 1.0, 9.5))), (2.6, H + V((3.0, 0.6, 2.3))), (6.5, H + V((1.2, 0.0, 1.12)))])
        st.camera(at + sway * 0.02, look, 58 - 12 * w)
    elif shot == WORK:
        at = H + V((2.55, -2.10, 0.98)).lerp(V((2.30, -1.95, 1.00)), w)
        st.camera(at + sway * 0.012, H + V((0.20, -0.10, 1.02)), 40 - 2 * w)
        st.focus((hero.head_world() - at).length - 0.15, 3.2)
    elif shot == MASTER:
        at = H + V((-0.75, -1.25, 1.52)).lerp(V((-0.55, -1.42, 1.46)), w)
        st.camera(at + sway * 0.012, E + V((-0.35, 0.05, 1.22)), 42 - 3 * w)
        st.focus((E + V((0, 0, 1.3)) - at).length, 3.0)
    elif shot == BOARD:
        at = HALL + V((30.3, -18.1, FLOOR + 0.95)).lerp(V((28.6, -18.6, FLOOR + 1.9)), ramp(t, DOCK - 0.8, UP + 0.4, "sine"))
        look = H + V((1.6, 0.1, 1.35)).lerp(V((2.7, 0.3, 1.85)), ramp(t, LAUNCH + 0.2, DOCK + 0.3))
        st.camera(at + sway * 0.015, look, 56 + 8 * ramp(t, DOCK - 0.6, UP - 0.5, "sine"))
    elif shot == UP:
        # čelem k oběma tvářím, pak za jiskrami ke hvězdám
        tilt = ramp(t, UP + 2.2, LAND + 0.2, "inout")
        at = HALL + V((34.75, -16.5, FLOOR + 0.80)).lerp(V((35.1, -16.8, FLOOR + 0.72)), w)
        near, sky = (HALL + V((32.2, -14.4, FLOOR + 1.42)) - at).normalized(), V((-0.50, 0.42, 0.95)).normalized()
        st.camera(at + sway * 0.012, at + near.lerp(sky, tilt).normalized() * 5, 50 + 10 * tilt)
    elif shot == LAND:
        # z hvězd k zemi: kamera se skloní a pod ní leží temná krajina
        z = kraj.ground(*CENTER)
        look = path(t, [(LAND, (30, 60, z + 145)), (LAND + 2.6, (26, 40, z + 6)), (SQUARE, (23, 22, z))])
        st.camera(V((52, -178, z + 74)).lerp(V((40, -118, z + 47)), w) + sway * 0.15, look, 58)
    elif shot == SQUARE:
        z = kraj.ground(*CENTER)
        at = V((26.4, -19.7, z + 0.95)).lerp(V((26.0, -19.2, z + 1.2)), w)         # u (25,1; −20,2) stojí stánek, tam kamera nesmí
        st.camera(at + sway * 0.015, V((19.2, -13.6, z + 1.55)).lerp(V((19.4, -13.4, z + 1.4)), w), 62)
    elif shot == KID:
        spot = V((*KIDSPOT, kraj.ground(*KIDSPOT)))
        at = spot + V((0.95, -1.72, 0.62)).lerp(V((0.86, -1.62, 0.68)), w)
        st.camera(at + sway * 0.01, spot + V((0.05, 0.02, 0.90 - 0.24 * ramp(t, KID + 0.6, CATCH, "sine"))), 46 - 4 * w)
        st.focus((kid.head_world() - at).length - 0.1, 2.6)
    elif shot == WALK:
        at = PRO + V((15.7, -18.0, 1.05)).lerp(V((14.9, -14.0, 1.35)), w)
        st.camera(at + sway * 0.015, PRO + V((13.1, -11.6, 1.45)).lerp(V((12.95, -8.4, 1.35)), w), 54 - 4 * w)
    elif shot == LESSON:
        at = KK + V((0.95, -1.30, 1.00)).lerp(V((0.80, -1.45, 0.98)), w)
        st.camera(at + sway * 0.01, HK + V((0.22, 0.0, 0.84)), 46 - 4 * w)
        st.focus((hero.head_world() - at).length - 0.1, 3.2)
    elif shot == FAIL:
        at = HK + V((-0.10, -1.95, 0.80)).lerp(V((0.12, -1.80, 0.76)), w)
        st.camera(at + sway * 0.01, KK + V((-0.10, 0.0, 0.60 - 0.06 * ramp(t, BROKEN, BROKEN + 1.2))), 46 - 4 * w)
        st.focus((kid.head_world() - at).length - 0.1, 3.2)
    elif shot == CALM:
        at = KK + V((0.75, -1.25, 0.95)).lerp(V((0.60, -1.30, 0.94)), w)
        st.camera(at + sway * 0.01, HK + V((0.16, 0.0, 0.93)), 46 - 3 * w)
        st.focus((hero.head_world() - at).length - 0.1, 2.8)
    elif shot == AGAIN:
        at = HK + V((0.05, -2.10, 0.50)).lerp(V((0.15, -1.90, 0.58)), w)
        st.camera(at + sway * 0.01, KK + V((-0.10, 0.0, 0.70)), 44 - 2 * w)
        st.focus((kid.head_world() - at).length - 0.1, 3.0)
    elif shot == ADA:
        at = PRO + V((12.45, -11.1, 1.05)).lerp(V((12.5, -10.85, 1.05)), w)
        st.camera(at + sway * 0.01, ADASPOT + V((-0.05, 0, 1.08)), 33 - 3 * w)
        pull = ramp(t, ADA + 0.4, ADA + 1.7, "sine")
        st.focus(lerp((hero.head_world() - at).length, (ada.head_world() - at).length, pull), 1.6)
    else:
        # nízko u tří postav, pak s runami vzhůru, až věž zůstane dole a zbude večerní obloha
        at = path(t, [(RISE, PRO + V((11.4, -12.6, 0.62))), (LIFT + 0.6, PRO + V((11.7, -13.0, 0.75))),
                        (84.6, PRO + V((13.4, -17.5, 5.4))), (END, PRO + V((15.0, -21.5, 10.2)))])
        look = path(t, [(RISE, PRO + V((13.0, -8.9, 1.35))), (LIFT + 0.6, PRO + V((13.0, -8.7, 1.8))),
                          (84.6, PRO + V((13.1, -7.0, 5.2))), (END, PRO + V((13.2, -5.0, 9.4)))])
        st.camera(at + sway * 0.015, look, 52 + 8 * ease((t - LIFT) / (END - LIFT), "sine"))
    st.land.shine()

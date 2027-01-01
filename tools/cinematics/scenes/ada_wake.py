"""Probuzení (ada_wake): zlatá runa sestoupí z mraků k učni v trávě, vsákne se mu do hrudi a Ada mu pomůže vstát.

Úvodní film skončil zlatým nápisem nad mraky. Jedno z jeho světel se odtamtud vrací na zem. Místo je skutečný prolog: učeň leží na
place.player (10,5; −5,5) hlavou na západ, Ada stojí na svém místě před dveřmi věže (13,5; −6,5). Film končí přesně tam, kde začíná hra:
učeň stojí na place.player čelem k Adě, ta ho čeká u dveří a kamera dosedne do herní kamery.

Světlo vypráví s nimi: nad mraky dohasíná slunce z úvodu, louka je studená a modrá, a teprve když se runa vsákne, rozlije se po ní
zlatá hodina ze hry. Kamera zůstává celou dobu na jih od spojnice učeň–Ada: učeň vlevo, Ada vpravo.

   0,0– 6,6  NAD MRAKY: runa se snáší z nebe, projde kolem kamery a zmizí v peřině, kamera skočí za ní.
   6,6–12,6  POD MRAKY: dlouhý sestup s runou nad krajinou – věž, louka a v trávě malá modrá postava.
  12,6–17,2  V TRÁVĚ: kolmo shora na spícího učně; kolem kamery k němu připluje runa a její světlo mu přejde po tváři.
  17,2–22,2  HRUĎ: runa se zastaví, klesne a vsákne se; po trávě se rozběhne kruh světla a celá louka zezlátne.
  22,2–26,2  OČI: hrudník pod světlem dvakrát tepne, učeň otevře oči, nadechne se a sáhne si na hruď.
  26,2–30,6  ADA U VĚŽE: ohlédne se po světle, uvidí ho, lekne se a rozběhne se k němu.
  30,6–34,8  NAD NÍM: přes učňovo rameno proti nebi a věži, Ada se skloní a uleví se jí.
  34,8–38,6  UČEŇ: rozkouká se, najde její oči a pak její ruku.
  38,6–40,4  RUCE: stisk, ze kterého vyletí pár zlatých jisker.
  40,4–45,6  NA NOHY: nízký oblouk, Ada se zapře a vytáhne ho; chvíli hledá rovnováhu.
  45,6–49,6  SVĚTLO V HRUDI: učeň si položí ruku na hruď, světlo pod ní ještě jednou tepne. Podívá se na Adu.
  49,6–54,0  ADA: uviděla to také. Pousměje se a řekne mu, co ho čeká.
  54,0–62,0  KE DVEŘÍM: Ada se vrátí k věži, otočí se a pozve ho. Kamera vystoupá zpoza učně do herní kamery.

Stav: hotovo – náhled celého filmu prohlédnutý po pásech, linter bez neodůvodněných chyb.
"""
import math

import numpy as np

from film import creature, fx, kit, nature, vfx
from film.puppet import Actor
from film.touch import Spot
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location
from scenes._krajina import _corner_colors, _mesh
from scenes._logo import Clouds, _boxes

V = kit.Vector

META = {
    "id": "ada_wake", "duration": 62.0, "order": 20, "internal": True,      # do hry nejde (rozhodnutí zadavatele)
    "title": {"cs": "Probuzení", "en": "Awakening"},
    "trigger": "new_game",
    "locations": ["prologue"],
    "captions": [
        (1.8, 5.8, "Jedno světlo se vrátilo zpátky na zem.", "One light found its way back to the ground."),
        (31.3, 34.6, "Ada: Konečně ses probral, učni!", "Ada: Awake at last, apprentice!"),
        (50.0, 53.6, "Ada: Naučím tě Jazyk Stvoření.", "Ada: I will teach you the Language of Creation."),
        (57.6, 61.2, "Ada: Pojď ke mně před dveře věže.", "Ada: Come to me, by the tower door."),
    ],
    "sound": {"music": {"file": "village.ogg", "gain": 0.45, "fade_in": 2.0, "fade_out": 1.5}},
}

#: Začátky záběrů.
CLOUDS, BELOW, GRASS, SINK, EYES, TOWER, LEAN, REPLY, HANDS, RISE, CHEST, ADA, HOME = SHOTS = (
    0.0, 6.6, 12.6, 17.2, 22.2, 26.2, 30.6, 34.8, 38.6, 40.4, 45.6, 49.6, 54.0)
END = META["duration"]
TOUCH = 19.5                          # runa se dotkne hrudi
PULL, PULL_LEN = 38.0, 4.4            # Ada podá ruku; stisk ve 39,5, tah do 41,0, pustí ve 41,7
GRIP = PULL + 0.34 * PULL_LEN
CLOUD_Z = 120.0                       # peřina mraků nad loukou
GAME_FOV = 66.0                       # svislých 40° herní kamery

P, A = V((10.5, -5.5, 0.0)), V((13.5, -6.5, 0.0))         # place.player a místo Ady (build ověří)
FWD = (A - P).normalized()            # od učně k Adě; leží nohama k ní
SOUTH = V((FWD.y, -FWD.x, 0.0))       # kolmo k ose, ke kameře
FACE = math.degrees(math.atan2(FWD.y, FWD.x))
BY = P + FWD * 0.80                   # kde Ada stojí, když mu podává ruku
CHEST_AT = P - FWD * 0.62 + V((0, 0, 0.30))               # hruď ležícího učně (měřeno z --dry)

#: Runa: vymyšlený znak – jiskra v kosočtverci. Žádné skutečné písmo.
GLYPH = ("....#....", "...#.#...", "..#...#..", ".#..#..#.", "#..###..#", ".#..#..#.", "..#...#..", "...#.#...", "....#....")


class Rune:
    """Zlatá runa z kvádrů jako nápis v úvodu: svítí sama, má černou linku, záři, lampu, stuhu a jiskry za sebou."""

    def __init__(self, st) -> None:
        self.at, self.size, self.spin, self.pitch, self.power, self.shown = V((0, 0, 0)), 1.0, 0.0, 0.0, 1.0, True
        cells = [(x - 4, 4 - y) for y, row in enumerate(GLYPH) for x, bit in enumerate(row) if bit == "#"]
        points = np.array([(x, 0.0, y) for x, y in cells], np.float32) / 9.0
        sizes = np.full((len(cells), 3), 1.12 / 9.0, np.float32)
        sizes[:, 1] *= 0.7
        verts, faces = _boxes(points, sizes)
        gold = [np.array(kit.col(c)[:3], np.float32) for c in ("amber", "yellow", "cream")]
        colors = np.ones((len(cells), 6, 4), np.float32)
        for i, (_, y) in enumerate(cells):
            level = clamp((y + 4) / 8.0) * 1.999
            tone = gold[int(level)] + (gold[min(2, int(level) + 1)] - gold[int(level)]) * (level - int(level))
            colors[i, :, :3] = tone * 0.62
            colors[i, 1, :3], colors[i, 2, :3], colors[i, 3, :3] = tone * 1.25, tone * 1.1, tone * 1.1
        mesh = _mesh("runa", verts, faces)
        _corner_colors(mesh, np.repeat(colors.reshape(-1, 4), 4, axis=0))
        lines, back = _boxes(points, sizes + 0.045)
        self.obj = st.add("runa", mesh, kit.flat_material("FilmFlatSolid"), shadow=False)
        self.line = st.add("runa_linka", _mesh("runa_linka", lines, back[:, ::-1]), creature._line_material(), shadow=False)
        self.halo = fx.Glow(st, (0, 0, 0), "amber", 1.0, 0.0)
        self.lamp = st.lamp((0, 0, 5), "yellow", 0.0, radius=0.25)
        self.trail = fx.Trails(st, 60, "add", near=0.6, name="runa_stuha")
        self.dust = fx.Soft(st, 500, shape="glow", blend="add", size=[(0, 0.3), (0.2, 1.0), (1, 0.1)], gravity=-0.15, drag=0.8,
                            turbulence=0.35, colors=["cream", "yellow", "amber"], near=0.5, max_screen=0.05, seed=4, name="runa_jiskry")
        st.tickers.insert(st.tickers.index(self.halo), self)         # záře a stuha se kreslí až podle nové polohy

    def tick(self, st) -> None:
        t, on = st.time, self.shown and self.size > 0.01
        self.obj.hide_render = self.line.hide_render = not on
        turn = kit.Matrix.Translation(self.at) @ kit.Matrix.Rotation(self.spin, 4, "Z") @ kit.Matrix.Rotation(
            -math.radians(self.pitch), 4, "X") @ kit.Matrix.Scale(max(self.size, 0.001), 4)
        self.obj.matrix_world = self.line.matrix_world = turn
        beat = 1.0 + 0.10 * math.sin(t * 3.1)
        self.halo.at, self.halo.size = self.at, self.size * (2.0 - 0.7 * ramp(t, SINK, TOUCH)) * beat
        self.halo.power = 0.55 * self.power * on
        self.lamp.location = self.at + V((0, 0, 0.05))
        self.trail.clear()
        if not on:
            self.lamp.data.energy = 0.0
            return
        back = [rune_at(t - 0.07 * k) for k in range(26)]
        fall = np.linspace(1.0, 0.0, len(back))
        color = np.ones((len(back), 4), np.float32) * np.array(kit.col("amber"), np.float32)
        color[:, 3] = 0.45 * self.power * fall ** 1.5 * (1.0 if t < BELOW else ramp(t, BELOW + 0.4, BELOW + 1.4))
        self.trail.line([tuple(p) for p in back], self.size * 0.30 * fall, color)
        if st.pulse(2):
            self.dust.emit(2, tuple(self.at), speed=0.25 * self.size, jitter=0.28 * self.size, size=0.055 * self.size + 0.006, life=1.8)


def rune_at(t: float) -> kit.Vector:
    """Dráha runy: jako padající pírko – houpavě, nad učněm se zastaví a pak klesne do hrudi."""
    if t < BELOW:
        base = V(path(t, [(-2.5, (13.5, 28.0, CLOUD_Z + 34)), (0.0, (12.6, 24.0, CLOUD_Z + 25)), (3.2, (10.6, 19.0, CLOUD_Z + 13.5)),
                          (5.6, (10.0, 17.0, CLOUD_Z + 1.0)), (7.0, (10.0, 16.5, CLOUD_Z - 9))]))
        wide = 0.9
    elif t < GRASS:
        at, look = descent(max(t, BELOW))
        base = at.lerp(look, key(t, [(BELOW, 0.34), (GRASS, 0.80)], "sine")) + V((0, 0, key(t, [(BELOW, 1.0), (GRASS, 1.3)]) + 4.0 * max(0.0, BELOW - t)))
        wide = key(t, [(BELOW, 0.8), (GRASS, 0.15)])
    else:
        c = CHEST_AT
        aside = lambda f, s, z: tuple(c + FWD * f + SOUTH * s + V((0, 0, z - c.z)))
        base = V(path(t, [(GRASS - 1.0, aside(2.4, 1.3, 2.9)), (GRASS, aside(1.55, 0.95, 2.3)), (14.2, aside(0.85, 0.55, 1.7)), (15.8, aside(0.42, 0.38, 1.35)),
                          (SINK - 0.2, aside(0.15, 0.12, 1.06)), (18.2, aside(0, 0, 0.90)), (TOUCH, tuple(c)), (TOUCH + 1.5, tuple(c - V((0, 0, 0.05))))]))
        wide = 0.10 * (1 - ramp(t, 15.0, SINK))
    return base + V((math.sin(t * 1.5), 0.5 * math.cos(t * 1.1), 0.25 * math.sin(t * 3.0))) * wide


def descent(t: float) -> tuple:
    """Sestup z mraků k učni: kde je kamera a kam se dívá. Runa letí před ní po téže ose."""
    at = V(path(t, [(BELOW, (3.0, -33.0, 50.0)), (8.6, (3.5, -27.0, 33.0)), (10.7, (6.0, -18.0, 13.0)), (GRASS, (8.6, -12.2, 4.6))]))
    look = V(path(t, [(BELOW, (12.5, -6.0, 8.0)), (9.0, (12.0, -5.5, 5.0)), (GRASS, (10.3, -5.4, 0.9))]))
    return at, look


# ---- stavba ---------------------------------------------------------------------------------------------
def plant(st, place) -> None:
    """Krajina za okrajem mapy: z výšky musí louka pokračovat. Tytéž herní stromy, jen dál a větší; v prologu samém nic nepřibývá."""
    st.ground(420, 70, color=lambda x, y: kit.patches(x, y, ["moss", "leaf", "moss", "forest"], 14.0), height=lambda x, y: -0.35,
              center=(13, -10))
    n = 0
    for gap, step, size in ((3.0, 3.0, 1.4), (6.5, 3.4, 1.8), (11.0, 4.0, 2.1), (17.0, 5.0, 2.3), (25.0, 6.5, 2.4), (35.0, 8.0, 2.5)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        w, h = x1 - x0, y1 - y0
        for k in range(int(2 * (w + h) / step)):
            n += 1
            d = (k + 0.7 * rand(n, 3)) * step
            if d < w:
                x, y = x0 + d, y1
            elif d < w + h:
                x, y = x1, y1 - (d - w)
            elif d < 2 * w + h:
                x, y = x1 - (d - w - h), y0
            else:
                x, y = x0, y0 + (d - 2 * w - h)
            x, y = x + 2.0 * (rand(n, 4) - 0.5), y + 2.0 * (rand(n, 5) - 0.5)
            name = f"tree_{n % 3}" if rand(n, 8) < 0.22 else f"conifer_{n % 3}"
            st.model(name, (x, y, -0.35), 360 * rand(n, 6), size * (0.8 + 0.4 * rand(n, 7)))
    for name, azimuth, far, size in (("far_hills_0", 20, 125, 1.5), ("far_hills_1", 70, 140, 1.7), ("far_hills_0", 115, 130, 1.5),
                                     ("far_hills_1", 165, 135, 1.6), ("far_hills_0", 215, 125, 1.5), ("far_hills_1", 270, 140, 1.7),
                                     ("far_hills_0", 320, 135, 1.6)):
        a = math.radians(azimuth)
        st.model(name, (13 + far * math.cos(a), -10 + far * math.sin(a), -1.0), azimuth + 90, size)


def sky_clouds(st) -> Clouds:
    """Peřina nad mraky (stejná jako na konci úvodu) a pod ní pár mraků, kterými se kamera snese k zemi."""
    spots, k = [], 0
    for i in range(-13, 14):
        for j in range(-9, 18):
            k += 1
            x, y = 10 + (i + (rand(k, 11) - 0.5) * 0.9) * 19, 14 + (j + (rand(k, 12) - 0.5) * 0.9) * 15
            far = math.hypot(x - 10, y - 14)
            if far > 12 and math.hypot(x - 5, y + 2) > 30:            # kolem kamery volno, jinak by z mraku byla zeď
                spots.append((x, y, CLOUD_Z - 3 + 7 * rand(k, 13) + 0.012 * max(0.0, far - 60), 21 + 12 * rand(k, 14), -9.0, BELOW))
    for i in range(-3, 4):                                            # dno díry, do kterého se runa a kamera ponoří: zem shora vidět není
        for j in range(-5, 5):
            k += 1
            spots.append((10 + 13 * i + 6 * rand(k, 15), 14 + 9 * j + 4 * rand(k, 16), CLOUD_Z - 17 + 4 * rand(k, 17), 26 + 6 * rand(k, 18), -9.0, BELOW))
    for x, y, z, big in ((30, -14, 33, 10), (24, 8, 27, 9), (-14, 2, 25, 9), (3, 16, 21, 8), (40, 10, 30, 12), (-26, 24, 34, 13)):
        spots.append((x, y, z, big, BELOW - 9.0, GRASS))
    return Clouds(st, spots, drift=(0.35, 0.12))


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    assert (place.player - P).length < 0.02 and (place.npc("npc_ada") - A).length < 0.02, "Prolog se ve hře změnil, uprav P a A."
    plant(st, place)
    st.clouds = sky_clouds(st)
    for at, radius in ((P - FWD * 0.5, 0.75), (P - FWD * 1.1, 0.6), (P + FWD * 0.3, 0.6)):
        nature.mow(place.grass, at, radius, 0.35)                     # vyležená tráva: tělo a tvář musí být vidět
    st.life = nature.alive(st, place, "day", clouds=False, radius=20.0, wind=0.8)
    st.rune = Rune(st)
    st.wave = vfx.Shockwave(st, "yellow")
    st.heart = fx.Glow(st, (0, 0, 0), "yellow", 0.3, 0.0)
    st.heart_lamp = st.lamp((0, 0, 5), "yellow", 0.0, radius=0.12)
    st.sparks = fx.Soft(st, 260, shape="glow", blend="add", size=[(0, 0.4), (0.2, 1.0), (1, 0.1)], gravity=0.10, drag=1.3, turbulence=0.5,
                        colors=["cream", "yellow", "amber"], near=0.35, max_screen=0.05, seed=8, name="jiskry")
    st.done = set()

    # ---- učeň: spí, probudí se, zvedne se na loktech, nechá se vytáhnout a zůstane stát tam, kde začíná hra
    st.hero = hero = Actor(st, "hero", seed=5)
    hero.surface = "grass"
    hero.do(0, "place", tuple(P), FACE)
    hero.do(0, "lie", length=0.1, via="back")
    hero.do(0, "expression", eyes="closed", blink=False)
    hero.do(EYES + 1.0, "expression", eyes="half", brows=(0.3, -0.4), blink=False)
    hero.do(EYES + 1.3, "expression", eyes="closed", blink=False)
    hero.do(EYES + 1.55, "expression", eyes="wide", brows=(1.2, -0.6), mouth="o")
    hero.do(EYES + 2.0, "reach", Spot((CHEST_AT.x, CHEST_AT.y, 0.32), (0, 0, 1), -SOUTH - FWD * 0.3), look=False, hand="b", length=2.6, attack=0.7, release=0.6)
    hero.do(EYES + 3.0, "expression", eyes="open", brows=(0.8, -0.8), mouth="neutral")
    hero.do(26.6, "lie", amount=0.6, length=1.4)                      # zvedne se na loktech
    hero.do(28.6, "watch", None)
    hero.do(REPLY - 4.0, "expression", eyes="open", brows=(0.8, -1.0), mouth="neutral")
    hero.do(REPLY + 1.6, "expression", eyes="open", brows=(1.0, -0.2), mouth="neutral")
    hero.do(REPLY + 1.9, "nod", length=0.9)
    hero.do(REPLY + 2.7, "expression", eyes="open", brows=(1.0, 0.0), mouth="smile")

    # ---- Ada
    st.ada = ada = Actor(st, "ada", seed=9)
    ada.do(0, "place", tuple(A), -30)
    ada.do(0, "pose", staff="b")
    ada.do(TOWER + 0.7, "turn_to", FACE + 180)
    ada.do(TOWER + 1.15, "gasp", length=1.4, strength=0.8)
    ada.do(TOWER + 1.1, "expression", eyes="wide", brows=(1.2, -1.4))
    ada.do(TOWER + 2.35, "walk_to", tuple(BY), speed=1.45, then=FACE + 180)
    ada.do(LEAN + 0.2, "pose", staff="b", lean=17, crouch=0.22, blend=0.7)
    ada.do(LEAN + 0.4, "expression", eyes="open", brows=(1.0, -1.2), mouth="neutral")
    ada.do(LEAN + 0.85, "talk", length=2.6, strength=0.7)
    ada.do(LEAN + 1.5, "expression", eyes="open", brows=(0.8, -0.2), mouth="smile")
    ada.do(PULL - 0.3, "pose", staff="b", blend=0.6)
    ada.assist(PULL, hero, hand="a", other="b", length=PULL_LEN)
    ada.do(RISE + 2.9, "step", -0.35, prepare=False)
    ada.do(RISE + 2.3, "expression", eyes="open", brows=(0.6, 0.0), mouth="smile")

    hero.do(RISE + 2.6, "shift_weight", length=1.6)
    hero.do(RISE + 3.0, "expression", eyes="open", brows=(0.9, 0.0), mouth="smile")
    hero.do(CHEST + 0.5, "reach", Spot(P + FWD * 0.17 + V((0, 0, 0.90)), tuple(FWD), -SOUTH + V((0, 0, 0.35))), look=False, hand="b", length=4.6, attack=0.8, release=0.8)
    hero.do(CHEST + 0.4, "expression", eyes="open", brows=(0.6, -0.8), mouth="neutral")
    hero.do(CHEST + 2.0, "expression", eyes="wide", brows=(1.2, -0.4), mouth="o")
    hero.do(CHEST + 3.0, "expression", eyes="open", brows=(1.0, -0.4), mouth="smile")
    ada.do(CHEST + 2.0, "expression", eyes="wide", brows=(1.3, 0.0), mouth="neutral")
    ada.do(ADA + 0.2, "expression", eyes="open", brows=(0.8, 0.0), mouth="smile")
    ada.do(ADA + 0.5, "talk", length=2.9, strength=0.9)
    hero.do(ADA + 0.4, "listen", ada, length=3.4, beats=[2.6])
    ada.do(ADA + 3.6, "nod", length=0.8)
    ada.do(HOME + 0.15, "walk_to", tuple(A), speed=1.05, then=FACE + 180)
    ada.do(HOME + 3.6, "talk", length=2.7, strength=1.0)
    ada.do(HOME + 4.6, "wave", length=1.8)
    hero.do(HOME + 5.6, "nod", length=0.9)


# ---- každý snímek ---------------------------------------------------------------------------------------
def once(st, name: str, t: float, when: float) -> bool:
    """Jednou, ve snímku, kdy film dojde do času when."""
    if t >= when and name not in st.done:
        st.done.add(name)
        return True
    return False


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    light(st, t)
    shoot(st, t)


def act(st, t: float) -> None:
    hero, ada, rune = st.hero, st.ada, st.rune
    st.clouds.update(t, 0.01)
    # --- runa: v mracích velká jako písmeno nápisu, u učně se vejde do dlaně
    rune.at = rune_at(t)
    rune.size = 3.4 if t < BELOW else key(t, [(BELOW, 1.7), (GRASS - 0.01, 0.7)], "linear") if t < GRASS else key(
        t, [(GRASS, 0.34), (SINK - 0.01, 0.36), (SINK, 0.42), (TOUCH - 0.5, 0.40), (TOUCH + 0.12, 0.0, "in")])
    rune.spin = (0.55 if t < BELOW else 0.25) * math.sin(t * 0.95 + 0.4) * (1 - ramp(t, 16.0, SINK + 0.5)) + (0.0 if t < GRASS else math.radians(FACE))
    rune.pitch = 0.0 if t < BELOW else key(t, [(BELOW, 48), (GRASS - 0.01, 26)], "sine") if t < GRASS else key(t, [(GRASS, 62), (SINK - 0.01, 62), (SINK, 38), (TOUCH - 0.6, 42), (TOUCH, 88)], "sine")
    rune.power = 1.0 + 0.8 * ramp(t, SINK + 1.0, TOUCH)
    rune.shown = t < TOUCH + 0.1
    rune.lamp.data.energy = 0.0 if t < BELOW else 20.0 + 9.0 * rune.at.z ** 2 if t < GRASS else 26.0 * rune.power
    # --- světlo v hrudi: po dotyku tepe, pak zůstane jen tušit a ještě jednou se ozve ve stoje
    chest = hero.chest_world()
    front = V((0, 0, 0.16)) if t < 34 else FWD * 0.17
    beats = sum(spline(t - b, [(0, 0), (0.16, 1.0), (0.75, 0)]) * p for b, p in (
        (TOUCH, 1.6), (EYES - 1.2, 0.9), (EYES + 0.35, 1.0), (EYES + 1.35, 1.1), (EYES + 2.5, 0.8), (CHEST + 1.5, 1.1), (CHEST + 2.6, 0.9)))
    glow = beats + 0.30 * ramp(t, TOUCH, TOUCH + 0.4) * (1 - ramp(t, EYES + 2.5, EYES + 4.0))
    st.heart.at, st.heart.size, st.heart.power = chest + front, 0.26 + 0.10 * beats, 0.55 * glow
    st.heart_lamp.location, st.heart_lamp.data.energy = chest + front * 2.6, 3.5 * glow
    if once(st, "dotyk", t, TOUCH):
        st.wave.fire(tuple(P - FWD * 0.6 + V((0, 0, 0.12))), radius=9.0, length=2.0, power=0.75, thickness=0.09)
        st.wave.fire(tuple(P - FWD * 0.6 + V((0, 0, 0.12))), radius=5.0, time=t + 0.35, length=1.6, power=0.45, thickness=0.08)
        st.sparks.emit(60, tuple(chest + V((0, 0, 0.2))), velocity=(0, 0, 0.5), speed=0.9, spread=(1, 1, 0.6), size=0.028, life=2.6, jitter=0.1)
    if once(st, "stisk", t, GRIP + 0.05):
        st.sparks.emit(22, tuple((hero.hand_world("b") + ada.hand_world("a")) * 0.5), velocity=(0, 0, 0.25), speed=0.45, size=0.016, life=1.5, jitter=0.03)
    # --- pohledy
    if t < EYES + 1.5:
        hero.watch(None)
    elif t < 26.6:
        hero.watch(hero.head_world() + V((0, 0, 3.0)) + FWD * 1.2)          # do nebe, odkud světlo přišlo
    elif t < TOWER + 3.0:
        hero.watch(P + FWD * 0.6 + SOUTH * 2.0 + V((0, 0, 0.7)))
    elif PULL + 0.7 < t < GRIP + 0.3:
        hero.watch(ada.hand_world("a"))
    elif CHEST + 0.5 < t < CHEST + 2.5:
        hero.watch(chest + FWD * 0.45 + V((0, 0, -0.15)))
    else:
        hero.watch(ada.head_world())
    if t < TOWER + 0.5:
        ada.watch(V((9.6, -5.6, 1.2)) if t > TOWER + 0.15 else None)
    elif CHEST + 1.6 < t < CHEST + 3.1:
        ada.watch(chest)
    elif not HOME + 0.2 < t < HOME + 2.2:
        ada.watch(hero.head_world())


# ---- světlo -----------------------------------------------------------------------------------------------
m = kit.mix
#: Nad mraky svítí tentýž večer jako na konci úvodu.
ABOVE = dict(sun=(-162, 7, m("peach", "orange", 0.45), 1.15, 1.0), shade=(0.30, 0.24, 0.46), rim=(60, 20, "peach", 0.3),
             sky=(m("peach", "orange", 0.3), m("salmon", "violet", 0.5), m("navy", "violet", 0.25)), fog=(0.72, 90.0, 520.0, m("peach", "salmon", 0.5)),
             grade=(1.0, 0.95, 0.96), figure=(1.0, 1.0, 1.0), range=(0.010, 0.86))
#: Louka, než se runa vsákne: modré ráno beze slunce.
COLD = dict(sun=(236, 20, (0.62, 0.72, 1.0), 1.0, 0.55), shade=(0.095, 0.125, 0.23), rim=(40, 25, "ice", 0.35),
            sky=((0.42, 0.34, 0.42), (0.15, 0.20, 0.36), (0.045, 0.085, 0.20)), fog=(0.55, 22.0, 150.0, (0.20, 0.24, 0.36)),
            grade=(0.74, 0.92, 1.22), figure=(0.6, 1.2, 0.8), range=(0.006, 0.80))
#: Zlatá hodina ze hry (jihozápadní nízké slunce), sytější.
GOLD = dict(sun=(236, 28, (1.0, 0.74, 0.44), 1.45, 1.08), shade=(0.25, 0.22, 0.32), rim=(60, 25, "peach", 0.45),
            sky=((0.95, 0.52, 0.26), (0.62, 0.48, 0.44), (0.14, 0.26, 0.46)), fog=(0.62, 14.0, 90.0, (0.72, 0.44, 0.27)),
            grade=(1.0, 0.98, 0.94), figure=(1.1, 1.2, 1.5), range=(0.008, 0.82))


def between(a, b, w: float):
    """Prolne dvě nálady; jména barev převede na čísla."""
    if isinstance(a, dict):
        return {name: between(a[name], b[name], w) for name in a}
    if isinstance(a, str) or isinstance(b, str):
        a, b = kit.col(a)[:3], kit.col(b)[:3]
    if isinstance(a, (tuple, list)):
        return tuple(between(x, y, w) for x, y in zip(a, b))
    return a + (b - a) * w


def light(st, t: float) -> None:
    dawn = ramp(t, TOUCH + 0.1, TOUCH + 2.4, "sine")
    state = "above" if t < BELOW else dawn
    if getattr(st, "lit", None) == state:
        return
    st.lit = state
    look = ABOVE if t < BELOW else between(COLD, GOLD, dawn)
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(*look["range"])
    st.painted_clouds(0.0 if t < BELOW else 0.35)


# ---- kamera -----------------------------------------------------------------------------------------------
def shoot(st, t: float) -> None:
    hero, ada, rune = st.hero, st.ada, st.rune
    shake = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = max(s for s in SHOTS if s <= t + 1e-6)
    w = (t - shot) / (next((s for s in SHOTS if s > shot), END) - shot)
    slow = ease(w, "sine")
    st.focus(None)
    st.fade(1 - ramp(t, 0.0, 1.2, "sine"))
    st.rune.trail.visible = t < SINK
    st.life.leaves.visible = t >= GRASS                       # nad mraky listí nelétá
    up = V((0, 0, 1))
    if shot == CLOUDS:
        # pluje nad peřinou proti slunci, sleduje runu dolů a skočí za ní do mraku
        dive = ramp(t, 4.9, BELOW, "in")
        at = V((2.0, -4.0, CLOUD_Z + 21.0)).lerp(V((5.5, 1.0, CLOUD_Z + 17.0)), ease(t / 5.6, "sine")) + V((3.0, 11.0, -17.0)) * dive
        look = rune.at.lerp(V((8.0, 30.0, CLOUD_Z + 13.0)), 0.45 * (1 - ramp(t, 2.4, 4.6)))
        st.camera(at + shake * 0.05, look, 58)
        st.fade(max(1 - ramp(t, 0.0, 1.2, "sine"), 0.96 * ramp(t, 5.7, BELOW - 0.08, "sine")), kit.mix("peach", "cream", 0.45) if t > 3 else "black")
    elif shot == BELOW:
        # z mraků dolů: nejdřív celá louka s věží, runa vede kameru až k malé postavě v trávě
        at, look = descent(t)
        st.camera(at + shake * 0.06, look, 58 - 6 * slow)
        st.fade(0.96 * (1 - ramp(t, BELOW + 0.1, BELOW + 1.2, "sine")), between(
            kit.mix("peach", "cream", 0.45), (0.46, 0.52, 0.66), ramp(t, BELOW, BELOW + 0.8, "sine")))         # bez skoku barvy uvnitř mraku
    elif shot == GRASS:
        # kolmo shora: malá postava v trávě, kolem kamery k ní klesá světlo
        at = (P - FWD * 0.35 + SOUTH * 1.15 + up * 3.15).lerp(P - FWD * 0.60 + SOUTH * 0.95 + up * 2.70, slow)
        st.camera(at + shake * 0.012, P - FWD * 0.62 + SOUTH * 0.05 + up * 0.2, 50, roll=-14 + 12 * slow)
    elif shot == SINK:
        # šikmo shora od nohou: runa nad hrudí, dotek a kruh světla po trávě
        rise = ramp(t, TOUCH - 0.2, SINK + 5.4, "sine")
        at = (P + FWD * 0.85 + SOUTH * 1.75 + up * 1.60) + (SOUTH * 4.4 - FWD * 0.9 + up * 1.2) * rise
        st.camera(at + shake * 0.012, P - FWD * 0.55 + up * 0.56 + (FWD * 1.43 + up * 0.57) * rise, 62 - 7 * rise)
    elif shot == EYES:
        head = P - FWD * 1.13 + up * 0.28
        at = (head + FWD * 1.10 + SOUTH * 1.20 + up * 1.36).lerp(head + FWD * 0.80 + SOUTH * 0.95 + up * 1.02, slow)
        st.camera(at + shake * 0.008, head + FWD * 0.24, 46, roll=-8 + 4 * slow)
        st.focus((head - at).length, 4.0)
    elif shot == TOWER:
        # Ada u dveří; kamera couvá před ní, jak vyrazí
        go = ramp(t, TOWER + 2.4, LEAN, "sine")
        at = V((11.3, -10.2, 1.05)).lerp(V((10.6, -9.2, 0.95)), 0.25 * slow + 0.75 * go)
        st.camera(at + shake * 0.015, V((13.1, -6.4, 1.15)).lerp(V((11.5, -5.9, 0.95)), go), 58)
    elif shot == LEAN:
        # přes učňovo rameno vzhůru na Adu
        at = (P - FWD * 1.75 + SOUTH * 1.12 + up * 0.56).lerp(P - FWD * 1.62 + SOUTH * 1.20 + up * 0.64, slow)
        st.camera(at + shake * 0.012, BY + up * 1.28 - FWD * 0.05, 46)
        st.focus((ada.head_world() - at).length, 2.4)
    elif shot == REPLY:
        at = (P + FWD * 1.00 + SOUTH * 1.50 + up * 1.00).lerp(P + FWD * 0.65 + SOUTH * 1.15 + up * 0.86, slow)
        st.camera(at + shake * 0.01, P - FWD * 0.60 + up * 0.62, 44)
        st.focus((hero.head_world() - at).length, 2.6)
    elif shot == HANDS:
        # dlaně (10,58; −5,82; 0,5 podle --dry) uprostřed, za nimi učňova tvář, která je sleduje
        mid = V((10.52, -5.68, 0.62))
        at = mid + SOUTH * (2.05 - 0.25 * slow) + FWD * (0.55 - 0.15 * slow) + up * 0.16
        st.camera(at + shake * 0.008, mid, 44)
        st.focus((mid - at).length, 3.2)
    elif shot == RISE:
        a = math.radians(FACE - 62 - 40 * slow)
        center = P + FWD * 0.42
        far = 3.6
        at = center + V((math.cos(a) * far, math.sin(a) * far, 0.55 + 0.55 * slow))
        st.camera(at + shake * 0.015, center + up * key(t, [(RISE, 0.84), (RISE + 2.4, 1.06)], "sine"), 46)
    elif shot == CHEST:
        at = (P + FWD * 1.18 + SOUTH * 1.72 + up * 1.12).lerp(P + FWD * 1.42 + SOUTH * 1.02 + up * 1.20, slow)
        st.camera(at + shake * 0.01, P + up * 1.04, 48)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == ADA:
        at = (P - FWD * 0.85 + SOUTH * 1.05 + up * 1.36).lerp(P - FWD * 0.40 + SOUTH * 1.00 + up * 1.34, slow)
        st.camera(at + shake * 0.01, ada.head_world().lerp(BY + FWD * 0.35 + up * 1.30, 0.8) - up * 0.08, 46)
        st.focus((ada.head_world() - at).length, 2.4)
    else:
        # za učněm: Ada odchází ke dveřím, otočí se; pak kamera vystoupá přesně do herní kamery
        lift = ramp(t, HOME + 2.6, END - 0.35, "sine")
        start = P - FWD * 1.30 + SOUTH * 1.15 + up * 1.45
        at = start.lerp(P + V((0, -7.778, 8.129)), lift) + V((0.9, -1.3, 0.2)) * math.sin(math.pi * lift)
        look = (P.lerp(A, 0.62) + up * 1.15).lerp(P + up * 0.35, lift ** 0.8)
        st.camera(at + shake * 0.015 * (1 - lift), look, 56 + (GAME_FOV - 56) * lift)

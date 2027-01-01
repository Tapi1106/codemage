"""Odraz – mezihra po porážce Dvouhlavého Vlka: lesní tůň v Lese Podmínek (region forest, políčka 102–106 / 24–27).

Klidné pozdní odpoledne po boji. Učeň se přijde k tůni napít a v zrcadle hladiny se mu za zády postaví někdo, kdo na břehu
není. Otočí se – jen dva kmeny a padající list. Tajemné, ne hororové: přízrak nikdy neútočí, neřve a mimo vodu neexistuje.
Kdo to byl, film neprozradí (první předzvěst posledního bosse, model undefined_behavior vidí jen zrcadlo).
Hlavní místo obrazu je mezera mezi dvěma kmeny za učněm: poprvé prázdná, ve vodě plná, při otočení zase prázdná.

   0,0–6,4   PŘÍLET NAD KORUNAMI: nebe a mraky, kamera se sklopí a snese k tůni, učeň vyjde mezi stromy.
   6,4–10,4  UČEŇ PŘES VODU: zastaví se, vydechne, rozhlédne se, usměje se a poklekne.
  10,4–14,8  RUKA A HLADINA: skloní se nad vodu, dlaň se ponoří, od ní běží kruhy.
  14,8–19,4  TVÁŘ: napije se z dlaně, uleví se mu a podívá se do vody.
  19,4–24,6  ODRAZ: obraz otočený vzhůru nohama, takže odraz stojí rovně. Kruhy se uklidní, učeň se na sebe usměje.
  24,6–27,6  TVÁŘ NAD VODOU: něco zahlédne, úsměv zmizí. Za ním jen prázdná mezera.
  27,6–33,0  ODRAZ PODRUHÉ (zpoza tůně, nízko, dlouhé sklo): za jeho kloboukem se vztyčí tmavá postava, fialově olemovaná
             lampou, která svítí jen do zrcadla, a otevře oči.
  33,0–38,0  BŘEH A VODA V JEDNOM OBRAZE: nahoře učeň sám, dole on a někdo za ním. Kapka obraz rozbije, zůstane sám.
  38,0–41,2  Z MÍSTA PŘÍZRAKU: učeň se prudce otočí a vstane, hůl před sebou.
  41,2–45,8  PŘES RAMENO DO MEZERY: dva kmeny, nikdo. Snáší se jen list.
  45,8–50,0  TVÁŘ (z jeho pravé strany, hůl v levé ruce tváři nepřekáží): vydechne, neuvěří a pomalu se otočí zpátky k vodě.
  50,0–59,0  KLID: učeň odejde a ještě se ohlédne. Kamera zůstane u vody, na hladinu dosedne list, kruhy a tma.

Záměrně ponechané nálezy linteru: ořez hlavy při vstupu do záběru (3,5 s) a při odchodu z něj (55,6 s), „klek mimo obraz“ u obou
zrcadlových záběrů (učeň je vidět jen v odrazu), hůl přes tvář na jediný snímek v celku při otočce k odchodu (51,2 s, 4 m od kamery).
"""
from __future__ import annotations

import math

from film import fx, kit, nature, vfx
from film.creature import Creature
from film.mirror import Mirror
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp
from film.world import Location
from scenes._logo import Clouds
from scenes._mezihry import ground_z, per_frame
from scenes.boss_two_headed_wolf import Leaf, kit_rot

V = kit.Vector

META = {
    "id": "omen_reflection", "duration": 59.0, "order": 210,
    "title": {"cs": "Odraz", "en": "Reflection"},
    "trigger": "boss_defeated:two_headed_wolf",
    "locations": [("forest", 103, 26, 50)],
    "captions": [
        (1.4, 5.6, "Vlk je poražený. Les konečně ztichl.", "The wolf is beaten. The forest is quiet at last."),
        (20.4, 24.2, "Klidná voda ukáže všechno, co je kolem.", "Still water shows everything around it."),
        (41.9, 45.4, "Za zády mu nikdo nestál.", "No one was standing behind him."),
        (52.0, 56.0, "Na břehu ne. Jen ve vodě.", "Not on the bank. Only in the water."),
    ],
    "sound": {"music": {"file": "forest.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.6}},
}

#: Začátky záběrů.
SKY, BANK, HAND, FACE, SELF, DOUBT, GHOST, BOTH, TURN, GAP, BREATH, REST = 0.0, 6.4, 10.4, 14.8, 19.4, 24.6, 27.6, 33.0, 38.0, 41.2, 45.8, 50.0
END = META["duration"]
W = 57.04                                   # výška hladiny
STONE = V((104.45, -27.62, W + 0.0))       # plochý kámen u jižního břehu, na něm učeň klečí
SHADE = V((105.00, -29.25))                 # kde v odrazu stojí ten druhý (mezera mezi kmeny za učněm, vpravo od něj)
DIP = V((104.60, -27.30, W))                # kam se ponoří dlaň (dál kolenoucí figurka nedosáhne)
DROP = 36.3                                 # kapka, která přízrak smaže


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "forest", (103, 26), 50)
    floor = lambda x, y: V((x, y, ground_z(st, place, x, y)))
    water = [o for o in place.objects if o.name.startswith("FILMWATER")]
    st.gap = floor(104.75, -29.6)
    st.box((1.0, 0.62, 0.16), (STONE.x, STONE.y - 0.03, W - 0.08), "slate", rot=3)
    st.box((0.42, 0.34, 0.12), (STONE.x + 0.72, STONE.y + 0.02, W - 0.05), "ash", rot=31)
    walk = [floor(105.2, -29.5), floor(104.6, -28.75), STONE]
    away = [floor(104.65, -28.8), floor(105.25, -29.5), floor(106.6, -29.55), floor(108.4, -29.0)]

    # ---- učeň: přijde, klekne si, napije se, uvidí to ve vodě, otočí se a odejde
    st.hero = hero = Actor(st, "hero", seed=7).at(floor(106.7, -29.55), 180)
    hero.do(1.0, "walk_to", walk, speed=0.82, then=90)
    hero.do(1.0, "pose", lean=4, blend=0.05)
    hero.do(6.5, "pose", lean=-5, shrug=0.5, blend=0.5)                          # nádech
    hero.do(7.4, "pose", lean=5, shrug=0.0, blend=0.6)                           # a výdech
    hero.do(7.3, "expression", eyes="half", mouth="smile", brows=(0.6, -0.3))
    hero.do(8.7, "kneel", length=1.3)
    hero.do(8.9, "expression", mouth="neutral")
    hero.do(10.6, "reach", DIP + V((0, 0, 0.0)), hand="b", length=3.2, attack=0.8, release=0.7, shape="open")
    hero.do(10.5, "pose", lean=52, blend=0.9, length=3.3)                        # skloní se k vodě, jinak na ni z kolen nedosáhne
    hero.do(15.9, "expression", eyes="closed", mouth="open")
    hero.do(17.3, "expression", eyes="happy", mouth="smile", brows=(0.8, 0))
    hero.do(18.6, "expression", eyes="open", mouth="smile", brows=(0.5, 0))
    hero.do(18.4, "pose", lean=20, blend=0.8)
    hero.do(25.4, "expression", eyes="open", mouth="neutral", brows=(0.2, 0.3))
    hero.do(26.3, "expression", eyes="wide", mouth="o", brows=(0.9, -0.7))
    hero.do(26.3, "pose", lean=14, shrug=0.45, blend=0.5)
    hero.do(38.05, "gasp", length=1.5)
    hero.do(38.35, "turn_to", 292)
    hero.do(38.45, "stand", length=1.0)
    hero.do(38.4, "pose", lean=6, crouch=0.16, blend=0.5)
    hero.do(38.4, "expression", eyes="wide", mouth="frown", brows=(-0.3, 0.6))
    hero.do(43.6, "pose", lean=2, crouch=0.04, blend=0.9)
    hero.do(45.9, "expression", eyes="open", mouth="frown", brows=(0.8, -0.7))
    hero.do(46.3, "pose", lean=-3, shrug=0.4, blend=0.5)
    hero.do(47.0, "pose", lean=5, shrug=0.0, blend=0.7)
    hero.do(48.4, "turn_to", 88)
    hero.do(47.9, "expression", eyes="half", mouth="neutral", brows=(0.6, -0.6))
    hero.do(49.0, "expression", eyes="open", mouth="neutral", brows=(0.5, -0.5))
    hero.do(50.5, "walk_to", away, speed=0.85)

    # ---- ten druhý: existuje jen pro zrcadlo
    st.ghost = Creature(st, "undefined_behavior", scale=0.65, seed=2).at((SHADE.x, SHADE.y, ground_z(st, place, *SHADE)), facing=93)
    st.pond = Mirror(st, (104.5, -26.0, W), (6.4, 5.6), surface=water, pixels=900, samples=6, calm=0.3)
    st.pond.only(st.ghost)
    st.pond._put("sparkle", 0.05)
    st.ghost_lamp = st.lamp((105.35, -28.35, W + 1.6), "orchid", 0.0, radius=0.35)   # fialový okraj přízraku
    st.ghost_lamp.hide_render = True
    capture = st.pond.capture

    def capture_with_lamp() -> None:                                                  # lampa svítí jen do zrcadla
        st.ghost_lamp.hide_render = False
        try:
            capture()
        finally:
            st.ghost_lamp.hide_render = True
    st.pond.capture = capture_with_lamp

    # ---- les kolem
    st.life = nature.alive(st, place, "day", center=(104.5, -27.0, W), radius=24.0, wind=0.8, clouds=False, water=False, motes=False,
                           leaves=False, lamps=False)
    st.litter = vfx.Leaves(st, center=(104.5, -28.0, W + 3), extent=(12, 12, 7), count=16, colors=("leaf", "moss", "amber"), wind=(0.3, 0.12, 0.0), seed=4)
    st.motes = vfx.Motes(st, (104.5, -27.2, W + 1.0), (6, 6, 2.0), 70, "pollen", seed=3)
    st.rays = vfx.GodRays(st, (104.6, -28.0, W + 0.3), spread=6.0, count=5, color="cream", power=0.22, width=0.5, seed=3)
    st.clouds = Clouds(st, [(104.5 + dx, -28.0 - far, W + high, size, 0.0, END) for dx, far, high, size in
                            ((-62, 150, 34, 17), (18, 190, 50, 22), (70, 160, 30, 15), (-20, 230, 38, 20), (120, 210, 48, 24), (-130, 200, 52, 24))])
    for name, dx, far, size in (("far_hills_0", -60, 130, 1.5), ("far_hills_1", 10, 150, 1.7), ("far_hills_0", 85, 135, 1.5)):
        st.model(name, (104.5 + dx, -28.0 - far, W - 3.0), 180, size)
    st.splash = vfx.Splash(st, z=W, seed=2)
    st.drops = fx.Particles(st, 160, additive=False, gravity=-7.0, drag=0.2)
    st.falling = FallingLeaf(st, [(41.0, (104.45, -29.35, W + 2.9)), (42.1, (104.98, -29.30, W + 2.25)), (43.2, (104.55, -29.42, W + 1.6)),
                                  (44.3, (104.92, -29.36, W + 1.0)), (45.6, (104.72, -29.40, st.gap.z + 0.07))])
    st.last = FallingLeaf(st, [(53.0, (104.2, -26.9, W + 3.2)), (54.0, (104.85, -26.75, W + 2.3)), (55.0, (104.35, -26.7, W + 1.4)),
                               (56.2, (104.70, -26.55, W + 0.03)), (59.0, (104.78, -26.45, W + 0.03))], rest=56.2)


class FallingLeaf(Leaf):
    """Suchý list, který se houpavě snáší po dráze points; od času rest už jen leží (na vodě se zvolna otáčí)."""

    def __init__(self, st, points, rest: float | None = None) -> None:
        super().__init__(st)
        self.points, self.start, self.rest = points, points[0][0], points[-1][0] if rest is None else rest

    def tick(self, st) -> None:
        t = st.time
        self.obj.hide_render = t < self.start
        self.at = V(path(t, self.points))
        air = 1 - ramp(t, self.rest - 0.5, self.rest)
        turn = kit_rot(40 + 75 * (min(t, self.rest) - self.start) + 5 * max(0.0, t - self.rest), 34 * math.sin((t - self.start) * 2.9) * air,
                       26 * math.sin((t - self.start) * 2.3 + 0.8) * air)
        self.obj.matrix_world = kit.Matrix.Translation(self.at) @ turn @ kit.Matrix.Scale(0.8, 4)


def once(st, name: str, t: float, when: float) -> bool:
    done = st.__dict__.setdefault("done", set())
    if t >= when and name not in done:
        done.add(name)
        return True
    return False


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(max(1 - ramp(t, 0.0, 1.1, "sine"), ramp(t, END - 1.7, END - 0.15, "sine")))


def act(st, t: float) -> None:
    hero, ghost, pond = st.hero, st.ghost, st.pond
    face_in_water = V((STONE.x + 0.02, STONE.y + 0.95, W))
    gap = st.gap + V((0.05, 0, 1.1))
    # --- kam se učeň dívá
    if t < 4.6:
        hero.watch(V((104.6, -26.6, W + 0.5)))
    elif t < 8.4:
        hero.watch(V((106.2, -24.0, W + 1.7)) if t < 7.6 else V((103.2, -24.4, W + 1.4)))
    elif t < 14.4:
        hero.watch(DIP)
    elif t < 18.2:
        hero.watch(V((104.4, -24.6, W + 0.75)))
    elif t < 38.1:
        hero.watch(face_in_water + V((0.12, 0.10, 0)) * ramp(t, 25.3, 26.0))
    elif t < 47.3:
        hero.watch(gap + V((0.35 * noise(t * 0.9, 5) * ramp(t, 41.5, 42.5), 0, 0.2)))
    elif t < 50.9:
        hero.watch(face_in_water)
    elif t < 52.6:
        hero.watch(V((107.5, -29.3, W + 1.3)))                       # před sebe, kudy půjde
    elif t < 54.2:
        hero.watch(V((104.6, -26.4, W + 0.2)))                       # ještě se ohlédne
    else:
        hero.watch(V((109.0, -29.0, W + 1.3)))
    # --- napije se z dlaně: ruka s vodou jde k ústům a zase dolů
    sip = key(t, [(13.9, 0.0), (15.5, 1.0), (16.7, 1.0), (17.6, 0.0)])
    if sip > 0.01:
        mouth = hero.head_world() + V((0.05, 0.27, -0.20))
        rest = hero.chest_world() + V((0.20, 0.36, -0.22))
        hero.set(reach_b=tuple(rest.lerp(mouth, ease(sip))), hand_b="open", wrist_b=(10, 70), nod=0.12 * sip)
    wet = hero.hand_world("b")
    if 13.0 < t < 18.4:
        st.drops.emit(per_frame(9 if t < 15.5 else 5, t, st.dt), tuple(wet), speed=0.12, color=("ice", "white", "sky"), size=0.011, life=0.55, spread=(0.5, 0.5, 0.2))

    # --- voda: kruhy od dlaně, od kapek z rukávu a od listu
    for name, when, at, power, splash in (("ponor", 11.35, DIP, 1.0, 0.012), ("nabere", 12.9, DIP, 0.9, 0), ("k1", 14.1, DIP + V((0.1, 0.1, 0)), 0.5, 0),
                                          ("k2", 18.7, DIP + V((-0.1, 0.35, 0)), 0.8, 0), ("k3", 26.9, DIP + V((0.05, 0.3, 0)), 1.0, 0),
                                          ("kapka", DROP, V((104.75, -26.7, W)), 2.4, 0.015), ("kapka2", DROP + 0.22, V((104.4, -26.2, W)), 1.8, 0),
                                          ("list", 56.2, V((104.70, -26.55, W)), 0.9, 0)):
        if once(st, name, t, when):
            pond.ring(at, power)
            if splash:
                st.splash.fire(at, splash)
    pond.calm = key(t, [(0, 0.55), (11.0, 0.5), (18.7, 0.9), (21.6, 0.16), (26.5, 0.16), (27.0, 1.3), (29.6, 0.18), (DROP, 0.22), (DROP + 0.35, 2.6, "out"),
                        (DROP + 0.7, 2.6), (38.0, 0.35), (50.0, 0.3), (55.5, 0.2)])

    # --- přízrak: vztyčí se, když se voda uklidňuje; kapka ho smaže v nejhorším vlnění
    ghost.visible = 27.0 <= t < DROP + 0.55
    rise = ramp(t, 27.8, 30.8, "sine")
    ghost.set(crouch=1.0 * (1 - rise), glow=-0.8 + 2.2 * ramp(t, 29.6, 30.6), wing=-12 + 8 * rise, head_pitch=14 * (1 - rise))
    st.ghost_lamp.data.energy = 80.0 * ramp(t, 28.4, 30.8, "sine") * (1 - ramp(t, DROP, DROP + 0.4))
    ghost.watch(V((STONE.x, STONE.y + 1.2, W + 1.3)))


#: Světlo záběrů. WARM = klid po boji, COLD = chvíle, kdy se dívá ten druhý, PALE = nejistota potom.
WARM = dict(sun=(222, 34, (1.0, 0.86, 0.62), 1.75, 1.05), shade=(0.20, 0.25, 0.27), rim=(250, 26, "cream", 0.45), sky=((0.86, 0.72, 0.52), (0.40, 0.58, 0.66), (0.13, 0.30, 0.52)),
            fog=(0.55, 7.0, 60.0, (0.36, 0.42, 0.34)), grade=(1.02, 1.0, 0.95), figure=(1.6, 1.3, 1.8), tint=(0.82, 0.92, 0.95), contrast=(0.010, 0.74))
COLD = dict(sun=(222, 34, (0.70, 0.82, 0.95), 1.2, 0.62), shade=(0.13, 0.17, 0.25), rim=(250, 26, "ice", 0.5), sky=((0.42, 0.50, 0.62), (0.20, 0.28, 0.44), (0.07, 0.12, 0.28)),
            fog=(0.75, 4.5, 34.0, (0.15, 0.20, 0.28)), grade=(0.92, 0.98, 1.05), figure=(1.5, 1.6, 1.4), tint=(0.70, 0.80, 1.0), contrast=(0.008, 0.70))
PALE = dict(sun=(222, 34, (0.92, 0.90, 0.80), 1.5, 0.85), shade=(0.16, 0.20, 0.25), rim=(250, 26, "cream", 0.45), sky=((0.66, 0.64, 0.60), (0.32, 0.44, 0.56), (0.11, 0.22, 0.42)),
            fog=(0.65, 5.5, 46.0, (0.26, 0.32, 0.33)), grade=(0.98, 1.0, 1.0), figure=(1.6, 1.4, 1.6), tint=(0.76, 0.87, 0.98), contrast=(0.009, 0.72))
LOOK = {SKY: WARM, BANK: WARM, HAND: WARM, FACE: WARM, SELF: WARM, DOUBT: PALE, GHOST: COLD, BOTH: COLD, TURN: COLD, GAP: COLD, BREATH: PALE, REST: PALE}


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
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(*look["contrast"])
    st.painted_clouds(0.4)
    st.pond.tint = look["tint"]


def shoot(st, t: float) -> None:
    hero = st.hero
    shot = shot_of(t)
    stop = min([s for s in LOOK if s > shot], default=END)
    w = clamp((t - shot) / (stop - shot))
    soft = ease(w, "sine")
    breath = V((noise(t * 0.6, 3), noise(t * 0.5, 8), 0.6 * noise(t * 0.7, 12)))
    head = hero.head_world()
    st.rays.visible = shot in (SKY, BANK, BREATH, REST)
    st.litter.visible = shot in (SKY, BANK, REST)
    st.motes.visible = shot in (SKY, BANK, FACE, GAP, BREATH)
    st.clouds.update(t)
    st.focus(None)
    if shot == SKY:
        # nad korunami na jih, pak se sklopí a snese k vodě
        at = V(path(t, [(0.0, (103.6, -18.0, W + 7.6)), (2.6, (103.9, -21.0, W + 6.4)), (4.6, (104.15, -23.6, W + 4.0)), (6.4, (104.3, -24.5, W + 2.7))]))
        look = V(path(t, [(0.0, (104.6, -46.0, W + 7.0)), (2.6, (104.7, -40.0, W + 5.2)), (3.6, (104.8, -33.5, W + 2.6)), (4.6, (104.75, -30.5, W + 1.3)),
                          (6.4, (104.6, -28.4, W + 0.7))]))
        st.camera(at + breath * 0.03, look, 60)
    elif shot == BANK:
        at = V((103.05, -25.0, W + 0.50)).lerp(V((103.30, -25.4, W + 0.62)), soft)
        look = V((104.42, -27.8, W + key(t, [(BANK, 1.22), (8.7, 1.20), (10.2, 0.86)])))
        st.camera(at + breath * 0.012, look, 46)
        st.focus((head - at).length, 2.2)
    elif shot == HAND:
        at = V((106.15, -26.45, W + 0.40)).lerp(V((105.95, -26.55, W + 0.46)), soft)
        look = V((104.62, -27.32, W + key(t, [(HAND, 0.22), (11.6, 0.10), (12.9, 0.10), (14.6, 0.40)])))
        st.camera(at + breath * 0.006, look, 38)
        st.focus((DIP - at).length, 2.0)
    elif shot == FACE:
        at = V((103.25, -25.30, W + 0.95)).lerp(V((103.45, -25.45, W + 0.90)), soft)
        aim = V((104.47, -27.55, W + 0.92)).lerp(head, 0.55) + V((0, 0, -0.06 * ramp(t, 18.2, 19.2)))
        st.camera(at + breath * 0.008, aim, 42)
        st.focus((head - at).length, 1.8)
    elif shot == SELF:
        at = V((104.40, -25.75, W + 1.02)).lerp(V((104.42, -25.95, W + 0.95)), soft)
        st.camera(at + breath * 0.006, V((104.52, -27.5, W - 0.95)), 46 - 3 * soft, roll=180)
    elif shot == DOUBT:
        at = V((105.70, -25.25, W + 0.82)).lerp(V((105.55, -25.45, W + 0.86)), soft)
        st.camera(at + breath * 0.008, V((104.52, -27.55, W + 0.93)).lerp(head, 0.5), 38)
        st.focus((head - at).length, 1.8)
    elif shot == GHOST:
        at = V((105.10, -24.50, W + 0.50)).lerp(V((105.05, -24.75, W + 0.50)), soft)
        st.camera(at + breath * 0.006, V((104.70, -27.78, W - 1.14 - 0.08 * soft)), 44 - 3 * soft, roll=180)
    elif shot == BOTH:
        at = V((105.40, -24.40, W + 0.76)).lerp(V((105.30, -24.60, W + 0.74)), soft)
        st.camera(at + breath * 0.008, V((104.50, -27.6, W + 0.01)), 84 - 2 * soft)
    elif shot == TURN:
        at = V((104.95, -29.45, W + 1.55)).lerp(V((104.85, -29.25, W + 1.50)), soft)
        st.camera(at + breath * 0.02, V((104.45, -27.75, W + key(t, [(TURN, 0.85), (39.6, 1.35)]))), 56)
        st.focus((head - at).length, 2.2)
    elif shot == GAP:
        at = V((103.00, -25.90, W + 1.35)).lerp(V((103.10, -26.05, W + 1.33)), soft)
        st.camera(at + breath * 0.012, V((104.9, -29.3, W + 1.05)), 44 - 3 * soft)
        st.focus(key(t, [(GAP, 1.0), (GAP + 0.5, 1.0), (GAP + 1.4, (st.gap - at).length)]), 2.2)
    elif shot == BREATH:
        # z jeho pravé strany, mezi kmeny u mezery: hůl v levé ruce nepřekáží tváři, za ním tůň
        at = V((104.45, -29.30, W + 1.10)).lerp(V((104.50, -29.20, W + 1.08)), soft)
        st.camera(at + breath * 0.01, head.lerp(V((104.45, -27.55, W + 1.22)), 0.7), 46)
        st.focus((head - at).length, 1.8)
    else:
        # celek přes tůň; když učeň zmizí mezi stromy, pohled klesne na prázdnou hladinu
        down = ramp(t, 55.0, 57.0, "sine")
        at = V((104.30, -24.35, W + 1.75)).lerp(V((104.45, -24.75, W + 1.15)), ease(w, "sine"))
        st.camera(at + breath * 0.012, V((104.8, -28.4, W + 1.25)).lerp(V((104.68, -26.75, W + 0.0)), down), 58 - 8 * down)

"""U ohně – mezihra po porážce Archiváře (noční louka za řekou, kousek za hradbami Města Funkcí, region city).

Mistryně Ada s učněm necestuje: jen na tento večer za ním přijde k ohni. On jí ukáže své kouzlo, ona ho chce zopakovat a zpacká ho.
Role se vymění, po rozpačité tiché chvíli se oba rozesmějí. Ohniště je mezi nimi, sedí proti sobě (učeň na severu, Ada na jihu) a
kamera zůstává na východní straně jejich spojnice; za nimi svítí měsíc nad hradbami. Teplý oheň hraje proti studené noci.

   0,0–6,6   NOC NAD MĚSTEM: měsíc, řeka, lucerny na mostě; kamera klesá k jedinému ohni na louce.
   6,6–11,2  UČEŇ SÁM: kouká do ohně s hrnkem v ruce, druhý hrnek čeká u prázdného místa. Něco zaslechne a rozjasní se.
  11,2–16,6  PŘES UČNĚ: po cestě od mostu se blíží světlo hole – Ada. Učeň zamává.
  16,6–22,0  DVOJZÁBĚR PŘES OHEŇ: ukáže jí na místo naproti, Ada dosedne a oba na sebe kouknou.
  22,0–26,8  ADA přes učňovo rameno: pochvala za volné katalogy.
  26,8–34,2  UČEŇ přes Adino rameno: chvála ho přivede do rozpaků; na její výzvu otevře dlaň a nad ní se rozsvítí runa.
  34,2–38,6  RUNA zblízka, ostrost přejde na Adinu užaslou tvář.
  38,6–47,0  ADA to zkouší: přehnaná pečlivost, znak se kývá k nosu a ve 45,0 prskne. Zůstane kouř, saze a prázdná ruka.
  47,0–50,4  UČEŇ drží smích, ramena mu cukají.
  50,4–56,4  DVOJZÁBĚR SHORA: Ada se na něj podívá, vyprskne a smějí se oba; jiskry letí k měsíci.
  56,4–60,6  ADA se saze na nose zvedne hrnek: i mistryně se pořád učí.
  60,6–68,6  POZDĚ V NOCI: uhlíky, dva hrnky vedle sebe, oba spí; kamera stoupá k měsíci.

Stav (31. 12.): stilly všech záběrů prošly, pásy 10–49 s z rychlého náhledu prošly, --dry + lint bez skoků v obraze a bez
touch_miss (Adin hrnek: kámen blíž, hrnek uchem od ní, jedna ruka). Zbývající nálezy lintu jsou záměr: skok ruky a hlavy
v 0,0–0,2 s pod zatmívačkou, hlavy daleko u kraje v celku 2–6 s, hlava učně v popředí záběrů PŘES UČNĚ a CHVÁLA, Adin
klobouk u horního kraje v první vteřině detailu runy, hlavy mimo obraz při odjezdu kamery k měsíci. Místo: dva stromy sadu
stojící přímo u ohniště jsou vynechané (clear_flora), zbytek sadu zůstává. Nejslabší: hranatá hlava učně v popředí ve
11–17 s, kamera v 22–34 s stojí (jen dech), spánek v závěru vsedě u klády. Plný náhled zatím nebyl (renderuje hlavní agent),
stíny a světlo doladit až po schválení pohybu.
"""
from __future__ import annotations

import math

import bpy

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, pulse, ramp
from film.touch import Prop
from film.world import Location
from scenes._mezihry import ground_z
from scenes.boss_two_headed_wolf import Moon, direction, once

V = kit.Vector

META = {
    "id": "campfire_ada", "duration": 68.6, "order": 220,
    "title": {"cs": "U ohně", "en": "By the Fire"},
    "trigger": "boss_defeated:archivist",
    "locations": [("city", 152, 192, 60)],
    "captions": [
        (1.2, 5.6, "Později v noci, za Městem Funkcí.", "Later that night, outside the City of Functions."),
        (22.4, 26.7, "Katalogy jsou zase volné. To je tvoje zásluha.", "The catalogues are free again, thanks to you."),
        (28.6, 31.9, "Ukážeš mi své kouzlo?", "Will you show me your spell?"),
        (39.0, 42.2, "To přece zvládnu taky.", "Surely I can do that too."),
        (56.8, 60.5, "I mistryně se pořád učí.", "Even a master is still learning."),
    ],
    # noční hudba kraje Města Funkcí; dřívější amb_city je kulisa (ruch města), ne hudba
    "sound": {"music": {"file": "realm.ogg", "gain": 0.45, "fade_in": 1.2, "fade_out": 2.5}},
}

#: Začátky záběrů.
NIGHT, ALONE, COMING, SEATS, PRAISE, SHOW, RUNE, TRY, HOLD, LAUGH, TOAST, LATER = (
    0.0, 6.6, 11.2, 16.6, 22.0, 26.8, 34.2, 38.6, 47.0, 50.4, 56.4, 60.6)
SHOTS = (NIGHT, ALONE, COMING, SEATS, PRAISE, SHOW, RUNE, TRY, HOLD, LAUGH, TOAST, LATER)
GLOW_UP = 31.9                        # učňova runa se rozsvítí
WOBBLE = 42.3                         # Adina runa se objeví
POP = 45.0                            # a prskne
FIRE_XY = (168.0, -182.0)
EAST = V((1.0, 0.0, 0.0))


class PalmRune:
    """Runa z pixelů nad dlaní. steady 1 = klidná; čím míň, tím víc se kostky rozcházejí a znak se kýve."""

    CELL = 0.036

    def __init__(self, st) -> None:
        self.points = list(fx.rune(4))
        self.cloud = fx.Cloud(st, len(self.points), additive=True, name="rune")
        self.glow = fx.Glow(st, (0, 0, 0), "ice", 0.2, 0.0)
        self.lamp = st.lamp((0, 0, 0), "ice", 0.0, 0.08)
        self.lamp.data.use_shadow = False
        self.center = V((0, 0, 0))

    def show(self, st, t: float, center, show: float, steady: float = 1.0, color="ice", tilt: float = 0.0, lamp: float = 7.0,
             glow: float = 1.0) -> None:
        cloud = self.cloud
        cloud.size[:] = 0
        self.glow.power, self.lamp.data.energy = 0.0, 0.0
        if show <= 0.01:
            return
        right, up, _ = st.camera_axes()
        self.center = center = V(center) + V((0, 0, 0.012 * math.sin(t * 2.6)))
        loose = 1.0 - steady
        tone = kit.col(color)[:3] if isinstance(color, str) else color
        c, s = math.cos(tilt), math.sin(tilt)
        for n, (x, y) in enumerate(self.points):
            a, b = (x - 2) * self.CELL * show, (3 - y) * self.CELL * show
            a, b = a * c - b * s, a * s + b * c
            drift = V((noise(t * 5 + n * 3.1, 1), noise(t * 4.6 + n * 2.3, 2), noise(t * 5.3 + n * 1.7, 3))) * (0.030 * loose)
            cloud.pos[n] = tuple(center + right * a + up * b + drift)
            cloud.size[n] = self.CELL * 0.46 * show
            cloud.color[n] = (*tone, 1.25 * show * (0.55 + 0.45 * glow))
        self.glow.at, self.glow.size, self.glow.power, self.glow.color = center, 0.24 * show, 0.42 * show * glow, color
        self.lamp.location = center
        self.lamp.data.energy, self.lamp.data.color = lamp * show, tone


def cup(st, color: str):
    """Hrnek s počátkem uprostřed, aby ho ruka i kámen držely za skutečné rozměry."""
    root = bpy.data.objects.new("hrnek", None)
    st.scene.collection.objects.link(root)
    for size, at, tone in (((0.12, 0.12, 0.135), (0, 0, -0.0675), color), ((0.095, 0.095, 0.006), (0, 0, 0.064), "umber"),
                           ((0.03, 0.025, 0.08), (0.072, 0, -0.035), color)):
        part = st.box(size, at, tone)
        part.parent = root
    return root


def hide(root, hidden: bool) -> None:
    for part in root.children:
        part.hide_render = hidden


def clear_flora(place, spots, radius: float = 0.8) -> None:
    """Odstraní instance stromů a keřů do radius metrů od zadaných bodů (sad má strom hned u ohniště)."""
    for key, obj in place.flora.objects.items():
        mesh = obj.data
        scale = mesh.attributes.get("scale")
        if scale is None:
            continue
        for i, vert in enumerate(mesh.vertices):
            if any((vert.co.xy - V(spot).xy).length < radius for spot in spots):
                scale.data[i].vector = (0.0, 0.0, 0.0)


def lay_staff(st, actor, at, way):
    """Odložená hůl téže postavy: leží na místě at, drahokam míří směrem way."""
    root = bpy.data.objects.new("hul", None)
    st.scene.collection.objects.link(root)
    root.matrix_world = actor._staff_matrix(V(at), V(way).normalized(), V((0, 0, 1)))
    for part in actor.staff.children:
        copy = part.copy()
        copy.parent = root
        copy.hide_render = False
        st.scene.collection.objects.link(copy)
    return root


def build(st: kit.Stage) -> None:
    st.place = c = Location(st, "city", (152, 192), 60, lamps=False)

    def spot(x: float, y: float, up: float = 0.0):
        return V((x, y, ground_z(st, c, x, y) + up))
    st.fire_at = F = spot(*FIRE_XY)
    clear_flora(c, [(168.5, -180.5), (168.5, -184.5)])      # dva stromy sadu přímo za učněm a za Adou; ostatní sad zůstává

    def near(x: float, y: float, up: float = 0.0):
        return spot(F.x + x, F.y + y, up)
    st.hero_at, st.ada_at = near(-0.24, 1.20), near(-0.24, -1.20)
    st.hero_seat, st.ada_seat = near(-0.30, 1.42, 0.30), near(-0.30, -1.42, 0.30)
    route = [spot(163.2, -193.0), spot(162.3, -189.2), spot(163.9, -185.6), spot(165.6, -183.9), spot(166.55, -183.05), st.ada_at]   # od mostu, kolem konce klády

    # ---- tábor: klády, kameny s hrnky, ranec
    for k, (seat, turn) in enumerate(((st.hero_seat, 8), (st.ada_seat, -8))):
        log = st.add("klada", vfx.log_mesh(f"klada_{k}", 1.15, 0.165), st.toon)
        log.location, log.rotation_euler = seat - V((0, 0, 0.155)), (0, 0, math.radians(turn))
    st.stones = [near(-0.58, 1.06), near(-0.58, -1.06), near(0.98, 0.02)]   # u pravé ruky učně a levé ruky Ady (na dosah vsedě)
    for k, at in enumerate(st.stones):
        st.box((0.36, 0.30, 0.13), at, ("slate", "slate", "ash")[k], rot=(12, -20, 8)[k])
    st.box((0.36, 0.26, 0.28), near(-1.15, 1.35), "tan", rot=20)
    st.box((0.38, 0.28, 0.07), near(-1.15, 1.35, 0.27), "umber", rot=20)

    # ---- noc: měsíc nad hradbami, lucerny na mostě a pochodně u brány (mapa tu světla nemá)
    st.moon = Moon(st, 188.0, 15.0, 5.5)
    for name, azimuth, far, size in (("far_hills_0", 150, 135, 1.6), ("far_hills_1", 185, 150, 1.8), ("far_hills_0", 220, 140, 1.7),
                                     ("far_hills_1", 255, 135, 1.6), ("far_hills_0", 100, 130, 1.5), ("far_hills_1", 60, 130, 1.5)):
        st.model(name, F + V((0, 0, -1.5)) + direction(azimuth, 0) * far, azimuth + 90, size)
    st.lamps = []
    for x, y, post in ((156.94, -197.15, True), (155.74, -192.71, True), (145.26, -200.29, True), (144.06, -195.85, True),
                       (135.4, -195.0, False), (135.4, -198.0, False)):
        at = spot(x, y)
        if post:
            st.model("lantern_post", at)
        at = at + V((0, 0, 1.9 if post else 2.3))
        st.lamps.append((st.lamp(at, "amber", 120.0, 0.3), fx.Glow(st, at, "amber", 0.8, 0.5), len(st.lamps)))
    c.flora.sway(0.6, F, 40.0)
    if c.grass is not None:
        nature.GrassWind(st, c.grass, strength=0.6)
    st.flies = vfx.Motes(st, F + V((-3.0, 0, 1.0)), (14, 14, 1.8), 46, "fireflies", seed=4)

    # ---- oheň: plamen pod linií loktů, vítr odnáší kouř od kamery k městu
    st.fire = vfx.Fire(st, F, 0.62, "campfire", power=1.5, wind=(-0.55, 0.1, 0.0), seed=5)
    st.bed = st.box((0.30, 0.30, 0.05), F + V((0, 0, 0.02)), "orange", lit=False)
    st.coals = st.lamp(F + V((0.25, 0, 0.35)), "orange", 0.0, 0.25)

    # ---- postavy dřív než hrnky: figurka se musí tiknout před předmětem, který drží
    st.hero, st.ada = Actor(st, "hero", seed=3), Actor(st, "ada", seed=9)
    st.hero.has_staff = False                      # jeho hůl leží u klády (lay_staff), v ruce ji nemá celý film

    # ---- hrnky
    st.cup_hero, st.cup_ada = cup(st, "cream"), cup(st, "teal")      # Adin hrnek tmavý, ať je v dlani vidět (peach = barva kůže)
    st.cup_hero.location, st.cup_ada.location = st.stones[0] + V((0, 0, 0.20)), st.stones[1] + V((0, 0, 0.20))
    st.cup_ada.rotation_euler = (0, 0, math.pi)          # uchem od Ady: ruka bere hrnek za bok u sebe, ne za vzdálený
    size = (0.10, 0.10, 0.135)                 # úchop o chlup užší než hrnek: drobnost do jedné dlaně, ne deska do obou rukou
    st.mug, st.mug2 = Prop(st, st.cup_hero, size=size, name="hrnek"), Prop(st, st.cup_ada, size=size, name="hrnek2")
    st.pair = [cup(st, "cream"), cup(st, "teal")]
    for one, (dx, dy, turn) in zip(st.pair, ((-0.02, 0.085, 40), (0.03, -0.075, -30))):
        one.location, one.rotation_euler.z = st.stones[2] + V((dx, dy, 0.1975)), math.radians(turn)

    act(st, route)

    st.rune = PalmRune(st)
    st.gem = fx.Glow(st, (0, 0, 0), "ice", 0.32, 0.0)
    st.gem_lamp = st.lamp((0, 0, 0), "ice", 0.0, 0.1)
    st.spit = vfx.Sparks(st, gravity=-3.0, count=160, seed=8)
    st.puff = fx.Soft(st, 60, "puff", "lit", size=[(0, 0.5), (0.3, 1.0), (1, 1.9)], alpha=[(0, 0), (0.08, 0.85), (0.5, 0.5), (1, 0)],
                      colors=[(0, (0.16, 0.15, 0.17)), (1, (0.42, 0.42, 0.46))], buoyancy=0.35, drag=2.2, spin=20, near=0.2, max_screen=0.4,
                      wind=(-0.5, -0.15, 0.0), seed=9, name="kour_kouzla")
    st.rising = vfx.Sparks(st, gravity=0.5, count=200, seed=12)


def act(st, route) -> None:
    """Hra obou postav na celý film."""
    F = st.fire_at
    hero, ada = st.hero, st.ada
    south = math.degrees(math.atan2(-2.4, 0.40))              # tělem k sobě, jen o chlup otevření ke kameře
    north = -south
    hero_eye, ada_eye = hero.head_world, ada.head_world
    embers = F + V((0, 0, 0.25))

    # ---- učeň
    hero.do(0.0, "place", tuple(st.hero_at), south)
    hero.do(0.0, "pose", lean=7, nod=-0.12, blend=0.5)
    hero.do(0.0, "sit", seat=st.hero_seat, length=0.1)
    st.mug.at(0.0, lambda: st.mug.take(hero, "b"))                                   # pravá ruka = od kamery odvrácená strana
    hero.do(0.0, "watch", embers)
    hero.do(ALONE, "expression", eyes="half", mouth="neutral", brows=(0.2, -0.8))
    hero.do(ALONE + 1.0, "pose", staff=None, lean=11, nod=-0.2, shrug=0.0, blend=0.9)
    hero.do(ALONE + 1.9, "watch", st.stones[1] + V((0, 0, 0.2)))
    hero.do(ALONE + 2.3, "pose", lean=9, nod=-0.1, head=-6, blend=0.8)              # prázdné místo s druhým hrnkem
    hero.do(ALONE + 3.1, "watch", ada_eye)
    hero.do(ALONE + 3.15, "expression", eyes="wide", brows=(1.6, 0), mouth="o")
    hero.do(ALONE + 3.3, "pose", staff=None, lean=-2, nod=0.05, blend=0.4)
    hero.do(ALONE + 3.9, "expression", eyes="open", brows=(1.0, 0), mouth="smile")
    hero.do(COMING + 0.9, "wave", length=2.6)
    hero.do(SEATS + 0.6, "pose", arm_a=(44, 24, 14), hand_a="open", wrist_a=(-10, 60), lean=5, blend=0.45, length=1.9)     # sedni si
    hero.do(SEATS + 2.6, "put_down", st.stones[0] + V((0, 0, 0.1975)))
    hero.do(SEATS + 4.4, "nod")
    hero.do(PRAISE + 0.2, "listen", ada, beats=[1.4, 3.1])
    hero.do(SHOW + 0.25, "expression", eyes="happy", mouth="smile", brows=(1.0, -1.0))
    hero.do(SHOW + 0.2, "pose", staff=None, lean=2, nod=-0.22, head=9, shrug=0.45, turn=0.10, blend=0.45)   # rozpaky z chvály
    hero.do(SHOW + 1.6, "pose", staff=None, lean=4, blend=0.5)
    hero.do(SHOW + 1.6, "expression", eyes="open", mouth="smile", brows=(0.6, 0))
    hero.do(SHOW + 3.0, "nod")
    palm = lambda: st.hero_palm
    hero.do(GLOW_UP - 1.2, "reach", palm, hand="a", length=TRY + 0.6 - (GLOW_UP - 1.2), attack=0.8, release=0.7, shape="open", look=False)
    hero.do(GLOW_UP - 1.2, "pose", staff=None, lean=8, wrist_a=(-10, 75), blend=0.6, length=TRY + 0.6 - (GLOW_UP - 1.2))
    hero.do(GLOW_UP - 0.7, "watch", lambda: st.hero_palm + V((0, 0, 0.22)))
    hero.do(GLOW_UP + 1.3, "watch", ada_eye)
    hero.do(GLOW_UP + 1.3, "expression", eyes="open", mouth="smile", brows=(1.8, 0))
    hero.do(TRY + 0.8, "watch", lambda: st.ada_palm + V((0, 0, 0.2)))
    hero.do(POP + 0.05, "gasp", length=1.4)
    hero.do(HOLD - 0.3, "watch", ada_eye)
    hero.do(HOLD - 0.1, "expression", eyes="wide", mouth="neutral", brows=(1.8, -0.6))
    hero.do(HOLD + 0.1, "pose", staff=None, lean=3, shrug=0.75, head=-5, blend=0.4)
    hero.do(HOLD + 1.5, "expression", eyes="happy", mouth="neutral", brows=(1.6, -1.0))
    hero.do(LAUGH + 0.9, "pose", staff=None, lean=2, blend=0.4)
    hero.do(LAUGH + 1.5, "laugh", length=4.0)
    hero.do(LAUGH + 5.3, "expression", eyes="happy", mouth="smile", brows=(0.6, 0))

    # ---- Ada
    ada.do(0.0, "place", tuple(route[0]), 45)
    ada.do(ALONE - 0.2, "walk_to", [tuple(p) for p in route[1:]], speed=1.02, then=north)
    ada.do(0.0, "expression", mouth="smile", brows=(0.6, 0))
    ada.do(0.0, "watch", hero_eye)
    ada.do(COMING + 3.0, "nod")
    ada.do(SEATS + 2.3, "sit", seat=st.ada_seat, length=1.7)
    ada.do(SEATS + 4.1, "expression", eyes="closed", mouth="smile", brows=(0.8, -0.5), length=0.6)     # konečně sedím
    ada.do(PRAISE, "place", tuple(st.ada_at), north)
    ada.do(PRAISE, "sit", seat=st.ada_seat, length=0.1)
    ada.do(PRAISE, "pose", staff=None, lean=4, blend=0.5)
    ada.do(PRAISE, "expression", mouth="smile", brows=(0.5, 0))
    ada.do(PRAISE + 0.5, "talk", length=3.9)
    ada.do(SHOW + 1.8, "talk", length=1.9)
    ada.do(SHOW + 3.9, "pose", staff=None, lean=9, blend=0.6)
    ada.do(GLOW_UP - 0.4, "watch", lambda: st.hero_palm + V((0, 0, 0.22)))
    ada.do(GLOW_UP + 0.2, "expression", eyes="wide", mouth="o", brows=(2.4, 0))
    ada.do(RUNE + 0.8, "pose", staff=None, lean=13, blend=1.2)                            # nakloní se blíž k runě
    ada.do(RUNE + 2.7, "expression", eyes="open", mouth="smile", brows=(1.6, 0))
    ada.do(RUNE + 3.1, "watch", hero_eye)
    ada.do(TRY + 0.4, "talk", length=2.2, manner="still")
    ada.do(TRY + 0.2, "pose", staff=None, lean=-3, nod=0.08, blend=0.5)
    own = lambda: st.ada_palm
    ada.do(TRY + 1.9, "reach", own, hand="b", length=POP + 0.35 - (TRY + 1.9), attack=0.9, release=0.3, shape="open", look=False)
    ada.do(TRY + 2.4, "watch", lambda: st.ada_palm + V((0, 0, 0.2)))
    ada.do(TRY + 2.4, "pose", staff=None, lean=9, wrist_b=(-10, 75), shrug=0.3, blend=0.6)
    ada.do(TRY + 2.6, "expression", eyes="half", mouth="frown", brows=(-0.6, 1.6))
    ada.do(WOBBLE - 0.3, "pose", staff=None, lean=12, nod=-0.14, wrist_b=(-10, 75), shrug=0.35, blend=0.8)
    ada.do(WOBBLE + 1.3, "expression", eyes="wide", mouth="o", brows=(1.4, -0.8))
    ada.do(WOBBLE + 1.3, "pose", staff=None, lean=0, wrist_b=(-10, 75), shrug=0.5, blend=0.7)
    ada.do(POP, "gasp", length=1.3, delay=0.0)
    ada.do(POP + 0.02, "expression", eyes="closed", mouth="o", brows=(2.0, -1.0))
    ada.do(POP + 0.7, "expression", eyes="wide", mouth="neutral", brows=(1.6, -0.6))
    ada.do(POP + 1.1, "reach", own, hand="b", length=3.4, attack=0.5, release=0.6, shape="open", look=False)      # prázdná ruka
    ada.do(POP + 1.1, "pose", staff=None, lean=5, wrist_b=(-10, 75), blend=0.5)
    ada.do(POP + 1.0, "watch", own)
    ada.do(LAUGH + 0.35, "watch", hero_eye)
    ada.do(LAUGH + 0.35, "pose", staff=None, lean=2, blend=0.5)
    ada.do(LAUGH + 0.7, "expression", eyes="happy", mouth="smile", brows=(1.0, -0.6))
    ada.do(LAUGH + 1.1, "laugh", length=4.2)
    ada.do(TOAST - 0.4, "expression", eyes="open", mouth="smile", brows=(0.8, -0.4))
    ada.do(LAUGH + 4.4, "reach", st.mug2, hand="a", grab=True, length=1.8, attack=0.75, release=0.4)      # levou si sáhne pro hrnek
    ada.do(TOAST + 0.4, "talk", length=2.9, manner="still")
    ada.do(TOAST + 3.4, "expression", eyes="happy", mouth="smile", brows=(1.0, -0.4))

    # ---- pozdě v noci: sesuli se před klády a spí
    for one, at, seat, face, tip in ((hero, st.hero_at, st.hero_seat, south, 14), (ada, st.ada_at, st.ada_seat, north, 11)):
        back = V((seat.x - at.x, seat.y - at.y, 0)).normalized()
        one.do(LATER, "place", tuple(at - back * 0.16), face)
        one.do(LATER, "sit", seat=at - V((0, 0, at.z - st.fire_at.z)) + back * 0.0 + V((0, 0, 0.09)), length=0.1)
        one.do(LATER, "watch")
        one.do(LATER, "expression", eyes="closed", mouth="neutral")
        one.do(LATER, "pose", staff=None, lean=-9, nod=-0.55, head=tip, turn=0.25 if one is hero else -0.25, alive=0.6, open=0.0, blend=0.5)

    # odložené hole, saze na nose
    st.sticks = [lay_staff(st, hero, st.hero_seat + V((-0.2, 0.30, -0.22)), (1.0, 0.12, 0.10)),
                 lay_staff(st, ada, st.ada_seat + V((-0.2, -0.32, -0.22)), (1.0, -0.12, 0.10))]
    depth = ada.dims["head"][1] * 0.5
    st.soot = []
    for x, z, w, h in ((-1.0, 9.5, 7.0, 4.0), (-10.0, 8.0, 5.0, 3.0), (8.5, 12.0, 4.0, 2.6)):
        mark = st.box((w, 0.5, h), (x, -depth - 0.15, z), "dusk")
        mark.parent, mark.visible_shadow = ada.head, False
        st.soot.append(mark)


def frame(st: kit.Stage, t: float) -> None:
    hero, ada, F = st.hero, st.ada, st.fire_at
    later = t >= LATER
    st.hero_palm = st.hero_at + V((0.30, -0.36, 0.60))
    st.ada_palm = st.ada_at + V((0.30, 0.36, 0.60))
    light(st, t)
    shoot(st, t)

    # ---- kouzla (natáčejí se ke kameře, proto až po ní)
    if t < TRY + 1.0:
        st.rune.show(st, t, st.hero_palm + V((0, 0, 0.24)), key(t, [(GLOW_UP, 0), (GLOW_UP + 0.7, 1.0, "back"), (TRY, 1.0), (TRY + 0.7, 0)]))
    else:
        w = clamp((t - WOBBLE) / (POP - WOBBLE))
        nose = ada.head_world() + V((0.03, 0.30, -0.02))
        at = (st.ada_palm + V((0, 0, 0.24))).lerp(nose, ramp(t, WOBBLE + 1.0, POP - 0.1, "sine") * 0.62)
        at += V((0.03 * math.sin(t * 5.0), 0.02 * math.sin(t * 4.1), 0.02 * math.sin(t * 6.0))) * w
        grown = key(t, [(WOBBLE, 0), (WOBBLE + 0.6, 0.85, "back"), (POP - 0.35, 0.95), (POP - 0.02, 1.35, "in"), (POP + 0.01, 0.0)])
        tone = key(t, [(WOBBLE, kit.col("ice")[:3]), (WOBBLE + 1.0, kit.col("ice")[:3]), (WOBBLE + 1.9, kit.col("amber")[:3]), (POP, kit.col("orange")[:3])])
        st.rune.show(st, t, at, grown, 1.0 - 0.85 * w, tuple(tone) if grown > 0.01 else "ice", 0.35 * math.sin(t * 3.4) * w, lamp=1.0, glow=0.3)
    if once(st, "prsk", t, POP):
        at = st.rune.center
        st.spit.burst(at, 46, speed=1.5, up=0.6, size=0.012, life=0.7)
        st.puff.emit(26, tuple(at), speed=0.55, size=0.075, life=2.0, jitter=0.03)
    for mark in st.soot:
        mark.hide_render = not POP + 0.05 <= t < LATER
    # světlo na Adině holi ji vede tmou
    lantern = 1.0 - ramp(t, SEATS + 3.4, SEATS + 4.8)
    st.gem.at, st.gem.power = ada.staff_top(), (0.75 * lantern if t < PRAISE else 0.0)
    st.gem_lamp.location, st.gem_lamp.data.energy = ada.staff_top() + V((0, 0, 0.15)), (26.0 * lantern if t < PRAISE else 0.0)
    hide(st.sticks[1], t < PRAISE)

    # ---- oheň: k smíchu vyletí jiskry, pozdě v noci zbývají uhlíky
    st.fire.strength = 0.10 if later else 1.0
    st.bed.hide_render = not later
    st.coals.data.energy = 20.0 + 3.0 * noise(t * 1.6, 8) if later else 0.0
    if LAUGH + 1.6 < t < TOAST and st.pulse(5):
        st.rising.burst(F + V((0, 0, 0.5)), 3, speed=0.35, up=1.3, size=0.011, life=2.6)
    for lamp, glow, i in st.lamps:
        k = 0.92 + 0.08 * noise(t * 2.2 + i, i)
        lamp.data.energy, glow.power = 120.0 * k * (0.7 if later else 1.0), 0.45 * k

    for cup_, shown in ((st.cup_hero, not later), (st.cup_ada, not later), (st.pair[0], later), (st.pair[1], later)):
        hide(cup_, not shown)
    dark = max(1 - ramp(t, 0.0, 1.4, "sine"), ramp(t, LATER - 0.55, LATER - 0.05) if not later else 1 - ramp(t, LATER, LATER + 0.9),
               ramp(t, 67.0, 68.4, "sine"))
    st.fade(dark)


#: Světlo záběru: slunce = měsíc (azimut, výška, barva, síla, zisk), stín, obrys, obloha, mlha, ladění, postavy (klíč, obrys, výplň).
WARM = dict(sun=(188, 30, (0.60, 0.76, 1.0), 1.25, 0.34), shade=(0.050, 0.066, 0.135), rim=(200, 24, "ice", 0.5),
            sky=((0.13, 0.17, 0.29), (0.045, 0.075, 0.16), (0.012, 0.022, 0.07)), fog=(0.78, 12.0, 95.0, (0.055, 0.080, 0.150)),
            grade=(0.98, 0.99, 1.02), moon=(188.0, 15.0, 5.5), figure=(1.0, 0.9, 0.9), mood="firelit")
COLD = {**WARM, "shade": (0.050, 0.070, 0.150), "grade": (0.86, 0.93, 1.05), "sun": (188, 34, (0.60, 0.78, 1.0), 1.3, 0.42), "mood": "moonlit",
        "figure": (1.3, 1.2, 1.4)}
LOOK = {NIGHT: {**WARM, "moon": (203.0, 13.0, 5.5)}, COMING: {**WARM, "moon": (226.0, 14.0, 5.0)}, LAUGH: {**WARM, "moon": (184.0, 11.0, 6.5)},
        LATER: {**COLD, "moon": (184.0, 19.0, 7.5)}}


def curve(t: float, points) -> kit.Vector:
    """Dráha kamery z bodů ve světě (path() počítá s n-ticemi, ne s vektory)."""
    return V(path(t, [(when, tuple(at)) for when, at in points]))


def shot_of(t: float) -> float:
    return max(start for start in SHOTS if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    if getattr(st, "lit", None) == shot:
        return
    st.lit, look = shot, LOOK.get(shot, WARM)
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(mood=look["mood"], **dict(zip(("key", "rim", "fill"), look["figure"])))
    *way, st.moon.radius = look["moon"]
    st.moon.way = direction(*way)
    st.contrast(0.004, 0.80)
    st.painted_clouds(0.35)


def shoot(st, t: float) -> None:
    hero, ada, F = st.hero, st.ada, st.fire_at
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    end = min([s for s in SHOTS if s > shot] + [META["duration"]])
    w = ease((t - shot) / (end - shot), "sine")
    H, A = st.hero_at + V((0, 0, 0.98)), st.ada_at + V((0, 0, 0.98))        # hlavy vsedě
    st.focus(None)
    if shot == NIGHT:
        at = curve(t, [(0.0, F + V((13.0, 9.0, 7.5))), (3.4, F + V((9.2, 6.4, 4.6))), (ALONE, F + V((5.6, 3.6, 1.7)))])
        look = curve(t, [(0.0, F + V((-20.0, -6.0, 8.5))), (3.0, F + V((-5.0, -1.6, 1.4))), (ALONE, F + V((-1.2, 0.1, 0.75)))])
        st.camera(at + breath * 0.02, look, 50)
    elif shot == ALONE:
        at = F + V((1.25 - 0.20 * w, -0.75 + 0.15 * w, 0.92))
        st.camera(at + breath * 0.01, H + V((0.10, 0, -0.14)), 42 - 4 * w)
        st.focus((H - at).length, 2.4)
    elif shot == COMING:
        at = st.hero_at + V((1.35 - 0.25 * w, 1.25 - 0.10 * w, 1.42 - 0.08 * w))
        goal = ada.head_world().lerp(H, 0.30)
        st.camera(at + breath * 0.012, V((goal.x, goal.y, F.z + 0.92)), 50)
    elif shot == SEATS:
        at = F + V((4.5 - 0.5 * w, 0.55 - 0.35 * w, 1.05 - 0.05 * w))
        st.camera(at + breath * 0.012, F + V((-0.2, -0.12 * (1 - w), 0.80)), 48 - 3 * w)
    elif shot == PRAISE:
        at = H + V((0.72 - 0.06 * w, 0.62, 0.20))
        st.camera(at + breath * 0.008, A + V((0.12, 0, -0.10)), 38 - 3 * w)
        st.focus((A - at).length, 2.2)
    elif shot == SHOW:
        at = A + V((0.78 - 0.08 * w, -0.62 + 0.10 * w, 0.18 - 0.04 * w))
        st.camera(at + breath * 0.008, H + V((0.16, 0, -0.14)), 40 - 4 * w)
        st.focus((H - at).length, 2.2)
    elif shot == RUNE:
        rune = st.hero_palm + V((0, 0, 0.24))                     # od severovýchodu nad učňovým ramenem: runa s rukou, pak náklon k Adě
        at = rune + V((0.84 - 0.06 * w, 1.24 - 0.08 * w, 0.36))
        st.camera(at + breath * 0.006, (rune + V((0, 0, -0.08))).lerp(A + V((0, 0, -0.12)), 0.34 + 0.54 * w), 46)
        st.focus(key(t, [(RUNE + 1.5, (rune - at).length), (RUNE + 3.0, (A - at).length)]), 2.8)
    elif shot == TRY:
        at = F + V((1.35 - 0.2 * w, 0.5 - 0.2 * w, 1.0))
        st.camera(at + breath * 0.008, A + V((0.10, 0.06, 0.0)), 46 - 3 * w)
        st.focus((A - at).length, 2.8)
    elif shot == HOLD:
        at = H + V((1.40, -1.58, 0.04)) - V((0.10, -0.12, 0)) * w
        st.camera(at + breath * 0.006, H + V((0.02, 0, -0.02)), 46 - 3 * w)
        st.focus((H - at).length, 2.2)
    elif shot == LAUGH:
        at = F + V((3.2 + 0.5 * w, -0.3 + 0.5 * w, 1.5 + 0.3 * w))
        st.camera(at + breath * 0.012, F + V((-0.3, 0, 0.88 + 0.12 * w)), 52)
    elif shot == TOAST:
        at = A + V((2.25, 2.55, -0.02)) + V((-0.12, -0.14, 0.0)) * w          # zpod krempy, aby klobouk nezakryl tvář; oheň vlevo před ní
        st.camera(at + breath * 0.006, A + V((0.05, 0, -0.22)), 40 - 2 * w)
        st.focus((A - at).length, 2.2)
    else:
        up = ramp(t, 63.4, 68.6, "sine")
        at = (F + V((2.9, 0.10, 0.95))).lerp(F + V((3.8, 0.15, 1.9)), up)
        look = (F + V((-0.2, 0, 0.42))).lerp(F + V((-3.0, 0.1, 2.35)), up)
        st.camera(at + breath * 0.008, look, 54)

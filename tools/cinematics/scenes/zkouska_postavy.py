"""Zkušební film sochaných postav (people_sculpt.py, film/people.py): hrdina, Ada a dítě za 18 s. Do hry nejde.

0–4 chůze a mávnutí hrdiny · 4–7 příchod a mávání dítěte · 7–11,5 rozhovor hrdiny s Adou · 11,5–13,3 leknutí · 13,3–18 kouzlo a jásot.
Pohyb je z loutky (stejné akce jako `zkouska_pohyb`), nové je jen tělo. Kontroluje se ohyb kloubů, látka a výraz.

Proměnná prostředí POSTAVY přepne scénu na kontrolní režimy bez arény (rovná zem); listy skládá people_gallery.py:
  POSTAVY=<jméno>       jedna postava; POSTAVY_CAM = turn (obhlídka) | poses (pózy) | mimika (výrazy zblízka)
  POSTAVY=srovnani      hrdina z kvádrů, sochaný hrdina a vlk vedle sebe ve stejném světle
  POSTAVY=obsazeni      všech dvanáct postav v řadě, stejné měřítko a světlo (herní sprity pod ně skládá galerie)
  POSTAVY=dav           obyvatelé v pozadí: vesničan a měšťanka v podobách podle seedu
CINE_BODY=blocks natočí film s kvádrovými těly (srovnání doby renderu).
"""
import math
import os

from film import fx, kit
from film.motion import CAST_PEAK
from film.puppet import Actor
from film.timeline import clamp, ramp, spline

META = {"id": "zkouska_postavy", "duration": 18.0, "internal": True, "locations": ["boss_r1"],
        "sound": {"ambience": [(0.0, 18.0, "room_arena", 1.0), (0.0, 18.0, "wind", 0.35)], "reverb": "arena",
                  "music": [{"file": "workshop.ogg", "at": 0.0, "from": 0.0, "gain": -2.5, "fade_in": 0.6, "fade_out": 2.0}]}}
V = kit.Vector
MODE, CAM = os.environ.get("POSTAVY", ""), os.environ.get("POSTAVY_CAM", "turn")
BODY = os.environ.get("CINE_BODY", "sculpt")
SCALE = {"child": 0.6}
#: Pořadí v řadě obsazení a rozestup v metrech; galerie podle něj skládá sprity.
LINE = ("child", "hero", "ada", "npc_elder", "npc_teacher", "npc_baker", "npc_smith", "npc_merchant", "npc_guard", "npc_villager", "town_woman", "town_sailor")
GAP = 1.32
#: Dav: (kdo, seed, místo, natočení, velikost).
CROWD = (("npc_villager", 41, (-3.55, 0.55), -76, 1.0), ("town_woman", 40, (-2.1, 0.75), -70, 1.0), ("npc_villager", 42, (-0.75, 0.6), -98, 1.05),
         ("npc_villager", 43, (0.6, 0.8), -84, 0.98), ("town_woman", 41, (1.95, 0.6), -112, 0.97), ("npc_villager", 44, (3.4, 0.7), -104, 1.02),
         ("town_woman", 43, (-2.75, -0.95), -72, 1.02), ("npc_villager", 45, (-1.4, -1.0), -62, 0.97), ("town_woman", 42, (-0.1, -0.95), -112, 0.99),
         ("npc_villager", 46, (1.25, -1.0), -100, 1.0), ("town_woman", 44, (2.6, -0.95), -108, 1.0))
if MODE:
    META.update(duration=30.0, locations=[])

G = 0.05
WISP = V((12.1, -12.6, G + 1.2))
T_POP, T_CAST = 11.9, 14.0
T_BOLT = T_CAST + 1.8 * CAST_PEAK
BOLT_FLY = 0.26

#: (od, do, kamera na začátku, na konci, cíl na začátku, na konci, zorný úhel)
SHOTS = (
    (0, 4.0, (11.5, -15.6, 1.25), (11.3, -15.3, 1.2), (8.5, -10.7, 0.92), (9.75, -11.5, 0.98), 43),
    (4.0, 7.0, (9.5, -15.2, 0.8), (9.35, -14.9, 0.76), (8.7, -11.0, 0.5), (8.98, -11.5, 0.52), 34),
    (7.0, 9.3, (11.5, -14.6, 1.25), (11.6, -14.5, 1.24), (10.35, -10.4, 1.1), (10.32, -10.4, 1.1), 40),
    (9.3, 11.5, (9.3, -14.6, 1.28), (9.2, -14.5, 1.28), (10.42, -10.4, 1.1), (10.45, -10.4, 1.1), 40),
    (11.5, 13.3, (10.6, -15.2, 1.15), (10.5, -14.9, 1.13), (9.25, -10.7, 0.98), (9.25, -10.7, 0.98), 41),
    (13.3, 18, (11.3, -17.4, 1.5), (11.5, -17.1, 1.4), (10.35, -10.8, 0.9), (10.3, -10.8, 0.9), 36),
)

POSES = (("open", 2.6), ("point", 5.6), ("cast", 8.0 + 1.8 * CAST_PEAK), ("walk", 11.3), ("sit", 15.0), ("kneel", 18.5), ("gasp", 20.75), ("cheer", 23.6))
FACES = ({}, {"mouth": "smile", "brows": (1.0, 0)}, {"eyes": "happy", "mouth": "grin", "brows": (2.0, 0)}, {"eyes": "closed"},
         {"eyes": "half", "brows": (-0.5, 0)}, {"eyes": "wide", "mouth": "o", "brows": (2.5, -2.0)},
         {"eyes": "sad", "mouth": "frown", "brows": (0.5, -3.5)}, {"mouth": "frown", "brows": (-1.0, 3.5)},
         {"jaw": 0.35}, {"jaw": 0.7}, {"jaw": 1.0, "mouth": "smile"}, {"mouth": "open", "brows": (1.5, 0)})
#: O kolik postava s kloboukem, čepicí nebo holí přesahuje hlavu (odstup kamery při obhlídce).
TALL = {"hero": 1.12, "ada": 1.22, "npc_elder": 1.12, "npc_teacher": 1.24, "npc_baker": 1.12, "npc_guard": 1.16, "npc_merchant": 1.04, "town_sailor": 1.04}


# ================================================================================================ kontrolní režimy
def build_bench(st: kit.Stage) -> None:
    st.ground(size=120.0, cells=40, color=lambda x, y: "slate" if (int(x // 3) + int(y // 3)) % 2 else "dusk")
    st.sun(azimuth=-55.0, height=48.0, color="cream", power=1.0)
    st.sky("ash", "mist")
    if MODE != "obsazeni":                                         # řadu snímá kamera z dálky, mlha by ji vybělila
        st.fog(0.5, 25.0, 90.0, "ash")
    st.rimlight(130, 30, "ice", .8)
    if MODE == "srovnani":
        from film.creature import Creature
        st.wolf = Creature(st, "two_headed_wolf", seed=4).at((2.9, 0.9, 0), facing=-125)
        st.pair = [Actor(st, "hero", seed=5, body=body).at((x, -0.9, 0), -72) for body, x in (("blocks", -1.9), ("sculpt", -0.75))]
        return
    if MODE == "obsazeni":
        st.scene.render.resolution_x = round(st.scene.render.resolution_y * 5.2)
        st.line = [Actor(st, name, SCALE.get(name, 1.0), seed=5+i, body=BODY).at(((i - (len(LINE) - 1) / 2) * GAP, 0, 0), -82) for i, name in enumerate(LINE)]
        return
    if MODE == "dav":
        st.line = [Actor(st, name, size, seed=seed, body=BODY).at((*spot, 0), facing) for name, seed, spot, facing, size in CROWD]
        for i, one in enumerate(st.line):
            one.do(0.2, "expression", mouth=("smile", "neutral", "grin")[i % 3], brows=(0.4 * (i % 4), 0))
        st.line[1].do(0.4, "talk", length=4.0)
        st.line[7].do(0.4, "wave", length=4.0)
        st.line[8].do(0.4, "watch", st.line[9])
        st.line[9].do(0.4, "talk", length=4.0)
        return
    st.scene.render.resolution_x = round(st.scene.render.resolution_y * 4 / 3)
    st.actor = actor = Actor(st, MODE, SCALE.get(MODE, 1.0), seed=5, body=BODY)
    actor.at((0, 0, 0), -90)
    if CAM == "poses":
        actor.do(1.0, "pose", length=2.4, arm_b=(62, 24, 28), open=1.0)
        actor.do(4.2, "point", V((-3.0, -3.0, 1.3 * actor.size)), length=2.4)
        actor.do(8.0, "cast", V((1.5, -5, 1.4)))
        actor.do(10.2, "walk_to", (0, -1.6, 0))
        actor.do(13.0, "sit", seat=V((0, -1.6, 0.36 * actor.size)))
        actor.do(15.6, "stand")
        actor.do(17.0, "kneel")
        actor.do(19.0, "stand")
        actor.do(20.4, "gasp", length=1.5)
        actor.do(23.0, "cheer")


def frame_bench(st: kit.Stage, t: float) -> None:
    if MODE == "srovnani":
        st.camera((-0.2, -10.4, 1.9), (0.75, 0, 1.62), fov=47)
        return
    if MODE == "obsazeni":                                         # z dálky a úzkým úhlem, aby krajní postavy nebyly z boku
        st.camera((0, -60, 1.6), (0, 0, 1.12), fov=2 * math.degrees(math.atan(len(LINE) * GAP / 2 / 60)))
        return
    if MODE == "dav":
        st.camera((0, -10.4, 1.95), (0, 0, 0.78), fov=43)
        return
    actor, high = st.actor, 1.62 * (1)
    head = actor.head_world()
    high = max(0.7, head.z * 1.28 if t > 0.2 else 1.6)

    def orbit(centre, angle, distance, lift, fov=30):
        a = math.radians(angle)
        st.camera(V(centre) + V((math.sin(a), -math.cos(a), 0)) * distance + V((0, 0, lift)), V(centre), fov=fov)
    if CAM == "mimika":                                             # každý výraz drží 1 s, snímek v půlce
        k = min(len(FACES) - 1, int(t))
        actor.set(**{"eyes": "open", "mouth": "neutral", "brows": (0.0, 0.0), "jaw": 0.0, "blink": False, **FACES[k]})
        orbit(head + V((0, 0, 0.03)), 18 if k % 2 else -18, 0.62 * high + 0.55, 0.04)
        return
    if CAM == "poses":
        name = next((n for n, at in POSES if t <= at + 0.05), "cheer")
        if name == "sit":
            pass
        low = {"sit": 0.42, "kneel": 0.4}.get(name, 0.52)
        orbit(actor.pos + V((0, 0, high * low)) if name not in ("sit", "kneel") else V((0, -1.6, 0.45 * actor.size + 0.15)),
              {"cast": 40, "walk": 62, "sit": -48, "kneel": -48, "gasp": 20}.get(name, -28), (3.4 if TALL.get(MODE, 1) > 1.2 else 3.0) * 1.6 * max(actor.size, 0.62), 0.3)
        return
    k = max(0, round((t - 2.0) / .2))                               # snímky po 0,2 s od 2,0 s
    tall = TALL.get(MODE, 1.0)                                     # klobouk a hůl přesahují hlavu
    middle = V((0, 0, high * {"child": .5, "ada": .62, "npc_teacher": .62}.get(MODE, .56)))
    if k < 8:
        orbit(middle, k * 45, high * 2.75 * tall, high * .22)
    elif k == 8:
        orbit(head + V((0, -.02, 0)), 0, high * .82, .03)
    elif k == 9:
        orbit(head, 48, high * .85, .06)
    elif k == 10:
        orbit(head, 152, high * .95 * tall, .2)
    elif k == 11:
        orbit(actor.hand_world("a"), 38, high * .5, .1)
    elif k == 12:
        orbit(actor.hand_world("b"), -52, high * .42, .08)
    elif k == 13:
        orbit(V((0, 0, high * .22)), -28, high * .95, high * .1)
    else:
        orbit(middle, -30, high * 1.05, high * 2.0)


# ================================================================================================ film
def build_film(st: kit.Stage) -> None:
    from film.world import Location
    st.arena = Location(st, "boss_r1")
    st.hero, st.ada, st.kid = hero, ada, kid = (Actor(st, "hero", seed=5, body=BODY), Actor(st, "ada", seed=9, body=BODY),
                                                Actor(st, "child", 0.6, seed=3, body=BODY))
    for actor in (hero, ada, kid):
        actor.surface = "stone"
    st.sparks = fx.Particles(st, 500, additive=True, gravity=-1.2, drag=1.2)
    st.glow = fx.Glow(st, WISP, "cyan", 0.1, 0.0)
    st.wisp = fx.Glow(st, WISP, "amber", 0.1, 0.0)

    hero.do(0, "place", (7.6, -10.3, G), -28)
    hero.do(0, "expression", mouth="smile")
    hero.do(0.05, "walk_to", (9.8, -11.5, G), then=-68)
    hero.do(1.9, "watch", (11.3, -15.6, 1.2))
    hero.do(2.2, "wave", length=1.75)

    kid.do(4.0, "place", (8.5, -10.6, G), -62)
    kid.do(4.0, "expression", mouth="smile", brows=(1.0, 0))
    kid.do(4.3, "walk_to", (8.98, -11.5, G), speed=0.7)
    kid.do(5.0, "watch", (9.4, -15.2, 0.8))
    kid.do(5.3, "wave", length=1.6)

    ada.do(7.0, "place", (9.7, -10.4, G), -38)
    hero.do(7.0, "place", (11.1, -10.4, G), -142)
    hero.do(7.0, "expression")
    hero.do(7.0, "pose", staff="b", open=1.4)            # hůl dál od kamery, ať nekryje tvář
    ada.do(7.0, "pose", open=1.4)
    hero.do(11.5, "pose")                                 # přehmat proběhne mimo obraz
    hero.do(13.3, "place", (11.1, -10.4, G), -70)
    ada.do(11.5, "pose")
    ada.do(7.0, "watch", hero)
    hero.do(7.0, "watch", ada)
    ada.do(7.1, "talk", length=2.2)
    hero.do(7.05, "listen", ada, length=2.2, beats=[0.6, 1.7])
    hero.do(9.35, "talk", length=2.1)
    ada.do(9.3, "listen", hero, length=2.2, beats=[0.6, 1.7])

    kid.do(11.5, "place", (8.6, -10.9, G), -56)
    kid.do(11.5, "expression")
    kid.do(11.5, "watch", hero)
    for actor, delay, power in ((kid, 0.0, 1.0), (ada, 0.03, 1.0)):
        actor.do(T_POP + delay, "gasp", strength=power, length=1.6)
        actor.do(T_POP + delay, "watch", WISP)
        actor.do(T_POP + 0.9, "expression", brows=(1.5, -2.0))
    hero.do(T_POP, "watch", WISP)
    hero.do(13.6, "expression", brows=(-0.5, 3.0), mouth="frown")
    hero.do(T_CAST, "cast", WISP)
    for actor, at in ((kid, 15.7), (ada, 15.8), (hero, 15.8)):
        actor.do(at, "expression", mouth="smile", brows=(1.0, 0))
    kid.do(15.2, "watch", hero)
    kid.do(15.75, "cheer")
    ada.do(16.0, "cheer")
    ada.do(16.0, "watch", hero)
    hero.do(16.5, "turn_to", -92)
    hero.do(16.5, "watch", ada)
    hero.do(17.1, "nod")


def frame_film(st: kit.Stage, t: float) -> None:
    for start, end, a0, a1, l0, l1, fov in SHOTS:
        if start <= t < end or end == SHOTS[-1][1]:
            if t - start < 1 / st.fps - 1e-6:
                st.cut()
            w = ramp(t, start, end, "sine")
            st.camera(V(a0).lerp(V(a1), w), V(l0).lerp(V(l1), w), fov=fov)
            break
    st.kid.visible = 4.0 <= t < 7.0 or t >= 11.5
    st.hero.visible = t < 4.0 or 7.0 <= t < 11.5 or t >= 13.3
    st.ada.visible = t >= 7.0
    alive = clamp((t - T_POP) / 0.15) * (1 - clamp((t - T_BOLT - BOLT_FLY) / 0.2))
    st.wisp.at = WISP + V((0, 0, 0.05 * spline((t * 0.9) % 1.0, [(0, 0), (0.5, 1), (1, 0)])))
    st.wisp.size, st.wisp.power = 0.22 * alive, 1.5 * alive
    if abs(t - T_POP) < 0.02:
        st.sparks.emit(80, WISP, speed=2.2, color=["yellow", "white", "amber"], size=0.05, life=0.7)
        st.emit("fire", pos=WISP, strength=0.7, action="pop")
    fly = clamp((t - T_BOLT) / BOLT_FLY)
    if 0 < t - T_BOLT <= BOLT_FLY + 0.04:
        st.sparks.emit(14, st.hero.staff_top().lerp(WISP, fly), speed=0.6, color=["cyan", "white", "sky"], size=0.06, life=0.35)
    if abs(t - T_BOLT) < 0.02:
        st.emit("cast", pos=st.hero.staff_top(), strength=1.0, element="arcane", charge=0.8)
    if abs(t - T_BOLT - BOLT_FLY) < 0.02:
        st.sparks.emit(160, WISP, speed=3.5, color=["cyan", "white", "sky"], size=0.07, life=0.8)
        st.emit("impact", pos=WISP, strength=1.0, element="arcane")
    burst = spline(t - T_BOLT, [(BOLT_FLY - 0.06, 0), (BOLT_FLY + 0.04, 1), (BOLT_FLY + 0.6, 0)])
    st.glow.size, st.glow.power = 0.1 + 0.44 * burst, 0.75 * burst


def build(st: kit.Stage) -> None:
    build_bench(st) if MODE else build_film(st)


def frame(st: kit.Stage, t: float) -> None:
    frame_bench(st, t) if MODE else frame_film(st, t)

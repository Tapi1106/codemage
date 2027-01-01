"""Vzpomínka Strážce – mezihra po porážce Strážce Typů (pevnost boss_r1, na chvíli i školní dvůr ve Vesnici Proměnných).

Hráč se přestane bát kamenné ruky: uvidí ji zachytit malou knížku a vrátit ji dítěti. Obr do vesnice nevstoupí – hlídá pevnost,
kudy děti chodí do školy. Obě doby se točí na témže nádvoří a dělí je jen světlo: teď rezavý soumrak a prach, tehdy zlaté ráno
s modrou oblohou. Otevřená kamenná dlaň film spojuje – v ráně zvednutá na pozdrav, v soumraku opuštěná na dlažbě.

   0,0–6,4   PO BOJI: jeřáb od herní kamery za učně; Strážce klečí proti zapadajícímu slunci, prach sedá.
   6,4–10,2  UČEŇ zepředu: hůl v pohotovosti, pak uvidí, že je po všem, a ramena mu klesnou.
  10,2–14,6  KRYSTAL: dlaň na slábnoucím krystalu; vzplane a obraz zaplaví světlo.
  14,6–19,6  ŠKOLNÍ DVŮR (ráno): učitel vypráví žákům, jedno místo je prázdné a on ho hledá očima.
  19,6–24,8  HLÍDAČ: mechem porostlý Strážce vzpomínek stojí na stráži, kolem nohou mu proběhne dítě s červenou knížkou.
  24,8–27,4  ZAKOPNUTÍ: kamera couvá před dítětem; klopýtne a knížka mu vyletí z náruče.
  27,4–31,2  ZACHYCENÍ: knížka padá, zespodu pod ni vjede obrovská dlaň; pohled stoupá po paži ke dvěma tvářím.
  31,2–34,6  DÍTĚ na kolenou, ve stínu obra: strach.
  34,6–40,2  POKLEK: obr pomalu poklekne, skloní hlavy a podá knížku v otevřené dlani.
  40,2–44,8  PŘES DÍTĚ: vstane, váhá, udělá krok – a natáhne ruce.
  44,8–49,8  MÁ JI: přitiskne knížku k sobě a usměje se nahoru.
  49,8–54,4  POZDRAV: dítě odbíhá, otočí se a zamává; kamenná ruka pomalu zamává taky.
  54,4–57,4  VE ŠKOLE: dítě sedí na svém místě, učitel přikývne.
  57,4–62,4  DLAŇ (soumrak): tatáž ruka povolí prsty na dlažbě, učeň na ně položí svou; oči zhasínají.
  62,4–68,6  JISKRY: Strážce se rozplyne v modré jiskry, učeň skloní hlavu, kamera stoupá zpátky k herní.

Pravou kamennou ruku vede guide() (zápěstí, směr prstů a dlaně ve světě); knížka leží na jejích prstech (in_palm).
Stav: opravené pohyby po prvním náhledu; čeká na schválení pohybu, pak ostrý render.
"""
from __future__ import annotations

import math

import bpy
from mathutils import Quaternion

from film import fx, kit, rigs, vfx
from film.creature import Creature, _line_material
from film.props import Book
from film.puppet import Actor
from film.timeline import clamp, ease, noise, path, ramp, rand, spline
from film.touch import Prop, Spot, basis, rigid
from film.world import Location
from scenes.boss_two_headed_wolf import direction, paint_faces

V, M = kit.Vector, kit.Matrix
UP = V((0, 0, 1))

META = {
    "id": "memory_guardian", "duration": 68.6, "order": 200,
    "title": {"cs": "Vzpomínka Strážce", "en": "The Guardian's Memory"},
    "trigger": "boss_defeated:type_guardian",
    "locations": ["boss_r1", ("village", 8, 12, 60)],
    "captions": [
        (15.2, 19.4, "Kdysi hlídal školu ve Vesnici Proměnných.", "Once, he guarded the school in the Village of Variables."),
        (45.6, 49.6, "Dával pozor, aby se nic neztratilo.", "He made sure that nothing was ever lost."),
        (58.4, 62.0, "Teď už může odpočívat.", "Now he can rest."),
    ],
    "sound": {"music": {"file": "village.ogg", "gain": 0.5, "fade_in": 1.5, "fade_out": 2.5}},
}

#: Začátky záběrů.
AFTER, WARY, TOUCH, SCHOOL, WATCH, TRIP, CATCH, FEAR, KNEEL, OFFER, TAKE, BYE, SEAT, PALM, SPARKS = SHOTS = (
    0.0, 6.4, 10.2, 14.6, 19.6, 24.8, 27.4, 31.2, 34.6, 40.2, 44.8, 49.8, 54.4, 57.4, 62.4)
END = META["duration"]
SPAWN, P = V((10.5, -5.5, 0.0)), V((10.5, -12.5, 0.0))       # místo bosse a hráče ve hře
POST = V((9.2, -6.0, 0.0))                                   # kde Strážce vzpomínek hlídá
GLOW_AT = TOUCH + 1.9                                        # dlaň dolehne na krystal
LOST = TRIP + 1.45                                           # knížka vyletí z náruče
CAUGHT = CATCH + 0.95                                        # dosedne do kamenné dlaně
GRAB = TAKE + 0.35                                           # dítě si pro ni sáhne
FADE = SPARKS + 0.4                                          # Strážce se začne rozplývat
YARD = V((600.0, 0.0, 49.75))                                # posun vesnice ve filmu a výška dvora


def yard(x: float, y: float, up: float = 0.0) -> V:
    return V((YARD.x + x, y, YARD.z + up))


# ---------------------------------------------------------------------------------------------------------------- pózy Strážce
def score(*beats) -> dict:
    """Stopy akce z póz: (čas, póza[, tvar úseku]). Co póza nejmenuje, je v ní nula."""
    names = {name for beat in beats for name in beat[1]}
    return {name: [(beat[0], beat[1].get(name, 0.0), *beat[2:]) for beat in beats] for name in names}


STAND = {"grip#1": 0.1, "head_pitch@0": 6}
SCOOP = {"crouch": 1.1, "lean": 32, "twist": 12, "shift_f": 6, "arm_swing#1": 52, "elbow_swing#1": 24, "elbow_open#1": -10, "palm#1": 168, "grip#1": .55,
         "arm_swing#-1": -16, "arm_raise#-1": 16, "elbow_swing#-1": 20, "head_pitch@0": -4}
HOLD = {"crouch": .7, "lean": 24, "twist": 8, "shift_f": 4, "arm_swing#1": 56, "elbow_swing#1": 34, "elbow_open#1": -10, "palm#1": 168, "grip#1": .35,
        "arm_swing#-1": 8, "arm_raise#-1": 8, "elbow_swing#-1": 16, "head_pitch@0": 4}
DOWN = {"kneel": 1, "crouch": .6, "lean": 24, "shift_f": 4, "twist": 6, "arm_swing#1": 54, "elbow_swing#1": 32, "elbow_open#1": -10, "palm#1": 168, "grip#1": .4,
        "arm_swing#-1": 24, "arm_raise#-1": 8, "elbow_swing#-1": 14, "head_pitch@0": 0, "head_pitch@1": -8}
GIVE = {**DOWN, "crouch": .9, "lean": 33, "shift_f": 5, "twist": 12, "arm_swing#1": 58, "elbow_swing#1": 18, "grip#1": .9, "head_pitch@0": 2, "head_roll@0": 8, "glow": .4}
FOND = {**DOWN, "crouch": .5, "lean": 18, "arm_swing#1": 40, "elbow_swing#1": 30, "palm#1": 120, "grip#1": .5, "head_roll@0": 10, "glow": .4}
WAVE = {"kneel": 1, "crouch": .4, "lean": 8, "arm_raise#1": 26, "arm_swing#1": 84, "elbow_swing#1": 62, "grip#1": .9, "arm_swing#-1": 24, "arm_raise#-1": 8,
        "elbow_swing#-1": 14, "head_roll@0": 7, "glow": .5}
TILT = {**WAVE, "arm_raise#1": 38, "elbow_open#1": 10}
_w = WATCH
MEMORY = rigs.act(60.0, score(
    (0, STAND), (CATCH - .35 - _w, STAND), (CAUGHT - _w, SCOOP, "out"), (CAUGHT + .35 - _w, {**SCOOP, "lean": 34, "crouch": 1.16}),
    (CATCH + 3.6 - _w, HOLD), (KNEEL + .4 - _w, HOLD), (KNEEL + 2.6 - _w, DOWN, "inout"), (KNEEL + 3.1 - _w, DOWN), (OFFER + .6 - _w, GIVE, "inout"),
    (GRAB + 1.6 - _w, GIVE), (TAKE + 4.0 - _w, FOND, "inout"), (BYE + 1.7 - _w, FOND), (BYE + 2.8 - _w, WAVE, "inout"), (BYE + 3.3 - _w, TILT, "inout"),
    (BYE + 3.8 - _w, WAVE, "inout"), (BYE + 4.3 - _w, TILT, "inout"), (60, TILT)), real=True, stagger=0.0, hold=True, blend=0.01)

#: Poražený: klečí, hlavy visí, pěsti na dlažbě. Dvakrát se ještě pokusí zvednout hlavu; nakonec pravá dlaň povolí.
BEATEN = {"kneel": 1, "crouch": .6, "lean": 24, "arm_swing": 36, "arm_raise": 12, "elbow_swing": 10, "head_pitch@0": 24, "head_pitch@1": 28, "head_roll": 6,
          "glow": -.35, "calm": .45}
LIFT = {**BEATEN, "lean": 20, "head_pitch@0": 8, "head_pitch@1": 20, "glow": -.1}
OPEN = {**BEATEN, "lean": 33, "crouch": 1.0, "shift_f": 3, "arm_swing#1": 12, "elbow_swing#1": 10, "palm#1": 168, "grip#1": .9, "head_pitch@0": 20, "glow": -.45, "calm": .7}
LAST = {**OPEN, "lean": 35, "head_pitch@0": 30, "head_pitch@1": 32, "glow": -1.1, "calm": 1}
FALLEN = rigs.act(90.0, score(
    (0, BEATEN), (3.4, BEATEN), (5.0, LIFT), (6.3, BEATEN), (TOUCH + .6, BEATEN), (GLOW_AT, LIFT), (PALM - .3, {**OPEN, "palm#1": 168, "grip#1": .05}),
    (PALM + .4, {**OPEN, "grip#1": .1}), (PALM + 1.8, OPEN, "inout"), (PALM + 3.0, OPEN), (SPARKS + .3, LAST), (90, LAST)), real=True, stagger=0.0, hold=True, blend=0.01)


# ---------------------------------------------------------------------------------------------------------------- slunce
class Disc:
    """Velké hranaté slunce v oparu, daleko za hradbami a pořád stejným směrem."""

    FAR = 430.0

    def __init__(self, st) -> None:
        self.way, self.radius, self.shown = direction(150, 9), 8.0, True
        verts, faces, colors = [], [], []
        for r, n, tone, z in ((1.0, 24, (0.80, 0.27, 0.11), 0.0), (0.88, 22, (0.93, 0.40, 0.15), 0.002), (0.68, 20, (1.0, 0.55, 0.24), 0.004)):
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts.extend((r * math.cos(k * math.tau / n), r * math.sin(k * math.tau / n), z) for k in range(n))
            colors.append((*tone, 1.0))
        mesh = bpy.data.meshes.new("slunce")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, colors)
        mat = bpy.data.materials.new("FilmLowSun")
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        self.obj = st.add("slunce", mesh, mat, shadow=False)
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.obj.hide_render = not self.shown
        size = self.FAR * math.tan(math.radians(self.radius))
        face = (-self.way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.obj.matrix_world = M.Translation(st.cam.matrix_world.translation + self.way * self.FAR) @ face @ M.Scale(size, 4)


# ---------------------------------------------------------------------------------------------------------------- stavba
def build(st: kit.Stage) -> None:
    st.place = Location(st, "boss_r1", max_lamps=8)
    st.village = Location(st, "village", (8, 12), 60, offset=(YARD.x, 0, 0), light=False, max_lamps=0)
    st.village.sway(0.8, yard(6, -12), 30.0)
    st.torches = [(lamp, lamp.data.energy) for lamp in st.place.lamps]
    for name, azimuth, far, size in (("far_hills_0", 100, 130, 1.5), ("far_hills_1", 140, 140, 1.8), ("far_hills_0", 178, 130, 1.6), ("far_hills_1", 215, 135, 1.7),
                                     ("far_hills_0", 252, 130, 1.5), ("far_hills_1", 60, 140, 1.6), ("far_hills_0", 300, 130, 1.5)):
        st.model(name, V((10.5, -8.0, -1.0)) + direction(azimuth, 0) * far, azimuth + 90, size)
    st.disc = Disc(st)

    # ---- teď: poražený Strážce Typů a učeň
    st.boss = boss = Creature(st, "type_guardian", seed=7).at(SPAWN, facing=-90)
    boss.acts = {**boss.acts, "fallen": FALLEN}
    boss._kneel_leg = 0
    guide(boss, FALLEN_HAND, lambda t: ramp(t, PALM + 0.4, PALM + 1.8))
    shape(boss, {name: lambda t: 1.0 - ramp(t, FADE + 0.25, FADE + 1.25) for name in [part.name for part in boss.parts if part.spec.get("glow")]})
    boss.do(0.0, "fallen")
    boss.do(FADE, "dissolve", time=2.6)
    st.hero = hero = Actor(st, "hero", seed=5).at(P, 90)
    hero.do(0, "pose", lean=6, crouch=0.10, blend=0.9)              # blend je i doba, za kterou póza ve WARY odejde
    hero.do(0, "expression", eyes="open", brows=(-0.4, 0.6), mouth="frown")
    hero.do(1.6, "walk_to", V((10.62, -9.4, 0)), speed=0.75, then=90)
    hero.do(WARY + 1.3, "expression", eyes="wide", brows=(0.5, -0.4), mouth="neutral")
    hero.do(WARY + 1.5, "pose", lean=0, crouch=0.0, blend=0.9)
    hero.do(WARY + 2.6, "expression", eyes="open", brows=(0.6, -0.9), mouth="neutral")
    hero.do(WARY + 2.5, "walk_to", HERO_AT, speed=0.7, then=90)
    crystal = Spot((0, -6.6 * boss.u, 0.01), (0, -1, 0), (0.15, 0, 1), base=lambda: boss.parts[boss.index["core"]].matrix)
    hero.do(TOUCH + 0.7, "reach", crystal, hand="b", length=3.6, attack=1.1)
    hero.do(PALM + 1.7, "reach", Spot((0, 0, -0.03), (0, 1, 0), (0, 0, 1), base=lambda: on_fingers(boss)), hand="b", length=3.3, attack=1.1)
    hero.do(PALM - 0.5, "place", HERO_PALM, 90)
    hero.do(PALM - 0.4, "kneel", length=0.05)
    hero.do(PALM, "expression", eyes="half", brows=(0.6, -0.8), mouth="smile")
    hero.do(SPARKS, "place", HERO_END, 90)
    hero.do(SPARKS + 2.6, "bow", length=2.6)

    # ---- tehdy: Strážce vzpomínek, dítě s knížkou
    st.old = old = Creature(st, "memory_guardian", seed=4).at(POST, facing=-90)
    old.acts = {**old.acts, "memory": MEMORY}
    old._kneel_leg = 0
    guide(old, MEMORY_HAND)
    StoneFingers(st, old, lambda t: ramp(t, BYE + 1.0, BYE + 1.9))
    old.do(WATCH, "memory")
    st.child = child = Actor(st, "child", seed=20).at(V((19.0, -9.3, 0)), 180)
    child.do(WATCH - 1.0, "place", V((19.0, -9.9, 0)), 180)          # rozběhne se mimo obraz a okrajem proběhne v plné rychlosti
    child.do(WATCH - 0.45, "run_to", [V((15.0, -9.9, 0)), V((11.2, -9.5, 0)), V((8.8, -10.0, 0)), V((4.5, -12.6, 0))], speed=3.0)
    child.do(WATCH, "expression", eyes="open", mouth="smile")
    child.do(TRIP - 0.4, "place", stumble(TRIP - 0.4), 180)           # už vyběhlo z obrazu; do střihu se znovu rozběhne. Běh i klopýtnutí vede stumble(): zakopne v plné rychlosti
    child.do(LOST - 0.22, "pose", lean=34, crouch=0.08, tilt=9, arm_a=(24, 44, 12), arm_b=(38, 36, 12), blend=0.4)
    child.do(LOST - 0.1, "expression", eyes="wide", brows=(0.9, -0.5), mouth="open")
    child.do(LOST + 0.5, "kneel", length=0.6)
    child.do(LOST + 0.7, "pose", lean=6, blend=0.6)
    child.do(FEAR, "place", FALL_AT, 155)
    child.do(FEAR, "expression", eyes="wide", brows=(0.9, -0.9), mouth="o")
    child.do(FEAR + 0.9, "pose", lean=-10, shrug=0.7, arm_b=(58, 74, 6), blend=0.5)
    child.do(KNEEL, "expression", eyes="wide", brows=(0.6, -0.7), mouth="frown")
    child.do(KNEEL + 3.4, "expression", eyes="wide", brows=(0.8, -0.1), mouth="o")
    child.do(KNEEL + 3.4, "pose", lean=0, blend=0.8)
    child.do(OFFER + 0.5, "stand", length=1.1)
    child.do(OFFER + 2.4, "walk_to", REACH_AT, speed=0.55, then=127)
    child.do(OFFER + 2.2, "expression", eyes="open", brows=(0.7, -0.2), mouth="neutral")
    child.do(GRAB + 1.3, "expression", eyes="happy", brows=(0.9, 0.0), mouth="grin")
    child.do(GRAB + 1.75, "turn_to", 162)
    child.do(TAKE + 3.7, "nod", strength=0.6)                         # poděkuje
    child.do(BYE, "place", REACH_AT + V((-0.6, -0.8, 0)), 232)
    child.do(BYE + 0.02, "run_to", BYE_AT, speed=2.3)
    child.do(BYE + 1.45, "turn_to", lambda: child.pos + direction(232 - 134 * ramp(st.time, BYE + 1.45, BYE + 3.0, "sine"), 0))      # obrátí se obloukem, ne naráz
    child.do(SEAT, "place", SEATS[0], 150)
    child.do(SEAT, "expression", eyes="open", brows=(0.6, 0), mouth="smile")

    # ---- školní dvůr: učitel, žáci na pařezech, jeden pařez prázdný
    st.teacher = teacher = Actor(st, "npc_teacher", seed=8).at(TEACHER, -15)
    st.pupils = [Actor(st, name, seed=seed, scale=scale) for name, seed, scale in (("town_maid", 21, 0.68), ("town_sailor", 22, 0.70), ("town_woman", 43, 0.64))]
    for i, seat in enumerate(SEATS):
        st.model("event_stump", seat + V((0.12, 0.0, -0.02)), 40 * i, 0.54)
    for i, (pupil, seat) in enumerate(zip(st.pupils, SEATS[1:])):
        face = math.degrees(math.atan2(TEACHER.y - seat.y, TEACHER.x - seat.x))
        back = -direction(face, 0) * 0.1
        pupil.at(seat, face)
        pupil.do(0, "pose", staff=None)
        pupil.do(0, "sit", seat=seat + back + V((0, 0, 0.26)), length=0.05)
        pupil.do(0, "watch", teacher)
        pupil.do(SCHOOL - 0.3 + 0.2 * i, "listen", teacher, length=6.0)
        pupil.do(SEAT - 0.3 + 0.2 * i, "listen", child, length=4.0)
        pupil.do(SCHOOL + 1.4 + 0.7 * i, ("nod", "laugh", "nod")[i], strength=(1.0, 0.45, 1.0)[i])
        pupil.do(SEAT + 0.7 + 0.25 * i, "watch", child)
    teacher.do(SCHOOL - 0.4, "talk", length=2.6)
    teacher.do(SCHOOL + 2.5, "watch", SEATS[0] + V((0, 0, 0.3)))
    teacher.do(SCHOOL + 3.0, "think", length=2.6)
    teacher.do(SCHOOL + 2.8, "expression", eyes="open", brows=(0.7, -0.4))
    teacher.do(SEAT - 0.3, "place", TEACHER, -25)
    teacher.do(SEAT - 0.3, "watch", child)
    teacher.do(SEAT + 0.6, "nod")
    teacher.do(SEAT + 0.5, "expression", eyes="happy", mouth="smile")

    # ---- knížka: až po obou postavách, aby četla jejich hotovou pózu
    st.volume = Book(st, "school", (0, 0, -5), 0, 1.6)
    redden(st.volume)
    st.book = book = Prop(st, st.volume)
    book.at(SCHOOL, lambda: book.take(child))                      # v bílém snímku, ať pak v záběru ruce neskočí
    book.at(LOST - 0.3, lambda: child._touch["a"].let_go(st.time, 0.3))      # levá se pustí dřív, jinak by ji letící knížka protáhla hlavou
    book.at(LOST, lose(st))
    child.do(GRAB, "reach", book, grab=True, attack=0.95, length=1.9, look=False)      # kam se dívá, řídí Gaze

    st.child_gaze = Gaze(st, child, [
        (0.0, None), (TRIP - 0.4, V((-40.0, -9.0, 1.0))), (LOST + 0.12, V((10.6, -9.0, 1.75))), (CATCH + 0.05, book.where), (CATCH + 2.0, lambda: old.eye(0)),
        (KNEEL + 3.6, book.where), (OFFER + 1.2, lambda: old.eye(0)), (OFFER + 2.2, lambda: book.where() + UP * 0.25), (GRAB + 1.35, V((9.6, -8.4, 1.75))),
        (BYE, None), (BYE + 1.2, lambda: old.eye(0)), (SEAT, teacher.head_world)])
    st.hero_gaze = Gaze(st, hero, [
        (0.0, lambda: boss.eye(1)), (TOUCH + 0.8, lambda: boss.joint("core")), (PALM, lambda: boss.hand(1)), (PALM + 2.6, lambda: boss.eye(1)),
        (SPARKS, lambda: boss.joint("core") + UP * (0.6 + 1.2 * ramp(st.time, FADE, FADE + 3))), (SPARKS + 2.6, None)])

    # ---- světlo krystalu, jiskry, prach a ráno plné pylu
    st.core = fx.Glow(st, (0, 0, -5), "cyan", 0.5, 0.0)
    st.core_lamp = st.lamp((0, 0, -5), "cyan", 0.0, 0.3)
    st.sparks = fx.Soft(st, 1600, "star", "add", size=[(0, 0.3), (0.15, 1.0), (0.7, 0.8), (1, 0)], alpha=[(0, 0), (0.1, 1), (0.75, 0.85), (1, 0)],
                        colors=["cyan", "ice", "white", "sky"], buoyancy=0.35, drag=0.8, turbulence=0.5, spin=60, near=0.7, max_screen=0.05, seed=9, name="jiskry")
    st.puff = vfx.Dust(st, "tan", ground=0.02, count=500, seed=3)
    st.ash = vfx.Motes(st, (10.5, -8.0, 1.8), (18, 14, 3.6), 240, "dust", seed=5)
    st.pollen = vfx.Motes(st, (10.5, -8.0, 1.6), (18, 14, 3.2), 200, "pollen", seed=6)
    st.petals = vfx.Leaves(st, (10.5, -8.5, 2.2), (16, 13, 4.4), 36, colors=("peach", "pink", "cream"), wind=(-0.55, -0.2, 0.0), fall=0.35, size=0.05, seed=7)
    st.yard_pollen = vfx.Motes(st, yard(6.5, -12, 1.4), (12, 10, 2.8), 140, "pollen", seed=8)


HERO_AT = V((10.5, -7.2, 0.0))            # u krystalu
HERO_PALM = V((11.95, -7.95, 0.0))        # u otevřené dlaně
HERO_END = V((10.5, -8.6, 0.0))
FALL_AT = V((12.0, -9.2, 0.0))            # kde dítě klopýtne a klečí
REACH_AT = V((11.43, -8.66, 0.0))         # odkud dosáhne na dlaň
BYE_AT = V((9.7, -11.0, 0.0))
TEACHER = yard(5.2, -11.6)
SEATS = [yard(7.9, -12.4), yard(7.6, -11.3), yard(7.6, -13.6), yard(6.7, -10.4)]          # první místo je prázdné: čeká na dítě s knížkou


# ---------------------------------------------------------------------------------------------------------------- kamenné ruce
def guide(giant: Creature, plan, flat=lambda t: 1.0) -> None:
    """Pravou ruku obra vede plan(t) → (váha, zápěstí, kam míří prsty, kam hledí dlaň): loket se dopočítá, pěst se natočí přesně.
    Bez toho by otevřená dlaň mířila, kam ji zrovna natočí předklon trupu, a knížka by z ní sklouzla.
    flat(t) 0..1 = jak moc se narovnají konce prstů (samotná stopa grip je nechá napůl sevřené a zakryly by, co v dlani leží)."""
    solve = giant._solve_arm

    def arm_solve(arm: dict) -> None:
        solve(arm)
        if arm["side"] != 1:
            return
        w, wrist, aim, normal = plan(giant._time)
        if w <= 0.001:
            return
        arm_, fore, fist = (giant.parts[i] for i in arm["parts"])
        shoulder, elbow, now = (p.matrix.translation.copy() for p in (arm_, fore, fist))
        l1, l2 = (elbow - shoulder).length, (now - elbow).length
        to = now.lerp(V(wrist), w) - shoulder
        d = clamp(to.length, abs(l1 - l2) + 0.01, (l1 + l2) * 0.995)
        way = to.normalized()
        out = V((0.55, 0.35, -0.75))                                   # loket dolů, ven a dozadu
        out = (out - way * out.dot(way)).normalized()
        along = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
        bend = shoulder + way * along + out * math.sqrt(max(0.0, l1 * l1 - along * along))
        giant._turn(arm["parts"], shoulder, (elbow - shoulder).rotation_difference(bend - shoulder))
        elbow, now = fore.matrix.translation.copy(), fist.matrix.translation.copy()
        giant._turn(arm["parts"][1:], elbow, (now - elbow).rotation_difference(shoulder + way * d - elbow))
        turn = basis(V(normal), -V(aim)).to_quaternion()
        at = fist.matrix.translation.copy()
        fist.matrix = fist.matrix.to_quaternion().slerp(turn, w).to_matrix().to_4x4()
        fist.matrix.translation = at
        giant.parts[giant.index["fing_r_1"]].pitch -= 42.0 * w * flat(giant._time)
    giant._solve_arm = arm_solve


def shape(giant: Creature, sizes: dict) -> None:
    """Zmenšuje díly obra podle sizes[díl](t) – 1 = beze změny. Oči a krystaly se tak ztratí zároveň s tělem (rozplynutí je jinak nechává dohasnout poslední)."""
    pose, parts = giant.skin.pose, [(giant.index[name], size) for name, size in sizes.items()]

    def shaped(matrices, *rest):
        matrices = list(matrices)
        for i, size in parts:
            matrices[i] = matrices[i] @ M.Scale(max(0.001, size(giant._time)), 4)
        pose(matrices, *rest)
    giant.skin.pose = shaped


class StoneFingers:
    """Čtyři samostatné kamenné prsty pro mávání. Model má prsty jako jeden kvádr s namalovanými spárami, takže se zvednutá ruka čte jako pěst;
    v záběru BYE ho proto nahradí tyhle – na začátku přiléhají k sobě stejně jako kvádr, při zvednutí se rozevřou do vějíře."""

    def __init__(self, st, giant: Creature, spread) -> None:
        self.st, self.giant, self.spread, self.u = st, giant, spread, giant.u
        self.pose, giant.skin.pose = giant.skin.pose, self._pose
        self.first, self.second = giant.index["fing_r_0"], giant.index["fing_r_1"]
        stone, self.fingers = kit.solid_material("FilmStoneFingers"), []
        for i, long in enumerate((15.5, 18.0, 18.5, 16.5)):
            pair = [st.add(f"prst_{i}", self._box(6.3, 10.5, long, 0.0), stone), st.add(f"prst_{i}_linka", self._box(6.3, 10.5, long, 0.75), _line_material(), shadow=False)]
            self.fingers.append(((i - 1.5) * 6.6, pair))

    def _box(self, wide: float, deep: float, long: float, grow: float):
        u, corners = self.u, []
        for z, k in ((1.0 + grow, 1.0), (-long - grow, 0.86)):
            x, y = (wide / 2 * k + grow) * u, (deep / 2 * k + grow) * u
            corners += [(-x, -y, z * u), (x, -y, z * u), (x, y, z * u), (-x, y, z * u)]
        faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        mesh = bpy.data.meshes.new("prst")
        mesh.from_pydata(corners, [], [face[::-1] for face in faces] if grow else faces)
        if not grow:
            paint_faces(mesh, [(0.055, 0.042, 0.085, 1.0)] * len(faces))
        return mesh

    def _pose(self, matrices, *rest) -> None:
        t, matrices = self.giant._time, list(matrices)
        shown = BYE <= t < SEAT
        if shown:
            hand, open_ = rigid(matrices[self.first]), self.spread(t)
            for x, pair in self.fingers:
                place = hand @ M.Translation((x * self.u, -4.0 * self.u, 0)) @ M.Rotation(math.radians(-x * 1.7 * open_), 4, "Y")
                for obj in pair:
                    obj.matrix_world = place
            for i in (self.first, self.second):
                matrices[i] = matrices[i] @ M.Scale(0.001, 4)
        for _, pair in self.fingers:
            for obj in pair:
                obj.hide_render = not shown
        self.pose(matrices, *rest)


# ---------------------------------------------------------------------------------------------------------------- herci
class Gaze:
    """Pohled postavy podle klíčů [(čas, cíl), …]; None = dívá se před sebe. Mezi cíli přejede po oblouku s rozjezdem a dojezdem a tím pomaleji, čím je
    dál (nejvýš asi 160 °/s). Oči jdou s cílem napřed, hlava je dojíždí. Po přemístění postavy (střih) platí nový cíl hned."""

    PACE = 100.0                                                       # průměrná rychlost přejezdu, °/s

    def __init__(self, st, actor: Actor, beats: list) -> None:
        self.st, self.actor, self.beats = st, actor, beats
        self.beat, self.start, self.way, self.since, self.length, self.seen = None, None, None, 0.0, 0.4, None

    def aim(self) -> V:
        t, actor = self.st.time, self.actor
        eye = V(actor._chest_w.translation) + UP * (0.22 * actor.size)
        if t != self.seen:
            beat = max(i for i, one in enumerate(self.beats) if one[0] <= t + 1e-6)
            goal = self.beats[beat][1]
            goal = ((V(goal() if callable(goal) else goal)) - eye).normalized()
            if self.way is None or actor._fresh:
                self.start, self.length = goal, 0.0
            elif beat != self.beat:
                self.start, self.since = self.way, t
                self.length = clamp(math.degrees(self.way.angle(goal)) / self.PACE, 0.35, 1.5)
            w = ease((t - self.since) / self.length, "sine") if self.length else 1.0
            turn = self.start.rotation_difference(goal)
            self.way = V(Quaternion().slerp(turn, w) @ self.start) if w < 1.0 else goal
            self.beat, self.seen = beat, t
        return eye + self.way * 50.0

    def tick(self, t: float) -> None:
        now = [goal for when, goal in self.beats if when <= t + 1e-6]
        if now and now[-1] is not None:
            self.actor.watch(self.aim)
            return
        self.actor.watch(None)
        self.way = direction(self.actor.yaw, 0)


def settled(actor: Actor, kind: str = "", seat=None) -> None:
    """Postoj platí hned od střihu. Akce "sit" a "stand" mají náběh, takže by si postava po střihu teprve sedala nebo vstávala."""
    still = {name: float(name == kind) for name in ("sit", "kneel", "crouch", "lie")}
    actor._posture.update({"from": still, "to": still, "t0": -9.0, "len": 0.1, "seat": seat})


def glide(t: float, speed: float, start: float, end: float) -> float:
    """Dráha pohybu, který jede stálou rychlostí a mezi start a end plynule zastaví."""
    x = clamp((t - start) / (end - start))
    return speed * (min(t, start) + (end - start) * (x - x ** 3 + x ** 4 / 2))


def stumble(t: float) -> V:
    """Kde je dítě v záběru TRIP: běží 2,5 m/s, zakopne a setrvačností doběhne na FALL_AT."""
    left = glide(CATCH - TRIP, 2.5, 1.35, 2.05) - glide(t - TRIP, 2.5, 1.35, 2.05)
    return FALL_AT + V((left, 0.025 * left, 0))


def steady_lean(st, child: Actor, t: float) -> None:
    """Loutka se při běhu předkloní o 8° víc než při chůzi a při brzdění se narovná během pár snímků, což hlavou škubne. Tady předklon mizí plynule přes celé klopýtnutí."""
    if child._here is None or child._fresh:
        return
    keep = math.exp(-st.dt / 0.07)                                     # rychlost, jak si ji loutka v tomto snímku spočítá
    speed = (child._vel * keep + (child.pos - child._here).xy / st.dt * (1 - keep)).length / math.sqrt(child.size)
    x = clamp((speed - 1.4) / 0.35)
    child.set(snap=True, lean=8.0 * (ramp(t, TRIP - 0.4, TRIP) * (1 - ramp(t, LOST, CATCH - 0.3)) - x * x * (3 - 2 * x)))


def hand_plan(*beats):
    """Klíče ruky (čas, váha, zápěstí, prsty, dlaň) → plan(t) pro guide()."""
    keys = [(beat[0], (beat[1], *beat[2], *beat[3], *beat[4])) for beat in beats]

    def plan(t: float):
        v = spline(t, keys)
        return v[0], v[1:4], v[4:7], v[7:10]
    return plan


_S, _U = (0.0, -1.0, 0.0), (0.0, 0.0, 1.0)                           # prsty k jihu, dlaň vzhůru
_LOW, _HOLD, _GIVE = (10.75, -7.75, 0.50), (10.75, -7.62, 0.62), (10.85, -7.62, 0.74)
_TO = (0.52, -0.85, 0.0)                                              # k dítěti
MEMORY_HAND = hand_plan(
    (CATCH - 0.35, 0, (10.8, -6.9, 0.9), _S, (0, 0.3, 0.95)), (CAUGHT - 0.25, 1, (10.75, -7.72, 0.56), _S, _U), (CAUGHT + 0.15, 1, _LOW, _S, _U),
    (CAUGHT + 0.6, 1, (10.75, -7.7, 0.56), _S, _U), (CATCH + 3.6, 1, _HOLD, _S, _U), (KNEEL + 0.6, 1, _HOLD, _S, _U),
    (KNEEL + 2.8, 1, (10.8, -7.6, 0.66), (0.3, -0.95, 0), _U), (OFFER + 0.2, 1, (10.8, -7.6, 0.66), (0.3, -0.95, 0), _U), (OFFER + 1.6, 1, _GIVE, _TO, _U),
    (TAKE + 2.2, 1, _GIVE, _TO, _U), (TAKE + 3.2, 1, (10.9, -7.1, 0.72), (0.1, -1, 0.05), _U), (BYE, 1, (10.9, -7.1, 0.75), (0.1, -1, 0.05), _U),
    (BYE + 0.9, 1, (10.9, -7.1, 0.75), (0.1, -1, 0.05), _U), (BYE + 2.0, 1, (11.45, -7.2, 2.55), (0.12, -0.1, 1), (-0.25, -1, 0)),
    (BYE + 2.5, 1, (11.5, -7.2, 2.55), (0.36, -0.1, 1), (-0.25, -1, 0)), (BYE + 3.05, 1, (11.45, -7.2, 2.55), (-0.1, -0.1, 1), (-0.25, -1, 0)),
    (BYE + 3.6, 1, (11.5, -7.2, 2.55), (0.36, -0.1, 1), (-0.25, -1, 0)), (BYE + 4.2, 1, (11.45, -7.2, 2.55), (0.0, -0.1, 1), (-0.25, -1, 0)))
FALLEN_HAND = hand_plan((PALM - 0.4, 0, (11.95, -6.5, 0.39), (0.05, -1, 0), _U), (PALM - 0.2, 1, (11.95, -6.5, 0.39), (0.05, -1, 0), _U))


def on_fingers(giant: Creature):
    """Matice otevřených prstů pravé ruky: počátek na povrchu, −z ke špičkám, +y ven z dlaně."""
    return rigid(giant.parts[giant.index["fing_r_0"]].matrix) @ M.Translation((0, 0.4 * giant.u, -9.5 * giant.u))


# ---------------------------------------------------------------------------------------------------------------- knížka
def palm(old: Creature) -> V:
    return on_fingers(old).translation


def in_palm(st) -> "kit.Matrix":
    """Kniha leží naplocho na prstech, znakem nahoru a hlavou k obrovi, takže ji dítě vidí správně."""
    hand = on_fingers(st.old).to_3x3()
    center, half = st.book.box()
    normal = hand @ V((0, 1, 0))
    return basis(hand @ V((0.12, 0, 1)), normal, palm(st.old)) @ M.Translation(-V((center.x, center.y, center.z - half.z)))


def redden(volume: Book) -> None:
    """Školní knížka je zelená jako šaty dítěte; její zelené plochy se přebarví na červenou, která je vidět i zdálky."""
    import numpy as np
    for slot in volume.root.children_recursive + [volume.root]:
        for mat in getattr(slot.data, "materials", ()) or ():
            for node in mat.node_tree.nodes if mat and mat.use_nodes else ():
                if node.type == "TEX_IMAGE" and node.image and "book_school" in node.image.filepath and "glow" not in node.image.filepath:
                    image = node.image.copy()
                    data = np.empty(len(image.pixels), np.float32)
                    image.pixels.foreach_get(data)
                    data = data.reshape(-1, 4)
                    red, green, blue = data[:, 0].copy(), data[:, 1].copy(), data[:, 2].copy()
                    leaf = green > red * 1.08
                    data[leaf, 0] = np.minimum(1.0, green[leaf] * 1.9 + 0.12)
                    data[leaf, 1], data[leaf, 2] = red[leaf] * 0.55, blue[leaf] * 0.5
                    image.pixels.foreach_set(data.ravel())
                    image.update()
                    node.image = image


def lose(st):
    """Knížka vyklouzne, letí obloukem a v čase CAUGHT dosedne do dlaně; odtud ji dlaň nese."""
    def one_hand() -> None:                                        # na útěku nese knížku jednou rukou, druhou pak zamává
        st.child._touch.clear()
        st.child._held.clear()
        st.book.tune["one"] = True
        st.book.take(st.child, "b")

    def go() -> None:
        book = st.book
        start = book.pose.copy()
        book.release()                                             # smaže i naplánované kroky, další se proto plánuje až tady
        book.at(BYE, one_hand)
        top = V((11.5, -9.0, 1.6))                                  # nejvyšší bod: tam ji zastihne střih na zachycení

        def flight() -> "kit.Matrix":
            t = st.time
            goal = in_palm(st)
            if t >= CAUGHT:
                return goal
            up, down = clamp((t - LOST) / (CATCH - LOST)), clamp((t - CATCH) / (CAUGHT - CATCH))
            at = start.translation.lerp(top, 1 - (1 - up) ** 3) if t < CATCH else top.lerp(goal.translation, down)
            if t < CATCH:
                at.z = start.translation.z + (top.z - start.translation.z) * (1 - (1 - up) ** 2)
                at += V((-0.25, 0.35, 0)) * math.sin(math.pi * up)       # vedle hlavy, ne před obličejem
            else:
                at.z = top.z + (goal.translation.z - top.z) * down ** 1.8
            w = 0.45 * up + 0.55 * down
            spin = M.Rotation(math.tau * w, 4, V((0.35, 1.0, 0.15)).normalized())
            turn = start.to_quaternion().slerp(goal.to_quaternion(), ease(w)).to_matrix().to_4x4() @ spin
            turn.translation = at
            return turn
        book.go(flight, 0.02, fixed=True)
    return go


# ---------------------------------------------------------------------------------------------------------------- děj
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
    white = max(ramp(t, SCHOOL - 0.75, SCHOOL, "in") if t < SCHOOL else 1 - ramp(t, SCHOOL, SCHOOL + 0.9, "out"),
                ramp(t, PALM - 0.45, PALM, "in") if t < PALM else 1 - ramp(t, PALM, PALM + 0.7, "out"))
    if white > 0:
        st.fade(white, "white")
    else:
        st.fade(max(1 - ramp(t, 0.0, 0.8, "sine"), ramp(t, END - 0.7, END - 0.05)))


def act(st, t: float) -> None:
    now = t < SCHOOL or t >= PALM
    school = SCHOOL <= t < WATCH or SEAT <= t < PALM
    hero, boss, old, child = st.hero, st.boss, st.old, st.child
    hero.visible = boss.visible = now
    old.visible = not now and not school
    child.visible = not now and t >= WATCH - 1.0 and abs(t - TRIP + 0.4) > 0.02 or once(st, "knížka", t, SCHOOL)      # už před střihem, aby běželo a drželo knížku; školní dvůr je jinde
    for one in (st.teacher, *st.pupils):
        one.visible = school
    st.book.hidden = now or t < WATCH
    st.ash.visible, st.pollen.visible, st.petals.visible, st.yard_pollen.visible = now, old.visible, old.visible, school

    # --- teď
    crystal = boss.joint("core")
    if once(st, "dlaň", t, PALM):
        hero._touch_state.update(level=0.0, rate=0.0)               # zbytek náklonu od krystalu
    if once(st, "vstoje", t, SPARKS):
        settled(hero)
    st.hero_gaze.tick(t)
    boss.watch(hero.head_world() if t < SPARKS else None)
    beat = 0.5 + 0.5 * math.sin(t * 2.6)
    life = 0.28 + 0.14 * beat + 1.6 * ramp(t, GLOW_AT, SCHOOL - 0.3) if t < SCHOOL else (0.30 + 0.1 * beat) * (1 - ramp(t, PALM + 2.4, SPARKS + 0.2)) + 0.8 * ramp(t, FADE, FADE + 0.6) * (1 - ramp(t, FADE + 0.7, FADE + 1.5))
    boss.carry(st.core, "core", offset=(0, -0.12, 0))
    boss.carry(st.core_lamp, "core", offset=(0, -0.7, 0.1))
    st.core.size, st.core.power = 0.35 + 0.35 * life, 0.5 * life * now
    st.core_lamp.data.energy = 26.0 * life * now
    if FADE < t < FADE + 3.4:
        points, _ = boss.points(5)
        n = int(st.count(1050) * (1 - ramp(t, FADE + 2.2, FADE + 3.4)))
        pick = [points[int(rand(round(t * 120) * 31 + k, 77) * len(points)) % len(points)] for k in range(n)]
        if pick:
            import numpy as np
            st.sparks.emit(len(pick), np.array(pick, np.float32), velocity=(0.05, -0.05, 0.55), speed=0.25, size=0.095, life=3.2, variety=0.6)

    # --- tehdy
    face = child.head_world()
    soft = ramp(t, CAUGHT + 0.6, CATCH + 3.0) * (t < BYE)            # zblízka hledí kousek před dítě: jinak by kamera viděla jen temena
    if TRIP - 0.4 <= t < TRIP:
        face = V((5.0, -9.8, 1.0))                                   # dítě vyběhlo z obrazu, obr se dívá za ním
    old.watch((face + V((0, 0, 0.1))).lerp(V((11.0, -11.2, 1.45)), soft), 0)
    old.watch(None if t < KNEEL + 1.0 else face if t >= BYE else V((10.4, -11.6, 1.5)), 1)        # spící hlava se probudí, až když poklekne
    if TRIP - 0.4 <= t < CATCH:
        child.at(stumble(t), 180)
        steady_lean(st, child, t)
    if once(st, "lavice", t, SEAT):
        settled(child, "sit", SEATS[0] + V((0.1, 0, 0.26)))
    if child.visible:
        st.child_gaze.tick(t)
    up = ramp(t, BYE + 2.55, BYE + 3.2) * (t < SEAT)
    if up > 0.01:                                                  # mává celou paží vedle hlavy; v druhé ruce drží knížku
        left = direction(child.yaw + 90, 0)
        swing = math.sin((t - BYE - 2.3) * math.tau * 1.5) * up
        high = child.head_world() + left * (0.40 + 0.20 * swing) + UP * 0.22
        child.set(reach_a=tuple((child.chest_world() + left * 0.3 - UP * 0.25).lerp(high, up)), hand_a="open")
    if once(st, "poklek", t, KNEEL + 2.35):
        for i in (0, 1):
            st.puff.burst(old.foot(i) + V((0, 0.1, 0.03)), 0.28, 0.5)


# ---------------------------------------------------------------------------------------------------------------- světlo
#: Slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, kotouč slunce, světla postav.
DUSK = dict(sun=(160, 15, (1.0, 0.58, 0.36), 1.55, 0.9), shade=(0.15, 0.115, 0.17), rim=(150, 22, "peach", 0.6),
            sky=((0.56, 0.21, 0.12), (0.27, 0.13, 0.17), (0.06, 0.055, 0.14)), fog=(0.65, 9.0, 70.0, (0.28, 0.13, 0.12)), grade=(1.0, 0.97, 1.0),
            disc=(146, 7, 8.0), figure=(1.0, 1.4, 1.0))
FRONT = {**DUSK, "sun": (205, 20, (1.0, 0.64, 0.42), 1.6, 0.95), "rim": (40, 25, "peach", 0.45)}
MORNING = dict(sun=(236, 40, (1.0, 0.90, 0.68), 1.5, 1.0), shade=(0.33, 0.33, 0.42), rim=(60, 30, "cream", 0.5),
               sky=((0.78, 0.68, 0.46), (0.36, 0.56, 0.72), (0.13, 0.32, 0.60)), fog=(0.55, 16.0, 95.0, (0.70, 0.62, 0.46)), grade=(1.05, 1.0, 0.92),
               disc=None, figure=(0.82, 1.1, 1.0))
SHADOW = {**MORNING, "sun": (110, 48, (1.0, 0.90, 0.68), 1.4, 0.9), "rim": (100, 35, "cream", 0.8)}
LOOK = {AFTER: DUSK, WARY: FRONT, TOUCH: FRONT, SCHOOL: MORNING, WATCH: MORNING, TRIP: MORNING, CATCH: MORNING, FEAR: SHADOW, KNEEL: MORNING, OFFER: MORNING,
        TAKE: MORNING, BYE: MORNING, SEAT: MORNING, PALM: FRONT, SPARKS: DUSK}


def shot_of(t: float) -> float:
    return max(start for start in SHOTS if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    now = t < SCHOOL or t >= PALM
    for i, (lamp, power) in enumerate(st.torches):
        lamp.data.energy = power * (0.85 + 0.15 * noise(t * 7 + i * 3.1, 20 + i)) * now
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
    st.disc.shown = look["disc"] is not None
    if look["disc"]:
        *way, st.disc.radius = look["disc"]
        st.disc.way = direction(*way)
    st.contrast(0.006, 0.86)
    st.painted_clouds(0.5)


# ---------------------------------------------------------------------------------------------------------------- kamera
def shoot(st, t: float) -> None:
    hero, boss, old, child = st.hero, st.boss, st.old, st.child
    shot = shot_of(t)
    end = next((s for s in SHOTS if s > shot), END)
    w = ease((t - shot) / (end - shot), "sine")
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    st.focus(None)
    if shot == AFTER:                                              # z herní kamery dolů za učňovo rameno
        w = ramp(t, 0.6, 6.0, "inout")
        at = V(path(w, [(0.0, tuple(st.place.game_camera)), (0.55, (12.6, -17.2, 4.6)), (1.0, (12.5, -14.6, 1.35))]))
        look = (P + V((0, 1.2, 0.8))).lerp(V((10.45, -7.2, 1.55)), w)
        st.camera(at + breath * 0.02, look, 58 - 8 * w)
    elif shot == WARY:
        at = V((12.1, -7.0, 1.0)).lerp(V((11.85, -7.1, 1.08)), w)
        st.camera(at + breath * 0.015, hero.head_world() + V((0.12, 0, -0.12)), 46 - 3 * w)
        st.focus((hero.head_world() - at).length, 2.2)
    elif shot == TOUCH:
        at = V((13.2, -9.6, 1.55)).lerp(V((12.4, -7.85, 1.5)), w)
        st.camera(at + breath * 0.012, V((10.6, -7.4, 1.2)).lerp(V((10.6, -6.92, 1.27)), w), 56 - 9 * w)
    elif shot == SCHOOL:
        at = yard(3.6, -15.9, 1.75).lerp(yard(4.2, -15.5, 1.55), w)
        st.camera(at + breath * 0.015, yard(6.8, -12.1, 0.95), 56)
    elif shot == WATCH:                                            # obr stojí na stráži; s dítětem se rozjede i kamera
        w = ramp(t, WATCH + 1.4, TRIP - 1.0, "sine")
        at = V((14.2, -14.6, 0.55)).lerp(V((12.6, -14.2, 0.75)), w)
        st.camera(at + breath * 0.015, V((12.3, -6.9, 1.6)).lerp(V((10.2, -7.0, 1.85)), w), 69)
    elif shot == TRIP:
        runner, w = stumble(t), ramp(t, LOST - 0.05, LOST + 0.75, "sine")
        at = V((runner.x - 3.3 - ramp(t, TRIP + 0.6, LOST + 0.45, "sine"), -11.0 - 0.25 * w, 0.75))
        look = V((runner.x - 0.25, runner.y, 0.75)).lerp(V((12.0, -9.05, 1.1)), w)
        st.camera(at + breath * 0.02, look, 52)
    elif shot == CATCH:
        up = ramp(t, CAUGHT + 0.8, CATCH + 3.2, "inout")
        at = V((9.6, -10.9, 1.35)).lerp(V((8.2, -12.6, 1.0)), up)
        low = V((11.1, -8.5, 0.62)) + V((0.2, 0, 0.55)) * (1 - ramp(t, CATCH, CAUGHT))
        st.camera(at + breath * 0.012, low.lerp(V((10.7, -7.9, 1.55)), up), 59 + 3 * up)
    elif shot == FEAR:
        at = V((9.6, -9.0, 0.72)).lerp(V((9.8, -9.0, 0.74)), w)
        st.camera(at + breath * 0.012, child.head_world() + V((0, 0, -0.12)), 44)
        st.focus((child.head_world() - at).length, 2.2)
    elif shot == KNEEL:
        at = V((6.9, -14.2, 1.6)).lerp(V((7.6, -13.5, 1.55)), w)
        st.camera(at + breath * 0.015, V((10.3, -7.8, 1.5)).lerp(V((10.6, -7.9, 1.25)), w), 57 - 3 * w)
    elif shot == OFFER:
        at = V((11.2, -13.3, 1.75)).lerp(V((11.15, -12.6, 1.65)), w)
        st.camera(at + breath * 0.012, V((10.95, -7.9, 1.32)), 56)
    elif shot == TAKE:
        at = V((9.65, -9.1, 1.5)).lerp(V((9.8, -9.05, 1.35)), w)
        st.camera(at + breath * 0.01, V((11.36, -8.5, 0.97)), 53 - 3 * w)
        st.focus((child.head_world() - at).length, 2.4)
    elif shot == BYE:
        at = V((7.3, -14.5, 1.0)).lerp(V((7.4, -14.3, 1.05)), w)
        st.camera(at + breath * 0.012, V((9.85, -8.2, 1.62)), 60)
    elif shot == SEAT:
        at = yard(3.0, -14.6, 1.45).lerp(yard(3.3, -14.5, 1.4), w)
        st.camera(at + breath * 0.012, yard(6.9, -11.9, 0.8), 56)
    elif shot == PALM:
        up = ramp(t, PALM + 2.9, PALM + 4.7, "inout")
        at = V((14.2, -7.7, 1.25)).lerp(V((14.9, -8.9, 1.3)), up)
        st.camera(at + breath * 0.01, V((11.95, -7.42, 0.66)).lerp(V((11.4, -7.0, 1.1)), up), 54 + 2 * up)
    else:
        w = ramp(t, SPARKS + 1.6, END - 0.3, "inout")
        at = V(path(w, [(0.0, (13.4, -13.0, 1.0)), (0.4, (12.7, -14.4, 2.4)), (1.0, tuple(st.place.game_camera))]))
        look = V((10.6, -6.6, 1.5)).lerp(P + V((0, 1.2, 0.8)), w)
        st.camera(at + breath * 0.015, look, 54 + 4 * w)

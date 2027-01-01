"""Zkušební film rekvizit (props_sculpt.py, film/props.py, film/touch.py, film/mirror.py). Do hry nejde.

 0–5,2   Ada podá knihu: hrdina ji vezme za protější okraj, chvíli ji drží oba, pak ji Ada pustí
 5,2–10  hrdina knihu otevře, prsty vezmou roh a otočí list, znamení mu svítí do tváře
10–14,4  školní knížka: hrdina ji položí na pařez, dítě si ji vezme
14,4–17  šero: Ada zažehne svíčku prstem
17–22    střep: zvednutí po skutečném sevření, prohlídka u tváře, schování za opasek
22–25,4  dveře věže: pěst na kruhu, křídlo jde s rukou
25,4–29,2 loďka s převozníkem: oba vyrovnávají houpání, voda odráží
29,2–34  tůň: kruhy rozbijí odraz, a když se složí, stojí v něm za hrdinou ještě někdo
34–40    runa kreslená prstem do vzduchu; světlo steče z dlaně do hábitu a vsákne se

Proměnná prostředí VECI přepne scénu na kontrolní režimy bez arény (scenes/_veci.py); listy skládá props_gallery.py.
"""
import math
import os

import numpy as np

from film import kit, vfx
from film.creature import Creature
from film.mirror import Mirror, report
from film.props import Boat, Book, Candle, Door, Lantern, Pour, Prop, RuneStroke, Thing
from film.puppet import Actor
from film.timeline import clamp, noise, ramp, rand
from film.touch import Spot, basis, hold, wrap

META = {"id": "zkouska_veci", "duration": 40.0, "internal": True, "locations": ["prologue"],
        "sound": {"ambience": [(0.0, 22.0, "meadow_day", 0.8), (22.0, 25.4, "wind", 0.4), (25.4, 34.0, "forest_day", 0.7), (34.0, 40.0, "forest_night", 0.8)],
                  "music": [{"file": "workshop.ogg", "at": 0.0, "from": 0.0, "gain": -5.0, "fade_in": 0.8, "fade_out": 2.0}]}}
MODE = os.environ.get("VECI", "")
if MODE:
    META.update(duration=60.0, locations=[])
V, UP = kit.Vector, kit.Vector((0, 0, 1))

LAKE = V((200.0, 0.0, 0.0))
WATER = -0.16
STUMP = V((17.1, -11.6, 0.0))
TABLE = V((20.6, -12.9, 0.0))
T_GIVE, T_LEAF, T_LAY, T_KID, T_LIGHT, T_PICK, T_DOOR, T_BOAT, T_POND, T_RUNE = 0.7, 6.9, 10.05, 11.75, 15.35, 17.05, 22.0, 25.4, 29.2, 34.0

#: (od, do, kamera na začátku, na konci, cíl na začátku, na konci, zorný úhel)
SHOTS = (
    (0.0, 1.95, (12.78, -13.9, 1.32), (12.72, -13.6, 1.28), (12.6, -9.6, 0.94), (12.6, -9.6, 0.94), 42),
    (1.95, 3.7, (12.95, -12.1, 1.36), (12.87, -11.95, 1.32), (12.60, -9.6, 1.02), (12.58, -9.6, 1.02), 43),
    (3.7, 6.75, (13.72, -11.45, 1.50), (13.52, -11.2, 1.60), (12.20, -9.6, 1.08), (12.22, -9.62, 1.06), 41),
    (6.75, 8.75, (13.02, -10.80, 1.72), (12.95, -10.68, 1.74), (12.36, -9.62, 1.04), (12.36, -9.62, 1.04), 49),
    (8.75, 10.0, (13.72, -10.85, 1.24), (13.60, -10.72, 1.24), (12.22, -9.62, 1.12), (12.22, -9.62, 1.12), 40),
    (10.0, 12.2, (17.65, -15.1, 1.25), (17.55, -14.8, 1.2), (16.95, -11.5, 0.84), (17.0, -11.5, 0.82), 42),
    (12.2, 14.4, (16.55, -13.7, 0.86), (16.65, -13.5, 0.84), (17.45, -11.55, 0.64), (17.55, -11.55, 0.64), 38),
    (14.4, 17.0, (21.65, -15.2, 1.38), (21.5, -15.0, 1.34), (20.6, -12.6, 1.08), (20.6, -12.65, 1.08), 41),
    (17.0, 18.75, (9.3, -14.7, 0.62), (9.35, -14.6, 0.68), (9.45, -13.05, 0.24), (9.45, -13.0, 0.33), 46),
    (18.75, 22.0, (10.2, -15.0, 1.22), (10.1, -14.85, 1.18), (9.42, -12.8, .93), (9.45, -12.8, 0.91), 45),
    (22.0, 25.4, (16.75, -7.35, 1.38), (16.5, -7.45, 1.36), (13.72, -5.6, 1.06), (13.62, -5.65, 1.06), 43),
    (25.4, 29.2, (196.3, -3.9, 0.62), (197.7, -3.7, 0.66), (194.5, 2.0, 0.50), (197.2, 2.0, 0.48), 48),
    (29.2, 31.3, (203.7, 0.9, 0.80), (203.6, 1.0, 0.76), (204.3, 4.45, 0.34), (204.3, 4.45, 0.30), 48),
    (31.3, 34.0, (204.15, 1.05, 1.10), (204.2, 1.15, 1.06), (204.6, 4.1, -0.36), (204.6, 4.1, -0.36), 46),
    (34.0, 36.9, (9.05, -12.9, 1.36), (8.95, -12.7, 1.32), (7.75, -10.0, 1.08), (7.75, -10.0, 1.08), 40),
    (36.9, 40.0, (9.05, -12.25, 1.27), (8.9, -12.1, 1.22), (7.93, -9.85, 1.08), (7.93, -9.85, 1.08), 39),
)


#: znamení víru nad miskou (jednotkový čtverec, x se v RuneStroke zužuje)
SIGN = [[(.5 + 1.6 * r * math.sin(a), .60 + r * math.cos(a)) for r, a in ((.05 + .35 * k / 14, .3 + k * .72) for k in range(15))],
        [(-.22, .30), (-.02, .11), (.5, .02), (1.02, .11), (1.22, .30)]]


def shore(x: float, y: float) -> float:
    """Výška břehu jezírka (metry): oválná nádrž s nepravidelným okrajem."""
    x, y = x - LAKE.x - 1.0, y - LAKE.y - 0.4
    a = math.atan2(y, x)
    r = math.hypot(x / 11.5, y / 4.35) * (1 + 0.05 * math.sin(a * 3 + 1) + 0.035 * math.sin(a * 7))
    return -0.75 + 0.75 * clamp((r - 0.72) / 0.30) + 0.10 * clamp((r - 1.05) / 0.5) + 0.9 * clamp((r - 1.9) / 2.5)


def build_lake(st: kit.Stage) -> None:
    def color(x, y):
        z, k = shore(x, y), rand(int(x * 3) * 131 + int(y * 3), 7)
        return "umber" if z < -.2 or k > .5 and z < -.03 else "bark" if z < -.03 else "moss"
    st.ground(70, 280, color=color, height=shore, center=(LAKE.x, LAKE.y + 6))
    for i in range(70):
        a, far = rand(i, 1) * math.tau, 9.5 + 13 * rand(i, 2)
        x, y = LAKE.x + 1 + math.cos(a) * far * 1.35, LAKE.y + 3 + math.sin(a) * far * .9
        if y < LAKE.y + 2 or shore(x, y) < .08:
            continue
        name = ("conifer_%d" % int(rand(i, 3) * 2.99)) if rand(i, 4) > .35 else "tree_%d" % int(rand(i, 5) * 2.99)
        st.model(name, (x, y, shore(x, y) - .04), rand(i, 6) * 360, (1.7 if name[0] == "c" else 1.0) * (.8 + .5 * rand(i, 7)))
    for i in range(46):                                                # kameny a keře na břehu
        a = rand(i, 11) * math.tau
        x, y = LAKE.x + 1 + math.cos(a) * 11.6 * (1 + .1 * rand(i, 12)), LAKE.y + .4 + math.sin(a) * 4.5 * (1 + .14 * rand(i, 13))
        if (V((x, y, 0)) - V((204.4, 5.0, 0))).length < 1.5:
            continue
        st.model("bush" if rand(i, 14) > .6 else "rock", (x, y, shore(x, y) - .05), rand(i, 15) * 360, .35 + .55 * rand(i, 16))
    points, faces, tint = [], [], []
    for i in range(5200):                                              # tráva kolem vody
        x, y = LAKE.x - 11 + 26 * rand(i, 21), LAKE.y - 7 + 19 * rand(i, 22)
        z = shore(x, y)
        if z < -.02:
            continue
        high, a = .10 + .20 * rand(i, 23), rand(i, 24) * math.tau
        side, lean = V((math.cos(a), math.sin(a), 0)) * .02, V((-math.sin(a), math.cos(a), 0)) * high * .4
        n = len(points)
        base = V((x, y, z - .01))
        points += [base - side, base + side, base + lean + UP * high]
        faces.append((n, n + 1, n + 2))
        tint += [kit.col("forest"), kit.col("forest"), kit.col(("leaf", "moss", "lime")[int(rand(i, 25) * 2.99)])]
    mesh = kit.bpy.data.meshes.new("reeds")
    mesh.from_pydata(points, [], faces)
    mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.array(tint, np.float32).ravel())
    st.add("reeds", mesh, st.toon, shadow=False)
    st.pond = Mirror(st, (LAKE.x + 1, LAKE.y + .4, WATER), (27, 11), calm=.42, pixels=900)


def build(st: kit.Stage) -> None:
    if MODE:
        from scenes import _veci
        getattr(_veci, "build_" + {"prehled": "items"}.get(MODE, MODE))(st)
        return
    from film.world import Location
    st.place = place = Location(st, "prologue")
    build_lake(st)
    st.cast = cast = {}

    def actor(name, who, scale, at, yaw, start, end, seed, staff=True):
        a = cast[name] = Actor(st, who, scale, seed=seed).at(at, yaw)
        a.span, a.surface = (start, end), "grass"
        if not staff:
            a.do(0, "pose", staff=None)
        return a
    # ---- předání, čtení
    ada = actor("ada", "ada", 1.0, (13.12, -9.6, 0), 180, 0, 5.2, 9, staff=False)
    hero = actor("hero", "hero", 1.0, (12.05, -9.6, 0), 0, 0, 10, 5, staff=False)
    st.tome = tome = Book(st, "ada")
    st.gift = gift = Prop(st, tome)
    ada.do(0, "expression", mouth="smile")
    ada.do(T_GIVE, "give", hero, length=2.0)
    ada.do(3.2, "nod")
    hero.do(0, "watch", ada)
    hero.do(1.0, "expression", mouth="smile", brows=(1.0, 0))
    gift.at(4.0, lambda: gift.mode("read", 1.15))
    hero.do(4.1, "watch", tome_center(gift))
    tome.to("open", 5.2, 1.0, 1.0).to("runes", 7.6, .9, .62).to("glow", 3.0, .6, .8).to("glow", 4.6, .5, 0.0)
    hero.do(T_LEAF, "reach", gift, hand="b", grip="leaf", length=1.75, attack=.4, release=.4)
    tome.to("page", T_LEAF + .45, .95, 1.0)
    hero.do(8.3, "expression", eyes="wide", mouth="o", brows=(2.2, 0))
    st.page_light = vfx._lamp(st, (0, 0, 0), "cyan", .12)
    # ---- knížka na pařezu
    st.model("event_stump", STUMP, 20, .9)
    st.stump_top = .45
    lender = actor("lender", "hero", 1.0, STUMP + V((-.57, .08, 0)), 0, 10, 14.4, 7, staff=False)
    kid = actor("kid", "child", .6, STUMP + V((.44, 0, 0)), 180, 10, 14.4, 3)
    st.primer = primer = Prop(st, Book(st, "school"))
    primer.thing.glow = .6
    top = STUMP + UP * st.stump_top
    lender.do(9.0, "watch", kid)
    lender.do(T_LAY, "put_down", top + V((.11, 0, 0)), yaw=180, length=1.7)
    lender.do(12.1, "watch", kid)
    lender.do(12.3, "expression", mouth="smile")
    kid.do(9.0, "watch", primer_spot(primer))
    kid.do(9.0, "expression", mouth="smile", brows=(1.5, 0))
    kid.do(T_KID, "pick_up", primer)
    kid.do(13.3, "expression", eyes="happy", mouth="grin")
    kid.do(13.3, "watch", lender)
    # ---- svíčka
    st.box((1.15, .62, .06), TABLE + UP * .74, "bark")
    st.box((.95, .42, .74), TABLE, "umber")
    st.candle = Candle(st, TABLE + V((-.05, .02, .80)), 30, power=1.5)
    st.lantern = Lantern(st, TABLE + V((.95, .55, 1.62)), lit=False)
    st.box((.06, .06, 1.75), TABLE + V((1.35, .55, 0)), "bark")
    st.box((.46, .05, .05), TABLE + V((1.13, .55, 1.63)), "bark")
    Thing(st, "mug", TABLE + V((.36, -.06, .80)), 200)
    Book(st, "grimoire", TABLE + V((-.38, .03, .80)), 14)
    keeper = actor("keeper", "ada", 1.0, TABLE + V((0, .60, 0)), -90, 14.4, 17, 4)
    keeper.do(14.0, "watch", st.candle.tip())
    keeper.do(14.45, "reach", Spot(st.candle.tip() + V((-.026, .012, .012)), (-.6, .8, .5), (.55, -.75, -.4), tip=True, curl=(16, 20)), hand="b", length=1.75, attack=.7, release=.5)
    st.candle.light(T_LIGHT)
    st.lantern.light(T_LIGHT + .75)
    keeper.do(T_LIGHT + .25, "expression", mouth="smile", eyes="half")
    # ---- střep
    finder = actor("finder", "hero", 1.0, (9.5, -12.55, 0), -90, 17, 22, 5)
    st.shard = shard = Prop(st, Thing(st, "shard", (9.40, -12.99, .045), scale=1.45, sheen=.9))
    shard.thing.root.rotation_euler = (math.radians(90), 0, math.radians(70))
    shard.pose = shard.thing.root.matrix_basis.copy()
    shard.thing.glow = .7
    finder.do(16.5, "watch", V((9.4, -12.99, 0)))
    finder.do(T_PICK, "pick_up", shard, hand="b")
    shard.at(18.75, lambda: shard.mode("show", .8))
    finder.do(18.8, "watch", shard_center(shard))
    finder.do(19.3, "expression", eyes="wide", mouth="o", brows=(1.8, 0))
    finder.do(20.65, "watch", None)
    finder.do(20.7, "stow")
    finder.do(20.9, "expression", mouth="smile")
    # ---- dveře věže
    st.box((1.62, .36, 2.42), (13.5, -4.66, 0), "slate")
    st.box((1.10, .06, 2.10), (13.52, -4.87, .05), "tan")
    st.inside = Lantern(st, (13.78, -4.975, 1.62), power=1.2)
    st.door = door = Door(st, (12.95, -5.06, .05), 0)
    guest = actor("guest", "hero", 1.0, (13.96, -5.74, 0), 100, 22, 25.4, 8)
    guest.do(21.6, "watch", door.world((.92, -.1, 1.0)))
    guest.do(T_DOOR - .1, "reach", door.ring_spot(), hand="b", length=3.4, attack=.62)
    guest.do(T_DOOR + .95, "step", (-.42, .26), speed=.44)
    door.to("angle", T_DOOR + .95, 1.9, 42.0).to("glow", T_DOOR + .3, .5, 1.0)
    guest.do(24.0, "watch", V((13.6, -4.9, 1.3)))
    st.hall = vfx._lamp(st, (13.55, -5.02, 1.25), "amber", .25)
    st.hall.data.use_shadow = st.inside.flame.fire.lamp.data.use_shadow = False
    # ---- loďka
    st.boat = boat = Boat(st, (194.8, 2.0, WATER), 0)
    ferry = actor("ferry", "town_sailor", 1.0, boat.deck(-1.45, .02), 0, 25.4, 29.2, 4)
    rider = actor("rider", "hero", 1.0, boat.deck(.55, 0), 0, 25.4, 29.2, 6)
    st.pole = Thing(st, "pole")
    rider.do(25.0, "watch", V((203, 1, 1.4)))
    rider.do(27.4, "watch", ferry)
    rider.do(27.7, "expression", mouth="smile")
    # ---- tůň
    y = 4.55
    seer = actor("seer", "hero", 1.0, (204.4, y, shore(204.4, y)), -90, 29.2, 34, 5, staff=False)
    seer.do(28.0, "kneel", length=.3)
    seer.do(28.5, "watch", V((204.45, y - .8, WATER)))
    seer.do(29.3, "reach", Spot((204.30, y - .36, WATER + .005), (0, 0, 1), (.1, -1, -.25), curl=(8, 10)), hand="b", length=1.95, attack=.85, release=.5)
    seer.do(32.35, "expression", eyes="wide", mouth="o", brows=(3.0, -1.5))
    seer.do(33.05, "gasp", length=1.0)
    st.ghost = Creature(st, "undefined_behavior", scale=.8, seed=2).at((205.25, y + 1.6, shore(205.25, y + 1.6)), facing=-105)
    st.pond.only(st.ghost)
    # ---- runa
    scribe = actor("scribe", "hero", 1.0, (7.9, -9.7, 0), -60, 34, 40, 6, staff=False)
    air = basis(UP, V((.45, -.86, .12)), V((7.70, -10.20, 1.06)))
    st.rune = RuneStroke(st, air, lines=SIGN, size=.36, color="ice", light=.3)
    scribe.do(33.5, "watch", V((7.70, -10.2, 1.06)))
    scribe.do(34.05, "reach", st.rune.spot(fingers=(.15, 1, .1), behind=True), hand="b", length=2.75, attack=.5, release=.5)
    st.seal = RuneStroke(st, lambda: chest_frame(scribe), lines=SIGN, size=.19, color="ice", width=.008, light=.6)
    st.pour = Pour(st, lambda: pour_path(scribe), "ice", width=.026, light=.5)
    scribe.do(36.45, "pose", length=2.6, blend=.7, staff=None, arm_b=(48, 78, 6, 34), wrist_b=(-10, 60), hand_b="open")
    scribe.do(36.9, "watch", chest_spot(scribe))
    scribe.do(38.9, "watch", None)
    scribe.do(38.9, "expression", mouth="smile", eyes="half")


def tome_center(prop):
    return lambda: prop.where()


primer_spot = shard_center = tome_center


def chest_frame(actor):
    """Znak leží na látce hábitu na prsou."""
    m = actor._chest_w
    out = (m.to_3x3() @ V((0, -1, .12))).normalized()
    at = m @ V((0, -(actor.dims["torso"][1] * .5 + 3.4), actor.chest_h * .30))
    return basis(m.to_3x3() @ UP, out, at)


def chest_spot(actor):
    return lambda: chest_frame(actor).translation


def pour_path(actor):
    palm, chest = actor.hand_world("b"), chest_frame(actor)
    out = chest.to_3x3() @ V((0, 0, 1))
    return [palm + out * .03 + UP * .03, palm.lerp(chest.translation, .45) + out * .11 + UP * .02, chest.translation + out * .012]


def frame(st: kit.Stage, t: float) -> None:
    if MODE:
        from scenes import _veci
        getattr(_veci, "frame_" + {"prehled": "items"}.get(MODE, MODE))(st, t)
        return
    cast = st.cast
    if not hasattr(st, "begun"):
        st.begun = True
        st.gift.at(0, lambda: st.gift.take(cast["ada"]))
        st.primer.at(9.35, lambda: st.primer.take(cast["lender"]))
    for a in cast.values():
        a.visible = a.span[0] - .72 <= t < a.span[1] - .02
    for prop, (start, end) in ((st.gift, (0, 10)), (st.primer, (10, 14.4)), (st.shard, (17, 22))):
        prop.hidden = prop.hidden or not start - .02 <= t < end - .02
        if abs(t - start) < .02:
            prop.hidden = False
    # ---- světlo
    if t < 14.4 or 17 <= t < 25.4:
        st.place.daylight()
        st.grade((1, 1, 1))
    elif t < 17:
        st.place.daylight(.34, 1.4)
        st.grade((.62, .60, .86))
        st.sky("plum", "navy", "violet")
    elif t < 34:
        st.place.daylight()
        st.sky("ice", "sky", "mint")
        st.fog(.55, 14, 70, "mint")
        st.grade((.95, 1.0, 1.0))
    else:
        st.night(moon_azimuth=215, moon_height=40, strength=.9)
    st.rimlight(-15 if t < 10 else 130, 30, "cream" if t < 34 else "ice", .8 if t < 10 else .5)
    # ---- děje
    st.shard.tune["spin"] = .55 * math.sin((t - 19.3) * 2.6) * ramp(t, 19.2, 19.6) * (1 - ramp(t, 20.5, 20.8))
    page = st.gift.where()
    st.page_light.location = page + UP * .10
    st.page_light.data.energy = .55 * st.tome.runes * (t < 10)
    st.hall.data.energy = 11 * ramp(st.door.angle, 3, 45) * (22 <= t < 25.4) * (1 + .1 * noise(t * 5, 3))
    boat(st, t)
    pond(st, t)
    rune(st, t)
    camera(st, t)


def boat(st, t: float) -> None:
    b, cast = st.boat, st.cast
    w = clamp((t - T_BOAT) / 3.8)
    x = 194.3 + 3.3 * w + .10 * math.sin(max(0, t - T_BOAT) * 2.2)
    b.place((x, 2.0 + .25 * w, WATER), 3 * w)
    if abs(t - T_BOAT + .5) < .02:
        ferry, rider = cast["ferry"], cast["rider"]
        ferry.at(b.deck(-1.45, .02), 3 * w)
        rider.at(b.deck(.55, 0), 3 * w)
        ferry.ride(b)
        rider.ride(b)
    push = math.sin((t - T_BOAT) * 2.2 + .6)                          # bidlo: zapíchne za záď, opře se, vytáhne
    top = b.world((-1.22 + .10 * push, .14, 1.34 + .05 * push))
    foot = b.world((-1.75 - .26 * push, -.80, -.72 + .18 * max(0, -push)))
    axis = (top - foot).normalized()
    st.pole.root.matrix_world = basis(b.root.matrix_world.to_3x3() @ V((1, 0, 0)), axis, top - axis * .70)
    st.pole.show(24.5 < t < 29.2)
    if abs(t - T_BOAT + .3) < .02:
        ferry = cast["ferry"]
        rail = Spot((0, 0, 0), (0, 0, 1), base=st.pole.base())
        for which, z, way in (("b", .02, (0, 1, 0)), ("a", .19, (0, 1, 0))):
            hold(ferry, which, rail, wrap((0, 0, z), (0, 0, 1 if which == "b" else -1), way, .02))
    if 25.4 < t < 29.2 and int(t * 24) % 16 == 0:
        st.pond.ring(b.world((-1.75 - .25 * push, -.8, 0)), .9)
        st.emit("water", pos=tuple(b.world((-1.8, -.8, 0))), strength=.35, action="wade")
    if abs(t - 26.9) < .02:
        b.nudge(roll=9, pitch=-3)
    if int(t * 24) % 7 == 0 and 24.8 < t < 29.2:
        st.pond.ring(b.world((2.1, .25 * (-1) ** int(t * 5), 0)), .35)


def pond(st, t: float) -> None:
    seer = st.cast["seer"]
    if abs(t - 30.46) < .02:
        st.pond.ring((204.30, 4.19), 1.3)
        st.emit("water", pos=(204.4, 4.3, WATER), strength=.45, action="drip")
    if abs(t - 33.0) < .02:
        st.pond.ring((204.75, 4.0), 1.8)
        st.emit("water", pos=(204.7, 4.0, WATER), strength=.4, action="drop")
    st.pond.calm = .42 - .3 * ramp(t, 31.4, 32.3) * (1 - ramp(t, 33.0, 33.1))
    flick = noise(t * 21, 3) > -.25 if t < 32.3 or t > 33.1 else True
    st.ghost.visible = 31.75 <= t < 33.45 and flick


def rune(st, t: float) -> None:
    st.rune.amount = ramp(t, 34.6, 36.45)
    st.rune.fade = 1 - ramp(t, 36.85, 37.3)
    st.rune.flare = .5 * ramp(t, 36.4, 36.7) * (1 - ramp(t, 36.8, 37.2))
    st.pour.flow = ramp(t, 37.05, 37.35) * (1 - ramp(t, 38.0, 38.35))
    st.pour.head = ramp(t, 37.05, 37.55)
    st.seal.amount = ramp(t, 37.5, 38.2)
    st.seal.soaked = ramp(t, 38.45, 39.7)
    st.seal.flare = .9 * ramp(t, 38.0, 38.3) * (1 - ramp(t, 38.4, 39.0))
    if abs(t - 34.6) < .02 or abs(t - 38.2) < .02:
        st.emit("sparkle", pos=tuple(st.cast["scribe"].chest_world()), strength=.5, element="ice")


def camera(st, t: float) -> None:
    start, end, a0, a1, b0, b1, fov = next((s for s in SHOTS if s[0] - .01 <= t < s[1] - .01), SHOTS[-1])
    if start < t + .01 and t - start < .04:
        st.cut()
    w = clamp((t - start) / (end - start))
    w = w * .8 + .2 * w * w * (3 - 2 * w)
    st.camera(V(a0).lerp(V(a1), w), V(b0).lerp(V(b1), w), fov=fov)
    st.fade(max(1 - ramp(t, 0, .6), ramp(t, 39.45, 39.95)))
    if t > 39.9 and not hasattr(st, "told"):
        st.told = True
        print("ODRAZ", report(st), flush=True)

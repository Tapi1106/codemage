"""Kontrolní režimy zkoušky rekvizit bez arény (rovná zem). Listy skládá props_gallery.py.

VECI=prehled   každá věc ze tří stran, po dvou snímcích na pohled
VECI=kontakt   ruce na předmětech: jednotlivé úchopy a gesta zblízka (KONTAKT = seznam pohledů)
"""
import math

from film import kit
from film.puppet import Actor, Prop
from film.props import Boat, Book, Candle, Door, Flag, Gate, Lantern, Sheet, Shutter, Target, Thing, Wheel
from film.touch import Spot, basis

V, UP = kit.Vector, kit.Vector((0, 0, 1))
STEP = 8.0

#: Věci v přehledu: (jméno, tovární funkce(st, místo), výška středu, vzdálenost kamery, úhly kamery)
def _book(kind):
    def make(st, at):
        book = Book(st, kind)
        book.scene_at = V(at) + UP * 0.35
        return book
    return make


ITEMS = (
    ("book_grimoire", _book("grimoire"), .35, .95, (-38, 142, 0)),
    ("book_school", _book("school"), .35, .72, (-38, 142, 0)),
    ("book_ada", _book("ada"), .35, .80, (-38, 142, 0)),
    ("candle", lambda st, at: Candle(st, at, lit=True, power=.6), .08, .56, (-30, 60, 200)),
    ("lantern", lambda st, at: Lantern(st, V(at) + UP * .45, lit=True, power=1.2), .32, .66, (-30, 60, 200)),
    ("mug", lambda st, at: Thing(st, "mug", at), .05, .40, (-30, 60, 200)),
    ("bowl", lambda st, at: Thing(st, "bowl", at), .03, .42, (-30, 60, 200)),
    ("sheet", lambda st, at: Sheet(st, V(at) + UP * .02), .02, .5, (-20, 40, 170)),
    ("shard", lambda st, at: Thing(st, "shard", V(at) + UP * .08, sheen=.8), .08, .40, (-30, 60, 200)),
    ("crystal", lambda st, at: Thing(st, "crystal", at, sheen=.5), .95, 5.0, (-25, 45, 200)),
    ("target", lambda st, at: Target(st, at), .8, 3.6, (-25, 60, 200)),
    ("dummy", lambda st, at: Target(st, at, model="dummy"), .9, 3.8, (-25, 60, 200)),
    ("wheel", lambda st, at: Wheel(st, at), .75, 3.4, (-25, 60, 200)),
    ("wheel16", lambda st, at: Wheel(st, at, model="wheel16"), .75, 3.4, (-25, 60, 200)),
    ("practice_stone", lambda st, at: Thing(st, "practice_stone", at), .45, 2.8, (-25, 60, 200)),
    ("flag", lambda st, at: Flag(st, at), 1.1, 4.0, (-25, 30, 200)),
    ("boat", lambda st, at: Boat(st, V(at) + UP * .16, 0), .3, 9.0, (-30, 55, 200)),
    ("pole", lambda st, at: Thing(st, "pole", V(at) + UP * 2.63), 1.8, 7.0, (-25, 60, 200)),
    ("door", lambda st, at: Door(st, V(at) + V((-.55, 0, .06)), angle=38), 1.15, 5.8, (-28, 24, 196)),
    ("gate", lambda st, at: Gate(st, at), 1.45, 8.4, (-25, 35, 200)),
    ("shutter", lambda st, at: Shutter(st, V(at) + UP * 1.2, angle=24), .85, 2.8, (-25, 50, 200)),
)


def lights(st: kit.Stage) -> None:
    st.ground(size=400.0, cells=100, color=lambda x, y: "slate" if (int(x // 4) + int(y // 4)) % 2 else "dusk")
    st.sun(azimuth=-55.0, height=48.0, color="cream", power=1.0)
    st.sky("ash", "mist")
    st.fog(0.5, 25.0, 90.0, "ash")
    st.rimlight(130, 30, "ice", .8)
    st.scene.render.resolution_x = round(st.scene.render.resolution_y * 4 / 3)


def orbit(st, centre, angle, distance, lift, fov=30):
    a = math.radians(angle)
    st.camera(V(centre) + V((math.sin(a), -math.cos(a), 0)) * distance + V((0, 0, lift)), V(centre), fov=fov)


# ================================================================================================ přehled
def build_items(st: kit.Stage) -> None:
    lights(st)
    st.items = [make(st, (i * STEP, 0, 0)) for i, (_, make, *_r) in enumerate(ITEMS)]


def frame_items(st: kit.Stage, t: float) -> None:
    k = min(len(ITEMS) * 3 - 1, round(t * st.fps) // 2)
    i, view = divmod(k, 3)
    name, _, high, far, angles = ITEMS[i]
    thing = st.items[i]
    centre = V((i * STEP, 0, high))
    if name.startswith("book"):
        thing.open, thing.page, thing.glow, thing.runes = (1.0, 1.0, 0, .9) if view == 2 else (0.0, 0.0, 1.0, 0)
        pose = basis(UP, (0, -1, 0)) if view < 2 else basis((0, .82, .57), (0, -.57, .82))
        pose.translation = thing.scene_at - pose @ thing.extent()[0]
        thing.root.matrix_world = pose @ thing.frame()
        orbit(st, centre, angles[view], far * (1.0 if view < 2 else 1.25), far * (.22 if view < 2 else .5))
        return
    for item in (thing,):
        if hasattr(item, "glow"):
            item.glow = 1.0 if view < 2 else 0.0
    if name == "sheet":
        thing.runes = 1.0
    if name == "shutter":
        thing.angle = 24 + view * 25
    orbit(st, centre, angles[view], far, far * (.30 if name != "sheet" else .8))


# ================================================================================================ kontakt
#: (název, čas, na co se kamera dívá, úhel, vzdálenost, výška kamery). Cíl = jméno věci, nebo (postava, ruka).
KONTAKT = (
    ("strep_sahá", 1.25, "shard", -50, .95, .35), ("strep_drzi", 1.5, "shard", -50, .75, .25), ("strep_zvedl", 1.75, "shard", -50, .8, .25),
    ("strep_prohlizi", 3.6, "shard", -35, 1.1, .1), ("strep_opasek", 5.05, "shard", -35, 1.0, .1), ("strep_schovan", 5.6, ("hero1", "b"), -35, 1.1, .1),
    ("kniha_u_hrudi", 1.6, "ada_book", 45, 1.15, 0.2), ("podava", 2.75, "ada_book", 0, 1.6, 0.45), ("oba_drzi", 3.12, "ada_book", 0, 1.6, 0.45), ("prevzal", 3.9, "ada_book", -38, 1.6, .3),
    ("cte", 6.2, "ada_book", -50, 1.6, 0.35), ("list_uchop", 7.35, "ada_book", -52, 1.1, 1.0), ("list_pul", 7.8, "ada_book", -52, 1.1, 1.0), ("list_konec", 8.3, "ada_book", -52, 1.1, 1.0),
    ("zem_kniha", 1.35, "school_book", 40, .95, .4), ("dite_nese", 3.4, "school_book", 40, 1.2, .1),
    ("stul_beru", 1.4, "grimoire", 35, 1.2, .5), ("stul_zved", 1.85, "grimoire", 35, 1.3, .4), ("stul_kladu", 5.0, "grimoire", 35, 1.2, .5), ("stul_pousti", 5.4, "grimoire", 35, 1.2, .5),
    ("dlan_kamen", 1.65, ("hero3", "b"), 68, 1.1, 0.35), ("dlan_dvere", 1.7, ("ada3", "b"), 122, 1.0, 0.25), ("dvere_tlaci", 3.0, ("ada3", "b"), 122, 1.7, 0.4),
)


def build_kontakt(st: kit.Stage) -> None:
    lights(st)
    st.who, st.props = who, props = {}, {}
    # A: střep ze země, prohlídka, za opasek
    hero = who["hero1"] = Actor(st, "hero", seed=5).at((0, 0, 0), -90)
    props["shard"] = Prop(st, Thing(st, "shard", (-.08, -.42, .031), sheen=.8))
    shard = props["shard"]
    shard.thing.root.rotation_euler = (math.radians(90), 0, math.radians(70))
    shard.pose = shard.thing.root.matrix_basis.copy()
    hero.do(.4, "pick_up", shard, hand="b")
    shard.at(3.0, lambda: shard.mode("show", .7))
    hero.do(4.4, "stow")
    # B: Ada podá knihu hrdinovi, ten ji otevře a otočí list
    ada = who["ada1"] = Actor(st, "ada", seed=9).at((9.45, 0, 0), 0)
    hero2 = who["hero2"] = Actor(st, "hero", seed=4).at((10.5, 0, 0), 180)
    book = Book(st, "ada")
    props["ada_book"] = given = Prop(st, book)
    hero2.do(0, "pose", staff=None)
    ada.do(2.0, "give", hero2)
    given.at(4.8, lambda: given.mode("read", .9))
    book.to("open", 5.0, 1.0, 1.0).to("runes", 5.6, .8, .8)
    hero2.do(6.9, "reach", given, hand="b", grip="leaf", length=1.75, attack=.4, release=.4)
    book.to("page", 7.35, .95, 1.0)
    # C: dítě zvedne knížku ze země
    kid = who["kid"] = Actor(st, "child", .6, seed=3).at((20, 0, 0), -90)
    props["school_book"] = Prop(st, Book(st, "school", (20, -.34, 0), 12))
    kid.do(.4, "pick_up", props["school_book"])
    # D: grimoár ze stolu a zase na něj
    st.box((1.2, .6, .06), (30, -.62, .76), "clay")
    st.box((1.0, .45, .76), (30, -.62, 0), "umber")
    reader = who["reader"] = Actor(st, "hero", seed=7).at((30, 0, 0), -90)
    props["grimoire"] = Prop(st, Book(st, "grimoire", (30, -.56, .82), 0))
    reader.do(0, "pose", staff=None)
    reader.do(.4, "pick_up", props["grimoire"])
    reader.do(3.8, "put_down", V((30.05, -.58, .82)))
    # E: dlaň na kameni a na dveřích
    rock = Thing(st, "practice_stone", (40.1, -.62, 0), 180)
    who["hero3"] = Actor(st, "hero", seed=8).at((40, 0, 0), -90)
    who["hero3"].do(.4, "reach", Spot((0, -.235, .56), (0, -1, .35), (.1, .1, 1), base=rock.base()), hand="b", length=3, attack=.7)
    door = st.door = Door(st, (50, -.6, 0), 180)
    who["ada3"] = Actor(st, "ada", seed=2).at((49.35, 0, 0), -90)
    who["ada3"].do(.4, "reach", door.push_spot(1.05, .72), hand="b", length=3.6, attack=.7)
    door.to("angle", 2.0, 1.6, -11.0)
    st.first = True


def frame_kontakt(st: kit.Stage, t: float) -> None:
    if st.first:
        st.first = False
        st.props["ada_book"].at(0.0, lambda: st.props["ada_book"].take(st.who["ada1"]))
    k = next((k for k, shot in enumerate(sorted(KONTAKT, key=lambda s: s[1])) if round(t * 24) <= round(shot[1] * 24)), len(KONTAKT) - 1)
    _, _, target, angle, far, lift = sorted(KONTAKT, key=lambda s: s[1])[k]
    at = st.props[target].where() if isinstance(target, str) else st.who[target[0]].hand_world(target[1])
    orbit(st, at, angle, far, lift, 32)


# ================================================================================================ zrcadlo
#: (čas, kamera, cíl, zorný úhel)
ZRCADLO = ((1.0, (-1.9, -3.9, 1.35), (.05, -.1, .15), 44), (2.2, (.35, -2.9, .62), (.1, .0, -.12), 46), (3.2, (.25, -1.9, 1.75), (.12, -.55, .0), 44),
           (4.2, (8.9, -4.2, 1.35), (8.1, 0, .95), 38), (5.0, (8.1, -1.7, 1.15), (8.0, 0, .95), 40))


def build_zrcadlo(st: kit.Stage) -> None:
    from film.creature import Creature
    from film.mirror import Mirror
    lights(st)
    st.scene.render.resolution_x = round(st.scene.render.resolution_y * 1280 / 544)
    st.hero = Actor(st, "hero", seed=5).at((0, .55, 0), -90)
    st.hero.do(0, "pose", staff=None)
    st.hero.do(0, "kneel", length=.05)
    st.hero.do(0, "watch", V((.1, -.7, 0)))
    st.pond = Mirror(st, (0, -1.0, .03), (3.6, 2.4))
    for x, y in ((-1.8, -.6), (1.7, -1.6), (-1.2, .3), (1.5, .25), (-1.75, -1.9)):
        st.model("rock", (x, y, 0), x * 90, .5)
    st.model("tree_1", (-2.6, 3.2, 0), 20, 1.0)
    st.ghost = Creature(st, "undefined_behavior", seed=2).at((1.05, 2.3, 0), facing=-100)
    st.pond.only(st.ghost)
    st.crystal = Thing(st, "crystal", (8, 0, 0), 0, sheen=.5)
    w, h = st.crystal.meta["window"]
    away = kit.Matrix.Translation((60, 20, 1.1)) @ kit.Matrix.Rotation(math.radians(90), 4, "X")
    st.glass = Mirror(st, size=(w * 1.02, h * 1.02), kind="glass", through=away, calm=.5, strength=.92,
                      frame=st.crystal.root.matrix_world @ kit.Matrix.Translation(st.crystal.pivot["window"] if "window" in st.crystal.pivot else V((0, -.345, .95))) @ kit.Matrix.Rotation(math.radians(90), 4, "X"))
    st.far = Actor(st, "child", .6, seed=3).at((60.05, 21.6, 0), -90)
    st.model("tree_0", (59, 24, 0), 20, 1.0)


def frame_zrcadlo(st: kit.Stage, t: float) -> None:
    if abs(t - 1.5) < .02 or abs(t - 2.8) < .02:
        st.pond.ring((.15, -.55), 1.0)
    shot = next((s for s in ZRCADLO if t <= s[0] + .02), ZRCADLO[-1])
    st.camera(*shot[1:3], fov=shot[3])


def build_mapa(st: kit.Stage) -> None:
    from film.world import Location
    st.f = Location(st, "prologue")
    import bpy
    g = bpy.context.evaluated_depsgraph_get()
    for x in (12.4, 13, 13.5, 14, 14.6):
        print("VEZ", x, [tuple(round(v, 3) for v in st.scene.ray_cast(g, V((x, -9, z)), V((0, 1, 0)))[1]) for z in (.2, .6, 1.2, 2.4)])
    for o in st.f.objects:
        if o.name.startswith("FILMWATER"):
            p = [o.matrix_world @ V(v.co) for v in o.data.vertices]
            print("VODA", [(round(min(q[k] for q in p), 2), round(max(q[k] for q in p), 2)) for k in range(3)])
            print(sorted({(round(q.x), round(q.y)) for q in p}))


def frame_mapa(st: kit.Stage, t: float) -> None:
    at, look, fov = [((13.5, -12.6, 34), (13.5, -12.5, 0), 48), ((13.5, -13, 4), (13.5, -21, 1.5), 60), ((13.5, -16, 3), (13.5, -4, 1), 60), ((9, -9, 2.2), (20.5, -8.5, 1), 60)][min(3, round(t * 24))]
    st.camera(at, look, fov=fov)

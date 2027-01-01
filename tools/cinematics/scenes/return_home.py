"""Návrat domů – po pádu Generického Mága se učeň vrací do Vesnice Proměnných (příběhový film, 65 s).

Úvodní film skončil tím, že světla zhasínala. Tady se první vrátí – a rozsvítí ho samo dítě, bez jediného učňova kouzla.
Hrdina má chuť pomoct, ale nechá ho. Od jedné lucerny se pak rozsvítí celá ves.

Místo: vesnice, políčko 8/12, poloměr 60 m (tatáž mapa jako village@20_27, jen menší výřez), za ní krajina z mapy světa.
Lucerna u západní zdi domu (27,95 / −12,5 / 51,6; dům zabírá x 28–31, y −11…−14), dítě stojí 2 m jižně od ní čelem k ní,
obelisk (24,5 / −14,5), bedna (25,5 / −14,5), studna (20,5 / −16,5), stánek (24,5 / −12,5), brána v hradbě (31,5 / −16,5),
most x 32–34, cesta k východu po y = −16,5. Slunce právě zapadlo na jihozápadě, na východě nad obzorem nízký měsíc
(vidět skrz bránu v záběru 2). Během filmu se smráká až do hvězdné noci.

   0,0–6,2   K BRÁNĚ: nízko a pomalu za učněm po cestě a mostku k bráně; nad hradbou střechy a dohořívající západ.
   6,2–10,6  DOMA: učeň zepředu, za ním brána a v ní měsíc. Usměje se, pak uvidí tmavé lampy a úsměv mu zhasne.
  10,6–16,0  TMAVÁ NÁVES: z cesty přes obelisk: stařešina sáhne na zhaslý obelisk a zavrtí hlavou, pekařka pokrčí rameny.
  16,0–20,0  DÍTĚ A LUCERNA: zpoza dítěte od cesty: od lucerny dolů na dítě, které k ní vzhlíží.
  20,0–24,2  DLANĚ: zprava zepředu nízko: miska z dlaní, nad ní tvář; jiskra se ukáže, zaprská a zhasne.
  24,2–27,4  ZKLAMÁNÍ: tvář dítěte zleva zepředu, povolená ramena, povzdech.
  27,4–31,8  UČEŇ SE ZADRŽÍ: učeň na cestě zprava zepředu; hůl se rozzáří, udělá půlkrok – a pak ji skloní a počká.
  31,8–35,3  PODRUHÉ: dítě z profilu zprava, nízko; zavře oči, nadechne se, v dlaních se zrodí runa.
  35,3–38,0  RUNA K LAMPĚ (vrchol): přes levé rameno učně – runa vystoupá z dlaní k lucerně a ta vzplane.
  38,0–41,6  TVÁŘ VE SVĚTLE: úžas, smích, výskok.
  41,6–45,4  KDO TO VIDĚL: přes pravé rameno učně – dítě se otočí k němu, nad hlavou mu svítí lucerna; ostrost z ramene na dítě.
  45,4–48,4  ÚSMĚV: tvář učně zleva, přikývne.
  48,4–54,0  SVĚTLO BĚŽÍ VSÍ: jízda od lucerny napříč návsí; obelisk, okna, další lampy; lidé se otáčejí.
  54,0–57,2  LIDÉ: stařešina a pekařka v modrém světle obelisku, otočí se k dítěti, děti skáčou.
  57,2–59,8  DLANĚ PODRUHÉ: stejný úhel jako poprvé, teď v nich světlo zůstalo; v pozadí svítící náves.
  59,8–65,0  NAD STŘECHY: učeň došel k dítěti pod lampu; od cesty jeřáb vzhůru a švenk nad rozsvícenou ves pod hvězdami.

Stav: stilly všech záběrů a lint --dry prošly (zbylé nálezy jsou dotyky okraje u davu a velká hlava dítěte v detailech).
Zbývá: rychlý náhled (--fast) a prohlídka pásů v pohybu dělá hlavní agent; světlo a stíny až po schválení pohybu.
"""
from __future__ import annotations

import math

import bpy
import numpy as np

from film import fx, kit
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, pulse, ramp, rand
from film.world import Location

from scenes import _krajina as kraj, _svet as svet
from scenes._lide import Crowd

META = {
    "id": "return_home", "duration": 65.0, "order": 250,
    "title": {"cs": "Návrat domů", "en": "Coming Home"},
    "trigger": "boss_defeated:generic_mage",
    "locations": [("village", 8, 12, 60)],
    "captions": [
        (1.0, 4.8, "Věž Šablon je volná.", "The Tower of Templates is free."),
        (6.6, 10.2, "Doma. Tady to všechno začalo.", "Home. This is where it all began."),
        (11.4, 15.4, "Jenže i tady světla zhasla.", "But here, too, the lights have gone out."),
        (38.6, 41.6, "Svítí! Ono to svítí!", "It's glowing! It's really glowing!"),
        (49.4, 53.6, "Stačí jedno světlo, aby se probudila ostatní.", "One light is enough to wake all the others."),
        (60.6, 64.2, "Teď zbývá jen Jádro.", "Now only the Core remains."),
    ],
    "sound": {"music": {"file": "village.ogg", "gain": 0.5, "fade_in": 1.5, "fade_out": 2.0}},
}

V = kit.Vector

#: Začátky záběrů.
GATE, HOME, SQUARE, CHILD, PALMS, SIGH, HOLD, AGAIN, TOLAMP, FACE, SEEN, SMILE, SPREAD, FOLK, PALMS2, RISE = (
    0.0, 6.2, 10.6, 16.0, 20.0, 24.2, 27.4, 31.8, 35.3, 38.0, 41.6, 45.4, 48.4, 54.0, 57.2, 59.8)
SHOTS = (GATE, HOME, SQUARE, CHILD, PALMS, SIGH, HOLD, AGAIN, TOLAMP, FACE, SEEN, SMILE, SPREAD, FOLK, PALMS2, RISE)
END = META["duration"]

GROUND = 49.75
LAMP = V((27.95, -12.5, 51.6))
OBELISK = V((24.5, -14.5, 52.95))
KID = V((27.2, -14.6, GROUND))              # dítě 2 m jižně od lucerny, čelem k ní (70°)
STAND = V((26.4, -17.4, GROUND))            # kde se učeň zastaví na cestě (čelem k dítěti ≈ 74°)
NEAR = V((26.5, -15.5, GROUND))             # kam nakonec přijde k dítěti
FACING = 70.0                               # kam se dítě dívá, když stojí čelem k lucerně
FIZZ = 22.6                                 # první jiskra zhasne
BORN = 34.0                                 # runa se zrodí v dlaních
LIFT = 35.3                                 # a vystoupá
IGNITE = 36.5                               # lampa vzplane
WAVE = SPREAD + 0.35                        # světlo se rozběhne vsí


# ---- ves --------------------------------------------------------------------------------------------------
class Town(svet.Village):
    """Vesnice z menšího výřezu mapy: stejná světla po domech jako ve _svet.Village, stromy má už vývoz, kolem krajina do dálky."""

    def __init__(self, st) -> None:
        self.st = st
        self.place = place = Location(st, "village", (8, 12), 60, light=False, max_lamps=24)
        self.probe = svet.Probe(st, place.objects)
        self.world = next(o for o in place.objects if o.type == "MESH" and o.name.startswith("FILMWORLD"))
        self.rows = svet._read_map("world.txt")
        self.lights = []
        self._windows()
        self._lanterns()
        self.smoke = svet.Smoke(st, [c for c in self._chimneys() if (c.xy - V((21, -15))).length < 40])
        place.flora.sway(0.7, (22, -14, GROUND), 40.0)
        for light in self.lights:                             # vzdálená okna svítí jen sklem a září
            if light.lamp is not None and (light.at.xy - V((21, -15))).length > 22:
                bpy.data.objects.remove(light.lamp)
                light.lamp = None
        points = kraj._points(self.world)
        cover = {tuple(c) for c in np.unique(np.floor(points[::7, :2] / 8.0).astype(int), axis=0)}
        self.far = kraj.Far(st, box=(-240, -330, 340, 300))
        self.far.hide_under([cover])


class Moon:
    """Hranatý měsíc s plochými krátery, vždy stejným směrem od kamery (azimut, výška, poloměr ve stupních)."""

    FAR = 430.0

    def __init__(self, st) -> None:
        self.way, self.radius = (356.0, 5.5), 5.0
        verts, faces, colors = [], [], []

        def disc(x, y, r, n, tone, z, turn=0.0) -> None:
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts.extend((x + r * math.cos(turn + k * math.tau / n), y + r * math.sin(turn + k * math.tau / n), z) for k in range(n))
            colors.append((*tone, 1.0))
        disc(0, 0, 1.0, 24, (0.74, 0.62, 0.42), 0.0)
        disc(0.05, 0.05, 0.90, 20, (0.86, 0.75, 0.53), 0.002)
        for k, (x, y, r) in enumerate([(-0.38, 0.30, 0.25), (0.28, 0.44, 0.15), (0.10, -0.10, 0.20), (-0.50, -0.30, 0.15), (0.50, -0.02, 0.11),
                                       (0.30, -0.52, 0.22), (-0.10, -0.62, 0.10)]):
            disc(x, y, r, 7 + k % 3, (0.58, 0.49, 0.36), 0.004, k * 0.7)
        mesh = bpy.data.meshes.new("mesic")
        mesh.from_pydata(verts, [], faces)
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        for poly, color in zip(mesh.polygons, colors):
            for loop in poly.loop_indices:
                layer.data[loop].color = color
        mat = bpy.data.materials.new("FilmMoonHome")          # svítí sám, mlha na něj nesahá
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        self.obj = st.add("mesic", mesh, mat, shadow=False)
        st.tickers.append(self)

    def tick(self, st) -> None:
        a, h = (math.radians(x) for x in self.way)
        way = V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
        self.obj.matrix_world = kit.Matrix.Translation(st.cam.matrix_world.translation + way * self.FAR) \
            @ (-way).to_track_quat("Z", "Y").to_matrix().to_4x4() @ kit.Matrix.Scale(self.FAR * math.tan(math.radians(self.radius)), 4)


# ---- lidé -------------------------------------------------------------------------------------------------
def people(st) -> None:
    st.crowd = c = Crowd(st)
    # ---- učeň: přes mostek branou domů, na cestě se zastaví
    st.hero = hero = Actor(st, "hero", seed=5).at((37.4, -16.42, GROUND), 180)
    hero.do(0.0, "walk_to", [V((29.7, -16.42, GROUND)), STAND], speed=1.12)      # brána je široká 1,4 m (y −17,25 až −15,85): středem a zahnout až za ní
    hero.do(HOME + 0.7, "expression", mouth="smile", brows=(0.8, -0.4))
    hero.do(HOME + 2.6, "expression", mouth="neutral", brows=(0.5, -0.9))
    hero.do(SQUARE + 1.0, "turn_to", KID)
    hero.do(HOLD + 0.2, "expression", mouth="neutral", brows=(0.4, -1.0))
    hero.do(HOLD + 0.1, "step", (0.32, 0.0))
    hero.do(HOLD + 3.2, "step", (-0.26, 0.0))
    hero.do(HOLD + 2.7, "expression", mouth="smile", brows=(0.6, -0.3))
    hero.do(AGAIN + 1.0, "expression", eyes="wide", brows=(1.0, -0.4), mouth="neutral")
    hero.do(SEEN, "expression", mouth="smile", brows=(0.7, -0.2))
    hero.do(SMILE + 0.5, "expression", mouth="smile", eyes="happy", brows=(0.9, -0.3), length=2.4)
    hero.do(SMILE + 0.9, "nod", length=0.9)
    hero.do(SPREAD + 0.8, "walk_to", NEAR, speed=0.9, then=KID)
    hero.do(FOLK, "expression", mouth="smile", brows=(0.6, -0.2))
    hero.do(RISE + 0.9, "nod", length=0.8)

    # ---- dítě pod lucernou
    st.child = child = Actor(st, "child", seed=8).at(KID, FACING)
    child.do(CHILD + 2.4, "expression", mouth="neutral", brows=(-0.4, 0.5))            # odhodlání
    child.do(FIZZ + 0.05, "expression", eyes="wide", mouth="o", brows=(1.0, -0.6))
    child.do(SIGH, "expression", eyes="half", mouth="frown", brows=(0.3, -1.4))
    child.do(SIGH + 0.5, "pose", lean=9, crouch=0.05, blend=0.8, length=5.0)
    child.do(AGAIN + 0.5, "expression", eyes="closed", mouth="neutral", brows=(-0.2, 0.2))
    child.do(BORN + 0.15, "expression", eyes="wide", mouth="open", brows=(1.4, -0.3))
    child.do(IGNITE + 0.05, "expression", eyes="half", mouth="o", brows=(-0.4, 0.2), length=0.5)
    child.do(IGNITE + 0.7, "expression", eyes="wide", mouth="open", brows=(1.6, -0.3))
    child.do(FACE + 0.8, "expression", mouth="grin", brows=(1.6, 0.0))
    child.do(FACE + 1.5, "cheer", variant=0)
    child.do(SEEN + 0.55, "turn_to", hero)
    child.do(SEEN + 0.4, "expression", eyes="open", mouth="open", brows=(1.4, -0.4))
    child.do(SEEN + 1.7, "expression", mouth="grin", brows=(1.2, 0.0))
    child.do(SEEN + 2.0, "point", LAMP, length=1.7)
    child.do(SPREAD + 0.5, "cheer", variant=2)
    child.do(PALMS2 - 1.0, "turn_to", FACING)
    child.do(RISE + 0.2, "turn_to", hero)
    child.do(RISE + 0.6, "expression", mouth="grin", eyes="happy")

    # ---- náves potmě
    a, b = 0.0, END
    st.elder = elder = c.add("npc_elder", a, b, (23.5, -15.2), 50, seed=4)
    st.baker = baker = c.add("npc_baker", a, b, (22.3, -16.2), 50, seed=12)
    elder.do(a, "watch", OBELISK).do(SQUARE + 0.7, "reach", V((24.1, -14.8, 51.05)), hand="b", length=2.3, shape="open")
    elder.do(SQUARE + 3.0, "watch", baker).do(SQUARE + 3.2, "shake")
    baker.do(a, "watch", elder).do(SQUARE + 4.0, "shrug")
    c.add("town_porter", SQUARE - 3, FACE, (25.6, -18.25), 180, seed=31).carry("crate", 0.42).walk(SQUARE - 1.2, [(20.0, -18.6), (13.0, -17.6)], 0.95)
    c.add("town_maid", SQUARE - 1, FACE, (18.7, -12.4), -50, seed=37).sweep()
    c.talk(SQUARE - 1, SPREAD, ("npc_merchant", (17.3, -14.6)), ("npc_villager", (17.9, -15.7)))
    guard = c.add("npc_guard", a, b, (30.2, -18.05), 110, seed=13)         # stranou od cesty, učeň prochází kolem něj
    guard.do(0.2, "watch", hero).do(HOME - 0.6, "nod")

    # ---- a když se světla vracejí
    for person, when in ((elder, 0.5), (baker, 0.8), (guard, 0.3)):
        person.do(IGNITE + 0.8 + when, "watch", LAMP)
        person.do(WAVE + when, "watch", OBELISK)
    elder.do(WAVE + 0.9, "gasp").do(FOLK + 0.2, "watch", child).do(FOLK + 0.3, "turn_to", child).do(FOLK + 0.9, "wave", length=2.0)
    elder.do(WAVE + 2.0, "expression", mouth="smile", eyes="happy", brows=(1.2, -0.3))
    baker.do(WAVE + 1.1, "gasp").do(FOLK + 0.4, "laugh", length=2.4).do(WAVE + 2.0, "expression", mouth="grin", eyes="happy")
    folk = [c.add("npc_merchant", SPREAD - 1, b, (20.0, -14.3), 20, seed=11), c.add("npc_villager", SPREAD - 1, b, (19.4, -15.4), 25, seed=43),
            c.add("town_porter", SPREAD - 1, b, (22.6, -18.7), 60, seed=31), c.add("town_maid", SPREAD - 1, b, (21.4, -12.6), -20, seed=37),
            c.add("town_old", SPREAD - 1, b, (17.4, -17.0), 10, seed=47)]
    for i, one in enumerate(folk):
        one.do(SPREAD - 1, "watch", LAMP).do(WAVE + 0.7 + 0.3 * i, "gasp" if i % 2 else "cheer")
        one.do(WAVE + 1.0, "expression", mouth="grin" if i % 2 else "smile", eyes="open")
        one.do(WAVE + 3.0 + 0.4 * i, ("point", "laugh", "cheer", "laugh", "wave")[i], *([OBELISK] if i == 0 else []))
        one.do(RISE - 0.2 + 0.25 * i, "cheer" if i % 2 else "wave")
    for k in range(2):
        kid = c.child(k + 1, SPREAD - 1, b, (22.6 - 2.0 * k, -14.0 - 0.8 * k), 20 - 10 * k)
        kid.do(SPREAD - 1, "watch", LAMP)
        for r in range(6):
            kid.do(WAVE + 0.6 + 0.5 * k + 2.1 * r, ("cheer", "laugh", "cheer")[(r + k) % 3])


def build(st: kit.Stage) -> None:
    st.town = town = Town(st)
    st.lamp = min(town.lights, key=lambda l: (l.at - LAMP).length)
    st.lamp.power = max(st.lamp.power, 30.0) * 1.6
    st.others = []
    for i, light in enumerate(town.lights):
        if light is st.lamp:
            continue
        d = (light.at - LAMP).xy.length
        when = WAVE + min(d, 30.0) / 6.5 + max(0.0, d - 30.0) / 11.0 + 0.5 * rand(i, 9)
        early = light.kind == "window" and d > 9.0 and rand(i, 5) < 0.2                # pár oken svítí svíčkou celou dobu
        st.others.append((light, when, 0.55 if early else 0.0))
    st.moon = Moon(st)
    st.stars = kit._Stars(st, count=320)
    st.tickers.append(st.stars)
    st.rune = svet.Rune(st, index=3)
    st.sparks = fx.Particles(st, 400, additive=True, gravity=-1.2, drag=0.8)
    st.flies = svet.Motes(st, 40, V((24, -15, 51.0)), (14, 10, 2.0), ("glow", "yellow"), size=0.022, seed=23)
    st.staff = fx.Glow(st, (0, 0, 0), "cyan", 0.4, 0.0)
    st.on_face = kit.Stage.lamp(st, tuple(KID + V((0.05, 1.5, 1.75))), "amber", 0.0, radius=0.25)      # odlesk lucerny na tváři dítěte
    people(st)


# ---- snímek -------------------------------------------------------------------------------------------------
def once(st, name: str, t: float, when: float) -> bool:
    done = st.__dict__.setdefault("done", set())
    if t >= when and name not in done:
        done.add(name)
        return True
    return False


def shot_of(t: float) -> float:
    return max(s for s in SHOTS if s <= t + 1e-6)


def frame(st: kit.Stage, t: float) -> None:
    light(st, t)
    act(st, t)
    shoot(st, t)
    magic(st, t)
    st.town.life(t, 1.0)
    st.flies.strength = ramp(t, SQUARE, SQUARE + 2)
    st.flies.update(t, blink=True, avoid=st.cam.matrix_world.translation.copy())
    st.fade(max(1.0 - ramp(t, 0.0, 1.0, "sine"), ramp(t, END - 1.0, END - 0.05, "sine")))


def light(st, t: float) -> None:
    """Od dohasínajícího západu do hvězdné noci; po rozsvícení nesou obraz lampy."""
    w = key(t, [(0.0, 0.0), (SQUARE, 0.25), (AGAIN, 0.55), (SPREAD, 0.75), (END, 1.0)], "linear")
    m = kit.mix
    st.sun(222.0, 11.0, m((1.0, 0.55, 0.36), (0.55, 0.62, 1.0), w), 1.15 - 0.35 * w, m((0.115, 0.105, 0.20), (0.055, 0.070, 0.155), w), 0.62 - 0.30 * w)
    st.rimlight(20.0, 24.0, "ice", 0.35)
    st.sky(m((0.62, 0.235, 0.13), (0.115, 0.085, 0.17), w), m((0.045, 0.065, 0.17), (0.010, 0.018, 0.060), w), m((0.23, 0.12, 0.20), (0.035, 0.045, 0.12), w))
    st.fog(0.75, 16.0, 190.0, m((0.24, 0.13, 0.18), (0.045, 0.050, 0.115), w))
    st.contrast(0.004, 0.80)
    st.grade(m((1.0, 0.97, 1.0), (0.95, 0.98, 1.05), w))
    st.painted_clouds(0.5)
    st.stars.strength = 0.15 + 0.6 * w
    st.stars.moon = 0.0
    on = svet.flicker_on(t, IGNITE, 7, 0.45)
    st.lamp.set(on * (1.0 + 0.5 * pulse(t, IGNITE, 0.8, 0.2) + 0.04 * noise(t * 5, 3)))
    st.lamp.glow.power = st.lamp.glow_power * min(on, 1.0)
    st.on_face.data.energy = 26.0 * on if FACE <= t < SEEN else 0.0
    for i, (lamp, when, candle) in enumerate(st.others):
        lamp.set(max(candle * (0.85 + 0.15 * noise(t * 1.3 + i, 3)), svet.flicker_on(t, when, i)))


def act(st, t: float) -> None:
    hero, child = st.hero, st.child
    st.crowd.update(t)
    # ---- kam se kdo dívá
    if t < HOME + 1.2:
        hero.watch(V((22.0, -15.5, 52.2)))
    elif t < HOME + 2.4:
        hero.watch(V((22.0, -19.0, 51.6)))
    elif t < SQUARE + 0.6:
        hero.watch(OBELISK)
    elif t > RISE + 2.0:
        hero.watch(V((20.0, -13.0, 53.0)))
    else:
        hero.watch(child.head_world())
    if t < CHILD + 1.9:
        child.watch(LAMP)
    elif t < FIZZ + 0.2:
        child.watch(palms(st, t))
    elif t < SIGH + 1.3:
        child.watch(palms(st, t) + V((0, 0, -0.2)))
    elif t < AGAIN + 0.3:
        child.watch(LAMP)
    elif t < LIFT:
        child.watch(palms(st, t))
    elif t < SEEN + 0.4:
        child.watch(LAMP if t > IGNITE - 0.2 else st.rune.at)
    elif t < SPREAD:
        child.watch(hero.head_world())
    elif t < PALMS2 - 0.6:
        child.watch(OBELISK)
    elif t < RISE - 0.5:
        child.watch(palms(st, t))
    elif t < RISE + 2.0:
        child.watch(hero.head_world())
    else:
        child.watch(V((21.0, -12.0, 53.0)))
    # ---- ruce dítěte: miska z dlaní, při druhém pokusu se otevřou a pošlou runu vzhůru
    cup = max(ramp(t, CHILD + 1.9, CHILD + 2.9) * (1 - ramp(t, SIGH + 0.2, SIGH + 1.2)),
              ramp(t, AGAIN + 0.2, AGAIN + 1.3) * (1 - ramp(t, IGNITE + 0.6, IGNITE + 1.4)),
              ramp(t, PALMS2 - 0.9, PALMS2 - 0.1) * (1 - ramp(t, RISE - 0.1, RISE + 0.8)))
    if cup > 0.02:
        give = ramp(t, LIFT - 0.25, LIFT + 0.45, "sine") * (1 - ramp(t, IGNITE + 0.5, IGNITE + 1.2))
        center = palms(st, t)
        a = math.radians(child.yaw)
        left = V((-math.sin(a), math.cos(a), 0.0))
        wide = 0.055 + 0.10 * give + 0.05 * ramp(t, PALMS2 + 1.0, PALMS2 + 2.0)
        rest = {s: child.body_point(s * 17.0, -4.0, 36.0) for s in (1, -1)}
        for hand, s in (("a", 1), ("b", -1)):
            goal = rest[s].lerp(center + left * (s * wide), cup)
            child.set(**{f"reach_{hand}": tuple(goal), f"hand_{hand}": "open", f"wrist_{hand}": (12.0 * cup, 80.0 * cup)})
        child.set(crouch=0.10 * ramp(t, AGAIN + 0.8, BORN) * (1 - ramp(t, LIFT - 0.2, LIFT + 0.4)), heels=0.7 * give, nod=-0.1)
    # ---- hůl: chce pomoct, drahokam se rozzáří, a pak ho nechá zhasnout
    wish = ramp(t, HOLD + 1.0, HOLD + 1.8) * (1 - ramp(t, HOLD + 2.3, HOLD + 3.1))
    st.wish = wish
    if wish > 0.01:
        hero.set(staff_rot=16.0 * wish, arm_a=(38.0 * wish + 5, 70.0, 16.0))


def palms(st, t: float):
    """Střed misky z dlaní před hrudníkem dítěte; při druhém pokusu jde výš."""
    up = 0.62 + 0.03 * math.sin(t * 1.7) + 0.24 * ramp(t, LIFT - 0.25, LIFT + 0.5, "sine") * (1 - ramp(t, IGNITE + 0.5, IGNITE + 1.2))
    a = math.radians(FACING if t < PALMS2 - 1.0 else st.child.yaw)
    return KID + V((math.cos(a) * 0.30, math.sin(a) * 0.30, up))


def magic(st, t: float) -> None:
    rune, hands = st.rune, palms(st, t) + V((0, 0, 0.11))
    rune.level, rune.at = 0.0, hands
    if CHILD + 3.0 < t < FIZZ + 0.3:                          # první pokus: jiskra, zakolísá a nic
        rune.level = 0.75 * ramp(t, PALMS + 0.8, PALMS + 1.7) * (0.75 + 0.25 * math.sin(t * 13)) * (1 - ramp(t, FIZZ - 0.05, FIZZ + 0.25))
        rune.size = 0.085
        if once(st, "fizz", t, FIZZ):
            st.sparks.emit(16, tuple(hands), speed=0.45, color=["ice", "ash", "cyan"], size=0.012, life=0.7, spread=(1, 1, 0.7), push=(0, 0, 0.25))
    elif BORN <= t < IGNITE + 0.1:
        w = ramp(t, LIFT, IGNITE, "sine")
        a = math.radians(40.0) + w * 5.0
        curl = 0.13 * math.sin(math.pi * w)
        rune.at = hands.lerp(LAMP, w) + V((math.cos(a) * curl, math.sin(a) * curl, 0.12 * math.sin(math.pi * w)))
        rune.size = 0.15 * ramp(t, BORN, BORN + 0.8, "out") * (1 - 0.35 * w) + 0.01
        rune.level = ramp(t, BORN, BORN + 0.5)
    elif PALMS2 - 0.8 < t < RISE + 0.6:
        rune.size, rune.level = 0.10, 0.9 * ramp(t, PALMS2 - 0.5, PALMS2 + 0.3) * (1 - ramp(t, RISE - 0.2, RISE + 0.4))
    if once(st, "vzplanuti", t, IGNITE):
        st.sparks.emit(46, tuple(LAMP), speed=1.1, color=["yellow", "amber", "cream"], size=0.024, life=1.0, spread=(1, 1, 1), push=(0, 0, 0.6))
    rune.update(st, t)
    st.staff.at, st.staff.power, st.staff.size = st.hero.staff_top(), 0.9 * st.wish, 0.42


def shoot(st, t: float) -> None:
    hero, child = st.hero, st.child
    shake = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    face = KID + V((0, 0, 1.07))
    st.focus(None)
    st.cam.data.clip_start = 0.05

    def through(start: float, end: float, kind: str = "sine") -> float:
        return ease((t - start) / (end - start), kind)

    def hands_view(shot: float, look_face: float = 0.0) -> None:
        """Dlaně a nad nimi tvář: nízko zprava zepředu (od domu), v pozadí náves."""
        w = through(shot, shot + 4.0)
        mid = palms(st, t) + V((0, 0, 0.32))
        a = math.radians(FACING - 80.0)
        at = mid + V((math.cos(a), math.sin(a), 0.0)) * (2.15 - 0.15 * w) + V((0, 0, 0.16))
        look = mid.lerp(face, look_face)
        st.camera(at + shake * 0.008, look, 50)
        st.focus((look - at).length, 2.8)

    if shot == GATE:                                          # nízko za učněm, pomalu k bráně
        w = through(GATE, HOME)
        at = V((56.0, -15.2, 52.4)).lerp(V((48.5, -15.7, 52.0)), w)
        look = V((31.0, -16.5, 53.3)).lerp(V((31.0, -16.6, 53.4)), w)
        st.camera(at + shake * 0.02, look, 56 - 6 * w)
    elif shot == HOME:                                        # zepředu, za ním brána a měsíc
        w = through(HOME, SQUARE)
        head = hero.pos + V((0, 0, 1.3))
        at = head + V((-2.9 + 0.5 * w, 0.95, -0.05))
        st.camera(at + shake * 0.015, head + V((0.0, 0.25, 0.12)), 42)
        st.focus((head - at).length, 2.2)
    elif shot == SQUARE:                                      # od stánku přes obelisk na stařešinu a pekařku
        w = through(SQUARE, CHILD)
        at = V((27.9, -17.0, 51.9)).lerp(V((27.4, -16.8, 51.35)), w)
        st.camera(at + shake * 0.02, V((23.4, -15.4, 51.0)).lerp(V((23.6, -15.3, 50.95)), w), 46)
    elif shot == CHILD:                                       # od lucerny dolů na dítě
        w = through(CHILD, CHILD + 2.8)
        at = V((24.2, -17.7, 52.6)).lerp(V((24.4, -17.4, 51.6)), w)
        look = LAMP.lerp(face + V((0, 0, 0.2)), w)
        st.camera(at + shake * 0.012, look, 48 - 4 * w)
    elif shot == PALMS:
        hands_view(PALMS)
    elif shot == PALMS2:
        hands_view(PALMS2, ramp(t, PALMS2 + 1.1, PALMS2 + 2.2))
    elif shot == SIGH:                                        # tvář zleva zepředu
        w = through(SIGH, HOLD)
        at = V((26.95, -11.8, 51.55)).lerp(V((26.9, -11.95, 51.5)), w)
        look = face + V((0, 0, -0.12))
        st.camera(at + shake * 0.012, look, 42)
        st.focus((look - at).length, 2.2)
    elif shot == HOLD:                                        # učeň zprava zepředu
        w = through(HOLD, AGAIN)
        head = STAND + V((0, 0, 1.25))
        at = head + V((2.0 - 0.2 * w, 1.6, -0.2))
        st.camera(at + shake * 0.012, head + V((0.1, 0, 0.1)), 42)
        st.focus((head - at).length, 2.4)
    elif shot == AGAIN:                                       # profil zprava, nízko; za ním náves
        w = through(AGAIN, TOLAMP)
        at = V((29.9, -16.1, 50.9)).lerp(V((29.55, -15.9, 50.9)), w)
        look = V((26.5, -15.0, 50.8))
        st.camera(at + shake * 0.012, look, 46)
        st.focus((palms(st, t) - at).length, 2.6)
    elif shot == TOLAMP:                                      # přes levé rameno učně: dlaně, lucerna nad nimi
        w = through(TOLAMP, FACE)
        up = ramp(t, LIFT, IGNITE + 0.2, "sine")
        at = V((24.6, -18.9, 51.3)).lerp(V((24.75, -18.75, 51.3)), w)
        look = V((27.3, -14.3, 50.6)).lerp(V((27.65, -13.3, 51.15)), up)
        st.camera(at + shake * 0.012, look, 56)
    elif shot == FACE:                                        # tvář ve světle lampy
        w = through(FACE, SEEN)
        at = V((26.75, -12.45, 50.85)).lerp(V((26.8, -12.6, 50.9)), w)       # vlevo od sloupku lucerny, ne za ním
        look = face.lerp(child.head_world(), 0.7)
        st.camera(at + shake * 0.01, look, 48)
        st.focus((look - at).length, 2.4)
    elif shot == SEEN:                                        # přes rameno učně: dítě se otočí, za ním lucerna
        w = through(SEEN, SMILE)
        at = STAND + V((0.6, -2.6 + 0.2 * w, 1.45))
        look = child.head_world()
        st.camera(at + shake * 0.01, look, 44)
        st.focus(key(t, [(SEEN + 0.6, (hero.head_world() - at).length), (SEEN + 1.6, (look - at).length)]), 1.8)
    elif shot == SMILE:                                       # tvář učně zleva
        w = through(SMILE, SPREAD)
        head = STAND + V((0.05, 0.05, 1.27))
        at = head + V((-1.15 + 0.1 * w, 2.35 - 0.3 * w, -0.08))
        st.camera(at + shake * 0.01, head, 36)
        st.focus((head - at).length, 2.2)
    elif shot == SPREAD:                                      # jízda od lucerny napříč návsí
        w = through(SPREAD, FOLK)
        at = V(path(w, [(0.0, (27.6, -16.4, 51.4)), (0.5, (25.3, -17.9, 52.3)), (1.0, (22.6, -19.2, 53.6))]))
        st.camera(at + shake * 0.015, V(path(w, [(0.0, (24.2, -15.0, 51.2)), (0.5, (20.8, -14.3, 51.2)), (1.0, (16.8, -13.7, 50.9))])), 58)
    elif shot == FOLK:                                        # lidé u obelisku
        w = through(FOLK, PALMS2)
        at = V((27.0, -16.6, 51.05)).lerp(V((26.7, -16.45, 51.0)), w)
        st.camera(at + shake * 0.012, V((22.9, -15.6, 51.0)), 52)
    else:                                                     # jeřáb vzhůru a dozadu nad ves
        w = through(RISE, END, "inout")
        at = V(path(w, [(0.0, (28.4, -17.2, 51.0)), (0.5, (29.2, -18.2, 53.0)), (1.0, (29.6, -18.4, 54.8))]))
        look = V(path(w, [(0.0, (26.7, -14.6, 50.95)), (0.5, (24.0, -14.6, 51.6)), (1.0, (19.0, -13.0, 54.3))]))
        st.camera(at + shake * 0.015, look, 50 + 6 * w)

"""Brána Překladače – začátek druhého dějství (spouštěč "act2", první příchod do kraje za Jádrem).

Pointa: runy z dočteného grimoáru odletí do kamene nad dveřmi a tatáž dlaň, která knihu zavřela, dveře otevře. Z fialového
přítmí Jádra se vyjde do širokého denního kraje, nad kterým stojí Brána.
Místa ze hry: Jádro, východní průchod (políčko 35, 18) → západní cesta u Brány Překladače (příchod na políčko 7, 41).

   0,0–6,2   SÍŇ: kamera pomalu pluje tmavou síní kolem hlídky a rytíře k malé postavě, které svítí v rukou kniha.
   6,2–10,4  TVÁŘ NAD KNIHOU: zlaté světlo stránek, oči jdou po řádcích.
  10,4–14,8  PŘES RAMENO: poslední řádek se rozžhne a runy se začnou zvedat ze stránek.
  14,8–19,6  ZA RUNAMI: podhled na dveře, runy jedna po druhé dosedají do kamene nad nimi.
  19,6–23,2  ZE SHORA: učeň zvedá tvář k nápisu, který svítí nad ním.
  23,2–27,2  DLAŇ NA DESCE: kniha se zavře, záře zhasne, dlaň zůstane ležet na vazbě.
  27,2–32,6  TÁŽ DLAŇ NA DVEŘÍCH: opře se, dřevo vzdoruje, spárou se vlije den.
  32,6–37,2  DO SVĚTLA: křídla se rozletí, z učně je silueta, vykročí a zmizí v bílé.
  37,2–41,4  VENKU: předloktí před očima, pomalu ho spustí a podívá se.
  41,4–48,6  ODHALENÍ: jeřáb od ramene nad krajinu, hradby, věže a za nimi Brána. Název dějství.
  48,6–53,2  NAD HRADBOU: pomalý nájezd přes jižní zeď nad nádvoří; lidé při práci, v pozadí Brána.
  53,2–57,4  STRÁŽKYNĚ: podhled, za ní zavřená Brána; zvedne hlavu k cestě.
  57,4–60,6  ODHODLÁNÍ: učeň zblízka, nadechne se a pousměje.
  60,6–64,6  NA CESTU: pár kroků po cestě, kamera se zvedne na místo herní kamery.

Stav (31. 12.): ověřeno --dry + lint a stilly všech záběrů; zbývající nálezy lintu jsou záměr (detaily dlaně a knihy bez hlavy,
jeřáb od ramene, lidé na okraji širokých záběrů). Rychlý náhled celého filmu dělá hlavní agent. Dotyk dlaně přes střih kniha → dveře
je jeden `reach` s přepínaným podkladem (viz people()); nový dotyk po střihu by ruka o metr dojížděla.
"""
import math

import bpy

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.touch import Spot
from film.world import Location

from scenes import _finale as fin

V, M = kit.Vector, kit.Matrix

META = {
    "id": "act2_gate", "duration": 64.6, "order": 300,
    "title": {"cs": "Brána Překladače", "en": "The Compiler Gate"},
    "trigger": "act2",
    "locations": [("core", 30, 17, 24), ("compiler_gate", 14, 34, 50)],
    "captions": [
        (1.6, 5.4, "V Jádru je konečně ticho.", "At last, the Core is silent."),
        (10.8, 14.4, "Jedna kapitola končí.", "One chapter ends."),
        (28.2, 32.2, "Za východními dveřmi začíná nový kraj.", "Beyond the eastern doors, a new land begins."),
        (43.6, 48.2, "Druhé dějství: Za Branou", "Act Two: Beyond the Gate"),
        (53.4, 57.3, "Strážkyně pustí dál jen toho, kdo obstojí ve zkoušce.", "The Gatekeeper lets through only those who pass her trial."),
    ],
    "sound": {"music": {"file": "realm.ogg", "gain": 0.5, "fade_in": 2.0, "fade_out": 2.0}},
}

#: Začátky záběrů.
HALL, FACE, PAGE, LINTEL, ABOVE, SHUT, PUSH, LIGHT, OUT, REVEAL, YARD, KEEPER, RESOLVE, ROAD = SHOTS = (
    0.0, 6.2, 10.4, 14.8, 19.6, 23.2, 27.2, 32.6, 37.2, 41.4, 48.6, 53.2, 57.4, 60.6)
END = META["duration"]
RISE = 12.3                           # první runa se odlepí od stránky
STEP, FLIGHT = 0.36, 2.7              # rozestup run a délka letu
CLOSE = 24.3                          # kniha se začne zavírat
CORE = V((0, -600, 0))                # Jádro stojí stranou, Brána zůstává na svých souřadnicích
BOOK = 1.3                            # grimoár je ve filmu o třetinu větší, ať se v rukou figurky neztratí
RUNES = 9


def build(st) -> None:
    st.core = Location(st, "core", (30, 17), 24, offset=CORE)
    st.gate = Location(st, "compiler_gate", (14, 34), 50)
    zc, zg = st.core.player.z, st.gate.player.z
    # ---- Jádro: východní průchod (vnitřní líc zdi x = 37, otvor y −19,8…−16,2)
    st.door_at = CORE + V((37.0, -18.0, zc))
    st.door = fin.Door(st, st.door_at, 0.0, width=3.6, height=2.7, light_depth=2.55, light_size=(3.4, 2.75), limits=(0.55, 0.86))
    st.door.lintel.power = 0.0                             # nápis nad dveřmi složí až runy z knihy
    st.read = CORE + V((35.55, -18.2, zc))
    st.push = CORE + V((36.42, -18.35, zc))
    # ---- Brána: průchod na okraji kraje, místo, kde učeň zůstane stát, a místo příchodu ve hře
    st.entry, st.stand, st.arrive = V((4.3, -41.5, zg)), V((6.0, -41.5, zg)), V((7.5, -41.5, zg))
    st.great = V((20.5, -3.5, zg))                         # Brána
    people(st, zg)
    st.book = fin.Grimoire(st, seed=2)
    st.runes = Runes(st)
    st.book_lamp = st.lamp((0, 0, 0), "amber", 0.0, radius=0.15)
    st.staff_copy = lean_staff(st, CORE + V((36.35, -20.35, zc)))
    st.dust = vfx.Motes(st, tuple(CORE + V((33.0, -18.4, zc + 1.4))), (8, 5, 2.4), 90, "dust", seed=4)
    st.flicker = nature.LampFlicker(st, st.core.lamps, 0.5, halo=0.5, halo_power=0.25)
    # ---- živý kraj
    st.life = nature.alive(st, st.gate, "day", center=(12, -34, zg), radius=34.0, motes=False, leaves=False, seed=2)
    st.smoke = vfx.Smoke(st, [(9.5, -9.5, zg + 4.4)], rate=9, size=0.45, wind=(0.7, 0.25, 0), rise=1.0, life=7.0, seed=3)
    st.mist = vfx.GroundFog(st, (16, -24, zg), (60, 50, 1.6), 60, color=(0.86, 0.80, 0.74), density=0.20, size=0.8, length=7.0, seed=5)
    st.core_set = [o for o in st.core.objects + list(st.core.flora.objects.values()) if o.type == "MESH"]
    st.gate_set = [o for o in st.gate.objects + list(st.gate.flora.objects.values()) if o.type == "MESH"]


def people(st, zg: float) -> None:
    """Učeň a pět lidí z nádvoří; všichni stojí tam, kde ve hře."""
    st.hero = hero = Actor(st, "hero", seed=5).at(st.read, 0)
    hero.do(LINTEL - 0.4, "expression", eyes="wide", brows=(1.2, -0.5), mouth="o", length=ABOVE + 1.4 - LINTEL)
    hero.do(ABOVE + 1.5, "expression", eyes="open", brows=(0.6, -0.4), mouth="smile", length=2.0)
    hero.do(ABOVE + 0.3, "pose", nod=0.3, lean=-3, blend=0.9, length=1.8)                      # zaklání se za nápisem
    hero.do(PUSH + 0.15, "pose", lean=4, crouch=0.04, blend=0.7, length=0.9)                    # zapře se, než zatlačí
    # Dlaň na zavřené desce a po střihu tatáž dlaň na křídle: jeden dotyk, jehož podklad se na střihu přepne z knihy na pant.
    # (Nový dotyk by ze staré polohy ruky vždy dojížděl a hned po střihu by ruka o metr skočila.) Úchop zůstává v souřadnicích
    # knihy; matice T ho na křídle posadí na stejné místo, kam dřív sahala dlaň na dveře: normála (0,0,1) → (0,-1,0), prsty vzhůru.
    s, half = BOOK, 1.8 - 0.02
    on_book = V((-0.115 * s, -0.02 * s, 0.076 * s))
    on_leaf = V((-0.52 * half, -0.085, 1.02))
    to_leaf = (M.Translation(on_leaf) @ M.Rotation(math.radians(90), 4, "Y") @ M.Rotation(math.radians(90), 4, "X")
               @ M.Translation(-on_book))
    palm = Spot(on_book, (0, 0, 1), (-1, 0.25, 0),
                base=lambda: st.book.matrix if st.time < PUSH - 1e-6 else st.door.hinges[1].matrix_world @ to_leaf)
    hero.do(CLOSE + 0.95, "reach", palm, hand="b", length=PUSH + 5.1 - (CLOSE + 0.95), release=0.5, look=False)
    hero.do(PUSH, "place", st.push, 0)                      # střih a přestavení spouští tentýž snímek (t >= PUSH)
    hero.do(PUSH + 0.9, "pose", lean=13, crouch=0.18, stride=9, blend=0.8, length=3.7)
    hero.do(PUSH + 0.9, "expression", brows=(-0.4, 0.8), mouth="frown", length=2.4)
    hero.do(LIGHT - 1.6, "expression", eyes="half", brows=(0.6, -0.2), mouth="o", length=3.0)
    hero.do(LIGHT + 1.5, "walk_to", st.push + V((2.6, 0.3, 0)), speed=0.85)
    hero.do(OUT, "place", st.entry, 0)
    hero.do(OUT + 0.06, "walk_to", st.stand, speed=0.75)
    hero.do(OUT + 0.1, "expression", eyes="half", brows=(-0.3, 0.3), length=2.6)
    hero.do(OUT + 2.9, "expression", eyes="wide", brows=(1.3, -0.5), mouth="o", length=6.0)
    hero.do(OUT + 3.3, "turn_to", 48)
    hero.do(RESOLVE + 0.5, "pose", lean=-3, shrug=0.25, blend=0.5, length=1.0)          # nádech
    hero.do(RESOLVE + 1.3, "expression", eyes="open", brows=(0.2, 0.25), mouth="smile")
    hero.do(RESOLVE + 1.9, "nod")
    hero.do(ROAD + 0.3, "walk_to", st.arrive, speed=0.8, then=15)

    # lidé v Jádru stojí tam, kde ve hře (hlídka, rytíř na stráži, potulný kupec) a dívají se po světle knihy
    zc = st.core.player.z
    st.sentinel = Actor(st, "npc_knight", seed=21).at(CORE + V((31.5, -19.5, zc)), 10)
    st.guard = Actor(st, "npc_guard", seed=22).at(CORE + V((30.5, -20.5, zc)), 25)
    st.pedlar = Actor(st, "npc_merchant", seed=23).at(CORE + V((29.5, -16.5, zc)), -20)
    st.guard.do(FACE + 2.5, "shift_weight")
    st.guard.do(LINTEL + 0.6, "pose", nod=-0.3, lean=-2, blend=0.9, length=4.0)                     # zvedne hlavu za runami
    st.pedlar.do(LINTEL + 1.2, "gasp", strength=0.6)
    st.sentinel.do(ABOVE + 0.8, "nod", strength=0.6)
    st.core_people = [st.sentinel, st.guard, st.pedlar]

    st.keeper = keeper = Actor(st, "npc_knight", seed=3).at((20.5, -5.6, zg), -90)
    keeper.do(KEEPER - 1, "pose", nod=-0.5, lean=3)
    keeper.do(KEEPER + 1.0, "pose", nod=0.1, lean=-2, blend=0.7)
    st.smith = Actor(st, "npc_smith", seed=8).at((12.5, -12.6, zg), 160)
    st.ada = Actor(st, "npc_ada", seed=9).at((12.7, -18.3, zg), 35)
    st.monk = Actor(st, "npc_monk", seed=11).at((27.4, -13.0, zg), 200)
    st.runner = Actor(st, "npc_villager", seed=12).at((26.0, -18.5, zg), 150)
    st.smith.do(YARD + 0.3, "talk", length=2.6)
    st.runner.do(YARD - 1.0, "walk_to", V((19.0, -17.0, zg)), speed=1.1)
    st.monk.do(YARD + 1.0, "wave")
    st.ada.do(YARD - 1.0, "watch", st.smith)
    st.town = [keeper, st.smith, st.ada, st.monk, st.runner]


def lean_staff(st, foot) -> list:
    """Hůl opřená o zeď u dveří, dokud má učeň v rukou knihu: kopie dílů jeho hole."""
    hero = st.hero
    low = hero.dims["staff"][0]
    stand = (M.Translation(foot) @ M.Rotation(math.radians(-14), 4, "X") @ M.Rotation(math.radians(9), 4, "Y")
             @ M.Scale(hero.unit, 4) @ M.Translation((0, 0, -low)))
    parts = []
    for piece in hero.staff.children_recursive:
        twin = piece.copy()
        twin.parent = None
        st.scene.collection.objects.link(twin)
        twin.matrix_world = stand @ piece.matrix_local
        parts.append(twin)
    return parts


class Runes:
    """Devět run posledního řádku: žhnou na stránce, zvednou se, obloukem doletí nad dveře a dosednou do kamene."""

    TRAIL = 9

    def __init__(self, st) -> None:
        self.st = st
        self.glyphs = [fin.Glyphs(st, f"let{k}", fin.glyph_mesh(f"let{k}", 1, 1, 0.26, 0.4, seed=11 + k, ragged=False), "yellow")
                       for k in range(RUNES)]
        self.glow = fx.Soft(st, RUNES * self.TRAIL, shape="glow", blend="add", manual=True, near=0.25, max_screen=0.25, name="rune_glow")
        self.lamp = st.lamp((0, 0, 0), "amber", 0.0, radius=0.3)
        root = M.Translation(st.door_at) @ M.Rotation(math.radians(-90), 4, "Z")
        self.home = [root @ M.Translation(((k - (RUNES - 1) / 2) * 0.33, -0.242, st.door.height + 0.18)) @ M.Rotation(math.radians(90), 4, "X")
                     for k in range(RUNES)]

    def page(self, k: int):
        """Kde runa leží na stránce: spodní řádek přes obě strany."""
        book, top = self.st.book, fin.Grimoire.T + fin.Grimoire.P
        x = (k - (RUNES - 1) / 2) * 0.047
        x += 0.012 if x > 0 else -0.012
        return book.matrix @ M.Translation((x, -0.055, top + 0.004)) @ M.Scale(0.13, 4)

    def start(self, k: int) -> float:
        return RISE + STEP * k

    def at(self, k: int, t: float):
        """(matice, jak daleko je v letu 0..1)."""
        w = clamp((t - self.start(k)) / FLIGHT)
        a, b = self.page(k), self.home[k]
        if w <= 0:
            return a, 0.0
        if w >= 1:
            return b, 1.0
        go = ease(w, "sine")
        pa, pb = a.translation, b.translation
        side = 0.55 * math.sin(k * 2.1 + 0.6)
        over = pa + V((0.0, 0.25 * side, 0.75 + 0.12 * (k % 3)))
        near = pb + V((-0.95, side, -0.15 + 0.25 * math.cos(k * 1.7)))
        u = 1 - go
        at = pa * u ** 3 + over * (3 * u * u * go) + near * (3 * u * go * go) + pb * go ** 3
        turn = a.to_quaternion().slerp(b.to_quaternion(), ramp(w, 0.1, 0.9))
        spin = M.Rotation(math.tau * ramp(w, 0.05, 0.95) * (1 if k % 2 else -1), 4, "Y")
        size = 0.13 * BOOK + (1 - 0.13 * BOOK) * ramp(w, 0.05, 0.85)
        return M.Translation(at) @ turn.to_matrix().to_4x4() @ spin @ M.Scale(size, 4), w

    def update(self, t: float) -> None:
        import numpy as np
        n = RUNES * self.TRAIL
        pos, size, color = np.zeros((n, 3), np.float32), np.zeros(n, np.float32), np.ones((n, 4), np.float32)
        color[:, :3] = kit.col("amber")[:3]
        shown = PAGE - 0.5 < t < LIGHT + 3.0
        middle, lit = V((0, 0, 0)), 0.0
        for k, glyph in enumerate(self.glyphs):
            matrix, w = self.at(k, t)
            wake = ramp(t, PAGE + 0.5 + 0.1 * k, PAGE + 1.2 + 0.1 * k)
            landed = max(0.0, t - self.start(k) - FLIGHT)
            power = 1.7 * wake + (1.6 * math.exp(-landed * 3.5) if w >= 1 else 0.0)
            if w >= 1:
                power *= 1.0 - 0.25 * ramp(landed, 0.5, 2.0) + 0.06 * math.sin(t * 2.0 + k)
            glyph.obj.matrix_world = matrix
            glyph.power = power if shown else 0.0
            middle += matrix.translation / RUNES
            lit += wake * (0.35 if w <= 0 else 1.0) / RUNES
            for j in range(self.TRAIL):
                i = k * self.TRAIL + j
                spot, past = self.at(k, t - 0.045 * j)
                if not shown or (j and not 0 < past < 1):
                    continue
                pos[i] = tuple(spot.translation)
                size[i] = (0.04 + 0.13 * ramp(past, 0.0, 0.4)) * (1 - 0.09 * j) * (1 + 1.4 * math.exp(-landed * 4) * (w >= 1))
                color[i, 3] = 0.34 * wake * (1 - j / self.TRAIL) ** 1.5
        self.glow.show(pos, size, color)
        self.lamp.location = middle + V((-0.5, 0, 0))
        self.lamp.data.energy = 14.0 * lit if shown and t > RISE else 0.0


# ---- děj --------------------------------------------------------------------------------------------------------------------
def frame(st, t: float) -> None:
    inside = t < OUT
    if getattr(st, "inside", None) != inside:              # kreslí se jen místo, kde se hraje
        st.inside = inside
        for obj in st.core_set:
            obj.hide_render = not inside
        for obj in st.gate_set:
            obj.hide_render = inside
        for actor in st.town:
            actor.visible = not inside
        for actor in st.core_people:
            actor.visible = inside
        for part in (st.smoke, st.mist, st.life.birds, st.life.clouds):
            part.visible = not inside
        st.dust.visible = inside
        for obj in st.door.root.children_recursive:
            obj.hide_render = not inside
    act(st, t)
    light(st, t)
    shoot(st, t)
    if inside:
        st.fade(max(1 - ramp(t, 0.0, 1.4, "sine"), 0.0) or ramp(t, OUT - 1.25, OUT - 0.1, "in"), "black" if t < 2 else "white")
    else:
        st.fade(max(1 - ramp(t, OUT, OUT + 1.3, "out"), 0.0), "white")


def act(st, t: float) -> None:
    hero, book, door = st.hero, st.book, st.door
    fwd = V((1, 0, 0))
    # ---- dveře a den za nimi
    door.open_right = key(t, [(PUSH + 1.7, 0.0), (PUSH + 2.5, 0.025), (PUSH + 3.1, 0.03), (LIGHT, 0.20), (LIGHT + 1.7, 1.0, "inout")])
    door.open_left = key(t, [(LIGHT + 0.2, 0.0), (LIGHT + 1.9, 1.0, "inout")])
    door.daylight = ramp(t, PUSH + 1.7, PUSH + 2.4) if t < OUT else 0.0
    if t < OUT:
        door.tick(st)
        bpy.context.view_layer.update()
    # ---- kniha: čte, runy odletí, zavře ji a dlaň nechá ležet
    reading = t < PUSH
    close = key(t, [(CLOSE, 0.0), (CLOSE + 0.8, 1.0, "in")])
    dim = 1.0 - 0.75 * ramp(t, RISE, RISE + STEP * RUNES + 0.6)
    for part in book.root.children_recursive:
        part.hide_render = not reading
    for glyph in book.glyphs:
        glyph.power = (1.35 * dim * (0.9 + 0.1 * noise(t * 3, 4)) * clamp(1 - close * 1.6)) if reading else 0.0
    for part in st.staff_copy:
        part.hide_render = not reading
    st.book_lamp.data.energy = (3.2 * dim * clamp(1 - close * 1.5) * (0.94 + 0.06 * noise(t * 4, 9))) if reading else 0.0
    if reading:
        lift = 0.05 * ramp(t, CLOSE - 0.6, CLOSE + 0.4)
        center = st.read + fwd * 0.37 + V((0, 0, 0.72 + lift + 0.005 * math.sin(t * 1.7)))
        book.place(center, yaw=-90, roll=40, scale=BOOK)
        book.close = close
        st.book_lamp.location = center + V((-0.02, 0, 0.36))
        hero.set(staff=None, reach_a=book.left_edge(-0.2), hand_a="open", hand_b="open", lean=3)
        if t < CLOSE + 0.95:
            hero.set(reach_b=book.right_edge(-0.2))
        # oči po řádcích, pak za runami nad dveře a nakonec ke knize
        if t < RISE + 0.6:
            row = (t * 0.55) % 1.0
            hero.watch(book.world((-0.15 + 0.3 * row, 0.08 - 0.12 * clamp(t / RISE), 0.04)))
        elif t < CLOSE - 0.7:
            lead = min(RUNES - 1, max(0, int((t - RISE - 0.6) / STEP)))
            follow = st.runes.at(lead, t)[0].translation
            hero.watch(follow.lerp(st.door_at + V((0, 0.0, 2.9)), ramp(t, LINTEL + 1.5, LINTEL + 3.5)))
        else:
            hero.watch(book.world((-0.05, 0.0, 0.08)))
    elif t < OUT:
        hero.watch(st.door_at + V((1.0, 0.1, 1.45)))
    elif t < OUT + 3.1:
        hero.watch(st.entry + V((8.0, -1.0, 1.0)))
    elif t < ROAD + 0.6:
        hero.watch(st.great + V((-1, 0, 5.0)))
    else:
        hero.watch(st.arrive + V((12, 2.5, 1.6)))
    # ---- venku si zacloní oči předloktím
    shade = ramp(t, OUT + 0.0, OUT + 0.05) * (1 - ramp(t, OUT + 2.5, OUT + 3.0))
    if shade > 0.5:                                           # dlaň u pravého spánku jako stříška, předloktí vedle tváře, ne přes ni
        hero.set(reach_b=hero.head_world() + V((0.21, -0.2, 0.1)), hand_b="open", lean=-2)
    # ---- strážkyně zvedne oči od země k cestě
    st.keeper.watch(V((19.0, -9.0, st.keeper.pos.z + 0.3)) if t < KEEPER + 1.1 else V((13.0, -26.0, st.keeper.pos.z + 1.5)))
    st.smith.watch(st.ada.head_world())
    if t < OUT:                                               # lidé v síni: nejdřív kniha, pak runy nad dveřmi
        glow = hero.hand_world("a") if t < LINTEL + 0.8 else st.door_at + V((0, 0, 2.9))
        for actor in st.core_people:
            actor.watch(glow)
    st.runes.update(t)


# ---- světlo -----------------------------------------------------------------------------------------------------------------
#: Slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, světlo postav, mraky.
TEMPLE = dict(sun=(-130, 35, (0.72, 0.56, 1.0), 0.8, 0.26), shade=(0.046, 0.034, 0.088), rim=(178, 24, "orchid", 0.45),
              sky=((0.115, 0.05, 0.17), (0.05, 0.026, 0.095), (0.012, 0.008, 0.03)), fog=(0.85, 5.0, 34.0, (0.055, 0.028, 0.095)),
              grade=(1.0, 0.97, 1.03), figure=(0.55, 1.2, 0.7), clouds=0.3, contrast=(0.004, 0.80))
DAY = dict(sun=(-78, 31, (1.0, 0.86, 0.66), 1.7, 1.05), shade=(0.21, 0.21, 0.33), rim=(120, 26, "cream", 0.35),
           sky=((0.92, 0.68, 0.47), (0.44, 0.60, 0.72), (0.10, 0.26, 0.50)), fog=(0.62, 26.0, 230.0, (0.74, 0.62, 0.54)),
           grade=(1.02, 1.0, 0.98), figure=(1.0, 1.1, 1.0), clouds=0.75, contrast=(0.010, 0.86))
LOOK = {shot: TEMPLE if shot < OUT else DAY for shot in SHOTS}
LOOK[LIGHT] = {**TEMPLE, "figure": (0.25, 1.6, 0.5)}


def shot_of(t: float) -> float:
    return max(start for start in SHOTS if start <= t + 1e-6)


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
    st.painted_clouds(look["clouds"])


# ---- kamera -----------------------------------------------------------------------------------------------------------------
def shoot(st, t: float) -> None:
    hero = st.hero
    sway = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    after = next((s for s in SHOTS if s > shot), END)
    w = (t - shot) / (after - shot)
    H, P, A = st.read, st.push, st.arrive
    zc, zg = H.z, A.z
    st.focus(None)
    if shot == HALL:
        u = ease(w, "sine")                                   # klidný nájezd: 5 m za 6 s, kolem hlídky s rytířem ke čtenáři
        at = V(path(u, [(0.0, tuple(CORE + V((28.3, -18.7, zc + 2.5)))), (0.5, tuple(CORE + V((29.9, -18.6, zc + 2.05)))),
                        (1.0, tuple(CORE + V((31.5, -18.5, zc + 1.6))))]))
        st.camera(at + sway * 0.015, H + V((0.5, 0.0, 1.35 - 0.15 * u)), 46 - 3 * u)
    elif shot == FACE:
        u = ease(w, "sine")
        at = H + V((1.28, 0.86 - 0.58 * u, 1.02 + 0.06 * u))        # x nejvýš +1,3: dál už je křídlo dveří (x = 37)
        st.camera(at + sway * 0.008, H + V((0.12, 0.02, 1.14)), 57 - 4 * u, roll=-2 + 3 * u)
        st.focus((at - H - V((0.1, 0, 1.15))).length, 2.8)
    elif shot == PAGE:
        u = ease(w, "sine")
        at = H + V((0.22 - 0.25 * u, -0.80 - 0.2 * u, 1.62 - 0.1 * u))
        aim = st.book.world((0.0, 0.0, 0.05)).lerp(H + V((0.80, 0.1, 1.30)), ramp(t, RISE + 0.6, LINTEL + 0.4, "sine"))
        st.camera(at + sway * 0.008, aim, 46 + 8 * u)
    elif shot == LINTEL:
        u = ease(w, "sine")
        at = H + V((-2.5 + 0.55 * u, -1.55 + 0.6 * u, 0.42 + 0.12 * u))
        st.camera(at + sway * 0.015, st.door_at + V((0, 0.1, 1.85 + 0.15 * u)), 64 - 4 * u)
    elif shot == ABOVE:
        u = ease(w, "sine")
        at = H + V((1.05 - 0.1 * u, -0.72 + 0.3 * u, 2.45 - 0.3 * u))
        st.camera(at + sway * 0.01, H + V((0.08, 0, 1.22)), 56 - 4 * u, roll=4 - 4 * u)
        st.focus((at - H - V((0, 0, 1.25))).length, 3.0)
    elif shot == SHUT:
        u = ease(w, "sine")
        hand = st.book.world((-0.115, 0, 0.09))
        at = H + V((1.25 - 0.3 * u, -0.95 + 0.25 * u, 1.50 - 0.1 * u))
        aim = (H + V((0.2, 0, 1.0))).lerp(hand, ramp(t, CLOSE + 0.6, PUSH - 0.4, "sine"))
        st.camera(at + sway * 0.006, aim, 52 - 8 * u)
        st.focus((at - hand).length, 3.2)
    elif shot == PUSH:
        hand = V((st.door_at.x - 0.1, st.door_at.y - 0.84, zc + 1.04))
        u = ramp(t, PUSH + 0.7, LIGHT - 0.3, "sine")
        at = (hand + V((-0.62, -0.66, 0.24))).lerp(P + V((-1.55, -1.45, 0.55)), u)
        st.camera(at + sway * 0.008, hand.lerp(P + V((0.35, 0.05, 1.08)), u), 40 + 12 * u, roll=-2 * u)
    elif shot == LIGHT:
        u = ease(w, "sine")
        at = P + V((-3.3 + 0.8 * u, -0.5 + 0.4 * u, 0.32 + 0.5 * u))
        st.camera(at + sway * 0.015, st.door_at + V((1.0, 0.05, 1.32)), 58)
    elif shot == OUT:
        u = ease(w, "sine")                                   # zepředu zprava, hůl zůstává na odvrácené straně
        at = V((8.4 - 0.35 * u, -42.5 + 0.35 * u, zg + 0.82 + 0.15 * u))
        st.camera(at + sway * 0.01, V((5.75, -41.5, zg + 1.18)), 42 - 4 * u)
        st.focus((at - hero.head_world()).length if t > OUT + 0.1 else 3.8, 3.2)
    elif shot == REVEAL:
        u = ease(w, "sine")
        at = V(path(u, [(0.0, (4.3, -43.0, zg + 1.35)), (0.4, (3.6, -44.0, zg + 3.0)), (1.0, (2.0, -45.5, zg + 8.6))]))
        aim = V(path(u, [(0.0, (10.5, -34.0, zg + 2.2)), (0.5, (14.0, -26.0, zg + 2.6)), (1.0, (16.5, -20.0, zg + 1.2))]))
        st.camera(at + sway * 0.03, aim, 58)
    elif shot == YARD:
        u = ease(w, "sine")                                   # pomalu přes jižní zeď, pohled přes celé nádvoří k Bráně
        at = V((14.2 + 2.0 * u, -30.5 + 5.0 * u, zg + 7.6 - 1.4 * u))
        aim = V((17.6 + 1.2 * u, -12.0 + 3.0 * u, zg + 1.4 + 0.6 * u))
        st.camera(at + sway * 0.02, aim, 58 - 4 * u)
    elif shot == KEEPER:
        u = ease(w, "sine")
        at = V((18.6 + 0.5 * u, -8.6 + 0.35 * u, zg + 0.42 + 0.1 * u))
        st.camera(at + sway * 0.01, V((20.35, -5.6, zg + 1.45)), 56 - 2 * u)
    elif shot == RESOLVE:
        u = ease(w, "sine")
        at = V((7.9 - 0.3 * u, -40.2 - 0.1 * u, zg + 0.95))
        st.camera(at + sway * 0.008, V((6.05, -41.5, zg + 1.2)), 38 - 5 * u)
        st.focus((at - hero.head_world()).length, 2.8)
    else:
        u = ease(w, "sine")
        game = A + V((-7.51, 2.03, 8.13))
        at = V(path(u, [(0.0, (3.2, -42.6, zg + 1.8)), (0.45, (1.6, -41.6, zg + 4.0)), (1.0, tuple(game))]))
        aim = V((10.0, -39.0, zg + 0.9)).lerp(A + V((0.5, -0.1, 0.4)), u)
        st.camera(at + sway * 0.02 * (1 - u), aim, 54 - 4 * u)

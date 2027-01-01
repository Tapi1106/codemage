"""Zkouška pohybu loutky: malý příběh v aréně prvního bosse, ve kterém figurky předvedou všechno, co umí. Do hry nejde.

Slouží ke kontrole pohybu (pásy snímků a tools/cinematics/check.py) a jako ukázka, jak se scéna píše rozvrhem akcí:
celý děj je v build() jako actor.do(čas, akce, …), frame() jen staví kameru a efekty. Čas i pózy běží přes střihy dál,
postavy se mezi záběry nepřemisťují.

Záběry po vteřinách:
0–11      chůze zezadu, Ada obejde kládu a sedne si, hrdina si přehodí hůl do druhé ruky
11–19,5   běh dítěte z boku, zastavení zezadu, mávání, odpověď dospělých, ukázání
19,5–27,4   rozhovor čelem k sobě: Adino rozhodné gesto, hrdinovo zaváhání
27,4–37   rychlé a soustředěné kouzlo na malé bludičky, smích
37–46     velká bludička: skutečný pád hrdiny, zásah Ady
46–55     zvednutí s holí, těžké kouzlo, jásot
55–70     leh dvěma způsoby, vytažení na nohy, dítě vstane samo přes bok
"""
from film import fx, kit, vfx
from film.motion import CAST_PEAK
from film.puppet import Actor
from film.timeline import clamp, ramp, spline

META = {"id": "zkouska_pohyb", "duration": 70.0, "internal": True, "locations": ["boss_r1"],
        "sound": {"ambience": [(0.0, 70.0, "room_arena", 1.0), (0.0, 70.0, "wind", 0.35)], "reverb": "arena"}}
V = kit.Vector
G = 0.05                                    # výška podlahy arény
LOG = V((10.0, -9.6, G + 0.30))             # vršek klády (sedátko)
SEAT = V((10.5, -9.6, G + 0.30))            # kde na kládě sedí Ada
REST = V((12.6, -10.7, G))                  # kde si hrdina na konci lehne
ALLEY = V((9.6, -15.6, 1.2))                # kam se dospělí dívají, než dítě vyběhne

#: Bludičky: (místo, kdy vyskočí, kdy ji zasáhne kouzlo, velikost)
QUICK, FOCUS, HEAVY = 29.0, 30.5, 49.35     # začátky tří kouzel
LEN = {"quick": 1.3, "focus": 3.0, "heavy": 2.4}
SMALL_1 = V((14.7, -11.0, G + 1.3))
SMALL_2 = V((8.2, -13.3, G + 1.45))
BIG = V((15.5, -11.3, G + 1.35))
POP_1, POP_2, POP_BIG = 27.5, 28.5, 37.05
STRIKE, SECOND = 39.75, 43.55               # výstřely velké bludičky: na hrdinu a na Adu

#: Kamera po záběrech: (od, do, kde stojí na začátku, na konci, kam se dívá na začátku, na konci, zorný úhel)
SHOTS = (
    (0, 5.0, (9.5, -18.4, 1.55), (9.75, -15.7, 1.4), (9.6, -13.2, 0.8), (10.3, -10.4, 0.95), 46),
    (5.0, 11, (11.2, -16.9, 1.35), (11.3, -16.3, 1.3), (10.6, -10.2, 0.85), (11.05, -10.2, 0.88), 42),
    (11, 14.2, (12.7, -16.9, 1.1), (11.2, -16.9, 1.1), (12.6, -12.0, 0.85), (10.9, -11.8, 0.85), 47),
    (14.2, 17.4, (11.7, -16.5, 1.15), (11.6, -16.3, 1.15), (10.5, -11.2, 0.88), (10.5, -11.0, 0.9), 44),
    (17.4, 19.5, (12.0, -14.5, 0.85), (11.9, -14.3, 0.85), (10.1, -12.2, 0.52), (10.1, -12.2, 0.52), 36),
    (19.5, 23.6, (9.6, -16.4, 1.3), (9.7, -16.1, 1.28), (10.6, -10.3, 0.9), (10.65, -10.3, 0.92), 43),
    (23.6, 27.4, (9.8, -15.2, 1.3), (9.7, -15.0, 1.3), (11.3, -10.3, 0.97), (11.35, -10.3, 0.98), 38),
    (27.4, 30.5, (9.0, -17.0, 1.25), (9.2, -16.8, 1.2), (11.9, -10.6, 0.95), (12.0, -10.6, 0.95), 50),
    (30.5, 33.9, (8.2, -17.7, 1.2), (8.1, -17.4, 1.15), (10.1, -10.8, 0.95), (10.1, -10.8, 0.95), 43),
    (33.9, 37, (9.0, -16.7, 1.35), (9.1, -16.3, 1.32), (10.75, -10.4, 0.87), (10.75, -10.4, 0.87), 43),
    (37, 42.9, (12.6, -18.7, 1.4), (12.3, -18.3, 1.3), (12.6, -10.8, 0.85), (12.3, -10.8, 0.75), 46),
    (42.9, 46.2, (12.4, -16.9, 1.15), (12.2, -16.6, 1.15), (11.2, -11.3, 0.85), (11.1, -11.3, 0.88), 38),
    (46.2, 49.25, (12.9, -17.4, 1.05), (13.0, -17.1, 1.15), (11.5, -10.8, 0.85), (11.6, -10.8, 0.95), 42),
    (49.25, 53.2, (13.4, -18.0, 1.15), (13.7, -17.6, 1.2), (13.7, -10.9, 0.95), (13.8, -10.9, 0.95), 43),
    (53.2, 55.3, (11.8, -17.2, 1.15), (11.7, -17.0, 1.15), (10.9, -11.0, 0.85), (11.1, -11.0, 0.85), 43),
    (55.3, 66.3, (12.9, -17.9, 1.75), (12.8, -17.6, 1.55), (11.45, -11.0, 0.8), (11.35, -11.0, 0.82), 45),
    (66.3, 70, (11.6, -18.2, 1.3), (11.6, -17.7, 1.3), (11.3, -11.0, 0.72), (11.3, -11.0, 0.74), 42),
)


def build(st: kit.Stage) -> None:
    from film.world import Location
    st.arena = Location(st, "boss_r1")
    st.hero, st.ada, st.kid = hero, ada, kid = Actor(st, "hero", seed=5), Actor(st, "ada", seed=9), Actor(st, "child", 0.6, seed=3)
    st.box((1.7, 0.42, 0.30), (LOG.x, LOG.y, G), "bark")
    for actor in (hero, ada, kid):
        actor.surface = "stone"
        actor.avoid((LOG.x - .85, LOG.y - .21, G), (LOG.x + .85, LOG.y + .21, LOG.z))

    # Příchod zezadu. Ada obejde kládu před ní a posadí se, hrdina zůstane stát a přehodí si hůl.
    hero.do(0, "place", (10.2, -14.1, G), 88)
    hero.do(0, "walk_to", [(10.5, -12.6, G), (11.3, -11.1, G), (11.9, -10.35, G)], speed=0.98, then=-98)
    hero.do(1.3, "watch", ada)
    hero.do(1.5, "expression", mouth="smile", length=2.5)
    hero.do(3.0, "watch", None)
    ada.do(0, "place", (9.0, -14.3, G), 92)
    ada.do(0, "walk_to", [(8.85, -12.2, G), (9.05, -10.75, G), (9.94, -10.32, G), (SEAT.x, SEAT.y - 0.39, G)], speed=1.02, then=-102)
    ada.do(1.75, "watch", hero)
    ada.do(2.9, "watch", None)
    ada.do(7.1, "sit", seat=SEAT)
    ada.do(9.0, "watch", hero)
    hero.do(7.4, "watch", ada)
    hero.do(8.6, "pose", staff="b")
    hero.do(10.6, "watch", kid)
    ada.do(10.75, "watch", kid)
    ada.do(10.7, "expression", mouth="smile", brows=(1.2, 0))

    # Dítě přiběhne, zastaví, zamává a ukáže, co cestou vidělo.
    kid.do(10.2, "place", (14.8, -12.3, G), 178)
    kid.do(10.3, "expression", mouth="smile", brows=(1.0, 0))
    kid.do(10.25, "run_to", (9.9, -12.2, G), speed=1.38, then=38)
    kid.do(12.0, "watch", ada)
    kid.do(15.65, "wave", length=1.8)
    ada.do(15.95, "wave", length=1.4)
    hero.do(16.25, "nod", length=0.9)
    kid.do(17.75, "point", SMALL_1, length=1.7)
    kid.do(19.4, "watch", ada)
    kid.do(19.5, "walk_to", (9.35, -11.0, G), speed=1.0, then=12)

    # Rozhovor. Oba stojí čelem k sobě, dítě poslouchá jinak než dospělí.
    hero.do(17.5, "pose")
    ada.do(16.4, "stand")
    ada.do(19.9, "turn_to", -48)                         # rozhovor hrají oba ze tří čtvrtin ke kameře
    hero.do(19.52, "turn_to", -143)
    hero.do(18.9, "watch", ada)
    ada.do(19.8, "watch", hero)
    ada.do(20.55, "talk", length=2.95, manner="wide", at=0.32)
    hero.do(20.4, "listen", ada, length=3.3, beats=[0.9, 2.45], first=3)
    kid.do(20.7, "listen", ada, length=3.0, beats=[1.45], first=2)
    hero.do(23.95, "talk", length=3.1, manner="unsure", at=0.35)
    ada.do(23.8, "listen", hero, length=3.4, beats=[0.5, 1.55, 2.75], first=2)
    kid.do(24.0, "watch", hero)

    # Dvě malé bludičky: hrdina rychlým bodnutím, Ada soustředěným kouzlem z dlaně.
    kid.do(POP_1 + 0.12, "watch", SMALL_1)
    hero.do(POP_1 + 0.18, "turn_to", -100)                 # otáčí se čelem ke kameře, ne zády
    hero.do(POP_1 + 0.62, "turn_to", SMALL_1)
    hero.do(POP_1 + 0.55, "watch", SMALL_1)
    ada.do(POP_1 + 0.38, "watch", SMALL_1)
    hero.do(QUICK, "cast", SMALL_1, form="quick", length=LEN["quick"])
    ada.do(POP_2 + 0.45, "watch", SMALL_2)
    ada.do(POP_2 + 0.7, "turn_to", SMALL_2)
    kid.do(POP_2 + 0.95, "watch", SMALL_2)
    kid.do(POP_2 + 1.3, "step", -0.2)
    ada.do(FOCUS, "cast", SMALL_2, form="focus", length=LEN["focus"])
    hero.do(30.6, "watch", SMALL_2)
    kid.do(32.7, "expression", mouth="smile", brows=(1.4, 0), length=4.2)
    kid.do(33.75, "watch", ada)
    kid.do(34.0, "cheer")
    ada.do(33.6, "turn_to", -48)
    ada.do(33.6, "watch", hero)
    hero.do(32.5, "turn_to", -100)
    hero.do(32.95, "turn_to", -143)
    hero.do(32.8, "watch", ada)
    ada.do(34.55, "laugh", length=2.2)
    hero.do(34.9, "laugh", length=1.9, strength=0.8)

    hero.do(35.9, "watch", kid)
    hero.do(36.1, "turn_to", -118)
    ada.do(36.3, "turn_to", -20)
    kid.do(35.5, "walk_to", (9.75, -11.35, G), speed=0.9, then=10)

    # Velká bludička. Leknou se jeden po druhém, hrdina vykročí před ostatní a rána ho porazí.
    hero.do(POP_BIG + 0.16, "watch", BIG)
    hero.do(POP_BIG + 0.2, "gasp", strength=0.6, length=1.2, variant=3)
    ada.do(POP_BIG + 0.36, "watch", BIG)
    ada.do(POP_BIG + 0.42, "gasp", strength=0.8, length=1.4)
    kid.do(POP_BIG + 0.55, "watch", BIG)
    kid.do(POP_BIG + 0.62, "gasp", length=1.5)
    hero.do(POP_BIG + 0.5, "expression", brows=(-0.6, 2.4))
    hero.do(POP_BIG + 0.4, "turn_to", -60)
    hero.do(POP_BIG + 0.8, "walk_to", (12.75, -10.7, G), speed=1.0)
    st.shot_hero, st.shot_ada = STRIKE + 0.2, SECOND + 0.3
    hero.do(st.shot_hero, "fall", BIG)
    ada.do(st.shot_hero + 0.2, "gasp", length=1.1, variant=2)
    ada.do(st.shot_hero + 0.25, "watch", hero)
    kid.do(st.shot_hero + 0.45, "gasp", strength=0.8, length=1.3, variant=1)
    kid.do(st.shot_hero + 0.4, "watch", hero)
    ada.do(41.4, "walk_to", (10.7, -11.75, G), speed=1.0, then=0)
    ada.do(42.7, "watch", BIG)
    kid.do(42.0, "watch", BIG)
    # Adu rána jen zapotácí. Nechá si čas zkontrolovat, kam ji to zasáhlo.
    ada.do(st.shot_ada, "hit", BIG, strength=0.85, recover=True)
    ada.do(st.shot_ada + 1.15, "reach", lambda: ada.body_point(4, -16, 68), hand="b", length=1.7, attack=0.45, release=0.5)
    ada.do(st.shot_ada + 1.1, "watch", lambda: ada.body_point(3, -44, 58))
    ada.do(st.shot_ada + 1.0, "expression", brows=(0.4, -2.0), mouth="frown", length=1.9)
    ada.do(46.4, "watch", hero)
    kid.do(st.shot_ada + 0.35, "watch", ada)

    hero.do(46.0, "stand")
    hero.do(48.6, "watch", BIG)
    hero.do(48.3, "expression", brows=(-0.8, 3.0), mouth="frown")
    hero.do(HEAVY, "cast", BIG, form="heavy", length=LEN["heavy"])
    ada.do(48.6, "watch", BIG)
    kid.do(48.9, "watch", BIG)
    for actor, at in ((kid, 51.2), (ada, 51.5), (hero, 51.9)):
        actor.do(at, "expression", mouth="smile", brows=(1.0, 0))
    ada.do(53.3, "turn_to", -40)
    kid.do(53.22, "turn_to", -45)
    kid.do(52.4, "watch", hero)
    kid.do(53.55, "cheer")
    ada.do(52.0, "watch", hero)
    ada.do(53.9, "cheer", strength=0.8)
    kid.do(55.15, "walk_to", (10.0, -12.25, G), speed=1.05, then=-8)

    # Únava: hrdina si lehne rovně dozadu, dítě o chvíli později přes bok. Ada hrdinu vytáhne, dítě vstane samo.
    hero.do(52.45, "turn_to", -117)
    hero.do(52.45, "watch", None)
    hero.do(53.6, "pose", staff="b")
    hero.do(55.5, "turn_to", -146)
    hero.do(56.0, "lie", length=3.0, via="back")
    hero.do(59.2, "lie", amount=0.6, length=1.15)
    hero.do(59.9, "watch", ada)
    kid.do(55.6, "watch", hero)
    kid.do(57.05, "watch", None)
    kid.do(57.1, "lie", length=3.1, via="hip")
    ada.do(55.3, "turn_to", hero)
    ada.do(55.9, "shake", length=1.0)
    ada.do(57.1, "walk_to", (REST.x - 0.71, REST.y - 0.45, G), speed=1.0, then=-8)
    ada.do(57.6, "pose", open=1.7, length=5.2)
    ada.assist(59.5, hero)
    ada.do(62.45, "step", -0.4, prepare=False)
    hero.do(63.5, "nod", length=0.9)
    kid.do(62.7, "stand", length=3.1)
    kid.do(65.6, "watch", hero)
    kid.do(65.85, "turn_to", -75)
    ada.do(63.4, "watch", hero)
    ada.do(64.4, "watch", kid)
    hero.do(64.2, "watch", kid)
    hero.do(64.25, "turn_to", -100)
    ada.do(64.4, "step", -0.4, prepare=False)
    ada.do(65.4, "turn_to", -85)

    kid.do(66.5, "cheer")
    ada.do(67.0, "nod", length=0.9)
    hero.do(67.3, "laugh", length=1.8, strength=0.8)
    kid.do(68.6, "watch", ada)
    ada.do(68.5, "laugh", length=1.4, strength=0.6)

    # Kouzla a střely
    st.quick = vfx.Bolt(st, "ice", speed=14, scale=0.8, seed=2)
    st.quick.launch(hero.staff_top, SMALL_1, QUICK + LEN["quick"] * CAST_PEAK, charge=0.5)
    st.focus = vfx.Bolt(st, "light", speed=8, scale=0.9, seed=4)
    st.focus.launch(lambda: ada.hand_world("b"), SMALL_2, FOCUS + LEN["focus"] * CAST_PEAK, charge=1.2)
    st.heavy = vfx.Bolt(st, "ice", speed=16, scale=1.1, seed=6)
    st.heavy.launch(hero.staff_top, BIG, HEAVY + LEN["heavy"] * CAST_PEAK, charge=1.0)
    st.sparks = fx.Particles(st, 400, additive=True, gravity=-1.2, drag=1.2)
    st.wisps = [fx.Glow(st, at, "amber", 0.1, 0.0) for at in (SMALL_1, SMALL_2, BIG)]
    st.hurt = fx.Glow(st, BIG, "cream", 0.1, 0.0)


def frame(st: kit.Stage, t: float) -> None:
    for start, end, a0, a1, l0, l1, fov in SHOTS:
        if start <= t < end or end == SHOTS[-1][1]:
            if t - start < 1 / st.fps - 1e-6:
                st.cut()
            w = ramp(t, start, end, "sine")
            st.camera(V(a0).lerp(V(a1), w), V(l0).lerp(V(l1), w), fov=fov)
            break
    st.kid.visible = t >= 10.2                    # rozbíhá se ještě mimo obraz
    # bludičky: vyskočí, visí ve vzduchu a po zásahu zhasnou
    ends = (QUICK + LEN["quick"] * CAST_PEAK + 0.25, FOCUS + LEN["focus"] * CAST_PEAK + 0.45, HEAVY + LEN["heavy"] * CAST_PEAK + 0.17)
    for glow, at, pop, gone, size in zip(st.wisps, (SMALL_1, SMALL_2, BIG), (POP_1, POP_2, POP_BIG), ends, (0.13, 0.13, 0.27)):
        alive = clamp((t - pop) / 0.15) * (1 - clamp((t - gone) / 0.12))
        glow.at = at + V((0, 0, 0.05 * spline((t * 0.9) % 1.0, [(0, 0), (0.5, 1), (1, 0)])))
        pulse = max(spline(t - shot, [(-0.45, 0), (0.0, 1), (0.2, 0)]) for shot in (STRIKE, SECOND)) if size > 0.2 else 0.0
        glow.size, glow.power = size * alive * (1 + 0.6 * pulse), 1.5 * alive
        if abs(t - pop) < 0.02:
            st.sparks.emit(60, at, speed=2.0, color=["yellow", "white", "amber"], size=0.05, life=0.7)
            st.emit("fire", pos=at, strength=0.8, action="pop")
    # jiskry velké bludičky; rána svítí jen na hrudi, obličej a ruce zůstanou čitelné
    st.hurt.size = st.hurt.power = 0.0
    for actor, fired, lands in ((st.hero, STRIKE, STRIKE + 0.2), (st.ada, SECOND, SECOND + 0.3)):
        fly = clamp((t - fired) / (lands - fired))
        if 0 < t - fired <= lands - fired + 0.02:
            st.sparks.emit(12, BIG.lerp(actor.chest_world(), fly), speed=0.5, color=["amber", "white", "yellow"], size=0.06, life=0.28)
        if abs(t - lands) < 0.022:
            st.sparks.emit(50, actor.chest_world(), speed=1.8, color=["amber", "white", "yellow"], size=0.045, life=0.5)
            st.emit("impact", pos=actor.chest_world(), strength=0.8, element="lightning")
        shine = spline(t - lands, [(0, 0), (0.05, 1), (0.35, 0)])
        if shine > 0:
            st.hurt.at = actor.chest_world() + V((0.12, -0.16, 0.0))
            st.hurt.size, st.hurt.power = 0.16 * shine, 0.9 * shine

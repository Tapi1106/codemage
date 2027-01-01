"""Zkušební film vedlejších postav (people_town.py): devět lidí za 29 s, každý přijde svou chůzí a udělá své gesto. Do hry nejde.

0–3,4 stařešina · 3,4–6,4 pekařka · 6,4–9,7 kovář zkouší kladivo · 9,7–12,7 strážný na obhlídce · 12,7–18,4 kupec a učitel mluví
tváří v tvář · 18,4–21,4 námořník · 21,4–25 vesničan a měšťanka · 25–29 všichni pohromadě.
Kontroluje se chůze podle temperamentu, ohyb nových oděvů, předměty v rukou a rozdílnost siluet. Postavy nemají hlas.
"""
from film import kit
from film.puppet import Actor
from film.timeline import ramp

META = {"id": "zkouska_postavy2", "duration": 29.0, "internal": True, "locations": ["boss_r1"],
        "sound": {"ambience": [(0.0, 29.0, "room_arena", 1.0), (0.0, 29.0, "wind", 0.35)], "reverb": "arena",
                  "music": [{"file": "workshop.ogg", "at": 0.0, "from": 0.0, "gain": -4.0, "fade_in": 0.6, "fade_out": 2.0}]}}
V = kit.Vector
G = 0.05

#: (od, do, kamera na začátku, na konci, cíl na začátku, na konci, zorný úhel, kdo je v záběru)
SHOTS = (
    (0.0, 3.4, (11.2, -15.4, 1.15), (11.0, -15.1, 1.12), (8.9, -10.9, 0.98), (9.5, -11.4, 1.08), 44, ("npc_elder",)),
    (3.4, 6.4, (8.2, -15.3, 1.05), (8.35, -15.0, 1.02), (10.6, -10.9, 0.96), (9.75, -11.4, 1.06), 44, ("npc_baker",)),
    (6.4, 9.7, (11.3, -15.2, 0.95), (11.1, -14.9, 0.92), (8.9, -10.9, 0.9), (9.55, -11.4, 0.97), 40, ("npc_smith",)),
    (9.7, 12.7, (11.5, -16.0, 0.8), (11.3, -15.7, 0.78), (8.9, -11.0, 1.02), (9.6, -11.4, 1.04), 40, ("npc_guard",)),
    (12.7, 15.5, (8.6, -15.0, 1.3), (8.55, -14.9, 1.28), (10.35, -10.95, 1.3), (10.35, -10.95, 1.3), 48, ("npc_merchant", "npc_teacher")),
    (15.5, 18.4, (12.1, -15.0, 1.35), (12.15, -14.9, 1.34), (10.38, -10.95, 1.32), (10.35, -10.95, 1.32), 48, ("npc_merchant", "npc_teacher")),
    (18.4, 21.4, (8.2, -15.3, 1.05), (8.35, -15.0, 1.02), (10.6, -10.9, 0.94), (9.8, -11.4, 1.0), 41, ("town_sailor",)),
    (21.4, 25.0, (10.05, -16.2, 1.15), (10.05, -15.5, 1.1), (10.0, -11.0, 0.88), (10.0, -11.2, 0.9), 46, ("npc_villager", "town_woman")),
    (25.0, 29.0, (10.0, -18.9, 2.1), (10.0, -18.6, 2.05), (10.0, -11.0, 0.92), (10.0, -11.0, 0.92), 49, None),
)

#: Skupina na konci: kdo, kde, natočení.
GROUP = (("npc_elder", (7.5, -11.6), -72), ("npc_teacher", (8.1, -10.4), -78), ("npc_baker", (8.75, -11.85), -80), ("npc_guard", (9.35, -10.3), -86),
         ("town_woman", (10.05, -11.95), -92), ("npc_merchant", (10.75, -10.45), -96), ("npc_smith", (11.4, -11.85), -102), ("town_sailor", (12.05, -10.4), -104),
         ("npc_villager", (12.65, -11.5), -110))


def build(st: kit.Stage) -> None:
    from film.world import Location
    st.arena = Location(st, "boss_r1")
    st.cast = cast = {name: Actor(st, name, seed=5 + i, body="sculpt") for i, (name, *_) in enumerate(GROUP)}
    for one in cast.values():
        one.surface = "stone"
    elder, baker, smith, guard = (cast[f"npc_{k}"] for k in ("elder", "baker", "smith", "guard"))
    merchant, teacher, sailor = cast["npc_merchant"], cast["npc_teacher"], cast["town_sailor"]
    man, woman = cast["npc_villager"], cast["town_woman"]

    elder.do(0, "place", (8.35, -10.7, G), -30)
    elder.do(0, "expression", mouth="smile")
    elder.do(0.05, "walk_to", (9.45, -11.4, G), then=-66)
    elder.do(1.9, "watch", (11.1, -15.2, 1.1))
    elder.do(2.35, "nod", count=2, length=1.0)

    baker.do(3.4, "place", (11.5, -10.4, G), -145)
    baker.do(3.4, "expression", mouth="smile", brows=(1.0, 0))
    baker.do(3.45, "walk_to", (9.8, -11.4, G), then=-112)
    baker.do(4.7, "watch", (8.3, -15.1, 1.05))
    baker.do(5.0, "wave", length=1.4)

    smith.do(6.4, "place", (8.1, -10.5, G), -30)
    smith.do(6.45, "walk_to", (9.45, -11.4, G), then=-66)
    smith.do(8.0, "watch", lambda: smith.hand_world("a"))       # prohlédne kladivo, dvakrát jím potěžká
    smith.do(7.9, "pose", arm_a=(52, 78, 34), blend=0.3)
    smith.do(8.45, "pose", arm_a=(38, 40, 26), blend=0.14)
    smith.do(8.75, "pose", arm_a=(48, 74, 34), blend=0.28)
    smith.do(9.15, "expression", mouth="smile", brows=(1.0, 0))
    smith.do(9.15, "watch", (11.2, -15.0, 1.0))
    smith.do(9.2, "nod", length=0.5)

    guard.do(9.7, "place", (7.9, -10.4, G), -30)
    guard.do(9.7, "expression", brows=(-0.6, 1.5))
    guard.do(9.75, "walk_to", (9.5, -11.4, G), then=-70)
    guard.do(9.8, "watch", (13.5, -13.0, 1.2))
    guard.do(11.2, "watch", (7.5, -15.0, 1.2))
    guard.do(12.0, "watch", (11.4, -15.7, 0.9))
    guard.do(12.15, "nod", length=0.5)

    merchant.do(12.7, "place", (9.72, -11.0, G), 0)
    teacher.do(12.7, "place", (10.98, -11.0, G), 180)
    merchant.do(12.7, "watch", teacher)
    teacher.do(12.7, "watch", merchant)
    merchant.do(12.7, "expression", mouth="smile", brows=(1.0, 0))
    merchant.do(12.8, "talk", length=2.7)
    teacher.do(12.75, "listen", merchant, length=2.7, beats=[0.7, 1.9])
    teacher.do(15.6, "talk", length=2.6)
    merchant.do(15.5, "listen", teacher, length=2.7, beats=[0.8, 2.0])
    merchant.do(17.4, "expression", mouth="grin", brows=(1.6, 0))

    sailor.do(18.4, "place", (11.6, -10.4, G), -174)
    sailor.do(18.4, "expression", mouth="smile")
    sailor.do(18.45, "walk_to", (9.8, -11.4, G), then=-112)
    sailor.do(19.8, "watch", (8.3, -15.1, 1.05))
    sailor.do(20.0, "laugh", length=1.4)

    man.do(21.4, "place", (8.0, -10.2, G), -28)
    woman.do(21.4, "place", (11.75, -10.5, G), -152)
    man.do(21.45, "walk_to", (9.45, -11.15, G), then=-8)
    woman.do(21.85, "walk_to", (10.55, -11.15, G), then=188)
    man.do(21.4, "watch", woman)
    woman.do(21.4, "watch", man)
    for one in (man, woman):
        one.do(21.4, "expression", mouth="smile", brows=(1.0, 0))
    man.do(23.0, "bow", length=1.5)
    woman.do(23.35, "talk", length=1.55)

    for i, (name, (x, y), facing) in enumerate(GROUP):
        one = cast[name]
        one.do(25.0, "place", (x, y, G), facing)
        one.do(25.0, "pose")
        one.do(25.0, "watch", (10.0, -17.4, 1.6))
        one.do(25.0, "expression", mouth=("smile", "smile", "grin")[i % 3], brows=(1.0, 0))
    for name, kind, at, length in (("npc_baker", "wave", 25.4, 2.2), ("town_sailor", "wave", 25.7, 2.2), ("npc_smith", "laugh", 26.6, 1.4), ("npc_elder", "nod", 25.8, 1.1),
                                   ("npc_merchant", "bow", 26.0, 1.7), ("npc_guard", "nod", 26.9, 0.7), ("town_woman", "wave", 26.3, 2.0), ("npc_villager", "nod", 26.9, 0.9),
                                   ("npc_teacher", "nod", 26.4, 1.0)):
        cast[name].do(at, kind, length=length)


def frame(st: kit.Stage, t: float) -> None:
    for start, end, a0, a1, l0, l1, fov, who in SHOTS:
        if start <= t < end or end == SHOTS[-1][1]:
            if t - start < 1 / st.fps - 1e-6:
                st.cut()
            w = ramp(t, start, end, "sine")
            st.camera(V(a0).lerp(V(a1), w), V(l0).lerp(V(l1), w), fov=fov)
            for name, one in st.cast.items():
                one.visible = who is None or name in who
            break

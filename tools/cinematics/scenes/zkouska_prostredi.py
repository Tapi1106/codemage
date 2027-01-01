"""Zkušební film prostředí: pomalé průlety místy (povrchy, zeleň, drobnosti, pozadí, světlo postav). Do hry nejde.
Hlídá se v něm hlavně pohyb: nic se nesmí mihotat, proskakovat ani zakrývat nízkou kameru.

   0–5 s    lesní aréna: nízko trávou ke hrdinovi a dvouhlavému vlkovi
   5–10 s   bažina: oblouk mezi podzimními stromy
  10–14 s   nádvoří z kamene: jízda podél zdi
  14–19 s   les u tůně: břeh, kmeny a kapradí
  19–24 s   prolog ve dne: od lucerny k věži
  24–28 s   totéž místo za měsíční noci
"""
from film import kit
from film.creature import Creature
from film.puppet import Actor
from film.timeline import ease
from film.world import Location

META = {"id": "zkouska_prostredi", "duration": 28.0, "internal": True,
        "locations": ["boss_r2", "boss_r5", "boss_r1", ("forest", 103, 26, 50), "prologue"]}
V = kit.Vector

#: od, do, místo, kamera od → do, kam hledí od → do, zorný úhel, hrdina (poloha, natočení) – vše v souřadnicích mapy
SHOTS = (
    (0.0, 5.0, "boss_r2", (6.0, -14.4, 0.6), (6.9, -13.9, 1.0), (11.0, -5.0, 1.75), (11.2, -5.0, 1.75), 54, (12.3, -9.2, 0.0), 105),
    (5.0, 10.0, "boss_r5", (7.2, -14.6, 1.1), (10.6, -14.0, 1.5), (10.0, -4.0, 1.7), (12.0, -4.0, 1.6), 52, (10.2, -8.4, 0.0), -110),
    (10.0, 14.0, "boss_r1", (5.6, -11.8, 0.9), (8.8, -12.2, 1.2), (12.5, -3.0, 1.7), (14.0, -3.5, 1.6), 54, (10.6, -8.2, 0.0), -100),
    (14.0, 19.0, "forest", (102.9, -24.7, 58.0), (105.4, -24.6, 58.2), (104.6, -29.0, 58.1), (104.9, -29.0, 58.1), 62, (104.7, -28.0, 57.33), 100),
    (19.0, 24.0, "prologue", (5.4, -9.8, 1.0), (8.0, -10.6, 1.3), (12.0, -2.0, 2.0), (13.0, -2.5, 1.9), 54, (10.4, -7.0, 0.0), -110),
    (24.0, 28.0, "prologue", (8.0, -10.6, 1.3), (9.8, -11.0, 1.4), (13.0, -2.5, 1.9), (13.6, -3.0, 1.8), 54, (10.4, -7.0, 0.0), -110),
)


def build(st: kit.Stage) -> None:
    st.places = {}
    for k, name in enumerate(("boss_r2", "boss_r5", "boss_r1", "forest", "prologue")):
        spot = {"spot": (103, 26), "radius": 50} if name == "forest" else {}
        st.places[name] = place = Location(st, name, offset=(600.0 * k, 0, 0), light=False, **spot)
        place.sway(0.6)
    st.hero = Actor(st, "hero", seed=5)
    st.wolf = Creature(st, "two_headed_wolf", seed=7)
    st.wolf.at(V((9.4, -6.2, 0.0)), facing=-60)


def frame(st: kit.Stage, t: float) -> None:
    index = next((k for k, shot in enumerate(SHOTS) if t < shot[1]), len(SHOTS) - 1)
    start, end, name, a, b, look_a, look_b, fov, stand, facing = SHOTS[index]
    place, k = st.places[name], (t - start) / (end - start)
    if index == len(SHOTS) - 1:
        st.night()
    else:
        place.daylight()
    slow = 0.5 * k + 0.5 * ease(k)
    shift = place.offset
    st.hero.at(V(stand) + shift, facing)
    st.wolf.visible = index == 0
    st.camera(V(a).lerp(V(b), slow) + shift, V(look_a).lerp(V(look_b), slow) + shift, fov)

"""Zkouška gest Strážce typů: výměna dvou kamenů v typovém štítu, pak úder pěstí do dlažby a zásah. Do hry nejde.

0,0–8,2   aréna boss_r1: rozevře předloktí, špičatý kámen narazí na kruh a kulatý na klín, prohodí se, zaklapnou, napne se mříž,
          Strážce povolí jednu pěst
8,2–12    úder: klouby pěstí dosednou po sobě, učeň uskočí a vrátí kouzlo, které hned otočí jednu hlavu a pak zvedne hrudník
"""
from film import fx, kit
from film.creature import Creature
from film.puppet import Actor
from film.timeline import key, ramp
from film.world import Location
from scenes.zkouska_boss import Echo, look

META = {"id": "zkouska_gesto_type_guardian", "duration": 12.0, "internal": True, "locations": ["boss_r1"],
        "sound": {"ambience": [(0.0, 12.0, "room_arena", 1.0), (0.0, 12.0, "wind", 0.35)], "reverb": "arena"}}
V = kit.Vector
STRIKE, HIT = 8.2, 10.55


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r1")
    spawn = place.boss_spawn
    st.echo = Echo(st)
    st.echo.colors = ("tan", "ash")
    st.shielder = Creature(st, "type_guardian", seed=7, tag="strazce_stit").at(spawn, facing=-90)
    st.shielder.do(0.15, "shield")
    st.home = spawn + V((0, -2.2, 0))                                  # úder kus dál od jižní zdi, ať je vidět i rozmach
    st.boss = Creature(st, "type_guardian", seed=7, tag="strazce_uder").at(spawn, facing=-90)
    st.boss.at(st.boss.stand_off(st.home + V((0, 0.35, 0))), facing=-90)
    st.boss.do(STRIKE + 0.1, "attack", st.home + V((0, 0.35, 0))).do(HIT, "hit", source=st.home)
    st.hero = Actor(st, "hero", seed=5)
    st.bolt = fx.Glow(st, color="sky", size=0.5, power=0.0)


def frame(st: kit.Stage, t: float) -> None:
    st.place.daylight()
    st.echo.update(st)
    a, b, none = st.shielder, st.boss, V((0, 0, 0))
    a.visible, b.visible = t < STRIKE, t >= STRIKE
    st.bolt.power = 0.0
    spawn = st.place.boss_spawn
    if t < STRIKE:                                                      # nízký celek ze tří čtvrtin, pomalý nájezd, obě ruce v obraze
        st.hero.at(V((st.place.player.x, st.place.player.y, 0))).look_at(a.pos)
        a.watch(spawn + V((-0.6, -7.0, 1.6)))
        w = ramp(t, 0.0, 7.6)
        look(st, spawn + V((-1.5 + 0.5 * w, -7.3 + 1.0 * w, 1.15 + 0.15 * w)), spawn + V((0.0, 0, 1.85)), 47, a.jolt(0.04))
        return
    since = -b.until_impact(t) if t < HIT else t - HIT + 1.0
    back = key(since, [(-0.46, 0.0), (-0.06, 1.0, "out"), (3.0, 1.0)])
    duck = key(since, [(-0.40, 0.0), (0.02, 1.0, "out"), (0.5, 0.6), (0.9, 0.1)])
    cast = max(0.0, 1.0 - abs(t - (HIT - 0.12)) / 0.4)
    st.hero.at(st.home - V((0, 0.75 * back, 0))).look_at(b.pos).watch(b.head(0))
    st.hero.set(crouch=0.45 * duck, lean=-15 * duck + 10 * cast, staff_rot=35 * cast, eyes="wide" if duck > 0.2 else "open",
                arm_a=(6 + 95 * cast, 8 + 10 * cast, 5) if cast > 0.02 else None)
    b.watch(st.hero.head_world())
    fly = (t - (HIT - 0.17)) / 0.17
    if 0.0 <= fly <= 1.0:
        st.bolt.power, st.bolt.at = 2.2, st.hero.staff_top().lerp(b.head(0) + V((0, -0.3, -0.1)), fly)
    mid = b.pos.lerp(st.home, 0.45)
    look(st, V((mid.x - 7.6, mid.y - 4.6, 1.5)), V((mid.x, mid.y, 1.98)), 58, b.jolt(0.05))

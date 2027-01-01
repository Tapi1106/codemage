"""Zkušební záběr dílny: skutečná aréna prvního bosse a boss jako 3D těleso. Do hry nejde."""
from film import fx, kit, puppet
from film.puppet import Actor
from film.world import Location

META = {"id": "zkouska", "duration": 6.0, "internal": True, "locations": ["boss_r1"]}
V = kit.Vector


def build(st: kit.Stage) -> None:
    st.arena = Location(st, "boss_r1")
    st.hero = Actor(st, "hero", seed=5)
    st.boss = fx.Relief(st, "enemies/type_guardian", 1.3)
    st.dust = fx.Particles(st, 600, additive=False, gravity=-2.0)


def frame(st: kit.Stage, t: float) -> None:
    arena = st.arena
    boss_at = arena.boss_spawn
    st.hero.at(arena.player).look_at(boss_at)
    st.hero.watch(st.boss.top())
    st.boss.at(boss_at).look_at(arena.player).play("idle" if t < 3 else "attack", t if t < 3 else t - 3)
    st.boss.reveal = min(1.0, t / 1.5)
    if t < 1.5:
        st.camera(arena.player + V((-2.5, -5, 1.2)), boss_at + V((0, 0, 2.0)), fov=50)
    elif t < 3:
        st.camera(boss_at + V((4.5, -5.5, 0.6)), boss_at + V((0, 0, 2.2)), fov=45)
    elif t < 4.5:
        st.camera(boss_at + V((-7, -2.5, 3.5)), boss_at + V((0, 0, 1.8)), fov=40)
    else:
        st.camera(arena.game_camera, arena.player + V((0, 2, 1)), fov=60)

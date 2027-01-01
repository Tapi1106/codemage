"""Zkouška gest Hydry: tři hlavy z tůně po jedné, sklonění brad k protivníkovi, ponoření a výpad se zásahem. Do hry nejde.

0,0–6,6   severozápadní tůň arény boss_r5: tři kruhy, první a druhá hlava, vpravo volné místo, třetí se vztyčí a setřese vodu
6,6–12,4  trup se opře o břeh, brady se zleva doprava skloní k učni, třetí zasyčí; pak krky zmizí pod vodou
12,4–16   výpad hlavy na učně: oblouk nad ostatními krky, sklapnutí na hraně cíle, ráz a návrat
"""
from film import kit, vfx
from film.creature import Creature
from film.puppet import Actor
from film.timeline import key, ramp
from film.world import Location
from scenes.zkouska_boss import Echo, look

META = {"id": "zkouska_gesto_hydra", "duration": 16.0, "internal": True, "locations": ["boss_r5"],
        "sound": {"ambience": [(0.0, 16.0, "room_arena", 1.0), (0.0, 16.0, "wind", 0.35)], "reverb": "arena"}}
V = kit.Vector
HEADS = (0.7, 2.1, 4.1)                     # kdy která hlava prorazí hladinu
MENACE, DOWN, BITE = 6.6, 10.3, 12.4
POOL = V((2.5, -3.5, -0.35))                # jižní rameno severozápadní tůně, výška její hladiny


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r5")
    st.water = vfx.Surface(st, (2.5, -2.5, 0.0), radius=3.0, step=0.2)
    st.splash = vfx.Splash(st, surface=st.water, seed=3)
    st.rings = vfx.Splash(st, surface=st.water, seed=4)
    st.bubbles = vfx.Ripples(st, spots=[tuple(POOL)], count=9, rate=0.5, size=0.55, seed=5)
    st.echo = Echo(st)
    st.echo.colors = ("sky", "ice")
    st.hydra = Creature(st, "hydra", seed=8, tag="hydra_tun", surface="water").at(POOL, facing=-90)
    st.hydra.puddle = False
    st.hydra.do(0.0, "emerge", at=HEADS).do(MENACE, "menace", at=(0.8, 1.5, 2.2)).do(DOWN, "submerge")
    spawn = place.boss_spawn
    st.fighter = Creature(st, "hydra", seed=8, tag="hydra_boj", surface="water").at(spawn, facing=-90)
    st.home = spawn + V((0, -4.0, 0))
    st.target = st.home + V((0, 0, 1.45))
    st.fighter.at(st.fighter.stand_off(st.target, gap=0.12), facing=-90)
    st.fighter.do(BITE + 0.25, "attack", st.target, gap=0.12)
    st.hero = Actor(st, "hero", seed=5)
    st.fired = set()


def once(st: kit.Stage, name: str, when: bool) -> bool:
    if when and name not in st.fired:
        st.fired.add(name)
        return True
    return False


def frame(st: kit.Stage, t: float) -> None:
    place, pool, boss = st.place, st.hydra, st.fighter
    place.daylight()
    st.echo.update(st)
    pool.visible, boss.visible = t < BITE, t >= BITE
    p = V((place.player.x, place.player.y, 0))
    st.bubbles.visible = t < BITE
    st.bubbles.strength = key(t, [(0, 1.0), (HEADS[2], 1.0), (HEADS[2] + 1.5, 0.35), (DOWN + 1.0, 0.4), (DOWN + 2.0, 1.0)])
    st.bubbles.spots = _spots(pool, t)
    pool.watch(p + V((-4.0, 0.6, 1.2)) if t > MENACE else V((2.9, -10.0, 0.6)))
    for k, at in enumerate(HEADS):                                      # kruh, proražení hladiny, setřesená voda
        if once(st, f"ring{k}", t >= max(0.0, at - 0.62)):
            st.rings.fire(pool.water_at(k), 0.35)
        if once(st, f"rise{k}", t >= at + 0.02):
            pool.after(lambda k=k: st.splash.fire(pool.water_at(k), 0.9 + 0.15 * k), st.splash)
        if once(st, f"dive{k}", t >= DOWN + (0.3, 0.7, 1.1)[k] + 0.72):
            pool.after(lambda k=k: st.splash.fire(pool.water_at(k), 0.8), st.splash)
    if once(st, "shake", t >= HEADS[2] + 1.6):
        st.splash.fire(pool.water_at(2), 1.2)
    for k, at in enumerate(HEADS):                                      # z brady crčí voda
        if at + 0.4 < t < at + 2.6:
            pool.after(lambda k=k, w=1.0 - (t - at - 0.4) / 2.2: st.splash.drops.emit(
                1 + int(3 * w), pool.mouth(k) + V((0, 0, -0.12)), velocity=(0, 0, -0.4), speed=0.25, size=0.022, life=0.9, jitter=0.16), st.splash)
    if t < BITE:
        hero_at = p
        st.hero.at(hero_at).look_at(POOL).watch(pool.head(0 if t < HEADS[1] else 2))
    else:
        since = -boss.until_impact(t) if t > BITE + 0.3 else -1e3
        flinch = key(since, [(-0.06, 0.0), (0.22, 1.0, "out"), (0.8, 0.9), (1.7, 0.35)])
        st.hero.at(st.home - V((0, 1.0 * flinch, 0))).look_at(boss.pos).watch(boss.head(1))
        st.hero.set(crouch=0.4 * flinch, lean=-14 * flinch, eyes="wide" if flinch > 0.2 else "open")
    none = V((0, 0, 0))
    if t < MENACE:                                                      # nad hladinou, jízda s vlnou nechá vpravo volné místo
        w = ramp(t, 0.2, 6.4)
        look(st, POOL + V((-1.5 + 1.3 * w, -4.7 - 0.9 * w, 2.0 - 0.3 * w)), POOL + V((-0.1 + 0.35 * w, 0, 0.35 + 0.95 * w)), 58, none)
    elif t < BITE:                                                      # od vnitřního břehu, pomalý zdvih
        w = ramp(t, MENACE, BITE)
        look(st, POOL + V((-1.0 - 0.9 * w, -7.6, 1.5 + 0.9 * w)), POOL + V((0.45, -0.4, 1.85)), 60, pool.jolt(0.03))
    else:                                                               # celý oblouk výpadu ze strany
        mid = boss.pos.lerp(st.home, 0.5)
        look(st, V((mid.x - 8.2, mid.y - 2.6, 1.9)), V((mid.x, mid.y + 0.1, 2.0)), 50, boss.jolt(0.05))


def _spots(pool: Creature, t: float):
    """Bubliny jdou před hlavou, která teprve vyjde: zleva doprava."""
    import numpy as np
    n = 0 if t < HEADS[0] else 1 if t < HEADS[1] else 2
    at = pool.water_at(n)
    if t > DOWN + 1.0:                                                  # po ponoření míří kal k místu, kde Hydra nastoupí
        at = POOL + V((min(1.1, 0.7 * (t - DOWN - 1.0)), -0.05, 0))
    around = [(at.x + dx, at.y + dy, POOL.z) for dx, dy in ((0, 0), (0.16, 0.08), (-0.14, -0.1), (0.05, -0.17), (-0.1, 0.16))]
    return np.array(around, np.float32)

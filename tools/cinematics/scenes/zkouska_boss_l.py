"""Zkušební film sochaných bossů, skupina L: Stín Dangling, Generický Mág a Undefined Behavior za 40 s. Do hry nejde.

Souboje mají stavbu i střih ze `zkouska_boss` (příchod, řev, cesta, útok na hrdinu, zásah, pád). Za nimi jdou dvě
ukázky toho, co po bossech chtějí scénáře jejich nástupů: Stín drží v pěsti světelné nitě a pomalu ji otevře;
Undefined Behavior stojí předními nohami na svislé stěně, prostředními na šikmině a zadními na zemi (Creature.pin),
přenáší váhu a roztáhne bzučící křídla.
"""
import math

import bpy

from film import fx, kit
from film.creature import Creature
from film.timeline import clamp, key, ramp
from scenes import zkouska_boss as base
from scenes._bossa import crossed

META = {"id": "zkouska_boss_l", "duration": 40.0, "internal": True, "locations": ["boss_r6", "boss_r8", "boss_r9"],
        "sound": {"foley_under_lu": 0.0,                        # zkušební film nemá hudbu, ruchy smějí vést
                  "ambience": [(0.0, 40.0, "room_arena", 0.4)], "elements": {"generic_mage": "light"}}}
V = kit.Vector

CAST = [
    dict(rig="dangling_shadow", arena="boss_r6", surface="stone", walled=True, dust=("plum", "dusk"), dist=4.3, aim=1.3,
         arrive=0.0, calm=2.6, roar=2.7, walk=5.2, attack=6.4, hit=7.9, fall=8.4, end=10.9,
         cams={"arrive": ("spawn", (-3.6, -8.6, 2.6), .52, 70), "roar": ("spawn", (-4.6, -7.4, 1.4), .6, 68),
               "walk": ("spawn", (-5.4, -5.2, 0.9), .45, 66), "strike": ("mid", (-5.2, -4.6, 2.0), .42, 66),
               "hit": ("stop", (-4.6, -6.6, 1.3), .42, 64), "after": ("stop", (-4.6, -6.2, 3.0), .22, 62)}),
    dict(rig="generic_mage", arena="boss_r8", surface="stone", walled=True, dust=("plum", "mist"), dist=5.6, aim=1.3,
         arrive=0.0, calm=3.7, roar=3.7, walk=6.1, attack=7.3, hit=8.95, fall=9.35, end=12.0,
         cams={"arrive": ("spawn", (-5.0, -7.0, 2.3), .5, 72), "roar": ("spawn", (-5.3, -6.4, 1.3), .55, 72),
               "walk": ("spawn", (-5.4, -5.4, 0.9), .45, 66), "strike": ("mid", (-6.1, -3.4, 2.0), .42, 76),
               "hit": ("stop", (-5.8, -5.4, 1.3), .42, 76), "after": ("stop", (-4.6, -6.2, 3.0), .22, 62)}),
    dict(rig="undefined_behavior", arena="boss_r9", surface="stone", walled=True, dust=("sky", "dusk"), dist=4.7, aim=1.25,
         arrive=0.0, calm=2.8, roar=2.8, walk=5.1, attack=6.3, hit=7.8, fall=8.3, end=11.1,
         cams={"arrive": ("spawn", (-3.8, -8.4, 2.4), .5, 64), "roar": ("spawn", (-4.8, -7.4, 1.3), .55, 68),
               "walk": ("spawn", (-5.6, -5.2, 0.8), .42, 66), "strike": ("mid", (-3.9, -5.4, 2.0), .46, 72),
               "hit": ("stop", (-5.9, -2.6, 1.5), .46, 84), "after": ("stop", (-6.0, -3.6, 3.3), .28, 74)}),
]
FIST = round(sum(item["end"] for item in CAST), 3) - 1e-3     # kdy začíná ukázka pěsti a kdy ukázka opor
GRIP = FIST + 2.2
SLOPE, FOOT, TOP = math.radians(24), -0.55, 2.2      # šikmina: sklon, kde začíná a kde ji končí stěna (metry před bossem)


def build(st: kit.Stage) -> None:
    base.build_film(st, CAST)
    arena = st.arenas["boss_r6"]
    st.fist = Creature(st, "dangling_shadow", seed=21, tag="stin_pest").at(arena.boss_spawn, facing=-90)
    st.threads = fx.Trails(st, 80, name="threads")
    st.palm = fx.Glow(st, color="mint", size=0.24, power=0.0)
    spawn = st.arenas["boss_r9"].boss_spawn
    st.bug = Creature(st, "undefined_behavior", seed=22, tag="ub_opory").at(spawn, facing=-90)
    # opory: klín a na jeho konci stěna (boss hledí k −y)
    rise = (TOP - FOOT) * math.tan(SLOPE)
    points = [(x, -y, z) for x in (-2.3, 2.3) for y, z in ((FOOT, 0.0), (TOP, 0.0), (TOP, rise))]
    mesh = bpy.data.meshes.new("wedge")
    mesh.from_pydata(points, [], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (0, 3, 4, 1), (1, 4, 5, 2)])
    kit.paint(mesh, "slate")
    st.props = [st.add("wedge", mesh, st.toon, tuple(spawn)),
                st.box((4.6, 0.5, 2.35), tuple(spawn + V((0, -TOP - 0.25, 0))), "dusk")]


def fist(st: kit.Stage, t: float) -> None:
    """Pěst před hrudí, z ní visí světelné nitě; prsty se pomalu otevřou a nitě se rozplynou."""
    boss, spawn = st.fist, st.arenas["boss_r6"].boss_spawn
    opened = ramp(t, 0.8, 1.9)
    boss.watch(boss.hand(0))
    boss.set(**{"arm_raise#-1": -16, "arm_swing#-1": 6, "elbow_open#-1": -55, "grip#-1": 1.1 * opened - 0.1, "head_pitch": 12})
    st.threads.clear()
    r, g, b, _ = kit.col("mint")

    def threads() -> None:                                              # nitě visí z hotové pózy pěsti
        hand = boss.hand(0)
        for k in range(5):
            fade = clamp(1.0 - 1.6 * opened + 0.12 * k)
            if fade <= 0.0:
                continue
            line = [hand + V((0.05 * (k - 2) + 0.10 * (k - 2) * s + 0.05 * s * math.sin(t * 2.3 + k * 1.7 + s * 4), -0.05 * s,
                              -1.5 * s - 0.9 * opened * s)) for s in (n / 10 for n in range(11))]
            st.threads.line([tuple(p) for p in line], 0.035, (r, g, b, 1.4 * fade))

    boss.after(threads, st.threads)
    st.palm.power = 1.4 * (1.0 - opened) + 0.2
    boss.carry(st.palm, "hand", 0)
    focus = spawn + V((-0.45, -0.8, 2.25))
    base.look(st, focus + V((-1.6, -4.2, 0.35 - 0.1 * t)), focus + V((0.25, 0, 0.1)), 46, V((0, 0, 0)))


def stand(st: kit.Stage, t: float) -> None:
    """Přední pár na stěně, prostřední na šikmině, zadní na zemi; váha jde zepředu dozadu a zpět, pak křídla."""
    boss, spawn = st.bug, st.arenas["boss_r9"].boss_spawn
    swing = math.sin(t * math.tau / 2.6)
    wings = ramp(t, 1.5, 1.9)
    boss.set(shift_f=6 * swing, shift_l=5 * math.sin(t * math.tau / 2.6 + 1.2), shift_u=10, pitch=-15 - 5 * swing, roll=3 * math.cos(t * math.tau / 2.6),
             wing=24 * wings, buzz=0.9 * wings, jaw=0.25 + 0.2 * swing)
    slope = V((0, math.sin(SLOPE), math.cos(SLOPE)))
    for k, leg in enumerate(boss.legs):
        row, side = k % 3, 1 if leg["home"][1] >= 0 else -1            # řada 0 přední, 1 prostřední, 2 zadní; vlevo = +x
        x = side * abs(leg["home"][1])
        if row == 0:
            step = math.sin(math.pi * ramp(t, 0.5 + 0.7 * (side > 0), 0.95 + 0.7 * (side > 0)))   # jedna po druhé přehmátne výš
            up = 0.25 * ramp(t, 0.5 + 0.7 * (side > 0), 0.95 + 0.7 * (side > 0))
            boss.pin(k, spawn + V((x * 0.75, -TOP + 0.22 * step, 1.75 + up)), (0, 1, 0))
        elif row == 1:
            y = 0.55
            boss.pin(k, spawn + V((x, -y, (y - FOOT) * math.tan(SLOPE))), slope)
        else:
            boss.pin(k, spawn + V((x, 1.05, 0)), (0, 0, 1))
    boss.watch(spawn + V((-2.5, -5.0, 2.6)))
    angle = math.radians(key(t, [(0, -74), (4.0, -20, "inout")]))      # oblet ze strany dopředu
    focus = spawn + V((0, -0.3, 2.1))
    base.look(st, focus + V((7.4 * math.sin(angle), -7.4 * math.cos(angle), 0.4 + 2.6 * ramp(t, 0.5, 3.2))), focus, 68, V((0, 0, 0)))


def frame(st: kit.Stage, t: float) -> None:
    st.fist.visible, st.bug.visible = FIST <= t < GRIP, t >= GRIP
    for prop in st.props:
        prop.hide_render = t < GRIP
    st.threads.visible = FIST <= t < GRIP
    st.palm.power = 0.0
    if t < FIST:
        base.frame_film(st, t)
        return
    for item in st.cast:
        item["boss"].visible = False
    arena = st.arenas["boss_r6" if t < GRIP else "boss_r9"]
    arena.daylight()
    st.echo.update(st)
    st.bolt.power = st.spell.power = 0.0
    st.hero.at(arena.boss_spawn + V((0, -30.0, 0)))                    # hrdina je mimo záběr
    if t < GRIP:
        fist(st, t - FIST)
        for born, power in ((0.3, 1.0), (1.25, 0.6)):                  # nitě se napnou mezi prsty; otevřená dlaň je pustí
            if crossed(st, t, FIST + born):
                st.emit("thread", st.fist.hand(0), power, t=FIST + born, actor=st.fist.tag)
    else:
        stand(st, t - GRIP)

"""Zkušební film kamenných kolosů a rytíře (Strážce typů, Lavinový golem, Strážce vzpomínek, Rytíř dědičnosti). Do hry nejde.

Stavbu i střih bere ze `zkouska_boss`. Aby se čtyři bossové vešli do čtyřiceti vteřin, každý ukáže jen to, čím se liší:
`skip` vynechá akce, které jsou vidět na listech póz (boss_gallery.py).
"""
from film import kit
from scenes import zkouska_boss as base

META = {"id": "zkouska_boss_k", "duration": 40.0, "internal": True, "locations": ["boss_r1", "boss_r3", "boss_r7"]}

CAST = [
    dict(rig="type_guardian", arena="boss_r1", surface="stone", walled=True, dust=("mist", "ash"), dist=4.6, aim=1.1, skip=("hit",),
         arrive=-0.6, calm=2.6, roar=2.6, walk=4.75, attack=5.95, hit=8.0, fall=8.0, end=11.1,
         cams={"arrive": ("spawn", (4.6, -9.0, 1.5), .5, 58), "roar": ("spawn", (-4.2, -7.4, 0.6), .5, 64), "strike": ("mid", (-6.0, -4.2, 1.7), .34, 64),
               "hit": ("stop", (-5.4, -5.0, 1.1), .44, 66), "after": ("stop", (-4.6, -5.2, 2.6), .3, 64)}),
    dict(rig="avalanche_golem", arena="boss_r3", surface="snow", dust=("ice", "mist"), dist=4.8, aim=1.1, skip=("roar", "hit"),
         arrive=-0.9, calm=3.0, roar=3.0, walk=2.8, attack=4.15, hit=7.5, fall=7.5, end=11.9,
         cams={"arrive": ("spawn", (-5.6, -8.6, 1.4), .42, 58), "roar": ("spawn", (4.2, -8.8, 0.7), .5, 62), "strike": ("mid", (6.2, -4.4, 1.7), .34, 64),
               "hit": ("stop", (8.6, -4.6, 1.3), .42, 62), "after": ("stop", (8.4, -4.4, 3.2), .28, 62)}),
    dict(rig="memory_guardian", arena="boss_r1", surface="stone", walled=True, dust=("moss", "ash"), dist=5.4, aim=1.1, skip=("arrive", "walk", "attack", "hit"),
         enter=1.0, arrive=-0.4, calm=2.2, roar=2.3, walk=5.2, attack=5.3, hit=5.3, fall=5.1, end=8.6,
         cams={"arrive": ("spawn", (-4.8, -6.2, 0.7), .46, 62), "roar": ("spawn", (4.4, -8.2, 1.1), .5, 60),
               "hit": ("spawn", (4.8, -7.6, 1.3), .44, 68), "after": ("spawn", (4.2, -7.0, 1.9), .38, 66)}),
    dict(rig="inheritance_knight", arena="boss_r7", surface="stone", walled=True, dust=("mist", "ash"), dist=4.6, aim=1.25, skip=("roar", "walk", "hit"),
         arrive=-1.0, calm=2.2, roar=2.2, walk=2.2, attack=2.4, hit=5.1, fall=5.0, end=8.4,
         cams={"arrive": ("spawn", (-4.6, -7.6, 1.0), .5, 62), "strike": ("mid", (-5.9, -4.4, 1.6), .5, 70),
               "hit": ("spawn", (-5.2, -6.4, 1.1), .48, 66), "after": ("spawn", (-4.8, -6.4, 1.7), .4, 62)}),
]


def build(st: kit.Stage) -> None:
    base.build_film(st, CAST)


def frame(st: kit.Stage, t: float) -> None:
    base.frame_film(st, t)

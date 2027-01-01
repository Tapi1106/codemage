"""Čas ve filmu: klíče, náběhy a plynulý šum. Bez Blenderu, dá se zkoušet i samostatně."""
from __future__ import annotations

import math


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _back(x: float) -> float:
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def _bounce(x: float) -> float:
    n, d = 7.5625, 2.75
    if x < 1 / d:
        return n * x * x
    if x < 2 / d:
        x -= 1.5 / d
        return n * x * x + 0.75
    if x < 2.5 / d:
        x -= 2.25 / d
        return n * x * x + 0.9375
    x -= 2.625 / d
    return n * x * x + 0.984375


EASES = {
    "linear": lambda x: x,
    "in": lambda x: x * x * x,
    "out": lambda x: 1 - (1 - x) ** 3,
    "inout": lambda x: x * x * x * (x * (x * 6 - 15) + 10),
    "back": _back,                                   # přestřelí a vrátí se: gesta s vahou
    "bounce": _bounce,
    "hold": lambda x: 0.0 if x < 1 else 1.0,          # skok až na konci úseku
    "sine": lambda x: 0.5 - 0.5 * math.cos(math.pi * x),
}


def ease(x: float, kind: str = "inout") -> float:
    return EASES[kind](clamp(x))


def lerp(a, b, w: float):
    """Míchá čísla i n-tice čísel."""
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, w) for x, y in zip(a, b))
    return a + (b - a) * w


def key(t: float, points: list, kind: str = "inout"):
    """Hodnota v čase t podle klíčů [(čas, hodnota[, náběh]), …]. Náběh patří úseku, který v klíči končí."""
    if t <= points[0][0]:
        return points[0][1]
    for before, after in zip(points, points[1:]):
        if t <= after[0]:
            span = after[0] - before[0]
            how = after[2] if len(after) > 2 else kind
            return lerp(before[1], after[1], ease((t - before[0]) / span if span > 0 else 1.0, how))
    return points[-1][1]


def _slopes(times: list, values: list, free: bool) -> list:
    """Rychlosti v klíčích pro spline(): na koncích nula, jinak podle sousedů; bez free nepřestřelí."""
    n = len(times)
    secant = [(values[i + 1] - values[i]) / max(1e-9, times[i + 1] - times[i]) for i in range(n - 1)]
    out = [0.0] * n
    for i in range(1, n - 1):
        a, b = secant[i - 1], secant[i]
        if free:
            ha, hb = times[i] - times[i - 1], times[i + 1] - times[i]
            out[i] = (a * hb + b * ha) / max(1e-9, ha + hb)
        elif a * b > 0:                          # obrat (vrchol, výdrž) má nulovou rychlost, jinak harmonický průměr
            out[i] = 2 * a * b / (a + b)
    return out


def spline(t: float, points: list, free: bool = False):
    """Hladké klíče [(čas, hodnota), …]: křivka prochází všemi klíči a rychlost se v nich neláme.

    Na rozdíl od key() tu není náběh po úsecích – tvar určují jen klíče. Na začátku a konci je rychlost nulová
    (plynulý rozjezd a dojezd), ve vrcholech a výdržích také, takže hodnota nepřestřelí. free=True dá volnou
    křivku Catmull-Rom (smí přestřelit) – pro dráhy v prostoru. Hodnoty smějí být čísla i n-tice čísel.
    """
    if t <= points[0][0]:
        return points[0][1]
    if t >= points[-1][0]:
        return points[-1][1]
    if isinstance(points[0][1], (tuple, list)):
        return tuple(spline(t, [(p[0], p[1][i]) for p in points], free) for i in range(len(points[0][1])))
    times, values = [p[0] for p in points], [p[1] for p in points]
    slopes = _slopes(times, values, free)
    for i in range(len(times) - 1):
        if t <= times[i + 1]:
            span = times[i + 1] - times[i]
            if span <= 0:
                return values[i + 1]
            x = (t - times[i]) / span
            x2, x3 = x * x, x * x * x
            return ((2 * x3 - 3 * x2 + 1) * values[i] + (x3 - 2 * x2 + x) * span * slopes[i]
                    + (-2 * x3 + 3 * x2) * values[i + 1] + (x3 - x2) * span * slopes[i + 1])
    return values[-1]


def path(t: float, points: list):
    """Dráha v prostoru [(čas, bod), …]: prochází body plynulým obloukem a na koncích se rozjede a dojede."""
    return spline(t, points, free=True)


def ramp(t: float, start: float, end: float, kind: str = "inout") -> float:
    """0 před start, 1 po end."""
    return ease((t - start) / (end - start), kind) if end > start else float(t >= end)


def pulse(t: float, start: float, length: float, attack: float = 0.3) -> float:
    """Vlna 0 → 1 → 0. attack je podíl délky, za který vystoupá."""
    x = (t - start) / length
    if x <= 0 or x >= 1:
        return 0.0
    return ease(x / attack, "out") if x < attack else ease((1 - x) / (1 - attack), "inout")


def _hash(n: int, seed: int) -> float:
    n = (n * 374761393 + seed * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 0xFFFF


def rand(n: int, seed: int = 0) -> float:
    """Stálé náhodné číslo 0..1 pro pořadové číslo n."""
    return _hash(n, seed)


def noise(t: float, seed: int = 0) -> float:
    """Plynulý šum -1..1: třes kamery, těkání očí, vítr."""
    i = math.floor(t)
    f = t - i
    f = f * f * (3 - 2 * f)
    return lerp(_hash(i, seed), _hash(i + 1, seed), f) * 2 - 1


def blend(a: dict, b: dict, w: float) -> dict:
    """Smíchá dvě pózy. Texty (tvar úst, ruky) přepne v půlce."""
    out = dict(a)
    for name, value in b.items():
        if name in a and isinstance(value, (int, float, tuple, list)) and not isinstance(value, bool) \
                and isinstance(a[name], type(value)):
            out[name] = lerp(a[name], value, w)
        elif w >= 0.5 or name not in a:
            out[name] = value
    return out

"""Low-poly 3D modely (glTF .glb) s barvami ve vrcholech – styl „zlaté hodiny“ (D-021).

Tvary a zápis glb jsou v lowpoly.py. Modely mají počátek uprostřed podstavy, 1 jednotka = 1 políčko mapy.
"""
from __future__ import annotations

import math
import random

from common import out
from lowpoly import Mesh, facing, finish, gable_ends as _gable_ends, hexc, tone, write_glb


# ---------------------------------------------------------------- modely (vlastní design)

STONE = hexc("#a9a3bd")
STONE_DARK = hexc("#7d7695")
ROCK = hexc("#87828b")          # volné balvany: skoro neutrální šeď, ať na louce nesvítí fialově
WOOD = hexc("#8a5a3b")
WOOD_DARK = hexc("#5e3b27")


def _faceted(m: Mesh, profile, color, rnd, *, sides=6, phase=0.0) -> None:
    """Vypuklé těleso z vodorovných řezů (x, y, z, poloměr x, poloměr z).

    Všechny řezy sdílejí stejný obrys, takže mezi nimi vznikají rovinné stěny.
    Poloměr může na prvním nebo posledním řezu klesnout na nulu. Aby bylo těleso vypuklé, musí se
    sklon poloměru směrem vzhůru jen zmenšovat.
    """
    rim = []
    for i in range(sides):
        angle = phase + i * math.tau / sides
        radius = rnd.uniform(0.94, 1.06)
        rim.append((math.cos(angle) * radius, math.sin(angle) * radius))
    rings = [[(x + rx * u, y, z + rz * v) for u, v in rim] for x, y, z, rx, rz in profile]
    faces = [(rings[0], tone(color, 0.72)), (rings[-1][::-1], tone(color, 1.12))]
    for level, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            light = 0.89 + 0.09 * math.cos(i * math.tau / sides + phase) + 0.05 * level
            faces.append(([lower[j], lower[i], upper[i], upper[j]], tone(color, light)))
    m.hull(faces)


def _clump(m: Mesh, x, y, z, rx, ry, rz, color, rnd) -> None:
    """Oblý chomáč listí: zaoblený spodek, nejširší střed a kulatý vršek."""
    _faceted(m, [(x, y - ry, z, rx * 0.55, rz * 0.55), (x, y - ry * 0.5, z, rx * 0.93, rz * 0.93),
                 (x, y + ry * 0.3, z, rx * 0.93, rz * 0.93), (x, y + ry, z, rx * 0.46, rz * 0.46)],
             color, rnd, sides=6, phase=rnd.uniform(-0.45, 0.45))


def tree(seed: int, autumn: bool = False) -> Mesh:
    rnd = random.Random(seed)
    variant = seed % 10
    m = Mesh()
    # Tři různé koruny: rozložitá, vyšší a vychýlená po větru. Chomáč = (x, y, z, rx, ry, rz).
    lean, crowns = (
        (-0.07, [(-0.48, 2.10, 0.18, 0.74, 0.66, 0.74), (0.50, 2.22, 0.04, 0.72, 0.66, 0.76),
                 (-0.06, 2.76, -0.20, 0.80, 0.66, 0.76)]),
        (0.08, [(-0.32, 2.12, -0.18, 0.77, 0.68, 0.72), (0.38, 2.34, 0.22, 0.70, 0.70, 0.72),
                (0.0, 3.00, -0.02, 0.66, 0.66, 0.66)]),
        (0.26, [(-0.34, 2.06, 0.02, 0.66, 0.60, 0.70), (0.56, 2.30, -0.22, 0.72, 0.68, 0.70),
                (0.24, 2.66, 0.24, 0.80, 0.70, 0.74)]),
    )[variant]
    if autumn:                                                  # podzimní koruna je širší a plošší
        crowns = [(x * 1.18, y - 0.06, z * 1.1, rx * 1.05, ry * 0.8, rz * 1.02) for x, y, z, rx, ry, rz in crowns]
    color = hexc((("#b9851f", "#ac501d", "#943c1d") if autumn else ("#569a42", "#468c4a", "#639f40"))[variant])
    _faceted(m, [(0, 0, 0, 0.25, 0.25), (lean, 1.8, 0, 0.105, 0.105)], WOOD, rnd, sides=6)
    for x, y, z, _, ry, _ in crowns[:2]:                        # větve nesoucí spodní chomáče
        m.rod((lean * 0.6, 1.1, 0), (x, y - ry * 0.4, z), 0.085, WOOD, sides=3, r_end=0.04)
    for i, (x, y, z, rx, ry, rz) in enumerate(crowns):
        _clump(m, x, y, z * 1.12, rx, ry, rz * 1.14, tone(color, (0.9, 1.02, 1.12)[i]), rnd)
    return m


def autumn_tree(seed: int) -> Mesh:
    return tree(seed, autumn=True)


def bush(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    color = hexc("#4e9a52")
    for x, z, r, h, k in ((-0.17, 0.0, 0.32, 0.56, 0.9), (0.16, -0.12, 0.34, 0.68, 1.0), (0.12, 0.22, 0.28, 0.44, 1.1)):
        rings = [(x, -0.35, z, r * 0.85, r * 0.85), (x, h * 0.45, z, r, r), (x, h, z, r * 0.4, r * 0.4)]
        if h < 0.5:                                             # nejmenší chomáč vystačí s jedním řezem
            rings = [(x, -0.35, z, r, r), (x, h, z, r * 0.5, r * 0.5)]
        _faceted(m, rings, tone(color, k), rnd, sides=5, phase=rnd.uniform(-0.6, 0.6))
    return m


def _boulder(m: Mesh, x, y, z, rx, height, rz, color, rnd, *, sides=7, phase=0.0) -> None:
    _faceted(m, [(x, y, z, rx * 0.75, rz * 0.75), (x, y + height * 0.33, z, rx, rz),
                 (x + rx * 0.19, y + height, z - rz * 0.13, rx * 0.61, rz * 0.61)],
             color, rnd, sides=sides, phase=phase)


def _stone(m: Mesh, x, z, rx, height, rz, color, rnd, *, sides=6, deep=-0.5) -> None:
    """Balvan zapuštěný do země: nejširší u paty, nepravidelné hrany, vyoseny šikmý vršek."""
    rim = []
    for i in range(sides):
        a = i * math.tau / sides + rnd.uniform(-0.16, 0.16)
        k = rnd.uniform(0.86, 1.13)
        rim.append((math.cos(a) * k, math.sin(a) * k))
    levels = [(deep, 0.94, 0.0), (height * 0.12, 1.0, 0.0), (height * 0.68, 0.80, 0.07), (height, 0.40, 0.16)]
    rings = [[(x + u * rx * s + lean * rx, y, z + v * rz * s - lean * rz * 0.5) for u, v in rim] for y, s, lean in levels]
    faces = [(rings[0], tone(color, 0.6)), (rings[-1][::-1], tone(color, 1.1))]
    for level, (low, high) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            light = (0.86, 0.96, 1.04)[level] + 0.07 * ((i * 2) % 3 - 1)
            faces.append(([low[j], low[i], high[i], high[j]], tone(color, light)))
    m.hull(faces)


def rock(seed: int, big: bool = False) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    if big:
        _stone(m, -0.05, 0.0, 0.68, 0.90, 0.77, ROCK, rnd)
        _faceted(m, [(0.50, -0.55, 0.36, 0.33, 0.33), (0.46, 0.36, 0.33, 0.14, 0.14)],
                 tone(ROCK, 0.9), rnd, sides=5, phase=0.3)
    else:
        _stone(m, -0.01, 0.0, 0.33, 0.39, 0.41, ROCK, rnd)
    return m


def wall() -> Mesh:
    """Kamenná zeď 1×2×1 s vystouplou hlavou."""
    m = Mesh()
    m.box(0, 0, 0, 1.0, 1.75, 1.0, STONE, top=hexc("#c9c3dc"))
    m.box(0, 1.75, 0, 1.08, 0.25, 1.08, hexc("#c9c3dc"), top=hexc("#e2dcef"))
    return m


def low_wall() -> Mesh:
    """Nízká zídka z lomového kamene: dvě vrstvy různě velkých kvádrů a krycí desky se spárami."""
    m = Mesh()
    stones = (
        # x0, x1, y0, y1, hloubka, z, barva
        (-0.50, -0.07, 0.0, 0.20, 0.90, 0.00, tone(STONE_DARK, 0.92)),
        (-0.052, 0.50, 0.0, 0.185, 0.95, -0.01, tone(STONE, 0.78)),
        (-0.48, -0.23, 0.18, 0.345, 0.92, 0.015, tone(STONE, 0.86)),
        (-0.212, 0.19, 0.17, 0.352, 0.86, -0.01, tone(STONE_DARK, 1.06)),
        (0.208, 0.488, 0.165, 0.34, 0.91, 0.006, tone(STONE, 0.72)),
        (-0.50, 0.075, 0.325, 0.45, 0.98, 0.0, tone(CASTLE, 0.94)),
        (0.096, 0.50, 0.318, 0.425, 0.96, 0.008, tone(CASTLE, 0.84)),
    )
    for x0, x1, y0, y1, depth, z, color in stones:
        m.box((x0 + x1) / 2, y0, z, x1 - x0, y1 - y0, depth, color)
    return m


def _column(stone, trim, low, high, radius) -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.9, 0.14, 0.9, trim)
    m.cylinder(0, 0.126, 0, 0.45, 0.20, trim, sides=8, r_top=radius + 0.045)
    m.cylinder(0, min(low, 0.313), 0, radius, high - min(low, 0.313), stone, sides=8, r_top=radius * 0.86)
    for y, r in ((0.29, radius + 0.05), (high - 0.07, radius + 0.025)):
        m.cylinder(0, y, 0, r, 0.078, trim, sides=8)
    m.cylinder(0, high, 0, radius * 0.93, 0.15, stone, sides=8, r_top=0.43)
    m.box(0, high + 0.14, 0, 0.9, 0.12, 0.9, trim)
    return m


def pillar() -> Mesh:
    return _column(STONE, CASTLE_TOP, 0.25, 2.64, 0.30)


def torch() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 0.044, 1.26, WOOD, sides=5, r_top=0.071)
    m.tube(0, 1.19, 0, 0.144, 0.18, 0.041, IRON, sides=6, depth=0.064, floor=TIMBER)
    for i in range(3):
        m.cylinder(0, 0.97 + i * 0.06, 0, 0.071 + i * 0.004, 0.03, hexc("#c9b48a"), sides=5)
    return m


def bench() -> Mesh:
    m = Mesh()
    for x in (-0.55, 0.55):
        for z in (-0.134, 0.139):
            m.beam((x * 1.06, 0.004, z * 1.05), (x, 0.38, z * 0.87), 0.082, TIMBER)
        m.box(x, 0.29, 0.008, 0.12, 0.055, 0.315, WOOD_DARK)
        m.beam((x, 0.34, -0.13), (x * 1.03, 0.797, -0.161), 0.056, TIMBER)
    m.box(0, 0.16, -0.126, 1.17, 0.061, 0.075, WOOD_DARK)
    for i in range(3):
        m.box(0, 0.342 + 0.008 * (i % 2), 0.132 * (i - 1), 1.4, 0.073, 0.126, tone(WOOD, 1 + i * 0.07))
    for i in range(2):
        m.box(0, 0.51 + i * 0.158, -0.138 + i * -0.008, 1.38, 0.123, 0.044, tone(WOOD, 1.13 + i * 0.07))
    return m


def lamp() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 0.08, 2.6, hexc("#2f8f8a"), sides=6)
    m.box(0.25, 2.55, 0, 0.6, 0.06, 0.08, hexc("#2f8f8a"))
    m.box(0.5, 2.38, 0, 0.22, 0.18, 0.22, hexc("#fff0c8"))
    return m


def crate() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.7, 0.7, 0.7, hexc("#b07a52"), top=hexc("#c48d63"))
    return m


def obelisk() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.0, 0.3, 1.0, STONE_DARK, top=STONE)
    m.cylinder(0, 0.3, 0, 0.4, 2.6, hexc("#3b4f9e"), sides=4, r_top=0.22)
    m.cylinder(0, 2.9, 0, 0.22, 0.35, hexc("#6fd0f0"), sides=4, r_top=0.0)
    return m


def house(seed: int) -> Mesh:
    """Domek vesnice: barevné stěny, střecha, dveře, okna."""
    rnd = random.Random(seed)
    m = Mesh()
    wall_col = hexc(rnd.choice(["#fff0c8", "#f2cf9e", "#c5f2ff", "#f28c6b"]))
    roof_col = hexc(rnd.choice(["#b8462e", "#3b4f9e", "#2f8f8a"]))
    w, d, h = 2.8, 2.4, 1.8
    m.box(0, 0, 0, w, h, d, wall_col)
    # sedlová střecha
    y = h
    rh = 1.1
    o = 0.2
    p = [(-w / 2 - o, y, d / 2 + o), (w / 2 + o, y, d / 2 + o), (w / 2 + o, y + rh, 0), (-w / 2 - o, y + rh, 0)]
    m.quad(*p, roof_col)
    q = [(w / 2 + o, y, -d / 2 - o), (-w / 2 - o, y, -d / 2 - o), (-w / 2 - o, y + rh, 0), (w / 2 + o, y + rh, 0)]
    m.quad(*q, tuple(c * 0.8 for c in roof_col))
    m.tri((-w / 2, y, d / 2), (-w / 2, y + rh, 0), (-w / 2, y, -d / 2), wall_col)
    m.tri((w / 2, y, -d / 2), (w / 2, y + rh, 0), (w / 2, y, d / 2), tuple(c * 0.82 for c in wall_col))
    # dveře a okna na přední stěně (+z)
    m.box(0, 0, d / 2 + 0.01, 0.6, 1.1, 0.04, WOOD_DARK)
    for x in (-0.9, 0.9):
        m.box(x, 0.8, d / 2 + 0.01, 0.55, 0.5, 0.04, hexc("#6fd0f0"))
    return m


CHEST_HINGE = (0, 0.43, -0.31)
CHEST_OPEN_ANGLE = -105


def _lid_section(half, wall, rise, low=0.0, n=6):
    """Obrys klenutého víka (z, y) se závěsem v počátku; n = počet hran klenby."""
    arc = [(0.31 - math.cos(i / n * math.pi) * half, wall + math.sin(i / n * math.pi) * rise) for i in range(n + 1)]
    return [(0.31 + half, low), (0.31 - half, low), *arc]


def chest_parts(kind: str) -> tuple[Mesh, Mesh]:
    """Truhla a její víko. Každý druh má vlastní stavbu: prkenná bedna s lany, okovaná pokladnice, zlatá s klenutým
    víkem a výplněmi, prokletá s ostrým hřebenem a trny, truhla strážce s korunou."""
    body = {"wood": "#9c6a46", "iron": "#5d5d6e", "gold": "#e8b23a", "cursed": "#3b1f4f", "boss": "#b8462e"}[kind]
    band = {"wood": "#5e3b27", "iron": "#2a2a36", "gold": "#b07a1c", "cursed": "#a95bd1", "boss": "#e8b23a"}[kind]
    body, band = hexc(body), hexc(band)
    dark = tuple(channel * 0.52 for channel in body)
    trim = tuple(min(1.0, channel * 1.27) for channel in band)
    lock = hexc("#e590e6" if kind == "cursed" else "#ffd15c")
    iron = hexc("#3a3a48")
    sides = [(x, z) for x in (-1, 1) for z in (-1, 1)]
    base, lid = Mesh(), Mesh()
    # stěny, dno a obruba jsou společné, víko na ně dosedá ve výšce závěsu
    base.box(0, 0.035, 0, 0.94, 0.085, 0.64, band)
    base.box(0, 0.12, 0, 0.76, 0.026, 0.44, dark)
    for z in (-0.27, 0.27):
        base.box(0, 0.12, z, 0.94, 0.31, 0.10, body)
        base.box(0, 0.39, z, 0.96, 0.04, 0.106, band)
    for x in (-0.42, 0.42):
        base.box(x, 0.12, 0, 0.10, 0.31, 0.44, body)
        base.box(x, 0.39, 0, 0.117, 0.04, 0.44, band)
    lid.box(0, -0.014, 0.31, 0.72, 0.02, 0.42, dark)                        # vnitřní obložení víka

    if kind == "wood":                                                     # bedna z prken, rohové sloupky, lanová držadla
        for sx, sz in sides:
            base.box(sx * 0.455, 0, sz * 0.305, 0.085, 0.4, 0.085, band)
        for k in range(3):
            for s in (-1, 1):
                base.box(0, 0.125 + 0.09 * k, s * 0.322, 0.86, 0.082, 0.022, tone(body, (0.94, 1.1, 1.0)[(k + s) % 3]))
                base.box(s * 0.474, 0.125 + 0.09 * k, 0, 0.022, 0.082, 0.53, tone(body, (1.04, 0.92, 1.12)[(k + s) % 3]))
        rope = hexc("#c9a86a")
        for s in (-1, 1):
            bow = [(s * 0.48, 0.33, -0.12), (s * 0.53, 0.235, -0.07), (s * 0.53, 0.235, 0.07), (s * 0.48, 0.33, 0.12)]
            for a, b in zip(bow, bow[1:]):
                base.rod(a, b, 0.017, rope, sides=5)
        base.box(0, 0.25, 0.342, 0.12, 0.11, 0.024, iron)
        base.box(0, 0.285, 0.356, 0.026, 0.045, 0.01, hexc("#14121c"))
        for k in range(4):
            lid.box(0, 0, 0.066 + 0.163 * k, 0.99 - 0.025 * (k % 2), 0.062 + 0.01 * (k % 2), 0.156, tone(body, (1.0, 1.12, 0.93, 1.06)[k]))
        for x in (-0.31, 0.31):
            lid.box(x, 0.06, 0.31, 0.1, 0.045, 0.6, band)
            lid.box(x, -0.02, 0.0, 0.06, 0.09, 0.03, iron)
            for z in (0.08, 0.54):
                lid.box(x, 0.1, z, 0.03, 0.014, 0.03, iron)
        lid.box(0, -0.035, 0.65, 0.07, 0.1, 0.02, iron)
        return base, lid

    if kind in ("iron", "gold"):
        for sx, sz in sides:
            if kind == "iron":
                base.box(sx * 0.391, 0, sz * 0.25, 0.12, 0.065, 0.13, band)
                base.box(sx * 0.425, 0.1, sz * 0.323, 0.105, 0.29, 0.024, band)      # rohové úhelníky
                base.box(sx * 0.473, 0.1, sz * 0.285, 0.024, 0.29, 0.098, band)
                for y in (0.15, 0.24, 0.33):
                    base.box(sx * 0.425, y, sz * 0.337, 0.026, 0.026, 0.012, trim)
            else:
                base.cylinder(sx * 0.4, 0, sz * 0.25, 0.045, 0.045, trim, sides=6, r_top=0.075)
                base.cylinder(sx * 0.4, 0.04, sz * 0.25, 0.078, 0.03, band, sides=6)
    if kind == "iron":                                                     # pokladnice: pásy, nýty, kruhová držadla, ploché stupňovité víko
        for x in (-0.2, 0.2):
            for z in (-0.32, 0.32):
                base.box(x, 0.10, z, 0.075, 0.29, 0.024, band)
                for y in (0.15, 0.33):
                    base.box(x, y, z * 1.05, 0.028, 0.028, 0.012, trim)
        for s in (-1, 1):
            base.box(s * 0.476, 0.29, 0, 0.02, 0.07, 0.12, band)
            ring = [(s * 0.505, 0.255 + math.cos(k * math.tau / 6) * 0.062, math.sin(k * math.tau / 6) * 0.062) for k in range(7)]
            for a, b in zip(ring, ring[1:]):
                base.rod(a, b, 0.012, trim, sides=4)
        base.box(0, 0.215, 0.332, 0.18, 0.16, 0.04, lock)
        base.box(0, 0.27, 0.354, 0.03, 0.06, 0.012, dark)
        lid.box(0, 0, 0.31, 0.96, 0.12, 0.66, body)
        lid.box(0, 0.12, 0.31, 0.84, 0.05, 0.52, tone(body, 1.1))
        lid.box(0, 0.17, 0.31, 0.66, 0.035, 0.34, tone(body, 1.2))
        for x in (-0.2, 0.2):
            lid.box(x, -0.009, 0.31, 0.075, 0.14, 0.68, band)
            lid.box(x, 0.16, 0.31, 0.075, 0.022, 0.53, band)
            lid.box(x, 0.2, 0.31, 0.075, 0.018, 0.35, band)
            lid.box(x, -0.02, 0.02, 0.13, 0.064, 0.09, band)
            for z in (-0.01, 0.63):
                lid.box(x, 0.05, z + (0.0 if z > 0 else -0.012), 0.03, 0.03, 0.05, trim)
        lid.box(0, -0.01, 0.65, 0.11, 0.1, 0.024, lock)
        return base, lid

    if kind == "gold":                                                     # klenuté víko s obručemi, výplně, drahokam v zámku
        gem = hexc("#c2353f")
        for s in (-1, 1):
            for x in (-0.29, 0.29) if s > 0 else (-0.29, 0.0, 0.29):
                base.box(x, 0.145, s * 0.32, 0.25, 0.225, 0.022, trim)
                base.box(x, 0.18, s * 0.33, 0.18, 0.155, 0.014, tone(body, 0.8))
            base.box(s * 0.47, 0.145, 0, 0.022, 0.225, 0.4, trim)
            base.box(s * 0.48, 0.18, 0, 0.014, 0.155, 0.32, tone(body, 0.8))
        base.box(0, 0.2, 0.335, 0.17, 0.19, 0.05, lock)
        base.rod((0, 0.31, 0.35), (0, 0.31, 0.385), 0.042, gem, sides=6, r_end=0.02)
        base.box(0, 0.215, 0.358, 0.026, 0.05, 0.01, dark)
        lid.prism(_lid_section(0.33, 0.05, 0.19), -0.47, 0.47, body)
        for x, w in ((-0.455, 0.06), (0.455, 0.06), (-0.17, 0.055), (0.17, 0.055)):
            lid.prism(_lid_section(0.345, 0.052, 0.203, -0.009), x - w / 2, x + w / 2, band)
        lid.box(0, 0.235, 0.31, 0.84, 0.03, 0.075, trim)
        lid.box(0, 0.0, 0.64, 0.96, 0.05, 0.03, trim)
        for x in (-0.31, 0.31):
            lid.box(x, -0.02, 0.0, 0.12, 0.07, 0.05, band)
            lid.rod((x, 0.14, 0.565), (x, 0.17, 0.62), 0.032, gem, sides=6, r_end=0.012)
        lid.box(0, -0.02, 0.652, 0.1, 0.1, 0.03, lock)
        return base, lid

    if kind == "cursed":                                                   # střechovité víko s trny, zkřížené pásy, oko místo zámku
        for sx, sz in sides:
            base.rod((sx * 0.4, 0.1, sz * 0.26), (sx * 0.46, 0.0, sz * 0.33), 0.055, band, sides=5, r_end=0.018)
            a = 0.14
            base.beam((sx * 0.43, a, sz * 0.326), (sx * 0.11, 0.39, sz * 0.326), 0.034, band)
            base.beam((sx * 0.43, 0.38, sz * 0.33), (sx * 0.11, a, sz * 0.33), 0.034, tone(band, 0.8))
            base.box(sx * 0.473, 0.12, sz * 0.18, 0.02, 0.28, 0.05, band)
        base.rod((0, 0.26, 0.31), (0, 0.26, 0.35), 0.095, band, sides=8)
        base.rod((0, 0.26, 0.345), (0, 0.26, 0.368), 0.07, lock, sides=8, r_end=0.045)
        base.box(0, 0.2, 0.365, 0.022, 0.12, 0.012, hexc("#14091f"))
        ridge = [(0.64, 0), (-0.02, 0), (-0.02, 0.05), (0.2, 0.2), (0.31, 0.225), (0.42, 0.2), (0.64, 0.05)]
        lid.prism(ridge, -0.48, 0.48, body)
        for x in (-0.44, -0.15, 0.15, 0.44):
            big = [(0.31 + (z - 0.31) * 1.04, y * 1.06 - (0.009 if y == 0 else 0)) for z, y in ridge]
            lid.prism(big, x - 0.028, x + 0.028, band)
        for k, x in enumerate((-0.36, -0.18, 0.0, 0.18, 0.36)):
            lid.cylinder(x, 0.2, 0.31, 0.04, 0.15 if k % 2 == 0 else 0.1, trim, sides=5, r_top=0.0)
        for sx in (-1, 1):
            lid.rod((sx * 0.45, 0.05, 0.58), (sx * 0.5, 0.17, 0.66), 0.035, trim, sides=5, r_end=0.0)
            lid.box(sx * 0.3, -0.02, 0.0, 0.1, 0.07, 0.05, band)
        return base, lid

    # strážce: rohové sloupy s hlavicemi, dva zámky, vysoké klenuté víko s korunou
    for sx, sz in sides:
        base.box(sx * 0.45, 0, sz * 0.305, 0.11, 0.09, 0.11, band)
        base.box(sx * 0.45, 0.09, sz * 0.305, 0.08, 0.24, 0.08, trim)
        base.box(sx * 0.45, 0.33, sz * 0.305, 0.11, 0.07, 0.11, band)
    for x in (-0.2, 0.2):
        base.box(x, 0.2, 0.335, 0.12, 0.15, 0.05, lock)
        base.box(x, 0.24, 0.358, 0.026, 0.055, 0.012, dark)
        base.box(x, 0.10, -0.32, 0.08, 0.29, 0.024, band)
    base.box(0, 0.14, 0.325, 0.16, 0.2, 0.03, band)                         # štítek s rubínem
    base.rod((0, 0.24, 0.335), (0, 0.24, 0.37), 0.05, hexc("#7a1f2b"), sides=6, r_end=0.025)
    for s in (-1, 1):
        base.box(s * 0.476, 0.27, 0, 0.024, 0.08, 0.2, band)
        base.rod((s * 0.5, 0.25, -0.09), (s * 0.5, 0.25, 0.09), 0.02, trim, sides=6)
    lid.prism(_lid_section(0.33, 0.06, 0.22), -0.47, 0.47, body)
    for x, w in ((-0.44, 0.09), (0.44, 0.09), (-0.2, 0.07), (0.2, 0.07)):
        lid.prism(_lid_section(0.347, 0.062, 0.235, -0.009), x - w / 2, x + w / 2, band)
        for z in (0.09, 0.53):
            lid.box(x, 0.2, z, 0.034, 0.034, 0.034, trim)
    lid.box(0, 0.265, 0.31, 0.26, 0.05, 0.26, band)                         # koruna na hřebeni
    for sx, sz in sides:
        lid.cylinder(sx * 0.1, 0.31, 0.31 + sz * 0.1, 0.035, 0.1, trim, sides=4, r_top=0.0)
    lid.cylinder(0, 0.31, 0.31, 0.05, 0.14, trim, sides=6, r_top=0.0)
    for x in (-0.2, 0.2):
        lid.box(x, -0.02, 0.655, 0.075, 0.1, 0.024, lock)
        lid.box(x, -0.02, 0.0, 0.12, 0.07, 0.05, band)
    return base, lid


# ================================================================ středověk (D-022)

PLASTER = hexc("#efe0bd")
TIMBER = hexc("#4e3324")
THATCH = hexc("#c9a25a")
SHINGLE = hexc("#8a4b3a")
SLATE = hexc("#5d6b8a")
CASTLE = hexc("#9c97ad")
CASTLE_TOP = hexc("#bdb8cc")
DUNGEON = hexc("#4f4a63")
IRON = hexc("#3a3a48")
MOSS = hexc("#5f7f3a")
THATCH_SHADE = hexc("#6e5530")


def door(m: Mesh, x, y, z, w, h, color, frame, step=None) -> None:
    """Dveře ve stěně z (+z ven): prkna, veřeje, nadpraží, kované závěsy, klika a schod."""
    m.box(x, y, z, w, h, 0.05, color)
    for k in (-1, 0, 1):
        m.box(x + k * w * 0.3, y, z + 0.028, w * 0.3 - 0.022, h - 0.02, 0.014, tone(color, 1.12 if k else 1.0))
    for side in (-1, 1):
        m.box(x + side * (w / 2 + 0.035), y, z + 0.02, 0.07, h, 0.09, frame)
    m.box(x, y + h, z + 0.025, w + 0.2, 0.09, 0.11, frame)
    for k in (0.2, 0.74):
        m.box(x - w * 0.16, y + h * k, z + 0.042, w * 0.62, 0.035, 0.012, IRON)
    m.box(x + w * 0.36, y + h * 0.47, z + 0.05, 0.035, 0.075, 0.03, IRON)
    if step:
        m.box(x, 0, z + 0.14, w + 0.22, y, 0.3, step)


def chimney(m: Mesh, x, z, y0, y1, size, color, cap) -> None:
    """Komín od y0 po y1: patka u střechy, římsa a tmavý průduch."""
    m.box(x, y0, z, size, y1 - y0, size, color)
    m.box(x, y1 - 0.16, z, size + 0.05, 0.05, size + 0.05, cap)
    m.box(x, y1, z, size + 0.1, 0.09, size + 0.1, cap)
    m.box(x, y1 + 0.09, z, size * 0.55, 0.09, size * 0.55, hexc("#9a5a44"), top=hexc("#1f1a2e"))


def dormer(m: Mesh, x, y, z, w, h, depth, color, roof) -> None:
    """Vikýř s vlastním štítem do ulice: z = průčelí, dozadu se zapustí do střechy."""
    m.box(x, y, z - depth / 2, w, h, depth, color)
    top = Mesh().gable_roof(depth, w, 0, w * 0.52, roof, overhang=0.07, thickness=0.05, steps=2, gable=color)
    m.merge(top, offset=(x, y + h, z - depth / 2), rot_y=90)


def _thatch_roof(m: Mesh, w, d, y, rise) -> None:
    """Došky: silná zaoblená vrstva s tlustým okrajem a hřeben převázaný tyčemi."""
    hw, hd = w / 2 + 0.3, d / 2 + 0.3
    slope = rise / (d / 2)
    under = lambda z: y + rise - slope * z
    top = y + rise
    section = [(0, top), (hd, under(hd)), (hd + 0.08, under(hd) + 0.11), (hd + 0.01, under(hd) + 0.26),
               (hd * 0.55, under(hd * 0.55) + 0.34), (0, top + 0.36)]
    for sign in (-1, 1):
        for k, light in enumerate((1.0, 0.91, 1.05, 0.94, 1.02, 0.89)):
            x0, x1 = -hw + hw * k / 3, -hw + hw * (k + 1) / 3
            m.loft([[(x, v, sign * z) for z, v in section] for x in (x0, x1)], tone(THATCH, light))
    eave = [(hd - 0.22, under(hd - 0.22) + 0.22), (hd, under(hd) + 0.08), (hd + 0.083, under(hd) + 0.115),
            (hd + 0.016, under(hd) + 0.275), (hd - 0.22, under(hd - 0.22) + 0.35)]
    for sign in (-1, 1):                                         # ztmavlý spodní snop zvýrazní okraj
        m.loft([[(x, v, sign * z) for z, v in eave] for x in (-hw - 0.012, hw + 0.012)], tone(THATCH, 0.74))
    roll = [(-0.21, 0.2), (0.21, 0.2), (0.18, 0.39), (0.07, 0.48), (-0.07, 0.48), (-0.18, 0.39)]
    m.loft([[(x, top + v, z) for z, v in roll] for x in (-hw - 0.04, hw + 0.04)], tone(THATCH, 0.76))
    low = under(0.45) + 0.37                                     # povrch došků kousek pod hřebenem
    for k in range(5):
        x = -hw * 0.82 + hw * 0.41 * k
        for sign in (-1, 1):
            m.beam((x - 0.13 * sign, low, sign * 0.45), (x + 0.04 * sign, top + 0.51, 0), 0.045, WOOD_DARK)
    for sign in (-1, 1):
        m.beam((-hw * 0.93, low + 0.04, sign * 0.4), (hw * 0.93, low + 0.04, sign * 0.4), 0.05, WOOD_DARK)
    m._rafters(w, d, y, rise, 0.3, False, THATCH_SHADE)


def _casement(wide, high, lit=False, shutters=False) -> Mesh:
    """Okno na stěně z = 0, lícem k +z."""
    part = Mesh()
    part.box(0, 0, 0.005, wide, high, 0.04, hexc("#f7c66a" if lit else "#2b2433"))
    part.box(0, -0.06, 0.035, wide + 0.12, 0.075, 0.12, TIMBER)
    part.box(0, high, 0.026, wide + 0.1, 0.06, 0.072, TIMBER)
    part.box(0, 0, 0.029, 0.04, high, 0.024, TIMBER)
    for dx in (-1, 1):
        if shutters:
            part.box(dx * (wide / 2 + 0.09), 0, 0.012, 0.16, high, 0.05, hexc("#3b6b4f"))
        else:
            part.box(dx * (wide / 2 + 0.02), 0, 0.022, 0.05, high, 0.062, TIMBER)
    return part


def _firewood(m: Mesh, count, length, offset, rot_y) -> None:
    """Narovnaná polena (nejdřív spodní řada, pak v prohlubních); čela míří k místní ose +x."""
    r = 0.095
    row = (count + 2) // 2
    pile = Mesh()
    for i in range(count):
        upper = i >= row
        z = (i - row + 0.5 if upper else i) * 2 * r - (row - 1) * r
        piece = _billet(length, r, hexc(("#6e4a30", "#7d5637", "#5e3b27")[i % 3]), back_ring=False)
        pile.merge(piece, offset=(0, r * 0.866 - 0.004 + upper * r * 1.725, z))
    m.merge(pile, offset=offset, rot_y=rot_y)


def _backyard(m: Mesh, kit, side, w, d, y1, belt, two) -> None:
    """Zadní a boční stěny: každý dům má jinou sestavu dveří, oken a věcí u zdi. side = strana (±x) hlavního prvku."""
    back = -d / 2
    x = side * w * 0.27

    def wall_window(at, y, wide=0.42, high=0.56, lit=False, shutters=False):
        m.merge(_casement(wide, high, lit, shutters), offset=(at, y, back), rot_y=180)

    if "door" in kit:
        part = Mesh()
        door(part, 0, 0.3, 0, 0.68, 1.86, hexc("#5e3b27"), TIMBER)
        m.merge(part, offset=(x, 0, back), rot_y=180)
        m.box(x, 0, back - 0.17, 0.86, 0.17, 0.3, CASTLE)
    if "shed" not in kit and "door" not in kit:
        wall_window(x, 1.2, shutters="windows" in kit, lit="windows" in kit)
    wall_window(-x, 1.2, shutters=True)
    if two:
        for k in (-1, 1):
            if "bay" in kit and k == side:
                continue
            wall_window(k * w * 0.27, belt + (y1 - belt) * 0.28, 0.4, 0.62, lit=k < 0)
    if "bay" in kit:                                            # arkýř na krakorcích
        y = belt + 0.14
        m.box(x, y, back - 0.13, 0.8, 0.95, 0.28, PLASTER)
        for y_beam in (y - 0.05, y + 0.91):
            m.box(x, y_beam, back - 0.14, 0.88, 0.09, 0.32, TIMBER)
        for dx in (-0.36, 0.36):
            m.box(x + dx, y, back - 0.245, 0.09, 0.95, 0.07, TIMBER)
            m.beam((x + dx, y - 0.44, back + 0.01), (x + dx, y - 0.02, back - 0.22), 0.08, TIMBER)
        m.merge(_casement(0.34, 0.5, True), offset=(x, y + 0.22, back - 0.27), rot_y=180)
        m.prism([(back + 0.04, y + 0.99), (back - 0.36, y + 0.99), (back + 0.04, y + 1.3)], x - 0.5, x + 0.5, SHINGLE)
    if "shed" in kit:                                           # pultový přístřešek s dřívím
        for dx in (-0.46, 0.46):
            m.box(x + dx, 0, back - 0.36, 0.09, 1.52, 0.09, TIMBER)
            m.beam((x + dx, 1.5, back), (x + dx, 1.45, back - 0.4), 0.07, TIMBER)
        for k in range(4):
            m.sheet([(x - 0.58 + k * 0.29, 1.78, back + 0.01), (x - 0.30 + k * 0.29, 1.78, back + 0.01),
                     (x - 0.30 + k * 0.29, 1.52, back - 0.47), (x - 0.58 + k * 0.29, 1.52, back - 0.47)],
                    0.05, tone(WOOD, 0.85 + 0.09 * (k % 2)))
        _firewood(m, 9, 0.3, (x, 0, back - 0.16), 90)
    if "awning" in kit:                                         # stříška nad zadními dveřmi
        m.sheet([(x - 0.56, 2.44, back + 0.01), (x + 0.56, 2.44, back + 0.01),
                 (x + 0.56, 2.26, back - 0.42), (x - 0.56, 2.26, back - 0.42)], 0.06, SHINGLE)
        for dx in (-0.45, 0.45):
            m.beam((x + dx, 1.98, back + 0.01), (x + dx, 2.26, back - 0.34), 0.06, TIMBER)
    if "ladder" in kit:
        at = lambda t: (back - 0.36 + 0.3 * t, (y1 - 0.4) * t)
        for dx in (-0.2, 0.2):
            z0, v0 = at(0.0)
            z1, v1 = at(1.0)
            m.beam((-x + dx, v0, z0), (-x + dx, v1, z1), 0.06, WOOD)
        for k in range(1, 8):
            z, v = at(k / 8)
            m.box(-x, v, z, 0.42, 0.045, 0.045, WOOD_DARK)
    if "stock" in kit:
        m.merge(_plain_barrel(), offset=(-x - 0.18, 0, back - 0.26), scale=0.85)
        if two:
            m.merge(_plain_barrel(), offset=(-x + 0.3, 0, back - 0.22), scale=0.66)
    if "wood" in kit:                                           # dříví u boční stěny
        _firewood(m, 7, 0.28, (side * (w / 2 + 0.16), 0, d * 0.18), 0 if side > 0 else 180)
    if "bench" in kit:
        m.box(x, 0.42, back - 0.22, 0.95, 0.07, 0.28, WOOD)
        for dx in (-0.36, 0.36):
            m.box(x + dx, 0, back - 0.22, 0.08, 0.43, 0.22, WOOD_DARK)


BACKYARDS = {                                                    # podle semínka domu: (strana, prvky)
    41: (1, ("shed",)), 42: (-1, ("door", "ladder")), 43: (-1, ("windows", "bench", "wood")),
    44: (1, ("door", "stock")), 51: (-1, ("door", "awning")), 54: (1, ("shed",)),
    55: (-1, ("windows", "ladder", "wood")), 57: (1, ("bay", "stock", "bench")), 77: (-1, ("door", "awning", "stock", "wood")),
}


def timber_house(seed: int, roof: str = "thatch", w: float = 2.6, d: float = 2.2, h: float = 2.2) -> Mesh:
    """Hrázděný dům: kamenná podezdívka, omítka s tmavými trámy, došková nebo šindelová střecha."""
    rnd = random.Random(seed)
    m = Mesh()
    m.box(0, 0, 0, w + 0.1, 0.3, d + 0.1, CASTLE, top=CASTLE_TOP)
    m.box(0, 0.3, 0, w, h, d, PLASTER)
    hw, hd = w / 2 + 0.01, d / 2 + 0.01
    y0, y1 = 0.3, 0.3 + h
    two = h >= 3.4
    belt = y0 + (2.16 if two else h * 0.52)                       # stropní trám, u přízemních domů vodorovná vzpěra
    door_x = rnd.choice([-0.65, 0.65])
    win_x = -door_x
    side_back, kit = BACKYARDS[seed]
    # trámy na průčelí (+z), zadní a bočních stěnách; dveře a okna zůstávají volné
    for z in (-hd, hd):
        for x in (-w / 2, 0.0, w / 2):
            m.beam((x, y0, z), (x, y1, z), 0.09, TIMBER)
        m.beam((-w / 2, y1 - 0.05, z), (w / 2, y1 - 0.05, z), 0.1, TIMBER)
    if two:
        for z in (-hd, hd):
            m.beam((-w / 2, belt, z), (w / 2, belt, z), 0.11, TIMBER)
    else:
        side = math.copysign(1.0, win_x)                          # příčka jen v poli bez dveří, pod oknem
        m.beam((0, y0 + 0.62, hd), (side * w / 2, y0 + 0.62, hd), 0.07, TIMBER)
        if "door" in kit:                                         # vzpěra nesmí vést přes zadní dveře
            m.beam((0, belt, -hd), (-side_back * w / 2, belt, -hd), 0.08, TIMBER)
        else:
            m.beam((-w / 2, belt, -hd), (w / 2, belt, -hd), 0.08, TIMBER)
    for sx in (-1, 1):
        m.beam((sx * w / 2, y1 - 0.42, hd), (sx * (w / 2 - 0.3), y1 - 0.06, hd), 0.07, TIMBER)
        if not ("door" in kit and sx == side_back):
            m.beam((sx * w / 2, y0 + 0.45, -hd), (sx * w / 4, y0, -hd), 0.07, TIMBER)
        for z in (-d / 2, 0.0, d / 2):
            m.beam((sx * hw, y0, z), (sx * hw, y1, z), 0.09, TIMBER)
        m.beam((sx * hw, belt, -d / 2), (sx * hw, belt, d / 2), 0.09, TIMBER)
        m.beam((sx * hw, y1 - 0.05, -d / 2), (sx * hw, y1 - 0.05, d / 2), 0.09, TIMBER)
        for z in (-1, 1):
            m.beam((sx * hw, belt - 0.45, z * d / 2), (sx * hw, belt, z * d / 4), 0.07, TIMBER)
    # do dveří se vejde postava 1,75 m (D-259)
    door(m, door_x, 0.3, hd, 0.74, 1.88, hexc("#6b4430"), TIMBER, step=CASTLE_TOP)
    for column in range(5):
        x = w * ((column + 0.5) / 5 - 0.5)
        m.box(x, 0.06 + (column % 2) * 0.04, hd, w / 5 - 0.025, 0.16, 0.075,
              CASTLE_TOP if column % 2 else CASTLE)

    def window(x, y, wide, high, lit, shutters=True):
        m.box(x, y, hd, wide, high, 0.04, hexc("#f7c66a" if lit else "#2b2433"))
        m.box(x, y - 0.06, hd + 0.03, wide + 0.12, 0.075, 0.12, TIMBER)
        m.box(x, y + high, hd + 0.02, wide + 0.1, 0.06, 0.07, TIMBER)
        m.box(x, y, hd + 0.025, 0.04, high, 0.022, TIMBER)
        m.box(x, y + high * 0.5, hd + 0.024, wide, 0.04, 0.021, TIMBER)
        for dx in (-1, 1):
            if shutters:
                m.box(x + dx * (wide / 2 + 0.1), y, hd + 0.01, 0.17, high, 0.05, hexc("#3b6b4f"))
                for k in (0.2, 0.75):
                    m.box(x + dx * (wide / 2 + 0.1), y + high * k, hd + 0.03, 0.15, 0.04, 0.03, hexc("#2f5540"))
            else:
                m.box(x + dx * (wide / 2 + 0.025), y, hd + 0.02, 0.05, high, 0.06, TIMBER)

    window(win_x, 1.2, 0.48, 0.68, True)
    if two:
        for x in (-w * 0.26, w * 0.26):
            window(x, belt + (y1 - belt) * 0.28, 0.44, 0.66, x > 0, shutters=False)
    for sx in (-1, 1):                                            # okna v bočních stěnách
        for y in ([1.25, belt + (y1 - belt) * 0.28] if two else [1.45]):
            z = -d / 4 * sx
            m.box(sx * hw, y, z, 0.04, 0.55, 0.36, hexc("#2b2433"))
            m.box(sx * (hw + 0.02), y - 0.06, z, 0.12, 0.07, 0.48, TIMBER)
            m.box(sx * (hw + 0.02), y + 0.55, z, 0.07, 0.06, 0.46, TIMBER)
            m.box(sx * (hw + 0.015), y, z, 0.03, 0.55, 0.04, TIMBER)
            for dz in (-0.205, 0.205):
                m.box(sx * (hw + 0.02), y, z + dz, 0.06, 0.55, 0.05, TIMBER)
    # střecha
    rise = {"thatch": 0.92, "tile": 1.37}.get(roof, 1.16)
    _backyard(m, kit, side_back, w, d, y1, belt, two)
    if roof == "thatch":
        _thatch_roof(m, w, d, y1, rise)
    elif roof == "tile":
        m.gable_roof(w, d, y1, rise, hexc("#b85438"), overhang=0.25, thickness=0.07, steps=8, tiles=10)
        dormer(m, -0.45, y1 + rise * 0.24, d * 0.40, 0.56, 0.5, 0.8, PLASTER, hexc("#843e32"))
        m.box(-0.45, y1 + rise * 0.24 + 0.13, d * 0.40 + 0.012, 0.27, 0.27, 0.03, hexc("#f7c66a"))
        for dx in (-0.155, 0.155):
            m.box(-0.45 + dx, y1 + rise * 0.24 + 0.1, d * 0.40 + 0.02, 0.045, 0.33, 0.04, TIMBER)
        for dy in (0.09, 0.4):
            m.box(-0.45, y1 + rise * 0.24 + dy, d * 0.40 + 0.02, 0.36, 0.045, 0.05, TIMBER)
    else:
        m.gable_roof(w, d, y1, rise, rnd.choice([SHINGLE, SLATE]), overhang=0.25, thickness=0.1, steps=7, tiles=8)
    _gable_ends(m, w, d, y1, rise, PLASTER)
    # komín
    cx = rnd.choice([-w / 3, w / 3])
    chimney(m, cx, -d / 4, y1 + 0.2, y1 + rise + (0.72 if roof == "thatch" else 0.42), 0.35, CASTLE, CASTLE_TOP)
    return m


def tavern() -> Mesh:
    m = timber_house(77, "shingle", w=3.4, d=2.4, h=3.6)
    # vývěsní štít „korbel“
    m.beam((1.72, 2.62, 1.2), (1.72, 2.62, 1.95), 0.06, IRON)
    m.beam((1.72, 2.36, 1.2), (1.72, 2.6, 1.62), 0.04, IRON)
    for z in (1.5, 1.84):
        m.box(1.72, 2.5, z, 0.02, 0.1, 0.02, IRON)
    m.box(1.72, 2.02, 1.67, 0.06, 0.48, 0.52, hexc("#b07a52"))
    m.box(1.72, 2.12, 1.67, 0.09, 0.24, 0.2, hexc("#e8b23a"))
    m.box(1.72, 2.36, 1.67, 0.09, 0.06, 0.24, hexc("#fff0c8"))
    m.box(1.72, 2.16, 1.81, 0.05, 0.16, 0.06, hexc("#e8b23a"))
    # sudy u vchodu
    m.merge(_plain_barrel(), offset=(-1.95, 0, 1.0))
    m.merge(_plain_barrel(), offset=(-1.95, 0, 0.35))
    return m


def smithy() -> Mesh:
    """Kovárna: otevřený přístřešek s krovem, zděná výheň s komínem, měch, kovadlina na špalku, nářadí a sud s vodou."""
    m = Mesh()
    m.box(0, 0, 0, 2.8, 0.12, 2.4, hexc("#6d6a7a"), top=hexc("#7b7788"))
    for x in (-1.3, 1.3):
        for z in (-1.1, 1.1):
            m.box(x, 0.12, z, 0.26, 0.14, 0.26, CASTLE, top=CASTLE_TOP)      # kamenná patka sloupku
            m.box(x, 0.26, z, 0.16, 1.84, 0.16, TIMBER)
            m.beam((x, 1.62, z), (x - math.copysign(0.42, x), 2.04, z), 0.08, TIMBER)
            m.beam((x, 1.62, z), (x, 2.04, z - math.copysign(0.42, z)), 0.08, TIMBER)
    for z in (-1.1, 1.1):
        m.box(0, 1.98, z, 2.96, 0.14, 0.15, TIMBER)                          # vaznice, na nich leží krokve
    for x in (-1.3, 1.3):
        m.box(x, 1.98, 0, 0.14, 0.13, 2.2, TIMBER)
        m.box(x, 2.1, 0, 0.1, 0.62, 0.1, TIMBER)                             # sloupek pod hřebenem
    m.gable_roof(2.8, 2.4, 2.1, 0.8, SLATE, overhang=0.2, thickness=0.1, steps=5, tiles=9, truss=True)
    # výheň: ohniště ze tří stran zděné, nad ním digestoř a komín
    m.box(-0.7, 0.12, -0.6, 1.2, 0.72, 0.9, CASTLE, top=hexc("#5f5967"))
    m.box(-0.7, 0.84, -0.99, 1.2, 0.62, 0.12, CASTLE)
    for x in (-1.24, -0.16):
        m.box(x, 0.84, -0.66, 0.12, 0.2, 0.78, CASTLE, top=CASTLE_TOP)
    m.box(-0.7, 0.84, -0.6, 0.82, 0.07, 0.58, hexc("#ff7a2e"), top=hexc("#ffb14e"))
    for x, z in ((-0.9, -0.7), (-0.55, -0.5), (-0.7, -0.76)):
        m.box(x, 0.91, z, 0.14, 0.06, 0.12, hexc("#3a2a2a"), top=hexc("#ff7a2e"))
    m.cylinder(-0.7, 1.46, -0.78, 0.66, 0.42, CASTLE, sides=4, r_top=0.32)
    m.box(-0.7, 1.86, -0.88, 0.46, 1.62, 0.4, CASTLE)
    m.box(-0.7, 3.44, -0.88, 0.62, 0.14, 0.56, CASTLE_TOP)
    m.box(-0.7, 3.58, -0.88, 0.3, 0.02, 0.24, hexc("#1f1a2e"))
    m.box(-0.7, 0.3, -0.135, 0.5, 0.34, 0.03, hexc("#2b2433"))               # popelník
    # měch
    m.box(-1.02, 0.5, 0.28, 0.1, 0.06, 0.5, WOOD_DARK)
    m.cylinder(-1.02, 0.56, 0.3, 0.2, 0.2, hexc("#8a5a3b"), sides=6, r_top=0.16)
    m.box(-1.02, 0.76, 0.3, 0.3, 0.04, 0.5, WOOD)
    m.beam((-1.02, 0.8, 0.5), (-1.02, 0.98, 0.86), 0.05, WOOD_DARK)
    # kovadlina na špalku
    m.cylinder(0.6, 0.12, 0.3, 0.22, 0.44, WOOD, sides=8, top=hexc("#b07a52"))
    m.box(0.6, 0.56, 0.3, 0.26, 0.06, 0.2, IRON)
    m.box(0.6, 0.62, 0.3, 0.16, 0.08, 0.12, IRON)
    m.box(0.6, 0.7, 0.3, 0.44, 0.1, 0.2, IRON, top=hexc("#7a7a8c"))
    m.merge(Mesh().cylinder(0, 0, 0, 0.075, 0.24, IRON, sides=6, r_top=0.015), offset=(0.82, 0.75, 0.3), rot_z=-90)
    m.box(0.52, 0.8, 0.32, 0.12, 0.07, 0.07, hexc("#5d5d6e"))                # kladivo
    m.beam((0.52, 0.835, 0.32), (0.4, 0.835, 0.58), 0.03, WOOD)
    # nářadí na trámu
    for x, h in ((0.25, 0.34), (0.45, 0.26), (0.68, 0.38)):
        m.box(x, 1.94 - h, -1.02, 0.03, h, 0.03, hexc("#5d5d6e"))
        m.box(x, 1.9 - h, -1.02, 0.11, 0.06, 0.04, IRON)
    m.merge(_plain_barrel(), offset=(1.0, 0.12, -0.7))
    return m


def well() -> Mesh:
    """Studna: roubení s hladinou uvnitř, rumpál s klikou, okov na laně a stříška na sloupcích."""
    m = Mesh()
    m.tube(0, 0, 0, 0.56, 0.7, 0.13, CASTLE, sides=8, floor=hexc("#3a6a8a"), depth=0.34, inner=hexc("#6d6880"))
    for k in range(8):                                                       # krycí kameny
        a = (k + 0.5) / 8 * math.tau
        m.merge(Mesh().box(0, 0, 0, 0.2, 0.09, 0.42, CASTLE_TOP, top=hexc("#d2cde0")),
                offset=(math.cos(a) * 0.475, 0.69, math.sin(a) * 0.475), rot_y=-math.degrees(a))
    m.cylinder(0, 0, 0, 0.68, 0.1, STONE_DARK, sides=8)
    for x in (-0.5, 0.5):
        m.box(x, 0.6, 0, 0.1, 1.45, 0.1, TIMBER)
        for z in (-1, 1):
            m.beam((x, 1.71, 0), (x, 1.96, z * 0.27), 0.06, TIMBER)
        m.box(x, 1.95, 0, 0.09, 0.09, 0.78, TIMBER)
    axle = Mesh().cylinder(0, -0.62, 0, 0.035, 1.3, IRON, sides=6)
    axle.cylinder(0, -0.4, 0, 0.085, 0.8, WOOD, sides=8)
    axle.cylinder(0, -0.12, 0, 0.1, 0.24, hexc("#c9b48a"), sides=8)          # navinuté lano
    m.merge(axle, offset=(0, 1.34, 0), rot_z=-90)
    m.box(0.66, 1.16, 0, 0.04, 0.2, 0.04, IRON)
    m.box(0.74, 1.14, 0, 0.18, 0.05, 0.05, WOOD)
    m.box(0, 1.05, 0.1, 0.02, 0.3, 0.02, hexc("#c9b48a"))
    m.tube(0, 0.84, 0.1, 0.12, 0.2, 0.025, WOOD, sides=8, floor=hexc("#3a6a8a"), depth=0.05)
    m.cylinder(0, 0.9, 0.1, 0.126, 0.025, IRON, sides=8)
    m.gable_roof(1.1, 0.8, 2.05, 0.42, SHINGLE, overhang=0.16, thickness=0.06, steps=4, tiles=6, truss=True)
    return m


def _crate_tray(m: Mesh, x, z, w=0.42, d=0.36) -> None:
    """Nízká bedýnka na pultu, dno ve výšce 0,94."""
    m.box(x, 0.89, z, w, 0.05, d, WOOD)
    for side in (-1, 1):
        m.box(x, 0.89, z + side * (d / 2 - 0.01), w, 0.13, 0.025, WOOD_DARK)
        m.box(x + side * (w / 2 - 0.01), 0.89, z, 0.025, 0.13, d - 0.04, WOOD_DARK)


def market_stall(kind: int) -> Mesh:
    """Tržní stánek: 0 = ovoce a zelenina pod prověšenou plachtou, 1 = látky pod sedlovým stanem na kozách,
    2 = řezník a pekař pod prkennou stříškou."""
    rnd = random.Random(50 + kind)
    cloth = hexc(rnd.choice(["#c2353f", "#3b4f9e", "#2f8f8a", "#e8b23a"]))
    cream = hexc("#fff0c8")
    m = Mesh()
    for k in range(3):                                                       # deska pultu
        m.box(0, 0.82, -0.18 + k * 0.28, 1.66, 0.07, 0.265, hexc("#b07a52" if k % 2 else "#a8744c"))
    if kind == 1:
        for x in (-0.62, 0.62):                                              # kozy a police
            m.beam((x, 0, -0.24), (x, 0.82, 0.4), 0.07, TIMBER)
            m.beam((x, 0, 0.44), (x, 0.82, -0.2), 0.07, TIMBER)
        m.box(0, 0.36, 0.1, 1.34, 0.045, 0.34, WOOD)
    else:
        m.box(0, 0.08, 0.1, 1.5, 0.74, 0.7, hexc("#7a4f34"))
        for k in range(6):
            m.box(-0.64 + k * 0.256, 0.04, 0.46, 0.235, 0.78, 0.03, hexc("#8a5a3b" if k % 2 else "#94613f"))
    back, front = (2.0, 2.0) if kind == 1 else (2.27, 1.97)
    for x in (-0.76, 0.76):
        m.box(x, 0, -0.36, 0.08, back, 0.08, TIMBER)
        m.box(x, 0, 0.62, 0.08, front, 0.08, TIMBER)
        m.beam((x, back - 0.05, -0.42), (x, front - 0.06, 0.72), 0.06, TIMBER)
    m.box(0, back - 0.08, -0.36, 1.6, 0.06, 0.06, TIMBER)
    m.box(0, front - 0.08, 0.62, 1.6, 0.06, 0.06, TIMBER)

    def strips(profile, valance) -> None:
        """Pruhy látky podél profilu (z, y) od předního okraje; valance = u kterých konců visí volán."""
        for i in range(6):
            x0, x1 = -0.87 + i * 0.29, -0.87 + (i + 1) * 0.29
            col, mid = cloth if i % 2 == 0 else cream, (x0 + x1) / 2
            for (za, ya), (zb, yb) in zip(profile, profile[1:]):
                m.sheet([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], 0.025, col)
            for (z, y), out_z in valance:
                corners = [(x0, y, z), (x0, y - 0.14, z + out_z), (mid, y - 0.2, z + out_z), (x1, y - 0.14, z + out_z), (x1, y, z)]
                m.sheet(corners if out_z > 0 else corners[::-1], 0.02, tone(col, 0.94))

    goods = Mesh()
    if kind == 0:
        # látka se mezi tyčemi prověšuje
        strips([(0.78, 2.0), (0.4, 2.07), (-0.04, 2.17), (-0.48, 2.34)], [((0.78, 2.0), 0.02)])
        for x in (-0.5, 0.0, 0.5):
            _crate_tray(goods, x, 0.2)
        for k in range(6):                                                   # jablka
            x, z = -0.62 + (k % 3) * 0.12, 0.125 + (k // 3) * 0.15
            _faceted(goods, [(x, 0.94, z, 0.03, 0.03), (x, 0.99, z, 0.062, 0.062), (x, 1.04, z, 0.03, 0.03)],
                     hexc("#c2353f" if k % 4 else "#e8b23a"), rnd, sides=6)
        for k, (x, z) in enumerate(((-0.1, 0.12), (0.1, 0.14), (0.0, 0.29))):  # hlávky zelí
            _faceted(goods, [(x, 0.94, z, 0.05, 0.05), (x, 1.01, z, 0.095, 0.095), (x, 1.09, z, 0.05, 0.05)],
                     tone(hexc("#7fb24a"), 0.94 + 0.08 * k), rnd, sides=7)
        for k in range(5):                                                   # mrkve s natí
            x = 0.36 + k * 0.07
            goods.rod((x, 0.975 + 0.02 * (k % 2), 0.27), (x, 0.965, 0.06), 0.034, hexc("#e8843a"), sides=5, r_end=0.008)
            goods.rod((x, 0.975 + 0.02 * (k % 2), 0.26), (x, 1.03, 0.36), 0.016, hexc("#5aa346"), sides=4, r_end=0.035)
        x = -0.5                                                             # dýně vzadu na pultu
        _faceted(goods, [(x, 0.89, -0.17, 0.07, 0.07), (x, 0.97, -0.17, 0.13, 0.12), (x, 1.05, -0.17, 0.06, 0.06)], hexc("#e8932f"), rnd, sides=8)
        goods.cylinder(x, 1.04, -0.17, 0.02, 0.06, MOSS, sides=5)
        m.merge(_plain_barrel(), offset=(1.02, 0, 0.2), scale=0.8)
    elif kind == 1:
        # sedlový stan: hřebenová tyč na vzpěrách, volán vpředu i vzadu
        strips([(0.85, 1.93), (0.15, 2.45), (-0.55, 1.93)], [((0.85, 1.93), 0.02), ((-0.55, 1.93), -0.02)])
        for x in (-0.76, 0.76):
            m.box(x, 1.95, 0.13, 0.06, 0.43, 0.06, TIMBER)
        m.box(0, 2.34, 0.15, 1.66, 0.06, 0.06, TIMBER)
        bolts = ["#c2353f", "#3b4f9e", "#e8b23a", "#2f8f8a", "#a95bd1", "#fff0c8"]
        for k in range(5):                                                   # štůčky látek naležato
            x, y = (-0.62 + k * 0.17, 0.96) if k < 3 else (-0.535 + (k - 3) * 0.17, 1.095)
            goods.rod((x, y, -0.12), (x, y, 0.4), 0.075, hexc(bolts[k]), sides=8)
            goods.rod((x, y, -0.15), (x, y, 0.43), 0.02, WOOD, sides=5)
        for k in range(4):                                                   # složené látky ve dvou komínkách
            goods.box(0.12, 0.89 + 0.055 * k, 0.12, 0.3 - 0.02 * (k % 2), 0.055, 0.36, hexc(bolts[(k + 2) % 6]))
            if k < 3:
                goods.box(0.5, 0.89 + 0.055 * k, 0.16, 0.28, 0.055, 0.34 - 0.03 * (k % 2), hexc(bolts[(k + 5) % 6]))
        goods.box(0.46, 0.44, 0.46, 0.5, 0.45, 0.02, cloth)                   # ukázka přes hranu pultu
        goods.box(0.46, 0.44, 0.474, 0.5, 0.06, 0.012, cream)
        for k in range(3):
            goods.box(-0.36 + 0.36 * k, 0.405, 0.1, 0.28, 0.12, 0.26, hexc(bolts[(k * 2 + 1) % 6]))
        for k, x in enumerate((-0.5, -0.36, 0.42)):                           # stuhy na předním břevnu
            goods.box(x, 1.55 - 0.05 * k, 0.66, 0.09, 0.46 + 0.05 * k, 0.014, hexc(bolts[k + 2]))
        goods.tube(1.02, 0, 0.2, 0.19, 0.42, 0.03, hexc("#b98a4e"), sides=8, floor=WOOD_DARK, depth=0.36)
        for k, (dx, dz) in enumerate(((-0.06, 0.05), (0.07, 0.03), (0.0, -0.08))):
            goods.rod((1.02 + dx * 0.6, 0.08, 0.2 + dz * 0.6), (1.02 + dx * 1.5, 0.86 - 0.05 * k, 0.2 + dz * 1.5), 0.045, hexc(bolts[k * 2]), sides=7)
    else:
        # prkenná stříška: prkna napříč, každé vyšší leží na nižším
        n = 6
        for k in range(n):
            a, b = k / n, (k + 1.12) / n
            za, zb = 0.8 - 1.3 * a, 0.8 - 1.3 * b
            ya, yb = 2.0 + 0.345 * a, 1.985 + 0.345 * b
            m.sheet([(-0.88, ya, za), (0.88, ya, za), (0.88, yb, zb), (-0.88, yb, zb)], 0.035, tone(hexc("#8a5a3b"), (1.0, 0.88, 1.1)[k % 3]))
        for i in range(4):                                                   # krátký barevný volán
            x0, x1 = -0.8 + i * 0.4, -0.4 + i * 0.4
            m.sheet([(x0, 1.99, 0.78), (x0, 1.84, 0.79), ((x0 + x1) / 2, 1.78, 0.79), (x1, 1.84, 0.79), (x1, 1.99, 0.78)], 0.02,
                    cloth if i % 2 == 0 else cream)
        m.rod((-0.76, 1.8, -0.36), (0.76, 1.8, -0.36), 0.025, IRON, sides=6)
        for k, x in enumerate((-0.52, -0.24, 0.3, 0.56)):                     # kýty a klobásy na háku
            goods.rod((x, 1.82, -0.36), (x, 1.62, -0.36), 0.012, hexc("#c9a86a"), sides=4)
            if k % 2 == 0:
                _faceted(goods, [(x, 1.3, -0.36, 0.05, 0.05), (x, 1.39, -0.36, 0.1, 0.085), (x, 1.5, -0.36, 0.075, 0.065), (x, 1.63, -0.36, 0.022, 0.022)],
                         hexc("#b5583f"), rnd, sides=7)
            else:
                for j in range(3):
                    goods.rod((x + 0.03 * (j % 2), 1.63 - 0.14 * j, -0.36), (x + 0.03 * ((j + 1) % 2), 1.49 - 0.14 * j, -0.36), 0.034, hexc("#8d3f33"), sides=6)
        goods.cylinder(-0.48, 0.89, 0.16, 0.2, 0.1, hexc("#c69a5c"), sides=10, top=hexc("#e0bd84"))      # špalek a sekáček
        goods.box(-0.42, 0.99, 0.18, 0.2, 0.012, 0.1, tone(IRON, 2.1))
        goods.rod((-0.53, 1.0, 0.2), (-0.66, 1.0, 0.24), 0.016, WOOD_DARK, sides=5)
        goods.cylinder(-0.08, 0.89, 0.12, 0.13, 0.11, hexc("#f0c65a"), sides=10)                          # bochník sýra
        goods.cylinder(-0.06, 1.0, 0.1, 0.105, 0.09, hexc("#e0a93c"), sides=10)
        _crate_tray(goods, 0.45, 0.16, 0.58, 0.4)
        for k in range(5):                                                   # chleby v ošatce
            x, z, y = 0.29 + 0.16 * (k % 3), 0.09 + 0.15 * (k // 3), 0.94
            _faceted(goods, [(x, y, z, 0.05, 0.075), (x, y + 0.045, z, 0.07, 0.1), (x, y + 0.1, z, 0.048, 0.075)], tone(hexc("#c98a45"), 0.94 + 0.05 * (k % 3)), rnd, sides=7)
        for k, (x, z, h) in enumerate(((1.0, 0.32, 0.5), (1.06, 0.02, 0.42))):  # pytle mouky
            _faceted(goods, [(x, 0, z, 0.15, 0.13), (x, h * 0.4, z, 0.175, 0.155), (x, h * 0.8, z, 0.12, 0.11), (x, h, z, 0.05, 0.05)],
                     tone(hexc("#d9c49a"), 1.0 - 0.08 * k), rnd, sides=8)
            goods.cylinder(x, h - 0.02, z, 0.045, 0.09, tone(hexc("#d9c49a"), 0.9), sides=7, r_top=0.08)
    m.merge(goods)
    return m


def fence() -> Mesh:
    m = Mesh()
    for x in (-0.45, 0.45):
        m.box(x, 0, 0, 0.1, 0.73, 0.106, TIMBER)
        m.prism([(0.053, 0.725), (-0.053, 0.725), (0.006, 0.822)], x - 0.048, x + 0.048, WOOD)
    m.beam((-0.498, 0.36, 0.016), (0.498, 0.39, 0.016), 0.062, WOOD)
    m.beam((-0.497, 0.666, -0.012), (0.496, 0.62, -0.012), 0.067, tone(WOOD, 1.12))
    return m


def _plain_barrel() -> Mesh:
    # Původní malý sud uvnitř hotového modelu kovárny.
    m = Mesh()
    m.cylinder(0, 0, 0, 0.26, 0.7, hexc("#9c6a46"), sides=8, top=hexc("#b07a52"))
    for y in (0.12, 0.55):
        m.cylinder(0, y, 0, 0.275, 0.05, IRON, sides=8)
    return m


def barrel() -> Mesh:
    m = Mesh()
    wood = hexc("#9c6a46")
    _faceted(m, [(0, 0, 0, 0.218, 0.218), (0, 0.18, 0, 0.256, 0.256),
                 (0, 0.43, 0, 0.261, 0.261), (0, 0.67, 0, 0.222, 0.222)],
             wood, random.Random(3), sides=9)
    for y, r in ((0.092, 0.257), (0.295, 0.283), (0.557, 0.26)):
        m.cylinder(0, y, 0, r, 0.052, IRON, sides=9)
    m.cylinder(0, 0.655, 0, 0.20, 0.024, hexc("#b07a52"), sides=9)
    m.box(0, 0.673, 0.021, 0.31, 0.014, 0.023, WOOD_DARK)
    m.cylinder(0.074, 0.665, -0.071, 0.035, 0.03, TIMBER, sides=5)
    return m


def crate_m() -> Mesh:
    m = Mesh()
    m.box(0, 0.027, 0, 0.659, 0.636, 0.659, TIMBER)
    for i in range(4):
        offset = (i - 1.5) * 0.17
        color = tone(hexc("#b07a52"), (0.87, 0.99, 0.93, 1.07)[i])
        for z in (-0.332, 0.335):
            m.box(0, 0.345 + offset, z, 0.676, 0.158, 0.029, color)
        for x in (-0.333, 0.336):
            m.box(x, 0.345 + offset, 0, 0.029, 0.158, 0.676, color)
        m.box(offset, 0.652, 0, 0.161, 0.05, 0.677, color)
    for x in (-0.334, 0.334):
        for z in (-0.336, 0.339):
            m.box(x, 0, z, 0.053, 0.68, 0.065, WOOD_DARK)
    for sign in (-1, 1):
        m.beam((-0.332, 0.064 if sign > 0 else 0.625, sign * 0.349),
               (0.332, 0.625 if sign > 0 else 0.064, sign * 0.349), 0.049, WOOD_DARK)
    return m


def wheel() -> Mesh:
    """Uzavřený osmiúhelníkový věnec a čtyři loukotě, s osou kola podél z."""
    m = Mesh()
    ring = [(math.sin(a * math.tau / 8), math.cos(a * math.tau / 8)) for a in range(8)]
    front, back = 0.028, -0.028
    for i, (x0, y0) in enumerate(ring):
        x1, y1 = ring[(i + 1) % len(ring)]
        xy = [(x0 * 0.319, y0 * 0.319), (x1 * 0.319, y1 * 0.319),
              (x1 * 0.253, y1 * 0.253), (x0 * 0.253, y0 * 0.253)]
        m.loft([[(x, y, z) for x, y in xy] for z in (back, front)], tone(WOOD, 0.96 + 0.12 * (i % 2)))
    for a in (0.14, 0.14 + math.pi / 2):
        x, y = math.cos(a) * 0.279, math.sin(a) * 0.279
        m.beam((-x, -y, 0), (x, y, 0), 0.046, WOOD)
    m.rod((0, 0, -0.044), (0, 0, 0.046), 0.09, WOOD_DARK, sides=4)
    return m


def cart() -> Mesh:
    m = Mesh()
    m.rod((0.25, 0.319, -0.55), (0.25, 0.319, 0.55), 0.047, IRON, sides=3)
    for z in (-0.495, 0.495):
        m.merge(wheel(), offset=(0.25, 0.319, z), rot_y=180 if z < 0 else 0)
        m.beam((-0.77, 0.375, z * 0.55), (1.60, 0.245, z * 0.70), 0.071, TIMBER)
    for i in range(2):                                           # dno ze dvou širokých prken na nápravě
        m.box(0, 0.355 + 0.009 * i, (i - 0.5) * 0.44, 1.62, 0.112, 0.437, tone(WOOD, 1.08 + 0.08 * i))
    for z in (-0.435, 0.435):
        side = [(z - 0.027, 0.42), (z + 0.027, 0.42), (z + 0.038, 0.762), (z - 0.032, 0.751)][::-1]
        m.prism(side, -0.808, 0.78, tone(WOOD, 1.07))
    m.box(-0.8, 0.444, 0, 0.061, 0.316, 0.86, WOOD)
    return m


def conifer(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    green = hexc(("#2f5d3a", "#35683f", "#2a5236")[seed % 10])
    wide, tall, shift = ((1.00, 0.95, -0.02), (0.95, 1.16, 0.05), (1.04, 1.02, -0.11))[seed % 10]
    m.cylinder(0, 0, 0, 0.148, 1.26, WOOD, sides=5, r_top=0.069)
    for i, (y, r, h) in enumerate(((0.57, 0.99, 0.94), (1.02, 0.78, 0.90),
                                   (1.49, 0.60, 0.89), (1.93, 0.40, 0.96))):
        x = i * shift * 0.34
        z = (-1) ** i * 0.045
        r *= wide
        _faceted(m, [(x, y * tall, z, r * 0.74, r * 0.74),
                     (x, (y + 0.14) * tall, z, r, r),
                     (x + shift * 0.8, (y + h) * tall, z * 0.32, 0, 0)],
                 tone(green, 0.90 + i * 0.075), rnd, sides=5, phase=i * 0.58)
    return m


def _billet(length, radius, color, *, sides=6, back_ring=True) -> Mesh:
    """Poleno podél osy X se středem v počátku: kůra a na čelech světlé dřevo s letokruhem."""
    wood, core = hexc("#cf9d69"), hexc("#94603a")
    rims = [[(x, radius * math.sin(i * math.tau / sides), radius * math.cos(i * math.tau / sides))
             for i in range(sides)] for x in (-length / 2, length / 2)]
    faces = []
    for side, outer in zip((-1, 1), rims):
        if side > 0 or back_ring:
            inner = [(x, y * 0.6, z * 0.6) for x, y, z in outer]
            for i in range(sides):
                j = (i + 1) % sides
                faces.append((facing([outer[i], outer[j], inner[j], inner[i]], (side, 0, 0)), wood))
            faces.append((facing(inner, (side, 0, 0)), core))
        else:
            faces.append((facing(outer, (side, 0, 0)), wood))
    a, b = rims
    for i in range(sides):
        j = (i + 1) % sides
        out_dir = (0, a[i][1] + a[j][1], a[i][2] + a[j][2])
        faces.append((facing([a[i], a[j], b[j], b[i]], out_dir), tone(color, 0.86 + 0.07 * (i % 3))))
    return Mesh().hull(faces)


def log() -> Mesh:
    bark = hexc("#6e4a30")
    m = Mesh().merge(_billet(1.2, 0.15, bark, sides=8), offset=(0, 0.1, 0))
    m.rod((-0.29, 0.17, 0.026), (-0.19, 0.32, 0.074), 0.06, bark, sides=4, r_end=0.045)
    m.rod((0.29, 0.15, -0.068), (0.37, 0.25, -0.12), 0.045, bark, sides=3, r_end=0.032)
    return m


def bridge() -> Mesh:
    """Dřevěný most přes potok (podél osy Z, 1 políčko)."""
    m = Mesh()
    for i in range(5):
        z = -0.4 + i * 0.2
        m.box(0, 0.0, z, 1.1, 0.08, 0.17, hexc("#9c6a46"), top=hexc("#b07a52"))
    for x in (-0.55, 0.55):
        m.box(x, -2.4, 0, 0.12, 3.3, 0.12, TIMBER)
        m.box(x, 0.65, 0, 0.08, 0.06, 1.0, hexc("#8a5a3b"))
    return m


def bridge_deck() -> Mesh:
    """Paluba mostu bez zábradlí (D-246): pole mostu ve světě skládá palubu a zábradlí jen k vodě."""
    m = Mesh()
    for i in range(5):
        z = -0.4 + i * 0.2
        m.box(0, 0.0, z, 1.02, 0.08, 0.19, hexc("#9c6a46"), top=hexc("#b07a52"))
    return m


def bridge_rail() -> Mesh:
    """Jedna strana zábradlí mostu na kraji pole (+X), podél osy Z (D-246)."""
    m = Mesh()
    m.box(0.47, -2.4, 0, 0.12, 3.3, 0.12, TIMBER)          # sloup až na dno (D-255)
    m.box(0.47, -0.16, 0, 0.1, 0.16, 1.02, hexc("#7d5338"))  # podélný trám pod palubou
    m.box(0.47, 0.65, 0, 0.08, 0.06, 1.04, hexc("#8a5a3b"))
    return m


def castle_wall() -> Mesh:
    """Hradba 1×3 m s cimbuřím; kameny s jemnou barevnou variací."""
    m = Mesh()
    m.box(0, 0, 0, 1.0, 2.6, 1.0, CASTLE, top=CASTLE_TOP)
    m.box(0, 0, 0, 1.0, 0.21, 1.06, hexc("#777586"))
    m.box(0, 2.45, 0, 1.0, 0.15, 1.04, CASTLE_TOP)
    # Recessed mortar and staggered facing on every side, including wall ends.
    masonry = [hexc(c) for c in ("#a29bab", "#8d8698", "#b3aabb", "#9a92a4")]
    for course in range(6):
        y = 0.22 + course * 0.36
        joints = (-0.5, -0.02, 0.5) if course % 2 == 0 else (-0.5, -0.26, 0.26, 0.5)
        for i, (left, right) in enumerate(zip(joints, joints[1:])):
            center = (left + right) / 2
            width = right - left - 0.023
            color = masonry[(course + i) % len(masonry)]
            for side in (-0.5, 0.5):
                m.box(center, y, side, width, 0.335, 0.035, color)
                m.box(side, y, center, 0.035, 0.335, width, color)
    m.box(0, 2.6, 0, 0.52, 0.42, 0.92, CASTLE_TOP, top=hexc("#d8d3e6"))
    for x in (-0.25, 0.25):
        for side in (-1, 1):
            m.box(x, 2.28, side * 0.545, 0.14, 0.18, 0.09, hexc("#817989"))
    m.box(0, 0, 0, 1.0, 0.13, 1.19, hexc("#5f5967"))
    m.box(0, 0.13, 0, 1.0, 0.10, 1.12, hexc("#817989"))
    return m


def tower() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 1.2, 4.2, CASTLE, sides=10, top=CASTLE_TOP)
    for i in range(10):
        if i % 2 == 0:
            a = i / 10 * math.tau
            m.box(math.cos(a) * 1.1, 4.2, math.sin(a) * 1.1, 0.4, 0.45, 0.4, CASTLE_TOP)
    m.cylinder(0, 4.25, 0, 1.0, 1.6, SLATE, sides=10, r_top=0.0)
    m.cylinder(0, 0, 0, 1.30, 0.23, hexc("#645d6e"), sides=10, top=CASTLE)
    m.cylinder(0, 3.92, 0, 1.25, 0.12, CASTLE_TOP, sides=10)
    apothem = 1.2 * math.cos(math.pi / 10)
    for k, y in enumerate((2.7, 1.5, 2.3, 1.8, 2.9)):             # střílny dokola
        a = math.radians(90 + 72 * k)
        _slit(m, math.cos(a) * apothem, y, math.sin(a) * apothem, -72 * k)
    for i in range(10):                                           # krakorce pod římsou
        a = (i + 0.5) / 10 * math.tau
        part = Mesh().box(0, 3.66, apothem + 0.04, 0.16, 0.27, 0.12, hexc("#817989"))
        m.merge(part, rot_y=90 - math.degrees(a))
    return m


def gate(opened: bool = False) -> Mesh:
    """Brána 3 m široká: dvě věžičky, oblouk a spuštěná padací mříž."""
    m = Mesh()
    for x in (-1.1, 1.1):
        m.box(x, 0, 0, 0.8, 3.4, 1.2, CASTLE, top=CASTLE_TOP)
        for dx in (-0.25, 0.25):
            m.box(x + dx, 3.4, 0, 0.3, 0.4, 1.2, CASTLE_TOP)
    for side in (-1, 1):
        for z in (-0.62, 0.62):
            m.box(side * 0.78, 0, z, 0.16, 2.38, 0.13, CASTLE_TOP)
            m.box(side * 1.1, 0.11, z, 0.77, 0.16, 0.18, hexc("#867c89"))
            m.beam((side * 0.77, 2.4, z), (side * 0.39, 2.73, z), 0.16, CASTLE_TOP)
        m.box(side * 1.1, 0, 0, 0.88, 0.13, 1.34, hexc("#655d6b"))
    m.box(0, 2.4, 0, 1.4, 1.0, 1.2, CASTLE, top=CASTLE_TOP)
    for z in (-1, 1):
        m.box(0, 3.27, z * 0.63, 3.0, 0.14, 0.1, CASTLE_TOP)          # římsa
        m.box(0, 2.5, z * 0.63, 0.22, 0.34, 0.09, CASTLE_TOP)         # klenák se znakem
        m.box(0, 2.93, z * 0.605, 0.34, 0.3, 0.04, hexc("#9d3b3b"))
        m.box(0, 3.0, z * 0.625, 0.12, 0.16, 0.03, hexc("#e8b23a"))
        for x in (-1.1, 1.1):
            _slit(m, x, 1.55, z * 0.6, 0 if z > 0 else 180)
    rise = 2.05 if opened else 0.0
    for x in (-0.5, -0.17, 0.17, 0.5):
        m.box(x, 0.35 + rise, 0.3, 0.07, 0.8 if opened else 2.05, 0.07, IRON)
    for y in ((2.65,) if opened else (0.6, 1.2, 1.8)):
        m.box(0, y, 0.3, 1.2, 0.07, 0.07, IRON)
    return m


def _arch_blocks(m: Mesh, x, y, z, radius, rise, band, depth, stone, trim, count=7) -> None:
    for i in range(count):
        a, b = i * math.pi / count, (i + 1) * math.pi / count
        corners = [(x + math.cos(angle) * (radius + trim_size), y + math.sin(angle) * (rise + trim_size))
                   for angle, trim_size in ((a, 0), (a, band), (b, band), (b, 0))]
        key = i == count // 2
        half = depth / 2 + (0.022 if key else 0)
        m.loft([[(u, v, side) for u, v in corners] for side in (z - half, z + half)],
               trim if key else tone(stone, 0.91 + 0.055 * (i % 3)))


def city_arcade() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 2.82, 0.16, 1.15, CASTLE)
    m.box(0, 0.15, -0.44, 2.74, 2.15, 0.20, CASTLE)
    for x in (-1.12, 0.0, 1.12):
        m.box(x, 0.15, 0.37, 0.37, 0.21, 0.37, STONE_DARK)
        m.box(x, 0.34, 0.37, 0.31, 1.42, 0.34, CASTLE_TOP)
        m.box(x, 1.72, 0.37, 0.46, 0.14, 0.45, CASTLE_TOP)
    for x in (-0.56, 0.56):
        _arch_blocks(m, x, 1.845, 0.37, 0.361, 0.28, 0.194, 0.36, CASTLE, CASTLE_TOP)
        m.box(x, 0.44, -0.118, 0.66, 0.103, 0.46, WOOD_DARK)
        for side in (1,):
            m.beam((x + side * 0.244, 0.25, -0.39), (x + side * 0.244, 0.44, 0.015), 0.048, TIMBER)
    m.box(0, 2.28, 0, 2.94, 0.19, 1.28, hexc("#8b564d"), top=hexc("#ab7055"))
    rear = Mesh()                                                             # zadní průčelí: sokl, přípory, dveře a okna
    rear.box(0, 0.15, 0.02, 2.78, 0.28, 0.07, STONE_DARK)
    for x in (-1.27, -0.5, 0.5, 1.27):
        rear.box(x, 0.15, 0.02, 0.2, 2.0, 0.09, CASTLE_TOP)
        rear.box(x, 2.05, 0.03, 0.28, 0.12, 0.13, CASTLE_TOP)
    rear.box(0, 2.16, 0.02, 2.78, 0.12, 0.11, CASTLE_TOP)
    door(rear, 0, 0.15, 0.035, 0.62, 1.5, WOOD_DARK, TIMBER)
    for x in (-0.885, 0.885):
        rear.box(x, 0.98, 0.0, 0.34, 0.68, 0.05, hexc("#2b2433"))
        rear.box(x, 0.9, 0.03, 0.5, 0.08, 0.13, CASTLE_TOP)
        rear.box(x, 1.66, 0.02, 0.46, 0.1, 0.1, CASTLE_TOP)
        for side in (-1, 1):
            rear.box(x + side * 0.195, 0.98, 0.02, 0.06, 0.68, 0.09, CASTLE_TOP)
        rear.box(x, 0.98, 0.022, 0.035, 0.68, 0.03, IRON)
        for k in (0.2, 0.44):
            rear.box(x, 0.98 + k, 0.022, 0.34, 0.03, 0.03, IRON)
        for dx, y in ((-0.19, 0.52), (0.14, 0.7), (-0.06, 1.82)):
            rear.box(x + dx, y, 0.0, 0.26, 0.13, 0.05, tone(CASTLE, 1.09 if dx > 0 else 0.92))
    m.merge(rear, offset=(0, 0, -0.54), rot_y=180)
    return m


def mountain_cairn() -> Mesh:
    m = Mesh()
    rnd = random.Random(66)
    for x, y, z, r, h, phase, color in (
        (0, -0.025, 0, 0.88, 0.50, 0.06, "#696676"),
        (-0.09, 0.37, 0.025, 0.64, 0.43, 0.39, "#827d88"),
        (0.09, 0.69, -0.07, 0.50, 0.42, -0.24, "#9691a0"),
        (0.016, 1.01, 0.035, 0.36, 0.31, 0.46, "#a9a5ad"),
        (-0.05, 1.245, 0.06, 0.21, 0.27, 0.19, "#a9a5ad"),
    ):
        _boulder(m, x, y, z, r, h, r * 0.91, hexc(color), rnd, sides=6, phase=phase)
    m.box(0.026, 0.782, 0.35, 0.075, 0.23, 0.053, hexc("#e3be79"))
    return m


def forge_chimney() -> Mesh:
    m = Mesh()
    stone, trim = hexc("#625360"), hexc("#494551")
    m.box(0, 0, 0, 1.28, 0.23, 1.28, hexc("#545160"))
    m.box(0, 0.21, 0, 0.98, 1.22, 0.98, stone)
    _faceted(m, [(0, 1.41, 0, 0.688, 0.688), (0, 1.89, 0, 0.444, 0.444)],
             stone, random.Random(14), sides=4, phase=math.pi / 4)
    m.box(0, 1.85, 0, 0.64, 1.02, 0.64, hexc("#584c56"))
    m.box(0, 2.82, 0, 0.78, 0.067, 0.78, trim)
    m.box(0, 2.872, 0, 0.57, 0.021, 0.57, hexc("#2b2433"))
    for a in range(4):
        mouth = Mesh().box(0, 2.88, 0.31, 0.82, 0.19, 0.19, trim)
        for k in range(2):
            mouth.box((-0.18, 0.04)[k], 2.0 + 0.31 * k, 0.327, 0.29, 0.13, 0.031, tone(stone, 0.83 + k * 0.25))
            mouth.box((0.23, -0.19)[k], 0.97 + 0.24 * k, 0.495, 0.47, 0.143, 0.033, tone(stone, 1.11 + k * 0.13))
        m.merge(mouth, rot_y=a * 90)
    for z in (-0.506, 0.506):
        m.box(0, 0.32, z, 0.51, 0.55, 0.055, hexc("#372c32"))
        m.box(0, 0.32, z * 1.14, 0.59, 0.077, 0.16, trim)
        m.box(0, 0.397, z * 1.073, 0.37, 0.14, 0.059, hexc("#d9772f"))
    return m


def travel_arch(trial: bool = False) -> Mesh:
    m = Mesh()
    stone = hexc("#60577e") if trial else CASTLE
    inlay = hexc("#b49bff") if trial else hexc("#e3be79")
    trim = tone(stone, 1.18)
    for side in (-1, 1):
        x = side * 0.93
        m.box(x, 0, 0, 0.47, 0.23, 0.70, stone)
        m.box(x, 0.21, 0, 0.32, 1.54, 0.47, stone)
        m.box(x, 1.70, 0, 0.404, 0.14, 0.53, trim)
        for z in (-1, 1):
            m.box(x, 0.70, z * 0.238, 0.15, 0.64, 0.032, STONE_DARK)
            m.box(x, 0.76, z * 0.257, 0.046, 0.51, 0.017, inlay)
            m.box(x, 0.97, z * 0.262, 0.116, 0.051, 0.016, inlay)
    _arch_blocks(m, 0, 1.826, 0, 0.79, 0.422, 0.31, 0.489, stone, trim, count=7)
    for z in (-1, 1):
        m.box(0, 2.32, z * 0.264, 0.11, 0.12, 0.02, inlay)
    if trial:
        m.cylinder(0, -0.02, 0, 0.88, 0.074, stone, sides=10, top=inlay)
    return m


def _slit(m: Mesh, x, y, z, rot_y) -> None:
    """Střílna s kamenným ostěním na stěně otočené do směru rot_y."""
    part = Mesh().box(0, 0, 0, 0.1, 0.55, 0.05, hexc("#1f1a2e"))
    part.box(0, -0.06, 0.015, 0.26, 0.07, 0.07, CASTLE_TOP)
    part.box(0, 0.55, 0.012, 0.22, 0.07, 0.065, CASTLE_TOP)
    m.merge(part, offset=(x, y, z), rot_y=rot_y)


def keep() -> Mesh:
    """Hradní věž/citadela 4×4: patka, střílny, ochoz se zuby na krakorcích, čtyři nárožní věžičky a schody."""
    m = Mesh()
    dark = hexc("#77717f")
    m.box(0, 0, 0, 3.6, 5.5, 3.6, CASTLE, top=CASTLE_TOP)
    base = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]
    m.loft([[(x * r, y, z * r) for x, z in base] for y, r in ((0.0, 1.98), (0.7, 1.8))], dark)
    m.box(0, 2.62, 0, 3.72, 0.13, 3.72, CASTLE_TOP)
    for side in range(4):
        rot = side * 90
        face = Mesh()
        for x in (-0.62, 0.0, 0.62):                            # krakorce
            face.prism([(1.79, 4.9), (2.04, 5.3), (1.79, 5.3)][::-1], x - 0.09, x + 0.09, dark)
        face.box(0, 5.27, 1.9, 2.3, 0.16, 0.34, CASTLE_TOP)
        face.box(0, 5.42, 1.97, 2.2, 0.42, 0.2, CASTLE)
        for x in (-0.76, 0.0, 0.76):                            # cimbuří
            face.box(x, 5.84, 1.97, 0.42, 0.4, 0.22, CASTLE_TOP, top=hexc("#d8d3e6"))
        for x, y in ((-0.6, 1.4), (0.6, 3.7)) if side else ():
            _slit(face, x, y, 1.82, 0)
        m.merge(face, rot_y=rot)
    for x in (-1.6, 1.6):
        for z in (-1.6, 1.6):
            m.cylinder(x, 0, z, 0.55, 6.6, CASTLE_TOP, sides=8)
            m.cylinder(x, 0, z, 0.63, 0.62, dark, sides=8, r_top=0.57)
            for y in (2.62, 6.38):
                m.cylinder(x, y, z, 0.61, 0.14, dark, sides=8)
            m.cylinder(x, 6.6, z, 0.66, 0.98, SLATE, sides=8, r_top=0.0)
            m.box(x, 7.55, z, 0.045, 0.34, 0.045, IRON)
            if z > 0:
                _slit(m, x, 4.6, z + 0.52, 0)
    roof = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]
    m.loft([[(x * r, y, z * r) for x, z in roof] for y, r in ((5.48, 1.3), (6.55, 0.06))], tone(SLATE, 0.92))
    # vstup po schodech
    for k in range(3):
        m.box(0, 0, 2.2 - k * 0.14, 1.5 - k * 0.14, 0.15 * (k + 1), 0.28, CASTLE_TOP)
    m.box(0, 0, 1.86, 1.25, 0.45, 0.2, dark)
    door(m, 0, 0.45, 1.93, 0.95, 1.9, hexc("#4e3324"), dark)
    _arch_blocks(m, 0, 2.44, 1.9, 0.5, 0.34, 0.2, 0.22, CASTLE_TOP, CASTLE_TOP, count=5)
    for y in (3.25, 4.25):
        for x in (-0.66, 0.66):
            m.box(x, y, 1.81, 0.28, 0.52, 0.05, hexc("#f7c66a"))
            m.box(x, y - 0.07, 1.84, 0.4, 0.08, 0.11, dark)
    m.box(0, 3.3, 1.83, 0.5, 0.9, 0.04, hexc("#9d3b3b"))
    m.box(0, 3.6, 1.855, 0.18, 0.3, 0.025, hexc("#e8b23a"))
    m.box(0, 4.18, 1.85, 0.66, 0.06, 0.07, WOOD_DARK)
    return m


def royal_castle(style: int) -> Mesh:
    stone = [hexc("#a9977d"), hexc("#8b8b91"), hexc("#bdab94")][style]
    roof = [hexc("#8b4333"), SLATE, hexc("#62443d")][style]
    trim = tuple(min(1.0, c * 1.18) for c in stone)
    m = Mesh()
    m.box(0, -0.3, 0, 10.1, 1.2, 6.7, stone)
    for x, z, width, depth, height in [
        (-0.5, -0.75, 4.1, 4.1, 7.7),
        (-3.15, 0.1, 3.0, 4.9, 4.9 + style * 0.3),
        (2.65, 0.4, 3.1, 4.5, 5.9 - style * 0.35),
    ]:
        m.box(x, 0.85, z, width, height - 0.85, depth, stone)
        m.box(x, height - 0.28, z, width + 0.15, 0.18, depth + 0.15, trim)
        wing = Mesh().gable_roof(width, depth, height, 1.8, roof, overhang=0.16, steps=7, tiles=8)
        _gable_ends(wing, width, depth, height, 1.8, stone)
        m.merge(wing, offset=(x, 0, z))
        for floor in range(2, int(height)):
            for dx in (-0.85, 0.0, 0.85):
                front = z + depth * 0.5
                m.box(x + dx, floor, front + 0.025, 0.27, 0.53, 0.04, hexc("#614734"))
                m.box(x + dx, floor - 0.07, front + 0.06, 0.42, 0.07, 0.12, trim)
    towers = [
        [(-4.3, -2.05, 0.74, 8.0), (3.85, -2.12, 0.9, 10.6), (-3.4, 1.96, 0.65, 6.2), (3.62, 1.94, 0.63, 7.3)],
        [(-4.05, -2.05, 1.0, 9.5), (3.9, -2.07, 1.0, 9.5), (-3.95, 1.9, 0.85, 7.8), (3.7, 1.94, 0.9, 7.8)],
        [(-3.9, -2.05, 0.82, 8.2), (3.85, -2.12, 0.69, 7.8), (0.25, 1.83, 0.95, 12.0), (3.62, 1.94, 0.63, 6.1)],
    ][style]
    for x, z, radius, height in towers:
        m.cylinder(x, 0.45, z, radius, height - 0.45, stone, sides=10)
        for y in (1.0, height - 0.7, height - 0.3):
            m.cylinder(x, y, z, radius + 0.08, 0.13, trim, sides=10)
        m.cylinder(x, height, z, radius + 0.14, 1.8 if style == 1 else 2.45, roof, sides=10, r_top=0.03)
        for y in (2.4, 4.2, height - 1.4):
            for side, yaw in ((1, 0), (-1, 180)):                   # stěna desetibokého válce je blíž než jeho poloměr
                _slit(m, x, y, z + side * (radius * 0.951 + 0.02), yaw)
    dark = hexc("#614734")
    for x, z, width, depth, height in (                        # okna i vzadu a na bocích křídel
            (-0.5, -0.75, 4.1, 4.1, 7.7), (-3.15, 0.1, 3.0, 4.9, 4.9 + style * 0.3), (2.65, 0.4, 3.1, 4.5, 5.9 - style * 0.35)):
        for floor in range(2, int(height), 1 if width > 4 else 2):
            for dx in (-0.62, 0.62):
                m.box(x + dx, floor, z - depth / 2 - 0.02, 0.27, 0.53, 0.05, dark)
                m.box(x + dx, floor - 0.07, z - depth / 2 - 0.05, 0.4, 0.07, 0.1, trim)
        if width < 4:
            edge = x + math.copysign(width / 2 + 0.02, x)
            for floor in (2, 3.6):
                for dz in (-0.7, 0.7):
                    m.box(edge, floor, z + dz, 0.05, 0.53, 0.27, dark)
    # cimbuří na hraně podezdívky (vpředu mimo bránu)
    for k in range(17):
        x = -4.8 + k * 0.6
        if abs(x) > 1.3:
            m.box(x, 0.88, 3.22, 0.34, 0.34, 0.24, stone, top=trim)
        m.box(x, 0.88, -3.22, 0.34, 0.34, 0.24, stone, top=trim)
    for k in range(9):
        for x in (-4.92, 4.92):
            m.box(x, 0.88, -2.4 + k * 0.6, 0.24, 0.34, 0.34, stone, top=trim)
    for y, depth in ((0.0, 0.34), (0.3, 0.22), (0.6, 0.1)):    # schodiště k bráně
        m.box(0, y, 3.34 + depth / 2, 2.1, 0.3, depth, trim)
    m.box(0, 0, -3.37, 0.9, 0.75, 0.06, TIMBER)                # zadní branka
    _arch_blocks(m, 0, 2.98, 2.95, 0.88, 0.62, 0.3, 0.36, stone, trim, count=7)
    m.box(0, 3.05, 2.9, 0.6, 0.55, 0.14, hexc("#9d3b3b"))
    m.box(0, 3.17, 2.98, 0.24, 0.3, 0.05, hexc("#e8b23a"))
    for x in (-1.45, 1.45):
        m.box(x, 1.55, 3.0, 0.46, 1.25, 0.05, hexc("#9d3b3b"))
        m.box(x, 2.0, 3.035, 0.18, 0.3, 0.03, hexc("#e8b23a"))
        m.box(x, 2.78, 3.0, 0.6, 0.07, 0.1, WOOD_DARK)
        m.box(x, 0.85, 2.92, 0.14, 2.0, 0.14, trim)
    for x in (-1.0, 1.0):
        m.box(x, 0.88, 2.95, 0.27, 2.25, 0.35, trim)
    m.box(0, 2.58, 2.95, 2.35, 0.45, 0.38, trim)
    m.box(0, 0.85, 2.82, 1.72, 1.8, 0.16, TIMBER)
    for x in (-0.6, -0.3, 0, 0.3, 0.6):
        m.box(x, 0.89, 2.93, 0.05, 1.72, 0.045, IRON)
    return m


def _lancet(wide, high, glass) -> Mesh:
    """Vysoké okno s lomeným obloukem na stěně z = 0, lícem k +z."""
    hw = wide / 2
    part = Mesh()
    part.loft([[(x, y, z) for x, y in ((-hw, 0), (hw, 0), (hw, high * 0.74), (0, high), (-hw, high * 0.74))]
               for z in (-0.01, 0.035)], glass)
    part.box(0, -0.09, 0.04, wide + 0.16, 0.1, 0.11, CASTLE_TOP)
    for side in (-1, 1):
        part.box(side * (hw + 0.035), 0, 0.02, 0.08, high * 0.73, 0.075, CASTLE_TOP)
        part.beam((side * (hw + 0.035), high * 0.71, 0.03), (0, high + 0.05, 0.03), 0.075, CASTLE_TOP)
    return part


def _rose(radius) -> Mesh:
    """Kruhové okno s kamenným rámem a křížením na stěně z = 0, lícem k +z."""
    part = Mesh()
    part.rod((0, 0, -0.01), (0, 0, 0.035), radius, hexc("#8fb6d8"), sides=8)
    for i in range(8):
        a, b = i * math.tau / 8, (i + 1) * math.tau / 8
        ring = [(math.cos(t) * r, math.sin(t) * r) for t, r in
                ((a, radius - 0.02), (a, radius + 0.09), (b, radius + 0.09), (b, radius - 0.02))]
        part.loft([[(x, y, z) for x, y in ring] for z in (0.0, 0.075)], CASTLE_TOP)
    for angle in (0, 60, 120):
        a = math.radians(angle)
        x, y = math.cos(a) * radius, math.sin(a) * radius
        part.beam((-x, -y, 0.046), (x, y, 0.046), 0.032, CASTLE_TOP)
    return part


def _cross_finial(m: Mesh, x, y, z, high) -> None:
    gold = hexc("#d9a83a")
    m.box(x, y, z, 0.07, high, 0.07, gold)
    m.box(x, y + high * 0.6, z, high * 0.6, 0.07, 0.06, gold)


def town_church() -> Mesh:
    m = Mesh()
    buttress = hexc("#8d8897")
    m.box(0, 0, 0, 2.8, 3.1, 4.3, CASTLE)
    m.box(0, 0, 0, 2.94, 0.28, 4.44, buttress, top=CASTLE_TOP)
    nave = Mesh().gable_roof(4.3, 2.8, 3.1, 1.5, SHINGLE, steps=7, tiles=8)
    _gable_ends(nave, 4.3, 2.8, 3.1, 1.5, CASTLE)
    m.merge(nave, rot_y=90)
    for side in (-1, 1):                                        # opěráky se šikmou hlavou
        for z in (-2.05, -0.92, 0.17):
            foot, head = side * 1.63, side * 1.38
            for lower, upper, out in ((0.0, 1.45, foot), (1.45, 2.35, side * 1.54)):
                m.loft([[(head, lower, q), (out, lower, q), (out, upper, q), (head, upper + 0.3, q)]
                        for q in (z - 0.15, z + 0.15)], buttress)
        for z in (-1.49, -0.38):
            m.merge(_lancet(0.34, 1.45, hexc("#c9954f")), offset=(side * 1.4, 0.95, z), rot_y=side * 90)
    m.merge(_rose(0.42), offset=(0, 2.45, -2.15), rot_y=180)
    for x in (-0.82, 0.82):
        m.merge(_lancet(0.3, 1.2, hexc("#c9954f")), offset=(x, 0.95, -2.15), rot_y=180)
    _cross_finial(m, 0, 4.6, -2.2, 0.55)
    # zvonice
    m.box(0, 0, 1.65, 1.75, 5.8, 1.55, CASTLE_TOP)
    for y in (4.45, 5.72):
        m.box(0, y, 1.65, 1.93, 0.13, 1.73, buttress, top=CASTLE_TOP)
    for x in (-0.82, 0.82):                                     # nárožní lizény průčelí
        m.box(x, 0, 2.43, 0.2, 4.45, 0.14, buttress)
    for rot, half in ((0, 0.775), (180, 0.775), (90, 0.875), (-90, 0.875)):
        opening = Mesh().box(0, 4.68, half + 0.005, 0.72, 0.86, 0.05, hexc("#2b2433"))
        opening.box(0, 5.5, half + 0.05, 0.86, 0.1, 0.12, buttress)
        for side in (-1, 1):
            opening.box(side * 0.4, 4.68, half + 0.04, 0.09, 0.83, 0.1, buttress)
        if rot == 0:                                            # zvon na trámu v čelním okně
            opening.box(0, 5.34, half + 0.07, 0.72, 0.07, 0.08, TIMBER)
            opening.cylinder(0, 4.92, half + 0.1, 0.23, 0.12, hexc("#b8893a"), sides=8, r_top=0.16)
            opening.cylinder(0, 5.04, half + 0.1, 0.16, 0.26, hexc("#c99a45"), sides=8, r_top=0.09)
            opening.box(0, 5.29, half + 0.09, 0.07, 0.07, 0.07, IRON)
            opening.cylinder(0, 4.82, half + 0.1, 0.05, 0.11, IRON, sides=6)
        else:                                                   # dřevěné žaluzie
            for k in range(3):
                opening.sheet([(-0.36, 4.86 + k * 0.25, half + 0.02), (0.36, 4.86 + k * 0.25, half + 0.02),
                               (0.36, 4.75 + k * 0.25, half + 0.12), (-0.36, 4.75 + k * 0.25, half + 0.12)][::-1],
                              0.04, WOOD)
        m.merge(opening, offset=(0, 0, 1.65), rot_y=rot)
    m.cylinder(0, 5.83, 1.65, 1.16, 0.24, SLATE, sides=4, r_top=0.93)
    m.cylinder(0, 6.05, 1.65, 0.94, 2.3, tone(SLATE, 1.08), sides=4, r_top=0.03)
    _cross_finial(m, 0, 8.3, 1.65, 0.62)
    door(m, 0, 0.13, 2.43, 0.95, 2.0, WOOD_DARK, CASTLE_TOP, step=buttress)
    m.merge(_rose(0.34), offset=(0, 3.35, 2.425))
    return m


def dungeon_wall() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.96, 2.77, 0.96, DUNGEON)
    m.box(0, 2.66, 0, 1.0, 0.14, 1.0, hexc("#5f5a75"))
    for side in range(4):
        face = Mesh()
        for row in range(3):
            seam = 0.11 if row % 2 else -0.11
            for i, (left, right) in enumerate(((-0.474, seam - 0.018), (seam + 0.018, 0.476))):
                face.box((left + right) / 2, 0.075 + row * 0.86, 0.489 + i * 0.007,
                         right - left, 0.811, 0.05, tone(hexc("#5f5a75"), 0.83 + 0.09 * ((row + i + side) % 4)))
        m.merge(face, rot_y=side * 90)
    return m


def dungeon_pillar() -> Mesh:
    m = _column(hexc("#5f5a75"), DUNGEON, 0.31, 2.74, 0.34)
    for y in (0.84, 1.49, 2.14):
        m.cylinder(0, y, 0, 0.34 - 0.016 * (y - 0.8), 0.068, tone(DUNGEON, 1.1), sides=8)
    _boulder(m, 0.252, -0.013, 0.235, 0.18, 0.35, 0.18, MOSS, random.Random(42), sides=5)
    return m


def chains() -> Mesh:
    """Okovy na dřevěné šibenici: sloup s ramenem a vzpěrou, dva řetězy s okovy."""
    m = Mesh()
    m.box(-0.42, 0, 0, 0.42, 0.12, 0.42, STONE_DARK)
    m.beam((-0.42, 0.1, 0), (-0.42, 2.72, 0), 0.16, WOOD_DARK)
    m.beam((-0.56, 2.62, 0), (0.62, 2.62, 0), 0.14, WOOD_DARK)
    m.beam((-0.42, 1.98, 0), (0.1, 2.6, 0), 0.1, tone(WOOD_DARK, 1.2))
    for x, count in ((0.12, 7), (0.5, 9)):
        m.box(x, 2.47, 0, 0.06, 0.1, 0.18, IRON)
        for i in range(count):                                 # články se střídavě přetáčejí a zapadají do sebe
            y = 2.34 - i * 0.135
            wide, deep = (0.1, 0.03) if i % 2 else (0.03, 0.1)
            for side in (-1, 1):
                m.box(x + side * (wide / 2 - 0.015 if i % 2 else 0), y, side * (deep / 2 - 0.015 if not i % 2 else 0), 0.028, 0.16, 0.028, IRON)
            for end in (0.0, 0.135):
                m.box(x, y + end, 0, wide, 0.028, deep, IRON)
        m.tube(x, 2.34 - count * 0.135 - 0.02, 0, 0.12, 0.12, 0.035, IRON, sides=8)
    return m


def cobweb() -> Mesh:
    """Pavučina napjatá mezi dvěma ztrouchnivělými výdřevami, které se o sebe opírají."""
    m = Mesh()
    web = hexc("#e8e4f0")
    left, right = ((-0.62, 0.0, 0.05), (-0.2, 1.95, -0.04)), ((0.66, 0.0, -0.05), (0.12, 1.75, 0.05))
    m.beam(*left, 0.15, WOOD_DARK)
    m.beam(*right, 0.13, tone(WOOD_DARK, 1.2))
    m.beam((-0.55, 0.05, 0.02), (-0.86, 0.0, 0.42), 0.09, WOOD_DARK)          # ulomený kus na zemi
    on = lambda post, k: tuple(post[0][i] + (post[1][i] - post[0][i]) * k for i in range(3))
    center = (0.0, 0.98, 0.0)
    ends = [on(left, k) for k in (0.9, 0.62, 0.34, 0.08)] + [on(right, k) for k in (0.08, 0.36, 0.64, 0.92)]
    for end in ends:
        m.rod(center, end, 0.009, web, 4)
    toward = lambda end, k, sag: tuple(center[i] + (end[i] - center[i]) * k - (sag if i == 1 else 0.0) for i in range(3))
    for k in (0.24, 0.44, 0.64, 0.84):                                         # spirála prověšená mezi paprsky
        for a, b in zip(ends, ends[1:]):
            mid = [(p + q) / 2 for p, q in zip(toward(a, k, 0), toward(b, k, 0))]
            mid[1] -= 0.035 * k
            m.rod(toward(a, k, 0), tuple(mid), 0.007, web, 4)
            m.rod(tuple(mid), toward(b, k, 0), 0.007, web, 4)
    m.blob(0.16, 0.8, 0.03, 0.055, hexc("#2b2433"), 4, 0.8)                    # pavouk
    for side in (-1, 1):
        for k in range(3):
            m.rod((0.16, 0.8, 0.03), (0.16 + side * 0.11, 0.86 - 0.07 * k, 0.05), 0.007, hexc("#2b2433"), 4)
    return m


def sarcophagus() -> Mesh:
    m = Mesh()
    dark, body, lid = hexc("#6d6880"), hexc("#8a85a0"), hexc("#a29cb8")
    m.box(0, 0, 0, 0.94, 0.13, 1.84, dark)
    m.box(0, 0.11, 0, 0.84, 0.48, 1.74, body)
    m.box(0, 0.574, 0, 0.95, 0.063, 1.85, dark)
    _faceted(m, [(0, 0.627, 0, 0.638, 1.248), (0, 0.72, 0, 0.535, 1.151)],
             lid, random.Random(37), sides=4, phase=math.pi / 4)
    for z in (-0.88, 0.88):
        m.box(0, 0.24, z, 0.40, 0.06, 0.04, lid)
    # Sepjaté ruce a hlava na polštáři jako mělký náhrobní reliéf.
    m.box(0, 0.701, -0.57, 0.29, 0.052, 0.29, body)
    m.cylinder(0, 0.736, -0.58, 0.101, 0.072, lid, sides=7, r_top=0.077)
    m.cylinder(0, 0.707, -0.43, 0.081, 0.057, lid, sides=6)
    m.beam((0, 0.744, -0.39), (0, 0.736, 0.12), 0.205, lid)
    for side in (-1, 1):
        m.rod((side * 0.13, 0.742, -0.33), (side * 0.05, 0.794, -0.03), 0.057, lid, sides=5, r_end=0.034)
        m.rod((side * 0.066, 0.743, 0.069), (side * 0.051, 0.736, 0.57), 0.085, lid, sides=5, r_end=0.055)
    return m


def rune_stone(seed: int) -> Mesh:
    """Menhir: tři různé obrysy (špičatý, široký oblý, ulomený šikmo), rovné čelo s runami a kameny u paty."""
    rnd = random.Random(seed)
    kind = seed % 10
    m = Mesh()
    outline = (
        [(-0.27, -0.02), (0.30, -0.02), (0.35, 0.75), (0.23, 1.55), (0.02, 1.98), (-0.17, 1.62), (-0.31, 0.92)],
        [(-0.33, -0.02), (0.34, -0.02), (0.37, 0.88), (0.28, 1.36), (0.09, 1.58), (-0.18, 1.53), (-0.35, 1.12)],
        [(-0.25, -0.02), (0.31, -0.02), (0.33, 1.24), (0.29, 1.84), (0.14, 1.86), (-0.27, 1.30), (-0.34, 0.60)],
    )[kind]
    front = 0.192
    rings = [[(x * k, y * (0.5 + 0.5 * k) if y > 0 else y, z) for x, y in outline]
             for z, k in ((-0.215, 0.74), (-0.04, 1.0), (front, 0.93))]
    m.loft(rings, STONE_DARK)
    for x, z, r, h in ((-0.23, 0.07, 0.11, 0.20), (0.21, -0.09, 0.13, 0.27)):
        _faceted(m, [(x, -0.04, z, r, r), (x, h * 0.4, z, r * 0.94, r * 0.94), (x + r * 0.19, h - 0.05, z - r * 0.13, r * 0.6, r * 0.6)],
                 tone(STONE_DARK, 0.86), rnd, sides=5, phase=x)
    rune = hexc(("#6fd0f0", "#a95bd1", "#9bd45c")[kind])
    marks = (((0.0, 0.52), (0.01, 0.99), (0.01, 1.40)), ((-0.10, 0.58), (0.11, 0.90), (-0.04, 1.22)),
             ((0.02, 0.45), (0.05, 0.92), (0.10, 1.38)))[kind]
    for i, (x, y) in enumerate(marks):
        m.box(x, y - 0.132, front + 0.01, 0.037, 0.264, 0.034, rune)
        for side in (-1, 1):
            up = (i + kind) % 2 == 0
            z = front + 0.018 + side * 0.003
            m.beam((x, y, z), (x + side * 0.113, y + (0.104 if up else -0.104), z), 0.032, rune)
    return m


def waystone() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.3, 0.18, 1.3, CASTLE, top=CASTLE_TOP)
    _faceted(m, [(0, 0.166, 0, 0.58, 0.58), (0, 0.41, 0, 0.48, 0.48)],
             CASTLE_TOP, random.Random(67), sides=8)
    m.cylinder(0, 0.4, 0, 0.42, 2.38, STONE_DARK, sides=8, r_top=0.253)
    m.cylinder(0, 2.71, 0, 0.296, 0.21, CASTLE_TOP, sides=8)
    _faceted(m, [(0, 2.87, 0, 0.13, 0.13), (0, 3.13, 0, 0.26, 0.26), (0, 3.45, 0, 0, 0)],
             hexc("#6fd0f0"), random.Random(4), sides=6)
    for a in range(4):
        strip = Mesh().beam((0, 0.53, 0.403), (0, 2.73, 0.269), 0.078, CASTLE)
        for y in (1.13, 1.72, 2.31):
            z = 0.403 - (y - 0.53) * 0.061
            strip.box(0, y, z + 0.035, 0.135, 0.044, 0.032, hexc("#6fd0f0"))
        m.merge(strip, rot_y=a * 90)
    return m


def altar_self() -> Mesh:
    m = Mesh()
    rune = hexc("#a95bd1")
    m.box(0, 0, 0, 1.8, 0.17, 1.4, CASTLE, top=CASTLE_TOP)
    m.box(0, 0.153, 0, 1.47, 0.19, 1.08, CASTLE_TOP)
    m.box(0, 0.33, 0, 1.19, 0.18, 0.84, STONE_DARK)
    m.box(0, 0.48, 0, 0.96, 0.55, 0.65, STONE_DARK)
    for x in (-0.38, 0.38):
        m.cylinder(x, 0.48, 0.266, 0.155, 0.61, CASTLE, sides=6, r_top=0.131)
    m.box(0, 0.967, 0, 1.21, 0.142, 0.83, CASTLE_TOP)
    m.box(0, 1.08, 0, 1.24, 0.072, 0.87, CASTLE_TOP)
    m.box(0, 0.58, 0.329, 0.41, 0.33, 0.026, CASTLE)
    m.box(0, 0.62, 0.35, 0.064, 0.237, 0.022, rune)
    m.box(0, 0.72, 0.356, 0.292, 0.045, 0.019, rune)
    m.box(0, 1.147, 0.123, 0.68, 0.038, 0.45, hexc("#6b2f2a"))
    for side in (-1, 1):
        page = Mesh().box(side * 0.16, 0, 0, 0.318, 0.054, 0.401, hexc("#efe2c0" if side > 0 else "#e4d2a6"))
        m.merge(page, offset=(0, 1.164, 0.121), rot_z=side * 9)
        x = side * 0.49
        m.cylinder(x, 1.144, -0.18, 0.076, 0.09, hexc("#c8a24a"), sides=6, r_top=0.059)
        m.cylinder(x, 1.223, -0.18, 0.046, 0.253, hexc("#f4f1ea"), sides=6)
        m.cylinder(x, 1.47, -0.18, 0.026, 0.077, hexc("#ffd15c"), sides=4, r_top=0.0)
    m.cylinder(0, 1.144, -0.307, 0.133, 0.18, CASTLE, sides=6, r_top=0.078)
    _faceted(m, [(0, 1.303, -0.307, 0.038, 0.038), (0, 1.511, -0.307, 0.119, 0.119),
                 (0.026, 1.855, -0.31, 0, 0)], rune, random.Random(34), sides=5)
    return m


def notice_board() -> Mesh:
    m = Mesh()
    for x in (-0.62, 0.62):
        m.box(x, 0, -0.017, 0.12, 1.75, 0.12, TIMBER)
        m.box(x, 0, -0.017, 0.17, 0.19, 0.165, CASTLE)
    m.box(0, 0.711, -0.009, 1.4, 0.969, 0.06, TIMBER)
    for i in range(4):
        m.box(0, 0.73 + i * 0.237, 0.024, 1.37, 0.222, 0.032, tone(WOOD, 1.0 + 0.12 * (i % 2)))
    for y in (0.75, 1.54):
        m.box(0, y, -0.055, 1.43, 0.076, 0.053, WOOD_DARK)
    m.beam((-0.57, 0.79, -0.064), (0.58, 1.57, -0.064), 0.060, TIMBER)
    roof = [(-0.174, 1.71), (0.183, 1.635), (0.183, 1.71), (-0.174, 1.818)][::-1]
    m.prism(roof, -0.8, 0.8, SHINGLE)
    for i, (x, y, col) in enumerate(((-0.39, 1.07, "#efe2c0"), (0.02, 1.12, "#f4e6c4"),
                                      (0.40, 0.99, "#e4d2a6"), (-0.18, 0.76, "#f4f1ea"))):
        width = 0.23 + i * 0.017
        note = Mesh().box(0, -0.097, 0, width, 0.21, 0.013, hexc(col))
        note.box(0.012, 0.085, 0.01, 0.034, 0.031, 0.013, hexc("#9f573c"))
        note.box(-0.017, 0.03, 0.009, width * 0.61, 0.016, 0.011, hexc("#9c6a46"))
        note.box(-0.032, -0.016, 0.014, width * 0.48, 0.016, 0.015, hexc("#9c6a46"))
        m.merge(note, offset=(x, y + 0.13, 0.041), rot_z=(-1) ** i * (4 + 2 * i))
    return m


def crystal(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    kind = seed % 10
    color = hexc(("#a95bd1", "#6fd0f0", "#e590e6")[kind])
    formations = (
        [(-0.22, -0.08, -0.36, -0.12, 0.70, 0.128), (0.01, 0.02, 0.055, 0.08, 0.91, 0.172),
         (0.16, 0.07, 0.32, 0.35, 0.64, 0.122), (-0.09, 0.11, -0.16, 0.38, 0.49, 0.083)],
        [(-0.17, 0.04, -0.32, 0.24, 0.71, 0.118), (-0.015, -0.052, -0.062, -0.234, 1.09, 0.159),
         (0.2, 0.07, 0.40, 0.26, 0.83, 0.134), (0.055, 0.16, 0.12, 0.42, 0.53, 0.105)],
        [(-0.13, -0.07, -0.25, -0.25, 0.62, 0.116), (0.07, -0.04, 0.31, -0.025, 1.12, 0.160),
         (0.20, 0.05, 0.529, 0.14, 0.73, 0.135), (-0.013, 0.136, -0.037, 0.35, 0.55, 0.098)],
    )
    _boulder(m, 0.035 if kind == 2 else 0, -0.28, 0.025, (0.306, 0.305, 0.335)[kind],
             0.469, (0.391, 0.311, 0.384)[kind], hexc("#5f5a75"), rnd, sides=6)
    for i, (x, z, tip_x, tip_z, h, r) in enumerate(formations[kind]):
        pivot_x, pivot_z = (x + tip_x) / 2, (z + tip_z) / 2
        _faceted(m, [(x, -0.071, z, r * 0.64, r * 0.64), (pivot_x, h * 0.64, pivot_z, r, r),
                     (tip_x, h, tip_z, 0, 0)], tone(color, (0.76, 1.03, 0.94, 1.13)[i]),
                 rnd, sides=5, phase=i * 0.38)
    return m


def haystack() -> Mesh:
    """Stoh kolem tyče: vrstvy slámy s visícími prameny, a provazy se závažími."""
    m = Mesh()
    rnd = random.Random(3)
    layers = [(-0.043, 0.3, 0.6, 0.55, 0.9), (0.24, 0.5, 0.56, 0.4, 1.0), (0.46, 0.7, 0.42, 0.22, 1.08)]
    for i, (y0, y1, r0, r1, k) in enumerate(layers):
        x, z = -0.03 * i, 0.012 * i
        _faceted(m, [(x, y0, z, r0 * 0.96, r0 * 0.96), (x, y0 + (y1 - y0) * 0.35, z, r0, r0), (x, y1, z, r1, r1)],
                 tone(THATCH, k), rnd, sides=9, phase=0.22 * i)
        n = 13 - 2 * i
        for j in range(n):                                                    # prameny visí přes okraj vrstvy
            a = (j + rnd.uniform(-0.3, 0.3)) / n * math.tau
            c, s = math.cos(a), math.sin(a)
            low = y0 + (0.05 if i == 0 else -rnd.uniform(0.02, 0.09))
            m.rod((x + c * r1 * 0.97, y1 - 0.02, z + s * r1 * 0.97), (x + c * (r0 + 0.045), low, z + s * (r0 + 0.045)),
                  0.055, tone(THATCH, k * rnd.choice((0.86, 1.05, 1.16))), sides=4, r_end=0.016)
    _faceted(m, [(-0.09, 0.66, 0.035, 0.24, 0.24), (-0.1, 0.8, 0.04, 0.07, 0.07)], tone(THATCH, 1.12), rnd, sides=9)
    m.rod((-0.095, 0.525, 0.038), (-0.142, 0.955, 0.032), 0.045, WOOD, sides=5, r_end=0.028)
    for j in range(4):                                                        # provazy přes vrch s kameny na koncích
        a = j * math.pi / 2 + 0.5
        c, s = math.cos(a), math.sin(a)
        line = [(-0.1 + c * 0.06, 0.82, 0.04 + s * 0.06), (-0.08 + c * 0.29, 0.67, 0.03 + s * 0.29),
                (-0.05 + c * 0.47, 0.48, 0.02 + s * 0.47), (c * 0.65, 0.2, s * 0.65)]
        for p, q in zip(line, line[1:]):
            m.rod(p, q, 0.014, WOOD_DARK, sides=4)
        x, y, z = line[-1]
        _faceted(m, [(x, y - 0.09, z, 0.03, 0.03), (x, y - 0.04, z, 0.055, 0.055), (x, y + 0.01, z, 0.02, 0.02)], hexc("#8f8a99"), rnd, sides=5)
    return m


def woodpile() -> Mesh:
    """Hranice polen čely dopředu: čtyři dole, tři v prohlubních, po stranách zarážky."""
    m = Mesh()
    r = 0.147
    bark = (hexc("#6e4a30"), hexc("#7d5637"), hexc("#5e3b27"))
    spots = [(-0.441, 0), (-0.147, 0), (0.147, 0), (0.441, 0), (-0.294, 1), (0.0, 1), (0.294, 1)]
    for i, (x, row) in enumerate(spots):
        piece = _billet(0.54 + 0.02 * (i % 3), r, bark[i % 3], back_ring=False)
        m.merge(piece, offset=(x, r * 0.866 - 0.004 + row * r * 1.725, 0.012 * (i % 3 - 1)), rot_y=-90)
    for side in (-1, 1):
        m.box(side * 0.605, 0, 0, 0.055, 0.40, 0.09, TIMBER)
    return m


def lantern_post() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.12, 2.168, 0.12, TIMBER)
    m.cylinder(0, 2.14, 0, 0.075, 0.1, WOOD, sides=4, r_top=0.025)
    m.beam((0, 2.095, 0), (0.471, 2.102, 0), 0.061, WOOD_DARK)
    m.beam((0.04, 1.855, 0), (0.295, 2.083, 0), 0.055, TIMBER)
    m.rod((0.442, 2.105, 0), (0.442, 1.97, 0), 0.026, IRON, sides=5)
    m.box(0.442, 1.745, 0, 0.122, 0.197, 0.122, hexc("#ffd15c"))
    for x in (0.375, 0.509):
        for z in (-0.066, 0.066):
            m.box(x, 1.719, z, 0.022, 0.204, 0.022, IRON)
    m.box(0.442, 1.722, 0, 0.172, 0.033, 0.172, IRON)
    m.merge(Mesh().cylinder(0, 1.914, 0, 0.146, 0.083, IRON, sides=4, r_top=0.042),
            offset=(0.442, 0, 0), rot_y=45)
    return m


def banner(seed: int) -> Mesh:
    kind = seed % 10
    col = hexc(("#c2353f", "#3b4f9e", "#3b6b4f")[kind])
    gold = hexc(("#e8b23a", "#efe2c0", "#f7c66a")[kind])
    m = Mesh()
    m.cylinder(0, 0, 0, 0.041, 2.53, TIMBER, sides=6, r_top=0.032)
    m.cylinder(0, 2.518, 0, 0.047, 0.107, gold, sides=6, r_top=0.016)
    m.rod((-0.047, 2.45, 0), (0.556, 2.45, 0), 0.026, WOOD_DARK, sides=6)
    left, right, low, high, z = 0.058, 0.532, 1.79, 2.46, 0.009
    if kind == 0:
        m.sheet([(left, 1.59, z), (0.30, low, z), (0.30, high, z), (left, high, z)], 0.021, col)
        z -= 0.007
        m.sheet([(0.295, low, z), (right, 1.59, z), (right, high, z), (0.295, high, z)], 0.021, tone(col, 0.92))
    else:
        m.sheet([(left, low, z), (right, low, z), (right, high, z), (left, high, z)], 0.021, col)
        for i in range(6):
            x = left + 0.040 + i * 0.078
            m.box(x, 1.64 + 0.035 * (i % 2), 0.002, 0.055, 0.15 - 0.035 * (i % 2) + 0.006, 0.018, gold)
    for side in (-1, 1):
        crest = Mesh()
        if kind == 0:  # Meč.
            crest.sheet([(0.275, 1.992, 0.019), (0.315, 1.992, 0.019), (0.315, 2.221, 0.019),
                         (0.297, 2.263, 0.019), (0.275, 2.221, 0.019)], 0.014, gold)
            crest.box(0.295, 2.032, 0.021, 0.169, 0.039, 0.017, gold)
        elif kind == 1:  # Bílá hora.
            crest.sheet([(0.142, 1.989, 0.022), (0.455, 1.989, 0.022), (0.297, 2.254, 0.022)], 0.017, gold)
            crest.box(0.297, 1.937, 0.015, 0.329, 0.023, 0.017, gold)
        else:  # Tři obilné klasy.
            for x, y in ((0.225, 2.10), (0.297, 2.166), (0.37, 2.10)):
                crest.box(x, 1.959, 0.015, 0.024, y - 1.954, 0.019, gold)
                crest.sheet([(x - 0.033, y, 0.019), (x, y - 0.046, 0.019), (x + 0.033, y, 0.019),
                             (x, y + 0.058, 0.019)], 0.014, gold)
        m.merge(crest, rot_y=0 if side > 0 else 180, offset=(0, 0, 0) if side > 0 else (0.59, 0, -0.009 if kind == 0 else -0.003))
    return m


def build_all() -> list[str]:
    models = {
        "low_wall": low_wall(), "pillar": pillar(), "torch": torch(), "bench": bench(),
        "bush": bush(5), "rock": rock(7), "rock_big": rock(11, big=True),
    }
    for i in range(3):
        models[f"tree_{i}"] = tree(10 + i)
        models[f"autumn_tree_{i}"] = autumn_tree(20 + i)
    models.update({
        "house_thatch_0": timber_house(41, "thatch"), "house_thatch_1": timber_house(42, "thatch", w=2.4, d=2.4),
        "house_shingle_0": timber_house(43, "shingle"), "house_shingle_1": timber_house(44, "tile", w=2.8, h=2.3),
        "town_house_0": timber_house(51, "tile", w=2.55, d=2.65, h=3.75),
        "town_house_1": timber_house(54, "shingle", w=2.5, d=2.7, h=3.6),
        "town_house_2": timber_house(55, "tile", w=2.3, d=2.7, h=3.9),
        "town_house_3": timber_house(57, "shingle", w=2.65, d=2.5, h=3.65),
        "town_church": town_church(),
        **{f"royal_castle_{style}": royal_castle(style) for style in range(3)},
        "tavern": tavern(), "smithy": smithy(), "well": well(), "fence": fence(), "barrel": barrel(),
        "crate": crate_m(), "cart": cart(), "bridge": bridge(), "bridge_deck": bridge_deck(), "bridge_rail": bridge_rail(), "castle_wall": castle_wall(), "tower": tower(),
        "city_arcade": city_arcade(), "mountain_cairn": mountain_cairn(), "forge_chimney": forge_chimney(),
        "gate": gate(), "gate_open": gate(opened=True), "travel_arch": travel_arch(), "trial_portal": travel_arch(True), "keep": keep(), "dungeon_wall": dungeon_wall(), "dungeon_pillar": dungeon_pillar(),
        "chains": chains(), "cobweb": cobweb(), "sarcophagus": sarcophagus(), "waystone": waystone(), "altar_self": altar_self(),
        "haystack": haystack(), "woodpile": woodpile(), "lantern_post": lantern_post(), "log": log(),
        "notice_board": notice_board(),
    })
    for k in ("wood", "iron", "gold", "cursed", "boss"):
        base, lid = chest_parts(k)
        models[f"chest_{k}"] = base
        models[f"chest_{k}_lid"] = lid
        models[f"chest_{k}_open"] = Mesh().merge(base).merge(lid, offset=CHEST_HINGE, rot_x=CHEST_OPEN_ANGLE)
    for i in range(3):
        models[f"market_stall_{i}"] = market_stall(i)
        models[f"conifer_{i}"] = conifer(60 + i)
        models[f"rune_stone_{i}"] = rune_stone(70 + i)
        models[f"crystal_{i}"] = crystal(80 + i)
        models[f"banner_{i}"] = banner(90 + i)
    for name, mesh in models.items():
        finish(out(f"models/{name}.glb"), name, mesh, STONE_DARK)
    return [f"models/{n}.glb" for n in models]


if __name__ == "__main__":
    for p in build_all():
        print(p)

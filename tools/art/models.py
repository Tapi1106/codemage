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
WOOD = hexc("#8a5a3b")
WOOD_DARK = hexc("#5e3b27")


def _faceted(m: Mesh, profile, color, rnd, *, sides=6, phase=0.0) -> None:
    """Vypukl? t?leso z vodorovn?ch ?ez? (x, y, z, polom?r x, polom?r z).

    V?echny ?ezy sd?lej? stejn? obrys, tak?e mezi nimi vznikaj? rovinn? st?ny.
    Polom?r m??e na prvn?m nebo posledn?m ?ezu klesnout na nulu.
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


def _foliage(m: Mesh, x, y, z, rx, ry, rz, color, rnd, sides=6) -> None:
    # Vystoupl? bok a posunut? vr?ek d?vaj? korun? nepravideln? obrys.
    _faceted(m, [(x - rx * 0.12, y - ry, z, 0, 0), (x, y, z, rx, rz),
                 (x + rx * 0.17, y + ry, z - rz * 0.12, rx * 0.37, rz * 0.37)],
             color, rnd, sides=sides, phase=rnd.uniform(-0.2, 0.2))


def tree(seed: int, autumn: bool = False) -> Mesh:
    rnd = random.Random(seed)
    variant = seed % 10
    m = Mesh()
    # ?irok? koruna, vy??? ?pi?ka a koruna vych?len? po v?tru.
    lean, fork, crowns = (
        (-0.08, 1.42, [(-0.45, 2.30, 0.03, 0.58, 0.56, 0.94),
                       (0.50, 2.38, 0.03, 0.61, 0.60, 0.74),
                       (-0.12, 2.83, -0.10, 0.68, 0.51, 0.69)]),
        (0.11, 1.63, [(-0.27, 2.18, 0.04, 0.72, 0.45, 0.87),
                      (0.46, 2.43, -0.09, 0.56, 0.55, 0.92),
                      (0.07, 2.93, -0.02, 0.56, 0.66, 0.58)]),
        (0.36, 1.46, [(-0.53, 2.19, 0.03, 0.46, 0.51, 0.68),
                      (0.12, 2.21, -0.10, 0.69, 0.59, 0.87),
                      (0.51, 2.67, 0.04, 0.50, 0.68, 0.68),
                      (0.20, 2.41, 0.47, 0.52, 0.45, 0.46)]),
    )[variant]
    green = ("#5aa346", "#4e9a52", "#6bb04a")
    fall = ("#e8b23a", "#f28c6b", "#d9772f")
    color = hexc((fall if autumn else green)[variant])
    depth = 1.08 if autumn else (1.10, 1.11, 0.91)[variant]
    width = (1.04, 1.0, 1.0)[variant] if autumn else (0.91, 0.98, 0.94)[variant]
    _faceted(m, [(0, 0, 0, 0.195, 0.195), (lean * 0.3, fork * 0.55, 0.025, 0.155, 0.155),
                 (lean, fork + 0.73, 0, 0.069, 0.069)], WOOD, rnd, sides=5)
    for i in range(3):
        a = i * math.tau / 3 + rnd.uniform(-0.18, 0.18)
        x, z = math.cos(a), math.sin(a)
        m.rod((x * 0.06, 0.31, z * 0.06), (x * 0.32, 0.066, z * 0.32), 0.091,
              tone(WOOD, 0.83), sides=3, r_end=0.0)
    for i, (x, y, z, rx, ry, rz) in enumerate(crowns):
        if i < (2 if variant == 2 else 3):
            m.rod((lean * 0.67, fork + i * 0.13, 0.012), (x * width, y - ry * 0.23, z * depth),
                  0.095 - i * 0.01, WOOD, sides=4, r_end=0.032)
        if autumn:
            y += (0.12, -0.13, 0.08)[variant]
        _foliage(m, x * width, y, z * depth, rx * width, ry, rz * depth,
                 tone(color, (0.9, 1.0, 1.11, 0.96)[i]), rnd, sides=4 if i == 3 else 5)
    return m


def autumn_tree(seed: int) -> Mesh:
    return tree(seed, autumn=True)


def bush(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    color = hexc("#4e9a52")
    _foliage(m, -0.19, 0.22, 0.035, 0.28, 0.31, 0.36, tone(color, 0.9), rnd, sides=5)
    _foliage(m, 0.14, 0.28, -0.07, 0.33, 0.34, 0.43, color, rnd, sides=5)
    _foliage(m, 0.06, 0.18, 0.22, 0.31, 0.24, 0.24, tone(color, 1.08), rnd, sides=4)
    return m


def _boulder(m: Mesh, x, y, z, rx, height, rz, color, rnd, *, sides=7, phase=0.0) -> None:
    _faceted(m, [(x, y, z, rx * 0.75, rz * 0.75), (x, y + height * 0.33, z, rx, rz),
                 (x + rx * 0.19, y + height, z - rz * 0.13, rx * 0.61, rz * 0.61)],
             color, rnd, sides=sides, phase=phase)


def rock(seed: int, big: bool = False) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    radius, ground, height = (0.77, -0.12, 0.98) if big else (0.35, -0.058, 0.42)
    _boulder(m, 0, ground, 0, radius, height, radius, STONE_DARK, rnd, phase=0.21 if big else 0.05)
    return m


def wall() -> Mesh:
    """Kamenná zeď 1×2×1 s vystouplou hlavou."""
    m = Mesh()
    m.box(0, 0, 0, 1.0, 1.75, 1.0, STONE, top=hexc("#c9c3dc"))
    m.box(0, 1.75, 0, 1.08, 0.25, 1.08, hexc("#c9c3dc"), top=hexc("#e2dcef"))
    return m


def low_wall() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.0, 0.45, 1.0, STONE, top=hexc("#c9c3dc"))
    return m


def pillar() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.9, 0.25, 0.9, STONE_DARK, top=STONE)
    m.cylinder(0, 0.25, 0, 0.3, 2.4, STONE, sides=8)
    m.box(0, 2.65, 0, 0.9, 0.25, 0.9, STONE, top=hexc("#e2dcef"))
    return m


def torch() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 0.07, 1.25, WOOD_DARK, sides=5)
    m.cylinder(0, 1.25, 0, 0.12, 0.12, hexc("#3a3352"), sides=6, r_top=0.15)
    return m


def bench() -> Mesh:
    m = Mesh()
    for x in (-0.55, 0.55):
        m.box(x, 0, 0, 0.1, 0.35, 0.35, hexc("#3a3352"))
    m.box(0, 0.35, 0, 1.4, 0.08, 0.4, WOOD, top=hexc("#b07a52"))
    m.box(0, 0.45, -0.17, 1.4, 0.35, 0.06, WOOD)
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


def chest_parts(kind: str) -> tuple[Mesh, Mesh]:
    body = {"wood": "#9c6a46", "iron": "#5d5d6e", "gold": "#e8b23a", "cursed": "#3b1f4f", "boss": "#b8462e"}[kind]
    band = {"wood": "#5e3b27", "iron": "#2a2a36", "gold": "#b07a1c", "cursed": "#a95bd1", "boss": "#e8b23a"}[kind]
    body, band = hexc(body), hexc(band)
    dark = tuple(channel * 0.52 for channel in body)
    trim = tuple(min(1.0, channel * 1.27) for channel in band)
    lock = hexc("#e590e6" if kind == "cursed" else "#ffd15c")
    base = Mesh()
    base.box(0, 0.035, 0, 0.94, 0.085, 0.64, band, bottom=True)
    base.box(0, 0.12, 0, 0.76, 0.026, 0.44, dark, bottom=True)
    for z in (-0.27, 0.27):
        base.box(0, 0.12, z, 0.94, 0.31, 0.10, body, bottom=True)
        base.box(0, 0.39, z, 0.96, 0.04, 0.106, band)
    for x in (-0.42, 0.42):
        base.box(x, 0.12, 0, 0.10, 0.31, 0.44, body, bottom=True)
        base.box(x, 0.39, 0, 0.117, 0.04, 0.44, band)
        for z in (-0.25, 0.25):
            base.box(x * 0.93, 0, z, 0.12, 0.065, 0.13, band)
    for x in (-0.31, 0.31):
        for z in (-0.32, 0.32):
            base.box(x, 0.10, z, 0.075, 0.285, 0.024, band, bottom=True)
        base.box(x, 0.19, 0.337, 0.035, 0.034, 0.012, trim)
    base.box(0, 0.245, 0.332, 0.144, 0.13, 0.043, lock, bottom=True)
    base.box(0, 0.279, 0.357, 0.027, 0.048, 0.01, dark)
    lid = Mesh()
    lid.box(0, 0, 0.31, 0.96, 0.14, 0.66, body, bottom=True)
    lid.box(0, 0.14, 0.31, 0.88, 0.06, 0.51, body, top=tuple(min(1.0, c * 1.15) for c in body), bottom=True)
    for x in (-0.31, 0.31):
        lid.box(x, -0.009, 0.31, 0.075, 0.165, 0.68, band, bottom=True)
        lid.box(x, 0.196, 0.31, 0.075, 0.023, 0.52, trim, bottom=True)
        lid.box(x, -0.02, 0.027, 0.13, 0.064, 0.092, band, bottom=True)
    lid.box(0, 0.006, 0.646, 0.092, 0.082, 0.024, lock, bottom=True)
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
        m.beam((-w / 2, belt, -hd), (w / 2, belt, -hd), 0.08, TIMBER)
    for sx in (-1, 1):
        m.beam((sx * w / 2, y1 - 0.42, hd), (sx * (w / 2 - 0.3), y1 - 0.06, hd), 0.07, TIMBER)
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
    if roof == "thatch":
        m.gable_roof(w, d, y1, rise, THATCH, overhang=0.3, thickness=0.22, steps=4)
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
    chimney(m, cx, -d / 4, y1 + 0.2, y1 + rise + 0.42, 0.35, CASTLE, CASTLE_TOP)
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
    m.merge(barrel(), offset=(-1.95, 0, 1.0))
    m.merge(barrel(), offset=(-1.95, 0, 0.35))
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
    m.merge(barrel(), offset=(1.0, 0.12, -0.7))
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


def market_stall(seed: int) -> Mesh:
    """Tržní stánek: pult z prken, sloupky s příčlemi, napnutá plachta s volánem, zboží v bedýnkách."""
    rnd = random.Random(seed)
    cloth = hexc(rnd.choice(["#c2353f", "#3b4f9e", "#2f8f8a", "#e8b23a"]))
    cream = hexc("#fff0c8")
    m = Mesh()
    m.box(0, 0.08, 0.1, 1.5, 0.74, 0.7, hexc("#7a4f34"))
    for k in range(6):
        m.box(-0.64 + k * 0.256, 0.04, 0.46, 0.235, 0.78, 0.03, hexc("#8a5a3b" if k % 2 else "#94613f"))
    for k in range(3):
        m.box(0, 0.82, -0.18 + k * 0.28, 1.66, 0.07, 0.265, hexc("#b07a52" if k % 2 else "#a8744c"))
    back, front = 2.27, 1.97
    for x in (-0.76, 0.76):
        m.box(x, 0, -0.36, 0.08, back, 0.08, TIMBER)
        m.box(x, 0, 0.62, 0.08, front, 0.08, TIMBER)
        m.beam((x, back - 0.05, -0.42), (x, front - 0.06, 0.72), 0.06, TIMBER)
    m.box(0, back - 0.08, -0.36, 1.6, 0.06, 0.06, TIMBER)
    m.box(0, front - 0.08, 0.62, 1.6, 0.06, 0.06, TIMBER)
    # pruhy plachty mají tloušťku a tmavší rub, vpředu visí volán
    for i in range(6):
        x0, x1 = -0.87 + i * 0.29, -0.87 + (i + 1) * 0.29
        col = cloth if i % 2 == 0 else cream
        m.sheet([(x0, 2.0, 0.78), (x1, 2.0, 0.78), (x1, 2.34, -0.48), (x0, 2.34, -0.48)], 0.025, col)
        mid = (x0 + x1) / 2
        m.sheet([(x0, 2.0, 0.78), (x0, 1.86, 0.8), (mid, 1.8, 0.8), (x1, 1.86, 0.8), (x1, 2.0, 0.78)], 0.02, tone(col, 0.94))
    goods = ["#c2353f", "#e8b23a", "#5aa346", "#f28c6b", "#a95bd1"]
    for i in range(3):                                                       # bedýnky se zbožím
        x, z = -0.5 + i * 0.5, 0.2
        m.box(x, 0.89, z, 0.42, 0.05, 0.36, WOOD)
        for side in (-1, 1):
            m.box(x, 0.89, z + side * 0.17, 0.42, 0.13, 0.025, WOOD_DARK)
            m.box(x + side * 0.2, 0.89, z, 0.025, 0.13, 0.32, WOOD_DARK)
        fruit = hexc(goods[(i + seed) % 5])
        for k in range(6):
            m.cylinder(x - 0.12 + (k % 3) * 0.12, 0.94, z - 0.075 + (k // 3) * 0.15, 0.058, 0.1,
                       tone(fruit, 0.9 + 0.1 * (k % 2)), sides=5, r_top=0.035)
    m.box(-0.45, 0.89, -0.16, 0.3, 0.16, 0.18, hexc("#c9a25a"))
    m.merge(barrel(), offset=(1.02, 0, 0.2), scale=0.8)
    return m


def fence() -> Mesh:
    m = Mesh()
    for x in (-0.45, 0.45):
        m.box(x, 0, 0, 0.1, 0.8, 0.1, TIMBER)
    m.box(0, 0.35, 0, 1.0, 0.07, 0.05, hexc("#8a5a3b"))
    m.box(0, 0.62, 0, 1.0, 0.07, 0.05, hexc("#8a5a3b"))
    return m


def barrel() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 0.26, 0.7, hexc("#9c6a46"), sides=8, top=hexc("#b07a52"))
    for y in (0.12, 0.55):
        m.cylinder(0, y, 0, 0.275, 0.05, IRON, sides=8)
    return m


def crate_m() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.7, 0.7, 0.7, hexc("#b07a52"), top=hexc("#c48d63"))
    for y in (0.0, 0.62):
        m.box(0, y, 0.355, 0.72, 0.08, 0.02, hexc("#6b4430"))
    m.beam((-0.33, 0.06, 0.36), (0.33, 0.64, 0.36), 0.05, hexc("#6b4430"))
    return m


def wheel() -> Mesh:
    m = Mesh()
    m.cylinder(0, -0.04, 0, 0.32, 0.08, hexc("#6b4430"), sides=8, top=hexc("#8a5a3b"))
    return m


def cart() -> Mesh:
    m = Mesh()
    m.box(0, 0.35, 0, 1.6, 0.12, 0.9, hexc("#8a5a3b"), top=hexc("#a8744c"))
    for z in (-0.45, 0.45):
        m.box(0, 0.47, z, 1.6, 0.3, 0.06, hexc("#8a5a3b"))
    m.box(-0.8, 0.47, 0, 0.06, 0.3, 0.9, hexc("#8a5a3b"))
    for z in (-0.5, 0.5):
        m.merge(wheel(), offset=(0.25, 0.32, z), rot_x=90)
    m.beam((0.8, 0.4, -0.2), (1.6, 0.25, -0.2), 0.06, TIMBER)
    m.beam((0.8, 0.4, 0.2), (1.6, 0.25, 0.2), 0.06, TIMBER)
    m.box(-0.3, 0.59, 0.1, 0.5, 0.35, 0.5, THATCH)                     # seno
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


def log() -> Mesh:
    return Mesh().merge(Mesh().cylinder(0, -0.6, 0, 0.16, 1.2, WOOD, sides=6, top=hexc("#c48d63")), offset=(0, 0.1, 0), rot_z=90)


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
    for y in (1.6, 2.8):
        m.box(0, y, 1.18, 0.14, 0.4, 0.05, hexc("#1f1a2e"))          # střílna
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
    rise = 2.05 if opened else 0.0
    for x in (-0.5, -0.17, 0.17, 0.5):
        m.box(x, 0.35 + rise, 0.3, 0.07, 0.8 if opened else 2.05, 0.07, IRON)
    for y in ((2.65,) if opened else (0.6, 1.2, 1.8)):
        m.box(0, y, 0.3, 1.2, 0.07, 0.07, IRON)
    return m


def city_arcade() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 2.82, 0.16, 1.15, CASTLE)
    m.box(0, 0.16, -0.44, 2.74, 1.73, 0.20, CASTLE)
    for x in (-1.12, 0.0, 1.12):
        m.box(x, 0.16, 0.37, 0.34, 1.7, 0.34, CASTLE_TOP)
        m.box(x, 1.78, 0.37, 0.46, 0.16, 0.45, CASTLE_TOP)
    for x in (-0.56, 0.56):
        for side in (-1, 1):
            m.beam((x + side * 0.53, 1.84, 0.37), (x + side * 0.26, 2.14, 0.37), 0.25, CASTLE_TOP)
        m.box(x, 2.06, 0.38, 0.58, 0.28, 0.42, CASTLE)
        m.box(x, 0.45, -0.13, 0.62, 0.10, 0.37, WOOD_DARK)
    m.box(0, 2.28, 0, 2.94, 0.19, 1.28, hexc("#8b564d"), top=hexc("#ab7055"))
    m.box(-0.56, 1.96, 0.65, 0.35, 0.34, 0.04, hexc("#9f573c"))
    m.box(-0.56, 2.03, 0.68, 0.10, 0.16, 0.03, hexc("#edc47a"))
    return m

def mountain_cairn() -> Mesh:
    m = Mesh()
    for y, r, h, color in [(0, 0.88, 0.36, "#696676"), (0.32, 0.64, 0.40, "#827d88"),
                           (0.67, 0.48, 0.42, "#9691a0"), (1.03, 0.3, 0.48, "#a9a5ad")]:
        m.cylinder(0, y, 0, r, h, hexc(color), sides=6, r_top=r * 0.85)
    m.box(0, 1.11, 0.27, 0.12, 0.28, 0.06, hexc("#ffd074"))
    return m


def forge_chimney() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.28, 0.23, 1.28, hexc("#545160"))
    m.box(0, 0.23, 0, 0.98, 1.25, 0.98, hexc("#625360"))
    m.box(0, 1.48, 0, 0.66, 1.46, 0.66, hexc("#584c56"))
    m.box(0, 2.83, 0, 0.82, 0.25, 0.82, hexc("#494551"))
    for z in (-0.53, 0.53):
        m.box(0, 0.33, z, 0.5, 0.55, 0.10, hexc("#372c32"))
        m.box(0, 0.39, z * 1.12, 0.42, 0.19, 0.05, hexc("#ff9a42"))
    return m


def travel_arch(trial: bool = False) -> Mesh:
    m = Mesh()
    stone = hexc("#60577e") if trial else CASTLE
    inlay = hexc("#b49bff") if trial else hexc("#e3be79")
    for x in (-0.93, 0.93):
        m.box(x, 0, 0, 0.47, 0.24, 0.70, stone)
        m.box(x, 0.23, 0, 0.32, 1.65, 0.47, stone, top=CASTLE_TOP)
        m.box(x, 0.83, 0.24, 0.08, 0.53, 0.035, inlay)
        m.beam((x, 1.82, 0), (x * 0.55, 2.24, 0), 0.34, stone)
    m.box(0, 2.09, 0, 1.24, 0.32, 0.44, stone, top=CASTLE_TOP, bottom=True)
    m.box(0, 2.12, 0.23, 0.24, 0.24, 0.06, inlay)
    if trial:
        m.cylinder(0, -0.02, 0, 0.88, 0.06, stone, sides=10, top=inlay)
    return m


def keep() -> Mesh:
    """Hradní věž/citadela 4×4."""
    m = Mesh()
    m.box(0, 0, 0, 3.6, 5.5, 3.6, CASTLE, top=CASTLE_TOP)
    for x in (-1.6, 1.6):
        for z in (-1.6, 1.6):
            m.cylinder(x, 0, z, 0.55, 6.6, CASTLE_TOP, sides=8)
            m.cylinder(x, 6.6, z, 0.6, 1.0, SLATE, sides=8, r_top=0.0)
    m.box(0, 0, 1.81, 0.9, 1.5, 0.05, hexc("#4e3324"))
    for y in (2.5, 4.0):
        for x in (-0.8, 0.8):
            m.box(x, y, 1.81, 0.25, 0.5, 0.05, hexc("#f7c66a"))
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
            m.box(x, y, z + radius, 0.13, 0.48, 0.04, hexc("#4d4136"))
    for x in (-1.0, 1.0):
        m.box(x, 0.88, 2.95, 0.27, 2.25, 0.35, trim)
    m.box(0, 2.58, 2.95, 2.35, 0.45, 0.38, trim)
    m.box(0, 0.85, 2.82, 1.72, 1.8, 0.16, TIMBER)
    for x in (-0.6, -0.3, 0, 0.3, 0.6):
        m.box(x, 0.89, 2.93, 0.05, 1.72, 0.045, IRON)
    return m


def town_church() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 2.8, 3.1, 4.3, CASTLE)
    nave = Mesh().gable_roof(4.3, 2.8, 3.1, 1.5, SHINGLE, steps=7, tiles=10)
    _gable_ends(nave, 4.3, 2.8, 3.1, 1.5, CASTLE)
    m.merge(nave, rot_y=90)
    m.box(0, 0, 1.65, 1.75, 5.8, 1.55, CASTLE_TOP)
    m.cylinder(0, 5.8, 1.65, 1.08, 2.6, SLATE, sides=4, r_top=0.0)
    for side in (-1, 1):
        for z in (-1.5, -0.45, 0.6):
            m.box(side * 1.41, 1.25, z, 0.05, 1.02, 0.33, hexc("#ac8658"))
            m.box(side * 1.46, 1.4, z, 0.11, 0.05, 0.37, CASTLE_TOP)
    door(m, 0, 0, 2.43, 0.95, 2.0, WOOD_DARK, CASTLE_TOP)
    m.box(0, 4.85, 2.44, 0.38, 0.67, 0.08, hexc("#443c3a"))
    return m


def dungeon_wall() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.0, 2.8, 1.0, DUNGEON, top=hexc("#3a3650"))
    for i in range(5):
        m.box(-0.2 + (i % 2) * 0.3, 0.25 + i * 0.5, 0.505, 0.4, 0.2, 0.02, hexc("#5f5a75"))
    if True:
        m.box(0.35, 0.0, 0.45, 0.25, 0.3, 0.12, MOSS)
    return m


def dungeon_pillar() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.9, 0.3, 0.9, DUNGEON)
    m.cylinder(0, 0.3, 0, 0.32, 2.4, hexc("#5f5a75"), sides=8)
    m.box(0, 2.7, 0, 0.9, 0.3, 0.9, DUNGEON)
    m.box(0.2, 0.3, 0.3, 0.2, 0.5, 0.12, MOSS)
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
    m.box(0, 0, 0, 0.9, 0.6, 1.8, hexc("#6d6880"), top=hexc("#8a85a0"))
    m.box(0, 0.6, 0, 0.95, 0.12, 1.85, hexc("#8a85a0"), top=hexc("#a29cb8"))
    m.box(0, 0.72, 0.2, 0.3, 0.05, 0.8, hexc("#6fd0f0"))              # runa
    return m


def rune_stone(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    m.box(0, 0, 0, 0.7, 1.6 + rnd.uniform(0, 0.4), 0.4, hexc("#7d7695"), top=hexc("#9c97ad"))
    rune = hexc(rnd.choice(["#6fd0f0", "#a95bd1", "#9bd45c"]))
    for i in range(3):
        y = 0.4 + i * 0.4
        m.box(0, y, 0.205, 0.32 if i % 2 else 0.12, 0.08, 0.02, rune)
        m.box(0, y, 0.205, 0.08, 0.3, 0.02, rune)
    return m


def waystone() -> Mesh:
    """Kompilační obelisk (fast travel): kamenný hranol se svítící runovou hlavicí."""
    m = Mesh()
    m.box(0, 0, 0, 1.3, 0.25, 1.3, CASTLE, top=CASTLE_TOP)
    m.box(0, 0.25, 0, 1.0, 0.25, 1.0, CASTLE_TOP)
    m.cylinder(0, 0.5, 0, 0.42, 2.5, hexc("#7d7695"), sides=4, r_top=0.26)
    m.cylinder(0, 3.0, 0, 0.26, 0.45, hexc("#6fd0f0"), sides=4, r_top=0.0)
    for y in (1.1, 1.7, 2.3):
        m.box(0, y, 0.33 - (y - 1.1) * 0.05, 0.2, 0.06, 0.02, hexc("#6fd0f0"))
    return m


def altar_self() -> Mesh:
    """Oltář Sebe (DESIGN 3.8): kamenný stupňovitý oltář s otevřenou knihou a dvěma svícny, fialové runy."""
    m = Mesh()
    rune = hexc("#a95bd1")
    m.box(0, 0, 0, 1.8, 0.2, 1.4, CASTLE, top=CASTLE_TOP)
    m.box(0, 0.2, 0, 1.4, 0.2, 1.0, CASTLE_TOP)
    m.box(0, 0.4, 0, 1.0, 0.6, 0.6, hexc("#7d7695"), top=hexc("#9c97ad"))
    m.box(0, 1.0, 0, 1.2, 0.12, 0.75, hexc("#9c97ad"))
    # runy na čelní straně
    for x in (-0.3, 0.0, 0.3):
        m.box(x, 0.55, 0.305, 0.08, 0.3, 0.02, rune)
    m.box(0, 0.7, 0.305, 0.7, 0.05, 0.02, rune)
    # otevřená kniha
    m.box(-0.17, 1.12, 0, 0.32, 0.06, 0.42, hexc("#efe2c0"))
    m.box(0.17, 1.12, 0, 0.32, 0.06, 0.42, hexc("#e4d2a6"))
    m.box(0, 1.1, 0, 0.7, 0.04, 0.46, hexc("#6b2f2a"))
    # svícny se svíčkami
    for x in (-0.5, 0.5):
        m.cylinder(x, 1.12, -0.22, 0.07, 0.12, hexc("#c8a24a"), sides=6)
        m.cylinder(x, 1.24, -0.22, 0.05, 0.22, hexc("#f4f1ea"), sides=6)
        m.cylinder(x, 1.46, -0.22, 0.03, 0.08, hexc("#ffd15c"), sides=4, r_top=0.0)
    # krystal nad oltářem
    m.cylinder(0, 1.5, -0.2, 0.0, 0.08, rune, sides=4, r_top=0.12)
    m.cylinder(0, 1.58, -0.2, 0.12, 0.3, rune, sides=4, r_top=0.0)
    return m


def notice_board() -> Mesh:
    """Nástěnka ve vesnici (DESIGN_ONBOARDING §7): dva sloupky, deska se stříškou a připíchnuté lístky výzev."""
    m = Mesh()
    post = hexc("#5c3b24")
    m.box(-0.62, 0, 0, 0.12, 1.9, 0.12, post)
    m.box(0.62, 0, 0, 0.12, 1.9, 0.12, post)
    m.box(0, 0.7, 0, 1.4, 1.0, 0.08, hexc("#8a5a34"), top=hexc("#9c6a46"))
    m.box(0, 1.72, 0, 1.6, 0.08, 0.36, hexc("#6b2f2a"))
    for (x, y, col) in [(-0.38, 1.25, "#efe2c0"), (0.05, 1.3, "#f4e6c4"), (0.4, 1.15, "#e4d2a6"), (-0.2, 0.85, "#f4f1ea"),
                        (0.3, 0.8, "#efe2c0")]:
        m.box(x, y - 0.18, 0.05, 0.3, 0.32, 0.02, hexc(col))
        m.box(x, y + 0.09, 0.065, 0.04, 0.04, 0.02, hexc("#c2353f"))
    return m


def crystal(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    col = hexc(rnd.choice(["#a95bd1", "#6fd0f0", "#e590e6"]))
    for i in range(5):
        h = rnd.uniform(0.5, 1.3)
        part = Mesh().cylinder(0, -0.35, 0, 0.13, h + 0.35, col, sides=5, r_top=0.0)
        m.merge(part, offset=(rnd.uniform(-0.25, 0.25), 0, rnd.uniform(-0.25, 0.25)),
                rot_x=rnd.uniform(-25, 25), rot_z=rnd.uniform(-25, 25))
    m.blob(0, 0.0, 0, 0.3, hexc("#5f5a75"), seed, squash=0.6)
    return m


def haystack() -> Mesh:
    return Mesh().blob(0, 0.35, 0, 0.6, THATCH, 3, squash=0.75)


def woodpile() -> Mesh:
    m = Mesh()
    for i, (y, z) in enumerate([(0, -0.2), (0, 0.15), (0.3, -0.02)]):
        m.merge(log(), offset=(0, y, z))
    return m


def lantern_post() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.12, 2.2, 0.12, TIMBER)
    m.beam((0, 2.1, 0), (0.45, 2.1, 0), 0.07, TIMBER)
    m.box(0.45, 1.75, 0, 0.2, 0.28, 0.2, IRON)
    m.box(0.45, 1.79, 0, 0.14, 0.2, 0.21, hexc("#ffd15c"))
    return m


def banner(seed: int) -> Mesh:
    rnd = random.Random(seed)
    col = hexc(rnd.choice(["#c2353f", "#3b4f9e"]))
    m = Mesh()
    m.box(0, 0, 0, 0.08, 2.6, 0.08, TIMBER)
    m.box(0.3, 1.6, 0, 0.5, 0.9, 0.03, col)
    m.box(0.3, 1.95, 0, 0.18, 0.18, 0.04, hexc("#e8b23a"))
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
        models[f"market_stall_{i}"] = market_stall(50 + i)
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

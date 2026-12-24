"""Drobné věci, které hráč sbírá nebo hledá v polních úkolech (D-269): papíry, měšce, lahve, masky, nářadí…

Spuštění: py -3.12 tools/art/find_models.py. 1 jednotka = 1 m. Věci jsou asi půlmetrové, aby byly v trávě vidět z kamery.
"""
from __future__ import annotations

import math
import random

from common import out
from event_models import slab, solid
from lowpoly import Mesh, hexc, tone, write_glb

WOOD = hexc("#8a5a3b")
WOOD_DARK = hexc("#5f412a")
IRON = hexc("#4b4e5c")
STEEL = hexc("#9aa3b5")
GOLD = hexc("#d9a53a")
PAPER = hexc("#e2cf9f")
INK = hexc("#5b4632")
RED = hexc("#b8363c")
BLUE = hexc("#3f5f9e")
GREEN = hexc("#55803a")
SACK = hexc("#b28e5c")
ROPE = hexc("#7c623c")
LEATHER = hexc("#7a4632")


def around(n, r, start=0.0):
    """n úhlů a bodů po kružnici."""
    for i in range(n):
        a = start + math.tau * i / n
        yield i, a, math.cos(a) * r, math.sin(a) * r


def page(color=PAPER, lines=4) -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.34, 0.014, 0.46, color, top=tone(color, 1.06))
    for k in range(lines):
        m.box(-0.02 * (k % 2), 0.008, -0.14 + k * 0.085, 0.22 - 0.05 * (k == lines - 1), 0.012, 0.026, INK)
    return m


def papers() -> Mesh:
    """Rozfoukané listy, jeden s pečetí."""
    m = Mesh()
    for i, (x, y, z, turn, lean) in enumerate(((-0.17, 0.02, -0.1, 14, 4), (0.17, 0.045, -0.06, -32, -5), (0.0, 0.085, 0.14, 71, 3))):
        m.merge(page(tone(PAPER, 0.94 + 0.05 * i)), offset=(x, y, z), rot_y=turn, rot_z=lean)
    m.cylinder(0.12, 0.1, 0.17, 0.05, 0.028, RED, sides=7, r_top=0.04)
    return m


def letter() -> Mesh:
    """Dvě obálky s voskovou pečetí opřené o sebe."""
    m = Mesh()

    def envelope(color):
        e = Mesh()
        e.box(0, 0, 0, 0.46, 0.05, 0.3, color, top=tone(color, 1.05))
        for side in (-1, 1):
            e.beam((side * 0.21, 0.045, -0.13), (0, 0.045, 0.02), 0.022, tone(color, 0.72))
        e.cylinder(0, 0.04, 0.02, 0.055, 0.032, RED, sides=8, r_top=0.045)
        return e
    m.merge(envelope(tone(PAPER, 0.9)), offset=(-0.05, 0.0, -0.05), rot_y=12)
    m.merge(envelope(PAPER), offset=(0.08, 0.1, 0.05), rot_y=-28, rot_x=-14)
    return m


def scroll() -> Mesh:
    """Svitky převázané stuhou."""
    m = Mesh()
    for i, (x, y, z, turn) in enumerate(((-0.1, 0.075, 0.0, 6), (0.09, 0.075, 0.03, -9), (0.0, 0.205, 0.01, 2))):
        part = Mesh()
        part.rod((0, 0, -0.27), (0, 0, 0.27), 0.072, tone(PAPER, 0.92 + 0.06 * i), 8)
        part.rod((0, 0, -0.31), (0, 0, 0.31), 0.026, WOOD_DARK, 6)
        part.rod((0, 0, -0.035), (0, 0, 0.035), 0.079, (RED, BLUE, RED)[i], 8)
        m.merge(part, offset=(x, y, z), rot_y=turn)
    return m


def pouch() -> Mesh:
    """Zavázaný pytlík a pár vysypaných zrn."""
    m = Mesh()
    ring = lambda r, y, k=0.0: [(c + k, y, s) for _, _, c, s in around(9, r)]
    m.loft([ring(0.17, 0.0), ring(0.25, 0.12), ring(0.22, 0.26), ring(0.09, 0.37), ring(0.15, 0.46, 0.02)],
           [tone(SACK, 0.86), SACK, tone(SACK, 1.05), tone(SACK, 0.95)])
    m.cylinder(0, 0.35, 0, 0.105, 0.05, ROPE, sides=9)
    m.rod((0.09, 0.37, 0.04), (0.17, 0.27, 0.1), 0.016, ROPE, 5)
    rnd = random.Random(3)
    for _, _, x, z in around(7, 0.33, 0.3):
        k = rnd.uniform(0.85, 1.1)
        m.box(x * k, 0.0, z * k, 0.055, 0.035, 0.04, hexc("#6a4128"))
    return m


def bottle() -> Mesh:
    """Dvě lahve se zátkou a štítkem."""
    m = Mesh()
    for x, z, k, glass in ((-0.12, -0.02, 1.0, hexc("#3f8a6b")), (0.13, 0.05, 0.8, hexc("#b0672c"))):
        m.cylinder(x, 0, z, 0.105 * k, 0.29 * k, glass, sides=8)
        m.cylinder(x, 0.29 * k, z, 0.105 * k, 0.08 * k, tone(glass, 1.1), sides=8, r_top=0.04 * k)
        m.cylinder(x, 0.36 * k, z, 0.042 * k, 0.12 * k, tone(glass, 1.15), sides=8)
        m.cylinder(x, 0.47 * k, z, 0.036 * k, 0.05 * k, SACK, sides=7)
        m.cylinder(x, 0.09 * k, z, 0.11 * k, 0.12 * k, PAPER, sides=8)
    return m


def feather() -> Mesh:
    """Tři pera zapíchnutá do trávy."""
    m = Mesh()
    for turn, lean, k, color in ((0, 22, 1.0, hexc("#e8e2d2")), (140, 30, 0.95, hexc("#8fa7c9")), (75, 16, 0.85, hexc("#d8c08a"))):
        part = Mesh()
        part.rod((0, 0, 0), (0, 0.58, 0), 0.014, tone(PAPER, 0.8), 5, 0.006)
        for side in (-1, 1):
            low = [(side * 0.004, 0.13, -0.01), (side * 0.004, 0.13, 0.01), (side * 0.03, 0.16, 0.0)]
            wide = [(side * 0.004, 0.3, -0.014), (side * 0.004, 0.3, 0.014), (side * 0.1, 0.36, 0.0)]
            tip = [(side * 0.002, 0.6, -0.005), (side * 0.002, 0.6, 0.005), (side * 0.02, 0.63, 0.0)]
            part.loft([low, wide, tip], [color, tone(color, 0.86 if side < 0 else 1.05)])
        m.merge(part, offset=(0, -0.02, 0), rot_z=lean, rot_y=turn, scale=k)
    return m


def cloth() -> Mesh:
    """Složené látky převázané provazem."""
    m = Mesh()
    for i, (color, turn) in enumerate(((BLUE, 4), (RED, -5), (hexc("#d8cdb4"), 3))):
        part = Mesh()
        part.box(0, 0, 0, 0.5 - 0.03 * i, 0.075, 0.36 - 0.02 * i, color, top=tone(color, 1.12))
        part.rod((-0.24 + 0.015 * i, 0.0375, 0.18 - 0.01 * i), (0.24 - 0.015 * i, 0.0375, 0.18 - 0.01 * i), 0.0385, tone(color, 1.08), 7)
        m.merge(part, offset=(0.012 * (i - 1), 0.078 * i, 0), rot_y=turn)
    m.box(0, 0.0, 0, 0.035, 0.245, 0.39, ROPE)
    m.box(0, 0.24, 0, 0.1, 0.035, 0.07, tone(ROPE, 1.15))
    return m


def mask() -> Mesh:
    """Divadelní masky: smích a pláč, se stuhami."""
    m = Mesh()

    def face(color, mood, ribbon):
        f = Mesh()
        shape = [(0.0, -0.24), (0.14, -0.16), (0.2, 0.02), (0.18, 0.18), (0.0, 0.24), (-0.18, 0.18), (-0.2, 0.02), (-0.14, -0.16)]
        solid(f, [(x, y, -0.03) for x, y in shape], [(x * 0.86, y * 0.86, 0.045) for x, y in shape], tone(color, 0.88), caps=color)
        for side in (-1, 1):
            f.box(side * 0.08, 0.035, 0.045, 0.075, 0.045, 0.02, hexc("#2b2430"))
            f.beam((side * 0.12, 0.13, 0.047), (side * 0.04, 0.11 + 0.035 * mood, 0.047), 0.022, tone(color, 0.6))
            f.beam((side * 0.085, -0.1 + 0.035 * mood, 0.047), (0, -0.1 - 0.02 * mood, 0.047), 0.028, hexc("#7c2530"))
            f.sheet([(side * 0.19, 0.06, -0.01), (side * 0.19, 0.0, -0.01), (side * 0.3, -0.16, -0.01), (side * 0.34, -0.1, -0.01)][::side], 0.014, ribbon)
        f.prism([(0.04, -0.05), (0.09, -0.04), (0.045, 0.05)], -0.022, 0.022, tone(color, 1.05))
        return f
    m.merge(face(hexc("#e9d9b0"), 1, RED), offset=(-0.12, 0.25, -0.05), rot_x=-24, rot_y=14)
    m.merge(face(hexc("#9fb4cf"), -1, GOLD), offset=(0.16, 0.2, 0.1), rot_x=-58, rot_y=-22)
    return m


def puppet() -> Mesh:
    """Sedící loutka s vahadlem."""
    m = Mesh()
    skin, coat = hexc("#d9a679"), hexc("#a83a4a")
    m.cylinder(0, 0.06, 0, 0.13, 0.24, coat, sides=8, r_top=0.09)
    m.cylinder(0, 0.29, 0, 0.1, 0.03, GOLD, sides=8)
    m.cylinder(0, 0.32, 0, 0.09, 0.17, skin, sides=8, r_top=0.085)
    m.cylinder(0, 0.48, 0, 0.11, 0.17, BLUE, sides=8, r_top=0.0)
    m.box(0, 0.385, 0.085, 0.03, 0.035, 0.045, tone(skin, 0.85))
    for side in (-1, 1):
        m.box(side * 0.038, 0.425, 0.08, 0.024, 0.028, 0.02, hexc("#2b2430"))
        m.rod((side * 0.06, 0.08, 0.05), (side * 0.12, 0.05, 0.31), 0.042, tone(BLUE, 0.9), 6)
        m.box(side * 0.125, 0.0, 0.33, 0.075, 0.13, 0.075, WOOD_DARK)
        m.rod((side * 0.1, 0.27, 0), (side * 0.2, 0.09, 0.09), 0.034, coat, 6)
        m.box(side * 0.205, 0.045, 0.095, 0.06, 0.065, 0.06, skin)
    m.beam((-0.2, 0.02, -0.24), (0.22, 0.02, -0.18), 0.036, WOOD)
    m.beam((0.0, 0.05, -0.33), (0.02, 0.05, -0.1), 0.036, tone(WOOD, 1.1))
    return m


def tools_() -> Mesh:
    """Kladivo, kleště a hřebíky na kusu kůže."""
    m = Mesh()
    slab(m, [(-0.3, -0.2), (0.28, -0.24), (0.32, 0.18), (-0.04, 0.25), (-0.31, 0.16)], 0.0, 0.025, tone(LEATHER, 0.85), top=LEATHER)
    m.rod((-0.22, 0.055, 0.14), (0.16, 0.055, -0.12), 0.03, WOOD, 6)
    part = Mesh().box(0, 0, 0, 0.12, 0.11, 0.24, IRON, top=STEEL)
    m.merge(part, offset=(0.17, 0.02, -0.125), rot_y=-34)
    for side in (-1, 1):
        m.rod((0.02 + side * 0.055, 0.045, 0.2), (0.09 - side * 0.01, 0.045, 0.03), 0.017, tone(IRON, 1.15), 5)
        m.rod((0.09 - side * 0.01, 0.045, 0.03), (0.13 + side * 0.035, 0.045, -0.04), 0.022, STEEL, 5, 0.012)
    for x, z, a in ((-0.2, -0.06, 0.4), (-0.13, -0.1, 1.2), (-0.21, -0.13, 2.3)):
        m.rod((x, 0.036, z), (x + math.cos(a) * 0.09, 0.036, z + math.sin(a) * 0.09), 0.012, STEEL, 5, 0.004)
    return m


def gear() -> Mesh:
    """Velké a malé ozubené kolo."""
    m = Mesh()

    def wheel(r, teeth, color):
        g = Mesh()
        g.tube(0, 0, 0, r, 0.09, r * 0.36, color, sides=12, inner=tone(color, 0.7), depth=0.09, top=tone(color, 1.12))
        g.cylinder(0, 0.012, 0, r * 0.26, 0.09, tone(color, 0.8), sides=8, top=tone(color, 1.2))
        for i, a, x, z in around(4, 0):
            g.beam((math.cos(a) * r * 0.2, 0.045, math.sin(a) * r * 0.2), (math.cos(a) * r * 0.72, 0.045, math.sin(a) * r * 0.72), 0.05, tone(color, 0.92))
        for i, a, x, z in around(teeth, r + 0.02):
            tooth = Mesh().box(0, 0.008, 0, 0.075, 0.074, 0.07, color, top=tone(color, 1.05))
            g.merge(tooth, offset=(x, 0, z), rot_y=-math.degrees(a))
        return g
    m.merge(wheel(0.25, 10, hexc("#a8762e")), offset=(-0.06, 0.13, -0.04), rot_x=-28, rot_y=18)
    m.merge(wheel(0.14, 8, STEEL), offset=(0.21, 0.02, 0.18), rot_z=8)
    m.box(-0.06, 0.0, -0.17, 0.24, 0.14, 0.12, hexc("#6d7272"))
    return m


def coins() -> Mesh:
    """Sloupky a rozsypané mince."""
    m = Mesh()
    rnd = random.Random(11)
    for x, z, n in ((-0.09, -0.05, 6), (0.08, -0.09, 4), (0.02, 0.1, 3)):
        for k in range(n):
            m.cylinder(x + rnd.uniform(-0.012, 0.012), k * 0.036, z + rnd.uniform(-0.012, 0.012), 0.078, 0.036, tone(GOLD, 0.86 + 0.14 * (k % 2)), sides=9, top=tone(GOLD, 1.12))
    for i, a, x, z in around(6, 0.25, 0.5):
        k = rnd.uniform(0.85, 1.2)
        coin = Mesh().cylinder(0, 0, 0, 0.07, 0.024, GOLD if i % 3 else STEEL, sides=9, top=tone(GOLD if i % 3 else STEEL, 1.15))
        m.merge(coin, offset=(x * k, 0.012, z * k), rot_z=rnd.uniform(-9, 9), rot_y=i * 50)
    return m


def herbs() -> Mesh:
    """Svázaný snopek bylin s květy."""
    m = Mesh()
    rnd = random.Random(21)
    for i, a, x, z in around(9, 0.1):
        end = (x * 2.3 + rnd.uniform(-0.03, 0.03), 0.42 + rnd.uniform(-0.05, 0.07), z * 2.3)
        m.rod((x * 0.7, 0.0, z * 0.7), (x * 0.35, 0.15, z * 0.35), 0.013, tone(GREEN, 0.75), 4)
        m.rod((x * 0.35, 0.15, z * 0.35), end, 0.014, GREEN, 4, 0.007)
        for k in (0.45, 0.72):
            at = [x * 0.35 + (end[0] - x * 0.35) * k, 0.15 + (end[1] - 0.15) * k, z * 0.35 + (end[2] - z * 0.35) * k]
            m.blob(*at, 0.05, tone(GREEN, rnd.uniform(0.9, 1.25)), i * 7 + int(k * 10), 0.6)
        m.blob(*end, 0.042, (hexc("#c9a3e0"), hexc("#f0d264"), hexc("#e7e2f2"))[i % 3], i, 0.85)
    m.cylinder(0, 0.12, 0, 0.055, 0.055, ROPE, sides=8)
    return m


def mushroom() -> Mesh:
    """Trs hub s tečkovanými klobouky."""
    m = Mesh()
    cream, cap = hexc("#e2d5b5"), hexc("#b5502f")
    for x, z, k, tilt in ((-0.08, 0.0, 1.0, 5), (0.15, 0.07, 0.72, -9), (0.03, 0.2, 0.52, 4)):
        part = Mesh()
        part.cylinder(0, 0, 0, 0.065, 0.24, cream, sides=8, r_top=0.048)
        part.cylinder(0, 0.2, 0, 0.15, 0.04, tone(cream, 0.85), sides=9, r_top=0.19)
        part.cylinder(0, 0.24, 0, 0.19, 0.075, cap, sides=9, r_top=0.13)
        part.cylinder(0, 0.315, 0, 0.13, 0.05, tone(cap, 1.12), sides=9, r_top=0.03)
        for i, a, dx, dz in around(5, 0.135, 0.4):
            part.box(dx, 0.29, dz, 0.04, 0.03, 0.04, cream)
        m.merge(part, offset=(x, 0, z), rot_z=tilt, scale=k)
    return m


def food() -> Mesh:
    """Bochník, klín sýra a jablko na prkénku."""
    m = Mesh()
    m.box(0, 0, 0, 0.58, 0.035, 0.36, WOOD, top=tone(WOOD, 1.12))
    crust = hexc("#a8692f")
    ring = lambda x, k: [(x, 0.035 + max(0.0, 0.085 + math.sin(a) * 0.1 * k), math.cos(a) * 0.12 * k - 0.05) for _, a, _, _ in around(8, 1)]
    m.loft([ring(-0.26, 0.5), ring(-0.2, 0.92), ring(0.02, 0.96), ring(0.08, 0.5)], [tone(crust, 0.92), crust, tone(crust, 0.92)])
    for k in range(3):
        m.box(-0.17 + 0.075 * k, 0.2, -0.05, 0.025, 0.026, 0.13, hexc("#e0bb7a"))
    m.prism([(0.1, 0.03), (-0.1, 0.03), (-0.1, 0.13), (0.1, 0.055)][::-1], 0.12, 0.27, hexc("#e3b545"))
    m.blob(0.02, 0.105, 0.115, 0.075, RED, 5)
    m.rod((0.02, 0.165, 0.115), (0.035, 0.215, 0.115), 0.01, WOOD_DARK, 4)
    return m


def book() -> Mesh:
    """Tři zavřené knihy na sobě."""
    m = Mesh()
    for i, (color, turn, w) in enumerate(((LEATHER, 6, 0.46), (BLUE, -11, 0.42), (GREEN, 19, 0.36))):
        part = Mesh()
        part.box(0, 0, 0, w, 0.022, w * 0.74, color)
        part.box(0.012, 0.022, 0, w - 0.045, 0.07, w * 0.74 - 0.035, PAPER)
        part.box(0, 0.092, 0, w, 0.022, w * 0.74, color, top=tone(color, 1.12))
        part.box(-w / 2 + 0.012, 0.0, 0, 0.03, 0.114, w * 0.74, tone(color, 0.85))
        part.box(0.02, 0.107, 0, w * 0.3, 0.014, w * 0.2, GOLD)
        m.merge(part, offset=(0, 0.116 * i, 0), rot_y=turn)
    return m


def key() -> Mesh:
    """Kruh se třemi velkými klíči."""
    m = Mesh()
    ring = [(math.cos(a) * 0.13, 0.035, math.sin(a) * 0.13 - 0.16) for _, a, _, _ in around(12, 1)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.rod(a, b, 0.017, IRON, 5)
    for i, (turn, color) in enumerate(((-34, GOLD), (2, STEEL), (37, tone(IRON, 1.4)))):
        part = Mesh()
        eye = [(math.cos(a) * 0.055, 0, math.sin(a) * 0.055 + 0.04) for _, a, _, _ in around(8, 1)]
        for a, b in zip(eye, eye[1:] + eye[:1]):
            part.rod(a, b, 0.016, color, 5)
        part.rod((0, 0, 0.09), (0, 0, 0.36), 0.018, color, 6)
        for z, w in ((0.29, 0.07), (0.34, 0.09)):
            part.box(w / 2, -0.014, z, w, 0.028, 0.026, color)
        m.merge(part, offset=(math.sin(math.radians(turn)) * 0.1, 0.035 + 0.02 * i, math.cos(math.radians(turn)) * 0.1 - 0.16), rot_y=turn)
    return m


def blade() -> Mesh:
    """Zlomený meč: jílec s půlkou čepele, druhá půlka vedle."""
    m = Mesh()

    def edge(z0, z1, w0, w1):
        part = lambda z, w: [(-w, 0, z), (0, 0.022, z), (w, 0, z), (0, -0.022, z)]
        return [part(z0, w0), part(z1, w1)]
    hilt = Mesh()
    hilt.loft(edge(0.0, 0.26, 0.05, 0.047), STEEL)
    hilt.box(0, -0.028, -0.02, 0.24, 0.056, 0.05, GOLD)
    hilt.rod((0, 0, -0.04), (0, 0, -0.19), 0.024, LEATHER, 6)
    hilt.blob(0, 0, -0.21, 0.04, GOLD, 4)
    m.merge(hilt, offset=(-0.1, 0.055, 0.02), rot_y=24, rot_x=3, scale=1.35)
    tip = Mesh().loft(edge(0.0, 0.2, 0.046, 0.04) + edge(0.2, 0.31, 0.04, 0.003)[1:], [STEEL, tone(STEEL, 1.1)])
    m.merge(tip, offset=(0.17, 0.035, -0.16), rot_y=-38, scale=1.35)
    return m


def helmet() -> Mesh:
    """Přilba s chocholem položená v trávě."""
    m = Mesh()
    ring = lambda r, y, k=1.12: [(c, y, s * k) for _, _, c, s in around(10, r)]
    m.loft([ring(0.19, 0.0), ring(0.2, 0.15), ring(0.18, 0.27), ring(0.09, 0.36)], [tone(STEEL, 0.9), STEEL, tone(STEEL, 1.1)])
    m.box(0, 0.155, 0.19, 0.3, 0.035, 0.09, hexc("#24222c"))
    m.box(0, 0.02, 0.215, 0.035, 0.27, 0.05, GOLD)
    m.cylinder(0, 0.0, 0, 0.215, 0.035, IRON, sides=10)
    crest = [(0.12, 0.33), (0.02, 0.46), (-0.16, 0.44), (-0.27, 0.28), (-0.2, 0.25), (-0.02, 0.33)]
    for (za, ya), (zb, yb) in zip(crest[:3], crest[1:4]):
        m.beam((0, ya, za), (0, yb, zb), 0.075, RED)
    return m


def arrows() -> Mesh:
    """Svazek šípů a jeden zapíchnutý."""
    m = Mesh()

    def arrow(color):
        a = Mesh()
        a.rod((0, 0.05, 0), (0, 0.62, 0), 0.013, WOOD, 5)
        a.cylinder(0, 0, 0, 0.0, 0.075, STEEL, sides=4, r_top=0.032)
        for turn in (0, 90):
            a.merge(Mesh().box(0, 0.5, 0, 0.09, 0.11, 0.012, color), rot_y=turn)
        return a
    m.merge(arrow(RED), offset=(-0.12, -0.03, -0.08), rot_z=12, rot_y=30)
    for i, (x, y) in enumerate(((0.0, 0.05), (0.07, 0.05), (0.035, 0.11))):
        m.merge(arrow(hexc("#e8e2d2") if i % 2 else BLUE), offset=(x + 0.03, y, 0.3), rot_x=-90, rot_y=9 - 5 * i)
    m.box(0.09, 0.015, 0.0, 0.18, 0.15, 0.045, ROPE)
    return m


def cup() -> Mesh:
    """Dva hrnky s kouřícím nápojem na podnose."""
    m = Mesh()
    slab(m, [(c, s * 0.8) for _, _, c, s in around(10, 0.29)], 0.0, 0.03, WOOD_DARK, top=WOOD)
    for x, z, k, glaze in ((-0.11, 0.02, 1.0, hexc("#c9b48c")), (0.13, -0.03, 0.86, hexc("#6f93b8"))):
        part = Mesh()
        part.tube(0, 0, 0, 0.1, 0.19, 0.018, glaze, sides=9, inner=tone(glaze, 0.75), floor=hexc("#4a2a18"), depth=0.045, top=tone(glaze, 1.15))
        for a, b in (((0.09, 0.15, 0), (0.155, 0.14, 0)), ((0.155, 0.145, 0), (0.155, 0.06, 0)), ((0.155, 0.065, 0), (0.09, 0.045, 0))):
            part.rod(a, b, 0.016, glaze, 5)
        m.merge(part, offset=(x, 0.028, z), rot_y=200 if x < 0 else -30, scale=k)
    return m


def quill() -> Mesh:
    """Kalamář s brkem, razítko a popsaný list."""
    m = Mesh()
    m.merge(page(PAPER, 4), offset=(-0.06, 0.012, 0.02), rot_y=-18)
    m.cylinder(0.17, 0, -0.1, 0.095, 0.1, hexc("#33405c"), sides=8, r_top=0.08)
    m.cylinder(0.17, 0.1, -0.1, 0.05, 0.04, tone(hexc("#33405c"), 1.3), sides=8)
    m.rod((0.17, 0.11, -0.1), (0.3, 0.52, -0.16), 0.012, PAPER, 5, 0.005)
    for side in (-1, 1):
        low = [(0.21, 0.24, -0.116 + side * 0.004), (0.215, 0.255, -0.12 + side * 0.004), (0.205, 0.25, -0.118 + side * 0.028)]
        top = [(0.285, 0.48, -0.15 + side * 0.004), (0.295, 0.5, -0.155 + side * 0.004), (0.285, 0.51, -0.152 + side * 0.06)]
        m.loft([low, top], hexc("#e8e2d2"))
    m.cylinder(0.17, 0, 0.16, 0.065, 0.05, RED, sides=8, r_top=0.055)
    m.cylinder(0.17, 0.05, 0.16, 0.028, 0.09, WOOD, sides=7)
    m.blob(0.17, 0.165, 0.16, 0.046, WOOD_DARK, 2)
    return m


def rope() -> Mesh:
    """Smotané lano s hákem."""
    m = Mesh()
    for k, (r, y) in enumerate(((0.23, 0.035), (0.215, 0.1), (0.2, 0.165))):
        ring = [(math.cos(a) * r, y, math.sin(a) * r) for _, a, _, _ in around(12, 1, 0.2 * k)]
        for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
            m.rod(a, b, 0.036, tone(hexc("#a98a58"), 0.9 + 0.12 * (i % 2)), 6)
    m.rod((0.2, 0.17, 0.02), (0.36, 0.04, 0.12), 0.03, hexc("#a98a58"), 6)
    for a, b in (((0.36, 0.045, 0.12), (0.44, 0.045, 0.16)), ((0.44, 0.045, 0.16), (0.46, 0.045, 0.24)), ((0.46, 0.045, 0.24), (0.38, 0.045, 0.27))):
        m.rod(a, b, 0.022, IRON, 5)
    return m


def shards() -> Mesh:
    """Střepy malovaného džbánu."""
    m = Mesh()
    clay = hexc("#b9673f")
    rnd = random.Random(8)
    for i, a, x, z in around(7, 0.2):
        k = rnd.uniform(0.6, 1.25)
        part = Mesh()
        solid(part, [(-0.07, 0, -0.05), (0.08, 0, -0.03), (0.0, 0, 0.08)], [(-0.06, 0.026, -0.045), (0.07, 0.03, -0.025), (0.0, 0.026, 0.07)],
              tone(clay, 0.85), caps=(clay, BLUE, PAPER)[i % 3])
        m.merge(part, offset=(x * k, 0.02, z * k), rot_y=i * 77, rot_x=rnd.uniform(-22, 22), scale=rnd.uniform(0.9, 1.3))
    m.tube(0, 0, 0, 0.12, 0.13, 0.022, clay, sides=9, inner=tone(clay, 0.6), depth=0.1)
    m.box(0.0, 0.05, 0.112, 0.09, 0.035, 0.03, PAPER)
    return m


MODELS = {"papers": papers, "letter": letter, "scroll": scroll, "pouch": pouch, "bottle": bottle, "feather": feather, "cloth": cloth,
          "mask": mask, "puppet": puppet, "tools": tools_, "gear": gear, "coins": coins, "herbs": herbs, "mushroom": mushroom, "food": food,
          "book": book, "key": key, "blade": blade, "helmet": helmet, "arrows": arrows, "cup": cup, "quill": quill, "rope": rope, "shards": shards}


def build_all() -> list[str]:
    for name, builder in MODELS.items():
        write_glb(out(f"models/find_{name}.glb"), builder(), ground=False)
    return [f"models/find_{name}.glb" for name in MODELS]


if __name__ == "__main__":
    for path in build_all():
        print(path)

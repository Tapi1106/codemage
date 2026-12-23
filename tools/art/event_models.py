"""Modely předmětů, které dřív herní skripty skládaly z krabic: zvonice, mostek, ochoz, hnízdo, lucerna…

Spuštění: py -3.12 tools/art/event_models.py. 1 jednotka = 1 m, čelo na +z.
"""
from __future__ import annotations

import math
import random

from common import out
from lowpoly import Mesh, facing, finish, hexc, tone, write_glb

STONE = hexc("#8b879b")
STONE_TOP = hexc("#a9a3bd")
STONE_DARK = hexc("#6d7272")
WOOD = hexc("#8a5a3b")
WOOD_DARK = hexc("#6b4a2b")
TIMBER = hexc("#4e3324")
PLANK = hexc("#8a5f36")
IRON = hexc("#3a3a48")
BRONZE = hexc("#c9902f")
ROOF = hexc("#8a4b3a")


def solid(m: Mesh, a, b, colors, caps=None) -> None:
    """Uzavřené vypuklé těleso mezi dvěma obrysy se stejným počtem bodů; colors = barva nebo barvy bočních stěn."""
    n = len(a)
    side = colors if isinstance(colors, list) else [colors] * n
    caps = caps or tone(side[0], 0.85)
    mid = [sum(p[i] for p in [*a, *b]) / (2 * n) for i in range(3)]
    faces = [(list(a), caps), (list(b), caps)]
    faces += [([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], side[i]) for i in range(n)]
    m.hull([(facing(q, [sum(p[i] for p in q) / len(q) - mid[i] for i in range(3)]), c) for q, c in faces])


def slab(m: Mesh, outline, y0, y1, color, top=None) -> None:
    """Deska s nepravidelným vypuklým půdorysem [(x, z)]."""
    low = [(x, y0, z) for x, z in outline]
    high = [(x, y1, z) for x, z in outline]
    solid(m, low, high, tone(color, 0.85), color)
    # horní podstava světlejší než dno: plocha o vlas výš by blikala, proto ji přebarvíme přímo
    if top:
        for i in range(0, len(m.pos), 3):
            if m.owner[i // 3] == len(m.solids) - 1 and m.nrm[i][1] > 0.99:
                m.col[i] = m.col[i + 1] = m.col[i + 2] = top


# ------------------------------------------------------------------ zvon
def bell_frame() -> Mesh:
    """Zvonice: kamenné patky, sloupy se vzpěrami, trám s ložisky a stříška. Zvon visí v y = 2,5."""
    m = Mesh()
    for side in (-1, 1):
        x = 0.76 * side
        m.box(x, 0, 0, 0.3, 0.18, 0.92, STONE, top=STONE_TOP)
        m.box(x, 0.18, 0, 0.23, 0.07, 0.27, tone(STONE, 0.9), top=STONE_TOP)
        m.box(x, 0.18, 0, 0.17, 2.42, 0.17, WOOD_DARK)
        for front in (-1, 1):
            m.beam((x, 0.15, 0.4 * front), (x, 1.05, 0.05 * front), 0.09, TIMBER)
        m.beam((0.72 * side, 2.12, 0), (0.48 * side, 2.54, 0), 0.085, TIMBER)
        m.box(x, 2.52, 0, 0.2, 0.05, 0.27, IRON)                          # kované objímky
        m.box(0.6 * side, 2.68, 0, 0.1, 0.32, 0.1, TIMBER)               # sloupek krovu
    m.box(0, 2.5, 0, 1.8, 0.2, 0.24, WOOD)
    for front in (-1, 1):                                                 # ložiska osy zvonu
        m.box(0, 2.43, 0.14 * front, 0.11, 0.19, 0.045, IRON)
    m.box(0, 2.96, 0, 1.9, 0.07, 0.08, TIMBER)
    for front in (-1, 1):
        for row in range(3):
            z0, z1 = 0.38 - row * 0.125, 0.38 - (row + 1) * 0.125 - 0.02
            y0, y1 = 2.79 + row * 0.08, 2.79 + (row + 1) * 0.08 + 0.012
            at = lambda x: [(x, y0, z0 * front), (x, y1, z1 * front), (x, y1 + 0.045, z1 * front),
                            (x, y0 + 0.045, z0 * front)]
            solid(m, at(-0.95), at(0.95), tone(ROOF, (1.0, 0.9, 1.06)[row] * (1.0 if front > 0 else 0.85)))
    m.box(0, 3.035, 0, 1.94, 0.05, 0.09, tone(ROOF, 0.75))
    return m


def bell() -> Mesh:
    """Dutý bronzový zvon se srdcem; počátek leží v ose, kolem které se kýve."""
    m = Mesh()
    sides = 8
    profile = [(-0.14, 0.17), (-0.22, 0.255), (-0.52, 0.29), (-0.69, 0.375), (-0.77, 0.45)]
    colors = [tone(BRONZE, 1.12), BRONZE, tone(BRONZE, 0.94), tone(BRONZE, 1.18)]
    wall = 0.045
    for (y1, r1), (y0, r0), color in zip(profile, profile[1:], colors):
        for i in range(sides):
            light = 0.8 + 0.2 * (0.5 + 0.5 * math.cos((i + 0.5) / sides * math.tau - 1.0))
            ring = []
            for k in (i, i + 1):
                c, s = math.cos(k / sides * math.tau), math.sin(k / sides * math.tau)
                ring.append([(c * r0, y0, s * r0), (c * r1, y1, s * r1),
                             (c * (r1 - wall), y1, s * (r1 - wall)), (c * (r0 - wall), y0, s * (r0 - wall))])
            solid(m, ring[0], ring[1],
                  [tone(color, light), tone(color, 0.9), tone(color, 0.5), tone(color, 0.75)])
    m.cylinder(0, -0.175, 0, 0.185, 0.055, tone(BRONZE, 0.92), sides=sides, r_top=0.14, top=tone(BRONZE, 1.1))
    m.box(0, -0.13, 0, 0.17, 0.07, 0.13, tone(BRONZE, 0.85))                  # koruna
    m.box(0, -0.075, 0, 0.09, 0.085, 0.19, IRON)                              # závěs na ose
    m.rod((0, 0, -0.18), (0, 0, 0.18), 0.032, IRON, 6)
    m.rod((0, -0.15, 0), (0, -0.7, 0), 0.022, IRON, 5)                       # srdce
    m.blob(0, -0.72, 0, 0.075, tone(IRON, 1.3), 4)
    return m


# ------------------------------------------------------------------ mostek
def bridge() -> Mesh:
    """Mostek přes dvě políčka: podélné trámy na kůlech, pět prken (šesté chybí) a zábradlí."""
    m = Mesh()
    for x in (-0.36, 0.36):
        m.box(x, -0.19, 0.46, 0.13, 0.16, 2.14, WOOD_DARK)
        for z in (-0.5, 1.42):
            m.cylinder(x, -3.0, z, 0.075, 2.85, TIMBER, sides=6)     # kůly do dna
    for i in (0, 1, 2, 4, 5):
        k = (1.0, 0.92, 1.07, 1.0, 0.95, 1.04)[i]
        m.box(0, -0.03, -0.4 + i * 0.33, 1.1, 0.1, 0.28, tone(PLANK, k), top=tone(PLANK, k * 1.14))
    for z in (-0.49, 0.47, 1.45):
        m.box(0, -0.155, z, 1.3, 0.12, 0.11, TIMBER)                          # příčné prahy pod sloupky
        for x in (-0.6, 0.6):
            m.box(x, -0.04, z, 0.09, 0.57, 0.09, WOOD_DARK)
    for x in (-0.6, 0.6):
        m.box(x, 0.52, 0.48, 0.11, 0.075, 2.13, WOOD, top=tone(WOOD, 1.15))
    return m


def plank() -> Mesh:
    """Prkno, které mostku chybí (počátek uprostřed jako dřív)."""
    m = Mesh()
    m.box(0, -0.05, 0, 1.1, 0.1, 0.28, PLANK, top=tone(PLANK, 1.2))
    for x in (-0.36, 0.36):
        for z in (-0.07, 0.07):
            m.box(x, 0.045, z, 0.035, 0.012, 0.035, IRON)
    return m


# ------------------------------------------------------------------ ochoz
def walkway_platform() -> Mesh:
    """Kamenný ochoz: pilíř sahající hluboko pod hladinu, dlažba a dvě kamenná zábradlí."""
    m = Mesh()
    m.box(0, -3.0, 0, 0.86, 2.9, 0.86, tone(STONE_DARK, 0.85))
    for y in (-0.78, -0.45):
        m.box(0, y, 0, 0.9, 0.07, 0.9, tone(STONE_DARK, 0.95))
    m.box(0, -0.12, 0, 0.96, 0.18, 0.96, STONE_DARK)
    rnd = random.Random(153)
    for x in (-0.232, 0.232):
        for z in (-0.232, 0.232):
            m.box(x, 0.05, z, 0.45, 0.05, 0.45, tone(STONE_DARK, rnd.uniform(1.0, 1.2)))
    for x in (-0.44, 0.44):
        for z in (-0.39, 0.0, 0.39):
            m.box(x, 0.08, z, 0.09, 0.46, 0.1, STONE_DARK)
        m.box(x, 0.53, 0, 0.12, 0.09, 0.93, tone(STONE_DARK, 1.12), top=tone(STONE_DARK, 1.3))
    return m


def lectern() -> Mesh:
    """Pult: patka, sloupek, hlavice a skloněná deska s opěrkou (přední hrana k hráči níž)."""
    m = Mesh()
    m.box(0, 0, 0, 0.34, 0.07, 0.3, WOOD_DARK)
    m.box(0, 0.07, 0, 0.24, 0.05, 0.21, WOOD)
    m.cylinder(0, 0.11, 0, 0.075, 0.5, WOOD_DARK, sides=8, r_top=0.06)
    m.cylinder(0, 0.58, 0, 0.065, 0.1, WOOD, sides=8, r_top=0.13)
    desk = Mesh()
    desk.box(0, -0.022, 0, 0.48, 0.045, 0.36, WOOD)
    desk.box(0, 0.015, 0.172, 0.48, 0.035, 0.03, WOOD_DARK)
    m.merge(desk, offset=(0, 0.69, 0), rot_x=23)
    return m


def book() -> Mesh:
    """Otevřená kniha: desky, dva bloky listů, řádky písma a záložka."""
    m = Mesh()
    leather, page, ink = hexc("#7a3f34"), hexc("#d9c08a"), hexc("#6b5436")
    for side in (-1, 1):
        m.box(side * 0.108, -0.03, 0, 0.212, 0.014, 0.3, leather)
        at = lambda z: [(side * 0.004, -0.018, z), (side * 0.2, -0.018, z), (side * 0.2, 0.012, z),
                        (side * 0.07, 0.028, z), (side * 0.004, 0.008, z)]
        solid(m, at(-0.135), at(0.135), [tone(page, k) for k in (0.7, 0.8, 1.0, 1.08, 0.9)], tone(page, 0.85))
        for k in range(4):
            z = -0.09 + k * 0.058                                 # řádek leží po spádu listu
            line = lambda x, y: [(side * x, y - 0.006, z - 0.005), (side * x, y - 0.006, z + 0.005),
                                 (side * x, y + 0.003, z + 0.005), (side * x, y + 0.003, z - 0.005)]
            end = 0.178 - 0.02 * (k == 3)
            solid(m, line(0.078, 0.027), line(end, 0.028 - (end - 0.07) * 0.123), ink)
    m.box(0, -0.032, 0, 0.035, 0.035, 0.31, tone(leather, 0.8))
    m.box(0.02, -0.022, 0.155, 0.022, 0.012, 0.05, hexc("#c2353f"))
    return m


def rune_bridge() -> Mesh:
    """Kouzelná lávka z runové schránky; hra ji obarví (led / měsíční svit), tady jen odstíny."""
    m = Mesh()
    rnd = random.Random(7)
    white = (1.0, 1.0, 1.0)
    for x in (-0.36, 0.36):
        m.box(x, -0.08, 0, 0.12, 0.09, 1.04, tone(white, 0.62))
    edges = [-0.54, -0.32, -0.11, 0.12, 0.33, 0.54]
    for z0, z1 in zip(edges, edges[1:]):
        j = lambda: rnd.uniform(0.0, 0.035)
        outline = [(-0.47 + j(), z0 + 0.012), (0.02, z0 + 0.01 + j() * 0.3), (0.47 - j(), z0 + 0.012),
                   (0.47 - j(), z1 - 0.012), (-0.47 + j(), z1 - 0.012)]
        slab(m, outline, -0.02, 0.08 - j() * 0.4, tone(white, 0.8), top=tone(white, rnd.uniform(0.9, 1.0)))
    return m


# ------------------------------------------------------------------ světluška
def stump() -> Mesh:
    """Pařez s kořeny a letokruhy."""
    m = Mesh()
    bark, wood = hexc("#4a3a2a"), hexc("#a98355")
    m.cylinder(0, 0, 0, 0.41, 0.46, bark, sides=10, r_top=0.33, top=tone(bark, 1.2))
    for k, (r, color) in enumerate(((0.3, 1.0), (0.23, 0.78), (0.16, 1.06), (0.09, 0.8), (0.035, 1.0))):
        m.cylinder(0.008 * k, 0.45, -0.006 * k, r, 0.018 + 0.007 * k, tone(wood, color * 0.9), sides=10,
                   top=tone(wood, color))
    for k, a in enumerate((0.3, 1.55, 2.75, 3.9, 5.25)):
        c, s = math.cos(a), math.sin(a)
        reach = 0.53 + 0.03 * (k % 2)
        m.rod((c * 0.26, 0.2, s * 0.26), (c * reach, 0.015, s * reach), 0.105, tone(bark, 0.92 + 0.05 * (k % 3)),
              6, 0.035)
    m.rod((-0.29, 0.3, 0.1), (-0.47, 0.44, 0.17), 0.05, bark, 5, 0.035)       # ulomená větev
    return m


def nest() -> Mesh:
    """Hnízdo z propletených větviček na slaměném loži."""
    m = Mesh()
    rnd = random.Random(152)
    straw, twig = hexc("#8a7448"), hexc("#6b5a3a")
    m.cylinder(0, 0, 0, 0.34, 0.075, tone(twig, 0.8), sides=10, r_top=0.3, top=straw)
    for layer, (y, r) in enumerate(((0.085, 0.31), (0.12, 0.34), (0.165, 0.32))):
        for i in range(8):
            a = math.tau * (i + 0.33 * layer) / 8
            b = a + rnd.uniform(1.0, 1.3)
            ra, rb = r + rnd.uniform(-0.04, 0.03), r + rnd.uniform(-0.02, 0.05)
            m.rod((math.cos(a) * ra, y + rnd.uniform(-0.015, 0.0), math.sin(a) * ra),
                  (math.cos(b) * rb, y + rnd.uniform(0.0, 0.045), math.sin(b) * rb),
                  0.026, tone(twig, rnd.uniform(0.85, 1.25)), 4, 0.014)
    return m


# ------------------------------------------------------------------ kameny u bran
def crystal_socket() -> Mesh:
    """Kamenné lůžko štítového krystalu."""
    m = Mesh()
    stone = hexc("#6a6279")
    m.cylinder(0, 0, 0, 0.42, 0.075, tone(stone, 0.9), sides=8, r_top=0.4, top=tone(stone, 1.1))
    m.cylinder(0, 0.07, 0, 0.36, 0.1, stone, sides=8, r_top=0.32, top=tone(stone, 1.25))
    for k in range(4):
        a = math.tau * (k + 0.5) / 4
        c, s = math.cos(a), math.sin(a)
        m.rod((c * 0.35, 0.06, s * 0.35), (c * 0.27, 0.27, s * 0.27), 0.07, tone(stone, 1.05), 5, 0.025)
    return m


def forge_blocks() -> Mesh:
    """Dvě zděné pícky výhně před komínem: plné jádro, kvádry na maltu, klenuté ústí se žhavým uhlím, kovaná deska."""
    m = Mesh()
    stone = hexc("#5a4a47")
    for x in (-0.56, 0.56):
        m.box(x, 0, 0.9, 0.27, 0.17, 0.8, tone(stone, 0.85))
        m.box(x, 0.16, 0.9, 0.215, 0.36, 0.73, tone(stone, 0.62))       # jádro s maltou, spáry nejsou skrz
        for side in (-1, 1):                                            # ústí na obou dlouhých bocích
            face = x + side * 0.122
            m.box(face, 0.17, 0.9, 0.018, 0.2, 0.3, hexc("#1c1416"))
            m.box(face, 0.17, 0.9, 0.03, 0.055, 0.27, hexc("#d9772f"), top=hexc("#ffc25a"))
            for dz in (-0.085, 0.0, 0.085):
                m.box(face, 0.2, 0.9 + dz, 0.034, 0.05, 0.05, hexc("#ffb040" if dz else "#e8562a"))
            for dz in (-0.175, 0.175):
                m.box(face, 0.17, 0.9 + dz, 0.045, 0.2, 0.05, tone(stone, 1.3))
            m.beam((face, 0.36, 0.7), (face, 0.42, 0.9), 0.05, tone(stone, 1.3))
            m.beam((face, 0.42, 0.9), (face, 0.36, 1.1), 0.05, tone(stone, 1.2))
        for z, k in ((0.705, 1.0), (1.095, 1.13)):
            m.box(x, 0.16, z, 0.25, 0.19, 0.375, tone(stone, k))
        for z, k in ((0.62, 1.08), (0.9, 0.95), (1.17, 1.05)):
            m.box(x, 0.34, z, 0.24, 0.18, 0.25 if k == 0.95 else 0.23, tone(stone, k))
        m.box(x, 0.51, 0.9, 0.28, 0.065, 0.8, IRON, top=tone(IRON, 1.3))
        for z in (0.58, 1.22):
            m.box(x, 0.57, z, 0.07, 0.03, 0.07, tone(IRON, 1.5))
    return m


def crane() -> Mesh:
    """Jeřáb s břemenem, rameno k +x; sloup stojí v počátku."""
    m = Mesh()
    wood, rope, bale = hexc("#694530"), hexc("#b79a68"), hexc("#ab794b")
    m.box(0, 0, 0, 0.62, 0.14, 0.62, STONE, top=STONE_TOP)
    m.box(0, 0.14, 0, 0.45, 0.12, 0.45, tone(STONE, 0.9), top=STONE_TOP)
    m.box(0, 0.26, 0, 0.26, 3.04, 0.26, wood)
    m.box(0, 3.3, 0, 0.32, 0.06, 0.32, TIMBER)
    m.box(0.45, 2.93, 0, 1.6, 0.21, 0.2, tone(wood, 1.1))
    m.beam((0.05, 2.25, 0), (0.7, 2.98, 0), 0.13, TIMBER)
    m.box(-0.3, 2.7, 0, 0.24, 0.26, 0.28, STONE_DARK)                     # protizávaží
    for z in (-0.085, 0.085):                                            # kladka
        m.box(1.05, 2.76, z, 0.13, 0.2, 0.035, IRON)
    m.rod((1.05, 2.82, -0.06), (1.05, 2.82, 0.06), 0.12, hexc("#67534d"), 8)
    m.rod((1.05, 2.8, 0), (1.05, 2.3, 0), 0.024, rope, 5)
    m.box(1.05, 2.25, 0, 0.07, 0.09, 0.07, IRON)                         # hák
    for x in (-0.18, 0.18):
        for z in (-0.15, 0.15):
            m.rod((1.05, 2.29, 0), (1.05 + x, 2.13, z), 0.015, rope, 4)
    m.box(1.05, 1.77, 0, 0.43, 0.39, 0.37, bale, top=tone(bale, 1.15))
    m.box(1.05, 1.86, 0, 0.46, 0.075, 0.4, hexc("#4e3630"))
    for z in (-0.17, 0.17):                                              # naviják s klikou
        m.box(0.17, 0.95, z, 0.15, 0.18, 0.05, TIMBER)
    m.rod((0.19, 1.04, -0.2), (0.19, 1.04, 0.2), 0.075, rope, 8)
    m.rod((0.19, 1.04, 0.19), (0.19, 1.04, 0.25), 0.025, IRON, 5)
    m.box(0.19, 0.9, 0.245, 0.035, 0.16, 0.025, IRON)
    m.rod((0.17, 1.08, 0.0), (0.17, 2.9, 0.0), 0.016, rope, 4)
    return m


def cargo() -> Mesh:
    """Dvě bedny pod jeřábem (místa jako dřív: x = -0,62 a 0,38, z = 1,25)."""
    m = Mesh()
    wood = hexc("#8c684e")
    for x, turn in ((-0.62, 7), (0.38, -5)):
        box = Mesh()
        box.box(0, 0.02, 0, 0.45, 0.5, 0.44, tone(wood, 0.82))
        for dx in (-0.225, 0.225):
            for dz in (-0.22, 0.22):
                box.box(dx, 0, dz, 0.07, 0.54, 0.07, tone(wood, 0.68))
        for y in (0.04, 0.45):
            box.box(0, y, 0, 0.49, 0.08, 0.48, wood)
        for k, dx in enumerate((-0.15, 0.0, 0.15)):
            box.box(dx, 0.5, 0, 0.14, 0.06, 0.44, tone(wood, 1.05 + 0.08 * (k % 2)))
        m.merge(box, offset=(x, 0, 1.25), rot_y=turn)
    return m


def court_steps() -> Mesh:
    """Tři schody ke dvoru s bočními zídkami."""
    m = Mesh()
    stone, cheek = hexc("#c3b9ab"), hexc("#978b83")
    for step in range(3):
        z, w, h = 0.9 - step * 0.23, 2.2 - step * 0.2, 0.2 + step * 0.2
        m.box(0, 0, z, w - 0.06, h - 0.05, 0.3, tone(stone, 0.82))
        m.box(0, h - 0.06, z + 0.01, w, 0.06, 0.33, stone, top=tone(stone, 1.08))
        for x in (-0.45, 0.45):
            m.box(x, h - 0.007, z + 0.04, 0.025, 0.014, 0.27, hexc("#827975"))
    for x in (-1.02, 1.02):
        m.box(x, 0, 0.49, 0.23, 0.68, 0.84, cheek)
        m.box(x, 0.67, 0.49, 0.28, 0.09, 0.9, tone(cheek, 1.14), top=tone(cheek, 1.28))
    return m


def lantern() -> Mesh:
    """Lucerna na kůlu; počátek na zemi, světlo ve výšce 1,35."""
    m = Mesh()
    wood, glass = hexc("#47352b"), hexc("#e5aa54")
    m.cylinder(0, 0, 0, 0.14, 0.09, STONE_DARK, sides=7, r_top=0.11, top=STONE)
    m.cylinder(0, 0.05, 0, 0.07, 1.16, wood, sides=6, r_top=0.055)
    m.cylinder(0, 1.17, 0, 0.055, 0.06, IRON, sides=6, r_top=0.11)
    m.box(0, 1.22, 0, 0.21, 0.035, 0.21, IRON)
    m.box(0, 1.25, 0, 0.15, 0.21, 0.15, glass, shade=0.92)
    for x in (-0.082, 0.082):
        for z in (-0.082, 0.082):
            m.box(x, 1.25, z, 0.026, 0.21, 0.026, IRON)
    m.box(0, 1.455, 0, 0.23, 0.03, 0.23, IRON)
    m.cylinder(0, 1.48, 0, 0.19, 0.1, wood, sides=4, r_top=0.03)
    m.blob(0, 1.6, 0, 0.032, IRON, 2)
    return m


def hall() -> Mesh:
    """Kamenná síň souboje 13 × 14 m: dlažba z desek, obvodová zeď s krycími kameny a čtyři pilíře s ohništi.

    Podlaha je ve výšce 0. Kolize staví adventure_fight.gd ze stejných rozměrů."""
    rnd = random.Random(52)
    m = Mesh()
    floor, wall, gold = hexc("#6f6478"), hexc("#968da3"), hexc("#bb9b64")
    m.box(0, -0.55, 0, 13.0, 0.52, 14.0, tone(floor, 0.62), bottom=True)
    for i in range(9):                                              # dlažba na vazbu
        z = -6.6 + (i + 0.5) * 13.2 / 9
        x, k = -6.2, 0
        while x < 6.2 - 0.01:
            w = min(0.8 if i % 2 and k == 0 else rnd.choice((1.4, 1.6, 1.75)), 6.2 - x)
            if 6.2 - x - w < 0.6:
                w = 6.2 - x
            m.box(x + w / 2, -0.1, z, w - 0.05, 0.1, 13.2 / 9 - 0.05, tone(floor, rnd.choice((0.9, 0.97, 1.04, 1.12))))
            x, k = x + w, k + 1
    for yaw, length, off in ((0, 13.0, -6.8), (180, 13.0, -6.8), (90, 14.0, -6.4), (-90, 14.0, -6.4)):
        part = Mesh()
        part.box(0, -0.4, 0, length, 1.85, 0.36, wall)
        part.box(0, -0.4, 0, length, 0.58, 0.46, tone(wall, 0.78), top=wall)
        for row in range(3):                                        # líc i rub z kvádrů
            y = 0.2 + row * 0.42
            for side in (-1, 1):
                for _ in range(7):
                    w = rnd.uniform(0.6, 1.1)
                    part.box(rnd.uniform(-length / 2 + 0.7, length / 2 - 0.7), y, side * 0.18, w, 0.36, 0.07, tone(wall, rnd.choice((0.88, 0.94, 1.07))))
        n = 11
        for k in range(n):                                          # krycí kameny
            part.box(length * ((k + 0.5) / n - 0.5), 1.45, 0, length / n - 0.03, 0.12, 0.5, tone(wall, rnd.choice((1.1, 1.18, 1.24))))
        a = math.radians(yaw)
        m.merge(part, offset=(math.sin(a) * off, 0, math.cos(a) * off), rot_y=yaw)
    for x in (-5.4, 5.4):
        for z in (-5.5, 5.3):                                       # pilíř ze čtyř bubnů, hlavice a mísa s ohněm
            m.box(x, 0, z, 0.86, 0.2, 0.86, tone(wall, 0.8))
            for k in range(4):
                m.box(x, 0.2 + k * 0.4, z, 0.6 + 0.04 * (k % 2), 0.38, 0.6 + 0.04 * (k % 2), tone(wall, (0.9, 1.0, 0.94, 1.04)[k]))
                m.box(x, 0.56 + k * 0.4, z, 0.54, 0.06, 0.54, tone(wall, 0.7))
            m.box(x, 1.8, z, 0.7, 0.1, 0.7, tone(wall, 1.1))
            m.box(x, 1.9, z, 0.83, 0.15, 0.83, gold)
            m.cylinder(x, 2.05, z, 0.16, 0.08, IRON, sides=8)
            m.cylinder(x, 2.13, z, 0.2, 0.16, IRON, sides=8, r_top=0.32)
            m.cylinder(x, 2.22, z, 0.26, 0.09, hexc("#e2632a"), sides=8, r_top=0.2)
            for k in range(3):
                a = k * 2.1
                m.cylinder(x + math.cos(a) * 0.09, 2.26, z + math.sin(a) * 0.09, 0.09, 0.3 - 0.05 * k, hexc(("#ffb347", "#ff8a3a", "#ffd86b")[k]), sides=5, r_top=0.0)
    return m


GROUNDED = {"event_belfry": bell_frame, "event_stump": stump, "event_nest": nest,
            "event_crystal_socket": crystal_socket, "event_forge_blocks": forge_blocks, "event_crane": crane,
            "event_cargo": cargo, "event_court_steps": court_steps, "event_lantern": lantern}
# Visí, kýve se nebo leží na jiném modelu: základ pod zemí nemají a spodek je vidět.
FREE = {"event_hall": hall, "event_bell": bell, "event_bridge": bridge, "event_plank": plank, "event_walkway_platform": walkway_platform,
        "event_book": book, "event_rune_bridge": rune_bridge}


def build_all() -> list[str]:
    for name, builder in GROUNDED.items():
        finish(out(f"models/{name}.glb"), name, builder())
    for name, builder in FREE.items():
        write_glb(out(f"models/{name}.glb"), builder(), ground=False)
    write_glb(out("models/event_lectern.glb"), lectern())          # stojí na ochozu, dno není vidět
    return [f"models/{n}.glb" for n in [*GROUNDED, *FREE, "event_lectern"]]


if __name__ == "__main__":
    for path in build_all():
        print(path)

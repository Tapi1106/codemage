"""Lodě (D-261): trup z příčných řezů, překládaná prkna, kýl, vazy, žebra, lavičky, plachty a lana.

Výška 0 je hladina, příď míří k +Z. Podlaha i paluba leží nad hladinou, takže uvnitř není vidět říční voda.
Předlohy: norský faering (veslice), bremenská koga z roku 1380 (kupecká loď), říční prámy s plochým dnem.
"""
from __future__ import annotations

import math
import random

from common import out
from lowpoly import Mesh, facing, finish, hexc, tone
from models import barrel, crate_m

OAK = hexc("#8d6240")
OAK_LIGHT = hexc("#b0855a")
OAK_DARK = hexc("#5b3d29")
TAR = hexc("#3b2a20")            # dehtované dřevo u hladiny
IRON = hexc("#3a3a48")
ROPE = hexc("#b79a68")
SAILCLOTH = hexc("#e9dfc6")
SACKCLOTH = hexc("#ac906a")
STONE = hexc("#817d89")
PENNANT = hexc("#a13936")


class Hull:
    """Plynulý trup. s = −1 záď … +1 příď, t = 0 kýl … 1 okraj."""

    def __init__(self, length, beam, draft, side, bow=0.4, stern=0.3, rake=0.22, fine=2.1, flat=0.0, skin=0.035,
                 stern_width=0.0, bow_width=0.0, rocker=0.0) -> None:
        self.length, self.beam, self.draft, self.side = length, beam, draft, side
        self.bow, self.stern, self.rake, self.fine, self.flat, self.skin = bow, stern, rake, fine, flat, skin
        self.stern_width = stern_width                             # 0 = špičatá záď, 0,5 = zrcadlo přes půl šířky
        self.bow_width, self.rocker = bow_width, rocker

    def half(self, s: float) -> float:
        base = max(0.0, 1 - abs(s) ** self.fine)
        end_width = self.bow_width if s >= 0 else self.stern_width
        return self.beam / 2 * (base + (1 - base) * end_width)

    def rail(self, s: float) -> float:
        """Výška okraje nad hladinou."""
        return self.side + (self.bow if s > 0 else self.stern) * abs(s) ** 2.4

    def point(self, s: float, t: float, off=0.0, side=1) -> tuple[float, float, float]:
        """Bod boku; off = posun ven (−) dovnitř podél normály, side = −1 levý bok."""
        x, y, z = self._raw(s, t)
        if off:
            n = self.normal(s, t)
            x, y, z = x + n[0] * off, y + n[1] * off, z + n[2] * off
        return (max(x, 0.0) * side, y, z)

    def _raw(self, s, t):
        full = self.flat + (1 - self.flat) * math.sin(math.pi / 2 * min(t, 1.0)) ** 0.8 if t > 0 else self.flat
        low = -self.draft + self.rocker * abs(s) ** 6
        y = low + (self.rail(s) - low) * t
        z = s * self.length / 2 * (1 - self.rake * (1 - t) * abs(s) ** 3)
        wide = self.flat + (1 - self.flat) * t if self.rocker else full
        return self.half(s) * wide, y, z

    def normal(self, s, t) -> tuple[float, float, float]:
        s, t = max(-0.985, min(0.985, s)), max(0.03, min(0.99, t))
        a, b = self._raw(s - 0.01, t), self._raw(s + 0.01, t)
        c, d = self._raw(s, t - 0.01), self._raw(s, t + 0.01)
        u, v = [b[i] - a[i] for i in range(3)], [d[i] - c[i] for i in range(3)]
        n = (v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0])
        ln = math.sqrt(sum(q * q for q in n)) or 1.0
        n = tuple(q / ln for q in n)
        return n if n[0] >= 0 else tuple(-q for q in n)

    def level(self, s, y) -> float:
        """t, ve kterém bok na řezu s dosáhne výšky y."""
        low = -self.draft + self.rocker * abs(s) ** 6
        return max(0.0, min(1.0, (y - low) / (self.rail(s) - low)))

    def inner(self, s, y) -> float:
        """Vnitřní polovina šířky ve výšce y."""
        return max(0.0, self.point(s, self.level(s, y))[0] - self.skin)


def rail(m: Mesh, h: Hull, color=OAK_DARK, stations=14, width=0.05, height=0.06) -> None:
    """Okrajník po obou bocích."""
    ss = [math.sin(math.pi / 2 * (2 * j / stations - 1)) for j in range(stations + 1)]
    for side in (1, -1):
        rings = []
        for s in ss:
            x, y, z = h.point(s, 1.0)
            n = h.normal(s, 1.0)
            ln = math.hypot(n[0], n[2]) or 1.0
            nx, nz = n[0] / ln, n[2] / ln
            o, i = width * 0.6, -h.skin - width * 0.4
            rings.append([(max(x + nx * o, 0) * side, y - height * 0.4, z + nz * o), (max(x + nx * o, 0) * side, y + height * 0.6, z + nz * o),
                          (max(x + nx * i, 0) * side, y + height * 0.6, z + nz * i), (max(x + nx * i, 0) * side, y - height * 0.4, z + nz * i)])
        m.loft(rings, color)


def stem(m: Mesh, h: Hull, end=1, color=OAK_DARK, width=0.08, depth=0.09, head=0.14) -> None:
    """Vaz na přídi (end = 1) nebo zádi (−1) od kýlu nad okraj."""
    line = [h.point(end, t)[1:] for t in (0.0, 0.18, 0.4, 0.65, 0.85, 1.0)]
    dy, dz = line[-1][0] - line[-2][0], line[-1][1] - line[-2][1]
    ln = math.hypot(dy, dz)
    line.append((line[-1][0] + dy / ln * head, line[-1][1] + dz / ln * head * 0.6))
    rings = []
    for k, (y, z) in enumerate(line):
        a, b = line[max(k - 1, 0)], line[min(k + 1, len(line) - 1)]
        ty, tz = b[0] - a[0], b[1] - a[1]
        tl = math.hypot(ty, tz)
        oy, oz = -tz / tl * end, ty / tl * end                     # směr ven z lodi
        w = width / 2
        outer_y = y + oy * depth * 0.6
        outer_y = max(-h.draft, outer_y)
        rings.append([(-w, y - oy * depth * 0.7, z - oz * depth * 0.7), (w, y - oy * depth * 0.7, z - oz * depth * 0.7),
                      (w * 0.7, outer_y, z + oz * depth * 0.6), (-w * 0.7, outer_y, z + oz * depth * 0.6)])
    m.loft(rings, color)


def keel(m: Mesh, h: Hull, color=TAR, width=0.08, depth=0.1) -> None:
    a, b = h.point(-1, 0)[2], h.point(1, 0)[2]
    m.box(0, -h.draft - depth * 0.7, (a + b) / 2, width, depth, b - a + 0.04, color)


def ribs(m: Mesh, h: Hull, places, floor, color=OAK_DARK, width=0.06, depth=0.045) -> None:
    """Vnitřní žebra od podlahy k okraji."""
    for s in places:
        for side in (1, -1):
            start = h.level(s, floor - 0.03)
            rings = []
            for k in range(5):
                t = start + (0.99 - start) * k / 4
                a, b = h.point(s, t, -h.skin + 0.012, side), h.point(s, t, -h.skin - depth, side)
                rings.append([(a[0], a[1], a[2] - width / 2), (a[0], a[1], a[2] + width / 2), (b[0], b[1], b[2] + width / 2), (b[0], b[1], b[2] - width / 2)])
            m.loft(rings, color)


def floor(m: Mesh, h: Hull, y, color=OAK_LIGHT, planks=5, stations=12) -> None:
    """Podlaha přes celou šířku (zakryje hladinu) a na ní podélná prkna."""
    deck(m, h, y, color, planks, sections(stations))


def thwart(m: Mesh, h: Hull, s, y, depth=0.22, color=OAK_LIGHT) -> None:
    """Lavička od boku k boku."""
    z = h.point(s, h.level(s, y))[2]
    x = min(h.inner(s + d, y) for d in (-0.04, 0.04)) + 0.015
    m.box(0, y, z, x * 2, 0.045, depth, color)


def oar(m: Mesh, a, b, color=OAK_LIGHT) -> None:
    """Veslo: držadlo v a, list u b."""
    d = [b[i] - a[i] for i in range(3)]
    ln = math.sqrt(sum(q * q for q in d))
    d = [q / ln for q in d]
    neck = [b[i] - d[i] * 0.62 for i in range(3)]
    m.rod(a, neck, 0.024, color, sides=6)
    side = (d[2], 0.0, -d[0])
    rings = []
    for f, w in ((0.0, 0.03), (0.2, 0.07), (0.6, 0.08), (0.62, 0.075)):
        p = [neck[i] + d[i] * f for i in range(3)]
        rings.append([(p[0] + side[0] * w, p[1] + v, p[2] + side[2] * w) if u else (p[0] - side[0] * w, p[1] + v, p[2] - side[2] * w)
                      for u, v in ((0, -0.012), (1, -0.012), (1, 0.012), (0, 0.012))])
    m.loft(rings, tone(color, 0.92))


def coil(m: Mesh, x, y, z, r=0.13, turns=3, color=ROPE) -> None:
    """Stočené lano."""
    for k in range(turns):
        m.tube(x, y + k * 0.035, z, r - 0.008 * k, 0.04, 0.045, tone(color, 1.0 - 0.07 * (k % 2)), sides=8, floor=tone(color, 0.5), depth=0.03)


def bucket(m: Mesh, x, y, z, r=0.1, h=0.17) -> None:
    m.tube(x, y, z, r, h, 0.018, OAK, sides=8, floor=tone(OAK_DARK, 0.7), depth=h - 0.03)
    m.tube(x, y + h * 0.62, z, r + 0.006, 0.025, 0.012, IRON, sides=8)


def rowboat(seed=0, stowed=True) -> Mesh:
    """Veslice 4,6 m: překládaná prkna, tři lavičky, vidlice a vesla uložená uvnitř.

    0 = špičatá na obou koncích, 1 = rybářská s useknutou zádí, vrší a kamennou kotvou, 2 = štíhlá se zdviženou
    přídí, okovem na přídi a nákladem pytlů."""
    rnd = random.Random(seed)
    wood = [OAK, hexc("#7b6a55"), hexc("#94663c")][seed % 3]
    kind = seed % 3
    h = [Hull(4.6, 1.5, 0.26, 0.44, bow=0.42, stern=0.3, flat=0.22, stern_width=0.03, bow_width=0.03),
         Hull(4.6, 1.56, 0.26, 0.44, bow=0.3, stern=0.12, flat=0.34, stern_width=0.46, bow_width=0.03),
         Hull(4.6, 1.42, 0.26, 0.44, bow=0.62, stern=0.46, rake=0.27, flat=0.2, stern_width=0.03, bow_width=0.03)][kind]
    m = Mesh()
    planking(m, h, strakes=(5, 4, 6)[kind], stations=14, color=wood, seed=seed)
    keel(m, h)
    stem(m, h, 1, head=(0.14, 0.1, 0.24)[kind])
    if kind == 1:                                                  # zrcadlo: lišta, svislý trám a kruh na lano
        x, y, z = h.point(-1, 1.0)
        m.box(0, y - 0.02, z - 0.01, 2 * x + 0.06, 0.07, 0.09, OAK_DARK)
        low = h.point(-1, 0.05)
        m.beam((0, low[1], low[2]), (0, y, z), 0.07, OAK_DARK)
        m.tube(0, y + 0.05, z, 0.055, 0.022, 0.018, IRON, sides=8)
    else:
        stem(m, h, -1, head=(0.14, 0.1, 0.2)[kind])
    rail(m, h, color=tone(wood, 0.62))
    y = 0.09
    ribs(m, h, (-0.72, -0.44, -0.16, 0.14, 0.42, 0.7), y)
    floor(m, h, y)
    for s in (-0.5, -0.02, 0.46):
        thwart(m, h, s, 0.31)
        z = h.point(s, 0.9)[2]
        m.box(0, y, z, 0.07, 0.23, 0.05, OAK_DARK)                 # podpěra lavičky
    for s in (-0.2, 0.28):                                         # vidlice: dvojice kolíků na okrajníku
        for side in (1, -1):
            x, top, z = h.point(s, 1.0, 0.0, side)
            m.box(x - 0.01 * side, top + 0.02, z, 0.06, 0.03, 0.24, OAK_DARK)
            for dz in (-0.055, 0.055):
                m.rod((x - 0.01 * side, top + 0.04, z + dz), (x + 0.005 * side, top + 0.15, z + dz), 0.014, OAK_LIGHT, sides=5)
    for side in (1, -1) if stowed else ():                         # vesla leží na lavičkách (jinak s nimi někdo vesluje)
        oar(m, (0.2 * side, 0.385, -1.05), (0.33 * side, 0.395, 1.55))
    coil(m, 0.0, y + 0.02, 1.35, r=0.14)
    if kind != 1:
        bucket(m, -0.2, y + 0.02, -1.35)
    if kind == 1:                                                  # kámen na laně místo kotvy, proutěná vrš s hrdlem
        m.blob(0.28, y + 0.1, -1.5, 0.13, hexc("#8f8a99"), seed, squash=0.8)
        for k in range(5):
            z0, r = -1.78 + 0.15 * k, 0.13 - 0.012 * k
            m.rod((-0.2, y + 0.15, z0), (-0.2, y + 0.15, z0 + 0.025), r + 0.012, OAK_DARK, sides=8)
        m.rod((-0.2, y + 0.15, -1.8), (-0.2, y + 0.15, -1.1), 0.13, tone(ROPE, 0.86), sides=8, r_end=0.055)
        m.rod((-0.2, y + 0.15, -1.1), (-0.2, y + 0.15, -1.04), 0.05, ROPE, sides=8, r_end=0.075)
    if kind == 2:                                                  # náklad mezi lavičkami a okovaná příď
        sack(m, -0.02, y + 0.02, -0.62, 0.72, 25, 4)
        sack(m, 0.02, y + 0.02, 0.5, 0.66, 200, 7)
        for t in (0.55, 0.8):
            x, py, pz = h.point(1, t)
            m.box(0, py - 0.03, pz - 0.02, 0.105, 0.06, 0.15, IRON)
    m.rod((0, h.rail(1) - 0.05, h.length / 2 - 0.1), (0.0, y + 0.1, 1.35), 0.014, ROPE, sides=5)
    return m


def sections(count):
    """Řezy jsou hustší u vazů, kde se trup nejrychleji zužuje."""
    return [math.sin(math.pi / 2 * (2 * j / count - 1)) for j in range(count + 1)]


def planking(m: Mesh, h: Hull, strakes=5, stations=14, color=OAK, seed=0, lap=0.032) -> None:
    """Uzavřená obšívka včetně dna, vnitřního líce a čel: horní prkno se vždy překládá přes dolní."""
    rng = random.Random(seed)
    ss = sections(stations)
    ts = [i / strakes for i in range(strakes + 1)]

    def ring(t, inside=False, lip=0.0):
        points = []
        for s in ss:
            x, y, z = h.point(s, t)
            if inside:
                x, y, z = x - min(h.skin, x * 0.53), y + h.skin * (1 - t), z - s * h.skin
            else:
                x += lip * (1 - abs(s) ** 8)
            points.append((x, y, z))
        return points

    def port(p):
        return (-p[0], p[1], p[2])

    def paint(q, col, wet):
        start = len(m.pos)
        m.poly(q, col)
        if wet:
            for k in range(start, len(m.pos)):
                dry = max(0.0, min(1.0, (m.pos[k][1] + 0.18) / 0.35))
                m.col[k] = tuple(a + (b - a) * dry for a, b in zip(TAR, col))

    def panel(q, normal, col, wet=False):
        paint(facing(q, normal), col, wet)

    def sides(a, b, reverse, colors, wet=False):
        for i, col in enumerate(colors):
            q = [a[i], a[i + 1], b[i + 1], b[i]]
            if reverse:
                q = [q[0], q[3], q[2], q[1]]
            paint(q, col, wet)
            paint([port(q[j]) for j in (0, 3, 2, 1)], col, wet)

    def ends(a, b, colors, inside=False):
        for j, sign in ((0, -1), (-1, 1)):
            panel([port(a[j]), a[j], b[j], port(b[j])], (0, 0, -sign if inside else sign), colors,
                  not inside)

    def across(row, normal, col, wet=False):
        for a, b in zip(row, row[1:]):
            panel([port(a), a, b, port(b)], normal, col, wet)

    dark = tone(color, 0.69)
    outer = [ring(t) for t in ts]
    inner = [ring(t, inside=True) for t in ts]
    across(outer[0], (0, -1, 0), TAR, True)
    across(inner[0], (0, 1, 0), dark)
    for i, t in enumerate(ts[:-1]):
        base = tone(color, (0.94 if i % 2 else 1.04) * rng.uniform(0.95, 1.05))
        colors = [tone(base, 0.97 + 0.06 * (j // 4 % 2)) for j in range(stations)]
        lower = ring(t, lip=lap) if i else outer[i]
        sides(lower, outer[i + 1], True, colors, True)
        if i:
            sides(outer[i], lower, True, [tone(c, 0.55) for c in colors], True)
        sides(inner[i], inner[i + 1], False, [tone(c, 0.81) for c in colors])
        ends(outer[i], outer[i + 1], base)
        ends(inner[i], inner[i + 1], dark, inside=True)
    sides(outer[-1], inner[-1], True, [dark] * stations)
    for j in (0, -1):
        a, b = outer[-1][j], inner[-1][j]
        panel([port(a), a, b, port(b)], (0, 1, 0), dark)


def deck(m, h, y, color, planks, ss):
    """Uzavřená paluba s prkny přes celou šířku, zapuštěná do obšívky."""
    rows = []
    for s in ss:
        x, _, z = h.point(s, h.level(s, y))
        width = x - min(h.skin * 0.55, x * 0.25)
        rows.append([(width * (2 * j / planks - 1), y, z - s * h.skin * 0.54) for j in range(planks + 1)])

    def low(p):
        return (p[0], p[1] - 0.045, p[2])

    for a, b in zip(rows, rows[1:]):
        for j in range(planks):
            q = [a[j], a[j + 1], b[j + 1], b[j]]
            joint = 0.94 if (j + int((a[j][2] + b[j][2]) * 0.5)) % 3 == 0 else 1
            m.poly(facing(q, (0, 1, 0)), tone(color, joint * (0.89 if j % 2 else 1.05)))
            m.poly(facing([low(p) for p in q], (0, -1, 0)), tone(color, 0.64))
        for j, sign in ((0, -1), (-1, 1)):
            m.poly(facing([a[j], b[j], low(b[j]), low(a[j])], (sign, 0, 0)), OAK_DARK)
    for row, sign in ((rows[0], -1), (rows[-1], 1)):
        for a, b in zip(row, row[1:]):
            m.poly(facing([a, b, low(b), low(a)], (0, 0, sign)), OAK_DARK)


def cargo_crate(m, x, y, z, scale=1, angle=0):
    """Bedna s příčnou výztuhou."""
    m.merge(crate_m(), offset=(x, y - 0.008, z), rot_y=angle, scale=scale)


def cargo_barrel(m, x, y, z, scale=1):
    """Sud na palubě."""
    m.merge(barrel(), offset=(x, y - 0.008, z), scale=scale)


def sack(m, x, y, z, scale, angle, seed):
    """Nízký plátěný pytel se zavázaným hrdlem."""
    bundle = Mesh()
    bundle.blob(0, 0.13, 0, 0.28, SACKCLOTH, seed, squash=0.53)
    bundle.rod((0.2, 0.15, 0), (0.33, 0.17, 0), 0.055, SACKCLOTH, sides=5, r_end=0.035)
    bundle.rod((0.272, 0.159, 0), (0.29, 0.163, 0), 0.05, ROPE, sides=5)
    m.merge(bundle, offset=(x, y, z), scale=scale, rot_y=angle)


def steering_oar(m, h):
    """Dlouhé kormidelní veslo ve vidlici na pravé straně zrcadla."""
    x, y, z = 0.59, h.rail(-1), -h.length / 2
    m.box(x, y - 0.035, z, 0.25, 0.1, 0.13, OAK_DARK)
    for dx in (-0.065, 0.065):
        m.rod((x + dx, y + 0.02, z), (x + dx, y + 0.23, z), 0.038, OAK_LIGHT)
    oar(m, (0.53, y + 0.44, -3.2), (0.68, -0.22, -5.46))


def barge(seed=0) -> Mesh:
    """Říční prám s plochým dnem, širokými čely a průchodem mezi nákladem."""
    h = Hull(8.5, 2.3, 0.3, 0.48, bow=0.33, stern=0.27, rake=0.22, fine=4.5,
             flat=0.73, skin=0.045, stern_width=0.7, bow_width=0.64, rocker=0.23)
    m = Mesh()
    y = 0.13
    wood = (OAK, tone(OAK, 0.88), tone(OAK, 1.07))[seed]
    planking(m, h, strakes=4, stations=12, color=wood, seed=seed, lap=0.024)
    rail(m, h, color=OAK_DARK, stations=12, width=0.075)
    for end in (-1, 1):
        x, top, z = h.point(end, 1)
        m.box(0, top - 0.028, z - end * 0.023, 2 * x, 0.08, 0.095, OAK_DARK)
    floor(m, h, y, planks=7)
    ribs(m, h, (-0.77, -0.5, -0.23, 0.16, 0.45, 0.72), y)
    steering_oar(m, h)
    if seed == 0:
        cargo_crate(m, -0.69, y, 0.72, 0.8, 8)
        cargo_crate(m, -0.70, y, 1.42, 0.71, -9)
        cargo_crate(m, -0.70, y + 0.55, 0.72, 0.54, -13)
        cargo_barrel(m, 0.69, y, -0.84, 0.91)
        cargo_barrel(m, 0.70, y, -1.42, 0.79)
    elif seed == 1:
        for k, z in enumerate((-0.55, 0.0, 0.55, 1.07)):
            sack(m, -0.68, y, z, 0.87, 67 + 21 * k, k)
        sack(m, -0.7, y + 0.2, 0.3, 0.82, 110, seed)
        coil(m, 0.66, y, -0.49, r=0.16, turns=2)
    else:
        for x, height, z, r in ((0.57, 0.074, 0.72, 0.095), (0.75, 0.08, 0.88, 0.10),
                                (0.9, 0.059, 0.64, 0.078), (0.66, 0.225, 0.70, 0.075)):
            height += y
            start, end = (x, height, z - 0.83), (x + 0.015, height, z + 0.86)
            m.rod(start, end, r, OAK_DARK, sides=7, r_end=r * 0.87)
            for px, py, pz in (start, end):
                m.rod((px, py, pz - 0.012), (px, py, pz + 0.003), r * 0.77, OAK_LIGHT, sides=7)
    return m


def mast(m, z, heel, peak, radius):
    """Stěžeň se zesílenou patkou a kuželovým vrškem."""
    m.box(0, heel - 0.03, z, radius * 3.8, radius * 1.65, radius * 4.5, OAK_DARK)
    m.rod((0, heel, z), (0, peak, z), radius, OAK_LIGHT, sides=9, r_end=radius * 0.43)


def yard(m, y, z, width, radius):
    """Příčné ráhno se dvěma zúženými konci a úvazem ke stěžni."""
    m.rod((-width / 2, y, z), (0.015, y, z), radius * 0.54, OAK_DARK, r_end=radius)
    m.rod((0, y, z), (width / 2, y, z), radius, OAK_DARK, r_end=radius * 0.54)
    m.rod((-0.075, y, z), (0.088, y, z), radius * 1.17, ROPE, sides=7)


def line(m, a, b, radius=0.014):
    """Lano mezi dvěma úvazy."""
    m.rod(a, b, radius, ROPE, sides=5)


def rig(m, h, heel_z, top, places, radius):
    """Dvojice krajních stěhů a úpony vedené k okrajníkům."""
    for s in (-0.9, 0.9):
        x, y, z = h.point(s, 1)
        line(m, (0, top + 0.12 * s, heel_z), (x * 0.65, y, z), radius)
        m.box(x * 0.65, y - 0.06, z, 0.1, 0.12, 0.1, OAK_DARK)
    for s, level in places:
        for side in (-1, 1):
            x, y, z = h.point(s, 1, side=side)
            line(m, (0, top - level, heel_z), (x, y - 0.02, z), radius)
            m.rod((x, y - 0.12, z), (x, y + 0.03, z), radius * 1.8, IRON, sides=5)


def furl(m, y, z, width, radius):
    """Svázaná plachta s nepravidelně staženými záhyby pod ráhnem."""
    path = [(u * width / 2, y - radius * 0.58, z + radius * 0.43) for u in (-1, -0.67, -0.32, 0, 0.32, 0.67, 1)]
    sizes = [radius * k for k in (0.32, 0.9, 0.79, 1.03, 0.83, 0.92, 0.32)]
    rings = [[(x, cy + r * math.cos(j * math.tau / 8), cz + r * math.sin(j * math.tau / 8))
              for j in range(8)] for (x, cy, cz), r in zip(path, sizes)]
    m.loft(rings, SAILCLOTH)
    for (x, cy, cz), r in zip(path[1:-1], sizes[1:-1]):
        m.rod((x - 0.017, cy + 0.002, cz), (x + 0.017, cy + 0.002, cz),
              r + 0.014, ROPE, sides=8)


def sail(m, y, z, width, height, belly, fasten):
    """Plachta s objemem, šitými pruhy a otěžemi od dolních rohů."""
    rows = 8
    panels = 7
    columns = [-1.0]
    for i in range(1, panels):
        u = 2 * i / panels - 1
        columns.extend((u - 0.008, u + 0.008))
    columns.append(1.0)

    def point(u, v, back=False):
        swell = math.sin(math.pi * v * 0.85) * (1 - 0.73 * u * u)
        return (u * width / 2 * (1 - 0.05 * v), y - v * height + 0.095 * v * (1 - u * u),
                z + belly * swell + (0.03 if not back else 0.0))

    for i, (a, b) in enumerate(zip(columns, columns[1:])):
        col = tone(SAILCLOTH, 0.76 if i % 2 else (1.0 if i % 4 else 0.88))
        for j in range(rows):
            c, d = j / rows, (j + 1) / rows
            uv = ((a, c), (a, d), (b, d), (b, c))
            m.poly([point(u, v) for u, v in uv], col)
            m.poly([point(*uv[k], back=True) for k in (0, 3, 2, 1)], tone(col, 0.91))
        for v in (0, 1):
            q = [point(a, v), point(b, v), point(b, v, True), point(a, v, True)]
            m.poly(facing(q, (0, 1 - 2 * v, 0)), col)
    for side in (-1, 1):
        for j in range(rows):
            a, b = j / rows, (j + 1) / rows
            q = [point(side, a), point(side, b), point(side, b, True), point(side, a, True)]
            m.poly(facing(q, (side, 0, 0)), tone(SAILCLOTH, 0.78))
        line(m, point(side, 1), (side * fasten[0], fasten[1], fasten[2]), 0.016)


def basket(m, x, y, z, radius, height, color=OAK):
    """Proutěný koš s kontrastní obrubou."""
    m.tube(x, y - 0.009, z, radius, height, radius * 0.17, color, sides=8,
           depth=height * 0.71, top=ROPE)


def mast_thwart(m, h, z, y, radius):
    """Lavička složená z dílů kolem otvoru pro stěžeň."""
    width = h.inner(z / (h.length / 2), y) + 0.01
    span = width - radius
    for side in (-1, 1):
        m.box((radius + span / 2) * side, y, z, span, 0.07, 0.34, OAK_LIGHT)
    for dz in (-0.12, 0.12):
        m.box(0, y, z + dz, radius * 2, 0.07, 0.10, OAK_LIGHT)


def net(m, h):
    """Síť přehozená přes pravý bort a uvázaná ke dvěma žebrům."""
    knots = []
    for i in range(7):
        s = 0.24 + i * 0.073
        x, y, z = h.point(s, 1)
        knots.append([(x - 0.19, y - 0.13, z), (x - 0.035, y + 0.055, z),
                      (x + 0.055, y + 0.028, z), (x + 0.08, y - 0.18, z + 0.014),
                      (x + 0.025, y - 0.41 - 0.075 * math.sin(i * math.pi / 6), z + 0.035)])
    for points in knots:
        for a, b in zip(points, points[1:]):
            line(m, a, b, 0.012)
    for a, b in zip(knots, knots[1:]):
        for j in (0, 2, 3, 4):
            line(m, a[j], b[j], 0.012)


def fishing_boat(seed=0) -> Mesh:
    """Jezerní rybářská loď s koši, kamennou kotvou a čtvercovou plachtou."""
    h = Hull(5.8, 2.0, 0.4, 0.52, bow=0.47, stern=0.34, rake=0.23, fine=2.45,
             flat=0.24, skin=0.039, stern_width=0.11, bow_width=0.05)
    m = Mesh()
    y, z = 0.105, 0.16
    wood = (tone(OAK, 0.93), OAK, tone(OAK, 1.08))[seed]
    planking(m, h, strakes=5, stations=12, color=wood, seed=seed, lap=0.029)
    rail(m, h, stations=12)
    stem(m, h, 1, width=0.13)
    stem(m, h, -1, width=0.23)
    floor(m, h, y, planks=6)
    ribs(m, h, (-0.58, -0.25, 0.2, 0.5, 0.74), y)
    mast(m, z, y, 4.3, 0.073)
    mast_thwart(m, h, z, 0.35, 0.071)
    thwart(m, h, -0.64, 0.33)
    yard(m, 3.79, z + 0.079, 2.77, 0.045)
    rig(m, h, z, 4.13, ((-0.18, 0.42),), 0.014)
    if seed == 1:
        sail(m, 3.77, z + 0.08, 2.56, 1.89, 0.42, h.point(-0.3, 1))
    else:
        furl(m, 3.79, z + 0.08, 2.56, 0.112)
        if seed == 2:
            net(m, h)
    basket(m, -0.51, y, 1.06, 0.19, 0.21)
    basket(m, -0.46, y, 0.59, 0.155, 0.18, OAK_LIGHT)
    bucket(m, -0.47, y, -0.99)
    ax, az = 0.24, 1.85
    m.blob(ax, y + 0.105, az, 0.15, STONE, 3, squash=0.76)
    coil(m, ax, y - 0.003, az - 0.25, r=0.115, turns=2)
    line(m, (ax, y + 0.16, az), (ax, y + 0.065, az - 0.17))
    line(m, (ax, y + 0.065, az - 0.17), (0, h.rail(1), h.length / 2 - 0.055))
    return m


def castle(m, y):
    """Záďový kastel na podpěrách s otevřeným nástupem u žebříku."""
    m.box(0, 2.35, -3.77, 2.15, 0.12, 2.38, OAK_DARK)
    for j in range(7):
        m.box((j - 3) * 0.304, 2.39, -3.77, 0.298, 0.1, 2.36,
              tone(OAK_LIGHT, 0.93 if j % 2 else 1.02))
    for z in (-4.65, -3.63, -2.72):
        m.box(0, 2.24, z, 2.25, 0.16, 0.16, OAK)
    for side in (-1, 1):
        for z, x in ((-4.48, 0.46), (-2.72, 0.99)):
            m.beam((side * x, y - 0.02, z + 0.08), (side * 0.94, 2.36, z), 0.16, OAK_DARK)
        for z in (-4.88, -3.77, -2.69):
            m.box(side * 1.01, 2.42, z, 0.12, 0.8, 0.12, OAK_DARK)
        for level in (2.79, 3.1):
            m.box(side * 1.01, level, -3.78, 0.095, 0.11, 2.32, OAK)
            m.box(side * 0.68, level, -2.69, 0.69, 0.11, 0.095, OAK)
    for level in (2.79, 3.1):
        m.box(0, level, -4.88, 2.03, 0.11, 0.098, OAK)
    m.box(0, 2.44, -4.88, 0.1, 0.74, 0.12, OAK_DARK)
    for x in (-0.25, 0.25):
        m.beam((x, y, -1.75), (x, 2.55, -2.72), 0.08, OAK_DARK)
    for j in range(7):
        f = (j + 1) / 8
        m.box(0, y + (2.54 - y) * f, -1.75 - 0.97 * f, 0.56, 0.066, 0.117, OAK_LIGHT)


def rudder(m, h):
    """Závěsné kormidlo se třemi kovanými pásy a pákou na palubě."""
    edge = [(h.point(-1, t)[2] - 0.078, h.point(-1, t)[1]) for t in (0.04, 0.34, 0.64, 0.94)]
    z0, y0 = edge[0]
    z1, y1 = edge[-1]
    blade = [(z0, y0), (z1, y1), (z1 - 0.25, y1), (z0 - 0.73, y0 + 0.11),
             (z0 - 0.54, y0 - 0.02)]
    points = [[(x, y, z) for z, y in blade] for x in (-0.065, 0.065)]
    m.hull([(points[0], OAK_DARK), (points[1][::-1], OAK_DARK)]
           + [([points[0][i], points[0][i - 1], points[1][i - 1], points[1][i]],
               tone(OAK, 0.57)) for i in range(len(blade))])
    for z, y in edge[1:]:
        for side in (-1, 1):
            m.box(side * 0.068, y - 0.05, z - 0.06, 0.028, 0.092, 0.36, IRON)
        m.rod((0, y - 0.075, z + 0.055), (0, y + 0.075, z + 0.055), 0.074, IRON)
    z, y = edge[-1]
    m.beam((0, y - 0.04, z - 0.08), (0, y + 0.045, z + 1.31), 0.108, OAK_LIGHT)


def hatch(m, x, y, z):
    """Palubní poklop s lemem, příčníky a dvěma madly."""
    m.box(x, y - 0.015, z, 0.87, 0.17, 1.06, OAK_DARK)
    for j in range(4):
        m.box(x + (j - 1.5) * 0.19, y + 0.13, z, 0.186, 0.047, 0.92, tone(OAK_LIGHT, 0.91 + 0.04 * j))
    for dz in (-0.28, 0.28):
        m.box(x, y + 0.16, z + dz, 0.76, 0.054, 0.09, OAK)
    for dz in (-0.15, 0.15):
        m.rod((x - 0.08, y + 0.178, z + dz), (x + 0.08, y + 0.178, z + dz), 0.026, IRON)


def anchor(m, x, y, z):
    """Železná kotva uložená na přídi, s dřevěnou příčkou a lanem."""
    m.rod((x, y + 0.08, z - 0.42), (x, y + 0.08, z + 0.35), 0.033, IRON)
    m.box(x, y + 0.015, z + 0.22, 0.37, 0.098, 0.085, OAK_DARK)
    for side in (-1, 1):
        m.beam((x, y + 0.08, z - 0.41), (x + side * 0.24, y + 0.085, z - 0.32), 0.063, IRON)
        m.beam((x + side * 0.24, y + 0.085, z - 0.32), (x + side * 0.28, y + 0.088, z - 0.17),
               0.08, IRON)
    coil(m, x, y, z + 0.52, r=0.15, turns=2)
    line(m, (x, y + 0.08, z + 0.34), (x, y + 0.065, z + 0.4), 0.017)


def cog(seed=0) -> Mesh:
    """Kupecká koga s devíti prkny na boku a kastelovou plošinou."""
    h = Hull(11, 3.8, 0.872, 1.5, bow=0.76, stern=0.57, rake=0.22, fine=2.55,
             flat=0.34, skin=0.064, stern_width=0.029, bow_width=0.03)
    m = Mesh()
    y, z = 0.75, 0.29
    planking(m, h, strakes=9, stations=16, seed=seed, lap=0.05)
    rail(m, h, stations=16, width=0.095, height=0.095)
    stem(m, h, 1, width=0.185, depth=0.15, head=0.23)
    stem(m, h, -1, width=0.185, depth=0.15, head=0.065)
    keel(m, h, width=0.13, depth=0.04)
    floor(m, h, y, planks=10, stations=16)
    ribs(m, h, (-0.53, -0.26, 0.02, 0.29, 0.54, 0.72), y, width=0.085, depth=0.079)
    for s in (-0.69, -0.4, -0.11, 0.2, 0.49, 0.68):
        x, _, zz = h.point(s, h.level(s, y))
        m.box(0, y - 0.18, zz, 2 * (x + 0.145), 0.16, 0.145, OAK_DARK, top=OAK)
    castle(m, y)
    rudder(m, h)
    mast(m, z, y, 8.15, 0.135)
    yard(m, 6.63, z + 0.105, 5.29, 0.079)
    rig(m, h, z, 7.79, ((-0.1, 0.75), (-0.36, 0.49), (-0.58, 0.25)), 0.018)
    basket(m, 0, 7.39, z, 0.31, 0.43, OAK_DARK)
    for side in (-1, 1):
        m.beam((0, 7.22, z), (side * 0.24, 7.43, z), 0.074, OAK_DARK)
    flag = [(0.01, 8.11, z), (0.43, 8.07, z + 0.1), (0.77, 7.98, z - 0.05), (0.01, 7.86, z)]
    m.sheet(flag, 0.03, PENNANT, tone(PENNANT, 0.83))
    if seed:
        sail(m, 6.60, z + 0.13, 4.95, 3.38, 0.83, h.point(-0.27, 1))
    else:
        furl(m, 6.63, z + 0.11, 4.94, 0.2)
    hatch(m, -0.58, y, 1.62)
    cargo_barrel(m, -1.02, y, -0.8, 0.93)
    cargo_barrel(m, -1.04, y, -1.36, 0.82)
    cargo_crate(m, 0.98 if seed else -1.1, y, 2.63, 0.74, 9)
    cargo_crate(m, -1.13, y, 0.75, 0.67, -8)
    anchor(m, 0, y, 4.05)
    line(m, (0.04, y + 0.07, 4.65), (0, h.rail(1), 5.42), 0.019)
    return m


def loose_oar() -> Mesh:
    """Veslo ve vidlici: počátek je v místě, kde leží na okrajníku, list míří do +x."""
    m = Mesh()
    oar(m, (-0.62, 0, 0), (1.75, 0, 0))
    return m


def build_all() -> list[str]:
    models = {f"boat_row_{k}": rowboat(k) for k in range(3)}
    models.update({f"boat_row_{k + 3}": rowboat(k, stowed=False) for k in range(3)})      # veslice na cestě (D-277)
    models["boat_oar"] = loose_oar()
    for name, builder, count in (("barge", barge, 3), ("fish", fishing_boat, 3), ("cog", cog, 2)):
        models.update({f"boat_{name}_{k}": builder(k) for k in range(count)})
    for name, mesh in models.items():
        finish(out(f"models/{name}.glb"), name, mesh)
    return [f"models/{n}.glb" for n in models]


if __name__ == "__main__":
    for path in build_all():
        print(path)

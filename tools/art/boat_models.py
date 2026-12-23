"""Lodě (D-261): trup z příčných řezů, překládaná prkna, kýl, vazy, žebra, lavičky, plachty a lana.

Výška 0 je hladina, příď míří k +Z. Podlaha i paluba leží nad hladinou, takže uvnitř není vidět říční voda.
Předlohy: norský faering (veslice), bremenská koga z roku 1380 (kupecká loď), říční prámy s plochým dnem.
"""
from __future__ import annotations

import math
import random

from common import out
from lowpoly import Mesh, facing, finish, hexc, tone

OAK = hexc("#8d6240")
OAK_LIGHT = hexc("#b0855a")
OAK_DARK = hexc("#5b3d29")
TAR = hexc("#3b2a20")            # dehtované dřevo u hladiny
IRON = hexc("#3a3a48")
ROPE = hexc("#b79a68")
SAILCLOTH = hexc("#e9dfc6")


class Hull:
    """Plynulý trup. s = −1 záď … +1 příď, t = 0 kýl … 1 okraj."""

    def __init__(self, length, beam, draft, side, bow=0.4, stern=0.3, rake=0.22, fine=2.1, flat=0.0, skin=0.035,
                 stern_width=0.0) -> None:
        self.length, self.beam, self.draft, self.side = length, beam, draft, side
        self.bow, self.stern, self.rake, self.fine, self.flat, self.skin = bow, stern, rake, fine, flat, skin
        self.stern_width = stern_width                             # 0 = špičatá záď, 0,5 = zrcadlo přes půl šířky

    def half(self, s: float) -> float:
        base = max(0.0, 1 - abs(s) ** self.fine)
        return self.beam / 2 * (base if s >= 0 else base + (1 - base) * self.stern_width)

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
        sharp = abs(s) ** 2
        full = self.flat + (1 - self.flat) * math.sin(math.pi / 2 * min(t, 1.0)) ** 0.8 if t > 0 else self.flat
        wide = full * (1 - sharp) + t * sharp if s >= 0 or not self.stern_width else full
        low = -self.draft
        y = low + (self.rail(s) - low) * (t ** 1.3)
        z = s * self.length / 2 * (1 - self.rake * (1 - t) ** 1.7 * abs(s) ** 3)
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
        return max(0.0, min(1.0, (y + self.draft) / (self.rail(s) + self.draft))) ** (1 / 1.3)

    def inner(self, s, y) -> float:
        """Vnitřní polovina šířky ve výšce y."""
        return max(0.0, self.point(s, self.level(s, y))[0] - self.skin)


def _smooth(m: Mesh, points, normals, color) -> None:
    """Čtyřúhelník se zadanými normálami vrcholů, aby se bok lodi stáčel plynule. U hladiny dřevo ztmavne."""
    order = facing(points, normals[0])
    lookup = {p: n for p, n in zip(points, normals)}
    start = len(m.pos)
    m.poly(order, color)
    for i in range(start, len(m.pos)):
        m.nrm[i] = lookup.get(m.pos[i], m.nrm[i])
        dry = max(0.0, min(1.0, (m.pos[i][1] + 0.02) / 0.16))
        m.col[i] = tuple(TAR[k] + (color[k] - TAR[k]) * dry for k in range(3))


def planking(m: Mesh, h: Hull, strakes=5, stations=14, color=OAK, inside=None, seed=0, lap=0.032) -> None:
    """Obšívka: prkna se překládají přes sebe, horní vždy přes dolní. U hladiny je dřevo tmavší."""
    rnd = random.Random(seed)
    inside = inside or tone(color, 0.86)
    ss = [math.sin(math.pi / 2 * (2 * j / stations - 1)) for j in range(stations + 1)]
    ts = [(i / strakes) ** 0.92 for i in range(strakes + 1)]
    worn = [[rnd.uniform(0.9, 1.08) for _ in range(stations)] for _ in range(strakes)]
    for side in (1, -1):
        flip = lambda n: (n[0] * side, n[1], n[2])
        for i, (t0, t1) in enumerate(zip(ts, ts[1:])):
            for j, (s0, s1) in enumerate(zip(ss, ss[1:])):
                wood = tone(color, worn[i][j // 5] * (0.95 if i % 2 else 1.04))
                foot = lap if i else 0.0
                a, b = h.point(s0, t0, foot, side), h.point(s1, t0, foot, side)
                c, d = h.point(s1, t1, 0.0, side), h.point(s0, t1, 0.0, side)
                mid = (t0 + t1) / 2
                n0, n1 = flip(h.normal(s0, mid)), flip(h.normal(s1, mid))
                _smooth(m, [a, b, c, d], [n0, n1, n1, n0], wood)
                if i:                                              # spodní hrana přeložení
                    m.poly(facing([a, b, h.point(s1, t0, 0.0, side), h.point(s0, t0, 0.0, side)], (0, -1, 0)), tone(wood, 0.45))
        for t0, t1 in zip((0.0, 0.35, 0.7), (0.35, 0.7, 1.0)):     # vnitřní líc
            for s0, s1 in zip(ss, ss[1:]):
                n = h.normal((s0 + s1) / 2, (t0 + t1) / 2)
                q = [h.point(s0, t0, -h.skin, side), h.point(s1, t0, -h.skin, side), h.point(s1, t1, -h.skin, side), h.point(s0, t1, -h.skin, side)]
                m.poly(facing(q, (-n[0] * side, -n[1], -n[2])), inside)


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
        rings.append([(-w, y - oy * depth * 0.7, z - oz * depth * 0.7), (w, y - oy * depth * 0.7, z - oz * depth * 0.7),
                      (w * 0.7, y + oy * depth * 0.6, z + oz * depth * 0.6), (-w * 0.7, y + oy * depth * 0.6, z + oz * depth * 0.6)])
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


def floor(m: Mesh, h: Hull, y, color=OAK_LIGHT, planks=5, stations=12, until=0.94) -> None:
    """Podlaha přes celou šířku (zakryje hladinu) a na ní podélná prkna."""
    ss = [-until + 2 * until * j / stations for j in range(stations + 1)]
    edge = [(h.inner(s, y) + h.skin * 0.6, h.point(s, h.level(s, y))[2]) for s in ss]
    base = tone(color, 0.55)
    for (x0, z0), (x1, z1) in zip(edge, edge[1:]):
        m.hull([(facing(q, n), base) for q, n in (
            ([(-x0, y, z0), (x0, y, z0), (x1, y, z1), (-x1, y, z1)], (0, 1, 0)),
            ([(-x0, y - 0.04, z0), (x0, y - 0.04, z0), (x1, y - 0.04, z1), (-x1, y - 0.04, z1)], (0, -1, 0)),
            ([(-x0, y - 0.04, z0), (x0, y - 0.04, z0), (x0, y, z0), (-x0, y, z0)], (0, 0, -1)),
            ([(-x1, y - 0.04, z1), (x1, y - 0.04, z1), (x1, y, z1), (-x1, y, z1)], (0, 0, 1)),
            ([(x0, y - 0.04, z0), (x1, y - 0.04, z1), (x1, y, z1), (x0, y, z0)], (1, 0, 0)),
            ([(-x0, y - 0.04, z0), (-x1, y - 0.04, z1), (-x1, y, z1), (-x0, y, z0)], (-1, 0, 0)))])
    wide = max(x for x, _ in edge) * 2 * 0.86
    step = wide / planks
    for k in range(planks):
        x = -wide / 2 + step * (k + 0.5)
        reach = [z for (w, z) in edge if w - 0.02 > abs(x) + step / 2]
        if len(reach) > 1:
            m.box(x, y, (reach[0] + reach[-1]) / 2, step - 0.02, 0.025, reach[-1] - reach[0], tone(color, 0.94 if k % 2 else 1.04))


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


def rowboat(seed=0) -> Mesh:
    """Veslice 4,6 m: pět překládaných prken, tři lavičky, vidlice a vesla uložená uvnitř."""
    rnd = random.Random(seed)
    wood = [OAK, hexc("#7b6a55"), hexc("#94663c")][seed % 3]
    h = Hull(4.6, 1.5, 0.26, 0.44, bow=0.42, stern=0.3)
    m = Mesh()
    planking(m, h, strakes=5, stations=14, color=wood, seed=seed)
    keel(m, h)
    stem(m, h, 1)
    stem(m, h, -1)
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
    for side in (1, -1):                                           # vesla leží na lavičkách
        oar(m, (0.2 * side, 0.385, -1.05), (0.33 * side, 0.395, 1.55))
    coil(m, 0.0, y + 0.02, 1.35, r=0.14)
    if seed % 3 != 1:
        bucket(m, -0.2, y + 0.02, -1.35)
    if seed % 3 == 1:                                              # kámen na laně místo kotvy
        m.blob(0.0, y + 0.1, -1.4, 0.13, hexc("#8f8a99"), seed, squash=0.8)
    m.rod((0, h.rail(1) - 0.05, h.length / 2 - 0.1), (0.0, y + 0.1, 1.35), 0.014, ROPE, sides=5)
    return m


def build_all() -> list[str]:
    models = {f"boat_row_{k}": rowboat(k) for k in range(3)}
    for name, mesh in models.items():
        finish(out(f"models/{name}.glb"), name, mesh)
    return [f"models/{n}.glb" for n in models]


if __name__ == "__main__":
    for path in build_all():
        print(path)

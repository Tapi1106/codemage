"""Společné tvary low-poly modelů a zápis glTF (.glb).

Pravidla (D-259): hra kreslí jen přední strany ploch, proto je každý tvar uzavřené těleso se skutečnou tloušťkou.
Co nikdo neuvidí (plocha uvnitř jiného tělesa, dno na zemi), vyřadí `Mesh.prune` před zápisem. Plochy dvou těles
ve stejné rovině by blikaly, proto `Mesh.settle` menší z nich o pár milimetrů vysune.
Každá stěna má vlastní vrcholy (flat shading). 1 jednotka = 1 políčko mapy, počátek uprostřed podstavy.
"""
from __future__ import annotations

import json
import math
import random
import struct

import numpy as np

SOFFIT = (0.40, 0.27, 0.18)      # prkna a krokve na spodku střech


def hexc(h: str, k: float = 1.0) -> tuple[float, float, float]:
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (min(1.0, r * k), min(1.0, g * k), min(1.0, b * k))


def tone(color, k: float) -> tuple[float, float, float]:
    return tuple(min(1.0, c * k) for c in color[:3])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def facing(points, outward) -> list:
    """Pořadí vrcholů stěny tak, aby její líc mířil ve směru outward."""
    n = [0.0, 0.0, 0.0]
    for i in range(1, len(points) - 1):
        c = _cross([points[i][k] - points[0][k] for k in range(3)], [points[i + 1][k] - points[0][k] for k in range(3)])
        n = [n[k] + c[k] for k in range(3)]
    return list(points) if sum(n[k] * outward[k] for k in range(3)) >= 0 else list(points)[::-1]


class Mesh:
    def __init__(self) -> None:
        self.pos: list[tuple[float, float, float]] = []
        self.nrm: list[tuple[float, float, float]] = []
        self.col: list[tuple[float, float, float]] = []
        self.owner: list[int] = []                     # číslo tělesa každého trojúhelníku, -1 = volná plocha
        self.solids: list[tuple[list, list]] = []      # vypuklá tělesa: (vrcholy, roviny jako (bod, normála))
        self.tint: list = []                           # barva boku tělesa (pro základ pod zemí)

    # ------------------------------------------------------------ plochy

    def tri(self, a, b, c, color) -> None:
        n = _cross([b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)])
        ln = math.sqrt(sum(x * x for x in n))
        if ln < 1e-9:
            return
        n = tuple(x / ln for x in n)
        self.owner.append(-1)
        for p in (a, b, c):
            self.pos.append(tuple(p))
            self.nrm.append(n)
            self.col.append(color)

    def quad(self, a, b, c, d, color) -> None:
        # pořadí proti směru hodinových ručiček při pohledu zvenku (glTF)
        self.tri(a, b, c, color)
        self.tri(a, c, d, color)

    def poly(self, points, color) -> None:
        for i in range(1, len(points) - 1):
            self.tri(points[0], points[i], points[i + 1], color)

    def solid(self, faces, color=None) -> None:
        """Zaznamená vypuklé těleso (stěny proti směru hodinových ručiček zvenku) pro vyřazení skrytých ploch."""
        points, planes = [], []
        for face in faces:
            points.extend(face)
            for i in range(1, len(face) - 1):
                n = _cross([face[i][k] - face[0][k] for k in range(3)], [face[i + 1][k] - face[0][k] for k in range(3)])
                ln = math.sqrt(sum(x * x for x in n))
                if ln > 1e-9:
                    planes.append((tuple(face[0]), tuple(x / ln for x in n)))
                    break
        self.solids.append((points, planes))
        self.tint.append(color)

    def hull(self, faces) -> "Mesh":
        """Uzavřené vypuklé těleso: [(body stěny, barva)]."""
        start = len(self.owner)
        for points, color in faces:
            self.poly(points, color)
        self.owner[start:] = [len(self.solids)] * (len(self.owner) - start)
        self.solid([points for points, _ in faces], faces[min(1, len(faces) - 1)][1])
        return self

    # ------------------------------------------------------------ tělesa

    def box(self, cx, y0, cz, sx, sy, sz, color, top=None, shade=0.82, bottom=True) -> "Mesh":
        x0, x1 = cx - sx / 2, cx + sx / 2
        z0, z1 = cz - sz / 2, cz + sz / 2
        y1 = y0 + sy
        top = top or color
        side = tuple(c * shade for c in color)
        faces = [([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], top),          # vršek
                 ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], color),        # přední (+z)
                 ([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], side),         # zadní
                 ([(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], side),         # +x
                 ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], color),        # -x
                 ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], tone(side, 0.8))]
        return self.hull(faces)

    def cylinder(self, cx, y0, cz, r, h, color, sides=6, r_top=None, top=None) -> "Mesh":
        r_top = r if r_top is None else r_top
        top = top or color
        y1 = y0 + h
        ring = [(math.cos(i / sides * math.tau), math.sin(i / sides * math.tau)) for i in range(sides)]
        low = [(cx + c * r, y0, cz + s * r) for c, s in ring]
        high = [(cx + c * r_top, y1, cz + s * r_top) for c, s in ring]
        faces = []
        for i in range(sides):
            j = (i + 1) % sides
            light = 0.78 + 0.22 * (0.5 + 0.5 * math.cos(i / sides * math.tau + 0.6))
            side = tuple(c * light for c in color)
            if r_top <= 0:
                faces.append(([low[j], low[i], (cx, y1, cz)], side))
            elif r <= 0:
                faces.append(([(cx, y0, cz), high[i], high[j]], side))
            else:
                faces.append(([low[j], low[i], high[i], high[j]], side))
        if r_top > 0:
            faces.append((high[::-1], top))
        if r > 0:
            faces.append((low, tone(color, 0.62)))
        return self.hull(faces)

    def tube(self, cx, y0, cz, r, h, wall, color, sides=8, inner=None, floor=None, depth=None, top=None) -> "Mesh":
        """Dutý válec (studna, kašna, káď): tloušťka stěny wall, vnitřek do hloubky depth, floor = barva dna/hladiny."""
        inner = inner or tone(color, 0.6)
        top = top or color
        depth = h if depth is None else depth
        y1, yb = y0 + h, y0 + h - depth
        ri = r - wall
        ring = [(math.cos(i / sides * math.tau), math.sin(i / sides * math.tau)) for i in range(sides)]
        for i in range(sides):                                     # stěna z uzavřených dílů, spoje vyřadí prune
            (c0, s0), (c1, s1) = ring[i], ring[(i + 1) % sides]
            light = 0.78 + 0.22 * (0.5 + 0.5 * math.cos(i / sides * math.tau + 0.6))
            v = lambda c, s, k, y: (cx + c * k, y, cz + s * k)
            self.hull([
                ([v(c0, s0, r, y1), v(c0, s0, ri, y1), v(c1, s1, ri, y1), v(c1, s1, r, y1)], tone(top, 0.94 + 0.06 * (i % 2))),
                ([v(c1, s1, r, y0), v(c0, s0, r, y0), v(c0, s0, r, y1), v(c1, s1, r, y1)], tone(color, light)),
                ([v(c0, s0, ri, y0), v(c1, s1, ri, y0), v(c1, s1, ri, y1), v(c0, s0, ri, y1)], tone(inner, light)),
                ([v(c0, s0, r, y0), v(c0, s0, ri, y0), v(c0, s0, ri, y1), v(c0, s0, r, y1)], color),
                ([v(c1, s1, ri, y0), v(c1, s1, r, y0), v(c1, s1, r, y1), v(c1, s1, ri, y1)], color),
                ([v(c0, s0, r, y0), v(c1, s1, r, y0), v(c1, s1, ri, y0), v(c0, s0, ri, y0)], tone(color, 0.62))])
        self.cylinder(cx, y0, cz, ri, max(yb - y0, 0.02), color, sides=sides, top=floor or inner)
        return self

    def beam(self, a, b, t, color) -> "Mesh":
        """Trám (kvádr) z bodu a do bodu b se čtvercovým průřezem t."""
        dx, dy, dz = (b[i] - a[i] for i in range(3))
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        part = Mesh().box(0, 0, 0, t, length, t, color)
        # osa Y → směr (dx,dy,dz): nejdřív sklon kolem Z/X, pak natočení kolem Y
        horiz = math.sqrt(dx * dx + dz * dz)
        tilt = math.degrees(math.atan2(horiz, dy))
        yaw = math.degrees(math.atan2(dx, dz))
        return self.merge(part, offset=a, rot_x=tilt, rot_y=yaw)

    def rod(self, a, b, r, color, sides=6, r_end=None) -> "Mesh":
        """Kulatá tyč, ráhno nebo lano z bodu a do bodu b."""
        d = [b[i] - a[i] for i in range(3)]
        length = math.sqrt(sum(x * x for x in d))
        part = Mesh().cylinder(0, 0, 0, r, length, color, sides=sides, r_top=r_end)
        horiz = math.hypot(d[0], d[2])
        return self.merge(part, offset=a, rot_x=math.degrees(math.atan2(horiz, d[1])), rot_y=math.degrees(math.atan2(d[0], d[2])))

    def loft(self, rings, color) -> "Mesh":
        """Pás (okrajník, kýl, žebro, lano): stejné průřezy za sebou spojí uzavřenými díly. color = barva nebo barvy dílů."""
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            col = color[k % len(color)] if isinstance(color, list) else color
            mid = [sum(p[i] for p in [*a, *b]) / (2 * len(a)) for i in range(3)]
            faces = [(list(a), tone(col, 0.85)), (list(b), tone(col, 0.85))]
            for i in range(len(a)):
                j = (i + 1) % len(a)
                faces.append(([a[i], a[j], b[j], b[i]], col))
            self.hull([(facing(q, [sum(p[i] for p in q) / len(q) - mid[i] for i in range(3)]), c) for q, c in faces])
        return self

    def prism(self, section, x0, x1, color, colors=None) -> "Mesh":
        """Hranol podél osy X z vypuklého průřezu [(z, y)] proti směru hodinových ručiček při pohledu od +X
        (z roste doleva). colors = barvy bočních stěn po hranách průřezu."""
        n = len(section)
        faces = []
        for i in range(n):
            (za, ya), (zb, yb) = section[i], section[(i + 1) % n]
            faces.append(([(x1, ya, za), (x0, ya, za), (x0, yb, zb), (x1, yb, zb)], colors[i] if colors else color))
        faces.append(([(x1, y, z) for z, y in section], tone(color, 0.85)))
        faces.append(([(x0, y, z) for z, y in section[::-1]], color))
        return self.hull(faces)

    def sheet(self, corners, thickness, color, under=None) -> "Mesh":
        """Látka nebo plachta: čtyřúhelník corners (líc proti směru hodinových ručiček) s tloušťkou a tmavším rubem."""
        under = under or tone(color, 0.7)
        a, b, c = corners[:3]
        n = _cross([b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)])
        ln = math.sqrt(sum(x * x for x in n)) or 1.0
        back = [tuple(p[i] - n[i] / ln * thickness for i in range(3)) for p in corners]
        faces = [(list(corners), color), (back[::-1], under)]
        for i in range(len(corners)):
            j = (i + 1) % len(corners)
            faces.append(([corners[i], back[i], back[j], corners[j]], tone(color, 0.85)))
        return self.hull(faces)

    def blob(self, cx, cy, cz, r, color, seed=0, squash=1.0) -> "Mesh":
        """Low-poly „koule“ (koruna stromu, keř, kámen) – zdeformovaný oktaedr rozdělený 1×."""
        rnd = random.Random(seed)
        verts = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        faces = [(4, 0, 2), (0, 5, 2), (5, 1, 2), (1, 4, 2), (0, 4, 3), (5, 0, 3), (1, 5, 3), (4, 1, 3)]
        mids = {}

        def mid(a, b):
            key = tuple(sorted((a, b)))
            if key not in mids:
                p = [(verts[a][i] + verts[b][i]) / 2 for i in range(3)]
                ln = math.sqrt(sum(x * x for x in p))
                verts.append(tuple(x / ln for x in p))
                mids[key] = len(verts) - 1
            return mids[key]

        new_faces = []
        for a, b, c_ in faces:
            ab, bc, ca = mid(a, b), mid(b, c_), mid(c_, a)
            new_faces += [(a, ab, ca), (ab, b, bc), (ca, bc, c_), (ab, bc, ca)]
        jitter = [1.0 + rnd.uniform(-0.12, 0.12) for _ in verts]
        pts = [(cx + v[0] * r * j, cy + v[1] * r * squash * j, cz + v[2] * r * j) for v, j in zip(verts, jitter)]
        for a, b, c_ in new_faces:
            ny = (pts[a][1] + pts[b][1] + pts[c_][1]) / 3 - cy
            k = 0.75 + 0.35 * max(-1.0, min(1.0, ny / (r * squash)))
            self.tri(pts[a], pts[b], pts[c_], tuple(min(1.0, x * k) for x in color))
        return self

    # ------------------------------------------------------------ střecha

    def gable_roof(self, w, d, y, rise, color, overhang=0.25, thickness=0.18, steps=0, tiles=0,
                   gable=None, truss=False, wood=SOFFIT) -> "Mesh":
        """Sedlová střecha s hřebenem podél osy X nad stěnami w × d, jejichž koruna je ve výšce y.

        Spodek krovu leží na koruně zdi a stoupá do y + rise, přesah pokračuje stejným sklonem pod korunu. steps = řady
        krytiny (spodní okraj řady leží na horním okraji řady pod ní), tiles = tašky v řadě. gable = barva štítů,
        truss = otevřený přístřešek: viditelné krokve, vaznice a hřebenový trám po celé ploše."""
        slope = rise / (d / 2)
        hw, hd = w / 2 + overhang, d / 2 + overhang
        deck = max(thickness, 0.06) + 0.02                         # svislá tloušťka u spodního okraje řady
        step = 0.65 * max(thickness, 0.06) if steps else 0.0       # o kolik je horní okraj řady níž
        dark = tone(color, 0.78)
        under = lambda z: y + rise - slope * abs(z)
        rows = max(1, steps)

        def face(sign, points, col):
            self.poly(points if sign > 0 else points[::-1], col)

        for sign in (1, -1):
            for i in range(rows):
                z0, z1 = sign * hd * (1 - i / rows), sign * hd * (1 - (i + 1) / rows)
                y0, y1 = under(z0) + deck, under(z1) + deck - step
                col = color if sign > 0 else dark
                if steps and i % 2:
                    col = tone(col, 0.92)
                edges = [-hw] + [-hw + 2 * hw * (j + 0.5 * (i % 2)) / tiles for j in range(1, tiles)] + [hw]
                for j, (left, right) in enumerate(zip(edges, edges[1:])):
                    light = (0.82, 0.96, 1.0, 0.91)[(j * 3 + i) % 4] if tiles else 1.0
                    face(sign, [(left, y0, z0), (right, y0, z0), (right, y1, z1), (left, y1, z1)], tone(col, light))
                low = under(z0) + (deck - step if i else 0.0)      # čelo řady, u okapu celá tloušťka střechy
                face(sign, [(-hw, low, z0), (hw, low, z0), (hw, y0, z0), (-hw, y0, z0)], tone(dark, 0.8))
                for x in (-hw, hw):                                # boční hrana u štítu
                    side = [(x, under(z0), z0), (x, under(z1), z1), (x, y1, z1), (x, y0, z0)]
                    self.poly(side if x * sign > 0 else side[::-1], tone(dark, 0.9))
            # spodek: podbití přesahu; část nad stěnami skryje půda (prune), u přístřešku zůstane vidět
            for x0, x1 in ((-hw, -w / 2), (-w / 2, w / 2), (w / 2, hw)):
                for a, b in ((hd, d / 2), (d / 2, 0.0)):
                    count = max(1, round((x1 - x0) / 0.4)) if truss else 1
                    for k in range(count):
                        l, r = x0 + (x1 - x0) * k / count, x0 + (x1 - x0) * (k + 1) / count
                        board = [(l, under(a), sign * a), (l, under(b), sign * b), (r, under(b), sign * b), (r, under(a), sign * a)]
                        face(sign, board, tone(wood, 1.0 if k % 2 else 0.88))
            self.solid([p if sign > 0 else p[::-1] for p in (
                [(-hw, under(hd) + deck - step, sign * hd), (hw, under(hd) + deck - step, sign * hd),
                 (hw, y + rise + deck - step, 0), (-hw, y + rise + deck - step, 0)],
                [(-hw, y + rise, 0), (hw, y + rise, 0), (hw, under(hd), sign * hd), (-hw, under(hd), sign * hd)],
                [(-hw, under(hd), sign * hd), (hw, under(hd), sign * hd),
                 (hw, under(hd) + deck - step, sign * hd), (-hw, under(hd) + deck - step, sign * hd)],
                [(hw, y + rise, 0), (-hw, y + rise, 0), (-hw, y + rise + deck - step, 0), (hw, y + rise + deck - step, 0)],
                [(hw, under(hd), sign * hd), (hw, y + rise, 0), (hw, y + rise + deck - step, 0), (hw, under(hd) + deck - step, sign * hd)],
                [(-hw, y + rise, 0), (-hw, under(hd), sign * hd), (-hw, under(hd) + deck - step, sign * hd), (-hw, y + rise + deck - step, 0)])])
        self._rafters(w, d, y, rise, overhang, truss, wood)
        self._ridge(hw, hd, y + rise + deck - step, slope, dark, tiles)
        if gable:
            gable_ends(self, w, d, y, rise, gable)
        return self

    def _rafters(self, w, d, y, rise, overhang, truss, wood) -> None:
        """Krokve pod přesahem, u přístřešku celý krov."""
        if overhang < 0.12 and not truss:
            return
        slope = rise / (d / 2)
        t = 0.06 if w < 8 else 0.12
        drop = t * 0.5 * math.sqrt(1 + slope * slope) + 0.002
        line = lambda z: y + rise - slope * abs(z) - drop
        color = tone(wood, 0.78)
        count = max(2, round(w / (0.5 if w < 8 else 1.0)) + 1)
        end = d / 2 + overhang - 0.03
        for k in range(count):
            x = (w / 2 - t / 2) * (2 * k / (count - 1) - 1)
            for sign in (1, -1):
                start = 0.0 if truss else d / 2 - 0.06
                self.beam((x, line(start), sign * start), (x, line(end), sign * end), t, color)
        s = t * 1.6
        top = y + rise - s - (drop if truss else 0.01)
        if truss:
            self.box(0, top, 0, w + overhang * 1.6, s, s, color)
        elif overhang >= 0.12:
            for sign in (1, -1):                                   # konec hřebenového trámu ve štítu
                self.box(sign * (w / 2 + overhang * 0.4), top - s * slope * 0.5, 0, overhang * 0.8, s, s, color)

    def _ridge(self, hw, hd, peak, slope, color, tiles) -> None:
        """Hřebenáče: uzavřený hranol přes obě poloviny střechy."""
        c = min(0.12, hd * 0.16)
        edge = peak - slope * c
        half = [(c, edge - 0.012), (0, peak - 0.012), (0, peak + 0.055), (c, edge + 0.045)]
        other = [(-z, y) for z, y in half[::-1]]
        count = max(1, min(tiles, 14) // 2)
        for k in range(count):
            x0, x1 = -hw - 0.02 + (2 * hw + 0.04) * k / count, -hw - 0.02 + (2 * hw + 0.04) * (k + 1) / count
            for section in (half, other):
                self.prism(section, x0, x1, tone(color, 1.0 if k % 2 else 0.88))

    # ------------------------------------------------------------ skládání

    def foundation(self, depth=8.0, stone=None) -> "Mesh":
        """Základ: půdorys každého tělesa, které stojí na zemi, pokračuje jako plný hranol do hloubky depth (D-259).

        Stavba pak na svahu nevisí, ani když se terén změní. Zdivo má barvu stone (jinak barvu samotného tělesa),
        tenké sloupky pokračují ve svém dřevě. Tělesa bez vlastní barvy (střecha, půda) základ nemají."""
        bases = []
        for (points, _), color in zip(self.solids, self.tint):
            foot = min(p[1] for p in points)
            if color is None or not -0.6 < foot < 0.06:
                continue
            ring = _outline([(p[0], p[2]) for p in points if p[1] < foot + 0.02])
            if _ring_area(ring) < 0.0006:                          # šikmý trám stojí na hraně
                ring = _outline([(p[0], p[2]) for p in points if p[1] < foot + 0.3])
            area = _ring_area(ring)
            if area > 0.0006:
                bases.append((area, ring, foot, color if area < 0.09 or not stone else stone))
        bases.sort(key=lambda b: -b[0])
        kept = []
        for area, ring, foot, color in bases:
            if any(foot >= other_foot - 0.01 and all(_inside(p, other) for p in ring) for _, other, other_foot, _ in kept):
                continue
            kept.append((area, ring, foot, color))
        for _, ring, foot, color in kept:
            low, high = [(x, -depth, z) for x, z in ring], [(x, foot, z) for x, z in ring]
            faces = [(high, color)]
            for i in range(len(ring)):
                j = (i + 1) % len(ring)
                nx, nz = ring[j][1] - ring[i][1], ring[i][0] - ring[j][0]
                light = 0.88 if nz + 0.4 * nx > 0 else 0.76
                faces.append(([low[i], low[j], high[j], high[i]], tone(color, light)))
            faces.append((low[::-1], tone(color, 0.6)))
            self.hull(faces)
        return self

    def merge(self, other: "Mesh", offset=(0.0, 0.0, 0.0), rot_y=0.0, rot_x=0.0, rot_z=0.0, scale=1.0) -> "Mesh":
        """Vloží jiný mesh s rotací (stupně, pořadí Z→X→Y), měřítkem a posunem."""
        turns = [(math.cos(math.radians(a)), math.sin(math.radians(a))) if a else None for a in (rot_z, rot_x, rot_y)]

        def rot(v):
            x, y, z = v
            if turns[0]:
                c, s = turns[0]
                x, y = x * c - y * s, x * s + y * c
            if turns[1]:
                c, s = turns[1]
                y, z = y * c - z * s, y * s + z * c
            if turns[2]:
                c, s = turns[2]
                x, z = x * c + z * s, -x * s + z * c
            return (x, y, z)

        def move(p):
            q = rot(tuple(v * scale for v in p))
            return (q[0] + offset[0], q[1] + offset[1], q[2] + offset[2])
        self.pos.extend(move(p) for p in other.pos)
        self.nrm.extend(rot(n) for n in other.nrm)
        self.col.extend(other.col)
        self.owner.extend(k + len(self.solids) if k >= 0 else -1 for k in other.owner)
        self.solids.extend(([move(p) for p in points], [(move(p), rot(n)) for p, n in planes]) for points, planes in other.solids)
        self.tint.extend(other.tint)
        return self

    def prune(self, ground=True) -> "Mesh":
        """Vyřadí trojúhelníky, které nejde vidět: leží celé uvnitř jiného vypuklého tělesa nebo jsou dnem na zemi."""
        if not self.pos:
            return self
        p = np.array(self.pos).reshape(-1, 3, 3)
        n = np.array(self.nrm).reshape(-1, 3, 3)[:, 0]
        hidden = (ground & (n[:, 1] < -0.999) & (p[:, :, 1].max(axis=1) < 0.005))
        probe = p + n[:, None, :] * 0.001                          # kousek před plochou
        low, high = probe.min(axis=1), probe.max(axis=1)
        for points, planes in self.solids:
            q = np.array(points)
            near = ~hidden & (low >= q.min(axis=0) - 1e-5).all(axis=1) & (high <= q.max(axis=0) + 1e-5).all(axis=1)
            k = np.nonzero(near)[0]
            if not len(k):
                continue
            at, normal = np.array([a for a, _ in planes]), np.array([b for _, b in planes])
            dist = probe[k] @ normal.T - (at * normal).sum(axis=1)
            hidden[k[(dist <= 1e-5).all(axis=(1, 2))]] = True
        keep = np.repeat(~hidden, 3)
        self.pos, self.nrm, self.col = ([v for v, ok in zip(values, keep) if ok] for values in (self.pos, self.nrm, self.col))
        self.owner = [k for k, skip in zip(self.owner, hidden) if not skip]
        return self

    def settle(self, gap=0.004) -> "Mesh":
        """Rozestoupí překrývající se plochy různých těles ve stejné rovině: větší zůstane, menší vystoupí o gap.
        Posunutá plocha se může potkat s další, proto se kontrola opakuje."""
        for k in range(5):
            if not self.pos or not self._spread(gap * (1 + 0.35 * k)):
                break
        return self

    def _spread(self, gap) -> bool:
        p = np.array(self.pos).reshape(-1, 3, 3)
        n = np.array(self.nrm).reshape(-1, 3, 3)[:, 0]
        color = np.array([c[:3] for c in self.col])[::3]
        owner = np.array(self.owner)
        level = (p * n[:, None]).sum(axis=2)
        size = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
        move = np.zeros_like(p)
        groups: dict[tuple, list[int]] = {}
        for i, key in enumerate(map(tuple, np.round(n, 2) + 0.0)):
            groups.setdefault(key, []).append(i)
        for members in groups.values():
            members.sort(key=lambda i: level[i, 0])
            cuts = [0] + [k for k in range(1, len(members)) if level[members[k], 0] - level[members[k - 1], 0] > 0.0015]
            for start, end in zip(cuts, cuts[1:] + [len(members)]):
                plane = np.array(members[start:end])
                if len(set(owner[plane])) < 2:
                    continue
                flat = [k for k in range(3) if k != int(np.abs(n[plane[0]]).argmax())]
                clash = _clashes(p[plane][:, :, flat], owner[plane], color[plane])
                if not clash:
                    continue
                order = sorted(set(owner[plane]), key=lambda o: (o >= 0, -size[plane[owner[plane] == o]].sum(), o))
                rank: dict[int, int] = {}
                for o in order:
                    if o >= 0:
                        rank[o] = max((rank.get(q, 0) + 1 for q in order[:order.index(o)] if (min(o, q), max(o, q)) in clash), default=0)
                    if not rank.get(o):
                        continue
                    own = np.nonzero(owner == o)[0]
                    axis = n[plane[0]]
                    near = np.abs((p[own] * axis).sum(axis=2) - level[plane[0], 0]) < 0.002
                    move[own] += near[:, :, None] * axis * gap * rank[o]
        self.pos = [tuple(v) for v in (p + move).reshape(-1, 3).tolist()]
        return bool(move.any())


def _outline(points) -> list[tuple[float, float]]:
    """Vypuklý obrys bodů (x, z) v pořadí, které dá stěnám hranolu normály ven."""
    points = sorted(set((round(x, 5), round(z, 5)) for x, z in points))
    if len(points) < 3:
        return points

    def half(seq):
        line = []
        for q in seq:
            while len(line) > 1 and ((line[-1][0] - line[-2][0]) * (q[1] - line[-2][1])
                                     - (line[-1][1] - line[-2][1]) * (q[0] - line[-2][0])) <= 1e-9:
                line.pop()
            line.append(q)
        return line[:-1]
    return (half(points) + half(points[::-1]))[::-1]


def _ring_area(ring) -> float:
    return abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(ring, ring[1:] + ring[:1]))) / 2 if len(ring) > 2 else 0.0


def _inside(q, ring) -> bool:
    return all((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]) <= 1e-4 for a, b in zip(ring, ring[1:] + ring[:1]))


def _clashes(tris, owner, color) -> set[tuple[int, int]]:
    """Dvojice těles, jejichž různobarevné trojúhelníky (n, 3, 2) se v rovině překrývají."""
    low, high = tris.min(axis=1), tris.max(axis=1)
    found = set()
    for i in range(len(tris)):
        near = ((low < high[i] - 1e-4) & (high > low[i] + 1e-4)).all(axis=1) & (owner > owner[i])
        for j in np.nonzero(near & (np.abs(color - color[i]).max(axis=1) > 1e-5))[0]:
            pair = (int(owner[i]), int(owner[j]))
            if pair not in found and _overlap(tris[i].tolist(), tris[j].tolist()) > 1e-4:
                found.add(pair)
    return found


def _overlap(a, b) -> float:
    """Dvojnásobek plochy průniku dvou trojúhelníků v rovině."""
    twice = lambda q: sum(u[0] * v[1] - u[1] * v[0] for u, v in zip(q, q[1:] + q[:1]))
    sign = 1 if twice(b) > 0 else -1
    for u, v in zip(b, b[1:] + b[:1]):
        side = [sign * ((v[0] - u[0]) * (q[1] - u[1]) - (v[1] - u[1]) * (q[0] - u[0])) for q in a]
        clipped = []
        for k, (q, s) in enumerate(zip(a, side)):
            q2, s2 = a[(k + 1) % len(a)], side[(k + 1) % len(a)]
            if s >= 0:
                clipped.append(q)
            if s * s2 < 0:
                f = s / (s - s2)
                clipped.append([q[0] + (q2[0] - q[0]) * f, q[1] + (q2[1] - q[1]) * f])
        a = clipped
        if len(a) < 3:
            return 0.0
    return abs(twice(a))


def gable_ends(m: Mesh, w, d, y, rise, color) -> None:
    """Štíty pod střechou z gable_roof se stejnými rozměry; půda mezi nimi je plné těleso."""
    hw, hd = w / 2, d / 2
    right = [(hw, y, hd), (hw, y, -hd), (hw, y + rise, 0)]
    left = [(-hw, y, -hd), (-hw, y, hd), (-hw, y + rise, 0)]
    m.poly(right, tone(color, 0.85))
    m.poly(left, color)
    m.solid([right, left, [(-hw, y, hd), (hw, y, hd), (hw, y + rise, 0), (-hw, y + rise, 0)],
             [(hw, y, -hd), (-hw, y, -hd), (-hw, y + rise, 0), (hw, y + rise, 0)],
             [(-hw, y, -hd), (hw, y, -hd), (hw, y, hd), (-hw, y, hd)]])


# Základ pod zemí dostane každý model sám. Tady jsou jen výjimky: začátek jména → proč ho nemá.
LOOSE = {
    "rock": "kámen je zapuštěný a sklon mu dorovná hra (settle_round)", "bush": "stejně jako kámen",
    "log": "leží na zemi", "woodpile": "leží na zemi", "haystack": "leží na zemi", "barrel": "stojí volně",
    "crate": "stojí volně", "bench": "stojí volně", "cart": "stojí volně", "chest_": "stojí volně",
    "crop_": "řádky sledují sklon a samy sahají pod zem", "flowerbed": "sleduje sklon a sám sahá pod zem", "crystal": "krystaly samy sahají pod zem",
    "bridge": "podpěry staví bridge_models.py", "jetty": "stojí na kůlech jetty_pier", "mooring_post": "kůl sahá pod zem sám", "chains": "visí", "cobweb": "výdřeva stojí jen na rovné podlaze podzemí", "torch": "visí na zdi",
    "boat_": "plave", "find_": "drobnost k sebrání leží v trávě", "event_bell": "zvon visí", "event_book": "leží na pultu", "event_lectern": "stojí na ochozu",
    "event_plank": "prkno na trámech", "event_rune_bridge": "kouzelná lávka", "event_hall": "samostatná místnost s vlastní podlahou",
    "dungeon_": "stojí jen na rovné podlaze podzemí", "sarcophagus": "stojí jen na rovné podlaze podzemí",
    "far_mountain": "kulisa za hranicí světa", "far_hills": "kulisa za hranicí světa", "far_castle": "kulisa za hranicí světa",
}
# Modely, které visí, plavou, otáčejí se nebo je jde podejít: jejich dno ve výšce 0 je vidět.
SEEN_BELOW = ("event_crystal_socket", "bridge", "chains", "torch", "boat_", "chest_", "jetty")


def finish(path, name: str, mesh: Mesh, stone=None) -> None:
    """Dodělá model podle jména: základ podle velikosti stavby, skryté plochy, zápis."""
    loose = name.startswith(tuple(LOOSE))
    if not loose:
        x, y, z = (max(p[i] for p in mesh.pos) - min(p[i] for p in mesh.pos) for i in range(3))
        mesh.foundation(12.0 if max(x, z) > 14 else 8.0 if y > 1.9 and min(x, z) > 0.9 else 3.0, stone)
    write_glb(path, mesh, ground=not loose and not name.startswith(SEEN_BELOW))     # volná věc má i dno


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def write_glb(path, mesh: Mesh, ground=True) -> None:
    """ground=False: model může viset nebo se otáčet, dno ve výšce 0 zůstane."""
    mesh.prune(ground).settle()
    n = len(mesh.pos)
    pos = b"".join(struct.pack("<3f", *p) for p in mesh.pos)
    nrm = b"".join(struct.pack("<3f", *p) for p in mesh.nrm)
    # glTF COLOR_0 je v lineárním prostoru – barvy palety (sRGB) převést
    col = b"".join(struct.pack("<4f", *(_lin(x) for x in c), 1.0) for c in mesh.col)
    buf = pos + nrm + col
    mins = [min(p[i] for p in mesh.pos) for i in range(3)]
    maxs = [max(p[i] for p in mesh.pos) for i in range(3)]
    gltf = {
        "asset": {"version": "2.0", "generator": "CodeMage tools/art/models.py"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "model"}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2}, "material": 0}]}],
        "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1}}],
        "buffers": [{"byteLength": len(buf)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(pos), "target": 34962},
            {"buffer": 0, "byteOffset": len(pos), "byteLength": len(nrm), "target": 34962},
            {"buffer": 0, "byteOffset": len(pos) + len(nrm), "byteLength": len(col), "target": 34962},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": mins, "max": maxs},
            {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": n, "type": "VEC4"},
        ],
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    buf += b"\0" * ((4 - len(buf) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(buf)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(buf), 0x004E4942) + buf)



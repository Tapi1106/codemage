"""Filmová zeleň a kameny: kvalitnější varianty herních stromů, keřů a balvanů a drobnosti na zem.

Herní modely jsou z pár plošek (strom ~160 trojúhelníků) a v detailu vypadají jako lízátka. Tady vznikají jejich filmové
podoby: stejný druh, barva, výška a obrys, ale koruna z chomáčů listí, převislé větve jehličnanů, kůra, lom a mech.
Rozmístění, natočení a měřítko dál určuje hra (film/flora.py), od každého druhu je několik variant.

Vše sdílí jeden malovaný atlas (flora.png) s hustotou texelů figurek. Balvany jdou přes modelářskou dílnu bossů
(creature_sculpt.py) a mají vlastní atlas. Normály listí míří ven z koruny, takže se strom stínuje jako jedna hmota.

  py -3.12 tools/cinematics/flora_sculpt.py <složka>          vyrobí modely (jinak je dělá build.py)
"""
from __future__ import annotations

import json
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "tools" / "art"))

from creature_sculpt import Clay, Studio, smooth, spline, tone, unit  # noqa: E402
from palette import RGB  # noqa: E402

TEXEL = 0.00675
ATLAS = 2048
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16

#: Barvy korun ze hry (nejčastější barva herního modelu).
LEAVES = {"tree_0": (84, 140, 62), "tree_1": (70, 128, 70), "tree_2": (98, 146, 60), "bush": (74, 132, 70),
          "autumn_tree_0": (196, 142, 36), "autumn_tree_1": (184, 88, 32), "autumn_tree_2": (156, 62, 32), "orchard": (92, 150, 62)}
NEEDLES = {"conifer_0": (44, 88, 55), "conifer_1": (50, 99, 60), "conifer_2": (38, 76, 52)}


def ramp(color, steps=6, warm=(1.12, .98, .8)):
    """Stupnice kresby z jedné barvy: stíny do studené, světla do teplé."""
    c = np.array(color, float) / 255
    level = np.linspace(.32, 1.4, steps)[:, None]
    cool, warm = np.array((.86, 1.0, 1.16)), np.array(warm)
    w = np.linspace(0, 1, steps)[:, None]
    return np.clip(c ** 1.05 * level ** .9 * (cool * (1 - w) + warm * w), 0, 1)


# ---- atlas --------------------------------------------------------------------------------------------------------

class Sheet:
    """Atlas: pojmenované výřezy, do kterých se kreslí s průhledností."""

    def __init__(self) -> None:
        self.rgba = np.zeros((ATLAS, ATLAS, 4))
        self.where, self.outline, self.x, self.y, self.row = {}, {}, 0, 0, 0

    def room(self, name: str, w: int, h: int) -> "Canvas":
        if self.x + w + 4 > ATLAS:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        assert self.y + h + 4 <= ATLAS, "atlas je plný"
        x, y = self.x + 2, self.y + 2
        self.x, self.row = self.x + w + 4, max(self.row, h + 4)
        self.where[name] = (x, y, w, h)
        return Canvas(self.rgba[y:y + h, x:x + w])

    def uv(self, name: str, u, v):
        """u doprava, v nahoru (0..1) uvnitř výřezu → souřadnice textury."""
        x, y, w, h = self.where[name]
        u, v = np.clip(u, 0, 1), np.clip(v, 0, 1)
        return np.stack(((x + u * w) / ATLAS, 1 - (y + (1 - v) * h) / ATLAS), -1)

    def star(self, name: str, peaks: int) -> np.ndarray:
        """Obrys chomáče listí jako hvězda: střídavě špičky a zářezy (body −1..1 vůči středu výřezu, 2·peaks)."""
        key = (name, peaks)
        if key not in self.outline:
            x, y, w, h = self.where[name]
            solid = self.rgba[y:y + h, x:x + w, 3] > .5
            angle = np.arange(peaks * 12) / (peaks * 12) * 2 * np.pi
            far = np.linspace(.1, 1, 60)
            u, v = far[:, None] * np.cos(angle), far[:, None] * np.sin(angle)
            hit = solid[np.clip(((1 - v) * h / 2).astype(int), 0, h - 1), np.clip(((1 + u) * w / 2).astype(int), 0, w - 1)]
            reach = np.where(hit, far[:, None], .1).max(0).reshape(peaks, 12)
            tip = reach.argmax(1) + np.arange(peaks) * 12
            points = []
            for a, b in zip(tip, np.roll(tip, -1)):
                between = np.arange(a, b if b > a else b + peaks * 12) % (peaks * 12)
                low = between[reach.ravel()[between].argmin()]
                top = reach.ravel()[a] * 1.02
                for k, r in ((a, top), (low, reach.ravel()[low] * .7 + top * .27)):       # mělčí zářezy: listí, ne ostny
                    points.append((np.cos(angle[k]) * r, np.sin(angle[k]) * r))
            self.outline[key] = np.array(points)
        return self.outline[key]

    def saw(self, name: str, stations: int) -> tuple:
        """Obrys větve: polohy podél osy (0..1) a dosah do obou stran (0..1), střídavě zub a zářez."""
        key = (name, stations)
        if key not in self.outline:
            x, y, w, h = self.where[name]
            solid = self.rgba[y:y + h, x:x + w, 3] > .5
            away = abs(np.arange(h) + .5 - h / 2) / (h / 2)
            upper = np.where(solid[:h // 2], away[:h // 2, None], 0).max(0)
            lower = np.where(solid[h // 2:], away[h // 2:, None], 0).max(0)
            edges = np.linspace(0, w - 1, stations + 1).astype(int)
            t, up, low = [0.], [upper[:4].max()], [lower[:4].max()]
            for k, (a, b) in enumerate(zip(edges, edges[1:])):
                pick = np.max if k % 2 else np.min
                t.append((a + b) / 2 / w), up.append(pick(upper[a:b])), low.append(pick(lower[a:b]))
            t.append(1.), up.append(.02), low.append(.02)
            self.outline[key] = np.array(t), np.array(up), np.array(low)
        return self.outline[key]

    def save(self, path: Path) -> None:
        """Mezery uvnitř chomáčů se vyplní tmavším tónem okolí: listí je z plných plošek s vykrojeným obrysem (průhledné
        karty by se kreslily mnohokrát přes sebe) a mezera působí jako stín v koruně."""
        rgb, solid = self.rgba[..., :3].copy(), self.rgba[..., 3] > .5
        first = solid.copy()
        for _ in range(40):
            total, count = np.zeros_like(rgb), np.zeros(solid.shape)
            for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
                s = np.roll(solid, step, axis)
                total += np.roll(rgb, step, axis) * s[..., None]
                count += s
            grow = ~solid & (count > 0)
            rgb[grow] = total[grow] / count[grow][:, None]
            solid |= grow
        rgb[~first] *= .5
        data = np.concatenate((rgb, self.rgba[..., 3:]), -1)
        Image.fromarray((np.clip(data, 0, 1) * 255).round().astype(np.uint8), "RGBA").save(path)


class Canvas:
    def __init__(self, pixels) -> None:
        self.p = pixels
        self.h, self.w = pixels.shape[:2]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w] + .5
        self.dither = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w]

    def put(self, mask, color) -> None:
        self.p[mask, :3] = np.broadcast_to(np.asarray(color, float), self.p.shape[:2] + (3,))[mask]
        self.p[mask, 3] = 1

    def tones(self, mask, colors, level) -> None:
        colors = np.asarray(colors)
        k = np.clip(np.floor(level * (len(colors) - 1) + self.dither), 0, len(colors) - 1).astype(int)
        self.put(mask, colors[np.broadcast_to(k, mask.shape)])

    def leaf(self, x, y, angle, length, width, colors, level) -> None:
        """Lístek od řapíku (x, y) směrem angle: špičatý, půlky jinak nasvícené, uprostřed žilka."""
        c, s = np.cos(angle), np.sin(angle)
        dx, dy = self.xx - x, self.yy - y
        u, v = (dx * c + dy * s) / length, (dy * c - dx * s) / width
        shape = np.sin(np.pi * np.clip(u, 0, 1) ** .8) ** .8
        on = (u > 0) & (u < 1) & (abs(v) < shape)
        lit = np.where(v * (1 if c > 0 else -1) < 0, .12, -.1)                      # horní půlka světlejší
        self.tones(on, colors, np.clip(level + lit + .12 * (u - .5), 0, 1))
        self.tones(on & (abs(v) < .16) & (u < .85), colors, np.full(u.shape, np.clip(level - .22, 0, 1)))


def leaf_card(c: Canvas, rng, colors, level: float, count: int = 34) -> None:
    """Chomáč listí: lístky vyrůstají ze středu a překrývají se, vnitřek tmavší, okraj a vršek světlejší."""
    mid = np.array((c.w / 2, c.h / 2))
    for k in range(count):
        ring = (k / count) ** .6                                     # od okraje ke středu (střed navrch)
        a = k * 2.39996 + rng.normal(0, .25)
        r = (1 - ring) * c.w * .33 + rng.uniform(0, 3)
        x, y = mid + r * np.array((np.cos(a), np.sin(a))) * (1, .92)
        out = r / (c.w * .33)
        long = c.w * rng.uniform(.17, .23)
        c.leaf(x, y, a + rng.normal(0, .45), long, long * rng.uniform(.28, .36), colors,
               np.clip(level - .15 * np.sin(a) * out + .09 * out + rng.uniform(-.13, .13), 0, 1))


def bough(c: Canvas, rng, colors, level: float) -> None:
    """Větev jehličnanu shora: osa zleva (kmen) doprava, boční větvičky s jehlicemi šikmo ke špičce."""
    mid = c.h / 2
    for side in (-1, 1):
        for k in range(17):
            u = .02 + .93 * k / 16
            long = c.h * .55 * (1 - u) ** .62 * rng.uniform(.82, 1.1) + 4
            x0, a = u * c.w * .93, rng.uniform(.62, .84)
            for t in np.linspace(0, 1, int(long / 1.4) + 2):
                x, y = x0 + np.cos(a) * long * t, mid + side * np.sin(a) * long * t
                for way in (-.75, .1, .8):
                    s = np.linspace(0, 1, 7)
                    reach = (6.5 * (1 - .5 * t) + 1.5) * s
                    px = (x + np.cos(side * a + way) * reach).astype(int)
                    py = (y + np.sin(side * a + way) * reach).astype(int)
                    ok = (px >= 0) & (px < c.w) & (py >= 0) & (py < c.h)
                    lv = np.clip(level + .22 * t + .16 * u + (-.1 if way > .5 else .06) + .14 * s + rng.uniform(-.1, .1), 0, 1)
                    tint = np.clip(np.floor(lv * (len(colors) - 1) + rng.random()), 0, len(colors) - 1).astype(int)
                    c.p[py[ok], px[ok], :3] = colors[tint[ok]]
                    c.p[py[ok], px[ok], 3] = 1
    c.put((abs(c.yy - mid) < 1.5) & (c.xx < c.w * .8), (.24, .17, .12))


def frond(c: Canvas, rng, colors) -> None:
    """List kapradí: osa zdola nahoru, zpeřené lístky."""
    mid = c.w / 2
    for k in range(22):
        v = k / 21
        y = c.h * (.97 - .93 * v)
        long = c.w * .47 * np.sin(np.pi * (.16 + .84 * (1 - v)) * .62) ** 1.1 * (1 if v > .1 else .5)
        for side in (-1, 1):
            c.leaf(mid, y, -np.pi / 2 + side * 1.12, long, max(1.7, long * .17), colors, .32 + .36 * v + rng.uniform(-.08, .08))
    c.put((abs(c.xx - mid) < 1.1) & (c.yy > c.h * .08), colors[1])


def bark(c: Canvas, rng, color) -> None:
    """Kůra: propletené svislé rýhy a hřebeny, dole mech. Horní okraj výřezu = vršek kmene; vlevo a vpravo navazuje."""
    colors = ramp(color)
    x, y = c.xx * 2 * np.pi / c.w, c.yy
    lean = .8 * np.sin(y * .031 + 2 * np.sin(x)) + .45 * np.sin(y * .083 + 3 * x)
    weave = lambda n, turn, sway: np.abs(np.sin(n * x / 2 + turn + sway * lean))
    ridge = np.minimum(weave(10, 0, 1.), weave(10, 1.3, -.8) * 1.25)                 # dvě řady rýh se kříží: dlouhé kosočtverce
    ridge = np.minimum(ridge, .35 + np.abs(np.sin(y * .052 + 2.5 * np.sin(2 * x) + 1.3 * np.sin(5 * x + 1))))    # občas příčná prasklina
    slope = np.roll(ridge, -2, 1) - np.roll(ridge, 1, 1)
    level = .13 + .42 * np.clip(ridge * 1.7, 0, 1) + .3 * np.clip(slope, -.35, .45) + .05 * np.sin(y * .7 + 9 * ridge)
    level += .09 * np.sin(2 * x + y * .012) + .06 * np.sin(y * .021 + 3 * x)
    c.tones(np.ones_like(x, bool), colors, np.clip(level, 0, 1))
    blot = np.sin(3 * x + 2 * np.sin(y * .05)) + .7 * np.sin(y * .09 + 5 * x)
    c.tones((y / c.h + .1 * blot > .9) & (ridge > .22), ramp((74, 104, 52)), np.clip(level + .06, 0, 1))


# ---- sítě ---------------------------------------------------------------------------------------------------------

#: Jak se ploška kreslí: pevné těleso, karta s průhledností, vykrojený list (bez průhlednosti, stejný z obou stran).
SOLID, CARD, CUT = 0, 1, 2


class Shape:
    """Sbírá plošky modelu: body, čtyřúhelníky, uv, normály po rozích a ohebnost (sway) bodů. look = SOLID, CARD, nebo CUT."""

    def __init__(self, sheet: Sheet, fine: bool = False) -> None:
        """fine = listí z průhledných karet (jemný obrys, drahé: jen pro stromy těsně u kamery)."""
        self.fine = fine
        self.sheet, self.parts, self.count, self.flare = sheet, [], 0, None

    def add(self, points, quads, uv, normals=None, sway=0., look=SOLID) -> None:
        points = np.asarray(points, float).reshape(-1, 3)
        quads = np.asarray(quads, int).reshape(-1, 4)
        if normals is None:
            corner = points[quads]
            n = unit(np.cross(corner[:, 2] - corner[:, 0], corner[:, 3] - corner[:, 1]))
            normals = np.repeat(n[:, None], 4, 1)
        else:
            normals = np.asarray(normals, float)
            normals = normals[quads] if normals.shape == points.shape else normals.reshape(-1, 4, 3)
        uv = np.asarray(uv, float)
        uv = uv[quads] if uv.shape == (len(points), 2) else uv.reshape(-1, 4, 2)
        self.parts.append((points, quads + self.count, uv, unit(normals), np.broadcast_to(np.asarray(sway, float), len(points)).copy(),
                           np.full(len(quads), look)))
        self.count += len(points)

    def cards(self, name, center, right, up, w, h, normals, sway=1.) -> None:
        """Pole obdélníků s výřezem atlasu: name = jméno, nebo seznam jmen pro každý kus."""
        center, right, up = (np.asarray(a, float) for a in (center, right, up))
        n = len(center)
        r, u = right * (np.broadcast_to(w, n) / 2)[:, None], up * (np.broadcast_to(h, n) / 2)[:, None]
        points = np.stack((center - r - u, center + r - u, center + r + u, center - r + u), 1)
        names = [name] * n if isinstance(name, str) else name
        uv = np.stack([self.sheet.uv(k, np.array((0, 1, 1, 0)), np.array((0, 0, 1, 1))) for k in names])
        normals = np.repeat(np.asarray(normals, float)[:, None], 4, 1)
        self.add(points, np.arange(n * 4).reshape(-1, 4), uv, normals, sway, CARD)

    def clumps(self, names, center, right, up, size, normals, peaks: int) -> None:
        """Chomáče listí jako hvězdicové plošky (obrys podle kresby), uprostřed mírně vyduté."""
        for name, c, r, u, s, n in zip(names, center, right, up, size, normals):
            rim = self.sheet.star(name, peaks)
            m = len(rim)
            points = np.concatenate(([c + np.cross(r, u) * s * .1], c + (rim[:, :1] * r + rim[:, 1:] * u) * s / 2))
            uv = self.sheet.uv(name, np.append(.5, .5 + rim[:, 0] / 2), np.append(.5, .5 + rim[:, 1] / 2))
            k = np.arange(0, m, 2)
            quads = np.stack((np.zeros(len(k), int), 1 + k, 1 + (k + 1) % m, 1 + (k + 2) % m), 1)
            self.add(points, quads, uv, np.broadcast_to(n, points.shape), 1., CUT)

    def tube(self, name, rows, sides=9, wrap=1., sway=0.) -> None:
        """Kmen nebo větev: řádky (x, y, z, poloměr), výřez atlasu obtočený kolem, po délce od spodku výřezu nahoru."""
        rows = np.asarray(rows, float)
        p, r = rows[:, :3], rows[:, 3]
        t = unit(np.gradient(p, axis=0))
        a = unit(np.cross(t, (0., 1, 0) if abs(t[0, 1]) < .8 else (1., 0, 0)))
        b = np.cross(t, a)
        angle = np.linspace(0, 2 * np.pi, sides + 1)
        out = a[:, None] * np.cos(angle)[:, None] + b[:, None] * np.sin(angle)[:, None]
        radius = r[:, None] * (self.flare(p[:, 2:3], angle[None]) if self.flare else 1.)
        points = p[:, None] + out * np.broadcast_to(radius, (len(p), sides + 1))[..., None]
        run = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))))
        v = np.minimum(run / (self.sheet.where[name][3] * TEXEL), 1)
        uv = self.sheet.uv(name, np.broadcast_to(angle / (2 * np.pi) * wrap, points.shape[:2]), np.broadcast_to(v[:, None], points.shape[:2]))
        i = np.arange(len(p) * (sides + 1)).reshape(len(p), -1)
        quads = np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), -1).reshape(-1, 4)
        self.add(points, quads, uv.reshape(-1, 2), out.reshape(-1, 3), sway)

    def save(self, path: Path) -> dict:
        points, quads, uv, normals, sway, look = (np.concatenate(k) for k in zip(*self.parts))
        np.savez_compressed(path, vertices=points.astype("f4"), faces=quads.astype("i4"), uv=uv.astype("f4"),
                            normals=normals.astype("f4"), sway=sway.astype("f4"), look=look.astype("i4"))
        return {"tris": int(len(quads) * 2), "height": round(float(points[:, 2].max()), 2)}


def blob(shape: Shape, name: str, center, radii, rows=6, sides=10, sway=.5) -> None:
    """Kulovitá hmota: tmavé jádro koruny pod chomáči listí, plod, oblázek."""
    lat = np.linspace(-np.pi / 2, np.pi / 2, rows + 1)
    lon = np.linspace(0, 2 * np.pi, sides + 1)
    n = np.stack((np.cos(lat)[:, None] * np.cos(lon), np.cos(lat)[:, None] * np.sin(lon),
                  np.broadcast_to(np.sin(lat)[:, None], (rows + 1, sides + 1))), -1)
    points = np.array(center) + n * np.array(radii)
    i = np.arange((rows + 1) * (sides + 1)).reshape(rows + 1, -1)
    quads = np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), -1).reshape(-1, 4)
    u, v = np.meshgrid(lon / (2 * np.pi), lat / np.pi + .5)
    shape.add(points, quads, shape.sheet.uv(name, u, v).reshape(-1, 2), n.reshape(-1, 3), sway)


def crown(shape: Shape, rng, key: str, lobes, count: int, size, core=.8, loose=.3, peaks=9) -> None:
    """Koruna: chomáče listí po povrchu laloků. Tón podle výšky, natočení a hloubky mezi laloky."""
    lobes = [(np.array(c, float), np.array(r, float)) for c, r in lobes]
    middle = np.mean([c for c, _ in lobes], 0)
    low = min(c[2] - r[2] for c, r in lobes)
    high = max(c[2] + r[2] for c, r in lobes)
    for c, r in lobes:
        blob(shape, f"{key}_core", c, r * core)
    area = np.array([np.prod(r) ** (2 / 3) for _, r in lobes])
    spots, ways, outs = [], [], []
    for (c, r), n in zip(lobes, np.ceil(count * 1.7 * area / area.sum()).astype(int)):
        k = np.arange(n) + .5
        z = 1 - 2 * k / n
        a = k * 2.39996 + rng.uniform(0, 6.3)
        d = unit(np.stack((np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z), 1) + rng.normal(0, .09, (n, 3)))
        p = c + d * r * rng.uniform(.88, 1.02, (n, 1))
        keep = np.min([np.linalg.norm((p - q) / s, axis=1) for q, s in lobes], 0) > .84
        spots.append(p[keep]), ways.append(unit(d / r)[keep]), outs.append(unit(p - middle)[keep])
    p, n, o = np.concatenate(spots), np.concatenate(ways), np.concatenate(outs)
    pick = rng.permutation(len(p))[:count]
    p, n, o = p[pick], n[pick], o[pick]
    m = len(p)
    face = unit(n + rng.normal(0, loose, (m, 3)) + (0, 0, .15))
    side = rng.random(m) < .34                                       # chomáče napříč: na obrysu trčí listí, ne hrana karty
    face[side] = unit(np.cross(n[side], rng.normal(0, 1, (int(side.sum()), 3))))
    right = unit(np.cross(rng.normal(0, .35, (m, 3)) + (0, 0, 1), face))
    up = np.cross(face, right)
    big = rng.uniform(*size, m)
    soft = unit(.62 * n + .5 * o + (0, 0, .12))                       # stínuje se jako jedna hmota s laloky
    lift = np.clip(.5 * (p[:, 2] - low) / (high - low) + .32 * (n[:, 2] * .5 + .5) + .2 * (o * n).sum(1) + rng.normal(0, .09, m), 0, .999)
    names = [f"{key}_{int(v * 3)}{rng.integers(0, 3)}" for v in lift]
    if shape.fine:
        shape.cards(names, p, right, up, big, big, soft, 1.)
    else:
        shape.clumps(names, p, right, up, big, soft, peaks)


def trunk(shape: Shape, rng, height: float, radius: float, lobes) -> None:
    """Kmen s kořenovými náběhy a větvemi, které míří do laloků koruny."""
    bend = rng.normal(0, .05, 2)
    line = spline([(0, 0, -.5, radius * 1.25), (0, 0, 0, radius * 1.12), (bend[0], bend[1], height * .35, radius * .74),
                   (-bend[0], bend[1] * .5, height * .75, radius * .6), (0, 0, height * 1.15, radius * .42)], 9)
    phase = rng.uniform(0, 6.3)
    shape.flare = lambda z, a: 1 + np.clip(.45 - z, 0, .6) ** 1.5 * (1.5 + 1.6 * np.cos(a * 5 + phase))
    shape.tube("bark", line, 10)
    shape.flare = None
    for c, r in lobes[1:]:
        start = np.array((0, 0, height * rng.uniform(.62, .85)))
        end = np.array(c, float) - (0, 0, r[2] * .3)
        shape.tube("bark", spline([(*start, radius * .34), (*(start * .5 + end * .5 + (0, 0, -.06)), radius * .26), (*end, radius * .14)], 5), 6, .6)


def broadleaf(sheet, name, variant, *, height, base, wide, lod=0, fine=False) -> Shape:
    """Listnáč: 7 laloků v obrysu herního modelu (výška, spodek koruny, poloměr)."""
    rng = np.random.default_rng(zlib.crc32(f"{name}{variant}".encode()))
    shape = Shape(sheet, fine)
    tall = height - base
    lobes = [((0, 0, base + tall * .52), (wide * .74, wide * .7, tall * .44))]
    turn = rng.uniform(0, 6.3)
    for k in range(4):
        a = turn + k * 1.571 + rng.normal(0, .22)
        r = wide * rng.uniform(.4, .5)
        out = wide * .96 - r
        lobes.append(((np.cos(a) * out, np.sin(a) * out, base + tall * rng.uniform(.27, .5)), (r, r, r * rng.uniform(.78, .95))))
    for k in range(2):
        a = turn + .8 + k * 3.1
        r = wide * rng.uniform(.4, .5)
        lobes.append(((np.cos(a) * wide * .3, np.sin(a) * wide * .3, height - r * .84), (r, r, r * .84)))
    trunk(shape, rng, base + tall * .2, wide * .15 + .03, lobes if not lod else lobes[:1])
    crown(shape, rng, name, lobes, 330 if not lod else 170, (.4, .6) if not lod else (.5, .7), peaks=7 if not lod else 9)
    return shape


def conifer(sheet, name, variant, *, height, wide, lod=0, fine=False) -> Shape:
    """Jehličnan: patra převislých větví, které se k vrcholu zkracují, uvnitř tma."""
    rng = np.random.default_rng(zlib.crc32(f"{name}{variant}".encode()))
    shape = Shape(sheet, fine)
    shape.flare = lambda z, a: 1 + np.clip(.3 - z, 0, .5) * (1.4 + .9 * np.cos(a * 4))
    shape.tube("bark", spline([(0, 0, -.5, .16), (0, 0, 0, .14), (0, 0, height * .5, .08), (0, 0, height * .9, .012)], 7), 8)
    shape.flare = None
    skirt, low = height * .2, height * .235                       # níž herní model také nesahá: záběry pod větvemi zůstanou volné
    tiers = 13 if not lod else 11
    for z, r in ((low + .12, .44), (height * .36, .24)):                                       # tmavý vnitřek (špička je jen z větví)
        shape.tube(f"{name}_core", [(0, 0, z, wide * r), (0, 0, z + (height - z) * .5, wide * r * .42), (0, 0, height * (.84 if not lod else .7), .01)], 9, 1., .2)
    stations = 3 if fine else 6 if not lod else 3
    i0 = np.arange((stations + 2) * 3).reshape(-1, 3)
    quads = np.stack((i0[:-1, :-1], i0[1:, :-1], i0[1:, 1:], i0[:-1, 1:]), -1).reshape(-1, 4)
    for k in range(tiers):
        f = k / (tiers - 1)
        z = low + (height * .93 - low) * f ** .92
        long = wide * 1.04 * (1 - f) ** .82 + .13
        n = max(5, int(round((9 if not lod else 6) * (1 - .45 * f))))
        turn = rng.uniform(0, 6.3)
        for i in range(n):
            a = turn + i * 2 * np.pi / n + rng.normal(0, .13)
            r = long * rng.uniform(.78, 1.02)
            out, side = np.array((np.cos(a), np.sin(a), 0)), np.array((-np.sin(a), np.cos(a), 0))
            tint = int(np.clip(1.5 * f + rng.uniform(0, 1.4), 0, 2))
            name_ = f"{name}_{tint}{rng.integers(0, 2)}"
            t, high_, low_ = sheet.saw(name_, stations) if not fine else (np.linspace(0, 1, 5), np.ones(5), np.ones(5))
            drop = r * rng.uniform(.26, .62) * (1 - .45 * f)
            stem = np.array((0, 0, z + rng.uniform(-.55, .55 * (1 - f)) * (height * .75 / tiers)))         # patra se prolínají
            axis = stem + out * (t * r)[:, None] + np.array((0, 0, 1)) * (.1 * r * np.sin(t * 2.4) - drop * t ** 1.7 + .07 * r * t ** 5)[:, None]
            half = r * rng.uniform(.32, .42) + .05 + .04 * f
            left, right = side * half + (0, 0, half * .42), side * half - (0, 0, half * .42)           # boky větve visí jako stříška
            points = np.stack((axis - left * low_[:, None], axis, axis + right * high_[:, None]), 1)
            points[..., 2] = skirt + np.logaddexp(0, (points[..., 2] - skirt) * 14) / 14
            uv = sheet.uv(name_, np.broadcast_to(t[:, None], (len(t), 3)), np.stack((.5 - low_ / 2, np.full(len(t), .5), .5 + high_ / 2), 1))
            nor = np.stack((out * .75 - side * .5 + (0, 0, .55), out * .6 + (0, 0, .85), out * .75 + side * .5 + (0, 0, .55)))
            nor = np.broadcast_to(nor, (len(t), 3, 3)) + out * (t * .5)[:, None, None]
            shape.add(points, quads, uv.reshape(-1, 2), nor.reshape(-1, 3), np.repeat(t * .8, 3), CARD if fine else CUT)
    tip = np.array([(0, 0, height * .86), (0, 0, height * .88)])
    shape.cards(f"{name}_20", tip, np.array([(0, 0, 1.)] * 2), np.array([(1., 0, 0), (0, 1., 0)]), .4, .24, np.array([(0, 0, 1.)] * 2), .6)
    return shape


def bush(sheet, variant, lod=0, fine=False) -> Shape:
    rng = np.random.default_rng(710 + variant)
    shape = Shape(sheet, fine)
    lobes = [((0, 0, .24), (.34, .33, .34))]
    for k in range(4):
        a = k * 1.571 + rng.uniform(0, .9)
        r = rng.uniform(.19, .26)
        lobes.append(((np.cos(a) * .27, np.sin(a) * .27, rng.uniform(.13, .34)), (r, r, r * .95)))
    crown(shape, rng, "bush", lobes, 110 if not lod else 40, (.2, .32) if not lod else (.34, .46), core=.78)
    return shape


def orchard(sheet, name, fruit, height, variant) -> Shape:
    rng = np.random.default_rng(zlib.crc32(f"{name}{variant}".encode()))
    shape = Shape(sheet)
    base = height * .42
    lobes = [((0, 0, base + .45), (.42, .42, .42))]
    for k in range(4):
        a = k * 1.571 + rng.uniform(0, .6)
        lobes.append(((np.cos(a) * .33, np.sin(a) * .33, base + rng.uniform(.28, .5)), (.3, .3, .28)))
    lobes.append(((0, 0, height - .26), (.32, .32, .26)))
    trunk(shape, rng, base + .1, .11, lobes)
    crown(shape, rng, "orchard", lobes, 190, (.28, .4))
    for _ in range(16):
        c, r = lobes[rng.integers(1, len(lobes))]
        d = unit(rng.normal(0, 1, 3) + (0, 0, -.2))
        blob(shape, fruit, np.array(c) + d * np.array(r) * 1.14, (.055, .055, .05), 4, 7)
    return shape


# ---- drobnosti ----------------------------------------------------------------------------------------------------

def tuft(sheet, rng, blades: int, height, spread: float, key="blade", lean=.5) -> Shape:
    """Trs trávy: prohnutá stébla ze tří dílů, u kořene tmavá, ke špičce světlá. Normály míří vzhůru jako u země."""
    shape = Shape(sheet)
    t = np.array((0, .42, .78, 1.) if height[1] > .25 else (0, .55, 1.))             # nízká tráva vystačí se dvěma díly
    n = len(t)
    i = np.arange(2 * n).reshape(n, 2)
    quads = np.stack((i[:-1, 0], i[:-1, 1], i[1:, 1], i[1:, 0]), -1)
    for _ in range(blades):
        a, face = rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        root = np.array((np.cos(a), np.sin(a), 0)) * spread * np.sqrt(rng.random())
        turn = a + rng.normal(0, .5)
        way = np.array((np.cos(turn), np.sin(turn), 0))
        h = rng.uniform(*height)
        bow = lean * h * rng.uniform(.3, 1.1)
        axis = root + way * (bow * t ** 1.9)[:, None] + np.array((0, 0, 1)) * (h * (t - .16 * t ** 3))[:, None]
        wide = np.array((np.cos(face), np.sin(face), 0)) * (rng.uniform(.011, .019) * np.interp(t, (0, .42, .78, 1.), (.8, 1, .62, .05)))[:, None]
        uv = sheet.uv(key, np.full((n, 2), rng.uniform(.02, .98)), np.repeat(t[:, None], 2, 1))
        shape.add(np.stack((axis - wide, axis + wide), 1), quads, uv.reshape(-1, 2),
                  np.broadcast_to((way[0] * .35, way[1] * .35, 1.), (2 * n, 3)), np.repeat(t ** 1.6, 2))
    return shape


def flower(sheet, rng, petals: str, stems: int, height=(.16, .3)) -> Shape:
    shape = tuft(sheet, rng, 5, (.08, .16), .06)
    for _ in range(stems):
        a = rng.uniform(0, 6.3)
        root = np.array((np.cos(a), np.sin(a), 0)) * .1 * rng.random()
        head = root + np.array((np.cos(a) * .05, np.sin(a) * .05, rng.uniform(*height)))
        side = np.array((.005, .003, 0))
        shape.add([root - side, root + side, head + side, head - side], [(0, 1, 2, 3)],
                  sheet.uv("blade", np.full(4, .5), np.array((.2, .2, .7, .7))), np.broadcast_to((0, 0, 1.), (4, 3)), (0, 0, .8, .8))
        size = rng.uniform(.06, .085)
        n = unit(np.array((np.cos(a) * .5, np.sin(a) * .5, 1)))
        x = unit(np.cross(n, (np.sin(a), 1.3, 0)))
        y = np.cross(n, x)
        shape.cards(petals, [head], [x], [y], size, size, [n], .8)
        shape.cards(petals, [head + (0, 0, .004)], [unit(x + y)], [unit(y - x)], size * .72, size * .72, [n], .8)
    return shape


def fern(sheet, rng) -> Shape:
    shape = Shape(sheet)
    n = int(rng.integers(6, 9))
    t = np.linspace(0, 1, 5)
    i = np.arange(10).reshape(5, 2)
    quads = np.stack((i[:-1, 0], i[:-1, 1], i[1:, 1], i[1:, 0]), -1)
    for k in range(n):
        a = k * 2 * np.pi / n + rng.normal(0, .2)
        out, side = np.array((np.cos(a), np.sin(a), 0)), np.array((-np.sin(a), np.cos(a), 0))
        long = rng.uniform(.34, .52)
        axis = out * (long * t ** 1.1)[:, None] + np.array((0, 0, 1)) * (long * (.95 * t - .82 * t ** 2.4))[:, None]
        points = np.stack((axis - side * long * .2, axis + side * long * .2), 1)
        uv = sheet.uv(f"frond_{rng.integers(0, 2)}", np.broadcast_to((0, 1), (5, 2)), np.repeat(t[:, None], 2, 1))
        shape.add(points, quads, uv.reshape(-1, 2), np.broadcast_to(out * .4 + (0, 0, 1), (10, 3)), np.repeat(t, 2) * .7, CARD)
    return shape


def litter(sheet, rng, count: int, keys) -> Shape:
    """Spadané listí a větvičky ležící na zemi."""
    shape = Shape(sheet)
    p = np.concatenate((rng.normal(0, .17, (count, 2)), rng.uniform(.006, .022, (count, 1))), 1)
    a = rng.uniform(0, 6.3, count)
    right = unit(np.stack((np.cos(a), np.sin(a), rng.normal(0, .16, count)), 1))
    up = unit(np.stack((-np.sin(a), np.cos(a), rng.normal(0, .22, count)), 1))
    size = rng.uniform(.05, .085, count)
    shape.cards([keys[k] for k in rng.integers(0, len(keys), count)], p, right, up, size, size, np.broadcast_to((0, 0, 1.), (count, 3)), 0.)
    for _ in range(int(rng.integers(0, 3))):
        a, long = rng.uniform(0, 6.3), rng.uniform(.1, .22)
        c = np.array((*rng.normal(0, .12, 2), .012))
        d = np.array((np.cos(a), np.sin(a), .04)) * long
        kink = np.array((-np.sin(a), np.cos(a), .1)) * long * .12
        shape.tube("bark", [(*(c - d), .004), (*(c + kink), .008), (*(c + d), .003)], 5, .3)
    return shape


def pebbles(sheet, rng, count: int) -> Shape:
    shape = Shape(sheet)
    for _ in range(count):
        r = .014 + .042 * rng.random() ** 2.2
        blob(shape, f"pebble_{rng.integers(0, 3)}", (*rng.normal(0, .13, 2), r * .35), (r * rng.uniform(.9, 1.4), r, r * .72), 4, 6, 0.)
    return shape


def mushrooms(sheet, rng) -> Shape:
    shape = Shape(sheet)
    for _ in range(int(rng.integers(3, 6))):
        x, y = rng.normal(0, .07, 2)
        h, r = rng.uniform(.05, .11), rng.uniform(.028, .05)
        shape.tube("stalk", [(x, y, -.01, r * .34), (x, y, h * .6, r * .24), (x, y, h, r * .28)], 6)
        blob(shape, "cap", (x, y, h), (r, r, r * .72), 5, 9, 0.)
    return shape


def stump(sheet, rng) -> Shape:
    shape = Shape(sheet)
    phase = rng.uniform(0, 6.3)
    shape.flare = lambda z, a: 1 + np.clip(.26 - z, 0, .4) * (1.3 + 1.5 * np.cos(a * 5 + phase))
    h = rng.uniform(.26, .38)
    shape.tube("bark", [(0, 0, -.15, .23), (0, 0, 0, .22), (0, 0, h * .5, .19), (0, 0, h, .18)], 12)
    a = np.linspace(0, 2 * np.pi, 13)
    rim = np.stack((.18 * np.cos(a), .18 * np.sin(a), np.full(13, h)), 1)
    points = np.concatenate((rim, np.broadcast_to((0, 0, h + .004), (13, 3))))
    uv = np.concatenate((sheet.uv("rings", .5 + .5 * np.cos(a), .5 + .5 * np.sin(a)), np.broadcast_to(sheet.uv("rings", np.array(.5), np.array(.5)), (13, 2))))
    i = np.arange(12)
    shape.add(points, np.stack((i, i + 1, i + 14, i + 13), 1), uv, np.broadcast_to((0, 0, 1.), points.shape))
    return shape


def paint_sheet() -> Sheet:
    rng = np.random.default_rng(77)
    sheet = Sheet()
    for key, color in LEAVES.items():
        colors = ramp(color)
        px = 80 if key != "bush" else 60
        for level in range(3):
            for k in range(3):
                leaf_card(sheet.room(f"{key}_{level}{k}", px, px), rng, colors, .3 + .2 * level, 34 if px == 80 else 26)
        core = sheet.room(f"{key}_core", 128, 96)
        core.put(np.ones((96, 128), bool), colors[0])
        for x, y, a in zip(rng.uniform(0, 128, 230), rng.uniform(0, 96, 230), rng.uniform(0, 6.3, 230)):
            core.leaf(x, y, a, 15, 4.6, colors, rng.uniform(.08, .3))
    for key, color in NEEDLES.items():
        colors = ramp(np.array(color) * 1.12)
        for level in range(3):
            for k in range(2):
                bough(sheet.room(f"{key}_{level}{k}", 150, 108), rng, colors, .16 + .17 * level)
        core = sheet.room(f"{key}_core", 128, 64)
        core.put(np.ones((64, 128), bool), colors[0])
        core.tones((core.xx * 7 + core.yy * 3) % 23 < 7, colors, .06 + .14 * rng.random(core.xx.shape))
    for k in range(2):
        frond(sheet.room(f"frond_{k}", 60, 120), rng, ramp((84, 140, 60)))
    bark(sheet.room("bark", 150, 420), rng, (112, 84, 62))
    # stébla: každý sloupec je jedna barva trávy od tmavého kořene ke světlé špičce
    for name, tints in (("blade", ((104, 128, 50), (120, 140, 56), (92, 122, 52), (138, 146, 66), (112, 134, 48))),
                        ("dry", ((168, 146, 84), (188, 160, 92), (150, 138, 76)))):
        c = sheet.room(name, 60, 48)
        which = rng.integers(0, len(tints), 60)
        for x in range(60):
            colors = ramp(tints[which[x]], 6, (1., 1.02, .86))
            level = np.clip(.06 + .8 * (1 - (np.arange(48) + .5) / 48) + rng.uniform(-.07, .07), 0, 1)
            k = np.floor(level * 5 + BAYER[np.arange(48) % 4, x % 4]).astype(int)
            c.p[:, x, :3], c.p[:, x, 3] = colors[np.clip(k, 0, 5)], 1
    for name, petal, eye in (("white", (.95, .94, .9), (.96, .74, .25)), ("yellow", (.98, .78, .3), (.8, .42, .2)), ("violet", (.62, .42, .82), (.98, .85, .45))):
        c = sheet.room(f"flower_{name}", 24, 24)
        for k in range(6):
            c.leaf(12, 12, k * 1.047 + .3, 11.5, 3.6, np.array(petal) * np.linspace(.7, 1.06, 4)[:, None], .7)
        c.put(np.hypot(c.xx - 12, c.yy - 12) < 2.8, eye)
    for k, color in enumerate(((196, 142, 36), (176, 84, 34), (140, 60, 34), (134, 104, 62), (92, 132, 56))):
        sheet.room(f"fallen_{k}", 20, 20).leaf(1.5, 10, 0., 17, 6.2, ramp(color), .62)
    for k, color in enumerate(((132, 126, 136), (156, 146, 140), (112, 106, 118))):
        c = sheet.room(f"pebble_{k}", 40, 24)
        c.tones(np.ones((24, 40), bool), ramp(color), np.clip(.25 + .5 * (1 - c.yy / 24) + rng.uniform(-.1, .1, (24, 40)), 0, 1))
    for name, color in (("stalk", (222, 206, 176)), ("cap", (176, 66, 44)), ("apple", (204, 58, 42)), ("pear", (216, 166, 54))):
        c = sheet.room(name, 48, 32)
        c.tones(np.ones((32, 48), bool), ramp(color), np.clip(.34 + .42 * (1 - c.yy / 32), 0, 1))
        if name == "cap":
            for x, y in zip(rng.uniform(0, 48, 12), rng.uniform(2, 14, 12)):
                c.put(np.hypot(c.xx - x, c.yy - y) < 1.9, (.95, .92, .84))
    c = sheet.room("rings", 60, 60)
    r = np.hypot(c.xx - 30, c.yy - 30) + 1.2 * np.sin(np.arctan2(c.yy - 30, c.xx - 30) * 3)
    c.tones(np.ones((60, 60), bool), ramp((190, 146, 98)), np.where(r > 26, .1, np.where(np.floor(r / 3.1) % 2 == 0, .56, .74)))
    return sheet


# ---- balvany v modelářské dílně -----------------------------------------------------------------------------------

class _Model:
    """Nejmenší předloha, jakou potřebuje Studio: jedna kost, žádný boss."""
    checks, depth, spec = [], {}, {}

    def __init__(self, name) -> None:
        self.rig, self.parts = name, {"stone": None}


def boulder(folder: Path, name: str, radii, height: float, seed: int) -> dict:
    """Balvan: hmota seříznutá lomovými plochami, praskliny, nahoře mech, který stéká do spár. Jednotka = 1 cm."""
    rng = np.random.default_rng(seed)
    a, b = np.array(radii) * 100
    h = height * 100
    clay = Clay()
    clay.mass("stone", (0, -h * .38, 0), (a * 1.12, h * .72, b * 1.12), 6)
    clay.mass("stone", (a * rng.uniform(.25, .45), -h * .2, b * rng.uniform(-.4, .4)), (a * .66, h * .45, b * .66), 5)
    clay.mass("stone", (-a * rng.uniform(.3, .5), -h * .16, b * rng.uniform(-.4, .4)), (a * .6, h * .4, b * .62), 5)
    for k in range(13):
        turn = k * 2.39996 + rng.uniform(-.3, .3)
        n = unit(np.array((np.cos(turn), -rng.choice((-.05, .08, .2, .4, .9)), np.sin(turn))))
        reach = 1 / np.sqrt((n[0] / a) ** 2 + (n[1] / (h * 1.02)) ** 2 + (n[2] / b) ** 2) * rng.choice((.74, .84, .9, .97))
        clay.cut(lambda x, y, d, n=n, reach=reach: reach - (x * n[0] + (y + h * .06) * n[1] + d * n[2]), 1.2)
    clay.cut(lambda x, y, d: 14 - y, 1)
    # praskliny: pár nakloněných lomových rovin, lehce zvlněných, každá jen v části balvanu
    cracks = [(unit(np.array((rng.normal(), rng.normal() * .55, rng.normal()))), rng.uniform(-.45, .45) * a, rng.uniform(0, 6.3)) for _ in range(6)]
    waves = [(rng.normal(0, 1, 3), rng.uniform(0, 6.3)) for _ in range(9)]

    def field(x, y, d, scale):
        return sum(np.sin(scale * (x * w[0] + y * w[1] * 1.6 + d * w[2]) + p) for w, p in waves) / 4

    def stone(x, y, d):
        shape = np.shape(x)
        x, y, d = (np.ravel(k) for k in (x, y, d))
        n = clay.normal(np.stack((x, y, d), 1), .8)
        up = -n[:, 1]
        strata = np.sin(y * .32 + 1.4 * field(x, y, d, .05))
        wobble = 1.6 * field(x, y, d, .12) + .5 * field(x, y, d, .6)
        gaps = [np.abs(x * c[0] + (y + h * .4) * c[1] + d * c[2] - at + wobble) + np.where(np.sin(x * .05 + d * .06 + y * .04 + p) > -.1, 0, 9)
                for c, at, p in cracks]
        vein = np.min(gaps, 0)
        level = 2.45 + 1.0 * up - .5 * n[:, 0] + .3 * strata + .5 * field(x, y, d, .16) + .22 * field(x, y, d, .5)
        level = np.where(vein < .55, .7, np.where((vein < 1.5) & (up > -.2), level + .8, level))
        level = level - 1.1 * smooth(-7, 4, y)
        ink = tone("night slate dusk ash mist white", level, x + .3 * d, y + d * .5, .6)
        moss = up + .5 * field(x, y, d, .055) + .3 * field(x, y, d, .4) + .4 * field(x, y, d, .85) - .95
        green = tone("forest forest moss leaf", 1.1 + 1.1 * smooth(0, .8, moss) + .7 * field(x, y, d, .5), x, y + d, .8)
        return np.where((moss > 0) | (up > .2) & (vein < 1.6) & (moss > -.25), green, ink).reshape(shape)

    studio = Studio(_Model(name))
    clay.sculpt(studio, stone, step=max(2.6, a / 17))
    sizes = studio.save(folder, 1 / (TEXEL * 100), False)
    # mech z palety je na šedém kameni křiklavý: ztlumí se na odstíny lišejníku
    file = folder / f"{name}.png"
    pixels = np.array(Image.open(file).convert("RGBA"))
    for key, dull in (("forest", (62, 70, 62)), ("moss", (82, 100, 72)), ("leaf", (112, 132, 80))):
        pixels[(pixels[..., :3] == RGB[key]).all(-1), :3] = dull
    Image.fromarray(pixels).save(file)
    return sizes


# ---- výroba -------------------------------------------------------------------------------------------------------

TREES = {"tree_0": (3.42, 1.5, 1.14), "tree_1": (3.66, 1.5, 1.02), "tree_2": (3.36, 1.52, 1.1),
         "autumn_tree_0": (3.23, 1.5, 1.2), "autumn_tree_1": (3.47, 1.5, 1.1), "autumn_tree_2": (3.16, 1.45, 1.2)}
CONIFERS = {"conifer_0": (2.75, 1.0), "conifer_1": (3.35, .95), "conifer_2": (2.95, 1.02)}


def build_all(folder: Path, force: bool = False) -> None:
    """Vyrobí všechny modely; hotové přeskočí, dokud se nezmění tento soubor nebo dílna."""
    folder.mkdir(parents=True, exist_ok=True)
    stamp = folder / "stamp.txt"
    mark = str(zlib.crc32(Path(__file__).read_bytes() + (HERE / "creature_sculpt.py").read_bytes()))
    if not force and stamp.exists() and stamp.read_text() == mark:
        return
    sheet = paint_sheet()
    sheet.save(folder / "flora.png")
    models: dict[str, Shape] = {}
    for name, (height, base, wide) in TREES.items():
        for k in range(3):
            for fine in (False, True):
                models[f"{name}-{k}{'-fine' * fine}"] = broadleaf(sheet, name, k, height=height, base=base, wide=wide, fine=fine)
        models[f"{name}-far"] = broadleaf(sheet, name, 9, height=height, base=base, wide=wide, lod=1)
    for name, (height, wide) in CONIFERS.items():
        for k in range(3):
            for fine in (False, True):
                models[f"{name}-{k}{'-fine' * fine}"] = conifer(sheet, name, k, height=height, wide=wide, fine=fine)
        models[f"{name}-far"] = conifer(sheet, name, 9, height=height, wide=wide, lod=1)
    for k in range(4):
        for fine in (False, True):
            models[f"bush-{k}{'-fine' * fine}"] = bush(sheet, k, fine=fine)
    models["bush-far"] = bush(sheet, 9, 1)
    for k in range(2):
        models[f"orchard_tree_0-{k}"] = orchard(sheet, "orchard_tree_0", "apple", 1.96, k)
        models[f"orchard_tree_1-{k}"] = orchard(sheet, "orchard_tree_1", "pear", 2.2, k)
    rng = np.random.default_rng(5)
    for k in range(4):
        models[f"tuft-{k}"] = tuft(sheet, rng, 15, (.1, .24), .1)
        models[f"tall-{k}"] = tuft(sheet, rng, 20, (.24, .46), .11, lean=.6)
        models[f"litter-{k}"] = litter(sheet, rng, 8, [f"fallen_{i}" for i in (0, 1, 2, 3, 3, 4)])
        models[f"pebbles-{k}"] = pebbles(sheet, rng, 4)
        models[f"fern-{k}"] = fern(sheet, rng)
    for k in range(3):
        models[f"short-{k}"] = tuft(sheet, rng, 14, (.05, .11), .13)
        models[f"dry-{k}"] = tuft(sheet, rng, 11, (.16, .34), .08, "dry", .7)
        models[f"flower_white-{k}"] = flower(sheet, rng, "flower_white", 4)
        models[f"flower_yellow-{k}"] = flower(sheet, rng, "flower_yellow", 4)
        models[f"flower_violet-{k}"] = flower(sheet, rng, "flower_violet", 5)
        models[f"mushroom-{k}"] = mushrooms(sheet, rng)
        models[f"stump-{k}"] = stump(sheet, rng)
    sizes = {name: shape.save(folder / f"{name}.npz") for name, shape in models.items()}
    for k in range(3):
        sizes[f"rock-{k}"] = boulder(folder, f"rock-{k}", (.32, .34), .39, 40 + k)
        sizes[f"rock_big-{k}"] = boulder(folder, f"rock_big-{k}", (.78, .72), .9, 60 + k)
    (folder / "sizes.json").write_text(json.dumps(sizes), encoding="utf8")
    stamp.write_text(mark)


if __name__ == "__main__":
    build_all(Path(sys.argv[1]), force=True)
    print((Path(sys.argv[1]) / "sizes.json").read_text())

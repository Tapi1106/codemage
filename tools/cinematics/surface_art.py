"""Malované povrchy světa ve filmech: trávník, udusaná hlína, dlažba, zdivo, skála, dřevo, tašky, listí, písek a sníh.

Vyvezený svět má jen barvy vrcholů. Každá dlaždice proto nenese barvu, ale násobek barvy plochy (128 = beze změny),
takže dům, cesta i louka zůstanou barevně jako ve hře a dostanou jen kresbu: stébla, kamínky, spáry, léta dřeva.
Dlaždice navazuje sama na sebe, má hustotu texelů jako figurky (TEXEL) a tóny přecházejí uspořádaným rastrem jako
u bossů. Alfa je výška povrchu: podle ní se na rozhraní trávy a cesty prolnou stébla s hlínou (film/surface.py).

  py -3.12 tools/cinematics/surface_art.py <složka>          vyrobí dlaždice (jinak je dělá build.py)
"""
from __future__ import annotations

import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

SIZE = 1024
TEXEL = 0.00675                 # metry na pixel, stejně jako textura figurky (creature_art.TEXEL)
METERS = SIZE * TEXEL           # hrana dlaždice ve světě
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16
YY, XX = np.mgrid[0:SIZE, 0:SIZE]


def noise(rng, cells: int, octaves: int = 3, stretch=(1, 1)) -> np.ndarray:
    """Plynulý šum −1..1, který na okrajích dlaždice navazuje. stretch = kolikrát víc buněk podél (y, x)."""
    total, weight, out = 0., 1., 0.
    for _ in range(octaves):
        ny, nx = max(1, round(cells * stretch[0])), max(1, round(cells * stretch[1]))
        grid = rng.uniform(-1, 1, (ny, nx))
        fy, fx = YY * ny / SIZE, XX * nx / SIZE
        iy, ix = fy.astype(int), fx.astype(int)
        ty, tx = fy - iy, fx - ix
        ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
        a, b = grid[iy % ny, ix % nx], grid[iy % ny, (ix + 1) % nx]
        c, d = grid[(iy + 1) % ny, ix % nx], grid[(iy + 1) % ny, (ix + 1) % nx]
        out = out + weight * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty)
        total, weight, cells = total + weight, weight * .5, cells * 2
    return out / total * 1.6


def steps(value, count: int = 4) -> np.ndarray:
    """Tón 0..1 → count stupňů s uspořádaným rastrem na přechodech."""
    value = np.clip(value, 0, 1) * (count - 1)
    return np.floor(value + np.tile(BAYER, (SIZE // 4, SIZE // 4))) / (count - 1)


class Tile:
    """Plátno dlaždice: rgb = násobek barvy, height = výška 0..1. Všechno kreslení přetéká přes okraj na druhou stranu."""

    def __init__(self, name: str) -> None:
        self.rng = np.random.default_rng(zlib.crc32(name.encode()))
        self.rgb = np.ones((SIZE, SIZE, 3))
        self.height = np.full((SIZE, SIZE), .5)

    def base(self, value, dark, light, count: int = 4) -> None:
        w = steps(value, count)[..., None]
        self.rgb = np.array(dark) * (1 - w) + np.array(light) * w

    def spot(self, x: float, y: float, reach: int):
        """Výřez kolem bodu: indexy s přetečením a souřadnice vůči středu."""
        ix, iy = int(np.floor(x)), int(np.floor(y))
        r = np.arange(-reach, reach + 1)
        return np.ix_((iy + r) % SIZE, (ix + r) % SIZE), r[None, :] - (x - ix) + .5, r[:, None] - (y - iy) + .5

    def put(self, where, mask, color, height=None) -> None:
        patch = self.rgb[where]
        patch[mask] = np.broadcast_to(np.asarray(color, float), patch.shape)[mask]
        self.rgb[where] = patch
        if height is not None:
            h = self.height[where]
            h[mask] = np.broadcast_to(np.asarray(height, float), h.shape)[mask]
            self.height[where] = h

    def scale(self, where, mask, factor) -> None:
        patch = self.rgb[where]
        patch[mask] = patch[mask] * np.asarray(factor, float)
        self.rgb[where] = patch

    def blade(self, x, y, angle, length, width, tones, height=.7, bend=0.) -> None:
        """Stéblo nebo stonek: zužuje se ke špičce, tones = barvy od kořene ke špičce."""
        n = max(3, int(length * 1.5))
        t = np.linspace(0, 1, n)
        a = angle + bend * t
        px = x + np.cumsum(np.cos(a)) * length / n
        py = y + np.cumsum(np.sin(a)) * length / n
        tones = np.asarray(tones, float)
        color = tones[np.minimum((t * len(tones)).astype(int), len(tones) - 1)]
        wide = np.maximum(0, np.round(width * (1 - t) ** .7 / 2 - .2)).astype(int)
        for k in range(-int(width), int(width) + 1):
            on = abs(k) <= wide
            ox, oy = (0, k) if abs(np.cos(angle)) > .7 else (k, 0)
            xx, yy = np.floor(px[on] + ox).astype(int) % SIZE, np.floor(py[on] + oy).astype(int) % SIZE
            self.rgb[yy, xx] = color[on]
            self.height[yy, xx] = height

    def pebble(self, x, y, rx, ry, angle, tone, height=.8) -> None:
        """Kamínek: stín vpravo dole, světlá hrana vlevo nahoře."""
        where, dx, dy = self.spot(x, y, int(max(rx, ry)) + 3)
        c, s = np.cos(angle), np.sin(angle)
        def inside(ox=0., oy=0., grow=0.):
            u, v = (dx - ox) * c + (dy - oy) * s, (dy - oy) * c - (dx - ox) * s
            return (u / (rx + grow)) ** 2 + (v / (ry + grow)) ** 2 < 1
        body = inside()
        self.scale(where, inside(1.6, 1.8, .8) & ~body, .62)
        tone = np.asarray(tone, float)
        self.put(where, body, tone, height)
        if rx > 2.2:
            self.put(where, body & ~inside(-rx * .22, -ry * .3), tone * .8, height)
            self.put(where, body & ~inside(rx * .3, ry * .36), tone * 1.18, height)

    def crack(self, x, y, angle, length, dark=.6, light=1.15, wander=.35, fork=.12) -> None:
        """Prasklina: tmavá čára se světlou hranou pod sebou, občas se rozdvojí."""
        while length > 0:
            angle += self.rng.normal(0, wander)
            x, y = x + np.cos(angle), y + np.sin(angle)
            ix, iy = int(x) % SIZE, int(y) % SIZE
            self.rgb[iy, ix] = np.minimum(self.rgb[iy, ix], dark)
            self.height[iy, ix] = .2
            if self.rgb[(iy + 1) % SIZE, ix].min() > dark:
                self.rgb[(iy + 1) % SIZE, ix] = np.maximum(self.rgb[(iy + 1) % SIZE, ix], light)
            if self.rng.random() < fork * .1:
                self.crack(x, y, angle + self.rng.choice((-1, 1)) * .9, length * .45, dark, light, wander, 0)
            length -= 1

    def many(self, count: int):
        """count náhodných bodů: (x, y, náhoda, náhoda)."""
        return zip(self.rng.uniform(0, SIZE, count), self.rng.uniform(0, SIZE, count), self.rng.random(count), self.rng.random(count))

    def save(self, folder: Path, name: str) -> None:
        mean = self.rgb.mean((0, 1))
        rgb = self.rgb / (mean @ (.3, .59, .11))                      # průměrný jas 1: dlaždice barvu plochy nemění
        data = np.concatenate([np.clip(rgb * 128, 0, 255), np.clip(self.height, 0, 1)[..., None] * 254 + 1], axis=2)
        Image.fromarray(data.round().astype(np.uint8), "RGBA").save(folder / f"{name}.png")


GREEN = np.array(((.56, .66, .60), (.74, .82, .72), (.92, .97, .84), (1.12, 1.13, .94), (1.34, 1.30, 1.02), (1.55, 1.48, 1.10)))


def grass(t: Tile) -> None:
    """Trávník: hustá stébla v pramenech, jetel, suchá stébla, spadané lístky a drobné kvítky."""
    big = noise(t.rng, 5, 3)
    t.base(.5 + .5 * noise(t.rng, 40, 2), GREEN[0], GREEN[1], 3)
    t.height[:] = .25 + .1 * big
    turn = noise(t.rng, 7, 2) * 1.5
    for layer in range(4):
        for x, y, a, b in t.many(5200 if layer < 3 else 2600):
            iy, ix = int(y) % SIZE, int(x) % SIZE
            tone = np.clip(layer * .85 + .8 * big[iy, ix] + a * 1.4 - .3, 0, 3.4)
            k = int(tone)
            angle = -np.pi / 2 + turn[iy, ix] + (b - .5) * 1.5
            t.blade(x, y, angle, 9 + 13 * a, 2.4 if b > .35 else 1.4, GREEN[[k, k + 1, k + 1, min(5, k + 2)]], .45 + .12 * layer, (b - .5) * .9)
    for x, y, a, b in t.many(70):                                   # trsy jetele
        for _ in range(int(5 + 9 * a)):
            cx, cy = x + t.rng.normal(0, 13), y + t.rng.normal(0, 13)
            for k in range(3):
                angle = k * 2.094 + b * 6
                where, dx, dy = t.spot(cx + 3.1 * np.cos(angle), cy + 3.1 * np.sin(angle), 4)
                r = np.hypot(dx, dy)
                t.scale(where, (r < 3.6) & (dx + dy > 1.5), .8)
                t.put(where, r < 2.9, (.78, 1.06, 1.0), .75)
                t.put(where, (r < 2.9) & (dx + dy < -1.4), (1.0, 1.3, 1.15), .75)
    for x, y, a, b in t.many(320):                                  # suchá stébla
        t.blade(x, y, a * 6.3, 10 + 14 * b, 1.4, ((1.25, 1.02, .8), (1.65, 1.3, .95)), .8, (a - .5))
    for x, y, a, b in t.many(70):                                   # spadané lístky
        where, dx, dy = t.spot(x, y, 8)
        c, s = np.cos(a * 6.3), np.sin(a * 6.3)
        u, v = dx * c + dy * s, dy * c - dx * s
        leaf = (u / 6) ** 2 + (v / (2.9 * (1 - .3 * u / 6))) ** 2 < 1
        t.scale(where, np.roll(leaf, 2, 0) & ~leaf, .6)
        warm = np.array(((1.75, 1.05, .75), (1.5, .8, .6), (1.7, 1.35, .7))[int(b * 3)])
        t.put(where, leaf, warm, .85)
        t.put(where, leaf & (abs(v) < .6), warm * .72, .85)
    for x, y, a, b in t.many(60):                                   # kvítky
        for k in range(5):
            angle = k * 1.2566 + a * 6
            where, dx, dy = t.spot(x + 2.6 * np.cos(angle), y + 2.6 * np.sin(angle), 3)
            t.put(where, np.hypot(dx, dy) < 1.7, (2.0, 1.85, 1.99) if b < .6 else (1.9, 1.6, .9), .9)
        where, dx, dy = t.spot(x, y, 2)
        t.put(where, np.hypot(dx, dy) < 1.3, (1.9, 1.35, .6), .9)


def dirt(t: Tile) -> None:
    """Udusaná cesta: skvrny vlhčí a sušší hlíny, kamínky, hrudky, praskliny a pár stébel."""
    big = noise(t.rng, 6, 4)
    fine = noise(t.rng, 60, 2)
    t.base(.5 + .42 * big + .22 * fine, (.74, .72, .72), (1.2, 1.2, 1.16), 6)
    t.height[:] = .5 + .18 * big + .08 * fine
    for x, y, a, b in t.many(1500):                                # drobné hrudky
        where, dx, dy = t.spot(x, y, 4)
        r = np.hypot(dx, dy * (1.2 + b))
        size = 1.3 + 2 * a
        t.scale(where, (r < size) & (dy > .2), .82)
        t.scale(where, (r < size) & (dy < -.4), 1.14)
    for x, y, a, b in t.many(26):
        t.crack(x, y, a * 6.3, 25 + 60 * b, .66, 1.1)
    for x, y, a, b in t.many(620):
        r = 1.6 + 7.5 * a ** 5 + 1.6 * b
        grey = .9 + .5 * t.rng.random()
        t.pebble(x, y, r, r * (.62 + .3 * b), b * 3.1, (grey, grey * 1.02, grey * (1.05 + .15 * b)))
    for x, y, a, b in t.many(130):
        t.blade(x, y, a * 6.3, 7 + 16 * b, 1.4, ((.95, .82, .62), (1.4, 1.22, .92)), .8, a - .5)


def cobble(t: Tile) -> None:
    """Dlažba z nepravidelných kamenů: hluboké spáry s hlínou a mechem, otlučené hrany, praskliny."""
    n = 15
    cell = SIZE / n
    pts = np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing="ij"), -1) + .5 + t.rng.uniform(-.27, .27, (n, n, 2))
    wobble_y, wobble_x = noise(t.rng, 40, 2) * 3.2, noise(t.rng, 40, 2) * 3.2
    fy, fx = (YY + wobble_y) / cell, (XX + wobble_x) / cell
    iy, ix = np.floor(fy).astype(int), np.floor(fx).astype(int)
    near, second = np.full((SIZE, SIZE), 9.), np.full((SIZE, SIZE), 9.)
    owner = np.zeros((SIZE, SIZE), int)
    vy, vx = np.zeros((SIZE, SIZE)), np.zeros((SIZE, SIZE))
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cy, cx = iy + oy, ix + ox
            p = pts[cy % n, cx % n] + np.stack((cy - cy % n, cx - cx % n), -1)
            dy, dx = fy - p[..., 0], fx - p[..., 1]
            d = np.maximum(np.hypot(dy, dx), .92 * np.maximum(abs(dy), abs(dx)) * 1.18)           # mezi kruhem a čtvercem
            closer = d < near
            second = np.where(closer, near, np.minimum(second, d))
            owner = np.where(closer, (cy % n) * n + cx % n, owner)
            vy, vx = np.where(closer, dy, vy), np.where(closer, dx, vx)
            near = np.where(closer, d, near)
    edge = (second - near) * cell
    tone = t.rng.uniform(.8, 1.2, n * n)[owner]
    hue = t.rng.uniform(-.05, .05, n * n)[owner]
    grain = noise(t.rng, 50, 3)
    value = steps(.45 + .5 * (tone - .8) / .4 + .22 * grain + .16 * noise(t.rng, 9, 2), 6)
    body = .72 + .5 * value
    slope = -(vy + vx)                                              # hrana ke světlu vlevo nahoře
    body = np.where((edge < 7) & (slope > .12), body * 1.16, np.where((edge < 7) & (slope < -.12), body * .84, body))
    t.rgb = np.stack((body * (1 + hue), body, body * (1 - hue)), -1)
    t.height = np.clip(.45 + edge / 30, 0, .95)
    joint = edge < 2.6 + 1.2 * grain
    soil = steps(.5 + .5 * noise(t.rng, 70, 1), 3)[..., None] * .2 + np.array((.5, .47, .46))
    moss = noise(t.rng, 8, 3) > .28
    t.rgb[joint] = soil[joint]
    green = joint & moss | (edge < 5 + 3 * grain) & moss & (grain > .1)
    t.rgb[green] = (np.array((.5, .72, .42)) + .24 * steps(.5 + .7 * grain, 3)[..., None])[green]
    t.height[joint] = .12
    for x, y, a, b in t.many(26):
        t.crack(x, y, a * 6.3, 22 + 45 * b, .6, 1.12)
    for x, y, a, b in t.many(240):
        t.pebble(x, y, 1.4 + 1.6 * a, 1.2 + b, 0, (.95, .92, .9))


def masonry(t: Tile) -> None:
    """Zdivo z kvádrů v řádcích: spáry, zkosené hrany, otluky v rozích, výkvěty a mech ve spárách."""
    rng = t.rng
    grain, big = noise(rng, 48, 3), noise(rng, 6, 3)
    cuts = np.concatenate(([0], np.cumsum(rng.uniform(.8, 1.2, 19))))
    rows = np.round(cuts / cuts[-1] * SIZE).astype(int)
    t.base(.5 + .3 * grain, (.52, .5, .5), (.66, .64, .62), 3)
    t.height[:] = .1
    for a, b in zip(rows, rows[1:]):
        x, stop = rng.integers(0, 60), None
        widths = rng.uniform(62, 132, 40)
        run = np.cumsum(widths)
        run = run[run < SIZE - 50]
        edges = np.concatenate(([0], run, [SIZE])).astype(int)
        for left, right in zip(edges, edges[1:]):
            h, w = b - a, right - left
            yy, xx = np.mgrid[0:h, 0:w]
            ys, xs = (yy + a) % SIZE, (xx + left + x) % SIZE
            wave = 1.1 * grain[ys, xs]
            inner = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) + wave
            corner = np.minimum(xx, w - 1 - xx) + np.minimum(yy, h - 1 - yy) + 2.5 * wave
            stone = (inner > 1.8) & (corner > rng.uniform(4, 11))
            base = rng.uniform(.88, 1.1)
            tint = 1 + rng.uniform(-.035, .035) * np.array((1, 0, -1))
            level = steps_at(.5 + .28 * grain[ys, xs] + .28 * big[ys, xs] - .22 * (yy / h - .5), 5, ys, xs)
            tone = base * (.84 + .32 * level)
            tone = np.where((inner < 4.6) & ((yy < 5) | (xx < 5)), tone * 1.16, tone)
            tone = np.where((inner < 4.6) & ((h - yy < 6) | (w - xx < 6)), tone * .82, tone)
            block = t.rgb[ys, xs]
            block[stone] = (tone[..., None] * tint)[stone]
            t.rgb[ys, xs] = block
            high = t.height[ys, xs]
            high[stone] = .6 + .2 * level[stone]
            t.height[ys, xs] = high
            if rng.random() < .2:
                t.crack(left + x + w * rng.random(), a + 3, 1.57 + rng.normal(0, .5), h * rng.uniform(.5, 1.1), .6, 1.14)
            for _ in range(rng.integers(0, 4)):                    # otluky a důlky
                cx, cy = left + x + rng.uniform(5, w - 5), a + rng.uniform(5, h - 5)
                where, dx, dy = t.spot(cx, cy, 6)
                r = np.hypot(dx, dy * 1.3) + 1.2 * rng.normal(0, .5, (13, 13))
                size = rng.uniform(1.5, 4.5)
                t.scale(where, r < size, .78)
                t.scale(where, (r >= size) & (r < size + 1.2) & (dy > 0), 1.16)
    moss = (noise(rng, 7, 3) > .34) & (t.height < .2 + .1 * grain)
    t.rgb[moss] = (np.array((.44, .62, .38)) + .2 * steps(.5 + .7 * grain, 3)[..., None])[moss]


def steps_at(value, count, ys, xs):
    value = np.clip(value, 0, 1) * (count - 1)
    return np.floor(value + BAYER[ys % 4, xs % 4]) / (count - 1)


def rock(t: Tile) -> None:
    """Skála a otesaný kámen bez spár: lomové plošky jako u golemů, praskliny, důlky, lišejník."""
    big, grain = noise(t.rng, 6, 4), noise(t.rng, 44, 3)
    strata = noise(t.rng, 5, 3, (3.2, .8))
    facet = np.zeros((SIZE, SIZE))
    for n, weight in ((7, .6), (17, .4)):                            # lom: nepravidelné plošky, každá jinak natočená ke světlu
        pts = t.rng.uniform(0, 1, (n, n, 2))
        lean = t.rng.normal(0, 1, (n, n, 2))
        fy, fx = YY * n / SIZE + 1.3 * noise(t.rng, 9, 2) * .3, XX * n / SIZE + 1.3 * noise(t.rng, 9, 2) * .3
        iy, ix = np.floor(fy).astype(int), np.floor(fx).astype(int)
        near, value = np.full((SIZE, SIZE), 99.), np.zeros((SIZE, SIZE))
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                cy, cx = iy + oy, ix + ox
                p, q = pts[cy % n, cx % n], lean[cy % n, cx % n]
                dy, dx = fy - cy - p[..., 0], fx - cx - p[..., 1]
                d = abs(dy) * .9 + abs(dx) * 1.1
                closer = d < near
                value = np.where(closer, .42 * q[..., 0] + .5 * (q[..., 1] * dx - dy * .7), value)
                near = np.where(closer, d, near)
        facet += weight * value
    t.base(.5 + .16 * big + .12 * strata + .12 * grain + .42 * facet, (.66, .65, .7), (1.32, 1.3, 1.24), 7)
    t.height[:] = .5 + .25 * big
    for x, y, a, b in t.many(64):
        t.crack(x, y, a * 6.3, 25 + 90 * b * b, .55, 1.3, .28)
    for x, y, a, b in t.many(420):
        where, dx, dy = t.spot(x, y, 5)
        r = np.hypot(dx, dy)
        size = .9 + 2.6 * a * a
        t.scale(where, r < size, .8)
        t.scale(where, (r >= size) & (r < size + 1) & (dy > .4), 1.14)
    for x, y, a, b in t.many(26):                                   # lišejník
        where, dx, dy = t.spot(x, y, 16)
        r = np.hypot(dx, dy) + 4 * np.sin(np.arctan2(dy, dx) * 5 + a * 6) * b + t.rng.normal(0, 1.3, dx.shape[-1:] * 2)
        t.scale(where, r < 5 + 6 * a, (1.1, 1.16, .92))


def wood(t: Tile) -> None:
    """Dřevo: léta podél osy v (na výšku dlaždice), suky, trhliny a otřené hrany."""
    warp = noise(t.rng, 4, 2, (.5, 2)) * 14
    rng = t.rng
    line = rng.uniform(-1, 1, SIZE // 4)
    x = (XX + warp) / 4.0
    ix = np.floor(x).astype(int)
    fx = x - ix
    streak = line[ix % len(line)] * (1 - fx) + line[(ix + 1) % len(line)] * fx
    slow = noise(rng, 8, 2, (.4, 2.4))
    long = noise(rng, 70, 2, (.09, 1))
    t.base(.5 + .26 * streak + .24 * slow + .3 * long, (.72, .7, .68), (1.24, 1.22, 1.16), 6)
    for x, y, a, b in t.many(44):                                  # suky
        where, dx, dy = t.spot(x, y, 20)
        r = np.hypot(dx * 1.7, dy) + rng.normal(0, .3, (41, 41))
        size = 4 + 5 * a
        t.scale(where, (r < size * 1.9) & (np.floor(r / 2.2) % 2 == 0), .84)
        t.put(where, r < size * .8, (.6, .55, .52), .4)
        t.put(where, r < size * .42, (.46, .42, .4), .3)
    for x, y, a, b in t.many(90):
        t.crack(x, y, 1.5708 + (a - .5) * .1, 30 + 90 * b, .56, 1.14, .03, 0)


def roof(t: Tile) -> None:
    """Střešní tašky v řadách: každá trochu jinak tmavá, pod okrajem stín, tu a tam mech."""
    rows, cols = 24, 20
    h, w = SIZE / rows, SIZE / cols
    row = np.floor(YY / h).astype(int)
    shift = (row % 2) * .5
    u = XX / w + shift
    col = np.floor(u).astype(int) % cols
    tone = t.rng.uniform(.84, 1.16, (rows, cols))[row % rows, col]
    fu, fv = u % 1, YY / h - row
    lip = 1 - .3 * (abs(fu - .5) * 2) ** 3.2 - fv                  # zaoblený spodní okraj
    drop = t.rng.uniform(0, .1, (rows, cols))[row % rows, col]
    grain = noise(t.rng, 46, 3)
    level = steps(.42 + .4 * fv + .24 * grain, 5)
    body = tone * (.82 + .4 * level)
    body = np.where((lip - drop < .12) & (lip - drop > 0), body * 1.2, body)
    body = np.where(lip - drop < 0, .5, body)
    body = np.where((abs(fu - .5) > .47), body * .62, body)
    t.rgb = np.repeat(body[..., None], 3, 2)
    moss = (noise(t.rng, 6, 3) > .38) & (fv > .55 + .3 * grain)
    t.rgb[moss] *= np.array((.62, .86, .52))


def leafy(t: Tile) -> None:
    """Živý plot a hustá zeleň: překrývající se lístky."""
    t.base(.5 + .5 * noise(t.rng, 30, 2), (.5, .6, .56), (.66, .74, .64), 3)
    big = noise(t.rng, 9, 2)
    for layer in range(4):
        for x, y, a, b in t.many(2600):
            tone = GREEN[int(np.clip(layer + 1.2 * big[int(y) % SIZE, int(x) % SIZE] + a, 0, 5))]
            where, dx, dy = t.spot(x, y, 9)
            c, s = np.cos(b * 6.3), np.sin(b * 6.3)
            u, v = dx * c + dy * s, dy * c - dx * s
            leaf = (u / 7) ** 2 + (v / 3.6) ** 2 < 1
            t.scale(where, np.roll(leaf, (2, 1), (0, 1)) & ~leaf, .7)
            t.put(where, leaf, tone, .4 + layer * .15)
            t.put(where, leaf & (v < -.4), tone * 1.14, .4 + layer * .15)


def sand(t: Tile) -> None:
    """Písek: vlnky od větru, zrnka, pár mušlí a kamínků."""
    warp = noise(t.rng, 5, 3)
    wave = np.sin((YY / SIZE * 26 + warp * 1.5) * 2 * np.pi)
    t.base(.5 + .22 * wave + .2 * warp + .2 * noise(t.rng, 120, 1), (.86, .85, .84), (1.12, 1.12, 1.1), 5)
    for x, y, a, b in t.many(300):
        t.pebble(x, y, 1.2 + 3 * a ** 3, 1.1 + 2 * a ** 3, b * 3, (.9 + .4 * b,) * 3)


def snow(t: Tile) -> None:
    """Sníh: měkké závěje s modrými stíny a třpytivá zrnka."""
    big, mid = noise(t.rng, 5, 3), noise(t.rng, 18, 2)
    t.base(.55 + .4 * big + .25 * mid, (.82, .88, .97), (1.06, 1.05, 1.03), 5)
    for x, y, a, b in t.many(500):
        where, dx, dy = t.spot(x, y, 1)
        t.put(where, abs(dx) + abs(dy) < 1, (1.25, 1.25, 1.25), .6)
    for x, y, a, b in t.many(60):
        where, dx, dy = t.spot(x, y, 8)
        r = np.hypot(dx, dy * 1.6)
        t.scale(where, (r < 3 + 3 * a) & (dy > 0), (.88, .93, .99))


KINDS = {"grass": grass, "dirt": dirt, "cobble": cobble, "masonry": masonry, "rock": rock, "wood": wood, "roof": roof,
         "leafy": leafy, "sand": sand, "snow": snow}


def build_all(folder: Path, force: bool = False) -> None:
    """Vyrobí dlaždice; hotové přeskočí, dokud se nezmění tento soubor."""
    folder.mkdir(parents=True, exist_ok=True)
    stamp = folder / "stamp.txt"
    mark = str(zlib.crc32(Path(__file__).read_bytes()))
    if not force and stamp.exists() and stamp.read_text() == mark and all((folder / f"{k}.png").exists() for k in KINDS):
        return
    for name, draw in KINDS.items():
        tile = Tile(name)
        draw(tile)
        tile.save(folder, name)
    stamp.write_text(mark)


if __name__ == "__main__":
    build_all(Path(sys.argv[1]), force=True)

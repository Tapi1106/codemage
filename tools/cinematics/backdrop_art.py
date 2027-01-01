"""Malovaná pozadí pro filmy: pásy vzdáleného lesa, skal a kopců, které film/backdrop.py postaví kolem místa v kruzích.

Pás je bez barvy, tu dostane až podle oblohy a mlhy záběru: R = nasvícení kresby, G = hloubka řady (0 vzadu, 1 vpředu),
A = obrys. Vodorovně navazuje. Pixely jsou hrubší než u kulis (dálka), kresba je tečkovaná stejně jako herní textury.

  py -3.12 tools/cinematics/backdrop_art.py <složka>
"""
from __future__ import annotations

import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

WIDE, HIGH = 2048, 256
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + .5) / 16


class Strip:
    def __init__(self, seed: int) -> None:
        self.rng = np.random.default_rng(seed)
        self.light, self.row, self.solid = (np.zeros((HIGH, WIDE)) for _ in range(3))
        self.yy, self.xx = np.mgrid[0:HIGH, 0:WIDE]
        self.dither = np.tile(BAYER, (HIGH // 4, WIDE // 4))

    def wave(self, cells: int, octaves: int = 3) -> np.ndarray:
        """Navazující šum po šířce pásu (-1..1)."""
        out, weight = np.zeros(WIDE), 1.
        for k in range(octaves):
            n = cells * 2 ** k
            v = self.rng.uniform(-1, 1, n)
            f = np.arange(WIDE) / WIDE * n
            i, t = f.astype(int), f % 1
            t = t * t * (3 - 2 * t)
            out += weight * (v[i % n] * (1 - t) + v[(i + 1) % n] * t)
            weight /= 2
        return out / 1.75

    def fill(self, top: np.ndarray, row: float, light) -> None:
        """Hmota pod křivkou top (výška od spodku v pixelech)."""
        on = HIGH - self.yy <= top[None, :]
        self.solid[on], self.row[on] = 1, row
        self.light[on] = np.broadcast_to(light, on.shape)[on]

    def shape(self, x: float, y0: float, w: int, h: int, inside, light, row: float) -> None:
        """Tvar w×h se středem dole v (x, y0 od spodku): inside a light jsou funkce (u −1..1, v 0..1 zdola)."""
        cols = np.arange(int(x - w / 2) - 1, int(x + w / 2) + 2)
        rows = np.arange(max(0, int(HIGH - y0 - h)), min(HIGH, int(HIGH - y0) + 1))
        if not len(rows):
            return
        u, v = (cols[None, :] + .5 - x) / (w / 2), ((HIGH - y0 - rows)[:, None] - .5) / h
        u, v = np.broadcast_arrays(u, v)
        on = inside(u, v)
        a, b = np.broadcast_arrays(rows[:, None], cols[None, :] % WIDE)
        self.solid[a[on], b[on]], self.row[a[on], b[on]] = 1, row
        self.light[a[on], b[on]] = light(u, v)[on]

    def conifer(self, x, y0, h, row) -> None:
        rng = self.rng
        w, tiers, lean = h * rng.uniform(.4, .52), int(rng.integers(6, 9)), rng.uniform(-.1, .1)
        phase = rng.uniform(0, 1)

        def edge(v):
            saw = (v * tiers + phase) % 1
            return np.clip(1 - v, 0, 1) ** .85 * (.62 + .38 * (1 - saw)) + .03

        def inside(u, v):
            ragged = .09 * np.sin(v * 90 + u * 5 + phase * 9)
            return (v > 0) & (v < 1) & (abs(u - lean * v) < edge(v) + ragged * (1 - v))

        def light(u, v):
            saw = (v * tiers + phase + .5 * abs(u)) % 1
            return .3 + .42 * (1 - saw) * (u < .25) - .26 * u + .18 * v
        self.shape(x, y0, int(w), int(h), inside, light, row)

    def crown(self, x, y0, h, row) -> None:
        rng = self.rng
        lobes = [(rng.uniform(-.45, .45), rng.uniform(.42, .62), rng.uniform(.26, .36)) for _ in range(6)]

        def gap(u, v):
            return np.min([np.hypot((u - a) * .55, v - b) / r + .07 * np.sin(u * 21 + v * 17 + a * 40) for a, b, r in lobes], 0)
        self.shape(x, y0, int(h * 1.05), int(h), lambda u, v: (gap(u, v) < 1) | (abs(u) < .07) & (v < .5),
                   lambda u, v: .72 - .42 * gap(u, v) + .35 * (v - .6) - .2 * u, row)

    def save(self, path: Path) -> None:
        light = np.floor(np.clip(self.light, 0, .999) * 5 + self.dither * .9) / 5
        data = np.stack((light, self.row, np.zeros_like(light), self.solid), -1)
        Image.fromarray((np.clip(data, 0, 1) * 255).astype(np.uint8), "RGBA").save(path)


def forest(s: Strip, leafy: float) -> None:
    """Tři řady stromů: vzadu bledé a husté, vpředu velké s mezerami. leafy = podíl listnáčů."""
    for row, base, size, step in ((0., 96, 74, 17), (.5, 52, 92, 24), (1., 0, 112, 34)):
        ground = base + 12 * s.wave(5)
        s.fill(ground + size * .42, row, .16)
        for x in np.arange(0, WIDE, step) + s.rng.uniform(-.4, .4, len(np.arange(0, WIDE, step))) * step:
            h = size * s.rng.uniform(.72, 1.3)
            y0 = ground[int(x) % WIDE]
            (s.crown if s.rng.random() < leafy else s.conifer)(x, y0, h * (.86 if leafy else 1), row)
        s.fill(ground - 6, row, .12)


def crags(s: Strip) -> None:
    """Rozeklané skály: hranaté štíty s lomovými plochami, levá strana nasvícená."""
    for row, base, tall, step in ((0., 70, 150, 120), (.5, 30, 130, 150), (1., 0, 88, 110)):
        s.fill(np.full(WIDE, base + 24.) + 14 * s.wave(9), row, .2)
        for x in np.arange(0, WIDE, step) + s.rng.uniform(-.35, .35, len(np.arange(0, WIDE, step))) * step:
            h, w = tall * s.rng.uniform(.5, 1.12), step * s.rng.uniform(1.1, 1.9)
            peak, notch = s.rng.uniform(-.3, .3), s.rng.uniform(0, 6.3)

            def edge(u, v, peak=peak, notch=notch):
                side = np.where(u < peak, (peak - u) / (1 + peak), (u - peak) / (1 - peak))
                crag = .1 * np.abs(np.sin(u * 7 + notch)) + .05 * np.abs(np.sin(u * 19 + notch * 2))
                return v + side ** .8 * .9 + crag < 1

            def light(u, v, peak=peak, notch=notch):
                plane = np.sin(u * 9 + v * 4 + notch) + np.sin(u * 4 - v * 9 + notch * 2)
                return np.where(u + .16 * np.sin(v * 14 + notch) < peak, .62, .24) + .14 * np.sign(plane) + .2 * (v - .5)
            s.shape(x, base, int(w), int(h), edge, light, row)


def hills(s: Strip) -> None:
    """Oblé kopce s lesíky na hřebeni."""
    for row, base, tall, cells in ((0., 118, 70, 4), (.5, 74, 46, 5), (1., 30, 34, 7)):
        top = base + tall * s.wave(cells, 2)
        slope = np.clip(np.gradient(top) * .5, -.3, .3)
        depth = np.clip((HIGH - s.yy) / np.maximum(top, 1), 0, 1)
        s.fill(top, row, .42 + slope[None, :] + .22 * (depth - .6))
        for x in s.rng.uniform(0, WIDE, 190):
            if s.wave(1, 1)[0] + np.sin(x * .011 + row * 5) > .3:
                s.conifer(x, top[int(x)] - 5, s.rng.uniform(12, 22) * (.8 + .4 * row), row)


def build_all(folder: Path, force: bool = False) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    stamp, mark = folder / "stamp.txt", str(zlib.crc32(Path(__file__).read_bytes()))
    if not force and stamp.exists() and stamp.read_text() == mark:
        return
    for seed, (name, paint) in enumerate({"conifers": lambda s: forest(s, 0.), "woods": lambda s: forest(s, .7), "crags": crags, "hills": hills}.items()):
        strip = Strip(40 + seed)
        paint(strip)
        strip.save(folder / f"{name}.png")
    stamp.write_text(mark)


if __name__ == "__main__":
    build_all(Path(sys.argv[1]), force=True)

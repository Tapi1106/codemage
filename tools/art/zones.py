"""Díly následků kouzel (D-280): obláček, rampouch, skála, vír, výboj a hvězdička omráčení. Obláček, vír a výboj jsou
světlé, hra je obarví podle elementu. Řádek = díl, čtyři snímky 32 × 32, spodek dílu je na y = 30."""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from common import out, sheet
from sculpt import Rig, TAU

SIZE = 32
PARTS = ("puff", "ice", "rock", "whirl", "bolt", "star")


def puff(rig, k):
    t = k / 4 * TAU
    balls = [(9, 21, 6.5), (16, 14, 8), (23, 20, 7), (15, 22, 7.5)]
    rig.blob([(x + math.sin(t + i) * 0.8, y + math.cos(t + i * 2) * 0.8, r + math.sin(t + i * 1.7) * 0.7) for i, (x, y, r) in enumerate(balls)], "bone", z=1)


def ice(rig, k):
    for x, h, w, z in ((9, 13, 3.6, 1), (23, 10, 3.2, 1.1), (16, 25, 5, 1.5)):
        rig.poly([(x - w, 30), (x - w * 0.8, 30 - h * 0.6), (x + 0.6, 30 - h), (x + w * 0.9, 30 - h * 0.5), (x + w, 30)], "ice", z=z)
    rig.line([(14, 26), (15, 12 + k % 2)], "white")
    x, y = ((11, 9), (21, 13), (18, 5), (8, 18))[k]
    rig.spark(x, y, "white", 1)


def rock(rig, k):
    for x, h, w, z in ((8, 11, 5, 1), (24, 13, 5, 1.1), (16, 23, 7, 1.5)):
        rig.poly([(x - w, 30), (x - w * 0.7, 30 - h * 0.7), (x - 1, 30 - h), (x + w * 0.6, 30 - h * 0.75), (x + w, 30)], "fur_warm", z=z, cells=4)
    rig.ellipse(4 + k * 7, 28 - (k % 2) * 4, 1.6, 1.4, "leather", z=2)


def whirl(rig, k):
    t = k / 4 * TAU
    for i in range(8):
        y, r = 28 - i * 3.3, 2.6 + i * 1.45
        x = 16 + math.sin(t + i * 0.8) * 1.5
        rig.ellipse(x, y, r, 2.6, "bone", z=1 + i * 0.1)
        a = (t + i * 1.3) % TAU
        u = math.cos(a) * r * 0.75
        rig.line([(x + u - 2.5, y + 1), (x + u + 1, y + 1.6)], "slate")
    for i in range(3):
        a = t + i * 2.1
        rig.ellipse(16 + math.cos(a) * (8 + i * 2), 22 - i * 6 + math.sin(a), 1, 0.9, "bone", z=3)


def bolt(k):
    """Výboj svítí, proto nemá obrys ani stín: bílé jádro a světlý okraj."""
    turns = ((0, -5, 4, -4, 3, 0), (2, 5, -3, 4, -2, 0), (-3, 3, -5, 2, -3, 0), (3, -3, 2, -5, 1, 0))[k]
    points = [(16 + x, 2 + i * 5.6) for i, x in enumerate(turns)]
    x, y = points[1 + k % 3]
    side = 1 if k % 2 else -1
    img = Image.new("RGBA", (SIZE, SIZE))
    pen = ImageDraw.Draw(img)
    for colour, width in (((194, 192, 214, 255), 3), ((244, 241, 234, 255), 1)):
        pen.line(points, fill=colour, width=width)
        pen.line([(x, y), (x + side * 4, y + 3), (x + side * 7, y + 2)], fill=colour, width=max(1, width - 1))
    return img


def star(rig, k):
    r = (9, 7.5, 6, 7.5)[k]
    rig.poly([(16 + math.sin(i * TAU / 10) * (r if i % 2 == 0 else r * 0.45), 17 - math.cos(i * TAU / 10) * (r if i % 2 == 0 else r * 0.45))
              for i in range(10)], "gold", z=1)


def build_all() -> list[str]:
    rows = []
    for draw in (puff, ice, rock, whirl, bolt, star):
        if draw is bolt:
            rows.append([bolt(k) for k in range(4)])
            continue
        frames = []
        for k in range(4):
            rig = Rig(SIZE, SIZE, 5)
            draw(rig, k)
            frames.append(rig.render())
        rows.append(frames)
    path = "sprites/effects/zone_parts.png"
    sheet(rows).save(out(path))
    return [path]


if __name__ == "__main__":
    print(build_all())

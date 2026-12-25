"""Výbuchy kouzel (D-276): každý z devíti elementů vybuchuje jinak. Pás 12 snímků 96×96 na element."""
from __future__ import annotations

import json
import math
import random

from PIL import Image, ImageDraw

from common import blank, out, sheet
from palette import c

SIZE, FRAMES, FPS = 96, 12, 20
MID = SIZE / 2


def polar(angle: float, radius: float, squash: float = 1.0) -> tuple[float, float]:
    return MID + math.cos(angle) * radius, MID + math.sin(angle) * radius * squash


def disc(d: ImageDraw.ImageDraw, x: float, y: float, r: float, color: str) -> None:
    if r >= 0.5:
        d.ellipse([x - r, y - r, x + r, y + r], fill=c(color))


def hoop(d: ImageDraw.ImageDraw, r: float, color: str, width: int = 1, x: float = MID, y: float = MID) -> None:
    if r >= 1:
        d.ellipse([x - r, y - r, x + r, y + r], outline=c(color), width=width)


def grow(t: float) -> float:
    """Prudký rozlet, pak dojezd."""
    return 1.0 - (1.0 - t) ** 3


def star(d: ImageDraw.ImageDraw, x: float, y: float, r: int, color: str, core: str = "white") -> None:
    d.line([x - r, y, x + r, y], fill=c(color))
    d.line([x, y - r, x, y + r], fill=c(color))
    d.point([x, y], fill=c(core))


def puffs(d, rng, t: float, layers, count: int, reach: float, fat: float, rise: float = 0.0) -> None:
    """Chuchvalce ve vrstvách od nejtmavší po nejsvětlejší; světlé uhasnou dřív."""
    seeds = [(rng.random() * math.tau, rng.uniform(0.35, 1.0), rng.uniform(0.7, 1.25)) for _ in range(count)]
    for depth, (color, life) in enumerate(layers):
        if t >= life:
            continue
        left = 1.0 - (t / life) ** 2
        inner = 1.0 - depth * 0.2
        for angle, far, size in seeds:
            x, y = polar(angle, grow(t) * reach * far * inner)
            disc(d, x, y - rise * t * t, fat * size * inner * left * min(1.0, 0.45 + t * 3), color)


def fire(d, rng, t):
    puffs(d, rng, t, [("umber", 1.0), ("wine", 0.9), ("red", 0.78), ("orange", 0.66), ("amber", 0.54), ("yellow", 0.4), ("white", 0.24)], 13, 30, 14, 12)
    for _ in range(16):
        a, far = rng.random() * math.tau, rng.uniform(26, 45)
        x, y = polar(a, grow(t) * far)
        if t < rng.uniform(0.5, 0.95):
            disc(d, x, y + 14 * t * t, 1.4 * (1 - t) + 0.4, rng.choice(["yellow", "amber", "orange"]))


def ice(d, rng, t):
    if t < 0.3:
        disc(d, MID, MID, 6 + 40 * t, "ice")
        disc(d, MID, MID, 3 + 28 * t, "white")
    hoop(d, grow(t) * 44, "cyan" if t < 0.6 else "sky", 2 if t < 0.4 else 1)
    for i in range(11):
        a = math.tau * i / 11 + rng.uniform(-0.2, 0.2)
        length, wide = rng.uniform(24, 42), rng.uniform(3, 5.5)
        if t < 0.6:                       # krystaly vyrazí ven
            tip, root = grow(min(1, t * 2.4)) * length, 3 + t * 12
            left, right = polar(a - wide / 30, root + (tip - root) * 0.55), polar(a + wide / 30, root + (tip - root) * 0.55)
            side = wide * (1 - t)
            nx, ny = -math.sin(a) * side, math.cos(a) * side
            base, top, waist = polar(a, root), polar(a, tip), polar(a, root + (tip - root) * 0.45)
            d.polygon([base, (waist[0] + nx, waist[1] + ny), top], fill=c("sky"))
            d.polygon([base, (waist[0] - nx, waist[1] - ny), top], fill=c("ice"))
            d.line([base, top], fill=c("white"))
        else:                             # a roztříští se
            for k in range(3):
                x, y = polar(a + (k - 1) * 0.12, length * (0.55 + 0.25 * k) + (t - 0.6) * 14)
                y += 34 * (t - 0.6) ** 2 * (1 + k)
                r = 2.6 * (1 - t) * 2 + 0.3
                d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=c(("white", "ice", "cyan")[k]))


def lightning(d, rng, t):
    if t < 0.35:
        disc(d, MID, MID, 15 * (1 - t), "amber")
        disc(d, MID, MID, 11 * (1 - t), "yellow")
        disc(d, MID, MID, 7 * (1 - t), "white")
    wild = random.Random(int(t * 100) * 7 + 3)       # klikyháky přeskakují každý snímek
    for i in range(9 if t < 0.5 else 5):
        if t > 0.85 and i % 2:
            continue
        a = math.tau * i / 9 + wild.uniform(-0.25, 0.25)
        reach, start = 20 + 26 * grow(t), 34 * max(0.0, t - 0.35)
        points = []
        for k in range(7):
            r = start + (reach - start) * k / 6
            points.append(polar(a + (wild.uniform(-0.28, 0.28) if 0 < k < 6 else 0), r))
        d.line(points, fill=c("amber"), width=3 if t < 0.4 else 2)
        d.line(points, fill=c("white" if t < 0.6 else "yellow"), width=1)
        if k and t < 0.7:
            x, y = points[4]
            fx, fy = polar(a + wild.choice([-0.4, 0.4]), reach * 0.95)
            d.line([x, y, fx, fy], fill=c("yellow"))


def earth(d, rng, t):
    for i in range(12):                              # prach u země
        a = math.tau * i / 12
        x, y = polar(a, grow(t) * 38, 0.45)
        r = 9 * math.sin(math.pi * min(1, 0.25 + t * 0.75)) * rng.uniform(0.7, 1.2)
        disc(d, x, y + 16, r, "clay" if i % 2 else "bark")
        disc(d, x - 1, y + 14, r * 0.62, "rust" if t < 0.6 else "clay")
    if t < 0.3:
        disc(d, MID, MID + 8, 14 * (1 - t), "tan")
        disc(d, MID, MID + 8, 8 * (1 - t), "peach")
    for i in range(14):                              # kameny letí obloukem
        a, fast, big = rng.uniform(-math.pi, 0), rng.uniform(26, 58), rng.uniform(2.5, 6.5)
        x = MID + math.cos(a) * fast * t * 0.95
        y = MID + 10 + math.sin(a) * fast * t * 1.5 + 52 * t * t
        r = big * (1.0 if t < 0.7 else (1 - t) / 0.3)
        if r < 0.8 or y > SIZE - 4:
            continue
        turn = rng.random() * 6 + t * 7
        shape = [(x + math.cos(turn + k * math.tau / 5) * r * (0.8 + 0.3 * (k % 2)), y + math.sin(turn + k * math.tau / 5) * r) for k in range(5)]
        d.polygon(shape, fill=c("rust"), outline=c("umber"))
        disc(d, x - r * 0.25, y - r * 0.3, r * 0.4, "tan")


def poison(d, rng, t):
    puffs(d, rng, t, [("forest", 1.0), ("moss", 0.92), ("leaf", 0.75), ("lime", 0.52), ("glow", 0.3)], 11, 27, 13, 6)
    for _ in range(15):                              # bubliny rostou a praskají
        a, far, born = rng.random() * math.tau, rng.uniform(8, 42), rng.uniform(0.0, 0.45)
        age = (t - born) / 0.45
        if not 0 <= age <= 1:
            continue
        x, y = polar(a, far * grow(min(1, t + 0.3)))
        y -= 10 * age
        r = 1.5 + rng.uniform(3, 6) * age
        if age < 0.8:
            hoop(d, r, "lime", 1, x, y)
            d.point([x - r * 0.4, y - r * 0.4], fill=c("white"))
        else:
            for k in range(5):
                px, py = x + math.cos(k * math.tau / 5) * r * 1.3, y + math.sin(k * math.tau / 5) * r * 1.3
                d.point([px, py], fill=c("glow"))


def wind(d, rng, t):
    for arm in range(4):                             # rozvíjející se vír
        for layer, (color, width) in enumerate((("ash", 4), ("mist", 3), ("white", 1))):
            points = []
            for k in range(18):
                s = k / 17
                if s < (t - 0.45) * 1.8:
                    continue
                points.append(polar(arm * math.tau / 4 + s * 3.0 + t * 5.0, 4 + s * (10 + 36 * grow(t)), 0.86))
            if len(points) > 1:
                d.line(points, fill=c(color), width=max(1, round(width * (1 - t * 0.75))))
    for i in range(10):
        x, y = polar(rng.random() * math.tau + t * 4, rng.uniform(14, 44) * grow(t))
        if t < 0.9:
            d.line([x - 2, y + 1, x + 1, y - 1], fill=c(("mint", "leaf", "white")[i % 3]), width=2 if i % 2 else 1)


def light(d, rng, t):
    glow = 1 - t
    for i in range(16):                              # paprsky, každý druhý delší
        a = math.tau * i / 16 + t * 0.5
        long = (45 if i % 2 else 32) * grow(min(1, t * 1.6))
        near, half = long * max(0.0, t * 1.5 - 0.5), (0.085 if i % 2 else 0.06) * glow + 0.012
        d.polygon([polar(a - half, near), polar(a, long), polar(a + half, near)] if near > 2 else
                  [(MID, MID), polar(a - half, long * 0.7), polar(a, long), polar(a + half, long * 0.7)], fill=c("cream" if i % 2 else "yellow"))
    hoop(d, 40 * grow(t), "gold" if t > 0.5 else "cream", 2 if t < 0.5 else 1)
    if t < 0.75:
        disc(d, MID, MID, 18 * (1 - t / 0.75), "yellow")
        disc(d, MID, MID, 14 * (1 - t / 0.75), "cream")
        disc(d, MID, MID, 9 * (1 - t / 0.75), "white")
    for i in range(9):
        x, y = polar(rng.random() * math.tau, rng.uniform(16, 42) * grow(t))
        if (i + int(t * 12)) % 3:
            star(d, x, y - 6 * t, 2 if t < 0.7 else 1, "cream")


def shadow(d, rng, t):
    if t < 0.25:                                     # nejdřív všechno vtáhne dovnitř
        pull = 1 - t / 0.25
        for i in range(12):
            a = math.tau * i / 12 + pull
            d.line([polar(a, 6 + 34 * pull), polar(a + 0.35, 14 + 32 * pull)], fill=c("violet" if i % 2 else "orchid"), width=2)
        disc(d, MID, MID, 12 - 4 * pull, "plum")
        disc(d, MID, MID, 9 - 4 * pull, "black")
        return
    s = (t - 0.25) / 0.75
    for i in range(11):                              # a pak vyšlehnou chapadla tmy
        a, long = math.tau * i / 11, rng.uniform(26, 46) * grow(s)
        for k in range(12):
            u = k / 11
            if u < s * 1.1 - 0.35:
                continue
            x, y = polar(a + math.sin(u * 5 + i + s * 4) * 0.28, u * long)
            r = 6.5 * (1 - u * 0.75) * (1 - s * 0.8)
            disc(d, x, y, r, "violet")
            disc(d, x, y, r - 1.2, "plum" if i % 2 else "night")
    if s < 0.7:
        disc(d, MID, MID, 15 * (1 - s / 0.7), "violet")
        disc(d, MID, MID, 13 * (1 - s / 0.7), "black")
        hoop(d, 7 * (1 - s / 0.7), "pink", 1)
    for _ in range(10):
        x, y = polar(rng.random() * math.tau, rng.uniform(18, 44) * grow(s))
        if s < rng.uniform(0.5, 1):
            disc(d, x, y, 1.3, rng.choice(["orchid", "pink", "violet"]))


def arcane(d, rng, t):
    if t < 0.4:
        disc(d, MID, MID, 20 * (1 - t / 0.4), "violet")
        disc(d, MID, MID, 15 * (1 - t / 0.4), "orchid")
        disc(d, MID, MID, 8 * (1 - t / 0.4), "white")
    r = 12 + 31 * grow(t)                            # runový kruh se roztočí a rozpadne
    turn = t * 2.4
    if t < 0.7:
        hoop(d, r, "violet", 3)
        hoop(d, r, "pink", 1)
        for k in range(2):
            tri = [polar(turn * (1 if k else -1) + k * math.pi / 3 + j * math.tau / 3, r - 2) for j in range(3)]
            d.line(tri + [tri[0]], fill=c("orchid" if k else "pink"), width=2 if t < 0.35 else 1)
    else:
        for k in range(12):
            a = turn + k * math.tau / 12
            d.line([polar(a, r), polar(a + 0.22 * (1 - t) * 3, r + 1)], fill=c("orchid"), width=2)
    for k in range(6):
        x, y = polar(turn + k * math.tau / 6, r * (1.0 if t < 0.7 else 1.0 + (t - 0.7) * 0.5))
        d.rectangle([x - 2, y - 2, x + 2, y + 2] if t < 0.75 else [x - 1, y - 1, x, y], fill=c("pink"))
        d.point([x, y], fill=c("white"))
    for i in range(12):
        x, y = polar(rng.random() * math.tau, rng.uniform(10, 44) * grow(t))
        if (i + int(t * 12)) % 4:
            star(d, x, y, 2 if t < 0.6 else 1, "orchid", "pink")


# pořadí = enum Element
KINDS = [arcane, fire, ice, lightning, earth, poison, wind, light, shadow]


def frames(kind) -> list[Image.Image]:
    row = []
    for index in range(FRAMES):
        img = blank(SIZE, SIZE)
        kind(ImageDraw.Draw(img), random.Random(kind.__name__), (index + 0.5) / FRAMES)
        row.append(img)
    return row


def build_all() -> list[str]:
    made = []
    for kind in KINDS:
        made.append(f"sprites/effects/boom_{kind.__name__}.png")
        sheet([frames(kind)]).save(out(made[-1]), optimize=True)
    out("sprites/effects/booms.json").write_text(json.dumps(
        {"frame_size": [SIZE, SIZE], "frames": FRAMES, "fps": FPS, "elements": [k.__name__ for k in KINDS]}) + "\n", encoding="utf-8", newline="\n")
    return made + ["sprites/effects/booms.json"]


if __name__ == "__main__":
    for path in build_all():
        print(path)

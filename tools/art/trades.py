"""Další řemesla a zábavy (D-277): pradlena, pekař, hrnčíř, malíř… Souřadnice a pomůcky jsou stejné jako ve workers.py."""
from __future__ import annotations

import math

from characters import Look
from workers import TAU, _arm, _handle, _keys, _lerp, _swing


def _table(f, x0, x1, y, mat="wood"):
    for x in (x0 + 3, x1 - 3):
        f.limb(x, y, x, 59, 1.4, 1.4, "wood", z=0.8)
    f.poly([(x0, y - 2), (x1, y - 2), (x1, y + 1.6), (x0, y + 1.6)], mat, z=1)


def washer(s, t):
    f, b = s.front, s.back
    rub = math.sin(t * TAU)
    f.poly([(48, 49), (80, 49), (76, 60), (52, 60)], "wood", z=1)
    f.ellipse(64, 49, 16, 3.6, "slime_blue", z=1.2)
    f.poly([(60, 38), (69, 40), (66, 51), (57, 49)], "steel", z=1.3)
    for k in range(3):
        f.line([(59.5 - k * 0.6, 41 + k * 3), (67 - k * 0.6, 42.6 + k * 3)], "slate")
    f.poly([(55, 42 + rub * 3), (64, 42 + rub * 3), (66, 50 + rub * 2), (54, 50 + rub * 2)], "red", z=1.4)
    _arm(f, "bone", 56, 42 + rub * 3)
    _arm(f, "bone", 52, 44 + rub * 3, 30, 40, 4.8)
    for k in range(7):
        u = (t + k / 7) % 1.0
        f.ellipse(52 + k * 4, 48 - (u * 16 if k % 3 == 0 else u * 2), 2.2 - u, 2.2 - u, "bone", z=2)
    b.line([(-12, 22), (24, 18)], "cream")
    for k, mat in enumerate(("cloth_blue", "bone", "teal")):
        w = math.sin(t * TAU + k) * 1.2
        b.poly([(-10 + k * 9, 21.5 - k), (-3 + k * 9, 20.8 - k), (-3 + k * 9 + w, 34), (-10 + k * 9 + w, 35)], mat, z=0)


def baker(s, t):
    f, b = s.front, s.back
    press = math.sin(t * TAU)
    _table(f, 48, 84, 49)
    f.ellipse(62, 45 + press, 9 + press * 1.6, 4.4 - press * 1.2, "paper", z=1.3)
    for k in range(3):
        f.ellipse(75 + k * 4, 45.5 - (k == 1) * 2.4, 3.2, 2.4, "fur_warm", z=1.2 + k * 0.1)
    _arm(f, "bone", 58, 42 + press * 1.6)
    _arm(f, "bone", 54, 42 + press * 1.6, 30, 40, 4.8)
    if press > 0.5:
        for k in range(5):
            f.spark(52 + k * 5, 43 - (k % 2) * 4, "white", 1)
    b.ellipse(4, 46, 15, 16, "stone", z=0, cells=6)
    b.poly([(-12, 60), (-11, 46), (19, 46), (20, 60)], "stone", z=0.1, cells=6)
    b.ellipse(3, 48, 7, 6, "stone_dark", z=0.2)
    for k in range(3):
        h = 6 + 2.5 * math.sin(t * TAU * 2 + k * 2)
        b.poly([(-2 + k * 4, 53), (0 + k * 4, 53 - h), (2 + k * 4, 53)], "fire", z=0.3)


def potter(s, t):
    f = s.front
    tall = _keys(t, [(0, 0.15), (0.75, 1.0), (0.9, 1.0), (1.0, 0.15)])
    f.limb(65, 52, 65, 59, 2.4, 6, "wood", z=0.9)
    f.ellipse(65, 51, 12, 2.8, "wood", z=1)
    f.line([(65 - math.cos(t * TAU * 3) * 10, 51), (65 + math.cos(t * TAU * 3) * 10, 51)], "rust")
    top = 49 - 5 - tall * 11
    f.blob([(65, 47, 5), (65, 46 - tall * 5, 5.6), (65, top + 2, 3.6 + (1 - tall) * 1.6)], "fur_warm", z=1.2)
    f.ellipse(65, top, 4.2, 1.4, "leather", z=1.3)
    for k in range(2):
        f.line([(60, 45 - k * 4 * tall), (70, 45 - k * 4 * tall)], "clay")
    wob = math.sin(t * TAU * 3) * 0.6
    _arm(f, "leather", 58 + wob, 44 - tall * 5)
    _arm(f, "leather", 60 + wob, 47, 31, 41, 4.8)
    for k, mat in enumerate(("fur_warm", "red", "teal")):
        f.ellipse(80 + (k % 2) * 6, 55 - (k // 2) * 9, 4, 4.6, mat, z=0.5 + k * 0.1)
        f.ellipse(80 + (k % 2) * 6, 51 - (k // 2) * 9, 2.4, 1, "stone_dark", z=0.7 + k * 0.1)


def painter(s, t):
    f = s.front
    f.limb(60, 60, 68, 22, 1.2, 1, "wood", z=0.8)
    f.limb(80, 60, 72, 22, 1.2, 1, "wood", z=0.8)
    f.poly([(57, 26), (82, 26), (82, 48), (57, 48)], "wood", z=1)
    f.poly([(59, 28), (80, 28), (80, 46), (59, 46)], "bone", z=1.1, flat=0.9)
    done = int(t * 12)
    f.poly([(59, 40), (66, 34), (72, 39), (80, 33), (80, 46), (59, 46)], "moss", z=1.2)
    if done > 2:
        f.ellipse(75, 32, 2.6, 2.6, "gold", z=1.25, glow=True)
    if done > 5:
        f.poly([(63, 45), (63, 39), (66, 36), (69, 39), (69, 45)], "red", z=1.3)
    if done > 8:
        f.line([(60, 44), (79, 43)], "cyan")
    gx, gy = 55 + math.sin(t * TAU * 2) * 3, 37 + math.cos(t * TAU * 2) * 4
    f.limb(gx - 4, gy + 2, gx + 5, gy - 1, 0.8, 0.8, "wood", z=5.3)
    f.spark(gx + 6, gy - 1.4, ("red", "cyan", "gold")[done // 4 % 3], 2)
    _arm(f, "purple", gx, gy)
    f.ellipse(38, 48, 7, 4, "paper", z=5.6, rot=-0.2)
    for k, mat in enumerate(("red", "cyan", "lime", "gold")):
        f.dot(34 + k * 2.6, 47 + (k % 2) * 1.6, {"lime": "lime", "gold": "gold"}.get(mat, mat))


def weaver(s, t):
    f = s.front
    for x in (52, 84):
        f.limb(x, 26, x, 59, 1.7, 1.7, "wood", z=1.4)
    f.limb(51, 27, 85, 27, 1.7, 1.7, "wood", z=1.5)
    f.limb(51, 55, 85, 55, 1.7, 1.7, "wood", z=1.5)
    for k in range(9):
        f.line([(55 + k * 3.3, 28), (55 + k * 3.3, 54)], "cream")
    f.poly([(54, 42), (83, 42), (83, 54), (54, 54)], "red", z=1.2)
    for k in range(4):
        f.line([(55 + k * 7, 48), (58.5 + k * 7, 44.5), (62 + k * 7, 48), (58.5 + k * 7, 51.5), (55 + k * 7, 48)], "gold")
    slide = 0.5 - 0.5 * math.cos(t * TAU)
    x = _lerp(56, 80, slide)
    f.limb(x - 3, 39.6, x + 3, 39.6, 1.6, 1.6, "gold", z=2)
    f.line([(55, 40), (x, 40)], "salmon")
    _arm(f, "teal", 51, 38 + math.sin(t * TAU * 2) * 2)
    _arm(f, "teal", min(x - 4, 60), 43, 31, 41, 5.1)
    f.ellipse(80, 58, 3.4, 3, "cloth_blue", z=2)
    f.ellipse(87, 58, 3, 2.8, "gold", z=2)


def grinder(s, t):
    f = s.front
    f.limb(58, 59, 66, 46, 1.6, 1.6, "wood", z=0.9)
    f.limb(76, 59, 68, 46, 1.6, 1.6, "wood", z=0.9)
    f.ellipse(67, 45, 10.5, 10.5, "stone", z=1)
    f.ellipse(67, 45, 2.4, 2.4, "wood", z=1.2)
    for k in range(4):
        q = t * TAU + k * TAU / 4
        f.dot(67 + math.cos(q) * 7, 45 + math.sin(q) * 7, "slate")
    lean = math.sin(t * TAU * 2)
    f.poly([(47, 37 + lean), (62, 33 + lean * 0.4), (64, 34.6 + lean * 0.4), (48, 40 + lean)], "steel", z=5.2)
    f.limb(43, 40 + lean, 48, 38 + lean, 1.6, 1.6, "wood", z=5.25)
    _arm(f, "leather", 44, 40 + lean)
    for k in range(8):
        u = (t * 2 + k / 8) % 1.0
        f.spark(60 - u * (10 + k % 3 * 5), 34 + u * u * 20 - (k % 2) * 4, "amber", 1 + (u < 0.4))


def shepherd(s, t):
    f, b = s.front, s.back
    for k, (x, y, big) in enumerate(((66, 52, 1.0), (84, 55, 0.8))):
        dip = max(0.0, math.sin(t * TAU + k * 2.4)) * 4
        for lx in (-5, -2, 3, 6):
            f.limb(x + lx * big, y + 3, x + lx * big, y + 8 * big, 1, 1, "stone_dark", z=1)
        f.blob([(x - 5 * big, y, 5 * big), (x, y - 2.4 * big, 6 * big), (x + 5 * big, y, 5 * big), (x, y + 1.6, 5.4 * big)], "bone", z=1.2 + k)
        f.ellipse(x - 10 * big, y - 1 + dip, 3.6 * big, 3 * big, "stone_dark", z=1.4 + k, rot=0.5)
        f.dot(x - 11 * big, y - 2 + dip, "white")
    f.limb(43, 60, 43, 18, 1.2, 1.2, "wood", z=5)
    f.limb(43, 18, 47, 14, 1.2, 1.2, "wood", z=5)
    f.limb(47, 14, 50, 18, 1.2, 1, "wood", z=5)
    _arm(f, "moss", 43, 38 + math.sin(t * TAU) * 0.8)
    for k in range(3):
        b.limb(-6 + k * 7, 60, -6 + k * 7 + math.sin(t * TAU + k), 54, 0.8, 0.4, "moss", z=0)


def milker(s, t):
    f = s.front
    tail = math.sin(t * TAU) * 4
    for x in (56, 60, 78, 82):
        f.limb(x, 48, x, 59, 2, 1.7, "bone", z=0.9)
    f.blob([(58, 42, 9), (68, 41, 9.6), (78, 42, 9)], "bone", z=1.1)
    f.blob([(63, 38, 4), (67, 41, 3.4)], "fur", z=1.3)
    f.blob([(77, 44, 4), (81, 41, 3)], "fur", z=1.3)
    f.blob([(87, 32, 5), (91, 35, 3.6)], "bone", z=1.4)
    f.ellipse(92, 36, 2.4, 2, "flesh", z=1.5)
    f.limb(84, 27, 82, 23, 1.2, 0.6, "paper", z=1.4)
    f.dot(88, 31, "black")
    f.line([(49, 38), (46, 46 + tail * 0.4), (47 + tail, 54)], "mist")
    f.ellipse(64, 50, 4, 3, "flesh", z=1.2)
    f.poly([(58, 54), (70, 54), (68, 60), (60, 60)], "steel", z=1.6)
    pull = math.sin(t * TAU * 2)
    _arm(f, "cloth_blue", 60, 49 + pull * 1.6)
    _arm(f, "cloth_blue", 62, 49 - pull * 1.6, 31, 41, 4.9)
    if abs(pull) > 0.4:
        f.line([(63, 52), (64, 55)], "white")
    s.back.limb(26, 55, 24, 60, 1.4, 1.4, "wood")


def gardener(s, t):
    f = s.front
    tip = 0.15 + 0.25 * max(0.0, math.sin(t * TAU))
    gx, gy = 45, 40 + tip * 4
    f.poly([(46, gy - 2), (56, gy - 2 + tip * 4), (55, gy + 8 + tip * 4), (45, gy + 6)], "teal", z=5.1)
    f.limb(55, gy + 5 + tip * 3, 66, gy + tip * 14, 1.2, 1, "teal", z=5.15)
    f.ellipse(67, gy + tip * 15, 2.2, 2.6, "steel", z=5.2)
    _arm(f, "moss", gx, gy - 1)
    _arm(f, "moss", 49, gy + 6, 31, 41, 4.8)
    for k in range(9):
        u = (t * 2 + k / 9) % 1.0
        f.spark(68 + (k % 3) * 3 + u * 3, gy + 4 + u * 14, "cyan", 1)
    for k, color in enumerate(("red", "gold", "pink", "cyan")):
        x, sway = 60 + k * 8, math.sin(t * TAU + k) * 0.9
        f.limb(x, 60, x + sway, 53, 0.8, 0.7, "moss", z=1)
        f.ellipse(x - 2, 57, 2.4, 1, "moss", z=1.1, rot=0.5)
        for q in range(5):
            f.ellipse(x + sway + math.cos(q * TAU / 5) * 2, 51 + math.sin(q * TAU / 5) * 2, 1.4, 1.4, {"cyan": "slime_blue", "pink": "purple"}.get(color, color), z=1.2)
        f.dot(x + sway, 51, "yellow")


def mason(s, t):
    f = s.front
    f.poly([(56, 60), (56, 40), (60, 24), (76, 22), (80, 40), (80, 60)], "stone", z=1, cells=8)
    f.ellipse(69, 26, 6, 6.6, "stone", z=1.2)
    f.dot(66, 26, "night")
    f.dot(71, 26, "night")
    f.crack([(66, 29), (69, 30), (72, 29)], 2)
    f.limb(62, 38, 72, 44, 2.2, 2, "stone", z=1.3)
    a = _swing(t, -1.7, -0.05)
    gx, gy = 37 + math.cos(a) * 6, 40 + math.sin(a) * 8
    hx, hy, ux, uy = _handle(f, gx, gy, a, 2, 9)
    f.poly([(hx + ux * p * 2.4 - uy * q * 4, hy + uy * p * 2.4 + ux * q * 4) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "wood", z=5.5)
    f.limb(49, 39, 57, 41, 1.3, 0.9, "steel", z=5.1)
    _arm(f, "stone", 48, 39, 31, 41, 4.9)
    _arm(f, "stone", gx, gy)
    if 0.48 < t < 0.72:
        k = (t - 0.48) * 4
        for i in range(6):
            q = math.pi * (0.7 + i * 0.13)
            f.spark(57 + math.cos(q) * (4 + 12 * k), 41 + math.sin(q) * (2 + 8 * k) * (1 if i % 2 else -1), "white", 1 + i % 2)
    f.poly([(50, 60), (56, 57), (62, 60)], "stone", z=1.4)


def scribe(s, t):
    f = s.front
    _table(f, 47, 84, 47)
    f.poly([(52, 41), (66, 40), (68, 45.4), (52, 45.4)], "paper", z=1.2, flat=0.9)
    lines = int(t * 4)
    for k in range(lines + 1):
        f.line([(54, 41.6 + k), (54 + (12 if k < lines else (t * 4 % 1) * 12), 41.4 + k)], "umber")
    x = 55 + (t * 4 % 1) * 11
    f.poly([(x, 43), (x + 6, 29), (x + 9, 28), (x + 7, 34), (x + 1.4, 43)], "bone", z=5.4)
    _arm(f, "cloth_blue", x, 40)
    f.ellipse(73, 43, 2.6, 2.8, "stone_dark", z=1.3)
    for k, mat in enumerate(("red", "teal", "purple")):
        f.poly([(76, 44.6 - k * 3), (84, 44.6 - k * 3), (84, 42 - k * 3), (76, 42 - k * 3)], mat, z=1.2 + k * 0.1)
    f.limb(80, 35.6, 80, 31, 1.2, 1.2, "bone", z=1.6)
    f.ellipse(80, 28.6 + math.sin(t * TAU * 3) * 0.4, 1.3, 2.4, "amber", z=1.7, glow=True)


def alchemist(s, t):
    f = s.front
    _table(f, 48, 86, 48)
    color = ("lime", "cyan", "pink")[int(t * 3) % 3]
    mat = {"lime": "slime", "cyan": "slime_blue", "pink": "purple"}[color]
    f.limb(70, 32, 70, 38, 1.8, 1.8, "ice", z=1.2)
    f.ellipse(70, 41.4, 5.6, 5, mat, z=1.3)
    f.ellipse(68, 39.6, 1.2, 1.2, "white", z=1.4, glow=True)
    for k, m2 in enumerate(("red", "gold", "teal")):
        f.poly([(77 + k * 4 - 1.5, 46), (77 + k * 4 + 1.5, 46), (77 + k * 4 + 1.2, 39 + k), (77 + k * 4 - 1.2, 39 + k)], m2, z=1.2)
    pour = _keys(t, [(0, 0), (0.3, 1), (0.6, 1), (0.8, 0), (1, 0)])
    gx, gy = 53 + pour * 5, 36 - pour * 8
    f.limb(gx + 2, gy - 1, gx + 7, gy - 3 + pour * 5, 1.9, 1.3, "ice", z=5.3)
    if pour > 0.8:
        f.line([(gx + 8, gy + 3), (70, 32)], "lime")
    _arm(f, "purple", gx, gy)
    for k in range(5):
        u = (t * 1.5 + k / 5) % 1.0
        f.spark(70 + math.sin(u * TAU + k) * 5, 30 - u * 22, color, 1 + (u < 0.5))
    f.ellipse(57, 45, 3.6, 1.6, "stone", z=1.2)


def archer(s, t):
    f = s.front
    draw = _keys(t, [(0, 0), (0.45, 1), (0.6, 1), (0.61, 0), (1, 0)])
    f.limb(83, 60, 85, 46, 1.4, 1.2, "wood", z=0.8)
    f.ellipse(86, 40, 4, 12, "bone", z=1)
    f.ellipse(85.6, 40, 2.8, 8, "red", z=1.1)
    f.ellipse(85.2, 40, 1.6, 4, "gold", z=1.2)
    bow = [(47 - draw, 24), (52, 31), (53.6, 39), (52, 47), (47 - draw, 54)]
    for a, b in zip(bow, bow[1:]):
        f.limb(*a, *b, 1.1, 1.1, "wood", z=5.2)
    hold = 47 - draw * 9
    f.line([bow[0], (hold, 39), bow[-1]], "cream")
    if t < 0.6:
        f.line([(hold, 39), (hold + 17, 39)], "tan")
        f.spark(hold + 17, 39, "white", 1)
    elif t < 0.7:
        x = 56 + (t - 0.6) * 280
        f.line([(x - 12, 39), (x, 39)], "tan")
    f.line([(79, 38), (85, 39)], "tan")
    if t > 0.68:
        f.line([(75, 41 + math.sin(t * 90) * (1 - t) * 3), (85, 41)], "tan")
    _arm(f, "moss", 52, 39)
    _arm(f, "moss", hold, 39, 29, 40, 5.3)


def juggler(s, t):
    f = s.front
    for k, mat in enumerate(("red", "gold", "slime_blue", "slime")):
        u = (t * 2 + k / 4) % 1.0
        side = 1 if int(t * 2 + k / 4) % 2 else -1
        f.ellipse(32 + side * _lerp(-14, 14, u), 34 - math.sin(u * math.pi) * 40, 3.3, 3.3, mat, z=6)
    _arm(f, "red", 47, 38 + math.sin(t * TAU * 2) * 3, 35, 41)
    _arm(f, "gold", 17, 38 - math.sin(t * TAU * 2) * 3, 29, 41)
    f.poly([(58, 60), (59, 55), (69, 55), (70, 60)], "purple", z=1)
    f.ellipse(64, 55, 5.6, 1.6, "stone_dark", z=1.1)
    for k in range(3):
        f.dot(61 + k * 3, 55, "yellow")


def wellman(s, t):
    f = s.front
    up = 0.5 - 0.5 * math.cos(t * TAU)
    f.limb(56, 22, 56, 50, 1.6, 1.6, "wood", z=0.9)
    f.limb(80, 22, 80, 50, 1.6, 1.6, "wood", z=0.9)
    f.poly([(50, 25), (68, 12), (86, 25)], "red", z=1.4)
    f.limb(54, 31, 82, 31, 1.8, 1.8, "wood", z=1.2)
    y = _lerp(47, 37, up)
    f.line([(68, 31), (68, y)], "cream")
    f.poly([(64, y), (72, y), (71, y + 7), (65, y + 7)], "leather", z=1.1)
    f.ellipse(68, 49, 14, 4, "stone_dark", z=1.05)
    f.poly([(54, 49), (82, 49), (80, 60), (56, 60)], "stone", z=1.3, cells=7)
    q = t * TAU * 2
    gx, gy = 49 + math.cos(q) * 3, 33 + math.sin(q) * 4
    f.limb(54, 31, gx + 1, gy, 1.1, 1.1, "steel", z=5)
    _arm(f, "cloth_blue", gx, gy)
    if up > 0.8:
        for k in range(3):
            f.spark(65 + k * 3, y + 9 + k % 2 * 3, "cyan", 1)


def beekeeper(s, t):
    f = s.front
    for x in (60, 78):
        f.limb(x, 54, x, 60, 1.4, 1.4, "wood", z=0.8)
    f.poly([(55, 53), (84, 53), (84, 55.4), (55, 55.4)], "wood", z=1)
    for k, (r, y) in enumerate(((10.5, 49), (10, 44.4), (8.4, 40), (6, 36), (3, 33))):
        f.ellipse(69, y, r, 3.2, "gold", z=1.2 + k * 0.1)
    f.ellipse(69, 48.6, 2.4, 2.2, "stone_dark", z=2)
    for k in range(9):
        q = t * TAU * (1 if k % 2 else -1) + k * 0.8
        x, y = 69 + math.cos(q) * (13 + k % 3 * 4), 40 + math.sin(q * 2 + k) * 11
        f.dot(x, y, "yellow")
        f.dot(x + 1, y, "black")
        f.dot(x, y - 1, "white")
    puff = math.sin(t * TAU)
    f.poly([(46, 40), (53, 39), (54, 47), (46, 47)], "steel", z=5.1)
    f.limb(53, 41, 58, 38, 1.4, 0.9, "steel", z=5.1)
    _arm(f, "bone", 46, 43 + puff)
    for k in range(3):
        u = (t + k / 3) % 1.0
        f.ellipse(60 + u * 9, 37 - u * 9, 1.4 + u * 2, 1.2 + u * 1.8, "stone", z=2.2)


def adept(s, t):
    f = s.front
    grow = _keys(t, [(0, 0.2), (0.6, 1), (0.66, 1.15), (0.7, 0), (1, 0.2)])
    gx, gy = 45, 36 - grow * 3
    _arm(f, "purple", gx, gy)
    _arm(f, "purple", gx - 1, gy + 6, 31, 41, 4.9)
    if t < 0.7:
        f.ellipse(56, gy + 2, 2 + grow * 5, 2 + grow * 5, "cyan", z=6, glow=True)
        for k in range(5):
            q = t * TAU * 2 + k * TAU / 5
            f.spark(56 + math.cos(q) * (6 + grow * 6), gy + 2 + math.sin(q) * (6 + grow * 6), "pink", 1 + k % 2)
    else:                                              # zase to bouchlo
        u = (t - 0.7) / 0.3
        for k in range(12):
            q = k * TAU / 12
            f.spark(56 + math.cos(q) * u * 24, gy + 2 + math.sin(q) * u * 22, ("cyan", "pink", "white")[k % 3], 2 if u < 0.5 else 1)
        f.ellipse(56, gy + 2 - u * 8, 5 + u * 3, 4 + u * 3, "stone", z=6)
    f.poly([(70, 54), (84, 53), (86, 59), (69, 60)], "red", z=1)
    f.poly([(71, 53), (77, 54.4), (84, 52), (84, 54), (77, 56.4), (71, 55)], "paper", z=1.1)
    f.line([(77, 54.6), (77, 57)], "umber")


def loader(s, t):
    f, b = s.front, s.back
    def crate(rig, x, y, z):
        rig.poly([(x - 6, y - 11), (x + 6, y - 11), (x + 6, y), (x - 6, y)], "fur_warm", z=z)
        rig.line([(x - 5, y - 10), (x + 5, y - 1)], "bark")
        rig.line([(x - 5, y - 1), (x + 5, y - 10)], "bark")
    crate(f, 66, 60, 1)
    crate(f, 79, 60, 1.1)
    lift = _keys(t, [(0, 0), (0.45, 1), (0.6, 1), (0.75, 1), (1, 0)])
    across = _keys(t, [(0, 0), (0.4, 0), (0.7, 1), (0.76, 1), (1, 1)])
    if t < 0.76:
        crate(f, _lerp(50, 72, across), _lerp(58, 48.6, lift), 5)
    else:
        crate(f, 72, 49, 1.2)
    hx = _lerp(46, 66, across) if t < 0.76 else _lerp(66, 44, (t - 0.76) / 0.24)
    hy = _lerp(54, 44, lift)
    _arm(f, "leather", hx, hy)
    _arm(f, "leather", hx - 2, hy + 4, 31, 41, 4.9)
    crate(b, 4, 60, 0)
    crate(b, 6, 48.6, 0.1)


def henwife(s, t):
    f = s.front
    throw = math.sin(t * TAU)
    f.poly([(28, 44), (40, 44), (38, 51), (30, 51)], "paper", z=5.4)
    _arm(f, "red", 48 + throw * 4, 40 - throw * 4)
    for k in range(7):
        u = (t + k / 7) % 1.0
        f.spark(52 + u * 22 + k % 3 * 3, 38 + u * u * 21, "gold", 1)
    for k, (x, mat) in enumerate(((60, "bone"), (72, "fur_warm"), (85, "bone"))):
        peck = max(0.0, math.sin(t * TAU * 2 + k * 2.1)) * 6
        f.limb(x - 1, 56, x - 1, 60, 0.7, 0.7, "gold", z=1)
        f.limb(x + 2, 56, x + 2, 60, 0.7, 0.7, "gold", z=1)
        f.blob([(x, 53, 4), (x + 4, 51.6, 3), (x + 6.4, 49, 1.6)], mat, z=1.2)
        f.ellipse(x - 4.4, 48 + peck, 2.4, 2.4, mat, z=1.3)
        f.limb(x - 3, 52, x - 4.4, 48 + peck, 2, 1.6, mat, z=1.25)
        f.ellipse(x - 4.4, 45.4 + peck, 1.3, 1, "red", z=1.4)
        f.dot(x - 7, 48.6 + peck, "gold")
        f.dot(x - 5, 47.6 + peck, "black")


def _look(robe, light, shade, trim, hat="none", hat_color="violet", hair="umber", **more):
    return Look(robe=robe, robe_light=light, robe_shade=shade, trim=trim, hat=hat, hat_color=hat_color, weapon="none", hair=hair, **more)


# řemeslo: (vzhled, kresba, snímků, fps, snímek úderu nebo -1, směry)
TRADES = {
    "washer": (_look("mist", "white", "ash", "sky", "hood", "sky", "gold", hat_shade="ocean"), washer, 10, 9.0, -1, ("side",)),
    "baker": (_look("cream", "white", "tan", "rust", "chef", uniform="apron"), baker, 10, 7.0, -1, ("side",)),
    "potter": (_look("rust", "tan", "clay", "cream", "none", hair="rust", uniform="apron"), potter, 16, 8.0, -1, ("side",)),
    "painter": (_look("violet", "orchid", "plum", "gold", "cap", "red"), painter, 12, 6.0, -1, ("side",)),
    "weaver": (_look("teal", "mint", "abyss", "cream", "hood", "cream", "rust", hat_shade="tan"), weaver, 12, 8.0, -1, ("side",)),
    "grinder": (_look("clay", "rust", "umber", "gold", "cap", "slate", beard="ash", uniform="apron"), grinder, 10, 12.0, -1, ("side",)),
    "shepherd": (_look("moss", "leaf", "forest", "tan", "hood", "bark", hat_shade="umber", beard="mist"), shepherd, 12, 6.0, -1, ("side",)),
    "milker": (_look("denim", "sky", "navy", "white", "hood", "white", "gold", hat_shade="mist"), milker, 10, 8.0, -1, ("side",)),
    "gardener": (_look("leaf", "lime", "moss", "yellow", "cap", "yellow", "clay"), gardener, 12, 8.0, -1, ("side",)),
    "mason": (_look("ash", "mist", "dusk", "amber", "cap", "amber", beard="black", uniform="apron"), mason, 12, 9.0, 6, ("side",)),
    "scribe": (_look("denim", "sky", "navy", "gold", "cap", "navy", "mist"), scribe, 16, 7.0, -1, ("side",)),
    "alchemist": (_look("plum", "violet", "night", "lime", "wizard", "plum", "mist", hat_shade="night", hat_band="lime", beard="mist"), alchemist, 15, 7.0, -1, ("side",)),
    "archer": (_look("moss", "leaf", "forest", "amber", "hood", "moss", hat_shade="forest"), archer, 16, 9.0, 11, ("side",)),
    "juggler": (_look("red", "salmon", "wine", "yellow", "cap", "yellow", "rust"), juggler, 12, 9.0, -1, ("side",)),
    "wellman": (_look("ocean", "sky", "abyss", "tan", "cap", "tan", beard="bark"), wellman, 14, 7.0, -1, ("side",)),
    "beekeeper": (_look("cream", "white", "tan", "gold", "hood", "cream", hat_shade="tan"), beekeeper, 14, 8.0, -1, ("side",)),
    "adept": (_look("orchid", "pink", "violet", "cyan", "wizard", "orchid", hat_shade="violet", hat_band="cyan"), adept, 16, 8.0, -1, ("side",)),
    "loader": (_look("tan", "peach", "rust", "umber", "none", hair="black", beard="black", uniform="apron"), loader, 16, 8.0, 12, ("side",)),
    "henwife": (_look("brick", "salmon", "wine", "cream", "hood", "cream", hat_shade="tan"), henwife, 12, 8.0, -1, ("side",)),
}

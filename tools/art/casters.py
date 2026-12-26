"""Druhá várka druhů do divočiny (D-279): hlavně střelci. Každý element má svoje vlastní nestvůry, aby hráč podle
siluety poznal, co na něj poletí. Kostry a pravidla kreslení jsou stejné jako ve wildlife.py.
"""
from __future__ import annotations

import math

from beasts import _eye, _foot, _leg, _teeth
from natives import STRIKE, _arc, _dust, _flame, _gear, rows
from sculpt import TAU
from wildlife import _arm, _body, _fins, _quad, _trail, _web, _wing


def _orb(rig, p, x, y, glow, r=6.0, far=12, z=4.5, rest=0.0):
    """Kouzlo v ruce nebo tlamě: při nápřahu roste, při úderu odletí."""
    g = rest + r * min(1.0, p.wind) * 0.8 + r * p.hit
    if g < 0.8 or p.down > 0.3:
        return
    x += p.hit * far
    rig.ellipse(x, y, g, g, glow, z=z, glow=True)
    rig.ellipse(x - g * 0.25, y - g * 0.25, g * 0.45, g * 0.45, "white", z=z + 0.1, glow=True)
    for k in range(4):
        a = p.w * 2 + k / 4 * TAU
        rig.spark(x + math.cos(a) * (g + 3), y + math.sin(a) * (g + 3), glow, 2 if k % 2 else 1)


def _bolt(rig, x, y, size, glow="gold", z=4.6):
    rig.poly([(x, y - size), (x + size * 0.7, y - size), (x + size * 0.3, y - size * 0.15), (x + size * 0.8, y - size * 0.15),
              (x - size * 0.1, y + size), (x + size * 0.1, y + size * 0.2), (x - size * 0.4, y + size * 0.2)], glow, z=z, glow=True)


def _float(p, height=8.0):
    """Výška vznášení; po smrti spadne na zem."""
    return (height + math.sin(p.w) * 1.6) * (1 - p.down)


# ===================================================================== louky

def gnome(rig, p):
    """Zahradní trpaslík: špičatá čepice, vousy až na zem a prak s kamenem."""
    cx, cy = _body(rig, p, "cloth_blue", "cloth_blue", by=45, wide=7.6, tall=6.4, legs="leather", foot="stone_dark", lunge=4, stride=4)
    rig.limb(cx - 7, cy + 4, cx + 8, cy + 3, 1.6, 1.6, "leather", z=1.8)
    rig.ellipse(cx + 2, cy + 3.6, 2.2, 2, "gold", z=1.9)
    hx, hy = cx + 2, cy - 10 + p.wind
    rig.poly([(hx - 6, hy + 1), (hx + 8, hy + 1), (hx + 7, hy + 9), (hx + 3, hy + 17), (hx - 2, hy + 11)], "bone", z=2)
    rig.ellipse(hx, hy, 6.4, 5.8, "flesh", z=2.1)
    rig.ellipse(hx + 6, hy + 1.6, 2.7, 2.4, "red", z=2.4)
    _eye(rig, hx + 2, hy - 1, "red", 1.2)
    rig.poly([(hx - 8, hy - 2), (hx + 8, hy - 3), (hx + 2, hy - 13), (hx - 7 - p.hit * 4 + math.sin(p.w), hy - 25)], "red", z=2.6)
    rig.limb(hx - 8, hy - 2.4, hx + 8, hy - 3, 1.8, 1.8, "bone", z=2.7)
    x, y = cx + 14 + p.hit * 3, cy - 4
    rig.limb(cx + 3, cy - 3, x, y + 2, 2.6, 2, "cloth_blue", z=3)
    rig.limb(x, y + 6, x, y - 2, 1.4, 1.2, "wood", z=3.2)
    for s in (-1, 1):
        rig.limb(x, y - 2, x + s * 4, y - 8, 1.2, 1, "wood", z=3.2)
    px = x - p.wind * 13 + p.hit * 16
    rig.line([(x - 4, y - 8), (px, y - 6), (x + 4, y - 8)] if not p.smear else [(x - 4, y - 8), (x + 4, y - 8)], "umber")
    rig.ellipse(px, y - 6, 3.2, 3, "stone", z=3.4)
    if p.smear:
        _dust(rig, px, y - 6, 0.8, "gold")


def cricket(rig, p):
    """Cvrček houslista: hraje tak falešně, že to bolí."""
    hop = abs(math.sin(p.w)) * 4 * p.walk
    cx, cy = 26 + p.hit * 3 - p.wind * 2, 43 - hop - p.b + p.down * 9
    for x, z in ((3, 0.5), (-1, 2.5)):
        rig.limb(cx - 5 + x, cy + 3, cx - 15 + x, cy - 9 + p.wind * 2, 2.6, 1.8, "slime", z=z)
        rig.limb(cx - 15 + x, cy - 9 + p.wind * 2, cx - 12 + x, 59 - hop, 1.5, 0.8, "slime", z=z + 0.02)
        rig.limb(cx + 3 + x, cy + 8, cx + 5 + x + math.sin(p.w) * 2 * p.walk, 59 - hop, 1.4, 0.8, "slime", z=z)
    rig.limb(cx - 11, cy + 7, cx + 1, cy - 1, 3.6, 6.4, "slime", z=1.5)
    rig.poly([(cx + 3, cy - 7), (cx - 17, cy + 9), (cx - 6, cy + 8), (cx + 5, cy + 1)], "moss", z=1.8)
    rig.limb(cx + 1, cy, cx + 4, cy - 8, 5.4, 4.6, "stone_dark", z=1.9)
    hx, hy = cx + 7, cy - 14
    rig.ellipse(hx, hy, 6, 6.6, "slime", z=2.2)
    _eye(rig, hx + 2, hy - 1, "red", 1.8)
    for k in (0, 1):
        _trail(rig, [(hx, hy - 5), (hx - 3 + k * 5, hy - 14), (hx - 12 + k * 7 + math.sin(p.w + k), hy - 19 + k * 3)], 0.9, 0.5, "slime", 2.1)
    vx, vy = cx + 14, cy - 6
    rig.blob([(vx, vy + 3, 4), (vx + 4, vy - 1, 3.2)], "wood", z=3)
    rig.limb(vx + 5, vy - 3, vx + 12, vy - 10, 1.3, 1, "stone_dark", z=3.1)
    saw = math.sin(p.w * 2) * 4 * (0.4 + p.wind) + p.hit * 7
    rig.limb(cx + 4, cy - 3, vx + 4 + saw * 0.5, vy + 6, 1.6, 1.2, "slime", z=3.2)
    rig.line([(vx - 5 + saw, vy - 7), (vx + 8 + saw, vy + 8)], "cream")
    if p.wind > 0.5 or p.smear:
        for k in range(3):
            x, y = vx + 8 + k * 5 + p.hit * 6, vy - 13 + (k * 7) % 15
            rig.ellipse(x, y, 2, 1.6, "mint", z=4, glow=True)
            rig.line([(x + 1.6, y), (x + 1.6, y - 7), (x + 4, y - 5)], "mint")


def ladybug(rig, p):
    """Beruška tanková: sedm teček, krunýř se při útoku rozevře."""
    cx, cy = 28 + p.hit * 10 - p.wind * 4, 46 - p.b + p.down * 6
    for k in range(3):
        for far in (1, 0):
            dx, up = _foot(p, k * 2 + far * 3, 3, 2.6)
            x = cx - 9 + k * 7 + far * 2
            rig.limb(x, cy + 6, x + 1 + dx, 59 - up, 1.7, 0.9, "stone_dark", z=0.4 if far else 2.6)
    open_ = p.wind * 7 + p.hit * 3
    if open_ > 1:
        rig.ellipse(cx - 12, cy - 9 - open_ * 0.5, 13, 5, "ice", z=0.8, rot=0.5)
    rig.ellipse(cx - 2, cy + 3, 14, 8, "stone_dark", z=1)
    rig.poly([(cx + 10, cy + 5), (cx - 17 - open_ * 0.4, cy + 5 - open_), (cx - 15 - open_ * 0.4, cy - 6 - open_), (cx - 6, cy - 13 - open_ * 0.7), (cx + 4, cy - 12), (cx + 10, cy - 4)], "red", z=1.6)
    for x, y in ((-11, 0), (-5, -8), (-4, 0), (3, -7), (4, 1)):
        rig.ellipse(cx + x - open_ * 0.2, cy + y - open_ * 0.5, 2.6, 2.5, "stone_dark", z=1.8)
    hx, hy = cx + 13, cy + 1
    rig.ellipse(hx, hy, 6, 6.4, "stone_dark", z=2)
    rig.ellipse(hx + 1, hy - 4, 2.4, 1.6, "bone", z=2.1)
    _eye(rig, hx + 3, hy, "amber", 1.4)
    for k in (0, 1):
        rig.limb(hx + 1, hy - 5, hx + 4 + k * 4, hy - 12 + k * 2 + math.sin(p.w + k), 0.9, 0.7, "stone_dark", z=1.9)
    for s in (-1, 1):
        rig.limb(hx + 4, hy + 4, hx + 11, hy + 4 + s * (1 + p.wind * 3), 1.6, 0.4, "bone", z=2.2)
    if p.smear:
        _dust(rig, hx + 12, hy + 4, 1, "white")


def kite(rig, p):
    """Utržený papírový drak: šklebí se, ocas z mašlí, metá poryvy větru."""
    cx, cy = 31 + p.hit * 6 - p.wind * 6, 28 - _float(p, 2) + p.down * 24
    t = math.sin(p.w) * 0.1 - p.wind * 0.25 + p.hit * 0.3
    ca, sa = math.cos(t), math.sin(t)

    def at(u, v):
        return cx + u * ca - v * sa, cy + u * sa + v * ca
    rig.poly([at(0, -20), at(14, -3), at(0, 19), at(-14, -3)], "red", z=1.4)
    rig.poly([at(0, -20), at(14, -3), at(0, -3)], "gold", z=1.5)
    rig.poly([at(0, 19), at(-14, -3), at(0, -3)], "teal", z=1.5)
    rig.limb(*at(0, -19), *at(0, 18), 0.9, 0.9, "wood", z=1.6)
    rig.limb(*at(-13, -3), *at(13, -3), 0.9, 0.9, "wood", z=1.6)
    for u in (-5, 5):
        rig.ellipse(*at(u, -6), 3, 3.4, "bone", z=1.8)
        rig.ellipse(*at(u + 1, -5.4), 1.4, 1.6, "red", z=1.9, glow=True)
    m = 2 + p.wind * 3 + p.hit * 2
    rig.poly([at(-7, 1), at(0, 3), at(7, 1), at(4, 3 + m), at(-4, 3 + m)], "stone_dark", z=1.8)
    pts = [at(0, 19)]
    for k in range(1, 6):
        pts.append((pts[-1][0] - 4.2, min(58, pts[-1][1] + 2.6 + math.sin(p.w + k * 1.2) * 3)))
    rig.line(pts, "cream")
    for k, (x, y) in enumerate(pts[1:]):
        for s in (-1, 1):
            rig.poly([(x, y), (x + s * 3.4, y - 2.4), (x + s * 3.4, y + 2.4)], ("gold", "purple", "slime")[k % 3], z=1.2)
    if p.smear:
        for k in range(3):
            _arc(rig, cx + 12 + k * 4, cy, 8 + k * 2, -0.9, 0.9, 2.4, "mint", k=p.smear)


def sunflower(rig, p):
    """Slunečnice: květ se natočí a vypálí paprsek."""
    x0 = 25
    hx, hy = 31 + p.hit * 6 - p.wind * 4 + math.sin(p.w) * 1.4, 25 - p.b + p.down * 27
    _trail(rig, [(x0, 59), (x0 - 2, 46 + p.down * 7), (hx - 4, hy + 6)], 3, 2.4, "moss", 1)
    for s in (-1, 1):
        w = math.sin(p.w + s) * 2
        rig.poly([(x0 - 1, 50), (x0 + s * 8, 41 + w), (x0 + s * 18, 43 + w), (x0 + s * 11, 51)], "slime", z=1.2)
    r = 15.5 + p.wind * 2.4
    for ring in (0, 1):
        for k in range(12):
            a = k / 12 * TAU + ring * 0.26 + p.w * 0.05
            rr = r - ring * 2
            rig.poly([(hx + math.cos(a - 0.2) * 8, hy + math.sin(a - 0.2) * 8), (hx + math.cos(a) * rr, hy + math.sin(a) * rr), (hx + math.cos(a + 0.2) * 8, hy + math.sin(a + 0.2) * 8)], "magma" if ring == 0 else "gold", z=1.5 + ring * 0.1)
    rig.ellipse(hx, hy, 9.6, 9.6, "leather", z=2)
    _eye(rig, hx, hy - 2, "white", 1.5)
    _eye(rig, hx + 6, hy - 2, "white", 1.5)
    rig.poly([(hx - 1, hy + 3), (hx + 7, hy + 2.6), (hx + 4, hy + 5 + p.wind * 2), (hx + 1, hy + 5 + p.wind * 2)], "stone_dark", z=2.4)
    if p.wind > 0.5:
        rig.ellipse(hx + 3, hy, 4.6 * p.wind, 4.6 * p.wind, "gold", z=3, glow=True)
    if p.smear:
        rig.poly([(hx + 6, hy - 3), (hx + 30, hy - 5), (hx + 30, hy + 5), (hx + 6, hy + 3)], "gold", z=3, glow=True)
        rig.poly([(hx + 6, hy - 1), (hx + 30, hy - 2), (hx + 30, hy + 2), (hx + 6, hy + 1)], "white", z=3.1, glow=True)


def mouse(rig, p):
    """Myší rytíř: knoflík jako štít, jehla jako kord."""
    cx, cy = _body(rig, p, "steel", "steel", by=46, wide=6.6, tall=6, legs="stone", foot="flesh", lunge=13)
    _trail(rig, [(cx - 6, cy + 5), (cx - 14, cy + 9), (cx - 20, cy + 4 + math.sin(p.w) * 3), (cx - 25, cy + 6)], 1.4, 0.6, "flesh", 0.7)
    rig.poly([(cx - 5, cy - 7), (cx - 2, cy - 7), (cx - 5, cy + 9), (cx - 14 + math.sin(p.w) * 2, cy + 10)], "red", z=1.2)
    hx, hy = cx + 3, cy - 12 + p.wind
    for x, z in ((3, 1.8), (-5, 2.6)):
        rig.ellipse(hx + x, hy - 7, 5.4, 5.6, "stone", z=z)
        rig.ellipse(hx + x + 0.6, hy - 6.6, 3.2, 3.6, "flesh", z=z + 0.02)
    rig.limb(hx, hy, hx + 9, hy + 3, 6, 2, "stone", z=2.2)
    rig.ellipse(hx + 11, hy + 3, 1.6, 1.4, "red", z=2.4)
    rig.poly([(hx - 7, hy - 1), (hx - 4, hy - 7), (hx + 4, hy - 7), (hx + 6, hy - 1)], "steel", z=2.7)
    _trail(rig, [(hx, hy - 7), (hx - 5, hy - 13), (hx - 12, hy - 12 + math.sin(p.w))], 2.4, 1, "red", 2.65)
    _eye(rig, hx + 5, hy + 0.6, "amber", 1.1)
    for k in (-1, 1):
        rig.line([(hx + 8, hy + 4), (hx + 14, hy + 4 + k * 3)], "cream")
    x, y, _ = _arm(rig, p, cx + 2, cy - 3, 2, "steel", "flesh", swing=0.5, rest=(9, 3))
    a = -0.15 - p.wind * 0.5 + p.hit * 0.1
    rig.limb(x, y, x + math.cos(a) * 21, y + math.sin(a) * 21, 1.3, 0.3, "bone", z=3.2)
    rig.ellipse(x + 1, y, 2.6, 2.6, "gold", z=3.3)
    rig.ellipse(cx - 2, cy + 1, 6, 6.4, "gold", z=3)
    for u, v in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6)):
        rig.dot(cx - 2 + u, cy + 1 + v, "umber")
    if p.smear:
        _dust(rig, x + 22, y, 0.9, "white")


def piggy(rig, p):
    """Prasátko pokladnička: střílí vlastní úspory."""
    cx, cy = 27 + p.hit * 3 - p.wind * 4, 42 - p.b + p.down * 8
    for x, ph, z in ((-9, 0.0, 0.4), (9, math.pi, 0.4), (-5, math.pi, 2.7), (11, 0.0, 2.7)):
        dx, up = _foot(p, ph, 3.4, 3)
        rig.limb(cx + x, cy + 8, cx + x + dx, 57 - up, 3.4, 3, "flesh", z=z)
        rig.ellipse(cx + x + dx + 0.6, 58.4 - up, 3.4, 1.6, "red", z=z + 0.02)
    _trail(rig, [(cx - 15, cy - 1), (cx - 20, cy - 5), (cx - 17, cy - 8), (cx - 21, cy - 10 + math.sin(p.w))], 1.4, 0.8, "flesh", 0.9)
    rig.blob([(cx - 4, cy, 13.4), (cx + 5, cy, 12.4)], "flesh", z=1.5)
    rig.rect(cx - 7, cy - 14, cx + 3, cy - 11.6, "stone_dark", z=1.9)
    rig.limb(cx - 1, cy - 15 - p.wind * 3 - math.sin(p.w), cx - 1, cy - 12, 3.4, 3.4, "gold", z=1.4)
    for x, z in ((6, 1.4), (12, 2.4)):
        rig.poly([(cx + x - 3, cy - 9), (cx + x + 1, cy - 18), (cx + x + 4, cy - 8)], "flesh", z=z)
    hx, hy = cx + 14, cy - 1
    rig.ellipse(hx - 1, hy, 7.4, 8, "flesh", z=2.1)
    rig.limb(hx + 4, hy + 2, hx + 9, hy + 2, 4.6, 4.4, "flesh", z=2.4)
    rig.ellipse(hx + 11, hy + 2, 2.2, 3.6 + p.wind, "red", z=2.5)
    for v in (-1.4, 1.6):
        rig.ellipse(hx + 11.6, hy + 2 + v, 0.9, 0.9, "stone_dark", z=2.6)
    _eye(rig, hx + 3, hy - 4, "gold", 1.5)
    rig.crack([(cx - 9, cy - 6), (cx - 6, cy - 1), (cx - 10, cy + 3), (cx - 7, cy + 7)], 2)
    if p.smear or p.hit > 0.5:
        for k in range(4):
            rig.ellipse(hx + 16 + k * 4, hy + 2 + (k % 2) * 5 - 3, 2.6, 3, "gold", z=4)
        _dust(rig, hx + 16, hy, 1, "gold")


# ===================================================================== les

def woodpecker(rig, p):
    """Datel: kladivo místo hlavy, rudá chocholka."""
    cx, cy = 28 + p.hit * 8 - p.wind * 5, 34 - _float(p, 2) + p.down * 20
    _wing(rig, cx + 2, cy - 2, 17, "stone_dark", p, 0.7, side=-1, speed=2)
    rig.poly([(cx - 5, cy + 4), (cx - 15, cy + 15), (cx - 11, cy + 17), (cx - 1, cy + 7)], "stone_dark", z=0.9)
    rig.limb(cx - 4, cy + 4, cx + 5, cy - 4, 5.4, 5.6, "stone_dark", z=1.5)
    rig.limb(cx - 1, cy + 6, cx + 8, cy - 2, 3, 3.4, "bone", z=1.6)
    for x in (0, 4):
        rig.limb(cx + x, cy + 8, cx + x + 3, cy + 14, 1.2, 0.8, "gold", z=1.4)
    hx, hy = cx + 11 + p.hit * 4 - p.wind * 6, cy - 11 + p.hit * 6 - p.wind * 2
    rig.limb(cx + 5, cy - 4, hx, hy, 4, 3.6, "stone_dark", z=1.8)
    rig.ellipse(hx, hy, 5.6, 5, "bone", z=2)
    rig.poly([(hx + 3, hy - 4), (hx - 3, hy - 13), (hx - 12, hy - 11 + p.wind * 2), (hx - 5, hy + 1)], "red", z=2.1)
    rig.poly([(hx + 4, hy - 2.4), (hx + 19, hy + 2), (hx + 4, hy + 3)], "steel", z=2.2)
    _eye(rig, hx + 2, hy - 0.6, "amber", 1.2)
    _wing(rig, cx - 1, cy - 2, 17, "stone_dark", p, 2.6, speed=2)
    if p.smear:
        _dust(rig, hx + 20, hy + 2, 1.2, "gold", 6)


def acorn(rig, p):
    """Žaludový panáček: čepička, klacíkové nohy, háže menší žaludy."""
    cx, cy = 28 + p.hit * 4 - p.wind * 3, 41 - p.b + p.down * 9
    for x, ph in ((-3, 0.0), (4, math.pi)):
        dx, up = _foot(p, ph, 4, 4)
        rig.limb(cx + x, cy + 9, cx + x + dx, 58 - up, 1.3, 1, "wood", z=0.6)
        rig.limb(cx + x + dx, 58 - up, cx + x + dx + 4, 59 - up, 1.2, 0.8, "wood", z=0.7)
    rig.poly([(cx - 10, cy - 5), (cx + 11, cy - 5), (cx + 9, cy + 5), (cx + 3, cy + 12), (cx, cy + 15), (cx - 3, cy + 12), (cx - 8, cy + 5)], "fur_warm", z=1.5)
    rig.ellipse(cx, cy - 8, 13, 6.4, "leather", z=2)
    for r in range(2):
        for k in range(5 - r):
            rig.ellipse(cx - 9 + k * 4.6 + r * 2.3, cy - 8 - r * 3, 2.3, 1.6, "fur", z=2.1)
    rig.limb(cx, cy - 13, cx + 3, cy - 19, 1.8, 1.4, "wood", z=1.9)
    rig.poly([(cx + 3, cy - 18), (cx + 12, cy - 23 + math.sin(p.w)), (cx + 14, cy - 17), (cx + 6, cy - 16)], "slime", z=2.2)
    _eye(rig, cx + 2, cy + 0.4, "red", 1.6)
    _eye(rig, cx + 8, cy + 0.4, "red", 1.6)
    rig.line([(cx - 1, cy - 3), (cx + 4, cy - 1.6)], "black")
    rig.poly([(cx + 2, cy + 5), (cx + 8, cy + 4), (cx + 6, cy + 7 + p.wind * 2)], "stone_dark", z=2.1)
    rig.limb(cx - 9, cy, cx - 15, cy + 6 + math.sin(p.w) * 2, 1.3, 1, "wood", z=1.2)
    x, y, _ = _arm(rig, p, cx + 8, cy - 1, 1.4, "wood", "wood", swing=0.9, rest=(8, 4))
    if p.hit > 0.3:
        x += 13
    rig.ellipse(x + 1, y - 2, 3, 3.6, "fur_warm", z=3.5)
    rig.ellipse(x + 1, y - 5, 3.4, 1.8, "leather", z=3.6)
    if p.smear:
        _dust(rig, x + 1, y - 2, 0.9, "gold")


def pixie(rig, p):
    """Zlomyslná víla: květinové šaty, motýlí křídla a hůlka s hvězdou."""
    cx, cy = 28 + p.hit * 5 - p.wind * 4, 37 - _float(p, 5) + p.down * 17
    beat = 0.75 + 0.25 * math.sin(p.w * 3)
    for s, z in ((0.8, 0.6), (1.0, 0.8)):
        rig.poly([(cx, cy - 4), (cx - 20 * beat * s, cy - 19), (cx - 24 * beat * s, cy - 9), (cx - 12 * beat, cy - 1)], "slime_blue", z=z)
        rig.poly([(cx, cy - 3), (cx - 17 * beat * s, cy + 3), (cx - 13 * beat * s, cy + 13), (cx - 3, cy + 2)], "purple", z=z - 0.05)
    for x in (-1, 3):
        rig.limb(cx + x, cy + 7, cx + x - 3 - math.sin(p.w + x) * 1.5, cy + 17, 1.7, 1.1, "flesh", z=1)
    rig.limb(cx + 1, cy - 4, cx, cy + 3, 3.4, 3.6, "moss", z=1.5)
    for k in range(5):
        x = cx - 8 + k * 4
        rig.poly([(cx - 2 + k, cy + 1), (x - 1, cy + 11 + (k % 2) * 2), (x + 3, cy + 10), (cx + k, cy + 1)], "purple" if k % 2 else "red", z=1.6)
    hx, hy = cx + 3, cy - 12
    rig.blob([(hx - 4, hy - 2, 5), (hx - 6, hy + 4, 4)], "gold", z=1.8)
    rig.ellipse(hx, hy, 5.4, 5.6, "flesh", z=2)
    rig.poly([(hx - 6, hy - 1), (hx - 3, hy - 7), (hx + 5, hy - 6), (hx + 3, hy - 3), (hx - 2, hy - 2)], "gold", z=2.2)
    rig.poly([(hx - 3, hy + 1), (hx - 10, hy - 4), (hx - 3, hy - 2)], "flesh", z=2.3)
    _eye(rig, hx + 2.6, hy + 0.4, "pink", 1.2)
    x, y, _ = _arm(rig, p, cx + 3, cy - 4, 1.4, "flesh", "flesh", swing=0.7, rest=(9, 2))
    a = -0.7 - p.wind * 0.5 + p.hit * 0.6
    tx, ty = x + math.cos(a) * 9, y + math.sin(a) * 9
    rig.limb(x, y, tx, ty, 0.9, 0.7, "bone", z=3.1)
    for k in range(5):
        b = -math.pi / 2 + k / 5 * TAU
        rig.poly([(tx + math.cos(b) * 4.4, ty + math.sin(b) * 4.4), (tx + math.cos(b + 0.7) * 2, ty + math.sin(b + 0.7) * 2), (tx + math.cos(b - 0.7) * 2, ty + math.sin(b - 0.7) * 2)], "gold", z=3.3, glow=True)
    rig.ellipse(tx, ty, 2, 2, "gold", z=3.3, glow=True)
    _orb(rig, p, tx + 2, ty, "gold", 4.6)
    for k in range(3):
        rig.spark(cx - 14 + k * 6, cy + 14 + (p.b * 6 + k * 4) % 9, "gold", 1)


def centipede(rig, p):
    """Stonožka: vztyčená přední půlka, nohy běží ve vlně."""
    pts = []
    for k in range(10):
        t = k / 9
        x = 7 + t * 34 + p.hit * t * t * 14 - p.wind * t * 6
        lift = max(0.0, t - 0.5) * 2
        y = 53 + math.sin(p.w + k * 0.9) * 1.6 - lift * (17 + p.wind * 7 - p.hit * 8) + p.down * lift * 15
        pts.append((x, y))
    for k, (x, y) in enumerate(pts):
        s = math.sin(p.w * 2 + k * 1.3) * 2.6
        for far in (1, 0):
            rig.limb(x, y, x + s * (1 if far else -1) - 1, min(59.4, y + 8), 1.2, 0.4, "gold", z=0.5 if far else 2.5)
        rig.ellipse(x, y, 5, 4.6, "red" if k % 2 else "magma", z=1 + k * 0.05)
        rig.ellipse(x - 1, y - 2.6, 2.6, 1.4, "gold", z=1.02 + k * 0.05)
    hx, hy = pts[-1][0] + 4, pts[-1][1] - 2
    rig.ellipse(hx, hy, 6, 5.4, "red", z=2)
    for k in (0, 1):
        _trail(rig, [(hx + 1, hy - 4), (hx + 6 + k * 3, hy - 13 + k * 3), (hx + 13 + k * 2, hy - 14 + k * 5 + math.sin(p.w + k) * 2)], 0.9, 0.5, "magma", 1.9)
    _eye(rig, hx + 3, hy - 1.4, "lime", 1.5)
    for s in (-1, 1):
        g = 2 + p.wind * 4
        rig.limb(hx + 4, hy + 2, hx + 9, hy + 2 + s * g, 1.7, 1.2, "stone_dark", z=2.3)
        rig.limb(hx + 9, hy + 2 + s * g, hx + 13, hy + 2 + s * g * 0.3, 1.2, 0.3, "stone_dark", z=2.31)
    if p.smear:
        _dust(rig, hx + 14, hy + 2, 1, "lime", 6)


def dryad(rig, p):
    """Dryáda: kůra místo kůže, vlasy z listí, luk z živé větve a jedové šípy."""
    cx, cy = _body(rig, p, "moss", "wood", by=38, wide=6.2, tall=9.4, legs="wood", foot="wood", lunge=2)
    for k in range(5):
        x = cx - 8 + k * 4
        rig.poly([(cx - 4 + k * 2, cy + 3), (x - 1, cy + 14 + (k % 2) * 2), (x + 3, cy + 12), (cx - 2 + k * 2, cy + 3)], "slime" if k % 2 else "moss", z=1.7)
    hx, hy = cx + 2, cy - 15 + p.wind * 0.6
    for k in range(6):
        rig.poly([(hx - 2, hy - 5), (hx - 9 - k * 0.8, hy - 6 + k * 4 + math.sin(p.w + k * 0.6)), (hx - 13 - k * 0.6, hy - 2 + k * 4.6 + math.sin(p.w + k * 0.6)), (hx - 5, hy + k * 2)], "slime" if k % 2 else "moss", z=1.9)
    rig.ellipse(hx, hy, 5.6, 6.2, "wood", z=2.1)
    rig.poly([(hx - 6, hy - 1), (hx - 4, hy - 8), (hx + 5, hy - 7), (hx + 5, hy - 4), (hx - 1, hy - 4)], "moss", z=2.3)
    rig.ellipse(hx - 1, hy - 7, 2.6, 2.4, "purple", z=2.4)
    _eye(rig, hx + 3, hy, "lime", 1.4)
    bx, by = cx + 15 + p.hit * 2, cy - 5
    rig.limb(cx + 3, cy - 6, bx, by, 2.2, 1.7, "wood", z=3)
    for s in (-1, 1):
        rig.limb(bx, by, bx + 1, by + s * 9, 1.5, 1.2, "wood", z=3.2)
        rig.limb(bx + 1, by + s * 9, bx - 5 - p.wind, by + s * 16, 1.2, 0.5, "wood", z=3.2)
    pull = p.wind * 11
    nock = bx - 5 - pull
    rig.line([(bx - 5 - p.wind, by - 16), (nock, by), (bx - 5 - p.wind, by + 16)], "cream")
    rig.limb(cx + 1, cy - 6, nock, by, 2, 1.6, "wood", z=2.9)
    ax = nock + p.hit * 19
    rig.limb(ax, by, ax + 18, by, 0.9, 0.9, "bone", z=3.4)
    rig.poly([(ax + 17, by - 3), (ax + 24, by), (ax + 17, by + 3)], "lime", z=3.5, glow=True)
    if p.smear:
        _dust(rig, ax + 20, by, 0.9, "lime")


def chameleon(rig, p):
    """Chameleon: oči každé jinam, stočený ocas, plive jedovaté hleny."""
    cx, cy = _quad(rig, p, "slime", by=45, half=9, back=6, front=7, leg=2.6, paw=1.6, lunge=4, reach=4)
    rig.limb(cx - 6, cy - 5, cx + 7, cy - 6, 3, 3.4, "teal", z=1.7)
    for k in range(4):
        rig.poly([(cx - 9 + k * 5, cy - 6), (cx - 8 + k * 5, cy - 12), (cx - 5 + k * 5, cy - 7)], "gold", z=1.4)
        rig.ellipse(cx - 8 + k * 5, cy + 1 + (k % 2) * 2, 2, 1.8, "gold", z=1.8)
    pts = [(cx - 9, cy + 1), (cx - 17, cy - 1)]
    for k in range(9):
        a = math.pi * 0.6 + k * 0.75
        r = 7 - k * 0.6
        pts.append((cx - 19 + math.cos(a) * r, cy + 5 - math.sin(a) * r))
    _trail(rig, pts, 3.4, 1.1, "slime", 0.9)
    hx, hy = cx + 16, cy - 5 + p.wind * 1.5
    rig.poly([(hx - 7, hy + 1), (hx - 9, hy - 13), (hx + 2, hy - 6)], "teal", z=1.9)
    rig.limb(cx + 8, cy - 2, hx, hy, 6.4, 5.6, "slime", z=1.95)
    rig.limb(hx, hy, hx + 9, hy + 2, 5.6, 3, "slime", z=2)
    look = math.sin(p.w) * 1.4
    rig.ellipse(hx + 2, hy - 4, 4.4, 4.2, "gold", z=2.3)
    rig.ellipse(hx + 3 + look * 0.6, hy - 4 + look, 1.5, 1.5, "stone_dark", z=2.4)
    rig.limb(hx + 2, hy + 4, hx + 11, hy + 4 + p.wind * 2 + p.hit * 3, 1.8, 1.2, "moss", z=2.1)
    if p.hit > 0.2:
        _trail(rig, [(hx + 9, hy + 3), (hx + 9 + p.hit * 9, hy + 2), (hx + 9 + p.hit * 17, hy)], 1.4, 2.4, "red", 2.6)
    _orb(rig, p, hx + 12, hy + 2, "lime", 4.4, 13)


def satyr(rig, p):
    """Faun: kozlí nohy a Panova flétna, která řeže větrem."""
    cx, cy = _body(rig, p, "flesh", "flesh", by=37, wide=6.8, tall=9, legs="fur_warm", foot="stone_dark", lunge=3)
    rig.blob([(cx - 3, cy + 7, 6), (cx + 4, cy + 7, 5.6)], "fur_warm", z=1.7)
    _trail(rig, [(cx - 7, cy + 5), (cx - 12, cy + 2 + math.sin(p.w) * 2)], 2, 2.6, "fur_warm", 0.9)
    rig.limb(cx - 6, cy - 7, cx + 6, cy + 3, 1.6, 1.6, "moss", z=1.8)
    hx, hy = cx + 4, cy - 15 + p.wind
    for z, o in ((1.9, 3), (2.7, -3)):
        _trail(rig, [(hx + o, hy - 5), (hx + o - 3, hy - 12), (hx + o - 9, hy - 12), (hx + o - 10, hy - 7)], 2.2, 0.7, "bone", z)
    rig.blob([(hx - 3, hy - 3, 5), (hx + 2, hy - 5, 4)], "fur_warm", z=2)
    rig.ellipse(hx, hy, 6, 6.2, "flesh", z=2.2)
    rig.poly([(hx - 1, hy + 4), (hx + 6, hy + 4), (hx + 3, hy + 12)], "fur_warm", z=2.3)
    rig.poly([(hx - 4, hy), (hx - 11, hy - 1), (hx - 4, hy + 3)], "flesh", z=2.4)
    _eye(rig, hx + 3, hy - 1, "mint", 1.4)
    fx, fy = hx + 9, hy + 3 - p.wind * 2
    for k in range(5):
        rig.limb(fx + k * 2.1, fy, fx + k * 2.1, fy + 10 - k * 1.6, 1.2, 1.2, "gold", z=3.2 + k * 0.01)
    rig.limb(fx - 1, fy + 3, fx + 10, fy + 2, 0.9, 0.9, "red", z=3.4)
    for z, o in ((3.0, 0), (3.5, 3)):
        rig.limb(cx + 2, cy - 5 + o, fx + 1 + o, fy + 6, 2.6, 1.8, "flesh", z=z)
    if p.wind > 0.4 or p.smear:
        for k in range(3):
            _arc(rig, fx + 9 + k * 4 + p.hit * 6, fy + 1, 6 + k * 2.4, -0.9, 0.9, 1.8, "mint", k=max(p.smear, 0.5))


def firefly(rig, p):
    """Světluška: lucerna v zadečku, při nápřahu oslepí."""
    cx, cy = 30 + p.hit * 4 - p.wind * 3, 33 - _float(p, 3) + p.down * 21
    glow = 7 + p.wind * 4 + p.b * 1.4 - p.down * 4
    for k in range(8):
        a = k / 8 * TAU + p.w * 0.25
        rig.spark(cx - 11 + math.cos(a) * (glow + 5), cy + 8 + math.sin(a) * (glow + 5), "gold", 1 + (k % 2))
    for k in range(3):
        rig.ellipse(cx - 5 - k * 4, cy + 3 + k * 3, 6.4, 6, "stone_dark", z=1.2 - k * 0.02)
    rig.ellipse(cx - 13, cy + 10, glow, glow * 0.95, "gold", z=1.5, glow=True)
    rig.ellipse(cx - 14, cy + 9, glow * 0.5, glow * 0.5, "white", z=1.6, glow=True)
    beat = math.sin(p.w * 4) * 0.35
    for k, z in ((0, 0.8), (1, 2.5)):
        rig.ellipse(cx - 9 + k * 3, cy - 10, 4.4, 11, "ice", z=z, rot=-0.9 + beat + k * 0.4)
    rig.poly([(cx + 4, cy - 5), (cx - 6, cy - 16 + beat * 4), (cx - 15, cy - 11), (cx - 4, cy)], "red", z=2.2)
    rig.ellipse(cx + 2, cy, 6, 5.6, "stone_dark", z=2)
    for k in range(3):
        rig.limb(cx - 1 + k * 3, cy + 4, cx + 1 + k * 4, cy + 11 + math.sin(p.w * 2 + k), 0.9, 0.5, "stone_dark", z=1.9)
    hx, hy = cx + 10, cy - 2
    rig.ellipse(hx, hy, 5, 5, "red", z=2.3)
    _eye(rig, hx + 2, hy - 1, "white", 2)
    for k in (0, 1):
        rig.limb(hx + 1, hy - 4, hx + 5 + k * 5, hy - 11 + k * 3, 0.8, 0.5, "stone_dark", z=2.2)
    _orb(rig, p, hx + 7, hy + 2, "gold", 4.4)


# ===================================================================== hory

def snowman(rig, p):
    """Sněhulák: hrnec na hlavě, uhlíkové oči, střílí sněhové koule z hrudi."""
    sq = math.sin(p.w) * 0.6
    cx = 28 + p.hit * 3 - p.wind * 3
    d = p.down
    rig.ellipse(cx, 50 + d * 4, 12.5 + d * 4, 10 - d * 4, "bone", z=1)
    rig.ellipse(cx, 36 - sq + d * 14, 9.8 + p.wind * 1.4, 8.8, "bone", z=1.3)
    hx, hy = cx + 2, 22 - sq * 1.6 + d * 26
    rig.ellipse(hx, hy, 7.6, 7.2, "bone", z=1.6)
    rig.limb(hx - 7, hy + 6, hx + 8, hy + 6, 2.2, 2.2, "red", z=1.9)
    rig.limb(hx - 6, hy + 7, hx - 12 - math.sin(p.w) * 2, hy + 15, 2.2, 1.8, "red", z=1.85)
    for k in range(3):
        rig.ellipse(cx + 5 - abs(k - 1), 32 + k * 4 - sq + d * 14, 1.3, 1.3, "stone_dark", z=1.8)
    for s in (0, 5):
        rig.ellipse(hx + s, hy - 1.4, 1.7, 1.9, "stone_dark", z=2)
        rig.dot(hx + s + 0.6, hy - 1.6, "ice")
    rig.poly([(hx + 4, hy + 0.6), (hx + 16, hy + 2.6), (hx + 4, hy + 3.4)], "magma", z=2.2)
    rig.poly([(hx - 8, hy - 5), (hx + 8, hy - 6), (hx + 6, hy - 15), (hx - 7, hy - 14)], "steel", z=2.3)
    rig.ellipse(hx - 9, hy - 8, 2.6, 2.6, "steel", z=2.2)
    for s, z in ((-1, 0.8), (1, 2.4)):
        x, y = cx + s * 9, 34 + d * 14
        ex, ey = x + s * 9 + (p.hit * 4 if s > 0 else 0), y - 6 - p.wind * 11 + math.sin(p.w + s) * 1.5 + p.hit * 3
        rig.limb(x, y, ex, ey, 1.4, 1, "wood", z=z)
        for k in (-1, 1):
            rig.limb(ex, ey, ex + s * 3, ey + k * 3 - 1, 0.8, 0.4, "wood", z=z)
    _orb(rig, p, cx + 13, 34, "cyan", 5, 14)


def crystal(rig, p):
    """Krystalovec: vznášející se shluk hranolů, uvnitř se láme světlo."""
    cx, cy = 29 + p.hit * 3 - p.wind * 3, 35 - _float(p, 4) + p.down * 17
    mats = ("purple", "ice", "teal", "slime_blue", "purple", "ice")
    for k in range(6):
        a = k / 6 * TAU + 0.3 + p.wind * 0.3
        ln = 17 + (k % 2) * 4 + math.sin(p.w + k) * 1 - p.wind * 3 + p.hit * 4
        tx, ty = cx + math.cos(a) * ln, cy + math.sin(a) * ln * 0.95
        nx, ny = -math.sin(a) * 4.6, math.cos(a) * 4.6
        mx, my = cx + math.cos(a) * ln * 0.6, cy + math.sin(a) * ln * 0.6
        rig.poly([(cx, cy), (mx + nx, my + ny), (tx, ty), (mx - nx, my - ny)], mats[k], z=1 + (k % 3) * 0.1)
        rig.line([(cx, cy), (tx, ty)], "white")
    rig.poly([(cx - 8, cy), (cx, cy - 10), (cx + 8, cy), (cx, cy + 10)], "bone", z=1.6)
    rig.ellipse(cx + 1, cy, 4.6 + p.wind * 1.5, 4.6 + p.wind * 1.5, "gold", z=1.8, glow=True)
    rig.ellipse(cx + 2.4, cy, 1.3, 3, "stone_dark", z=1.9)
    for k in range(4):
        a = p.w + k / 4 * TAU
        x, y = cx + math.cos(a) * 24, cy + math.sin(a) * 8
        rig.poly([(x - 1.6, y), (x, y - 3), (x + 1.6, y), (x, y + 3)], "ice", z=2 if math.sin(a) > 0 else 0.5)
    _orb(rig, p, cx + 11, cy, "gold", 5)


def storm(rig, p):
    """Bouřkový mrak: zamračený, pod sebou má déšť, z pusy hromy."""
    cx, cy = 29 + p.hit * 5 - p.wind * 3, 27 - _float(p, 2) + p.down * 24
    puff = p.wind * 1.6 + math.sin(p.w) * 0.6
    rig.blob([(cx - 13, cy + 3, 7.4), (cx - 5, cy - 5, 9 + puff), (cx + 6, cy - 6, 9.4 + puff), (cx + 14, cy + 2, 7.6), (cx, cy + 4, 8.6)], "stone_dark", z=1.4)
    rig.blob([(cx - 5, cy - 8, 5), (cx + 6, cy - 9, 5.4)], "steel", z=1.5)
    for s in (0, 9):
        _eye(rig, cx - 1 + s, cy - 1, "gold", 2)
    rig.limb(cx - 5, cy - 6, cx + 1, cy - 4, 1.2, 1.2, "stone_dark", z=5.5)
    rig.limb(cx + 6, cy - 4, cx + 12, cy - 6, 1.2, 1.2, "stone_dark", z=5.5)
    rig.ellipse(cx + 4, cy + 5, 3.6, 1.4 + p.wind * 2 + p.hit * 2, "shadow", z=1.9)
    if p.down < 0.5:
        for k in range(6):
            x = cx - 14 + k * 5.4
            y = cy + 14 + ((p.w * 4 + k * 7) % 17)
            rig.line([(x, y), (x - 1.4, y + 4)], "cyan")
        for k in (0, 1):
            if int(p.w * 2 + k * 2) % 4 == 0 or p.wind > 0.7:
                _bolt(rig, cx - 8 + k * 15, cy + 18, 7)
    if p.smear:
        _bolt(rig, cx + 23, cy + 8, 11)
        _dust(rig, cx + 24, cy + 19, 1.1, "gold", 6)


def penguin(rig, p):
    """Tučňák generál: šálu a čepici má proti zimě, ledové krychle proti tobě."""
    tilt = math.sin(p.w) * 2.4 * p.walk
    cx, cy = 28 + p.hit * 4 - p.wind * 3, 42 - p.b + p.down * 9
    for x, ph in ((-5, 0.0), (4, math.pi)):
        dx, up = _foot(p, ph, 3, 2.6)
        rig.poly([(cx + x - 3 + dx, 57 - up), (cx + x + 6 + dx, 59.4 - up), (cx + x - 4 + dx, 59.4 - up)], "gold", z=0.8)
    rig.poly([(cx - 8, cy + 8), (cx - 15, cy + 15), (cx - 5, cy + 13)], "stone_dark", z=0.7)
    rig.blob([(cx, cy + 5, 11), (cx + tilt * 0.4, cy - 5, 8.6)], "stone_dark", z=1.4)
    rig.blob([(cx + 4, cy + 6, 7.6), (cx + 4 + tilt * 0.4, cy - 3, 5.4)], "bone", z=1.5)
    hx, hy = cx + 2 + tilt, cy - 16 + p.wind
    rig.ellipse(hx, hy, 7, 6.4, "stone_dark", z=2)
    rig.ellipse(hx + 3, hy + 0.6, 3.8, 3.8, "bone", z=2.1)
    rig.poly([(hx + 5, hy - 1), (hx + 14, hy + 1.4), (hx + 5, hy + 3.4)], "magma", z=2.3)
    _eye(rig, hx + 3, hy - 0.6, "cyan", 1.2)
    rig.poly([(hx - 7, hy - 3), (hx + 8, hy - 4), (hx + 5, hy - 11), (hx - 6, hy - 10)], "cloth_blue", z=2.4)
    rig.ellipse(hx + 1, hy - 7, 1.8, 1.8, "gold", z=2.5)
    rig.limb(hx - 7, hy + 6.4, hx + 7, hy + 6.4, 2, 2, "red", z=2.2)
    rig.limb(cx - 7, cy - 6, cx - 13 - p.wind * 3, cy + 4 - p.wind * 8 + math.sin(p.w) * 2, 3, 1.4, "stone_dark", z=1.2)
    x, y = cx + 13 + p.hit * 4 - p.wind * 9, cy - 1 - p.wind * 17
    rig.limb(cx + 4, cy - 7, x, y, 3.2, 1.8, "stone_dark", z=3)
    if p.hit > 0.3:
        x += 13
    rig.rect(x - 1, y - 7, x + 7, y + 1, "ice", z=3.3)
    rig.line([(x, y - 5), (x + 3, y - 6)], "white")
    if p.smear:
        _dust(rig, x + 4, y - 3, 1.1, "cyan", 6)


def dwarf(rig, p):
    """Trpaslík dynamitník: rohatá helma, zrzavé vousy a zapálená tyč."""
    cx, cy = _body(rig, p, "steel", "steel", by=43, wide=9, tall=8, legs="leather", foot="stone_dark", lunge=3, stride=4)
    rig.limb(cx - 9, cy + 5, cx + 9, cy + 4, 1.9, 1.9, "leather", z=1.7)
    for k in range(3):
        rig.limb(cx - 6 + k * 4, cy + 4, cx - 6 + k * 4, cy + 10, 1.4, 1.4, "red", z=1.8)
    hx, hy = cx + 4, cy - 12 + p.wind
    rig.poly([(hx - 7, hy), (hx + 8, hy + 1), (hx + 8, hy + 10), (hx + 3, hy + 17), (hx, hy + 12), (hx - 4, hy + 15), (hx - 7, hy + 8)], "magma", z=2)
    rig.ellipse(hx + 1, hy, 6.4, 5.4, "flesh", z=2.2)
    rig.ellipse(hx + 7, hy + 1.6, 2.6, 2.2, "flesh", z=2.4)
    rig.limb(hx + 1, hy + 4, hx + 9, hy + 4.6, 2.2, 1.6, "magma", z=2.35)
    _eye(rig, hx + 3.4, hy - 0.6, "amber", 1.3)
    rig.poly([(hx - 8, hy - 2), (hx + 8, hy - 3), (hx + 5, hy - 10), (hx - 5, hy - 10)], "steel", z=2.6)
    rig.limb(hx - 8, hy - 2.6, hx + 8, hy - 3, 1.4, 1.4, "gold", z=2.7)
    for s, z in ((-1, 2.55), (1, 2.65)):
        _trail(rig, [(hx + s * 5, hy - 7), (hx + s * 11, hy - 9), (hx + s * 11, hy - 15)], 2, 0.6, "bone", z)
    x, y, _ = _arm(rig, p, cx + 4, cy - 4, 3.2, "leather", "flesh", swing=0.85, rest=(9, 5))
    if p.hit > 0.3:
        x += 14
    rig.limb(x, y - 1, x + 3, y - 9, 2.2, 2.2, "red", z=3.5)
    rig.line([(x + 3, y - 11), (x + 5, y - 14), (x + 3, y - 16)], "cream")
    rig.spark(x + 3, y - 17, "amber", 3)
    if p.smear:
        _dust(rig, x + 3, y - 8, 1.2, "amber", 7)


def wyvern(rig, p):
    """Bouřkový wyvern: dlouhý krk, křídla přes celý obrázek, v hrdle výboj."""
    cx, cy = 26 + p.hit * 4 - p.wind * 4, 35 - _float(p, 3) + p.down * 18
    _web(rig, cx + 3, cy - 4, 25, "purple", p, 0.6)
    s = math.sin(p.w) * 2.4
    _trail(rig, [(cx - 5, cy + 3), (cx - 13, cy + 9), (cx - 20, cy + 7 + s), (cx - 26, cy + 11 + s)], 4.4, 1.1, "cloth_blue", 0.8)
    rig.poly([(cx - 24, cy + 8 + s), (cx - 31, cy + 9 + s), (cx - 25, cy + 15 + s)], "gold", z=0.85)
    rig.limb(cx - 6, cy + 3, cx + 6, cy - 1, 6, 6.6, "cloth_blue", z=1.5)
    rig.limb(cx - 3, cy + 6, cx + 8, cy + 3, 3, 3.6, "gold", z=1.6)
    for x in (-2, 3):
        rig.limb(cx + x, cy + 7, cx + x + 3, cy + 14, 2, 1.2, "cloth_blue", z=1.4)
        for k in (-1, 0, 1):
            rig.limb(cx + x + 3, cy + 14, cx + x + 4 + k * 2, cy + 18, 0.9, 0.3, "bone", z=1.45)
    hx, hy = cx + 20 - p.wind * 6 + p.hit * 4, cy - 14 - p.wind * 2 + p.hit * 6
    _trail(rig, [(cx + 5, cy - 2), (cx + 13, cy - 6), (hx - 3, hy)], 5, 3.4, "cloth_blue", 1.8)
    for k in range(3):
        _fins(rig, cx + 7 + k * 4, cy - 7 - k * 2.4, 5, 2.2, "gold", 1.7, lean=-3)
    rig.ellipse(hx, hy, 5.4, 4.8, "cloth_blue", z=2.1)
    for z, o in ((2.0, 2), (2.5, -1)):
        rig.limb(hx - 2 + o, hy - 3, hx - 10 + o, hy - 8, 1.5, 0.4, "bone", z=z)
    jaw = p.wind * 3 + p.hit * 3
    rig.limb(hx + 2, hy, hx + 11, hy + 1, 3.6, 1.8, "cloth_blue", z=2.2)
    rig.limb(hx + 1, hy + 3, hx + 9, hy + 3 + jaw, 2, 1.2, "cloth_blue", z=2.1)
    _eye(rig, hx + 2.4, hy - 1.6, "gold", 1.3)
    _web(rig, cx - 1, cy - 3, 25, "cloth_blue", p, 2.7)
    if p.wind > 0.5:
        rig.ellipse(hx + 11, hy + 3, 3.4 * p.wind, 3.4 * p.wind, "gold", z=3, glow=True)
    if p.smear:
        _bolt(rig, hx + 17, hy + 8, 10)


def gnoll(rig, p):
    """Gnol: hyení hlava, hrbatá záda s hřívou a řetězový bijec."""
    cx, cy = _body(rig, p, "fur_warm", "fur_warm", by=37, wide=8, tall=10, legs="fur_warm", foot="leather", lunge=10)
    for k in range(5):
        rig.poly([(cx - 8 + k * 2.4, cy - 2 - k * 3), (cx - 14 + k * 2.6, cy - 8 - k * 3), (cx - 4 + k * 2.4, cy - 6 - k * 3)], "stone_dark", z=1.3)
    for k in range(4):
        rig.ellipse(cx - 4 + k * 3, cy - 3 + (k * 5) % 9, 1.5, 1.4, "leather", z=1.7)
    rig.poly([(cx - 8, cy + 5), (cx + 8, cy + 4), (cx + 5, cy + 13), (cx, cy + 10), (cx - 6, cy + 13)], "red", z=1.8)
    hx, hy = cx + 10, cy - 13 + p.wind * 2 + p.hit * 3
    for x, z in ((-4, 2.0), (0, 2.6)):
        rig.ellipse(hx + x, hy - 6, 3, 5, "fur_warm", z=z, rot=-0.2)
        rig.ellipse(hx + x + 0.4, hy - 6, 1.6, 3.2, "flesh", z=z + 0.02)
    rig.limb(cx + 3, cy - 8, hx, hy, 6, 5.4, "fur_warm", z=2.1)
    rig.limb(hx + 1, hy + 1, hx + 10, hy + 3, 4.4, 2.8, "stone_dark", z=2.3)
    _teeth(rig, [(hx + 5, hy + 5, 1), (hx + 8, hy + 5, 1), (hx + 11, hy + 5, 1)], z=2.25, size=1.3 + p.wind)
    _eye(rig, hx + 2, hy - 1.4, "amber", 1.3)
    x, y, a = _arm(rig, p, cx + 3, cy - 6, 3.4, "fur_warm", "leather")
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(x - ux * 5, y - uy * 5, x + ux * 9, y + uy * 9, 1.5, 1.5, "wood", z=3.1)
    ex, ey = x + ux * 9, y + uy * 9
    hang = 1 - max(p.wind, p.hit)
    bx, by = ex + ux * 12 * (1 - hang) + 3 * hang + math.sin(p.w) * 2 * hang, ey + uy * 12 * (1 - hang) + 11 * hang
    rig.line([(ex, ey), ((ex + bx) / 2 + 1, (ey + by) / 2), (bx, by)], "mist")
    for k in range(8):
        b = k / 8 * TAU
        rig.limb(bx, by, bx + math.cos(b) * 7.4, by + math.sin(b) * 7.4, 1.4, 0.3, "steel", z=3.2)
    rig.ellipse(bx, by, 4.8, 4.8, "steel", z=3.3)
    _arc(rig, cx + 4, cy - 6, 33, -1.7, 0.5, 7, "amber", k=p.smear)


# ===================================================================== voda

def seahorse(rig, p):
    """Mořský koník: stočený ocásek, hřebínek, fouká ledové bubliny."""
    cx, cy = 28 + p.hit * 3 - p.wind * 3, 34 - _float(p, 3) + p.down * 16
    pts = [(cx, cy + 4), (cx - 4, cy + 12)]
    for k in range(8):
        a = math.pi * 0.9 + k * 0.72
        r = 6.4 - k * 0.6
        pts.append((cx + 1 + math.cos(a) * r, cy + 17 - math.sin(a) * r * -1))
    _trail(rig, pts, 5, 1, "gold", 1)
    rig.blob([(cx, cy + 3, 7), (cx + 2, cy - 4, 6.6)], "gold", z=1.4)
    for k in range(5):
        rig.line([(cx - 5 + k * 0.4, cy - 6 + k * 4), (cx + 6 + k * 0.2, cy - 5 + k * 4)], "rust")
        _fins(rig, cx - 6 + k * 0.4, cy - 7 + k * 4, 2, 4, "magma", 0.9, lean=-3)
    rig.poly([(cx - 5, cy), (cx - 15, cy - 5 + math.sin(p.w * 3) * 3), (cx - 14, cy + 6), (cx - 5, cy + 5)], "slime_blue", z=1.2)
    hx, hy = cx + 5, cy - 15 + p.wind * 2
    rig.limb(cx + 1, cy - 6, hx - 2, hy, 5, 4.6, "gold", z=1.6)
    for k in range(4):
        rig.poly([(hx - 5 + k * 2.6, hy - 3), (hx - 7 + k * 3, hy - 11 + abs(k - 1.5)), (hx - 2 + k * 2.6, hy - 4)], "magma", z=1.7)
    rig.ellipse(hx, hy, 5.8, 5.2, "gold", z=2)
    rig.limb(hx + 4, hy + 2, hx + 13, hy + 4, 2.4, 2, "gold", z=2.1)
    rig.ellipse(hx + 14.4, hy + 4.2, 1.5, 2.6, "magma", z=2.2)
    _eye(rig, hx + 1.6, hy - 0.6, "cyan", 1.7)
    _orb(rig, p, hx + 18, hy + 4, "cyan", 4.6, 7)
    for k in range(3):
        rig.spark(hx + 12 - k * 3, hy - 9 - (p.b * 7 + k * 4) % 9, "cyan", 1)


def puffer(rig, p):
    """Čtverzubec: nafoukne se a vystříkne jed."""
    r = 11 + p.wind * 5.5 - p.hit * 1.5 + math.sin(p.w) * 0.6
    cx, cy = 29 + p.hit * 4 - p.wind * 2, 35 - _float(p, 4) + p.down * 14
    for k in range(14):
        a = k / 14 * TAU
        ln = r + 3 + p.wind * 2.5
        rig.limb(cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8, cx + math.cos(a) * ln, cy + math.sin(a) * ln, 1.5, 0.3, "bone", z=1)
    f = math.sin(p.w * 2) * 3
    rig.poly([(cx - r + 1, cy), (cx - r - 10, cy - 7 + f), (cx - r - 7, cy), (cx - r - 10, cy + 7 + f)], "purple", z=0.9)
    rig.ellipse(cx, cy, r, r * 0.95, "gold", z=1.5)
    rig.ellipse(cx + 2, cy + r * 0.4, r * 0.8, r * 0.52, "bone", z=1.6)
    for k in range(5):
        a = -2.7 + k * 0.42
        rig.ellipse(cx + math.cos(a) * r * 0.66, cy + math.sin(a) * r * 0.66, 2, 1.7, "leather", z=1.7)
    rig.poly([(cx - 2, cy + 2), (cx - 9, cy + 1 + f), (cx - 8, cy + 8 + f), (cx - 1, cy + 5)], "purple", z=2)
    for s in (0, 7.4):
        rig.ellipse(cx + 1.6 + s, cy - 3, 3.3, 3.5, "bone", z=2.1)
        rig.ellipse(cx + 2.4 + s, cy - 3, 1.6, 1.8, "stone_dark", z=2.2)
    rig.ellipse(cx + 7, cy + 3.6, 2.6, 1.7 + p.hit * 1.4, "red", z=2.2)
    _orb(rig, p, cx + r + 2, cy + 4, "lime", 4.6, 9)


def siren(rig, p):
    """Siréna: mořská panna na skále, její zpěv je zaklínadlo."""
    cx, cy = 28 + p.hit * 2 - p.wind * 2, 35 - p.b + p.down * 12
    rig.poly([(8, 60), (13, 52), (24, 49), (40, 51), (47, 60)], "stone_dark", z=0.8, cells=7)
    f = math.sin(p.w) * 2
    _trail(rig, [(cx - 1, cy + 7), (cx + 6, cy + 14), (cx + 14, cy + 12), (cx + 20, cy + 5 + f)], 6.4, 1.8, "teal", 1.2)
    rig.poly([(cx + 19, cy + 6 + f), (cx + 16, cy - 4 + f), (cx + 22, cy + 1 + f), (cx + 29, cy - 1 + f)], "slime_blue", z=1.3)
    rig.limb(cx, cy - 6, cx - 1, cy + 5, 5, 5.2, "flesh", z=1.5)
    rig.blob([(cx - 1, cy - 4, 3.6), (cx + 4, cy - 4, 3.2)], "purple", z=1.7)
    hx, hy = cx + 2, cy - 16
    for k in range(5):
        _trail(rig, [(hx - 3, hy - 4), (hx - 9 - k, hy + 2 + k), (hx - 7 - k * 1.4, hy + 13 + k * 2 + math.sin(p.w + k * 0.7) * 1.6)], 3, 1.2, "red", 1.35 + k * 0.01)
    rig.ellipse(hx, hy, 5.8, 6.2, "flesh", z=2)
    rig.poly([(hx - 7, hy + 1), (hx - 5, hy - 8), (hx + 4, hy - 8), (hx + 6, hy - 3), (hx, hy - 4), (hx - 3, hy)], "red", z=2.2)
    for k in range(3):
        rig.limb(hx - 3 + k * 3, hy - 7, hx - 4 + k * 4, hy - 13 - (k == 1) * 2, 1.2, 0.4, "gold", z=2.3)
    _eye(rig, hx + 3, hy - 0.6, "cyan", 1.3)
    rig.ellipse(hx + 4, hy + 3.4, 1.4, 0.8 + p.wind * 1.6 + p.hit * 1.4, "stone_dark", z=2.3)
    for far in (1, 0):
        x, y = cx + 13 + p.hit * 5 - far * 3, cy - 7 - p.wind * 9 + far * 4 + f * 0.4
        rig.limb(cx + 3, cy - 6, x, y, 1.9, 1.4, "flesh", z=1.3 if far else 3)
    _orb(rig, p, cx + 17, cy - 9, "violet", 5, 12)
    if p.wind > 0.4 or p.smear:
        for k in range(2):
            _arc(rig, hx + 5, hy + 3, 11 + k * 6, -0.8, 0.5, 1.6, "violet", k=max(0.6, p.smear))


def shark(rig, p):
    """Žralok souše: ploutev pluje zemí a tlama vyrazí."""
    cx, cy = 26 + p.hit * 11 - p.wind * 6, 43 - p.b - p.wind * 4 + p.down * 9
    s = math.sin(p.w) * 3
    rig.poly([(cx - 15, cy + 2), (cx - 27, cy - 10 + s), (cx - 21, cy + 3), (cx - 25, cy + 10 + s), (cx - 13, cy + 6)], "steel", z=0.9)
    rig.poly([(cx - 5, cy - 6), (cx - 9, cy - 22), (cx + 5, cy - 7)], "steel", z=1)
    rig.limb(cx - 14, cy + 3, cx - 1, cy, 3.4, 9.6, "steel", z=1.4)
    rig.limb(cx - 1, cy, cx + 12, cy - 2, 9.6, 6.4, "steel", z=1.41)
    rig.limb(cx - 9, cy + 6, cx + 8, cy + 5, 3, 4, "bone", z=1.5)
    for x, ph, z in ((-3, 0.0, 0.8), (5, math.pi, 2.4)):
        dx, up = _foot(p, ph, 3, 2)
        rig.poly([(cx + x - 4, cy + 5), (cx + x + 4, cy + 5), (cx + x + 1 + dx, 59.4 - up), (cx + x - 8 + dx, 59.4 - up)], "steel", z=z)
    gape = 2.4 + p.wind * 5 + (0.3 if p.smear else 0) * 4
    rig.poly([(cx + 5, cy - 7), (cx + 25, cy - 4 - p.wind * 4), (cx + 21, cy - p.wind * 2), (cx + 7, cy + 2)], "steel", z=2)
    rig.poly([(cx + 6, cy + 1), (cx + 20, cy + 1 + gape), (cx + 9, cy + 8)], "bone", z=1.9)
    rig.poly([(cx + 8, cy + 0.4), (cx + 21, cy - p.wind * 2), (cx + 19, cy + 1 + gape), (cx + 9, cy + 3)], "red", z=1.85)
    _teeth(rig, [(cx + 10 + k * 3, cy + 0.6 - p.wind * k * 0.5, 1) for k in range(4)], z=2.1, size=1.8)
    _teeth(rig, [(cx + 11 + k * 3, cy + 2 + gape * (0.4 + k * 0.2), -1) for k in range(3)], z=2.1, size=1.6)
    _eye(rig, cx + 12, cy - 5 - p.wind, "red", 1.4)
    for k in range(3):
        rig.line([(cx + 1 + k * 2, cy - 3), (cx + k * 2, cy + 3)], "slate")
    if p.smear:
        _dust(rig, cx + 25, cy + 2, 1.2, "cyan", 6)


def pelican(rig, p):
    """Pelikán: vak pod zobákem plný ryb, které plive."""
    cx, cy = 23 + p.hit * 3 - p.wind * 3, 40 - p.b + p.down * 12
    for x, ph in ((-2, 0.0), (3, math.pi)):
        dx, up = _foot(p, ph, 3.4, 3)
        rig.limb(cx + x, cy + 8, cx + x + dx, 57 - up, 1.5, 1.2, "gold", z=0.6)
        rig.poly([(cx + x - 1 + dx, 57 - up), (cx + x + 7 + dx, 59.4 - up), (cx + x - 2 + dx, 59.4 - up)], "gold", z=0.7)
    rig.poly([(cx - 8, cy), (cx - 19, cy + 5), (cx - 8, cy + 8)], "stone_dark", z=1)
    rig.blob([(cx - 3, cy + 2, 9.6), (cx + 4, cy, 7.8)], "bone", z=1.4)
    _wing(rig, cx + 1, cy - 2, 14 + p.wind * 4, "stone_dark", p, 2.4, deg=0.25 + p.wind * 0.6)
    hx, hy = cx + 9 - p.wind * 3 + p.hit * 4, cy - 21 + p.wind * 2 + p.hit * 6
    _trail(rig, [(cx + 5, cy - 3), (cx + 11, cy - 9), (cx + 6 + p.hit * 3, cy - 16), (hx, hy)], 4, 3, "bone", 1.8)
    rig.ellipse(hx, hy, 5, 4.6, "bone", z=2)
    rig.poly([(hx - 3, hy - 3), (hx - 11, hy - 7 + math.sin(p.w)), (hx - 4, hy)], "gold", z=1.95)
    gape = p.hit * 5
    rig.poly([(hx + 3, hy - 2.4), (hx + 25, hy + 3 - gape * 0.6), (hx + 3, hy + 1.6)], "magma", z=2.4)
    bag = 7 + p.wind * 5 - p.hit * 4
    rig.poly([(hx + 1, hy + 1), (hx + 23, hy + 4 + gape), (hx + 15, hy + 4 + bag + gape * 0.5), (hx + 6, hy + 3 + bag)], "gold", z=2.2)
    _eye(rig, hx + 1.6, hy - 1, "red", 1.2)
    if p.hit > 0.4:
        fx, fy = hx + 26, hy + 5
        rig.ellipse(fx, fy, 5, 2.8, "steel", z=4)
        rig.poly([(fx - 4, fy), (fx - 9, fy - 3.4), (fx - 9, fy + 3.4)], "steel", z=3.9)
        rig.dot(fx + 3, fy - 0.6, "black")
        _dust(rig, fx, fy, 0.9, "cyan")


def clam(rig, p):
    """Zéva: v lastuře má perlu, která střílí světlo."""
    op = 0.35 + p.wind * 0.55 + p.hit * 0.35 + math.sin(p.w) * 0.06 - p.down * 0.3
    hop = abs(math.sin(p.w)) * 4 * p.walk
    cx, cy = 28, 50 - hop + p.down * 2
    rig.poly([(cx - 19, cy - 1), (cx + 17, cy - 1), (cx + 14, cy + 6), (cx + 5, cy + 9.4), (cx - 8, cy + 9.4), (cx - 16, cy + 6)], "purple", z=1.8)
    for k in range(5):
        rig.line([(cx - 13 + k * 6.4, cy), (cx - 8 + k * 4, cy + 9)], "pink")
    rig.ellipse(cx - 1, cy - 1.6, 16, 4.6, "flesh", z=1.2)
    h = 27 * op + 4
    top = [(cx - 19, cy - 2)]
    for k in range(7):
        t = k / 6
        x = cx - 21 + t * 36 - op * 5
        top.append((x, cy - 3 - h * (0.6 + 0.55 * math.sin(t * math.pi)) + (k % 2) * 2))
    top.append((cx + 15 - op * 9, cy - 4 - h * 0.3))
    rig.poly(top, "purple", z=0.8)
    rig.poly([(cx + (x - cx) * 0.82, cy + (y - cy) * 0.84) for x, y in top], "flesh", z=0.9)
    px, py = cx + 2, cy - 6 - p.wind * 3
    rig.ellipse(px, py, 5.6, 5.6, "bone", z=1.4)
    rig.ellipse(px - 1.6, py - 1.8, 1.8, 1.6, "white", z=1.5, glow=True)
    for s in (-9, 9):
        rig.limb(cx + s, cy - 3, cx + s * 1.2, cy - 11 - p.b, 1.5, 1.2, "flesh", z=1.3)
        _eye(rig, cx + s * 1.2, cy - 12 - p.b, "gold", 1.9)
    _orb(rig, p, px + 4, py, "gold", 5.4, 20)


def merman(rig, p):
    """Rybí válečník: ploutve místo uší a trojzubec, ze kterého létá led."""
    cx, cy = _body(rig, p, "teal", "teal", by=37, wide=7.6, tall=10, legs="teal", foot="slime_blue", lunge=7)
    rig.limb(cx + 2, cy - 6, cx + 3, cy + 6, 4, 4.4, "gold", z=1.7)
    for k in range(3):
        rig.line([(cx - 1, cy - 4 + k * 4), (cx + 6, cy - 4.4 + k * 4)], "rust")
    _fins(rig, cx - 6, cy, 8, 5, "slime_blue", 1.2, lean=-7)
    hx, hy = cx + 5, cy - 16 + p.wind * 2 + p.hit * 2
    for k in range(4):
        rig.poly([(hx - 5 + k * 3, hy - 4), (hx - 8 + k * 3, hy - 13 + abs(k - 1)), (hx - 1 + k * 3, hy - 5)], "slime_blue", z=1.9)
    rig.ellipse(hx, hy, 7.4, 6.6, "teal", z=2.1)
    f = math.sin(p.w) * 1.4
    rig.poly([(hx - 3, hy - 1), (hx - 12, hy - 5 + f), (hx - 11, hy + 2), (hx - 13, hy + 7 - f), (hx - 3, hy + 4)], "slime_blue", z=2.4)
    rig.ellipse(hx + 4, hy + 3.6, 4.4, 2 + p.wind, "stone_dark", z=2.2)
    _teeth(rig, [(hx + 2, hy + 3, 1), (hx + 5, hy + 3, 1)], z=2.3, size=1.3)
    _eye(rig, hx + 3, hy - 1.6, "gold", 2)
    x, y, _ = _arm(rig, p, cx + 2, cy - 5, 2.8, "teal", "teal", swing=0.5, rest=(9, 5))
    a = -0.35 - p.wind * 0.35 + p.hit * 0.3
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(x - ux * 14, y - uy * 14, x + ux * 14, y + uy * 14, 1.3, 1.3, "gold", z=3.1)
    tx, ty = x + ux * 14, y + uy * 14
    rig.limb(tx - uy * 5, ty + ux * 5, tx + uy * 5, ty - ux * 5, 1.2, 1.2, "gold", z=3.2)
    for s in (-1, 0, 1):
        bx, by = tx - uy * 5 * s, ty + ux * 5 * s
        rig.limb(bx, by, bx + ux * (8 + (s == 0) * 2), by + uy * (8 + (s == 0) * 2), 1.4, 0.3, "steel", z=3.3)
    _orb(rig, p, tx + ux * 10, ty + uy * 10, "cyan", 4.4, 6)


# ===================================================================== písek

def djinn(rig, p):
    """Džin: z lampy, svalnatý trup, místo nohou kouř. Tleskne a letí vichr."""
    cx, cy = 29 + p.hit * 4 - p.wind * 3, 28 - _float(p, 2) + p.down * 20
    w = math.sin(p.w) * 3
    rig.poly([(12, 57), (26, 57), (31, 52), (35, 51), (29, 59.6), (15, 59.6)], "gold", z=1.6)
    rig.ellipse(20, 55.4, 6, 2.6, "gold", z=1.7)
    _trail(rig, [(33, 51), (37 + w * 0.5, 45 + p.down * 6), (cx - 4 - w, cy + 17), (cx, cy + 7)], 1.8, 7, "cloth_blue", 1)
    rig.blob([(cx, cy + 3, 7.4), (cx - 3, cy - 5, 7), (cx + 4, cy - 5, 7)], "cloth_blue", z=1.5)
    rig.limb(cx - 6, cy + 7, cx + 7, cy + 7, 2, 2, "red", z=1.7)
    rig.ellipse(cx + 2, cy + 7, 2, 2, "gold", z=1.8)
    hx, hy = cx + 2, cy - 15 + p.wind
    rig.ellipse(hx, hy, 6, 6.4, "cloth_blue", z=2)
    rig.poly([(hx, hy + 4), (hx + 5, hy + 4), (hx + 3, hy + 11)], "stone_dark", z=2.1)
    rig.blob([(hx - 3, hy - 5, 4.4), (hx + 3, hy - 5, 4.4), (hx, hy - 8, 4)], "bone", z=2.3)
    rig.ellipse(hx + 3, hy - 5, 1.6, 1.8, "mint", z=2.4, glow=True)
    _eye(rig, hx + 3, hy, "gold", 1.4)
    for far in (1, 0):
        s = -1 if far else 1
        ex = cx + s * (11 + p.wind * 4) * (1 - p.hit) + p.hit * 13
        ey = cy + 3 - p.wind * 15 - p.hit * 5 + far * 3 * p.hit
        rig.limb(cx + s * 5, cy - 6, (cx + s * 5 + ex) / 2 + s * 3, (cy - 6 + ey) / 2 + 2, 3.8, 3.2, "cloth_blue", z=1.3 if far else 2.8)
        rig.limb((cx + s * 5 + ex) / 2 + s * 3, (cy - 6 + ey) / 2 + 2, ex, ey, 3, 2.4, "cloth_blue", z=1.31 if far else 2.81)
        rig.ellipse(ex, ey, 2.8, 2.6, "gold", z=1.4 if far else 3)
    if p.smear:
        for k in range(3):
            _arc(rig, cx + 14 + k * 4, cy - 2, 8 + k * 3, -1, 1, 2.6, "mint", k=p.smear)


def sphinx(rig, p):
    """Sfinga: lví tělo, faraonova tvář. Kdo neuhodne hádanku, dostane runou."""
    cx, cy = _quad(rig, p, "gold", by=43, half=12, back=8, front=8.4, leg=3.8, paw=3, lunge=4, reach=4)
    _trail(rig, [(cx - 13, cy - 2), (cx - 21, cy - 6), (cx - 20, cy - 15 + math.sin(p.w) * 2)], 1.6, 1.2, "gold", 0.8)
    rig.ellipse(cx - 20, cy - 16 + math.sin(p.w) * 2, 2.6, 3, "leather", z=0.85)
    _wing(rig, cx, cy - 6, 17 + p.wind * 4, "cloth_blue", p, 2.6, deg=0.3 + p.wind * 0.6, feathers=5)
    hx, hy = cx + 14, cy - 15 + p.wind
    rig.poly([(hx - 7, hy - 8), (hx + 5, hy - 9), (hx + 7, hy - 3), (hx + 4, hy + 2), (hx + 5, hy + 13), (hx - 2, hy + 14), (hx - 11, hy + 12), (hx - 10, hy)], "cloth_blue", z=2)
    for k in range(4):
        rig.line([(hx - 9, hy - 2 + k * 4), (hx - 2, hy - 1 + k * 4)], "yellow")
    rig.ellipse(hx + 2, hy, 5.6, 6.4, "flesh", z=2.3)
    rig.limb(hx + 3, hy + 6, hx + 4, hy + 13, 1.8, 1.4, "gold", z=2.35)
    rig.limb(hx - 5, hy - 6, hx + 7, hy - 6.4, 1.7, 1.7, "gold", z=2.5)
    rig.poly([(hx + 5, hy - 6), (hx + 8, hy - 13), (hx + 9, hy - 7)], "slime", z=2.6)
    _eye(rig, hx + 4.4, hy - 0.6, "violet", 1.5)
    rig.line([(hx + 2, hy + 1), (hx - 1, hy + 2)], "black")
    if p.wind > 0.3 or p.hit > 0.1:
        x, y = hx + 16 + p.hit * 10, hy + 2
        r = 5 + p.wind * 3
        rig.poly([(x, y - r), (x + r, y + r * 0.7), (x - r, y + r * 0.7)], "violet", z=4, glow=True)
        rig.ellipse(x, y + 1, 2, 2, "white", z=4.1, glow=True)
        for k in range(4):
            a = p.w * 2 + k / 4 * TAU
            rig.spark(x + math.cos(a) * (r + 4), y + math.sin(a) * (r + 4), "violet", 2)


def dust_devil(rig, p):
    """Písečný vír: trychtýř s očima, krouží v něm kosti a cihly."""
    lean = p.hit * 9 - p.wind * 6
    for k in range(9):
        t = k / 8
        r = 3 + t * 14 + p.wind * t * 3 - p.down * t * 9
        x = 27 + lean * t + math.sin(p.w * 2 + k * 0.8) * (3 - t)
        y = 58 - t * 40 * (1 - p.down * 0.7)
        rig.ellipse(x, y, r, 3.8, "fur_warm" if k % 3 == 1 else "paper", z=1 + k * 0.1)
        if k % 2:
            rig.line([(x - r * 0.7, y + 1), (x, y + 2.4), (x + r * 0.7, y + 1)], "tan")
    tx, ty = 27 + lean, 18 + p.down * 28
    for s in (-1, 8):
        rig.ellipse(tx + s, ty + 7, 3, 3.6, "stone_dark", z=3)
        rig.ellipse(tx + s + 0.6, ty + 7, 1.7, 2, "mint", z=3.1, glow=True)
    rig.ellipse(tx + 4, ty + 15, 3.6 + p.wind, 1.6 + p.wind * 2 + p.hit, "stone_dark", z=3)
    for k in range(5):
        a = p.w * 2 + k / 5 * TAU
        t = 0.35 + k * 0.13
        x, y = 27 + lean * t + math.cos(a) * (7 + t * 16), 58 - t * 40 * (1 - p.down * 0.7) + math.sin(a) * 3
        z = 3.5 if math.sin(a) > 0 else 0.4
        if k % 2:
            rig.rect(x - 2.4, y - 1.6, x + 2.4, y + 1.6, "red", z=z)
        else:
            rig.limb(x - 2.6, y - 1, x + 2.6, y + 1, 1.3, 1.3, "bone", z=z)
    if p.smear:
        for k in range(3):
            _arc(rig, tx + 14 + k * 4, ty + 12, 8 + k * 3, -1, 1, 2.4, "gold", k=p.smear)


def camel(rig, p):
    """Velbloud: věčně uražený, plive daleko a přesně."""
    cx, cy = _quad(rig, p, "paper", by=36, half=10, back=7.4, front=7.6, leg=3.2, paw=2, foot="leather", lunge=3, reach=6)
    rig.blob([(cx - 6, cy - 7, 6), (cx + 5, cy - 7, 6)], "paper", z=1.4)
    rig.poly([(cx - 5, cy - 9), (cx + 4, cy - 9), (cx + 6, cy + 4), (cx - 7, cy + 4)], "red", z=1.8)
    for k in range(4):
        rig.poly([(cx - 7 + k * 3.4, cy + 3), (cx - 4 + k * 3.4, cy + 3), (cx - 5.6 + k * 3.4, cy + 7)], "gold", z=1.9)
    _trail(rig, [(cx - 12, cy - 2), (cx - 16, cy + 6 + math.sin(p.w) * 2)], 1.4, 1.8, "leather", 0.8)
    hx, hy = cx + 19 - p.wind * 6 + p.hit * 4, cy - 17 - p.wind * 3 + p.hit * 7
    _trail(rig, [(cx + 9, cy - 1), (cx + 17, cy + 1), (cx + 18 - p.wind * 3, cy - 8), (hx - 2, hy)], 4.6, 3.4, "paper", 2)
    for x, z in ((-3, 2.1), (0, 2.6)):
        rig.ellipse(hx + x, hy - 4, 1.6, 3, "paper", z=z, rot=-0.4)
    rig.blob([(hx - 1, hy - 4, 3), (hx + 2, hy - 4, 2.4)], "leather", z=2.55)
    rig.limb(hx, hy, hx + 9, hy + 3, 4.4, 3.8, "paper", z=2.3)
    chew = math.sin(p.w * 2) * 1.2
    rig.limb(hx + 4, hy + 5, hx + 9 + chew, hy + 6 + p.hit * 3, 2.4, 2.2, "paper", z=2.2)
    rig.dot(hx + 12, hy + 2, "black")
    rig.limb(hx - 2, hy + 3, hx + 3, hy - 3, 0.9, 0.9, "red", z=2.5)
    _eye(rig, hx + 3, hy - 1, "amber", 1.4)
    rig.limb(hx + 1, hy - 3, hx + 6, hy - 2.4, 1.1, 0.9, "leather", z=5.5)
    if p.wind > 0.6:
        rig.ellipse(hx + 7, hy + 4, 5, 4.4, "paper", z=2.35)
    _orb(rig, p, hx + 13, hy + 4, "lime", 3.6 if p.hit else 0.1, 10)


def obelisk(rig, p):
    """Sluneční obelisk: kámen s okem, který pálí paprsky, kolem levitují úlomky."""
    cx, cy = 28 + p.hit * 2, 36 + math.sin(p.w) * 1 + p.down * 12
    rig.poly([(cx - 14, 59.6), (cx - 11, 53), (cx + 11, 53), (cx + 14, 59.6)], "stone", z=0.9, cells=6)
    d = p.down * 15
    rig.poly([(cx - 8, 54), (cx - 6, cy - 18 + d), (cx + 6, cy - 18 + d), (cx + 8, 54)], "gold", z=1.4)
    rig.poly([(cx - 7, cy - 18 + d), (cx, cy - 29 + d), (cx + 7, cy - 18 + d)], "magma", z=1.5)
    rig.line([(cx + 2.4, cy - 16 + d), (cx + 4, 53)], "umber")
    for k in range(3):
        y = cy + 3 + k * 5
        rig.line([(cx - 4, y), (cx - 2, y - 2), (cx, y), (cx + 1, y - 2)], "umber")
    ex, ey = cx, cy - 7 + d * 0.6
    rig.poly([(ex - 8, ey), (ex, ey - 6), (ex + 8, ey), (ex, ey + 5)], "bone", z=2)
    r = 3.4 + p.wind * 1.4
    rig.ellipse(ex + 1.6, ey - 0.4, r, r, "gold", z=2.1, glow=True)
    rig.ellipse(ex + 2, ey - 0.4, 1.2, 2, "stone_dark", z=2.2)
    for k in range(4):
        a = p.w + k / 4 * TAU
        x, y = cx + math.cos(a) * (18 + p.wind * 3), cy + 4 + math.sin(a) * 6 + d
        rig.poly([(x - 3, y), (x, y - 5), (x + 3, y), (x, y + 4)], "stone", z=3 if math.sin(a) > 0 else 0.5)
    if p.smear:
        rig.poly([(ex + 5, ey - 2.4), (ex + 34, ey + 5), (ex + 34, ey + 14), (ex + 5, ey + 1.6)], "gold", z=4, glow=True)
        rig.poly([(ex + 5, ey - 1), (ex + 34, ey + 8), (ex + 34, ey + 11), (ex + 5, ey + 0.6)], "white", z=4.1, glow=True)


def gecko(rig, p):
    """Límcová ještěrka: běhá po dvou a rozevře límec."""
    cx, cy = 26 + p.hit * 9 - p.wind * 3, 41 - p.b + p.down * 11
    s = math.sin(p.w * 2) * 2
    _trail(rig, [(cx - 4, cy + 4), (cx - 12, cy + 6), (cx - 20, cy + 1 + s), (cx - 27, cy - 3 - s)], 4, 0.8, "fur_warm", 0.8)
    for x, ph, z in ((3, math.pi, 0.5), (-1, 0.0, 2.5)):
        dx, up = _foot(p, ph, 7, 6)
        rig.limb(cx + x, cy + 5, cx + x + 4 + dx * 0.5, cy + 11 - up * 0.4, 3.2, 2, "fur_warm", z=z)
        rig.limb(cx + x + 4 + dx * 0.5, cy + 11 - up * 0.4, cx + x + dx, 58 - up, 1.7, 1.1, "fur_warm", z=z)
        rig.limb(cx + x + dx, 58 - up, cx + x + dx + 5, 59 - up, 1.2, 0.5, "fur_warm", z=z)
    rig.limb(cx - 3, cy + 3, cx + 5, cy - 6, 5.4, 4.6, "fur_warm", z=1.5)
    rig.limb(cx, cy + 4, cx + 7, cy - 4, 2.6, 2.8, "paper", z=1.6)
    hx, hy = cx + 10, cy - 14 + p.hit * 4
    fr = 7 + p.wind * 9 + p.hit * 7
    for k in range(9):
        a0 = 1.3 + k * 0.42
        a1 = a0 + 0.42
        rig.poly([(hx - 1, hy + 1), (hx - 1 + math.cos(a0) * fr, hy + 1 + math.sin(a0) * fr), (hx - 1 + math.cos(a1) * fr, hy + 1 + math.sin(a1) * fr)], "red" if k % 2 else "gold", z=1.7)
    rig.ellipse(hx, hy, 5, 4.6, "fur_warm", z=2)
    jaw = 1 + p.wind * 4 + p.hit * 3
    rig.limb(hx + 2, hy, hx + 11, hy + 0.6, 3.2, 1.8, "fur_warm", z=2.2)
    rig.limb(hx + 1, hy + 3, hx + 9, hy + 2 + jaw, 2.2, 1.2, "fur_warm", z=2.1)
    rig.poly([(hx + 4, hy + 2), (hx + 10, hy + 2), (hx + 8, hy + 2 + jaw)], "red", z=2.05)
    _eye(rig, hx + 2.4, hy - 1.6, "lime", 1.5)
    for k in (0, 1):
        rig.limb(cx + 5, cy - 3 + k, cx + 11 + k * 2, cy + 2 + math.sin(p.w + k), 1.4, 0.7, "fur_warm", z=2.4)
    if p.smear:
        _dust(rig, hx + 13, hy + 2, 1.1, "gold", 6)


# ===================================================================== bažina

def newt(rig, p):
    """Axolotl: žábry jako peří, usmívá se a střílí vodní kulky."""
    cx, cy = _quad(rig, p, "flesh", by=49, half=9, back=6.4, front=7, leg=2.4, paw=1.8, lunge=4, reach=4)
    s = math.sin(p.w) * 2
    _trail(rig, [(cx - 9, cy), (cx - 18, cy - 1 + s), (cx - 26, cy - 4 - s)], 5, 1.6, "flesh", 0.9)
    _trail(rig, [(cx - 6, cy - 6), (cx - 17, cy - 6 + s), (cx - 26, cy - 8 - s)], 1.6, 1.6, "purple", 0.85)
    hx, hy = cx + 14, cy - 5 + p.wind * 1.4
    for k in range(3):
        a = 2.3 + k * 0.45 + math.sin(p.w + k) * 0.1
        for side, z in ((0, 1.6), (3, 2.6)):
            tx, ty = hx - 4 + side + math.cos(a) * 14, hy - math.sin(a) * 12
            rig.limb(hx - 4 + side, hy - 2, tx, ty, 1.5, 1, "red", z=z)
            for j in (-1, 1):
                rig.limb((hx - 4 + side + tx) / 2, (hy - 2 + ty) / 2, tx + j * 3, ty + 2, 0.9, 0.5, "magma", z=z)
    rig.ellipse(hx, hy, 10, 7.6, "flesh", z=2)
    _eye(rig, hx + 1, hy - 1.6, "cyan", 1.6)
    _eye(rig, hx + 7.6, hy - 1.6, "cyan", 1.6)
    rig.line([(hx, hy + 3), (hx + 3, hy + 4.6), (hx + 6, hy + 4.4), (hx + 9, hy + 2.6)], "wine")
    if p.wind > 0.5 or p.hit > 0.5:
        rig.ellipse(hx + 6, hy + 3.4, 2.6, 2.4, "red", z=2.4)
    for k in range(4):
        rig.ellipse(cx - 8 + k * 4, cy - 3 + (k % 2) * 2, 1.2, 1, "red", z=1.7)
    _orb(rig, p, hx + 10, hy + 2, "cyan", 4.6, 11)


def plague(rig, p):
    """Morový doktor: zobáková maska, klobouk a baňka, která se rozprskne."""
    cx, cy = 27 + p.hit * 3 - p.wind * 3, 38 - p.b + p.down * 13
    sw = math.sin(p.w) * 2
    for x, ph in ((-4, 0.0), (4, math.pi)):
        dx, up = _foot(p, ph, 4, 2.6)
        rig.ellipse(cx + x + dx + 1, 58 - up, 4, 2, "stone_dark", z=0.7)
    rig.poly([(cx - 6, cy - 10), (cx + 6, cy - 10), (cx + 9, cy + 5), (cx + 11 + sw, 57), (cx - 11 + sw, 57), (cx - 9, cy + 4)], "stone_dark", z=1.4)
    rig.line([(cx + 2, cy - 7), (cx + 3 + sw * 0.4, 56)], "slate")
    for k in range(4):
        rig.dot(cx + 4, cy - 4 + k * 5, "yellow")
    rig.limb(cx - 7, cy + 3, cx + 8, cy + 3, 1.5, 1.5, "leather", z=1.7)
    for k in range(2):
        rig.limb(cx - 5 + k * 4, cy + 4, cx - 5 + k * 4, cy + 9, 1.4, 1.6, "slime" if k else "purple", z=1.8)
    hx, hy = cx + 3, cy - 16 + p.wind
    rig.ellipse(hx, hy, 6, 6.6, "leather", z=2)
    rig.poly([(hx + 2, hy - 2), (hx + 12, hy + 3), (hx + 19, hy + 11), (hx + 8, hy + 8), (hx + 1, hy + 5)], "bone", z=2.2)
    rig.line([(hx + 5, hy + 5), (hx + 14, hy + 8)], "umber")
    rig.ellipse(hx + 2.6, hy - 1, 2.8, 2.8, "gold", z=2.4)
    rig.ellipse(hx + 2.8, hy - 1, 1.6, 1.6, "lime", z=2.5, glow=True)
    rig.limb(hx - 11, hy - 5, hx + 11, hy - 6, 1.6, 1.6, "stone_dark", z=2.6)
    rig.poly([(hx - 6, hy - 6), (hx + 6, hy - 6.6), (hx + 4, hy - 14), (hx - 5, hy - 14)], "stone_dark", z=2.6)
    rig.limb(hx - 6, hy - 7.6, hx + 6, hy - 8, 1.1, 1.1, "red", z=2.7)
    x, y, _ = _arm(rig, p, cx + 3, cy - 6, 2.6, "stone_dark", "leather", swing=0.85, rest=(10, 5))
    if p.hit > 0.3:
        x += 13
    rig.limb(x + 1, y - 7, x + 1, y - 3, 1.4, 1.4, "bone", z=3.5)
    rig.ellipse(x + 1, y, 4.2, 4, "slime", z=3.6)
    rig.ellipse(x, y - 1, 1.6, 1.4, "lime", z=3.7, glow=True)
    if p.smear:
        _dust(rig, x + 1, y, 1.3, "lime", 7)


def platypus(rig, p):
    """Ptakopysk: detektiv s kloboukem, plácá ocasem."""
    spin = p.hit
    cx, cy = _quad(rig, p, "fur_warm", by=47, half=9, back=8, front=7, leg=2.8, paw=2, foot="gold", lunge=8, reach=4)
    a = math.sin(p.w) * 0.2 - p.wind * 1.1 + spin * 0.4
    tx, ty = cx - 12 - math.cos(a) * 12, cy + 2 + math.sin(a) * 14
    rig.limb(cx - 9, cy, tx, ty, 4.4, 6.4, "gold", z=1)
    for k in range(3):
        t = 0.45 + k * 0.25
        x, y = cx - 9 + (tx - cx + 9) * t, cy + (ty - cy) * t
        rig.line([(x - 3, y - 3), (x + 3, y + 3)], "umber")
        rig.line([(x + 3, y - 3), (x - 3, y + 3)], "umber")
    hx, hy = cx + 14, cy - 6 + p.wind * 2
    rig.limb(cx + 7, cy - 2, hx, hy, 6.6, 6, "fur_warm", z=1.9)
    rig.ellipse(hx, hy, 6.6, 6, "fur_warm", z=2)
    gape = 1 + p.wind * 2 + p.hit * 2
    rig.limb(hx + 4, hy + 2, hx + 15, hy + 1.6, 3, 3.6, "stone_dark", z=2.3)
    rig.limb(hx + 4, hy + 4, hx + 13, hy + 4 + gape, 2, 2.4, "stone_dark", z=2.2)
    _eye(rig, hx + 3, hy - 2, "white", 1.6)
    rig.limb(hx - 9, hy - 5, hx + 9, hy - 6, 1.6, 1.4, "leather", z=2.6)
    rig.poly([(hx - 5, hy - 6), (hx + 5, hy - 6.4), (hx + 4, hy - 13), (hx, hy - 11.6), (hx - 4, hy - 13)], "leather", z=2.6)
    rig.limb(hx - 5, hy - 7.4, hx + 5, hy - 7.8, 1.1, 1.1, "stone_dark", z=2.7)
    if p.smear:
        _dust(rig, hx + 18, hy + 3, 1.1, "white", 6)


def basilisk(rig, p):
    """Bazilišek: kohoutí hlava, hadí tělo, pohled plný jedu."""
    hx, hy = 36 + p.hit * 6 - p.wind * 6, 23 - p.b + p.hit * 6 + p.down * 28
    s = math.sin(p.w) * 2
    pts = [(6, 55 + s * 0.5), (15, 57), (25, 56), (32, 51), (29 - p.wind * 2, 42 + p.down * 9), (30, 33 + p.down * 18), (hx, hy)]
    _trail(rig, pts, 2, 6, "green_skin", 1)
    _trail(rig, [(x + 2.4, y + 1) for x, y in pts[3:]], 3, 3, "gold", 1.4)
    for k, (x, y) in enumerate(pts[1:-1]):
        _fins(rig, x - 3, y - 2, 6, 2.6, "red", 0.9, lean=-3)
    _wing(rig, 28, 36 + p.down * 15, 14 + p.wind * 5, "moss", p, 2.2, deg=0.5, feathers=4)
    for x, ph in ((23, 0.0), (30, math.pi)):
        dx, up = _foot(p, ph, 3, 3)
        rig.limb(x, 53, x + dx, 58 - up, 2, 1.4, "gold", z=2)
        rig.limb(x + dx, 58 - up, x + dx + 5, 59 - up, 1, 0.4, "gold", z=2)
    rig.ellipse(hx, hy, 6.6, 6, "green_skin", z=2.3)
    for k in range(4):
        rig.ellipse(hx - 6 + k * 3.4, hy - 7 - (k % 2) * 2, 2.4, 3.6, "red", z=2.2)
    rig.poly([(hx + 4, hy - 3), (hx + 14, hy + 2), (hx + 11, hy + 5), (hx + 4, hy + 3)], "gold", z=2.5)
    rig.ellipse(hx + 4, hy + 7, 2, 3.6, "red", z=2.4)
    rig.ellipse(hx + 1.6, hy - 1, 3, 3, "stone_dark", z=2.6)
    rig.ellipse(hx + 2, hy - 1, 1.9 + p.wind, 1.9 + p.wind, "lime", z=2.7, glow=True)
    if p.smear:
        rig.poly([(hx + 4, hy - 2), (hx + 26, hy - 6), (hx + 26, hy + 8), (hx + 4, hy)], "lime", z=4, glow=True)


def dragonfly(rig, p):
    """Vážka: čtyři blyštivá křídla, tělo jako vodič, metá výboje."""
    cx, cy = 34 + p.hit * 4 - p.wind * 4, 31 - _float(p, 2) + p.down * 24
    beat = math.sin(p.w * 4) * 0.3
    for k in range(4):
        far = k % 2
        a = -2.2 + (k // 2) * 0.75 + beat * (1 if k < 2 else -1)
        ln = 20 - far * 3
        x, y = cx - 1 - (k // 2) * 0 + far * 2, cy - 2
        nx, ny = -math.sin(a) * 3.4, math.cos(a) * 3.4
        rig.poly([(x, y), (x + math.cos(a) * ln * 0.5 + nx, y + math.sin(a) * ln * 0.5 + ny), (x + math.cos(a) * ln, y + math.sin(a) * ln), (x + math.cos(a) * ln * 0.5 - nx, y + math.sin(a) * ln * 0.5 - ny)], "ice", z=0.7 if far else 2.6)
    tail = [(cx - 4, cy + 1)]
    for k in range(1, 7):
        tail.append((cx - 4 - k * 4.4, cy + 1 + k * 0.8 + math.sin(p.w + k * 0.5) * 1.2 - p.wind * k * k * 0.35))
    for k, (x, y) in enumerate(tail):
        rig.ellipse(x, y, 3.2, 2.6, "teal" if k % 2 else "cloth_blue", z=1.4 - k * 0.02)
    rig.ellipse(tail[-1][0] - 1, tail[-1][1], 2.6 + p.wind, 2.6 + p.wind, "gold", z=1.5, glow=True)
    rig.ellipse(cx, cy, 6, 5.4, "teal", z=1.8)
    for k in range(3):
        rig.limb(cx - 2 + k * 3, cy + 4, cx + 1 + k * 4, cy + 10, 0.9, 0.5, "stone_dark", z=1.7)
    hx, hy = cx + 8, cy - 1
    rig.ellipse(hx, hy, 4.4, 4.4, "cloth_blue", z=2)
    for s in (-1.6, 2.4):
        rig.ellipse(hx + s + 0.8, hy - 2, 3, 3.4, "red", z=2.2)
        rig.dot(hx + s + 1.6, hy - 3.4, "white")
    if p.wind > 0.5:
        _bolt(rig, tail[-1][0] - 1, tail[-1][1] - 8, 5)
    if p.smear:
        _bolt(rig, hx + 13, hy + 3, 9)


# ===================================================================== temno

def broom(rig, p):
    """Koště: samo zametá a hlavně tebe."""
    a = math.sin(p.w) * 0.16 * (0.4 + p.walk) - p.wind * 0.8 + p.hit * 0.85 + p.down * 1.45
    hop = abs(math.sin(p.w)) * 4 * p.walk
    x0, y0 = 28 + p.hit * 5, 56 - hop - p.wind * 3

    def at(u, v):
        return x0 + u * math.cos(a) + v * math.sin(a), y0 + u * math.sin(a) - v * math.cos(a)
    for k in range(9):
        u = -8 + k * 2
        rig.limb(*at(u * 0.5, 15), *at(u + math.sin(p.w * 2 + k) * 0.8, -2 + (k % 2) * 2), 2, 0.8, "gold" if k % 2 else "fur_warm", z=1 + (k % 3) * 0.05)
    rig.limb(*at(-4, 14), *at(4, 14), 2, 2, "red", z=1.4)
    rig.limb(*at(0, 14), *at(0, 45), 1.8, 1.6, "wood", z=1.2)
    rig.ellipse(*at(0, 46), 2.4, 2.4, "gold", z=1.3)
    for s in (-3, 3.4):
        rig.ellipse(*at(s, 9), 2.4, 2.8, "bone", z=1.8)
        rig.ellipse(*at(s + 0.8, 9), 1.2, 1.4, "violet", z=1.9, glow=True)
    rig.poly([at(-4, 5), at(5, 5), at(2, 1 - p.wind * 2)], "stone_dark", z=1.8)
    for s in (-1, 1):
        rig.limb(*at(s, 26), *at(s * 9, 22 + math.sin(p.w + s) * 2), 1.2, 1, "wood", z=1.6)
        rig.ellipse(*at(s * 10, 22 + math.sin(p.w + s) * 2), 2.2, 2, "bone", z=1.7)
    if p.smear or p.walk:
        _dust(rig, x0 + 14 * p.hit - 4, 57, 0.8 + p.smear, "violet", 6)
    _arc(rig, x0, y0 - 12, 27, -1.5, 0.6, 6, "violet", k=p.smear)


def banshee(rig, p):
    """Bánší: rozcuchané vlasy, roztrhané šaty a křik, který je vidět."""
    cx, cy = 28 + p.hit * 4 - p.wind * 4, 33 - _float(p, 3) + p.down * 18
    w = math.sin(p.w) * 3
    rig.poly([(cx - 5, cy - 7), (cx + 5, cy - 7), (cx + 8, cy + 7), (cx + 6 + w * 0.5, cy + 16), (cx + 1, cy + 12), (cx - 3 + w, cy + 23), (cx - 6, cy + 14), (cx - 14 + w, cy + 19), (cx - 9, cy + 5)], "ice", z=1.3)
    hx, hy = cx + 3, cy - 14 - p.wind * 1.5
    for k in range(7):
        a = 1.7 + k * 0.33
        rig_len = 14 + (k % 2) * 4 + p.hit * 4
        ex, ey = hx + math.cos(a) * rig_len, hy - math.sin(a) * rig_len * 0.8 + 3 + math.sin(p.w + k) * 2
        _trail(rig, [(hx - 2, hy - 3), ((hx + ex) / 2, (hy + ey) / 2 - 3), (ex, ey)], 2.4, 0.7, "bone", 1.5)
    rig.ellipse(hx, hy, 6, 7, "slime_blue", z=2)
    for s in (0, 5):
        rig.ellipse(hx + s, hy - 1.6, 1.9, 2.4, "stone_dark", z=2.2)
        rig.ellipse(hx + s + 0.2, hy - 1.4, 0.9, 1.1, "violet", z=2.3, glow=True)
    m = 1.6 + p.wind * 2 + p.hit * 3.6
    rig.ellipse(hx + 3, hy + 3.6 + m * 0.3, 2 + p.hit, m, "stone_dark", z=2.2)
    for far in (1, 0):
        x, y = cx + 13 - far * 4 + p.hit * 4, cy - 3 - p.wind * 9 + far * 4 + w * 0.4
        rig.limb(cx + 3, cy - 5, x, y, 2, 1.3, "slime_blue", z=1.2 if far else 2.8)
        for k in (-1, 0, 1):
            rig.limb(x, y, x + 5, y + k * 2.4, 0.8, 0.3, "slime_blue", z=1.25 if far else 2.9)
    if p.wind > 0.6 or p.smear:
        for k in range(3):
            _arc(rig, hx + 6 + k * 4 * (0.5 + p.hit), hy + 4, 7 + k * 4, -0.9, 0.9, 2, "violet", k=max(0.5, p.smear))


def cat(rig, p):
    """Černá kočka: devět životů, naježená záda, z očí metá stíny."""
    arch = p.wind * 6
    cx, cy = _quad(rig, p, "shadow", by=44, half=9, back=5.6, front=5.6, leg=2.4, paw=1.6, lunge=4, reach=6)
    rig.blob([(cx - 4, cy - 2 - arch, 5.6), (cx + 3, cy - 2 - arch, 5.6)], "shadow", z=1.6)
    for k in range(5 if p.wind > 0.3 else 0):
        rig.limb(cx - 8 + k * 4, cy - 5 - arch, cx - 10 + k * 4, cy - 11 - arch, 1.2, 0.3, "shadow", z=1.5)
    s = math.sin(p.w) * 3
    _trail(rig, [(cx - 10, cy - 2), (cx - 17, cy - 8), (cx - 15 + s, cy - 18), (cx - 19 + s, cy - 25)], 2.4, 1.6, "shadow", 0.8)
    hx, hy = cx + 14, cy - 10 + p.wind * 3
    rig.limb(cx + 8, cy - 3, hx - 2, hy + 1, 4.4, 4, "shadow", z=1.8)
    for x, z in ((-4, 1.9), (3, 2.4)):
        rig.poly([(hx + x - 3, hy - 3), (hx + x - 1.6, hy - 12), (hx + x + 3, hy - 4)], "shadow", z=z)
        rig.poly([(hx + x - 1.4, hy - 4), (hx + x - 1, hy - 9), (hx + x + 1.4, hy - 5)], "purple", z=z + 0.02)
    rig.ellipse(hx, hy, 7, 6, "shadow", z=2.2)
    for s2 in (-0.6, 5):
        rig.ellipse(hx + s2, hy - 0.6, 2.4, 2.6, "gold", z=2.5, glow=True)
        rig.ellipse(hx + s2 + 0.2, hy - 0.6, 0.8, 2.2, "stone_dark", z=2.6)
    rig.ellipse(hx + 3, hy + 2.6, 1.1, 0.8, "flesh", z=2.6)
    for k in (-1, 1):
        rig.line([(hx + 5, hy + 3), (hx + 12, hy + 3 + k * 2)], "mist")
    rig.limb(hx - 5, hy + 5, hx + 3, hy + 6, 1.4, 1.4, "red", z=2.45)
    rig.ellipse(hx, hy + 8, 1.7, 1.7, "gold", z=2.5)
    _orb(rig, p, hx + 10, hy, "violet", 5)


def hourglass(rig, p):
    """Přesýpací hodiny: písek padá pořád, čas je zbraň."""
    t = math.sin(p.w) * 0.08 - p.wind * 0.3 + p.hit * 0.35 + p.down * 1.4
    hop = abs(math.sin(p.w)) * 3 * p.walk
    cx, cy = 28 + p.hit * 3, 38 - hop + p.down * 13

    def at(u, v):
        return cx + u * math.cos(t) - v * math.sin(t), cy + u * math.sin(t) + v * math.cos(t)
    for v in (-19, 19):
        rig.limb(*at(-11, v), *at(11, v), 2.6, 2.6, "gold", z=2)
    for u in (-11, 11):
        rig.limb(*at(u, -18), *at(u, 18), 1.4, 1.4, "wood", z=1.8 if u > 0 else 0.8)
    rig.poly([at(-9, -17), at(9, -17), at(7, -7), at(1.6, 0), at(7, 7), at(9, 17), at(-9, 17), at(-7, 7), at(-1.6, 0), at(-7, -7)], "ice", z=1.2)
    k = (math.sin(p.w * 0.5) + 1) / 2
    rig.poly([at(-7, -11 + k * 3), at(7, -11 + k * 3), at(1, -1), at(-1, -1)], "magma", z=1.4)
    rig.poly([at(-8, 16), at(8, 16), at(2, 8 - k * 2), at(-2, 8 - k * 2)], "magma", z=1.4)
    rig.line([at(0, 0), at(0, 12)], "yellow")
    for u in (-3, 4):
        rig.ellipse(*at(u, -11), 2.6, 3, "bone", z=2.2)
        rig.ellipse(*at(u + 0.8, -11), 1.2, 1.5, "violet", z=2.3, glow=True)
    for s in (-1, 1):
        x, y = at(s * 11, 2)
        ex, ey = x + s * 7 + (p.hit * 6 if s > 0 else 0), y + 4 - p.wind * 12 + math.sin(p.w + s) * 1.6
        rig.limb(x, y, ex, ey, 1.6, 1.3, "gold", z=2.4)
        rig.ellipse(ex, ey, 2.4, 2.2, "bone", z=2.5)
    for s in (-5, 5):
        dx, up = _foot(p, 0 if s < 0 else math.pi, 2, 2)
        if p.down < 0.4:
            rig.ellipse(cx + s + dx + 1, 58.6 - up, 3.6, 1.6, "gold", z=0.9)
    if p.wind > 0.4 or p.hit > 0.2:
        x, y = cx + 21 + p.hit * 10, cy - 6
        r = 6 + p.wind
        rig.ellipse(x, y, r, r, "violet", z=4, glow=True)
        rig.ellipse(x, y, r - 1.6, r - 1.6, "bone", z=4.1)
        a = p.w * 3
        rig.line([(x, y), (x + math.cos(a) * 4, y + math.sin(a) * 4)], "black")
        rig.line([(x, y), (x + math.cos(a * 0.3) * 2.6, y + math.sin(a * 0.3) * 2.6)], "black")


def mirror(rig, p):
    """Prokleté zrcadlo: zlatý rám, uvnitř tvoje stínové já."""
    hop = abs(math.sin(p.w)) * 3 * p.walk
    cx, cy = 28 + p.hit * 4 - p.wind * 3, 35 - hop + p.down * 9
    k = 1 - p.down * 0.5
    for s in (-1, 1):
        rig.limb(cx + s * 7, cy + 18 * k, cx + s * 11, 59 - hop, 2, 2.4, "gold", z=0.8)
    rig.ellipse(cx, cy, 15, 22 * k, "gold", z=1.2)
    for i in range(10):
        a = i / 10 * TAU + 0.3
        rig.ellipse(cx + math.cos(a) * 14.6, cy + math.sin(a) * 21.4 * k, 2.6, 2.6, "gold", z=1.3)
    rig.ellipse(cx, cy - 23 * k, 3.6, 3.2, "red", z=1.4)
    rig.ellipse(cx, cy, 11.4, 18 * k, "slime_blue", z=1.6)
    rig.ellipse(cx + 1, cy + 9 * k, 8, 8 * k, "shadow", z=1.7)
    rig.ellipse(cx + 1 + math.sin(p.w), cy - 4, 5.4, 6 * k, "shadow", z=1.8)
    for s in (-1, 4):
        rig.ellipse(cx + s + math.sin(p.w), cy - 5, 1.4, 1.2 + p.wind, "white", z=1.9, glow=True)
    rig.poly([(cx - 2, cy - 0.6), (cx + 5, cy - 0.6), (cx + 2, cy + 1.6 + p.wind * 2)], "pink", z=1.9, glow=True)
    rig.line([(cx - 8, cy - 6), (cx - 4, cy - 13)], "white")
    rig.line([(cx - 9, cy), (cx - 6, cy - 5)], "white")
    if p.wind > 0.2 or p.hit > 0.1:
        x = cx + 9 + p.hit * 11
        rig.limb(cx + 4, cy + 3, x, cy + 1 - p.wind * 4, 2.8, 2.2, "shadow", z=3)
        for j in range(3):
            rig.limb(x, cy + 1 - p.wind * 4, x + 5, cy - 1 + j * 2.4 - p.wind * 4, 1, 0.3, "shadow", z=3.1)
    if p.smear:
        for j in range(4):
            x, y = cx + 26 + (j % 2) * 5, cy - 8 + j * 5
            rig.poly([(x, y - 3), (x + 6, y), (x, y + 2)], "ice", z=4)
    if p.down > 0.3:
        rig.crack([(cx - 6, cy - 9), (cx, cy - 2), (cx - 3, cy + 4), (cx + 4, cy + 9)], 3)


def void(rig, p):
    """Prázdno: chodící černá díra, kolem krouží utržené kusy světa."""
    cx, cy = 30 + p.hit * 3 - p.wind * 2, 33 - _float(p, 2) + p.down * 18
    r = 10 + p.wind * 3 - p.hit * 2 + math.sin(p.w) * 0.7 - p.down * 4
    for k in range(3):
        rr = r + 4 + k * 3.6
        for j in range(5):
            a = p.w * (1.5 - k * 0.3) + j / 5 * TAU + k
            pts = [(cx + math.cos(a + u * 0.18) * rr, cy + math.sin(a + u * 0.18) * rr * 0.5) for u in range(5)]
            rig.line(pts, ("pink", "violet", "wine")[k], 1)
    rig.ellipse(cx, cy, r + 2, r + 2, "violet", z=1.4, glow=True)
    rig.ellipse(cx, cy, r, r, "shadow", z=1.6)
    rig.ellipse(cx, cy, r * 0.8, r * 0.8, "stone_dark", z=1.7, flat=0.0)
    for s in (-1, 5):
        rig.poly([(cx + s - 2, cy - 2), (cx + s + 2, cy - 1 + (s > 0) * -1), (cx + s, cy + 1.6)], "white", z=2, glow=True)
    m = 1 + p.wind * 2.6
    rig.poly([(cx - 3, cy + 4), (cx + 7, cy + 3.4), (cx + 4, cy + 4.6 + m), (cx - 1, cy + 4.6 + m)], "pink", z=2, glow=True)
    mats = ("stone", "moss", "wood", "red", "stone")
    for k in range(5):
        a = p.w + k / 5 * TAU
        d = r + 9 - p.wind * 4
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * 0.5
        rig.poly([(x - 3, y - 2), (x + 2, y - 3), (x + 3, y + 2), (x - 2, y + 3)], mats[k], z=2.5 if math.sin(a) > 0 else 0.6)
    for s in (-4, 4):
        if p.down < 0.5:
            _trail(rig, [(cx + s, cy + r), (cx + s * 1.6 + math.sin(p.w + s) * 2, cy + r + 9)], 2, 0.6, "shadow", 1)
    _orb(rig, p, cx + r + 3, cy, "violet", 5)


def terminal(rig, p):
    """Rozbitý terminál: stará obrazovka s chybovou hláškou, chodí po kabelech."""
    cx, cy = 28 + p.hit * 4 - p.wind * 3, 34 - p.b + p.down * 14
    for k in range(4):
        ph = k * 1.6
        dx, up = _foot(p, ph, 4, 3)
        x = cx - 11 + k * 7
        _trail(rig, [(x * 0.6 + cx * 0.4, cy + 10), (x - 2, cy + 17), (x + dx, 59 - up)], 1.5, 1.3, ("red", "stone_dark", "slime", "stone_dark")[k], 0.7)
    rig.poly([(cx - 15, cy - 13), (cx + 14, cy - 13), (cx + 16, cy + 10), (cx - 16, cy + 10)], "paper", z=1.4)
    rig.poly([(cx - 11, cy - 10), (cx + 12, cy - 10), (cx + 13, cy + 5), (cx - 12, cy + 5)], "stone_dark", z=1.6)
    glow = "red" if p.wind > 0.3 or p.hit > 0.3 else "lime"
    if p.down < 0.6:
        for s in (-3, 6):
            if p.wind > 0.3 or p.hit > 0.3:
                rig.poly([(cx + s - 3, cy - 7), (cx + s + 3, cy - 5 if s < 0 else cy - 7), (cx + s + 2, cy - 2), (cx + s - 2, cy - 2)], glow, z=2, glow=True)
            else:
                rig.rect(cx + s - 2, cy - 7, cx + s + 2, cy - 2 + (int(p.w * 2) % 7 == 0) * -3, glow, z=2, glow=True)
        for k in range(5):
            y = cy + 1 + (k % 2) * 2 * (1 if p.wind > 0.3 else 0)
            rig.rect(cx - 6 + k * 3, y, cx - 4 + k * 3, y + 1.4, glow, z=2, glow=True)
    for k in range(4):
        rig.ellipse(cx - 11 + k * 4, cy + 7.6, 1.2, 1, "stone_dark" if k else "red", z=1.7)
    for s in (-1, 1):
        rig.limb(cx + s * 2, cy - 13, cx + s * 9, cy - 23 + math.sin(p.w + s), 0.9, 0.7, "steel", z=1.2)
        rig.ellipse(cx + s * 9, cy - 23 + math.sin(p.w + s), 1.7, 1.7, "gold", z=1.3, glow=True)
    rig.crack([(cx + 12, cy - 10), (cx + 7, cy - 6), (cx + 9, cy - 3)], 3)
    if p.wind > 0.6:
        _bolt(rig, cx, cy - 25, 5)
    if p.smear:
        _bolt(rig, cx + 24, cy + 2, 10)
        _dust(rig, cx + 24, cy + 12, 1, "gold")


def bell(rig, p):
    """Umíráček: bronzový zvon, srdce má jako jazyk, úder je slyšet i cítit."""
    t = math.sin(p.w) * 0.16 - p.wind * 0.5 + p.hit * 0.55
    cx, cy = 28 + p.hit * 4, 18 - _float(p, 1) + p.down * 22

    def at(u, v):
        return cx + u * math.cos(t) - v * math.sin(t), cy + u * math.sin(t) + v * math.cos(t)
    if p.down < 0.5:
        rig.limb(*at(0, -2), *at(0, -8), 2.4, 2, "wood", z=0.8)
        rig.limb(*at(-9, -8), *at(9, -8), 1.6, 1.6, "wood", z=0.9)
    cl = at(-math.sin(p.w + 0.6) * 3 + p.wind * 5 - p.hit * 8, 34)
    rig.limb(*at(0, 18), *cl, 1.4, 1.6, "stone_dark", z=0.9)
    rig.ellipse(*cl, 4, 4, "stone_dark", z=1)
    rig.poly([at(-6, 0), at(6, 0), at(9, 8), at(10, 18), at(16, 27), at(-16, 27), at(-10, 18), at(-9, 8)], "gold", z=1.4)
    rig.ellipse(*at(0, 0), 6, 3.4, "gold", z=1.3)
    rig.limb(*at(-15.6, 27), *at(15.6, 27), 2.2, 2.2, "leather", z=1.7)
    rig.limb(*at(-8.6, 7), *at(8.6, 7), 1.1, 1.1, "leather", z=1.7)
    for u in (-2, 6):
        rig.ellipse(*at(u, 14), 2.4, 3, "stone_dark", z=1.8)
        rig.ellipse(*at(u + 0.4, 14.6), 1.1, 1.5, "mint", z=1.9, glow=True)
    rig.poly([at(-3, 20), at(8, 20), at(6, 23 + p.wind * 1.5), at(-1, 23 + p.wind * 1.5)], "stone_dark", z=1.8)
    if p.smear:
        for k in range(3):
            _arc(rig, cx + 6, cy + 18, 20 + k * 5, -0.7, 0.7, 2.4, "mint", k=p.smear)


def coffin(rig, p):
    """Rakev na nožkách: víko se odklopí a vyrazí z ní ruka."""
    op = p.wind * 7 + p.hit * 11
    cx, cy = 26 + p.hit * 6 - p.wind * 3, 36 - p.b + p.down * 10
    for x, ph in ((-4, 0.0), (5, math.pi)):
        dx, up = _foot(p, ph, 4, 4)
        rig.limb(cx + x, cy + 16, cx + x + dx, 57 - up, 1.8, 1.6, "bone", z=0.6)
        rig.ellipse(cx + x + dx + 2, 58.4 - up, 3.6, 1.5, "bone", z=0.7)
    shape = [(-6, -23), (6, -23), (11, -11), (7, 19), (-7, 19), (-11, -11)]
    k = 1 - p.down * 0.35
    rig.poly([(cx + u, cy + v * k) for u, v in shape], "stone_dark", z=1)
    if op > 3:
        for s in (-3, 3):
            _eye(rig, cx + s, cy - 10, "red", 1.7, z=1.2)
        gx, gy = cx + 11 + p.hit * 16, cy - 3 + p.hit * 2
        _trail(rig, [(cx, cy + 1), (cx + 8, cy + 3), (gx, gy)], 2.2, 1.8, "bone", 3)
        for j in range(4):
            a = -0.8 + j * 0.45
            rig.limb(gx, gy, gx + math.cos(a) * 7, gy + math.sin(a) * 7, 1.1, 0.3, "bone", z=3.1)
    off = -op
    lid = [(cx + u * (1 - op * 0.03) + off, cy + v * k - op * 0.2) for u, v in shape]
    rig.poly(lid, "wood", z=2)
    rig.poly([(x * 0.76 + (cx + off) * 0.24, y * 0.82 + cy * 0.18) for x, y in lid], "leather", z=2.1)
    rig.limb(cx + off, cy - 15, cx + off, cy + 3, 1.6, 1.6, "gold", z=2.3)
    rig.limb(cx + off - 5, cy - 9, cx + off + 5, cy - 9, 1.6, 1.6, "gold", z=2.3)
    for s in (-1, 1):
        for v in (-14, 12):
            rig.dot(cx + off + s * 6, cy + v * k, "mist")
    _arc(rig, cx + 9, cy - 3, 25, -0.9, 0.7, 5, "red", k=p.smear)


def lantern(rig, p):
    """Lucerna z hřbitova: řetěz jako ocas, uvnitř hoří cizí duše."""
    t = math.sin(p.w) * 0.14 - p.wind * 0.3 + p.hit * 0.4
    cx, cy = 29 + p.hit * 4 - p.wind * 3, 33 - _float(p, 4) + p.down * 18

    def at(u, v):
        return cx + u * math.cos(t) - v * math.sin(t), cy + u * math.sin(t) + v * math.cos(t)
    ch = [at(0, -17)]
    for k in range(1, 7):
        ch.append((ch[-1][0] - 4, ch[-1][1] + 1.2 + math.sin(p.w + k * 0.9) * 2.4 + k * 0.5))
    for k, (x, y) in enumerate(ch):
        rig.ellipse(x, y, 2.4, 1.7 if k % 2 else 2.4, "steel", z=0.7 + k * 0.01)
    rig.poly([at(-11, -8), at(11, -8), at(5, -16), at(-5, -16)], "stone_dark", z=1.8)
    rig.poly([at(-9, -8), at(9, -8), at(10, 10), at(-10, 10)], "magma", z=1.2)
    rig.limb(*at(-11, 11), *at(11, 11), 2.4, 2.4, "stone_dark", z=1.8)
    for u in (-9, 9):
        rig.limb(*at(u, -8), *at(u * 1.05, 10), 1.4, 1.4, "stone_dark", z=1.9)
    x, y = at(1, 9)
    _flame(rig, x, y, 15 + p.wind * 3, 6.4, p.w * 2, 1.4)
    for u in (-2.4, 4.4):
        rig.poly([at(u - 2, -2), at(u + 2, -0.6 if u < 0 else -2.6), at(u, 2)], "stone_dark", z=2)
    rig.poly([at(-3, 5), at(6, 4.4), at(3, 7 + p.wind)], "stone_dark", z=2)
    for s in (-6, 6):
        rig.limb(*at(s, 12), *at(s, 16), 1.3, 0.4, "stone_dark", z=1.7)
    for k in range(3):
        rig.spark(cx - 12 + k * 12, cy + 19 + (p.b * 5 + k * 3) % 7, "amber", 1)
    if p.hit > 0.2:
        x, y = cx + 20 + p.hit * 8, cy + 3
        rig.ellipse(x, y, 5.6, 5.6, "fire", z=4)
        rig.ellipse(x + 1, y, 3, 3, "amber", z=4.1, glow=True)
        _flame(rig, x - 5, y + 3, 8, 3, p.w * 3, 3.9)
    else:
        _orb(rig, p, cx + 15, cy + 2, "amber", 4)


def sword(rig, p):
    """Živý meč: létá sám a hledá, kdo ho zvedne."""
    cx, cy = 28 + p.hit * 9 - p.wind * 5, 32 - _float(p, 2) + p.down * 25
    a = -0.95 + math.sin(p.w) * 0.12 - p.wind * 1.5 + p.hit * 1.25 + p.down * 0.95
    ux, uy = math.cos(a), math.sin(a)

    def at(u, v):
        return cx + u * ux - v * uy, cy + u * uy + v * ux
    rig.poly([at(-1, -4.4), at(20, -3.4), at(27, 0), at(20, 3.4), at(-1, 4.4)], "steel", z=1.4)
    rig.line([at(1, 0), at(22, 0)], "white")
    for k in range(3):
        rig.ellipse(*at(9 + k * 4.4, 0), 1.4, 1.4, "red", z=1.6, glow=True)
    rig.limb(*at(-2, -10), *at(-2, 10), 2.4, 2.4, "gold", z=1.8)
    for s in (-1, 1):
        rig.ellipse(*at(-2, s * 11), 2.8, 2.8, "gold", z=1.9)
        w = 9 + math.sin(p.w * 2) * 3
        rig.poly([at(-3, s * 6), at(-9 - w * 0.5, s * (12 + w)), at(-12, s * 9), at(-7, s * 4)], "shadow", z=1.0 if s < 0 else 1.3)
    rig.ellipse(*at(2.4, 0), 4.4, 4.4, "bone", z=2)
    rig.ellipse(*at(3, 0), 2.4, 2.4, "red", z=2.1, glow=True)
    rig.ellipse(*at(3.2, 0), 1, 1.4, "stone_dark", z=2.2)
    rig.limb(*at(-3, 0), *at(-12, 0), 2, 2, "leather", z=1.7)
    rig.ellipse(*at(-14, 0), 3, 3, "gold", z=1.8)
    _arc(rig, cx, cy, 29, -2.0, 0.3, 8, "red", k=p.smear)


# ===================================================================== oheň a stroje

def cerberus(rig, p):
    """Kerberos: tři hlavy, každá chce kousnout první, a oheň v hrdle."""
    cx, cy = _quad(rig, p, "stone_dark", by=42, half=11, back=7.4, front=9, leg=3.8, paw=2.4, claws="white", lunge=6, reach=6)
    s = math.sin(p.w) * 3
    _trail(rig, [(cx - 13, cy - 2), (cx - 20, cy - 8), (cx - 22, cy - 15 + s)], 2.6, 1.4, "stone_dark", 0.8)
    _flame(rig, cx - 22, cy - 14 + s, 9, 3, p.w * 2, 0.9)
    for k, (dx, dy, z) in enumerate(((3, -15, 1.8), (13, -7, 2.8), (9, -13, 2.3))):
        bob = math.sin(p.w + k * 2) * 1.2
        hx, hy = cx + 5 + dx + p.hit * (2 + k), cy + dy + bob + p.wind * 2
        rig.limb(cx + 8, cy - 3, hx - 2, hy + 1, 5, 4.2, "stone_dark", z=z - 0.1)
        rig.limb(hx - 5, hy + 4, hx + 1, hy + 6, 1.3, 1.3, "red", z=z)
        for x in (-3, 1):
            rig.poly([(hx + x - 2, hy - 3), (hx + x - 2.6, hy - 9), (hx + x + 2, hy - 4)], "stone_dark", z=z)
        rig.ellipse(hx, hy, 5.2, 4.6, "stone_dark", z=z + 0.05)
        rig.limb(hx + 2, hy + 0.6, hx + 9, hy + 1.6, 3, 1.9, "stone_dark", z=z + 0.1)
        rig.limb(hx + 1, hy + 4, hx + 8, hy + 4 + p.wind * 2 + p.hit * 2, 1.8, 1.1, "stone_dark", z=z + 0.04)
        _teeth(rig, [(hx + 6, hy + 3, 1), (hx + 9, hy + 3, 1)], z=z + 0.12, size=1.2)
        rig.ellipse(hx + 2.4, hy - 1.4, 1.4, 1.2, "red", z=z + 0.2, glow=True)
        if p.wind > 0.5 or p.hit > 0.5:
            rig.ellipse(hx + 9, hy + 3.4, 1.6 + p.hit * 3, 1.6 + p.hit * 2, "amber", z=z + 0.3, glow=True)
    if p.smear:
        _dust(rig, cx + 33, cy - 7, 1.4, "amber", 8)


def demon(rig, p):
    """Démon: rohy, kopyta, blanitá křídla a pentagram, ze kterého letí tři stíny."""
    cx, cy = _body(rig, p, "red", "red", by=36, wide=8, tall=10, legs="stone_dark", foot="stone_dark", lunge=4)
    _web(rig, cx - 3, cy - 7, 20 + p.wind * 3, "shadow", p, 0.6)
    s = math.sin(p.w) * 3
    _trail(rig, [(cx - 5, cy + 7), (cx - 13, cy + 13), (cx - 19, cy + 8 + s)], 1.8, 1, "red", 0.8)
    rig.poly([(cx - 22, cy + 9 + s), (cx - 21, cy + 2 + s), (cx - 16, cy + 6 + s)], "red", z=0.85)
    for u in (-3, 4):
        rig.ellipse(cx + u, cy - 4, 4, 3.4, "red", z=1.7)
    rig.limb(cx - 8, cy + 6, cx + 8, cy + 5, 1.8, 1.8, "gold", z=1.8)
    rig.poly([(cx - 5, cy + 7), (cx + 6, cy + 6), (cx + 3, cy + 15), (cx - 2, cy + 15)], "stone_dark", z=1.75)
    hx, hy = cx + 5, cy - 16 + p.wind
    for z, o in ((1.9, 3), (2.6, -2)):
        _trail(rig, [(hx + o, hy - 5), (hx + o - 1, hy - 11), (hx + o + 5, hy - 16), (hx + o + 10, hy - 15)], 2.6, 0.6, "stone_dark", z)
    rig.ellipse(hx, hy, 6.4, 6.4, "red", z=2.2)
    rig.poly([(hx + 1, hy + 4), (hx + 6, hy + 4), (hx + 5, hy + 11)], "stone_dark", z=2.3)
    _eye(rig, hx + 3, hy - 1, "gold", 1.6)
    _teeth(rig, [(hx + 3, hy + 3.4, 1), (hx + 6, hy + 3.4, 1)], z=2.4, size=1.2)
    x, y, _ = _arm(rig, p, cx + 3, cy - 7, 3.2, "red", "stone_dark", swing=0.6, rest=(11, 3))
    if p.wind > 0.2 or p.hit > 0.2:
        r = 5 + p.wind * 3.4 + p.hit * 2
        gx, gy = x + 6, y - 2
        pts = [(gx + math.cos(p.w + k * TAU * 2 / 5) * r, gy + math.sin(p.w + k * TAU * 2 / 5) * r) for k in range(6)]
        rig.line(pts, "pink", 1)
        rig.ellipse(gx, gy, r * 0.4, r * 0.4, "violet", z=4, glow=True)
    if p.smear:
        for k in (-1, 0, 1):
            rig.ellipse(x + 15, y - 2 + k * 8, 3, 2.4, "violet", z=4.2, glow=True)


def bomb(rig, p):
    """Chodící bomba: zápalná šňůra se krátí, hází jiskry po druhých."""
    cx, cy = 28 + p.hit * 4 - p.wind * 3, 41 - p.b * 1.4 + p.down * 6
    r = 13 + p.wind * 1.8 + math.sin(p.w * 2) * 0.3
    for x, ph in ((-5, 0.0), (6, math.pi)):
        dx, up = _foot(p, ph, 5, 4)
        rig.limb(cx + x, cy + 9, cx + x + dx, 57 - up, 2, 1.7, "gold", z=0.6)
        rig.ellipse(cx + x + dx + 2, 58 - up, 4.4, 2.1, "red", z=0.7)
    rig.ellipse(cx, cy, r, r, "stone_dark", z=1.4)
    rig.ellipse(cx - 5, cy - 6, 3, 2.4, "steel", z=1.5)
    rig.limb(cx + 2, cy - r, cx + 3, cy - r - 4, 4, 3.6, "steel", z=1.3)
    fuse = [(cx + 3, cy - r - 4), (cx + 6, cy - r - 9), (cx + 11, cy - r - 9 + math.sin(p.w)), (cx + 14, cy - r - 13)]
    _trail(rig, fuse, 1.3, 1, "paper", 1.2)
    fx, fy = fuse[-1]
    rig.ellipse(fx, fy, 2.6 + p.b + p.wind * 2, 2.6 + p.b + p.wind * 2, "amber", z=2, glow=True)
    _dust(rig, fx, fy, 0.5 + p.wind * 0.3, "gold", 4)
    for s in (0, 8):
        rig.ellipse(cx + 1 + s, cy - 2, 3.2, 3.8, "bone", z=2)
        rig.ellipse(cx + 2 + s, cy - 1.6, 1.4, 1.8, "red", z=2.1, glow=True)
    rig.limb(cx - 3, cy - 7, cx + 3, cy - 5, 1.1, 1.1, "bone", z=2.2)
    rig.limb(cx + 7, cy - 5, cx + 12, cy - 7, 1.1, 1.1, "bone", z=2.2)
    rig.poly([(cx, cy + 5), (cx + 10, cy + 4), (cx + 7, cy + 8 + p.wind * 2), (cx + 2, cy + 8 + p.wind * 2)], "red", z=2)
    if p.hit > 0.2:
        x, y = cx + 20 + p.hit * 8, cy - 5
        rig.ellipse(x, y, 4.4, 4.4, "stone_dark", z=4)
        rig.limb(x, y - 4, x + 2, y - 8, 0.9, 0.7, "paper", z=3.9)
        rig.spark(x + 2, y - 9, "amber", 3)
    if p.smear:
        _dust(rig, cx + 26, cy - 5, 1.4, "amber", 7)


def furnace(rig, p):
    """Rozžhavená pec: litinová, dvířka jako tlama, komín místo klobouku."""
    cx, cy = 28 + p.hit * 3 - p.wind * 3, 38 - p.b * 0.6 + p.down * 9
    for x, ph in ((-9, 0.0), (9, math.pi)):
        dx, up = _foot(p, ph, 3, 2.4)
        rig.limb(cx + x, cy + 12, cx + x + dx, 57 - up, 3.4, 3, "stone_dark", z=0.7)
        rig.ellipse(cx + x + dx + 1, 58.4 - up, 4.4, 1.7, "stone_dark", z=0.75)
    rig.limb(cx - 7, cy - 12, cx - 7, cy - 23, 3.6, 3.8, "steel", z=1)
    rig.limb(cx - 12, cy - 24, cx - 2, cy - 24, 1.6, 1.6, "steel", z=1.1)
    for k in range(3):
        t = (p.w / TAU + k / 3) % 1
        if p.down < 0.4:
            rig.ellipse(cx - 8 - t * 9, cy - 27 - t * 8, 2 + t * 2.4, 2 + t * 2, "stone", z=0.8)
    rig.poly([(cx - 14, cy - 10), (cx - 11, cy - 14), (cx + 11, cy - 14), (cx + 14, cy - 10), (cx + 14, cy + 13), (cx - 14, cy + 13)], "stone_dark", z=1.4)
    rig.limb(cx - 14, cy + 13, cx + 14, cy + 13, 2, 2, "gold", z=1.8)
    rig.limb(cx - 13, cy - 13, cx + 13, cy - 13, 1.8, 1.8, "gold", z=1.8)
    op = 3 + p.wind * 3 + p.hit * 2
    rig.poly([(cx - 9, cy + 9), (cx - 9, cy + 6 - op), (cx - 2, cy + 3 - op), (cx + 9, cy + 6 - op), (cx + 9, cy + 9)], "fire", z=1.8)
    for k in range(3):
        _flame(rig, cx - 5 + k * 5, cy + 9, 6 + op * 0.8 + (k % 2) * 2, 2.6, p.w * 2 + k * 2, 1.9)
    for k in range(5):
        rig.limb(cx - 8 + k * 4, cy + 2 - op * 0.6, cx - 8 + k * 4, cy + 10, 0.9, 0.9, "stone_dark", z=2.4)
    for s in (-5, 6):
        rig.ellipse(cx + s, cy - 7, 3, 2.7, "stone_dark", z=2)
        rig.ellipse(cx + s + 0.6, cy - 7, 1.9, 1.6 + p.wind * 0.6, "amber", z=2.1, glow=True)
    if p.hit > 0.3:
        for k in (-1, 0, 1):
            x, y = cx + 20 + p.hit * 6, cy + 3 + k * 7
            rig.ellipse(x, y, 3.4, 3.2, "fire", z=4)
            rig.ellipse(x + 0.6, y, 1.8, 1.7, "amber", z=4.1, glow=True)


def cannon(rig, p):
    """Živé dělo: kola, zuby v hlavni, samo se nabíjí."""
    recoil = p.hit * 5
    cx, cy = 25 + p.wind * -3 - recoil * p.smear, 43 - p.b * 0.4 + p.down * 6
    a = -0.28 - p.wind * 0.15 + p.down * 0.4
    ux, uy = math.cos(a), math.sin(a)

    def at(u, v):
        return cx + u * ux - v * uy, cy - 4 + u * uy + v * ux
    rig.limb(cx - 4, cy + 4, cx - 19, 57, 2.6, 2.2, "wood", z=1)
    sw = 1 + p.wind * 0.25 - p.hit * 0.1
    rig.limb(*at(-11, 0), *at(17, 0), 9.4 * sw, 7, "stone_dark", z=1.6)
    rig.ellipse(*at(-19, 0), 3.4, 3.4, "gold", z=1.5)
    for u in (-6, 5):
        rig.limb(*at(u, -8.8 + u * 0.06), *at(u, 8.8 - u * 0.06), 1.6, 1.6, "gold", z=1.8)
    rig.ellipse(*at(19, 0), 3.6, 8.4, "gold", z=1.9, rot=a)
    rig.ellipse(*at(20, 0), 2.4, 6, "shadow", z=2, rot=a)
    for v in (-4, 0, 4):
        rig.poly([at(18.6, v - 1.6), at(18.6, v + 1.6), at(22.4, v)], "bone", z=2.1)
    _eye(rig, *at(9, -4), "red", 2)
    rig.limb(*at(5, -9), *at(12, -7), 1.2, 1.2, "gold", z=5.5)
    x, y = at(-12, -9)
    _trail(rig, [(x, y), (x - 3, y - 6), (x - 7, y - 7)], 1, 0.8, "paper", 1.5)
    rig.spark(x - 7, y - 8, "amber", 2 + int(p.wind * 2))
    wx, wy = cx - 1, 50
    turn = p.w * p.walk - p.hit
    rig.ellipse(wx, wy, 9.6, 9.6, "wood", z=2.6)
    rig.ellipse(wx, wy, 7, 7, "stone_dark", z=2.65)
    for k in range(6):
        b = turn + k / 6 * TAU
        rig.limb(wx, wy, wx + math.cos(b) * 8, wy + math.sin(b) * 8, 1.1, 1.1, "wood", z=2.7)
    rig.ellipse(wx, wy, 2.6, 2.6, "gold", z=2.8)
    if p.smear:
        x, y = at(33, 0)
        rig.ellipse(x, y, 5, 5, "stone_dark", z=4)
        x, y = at(24, 0)
        rig.blob([(x, y, 4), (x + 2, y - 5, 3), (x + 2, y + 5, 3)], "fire", z=3.9)
        _dust(rig, x + 3, y, 1.3, "amber", 6)


def robot(rig, p):
    """Strážný robot: hranatý, anténa, tesla cívky na ramenou."""
    cx, cy = 28 + p.hit * 3 - p.wind * 3, 36 - p.b + p.down * 12
    for x, ph, z in ((-5, 0.0, 0.6), (6, math.pi, 0.7)):
        dx, up = _foot(p, ph, 4.4, 3.4)
        rig.limb(cx + x, cy + 9, cx + x + dx * 0.4, cy + 15 - up * 0.4, 2.6, 2.4, "steel", z=z)
        rig.limb(cx + x + dx * 0.4, cy + 15 - up * 0.4, cx + x + dx, 56 - up, 2.8, 2.6, "steel", z=z)
        rig.rect(cx + x + dx - 4, 56 - up, cx + x + dx + 6, 59.4 - up, "stone_dark", z=z + 0.1)
    rig.poly([(cx - 10, cy - 9), (cx + 10, cy - 9), (cx + 8, cy + 10), (cx - 8, cy + 10)], "teal", z=1.4)
    rig.rect(cx - 4, cy - 4, cx + 6, cy + 4, "stone_dark", z=1.6)
    _gear(rig, cx + 1, cy, 3.6, p.w, "gold", 1.7, teeth=6)
    for u in (-7, 7):
        for v in (-6, 7):
            rig.dot(cx + u, cy + v, "mist")
    hx, hy = cx + 1, cy - 18 + p.wind
    rig.limb(cx + 1, cy - 9, hx, hy + 5, 2.6, 2.4, "stone_dark", z=1.3)
    rig.poly([(hx - 8, hy - 6), (hx + 8, hy - 6), (hx + 9, hy + 5), (hx - 9, hy + 5)], "teal", z=1.9)
    rig.rect(hx - 4, hy - 3, hx + 8, hy + 1.6, "stone_dark", z=2)
    sweep = math.sin(p.w) * 3
    rig.ellipse(hx + 2.4 + sweep, hy - 0.7, 2.6, 1.7, "red", z=2.1, glow=True)
    for k in range(4):
        rig.line([(hx - 2 + k * 3, hy + 3), (hx - 2 + k * 3, hy + 5)], "black")
    rig.limb(hx, hy - 6, hx - 1, hy - 13, 0.9, 0.7, "steel", z=1.8)
    rig.ellipse(hx - 1, hy - 14, 1.9, 1.9, "gold" if int(p.w * 2) % 2 else "red", z=1.9, glow=True)
    for s in (-1, 1):
        for k in range(3):
            rig.limb(cx + s * 11 - 3, cy - 10 - k * 3, cx + s * 11 + 3, cy - 10 - k * 3, 1.3, 1.3, "gold", z=2.2)
        rig.ellipse(cx + s * 11, cy - 20, 2.4, 2.4, "steel", z=2.3)
        if p.wind > 0.4:
            _bolt(rig, cx + s * 11, cy - 26, 4)
    ex, ey = cx + 17 + p.hit * 4, cy - 1 - p.wind * 3
    rig.limb(cx + 9, cy - 5, ex, ey, 2.6, 2.4, "steel", z=2.5)
    rig.limb(ex, ey, ex + 6, ey, 3.4, 2.8, "stone_dark", z=2.6)
    rig.limb(cx - 10, cy - 5, cx - 14, cy + 6 + math.sin(p.w) * 2, 2.6, 2.4, "steel", z=1.2)
    _orb(rig, p, ex + 8, ey, "gold", 4.4, 6)


def drone(rig, p):
    """Dron: vrtule, objektiv místo oka, dvě malé pušky."""
    cx, cy = 29 + p.hit * 3 - p.wind * 3, 32 - _float(p, 3) + p.down * 24
    t = 0.12 * p.walk + p.wind * -0.14 + p.hit * 0.16
    for s in (-1, 1):
        x, y = cx + s * 17, cy - 7 + s * t * 17
        rig.limb(cx + s * 5, cy - 1, x, y + 3, 1.7, 1.5, "steel", z=1)
        rig.limb(x, y + 4, x, y - 2, 2, 1.6, "stone_dark", z=1.2)
        w = 10 * abs(math.cos(p.w * 4 + s)) + 3
        if p.down < 0.6:
            rig.ellipse(x, y - 4, w, 1.3, "ice", z=1.3)
        rig.ellipse(x, y - 3.6, 1.6, 1.3, "red", z=1.4)
    rig.blob([(cx - 4, cy, 8), (cx + 4, cy, 8)], "steel", z=1.5)
    rig.limb(cx - 9, cy + 3, cx + 9, cy + 3, 1.7, 1.7, "gold", z=1.7)
    rig.ellipse(cx + 5, cy, 5.8, 5.8, "stone_dark", z=1.9)
    rig.ellipse(cx + 5.6, cy, 3.8, 3.8, "cloth_blue", z=2)
    rig.ellipse(cx + 6, cy, 2 + p.wind, 2 + p.wind, "red", z=2.1, glow=True)
    rig.dot(cx + 4, cy - 2, "white")
    for k, v in enumerate((9, 12)):
        rig.limb(cx - 3 + k * 3, cy + v - 2, cx + 11 + k * 2 - p.smear * 3, cy + v, 1.9, 1.5, "stone_dark", z=1.4 + k * 0.05)
        if p.smear:
            rig.ellipse(cx + 20 + k * 7, cy + v, 4.4, 1.6, "gold", z=4, glow=True)
            rig.spark(cx + 15 + k * 2, cy + v, "white", 3)
    for s in (-1, 1):
        rig.limb(cx + s * 5, cy + 7, cx + s * 8, cy + 15, 1, 0.9, "steel", z=0.9)
    rig.limb(cx - 6, cy - 7, cx - 9, cy - 14, 0.8, 0.6, "steel", z=1.4)
    rig.ellipse(cx - 9, cy - 15, 1.5, 1.5, "lime" if int(p.w * 2) % 2 else "gold", z=1.5, glow=True)
    if p.wind > 0.6:
        rig.line([(cx + 8, cy + 1), (cx + 34, cy + 9)], "red")


# druh: (kresba, velikost rámečku, barva rozpadu, měřítko v rámečku, nápřah ve hře v sekundách)
CASTERS = {
    "gnome": (gnome, 64, "red", 0.88, 0.55), "cricket": (cricket, 64, "mint", 0.9, 0.55), "ladybug": (ladybug, 64, "red", 0.94, 0.42),
    "kite": (kite, 72, "mint", 0.9, 0.5), "sunflower": (sunflower, 72, "gold", 0.9, 0.62), "mouse": (mouse, 64, "white", 0.88, 0.32),
    "piggy": (piggy, 64, "gold", 0.88, 0.6), "woodpecker": (woodpecker, 64, "red", 0.94, 0.28), "acorn": (acorn, 64, "amber", 0.88, 0.5),
    "pixie": (pixie, 64, "pink", 0.92, 0.45), "centipede": (centipede, 72, "lime", 0.94, 0.4), "dryad": (dryad, 72, "lime", 0.86, 0.6),
    "chameleon": (chameleon, 64, "lime", 0.86, 0.5), "satyr": (satyr, 72, "mint", 0.88, 0.55), "firefly": (firefly, 64, "gold", 0.92, 0.5),
    "snowman": (snowman, 72, "cyan", 0.88, 0.6), "crystal": (crystal, 72, "gold", 0.92, 0.6), "storm": (storm, 80, "gold", 0.9, 0.6),
    "penguin": (penguin, 64, "cyan", 0.88, 0.5), "dwarf": (dwarf, 72, "amber", 0.86, 0.65), "wyvern": (wyvern, 88, "gold", 0.84, 0.6),
    "gnoll": (gnoll, 80, "amber", 0.84, 0.5), "seahorse": (seahorse, 64, "cyan", 0.9, 0.5), "puffer": (puffer, 64, "lime", 0.92, 0.55),
    "siren": (siren, 80, "violet", 0.88, 0.65), "shark": (shark, 80, "cyan", 0.9, 0.48), "pelican": (pelican, 72, "cyan", 0.84, 0.55),
    "clam": (clam, 64, "gold", 0.9, 0.6), "merman": (merman, 80, "cyan", 0.84, 0.5), "djinn": (djinn, 80, "mint", 0.88, 0.62),
    "sphinx": (sphinx, 88, "violet", 0.84, 0.7), "dust_devil": (dust_devil, 72, "gold", 0.9, 0.55), "camel": (camel, 80, "lime", 0.84, 0.55),
    "obelisk": (obelisk, 80, "gold", 0.9, 0.75), "gecko": (gecko, 64, "gold", 0.9, 0.34), "newt": (newt, 64, "cyan", 0.88, 0.48),
    "plague": (plague, 72, "lime", 0.86, 0.6), "platypus": (platypus, 64, "white", 0.88, 0.42), "basilisk": (basilisk, 80, "lime", 0.88, 0.62),
    "dragonfly": (dragonfly, 64, "gold", 0.92, 0.42), "broom": (broom, 64, "violet", 0.92, 0.4), "banshee": (banshee, 72, "violet", 0.9, 0.6),
    "cat": (cat, 64, "violet", 0.9, 0.45), "hourglass": (hourglass, 72, "violet", 0.88, 0.65), "mirror": (mirror, 80, "white", 0.9, 0.6),
    "void": (void, 72, "violet", 0.92, 0.65), "terminal": (terminal, 72, "lime", 0.88, 0.55), "bell": (bell, 80, "mint", 0.9, 0.65),
    "coffin": (coffin, 72, "red", 0.9, 0.5), "lantern": (lantern, 64, "amber", 0.92, 0.5), "sword": (sword, 72, "red", 0.88, 0.45),
    "cerberus": (cerberus, 88, "amber", 0.86, 0.6), "demon": (demon, 88, "violet", 0.84, 0.65), "bomb": (bomb, 64, "amber", 0.86, 0.6),
    "furnace": (furnace, 80, "amber", 0.88, 0.7), "cannon": (cannon, 80, "amber", 0.84, 0.75), "robot": (robot, 80, "gold", 0.86, 0.6),
    "drone": (drone, 64, "gold", 0.9, 0.42),
}


def build(name: str):
    draw, size, ember_glow, scale, windup = CASTERS[name]
    fps = {"idle": 7.0, "move": 11.0, "attack": round(STRIKE / windup, 2), "hit": 12.0, "death": 11.0}
    return rows(draw, size, ember_glow, scale), size, fps

"""Domácí monstra (D-274): každá z oblastí příběhu má jedno vlastní, které jinde nežije.

Kreslí se stejně jako beasts.py (64 × 64, země y = 60, hlavou doprava), jen mají bohatší pohyb: 8 snímků na
nečinnost, chůzi, útok i smrt. Póza má navíc `smear` 0..1 (rozmazaná stopa zbraně) a `w` běží v každé animaci,
takže se ozubená kola, stránky i plameny točí pořád. Úder padne přesně na snímek STRIKE: rychlost útoku se
počítá z nápřahu, který má monstrum ve hře (NATIVES → WINDUP).
"""
from __future__ import annotations

import math

from beasts import GROUND, PAD, P, _eye, _fit, _foot, _leg, _teeth
from sculpt import Rig, TAU, dissolve, flash, tint_hurt

STRIKE = 4      # snímek útoku, ve kterém padne rána


def rows(draw, size: int, ember: str, scale: float = 1.0):
    def r(**kw):
        rig = Rig(size + 2 * PAD, size, 7, k=size / 64 * scale, ox=PAD + size * (1 - scale) / 2, oy=size * GROUND / 64 * (1 - scale))
        pose = P(**{"smear": 0.0, **kw})
        draw(rig, pose)
        return _fit(rig.render(), size)

    def turn(i, n=8):
        return i / n * TAU
    idle = [r(b=0.5 - 0.5 * math.cos(turn(i)), w=turn(i)) for i in range(8)]
    move = [r(b=0.5 - 0.5 * math.cos(2 * turn(i)), w=turn(i), walk=1.0) for i in range(8)]
    swing = [dict(wind=0.35), dict(wind=0.8), dict(wind=1.0, b=0.6), dict(wind=1.1, b=1.0),
             dict(hit=1.0, smear=1.0), dict(hit=1.05, smear=0.5), dict(hit=0.65), dict(hit=0.25)]
    attack = [r(w=turn(i), **pose) for i, pose in enumerate(swing)]
    hurt = [flash(r(wind=0.3)), tint_hurt(r(wind=0.4)), tint_hurt(r(wind=0.15))]
    dead = r(down=1.0)
    death = [flash(r(down=0.2)), r(down=0.45, wind=0.3), r(down=0.8), dead] + [dissolve(dead, 0.2 + j * 0.2, ember, 9, j) for j in range(4)]
    return [idle, move, attack, hurt, death]


# --------------------------------------------------------------------- pomůcky

def _arc(rig, cx, cy, r, a0, a1, width, glow, z=6.0, k=1.0):
    """Srpek za zbraní: rozmazaná stopa seku (k = 0 nic, 1 plná)."""
    if k <= 0.05:
        return
    a0 = a1 + (a0 - a1) * k
    outer, inner = [], []
    for i in range(11):
        t = i / 10
        a = a0 + (a1 - a0) * t
        outer.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        inner.append((cx + math.cos(a) * (r - width * t * k), cy + math.sin(a) * (r - width * t * k)))
    rig.poly(outer + inner[::-1], glow, z=z, glow=True)


def _gear(rig, x, y, r, turn, mat, z, teeth=8, hub="amber"):
    pts = []
    for i in range(teeth * 4):
        a = turn + i / (teeth * 4) * TAU
        rr = r if i % 4 in (0, 1) else r * 0.76
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    rig.poly(pts, mat, z=z)
    rig.ellipse(x, y, r * 0.34, r * 0.34, hub, z=z + 0.02, glow=True)


def _flame(rig, x, y, h, w, phase, z, mat="fire", core=True):
    """Plamínek, který se vlní podle fáze."""
    s = math.sin(phase) * w * 0.5
    pts = [(x - w, y), (x - w * 0.8 + s * 0.3, y - h * 0.45), (x + s, y - h), (x + w * 0.7 + s * 0.4, y - h * 0.5), (x + w, y)]
    rig.poly(pts, mat, z=z)
    if core:
        rig.poly([(x - w * 0.45, y), (x + s * 0.6, y - h * 0.6), (x + w * 0.45, y)], "amber", z=z + 0.01, glow=True)


def _dust(rig, x, y, k, glow="white", n=5):
    for i in range(n):
        a = -math.pi * (i + 0.5) / n
        rig.spark(x + math.cos(a) * 9 * k, y + math.sin(a) * 5 * k, glow, 2 if i % 2 else 1)


# ===================================================================== oblasti v pořadí příběhu

def mole(rig, p):
    """Vesnice – Krtek kopáč: kulatý kožíšek, růžový čumák s hvězdou, lopaty místo tlap a hornická lampička."""
    up = p.wind * 7
    cx, cy = 28 + p.hit * 7 - p.wind * 4, 45 - p.b - up * 0.4 + p.down * 9
    for x, phase in ((-8, 0.0), (4, math.pi)):
        dx, lift = _foot(p, phase, 3.5, 2.5)
        rig.ellipse(cx + x + dx, 58 - lift, 4.4, 2, "flesh", z=0.4)
    rig.limb(cx - 14, cy + 6, cx - 20 - math.sin(p.w) * 1.5, cy + 3, 1.4, 0.6, "flesh", z=0.3)
    rig.blob([(cx - 6, cy + 3, 11.5), (cx + 3, cy + 2, 11), (cx + 8, cy + 1, 8)], "fur_warm", z=1)
    rig.blob([(cx + 2, cy + 8, 7), (cx + 7, cy + 6, 5)], "paper", z=1.1)
    hx, hy = cx + 12, cy - 4 - up * 0.5
    rig.limb(cx + 6, cy - 2, hx + 2, hy, 8.5, 6, "fur_warm", z=1.5)
    rig.limb(hx + 2, hy + 1, hx + 9, hy + 2, 4, 2, "flesh", z=1.7)
    for k in range(5):
        a = k / 5 * TAU + math.sin(p.w * 2) * 0.25
        rig.limb(hx + 9.5, hy + 2, hx + 9.5 + math.cos(a) * 3.2, hy + 2 + math.sin(a) * 3.2, 1.1, 0.6, "red", z=1.8)
    rig.ellipse(hx + 1.5, hy - 1, 1.2, 0.9, "stone_dark", z=1.9)
    rig.poly([(hx - 7, hy - 5), (hx - 4, hy - 11), (hx + 3, hy - 11), (hx + 6, hy - 4)], "gold", z=2)
    rig.limb(hx - 8, hy - 4.4, hx + 8, hy - 3.6, 1.2, 1.2, "gold", z=2.1)
    rig.ellipse(hx + 4, hy - 7, 2.6, 2.6, "amber", z=2.2, glow=True)
    for side, z in ((-1, 0.7), (1, 3)):
        swing = math.sin(p.w + (0 if side > 0 else math.pi)) * 4 * p.walk
        ax = cx + 5 + side * 1.5
        ex, ey = ax + 7 + swing + p.hit * 8 - p.wind * 4, cy + 7 - p.wind * 18 + p.hit * 3 + side
        rig.limb(ax, cy + 2, ex, ey, 4, 3.4, "fur_warm", z=z)
        rig.ellipse(ex + 2, ey + 1, 4.4, 3.8, "flesh", z=z + 0.1)
        for k in range(4):
            a = -0.5 + k * 0.45 - p.wind * 0.9 + p.hit * 0.4
            rig.limb(ex + 3, ey + 1, ex + 3 + math.cos(a) * 6.5, ey + 1 + math.sin(a) * 6.5, 1.3, 0.4, "bone", z=z + 0.2)
    _arc(rig, cx + 14, cy + 2, 18, -1.6, 0.7, 6, "white", k=p.smear)
    if p.smear:
        _dust(rig, cx + 28, 57, 1.0, "gold")
    if p.walk and math.sin(p.w) > 0.3:
        _dust(rig, cx - 16, 59, 0.5, "gold", 3)


def stag(rig, p):
    """Tichý les – Mechový jelen: v parozích mu roste svítící koruna, při útoku je skloní a trkne."""
    fwd = p.hit * 8 - p.wind * 4
    cx, cy = 27 + fwd, 36 - p.b * 0.8 + p.down * 14 + p.wind * 1.5
    for x, foot, phase, z in ((-9, -10, math.pi, 0.2), (10, 12, 0.0, 0.3), (-6, -6, 0.0, 3.0), (12, 15, math.pi, 3.1)):
        rear = (p.wind * 6 if x > 0 else 0)
        _leg(rig, p, cx + x, cy + 3, 28 + foot + fwd * 0.6 + rear * 0.4, phase, 3.6, 1.3, "fur_warm", z, bend=-2.5 if x < 0 else 1.5, reach=6.5, foot="stone_dark")
    rig.limb(cx - 14, cy - 2, cx - 19, cy - 1 + math.sin(p.w) * 2, 2.6, 1.2, "bone", z=0.9)
    rig.limb(cx - 9, cy, cx + 9, cy - 1, 7.4, 7.8, "fur_warm", z=1.5)
    rig.blob([(cx - 11, cy - 5, 4), (cx - 4, cy - 7, 4.6), (cx + 4, cy - 7, 4.2), (cx + 10, cy - 7, 4)], "moss", z=1.7)
    for k in range(4):
        x = cx - 12 + k * 6
        rig.limb(x, cy - 3, x - 1, cy + 4 + (k % 2) * 3 + math.sin(p.w + k), 1.3, 0.5, "moss", z=1.75)
    low = p.wind * 9 + p.hit * 13
    hx, hy = cx + 20 + p.hit * 4, cy - 17 + low
    rig.limb(cx + 9, cy - 3, hx - 2, hy + 3, 6, 4, "fur_warm", z=1.9)
    rig.limb(cx + 12, cy - 2, hx - 3, hy + 7, 3.4, 2.2, "bone", z=1.95)
    rig.poly([(hx - 4, hy - 1), (hx - 11, hy - 3), (hx - 4, hy + 3)], "fur_warm", z=2.2)
    rig.ellipse(hx, hy, 5, 4.4, "fur_warm", z=2.4)
    rig.limb(hx + 2, hy + 1, hx + 9, hy + 4, 3.2, 2.2, "fur_warm", z=2.5)
    rig.ellipse(hx + 10.6, hy + 4, 1.5, 1.4, "stone_dark", z=2.6)
    _eye(rig, hx + 2, hy - 0.8, "lime", 1.2)
    tilt = p.wind * 0.5 + p.hit * 1.0
    for side, z in ((-1, 2.1), (1, 2.8)):
        base = -1.75 + side * 0.28 + tilt
        x, y = hx - 1 + side * 1.6, hy - 3
        for seg in range(3):
            nx, ny = x + math.cos(base) * 6.4, y + math.sin(base) * 6.4
            rig.limb(x, y, nx, ny, 1.9 - seg * 0.4, 1.5 - seg * 0.4, "wood", z=z)
            ta = base + 0.95
            rig.limb(nx, ny, nx + math.cos(ta) * (6 - seg), ny + math.sin(ta) * (6 - seg), 1.1, 0.4, "bone", z=z + 0.01)
            glow = 1.3 + 0.7 * math.sin(p.w + seg + side)
            rig.ellipse(nx + math.cos(ta) * (6 - seg), ny + math.sin(ta) * (6 - seg), glow, glow, "lime", z=z + 0.03, glow=True)
            x, y, base = nx, ny, base - 0.32
    if p.wind > 0.7:
        for k in range(6):
            a = p.w + k * 1.05
            rig.spark(hx + math.cos(a) * 15, hy - 10 + math.sin(a) * 10, "lime", 2)
    _arc(rig, cx + 14, cy - 4, 25, -1.1, 0.45, 7, "lime", k=p.smear)


def ram(rig, p):
    """Hory – Krystalový beran: rohy z ledového krystalu, rozběhne se a narazí hlavou."""
    fwd = p.hit * 11 - p.wind * 7
    cx, cy = 28 + fwd, 38 - p.b * 0.7 + p.down * 11 + p.wind * 2
    for x, foot, phase, z in ((-9, -9, math.pi, 0.2), (9, 10, 0.0, 0.3), (-6, -5, 0.0, 3.0), (11, 13, math.pi, 3.1)):
        _leg(rig, p, cx + x, cy + 5, 28 + foot + fwd * 0.7, phase, 3.8, 1.9, "stone_dark", z, bend=-1.5 if x < 0 else 1.2, reach=6, foot="ice")
    rig.blob([(cx - 11, cy - 1, 8.5), (cx - 4, cy - 5, 9), (cx + 5, cy - 4, 9), (cx - 6, cy + 5, 8), (cx + 4, cy + 5, 8), (cx + 11, cy, 7)], "bone", z=1.5)
    for k, (x, y) in enumerate(((-13, -2), (-7, -7), (0, -8), (-9, 3), (-2, -1), (4, 4), (6, -6), (-4, 7))):
        rig.ellipse(cx + x, cy + y, 3.4, 2.9, "bone", z=1.6 + k * 0.01)
    for k in range(3):
        x = cx - 10 + k * 7
        h = 9 + (k == 1) * 4
        rig.poly([(x - 3, cy - 9), (x - 1, cy - 9 - h), (x + 1.5, cy - 8 - h), (x + 3, cy - 8)], "ice", z=1.4, cells=3)
    hx, hy = cx + 18 + p.hit * 2, cy - 5 + p.wind * 5 + p.hit * 4
    rig.limb(cx + 8, cy - 2, hx - 2, hy, 6.5, 5, "bone", z=2)
    rig.poly([(hx - 5, hy - 6), (hx + 4, hy - 6), (hx + 9, hy + 5), (hx + 5, hy + 8), (hx - 2, hy + 5)], "stone_dark", z=2.3)
    rig.ellipse(hx + 6.5, hy + 5.5, 1.6, 1.2, "bone", z=2.35)
    _eye(rig, hx + 2, hy - 1, "cyan", 1.2)
    for side, z in ((-1, 2.1), (1, 3.4)):
        ox, oy = hx - 3 + side * 1.2, hy - 3
        prev, r = None, 9.0
        for i in range(9):
            a = -0.9 - i * 0.62
            q = (ox + math.cos(a) * r * 0.9, oy + math.sin(a) * r)
            if prev:
                rig.limb(*prev, *q, 3.3 - i * 0.3, 3.0 - i * 0.3, "ice", z=z + i * 0.01, cells=2)
            prev, r = q, r - 0.55
    if p.wind > 0.3:
        _dust(rig, cx - 14, 58, p.wind * 1.1, "white")
        rig.spark(hx + 9, hy + 9 - p.b * 2, "white", 2)
    if p.smear:
        for k in range(7):
            a = -1.4 + k * 0.45
            rig.limb(hx + 10, hy, hx + 10 + math.cos(a) * 12 * p.smear, hy + math.sin(a) * 12 * p.smear, 1.6, 0.4, "cyan", z=6, glow=True)
        for k in range(4):
            rig.line([(cx - 20 - k * 3, cy - 8 + k * 6), (cx - 30 - k * 2, cy - 8 + k * 6)], "ice")


def rat_king(rig, p):
    """Město – Krysí zloděj: shrbená krysa v plášti s korunkou, pytlem lupu a zakřivenou dýkou."""
    lean = p.hit * 9 - p.wind * 4
    cx, cy = 27 + lean, 41 - p.b + p.down * 12 + p.wind * 2
    for x, phase, z in ((6, math.pi, 0.4), (-4, 0.0, 2.0)):
        _leg(rig, p, cx + x, cy + 7, 28 + x + lean * 0.4, phase, 4, 1.7, "fur", z, bend=3, reach=5, foot="flesh")
    pts = [(cx - 8, cy + 9)]
    for k in range(6):
        pts.append((cx - 12 - k * 3.2, cy + 14 + math.sin(p.w + k * 0.9) * 3 - k * (1 + p.wind)))
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        rig.limb(*a, *b, 1.9 - k * 0.25, 1.7 - k * 0.25, "flesh", z=0.2 + k * 0.01)
    rig.blob([(cx - 11, cy - 6, 8), (cx - 14, cy - 1, 6.5)], "leather", z=0.6)
    rig.limb(cx - 7, cy - 11, cx - 5, cy - 14, 2, 1.4, "leather", z=0.62)
    for k in range(3):
        rig.ellipse(cx - 13 + k * 3, cy - 12 + abs(k - 1), 1.7, 1.5, "gold", z=0.58, glow=True)
    rig.blob([(cx - 2, cy + 2, 9), (cx + 2, cy - 5, 7.5)], "fur", z=1)
    flap = math.sin(p.w) * 2 * (1 + p.walk)
    rig.poly([(cx + 5, cy - 11), (cx - 7, cy - 9), (cx - 14 - flap, cy + 14), (cx - 7, cy + 11), (cx - 3 - flap * 0.5, cy + 16), (cx + 3, cy + 9)], "red", z=1.4)
    rig.limb(cx - 5, cy - 10, cx + 7, cy - 9, 2.2, 1.8, "gold", z=1.6)
    hx, hy = cx + 12, cy - 13 + p.wind * 3 + p.hit * 2
    rig.ellipse(hx - 5, hy - 5, 4.6, 5, "fur", z=1.9)
    rig.ellipse(hx - 5, hy - 4.6, 2.8, 3.2, "flesh", z=1.95)
    rig.limb(hx - 2, hy, hx + 9, hy + 3, 6, 2.4, "fur", z=2.2)
    rig.ellipse(hx + 11, hy + 3, 1.7, 1.6, "red", z=2.4)
    _eye(rig, hx + 2.5, hy - 1.6, "red", 1.2)
    _teeth(rig, [(hx + 7.5, hy + 5, 1), (hx + 9.3, hy + 4.6, 1)], z=2.3, size=1.4)
    for k in (-1, 0, 1):
        rig.line([(hx + 9, hy + 4), (hx + 15, hy + 5 + k * 3 + math.sin(p.w * 2) * 0.8)], "mist")
    rig.poly([(hx - 5, hy - 5), (hx - 6, hy - 12), (hx - 3, hy - 9), (hx - 0.5, hy - 13), (hx + 1.5, hy - 9), (hx + 5, hy - 11), (hx + 4, hy - 4.5)], "gold", z=2.6)
    rig.ellipse(hx - 0.5, hy - 7, 1.1, 1.1, "pink", z=2.7, glow=True)
    a = -0.5 - p.wind * 1.9 + p.hit * 0.75
    gx, gy = cx + 9 + p.hit * 9 - p.wind * 9, cy + 1 - p.wind * 9 + p.hit
    rig.limb(cx + 2, cy - 5, gx, gy, 3.6, 2.6, "fur", z=3)
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(gx - ux * 3, gy - uy * 3, gx + ux * 2, gy + uy * 2, 1.5, 1.5, "leather", z=3.1)
    rig.poly([(gx + ux * 2 - uy * 2, gy + uy * 2 + ux * 2), (gx + ux * 11 - uy * 3.4, gy + uy * 11 + ux * 3.4), (gx + ux * 18, gy + uy * 18),
              (gx + ux * 10 + uy * 1.6, gy + uy * 10 - ux * 1.6), (gx + ux * 2 + uy * 2, gy + uy * 2 - ux * 2)], "steel", z=3.05)
    rig.ellipse(gx, gy, 2.8, 2.6, "flesh", z=3.2)
    _arc(rig, cx + 5, cy - 3, 29, -2.0, 0.35, 7, "white", k=p.smear)


def croc(rig, p):
    """Bažiny – Bahnivec: krokodýl obrostlý rákosem s obří tlamou, která se rozevře a scvakne."""
    fwd = p.hit * 10 - p.wind * 5
    cx, cy = 24 + fwd, 48 - p.b * 0.8 + p.down * 5
    wag = math.sin(p.w)
    prev = (cx - 10, cy)
    for k in range(5):
        q = (cx - 15 - k * 4.4, cy + 2 + wag * k * 0.9 * (0.5 + p.walk) - k * 0.4 - p.wind * k)
        rig.limb(*prev, *q, 6.4 - k * 1.2, 5.4 - k * 1.2, "moss", z=0.8 - k * 0.01)
        rig.poly([(q[0] - 1.6, q[1] - 4 + k), (q[0], q[1] - 8 + k), (q[0] + 2.4, q[1] - 4 + k)], "green_skin", z=0.7)
        prev = q
    for x, phase, z in ((-7, math.pi, 0.3), (9, 0.0, 0.31), (-5, 0.0, 3), (11, math.pi, 3.1)):
        dx, up = _foot(p, phase, 4.5, 2.6)
        rig.limb(cx + x, cy + 3, cx + x + 3 + dx, 57 - up, 3.8, 2.4, "moss", z=z)
        for k in range(3):
            rig.limb(cx + x + 4 + dx, 57.6 - up, cx + x + 6 + dx + k * 1.4, 59 - up, 1, 0.4, "bone", z=z + 0.02)
    rig.limb(cx - 9, cy, cx + 11, cy - 1, 8, 8.4, "moss", z=1.5)
    rig.limb(cx - 8, cy + 5, cx + 12, cy + 5, 3.4, 4, "paper", z=1.55)
    for k in range(6):
        x = cx - 11 + k * 4.4
        rig.poly([(x - 2.4, cy - 6), (x - 0.4, cy - 12 - (k % 2) * 1.5), (x + 2.4, cy - 6)], "green_skin", z=1.6)
    for k, x in enumerate((-8, -5, 1)):
        sway = math.sin(p.w + k) * 1.4
        rig.line([(cx + x, cy - 7), (cx + x - 1 + sway, cy - 19 - k * 2)], "leaf")
        rig.limb(cx + x - 1 + sway, cy - 18 - k * 2, cx + x - 1 + sway * 1.3, cy - 23 - k * 2, 1.3, 1.1, "leather", z=1.2)
    gape = 0.12 + p.wind * 0.75 - p.smear * 0.1 + 0.05 * math.sin(p.w)
    hx, hy = cx + 16, cy - 3 - p.wind * 3
    ua, la = -gape, gape * 0.45 + 0.05
    for a, r0, r1, z, mat in ((la, 4.6, 2.2, 1.9, "moss"), (ua, 5.4, 3, 2.4, "moss")):
        rig.limb(hx, hy + (3 if a > 0 else 0), hx + math.cos(a) * 22, hy + (3 if a > 0 else 0) + math.sin(a) * 22, r0, r1, mat, z=z)
    if p.wind > 0.2:
        rig.poly([(hx + 1, hy + 1), (hx + math.cos(ua) * 19, hy + 2 + math.sin(ua) * 19), (hx + math.cos(la) * 19, hy + 1 + math.sin(la) * 19)], "red", z=1.8)
        rig.limb(hx + 2, hy + 3, hx + 13, hy + 1, 2.4, 1.6, "red", z=1.95)
    _teeth(rig, [(hx + math.cos(ua) * d, hy + 3.4 + math.sin(ua) * d, 1) for d in (7, 11, 15, 19)], z=2.35, size=1.7)
    _teeth(rig, [(hx + math.cos(la) * d, hy + 0.6 + math.sin(la) * d, -1) for d in (9, 13, 17, 21)], z=2.3, size=1.6)
    rig.ellipse(hx + math.cos(ua) * 21, hy - 2 + math.sin(ua) * 21, 2, 1.6, "green_skin", z=2.5)
    rig.ellipse(hx + 1, hy - 5.4, 3.6, 3.2, "green_skin", z=2.6)
    _eye(rig, hx + 2, hy - 5.6, "amber", 1.3)
    if p.smear:
        for k in range(8):
            rig.spark(hx + 12 + k * 2.4, hy + 9 + (k * 5 % 7), "lime", 2 if k % 2 else 1)


def angler(rig, p):
    """Propast – Hlubinný ďas: vznáší se temnotou, vábí lampou na prutu a plive světlo."""
    fl = math.sin(p.w) * 2.2
    cx, cy = 29 + p.hit * 5 - p.wind * 4, 34 + fl * 0.8 + p.down * 18
    wag = math.sin(p.w * 2) * 3
    rig.poly([(cx - 14, cy), (cx - 28, cy - 10 + wag), (cx - 23, cy + wag * 0.6), (cx - 28, cy + 11 + wag)], "shadow", z=0.5)
    for k in range(3):
        rig.line([(cx - 15, cy - 1 + k), (cx - 25, cy - 7 + k * 7 + wag)], "violet")
    rig.poly([(cx - 9, cy - 11), (cx - 12, cy - 23 + fl), (cx - 3, cy - 19 + fl), (cx + 3, cy - 21 + fl), (cx + 6, cy - 11)], "shadow", z=0.7)
    rig.poly([(cx - 6, cy + 11), (cx - 12, cy + 21 - fl), (cx, cy + 14)], "shadow", z=0.7)
    rig.ellipse(cx - 1, cy, 18, 15, "slime_blue", z=1)
    rig.blob([(cx - 9, cy - 6, 6), (cx - 2, cy - 9, 6), (cx + 6, cy - 9, 5)], "shadow", z=1.1)
    for k in range(5):
        rig.ellipse(cx - 13 + k * 3, cy + 2 + (k % 2) * 4, 1.3, 1.3, "cyan", z=1.3, glow=True)
    rig.poly([(cx - 4, cy + 3), (cx - 13, cy + 10 + fl), (cx - 5, cy + 12 + fl)], "cloth_blue", z=1.6)
    gape = 6 + p.wind * 6 - p.smear * 1 + p.hit * 4
    rig.poly([(cx + 1, cy + 3), (cx + 17, cy + 3 - gape * 0.7), (cx + 20, cy + 2), (cx + 17, cy + 3 + gape), (cx + 5, cy + 4 + gape)], "red", z=1.7)
    rig.limb(cx + 2, cy + 5 + gape * 0.8, cx + 18, cy + 4 + gape, 3.6, 2.6, "slime_blue", z=1.9)
    _teeth(rig, [(cx + 5 + k * 3.4, cy + 2 - gape * 0.38 - k * 0.5, 1) for k in range(5)], z=2, size=2.1)
    _teeth(rig, [(cx + 4 + k * 3.6, cy + 3.5 + gape * 0.85, -1) for k in range(5)], z=2, size=2.4)
    _eye(rig, cx + 8, cy - 7, "white", 2.2)
    tipx, tipy = cx + 21 + p.hit * 5 - p.wind * 7, cy - 19 + fl * 0.8 - p.wind * 3 + p.hit * 6
    mid = (cx + 8 - p.wind * 3, cy - 25 + fl * 0.5)
    rig.limb(cx + 1, cy - 13, *mid, 1.5, 1.1, "shadow", z=2.2)
    rig.limb(*mid, tipx, tipy, 1.1, 0.7, "shadow", z=2.2)
    r = 3 + math.sin(p.w) * 0.5 + p.wind * 3 + p.smear * 2
    rig.ellipse(tipx, tipy + 2, r, r, "cyan", z=2.6, glow=True)
    for k in range(4 + int(p.wind * 5)):
        a = p.w + k * 1.4
        rig.spark(tipx + math.cos(a) * (r + 3 + k % 3), tipy + 2 + math.sin(a) * (r + 3), "cyan", 1 + (k % 2))


def dark_rider(rig, p):
    """Citadela – Černý jezdec: rytíř s kopím na kostěném oři s planoucí hřívou."""
    fwd = p.hit * 9 - p.wind * 6
    rear = p.wind * 5
    cx, cy = 26 + fwd, 41 - p.b * 0.7 + p.down * 9
    for x, foot, phase, z in ((-10, -12, math.pi, 0.2), (9, 11, 0.4, 0.3), (-7, -7, 0.0, 3.0), (11, 15, math.pi + 0.4, 3.1)):
        lift = rear if x > 0 else 0
        dx, up = _foot(p, phase, 8, 5)
        fx, fy = 27 + foot + fwd * 0.7 + dx + lift * 0.6, 58 - up - lift * 1.6
        kx, ky = (cx + x + fx) / 2 + (-3 if x < 0 else 3), (cy + fy) / 2
        rig.limb(cx + x, cy + 2 - lift * 0.3, kx, ky, 3.4, 1.8, "bone", z=z)
        rig.limb(kx, ky, fx, fy, 1.8, 1.3, "bone", z=z + 0.01)
        rig.ellipse(fx + 1, fy + 0.6, 2.4, 1.6, "stone_dark", z=z + 0.02)
        _flame(rig, fx - 1, fy + 1, 5, 1.8, p.w + x, z - 0.02)
    for k in range(4):
        _flame(rig, cx - 15 - k * 3, cy + 1 + k * 2.4, 8 - k, 3, p.w + k, 0.7 - k * 0.01)
    rig.limb(cx - 10, cy - 1, cx + 10, cy - 2 - rear * 0.6, 6.6, 7, "stone_dark", z=1.5)
    for k in range(5):
        x = cx - 5 + k * 3.4
        rig.limb(x, cy - 5, x - 0.8, cy + 4, 0.9, 0.7, "bone", z=1.6)
    rig.poly([(cx - 13, cy - 7), (cx + 6, cy - 8 - rear * 0.4), (cx + 7, cy + 5), (cx + 1, cy + 9), (cx - 4, cy + 5), (cx - 9, cy + 9), (cx - 14, cy + 3)], "red", z=1.7)
    hx, hy = cx + 20, cy - 15 - rear
    rig.limb(cx + 9, cy - 4 - rear * 0.5, hx - 2, hy + 1, 5, 3.4, "stone_dark", z=1.9)
    for k in range(5):
        t = k / 4
        _flame(rig, cx + 7 + (hx - cx - 9) * t, cy - 8 - rear * 0.5 + (hy - cy + 5 + rear * 0.5) * t, 9, 2.6, p.w + k * 1.3, 1.85)
    rig.limb(hx - 1, hy, hx + 9, hy + 6, 4, 2.3, "bone", z=2.2)
    rig.poly([(hx - 3, hy - 3), (hx - 3, hy - 9), (hx + 1, hy - 3)], "bone", z=2.3)
    rig.line([(hx + 3, hy + 6), (hx + 9, hy + 8)], "black")
    _eye(rig, hx + 2.4, hy, "red", 1.4)
    # jezdec
    rx, ry = cx - 2 - p.wind * 2 + p.hit * 4, cy - 17 - rear * 0.3 + p.down * 4
    flap = math.sin(p.w) * 2.5
    rig.poly([(rx - 1, ry - 6), (rx - 13 - flap - p.walk * 5, ry + 6 + flap), (rx - 9 - p.walk * 3, ry + 13), (rx - 1, ry + 9)], "shadow", z=2.0)
    rig.limb(rx + 1, ry + 8, rx + 6, ry + 17, 3.4, 2.4, "steel", z=3.3)
    rig.ellipse(rx + 7.5, ry + 19, 3, 1.8, "stone_dark", z=3.35)
    rig.poly([(rx - 5, ry - 5), (rx + 6, ry - 5), (rx + 5, ry + 9), (rx - 4, ry + 9)], "steel", z=2.6)
    rig.ellipse(rx - 2, ry - 4, 4.4, 3.4, "steel", z=3.6)
    rig.ellipse(rx + 2, ry - 11, 5, 5.4, "steel", z=2.8)
    rig.poly([(rx + 1, ry - 12.4), (rx + 7.4, ry - 11.6), (rx + 7, ry - 9.6), (rx + 1, ry - 10)], "stone_dark", z=2.9)
    rig.ellipse(rx + 4.6, ry - 11, 1.5, 0.8, "red", z=3, glow=True)
    _flame(rig, rx, ry - 15.5, 9, 2.4, p.w, 2.7, "red", False)
    a = -0.42 - p.wind * 0.35 + p.hit * 0.42
    gx, gy = rx + 6 + p.hit * 9 - p.wind * 6, ry + 4 - p.wind * 2
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(gx - ux * 14, gy - uy * 14, gx + ux * 22, gy + uy * 22, 1.3, 1.1, "wood", z=3.5)
    rig.poly([(gx + ux * 20 - uy * 2.6, gy + uy * 20 + ux * 2.6), (gx + ux * 31, gy + uy * 31), (gx + ux * 20 + uy * 2.6, gy + uy * 20 - ux * 2.6)], "steel", z=3.55)
    rig.poly([(gx + ux * 4 - uy * 4, gy + uy * 4 + ux * 4), (gx + ux * 8, gy + uy * 8), (gx + ux * 4 + uy * 4, gy + uy * 4 - ux * 4)], "gold", z=3.56)
    rig.limb(rx - 1, ry - 3, gx, gy, 3, 2.2, "steel", z=3.7)
    if p.smear:
        for k in range(3):
            rig.limb(gx + 2, gy - 4 + k * 4, gx + 32 * p.smear, gy - 1.5 + k * 1.6, 1.1, 0.3, "red", z=6, glow=True)


def tome(rig, p):
    """Věž – Kousavá kniha: létá mávajíc stránkami, vazba má zuby a z řádků srší runy."""
    flap = math.sin(p.w * (2 if p.walk else 1))
    cx, cy = 31 + p.hit * 6 - p.wind * 5, 33 + math.sin(p.w) * 2 + p.down * 20
    spread = 0.25 + 0.22 * flap + p.wind * 0.55 - p.hit * 0.1
    for side, z in ((-1, 0.6), (1, 0.8)):
        for layer, (mat, ln, off) in enumerate((("cloth_blue", 23, 0), ("paper", 21, 0.09), ("paper", 20, 0.24 + 0.1 * flap), ("paper", 18, 0.44 + 0.16 * flap))):
            a = (-spread - off) if side > 0 else (math.pi + spread + off)
            ux, uy = math.cos(a), math.sin(a)
            rig.poly([(cx, cy + 9), (cx + ux * ln, cy + 9 + uy * ln), (cx + ux * ln, cy - 14 + uy * ln * 0.8), (cx, cy - 12)], mat, z=z + layer * 0.1)
            if layer == 3:
                for row in range(5):
                    y = cy - 8 + row * 3.6
                    rig.line([(cx + ux * 4, y + uy * 4), (cx + ux * (13 - row % 2 * 4), y + uy * (13 - row % 2 * 4))], "rust")
    rig.limb(cx, cy - 13, cx, cy + 11, 2.4, 2.4, "gold", z=1.4)
    # oko a tlama uprostřed
    rig.ellipse(cx + 2, cy - 4, 6.6, 5.6 - p.wind, "bone", z=2)
    rig.ellipse(cx + 4, cy - 4, 3 + p.wind, 3.4 + p.wind * 0.6, "pink", z=2.1, glow=True)
    rig.ellipse(cx + 5, cy - 4, 1, 2.6, "stone_dark", z=2.2, flat=0.0)
    gape = 3 + p.wind * 4 + p.hit * 3 + flap
    rig.poly([(cx - 8, cy + 5), (cx + 11, cy + 5), (cx + 9, cy + 6 + gape), (cx - 6, cy + 6 + gape)], "red", z=2)
    _teeth(rig, [(cx - 6 + k * 3.8, cy + 4.6, 1) for k in range(5)], z=2.3, size=2)
    _teeth(rig, [(cx - 4 + k * 3.8, cy + 7 + gape, -1) for k in range(4)], z=2.3, size=1.8)
    tx = math.sin(p.w) * 3
    rig.limb(cx + 1, cy + 9 + gape * 0.5, cx + 3 + tx, cy + 17 + gape, 1.7, 1.2, "red", z=2.25)
    rig.poly([(cx + 1 + tx, cy + 16 + gape), (cx + 5 + tx, cy + 16 + gape), (cx + 3 + tx, cy + 21 + gape)], "red", z=2.26)
    n = 5 + int(p.wind * 5)
    for k in range(n):
        a = p.w + k / n * TAU
        rad = 25 - p.wind * 8 + p.smear * 6
        x, y = cx + math.cos(a) * rad, cy - 4 + math.sin(a) * rad * 0.62
        rig.poly([(x, y - 2.6), (x + 1.8, y), (x, y + 2.6), (x - 1.8, y)], "violet" if k % 2 else "pink", z=3 if math.sin(a) > 0 else 0.2, glow=True)
    if p.smear:
        rig.limb(cx + 12, cy, cx + 30, cy, 5 * p.smear, 0.8, "pink", z=6, glow=True)


def prism(rig, p):
    """Jádro – Hlídač jádra: roztříštěný krystal, kolem kterého krouží prstence a střepy."""
    fl = math.sin(p.w) * 2
    cx, cy = 32 + p.hit * 4 - p.wind * 3, 32 + fl + p.down * 14
    apart = p.wind * 5 + p.down * 8
    for ring, (r, tilt, turn, mat) in enumerate(((23, 0.32, p.w, "steel"), (19, 0.9, -p.w, "gold"))):
        for half in (0, 1):
            pts = []
            for i in range(13):
                a = math.pi * half + math.pi * i / 12
                x, y = math.cos(a) * (r + apart * 0.5), math.sin(a) * (r + apart * 0.5) * 0.3
                pts.append((cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)))
            for a, b in zip(pts, pts[1:]):
                rig.limb(*a, *b, 1.4, 1.4, mat, z=0.5 + ring * 0.05 if half else 3 + ring * 0.05)
        a = turn * (1 + ring)
        x, y = math.cos(a) * (r + apart * 0.5), math.sin(a) * (r + apart * 0.5) * 0.3
        rig.ellipse(cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt), 2.4, 2.4, "mint", z=3.2 if math.sin(a) > 0 else 0.6, glow=True)
    rig.poly([(cx, cy - 18 - apart), (cx + 9, cy - 5 - apart), (cx, cy - 2 - apart * 0.5), (cx - 9, cy - 5 - apart)], "teal", z=1.4, cells=5)
    rig.poly([(cx - 9 - apart * 0.8, cy - 3), (cx - 1 - apart * 0.5, cy), (cx - 1 - apart * 0.5, cy + 9), (cx - 7 - apart * 0.6, cy + 7)], "teal", z=1.5, cells=3)
    rig.poly([(cx + 9 + apart * 0.8, cy - 3), (cx + 1 + apart * 0.5, cy), (cx + 1 + apart * 0.5, cy + 9), (cx + 7 + apart * 0.6, cy + 7)], "teal", z=1.5, cells=3)
    rig.poly([(cx - 6, cy + 9 + apart * 0.6), (cx + 6, cy + 9 + apart * 0.6), (cx, cy + 22 + apart)], "teal", z=1.4, cells=4)
    r = 4.6 + math.sin(p.w) * 0.6 + p.wind * 2.6
    rig.ellipse(cx + 1, cy + 1, r + 1.6, r + 1.2, "stone_dark", z=1.8)
    rig.ellipse(cx + 2, cy + 1, r, r, "mint", z=2, glow=True)
    rig.ellipse(cx + 3.5, cy + 1, 1.2, r * 0.7, "stone_dark", z=2.1, flat=0.0)
    for k in range(6):
        a = p.w * 0.5 + k / 6 * TAU
        rad = 26 + apart - p.smear * 3
        x, y = cx + math.cos(a) * rad, cy + math.sin(a) * rad * 0.75
        s = 3 + k % 2
        rig.poly([(x, y - s), (x + s * 0.55, y), (x, y + s), (x - s * 0.55, y)], "teal", z=0.3 if math.sin(a) < 0 else 3.4)
    if p.wind > 0.5:
        for k in range(8):
            a = k / 8 * TAU + p.w
            rig.spark(cx + 2 + math.cos(a) * (13 - p.wind * 4), cy + 1 + math.sin(a) * (13 - p.wind * 4), "mint", 2)
    if p.smear:
        for d in (-0.32, 0, 0.32):
            rig.limb(cx + 9, cy + 1 + d * 5, cx + 9 + math.cos(d) * 24 * p.smear, cy + 1 + math.sin(d) * 24 * p.smear, 2.4, 0.5, "mint", z=6, glow=True)


def gear_strider(rig, p):
    """Brána překladače – Kráčející stroj: mosazný kotel na čtyřech pístech s kladivem na páře."""
    bob = math.sin(p.w * 2) * 1.2 * p.walk
    cx, cy = 28 + p.hit * 4 - p.wind * 4, 32 + bob - p.b * 0.8 + p.down * 14
    for x, phase, z in ((-10, 0.0, 0.2), (8, math.pi, 0.25), (-7, math.pi, 3), (12, 0.0, 3.1)):
        dx, up = _foot(p, phase, 5, 5)
        kx, ky = cx + x * 1.75, cy + 8 - up * 0.4
        fx, fy = 28 + x * 1.5 + dx, 56 - up
        rig.limb(cx + x, cy + 6, kx, ky, 2.6, 2.6, "steel", z=z)
        rig.limb(kx, ky, fx, fy, 1.8, 1.4, "steel", z=z + 0.01)
        rig.limb(kx, ky, (kx + fx) / 2, (ky + fy) / 2, 2.8, 2.5, "gold", z=z + 0.02)
        rig.ellipse(kx, ky, 2.6, 2.6, "gold", z=z + 0.03)
        rig.poly([(fx - 4, 59 - up), (fx - 2, 55 - up), (fx + 3, 55 - up), (fx + 5, 59 - up)], "stone_dark", z=z + 0.04)
    rig.rect(cx - 13, cy - 22, cx - 8, cy - 8, "stone_dark", z=0.8)
    rig.limb(cx - 14, cy - 22, cx - 7, cy - 22, 1.5, 1.5, "gold", z=0.85)
    for k in range(3):
        t = ((p.w / TAU) + k / 3) % 1.0
        rig.ellipse(cx - 11 - t * 8, cy - 25 - t * 9 * (1 + p.wind), 2 + t * 2.4, 1.8 + t * 2, "bone", z=0.7)
    rig.ellipse(cx, cy, 16, 13, "gold", z=1.5)
    rig.limb(cx - 14, cy + 1, cx + 15, cy + 1, 1.8, 1.8, "leather", z=1.7)
    for k in range(6):
        rig.dot(cx - 12 + k * 5, cy + 1, "yellow")
    rig.ellipse(cx + 8, cy - 5, 5.6, 5.4, "stone_dark", z=1.8)
    rig.ellipse(cx + 9, cy - 5, 3.6 + p.wind * 0.8, 3.5 + p.wind * 0.8, "amber" if not p.wind else "red", z=1.9, glow=True)
    rig.line([(cx + 9, cy - 9), (cx + 9, cy - 1)], "umber")
    rig.poly([(cx + 4, cy + 5), (cx + 13, cy + 4), (cx + 11, cy + 9), (cx + 5, cy + 9)], "fire", z=1.8)
    for k in range(3):
        rig.line([(cx + 6 + k * 2.4, cy + 4), (cx + 6 + k * 2.2, cy + 9)], "black")
    _gear(rig, cx - 6, cy - 4, 7.5, p.w * 0.5, "leather", 1.85, 8)
    _gear(rig, cx - 13, cy + 5, 4.6, -p.w * 0.8, "steel", 1.84, 7, "cyan")
    # parní kladivo
    a = -0.55 - p.wind * 1.5 + p.hit * 1.0
    sx, sy = cx + 5, cy - 11
    ex, ey = sx + 9 + p.hit * 3 - p.wind * 6, sy - 5 - p.wind * 4 + p.hit * 5
    hx, hy = ex + math.cos(a) * 13, ey + math.sin(a) * 13
    rig.limb(sx, sy, ex, ey, 3, 2.6, "steel", z=3.3)
    rig.ellipse(ex, ey, 3, 3, "gold", z=3.5)
    rig.limb(ex, ey, hx, hy, 1.9, 1.7, "steel", z=3.4)
    ux, uy = math.cos(a), math.sin(a)
    rig.poly([(hx + ux * s * 4 - uy * t * 8, hy + uy * s * 4 + ux * t * 8) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "steel", z=3.6)
    rig.poly([(hx + ux * s * 4.6 - uy * t * 9, hy + uy * s * 4.6 + ux * t * 9) for s, t in ((-1, 0.72), (1, 0.72), (1, 1), (-1, 1))], "gold", z=3.7)
    _arc(rig, ex - 2, ey, 23, -2.2, 0.5, 8, "amber", k=p.smear)
    if p.smear:
        _dust(rig, hx + 4, 56, 1.4, "amber", 7)


def gryphon(rig, p):
    """Město hlaviček – Střešní gryf: orlí hlava a křídla, lví tělo; v nápřahu roztáhne křídla."""
    fwd = p.hit * 8 - p.wind * 4
    cx, cy = 26 + fwd, 38 - p.b * 0.8 + p.down * 11 - p.wind * 2
    for x, foot, phase, z, mat in ((-10, -11, math.pi, 0.2, "fur_warm"), (10, 12, 0.0, 0.3, "gold"), (-7, -7, 0.0, 3.0, "fur_warm"), (12, 15, math.pi, 3.1, "gold")):
        _leg(rig, p, cx + x, cy + 3, 27 + foot + fwd * 0.6 + (p.wind * 4 if x > 0 else 0), phase, 4, 1.8, mat, z, bend=-2.5 if x < 0 else 1.5, reach=6, claws="cream")
    sway = math.sin(p.w) * 3
    rig.limb(cx - 13, cy - 2, cx - 21, cy - 5 + sway, 1.8, 1.4, "fur_warm", z=0.7)
    rig.limb(cx - 21, cy - 5 + sway, cx - 25, cy - 12 + sway * 1.4, 1.4, 1.1, "fur_warm", z=0.7)
    rig.ellipse(cx - 25.4, cy - 14 + sway * 1.4, 2.8, 3.4, "leather", z=0.75)
    rig.limb(cx - 9, cy - 1, cx + 8, cy - 3, 6.8, 8, "fur_warm", z=1.5)
    rig.blob([(cx + 10, cy - 5, 7), (cx + 13, cy - 10, 6), (cx + 9, cy + 1, 5)], "paper", z=1.9)
    lift = 0.15 + 0.2 * math.sin(p.w) * (1 + p.walk) + p.wind * 0.95 - p.hit * 0.55
    for side, z, shift in ((0, 0.9, 5), (1, 2.6, 0)):
        bx, by = cx + 3 + shift, cy - 7
        base = math.pi + 0.55 + lift * 0.9
        ex, ey = bx + math.cos(base) * 13, by + math.sin(base) * 13
        for k in range(8):
            a = base + 0.12 - k * 0.2 - lift * 0.1
            ln = 21 - k * 1.5
            qx, qy = bx + (ex - bx) * (1 - k * 0.12), by + (ey - by) * (1 - k * 0.12)
            rig.limb(qx, qy, qx + math.cos(a) * ln, qy + math.sin(a) * ln, 3.2, 1.3, "leather" if k % 2 else "fur_warm", z=z + k * 0.01)
            rig.limb(qx, qy, qx + math.cos(a) * ln * 0.5, qy + math.sin(a) * ln * 0.5, 2.8, 1.8, "paper", z=z + 0.09 + k * 0.001)
        rig.limb(bx, by, ex, ey, 3.2, 2.2, "gold", z=z + 0.12)
    hx, hy = cx + 18 + p.hit * 3, cy - 17 + p.wind * 2 + p.hit * 6
    rig.ellipse(hx, hy, 6.4, 5.8, "paper", z=2.7)
    for k in range(3):
        rig.poly([(hx - 3 - k * 2, hy - 4 + k * 3), (hx - 10 - k, hy - 7 + k * 4 - p.wind * 2), (hx - 4 - k, hy - 1 + k * 3)], "paper", z=2.65)
    jaw = p.wind * 3 + p.hit * 2
    rig.poly([(hx + 4, hy - 3), (hx + 12, hy - 1), (hx + 13.5, hy + 5), (hx + 10, hy + 2.4), (hx + 4, hy + 2)], "gold", z=2.9)
    rig.poly([(hx + 4, hy + 2.6), (hx + 10, hy + 3 + jaw), (hx + 4, hy + 4.4 + jaw * 0.6)], "gold", z=2.8)
    rig.limb(hx, hy - 3.6, hx + 6, hy - 2.8, 1.2, 0.9, "leather", z=3.05)
    _eye(rig, hx + 3, hy - 1, "amber", 1.3, z=2.95)
    for k in range(3):
        _arc(rig, cx + 14, cy - 6 + k * 5, 21 + k * 2, -0.9, 0.55, 3, "gold", z=6 + k * 0.1, k=p.smear)


def crate_golem(rig, p):
    """Sklady – Bednový obr: srovnané bedny a sudy drží provaz; mrskne sudem před sebe."""
    drop = p.down * 12 - p.b
    cx, cy = 29 + p.hit * 4 - p.wind * 4, 32 + drop
    loose = p.down * 7

    def crate(x, y, w, h, z, turn=0.0, mark=False):
        c, s = math.cos(turn), math.sin(turn)
        def q(a, b):
            return x + a * c - b * s, y + a * s + b * c
        rig.poly([q(-w, -h), q(w, -h), q(w, h), q(-w, h)], "leather", z=z)
        rig.poly([q(-w + 2, -h + 2), q(w - 2, -h + 2), q(w - 2, h - 2), q(-w + 2, h - 2)], "flesh", z=z + 0.01)
        rig.limb(*q(-w + 2, h - 2), *q(w - 2, -h + 2), 1.1, 1.1, "leather", z=z + 0.02)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rig.dot(*q(a * (w - 1.2), b * (h - 1.2)), "tan")
        if mark:
            rig.line([q(-w + 3, 0), q(w - 3, 0)], "cream")

    def barrel(x, y, r, z, turn):
        c, s = math.cos(turn), math.sin(turn)
        def q(a, b):
            return x + a * c - b * s, y + a * s + b * c
        rig.poly([q(-r * 0.7, -r), q(r * 0.7, -r), q(r, 0), q(r * 0.7, r), q(-r * 0.7, r), q(-r, 0)], "red", z=z)
        for b in (-0.55, 0.55):
            rig.limb(*q(-r * 0.85, b * r), *q(r * 0.85, b * r), 0.9, 0.9, "steel", z=z + 0.02)
    for x, phase, z in ((9, math.pi, 0.3), (-7, 0.0, 2)):
        dx, up = _foot(p, phase, 3.5, 3)
        crate(29 + x + dx, 54 - up, 5.6, 5.6, z, 0.06 * math.sin(p.w + phase) * p.walk)
        rig.limb(cx + x * 0.8, cy + 13, 29 + x + dx, 50 - up, 2, 2, "paper", z=z - 0.05)
    crate(cx - 1, cy + 5 + loose * 0.4, 14, 10, 1.2, 0.02 * math.sin(p.w), True)
    crate(cx - 5 - loose, cy - 9 - loose * 0.2, 8.6, 7, 1.1, -0.07 - p.down * 0.4)
    barrel(cx + 10 + loose, cy - 9, 6.4, 1.15, 0.12 + p.down)
    rig.limb(cx - 14, cy - 1, cx + 13, cy + 3, 1.1, 1.1, "paper", z=1.5)
    rig.limb(cx - 3, cy - 5, cx + 1, cy + 14, 1.1, 1.1, "paper", z=1.51)
    hx, hy = cx + 5 + p.hit * 2, cy - 21 - loose * 0.5 + p.wind
    crate(hx, hy, 7, 6, 2.2, 0.05 * math.sin(p.w) + p.hit * 0.12)
    rig.poly([(hx - 1, hy - 3), (hx + 7, hy - 3), (hx + 7, hy + 0.6), (hx - 1, hy + 0.6)], "stone_dark", z=2.4, flat=0.0)
    rig.ellipse(hx + 1.4, hy - 1.2, 1.3, 1.2, "amber", z=2.5, glow=True)
    rig.ellipse(hx + 5.4, hy - 1.2, 1.3, 1.2, "amber", z=2.5, glow=True)
    rig.poly([(hx - 7, hy - 6), (hx - 5, hy - 11 - math.sin(p.w)), (hx, hy - 7), (hx + 4, hy - 12 + math.sin(p.w)), (hx + 7, hy - 6)], "paper", z=2.1)
    for near, z in ((False, 0.6), (True, 3)):
        sx, sy = cx + (9 if not near else -9), cy - 1
        sw = math.sin(p.w + (0 if near else math.pi)) * 3 * p.walk
        ex, ey = sx + 5 + sw + p.hit * 6, sy + 8 - p.wind * (17 if near else 11)
        fx, fy = ex + 6 + sw + p.hit * 9 - p.wind * 5, ey + 7 - p.wind * 12 - p.hit * 5
        rig.limb(sx, sy, ex, ey, 2.6, 2.4, "paper", z=z)
        rig.limb(ex, ey, fx, fy, 2.4, 2.2, "paper", z=z)
        crate((sx + ex) / 2, (sy + ey) / 2, 3.8, 3.8, z + 0.1, 0.6)
        crate(fx, fy, 4.8, 4.8, z + 0.2, 0.3 + p.wind * 0.5)
        if near and p.hit < 0.5 and not p.down:
            barrel(fx + 5, fy - 6, 6.2, z + 0.1, p.wind * 1.2)
    if p.smear:
        barrel(cx + 32, cy - 2, 6, 6, 2.0)
        for k in range(4):
            rig.line([(cx + 12, cy - 7 + k * 4), (cx + 23, cy - 6 + k * 3)], "cream")


def forge_brute(rig, p):
    """Paměťová kovárna – Výheň: lávové tělo v železných plátech, místo ruky žhavé kladivo."""
    drop = p.down * 13 - p.b
    cx, cy = 28 + p.hit * 5 - p.wind * 4, 34 + drop
    for x, phase, z in ((8, math.pi, 0.4), (-6, 0.0, 2)):
        dx, up = _foot(p, phase, 4, 3)
        rig.limb(cx + x * 0.8, cy + 12, 29 + x + dx, 54 - up, 5, 4.4, "magma", z=z, cells=3)
        rig.poly([(23 + x + dx, 59.5 - up), (24 + x + dx, 52 - up), (33 + x + dx, 52 - up), (36 + x + dx, 59.5 - up)], "steel", z=z + 0.1)
    for k in range(5):
        _flame(rig, cx - 12 + k * 4.4, cy - 11 - (2 - abs(k - 2)) * 1.5, 11 + (k % 2) * 4 + p.wind * 6, 3.4, p.w + k * 1.7, 0.7)
    rig.limb(cx + 10, cy - 7, cx + 16 + p.hit * 3, cy + 4 - p.wind * 4, 4.4, 3.6, "magma", z=0.8, cells=3)
    rig.ellipse(cx + 17 + p.hit * 3, cy + 6 - p.wind * 4, 4.4, 4.2, "steel", z=0.9)
    rig.blob([(cx, cy, 13), (cx - 3, cy - 6, 11), (cx + 4, cy + 6, 10)], "magma", z=1, cells=10)
    rig.poly([(cx - 13, cy - 10), (cx + 4, cy - 15), (cx + 13, cy - 7), (cx + 11, cy - 1), (cx + 2, cy + 3), (cx - 12, cy - 1)], "steel", z=1.4)
    rig.ellipse(cx + 5, cy - 4, 4, 4, "stone_dark", z=1.5)
    r = 2.6 + math.sin(p.w) * 0.5 + p.wind
    rig.ellipse(cx + 5, cy - 4, r, r, "amber", z=1.6, glow=True)
    rig.poly([(cx - 11, cy + 8), (cx + 13, cy + 7), (cx + 10, cy + 17), (cx + 1, cy + 14), (cx - 8, cy + 17)], "leather", z=1.4)
    rig.limb(cx - 11, cy + 8, cx + 13, cy + 7, 1.5, 1.5, "gold", z=1.5)
    hx, hy = cx + 7, cy - 17 + p.wind * 2
    rig.ellipse(hx, hy, 6.4, 6, "magma", z=2, cells=3)
    rig.poly([(hx - 7, hy - 1), (hx - 5, hy - 8), (hx + 5, hy - 8), (hx + 8, hy - 1), (hx + 7, hy + 1), (hx - 6, hy + 1)], "steel", z=2.1)
    rig.poly([(hx + 5, hy - 6), (hx + 11, hy - 12), (hx + 8, hy - 3)], "bone", z=2.05)
    rig.poly([(hx - 5, hy - 6), (hx - 11, hy - 12), (hx - 7, hy - 2)], "bone", z=1.95)
    rig.ellipse(hx + 1.6, hy + 0.4, 1.5, 1.1, "gold", z=2.3, glow=True)
    rig.ellipse(hx + 6, hy + 0.4, 1.3, 1.1, "gold", z=2.3, glow=True)
    rig.limb(hx + 1, hy + 4, hx + 6, hy + 4, 0.9, 0.9, "amber", z=2.3, glow=True)
    a = -0.32 - p.wind * 1.93 + p.hit * 0.82
    gx, gy = cx + 3 + p.hit * 9 - p.wind * 11, cy + 9 - p.wind * 20 - p.hit * 6
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(gx - ux * 5, gy - uy * 5, gx + ux * 17, gy + uy * 17, 1.8, 1.8, "wood", z=3)
    mx, my = gx + ux * 19, gy + uy * 19
    rig.poly([(mx + ux * s * 5 - uy * t * 8, my + uy * s * 5 + ux * t * 8) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "steel", z=3.1)
    rig.poly([(mx + ux * s * 5.4 - uy * t * 9, my + uy * s * 5.4 + ux * t * 9) for s, t in ((-1, 0.55), (1, 0.55), (1, 1), (-1, 1))], "amber", z=3.15, glow=True)
    rig.limb(cx - 9, cy - 8, gx, gy, 5, 3.8, "magma", z=3.3, cells=3)
    rig.ellipse(cx - 9, cy - 9, 5.4, 4.8, "steel", z=3.4)
    rig.ellipse(gx, gy, 3.8, 3.6, "steel", z=3.45)
    _arc(rig, cx, cy - 2, 33, -2.0, 0.55, 9, "amber", k=p.smear)
    if p.smear:
        _dust(rig, cx + 32, 55, 1.5, "amber", 9)
    for k in range(3):
        t = ((p.w / TAU) + k / 3) % 1.0
        rig.spark(cx - 10 + k * 9 + math.sin(p.w + k) * 2, cy - 20 - t * 12, "amber", 1)


def headsman(rig, p):
    """Soud – Kat bez tváře: kápě, řetězy a dvoubřitá sekera větší než on sám."""
    drop = p.down * 13 - p.b
    cx, cy = 28 + p.hit * 6 - p.wind * 3, 36 + drop
    for x, phase, z in ((6, math.pi, 0.4), (-5, 0.0, 1.9)):
        dx, up = _foot(p, phase, 4.5, 3)
        rig.limb(cx + x, cy + 9, 29 + x + dx, 55 - up, 4.4, 3, "stone_dark", z=z)
        rig.ellipse(31 + x + dx, 57.8 - up, 5, 2.4, "leather", z=z + 0.1)
    flap = math.sin(p.w) * 2
    rig.poly([(cx - 7, cy - 12), (cx - 15 - flap, cy + 15), (cx - 8, cy + 12), (cx - 3 - flap * 0.6, cy + 18), (cx + 4, cy + 12)], "shadow", z=0.7)
    rig.limb(cx + 8, cy - 7, cx + 14 + p.hit * 4, cy + 1 - p.wind * 9, 4, 3.2, "flesh", z=0.9)
    rig.blob([(cx, cy - 4, 10.5), (cx - 1, cy + 4, 10), (cx + 5, cy - 6, 8)], "flesh", z=1)
    rig.poly([(cx - 9, cy + 1), (cx + 10, cy), (cx + 11, cy + 16), (cx + 5, cy + 13), (cx, cy + 18), (cx - 6, cy + 13), (cx - 10, cy + 15)], "red", z=1.4)
    rig.limb(cx - 9, cy + 2, cx + 10, cy + 1, 1.7, 1.7, "leather", z=1.5)
    rig.ellipse(cx + 5, cy + 1.6, 2.4, 2.2, "gold", z=1.6)
    for k in range(6):
        t = k / 5
        rig.ellipse(cx - 9 + t * 17, cy - 9 + math.sin(t * math.pi) * 9, 1.5, 1.2, "steel", z=1.55)
    hx, hy = cx + 5, cy - 17 + p.wind * 2
    rig.poly([(hx - 9, hy + 8), (hx - 8, hy - 2), (hx - 3, hy - 9), (hx - 8, hy - 14 - flap * 0.5), (hx + 3, hy - 10), (hx + 8, hy - 3), (hx + 8, hy + 5), (hx + 3, hy + 10)], "shadow", z=2)
    rig.poly([(hx, hy - 4), (hx + 7, hy - 3), (hx + 7, hy + 4), (hx + 2, hy + 6)], "stone_dark", z=2.1, flat=0.0)
    rig.ellipse(hx + 2.4, hy, 1.2, 1.1, "red", z=2.3, glow=True)
    rig.ellipse(hx + 5.8, hy, 1.1, 1.1, "red", z=2.3, glow=True)
    a = -0.62 - p.wind * 1.73 + p.hit * 0.97
    gx, gy = cx + 11 + p.hit * 5 - p.wind * 14, cy + 6 - p.wind * 14 - p.hit
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(gx - ux * 11, gy - uy * 11, gx + ux * 23, gy + uy * 23, 1.6, 1.5, "wood", z=3)
    mx, my = gx + ux * 18, gy + uy * 18
    for side in (-1, 1):
        def q(d, o):
            return mx + ux * d - uy * o * side, my + uy * d + ux * o * side
        rig.poly([q(-3, 1), q(-8, 9), q(-3, 12.5), q(3, 12.5), q(8, 9), q(3, 1)], "steel", z=3.1 if side > 0 else 2.98)
        rig.line([q(-6, 9), q(-2, 11), q(2, 11), q(6, 9)], "white")
    rig.ellipse(mx, my, 2.6, 2.6, "red", z=3.2, glow=True)
    rig.limb(cx - 7, cy - 8, gx, gy, 4.4, 3, "flesh", z=3.3)
    rig.ellipse(gx, gy, 3.2, 3, "leather", z=3.4)
    rig.limb(cx + 14 + p.hit * 4, cy + 1 - p.wind * 9, gx + ux * 6, gy + uy * 6, 3, 2.4, "flesh", z=2.9)
    _arc(rig, cx + 2, cy - 1, 34, -2.3, 0.6, 11, "red", k=p.smear)
    if p.smear:
        _dust(rig, cx + 32, 56, 1.3, "white", 7)


def saw_hound(rig, p):
    """Dílna – Pilový pes: plechový honič, kterému se místo čelistí točí cirkulárka."""
    fwd = p.hit * 11 - p.wind * 6
    cx, cy = 25 + fwd, 40 + p.wind * 4 - p.b * 0.7 + p.down * 11
    for x, foot, phase, z in ((-10, -11, math.pi, 0.2), (9, 10, 0.0, 0.3), (-7, -7, 0.0, 3.0), (12, 14, math.pi, 3.1)):
        dx, up = _foot(p, phase, 7, 4)
        fx, fy = 26 + foot + fwd * 0.6 + dx, 57.5 - up
        kx, ky = (cx + x + fx) / 2 + (-4 if x < 0 else 3), (cy + fy) / 2 + 1
        rig.limb(cx + x, cy + 2, kx, ky, 3.4, 2.2, "steel", z=z)
        rig.ellipse(kx, ky, 2.3, 2.3, "gold", z=z + 0.03)
        rig.limb(kx, ky, fx, fy, 1.7, 1.3, "steel", z=z + 0.01)
        rig.poly([(fx - 2.4, 59.4 - up), (fx - 1.6, 56 - up), (fx + 2.4, 56 - up), (fx + 4.4, 59.4 - up)], "leather", z=z + 0.04)
    wag = math.sin(p.w * 2) * 3
    prev = (cx - 13, cy - 3)
    for k in range(4):
        q = (cx - 16 - k * 3, cy - 6 - k * 3 + wag * k * 0.3)
        rig.limb(*prev, *q, 1.4, 1.2, "stone_dark", z=0.7)
        rig.ellipse(*q, 1.7, 1.7, "gold", z=0.72)
        prev = q
    rig.ellipse(prev[0], prev[1], 1.8, 1.8, "red", z=0.8, glow=True)
    rig.limb(cx - 10, cy - 1, cx + 9, cy - 2, 6.4, 7.6, "steel", z=1.5)
    rig.poly([(cx - 8, cy - 8), (cx + 9, cy - 10), (cx + 13, cy - 3), (cx + 8, cy + 1), (cx - 8, cy)], "red", z=1.6)
    for k in range(4):
        rig.dot(cx - 6 + k * 4.4, cy - 6, "cream")
    _gear(rig, cx - 5, cy + 1, 5, p.w, "gold", 1.8, 8, "cyan")
    for k in range(3):
        rig.limb(cx - 6 + k * 5, cy - 8, cx - 8 + k * 5, cy - 14 - k, 1.5, 1.2, "stone_dark", z=1.4)
        if p.wind or p.walk:
            rig.spark(cx - 9 + k * 5 - math.sin(p.w + k), cy - 17 - k, "amber", 1)
    hx, hy = cx + 18, cy - 9 + p.wind * 2
    rig.limb(cx + 8, cy - 4, hx - 1, hy, 5.4, 4.4, "stone_dark", z=1.9)
    rig.poly([(hx - 6, hy - 5), (hx - 8, hy - 13), (hx - 1, hy - 6)], "steel", z=2)
    rig.poly([(hx - 7, hy - 4), (hx + 3, hy - 7), (hx + 11, hy - 3), (hx + 11, hy + 1), (hx + 2, hy + 4), (hx - 6, hy + 3)], "steel", z=2.6)
    rig.poly([(hx - 1, hy - 6), (hx + 1, hy - 13), (hx + 4, hy - 5)], "red", z=2.7)
    _eye(rig, hx + 3, hy - 2, "cyan" if not p.wind else "red", 1.4)
    sx, sy, r = hx + 11 + p.hit * 2, hy + 5, 8.6 + p.wind
    pts = []
    spin = p.w * 3 + p.wind * 2
    for i in range(24):
        a = spin + i / 24 * TAU
        rr = r if i % 2 == 0 else r * 0.76
        pts.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr))
    rig.poly(pts, "bone", z=2.4)
    rig.ellipse(sx, sy, r * 0.42, r * 0.42, "stone_dark", z=2.45)
    rig.ellipse(sx, sy, 1.5, 1.5, "amber", z=2.5, glow=True)
    rig.limb(hx + 2, hy + 3, sx, sy, 1.8, 1.5, "gold", z=2.8)
    if p.wind or p.smear:
        for k in range(10):
            a = 0.4 + k * 0.33
            d = r + 3 + (k * 5 % 9)
            rig.spark(sx - math.cos(a) * d * 0.7, sy + math.sin(a) * d * 0.8, "amber", 1 + k % 2)
    _arc(rig, sx - 4, sy - 2, 18, -1.5, 1.1, 6, "amber", k=p.smear)


def jar_brain(rig, p):
    """Akademie – Mozek ve sklenici: nepovedený pokus kráčí na drátěných nohách a metá blesky."""
    bob = math.sin(p.w * 2) * 1.3 * p.walk
    cx, cy = 30 + p.hit * 3 - p.wind * 3, 28 + bob - p.b + p.down * 17
    for k, x in enumerate((-15, -8, 8, 16)):
        for far in (1, 0):
            dx, up = _foot(p, k * 1.9 + far * math.pi, 4, 5)
            z = 0.2 if far else 3
            bx = cx + x * 0.55 + far * 3
            kx, ky = cx + x * 1.35 + far * 3 + dx * 0.4, cy + 5 - up * 0.6 - far * 2
            fx, fy = 30 + x * 1.5 + far * 3 + dx, 58.6 - up
            rig.limb(bx, cy + 14, kx, ky, 1.6, 1.4, "steel" if not far else "stone_dark", z=z)
            rig.ellipse(kx, ky, 1.9, 1.9, "gold", z=z + 0.02)
            rig.limb(kx, ky, fx, fy, 1.4, 0.6, "steel" if not far else "stone_dark", z=z + 0.01)
    rig.poly([(cx - 13, cy + 10), (cx + 13, cy + 10), (cx + 10, cy + 18), (cx - 10, cy + 18)], "gold", z=1)
    for k in range(4):
        rig.ellipse(cx - 7.5 + k * 5, cy + 14, 1.4, 1.4, ("red", "lime", "amber", "cyan")[(k + int(p.w * 1.3)) % 4], z=1.2, glow=True)
    rig.poly([(cx - 12, cy + 10), (cx - 13, cy - 7), (cx - 7, cy - 15), (cx + 7, cy - 15), (cx + 13, cy - 7), (cx + 12, cy + 10)], "slime_blue", z=1.1)
    pulse = math.sin(p.w) * 0.6 + p.wind * 1.4
    rig.blob([(cx - 4, cy - 4, 6.4 + pulse * 0.5), (cx + 4, cy - 5, 6.4 + pulse * 0.5), (cx, cy - 8, 5.4), (cx - 5, cy + 1, 4.6), (cx + 5, cy, 5)], "purple", z=1.3)
    for pts in (((-8, -5), (-4, -7), (-3, -3), (1, -4)), ((0, -11), (1, -7), (5, -8), (8, -5)), ((-6, 1), (-2, -1), (2, 2), (6, 0))):
        rig.line([(cx + x, cy + y) for x, y in pts], "plum")
    rig.limb(cx, cy + 3, cx + math.sin(p.w) * 1.5, cy + 10, 1.7, 1, "purple", z=1.29)
    _eye(rig, cx + 7, cy + 2, "yellow" if False else "gold", 2, z=1.5)
    _eye(rig, cx + 1, cy + 4, "gold", 1.4, z=1.5)
    for k in range(4):
        t = ((p.w / TAU) + k / 4) % 1.0
        rig.dot(cx - 9 + k * 6, cy + 8 - t * 18, "ice")
    rig.line([(cx - 9, cy + 5), (cx - 10, cy - 6), (cx - 6, cy - 11)], "white")
    rig.limb(cx - 9, cy - 16, cx + 9, cy - 16, 2, 2, "gold", z=1.6)
    for side in (-1, 1):
        x = cx + side * 6
        rig.limb(x, cy - 17, x + side * 2, cy - 24, 1.2, 0.8, "steel", z=1.5)
        rig.ellipse(x + side * 2, cy - 25, 2.2, 2.2, "cyan", z=1.7, glow=True)
    if p.wind > 0.2 or math.sin(p.w) > 0.8:
        pts = [(cx - 8 + k * 4, cy - 25 + (3 if k % 2 else -3) * (1 if int(p.w * 2) % 2 else -1)) for k in range(5)]
        for a, b in zip(pts, pts[1:]):
            rig.limb(*a, *b, 0.8, 0.8, "cyan", z=1.8, glow=True)
    if p.smear:
        pts = [(cx + 8, cy - 25), (cx + 15, cy - 14), (cx + 18, cy - 17), (cx + 25, cy - 4), (cx + 28, cy - 7), (cx + 34, cy + 6)]
        for a, b in zip(pts, pts[1:]):
            rig.limb(*a, *b, 1.8 * p.smear, 1.4 * p.smear, "cyan", z=6, glow=True)


def triwyrm(rig, p):
    """Koncilní síň – Trojhlavá saň: každá hlava kývá jinak, při útoku chrlí oheň všechny najednou."""
    drop = p.down * 13 - p.b
    cx, cy = 24 + p.hit * 4 - p.wind * 3, 42 + drop
    prev = (cx - 10, cy + 4)
    for k in range(6):
        q = (cx - 13 - k * 3.6, cy + 9 + math.sin(p.w + k * 0.7) * 2 - max(0, k - 2) * 2.4)
        rig.limb(*prev, *q, 5.4 - k * 0.8, 4.8 - k * 0.8, "red", z=0.6 - k * 0.01)
        prev = q
    rig.poly([(prev[0] + 2, prev[1] + 1), (prev[0] - 6, prev[1] - 1), (prev[0] - 1, prev[1] - 7)], "gold", z=0.5)
    lift = 0.25 + 0.16 * math.sin(p.w) * (1 + p.walk) + p.wind * 0.5
    for z, shift in ((0.4, 4), (2.2, -2)):
        bx, by = cx - 2 + shift, cy - 8
        tips = []
        for k in range(4):
            a = math.pi + 0.95 + lift - k * 0.42
            tips.append((bx + math.cos(a) * (25 - k * 2), by + math.sin(a) * (25 - k * 2)))
        web = [(bx, by)]
        for a, b in zip(tips, tips[1:]):
            web += [a, ((a[0] + b[0]) / 2 * 0.86 + bx * 0.14, (a[1] + b[1]) / 2 * 0.86 + by * 0.14)]
        rig.poly(web + [tips[-1], (bx - 2, by + 7)], "purple", z=z)
        for t in tips:
            rig.limb(bx, by, *t, 1.6, 0.6, "red", z=z + 0.02)
    for x, phase, z in ((9, math.pi, 0.5), (-5, 0.0, 2.6)):
        dx, up = _foot(p, phase, 4.5, 3)
        rig.limb(cx + x, cy + 4, cx + x + 3, cy + 11, 5.6, 4, "red", z=z)
        rig.limb(cx + x + 3, cy + 11, 27 + x + dx, 57 - up, 3.8, 2.6, "red", z=z + 0.01)
        for k in range(3):
            rig.limb(28 + x + dx + k * 2, 58 - up, 30.5 + x + dx + k * 2.2, 59.4 - up, 1.1, 0.4, "bone", z=z + 0.03)
    rig.blob([(cx - 4, cy + 1, 10.5), (cx + 5, cy - 1, 10)], "red", z=1.5)
    rig.blob([(cx + 7, cy + 3, 7.4), (cx + 1, cy + 7, 6)], "gold", z=1.6)
    for k in range(3):
        rig.line([(cx + 1, cy + 1 + k * 3.4), (cx + 13, cy + k * 3.4)], "bark")
    for k in range(4):
        x = cx - 12 + k * 4.4
        rig.poly([(x - 2, cy - 6 - k * 0.6), (x - 1.6, cy - 12 - k), (x + 2.4, cy - 7 - k * 0.6)], "gold", z=1.45)

    def neck(base, head, z, phase, r):
        sx, sy = base
        hx, hy = head
        hx += math.sin(p.w + phase) * 1.8 - p.wind * 6 + p.hit * 8
        hy += math.cos(p.w + phase) * 1.8 - p.wind * 3 + p.hit * 3 + p.down * 8
        mx, my = (sx + hx) / 2 - 4 - p.wind * 2 + p.hit * 3, (sy + hy) / 2 - 1
        rig.limb(sx, sy, mx, my, r + 1, r * 0.8, "red", z=z)
        rig.limb(mx, my, hx - 1, hy + 1, r * 0.8, r * 0.7, "red", z=z + 0.01)
        rig.limb(sx + 2, sy + 1, mx + 2, my + 1, r * 0.5, r * 0.4, "gold", z=z + 0.02)
        jaw = 1.4 + p.wind * 2 + p.hit * 3.4
        rig.poly([(hx - 3, hy - 3), (hx - 10, hy - 8), (hx - 1, hy - 5)], "bone", z=z + 0.03)
        rig.limb(hx + 1, hy + 2.6, hx + 9, hy + 2.6 + jaw, 2.2, 1.2, "red", z=z + 0.04)
        rig.ellipse(hx, hy, 5, 4.4, "red", z=z + 0.06)
        rig.limb(hx + 2, hy, hx + 10.5, hy + 0.6, 3, 1.9, "red", z=z + 0.07)
        _teeth(rig, [(hx + 6, hy + 2.4, 1), (hx + 9.4, hy + 2.2, 1)], z=z + 0.065, size=1.3)
        _eye(rig, hx + 2, hy - 1.2, "gold", 1.1, z=z + 0.1)
        if p.wind > 0.5:
            rig.ellipse(hx + 11, hy + 2.6, 1.6 + p.wind, 1.6 + p.wind, "amber", z=z + 0.12, glow=True)
        if p.smear:
            ln = 10 * p.smear
            rig.poly([(hx + 9, hy + 2), (hx + 12 + ln, hy - 3), (hx + 15 + ln, hy + 3), (hx + 11 + ln, hy + 8), (hx + 9, hy + 4)], "fire", z=z + 3)
            rig.poly([(hx + 9, hy + 2.6), (hx + 8 + ln, hy + 1), (hx + 10 + ln, hy + 3), (hx + 8 + ln, hy + 5)], "gold", z=z + 3.1, glow=True)
    neck((cx + 5, cy - 6), (cx + 6, cy - 27), 1.2, 2.1, 4)
    neck((cx + 10, cy - 1), (cx + 23, cy - 5), 3, 4.2, 4)
    neck((cx + 8, cy - 5), (cx + 19, cy - 19), 2, 0.0, 4.4)


# druh: (kresba, velikost rámečku, barva rozpadu, měřítko v rámečku, nápřah ve hře v sekundách)
NATIVES = {
    "mole": (mole, 64, "amber", 1.0, 0.5), "stag": (stag, 80, "lime", 0.94, 0.55), "ram": (ram, 80, "cyan", 0.94, 0.7),
    "rat_king": (rat_king, 72, "gold", 0.94, 0.4), "croc": (croc, 80, "lime", 0.92, 0.6), "angler": (angler, 80, "cyan", 0.92, 0.6),
    "dark_rider": (dark_rider, 96, "red", 0.86, 0.65), "tome": (tome, 80, "pink", 0.92, 0.5), "prism": (prism, 80, "mint", 0.9, 0.7),
    "gear_strider": (gear_strider, 88, "amber", 0.92, 0.7), "gryphon": (gryphon, 96, "amber", 0.88, 0.5),
    "crate_golem": (crate_golem, 88, "amber", 0.9, 0.75), "forge_brute": (forge_brute, 96, "amber", 0.9, 0.75),
    "headsman": (headsman, 96, "red", 0.88, 0.8), "saw_hound": (saw_hound, 80, "amber", 0.94, 0.45),
    "jar_brain": (jar_brain, 88, "cyan", 0.94, 0.65), "triwyrm": (triwyrm, 104, "amber", 0.8, 0.8),
}


def build(name: str):
    draw, size, ember, scale, windup = NATIVES[name]
    fps = {"idle": 7.0, "move": 11.0, "attack": round(STRIKE / windup, 2), "hit": 12.0, "death": 11.0}
    return rows(draw, size, ember, scale), size, fps

"""Další druhy do divočiny (D-279), aby jich ve hře bylo přes sto. Kreslí se jako natives.py: 64 × 64, země y = 60,
hlavou doprava, 8 snímků na pohyb, úder ve snímku STRIKE. Společné jsou jen kostry (čtyřnohé tělo, postava, křídla),
hlavu, zbraň a siluetu má každý druh vlastní.
"""
from __future__ import annotations

import math

from beasts import GROUND, _eye, _foot, _leg, _teeth
from natives import STRIKE, _arc, _dust, _flame, rows
from sculpt import TAU


# --------------------------------------------------------------------- kostry

def _quad(rig, p, mat, by=40, half=11, back=7.5, front=8.0, leg=3.4, paw=1.6, foot="", claws="", lunge=8, reach=6.0):
    """Čtyři nohy a trup. Vrací střed těla."""
    fwd = p.hit * lunge - p.wind * 4
    cx, cy = 28 + fwd, by - p.b * 0.8 + p.wind * 2 + p.down * (56 - by - back * 0.4)
    for x, phase, z in ((-half, math.pi, 0.2), (half, 0.0, 0.3), (-half + 3, 0.0, 3.0), (half + 3, math.pi, 3.1)):
        _leg(rig, p, cx + x, cy + 2, 28 + x * 1.1 + fwd * 0.6, phase, leg, paw, mat, z, bend=-2 if x < 0 else 1.4, reach=reach, foot=foot, claws=claws)
    rig.limb(cx - half, cy, cx + half, cy - 1, back, front, mat, z=1.5)
    return cx, cy


def _body(rig, p, coat, skin, by=38, wide=8.0, tall=9.0, legs="leather", foot="leather", lunge=9, stride=6.0):
    """Postava na dvou nohách. Vrací střed trupu; paže a hlavu si kreslí druh sám."""
    lean = p.hit * lunge - p.wind * 4
    cx, cy = 27 + lean, by - p.b + p.down * (52 - by) + p.wind
    for x, phase, z in ((4, math.pi, 0.4), (-3, 0.0, 0.8)):
        _leg(rig, p, cx + x, cy + tall * 0.7, 28 + x * 1.3 + lean * 0.5, phase, wide * 0.42, wide * 0.27, legs, z, bend=1.6, reach=stride, foot=foot)
    rig.blob([(cx - 1, cy + tall * 0.35, wide), (cx + 1, cy - tall * 0.35, wide * 1.08)], coat, z=1.5)
    return cx, cy


def _arm(rig, p, x, y, r, mat, hand, z=3.0, swing=1.0, rest=(8, 9)):
    """Paže: při nápřahu nad hlavu, při úderu dopředu. Vrací ruku a úhel zbraně."""
    hx = x + rest[0] - p.wind * 13 * swing + p.hit * 8 + math.sin(p.w) * 2 * p.walk
    hy = y + rest[1] - p.wind * 19 * swing + p.hit * 1.5
    ex, ey = (x + hx) / 2 + 2 + p.wind * 3, (y + hy) / 2 + 2 - p.wind * 3
    rig.limb(x, y, ex, ey, r, r * 0.85, mat, z=z)
    rig.limb(ex, ey, hx, hy, r * 0.85, r * 0.7, mat, z=z + 0.01)
    rig.ellipse(hx, hy, r * 0.95, r * 0.9, hand, z=z + 0.3)
    return hx, hy, -0.9 - p.wind * 1.5 + p.hit * 1.0


def _wing(rig, x, y, span, mat, p, z, side=1, feathers=4, deg=1.0, speed=1.0):
    """Mávající křídlo z per; `side` 1 bližší, −1 vzdálenější."""
    a = -0.75 + math.sin(p.w * speed) * 0.62 * deg - p.wind * 0.55 + p.hit * 0.6 + (0.12 if side < 0 else 0)
    tipx, tipy = x - math.cos(a) * span, y + math.sin(a) * span
    pts = [(x + 3, y - 1), (tipx, tipy)]
    for k in range(feathers):
        t = (k + 1) / (feathers + 1)
        bx, by = tipx + (x - tipx) * t, tipy + (y - tipy) * t
        pts += [(bx - span * 0.10, by + span * (0.32 + 0.12 * t)), (bx + span * 0.05, by + span * 0.20)]
    rig.poly(pts + [(x + 3, y + span * 0.22)], mat, z=z)
    rig.limb(x + 2, y, tipx, tipy, 1.8, 0.7, mat, z=z + 0.02)


def _web(rig, x, y, span, mat, p, z, speed=1.0):
    """Blanité křídlo jako u draka a upíra."""
    a = -0.95 + math.sin(p.w * speed) * 0.45 - p.wind * 0.4 + p.hit * 0.5
    tx, ty = x - math.cos(a) * span, y + math.sin(a) * span
    rig.poly([(x + 2, y), (tx, ty), (tx - span * 0.1, ty + span * 0.5), (tx + span * 0.25, ty + span * 0.42),
              (tx + span * 0.38, ty + span * 0.8), (x - span * 0.16, y + span * 0.32), (x + 1, y + span * 0.4)], mat, z=z)
    rig.limb(x, y, tx, ty, 1.7, 0.8, mat, z=z + 0.01)


def _trail(rig, points, r0, r1, mat, z):
    """Souvislé hadí tělo přes body, zužuje se od r0 k r1."""
    n = len(points) - 1
    for k, (a, b) in enumerate(zip(points, points[1:])):
        rig.limb(*a, *b, r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n, mat, z=z + k * 0.004)


def _fins(rig, x, y, h, w, mat, z, lean=0.0):
    rig.poly([(x - w, y), (x - w * 0.6 + lean, y - h), (x + w * 0.3, y - h * 0.55), (x + w, y)], mat, z=z)


# ===================================================================== louky

def hedgehog(rig, p):
    """Ježek ostnáč: koule bodlin, při nápřahu se naježí."""
    cx, cy = 28 + p.hit * 9 - p.wind * 4, 46 - p.b + p.down * 7
    for x, ph in ((-7, 0.0), (6, math.pi)):
        dx, up = _foot(p, ph, 3, 2)
        rig.ellipse(cx + x + dx, 58.4 - up, 3.6, 1.7, "flesh", z=0.5)
    for ring, r in ((0, 19), (1, 15.5)):
        for k in range(11):
            a = math.pi * (1.02 + k * 0.083) + ring * 0.12
            ln = r + p.wind * 5 + math.sin(p.w + k) * 0.5
            rig.limb(cx - 3 + math.cos(a) * 9, cy + 3 + math.sin(a) * 8, cx - 3 + math.cos(a) * ln, cy + 4 + math.sin(a) * ln, 1.9, 0.4, "bone" if (k + ring) % 3 == 0 else "leather", z=1 + ring * 0.3)
    rig.ellipse(cx - 2, cy + 3, 13.5, 10.5, "leather", z=1.6)
    rig.ellipse(cx + 5, cy + 7, 8, 5, "paper", z=1.7)
    rig.limb(cx + 9, cy + 4, cx + 19, cy + 7, 6, 2.2, "paper", z=2)
    rig.ellipse(cx + 21, cy + 6.4, 2, 1.8, "stone_dark", z=2.2)
    rig.ellipse(cx + 7, cy - 1, 2.8, 2.8, "flesh", z=2.1)
    _eye(rig, cx + 13, cy + 3, "red", 1.2)


def hare(rig, p):
    """Bojový zajíc: dlouhé uši, silné zadní nohy a mrkev jako kopí."""
    hop = max(0.0, math.sin(p.w)) * 7 * p.walk
    cx, cy = 26 + p.hit * 9 - p.wind * 4, 43 - hop - p.b + p.down * 9
    rig.ellipse(cx - 12, cy + 5, 4, 3.8, "bone", z=0.6)
    for x, z in ((3, 0.4), (-2, 2.4)):
        rig.ellipse(cx - 5 + x, cy + 7, 7, 6, "fur_warm", z=z)
        rig.limb(cx - 6 + x, cy + 11, cx + 5 + x, min(58, cy + 15), 2.4, 1.8, "fur_warm", z=z + 0.02)
    rig.blob([(cx - 3, cy + 3, 9), (cx + 3, cy - 4, 7.5)], "fur_warm", z=1.5)
    rig.ellipse(cx + 5, cy + 1, 4.5, 7, "paper", z=1.6)
    hx, hy = cx + 8, cy - 14 + p.wind * 2
    for k, z in ((0, 1.9), (1, 2.3)):
        tilt = -5 + k * 4 + math.sin(p.w + k) * 1.2 - p.hit * 6
        rig.limb(hx - 2 + k * 2, hy - 4, hx - 1 + tilt, hy - 20 + p.down * 9, 2.4, 1.9, "fur_warm", z=z)
        rig.limb(hx - 2 + k * 2, hy - 7, hx - 1 + tilt, hy - 18 + p.down * 9, 1, 0.8, "flesh", z=z + 0.02)
    rig.ellipse(hx, hy, 7, 6, "fur_warm", z=2.4)
    rig.ellipse(hx + 5, hy + 2, 3.6, 2.8, "paper", z=2.5)
    rig.rect(hx + 5, hy + 4, hx + 7.4, hy + 7, "bone", z=2.55)
    rig.ellipse(hx + 8, hy + 0.8, 1.2, 1, "red", z=2.6)
    _eye(rig, hx + 2, hy - 1, "red", 1.2)
    x, y, a = _arm(rig, p, cx + 2, cy - 5, 2.8, "fur_warm", "paper", swing=0.6)
    a = 0.05 - p.wind * 0.5
    rig.poly([(x - 8, y + 2), (x - 6, y - 3), (x + 22 * math.cos(a), y + 22 * math.sin(a) - 1)], "magma", z=3.1)
    for k in (-1, 0, 1):
        rig.limb(x - 7, y, x - 13, y + k * 3 - 1, 1.2, 0.5, "moss", z=3.05)
    if p.smear:
        _dust(rig, x + 23, y, 0.9, "white")


def rooster(rig, p):
    """Bojový kohout: rudý hřeben, srpovitý ocas a ostruhy."""
    cx, cy = 27 + p.hit * 10 - p.wind * 3, 40 - p.b - p.hit * 3 + p.down * 12
    for x, ph, z in ((3, math.pi, 0.5), (-2, 0.0, 2.6)):
        dx, up = _foot(p, ph, 4.5, 4)
        fx, fy = 28 + x + dx + p.hit * 12, 58 - up - p.hit * 9 * (x < 0)
        rig.limb(cx + x, cy + 8, fx, fy, 1.6, 1.1, "gold", z=z)
        for k in (-1, 0, 1):
            rig.limb(fx, fy, fx + 4 - abs(k), fy + k * 1.2 + 0.6, 0.9, 0.4, "gold", z=z + 0.02)
        rig.limb(fx, fy - 4, fx - 4, fy - 5, 1, 0.4, "bone", z=z + 0.03)
    for k, mat in enumerate(("teal", "red", "teal", "cloth_blue", "red")):
        a = 2.5 + k * 0.28 + math.sin(p.w + k * 0.4) * 0.07
        mx, my = cx - 9 + math.cos(a) * 13, cy - 3 - math.sin(a) * 15
        rig.limb(cx - 7, cy, mx, my, 2.8, 2.6, mat, z=0.8 + k * 0.03)
        rig.limb(mx, my, mx - 5, my + 9 + k, 2.6, 0.7, mat, z=0.81 + k * 0.03)
    rig.blob([(cx - 3, cy + 2, 9.5), (cx + 5, cy, 8.5)], "red", z=1.5)
    _wing(rig, cx + 2, cy - 1, 13, "fur_warm", p, 2.2, deg=0.4 + p.wind)
    hx, hy = cx + 12, cy - 15 + p.wind * 2 + p.hit * 5
    rig.poly([(cx - 1, cy - 4), (hx - 4, hy), (hx + 4, hy + 2), (cx + 13, cy + 3)], "gold", z=1.8)
    rig.ellipse(hx, hy, 5.4, 5, "gold", z=2.3)
    for k in range(4):
        rig.ellipse(hx - 5 + k * 3, hy - 6 - (k % 2) * 1.6, 2.2, 3.2, "red", z=2.2)
    rig.poly([(hx + 4, hy - 2), (hx + 12, hy + 1 + p.hit), (hx + 4, hy + 3)], "bone", z=2.5)
    rig.ellipse(hx + 5, hy + 6, 1.9, 3.2, "red", z=2.4)
    _eye(rig, hx + 1.4, hy - 1, "amber", 1.1)
    _arc(rig, cx + 6, cy + 5, 21, -0.7, 0.9, 5, "gold", k=p.smear)


def goose(rig, p):
    """Rozzuřená husa: dlouhý krk vystřelí dopředu a syčí."""
    cx, cy = 24 + p.hit * 6 - p.wind * 3, 44 - p.b + p.down * 8
    for x, ph in ((-2, 0.0), (4, math.pi)):
        dx, up = _foot(p, ph, 3.6, 3)
        rig.limb(cx + x, cy + 7, 24 + x + dx, 57 - up, 1.5, 1.2, "gold", z=0.6)
        rig.poly([(23 + x + dx, 57 - up), (31 + x + dx, 59.4 - up), (22 + x + dx, 59.4 - up)], "gold", z=0.7)
    rig.poly([(cx - 9, cy - 3), (cx - 21, cy - 8 + math.sin(p.w) * 2), (cx - 17, cy + 1), (cx - 8, cy + 5)], "bone", z=1.2)
    rig.blob([(cx - 4, cy, 10.5), (cx + 5, cy + 1, 8.5)], "bone", z=1.5)
    for far in (1, 0):
        _wing(rig, cx + 2 - far * 2, cy - 5, 11 + p.wind * 9, "bone", p, 1.1 if far else 2.4, deg=0.25 + p.wind * 0.9, side=-1 if far else 1)
    hx = cx + 14 - p.wind * 9 + p.hit * 13
    hy = cy - 24 + p.wind * 2 + p.hit * 18 + math.sin(p.w) * 1.2
    mx, my = cx + 13 + p.hit * 2 - p.wind * 3, cy - 10 + p.hit * 3
    _trail(rig, [(cx + 7, cy - 2), (mx, my), (hx, hy)], 4.6, 3, "bone", 1.8)
    rig.ellipse(hx + 1, hy, 4.8, 4, "bone", z=2.6)
    gape = 0.8 + p.wind * 1.6 + p.hit * 2.6
    rig.poly([(hx + 4, hy - 2), (hx + 13, hy - gape * 0.4), (hx + 4, hy + 1)], "magma", z=2.7)
    rig.poly([(hx + 4, hy + 0.6), (hx + 11.5, hy + gape * 1.6), (hx + 3, hy + 3)], "magma", z=2.65)
    _eye(rig, hx + 2, hy - 1.4, "red", 1)
    if p.smear:
        for k in (-1, 0, 1):
            rig.line([(hx + 15, hy + k * 3 + 1), (hx + 20, hy + k * 5 + 1)], "white")


def scarecrow(rig, p):
    """Strašák: dýňová hlava, slaměné ruce a srp; poskakuje na kůlu."""
    hop = abs(math.sin(p.w)) * 5 * p.walk
    cx, cy = 28 + p.hit * 7 - p.wind * 4, 36 - hop - p.b * 0.6 + p.down * 13
    rig.limb(cx, cy + 6, cx - 1, 59 - hop, 1.8, 1.4, "wood", z=0.6)
    rig.limb(cx - 17, cy - 5 + math.sin(p.w) * 1.4, cx + 7, cy - 6, 1.6, 1.6, "wood", z=0.8)
    for k in range(4):
        rig.limb(cx - 16, cy - 5, cx - 22 + k, cy - 8 + k * 2.6, 0.9, 0.5, "gold", z=0.85)
    rig.poly([(cx - 9, cy - 9), (cx + 9, cy - 9), (cx + 8, cy + 10), (cx + 4, cy + 7), (cx + 1, cy + 13), (cx - 3, cy + 8), (cx - 8, cy + 12)], "cloth_blue", z=1.5)
    rig.poly([(cx - 5, cy + 1), (cx, cy), (cx - 1, cy + 6), (cx - 6, cy + 6)], "red", z=1.6)
    rig.line([(cx - 9, cy - 1), (cx + 8, cy - 1)], "tan")
    hx, hy = cx + 1, cy - 17 + p.wind * 2 + p.hit * 2
    rig.blob([(hx - 5, hy, 7), (hx + 5, hy, 7), (hx, hy, 7.6)], "magma", z=2.2)
    for x in (-5, 0, 5):
        rig.line([(hx + x, hy - 6), (hx + x * 1.2, hy + 6)], "red")
    for x in (-3, 5):
        rig.poly([(hx + x - 2.4, hy), (hx + x, hy - 4), (hx + x + 2.4, hy)], "amber", z=2.5, glow=True)
    rig.poly([(hx - 5, hy + 2), (hx - 2, hy + 3.4), (hx, hy + 2), (hx + 3, hy + 3.4), (hx + 7, hy + 1.6), (hx + 4, hy + 6), (hx - 2, hy + 6)], "amber", z=2.5, glow=True)
    rig.poly([(hx - 12, hy - 5), (hx + 12, hy - 5), (hx + 5, hy - 8), (hx + 3, hy - 16), (hx - 4, hy - 13), (hx - 6, hy - 8)], "leather", z=2.7)
    x, y, a = _arm(rig, p, cx + 7, cy - 6, 2, "cloth_blue", "gold")
    rig.limb(x - math.cos(a) * 3, y - math.sin(a) * 3, x + math.cos(a) * 7, y + math.sin(a) * 7, 1.2, 1.2, "wood", z=3.1)
    _arc(rig, x + math.cos(a) * 7, y + math.sin(a) * 7 + 5, 9, -2.4 + p.hit * 0.4, 1.0, 3.2, "white", z=3.2)
    _arc(rig, cx + 5, cy - 6, 26, -1.7, 0.6, 6, "amber", k=p.smear)


def badger(rig, p):
    """Jezevec: nízký a široký, bílé pruhy na hlavě a dlouhé drápy."""
    cx, cy = _quad(rig, p, "stone_dark", by=45, half=11, back=9, front=8.5, leg=3.6, paw=2.2, claws="white")
    rig.limb(cx - 12, cy - 2, cx - 20, cy + 1 + math.sin(p.w) * 2, 4, 1.6, "stone", z=1)
    rig.limb(cx - 12, cy - 6, cx + 8, cy - 7, 3, 3, "bone", z=1.7)
    hx, hy = cx + 18, cy - 3 + p.wind * 3
    rig.limb(cx + 9, cy - 2, hx, hy, 8, 6, "stone_dark", z=2)
    rig.limb(hx, hy, hx + 10, hy + 3, 6, 2.6, "bone", z=2.2)
    rig.limb(hx - 2, hy - 1.6, hx + 7, hy + 1.6, 2.1, 1.5, "stone_dark", z=2.4)
    rig.ellipse(hx + 12, hy + 3, 1.9, 1.7, "stone_dark", z=2.5)
    rig.ellipse(hx - 5, hy - 6, 3, 2.8, "bone", z=2.3)
    _eye(rig, hx + 2.5, hy - 0.6, "amber", 1.1)
    if p.wind > 0.3 or p.hit > 0.2:
        rig.poly([(hx + 3, hy + 5), (hx + 11, hy + 5.4), (hx + 8, hy + 9)], "red", z=2.1)
        _teeth(rig, [(hx + 6, hy + 5, 1), (hx + 10, hy + 5, 1)], z=2.6)
    _arc(rig, cx + 13, cy, 18, -1.3, 0.8, 5, "white", k=p.smear)


def bison(rig, p):
    """Zubr: obrovský hrb s hřívou a krátké rohy, dupe a nabíhá."""
    cx, cy = _quad(rig, p, "leather", by=39, half=13, back=8.5, front=10, leg=4, paw=2, foot="stone_dark", lunge=11)
    rig.limb(cx - 15, cy - 4, cx - 20, cy + 5 + math.sin(p.w) * 2, 1.6, 0.9, "leather", z=0.9)
    rig.ellipse(cx - 20, cy + 7 + math.sin(p.w) * 2, 2, 3, "stone_dark", z=0.95)
    rig.blob([(cx + 4, cy - 9, 9.5), (cx + 11, cy - 6, 9.5), (cx + 8, cy + 3, 8)], "fur_warm", z=1.9)
    hx, hy = cx + 22, cy + p.wind * 7 + p.hit * 3
    rig.limb(cx + 12, cy - 3, hx, hy, 9, 6.6, "fur_warm", z=2.1)
    rig.poly([(hx - 5, hy + 4), (hx + 3, hy + 6), (hx - 1, hy + 15), (hx - 6, hy + 12)], "stone_dark", z=2.05)
    rig.limb(hx, hy, hx + 5, hy + 6, 6, 4, "leather", z=2.4)
    rig.ellipse(hx + 8, hy + 7, 2.6, 2.2, "stone_dark", z=2.5)
    for z, off in ((1.95, -3), (2.8, 1)):
        rig.limb(hx + off, hy - 5, hx + off + 5, hy - 9, 2.2, 1.6, "bone", z=z)
        rig.limb(hx + off + 5, hy - 9, hx + off + 6, hy - 14, 1.6, 0.5, "bone", z=z + 0.01)
    _eye(rig, hx + 3, hy, "red", 1.1)
    if p.wind > 0.5 or p.smear:
        _dust(rig, hx + 12, hy + 8, 0.7, "white", 4)


def dandelion(rig, p):
    """Vzteklá pampeliška: chmýří s pusou na tenkém stonku, listy jako ruce. Fouká semínka."""
    sway = math.sin(p.w) * 2.4
    x0, y0 = 28, 58
    hx, hy = 29 + sway + p.hit * 8 - p.wind * 5, 25 - p.b + p.down * 24
    _trail(rig, [(x0, y0), (x0 - 3 + sway * 0.5, 45 + p.down * 7), (hx, hy + 9)], 2.4, 1.8, "moss", 1)
    for side in (-1, 1):
        w = math.sin(p.w + side) * 2
        rig.poly([(x0, 55), (x0 + side * 9, 47 + w - p.wind * 4), (x0 + side * 20, 50 + w - p.wind * 7), (x0 + side * 14, 54), (x0 + side * 11, 52 + w), (x0 + side * 6, 57)], "slime", z=1.3)
    for k in range(18):
        a = k / 18 * TAU + sway * 0.05
        r = 16.5 + (k % 2) * 2 + p.wind * 2 - p.hit * 5
        rig.limb(hx, hy, hx + math.cos(a) * r, hy + math.sin(a) * r, 1, 0.5, "bone", z=1.6)
        rig.ellipse(hx + math.cos(a) * r, hy + math.sin(a) * r, 1.9, 1.9, "white", z=1.7, glow=True)
    rig.ellipse(hx, hy, 10.5, 10, "gold", z=2)
    _eye(rig, hx - 1, hy - 3, "red", 1.4)
    _eye(rig, hx + 6, hy - 3, "red", 1.4)
    rig.ellipse(hx + 3.4, hy + 4, 4 - p.wind, 1.2 + p.wind * 2.6 + p.hit * 2, "stone_dark", z=2.4)
    if p.hit > 0.2:
        for k in range(7):
            rig.spark(hx + 16 + (k * 5) % 13, hy - 6 + k * 3, "white", 2)


def wasp(rig, p):
    """Obří vosa: pruhovaný zadeček se žihadlem a kmitající křídla."""
    cx, cy = 29 + p.hit * 8 - p.wind * 4, 34 - p.b * 2 + math.sin(p.w) * 1.5 + p.down * 20
    beat = math.sin(p.w * 4) * 0.5
    for k, z in ((0, 0.8), (1, 2.8)):
        rig.ellipse(cx - 6 + k * 4, cy - 13 - beat * 5, 5, 12, "ice", z=z, rot=-0.7 + beat * 0.5 + k * 0.35)
    curl = p.wind * 6 + p.hit * 12
    for k in range(5):
        a = 2.6 - k * 0.12 - curl * 0.075
        x, y = cx - 6 + math.cos(a) * k * 4.4 + curl * k * 0.35, cy + 4 + math.sin(a) * k * 4.6
        rig.ellipse(x, y, 7.4 - k * 1.1, 6.8 - k, "gold" if k % 2 == 0 else "stone_dark", z=1.9 - k * 0.05)
        last = (x, y, a)
    x, y, a = last
    rig.limb(x, y, x + 3 + curl * 1.1, y + 8 - curl * 0.35, 1.8, 0.3, "bone", z=2.5)
    rig.ellipse(cx + 3, cy, 7.4, 6.6, "gold", z=2)
    for k in range(3):
        rig.limb(cx + 1 + k * 3, cy + 5, cx + 2 + k * 5, cy + 13 + math.sin(p.w * 2 + k), 1.1, 0.5, "stone_dark", z=1.95)
    hx, hy = cx + 13, cy - 2
    rig.ellipse(hx, hy, 5.6, 5.8, "gold", z=2.3)
    rig.ellipse(hx + 1.6, hy - 1.5, 3, 3.6, "stone_dark", z=2.4)
    rig.ellipse(hx + 2.2, hy - 2.2, 1.2, 1.5, "red", z=2.5, glow=True)
    for k in (0, 1):
        rig.limb(hx, hy - 5, hx + 6 + k * 3, hy - 11 + k * 3, 0.9, 0.6, "stone_dark", z=2.2)
        rig.limb(hx + 3, hy + 4, hx + 7, hy + 6 + k * 2 - p.wind, 1.2, 0.5, "leather", z=2.35)
    if p.smear:
        _dust(rig, x + 14, y + 4, 0.8, "gold")


# ===================================================================== les

def fox(rig, p):
    """Liška podšitá: velký huňatý ocas s bílou špičkou a černé punčochy."""
    cx, cy = _quad(rig, p, "magma", by=43, half=10, back=6, front=6.6, leg=2.8, paw=1.3, foot="stone_dark", lunge=10, reach=7)
    s = math.sin(p.w) * 3
    _trail(rig, [(cx - 11, cy - 1), (cx - 18, cy - 5 - p.wind * 7 + s * 0.4), (cx - 23, cy - 12 - p.wind * 8 + s)], 4, 6, "magma", 0.9)
    rig.limb(cx - 23, cy - 12 - p.wind * 8 + s, cx - 24, cy - 20 - p.wind * 8 + s, 5, 1, "bone", z=0.95)
    rig.ellipse(cx + 8, cy + 3, 5, 4, "bone", z=1.7)
    hx, hy = cx + 17, cy - 9 + p.wind * 4 + p.hit * 3
    rig.limb(cx + 9, cy - 2, hx, hy + 1, 5.6, 4.6, "magma", z=1.9)
    for x, z in ((-4, 2.1), (1, 2.6)):
        rig.poly([(hx + x - 2.6, hy - 3), (hx + x - 2, hy - 13), (hx + x + 3, hy - 4)], "magma", z=z)
        rig.poly([(hx + x - 1.6, hy - 8), (hx + x - 1.9, hy - 13), (hx + x + 0.4, hy - 9)], "stone_dark", z=z + 0.02)
    rig.ellipse(hx, hy, 6.4, 5.4, "magma", z=2.4)
    rig.limb(hx + 2, hy + 2, hx + 11, hy + 3, 3.4, 1.3, "bone", z=2.5)
    rig.ellipse(hx + 12, hy + 2.4, 1.5, 1.3, "stone_dark", z=2.7)
    _eye(rig, hx + 3, hy - 1.4, "lime", 1.1)
    _arc(rig, cx + 14, cy - 4, 16, -1.2, 0.8, 5, "amber", k=p.smear)


def owl(rig, p):
    """Moudrá sova: obrovské svítící oči, chomáče na uších, slétá drápy napřed."""
    cx, cy = 29 + p.hit * 9 - p.wind * 4, 34 - p.b * 1.6 + p.hit * 6 - p.wind * 5 + p.down * 17
    _wing(rig, cx + 1, cy - 3, 22, "leather", p, 0.7, side=-1, feathers=5)
    rig.poly([(cx - 6, cy + 8), (cx - 14, cy + 19), (cx - 7, cy + 18), (cx - 3, cy + 21), (cx + 2, cy + 10)], "leather", z=0.9)
    for x in (-2, 5):
        fx, fy = cx + x + p.hit * 8, cy + 17 - p.hit * 5
        rig.limb(cx + x, cy + 10, fx, fy, 2.2, 1.4, "gold", z=1.2)
        for k in (-1, 0, 1):
            rig.limb(fx, fy, fx + k * 2 + p.hit * 4, fy + 4.4 - abs(k), 1, 0.3, "stone_dark", z=1.3)
    rig.ellipse(cx, cy + 2, 11, 12.5, "leather", z=1.5)
    rig.ellipse(cx + 2.6, cy + 5, 7.4, 8.6, "paper", z=1.6)
    for r in range(3):
        for k in range(3 - r % 2):
            rig.line([(cx - 1 + k * 4 + (r % 2) * 2, cy + 2 + r * 4), (cx + 1 + k * 4 + (r % 2) * 2, cy + 4 + r * 4), (cx + 3 + k * 4 + (r % 2) * 2, cy + 2 + r * 4)], "rust")
    hy = cy - 11
    for s in (-1, 1):
        rig.poly([(cx + 2 + s * 4, hy - 4), (cx + 2 + s * 11, hy - 13), (cx + 2 + s * 9, hy)], "leather", z=1.9)
    rig.ellipse(cx + 2, hy, 11, 8.6, "leather", z=2)
    for s in (-1, 1):
        rig.ellipse(cx + 2.6 + s * 4.8, hy, 5, 5, "paper", z=2.2)
        rig.ellipse(cx + 3 + s * 4.6, hy, 3, 3, "amber", z=2.3, glow=True)
        rig.ellipse(cx + 3.4 + s * 4.4, hy, 1.2, 1.6 + p.wind * 0.6, "stone_dark", z=2.4)
    rig.poly([(cx + 1, hy + 1), (cx + 5, hy + 1), (cx + 3.6, hy + 7)], "gold", z=2.5)
    _wing(rig, cx - 5, cy - 3, 20, "leather", p, 2.7, feathers=5)
    _arc(rig, cx + 7, cy + 7, 17, -0.4, 1.3, 5, "white", k=p.smear)


def squirrel(rig, p):
    """Zlá veverka: ocas větší než tělo a oříšek připravený k hodu."""
    hop = abs(math.sin(p.w)) * 5 * p.walk
    cx, cy = 30 + p.hit * 5 - p.wind * 3, 45 - hop - p.b + p.down * 8
    s = math.sin(p.w) * 1.5
    rig.blob([(cx - 11, cy + 6, 5), (cx - 17, cy - 1, 7), (cx - 18 + s, cy - 11, 8.5), (cx - 13 + s, cy - 21, 8), (cx - 6 + s, cy - 24, 5)], "red", z=0.8)
    rig.blob([(cx - 17, cy - 2, 3), (cx - 17 + s, cy - 11, 4.4), (cx - 13 + s, cy - 19, 4)], "magma", z=0.85)
    for x, z in ((4, 0.9), (0, 2.6)):
        rig.ellipse(cx - 3 + x, cy + 6, 6, 5.4, "red", z=z)
        rig.limb(cx - 3 + x, cy + 11, cx + 5 + x, min(58.4, cy + 13), 1.9, 1.4, "red", z=z + 0.02)
    rig.blob([(cx, cy + 3, 7.4), (cx + 3, cy - 3, 6)], "red", z=1.5)
    rig.ellipse(cx + 5, cy + 2, 4, 6.4, "bone", z=1.6)
    hx, hy = cx + 7, cy - 11
    for x in (-3, 2):
        rig.poly([(hx + x - 2.4, hy - 3), (hx + x - 1, hy - 12), (hx + x + 2.4, hy - 3)], "red", z=1.9)
    rig.ellipse(hx, hy, 6.4, 5.6, "red", z=2)
    rig.ellipse(hx + 5, hy + 2, 3.4, 2.6, "bone", z=2.1)
    rig.rect(hx + 5, hy + 4, hx + 7, hy + 6.6, "white", z=2.2, glow=True)
    _eye(rig, hx + 2, hy - 1, "amber", 1.3)
    x, y, _ = _arm(rig, p, cx + 3, cy - 3, 2.2, "red", "red", swing=0.8, rest=(9, 3))
    if p.hit < 0.9:
        rig.ellipse(x + 2, y - 3, 4, 4.4, "fur_warm", z=3.4)
        rig.ellipse(x + 2, y - 6, 4.4, 2.2, "leather", z=3.5)
    else:
        rig.ellipse(x + 14, y - 1, 4, 3.6, "fur_warm", z=3.4)
        _dust(rig, x + 14, y - 1, 0.9, "gold")


def snail(rig, p):
    """Bludišťový šnek: ulita s točenou spirálou, vysouvá se na hráče."""
    stretch = math.sin(p.w) * 2 * (0.4 + p.walk) - p.wind * 6 + p.hit * 12
    cx, cy = 25, 42 - p.b + p.down * 3
    rig.poly([(cx - 20, 59.5), (cx - 12, 53), (cx + 15 + stretch, 52), (cx + 21 + stretch, 59.5)], "slime", z=1)
    if p.down < 0.6:
        _trail(rig, [(cx + 10, 54), (cx + 17 + stretch, 48), (cx + 20 + stretch, 40)], 5.6, 4.8, "slime", 1.2)
        hx, hy = cx + 21 + stretch, 39
        for k, z in ((0, 1.1), (1, 2.5)):
            tx, ty = hx + 3 + k * 5, hy - 13 - k + math.sin(p.w + k) * 1.4
            rig.limb(hx + k * 2, hy - 2, tx, ty, 1.5, 1.1, "slime", z=z)
            _eye(rig, tx, ty - 1, "red", 1.7, z=z + 0.1)
        rig.ellipse(hx + 2, hy + 1, 5, 4.6, "slime", z=1.4)
        rig.ellipse(hx + 5, hy + 3, 2.4, 0.8 + p.wind + p.hit * 2, "stone_dark", z=1.6)
    rig.ellipse(cx - 3, cy, 16, 15.5, "fur_warm", z=2)
    for k in range(9):
        a = -0.6 + k * 0.42
        rig.limb(cx - 3 + math.cos(a) * 13.6, cy + math.sin(a) * 13, cx - 3 + math.cos(a) * 16.4, cy + math.sin(a) * 16, 1.6, 0.8, "gold", z=1.9)
    pts = [(cx - 3 + math.cos(k * 0.5) * (13.2 - k * 0.52), cy + math.sin(k * 0.5) * (12.8 - k * 0.52)) for k in range(25)]
    rig.line(pts, "umber", 2)
    if p.smear:
        for k in range(6):
            rig.spark(cx + 38 + k * 2, 44 + (k * 5) % 13, "lime", 2)


def caterpillar(rig, p):
    """Housenka: pestré články se vlní za sebou, tykadla a ostny."""
    lift = p.wind * 13 - p.hit * 2
    for k in range(6, -1, -1):
        x = 12 + k * 6.4 + p.hit * (2 + k * 1.3) - p.wind * k * 0.8
        wave = math.sin(p.w * 1 + k * 1.0) * 3.4 * (0.35 + p.walk)
        y = 51 - abs(wave) + p.down * 2 - (lift * max(0, k - 3) * 0.45)
        r = 6.4 + (k == 6) * 1.6
        rig.ellipse(x, y, r, r, ("slime", "gold", "teal")[k % 3] if k < 6 else "red", z=1 + k * 0.1)
        if k < 6:
            rig.limb(x, y + 5, x + math.sin(p.w + k) * 1.5, min(59, y + 9), 1.8, 1.2, "stone_dark", z=0.8 + k * 0.1)
            rig.limb(x, y - 5, x - 2, y - 12, 1.5, 0.3, "purple", z=0.9 + k * 0.1)
        else:
            _eye(rig, x + 2, y - 2, "lime", 1.8)
            for s in (0, 1):
                rig.limb(x + s * 3 - 2, y - 6, x + s * 7 - 3, y - 15 + math.sin(p.w + s), 1, 0.7, "stone_dark", z=2.5)
                rig.ellipse(x + s * 7 - 3, y - 16 + math.sin(p.w + s), 1.8, 1.8, "amber", z=2.6, glow=True)
            for s in (-1, 1):
                rig.limb(x + 5, y + 3, x + 11, y + 3 + s * (1 + p.wind * 3), 1.5, 0.5, "bone", z=2.4)
            if p.smear:
                _dust(rig, x + 13, y + 3, 0.9, "lime")


def moth(rig, p):
    """Můra umrlčí: široká křídla s okem, huňatý límec, sype pyl."""
    cx, cy = 30 + p.hit * 8 - p.wind * 4, 32 - p.b * 2 + p.down * 22
    flap = math.sin(p.w * 2)
    for far in (1, 0):
        z = 0.6 if far else 2.6
        s = 0.8 if far else 1.0
        u = (0.55 + 0.45 * flap) * (1 - p.down * 0.6) + p.wind * 0.25
        x = cx - 1 + far * 3
        rig.poly([(x, cy - 2), (x - 9 * s, cy - 24 * u * s), (x - 25 * s, cy - 21 * u * s), (x - 21 * s, cy - 3)], "purple", z=z)
        rig.poly([(x, cy - 1), (x - 21 * s, cy - 2), (x - 22 * s, cy + 12 * s), (x - 14 * s, cy + 10 * s), (x - 11 * s, cy + 17 * s), (x - 2, cy + 6)], "shadow", z=z - 0.02)
        rig.ellipse(x - 15 * s, cy - 12 * u * s, 4.4 * s, 4.4 * u * s + 0.6, "gold", z=z + 0.05)
        rig.ellipse(x - 15 * s, cy - 12 * u * s, 2 * s, 2.2 * u * s + 0.4, "red", z=z + 0.06, glow=True)
    _trail(rig, [(cx + 2, cy), (cx - 3, cy + 8), (cx - 9, cy + 14 - p.hit * 4)], 5, 1.6, "paper", 2)
    rig.blob([(cx + 3, cy - 2, 6.4), (cx + 6, cy + 1, 5.4)], "bone", z=2.2)
    hx, hy = cx + 11, cy - 5
    rig.ellipse(hx, hy, 4.8, 4.6, "paper", z=2.7)
    _eye(rig, hx + 2, hy - 0.4, "red", 1.8)
    for k in (0, 1):
        tx, ty = hx + 6 + k * 4, hy - 12 + k * 3
        rig.limb(hx, hy - 3, tx, ty, 0.9, 0.6, "leather", z=2.65)
        for j in range(3):
            t = 0.4 + j * 0.25
            rig.line([(hx + (tx - hx) * t, hy - 3 + (ty - hy + 3) * t), (hx + (tx - hx) * t + 3, hy - 4 + (ty - hy + 3) * t + 3)], "bark")
    for k in range(4 + int(p.hit * 6)):
        rig.spark(cx - 8 + (k * 11) % 34 + p.hit * 9, cy + 9 + (k * 7) % 15, "gold", 1 + k % 2)


def lynx(rig, p):
    """Rys: štětičky na uších, licousy, skvrny a krátký ocásek; skáče."""
    cx, cy = _quad(rig, p, "paper", by=41, half=11, back=7.4, front=7.2, leg=3.4, paw=2, claws="slate", lunge=13, reach=7)
    rig.limb(cx - 14, cy - 4, cx - 19, cy - 8 + math.sin(p.w) * 1.5, 2.6, 2, "stone_dark", z=1)
    for k in range(9):
        rig.ellipse(cx - 13 + k * 3, cy - 4 + (k * 5) % 7, 1.3, 1.1, "leather", z=1.7)
    hx, hy = cx + 17, cy - 9 + p.wind * 4 + p.hit * 2
    rig.limb(cx + 9, cy - 3, hx - 1, hy + 1, 6.4, 5, "paper", z=1.9)
    for x, z in ((-5, 2.1), (2, 2.7)):
        rig.poly([(hx + x - 3, hy - 4), (hx + x - 1, hy - 13), (hx + x + 3.4, hy - 4)], "paper", z=z)
        rig.limb(hx + x - 1, hy - 12, hx + x - 2, hy - 18, 1.1, 0.4, "stone_dark", z=z + 0.02)
    rig.poly([(hx - 7, hy), (hx - 6, hy + 11), (hx, hy + 6), (hx + 5, hy + 10), (hx + 6, hy + 2)], "bone", z=2.3)
    rig.ellipse(hx, hy, 7, 6, "paper", z=2.4)
    rig.ellipse(hx + 6, hy + 2, 3.8, 3, "bone", z=2.5)
    rig.ellipse(hx + 8.6, hy + 0.8, 1.4, 1.1, "red", z=2.6)
    _teeth(rig, [(hx + 6, hy + 4, 1), (hx + 8.6, hy + 4, 1)], z=2.7, size=1.4 + p.wind)
    _eye(rig, hx + 3, hy - 1.4, "lime", 1.3)
    for k in range(3):
        _arc(rig, cx + 14, cy + k * 5 - 6, 17, -0.9, 0.5, 2, "white", k=p.smear)


def beehive(rig, p):
    """Chodící úl: medová plástev s dveřmi místo pusy, kolem krouží roj."""
    cx, cy = 28 + p.hit * 4 - p.wind * 3, 38 - p.b + p.down * 9
    for x, ph in ((-6, 0.0), (6, math.pi)):
        dx, up = _foot(p, ph, 4, 3)
        rig.limb(cx + x, cy + 13, cx + x + dx, 57 - up, 2.6, 2, "wood", z=0.6)
        rig.ellipse(cx + x + dx + 1.4, 58 - up, 3.6, 1.8, "wood", z=0.7)
    for k, r in enumerate((11, 14, 15, 13, 9.5, 5.5)):
        rig.ellipse(cx, cy + 11 - k * 6 + p.wind * k * 0.4, r + math.sin(p.w + k) * 0.4, 5, "gold", z=1 + k * 0.1)
    rig.ellipse(cx + 4, cy + 4, 6, 4 + p.wind * 3 + p.hit * 2, "stone_dark", z=2)
    for s in (0, 8):
        _eye(rig, cx + s, cy - 7, "amber", 1.7)
    _trail(rig, [(cx - 9, cy + 8), (cx - 9.6, cy + 14 + math.sin(p.w))], 1.8, 1.2, "magma", 2.1)
    rig.limb(cx, cy - 24, cx + 5, cy - 29, 2, 1.2, "wood", z=0.9)
    for k in range(9):
        a = p.w * (1 if k % 2 else -1) + k * 0.75
        out = p.hit * (12 + k * 1.6)
        x, y = cx + math.cos(a) * (19 + k % 3 * 3) * (1 - p.hit * 0.5) + out, cy - 4 + math.sin(a * 1.4 + k) * 17 * (1 - p.hit * 0.4)
        rig.ellipse(x, y, 1.7, 1.3, "gold", z=3 + k * 0.01)
        rig.dot(x + 1, y, "black")
        rig.dot(x, y - 2, "white")


def leshy(rig, p):
    """Hejkal: lesní duch s jelení lebkou, mechový plášť a dlouhé větvové prsty."""
    cx, cy = 27 + p.hit * 7 - p.wind * 4, 36 - p.b + p.down * 14
    sw = math.sin(p.w) * 2
    rig.poly([(cx - 6, cy - 11), (cx + 7, cy - 10), (cx + 12 + sw, cy + 17), (cx + 6, cy + 13), (cx + 3 + sw, cy + 22), (cx - 2, cy + 15), (cx - 7 + sw, cy + 22), (cx - 9, cy + 14), (cx - 15 + sw, cy + 18)], "moss", z=1.4)
    for k in range(6):
        rig.limb(cx - 7 + k * 3, cy - 6 + (k * 5) % 12, cx - 8 + k * 3.2, cy + 1 + (k * 5) % 12, 1.5, 0.5, "wood", z=1.5)
    hx, hy = cx + 6, cy - 16 + p.wind * 2 + p.hit * 3
    for s, z in ((-1, 1.2), (1, 2.6)):
        x1, y1 = hx - 3 + s * 6, hy - 13 + p.down * 6
        rig.limb(hx - 2 + s * 2, hy - 3, x1, y1, 1.7, 1.2, "wood", z=z)
        rig.limb(x1, y1, x1 + s * 5 - 2, y1 - 6, 1.2, 0.4, "wood", z=z)
        rig.limb((hx + x1) / 2, (hy + y1) / 2 - 1, (hx + x1) / 2 + s * 6, (hy + y1) / 2 - 5, 1.1, 0.4, "wood", z=z)
    rig.ellipse(hx - 1, hy, 6, 5.6, "bone", z=2)
    rig.limb(hx + 1, hy + 2, hx + 9, hy + 7, 4, 2, "bone", z=2.1)
    rig.ellipse(hx + 2, hy - 0.4, 2.4, 2.4, "stone_dark", z=2.3)
    rig.ellipse(hx + 2.4, hy - 0.2, 1.2, 1.2, "lime", z=2.4, glow=True)
    for far in (1, 0):
        x, y, _ = _arm(rig, p, cx + 3 - far * 3, cy - 7, 2.2, "wood", "wood", z=1.1 if far else 3, rest=(12 - far * 3, 12))
        for k in range(4):
            a = -0.4 + k * 0.42 - p.wind * 0.8
            rig.limb(x, y, x + math.cos(a) * 9, y + math.sin(a) * 9, 1.1, 0.3, "wood", z=1.2 if far else 3.4)
    for k in range(3):
        rig.spark(cx - 16 + k * 16, cy + 12 - (p.b * 6 + k * 7) % 22, "lime", 1)
    _arc(rig, cx + 8, cy - 3, 25, -1.5, 0.7, 5, "lime", k=p.smear)


# ===================================================================== hory

def eagle(rig, p):
    """Skalní orel: bílá hlava, křídla přes celý rámeček, útočí střemhlav."""
    dive = p.hit * 11 - p.wind * 8
    cx, cy = 29 + p.hit * 9 - p.wind * 5, 32 + dive - p.b * 2 + p.down * 20
    _wing(rig, cx + 2, cy - 2, 27, "stone_dark", p, 0.6, side=-1, feathers=6)
    rig.poly([(cx - 8, cy + 1), (cx - 23, cy + 5), (cx - 22, cy + 11), (cx - 7, cy + 7)], "bone", z=0.9)
    rig.limb(cx - 7, cy + 3, cx + 8, cy - 1, 6, 7, "leather", z=1.5)
    for x in (0, 5):
        fx, fy = cx + x + 3 + p.hit * 7, cy + 13 - p.hit * 2
        rig.limb(cx + x, cy + 5, fx, fy, 2.6, 1.4, "gold", z=1.4)
        for k in (-1, 0, 1):
            rig.limb(fx, fy, fx + 3 + k, fy + 4 - k, 1.1, 0.3, "stone_dark", z=1.45)
    hx, hy = cx + 14, cy - 6
    rig.limb(cx + 7, cy - 2, hx, hy, 6, 4.6, "bone", z=1.9)
    rig.ellipse(hx + 1, hy - 1, 5.4, 4.6, "bone", z=2)
    rig.poly([(hx + 4, hy - 4), (hx + 12, hy - 2), (hx + 13, hy + 4), (hx + 9, hy + 1.6), (hx + 4, hy + 2)], "gold", z=2.2)
    _eye(rig, hx + 2.6, hy - 1.6, "amber", 1.1)
    rig.line([(hx, hy - 5), (hx + 5, hy - 3)], "black")
    _wing(rig, cx - 1, cy - 3, 28, "leather", p, 2.6, feathers=6)
    _arc(rig, cx + 8, cy + 4, 21, -0.6, 1.1, 5, "white", k=p.smear)


def troll(rig, p):
    """Skalní troll: porostlý kamením, nos jako brambora a utržený sloup přes rameno."""
    cx, cy = _body(rig, p, "teal", "teal", by=36, wide=11, tall=11, legs="teal", foot="teal")
    for k in range(5):
        rig.ellipse(cx - 9 + k * 2.4, cy - 11 + abs(k - 1) * 1.4, 4.4, 3.8, "stone", z=1.7, cells=3)
    rig.poly([(cx - 10, cy + 5), (cx + 10, cy + 5), (cx + 7, cy + 14), (cx + 1, cy + 11), (cx - 7, cy + 14)], "leather", z=1.8)
    hx, hy = cx + 11, cy - 13 + p.wind * 3 + p.hit * 2
    rig.ellipse(hx - 6, hy - 1, 2, 5, "teal", z=2, rot=-0.6)
    rig.blob([(hx, hy, 7), (hx + 3, hy + 4, 6)], "teal", z=2.2)
    rig.ellipse(hx + 8, hy + 1, 4.4, 3.4, "flesh", z=2.5)
    rig.limb(hx - 4, hy - 4, hx + 6, hy - 4, 1.8, 1.6, "teal", z=2.55)
    _eye(rig, hx + 3, hy - 2, "amber", 1.2)
    _teeth(rig, [(hx + 2, hy + 9, -1), (hx + 7, hy + 9, -1)], z=2.6, size=2)
    for k in range(3):
        rig.limb(hx - 3 + k * 2, hy - 6, hx - 5 + k * 3, hy - 12, 1.2, 0.4, "moss", z=2.1)
    x, y, a = _arm(rig, p, cx + 3, cy - 6, 4.8, "teal", "teal", rest=(9, 13))
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(x - ux * 5, y - uy * 5, x + ux * 21, y + uy * 21, 3.4, 5.2, "stone", z=3.1, cells=8)
    _arc(rig, cx + 4, cy - 6, 34, -1.8, 0.5, 8, "white", k=p.smear)
    if p.smear:
        _dust(rig, 58, 57, 1.1, "white", 6)


def cyclops(rig, p):
    """Kyklop: jedno obří oko, roh a kyj s hřeby."""
    cx, cy = _body(rig, p, "flesh", "flesh", by=37, wide=10, tall=11, legs="flesh", foot="flesh")
    rig.poly([(cx - 10, cy + 4), (cx + 10, cy + 3), (cx + 9, cy + 13), (cx + 3, cy + 10), (cx - 1, cy + 14), (cx - 9, cy + 12)], "fur", z=1.8)
    rig.limb(cx - 9, cy - 9, cx + 9, cy + 4, 1.8, 1.8, "leather", z=1.75)
    hx, hy = cx + 7, cy - 17 + p.wind * 2 + p.hit * 2
    rig.ellipse(hx, hy, 9.4, 9, "flesh", z=2.2)
    rig.limb(hx, hy - 8, hx + 3, hy - 17, 2.6, 0.5, "bone", z=2.1)
    rig.ellipse(hx + 3, hy - 1, 5.4, 5.2, "bone", z=2.4)
    rig.ellipse(hx + 4.6, hy - 0.6, 2.8, 3, "amber", z=2.5, glow=True)
    rig.ellipse(hx + 5.2, hy - 0.4, 1.2, 1.7, "stone_dark", z=2.6)
    rig.limb(hx - 2, hy - 6, hx + 9, hy - 5 + p.wind * 2, 1.6, 1.4, "leather", z=2.7)
    rig.ellipse(hx + 4, hy + 6, 3.4, 0.9 + p.hit * 2 + p.wind, "stone_dark", z=2.4)
    _teeth(rig, [(hx + 2.6, hy + 7, -1), (hx + 6, hy + 7, -1)], z=2.6, size=1.2)
    x, y, a = _arm(rig, p, cx + 2, cy - 5, 4.4, "flesh", "flesh", rest=(9, 12))
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(x - ux * 4, y - uy * 4, x + ux * 20, y + uy * 20, 1.9, 5, "wood", z=3.1)
    for k in range(5):
        t = 10 + k * 2.6
        s = 1 if k % 2 else -1
        rig.limb(x + ux * t, y + uy * t, x + ux * t - uy * s * 7, y + uy * t + ux * s * 7, 1.2, 0.3, "steel", z=3.05)
    _arc(rig, cx + 4, cy - 6, 32, -1.8, 0.5, 8, "gold", k=p.smear)


def boulder(rig, p):
    """Valoun: živý balvan, valí se a má svítící praskliny."""
    turn = p.w * p.walk + p.hit * 2.4 - p.wind * 0.6
    cx, cy = 29 + p.hit * 11 - p.wind * 6, 44 - p.b * 0.5 + p.down * 4
    r = 15 * (1 - p.down * 0.15)
    pts = []
    for k in range(11):
        a = turn + k / 11 * TAU
        pts.append((cx + math.cos(a) * r * (1.04 if k % 2 else 0.94), cy + math.sin(a) * r * (1.04 if k % 3 else 0.92)))
    rig.poly(pts, "stone", z=1.5, cells=11)
    for k in range(4):
        a = turn + k * 1.6 + 0.4
        x, y = cx + math.cos(a) * 10, cy + math.sin(a) * 10
        rig.line([(cx + math.cos(a) * 4, cy + math.sin(a) * 4), (x + 1, y - 1), (cx + math.cos(a + 0.2) * 14, cy + math.sin(a + 0.2) * 14)], "amber")
    rig.ellipse(cx - 4, cy - 13, 7, 2.6, "moss", z=1.7)
    for s in (0, 8):
        _eye(rig, cx + 2 + s, cy - 2 + p.hit * 2, "amber", 1.9)
        rig.limb(cx - 1 + s, cy - 6 + (0 if s else 0), cx + 4 + s * 0.9, cy - 5 + (0 if s else 1.5), 1.4, 1.2, "stone_dark", z=5.4)
    rig.poly([(cx + 1, cy + 5), (cx + 12, cy + 4), (cx + 9, cy + 8 + p.wind * 3), (cx + 3, cy + 8 + p.wind * 3)], "stone_dark", z=2)
    if p.walk or p.smear:
        _dust(rig, cx - 12, 58, 0.7 + p.smear, "white", 4)


def frostling(rig, p):
    """Mrazík: ledový skřítek s rampouchy místo vousů, vrhá sněhové koule."""
    cx, cy = _body(rig, p, "ice", "ice", by=42, wide=7.4, tall=8, legs="ice", foot="cloth_blue", lunge=4)
    hx, hy = cx + 3, cy - 13 + p.wind * 1.5
    for k in range(6):
        a = -2.7 + k * 0.46
        rig.poly([(hx + math.cos(a - 0.16) * 7, hy + math.sin(a - 0.16) * 7), (hx + math.cos(a) * (15 + k % 2 * 4), hy + math.sin(a) * (15 + k % 2 * 4)), (hx + math.cos(a + 0.16) * 7, hy + math.sin(a + 0.16) * 7)], "ice", z=1.9)
    rig.ellipse(hx, hy, 8.4, 7.6, "slime_blue", z=2.1)
    for k in range(5):
        x = hx - 3 + k * 2.6
        rig.poly([(x - 1.5, hy + 4), (x + 1.5, hy + 4), (x, hy + 10 + (k % 2) * 4)], "bone", z=2.4)
    _eye(rig, hx + 1, hy - 1, "white", 1.5)
    _eye(rig, hx + 6, hy - 1, "white", 1.5)
    x, y, _ = _arm(rig, p, cx + 1, cy - 4, 2.6, "ice", "slime_blue", rest=(9, 6))
    if p.hit < 0.9:
        rig.ellipse(x + 2, y - 4, 4.6 + p.wind * 1.6, 4.6 + p.wind * 1.6, "bone", z=3.4)
    else:
        rig.ellipse(x + 14, y - 3, 6, 5.4, "bone", z=3.4)
        _dust(rig, x + 14, y - 3, 1.1, "cyan", 6)
    for k in range(4):
        rig.spark(cx - 15 + k * 10, 16 + (k * 13 + p.b * 9) % 38, "white", 1)


def mammoth(rig, p):
    """Mamut: huňatý kopec s chobotem a zahnutými kly."""
    cx, cy = _quad(rig, p, "fur_warm", by=36, half=11, back=12, front=12, leg=5, paw=3.8, foot="leather", lunge=8, reach=4.5)
    for k in range(8):
        x = cx - 19 + k * 4.6
        rig.poly([(x - 3, cy + 5), (x + 3, cy + 5), (x + math.sin(p.w + k) * 1.2, cy + 15 + k % 2 * 3)], "leather", z=2.9 if k % 2 else 1.6)
    rig.limb(cx - 21, cy - 3, cx - 24, cy + 7 + math.sin(p.w) * 2, 1.7, 1, "leather", z=0.9)
    hx, hy = cx + 19, cy - 9 + p.wind * 2 + p.hit * 4
    rig.blob([(hx - 3, hy, 9.5), (hx - 1, hy - 7, 6.6)], "fur_warm", z=3.2)
    rig.blob([(hx - 4, hy - 13, 3), (hx, hy - 14, 3.4)], "leather", z=3.25)
    rig.ellipse(hx - 9, hy + 1, 4.4, 7, "leather", z=3.4, rot=0.15 + math.sin(p.w) * 0.12)
    curl = p.wind * 15 - p.hit * 5
    tr = [(hx + 4, hy + 2), (hx + 9, hy + 10 - curl * 0.5), (hx + 10 + curl * 0.3, hy + 19 - curl * 1.3), (hx + 14 + math.sin(p.w) * 1.4, hy + 23 - curl * 1.9)]
    _trail(rig, tr, 4.6, 1.9, "fur_warm", 3.5)
    for z, off in ((3.1, 3), (3.7, 0)):
        rig.limb(hx + 2 + off, hy + 6, hx + 9 + off, hy + 14, 2.4, 2, "bone", z=z)
        rig.limb(hx + 9 + off, hy + 14, hx + 18 + off, hy + 11 - p.hit * 3, 2, 0.5, "bone", z=z + 0.01)
    _eye(rig, hx + 3, hy - 2, "amber", 1.1)
    if p.smear:
        _dust(rig, hx + 16, 57, 1.2, "white", 7)


def walrus(rig, p):
    """Mrož: tlustý, dva obří kly a štětiny; plácne celým tělem."""
    up = p.wind * 9 - p.hit * 3
    cx, cy = 27 + p.hit * 8 - p.wind * 3, 46 - p.b + p.down * 4
    rig.poly([(cx - 13, cy + 7), (cx - 26, cy + 5 + math.sin(p.w) * 3), (cx - 24, cy + 12), (cx - 12, 59)], "fur_warm", z=1)
    rig.blob([(cx - 9, cy + 4, 9), (cx, cy + 1 - up * 0.3, 12), (cx + 8, cy - 4 - up * 0.8, 10)], "fur_warm", z=1.5)
    for x, ph, z in ((9, 0.0, 1.2), (1, math.pi, 3)):
        dx, lift = _foot(p, ph, 3.5, 2)
        rig.poly([(cx + x - 3, cy + 5 - up * 0.4), (cx + x + 4, cy + 5 - up * 0.4), (cx + x + 9 + dx, 59.4 - lift - up * 0.3), (cx + x - 2 + dx, 59.4 - lift)], "leather", z=z)
    hx, hy = cx + 13, cy - 13 - up
    rig.ellipse(hx, hy, 8.4, 7.6, "fur_warm", z=2.2)
    for s in (0, 6):
        rig.poly([(hx + s, hy + 6), (hx + s + 4, hy + 6), (hx + s + 4 + p.hit * 3, hy + 21), (hx + s + 1.4, hy + 14)], "bone", z=2.3 + s * 0.02)
    rig.blob([(hx + 3, hy + 4, 4.2), (hx + 8, hy + 4, 4.2)], "paper", z=2.6)
    for k in range(5):
        rig.line([(hx + 2 + k * 2, hy + 6), (hx + 1 + k * 2.6, hy + 11)], "cream")
    rig.ellipse(hx + 6.6, hy + 0.8, 2, 1.4, "stone_dark", z=2.7)
    _eye(rig, hx + 3, hy - 2.6, "cyan", 1.1)
    if p.smear:
        _dust(rig, 52, 57, 1.3, "white", 7)


# ===================================================================== voda

def turtle(rig, p):
    """Pevnostní želva: krunýř s krystaly, hlava vystřelí jako beran."""
    cx, cy = 26 + p.hit * 3, 46 - p.b * 0.6 + p.down * 6
    for x, ph, z in ((-11, 0.0, 0.5), (11, math.pi, 0.5), (-7, math.pi, 2.7), (13, 0.0, 2.7)):
        dx, up = _foot(p, ph, 3, 2)
        rig.limb(cx + x, cy + 5, cx + x + dx, 57.4 - up, 4, 2.8, "moss", z=z)
    rig.limb(cx - 15, cy + 5, cx - 21, cy + 8, 2.2, 0.5, "moss", z=0.8)
    ext = 12 - p.wind * 9 + p.hit * 9 - p.down * 8
    hx, hy = cx + 11 + ext, cy + math.sin(p.w) * 1 - 1
    rig.limb(cx + 10, cy + 3, hx, hy, 4, 3.6, "moss", z=1.2)
    rig.ellipse(hx + 2, hy - 1, 6, 5, "moss", z=1.4)
    rig.poly([(hx + 5, hy - 3), (hx + 10, hy), (hx + 5, hy + 2)], "bone", z=1.5)
    _eye(rig, hx + 3, hy - 2.4, "amber", 1.1)
    rig.poly([(cx - 18, cy + 5), (cx - 15, cy - 6), (cx - 6, cy - 14), (cx + 6, cy - 14), (cx + 14, cy - 6), (cx + 17, cy + 5)], "teal", z=2, cells=9)
    rig.limb(cx - 18, cy + 5.4, cx + 17, cy + 5.4, 2.4, 2.4, "gold", z=2.2)
    for x, h in ((-9, 9), (-2, 13), (6, 10)):
        rig.poly([(cx + x - 3, cy - 10), (cx + x - 1, cy - 12 - h), (cx + x + 3, cy - 10)], "ice", z=1.9)
    if p.smear:
        _dust(rig, hx + 12, hy, 1.0, "cyan", 6)


def jellyfish(rig, p):
    """Medúza: průsvitný zvon, chapadla s jiskrami, vznáší se."""
    pulse = 0.5 + 0.5 * math.sin(p.w)
    cx, cy = 30 + p.hit * 6 - p.wind * 3, 24 - pulse * 3 - p.b + p.down * 26
    w = 16 + pulse * 2.4 + p.wind * 2
    for k in range(6):
        x = cx - 11 + k * 4.4
        ln = (28 - abs(k - 2.5) * 2) * (1 - p.down * 0.7)
        pts = [(x, cy + 5)]
        for j in range(1, 6):
            pts.append((x + math.sin(p.w + j * 0.9 + k) * 2.6 + p.hit * j * j * 0.9 - p.wind * j, cy + 5 + ln * j / 5 - p.hit * j * 3))
        _trail(rig, pts, 1.7, 0.6, "purple" if k % 2 else "slime_blue", 0.6 + k * 0.05)
        if (p.wind > 0.5 or p.hit > 0.3) and k % 2 == 0:
            rig.spark(*pts[-1], "cyan", 2)
    rig.poly([(cx - w, cy + 6), (cx - w * 0.92, cy - 5), (cx - w * 0.5, cy - 13), (cx + w * 0.5, cy - 13), (cx + w * 0.92, cy - 5), (cx + w, cy + 6), (cx + w * 0.5, cy + 3.4), (cx, cy + 7), (cx - w * 0.5, cy + 3.4)], "slime_blue", z=1.5)
    for k in range(4):
        rig.ellipse(cx - 8 + k * 5.4, cy - 7 - (k in (1, 2)) * 2.4, 2, 1.6, "pink", z=1.7, glow=True)
    for s in (0, 8):
        _eye(rig, cx + s, cy, "white", 1.6)


def octopus(rig, p):
    """Chobotnice: velká hlava, osm přísavkových ramen, plive inkoust."""
    cx, cy = 28 + p.hit * 3 - p.wind * 3, 34 - p.b * 1.4 + p.down * 13
    for k in range(6):
        side = -1 if k < 3 else 1
        i = k % 3
        x0, reach = cx + side * (3 + i * 3), 9 + i * 6
        lift = (p.wind * 14 + p.hit * 9) * (i == 2)
        w = math.sin(p.w + k * 1.1) * 2.6
        pts = [(x0, cy + 10), (x0 + side * reach * 0.5, cy + 18 - lift * 0.5), (x0 + side * reach, min(58, cy + 25) + w * 0.4 - lift), (x0 + side * (reach + 5) + p.hit * side * 4, min(57, cy + 19) + w - lift * 1.4)]
        _trail(rig, pts, 4, 1.2, "red", 0.7 + i * 0.1 + (side > 0) * 1.4)
        rig.ellipse(*pts[2], 1.3, 1.2, "flesh", z=0.95 + i * 0.1 + (side > 0) * 1.4)
        rig.ellipse(*pts[1], 1.4, 1.2, "flesh", z=0.95 + i * 0.1 + (side > 0) * 1.4)
    rig.blob([(cx - 4, cy - 8, 12.5), (cx, cy + 3, 9.5)], "red", z=2)
    for k in range(4):
        rig.ellipse(cx - 12 + k * 3.6, cy - 14 + (k * 7) % 9, 1.9, 1.5, "flesh", z=2.1)
    for s in (0, 8):
        rig.ellipse(cx + s, cy + 1, 3.6, 3.4, "gold", z=2.3)
        rig.rect(cx + s - 2.4, cy + 0.4, cx + s + 2.4, cy + 1.8, "stone_dark", z=2.4)
    rig.limb(cx + 6, cy + 7, cx + 11, cy + 8, 2.4, 1.8 + p.wind, "red", z=2.5)
    if p.smear or p.hit > 0.6:
        rig.blob([(cx + 17, cy + 7, 3), (cx + 22, cy + 5, 4), (cx + 26, cy + 9, 3.6)], "shadow", z=3)


def vodnik(rig, p):
    """Vodník: zelený frak, z šosů mu kape, dušičky v hrnečku a sukovice."""
    cx, cy = _body(rig, p, "moss", "slime", by=38, wide=7.6, tall=9.4, legs="red", foot="leather")
    flap = math.sin(p.w) * 2
    rig.poly([(cx - 7, cy + 2), (cx + 1, cy + 5), (cx - 3, cy + 17), (cx - 7, cy + 12), (cx - 13 - flap, cy + 18)], "moss", z=1.6)
    for k in range(3):
        rig.spark(cx - 11 + k * 3 - flap, cy + 20 + (p.b * 3 + k * 2) % 5, "cyan", 1)
    rig.poly([(cx, cy - 7), (cx + 6, cy - 7), (cx + 5, cy + 3), (cx + 1, cy + 3)], "red", z=1.7)
    for k in range(3):
        rig.dot(cx + 3, cy - 5 + k * 3, "yellow")
    hx, hy = cx + 5, cy - 16 + p.wind * 2 + p.hit
    rig.poly([(hx - 7, hy - 2), (hx - 13, hy + 8 + flap), (hx - 7, hy + 7), (hx - 6, hy + 12), (hx - 1, hy + 4)], "teal", z=1.9)
    rig.ellipse(hx, hy, 7, 6.8, "slime", z=2.1)
    rig.ellipse(hx + 6, hy + 1.4, 2.4, 1.9, "slime", z=2.3)
    rig.line([(hx + 1, hy + 4.4), (hx + 6, hy + 4)], "black")
    _eye(rig, hx + 2.6, hy - 1.4, "amber", 1.6)
    rig.poly([(hx - 10, hy - 5), (hx + 9, hy - 5.4), (hx + 5, hy - 8), (hx + 4, hy - 15), (hx - 6, hy - 14), (hx - 6, hy - 7.4)], "stone_dark", z=2.6)
    rig.limb(hx - 6, hy - 8, hx + 4.6, hy - 8.4, 1.1, 1.1, "red", z=2.7)
    rig.limb(cx - 3, cy - 5, cx - 11, cy + 4, 2.6, 2, "moss", z=1.2)
    rig.poly([(cx - 16, cy + 1), (cx - 8, cy + 1), (cx - 9, cy + 8), (cx - 15, cy + 8)], "bone", z=1.3)
    rig.ellipse(cx - 12, cy - 1 - p.b * 2, 2, 2.6, "mint", z=1.25, glow=True)
    x, y, a = _arm(rig, p, cx + 2, cy - 5, 2.8, "moss", "slime")
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(x - ux * 5, y - uy * 5, x + ux * 15, y + uy * 15, 1.5, 2.2, "wood", z=3.1)
    rig.ellipse(x + ux * 16, y + uy * 16, 3.4, 3.2, "wood", z=3.15)
    _arc(rig, cx + 4, cy - 5, 27, -1.8, 0.5, 6, "cyan", k=p.smear)


def heron(rig, p):
    """Volavka: chůdy místo nohou a zobák jako kopí."""
    cx, cy = 25 + p.hit * 4 - p.wind * 2, 33 - p.b + p.down * 20
    for x, ph, z in ((2, math.pi, 0.5), (-1, 0.0, 1.9)):
        dx, up = _foot(p, ph, 5, 7)
        kx, ky = cx + x - 2 + dx * 0.4, (cy + 58) / 2 - up * 0.6
        rig.limb(cx + x, cy + 5, kx, ky, 1.5, 1.1, "gold", z=z)
        rig.limb(kx, ky, cx + x + dx, 58.4 - up, 1.1, 0.9, "gold", z=z + 0.01)
        rig.limb(cx + x + dx, 58.4 - up, cx + x + dx + 5, 59 - up, 0.9, 0.4, "gold", z=z + 0.02)
    rig.poly([(cx - 5, cy - 4), (cx - 20, cy + 7), (cx - 9, cy + 8), (cx + 2, cy + 5)], "cloth_blue", z=1.2)
    rig.limb(cx - 7, cy + 2, cx + 6, cy - 2, 5.4, 6.4, "steel", z=1.5)
    _wing(rig, cx + 1, cy - 3, 13 + p.wind * 7, "cloth_blue", p, 2.3, deg=0.2 + p.wind)
    hx, hy = cx + 12 - p.wind * 9 + p.hit * 11, cy - 22 + p.wind * 3 + p.hit * 19
    mx, my = cx + 13 - p.wind * 1 + p.hit * 2, cy - 9 + p.hit * 2
    _trail(rig, [(cx + 6, cy - 3), (mx, my), (mx - 5 + p.hit * 7, my - 7 + p.hit * 5), (hx, hy)], 3.4, 2.2, "bone", 1.8)
    rig.ellipse(hx + 1, hy, 4.2, 3.4, "bone", z=2.5)
    rig.poly([(hx + 3, hy - 2), (hx + 20, hy + 1.4), (hx + 3, hy + 2)], "magma", z=2.6)
    rig.limb(hx, hy - 2, hx - 9, hy - 5 + math.sin(p.w), 1.2, 0.3, "stone_dark", z=2.4)
    _eye(rig, hx + 2, hy - 0.8, "red", 0.9)
    if p.smear:
        _dust(rig, hx + 21, hy + 1, 1, "cyan", 5)


def swordfish(rig, p):
    """Mečoun: vyskočí z vlastní bubliny a šermuje čumákem."""
    cx, cy = 26 + p.hit * 11 - p.wind * 6, 36 - p.b * 2 + math.sin(p.w) * 2 + p.down * 17
    rig.ellipse(cx - 2, 56, 18, 3.6, "slime_blue", z=0.2)
    for k in range(3):
        rig.spark(cx - 14 + k * 12, 53 - (p.b * 5 + k * 3) % 9, "cyan", 2)
    beat = math.sin(p.w * 2) * 4
    rig.poly([(cx - 13, cy), (cx - 25, cy - 13 + beat), (cx - 20, cy), (cx - 25, cy + 12 + beat), (cx - 13, cy + 3)], "cloth_blue", z=1)
    _fins(rig, cx + 1, cy - 6, 14 + p.wind * 4, 7, "purple", 1.2, lean=-6)
    rig.limb(cx - 13, cy + 1, cx - 2, cy, 2.6, 7.6, "steel", z=1.5)
    rig.limb(cx - 2, cy, cx + 11, cy, 7.6, 5.4, "steel", z=1.51)
    rig.limb(cx - 9, cy + 4, cx + 11, cy + 4, 1.6, 2.6, "bone", z=1.6)
    rig.poly([(cx + 3, cy + 3), (cx - 6, cy + 13 + beat * 0.4), (cx + 8, cy + 5)], "cloth_blue", z=1.9)
    a = -p.wind * 0.7 + p.hit * 0.1
    rig.poly([(cx + 13, cy - 3), (cx + 13 + math.cos(a) * 23, cy - 1 + math.sin(a) * 23), (cx + 13, cy + 1.6)], "bone", z=1.8)
    rig.line([(cx + 12, cy + 4), (cx + 17, cy + 3)], "black")
    _eye(rig, cx + 10, cy - 2, "amber", 1.6)
    _arc(rig, cx + 6, cy, 31, -0.8, 0.35, 5, "cyan", k=p.smear)


def hermit(rig, p):
    """Poustevníček: krab, který bydlí v cizí helmici."""
    cx, cy = 26 + p.hit * 7 - p.wind * 3, 46 - p.b + p.down * 6
    for k in range(3):
        for far in (1, 0):
            dx, up = _foot(p, k * 2 + far * 3, 3, 3)
            x = cx + 1 + k * 5 + far * 2
            rig.limb(x, cy + 6, x + 3 + dx, cy + 3 - up, 1.7, 1.4, "magma", z=0.4 if far else 2.4)
            rig.limb(x + 3 + dx, cy + 3 - up, x + 5 + dx, 59 - up, 1.4, 0.5, "magma", z=0.41 if far else 2.41)
    rig.blob([(cx + 7, cy + 3, 6.4), (cx + 12, cy + 2, 5)], "magma", z=1.4)
    rig.poly([(cx + 9, cy + 7), (cx - 16, cy + 9), (cx - 18, cy - 5), (cx - 10, cy - 16), (cx + 1, cy - 16), (cx + 10, cy - 7)], "steel", z=2)
    rig.poly([(cx + 3, cy + 7), (cx + 4, cy - 6), (cx + 10, cy - 7), (cx + 9, cy + 7)], "stone_dark", z=2.05)
    rig.limb(cx - 17, cy + 7, cx + 9, cy + 6, 1.7, 1.7, "gold", z=2.2)
    rig.limb(cx - 4, cy - 15, cx - 3, cy + 5, 1.5, 1.5, "gold", z=2.15)
    rig.blob([(cx - 7, cy - 19, 4), (cx - 13, cy - 17, 4), (cx - 18, cy - 12 + math.sin(p.w), 3.4)], "red", z=1.8)
    for s in (0, 1):
        x = cx + 11 + s * 4
        rig.limb(x, cy, x + 1, cy - 9 + math.sin(p.w + s), 1.2, 1, "magma", z=2.5)
        _eye(rig, x + 1, cy - 10 + math.sin(p.w + s), "white", 1.5)
    gx, gy = cx + 21 + p.hit * 4 - p.wind * 4, cy + 1 - p.wind * 14
    rig.limb(cx + 12, cy + 3, gx - 2, gy + 2, 2.4, 2.4, "magma", z=2.6)
    gap = 2 + p.wind * 5 - p.hit * 1.4
    rig.ellipse(gx, gy, 5, 4.6, "magma", z=2.7)
    for s in (-1, 1):
        rig.limb(gx + 2, gy + s * 2, gx + 9, gy + s * gap, 2.6, 0.7, "magma", z=2.75)
    if p.smear:
        _dust(rig, gx + 10, gy, 1, "white")


# ===================================================================== písek

def mummy(rig, p):
    """Mumie: rozmotané obinadlo vlaje a šlehá."""
    cx, cy = _body(rig, p, "paper", "paper", by=37, wide=7.6, tall=10, legs="paper", foot="paper", stride=4)
    hx, hy = cx + 4, cy - 17 + p.wind + p.hit * 2
    rig.ellipse(hx, hy, 6.8, 7.4, "paper", z=2.2)
    for k in range(5):
        y = cy - 8 + k * 5
        rig.line([(cx - 7, y + 2), (cx + 8, y - 1.6)], "rust")
    for k in range(3):
        rig.line([(hx - 6, hy - 4 + k * 4), (hx + 6, hy - 5.4 + k * 4)], "rust")
    rig.poly([(hx, hy - 3), (hx + 7, hy - 3.6), (hx + 7, hy + 0.6), (hx, hy + 1)], "stone_dark", z=2.3)
    rig.ellipse(hx + 4, hy - 1.2, 1.6, 1.4, "lime", z=2.4, glow=True)
    pts = [(hx - 5, hy - 2)] + [(hx - 8 - k * 4, hy - 3 + k * 2.4 + math.sin(p.w + k) * 2.6) for k in range(4)]
    _trail(rig, pts, 1.6, 0.8, "paper", 0.7)
    for far in (1, 0):
        reach = 15 + p.hit * 6 - p.wind * 8
        x, y = cx + reach - far * 2, cy - 7 + far * 3 + math.sin(p.w + far) * 1.4 - p.wind * 9
        rig.limb(cx + 3, cy - 6, x, y, 2.9, 2.3, "paper", z=1.2 if far else 3)
        for k in (-1, 0, 1):
            rig.limb(x, y, x + 4, y + k * 1.8, 1, 0.5, "paper", z=1.25 if far else 3.1)
        if not far:
            lash = [(x, y + 1)] + [(x + (3 + p.hit * 7) * k * 0.9, y + 4 * k * (1 - p.hit) + math.sin(p.w + k) * 2) for k in range(1, 5)]
            _trail(rig, lash, 1.5, 0.6, "bone", 3.2)
    if p.smear:
        _dust(rig, x + 25, y, 1, "gold")


def scarab(rig, p):
    """Zlatý skarab: valí před sebou sluneční kouli."""
    cx, cy = 21 + p.hit * 5 - p.wind * 3, 44 - p.b + p.down * 6
    for k in range(3):
        for far in (1, 0):
            dx, up = _foot(p, k * 2 + far * 3, 3.4, 2.6)
            x = cx - 8 + k * 7 + far * 2
            rig.limb(x, cy + 5, x - 2 + k * 2 + dx, 59 - up, 1.8, 0.8, "stone_dark", z=0.4 if far else 2.6)
    rig.ellipse(cx - 3, cy, 14, 11.5, "teal", z=1.5)
    rig.limb(cx - 6, cy - 11, cx - 1, cy + 8, 1, 1, "gold", z=1.6)
    for k in range(3):
        rig.line([(cx - 14 + k * 3, cy - 5 + k * 3), (cx - 7 + k * 2, cy - 7 + k * 4)], "yellow")
    rig.ellipse(cx + 8, cy + 1, 6.4, 7.6, "gold", z=1.7)
    hx, hy = cx + 14, cy + 1
    rig.ellipse(hx, hy, 4.6, 4.8, "stone_dark", z=1.9)
    for k in range(4):
        rig.limb(hx + 1, hy - 3, hx + 1 + k * 2.6, hy - 9 + k * 1.4, 1.3, 0.4, "gold", z=1.85)
    _eye(rig, hx + 1.6, hy - 0.6, "red", 1.1)
    r = 9.4 + p.wind * 1.6
    bx, by = cx + 27 + p.hit * 13, 50 - p.wind * 4
    rig.ellipse(bx, by, r, r, "magma", z=2.2)
    rig.ellipse(bx, by, r * 0.6, r * 0.6, "amber", z=2.3, glow=True)
    for k in range(8):
        a = p.w + p.hit * 3 + k / 8 * TAU
        rig.poly([(bx + math.cos(a - 0.2) * r, by + math.sin(a - 0.2) * r), (bx + math.cos(a) * (r + 4), by + math.sin(a) * (r + 4)), (bx + math.cos(a + 0.2) * r, by + math.sin(a + 0.2) * r)], "gold", z=2.1)


def vulture(rig, p):
    """Sup: holý krk, límec z peří, shrbený nad kořistí."""
    cx, cy = 26 + p.hit * 8 - p.wind * 4, 36 - p.b - p.wind * 5 + p.down * 15
    for x, ph, z in ((4, math.pi, 0.5), (-1, 0.0, 1.4)):
        dx, up = _foot(p, ph, 4, 4)
        rig.limb(cx + x, cy + 9, cx + x + dx, 57 - up - p.wind * 3, 2, 1.3, "flesh", z=z)
        for k in (-1, 0, 1):
            rig.limb(cx + x + dx, 57 - up - p.wind * 3, cx + x + dx + 4 - abs(k), 58.6 + k * 0.7 - up - p.wind * 3, 1, 0.4, "stone_dark", z=z + 0.02)
    _wing(rig, cx + 1, cy - 5, 14 + p.wind * 12, "stone_dark", p, 0.8, side=-1, deg=0.3 + p.wind)
    rig.poly([(cx - 5, cy - 2), (cx - 17, cy + 15), (cx - 10, cy + 14), (cx - 6, cy + 17), (cx + 2, cy + 7)], "stone_dark", z=1)
    rig.blob([(cx - 3, cy + 2, 9.6), (cx + 3, cy - 4, 8.6)], "fur", z=1.5)
    _wing(rig, cx - 2, cy - 5, 13 + p.wind * 13, "stone_dark", p, 2.6, deg=0.3 + p.wind)
    rig.blob([(cx + 5, cy - 9, 4.4), (cx + 9, cy - 6, 4.4), (cx + 10, cy - 1, 4)], "bone", z=2)
    hx, hy = cx + 19 + p.hit * 4 - p.wind * 4, cy - 10 + p.hit * 9 + math.sin(p.w)
    _trail(rig, [(cx + 8, cy - 6), (cx + 14, cy - 13 + p.hit * 5), (hx, hy)], 3, 2.6, "flesh", 2.2)
    rig.ellipse(hx + 1, hy, 4.2, 3.8, "red", z=2.7)
    rig.poly([(hx + 3, hy - 2.6), (hx + 11, hy - 1), (hx + 12, hy + 6), (hx + 8, hy + 2.6), (hx + 3, hy + 2.6)], "bone", z=2.8)
    _eye(rig, hx + 2, hy - 1, "amber", 1)
    _arc(rig, hx - 4, hy, 17, -0.8, 0.8, 5, "white", k=p.smear)


def cactus(rig, p):
    """Kaktusák: boxerské ruce plné trnů a kytka na hlavě."""
    cx, cy = 28 + p.hit * 5 - p.wind * 3, 38 - p.b * 0.7 + p.down * 11
    sway = math.sin(p.w) * 1.6
    for x, ph in ((-4, 0.0), (5, math.pi)):
        dx, up = _foot(p, ph, 3, 3)
        rig.ellipse(cx + x + dx, 58 - up, 4.4, 2.4, "moss", z=0.8)
    rig.limb(cx, 52, cx + sway, cy - 13, 9, 8.4, "slime", z=1.5)
    for k in range(3):
        rig.line([(cx - 5 + k * 5, 54), (cx - 5 + k * 5 + sway, cy - 15)], "forest")
    for k in range(9):
        s = -1 if k % 2 else 1
        y = 50 - k * 3.8
        rig.limb(cx + s * 8.4, y, cx + s * 12.6, y - 1.4, 0.8, 0.3, "bone", z=1.4)
    a1, b1 = cx - 17, cy - 2 + sway
    _trail(rig, [(cx - 7, cy + 4), (a1, b1 + 4), (a1 - 1, b1 - 8)], 3.8, 3.8, "slime", 1.2)
    gx, gy = cx + 17 + p.hit * 10 - p.wind * 9, cy - 2 - p.wind * 4 + p.hit * 2
    _trail(rig, [(cx + 6, cy + 3), (cx + 13 - p.wind * 4, cy + 6), (gx, gy)], 3.8, 4.4, "slime", 2.6)
    rig.ellipse(gx + 1, gy - 1, 6.4, 6, "slime", z=2.8)
    for k in range(7):
        a = -2 + k * 0.6
        rig.limb(gx + 1 + math.cos(a) * 5, gy - 1 + math.sin(a) * 5, gx + 1 + math.cos(a) * 10, gy - 1 + math.sin(a) * 9.6, 0.9, 0.3, "bone", z=2.75)
    _eye(rig, cx + 1 + sway, cy - 9, "red", 1.4)
    _eye(rig, cx + 7 + sway, cy - 9, "red", 1.4)
    rig.poly([(cx, cy - 4), (cx + 9, cy - 4.6), (cx + 7, cy - 1 + p.wind * 2), (cx + 2, cy - 1 + p.wind * 2)], "stone_dark", z=2.2)
    for k in range(5):
        a = -math.pi * (k + 0.5) / 5
        rig.ellipse(cx + sway + math.cos(a) * 5, cy - 21 + math.sin(a) * 4, 2.9, 2.6, "purple", z=2.3)
    rig.ellipse(cx + sway, cy - 21, 2.4, 2.2, "gold", z=2.4, glow=True)
    if p.smear:
        _dust(rig, gx + 9, gy, 1.1, "white", 6)


def sandworm(rig, p):
    """Písečný červ: vyráží z duny kruhovou tlamou."""
    cx = 26
    rise = 1 - p.down * 0.75
    hx, hy = cx + 10 + p.hit * 13 - p.wind * 7 + math.sin(p.w) * 2, 59 - (39 + p.wind * 4 - p.hit * 9) * rise - p.b
    mid = (cx - 5 - p.wind * 4 + math.sin(p.w + 1) * 1.6, 59 - 24 * rise)
    for k in range(9):
        t = k / 8
        x = (1 - t) ** 2 * cx + 2 * t * (1 - t) * (mid[0] - 6) + t * t * hx
        y = (1 - t) ** 2 * 59 + 2 * t * (1 - t) * (mid[1] - 8) + t * t * hy
        rig.ellipse(x, y, 10.5 - t * 1.6, 7, "fur_warm" if k % 2 else "leather", z=1 + k * 0.05)
    gape = 7 + p.wind * 2.6 + p.hit * 1.5
    rig.ellipse(hx + 4, hy, gape * 0.8, gape + 2, "flesh", z=2)
    rig.ellipse(hx + 5, hy, gape * 0.62, gape, "stone_dark", z=2.1)
    for k in range(9):
        a = k / 9 * TAU + p.w * 0.2
        x, y = hx + 5 + math.cos(a) * gape * 0.62, hy + math.sin(a) * gape
        rig.limb(x, y, x + (hx + 5 - x) * 0.5, y + (hy - y) * 0.5, 1.4, 0.3, "bone", z=2.2)
    rig.ellipse(hx + 5, hy, 2, 2.4, "amber", z=2.15, glow=True)
    rig.poly([(cx - 20, 60), (cx - 12, 54), (cx - 3, 56), (cx + 7, 53), (cx + 14, 56), (cx + 21, 60)], "gold", z=2.6)
    for k in range(3):
        rig.spark(cx - 14 + k * 13, 51 - (p.b * 4 + k * 3) % 7, "gold", 2)
    if p.smear:
        _dust(rig, hx + 14, hy + 2, 1.2, "gold", 6)


def jackal(rig, p):
    """Šakal Anubis: štíhlý, zlaté náramky, obří uši a srpová hůl na zádech."""
    cx, cy = _quad(rig, p, "stone_dark", by=39, half=10, back=5.4, front=6.8, leg=2.8, paw=1.4, lunge=11, reach=7.5)
    for x in (-8, 13):
        rig.limb(cx + x - 1.6, 53, cx + x + 2.6, 53, 1.3, 1.3, "gold", z=3.3)
    s = math.sin(p.w) * 2
    _trail(rig, [(cx - 11, cy - 2), (cx - 18, cy + 3 + s), (cx - 20, cy + 12 + s)], 2, 1, "stone_dark", 0.9)
    rig.poly([(cx - 6, cy - 6), (cx + 6, cy - 7), (cx + 5, cy + 3), (cx - 5, cy + 4)], "gold", z=1.8)
    rig.poly([(cx - 4, cy - 5), (cx + 4, cy - 6), (cx + 3, cy + 1), (cx - 3, cy + 2)], "cloth_blue", z=1.85)
    hx, hy = cx + 16, cy - 13 + p.wind * 4 + p.hit * 4
    rig.limb(cx + 8, cy - 3, hx - 1, hy + 1, 5, 3.8, "stone_dark", z=1.9)
    rig.limb(cx + 9, cy - 7, cx + 14, cy - 2, 1.8, 1.8, "gold", z=2)
    for x, z in ((-3, 2.0), (1, 2.6)):
        rig.poly([(hx + x - 2.4, hy - 2), (hx + x - 3, hy - 16), (hx + x + 2.6, hy - 3)], "stone_dark", z=z)
        rig.limb(hx + x - 1, hy - 5, hx + x - 2, hy - 12, 0.9, 0.4, "gold", z=z + 0.02)
    rig.ellipse(hx, hy, 5.4, 4.6, "stone_dark", z=2.3)
    rig.limb(hx + 2, hy + 1, hx + 13, hy + 3, 3.4, 1.5, "stone_dark", z=2.4)
    _teeth(rig, [(hx + 8, hy + 4.4, 1), (hx + 12, hy + 4, 1)], z=2.35, size=1.3 + p.wind)
    _eye(rig, hx + 3, hy - 1, "gold", 1.2)
    _arc(rig, cx + 14, cy - 5, 17, -1.0, 0.8, 5, "gold", k=p.smear)


# ===================================================================== bažina

def leech(rig, p):
    """Obří pijavice: leskne se, vzpřímí se a přisaje kulatou tlamou."""
    arch = math.sin(p.w) * 5 * (0.3 + p.walk)
    hx, hy = 42 + p.hit * 13 - p.wind * 13, 45 - p.wind * 15 + p.hit * 2 + p.down * 9
    pts = [(9, 57), (15, 53 - arch * 0.5), (23, 50 - arch + p.down * 4), (32 - p.wind * 3, 49 - p.wind * 5 + arch * 0.3 + p.down * 5), (hx, hy)]
    _trail(rig, pts, 5, 8, "red", 1)
    _trail(rig, [(x, y - 4) for x, y in pts], 1.4, 2, "magma", 1.6)
    for k, (x, y) in enumerate(pts[1:]):
        rig.ellipse(x - 2, y + 1, 1.6, 1.4, "gold", z=1.7)
    r = 7 + p.wind * 2 + p.hit * 2
    rig.ellipse(hx + 4, hy + 1, r * 0.7, r, "flesh", z=2)
    rig.ellipse(hx + 5, hy + 1, r * 0.48, r * 0.72, "stone_dark", z=2.1)
    for k in range(7):
        a = k / 7 * TAU
        x, y = hx + 5 + math.cos(a) * r * 0.48, hy + 1 + math.sin(a) * r * 0.72
        rig.limb(x, y, x + (hx + 5 - x) * 0.5, y + (hy + 1 - y) * 0.5, 1.1, 0.3, "bone", z=2.2)
    for k in range(3):
        rig.ellipse(hx - 4 - k * 3, hy - 6 + k * 0.6, 1.3, 1.3, "lime", z=2.3, glow=True)
    if p.smear:
        _dust(rig, hx + 13, hy + 1, 1, "red", 6)


def mosquito(rig, p):
    """Komár: nafouklé rudé břicho, nitkové nohy, sosák jako jehla."""
    cx, cy = 27 + p.hit * 9 - p.wind * 4, 30 - p.b * 2 + math.sin(p.w * 2) * 1.4 + p.down * 24
    beat = math.sin(p.w * 4)
    for k in (0, 1):
        rig.ellipse(cx - 9 + k * 4, cy - 12 - beat * 3, 4, 12, "ice", z=0.7 if k else 2.7, rot=-0.95 + beat * 0.3 + k * 0.4)
    full = 1 + p.b * 0.15 + p.hit * 0.3
    _trail(rig, [(cx - 3, cy + 1), (cx - 9, cy + 6), (cx - 14, cy + 12)], 4, 5.6 * full, "red", 1.4)
    rig.ellipse(cx - 13, cy + 10, 2.6, 2.4, "flesh", z=1.6)
    rig.ellipse(cx, cy, 6, 5.6, "stone", z=1.8)
    for k in range(4):
        x = cx - 4 + k * 3
        kx, ky = x - 7 + k * 5, cy + 7 + (k % 2) * 2
        rig.limb(x, cy + 3, kx, ky, 0.9, 0.8, "stone_dark", z=1.3 + (k % 2) * 1.2)
        rig.limb(kx, ky, kx - 2 + k + math.sin(p.w + k) * 2, cy + 22, 0.8, 0.5, "stone_dark", z=1.3 + (k % 2) * 1.2)
    hx, hy = cx + 8, cy - 2 + p.wind * 2
    rig.ellipse(hx, hy, 4.4, 4.2, "stone_dark", z=2)
    rig.ellipse(hx + 1.6, hy - 1, 2.4, 2.8, "red", z=2.1, glow=True)
    a = 0.55 - p.wind * 0.5 - p.hit * 0.25
    rig.limb(hx + 3, hy + 2, hx + 3 + math.cos(a) * 17, hy + 2 + math.sin(a) * 17, 1.2, 0.4, "bone", z=2.2)
    for k in (0, 1):
        rig.limb(hx, hy - 3, hx + 6 + k * 3, hy - 9 + k * 3, 0.8, 0.4, "fur", z=1.95)
    if p.smear:
        _dust(rig, hx + 21, hy + 8, 0.9, "red", 5)


def hag(rig, p):
    """Bažinná babice: shrbená, křivý nos, kotlík plný jedu a hůl s lebkou."""
    cx, cy = 26 + p.hit * 4 - p.wind * 3, 40 - p.b + p.down * 11
    sw = math.sin(p.w) * 2
    rig.poly([(cx - 7, cy - 9), (cx + 5, cy - 9), (cx + 10, cy + 8), (cx + 13 + sw, 59.4), (cx + 6, 57), (cx + 1 + sw, 59.6), (cx - 5, 57), (cx - 11 + sw, 59.4), (cx - 15, cy + 7)], "shadow", z=1.4)
    rig.blob([(cx - 8, cy - 6, 8), (cx - 3, cy - 9, 7)], "shadow", z=1.5)
    for k in range(3):
        rig.poly([(cx - 10 + k * 7, cy + 5), (cx - 5 + k * 7, cy + 4), (cx - 6 + k * 7, cy + 10), (cx - 11 + k * 7, cy + 10)], ("moss", "red", "leather")[k], z=1.6)
    hx, hy = cx + 7, cy - 13 + p.wind * 2
    for k in range(6):
        rig.limb(hx - 3, hy - 3, hx - 12 + k * 1.6 + sw * 0.6, hy + 2 + k * 2.6, 1.6, 0.6, "bone", z=1.8)
    rig.ellipse(hx, hy, 6, 6.4, "slime", z=2.1)
    rig.limb(hx + 4, hy, hx + 13, hy + 4, 2.2, 1, "slime", z=2.3)
    rig.ellipse(hx + 8, hy + 1, 1, 1, "red", z=2.4)
    rig.limb(hx + 2, hy + 6, hx + 8, hy + 7, 2, 1, "slime", z=2.2)
    _eye(rig, hx + 3, hy - 1.6, "lime", 1.4)
    rig.poly([(hx - 7, hy - 4), (hx + 7, hy - 5), (hx - 1, hy - 12), (hx - 8, hy - 19)], "shadow", z=2.6)
    x, y, a = _arm(rig, p, cx + 2, cy - 6, 2.6, "shadow", "slime", swing=0.7, rest=(12, 7))
    rig.limb(x - p.wind * 2 + p.hit * 3, y - 16, x - p.hit * 4, y + 14, 1.5, 1.2, "wood", z=3.1)
    tx, ty = x - p.wind * 2 + p.hit * 3, y - 19
    rig.ellipse(tx, ty, 4.4, 4, "bone", z=3.2)
    rig.rect(tx - 1.6, ty + 3, tx + 2.6, ty + 5.6, "bone", z=3.15)
    for s in (-1, 2):
        rig.ellipse(tx + s, ty, 1.2, 1.3, "lime", z=3.3, glow=True)
    g = p.wind * 4 + p.hit * 5
    if g > 1:
        rig.ellipse(tx + 2 + p.hit * 9, ty - 1, g, g, "lime", z=3.4, glow=True)
        _dust(rig, tx + 2 + p.hit * 9, ty, 1.1, "lime", 6)


def eel(rig, p):
    """Elektrický úhoř: stočený do S, po těle běží výboje."""
    hx, hy = 40 + p.hit * 13 - p.wind * 9, 29 + p.hit * 9 - p.b + p.down * 25
    pts = []
    for k in range(9):
        t = k / 8
        x = 10 + t * (hx - 12) + math.sin(t * 5 + p.w) * 7 * (1 - t * 0.6) * (1 - p.hit * 0.5)
        y = 57 - t * (57 - hy) + math.sin(t * 6.4 + p.w * 0.5) * 3
        pts.append((x, y))
    pts.append((hx, hy))
    _trail(rig, [(x - 1, y - 4.6) for x, y in pts], 2, 3.2, "gold", 0.9)
    _trail(rig, pts, 2.6, 6.6, "cloth_blue", 1.2)
    _trail(rig, [(x + 1.6, y + 2.6) for x, y in pts[2:]], 1, 2.4, "teal", 1.6)
    rig.ellipse(hx + 1, hy, 7, 6, "cloth_blue", z=2)
    jaw = 1 + p.wind * 2.4 + p.hit * 3
    rig.poly([(hx + 2, hy - 4), (hx + 14, hy - 1), (hx + 4, hy + 2)], "cloth_blue", z=2.2)
    rig.poly([(hx + 2, hy + 1), (hx + 12, hy + 2 + jaw), (hx + 1, hy + 5)], "cloth_blue", z=2.1)
    _teeth(rig, [(hx + 7, hy + 0.6, 1), (hx + 10.4, hy, 1)], z=2.15, size=1.5)
    _eye(rig, hx + 3, hy - 2, "amber", 1.4)
    n = 3 + int(p.wind * 4)
    for k in range(n):
        x, y = pts[(k * 2 + int(p.w * 2)) % 9]
        rig.line([(x, y - 6), (x + 3, y - 9), (x + 1, y - 10), (x + 5, y - 14)], "yellow")
    if p.smear:
        rig.poly([(hx + 13, hy), (hx + 19, hy - 5), (hx + 18, hy), (hx + 26, hy - 2), (hx + 17, hy + 6), (hx + 18, hy + 2)], "gold", z=4, glow=True)


def mudman(rig, p):
    """Bahňák: teče a zase se slévá, v bahně má kosti a boty těch před tebou."""
    cx, cy = 28 + p.hit * 6 - p.wind * 4, 40 - p.b + p.down * 13
    ooze = math.sin(p.w) * 2
    rig.ellipse(cx, 57, 18 + ooze, 3.4, "leather", z=0.9)
    rig.blob([(cx, 51, 10), (cx - 1, cy, 11.5), (cx + 1, cy - 9, 9.5)], "leather", z=1.4)
    for k in range(5):
        x = cx - 9 + k * 4.6
        rig.limb(x, cy + 3, x + ooze * 0.3, cy + 11 + (k * 3 + ooze) % 6, 2.2, 1.3, "leather", z=1.6)
    rig.limb(cx - 7, cy + 5, cx + 1, cy + 9, 1.3, 1.3, "bone", z=1.8)
    for x, y in ((-8, 4), (-7.6, 6.4), (1.4, 8), (2, 10.4)):
        rig.ellipse(cx + x, cy + y, 1.5, 1.4, "bone", z=1.85)
    rig.blob([(cx - 4, cy - 17, 3.4), (cx - 8, cy - 14, 3)], "moss", z=1.7)
    for s, r in ((0, 2.4), (7, 1.8)):
        _eye(rig, cx + s, cy - 10, "amber", r)
    rig.ellipse(cx + 4, cy - 2, 6, 2.4 + p.wind * 3 + p.hit * 2, "stone_dark", z=1.9)
    for far in (1, 0):
        gx, gy = cx + 18 - far * 5 + p.hit * 8 - p.wind * 12, cy + 7 - p.wind * 22 + far * 2 + p.hit * 2
        _trail(rig, [(cx + 6 - far * 4, cy - 3), ((cx + gx) / 2 + 4, (cy + gy) / 2 - 1), (gx, gy)], 4.4, 5.4, "leather", 1.0 if far else 2.6)
        for k in range(3):
            rig.limb(gx - 3 + k * 3, gy + 3, gx - 3 + k * 3, gy + 8 + (k + ooze) % 3, 1.7, 0.8, "leather", z=0.99 if far else 2.55)
    if p.smear:
        _dust(rig, cx + 28, 56, 1.3, "gold", 7)


def flytrap(rig, p):
    """Masožravka: čelisti s trny na ohebném krku, kořeny chodí."""
    x0 = 24
    hx, hy = 32 + p.hit * 14 - p.wind * 9 + math.sin(p.w) * 1.6, 25 - p.b + p.hit * 6 + p.down * 26
    for k in range(5):
        dx, up = _foot(p, k * 1.3, 3, 2.4)
        rig.limb(x0, 53, x0 - 13 + k * 6.5 + dx, 59 - up, 2.4, 0.8, "wood", z=0.7 + (k % 2) * 0.2)
    _trail(rig, [(x0, 54), (x0 - 8 - p.wind * 4, 45), (x0 - 4 - p.wind * 3, 34 + p.down * 14), (hx, hy)], 4.4, 3, "moss", 1.2)
    for s in (-1, 1):
        w = math.sin(p.w + s) * 2
        rig.poly([(x0 - 3, 47), (x0 + s * 11, 38 + w), (x0 + s * 20 - 2, 44 + w), (x0 + s * 9, 50)], "slime", z=1.0 if s < 0 else 1.6)
    gape = 0.28 + p.wind * 0.45 - p.hit * 0.22 + 0.06 * math.sin(p.w)
    for s, z in ((1, 1.9), (-1, 2.2)):
        a = s * gape
        ca, sa = math.cos(a), math.sin(a)
        def at(u, v):
            return hx + u * ca - v * sa, hy + u * sa + v * ca
        rig.poly([at(-4, 0), at(-2, s * 7), at(7, s * 10), at(17, s * 7), at(22, 0)], "slime", z=z)
        rig.poly([at(0, 0), at(7, s * 4.4), at(16, s * 3.4), at(20, 0)], "red", z=z + 0.02)
        for k in range(6):
            u = 4 + k * 3.4
            rig.limb(*at(u, 0), *at(u + 1, -s * 5), 1, 0.3, "bone", z=z + 0.04)
        for k in range(3):
            rig.dot(*at(4 + k * 5, s * 7), "forest")
    for k in range(3):
        rig.spark(hx + 12 + k * 3, hy + 11 + (p.b * 6 + k * 4) % 11, "lime", 1)
    if p.smear:
        _dust(rig, hx + 23, hy, 1, "white", 6)


# ===================================================================== temno

def zombie(rig, p):
    """Umrlec: jedna ruka natažená, druhou nese; v hlavě sekyra."""
    cx, cy = _body(rig, p, "cloth_blue", "slime", by=38, wide=7.6, tall=9.6, legs="leather", foot="stone_dark", stride=4)
    rig.poly([(cx + 1, cy + 1), (cx + 7, cy), (cx + 5, cy + 7), (cx + 1, cy + 7)], "red", z=1.7)
    for k in range(3):
        rig.line([(cx + 2, cy + 2 + k * 2), (cx + 6, cy + 1.4 + k * 2)], "mist")
    hx, hy = cx + 5 + math.sin(p.w) * 1, cy - 16 + p.hit * 2 + p.wind * 2
    rig.ellipse(hx, hy, 7, 7.2, "slime", z=2.1)
    rig.poly([(hx - 7, hy - 1), (hx - 5, hy - 8), (hx + 3, hy - 8), (hx - 2, hy - 3)], "stone_dark", z=2.2)
    _eye(rig, hx + 3, hy - 1.6, "white", 1.8)
    rig.ellipse(hx + 6.6, hy - 0.6, 1.1, 1.1, "stone_dark", z=2.3)
    rig.poly([(hx + 1, hy + 3), (hx + 7, hy + 2.6), (hx + 6, hy + 6 + p.wind * 2 + p.hit * 2), (hx + 2, hy + 6 + p.wind * 2)], "stone_dark", z=2.3)
    _teeth(rig, [(hx + 3, hy + 3, 1), (hx + 6, hy + 3, 1)], z=2.4, size=1.1)
    rig.limb(hx - 2, hy - 7, hx - 12, hy - 14, 1.3, 1.2, "wood", z=2.5)
    rig.poly([(hx - 3, hy - 10), (hx + 3, hy - 12), (hx + 2, hy - 3), (hx - 3, hy - 5)], "steel", z=2.6)
    ax, ay = cx + 17 + p.hit * 6 - p.wind * 9, cy - 7 - p.wind * 10 + math.sin(p.w) * 1.4
    rig.limb(cx + 3, cy - 5, cx + 9 - p.wind * 3, cy - 6 - p.wind * 5, 3, 2.6, "cloth_blue", z=3)
    rig.limb(cx + 9 - p.wind * 3, cy - 6 - p.wind * 5, ax, ay, 2.2, 2, "slime", z=3.01)
    for k in (-1, 0, 1):
        rig.limb(ax, ay, ax + 5, ay + k * 2.4, 1.1, 0.5, "slime", z=3.1)
    bx, by = cx - 9, cy + 4 + math.sin(p.w) * 2
    rig.limb(cx - 5, cy - 5, bx, by, 2.8, 2.2, "cloth_blue", z=1.2)
    rig.limb(bx, by + 1, bx - 3, by + 11, 2.2, 1.6, "slime", z=1.1)
    rig.ellipse(bx, by, 1.8, 1.6, "bone", z=1.25)
    for k in range(3):
        _arc(rig, cx + 10, cy - 8 + k * 5, 18, -0.9, 0.6, 2, "lime", k=p.smear)


def vampire(rig, p):
    """Upír: plášť s rudou podšívkou jako křídla, bledá tvář a drápy."""
    fly = 3 + math.sin(p.w) * 1.6
    cx, cy = 28 + p.hit * 10 - p.wind * 5, 36 - fly - p.b + p.down * 17
    spread = 10 + p.wind * 9 + p.hit * 3 + math.sin(p.w) * 1.5
    rig.poly([(cx - 3, cy - 11), (cx - spread - 7, cy - 14 - p.wind * 7), (cx - spread - 5, cy + 5), (cx - spread, cy + 2), (cx - 10, cy + 17), (cx - 6, cy + 13), (cx - 1, cy + 21), (cx + 4, cy + 13), (cx + 7, cy + 15), (cx + 6, cy - 10)], "shadow", z=0.8)
    rig.poly([(cx - 2, cy - 9), (cx - spread - 3, cy - 10 - p.wind * 6), (cx - spread - 1, cy), (cx - 8, cy + 11), (cx, cy + 14), (cx + 4, cy + 8)], "red", z=0.9)
    rig.limb(cx - 1, cy + 7, cx - 2, cy + 20, 3.4, 1.6, "stone_dark", z=1.2)
    rig.limb(cx + 3, cy + 7, cx + 4, cy + 19, 3.2, 1.6, "stone_dark", z=1.3)
    rig.blob([(cx, cy + 3, 6.4), (cx + 1, cy - 4, 6.8)], "stone_dark", z=1.5)
    rig.poly([(cx + 1, cy - 9), (cx + 6, cy - 9), (cx + 5, cy + 2), (cx + 2, cy + 2)], "bone", z=1.6)
    rig.ellipse(cx + 4, cy - 8, 1.6, 1.4, "red", z=1.7, glow=True)
    hx, hy = cx + 4, cy - 17 + p.hit * 2
    for s in (-1, 1):
        rig.poly([(cx + 2, cy - 8), (cx + 2 + s * 9, cy - 11), (cx + 2 + s * 10, cy - 21), (cx + 2 + s * 5, cy - 13)], "red", z=1.8)
    rig.ellipse(hx, hy, 6, 6.8, "bone", z=2.1)
    rig.poly([(hx - 7, hy + 1), (hx - 6, hy - 8), (hx + 4, hy - 8), (hx + 6.4, hy - 3), (hx + 2, hy - 4), (hx - 1, hy - 5), (hx - 3, hy)], "stone_dark", z=2.2)
    rig.poly([(hx - 5, hy), (hx - 9, hy - 5), (hx - 3, hy - 2)], "bone", z=2.25)
    _eye(rig, hx + 3, hy - 0.8, "red", 1.2)
    _teeth(rig, [(hx + 2.4, hy + 4, 1), (hx + 5.4, hy + 4, 1)], z=2.4, size=1.2 + p.wind * 0.6)
    x, y, _ = _arm(rig, p, cx + 3, cy - 6, 2.6, "stone_dark", "bone", rest=(11, 2))
    for k in range(4):
        a = -0.7 + k * 0.4
        rig.limb(x, y, x + math.cos(a) * 6, y + math.sin(a) * 6, 1, 0.3, "bone", z=3.4)
        _arc(rig, cx + 8, cy - 9 + k * 4, 21, -0.8, 0.5, 1.8, "red", k=p.smear)


def lich(rig, p):
    """Černokněžník: korunovaná lebka, rouchem prosvítají žebra, čaruje oběma rukama."""
    cx, cy = 28 + p.hit * 4 - p.wind * 3, 37 - p.b * 1.6 - 2 + p.down * 15
    sw = math.sin(p.w) * 2
    rig.poly([(cx - 7, cy - 10), (cx + 7, cy - 10), (cx + 10, cy + 8), (cx + 13 + sw, cy + 21), (cx + 6, cy + 16), (cx + 2 + sw, cy + 22), (cx - 4, cy + 16), (cx - 11 + sw, cy + 21), (cx - 10, cy + 6)], "purple", z=1.4)
    rig.poly([(cx - 2, cy - 9), (cx + 6, cy - 9), (cx + 7, cy + 5), (cx - 1, cy + 6)], "stone_dark", z=1.5)
    for k in range(4):
        rig.limb(cx - 1, cy - 6 + k * 3, cx + 6, cy - 6.6 + k * 3, 1, 0.8, "bone", z=1.6)
    rig.limb(cx - 10, cy - 9, cx - 5, cy - 11, 3.4, 3, "gold", z=1.8)
    rig.limb(cx + 5, cy - 11, cx + 10, cy - 9, 3, 3.4, "gold", z=1.8)
    hx, hy = cx + 3, cy - 18 + p.wind
    rig.ellipse(hx, hy, 7, 6.8, "bone", z=2.1)
    rig.rect(hx - 1, hy + 4, hx + 6, hy + 8 + p.hit * 2, "bone", z=2.05)
    for s in (0, 5):
        rig.ellipse(hx + s, hy, 2.2, 2.5, "stone_dark", z=2.3)
        rig.ellipse(hx + s + 0.3, hy + 0.2, 1.2, 1.3, "cyan", z=2.4, glow=True)
    for k in range(3):
        rig.line([(hx + k * 2, hy + 5), (hx + k * 2, hy + 8)], "night")
    rig.poly([(hx - 7, hy - 4), (hx - 9, hy - 14), (hx - 4, hy - 9), (hx - 1, hy - 17), (hx + 2, hy - 9), (hx + 7, hy - 13), (hx + 7, hy - 4)], "gold", z=2.5)
    rig.ellipse(hx, hy - 7, 1.6, 1.8, "pink", z=2.6, glow=True)
    for far in (1, 0):
        x, y = cx + 14 - far * 4 + p.hit * 6 - p.wind * 5, cy - 2 - far * 8 - p.wind * 10 + math.sin(p.w + far * 2) * 1.6
        rig.poly([(cx + 3, cy - 9), (x - 1, y - 2), (x - 2, y + 7), (cx + 3, cy)], "purple", z=1.2 if far else 3)
        for k in (-1, 0, 1):
            rig.limb(x, y, x + 5, y + k * 2.2 - 1, 1, 0.4, "bone", z=1.3 if far else 3.2)
    g = 2 + p.wind * 5 + p.hit * 3
    ox, oy = cx + 21 + p.hit * 10 - p.wind * 4, cy - 7 - p.wind * 8 + p.hit * 6
    rig.ellipse(ox, oy, g, g, "cyan", z=4, glow=True)
    for k in range(5):
        a = p.w * 2 + k / 5 * TAU
        rig.spark(ox + math.cos(a) * (g + 4), oy + math.sin(a) * (g + 4), "violet", 2)


def skull(rig, p):
    """Létající lebka: hořící hříva, kouše."""
    cx, cy = 31 + p.hit * 11 - p.wind * 6, 33 - p.b * 2 + math.sin(p.w) * 2 + p.down * 20
    for k in range(7):
        a = 2.0 + k * 0.38
        ln = 21 + math.sin(p.w * 2 + k * 1.7) * 3 + p.walk * 3 + p.hit * 5
        rig.poly([(cx + math.cos(a - 0.3) * 10, cy - 2 + math.sin(a - 0.3) * 10), (cx - 3 + math.cos(a) * ln, cy - 2 + math.sin(a) * ln), (cx + math.cos(a + 0.3) * 10, cy - 2 + math.sin(a + 0.3) * 10)], "slime_blue", z=1 + (k % 2) * 0.05)
        rig.limb(cx - 2 + math.cos(a) * 9, cy - 2 + math.sin(a) * 9, cx - 3 + math.cos(a) * ln * 0.72, cy - 2 + math.sin(a) * ln * 0.72, 1.6, 0.4, "cyan", z=1.2, glow=True)
    jaw = 2 + p.wind * 6 + (1 - p.hit) * p.smear * 2 + p.b
    rig.poly([(cx - 6, cy + 5 + jaw * 0.3), (cx + 12, cy + 7 + jaw), (cx + 9, cy + 13 + jaw), (cx - 2, cy + 12 + jaw * 0.6)], "bone", z=1.5)
    rig.blob([(cx, cy - 3, 12.4), (cx + 5, cy + 1, 9)], "bone", z=2)
    rig.ellipse(cx + 2, cy - 1, 3.8, 4.2, "stone_dark", z=2.2)
    rig.ellipse(cx + 11, cy - 1, 2.6, 3.8, "stone_dark", z=2.2)
    rig.ellipse(cx + 3, cy - 0.6, 1.9, 2, "cyan", z=2.3, glow=True)
    rig.ellipse(cx + 11.4, cy - 0.6, 1.4, 1.8, "cyan", z=2.3, glow=True)
    rig.poly([(cx + 7, cy + 3), (cx + 9.6, cy + 6), (cx + 6, cy + 6)], "stone_dark", z=2.3)
    for k in range(5):
        rig.rect(cx + k * 2.7, cy + 8, cx + 1.9 + k * 2.7, cy + 11, "bone", z=2.1)
        rig.rect(cx + 0.6 + k * 2.4, cy + 5 + jaw, cx + 2.2 + k * 2.4, cy + 7.6 + jaw, "bone", z=1.6)
    rig.crack([(cx - 6, cy - 13), (cx - 3, cy - 9), (cx - 5, cy - 6)], 2)
    if p.smear:
        _dust(rig, cx + 18, cy + 9, 1.1, "cyan", 6)


def reaper(rig, p):
    """Smrťák: černá kápě bez tváře a kosa větší než on."""
    cx, cy = 27 + p.hit * 8 - p.wind * 4, 36 - p.b * 1.6 + p.down * 15
    sw = math.sin(p.w) * 2.4
    rig.poly([(cx - 6, cy - 12), (cx + 6, cy - 11), (cx + 9, cy + 6), (cx + 8 + sw, cy + 17), (cx + 3, cy + 13), (cx - 1 + sw, cy + 22), (cx - 5, cy + 14), (cx - 13 + sw * 1.5, cy + 21), (cx - 10, cy + 3)], "stone_dark", z=1.4)
    rig.line([(cx - 3, cy - 6), (cx - 6 + sw * 0.3, cy + 14)], "slate")
    hx, hy = cx + 4, cy - 16 + p.wind * 2 + p.hit * 2
    rig.poly([(hx - 9, hy + 8), (hx - 8, hy - 4), (hx - 3, hy - 11), (hx + 5, hy - 9), (hx + 9, hy - 1), (hx + 6, hy + 8)], "stone_dark", z=2)
    rig.ellipse(hx + 3, hy + 0.6, 4.8, 6.4, "shadow", z=2.1, flat=0.0)
    for s in (0.6, 5):
        rig.ellipse(hx + s, hy - 0.4, 1.4, 1.2, "red", z=2.3, glow=True)
    x, y, a = _arm(rig, p, cx + 2, cy - 7, 2.6, "stone_dark", "bone", rest=(11, 8))
    a = -1.25 - p.wind * 0.8 + p.hit * 1.0
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(x - ux * 17, y - uy * 17, x + ux * 21, y + uy * 21, 1.4, 1.4, "wood", z=2.9)
    tx, ty = x + ux * 21, y + uy * 21
    rig.poly([(tx - ux * 3, ty - uy * 3), (tx + ux * 2, ty + uy * 2), (tx - uy * 12 + ux * 2, ty + ux * 12 + uy * 2), (tx - uy * 23 - ux * 7, ty + ux * 23 - uy * 7), (tx - uy * 11 - ux * 3, ty + ux * 11 - uy * 3)], "steel", z=3.5)
    _arc(rig, cx + 5, cy - 6, 36, -1.5, 0.75, 8, "red", k=p.smear)


def raven(rig, p):
    """Havran posel zkázy: sivý, s útržkem dopisu v pařátu."""
    cx, cy = 28 + p.hit * 9 - p.wind * 4, 33 - p.b * 2 + p.hit * 4 - p.wind * 4 + p.down * 20
    _wing(rig, cx + 2, cy - 2, 21, "stone_dark", p, 0.7, side=-1, feathers=5)
    rig.poly([(cx - 7, cy + 1), (cx - 22, cy + 3), (cx - 24, cy + 8), (cx - 19, cy + 10), (cx - 6, cy + 7)], "stone_dark", z=0.9)
    rig.limb(cx - 6, cy + 3, cx + 7, cy, 5.8, 6.6, "cloth_blue", z=1.5)
    for x in (0, 4):
        rig.limb(cx + x, cy + 7, cx + x + 2 + p.hit * 5, cy + 14 - p.hit * 2, 1.4, 1, "stone", z=1.3)
    rig.poly([(cx + 1, cy + 14), (cx + 10, cy + 13), (cx + 11, cy + 21), (cx + 6, cy + 19), (cx + 2, cy + 22)], "paper", z=1.6)
    for k in range(2):
        rig.line([(cx + 3, cy + 16 + k * 2), (cx + 8, cy + 15.6 + k * 2)], "umber")
    hx, hy = cx + 13, cy - 5
    rig.ellipse(hx, hy, 6.4, 5.6, "cloth_blue", z=2)
    rig.poly([(cx + 3, cy + 2), (hx - 4, hy + 2), (hx + 4, hy + 5), (cx + 11, cy + 7)], "stone_dark", z=1.9)
    gape = p.wind * 2 + p.hit * 3
    rig.poly([(hx + 4, hy - 3), (hx + 16, hy + 0.6 - gape * 0.4), (hx + 5, hy + 1.4)], "stone", z=2.2)
    rig.poly([(hx + 4, hy + 1), (hx + 14, hy + 2 + gape), (hx + 4, hy + 4)], "stone", z=2.15)
    _eye(rig, hx + 2.4, hy - 1.4, "violet", 1.4)
    _wing(rig, cx - 2, cy - 2, 21, "stone_dark", p, 2.6, feathers=5)
    for k in range(3):
        rig.spark(cx - 20 + k * 5, cy + 14 + (k * 6 + p.b * 5) % 13, "violet", 1)
    _arc(rig, cx + 12, cy, 17, -0.8, 0.8, 5, "violet", k=p.smear)


def candle(rig, p):
    """Svícnový duch: tři svíce na hlavě z vosku, chrlí plamen."""
    cx, cy = 28 + p.hit * 4 - p.wind * 3, 41 - p.b + p.down * 10
    ooze = math.sin(p.w) * 1.4
    rig.ellipse(cx, 57.6, 15, 2.8, "gold", z=0.8)
    rig.limb(cx - 15, 57, cx - 19, 52, 1.6, 1.4, "gold", z=0.7)
    rig.poly([(cx - 9, 57), (cx - 10, cy - 7), (cx + 9, cy - 8), (cx + 10, 57)], "paper", z=1.4)
    for k in range(6):
        x = cx - 9 + k * 3.6
        rig.limb(x, cy - 7, x + ooze * 0.2, cy + (k * 5 + ooze) % 12, 2.1, 1.7, "bone", z=1.5)
    for k, (x, h) in enumerate(((-7, 6), (0, 11), (7, 7))):
        rig.limb(cx + x, cy - 7, cx + x, cy - 7 - h, 3.2, 3, "bone", z=1.6 + k * 0.05)
        _flame(rig, cx + x, cy - 9 - h, 9 + p.wind * 6 + math.sin(p.w * 2 + k) * 1.5, 3, p.w * 2 + k * 2, 1.9)
    for s in (0, 7):
        rig.ellipse(cx + s, cy + 1, 2, 2.9, "stone_dark", z=2)
        rig.ellipse(cx + s + 0.3, cy + 1.4, 1, 1.4, "amber", z=2.1, glow=True)
    rig.ellipse(cx + 4, cy + 8, 2.6 + p.wind, 1.4 + p.wind * 3 + p.hit * 2, "stone_dark", z=2)
    for far in (1, 0):
        x, y = cx + 14 - far * 26, cy + 5 - p.wind * 7 + math.sin(p.w + far * 3) * 2
        rig.limb(cx + 7 - far * 14, cy + 4, x, y, 2.4, 1.9, "bone", z=1.3)
    if p.hit > 0.3:
        ln = 16 * p.hit
        rig.poly([(cx + 8, cy + 7), (cx + 14 + ln, cy), (cx + 18 + ln, cy + 7), (cx + 13 + ln, cy + 15), (cx + 8, cy + 11)], "fire", z=3)
        rig.poly([(cx + 9, cy + 8), (cx + 10 + ln, cy + 5), (cx + 13 + ln, cy + 8), (cx + 10 + ln, cy + 11), (cx + 9, cy + 10)], "gold", z=3.1, glow=True)


def puppet(rig, p):
    """Loutka bez vodiče: visí na nitkách z ničeho, kloubové údy a nůž."""
    jig = math.sin(p.w) * 2
    cx, cy = 28 + p.hit * 9 - p.wind * 4, 37 - p.b * 1.4 + p.down * 15
    if p.down < 0.6:
        for x, y in ((-7, 6), (4, -18), (10, -4)):
            rig.line([(cx + x * 0.6, 1), (cx + x, cy + y)], "mist")
        rig.limb(cx - 6, 2.4, cx + 8, 2.4, 1.3, 1.3, "wood", z=0.5)
    for x, ph, z in ((4, math.pi, 0.6), (-3, 0.0, 1.0)):
        s = math.sin(p.w + ph) * 5 * (0.3 + p.walk)
        kx, ky = cx + x + s * 0.4, cy + 14
        rig.limb(cx + x, cy + 8, kx, ky, 2, 1.8, "wood", z=z)
        rig.ellipse(kx, ky, 2.2, 2.2, "gold", z=z + 0.1)
        rig.limb(kx, ky + 1, cx + x + s, cy + 20, 1.8, 1.6, "wood", z=z)
        rig.ellipse(cx + x + s + 1.6, cy + 21, 3.6, 1.9, "red", z=z + 0.1)
    rig.poly([(cx - 7, cy - 8), (cx + 7, cy - 8), (cx + 9, cy + 9), (cx + 3, cy + 7), (cx, cy + 10), (cx - 3, cy + 7), (cx - 9, cy + 9)], "red", z=1.5)
    rig.poly([(cx, cy - 8), (cx + 7, cy - 8), (cx + 9, cy + 9), (cx + 3, cy + 7), (cx, cy + 10)], "gold", z=1.55)
    for k in range(4):
        rig.poly([(cx - 9 + k * 5, cy - 9), (cx - 4 + k * 5, cy - 9), (cx - 7 + k * 5, cy - 4)], "bone", z=1.8)
    hx, hy = cx + 3 + jig * 0.4, cy - 17 + p.wind
    rig.ellipse(hx, hy, 7.6, 7.4, "flesh", z=2.1)
    for s, m in ((-1, "red"), (1, "cloth_blue")):
        tx, ty = hx + s * 12, hy - 9 + jig * s
        rig.poly([(hx - 7 if s < 0 else hx, hy - 4), (hx if s < 0 else hx + 7, hy - 5), (hx + s * 5, hy - 13), (tx, ty)], m, z=2.3)
        rig.ellipse(tx, ty + 1, 1.9, 1.9, "gold", z=2.4)
    for s in (0, 6):
        rig.ellipse(hx + s - 0.6, hy, 2.4, 2.4, "bone", z=2.4)
        rig.ellipse(hx + s, hy, 1.1, 1.3, "red", z=2.5, glow=True)
    drop = 1.5 + p.wind * 3 + p.hit * 2
    rig.rect(hx, hy + 4, hx + 6, hy + 5 + drop, "stone_dark", z=2.4)
    rig.rect(hx, hy + 5 + drop, hx + 6, hy + 7 + drop, "wood", z=2.45)
    x, y, a = _arm(rig, p, cx + 5, cy - 6, 2, "wood", "wood", rest=(10, 4))
    ux, uy = math.cos(a + 0.5), math.sin(a + 0.5)
    rig.poly([(x - uy * 2, y + ux * 2), (x + ux * 15, y + uy * 15), (x + uy * 2, y - ux * 2)], "steel", z=3.2)
    _arc(rig, cx + 6, cy - 5, 24, -1.6, 0.4, 5, "white", k=p.smear)


# ===================================================================== oheň

def phoenix(rig, p):
    """Ohnivák: pták z plamenů, za ním hoří ocas."""
    cx, cy = 30 + p.hit * 8 - p.wind * 4, 31 - p.b * 2 + p.down * 22
    for k in range(4):
        w = math.sin(p.w + k * 0.7) * 3
        _trail(rig, [(cx - 6, cy + 3), (cx - 14, cy + 8 + k * 2 + w * 0.4), (cx - 23 + k * 3, cy + 15 + k * 3 + w)], 2.6, 1.2, "fire", 0.6 + k * 0.02)
        rig.ellipse(cx - 23 + k * 3, cy + 15 + k * 3 + w, 2.2, 2.4, "cyan", z=0.8, glow=True)
    _wing(rig, cx + 2, cy - 2, 24, "magma", p, 0.9, side=-1, feathers=5)
    rig.limb(cx - 6, cy + 3, cx + 7, cy - 1, 5.4, 6.4, "fire", z=1.5)
    rig.ellipse(cx + 5, cy + 2, 4.4, 3.8, "gold", z=1.6)
    hx, hy = cx + 14, cy - 11 + p.hit * 5
    _trail(rig, [(cx + 7, cy - 3), (cx + 12, cy - 6), (hx, hy)], 4.6, 3.4, "fire", 1.8)
    for k in range(3):
        _flame(rig, hx - 4 + k * 2.4, hy - 2, 9 - k * 1.5, 2, p.w * 2 + k, 1.95)
    rig.ellipse(hx + 1, hy, 4.6, 4, "fire", z=2.1)
    rig.poly([(hx + 4, hy - 2.4), (hx + 13, hy + 1), (hx + 4, hy + 2.4)], "gold", z=2.2)
    _eye(rig, hx + 2.4, hy - 0.8, "white", 1.1)
    _wing(rig, cx - 1, cy - 2, 25, "fire", p, 2.6, feathers=6)
    for k in range(5):
        rig.spark(cx - 18 + (k * 13) % 38, cy + 6 + (k * 9 + p.b * 9) % 20, "amber", 1 + k % 2)
    if p.hit > 0.3:
        _flame(rig, hx + 15 + p.hit * 4, hy + 8, 14 * p.hit, 5, p.w * 3, 3)


def drake(rig, p):
    """Dráček: malý drak s velkou hlavou, blanitými křídly a krátkým plamenem."""
    lean = p.hit * 6 - p.wind * 4
    cx, cy = 25 + lean, 42 - p.b + p.down * 9
    s = math.sin(p.w) * 2
    _web(rig, cx + 3, cy - 8, 19, "leather", p, 0.7)
    _trail(rig, [(cx - 7, cy + 5), (cx - 15, cy + 11), (cx - 21, cy + 7 + s), (cx - 24, cy + s)], 4.4, 1.2, "green_skin", 0.9)
    rig.poly([(cx - 27, cy + 1 + s), (cx - 24, cy - 6 + s), (cx - 20, cy + 1 + s)], "magma", z=0.95)
    for x, ph, z in ((6, math.pi, 0.5), (-2, 0.0, 2.5)):
        _leg(rig, p, cx + x, cy + 6, 25 + x + lean * 0.5, ph, 4.4, 2.2, "green_skin", z, bend=2, claws="white")
    rig.blob([(cx - 2, cy + 3, 9), (cx + 3, cy - 3, 8)], "green_skin", z=1.5)
    rig.blob([(cx + 5, cy + 4, 6), (cx + 7, cy - 2, 5)], "gold", z=1.6)
    for k in range(3):
        rig.poly([(cx - 10 + k * 4, cy - 2 - k * 3), (cx - 12 + k * 4, cy - 8 - k * 3), (cx - 6 + k * 4, cy - 6 - k * 2)], "magma", z=1.4)
    hx, hy = cx + 11, cy - 16 + p.wind * 2 + p.hit * 3
    rig.limb(cx + 4, cy - 5, hx - 2, hy + 2, 5.6, 5, "green_skin", z=1.8)
    for z, o in ((1.7, 2), (2.6, -1)):
        rig.limb(hx - 4 + o, hy - 4, hx - 11 + o, hy - 11, 1.8, 0.5, "bone", z=z)
    rig.ellipse(hx, hy, 7.6, 6.8, "green_skin", z=2.1)
    jaw = 1 + p.wind * 2 + p.hit * 4
    rig.limb(hx + 3, hy + 4, hx + 10, hy + 4 + jaw, 2.8, 2, "green_skin", z=2)
    rig.limb(hx + 3, hy + 1, hx + 12, hy + 2, 4.2, 3, "green_skin", z=2.2)
    rig.dot(hx + 13, hy, "black")
    _teeth(rig, [(hx + 8, hy + 4.4, 1), (hx + 12, hy + 4.4, 1)], z=2.15, size=1.3)
    _eye(rig, hx + 2.6, hy - 2, "amber", 1.9)
    _web(rig, cx - 2, cy - 7, 18, "magma", p, 2.7)
    if p.hit > 0.3:
        ln = 11 * p.hit
        rig.poly([(hx + 12, hy + 4), (hx + 16 + ln, hy - 2), (hx + 20 + ln, hy + 5), (hx + 15 + ln, hy + 12), (hx + 12, hy + 7)], "fire", z=3)
        rig.poly([(hx + 13, hy + 5), (hx + 13 + ln, hy + 2), (hx + 15 + ln, hy + 5), (hx + 13 + ln, hy + 8)], "gold", z=3.1, glow=True)


def ember(rig, p):
    """Ohnivec: postava z plamenů s jádrem v hrudi, ruce jsou jen oheň."""
    cx, cy = 28 + p.hit * 8 - p.wind * 4, 40 - p.b + p.down * 13
    for k in range(5):
        _flame(rig, cx - 9 + k * 4.6, 59, (18 + (k % 2) * 5) * (1 - p.down * 0.4), 4.4, p.w * 2 + k * 1.3, 0.8 + k * 0.03, core=k % 2 == 0)
    rig.blob([(cx, cy + 4, 9), (cx + 1, cy - 5, 9.4)], "fire", z=1.4)
    for k in range(6):
        a = 1.2 + k * 1.05
        rig.ellipse(cx + 1 + math.cos(a) * 6.4, cy - 2 + math.sin(a) * 7, 3, 2.4, "stone_dark", z=1.6, cells=3)
    g = 3.4 + p.wind * 2.4 + p.b
    rig.ellipse(cx + 2, cy - 2, g, g, "white", z=1.8, glow=True)
    hx, hy = cx + 4, cy - 17 + p.wind * 2 + p.hit * 2
    for k in range(5):
        _flame(rig, hx - 6 + k * 3, hy - 1, 14 - abs(k - 2) * 2.4 + p.wind * 5, 3, p.w * 2 + k * 1.7, 1.9 + k * 0.02, core=k == 2)
    rig.ellipse(hx, hy + 1, 7, 6.4, "fire", z=2.2)
    for s in (0, 5):
        rig.poly([(hx + s - 2, hy - 1.6), (hx + s + 2, hy + 0.4), (hx + s - 1.6, hy + 1.8)], "stone_dark", z=2.4)
    rig.poly([(hx - 1, hy + 4), (hx + 7, hy + 3), (hx + 5, hy + 6 + p.wind * 2), (hx + 1, hy + 6 + p.wind * 2)], "stone_dark", z=2.4)
    for far in (1, 0):
        x, y = cx + 15 - far * 27 * (1 - p.hit) + p.hit * 7 - p.wind * 8 * (1 - far), cy + 3 - p.wind * 18 + p.hit * far * 3 + math.sin(p.w + far * 2) * 2
        rig.limb(cx + 6 - far * 11, cy - 5, x, y, 3.6, 3, "fire", z=1.1 if far else 2.8)
        rig.ellipse(x, y, 4.4, 4.2, "magma", z=1.2 if far else 3)
        _flame(rig, x, y + 2, 11 + p.wind * 4, 4, p.w * 3 + far * 2, 1.15 if far else 2.9)
    _arc(rig, cx + 7, cy - 4, 25, -1.5, 0.6, 8, "amber", k=p.smear)


def cauldron(rig, p):
    """Živý kotel: běhá na třech nožkách, vaří se v něm něco s očima a stříká to ven."""
    tip = -p.wind * 0.28 + p.hit * 0.42
    cx, cy = 28 + p.hit * 4 - p.wind * 2, 42 - p.b * 0.7 + p.down * 7
    for x, ph in ((-9, 0.0), (0, 2.1), (9, 4.2)):
        dx, up = _foot(p, ph, 3.6, 3)
        rig.limb(cx + x * 0.8, cy + 9, cx + x + dx, 57.6 - up, 2.6, 1.8, "stone_dark", z=0.8)
        rig.ellipse(cx + x + dx + 1, 58.4 - up, 3, 1.6, "stone_dark", z=0.9)
    rig.blob([(cx - 4, cy + 2, 12.5), (cx + 4, cy + 2, 12.5)], "stone_dark", z=1.5)
    ca, sa = math.cos(tip), math.sin(tip)
    def at(u, v):
        return cx + u * ca - v * sa, cy - 10 + u * sa + v * ca
    for k in range(5):
        u = -10 + k * 5
        r = 3.4 + math.sin(p.w + k * 1.9) * 1.2 + p.wind * 1.5
        rig.ellipse(*at(u, -2 - r * 0.5), r, r, "slime", z=1.3)
    for u, h in ((-4, 9), (4, 12)):
        x, y = at(u, -h - math.sin(p.w + u) * 1.6 - p.wind * 3)
        rig.limb(*at(u, 0), x, y, 1.8, 1.5, "slime", z=1.35)
        _eye(rig, x, y - 1, "red", 2, z=1.45)
    rig.limb(*at(-16, 0), *at(16, 0), 2.8, 2.8, "stone", z=2)
    for s in (-1, 1):
        x, y = at(s * 16, 5)
        rig.ellipse(x, y, 3.4, 3.4, "gold", z=1.4)
    rig.poly([(cx - 5, cy + 2), (cx + 11, cy + 1), (cx + 8, cy + 8 + p.wind * 2), (cx - 2, cy + 8 + p.wind * 2)], "fire", z=2.2)
    _teeth(rig, [(cx - 2, cy + 2, 1), (cx + 2.6, cy + 2, 1), (cx + 7.4, cy + 1.6, 1)], z=2.3, size=2)
    if p.hit > 0.3:
        x, y = at(17, -3)
        _trail(rig, [(x, y), (x + 7, y - 3), (x + 13, y + 4), (x + 15, y + 13)], 4, 2.2, "slime", 3)
        for k in range(5):
            rig.spark(x + 5 + k * 3, y - 6 + (k * 7) % 16, "lime", 2)
    for k in range(3):
        rig.spark(cx - 8 + k * 7, cy - 24 - (p.b * 7 + k * 5) % 10, "lime", 1)


def minotaur(rig, p):
    """Minotaur: býčí hlava, kroužek v nose a dvoubřitá sekera."""
    cx, cy = _body(rig, p, "leather", "leather", by=36, wide=10, tall=11, legs="fur_warm", foot="stone_dark")
    rig.blob([(cx - 4, cy - 9, 6.4), (cx + 6, cy - 8, 6)], "fur_warm", z=1.6)
    rig.limb(cx - 9, cy + 5, cx + 9, cy + 4, 2, 2, "gold", z=1.8)
    rig.poly([(cx - 6, cy + 6), (cx + 7, cy + 5), (cx + 4, cy + 15), (cx - 3, cy + 15)], "red", z=1.75)
    hx, hy = cx + 11, cy - 15 + p.wind * 3 + p.hit * 3
    for z, o in ((1.9, 3), (2.6, -2)):
        rig.limb(hx + o - 1, hy - 4, hx + o + 5, hy - 9, 2.6, 2, "bone", z=z)
        rig.limb(hx + o + 5, hy - 9, hx + o + 6, hy - 17, 2, 0.5, "bone", z=z + 0.01)
    rig.limb(cx + 3, cy - 8, hx - 1, hy + 1, 7.4, 6, "fur_warm", z=2)
    rig.ellipse(hx - 6, hy, 4, 2, "leather", z=2.5, rot=0.4)
    rig.ellipse(hx, hy, 7, 6.6, "leather", z=2.3)
    rig.limb(hx + 2, hy + 2, hx + 9, hy + 6, 5, 3.8, "leather", z=2.4)
    rig.ellipse(hx + 11, hy + 6, 2.6, 2.2, "flesh", z=2.5)
    rig.line([(hx + 10, hy + 8), (hx + 10, hy + 11), (hx + 13, hy + 11), (hx + 13, hy + 8)], "yellow")
    _eye(rig, hx + 3, hy - 1.4, "red", 1.4)
    x, y, a = _arm(rig, p, cx + 2, cy - 7, 4.4, "leather", "leather", rest=(9, 12))
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(x - ux * 8, y - uy * 8, x + ux * 22, y + uy * 22, 1.7, 1.7, "wood", z=3.05)
    mx, my = x + ux * 17, y + uy * 17
    for s in (-1, 1):
        rig.poly([(mx - ux * 2, my - uy * 2), (mx - ux * 8 - uy * s * 11, my - uy * 8 + ux * s * 11), (mx - uy * s * 13, my + ux * s * 13), (mx + ux * 8 - uy * s * 11, my + uy * 8 + ux * s * 11), (mx + ux * 2, my + uy * 2)], "steel", z=3.2)
    rig.ellipse(mx, my, 2.4, 2.4, "gold", z=3.3)
    _arc(rig, cx + 5, cy - 7, 35, -1.8, 0.5, 8, "red", k=p.smear)
    if p.wind > 0.6:
        _dust(rig, hx + 15, hy + 7, 0.6, "white", 3)


# druh: (kresba, velikost rámečku, barva rozpadu, měřítko v rámečku, nápřah ve hře v sekundách)
WILDLIFE = {
    "hedgehog": (hedgehog, 64, "amber", 0.95, 0.42), "hare": (hare, 64, "amber", 0.92, 0.36), "rooster": (rooster, 64, "red", 0.94, 0.32),
    "goose": (goose, 64, "white", 0.96, 0.38), "scarecrow": (scarecrow, 72, "amber", 0.9, 0.5), "badger": (badger, 64, "white", 0.96, 0.44),
    "bison": (bison, 80, "amber", 0.9, 0.7), "dandelion": (dandelion, 64, "gold", 0.92, 0.55), "wasp": (wasp, 64, "gold", 0.95, 0.3),
    "fox": (fox, 64, "amber", 0.95, 0.34), "owl": (owl, 72, "amber", 0.92, 0.4), "squirrel": (squirrel, 64, "red", 0.92, 0.45),
    "snail": (snail, 64, "lime", 0.95, 0.6), "caterpillar": (caterpillar, 64, "lime", 0.96, 0.44), "moth": (moth, 72, "violet", 0.92, 0.5),
    "lynx": (lynx, 72, "white", 0.94, 0.4), "beehive": (beehive, 72, "gold", 0.9, 0.55), "leshy": (leshy, 80, "lime", 0.88, 0.6),
    "eagle": (eagle, 80, "white", 0.9, 0.42), "troll": (troll, 88, "mint", 0.84, 0.7), "cyclops": (cyclops, 88, "amber", 0.84, 0.68),
    "boulder": (boulder, 64, "amber", 0.95, 0.55), "frostling": (frostling, 64, "cyan", 0.92, 0.5), "mammoth": (mammoth, 96, "amber", 0.84, 0.75),
    "walrus": (walrus, 80, "cyan", 0.92, 0.6), "turtle": (turtle, 72, "mint", 0.92, 0.55), "jellyfish": (jellyfish, 72, "cyan", 0.92, 0.5),
    "octopus": (octopus, 72, "pink", 0.9, 0.55), "vodnik": (vodnik, 72, "cyan", 0.88, 0.5), "heron": (heron, 80, "cyan", 0.88, 0.4),
    "swordfish": (swordfish, 72, "cyan", 0.88, 0.42), "hermit": (hermit, 64, "amber", 0.92, 0.46), "mummy": (mummy, 72, "gold", 0.9, 0.55),
    "scarab": (scarab, 64, "gold", 0.9, 0.55), "vulture": (vulture, 72, "white", 0.92, 0.42), "cactus": (cactus, 72, "lime", 0.88, 0.5),
    "sandworm": (sandworm, 80, "gold", 0.92, 0.65), "jackal": (jackal, 72, "gold", 0.92, 0.38), "leech": (leech, 64, "red", 0.94, 0.45),
    "mosquito": (mosquito, 64, "red", 0.92, 0.28), "hag": (hag, 72, "lime", 0.88, 0.6), "eel": (eel, 72, "gold", 0.9, 0.5),
    "mudman": (mudman, 80, "amber", 0.9, 0.62), "flytrap": (flytrap, 80, "lime", 0.88, 0.5), "zombie": (zombie, 72, "lime", 0.9, 0.55),
    "vampire": (vampire, 80, "red", 0.88, 0.4), "lich": (lich, 80, "cyan", 0.86, 0.6), "skull": (skull, 64, "cyan", 0.9, 0.36),
    "reaper": (reaper, 88, "red", 0.84, 0.65), "raven": (raven, 72, "violet", 0.92, 0.34), "candle": (candle, 64, "amber", 0.94, 0.55),
    "puppet": (puppet, 72, "red", 0.92, 0.42), "phoenix": (phoenix, 80, "amber", 0.9, 0.5), "drake": (drake, 72, "amber", 0.9, 0.5),
    "ember": (ember, 72, "amber", 0.9, 0.5), "cauldron": (cauldron, 72, "lime", 0.92, 0.6), "minotaur": (minotaur, 88, "red", 0.82, 0.68),
}


def build(name: str):
    draw, size, ember_glow, scale, windup = WILDLIFE[name]
    fps = {"idle": 7.0, "move": 11.0, "attack": round(STRIKE / windup, 2), "hit": 12.0, "death": 11.0}
    return rows(draw, size, ember_glow, scale), size, fps

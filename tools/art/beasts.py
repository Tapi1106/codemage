"""Monstra z divočiny (D-270) kreslená rendererem sculpt.py, z boku a hlavou doprava.

Každé monstrum je funkce (rig, p) v souřadnicích 64 × 64, země je na y = 60. Větší monstra se kreslí do většího
rámečku stejným kódem, takže mají víc detailu. Póza p:
  b     dech 0..1            w     fáze kroku v radiánech
  walk  jak moc jde 0..1     wind  nápřah 0..1
  hit   úder 0..1            down  zhroucení 0..1
"""
from __future__ import annotations

import math
from types import SimpleNamespace

from sculpt import Rig, TAU, dissolve, flash, tint_hurt

GROUND = 60


def P(**kw) -> SimpleNamespace:
    pose = dict(b=0.0, w=0.0, walk=0.0, wind=0.0, hit=0.0, down=0.0)
    pose.update(kw)
    return SimpleNamespace(**pose)


PAD = 24      # výpad smí přesáhnout rámeček, _fit ho pak posune zpátky


def _fit(img, size: int):
    """Vyřízne rámeček tak, aby se do něj monstrum vešlo celé."""
    box = img.getbbox()
    x = PAD
    if box:
        if box[2] > x + size:
            x = box[2] - size
        if box[0] < x:
            x = box[0] if box[2] - box[0] <= size else x
    return img.crop((x, 0, x + size, size))


def rows(draw, size: int, ember: str, scale: float = 1.0):
    """Řádky animací: idle, move, attack, hit, death."""
    def r(**kw):
        rig = Rig(size + 2 * PAD, size, 7, k=size / 64 * scale, ox=PAD + size * (1 - scale) / 2, oy=size * GROUND / 64 * (1 - scale))
        draw(rig, P(**kw))
        return _fit(rig.render(), size)
    idle = [r(b=0.5 - 0.5 * math.cos(i / 6 * TAU), w=i / 6 * TAU) for i in range(6)]
    move = [r(b=0.3, w=i / 6 * TAU, walk=1.0) for i in range(6)]
    attack = [r(wind=0.5), r(wind=1.0, b=1.0), r(hit=1.0), r(hit=0.8), r(hit=0.3)]
    hurt = [flash(idle[0]), tint_hurt(idle[0])]
    dead = r(down=1.0)
    death = [flash(r(down=0.5)), dead] + [dissolve(dead, 0.2 + j * 0.2, ember, 9) for j in range(4)]
    return [idle, move, attack, hurt, death]


def _foot(p, phase: float, reach=4.0, lift=3.0):
    a = p.w + phase
    return math.sin(a) * reach * p.walk, max(0.0, math.cos(a)) * lift * p.walk


def _leg(rig, p, x, y, foot_x, phase, r0, r1, mat, z, bend=2.0, foot="", reach=4.0, claws=""):
    """Noha se dvěma klouby: kyčel (x, y) → koleno → tlapa na zemi."""
    dx, up = _foot(p, phase, reach)
    fx, fy = foot_x + dx, GROUND - r1 - up
    kx, ky = (x + fx) / 2 + bend, (y + fy) / 2
    rig.limb(x, y, kx, ky, r0, (r0 + r1) / 2, mat, z=z)
    rig.limb(kx, ky, fx, fy, (r0 + r1) / 2, r1, mat, z=z + 0.01)
    rig.ellipse(fx + 1.2, fy + r1 * 0.3, r1 * 1.5, r1, foot or mat, z=z + 0.02)
    if claws:
        for k in range(2):
            rig.dot(fx + 2 + k * 2, fy + r1 * 0.8, claws)


def _eye(rig, x, y, glow="amber", r=1.3, z=5.0):
    rig.ellipse(x, y, r + 0.9, r + 0.7, "stone_dark", z=z)
    rig.ellipse(x + 0.3, y, r, r * 0.8, glow, z=z + 0.1, glow=True)


def _teeth(rig, pts, z=4.0, size=1.6):
    for x, y, d in pts:
        rig.poly([(x - size * 0.6, y), (x + size * 0.6, y), (x, y + d * size * 1.6)], "bone", z=z)


# ===================================================================== předělaná původní monstra
def bug(rig, p):
    """Bug: brnitý roháč, kusadla jako kleště, žhnoucí spáry v krunýři."""
    sink = p.down * 7 + p.wind * 2 - p.b
    cx, cy = 28 - p.wind * 4 + p.hit * 6, 42 + sink
    for k, x in enumerate((-10, 0, 9)):
        for far in (1, 0):
            dx, up = _foot(p, k * 2.1 + far * math.pi, 3.5)
            bx, z = cx + x + far * 3, 0.2 if far else 3.0
            kx = bx + (x - 1) * 0.35 + dx * 0.5
            rig.limb(bx, cy + 3, kx, cy - 3 - up, 1.8, 1.4, "stone_dark", z=z)
            rig.limb(kx, cy - 3 - up, kx + (x + 1) * 0.35 + dx, GROUND - 1 - up, 1.4, 0.7, "stone_dark", z=z)
    rig.ellipse(cx - 4, cy - 4, 17, 13, "red", z=2, rot=-0.08)
    rig.poly([(cx - 21, cy + 1), (cx + 13, cy - 1), (cx + 11, cy + 6), (cx - 16, cy + 7)], "stone_dark", z=2.1)
    for k in range(3):
        rig.line([(cx - 14 + k * 8, cy - 14 + abs(k - 1)), (cx - 17 + k * 8, cy - 1)], "wine")
        rig.poly([(cx - 15 + k * 8, cy - 14), (cx - 12 + k * 8, cy - 20 - k), (cx - 9 + k * 8, cy - 14)], "red", z=1.9)
    rig.ellipse(cx - 7, cy + 3, 9, 1.2, "amber", z=2.3, glow=True)
    rig.ellipse(cx + 13, cy - 2, 7.5, 8, "stone_dark", z=2.4)
    hx, hy = cx + 20, cy - 1 - p.wind * 3
    rig.ellipse(hx, hy, 6, 5.5, "red", z=2.6)
    _eye(rig, hx + 2, hy - 2)
    gap = 3 + p.wind * 5 - p.hit * 2
    for side, z in ((-1, 2.5), (1, 2.8)):
        y = hy + 1 + side * gap * 0.6
        rig.limb(hx + 4, hy + side, hx + 11, y + side * 2, 2.2, 1.7, "bone", z=z)
        rig.limb(hx + 11, y + side * 2, hx + 16, hy + 1 - side * (1 - gap * 0.3), 1.7, 0.6, "bone", z=z)
    for k in (0, 1):
        rig.line([(hx + 1, hy - 5), (hx + 4 + k * 3, hy - 13 - p.b), (hx + 9 + k * 3, hy - 14 + k * 2)], "black")


def wolf(rig, p, mat="stone", mane="fur", eye="amber"):
    """Vlk: jeden štíhlý šedý vlk s hřívou, huňatým ocasem a vyceněnými zuby."""
    low = p.wind * 5 + p.down * 11
    fwd = p.hit * 7 - p.wind * 4
    cx, cy = 28 + fwd, 38 + low - p.b * 0.7
    for x, foot, phase, z in ((-12, -13, math.pi, 0.2), (11, 13, 0.0, 0.3), (-9, -9, 0.0, 3.0), (13, 16, math.pi, 3.1)):
        _leg(rig, p, cx + x, cy + 2, 28 + foot + fwd * 0.6, phase, 4.2 if x < 0 else 3.4, 1.6, mat, z, bend=-2.5 if x < 0 else 1.5, reach=6, claws="mist")
    sway = math.sin(p.w) * 2
    rig.limb(cx - 14, cy - 3, cx - 22, cy + 1 + sway - p.wind * 6, 3, 4, mane, z=0.8)
    rig.limb(cx - 22, cy + 1 + sway - p.wind * 6, cx - 26, cy + 8 + sway - p.wind * 9, 3.6, 0.8, mane, z=0.81)
    rig.limb(cx - 11, cy - 1, cx + 9, cy - 2, 7, 8.6, mat, z=1.5)
    rig.blob([(cx + 9, cy - 6, 7.5), (cx + 14, cy - 8, 6.5), (cx + 11, cy + 2, 6)], mane, z=2)
    for k in range(5):
        x, y = cx - 8 + k * 5, cy - 7 - k * 1.4
        rig.poly([(x - 3, y + 2), (x - 3.5, y - 4 - p.wind * 2), (x + 3, y + 2)], mane, z=1.9)
    hx, hy = cx + 20, cy - 11 + p.wind * 4 - p.hit * 1
    rig.poly([(hx - 5, hy - 4), (hx - 6, hy - 13), (hx, hy - 5)], mane, z=2.2)
    rig.poly([(hx - 1, hy - 5), (hx, hy - 13), (hx + 4, hy - 4)], mat, z=2.9)
    jaw = 1 + p.hit * 5 + p.wind * 2
    rig.limb(hx + 2, hy + 3, hx + 11, hy + 3 + jaw, 2.4, 1.3, mane, z=2.3)
    rig.ellipse(hx, hy, 6.2, 5.6, mat, z=2.5)
    rig.limb(hx + 3, hy + 0.5, hx + 13, hy + 1, 3.4, 2, mat, z=2.6)
    rig.ellipse(hx + 14.5, hy - 0.2, 1.4, 1.3, "stone_dark", z=2.7)
    _teeth(rig, [(hx + 6, hy + 3, 1), (hx + 9, hy + 2.8, 1), (hx + 12, hy + 2.5, 1)], z=2.65, size=1.2)
    _eye(rig, hx + 3, hy - 1.6, eye, 1.1)


def golem(rig, p):
    """Golem: hrbatý balvan porostlý mechem, obrovské pěsti, jedno runové oko a břízka na zádech."""
    drop = p.down * 13 - p.b
    lean = p.hit * 5 - p.wind * 3
    cx, cy = 30 + lean, 32 + drop
    for x, phase, z in ((9, math.pi, 0.3), (-8, 0.0, 2.2)):
        dx, up = _foot(p, phase, 3, 2)
        rig.limb(30 + x * 0.8, 46, 30 + x + dx, 55 - up, 5.5, 5, "stone_dark", z=z)
        rig.ellipse(31 + x + dx, 57.5 - up, 7, 3, "stone", z=z + 0.1, cells=3)

    def arm(sx, sy, z, near):
        lift = p.wind * 26 if near else p.wind * 10
        reach = p.hit * 9
        swing = math.sin(p.w + (0 if near else math.pi)) * 3 * p.walk
        ex, ey = sx + 5 + swing * 0.5 + reach * 0.4, sy + 9 - lift * 0.6
        fx, fy = ex + 2 + swing + reach, min(53, ey + 11 - lift * 0.7 + p.hit * 6)
        rig.limb(sx, sy, ex, ey, 5.5, 4.5, "stone_dark", z=z, cells=3)
        rig.limb(ex, ey, fx, fy, 4.6, 6, "stone", z=z + 0.1, cells=4)
        rig.ellipse(fx, fy + 1, 7, 6.4, "stone", z=z + 0.2, cells=5)
    arm(cx + 11, cy - 4, 0.5, False)
    rig.blob([(cx - 4, cy - 2, 16), (cx + 5, cy + 4, 13), (cx - 8, cy + 7, 11)], "stone", z=1, cells=11)
    rig.blob([(cx - 12, cy - 12, 5), (cx - 5, cy - 16, 6), (cx + 3, cy - 16, 4.5), (cx - 16, cy - 5, 4)], "moss", z=1.2)
    rig.limb(cx - 7, cy - 19, cx - 9, cy - 28, 1.2, 0.8, "bone", z=0.9)
    rig.blob([(cx - 10, cy - 29, 3.6), (cx - 6, cy - 27, 2.8), (cx - 13, cy - 26, 2.6)], "moss", z=1.3)
    hx, hy = cx + 13, cy - 6 + p.wind * 2
    rig.ellipse(hx, hy, 7.5, 6.5, "stone", z=2.4, cells=4)
    rig.poly([(hx - 5, hy - 4), (hx + 8, hy - 5), (hx + 8, hy - 1.5), (hx - 3, hy - 1)], "stone_dark", z=2.6)
    rig.ellipse(hx + 3.5, hy + 0.6, 2.4, 1.8, "cyan", z=2.7, glow=True)
    rig.line([(hx - 1, hy + 4), (hx + 6, hy + 3.5)], "black")
    for a, b in (((cx - 2, cy + 1), (cx + 3, cy + 5)), ((cx + 3, cy + 5), (cx, cy + 10))):
        rig.line([a, b], "cyan")
    arm(cx - 7, cy - 1, 3, True)


def skeleton(rig, p):
    """Kostlivec: hubený, shrbený, v rezavé přilbě, se šavlí a rozbitým štítem."""
    drop = p.down * 16 - p.b * 0.8
    lean = p.hit * 5 - p.wind * 3
    hipx, hipy = 29, 42 + drop * 0.7
    chx, chy = 31 + lean, 29 + drop
    for x, phase, z in ((3, math.pi, 0.4), (-2, 0.0, 2.2)):
        dx, up = _foot(p, phase, 6)
        fx = 30 + x * 2 + dx
        kx, ky = (hipx + fx) / 2 + 2.5, (hipy + 58) / 2 - up * 0.5
        rig.limb(hipx + x * 0.5, hipy, kx, ky, 1.6, 1.5, "bone", z=z)
        rig.limb(kx, ky, fx, 58 - up, 1.5, 1.2, "bone", z=z)
        rig.ellipse(kx, ky, 2, 2, "bone", z=z + 0.1)
        rig.ellipse(fx + 2, 58.5 - up, 3.4, 1.4, "bone", z=z + 0.1)
    # vzdálená ruka se štítem
    sx, sy = chx + 8 + p.hit * 2, chy + 7 - p.wind * 2
    rig.limb(chx + 3, chy - 4, sx, sy, 1.5, 1.3, "bone", z=0.5)
    rig.ellipse(sx + 1, sy, 5.5, 8, "wood", z=0.6)
    rig.ellipse(sx + 1, sy, 2, 2.4, "steel", z=0.7)
    rig.limb(hipx, hipy, chx - 2, chy, 1.8, 1.8, "bone", z=1)
    rig.ellipse(hipx, hipy, 4.6, 2.6, "bone", z=1.1)
    rig.poly([(hipx - 5, hipy), (hipx + 5, hipy), (hipx + 4, hipy + 8), (hipx + 1, hipy + 5), (hipx - 2, hipy + 9), (hipx - 5, hipy + 6)], "leather", z=2.4)
    rig.ellipse(chx, chy, 7, 7.5, "stone_dark", z=1.3)
    for k in range(4):
        y = chy - 5 + k * 3.2
        rig.limb(chx - 5 + k * 0.4, y - 0.6, chx + 6 - k * 0.6, y + 0.9, 0.9, 0.8, "bone", z=1.5)
    rig.limb(chx - 5, chy - 6, chx + 6, chy - 6.5, 1.6, 1.4, "bone", z=1.6)
    hx, hy = chx + 5, chy - 14 + p.wind
    rig.limb(chx + 2, chy - 6, hx - 1, hy + 4, 1.4, 1.4, "bone", z=1.7)
    rig.ellipse(hx, hy, 6.6, 6.2, "bone", z=2)
    rig.rect(hx + 0.5, hy + 4, hx + 6, hy + 7.5 + p.hit * 2, "bone", z=1.95)
    rig.ellipse(hx + 3.2, hy + 0.2, 2.3, 2.2, "stone_dark", z=2.1)
    rig.ellipse(hx + 3.6, hy + 0.2, 1.1, 1.1, "red", z=2.2, glow=True)
    for k in range(3):
        rig.line([(hx + 1.5 + k * 1.8, hy + 4.5), (hx + 1.5 + k * 1.8, hy + 6)], "black")
    rig.poly([(hx - 7, hy - 1), (hx - 6, hy - 6), (hx, hy - 9), (hx + 6, hy - 6), (hx + 8, hy - 2)], "gold", z=2.3, flat=0.25)
    rig.poly([(hx - 1.5, hy - 8), (hx - 6, hy - 13), (hx + 2, hy - 9)], "red", z=2.25)
    # blízká ruka se šavlí
    a = -0.5 - p.wind * 1.7 + p.hit * 1.35 + math.sin(p.w) * 0.15 * p.walk
    ex, ey = chx - 6 + p.hit * 6, chy + 3 - p.wind * 5
    gx, gy = ex + 5 + p.hit * 5 - p.wind * 4, ey + 5 - p.wind * 8 - p.hit * 1
    rig.limb(chx - 4, chy - 5, ex, ey, 1.6, 1.4, "bone", z=3)
    rig.limb(ex, ey, gx, gy, 1.4, 1.3, "bone", z=3)
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(gx, gy, gx + ux * 10, gy + uy * 10, 1.2, 1.9, "steel", z=3.2)
    rig.limb(gx + ux * 10, gy + uy * 10, gx + ux * 18 - uy * 3, gy + uy * 18 + ux * 3 - 3, 1.9, 0.6, "steel", z=3.2)
    rig.limb(gx - uy * 3, gy + ux * 3, gx + uy * 3, gy - ux * 3, 1, 1, "gold", z=3.3)


def goblin(rig, p):
    """Skřet: malý křivonohý záškodník s velkýma ušima, dýkou a pytlem na zádech."""
    drop = p.down * 13 + p.wind * 3 - p.b * 0.8
    lean = p.hit * 7 - p.wind * 3
    cx, cy = 29 + lean, 42 + drop
    for x, phase, z in ((5, math.pi, 0.4), (-4, 0.0, 2.1)):
        _leg(rig, p, cx + x * 0.7, cy + 5, 30 + x * 1.3 + lean * 0.4, phase, 3, 2, "green_skin", z, bend=2.5, foot="leather", reach=5)
    rig.blob([(cx - 11, cy - 5, 7.5), (cx - 13, cy + 1, 6)], "leather", z=0.6)
    rig.line([(cx - 13, cy - 12), (cx - 8, cy - 11)], "tan")
    rig.limb(cx + 5, cy - 4, cx + 11 + p.hit * 3, cy + 2 - p.wind * 4, 2.4, 2, "green_skin", z=0.7)
    rig.blob([(cx, cy, 8), (cx + 1, cy - 5, 7)], "leather", z=1)
    rig.poly([(cx - 8, cy + 3), (cx + 8, cy + 3), (cx + 6, cy + 10), (cx + 2, cy + 7), (cx - 2, cy + 11), (cx - 7, cy + 8)], "wood", z=1.2)
    rig.limb(cx - 7, cy + 3, cx + 7, cy + 3, 1.3, 1.3, "gold", z=1.3)
    hx, hy = cx + 5, cy - 15 + p.wind * 2
    rig.poly([(hx - 3, hy - 1), (hx - 19, hy - 9 - p.b * 1.5), (hx - 6, hy + 4)], "green_skin", z=2.6)
    rig.poly([(hx + 1, hy - 5), (hx + 5, hy - 15 - p.b), (hx + 7, hy - 3)], "green_skin", z=1.8)
    rig.ellipse(hx, hy, 8.5, 7.2, "green_skin", z=2)
    rig.poly([(hx + 6, hy - 1), (hx + 16, hy + 3.5), (hx + 6, hy + 4)], "green_skin", z=2.2)
    _eye(rig, hx + 3.5, hy - 2, "amber", 1.6)
    rig.poly([(hx, hy + 4), (hx + 8, hy + 4), (hx + 6, hy + 6 + p.hit * 2), (hx + 1, hy + 6)], "stone_dark", z=2.3)
    _teeth(rig, [(hx + 2, hy + 6, -1), (hx + 6, hy + 6, -1)], z=2.4, size=1.2)
    a = 0.1 - p.wind * 1.6 + p.hit * 0.2
    gx, gy = cx + 2 + p.hit * 13 - p.wind * 9, cy + 2 - p.wind * 6 - p.hit * 2
    rig.limb(cx - 5, cy - 5, gx, gy, 2.8, 2.1, "green_skin", z=3)
    rig.limb(gx, gy, gx + math.cos(a) * 12, gy + math.sin(a) * 12, 1.8, 0.6, "steel", z=3.2)


# ===================================================================== nová monstra
def boar(rig, p):
    """Kanec: hranatý hřbet se štětinami, kly a skloněná hlava před útokem."""
    low = p.wind * 3 + p.down * 11
    cx, cy = 28 - p.wind * 5 + p.hit * 8, 40 + low - p.b * 0.7
    for x, phase, z in ((-9, math.pi, 0.2), (10, 0.0, 0.3), (-11, 0.0, 3), (8, math.pi, 3.1)):
        _leg(rig, p, cx + x, cy + 5, cx + x, phase, 4, 1.7, "fur_warm", z, bend=-1 if x < 0 else 1, foot="stone_dark", reach=5)
    rig.line([(cx - 19, cy - 4), (cx - 23, cy - 7), (cx - 22, cy - 3)], "bark", 1)
    rig.blob([(cx - 9, cy, 10.5), (cx + 2, cy - 3, 12), (cx + 9, cy - 1, 10)], "fur_warm", z=1)
    for k in range(7):
        x = cx - 13 + k * 4
        y = cy - 10 - math.sin(k / 6 * math.pi) * 5
        rig.poly([(x - 2.5, y + 3), (x - 3 - p.wind, y - 4 - p.wind * 2), (x + 2.5, y + 3)], "stone_dark", z=1.2)
    hx, hy = cx + 18, cy + 1 + p.wind * 4 - p.hit * 4
    rig.poly([(hx - 5, hy - 5), (hx - 7, hy - 13), (hx, hy - 7)], "fur_warm", z=2.3)
    rig.ellipse(hx, hy, 8, 7, "fur_warm", z=2)
    rig.limb(hx + 4, hy + 2, hx + 10, hy + 3, 4.6, 3.8, "fur_warm", z=2.1)
    rig.ellipse(hx + 13, hy + 3, 2, 3.4, "flesh", z=2.2)
    rig.dot(hx + 13, hy + 2, "umber")
    rig.dot(hx + 13, hy + 4, "umber")
    for off, z in ((0, 2.5), (-3, 1.9)):
        rig.limb(hx + 6 + off, hy + 6, hx + 11 + off, hy + 5, 1.5, 1.2, "bone", z=z)
        rig.limb(hx + 11 + off, hy + 5, hx + 12 + off, hy - 2, 1.2, 0.5, "bone", z=z)
    _eye(rig, hx + 1.5, hy - 2, "red", 1.1)


def spider(rig, p):
    """Pavouk: velký zadeček s lebkou, osm nohou nad hlavou, osm očí."""
    sink = p.down * 12 + p.wind * 3 - p.b
    cx, cy = 34 - p.wind * 4 + p.hit * 6, 42 + sink
    for far in (1, 0):
        for k in range(4):
            dx, up = _foot(p, k * 1.6 + far * math.pi, 4, 4)
            base = cx - 5 + k * 3.5
            span = (-19, -9, 9, 18)[k]
            raise_ = (p.wind * 12 + p.hit * 5) if k == 3 else 0
            kx, ky = base + span * 0.62 + dx * 0.4, cy - 17 + abs(k - 1.5) * 2 - up + far * 2 - raise_ * 0.6
            fx, fy = base + span + dx + far * 3, GROUND - 1 - up - raise_
            z = 0.2 if far else 2.3
            rig.limb(base, cy, kx, ky, 1.9, 1.5, "shadow", z=z)
            rig.limb(kx, ky, fx, fy, 1.5, 0.6, "shadow", z=z)
            rig.ellipse(kx, ky, 1.7, 1.7, "purple", z=z + 0.1)
    rig.blob([(cx - 15, cy - 7, 11), (cx - 19, cy - 4, 8.5), (cx - 10, cy - 5, 8)], "shadow", z=2)
    rig.ellipse(cx - 17, cy - 10, 4.2, 4, "bone", z=2.6)
    rig.rect(cx - 19, cy - 7, cx - 15, cy - 4, "bone", z=2.55)
    for x in (-19, -18, -16, -15):
        rig.dot(cx + x, cy - 10, "black")
    rig.ellipse(cx + 1, cy, 7.5, 6.5, "shadow", z=2.4)
    for x, y, r in ((4, -2, 1.5), (7, -1, 1.2), (2, -4, 0.9), (5, -5, 0.8)):
        rig.ellipse(cx + x, cy + y, r, r, "red", z=2.6, glow=True)
    for off in (0, 3):
        rig.limb(cx + 4 + off, cy + 3, cx + 7 + off + p.hit * 2, cy + 8 + p.wind * 2, 1.7, 0.5, "bone", z=2.5)


def mushroom(rig, p):
    """Houbák: muchomůrka na krátkých nohách, z klobouku sype výtrusy."""
    sq = p.wind * 5 + p.down * 13 - p.b * 1.2 - p.hit * 4
    cx = 32 + p.hit * 5 - p.wind * 2
    for x, phase, z in ((6, math.pi, 0.4), (-5, 0.0, 2)):
        dx, up = _foot(p, phase, 4, 3)
        rig.limb(cx + x, 50 + sq * 0.3, cx + x + dx, 57 - up, 3.6, 3, "paper", z=z)
        rig.ellipse(cx + x + dx + 1.5, 58 - up, 4.4, 2.2, "paper", z=z + 0.1)
    rig.blob([(cx, 47 + sq * 0.5, 9), (cx + 1, 40 + sq * 0.8, 8)], "paper", z=1)
    for side, z in ((1, 0.6), (-1, 2.4)):
        x = cx + side * 8
        rig.limb(x, 43 + sq * 0.7, x + 5 + p.hit * 6, 49 + sq * 0.5 - p.wind * 9 - p.hit * 6, 2.4, 2.8, "paper", z=z)
    _eye(rig, cx + 2, 41 + sq * 0.8, "lime", 1.5)
    _eye(rig, cx + 8, 41 + sq * 0.8, "lime", 1.3)
    rig.poly([(cx + 1, 46 + sq * 0.7), (cx + 10, 46 + sq * 0.7), (cx + 6, 49 + sq * 0.7 + p.wind * 2)], "stone_dark", z=2.2)
    _teeth(rig, [(cx + 3.5, 46 + sq * 0.7, 1), (cx + 7.5, 46 + sq * 0.7, 1)], z=2.3, size=1.1)
    top = 25 + sq
    rig.ellipse(cx, top + 11, 19, 4, "bone", z=2.9, flat=0.35)
    rig.poly([(cx - 22, top + 11), (cx - 20, top + 3), (cx - 12, top - 6), (cx - 1, top - 10), (cx + 11, top - 7), (cx + 20, top + 2),
              (cx + 22, top + 11), (cx + 10, top + 8), (cx - 9, top + 8)], "red", z=3)
    for x, y, r in ((-13, 1, 3), (-3, -5, 3.4), (8, -1, 3.6), (17, 5, 2), (-4, 4, 1.8)):
        rig.ellipse(cx + x, top + y, r, r * 0.8, "bone", z=3.1)
    if p.wind > 0.7 or p.hit:
        for k in range(8):
            a = k * 0.78 + p.hit
            rig.spark(cx + math.cos(a) * 26, top + 2 - abs(math.sin(a)) * 15 * (0.5 + p.hit), "lime", 1 + k % 2)


def treant(rig, p):
    """Pařezák: oživlý pařez s kořeny místo nohou, větvemi místo rukou a sovími očima v dutině."""
    drop = p.down * 11 - p.b * 0.8
    lean = p.hit * 4 - p.wind * 3
    cx, cy = 30, 38 + drop
    for x, phase, z in ((-13, 0.0, 0.5), (12, 2.0, 0.6), (-6, math.pi, 2), (6, 4.0, 2.1)):
        dx, up = _foot(p, phase, 3, 2)
        rig.limb(cx + x * 0.5, 49 + drop * 0.5, cx + x + dx, 58 - up, 4.2, 1.6, "wood", z=z)

    def branch(sx, sy, z, near):
        up = p.wind * (18 if near else 8)
        ex, ey = sx + 8 + p.hit * 6, sy + 2 - up * 0.8
        hx, hy = ex + 6 + p.hit * 6, ey + 7 - up + p.hit * 2 + math.sin(p.w) * 1.5
        rig.limb(sx, sy, ex, ey, 3.4, 2.6, "wood", z=z)
        rig.limb(ex, ey, hx, hy, 2.6, 2, "wood", z=z)
        for ang in (-0.7, 0.1, 0.9):
            rig.limb(hx, hy, hx + math.cos(ang) * 7, hy + math.sin(ang) * 7, 1.3, 0.5, "wood", z=z)
        rig.ellipse(ex - 1, ey - 3, 3.4, 2.6, "moss", z=z + 0.1)
    branch(cx + 7 + lean, cy - 6, 0.7, False)
    rig.poly([(cx - 13, 54 + drop * 0.3), (cx - 10 + lean, cy - 14), (cx + 11 + lean, cy - 15), (cx + 13, 54 + drop * 0.3)], "wood", z=1)
    for k in range(4):
        rig.crack([(cx - 8 + k * 5 + lean, cy - 12), (cx - 9 + k * 5, cy), (cx - 8 + k * 5, cy + 13)], 1)
    rig.poly([(cx - 11 + lean, cy - 13), (cx - 13 + lean, cy - 22), (cx - 6 + lean, cy - 17), (cx - 2 + lean, cy - 26), (cx + 3 + lean, cy - 17),
              (cx + 9 + lean, cy - 23), (cx + 12 + lean, cy - 14)], "wood", z=0.9)
    rig.blob([(cx - 11 + lean, cy - 17, 5), (cx - 4 + lean, cy - 21, 5.5), (cx + 4 + lean, cy - 19, 4.5), (cx - 14 + lean, cy - 10, 3.4)], "moss", z=1.3)
    rig.ellipse(cx + 4 + lean, cy - 5, 8.5, 5.5, "stone_dark", z=1.4)
    rig.ellipse(cx + 1 + lean, cy - 5.5, 2.1, 2.3, "amber", z=1.6, glow=True)
    rig.ellipse(cx + 8 + lean, cy - 5.5, 2.1, 2.3, "amber", z=1.6, glow=True)
    rig.poly([(cx - 2 + lean, cy + 4), (cx + 11 + lean, cy + 3), (cx + 9 + lean, cy + 8 + p.hit * 3), (cx + 5 + lean, cy + 5.5), (cx + 1 + lean, cy + 9 + p.hit * 3)], "stone_dark", z=1.5)
    branch(cx - 9 + lean, cy + 7, 3, True)
    rig.ellipse(cx - 9, 56, 3, 1.6, "red", z=3.3)
    rig.rect(cx - 10, 57, cx - 8, 60, "bone", z=3.2)


def bat(rig, p):
    """Netopýr: blanitá křídla přes celý rámeček, velké uši a tesáky. Létá."""
    flap = math.sin(p.w) if not (p.wind or p.hit or p.down) else (1.0 if p.wind else -0.5)
    cx, cy = 31 + p.hit * 6 - p.wind * 2, 31 - flap * 2.5 + p.hit * 6 + p.down * 20 - p.wind * 3
    for side, z in ((1, 0.4), (-1, 0.5)):
        tipx, tipy = cx + side * 27, cy - 4 - flap * 14
        mid = (cx + side * 15, cy - 11 - flap * 9)
        low = cy + 9 - flap * 3
        rig.poly([(cx + side * 3, cy - 4), mid, (tipx, tipy), (cx + side * 24, low - 6 - flap * 6), (cx + side * 19, low - 3 - flap * 3),
                  (cx + side * 13, low + 2), (cx + side * 8, low - 1), (cx + side * 3, low + 1)], "purple", z=z)
        for end in ((tipx, tipy), (cx + side * 19, low - 3 - flap * 3), (cx + side * 11, low)):
            rig.line([mid, end], "plum")
        rig.limb(cx + side * 3, cy - 3, *mid, 1.8, 1.3, "shadow", z=z + 0.2)
        rig.limb(*mid, tipx, tipy, 1.3, 0.6, "shadow", z=z + 0.2)
    rig.ellipse(cx, cy + 3, 6, 8, "shadow", z=1.5)
    for side in (-1, 1):
        rig.limb(cx + side * 2, cy + 9, cx + side * 3, cy + 14, 1.2, 0.7, "stone_dark", z=1.4)
        rig.poly([(cx + side * 1.5, cy - 8), (cx + side * 7, cy - 19), (cx + side * 7, cy - 6)], "shadow", z=1.6)
        rig.poly([(cx + side * 3.4, cy - 8), (cx + side * 6, cy - 15), (cx + side * 6, cy - 7)], "purple", z=1.7)
    rig.ellipse(cx, cy - 5, 7, 6, "shadow", z=2)
    for side in (-1, 1):
        _eye(rig, cx + side * 3, cy - 6, "red", 1.4)
    rig.ellipse(cx, cy - 1.5, 3.4, 1.4 + p.hit * 2.2, "stone_dark", z=2.3)
    _teeth(rig, [(cx - 2, cy - 2, 1), (cx + 2, cy - 2, 1)], z=2.4, size=1.4)


def scorpion(rig, p):
    """Štír: článkovaný ocas se svítícím bodcem nad hlavou, dvě klepeta."""
    sink = p.down * 8 - p.b
    cx, cy = 28 + p.hit * 5 - p.wind * 3, 48 + sink
    for far in (1, 0):
        for k in range(4):
            dx, up = _foot(p, k * 1.6 + far * math.pi, 3)
            x = cx - 9 + k * 5
            rig.limb(x, cy, x + (k - 1.5) * 3 + dx * 0.4, cy - 6 - up, 1.5, 1.2, "leather", z=0.3 if far else 3)
            rig.limb(x + (k - 1.5) * 3 + dx * 0.4, cy - 6 - up, x + (k - 1.5) * 5 + dx + far * 3, GROUND - 1 - up, 1.2, 0.6, "leather", z=0.3 if far else 3)
    x, y, a = cx - 12, cy - 2, math.pi * 1.05 + p.wind * 0.15 - p.down * 0.3
    for k in range(6):
        nx, ny = x + math.cos(a) * 6.4, y + math.sin(a) * 6.4
        rig.limb(x, y, nx, ny, 3.8 - k * 0.3, 3.4 - k * 0.3, "red", z=1 + k * 0.05)
        x, y = nx, ny
        a += 0.44 + p.hit * 0.06 - p.wind * 0.03
    rig.ellipse(x, y, 3.8, 3.2, "red", z=1.6)
    sx, sy = x + math.cos(a) * 8 + p.hit * 4, y + math.sin(a) * 8 + 2 + p.hit * 3
    rig.limb(x, y, sx, sy, 1.9, 0.5, "lime", z=1.7, glow=True)
    rig.blob([(cx - 9, cy - 1, 6), (cx - 2, cy - 2, 6.8), (cx + 6, cy - 1, 6)], "red", z=2)
    for k in range(3):
        rig.line([(cx - 9 + k * 6, cy - 7), (cx - 10 + k * 6, cy + 3)], "wine")
    for far, z in ((1, 0.8), (0, 3.4)):
        ex, ey = cx + 14 + far * 2, cy - 6 + far * -3 - p.wind * 5
        px, py = cx + 21 + p.hit * 4 - p.wind * 2 + far * 2, cy - 5 - far * 13 - p.wind * 7
        rig.limb(cx + 8, cy - 1, ex, ey, 2.2, 2, "red", z=z)
        rig.limb(ex, ey, px, py, 2, 2.4, "red", z=z)
        rig.ellipse(px + 2, py, 4.4, 3.6, "red", z=z + 0.1)
        gap = 3.2 + p.wind * 2.5 - p.hit * 2
        rig.limb(px + 4, py - 1.5, px + 12, py - gap, 2.1, 0.6, "red", z=z + 0.1)
        rig.limb(px + 4, py + 1.5, px + 11, py + gap, 1.6, 0.6, "red", z=z + 0.1)
    _eye(rig, cx + 9, cy - 4, "lime", 1.1)


def crab(rig, p):
    """Krab: široký krunýř s vilejši, stopkaté oči, jedno obří klepeto."""
    sink = p.down * 8 - p.b
    bob = abs(math.sin(p.w)) * 1.5 * p.walk
    cx, cy = 30 + p.hit * 4 - p.wind * 2, 45 + sink - bob
    for side in (-1, 1):
        for k in range(3):
            dx, up = _foot(p, k * 2 + (math.pi if side > 0 else 0), 3)
            kx = cx + side * (14 + k * 3)
            rig.limb(cx + side * 9, cy + 3, kx, cy - 1 + k * 3 - up, 2, 1.6, "teal", z=0.4 + k * 0.1)
            rig.limb(kx, cy - 1 + k * 3 - up, cx + side * (17 + k * 2.5 - 3 * (k == 2)) + dx, GROUND - 1 - up, 1.6, 0.6, "teal", z=0.4 + k * 0.1)
    rig.ellipse(cx, cy + 3, 14, 7, "bone", z=1, flat=0.3)
    rig.poly([(cx - 18, cy + 2), (cx - 15, cy - 7), (cx - 6, cy - 12), (cx + 7, cy - 12), (cx + 15, cy - 7), (cx + 18, cy + 2), (cx + 9, cy + 5), (cx - 9, cy + 5)], "teal", z=1.4)
    for x, y, r in ((-10, -6, 2.6), (-5, -9, 2), (9, -7, 2.2)):
        rig.ellipse(cx + x, cy + y, r, r, "bone", z=1.6)
        rig.dot(cx + x, cy + y, "slate")
    for x in (-4, 5):
        rig.limb(cx + x, cy - 9, cx + x + 1, cy - 18 - p.b, 1.2, 1.2, "teal", z=1.7)
        _eye(rig, cx + x + 1.5, cy - 19 - p.b, "amber", 1.5, z=1.8)
    rig.line([(cx - 3, cy + 1), (cx + 6, cy + 1)], "abyss")
    # malé klepeto vzadu, obří vpředu
    rig.limb(cx - 14, cy, cx - 20, cy - 8 - p.wind * 4, 2.2, 2.2, "teal", z=2)
    rig.ellipse(cx - 20, cy - 12 - p.wind * 4, 3.4, 4.6, "teal", z=2.1)
    ex, ey = cx + 20 + p.hit * 3, cy - 4 - p.wind * 13
    rig.limb(cx + 14, cy, ex, ey, 2.8, 3, "teal", z=2.2)
    rig.ellipse(ex + 3, ey - 5, 7.4, 6.8, "teal", z=2.4)
    gap = 2 + p.wind * 3
    rig.limb(ex + 2, ey - 9, ex + 4 + p.hit * 6, ey - 18 - gap, 3.6, 0.9, "teal", z=2.45)
    rig.limb(ex + 7, ey - 8, ex + 10 + p.hit * 6, ey - 16 + gap * 0.5, 2.7, 0.8, "bone", z=2.42)


def snake(rig, p):
    """Kobra: stočené tělo, zdvižená hlava s rozevřenou kápí. Plive jed."""
    drop = p.down * 22
    s = math.sin(p.w)
    for k, (x, y, rx) in enumerate(((27, 56, 19), (28, 52, 15), (29, 48, 11))):
        rig.ellipse(x + s * (1 + k) * 0.5 * (0.5 + p.walk), y + k * drop * 0.1, rx, 4.4, "slime", z=0.5 + k * 0.2)
        for j in range(4):
            rig.line([(x - rx * 0.6 + j * rx * 0.4, y - 3), (x - rx * 0.6 + j * rx * 0.4 + 2, y + 2)], "forest")
    rig.limb(9, 56, 3 - s * 1.5, 50 + s * 2, 2.4, 0.6, "slime", z=0.4)
    tx = 31 - p.wind * 7 + p.hit * 13 + s * 1.2
    ty = 23 + drop + p.wind * 2 + p.hit * 8 - p.b
    mx, my = 30 - p.wind * 9 + p.hit * 2, 37 + drop * 0.5
    rig.limb(30, 47, mx, my, 4.6, 4.4, "slime", z=1.5)
    rig.limb(mx, my, tx, ty + 6, 4.4, 4, "slime", z=1.5)
    rig.poly([(tx - 2, ty - 5), (tx - 11, ty + 1), (tx - 12, ty + 9), (tx - 4, ty + 17), (tx + 4, ty + 15), (tx + 8, ty + 7), (tx + 5, ty - 3)], "slime", z=1.6)
    rig.poly([(tx + 1, ty + 2), (tx + 6, ty + 6), (tx + 3, ty + 14), (tx - 1, ty + 14)], "paper", z=1.7)
    rig.ellipse(tx - 6, ty + 6, 2, 2.6, "amber", z=1.75, glow=True)
    jaw = p.hit * 5 + p.wind * 2
    rig.limb(tx + 2, ty + 1, tx + 9, ty + 2 + jaw, 2.4, 1.4, "slime", z=1.9)
    rig.limb(tx - 1, ty - 2, tx + 11, ty - 1.5, 4.6, 2.6, "slime", z=2)
    _eye(rig, tx + 4, ty - 3, "red", 1.2)
    if jaw > 1:
        _teeth(rig, [(tx + 8, ty + 0.5, 1), (tx + 11, ty + 0.5, 1)], z=2.2, size=1.5)
    else:
        rig.line([(tx + 13, ty), (tx + 18, ty + 1)], "red")
        rig.line([(tx + 18, ty + 1), (tx + 20, ty - 1)], "red")


def toad(rig, p):
    """Ropušák: rozložité tělo s bradavicemi, obrovská tlama a jazyk."""
    sq = p.wind * 4 + p.down * 10 - p.b * 1.2
    hop = max(0.0, math.sin(p.w)) * 7 * p.walk
    cx, cy = 28 + p.hit * 3, 45 + sq - hop
    for off, z in ((3, 0.3), (0, 3)):
        fy = GROUND - 2 - hop * 0.6
        rig.ellipse(cx - 13 + off, cy + 4 + sq * 0.2, 8, 6.5, "moss", z=z)
        rig.limb(cx - 16 + off, cy + 9, cx - 7 + off - hop, fy, 3, 1.8, "moss", z=z + 0.1)
        rig.limb(cx + 10 + off, cy + 4, cx + 13 + off, fy, 3, 2, "moss", z=z)
        rig.ellipse(cx + 15 + off, fy + 0.6, 4, 1.6, "moss", z=z + 0.1)
    rig.blob([(cx - 8, cy, 12), (cx + 3, cy - 1, 13), (cx + 10, cy, 10)], "moss", z=1)
    rig.ellipse(cx + 8, cy + 7, 12, 6 + p.b * 1.5 + p.wind * 2, "paper", z=1.2)
    for x, y, r in ((-14, -6, 2), (-8, -10, 2.4), (-2, -9, 1.7), (-11, 0, 1.8), (-4, -3, 2)):
        rig.ellipse(cx + x, cy + y, r, r, "slime", z=1.4)
    rig.ellipse(cx + 7, cy - 12, 5, 4.6, "moss", z=1.5)
    rig.ellipse(cx + 8.5, cy - 12.5, 3, 2.8, "amber", z=1.6, glow=True)
    rig.line([(cx + 6, cy - 12.5), (cx + 11, cy - 12.5)], "black")
    if p.hit > 0.2:
        rig.poly([(cx + 4, cy - 3), (cx + 21, cy - 6), (cx + 20, cy + 7), (cx + 6, cy + 3)], "stone_dark", z=2)
        rig.limb(cx + 14, cy, cx + 14 + 17 * p.hit, cy - 1, 2.2, 1.8, "red", z=2.2)
        rig.ellipse(cx + 15 + 17 * p.hit, cy - 1, 3, 2.6, "red", z=2.3)
    else:
        rig.line([(cx + 1, cy - 1), (cx + 11, cy + 1.5), (cx + 20, cy - 2)], "black")
    rig.dot(cx + 18, cy - 5, "black")


def wisp(rig, p):
    """Bludička: lebka v modrém plameni s ohonem. Létá a střílí jiskry."""
    s = math.sin(p.w)
    cx, cy = 34 + p.hit * 5 - p.wind * 4, 33 + s * 1.8 + p.down * 18
    grow = 1 + p.wind * 0.2
    for k in range(7):
        t = k / 6
        x = cx - 6 - t * 22 + math.sin(p.w + k) * 2
        y = cy - 6 - t * 11 + math.cos(p.w + k * 1.3) * 3
        rig.ellipse(x, y, (9 - t * 7.4) * grow, (8 - t * 6.6) * grow, "ice", z=0.5 - t * 0.2)
    rig.poly([(cx - 11 * grow, cy + 4), (cx - 13, cy - 9), (cx - 7, cy - 5), (cx - 6 + s, cy - 21 * grow), (cx, cy - 10), (cx + 5 - s, cy - 19 * grow),
              (cx + 8, cy - 7), (cx + 13 * grow, cy - 9), (cx + 11, cy + 5), (cx, cy + 12 * grow)], "ice", z=1)
    rig.ellipse(cx, cy - 1, 9 * grow, 9 * grow, "cyan", z=1.1, glow=True)
    rig.ellipse(cx + 1, cy - 1, 7, 6.4, "bone", z=2)
    rig.rect(cx - 2, cy + 3, cx + 6, cy + 8 + p.hit * 3, "bone", z=1.9)
    for x in (-1.6, 4.8):
        rig.ellipse(cx + x, cy - 1, 2.1, 2.3, "stone_dark", z=2.1)
        rig.ellipse(cx + x + 0.4, cy - 1, 1, 1.1, "cyan", z=2.2, glow=True)
    rig.line([(cx - 1, cy + 5.5), (cx + 5, cy + 5.5)], "black")
    for k in range(6):
        a = p.w + k * TAU / 6
        rig.spark(cx + math.cos(a) * (18 + p.wind * 5), cy + math.sin(a) * 15, "cyan", 1 + k % 2)


def ghost(rig, p):
    """Přízrak: roztřepený rubáš bez nohou, dlouhé drápy, prázdná kápě. Létá."""
    s = math.sin(p.w)
    cx, cy = 30 + p.hit * 6 - p.wind * 3, 24 + s * 1.8 + p.down * 18
    pts = [(cx - 9, cy + 2), (cx - 12, cy + 15)]
    for k in range(6):
        pts.append((cx - 17 + k * 5 - 4 + s * 1.5, cy + 32 - (k % 2) * 8 + math.cos(p.w + k) * 1.5))
    pts += [(cx + 11, cy + 14), (cx + 9, cy + 2)]
    rig.poly(pts, "shadow", z=1)
    for k in range(3):
        rig.crack([(cx - 6 + k * 5, cy + 9), (cx - 9 + k * 5 + s, cy + 25)], 2)

    def arm(x, z, off):
        ex, ey = x + 7 + p.hit * 7, cy + 11 - p.wind * 10 + off
        hx, hy = ex + 6 + p.hit * 6, ey + 1 - p.wind * 7 + p.hit
        rig.limb(x, cy + 7, ex, ey, 3.4, 3.8, "shadow", z=z)
        for ang in (-0.5, 0.0, 0.5):
            rig.limb(ex + 1, ey, hx + math.cos(ang) * 4, hy + math.sin(ang) * 7, 1.2, 0.5, "bone", z=z + 0.1)
    arm(cx + 4, 0.6, -3)
    rig.poly([(cx - 11, cy + 7), (cx - 11, cy - 6), (cx - 5, cy - 14), (cx + 3, cy - 14), (cx + 11, cy - 6), (cx + 11, cy + 6), (cx + 3, cy + 11)], "shadow", z=2)
    rig.ellipse(cx + 4, cy - 1, 6.4, 7.4, "stone_dark", z=2.1, flat=0.0)
    for x in (1.5, 7):
        rig.ellipse(cx + x, cy - 2, 1.5, 1.9, "violet", z=2.3, glow=True)
    if p.hit or p.wind:
        rig.ellipse(cx + 4.4, cy + 3.5, 1.8, 2.6, "violet", z=2.2, glow=True)
    arm(cx - 7, 3, 1)


def harpy(rig, p):
    """Harpyje: dravčí nohy, opeřená křídla, zobák a rozcuchaný chochol. Létá."""
    flap = math.sin(p.w) if not (p.wind or p.hit or p.down) else (1.0 if p.wind else -0.7)
    cx, cy = 31 + p.hit * 6 - p.wind * 3, 33 - flap * 2 + p.down * 15 + p.hit * 3

    def wing(side, z):
        mid = (cx + side * 13 - 4, cy - 10 - flap * 7)
        tip = (cx + side * 25 - 4, cy - 6 - flap * 17)
        for k in range(5):
            t = k / 4
            sx, sy = mid[0] + (tip[0] - mid[0]) * t, mid[1] + (tip[1] - mid[1]) * t
            rig.limb(sx, sy, sx + side * (1 + t * 3), sy + 14 - t * 4 + flap * 3, 2.6, 1.2, "leather" if k % 2 else "fur_warm", z=z + k * 0.02)
        rig.poly([(cx - 3, cy - 5), mid, (mid[0] + side * 2, mid[1] + 11 + flap * 2), (cx - 2, cy + 6)], "fur_warm", z=z + 0.12)
        rig.limb(cx - 3, cy - 4, *mid, 2.8, 2.2, "fur_warm", z=z + 0.2)
        rig.limb(*mid, *tip, 2.2, 0.9, "fur_warm", z=z + 0.2)
    wing(1, 0.4)
    for off, z in ((3, 0.8), (0, 2.2)):
        kx, ky = cx + off + p.hit * 5, cy + 14 - p.hit * 2
        rig.limb(cx - 1 + off, cy + 7, kx, ky, 3, 1.7, "fur_warm", z=z)
        rig.limb(kx, ky, kx + 1 + p.hit * 4, ky + 6, 1.3, 1.1, "gold", z=z)
        for ang in (0.2, 0.9, 2.3):
            rig.limb(kx + 1 + p.hit * 4, ky + 6, kx + 1 + p.hit * 4 + math.cos(ang) * 5, ky + 6 + math.sin(ang) * 4, 0.9, 0.5, "stone_dark", z=z)
    for k in range(3):
        rig.limb(cx - 6, cy + 5, cx - 17 + k * 3, cy + 13 + k * 2, 2.2, 1.2, "leather", z=0.7)
    rig.blob([(cx, cy, 7), (cx - 3, cy + 5, 6)], "fur_warm", z=1.5)
    rig.blob([(cx + 3, cy - 5, 4.6), (cx + 1, cy - 1, 4)], "paper", z=1.7)
    hx, hy = cx + 5, cy - 12
    for k in range(4):
        rig.limb(hx - 2, hy - 2, hx - 9 + k * 3, hy - 8 - k * 1.4 - p.b, 1.7, 0.6, "red", z=1.8)
    rig.ellipse(hx, hy, 5.8, 5.4, "flesh", z=2)
    rig.poly([(hx + 4, hy - 2), (hx + 13, hy + 2.5), (hx + 11, hy + 4), (hx + 4, hy + 3)], "gold", z=2.2)
    _eye(rig, hx + 2.4, hy - 1.2, "lime", 1.2)
    wing(-1, 2.6)


def imp(rig, p):
    """Rarach: ohnivý čert s rohy, ocasem a blankou na zádech. Hází oheň."""
    drop = p.down * 14 + p.wind * 2 - p.b
    lean = p.hit * 5 - p.wind * 3
    cx, cy = 30 + lean, 41 + drop
    tail = [(cx - 5, cy + 6), (cx - 13, cy + 9), (cx - 18, cy + 2 + math.sin(p.w) * 2), (cx - 16, cy - 6 + math.sin(p.w) * 3)]
    for a, b in zip(tail, tail[1:]):
        rig.limb(*a, *b, 1.6, 1.3, "red", z=0.3)
    tx, ty = tail[-1]
    rig.poly([(tx - 4, ty + 1), (tx, ty - 7), (tx + 4, ty + 1)], "red", z=0.4)
    for side, z in ((1, 0.35), (-1, 0.5)):
        rig.poly([(cx - 4, cy - 6), (cx - 9 + side * 3, cy - 19 - p.b * 2 - p.wind * 3), (cx - 20 + side * 3, cy - 17 - p.wind * 4), (cx - 15 + side * 2, cy - 10), (cx - 14, cy - 3), (cx - 8, cy - 3)], "leather", z=z)
    for x, phase, z in ((4, math.pi, 0.6), (-4, 0.0, 2)):
        _leg(rig, p, cx + x * 0.7, cy + 5, 30 + x * 1.2 + lean * 0.4, phase, 3.2, 1.7, "red", z, bend=-2, foot="stone_dark", reach=5)
    rig.limb(cx + 5, cy - 5, cx + 11 + p.hit * 5, cy - 1 - p.wind * 8 - p.hit * 3, 2.3, 1.9, "red", z=0.8)
    rig.blob([(cx, cy + 1, 7), (cx + 1, cy - 5, 7)], "red", z=1)
    rig.ellipse(cx + 3, cy - 1, 4, 6, "magma", z=1.2)
    hx, hy = cx + 4, cy - 15
    for side, z in ((-1, 2.3), (1, 1.8)):
        rig.limb(hx + side * 4, hy - 4, hx + side * 7, hy - 10, 2.1, 1.5, "bone", z=z)
        rig.limb(hx + side * 7, hy - 10, hx + side * 5 + 1, hy - 16, 1.5, 0.5, "bone", z=z)
    rig.poly([(hx - 5, hy), (hx - 13, hy - 4), (hx - 5, hy + 4)], "red", z=2.2)
    rig.ellipse(hx, hy, 7.4, 6.6, "red", z=2)
    _eye(rig, hx + 1, hy - 1.5, "gold", 1.5)
    _eye(rig, hx + 6, hy - 1.5, "gold", 1.2)
    rig.poly([(hx - 1, hy + 2.5), (hx + 7, hy + 2), (hx + 5, hy + 5 + p.hit * 2), (hx + 1, hy + 5)], "stone_dark", z=2.2)
    _teeth(rig, [(hx + 1, hy + 2.6, 1), (hx + 3.5, hy + 2.6, 1), (hx + 6, hy + 2.4, 1)], z=2.3, size=0.9)
    gx, gy = cx + 5 + p.hit * 12 - p.wind * 9, cy - 1 - p.wind * 14 - p.hit * 4
    rig.limb(cx - 5, cy - 5, gx, gy, 2.6, 2, "red", z=3)
    size = 3 + p.wind * 3.4
    if not p.hit and not p.down:
        rig.ellipse(gx + 1, gy - size, size, size * 1.2, "red", z=3.2, glow=True)
        rig.spark(gx + 1, gy - size * 2 - 3 - p.b * 2, "amber", 2)


def salamander(rig, p):
    """Lávový ještěr: nízké tělo z popraskané lávy, plameny na hřbetě, dlouhý ocas."""
    sink = p.down * 5 - p.b * 0.8
    cx, cy = 28 + p.hit * 6 - p.wind * 4, 48 + sink
    s = math.sin(p.w)
    rig.limb(cx - 10, cy, cx - 20, cy + 4 + s, 5, 3.2, "stone_dark", z=0.8)
    rig.limb(cx - 20, cy + 4 + s, cx - 27, cy + 1 - s * 2, 3.2, 0.8, "stone_dark", z=0.8)
    for x, phase, z in ((-8, math.pi, 0.3), (10, 0.0, 0.4), (-11, 0.0, 3), (7, math.pi, 3)):
        dx, up = _foot(p, phase, 4)
        rig.limb(cx + x, cy + 1, cx + x + 3, cy + 5 - up, 3.2, 2.5, "stone_dark", z=z)
        rig.ellipse(cx + x + 4 + dx, 58 - up, 4, 1.9, "stone_dark", z=z + 0.1)
    rig.blob([(cx - 9, cy - 1, 7), (cx, cy - 2, 8), (cx + 8, cy - 2, 7.4)], "stone_dark", z=1.5, cells=8)
    for k in range(6):
        x = cx - 14 + k * 5
        h = 7 + math.sin(p.w * 2 + k * 1.7) * 2.4 + p.wind * 5
        rig.poly([(x - 3, cy - 6), (x - 1.5, cy - 7 - h), (x + 3, cy - 6)], "red", z=1.3, glow=True)
    for a, b, c_ in (((-12, 2), (-7, -2), (-3, 3)), ((0, -5), (3, 0), (8, 2))):
        rig.line([(cx + a[0], cy + a[1]), (cx + b[0], cy + b[1])], "orange")
        rig.line([(cx + b[0], cy + b[1]), (cx + c_[0], cy + c_[1])], "amber")
    hx, hy = cx + 18, cy - 4 - p.wind * 3
    jaw = p.hit * 5 + p.wind * 2
    rig.limb(hx, hy + 3, hx + 10, hy + 3.5 + jaw, 3, 1.8, "stone_dark", z=1.8)
    if jaw > 1:
        rig.ellipse(hx + 6, hy + 3 + jaw * 0.4, 4, jaw * 0.6, "red", z=1.9, glow=True)
    rig.limb(hx - 1, hy, hx + 11, hy + 1, 5.4, 3, "stone_dark", z=2, cells=3)
    _eye(rig, hx + 3, hy - 2.5, "amber", 1.4)


def gargoyle(rig, p):
    """Chrlič: kamenný ďábel v podřepu, široká křídla, svítící oči."""
    drop = p.down * 11 + p.wind * 2 - p.b * 0.6
    lean = p.hit * 6 - p.wind * 4
    cx, cy = 29 + lean, 38 + drop
    flap = p.wind * 5 + math.sin(p.w) * 2 * (0.3 + p.walk)

    def wing(off, z):
        rig.poly([(cx - 4 + off, cy - 7), (cx - 9 + off, cy - 26 - flap), (cx - 14 + off, cy - 20 - flap * 0.7), (cx - 26 + off, cy - 21 - flap), (cx - 23 + off, cy - 10),
                  (cx - 25 + off, cy + 3), (cx - 16 + off, cy - 1), (cx - 10 + off, cy + 5)], "stone_dark", z=z)
        for end in ((cx - 26 + off, cy - 21 - flap), (cx - 25 + off, cy + 3), (cx - 16 + off, cy - 1)):
            rig.line([(cx - 9 + off, cy - 24 - flap), end], "black")
    wing(9, 0.2)
    for x, phase, z in ((7, math.pi, 0.5), (-5, 0.0, 2.2)):
        dx, up = _foot(p, phase, 4)
        rig.limb(cx + x * 0.6, cy + 8, cx + x + 6 + dx * 0.4, cy + 11 - up, 5, 3.8, "stone", z=z)
        rig.limb(cx + x + 6 + dx * 0.4, cy + 11 - up, 29 + x + 1 + dx + lean * 0.4, 56 - up, 3.6, 2.4, "stone", z=z)
        rig.ellipse(29 + x + 4 + dx + lean * 0.4, 58 - up, 5, 1.9, "stone", z=z + 0.1)
    rig.limb(cx + 6, cy - 5, cx + 13 + p.hit * 6, cy + 5 - p.wind * 7, 3.6, 3, "stone_dark", z=0.7)
    rig.blob([(cx, cy + 3, 9), (cx + 2, cy - 5, 9.5)], "stone", z=1.2, cells=7)
    hx, hy = cx + 9, cy - 15
    for off, z in ((-3, 2.4), (3, 1.9)):
        rig.limb(hx + off - 1, hy - 5, hx + off - 4, hy - 12, 2, 1.5, "bone", z=z)
        rig.limb(hx + off - 4, hy - 12, hx + off, hy - 17, 1.5, 0.5, "bone", z=z)
    rig.ellipse(hx, hy, 7, 6.4, "stone", z=2, cells=3)
    rig.limb(hx + 3, hy + 2, hx + 9, hy + 2.5, 3.8, 3, "stone", z=2.1)
    rig.line([(hx + 4, hy + 4), (hx + 12, hy + 3)], "black")
    _teeth(rig, [(hx + 6, hy + 4, -1), (hx + 10, hy + 3.6, -1)], z=2.3, size=1.3)
    _eye(rig, hx + 3, hy - 1.8, "amber", 1.4)
    ex, ey = cx - 1 + p.hit * 9 - p.wind * 6, cy + 5 - p.wind * 14
    gx, gy = ex + 7 + p.hit * 6, ey + 6 - p.wind * 7 - p.hit * 5
    rig.limb(cx - 5, cy - 6, ex, ey, 4.2, 3.4, "stone", z=3, cells=2)
    rig.limb(ex, ey, gx, gy, 3.4, 3.2, "stone", z=3.05)
    for ang in (-0.3, 0.3, 0.9):
        rig.limb(gx, gy, gx + math.cos(ang) * 7, gy + math.sin(ang) * 7, 1.4, 0.5, "bone", z=3.1)
    wing(-1, 0.9)


def yeti(rig, p):
    """Yetti: bílý chundeláč s modrou tváří, rohy a dlouhými pažemi."""
    drop = p.down * 13 - p.b
    lean = p.hit * 5 - p.wind * 3
    cx, cy = 30 + lean, 34 + drop
    for x, phase, z in ((7, math.pi, 0.4), (-6, 0.0, 2)):
        dx, up = _foot(p, phase, 4)
        rig.limb(cx + x * 0.8, 46 + drop * 0.4, 30 + x + dx, 54 - up, 5.4, 4.8, "bone", z=z)
        rig.ellipse(32 + x + dx, 57.8 - up, 6, 2.4, "cloth_blue", z=z + 0.1)

    def arm(sx, z, near):
        up = p.wind * (24 if near else 16)
        ex, ey = sx + 4 + p.hit * 6, cy + 5 - up * 0.7
        gx, gy = ex + 4 + p.hit * 8 + math.sin(p.w + z) * 2 * p.walk, ey + 11 - up - p.hit * 4
        rig.limb(sx, cy - 6, ex, ey, 5.6, 5, "bone", z=z)
        rig.limb(ex, ey, gx, gy, 5, 4.2, "bone", z=z + 0.05)
        rig.ellipse(gx + 1, gy + 2, 4.4, 4, "cloth_blue", z=z + 0.1)
        for k in range(3):
            rig.limb(gx + 1 + k * 2, gy + 4, gx + 3 + k * 2.4, gy + 8, 1, 0.4, "stone_dark", z=z + 0.12)
        for k in range(3):
            rig.poly([(ex - 4 + k * 3, ey + 2), (ex - 5 + k * 3, ey + 9), (ex - 1 + k * 3, ey + 3)], "bone", z=z + 0.03)
    arm(cx + 9, 0.6, False)
    rig.blob([(cx, cy - 3, 13), (cx - 4, cy + 6, 12), (cx + 4, cy + 7, 11)], "bone", z=1)
    for k in range(6):
        x = cx - 13 + k * 5
        rig.poly([(x - 3, cy + 12), (x - 1, cy + 21 - (k % 2) * 2), (x + 3, cy + 12)], "bone", z=1.1)
    for x, y in ((-7, 0), (-2, 5), (5, 3), (-8, 9), (2, 11)):
        rig.line([(cx + x, cy + y), (cx + x - 1, cy + y + 3)], "ash")
    hx, hy = cx + 7, cy - 14 + p.wind
    for side, z in ((-1, 2.4), (1, 1.8)):
        rig.limb(hx + side * 6, hy - 4, hx + side * 11, hy - 8, 2.3, 1.7, "stone_dark", z=z)
        rig.limb(hx + side * 11, hy - 8, hx + side * 11 + 1, hy - 15, 1.7, 0.5, "stone_dark", z=z)
    rig.blob([(hx, hy, 8.5), (hx - 3, hy - 2, 8), (hx + 1, hy - 5, 6)], "bone", z=2)
    rig.ellipse(hx + 3, hy + 1, 6, 5.6, "cloth_blue", z=2.2)
    _eye(rig, hx + 1.5, hy - 1, "cyan", 1.2)
    _eye(rig, hx + 6.5, hy - 1, "cyan", 1.1)
    rig.ellipse(hx + 4, hy + 4, 3.6, 1.4 + p.hit * 2 + p.wind, "stone_dark", z=2.4)
    _teeth(rig, [(hx + 2, hy + 5, -1), (hx + 6, hy + 5, -1)], z=2.5, size=1.5)
    arm(cx - 8, 3, True)


def ogre(rig, p):
    """Zlobr: obří břicho, malá hlava, tlustý kyj s hřeby."""
    drop = p.down * 13 - p.b
    lean = p.hit * 5 - p.wind * 3
    cx, cy = 29 + lean, 37 + drop
    for x, phase, z in ((8, math.pi, 0.4), (-6, 0.0, 2)):
        dx, up = _foot(p, phase, 4)
        rig.limb(cx + x * 0.8, 47 + drop * 0.4, 29 + x + dx, 55 - up, 5.4, 4.2, "flesh", z=z)
        rig.ellipse(31 + x + dx, 57.8 - up, 6, 2.4, "leather", z=z + 0.1)
    rig.limb(cx + 10, cy - 8, cx + 16 + p.hit * 4, cy + 4 - p.wind * 5, 4.6, 4, "flesh", z=0.6)
    rig.blob([(cx, cy + 3, 14), (cx - 2, cy - 7, 11.5), (cx + 6, cy + 5, 11)], "flesh", z=1)
    rig.poly([(cx - 14, cy + 9), (cx + 17, cy + 8), (cx + 14, cy + 17), (cx + 6, cy + 14), (cx - 1, cy + 19), (cx - 11, cy + 16)], "leather", z=1.4)
    rig.limb(cx - 13, cy + 9, cx + 16, cy + 8, 1.6, 1.6, "stone_dark", z=1.5)
    rig.ellipse(cx + 9, cy + 9, 3.4, 3.2, "bone", z=1.6)
    rig.dot(cx + 8, cy + 9, "black"); rig.dot(cx + 10, cy + 9, "black")
    rig.poly([(cx - 13, cy - 10), (cx - 3, cy - 14), (cx + 13, cy + 8), (cx + 8, cy + 9)], "wood", z=1.3)
    hx, hy = cx + 7, cy - 17 + p.wind * 2
    rig.poly([(hx - 5, hy), (hx - 11, hy - 3), (hx - 5, hy + 4)], "flesh", z=2.2)
    rig.ellipse(hx, hy, 7, 6.6, "flesh", z=2)
    rig.ellipse(hx + 2, hy + 4, 6.4, 3.8, "flesh", z=2.1)
    rig.limb(hx - 2, hy - 3.4, hx + 7, hy - 2.8, 1.5, 1.4, "fur_warm", z=2.5)
    _eye(rig, hx + 3, hy - 1, "amber", 1, z=2.3)
    rig.ellipse(hx + 7.4, hy + 1, 2.4, 2, "flesh", z=2.4)
    rig.line([(hx - 1, hy + 4), (hx + 8, hy + 4)], "umber")
    _teeth(rig, [(hx + 1, hy + 4.4, -1), (hx + 6, hy + 4.4, -1)], z=2.6, size=1.7)
    a = -0.35 - p.wind * 1.9 + p.hit * 0.6
    gx, gy = cx - 1 + p.hit * 13 - p.wind * 8, cy + 5 - p.wind * 15 - p.hit * 3
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(gx - ux * 4, gy - uy * 4, gx + ux * 20, gy + uy * 20, 1.8, 4.8, "wood", z=3)
    for d, side in ((11, 1), (16, -1), (20, 1), (14, -1)):
        bx, by = gx + ux * d - uy * side * 4, gy + uy * d + ux * side * 4
        rig.limb(bx, by, bx - uy * side * 3.4, by + ux * side * 3.4, 1.2, 0.4, "steel", z=2.95)
    rig.limb(cx - 9, cy - 9, gx, gy, 5.2, 4, "flesh", z=3.2)
    rig.ellipse(gx, gy, 4.2, 3.8, "flesh", z=3.3)


def mimic(rig, p):
    """Mimik: okovaná truhla s tesáky, jazykem a jedním okem."""
    gape = 8 + p.b * 2 + p.wind * 9 + p.hit * 3 - p.down * 5
    hop = abs(math.sin(p.w)) * 5 * p.walk + p.hit * 3
    cx, base = 31 + p.hit * 6 - p.wind * 3, 58 - hop + p.down
    for x in (-13, 12):
        rig.ellipse(cx + x, base, 4, 2.2, "stone_dark", z=0.5)
    rig.rect(cx - 18, base - 17, cx + 17, base, "wood", z=1)
    for x in (-18, -2, 13):
        rig.rect(cx + x, base - 17, cx + x + 4, base, "gold", z=1.2)
    rig.rect(cx - 18, base - 3, cx + 17, base, "gold", z=1.25)
    top = base - 17
    rig.poly([(cx - 17, top), (cx - 19, top - gape * 0.4), (cx + 19, top - gape), (cx + 16, top)], "stone_dark", z=0.8, flat=0.0)
    lx, ly = cx - 19, top - gape * 0.4
    rx, ry = cx + 20, top - gape
    rig.poly([(lx, ly), (lx + 1, ly - 9), (lx + 8, ly - 14), (rx - 9, ry - 14), (rx - 1, ry - 8), (rx, ry)], "wood", z=2)
    for t in (0.0, 0.42, 0.86):
        x, y = lx + (rx - lx) * t, ly + (ry - ly) * t
        rig.poly([(x, y), (x + 1, y - 11), (x + 5, y - 13), (x + 5.5, y - 0.6)], "gold", z=2.1)
    for k in range(6):
        t = (k + 0.5) / 6
        x = lx + (rx - lx) * t
        _teeth(rig, [(x, ly + (ry - ly) * t, 1)], z=2.3, size=2)
        if k < 5:
            _teeth(rig, [(x + 3, top + 0.5, -1)], z=1.3, size=2)
    rig.ellipse(cx + 2, top - gape * 0.45 + 0.5, 3.4, max(1.2, min(3.2, gape * 0.3)), "red", z=1.05, glow=True)
    out_ = 6 + p.wind * 3 + p.hit * 13
    rig.limb(cx + 9, top - 1, cx + 14 + out_ * 0.6, top + 3, 2.8, 2.5, "red", z=2.5)
    rig.limb(cx + 14 + out_ * 0.6, top + 3, cx + 14 + out_, top + 8 - p.hit * 8 + math.sin(p.w), 2.5, 1.2, "red", z=2.5)
    rig.rect(cx - 2, top + 2, cx + 3, top + 8, "gold", z=1.4)
    rig.dot(cx, top + 5, "black")


def armor(rig, p):
    """Oživlé brnění: prázdná zbroj, uvnitř fialové světlo, velký dvouruční meč."""
    drop = p.down * 15 - p.b * 0.6
    lean = p.hit * 5 - p.wind * 3
    cx, cy = 29 + lean, 34 + drop
    for x, phase, z in ((5, math.pi, 0.4), (-4, 0.0, 2)):
        dx, up = _foot(p, phase, 5)
        fx = 30 + x * 1.2 + dx
        rig.limb(cx + x * 0.7, cy + 9, fx + 1, cy + 16 - up * 0.5, 3.6, 3, "steel", z=z)
        rig.limb(fx + 1, cy + 16 - up * 0.5, fx, 56 - up, 3, 2.6, "steel", z=z + 0.02)
        rig.ellipse(fx + 1.4, cy + 16 - up * 0.5, 2.8, 2.6, "gold", z=z + 0.05)
        rig.ellipse(fx + 2, 58 - up, 5, 2, "steel", z=z + 0.06)
    rig.poly([(cx - 6, cy - 9), (cx - 16 - p.hit * 4, cy + 5), (cx - 17 - p.hit * 5 + math.sin(p.w) * 2, cy + 20), (cx - 9, cy + 16), (cx - 3, cy + 6)], "purple", z=0.3)
    rig.limb(cx + 8, cy - 6, cx + 13 + p.hit * 4, cy + 3 - p.wind * 8, 3.4, 2.8, "steel", z=0.7)
    rig.poly([(cx - 9, cy - 9), (cx + 10, cy - 9), (cx + 11, cy + 1), (cx + 7, cy + 8), (cx - 6, cy + 8), (cx - 9, cy)], "steel", z=1.2)
    rig.poly([(cx + 1, cy - 6), (cx + 5, cy - 1), (cx + 1, cy + 4), (cx - 3, cy - 1)], "violet", z=1.4, glow=True)
    rig.poly([(cx - 8, cy + 7), (cx + 9, cy + 7), (cx + 11, cy + 14), (cx + 2, cy + 12), (cx - 9, cy + 15)], "steel", z=1.3, flat=0.4)
    rig.limb(cx - 7, cy + 7.5, cx + 8, cy + 7.5, 1.3, 1.3, "gold", z=1.5)
    hx, hy = cx + 4, cy - 17 + p.wind
    rig.ellipse(cx + 2, cy - 10, 5.4, 2.4, "violet", z=1.6, glow=True)
    rig.limb(hx - 2, hy - 7, hx - 13, hy - 5 + math.sin(p.w), 2.6, 1.2, "red", z=1.9)
    rig.poly([(hx - 7, hy + 5), (hx - 7, hy - 4), (hx - 2, hy - 9), (hx + 4, hy - 8), (hx + 8, hy - 2), (hx + 9, hy + 3), (hx + 4, hy + 7)], "steel", z=2)
    rig.rect(hx - 1, hy - 1.5, hx + 8.5, hy + 1.2, "stone_dark", z=2.1, flat=0.0)
    rig.ellipse(hx + 5, hy, 2.4, 1, "violet", z=2.2, glow=True)
    a = -1.0 - p.wind * 1.1 + p.hit * 1.2
    gx, gy = cx + 5 + p.hit * 11 - p.wind * 8, cy + 3 - p.wind * 13 - p.hit * 2
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(gx - ux * 5, gy - uy * 5, gx, gy, 1.3, 1.3, "leather", z=2.9)
    rig.limb(gx + ux * 2, gy + uy * 2, gx + ux * 25, gy + uy * 25, 2.4, 0.9, "steel", z=3)
    rig.limb(gx - uy * 5 + ux * 2, gy + ux * 5 + uy * 2, gx + uy * 5 + ux * 2, gy - ux * 5 + uy * 2, 1.3, 1.3, "gold", z=3.1)
    rig.limb(cx - 7, cy - 6, gx, gy, 3.4, 2.7, "steel", z=3.2)
    rig.ellipse(cx - 8, cy - 8, 5.6, 4.6, "gold", z=3.4, flat=0.55)


def bear(rig, p):
    """Medvěd: mohutný hrb, krátké uši, velké tlapy. Před úderem se vztyčí."""
    rise = p.wind
    low = p.down * 11
    cx, cy = 27 + p.hit * 7 - rise * 3, 39 + low - p.b * 0.8
    for x, phase, z in ((-11, math.pi, 0.2), (-13, 0.0, 3)):
        _leg(rig, p, cx + x, cy + 4, cx + x + 1, phase, 6, 3.4, "leather", z, bend=-1.5, reach=5, claws="mist")
    chx, chy = cx + 9 - rise * 4, cy - 2 - rise * 11
    for off, phase, z in ((3, 0.0, 0.3), (0, math.pi, 3.1)):
        if rise > 0.2 or p.hit > 0.2:
            gx, gy = chx + 13 + off + p.hit * 5, chy + 3 - rise * 10 + p.hit * 6 + off
            rig.limb(chx + 3 + off, chy + 2, gx, gy, 5.4, 4, "leather", z=z)
            rig.ellipse(gx + 2, gy, 4.8, 4.2, "leather", z=z + 0.1)
            for k in range(3):
                rig.limb(gx + 5, gy - 2 + k * 2.4, gx + 9, gy - 1 + k * 2.8, 1, 0.4, "bone", z=z + 0.2)
        else:
            _leg(rig, p, chx + 3 + off, chy + 6, chx + 5 + off, phase, 5.6, 3.4, "leather", z, bend=1, reach=5, claws="mist")
    rig.blob([(cx - 9, cy, 11.5), ((cx + chx) / 2, (cy + chy) / 2 - 2, 12), (chx, chy - 2, 12.5), (chx - 5, chy - 6, 9.5)], "leather", z=1.2)
    hx, hy = chx + 13, chy - 6 - rise * 5 + p.hit * 2
    for off, z in ((-5, 2.4), (1, 1.9)):
        rig.ellipse(hx + off, hy - 7.5, 3, 3, "leather", z=z)
        rig.ellipse(hx + off + 0.3, hy - 7.3, 1.4, 1.4, "flesh", z=z + 0.05)
    rig.ellipse(hx, hy, 8.4, 7.6, "leather", z=2.2)
    jaw = 1 + p.hit * 3 + rise * 4
    rig.limb(hx + 4, hy + 4, hx + 10, hy + 4 + jaw, 2.6, 1.8, "fur_warm", z=2.25)
    rig.limb(hx + 4, hy + 2, hx + 11, hy + 2.4, 4, 3, "fur_warm", z=2.3)
    rig.ellipse(hx + 13.4, hy + 1, 1.9, 1.6, "stone_dark", z=2.5)
    if jaw > 2:
        _teeth(rig, [(hx + 8, hy + 5, 1), (hx + 12, hy + 4.6, 1)], z=2.45, size=1.4)
    _eye(rig, hx + 3.6, hy - 2, "amber", 1)


def mantis(rig, p):
    """Kudlanka: štíhlé tělo, trojúhelníková hlava, srpovité přední nohy."""
    drop = p.down * 18 - p.b
    lean = p.hit * 6 - p.wind * 4
    s = math.sin(p.w)
    for far in (1, 0):
        for k, x in enumerate((-8, 1)):
            dx, up = _foot(p, k * 2.4 + far * math.pi, 5)
            kx, ky = 27 + x * 1.7 + dx * 0.4 + far * 3, 39 - up + drop * 0.5
            rig.limb(26 + x * 0.5, 46 + drop * 0.3, kx, ky, 1.5, 1.2, "slime", z=0.3 if far else 3)
            rig.limb(kx, ky, 26 + x * 2.6 + dx + far * 4, GROUND - 1 - up, 1.2, 0.5, "slime", z=0.3 if far else 3)
    rig.limb(29, 46 + drop * 0.4, 8, 51 + s + drop * 0.2, 5, 2.2, "slime", z=1)
    rig.poly([(28, 41 + drop * 0.4), (4, 44 + s), (2, 49 + s), (22, 50 + drop * 0.2)], "moss", z=1.2)
    for k in range(3):
        rig.line([(26 - k * 5, 43 + drop * 0.3), (12 - k * 4, 48 + s)], "forest")
    tx, ty = 34 + lean, 27 + drop
    rig.limb(28, 46 + drop * 0.4, tx, ty, 3.6, 2.9, "slime", z=1.4)

    def scythe(off, z):
        ex, ey = tx + 9 + off + p.hit * 7 - p.wind * 3, ty - 2 - p.wind * 10 + p.hit * 5 + off
        gx, gy = ex + 4 + p.hit * 7, ey + 11 - p.wind * 16 - p.hit * 6
        rig.limb(tx, ty + 3, ex, ey, 2.3, 2.2, "slime", z=z)
        rig.limb(ex, ey, gx, gy, 2.4, 0.6, "bone", z=z + 0.1)
        for k in range(3):
            t = 0.25 + k * 0.22
            rig.limb(ex + (gx - ex) * t, ey + (gy - ey) * t, ex + (gx - ex) * t - 2.6, ey + (gy - ey) * t + 1.6, 0.8, 0.4, "bone", z=z + 0.05)
    scythe(3, 0.8)
    hx, hy = tx + 3, ty - 9
    rig.poly([(hx - 8, hy - 6), (hx + 8, hy - 5), (hx + 6, hy + 2), (hx + 2, hy + 7), (hx - 3, hy + 3)], "slime", z=2)
    rig.ellipse(hx - 5.5, hy - 4, 3.4, 3.8, "red", z=2.2, glow=True)
    rig.ellipse(hx + 6, hy - 3.5, 2.6, 3.4, "red", z=2.2, glow=True)
    for d in (-1, 1):
        rig.line([(hx + d * 2, hy - 6), (hx + 4 + d * 4, hy - 14 - p.b), (hx + 9 + d * 5, hy - 15 + d)], "forest")
    scythe(0, 3.3)


def eyeball(rig, p):
    """Zírač: létající oko s chapadly a menšíma očima na stopkách. Střílí paprsek."""
    s = math.sin(p.w)
    cx, cy = 31 + p.hit * 3 - p.wind * 3, 30 + s * 2 + p.down * 18
    for k in range(5):
        x = cx - 10 + k * 5
        sway = math.sin(p.w + k * 1.1) * 3
        rig.limb(x, cy + 9, x + sway * 0.6, cy + 18, 2.6, 1.9, "purple", z=0.4 + k * 0.01)
        rig.limb(x + sway * 0.6, cy + 18, x + sway * 1.6 - 1, cy + 26 - (k % 2) * 3, 1.9, 0.6, "purple", z=0.4 + k * 0.01)
    for k, (dx, dy) in enumerate(((-15, -14), (-6, -20), (6, -20), (15, -14))):
        ex, ey = cx + dx + math.sin(p.w + k) * 1.5, cy + dy - p.wind * 2
        rig.limb(cx + dx * 0.5, cy + dy * 0.4, ex, ey, 2, 1.4, "purple", z=0.5)
        rig.ellipse(ex, ey, 3, 2.8, "bone", z=0.7)
        rig.ellipse(ex + 1, ey, 1.3, 1.4, "pink", z=0.8, glow=True)
    rig.ellipse(cx, cy, 15, 13.5, "purple", z=1)
    rig.ellipse(cx + 4, cy - 1, 10, 9.4, "bone", z=1.3)
    rig.ellipse(cx + 7, cy - 1, 5.4 + p.wind * 1.4, 6 + p.wind * 1.4, "red", z=1.5, glow=True)
    rig.ellipse(cx + 8, cy - 1, 1.6 + p.hit, 4.6, "stone_dark", z=1.7, flat=0.0)
    for a in (2.3, 2.8, 3.4, 3.9):
        rig.line([(cx + 4 + math.cos(a) * 9, cy - 1 + math.sin(a) * 8), (cx + 4 + math.cos(a + 0.2) * 5, cy - 1 + math.sin(a + 0.2) * 5)], "salmon")
    lid = 6 - p.wind * 4 - p.hit * 4 + p.down * 9
    rig.poly([(cx - 8, cy - 3), (cx - 5, cy - 11), (cx + 4, cy - 13), (cx + 13, cy - 9), (cx + 15, cy - 9 + lid), (cx + 4, cy - 12 + lid)], "purple", z=2)
    rig.poly([(cx - 9, cy + 6), (cx + 8, cy + 9), (cx + 4, cy + 12), (cx - 6, cy + 11)], "stone_dark", z=1.8)
    _teeth(rig, [(cx - 5 + k * 3.4, cy + 7 + k * 0.6, 1) for k in range(4)], z=1.9, size=1.2)


# druh: (kresba, velikost rámečku, barva rozpadu[, měřítko v rámečku]). Rozměr postavy ve hře = velikost rámečku.
BEASTS = {
    "bug": (bug, 64, "red"), "wolf": (wolf, 64, "amber"), "golem": (golem, 96, "cyan", 0.95),
    "skeleton": (skeleton, 64, "red"), "goblin": (goblin, 64, "lime"),
    "boar": (boar, 64, "amber"), "spider": (spider, 64, "red"), "mushroom": (mushroom, 64, "lime"),
    "treant": (treant, 80, "amber"), "bat": (bat, 64, "violet"), "scorpion": (scorpion, 64, "lime"),
    "crab": (crab, 64, "mint"), "snake": (snake, 64, "lime"), "toad": (toad, 64, "lime"),
    "wisp": (wisp, 64, "cyan"), "ghost": (ghost, 64, "violet"), "harpy": (harpy, 72, "amber", 0.9),
    "imp": (imp, 64, "red"), "salamander": (salamander, 64, "red"), "gargoyle": (gargoyle, 88, "amber", 0.92),
    "yeti": (yeti, 88, "cyan"), "ogre": (ogre, 88, "amber"), "mimic": (mimic, 64, "gold"),
    "armor": (armor, 72, "violet"), "bear": (bear, 80, "amber"), "mantis": (mantis, 64, "lime"),
    "eyeball": (eyeball, 64, "pink"),
}

"""Lidé při práci (D-277): dřevorubec štípe, kovář kuje, rybář chytá… Jeden pás snímků „work“ na povolání.

Tělo je stejná postava jako ostatní obyvatelé (characters.py), ruce, nástroj a to, na čem pracuje, kreslí
sculpt.py. Všechno je v jednom obrázku, takže pracující člověk stojí ve hře jen jedno vykreslení.
Souřadnice jsou v bodech postavy 64 × 64 (střed těla x = 32, země y = 60), rámeček je 104 × 80.
"""
from __future__ import annotations

import json
import math

from PIL import Image

from characters import Look, Pose, draw
from common import out, sheet
from sculpt import Rig, TAU

W, H, OX, OY = 104, 80, 14, 16
GROUND = 60


def _lerp(a, b, t):
    return a + (b - a) * t


def _keys(t, pairs):
    """Hodnota v čase t (0..1) mezi klíči [(čas, hodnota)…]."""
    for (t0, a), (t1, b) in zip(pairs, pairs[1:]):
        if t <= t1:
            k = (t - t0) / max(1e-6, t1 - t0)
            return _lerp(a, b, k)
    return pairs[-1][1]


class Scene:
    """Vrstvy jednoho snímku: za tělem, tělo, před tělem."""

    def __init__(self, look: Look, pose: Pose, facing="side"):
        self.look, self.pose, self.facing = look, pose, facing
        self.back, self.front = (Rig(W, H, 5, 1.0, OX, OY) for _ in range(2))

    def image(self) -> Image.Image:
        img = self.back.render()
        body = Image.new("RGBA", (W, H))
        body.paste(draw(self.look, self.facing, self.pose), (OX, OY))
        img.alpha_composite(body)
        img.alpha_composite(self.front.render())
        return img


def _arm(rig, mat, hx, hy, sx=33, sy=40, z=5.0, r=2.6):
    rig.limb(sx, sy, hx, hy, r, r * 0.85, mat, z=z)
    rig.ellipse(hx, hy, 2.5, 2.4, "paper", z=z + 0.3)


def _handle(rig, gx, gy, a, back, ahead, z=5.1, r=1.2, mat="wood"):
    ux, uy = math.cos(a), math.sin(a)
    rig.limb(gx - ux * back, gy - uy * back, gx + ux * ahead, gy + uy * ahead, r, r, mat, z=z)
    return gx + ux * ahead, gy + uy * ahead, ux, uy


def _swing(t, up=-2.25, down=0.35):
    """Rozmach a úder: pomalu nahoru, rychle dolů, chvíli klid. Úder je v t = 0,5."""
    return _keys(t, [(0.0, -0.4), (0.3, up), (0.42, up - 0.1), (0.5, down), (0.7, down), (1.0, -0.4)])


# --------------------------------------------------------------------- povolání (t = 0..1 fáze smyčky)

def woodcutter(s, t):
    f = s.front
    split = _keys(t, [(0, 0), (0.49, 0), (0.5, 0.45), (0.7, 1), (0.86, 1), (0.87, 0), (1, 0)])
    f.limb(63, 57, 63, 54, 8, 7.4, "wood", z=1)
    f.ellipse(63, 52, 7.4, 2.6, "paper", z=1.1)
    f.line([(60, 52), (66, 52)], "rust")
    if t < 0.86:
        for side in (-1, 1):
            x, turn = 63 + side * (1.6 + split * 9), side * split * 1.1
            y = 45 + split * split * 9
            c, q = math.cos(turn), math.sin(turn)
            pts = [(-1.8, -6), (1.8, -6), (1.8, 6), (-1.8, 6)]
            f.poly([(x + a * c - b * q, y + a * q + b * c) for a, b in pts], "leather", z=1.3)
            f.poly([(x + a * c - b * q - side * 1.0, y + a * q + b * c) for a, b in ((-0.8, -6), (0.8, -6), (0.8, 6), (-0.8, 6))], "paper", z=1.31)
    if 0.48 < t < 0.66:
        for k in range(6):
            f.spark(63 + (k - 2.5) * 4 * (0.6 + split), 42 - abs(k - 2.5) * -2 - split * 10, "gold", 1 + k % 2)
    a = _swing(t)
    gx, gy = 38 + math.cos(a) * 7, 42 + math.sin(a) * 9
    hx, hy, ux, uy = _handle(f, gx, gy, a, 5, 15)
    f.poly([(hx - ux * 3 - uy * -1, hy - uy * 3 + ux * -1), (hx + ux * 2, hy + uy * 2), (hx + ux * 3 - uy * 7, hy + uy * 3 + ux * 7), (hx - ux * 5 - uy * 7, hy - uy * 5 + ux * 7)], "steel", z=5.4)
    _arm(f, "moss", gx, gy)
    b = s.back
    for row in range(3):
        for k in range(3 - row):
            b.ellipse(3 + k * 7 + row * 3.5, 56 - row * 6, 3.6, 3.4, "leather", z=row)
            b.ellipse(3 + k * 7 + row * 3.5, 56 - row * 6, 2.3, 2.1, "paper", z=row + 0.1)


def smith(s, t):
    f = s.front
    f.poly([(56, 59.6), (58, 53), (69, 53), (71, 59.6)], "wood", z=1)
    f.poly([(50, 44), (72, 43), (73, 48), (67, 49), (66, 53), (59, 53), (58, 49), (53, 48)], "steel", z=1.2)
    heat = 0.5 < t < 0.75
    f.limb(58, 42.4, 72, 42, 1.4, 1.4, "gold" if heat else "amber", z=1.4, glow=True)
    a = _swing(t, -2.0, 0.15)
    gx, gy = 41 + math.cos(a) * 6, 41 + math.sin(a) * 9 + 1
    hx, hy, ux, uy = _handle(f, gx, gy, a, 3, 13)
    f.poly([(hx + ux * p * 2.6 - uy * q * 4.6, hy + uy * p * 2.6 + ux * q * 4.6) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "steel", z=5.4)
    _arm(f, "flesh", gx, gy)
    if 0.48 < t < 0.75:
        k = (t - 0.48) * 4
        for i in range(9):
            q = -math.pi * (i + 0.5) / 9
            f.spark(64 + math.cos(q) * (6 + 14 * k), 41 + math.sin(q) * (5 + 12 * k), "amber", 1 + i % 2)
    b = s.back
    b.poly([(78, 59.6), (77, 38), (90, 38), (89, 59.6)], "stone", z=0, cells=7)
    for k in range(3):
        h = 9 + 4 * math.sin(t * TAU * 2 + k * 2)
        b.poly([(78 + k * 4, 38), (80 + k * 4 + math.sin(t * TAU + k), 38 - h), (82 + k * 4, 38)], "fire", z=0.2 + k * 0.1)


def miner(s, t):
    f = s.front
    f.blob([(66, 53, 8), (74, 51, 9), (71, 44, 6.4), (81, 55, 5)], "stone", z=1, cells=9)
    for k, (x, y) in enumerate(((68, 47), (76, 50), (72, 55))):
        f.poly([(x, y - 3), (x + 2, y), (x, y + 2.4), (x - 2, y)], "cyan" if (k + int(t * 6)) % 3 else "white", z=1.3, glow=True)
    a = _swing(t, -2.3, 0.05)
    gx, gy = 38 + math.cos(a) * 7, 41 + math.sin(a) * 9
    hx, hy, ux, uy = _handle(f, gx, gy, a, 5, 16)
    for side in (-1, 1):
        f.limb(hx, hy, hx - ux * 3 - uy * side * 9, hy - uy * 3 + ux * side * 9, 2, 0.6, "steel", z=5.4)
    _arm(f, "leather", gx, gy)
    if 0.48 < t < 0.72:
        k = (t - 0.48) * 4
        for i in range(7):
            q = -math.pi * (i + 0.5) / 7
            f.spark(64 + math.cos(q) * (5 + 13 * k), 44 + math.sin(q) * (5 + 12 * k), "white" if i % 2 else "cyan", 1 + i % 2)


def farmer(s, t):
    f = s.front
    for k in range(4):
        f.ellipse(52 + k * 10, 59, 5.6, 2.6, "leather", z=1 + k * 0.01)
        if k > 1:
            for d in (-1, 0, 1):
                f.limb(52 + k * 10, 57, 52 + k * 10 + d * 3 + math.sin(t * TAU) * 0.6, 51 - (d == 0) * 2, 0.9, 0.5, "moss", z=1.2)
    a = _keys(t, [(0, 0.35), (0.3, -1.5), (0.4, -1.6), (0.5, 0.75), (0.8, 0.95), (1, 0.35)])
    pull = _keys(t, [(0, 0), (0.5, 3), (0.8, -4), (1, 0)])
    gx, gy = 41 + math.cos(a) * 4 + pull, 42 + math.sin(a) * 6
    hx, hy, ux, uy = _handle(f, gx, gy, a, 9, 17)
    f.poly([(hx - uy * -1, hy + ux * -1), (hx + ux * 2, hy + uy * 2), (hx + ux * 1 - uy * 7, hy + uy * 1 + ux * 7), (hx - ux * 3 - uy * 6, hy - uy * 3 + ux * 6)], "steel", z=5.4)
    _arm(f, "leather", gx, gy)
    if 0.5 < t < 0.75:
        for i in range(5):
            f.spark(56 + i * 3 - pull, 56 - (i % 3) * 3, "gold", 1)


def sweeper(s, t):
    f = s.front
    sway = math.sin(t * TAU)
    a = 1.05 - sway * 0.32
    gx, gy = 42 + sway * 3, 43
    hx, hy, ux, uy = _handle(f, gx, gy, a, 15, 12, r=1.0)
    f.poly([(hx - uy * -2, hy + ux * -2), (hx - uy * 2, hy + ux * 2), (hx + ux * 9 - uy * 5, 60), (hx + ux * 9 + uy * 5, 60)], "paper", z=5.2)
    f.line([(hx - 3, hy + 2), (hx + 3, hy + 1)], "red")
    _arm(f, "teal", gx, gy)
    _arm(f, "teal", gx - ux * 8, gy - uy * 8, 32, 40, 4.9)
    if sway > 0.2:
        for i in range(4):
            f.spark(62 + i * 4 + sway * 4, 57 - (i % 2) * 3 - sway * 2, "gold", 1)
    for i in range(3):
        f.poly([(68 + i * 5, 59), (70 + i * 5 + sway, 57), (72 + i * 5, 59.6)], ("moss", "magma", "gold")[i], z=1)


def cook(s, t):
    f = s.front
    for k in range(3):
        h = 6 + 3 * math.sin(t * TAU * 2 + k * 2.2)
        f.poly([(58 + k * 5, 60), (60 + k * 5 + math.sin(t * TAU + k), 60 - h), (63 + k * 5, 60)], "fire", z=0.5 + k * 0.1)
    f.ellipse(65, 48, 11, 9, "stone_dark", z=1)
    f.ellipse(65, 41.5, 10, 3, "steel", z=1.2)
    f.ellipse(65, 41.5, 8.2, 2, "slime", z=1.3)
    a = t * TAU
    gx, gy = 47 + math.cos(a) * 3.4, 37 + math.sin(a) * 1.2
    f.limb(gx - 2, gy - 5, 64 + math.cos(a) * 5, 42 + math.sin(a) * 1.4, 1, 1.1, "wood", z=1.5)
    _arm(f, "bone", gx, gy)
    for k in range(3):
        u = (t + k / 3) % 1.0
        f.ellipse(62 + k * 4 + math.sin(u * TAU) * 2, 36 - u * 17, 1.5 + u * 2.4, 1.3 + u * 2, "bone", z=2)
    f.dot(62 + math.cos(a * 2) * 4, 41, "glow")


def bard(s, t):
    f = s.front
    strum = math.sin(t * TAU * 2)
    f.limb(38, 45, 57, 33, 1.3, 1.1, "wood", z=5)
    f.poly([(55, 35), (60, 29), (62, 32), (58, 36)], "wood", z=5.1)
    f.ellipse(36, 47, 8, 6.6, "leather", z=5.2, rot=-0.5)
    f.ellipse(38, 46, 2, 1.8, "stone_dark", z=5.3)
    f.line([(32, 50), (56, 34)], "cream")
    _arm(f, "red", 50, 38, 34, 39, 5.4)
    _arm(f, "red", 36 + strum * 1.5, 47 + strum * 3, 30, 40, 5.5)
    for k in range(3):
        u = (t + k / 3) % 1.0
        x, y = 58 + k * 7 + math.sin(u * TAU) * 3, 30 - u * 28
        f.ellipse(x, y, 1.9, 1.5, ("cyan", "gold", "pink")[k], z=6, glow=True)
        f.limb(x + 1.6, y, x + 1.6, y - 6, 0.6, 0.6, ("cyan", "gold", "pink")[k], z=6, glow=True)
        f.limb(x + 1.6, y - 6, x + 4, y - 4.6, 0.6, 0.6, ("cyan", "gold", "pink")[k], z=6, glow=True)


def carpenter(s, t):
    f = s.front
    for x in (54, 78):
        f.limb(x, 48, x - 4, 59, 1.3, 1.3, "wood", z=1)
        f.limb(x, 48, x + 4, 59, 1.3, 1.3, "wood", z=1.01)
    f.poly([(47, 45), (86, 45), (86, 48.6), (47, 48.6)], "paper", z=1.2)
    push = math.sin(t * TAU) * 6
    gx, gy = 49 + push, 38 + push * 0.45
    f.poly([(gx + 1, gy - 1.6), (gx + 21, gy + 9), (gx + 20, gy + 11.4), (gx, gy + 4)], "steel", z=1.4)
    for k in range(6):
        f.dot(gx + 3 + k * 3, gy + 5 + k * 1.25, "slate")
    f.poly([(gx - 4, gy - 3), (gx + 2, gy - 3), (gx + 2, gy + 4), (gx - 3, gy + 4)], "wood", z=1.5)
    _arm(f, "cloth_blue", gx, gy)
    for i in range(5):
        u = (t * 2 + i / 5) % 1.0
        f.spark(63 + (i - 2) * 2.4, 50 + u * 9, "gold", 1)
    f.poly([(56, 60), (64, 56.6), (72, 60)], "gold", z=0.9)


def fisher(s, t):
    f = s.front
    bite = _keys(t, [(0, 0), (0.6, 0), (0.66, 0.35), (0.7, 0), (0.75, 1), (0.92, 1), (1, 0)])
    a = -0.62 - bite * 0.75 + math.sin(t * TAU * 2) * 0.03
    gx, gy = 43, 42 - bite * 4
    hx, hy, ux, uy = _handle(f, gx, gy, a, 6, 34, r=0.9)
    f.ellipse(gx + ux * 4, gy + uy * 4 + 1.6, 1.9, 1.9, "steel", z=5.2)
    _arm(f, "slime_blue", gx, gy)
    lx, ly = _lerp(84, 74, bite), _lerp(74, 40, bite)
    f.line([(hx, hy), ((hx + lx) / 2 + 2, (hy + ly) / 2 + 3), (lx, ly)], "cream")
    if bite < 0.5:
        by = 73 + math.sin(t * TAU * 3) * 0.8 + bite * 6
        f.ellipse(84, by, 1.8, 1.8, "red", z=5)
        f.ellipse(84, by - 1.2, 1.5, 1, "bone", z=5.1)
    else:
        w = math.sin(t * TAU * 8) * 2
        f.ellipse(lx, ly + 5, 2.6, 5, "slime_blue", z=5)
        f.poly([(lx - 0.6, ly + 9), (lx - 3.4 + w, ly + 13), (lx + 3.4 + w, ly + 13)], "slime_blue", z=4.9)
        f.dot(lx + 1, ly + 2, "black")
        for k in range(4):
            f.spark(lx - 6 + k * 4, ly + 16 + (k % 2) * 4, "cyan", 1)
    b = s.back
    b.poly([(8, 60), (7, 50), (19, 50), (18, 60)], "leather", z=0)
    b.ellipse(13, 50, 6, 2.2, "stone_dark", z=0.1)
    b.poly([(12, 50), (10, 44), (14, 46), (16, 43), (15, 50)], "slime_blue", z=0.05)


def trainee(s, t):
    f = s.front
    hit = _keys(t, [(0, 0), (0.49, 0), (0.5, 1), (0.6, -0.6), (0.75, 0.3), (0.9, 0), (1, 0)])
    tilt = hit * 0.16
    def q(x, y):
        return 70 + x * math.cos(tilt) - y * math.sin(tilt), 60 + x * math.sin(tilt) + y * math.cos(tilt)
    f.limb(*q(0, 0), *q(0, -22), 1.8, 1.8, "wood", z=1)
    f.limb(*q(-11, -24), *q(11, -26), 1.8, 1.6, "wood", z=1.1)
    f.ellipse(*q(0, -21), 7, 8.6, "paper", z=1.2)
    f.ellipse(*q(0, -35), 5.4, 5.4, "paper", z=1.3)
    f.line([q(-6, -21), q(6, -21)], "red")
    f.line([q(-4, -27), q(5, -16)], "rust")
    f.poly([(62, 60), (70, 57), (78, 60)], "stone", z=1.4)
    a = _swing(t, -2.1, 0.1)
    gx, gy = 42 + math.cos(a) * 6, 41 + math.sin(a) * 8
    hx, hy, ux, uy = _handle(f, gx, gy, a, 3, 3, r=1.3)
    f.limb(hx, hy, hx + ux * 19, hy + uy * 19, 1.9, 0.8, "steel", z=5.2)
    f.limb(hx - uy * 4, hy + ux * 4, hx + uy * 4, hy - ux * 4, 1.2, 1.2, "gold", z=5.25)
    _arm(f, "steel", gx, gy)
    if 0.48 < t < 0.62:
        for i in range(6):
            q2 = i / 6 * TAU
            f.spark(64 + math.cos(q2) * 9, 38 + math.sin(q2) * 9, "white", 1 + i % 2)


def rower(s, t):
    """Lodník ve veslici: záběr oběma rukama. Vesla jsou v modelu lodi, aby seděla k vodě."""
    pull = math.sin(t * TAU)
    f = s.front
    if s.facing == "side":
        _arm(f, "cloth_blue", 42 + pull * 5, 45 - math.cos(t * TAU) * 2)
    else:
        for side in (-1, 1):
            _arm(f, "cloth_blue", 32 + side * (13 + pull * 2), 48 + pull * 3, 32 + side * 9, 40)


# povolání: (vzhled, kresba, snímků, fps, snímek úderu nebo -1, směry)
WORKERS = {
    "woodcutter": (Look(robe="moss", robe_light="leaf", robe_shade="forest", trim="bark", hat="cap", hat_color="red", weapon="none", beard="rust", hair="rust"), woodcutter, 14, 9.0, 7, ("side",)),
    "smith": (Look(robe="slate", robe_light="dusk", robe_shade="night", trim="clay", hat="none", weapon="none", uniform="apron", beard="umber", hair="umber"), smith, 10, 9.0, 5, ("side",)),
    "miner": (Look(robe="bark", robe_light="clay", robe_shade="umber", trim="gold", hat="cap", hat_color="gold", weapon="none", hair="black"), miner, 12, 9.0, 6, ("side",)),
    "farmer": (Look(robe="bark", robe_light="tan", robe_shade="umber", trim="leaf", hat="cap", hat_color="yellow", weapon="none", hair="rust"), farmer, 12, 8.0, 6, ("side",)),
    "sweeper": (Look(robe="teal", robe_light="mint", robe_shade="abyss", trim="white", hat="hood", hat_color="cream", hat_shade="tan", weapon="none", hair="clay"), sweeper, 10, 9.0, -1, ("side",)),
    "cook": (Look(robe="mist", robe_light="white", robe_shade="ash", trim="red", hat="chef", weapon="none", uniform="apron", hair="umber"), cook, 10, 8.0, -1, ("side",)),
    "bard": (Look(robe="red", robe_light="salmon", robe_shade="wine", trim="gold", hat="wizard", hat_color="moss", hat_shade="forest", hat_band="gold", weapon="none", hair="gold"), bard, 12, 8.0, -1, ("side",)),
    "carpenter": (Look(robe="denim", robe_light="sky", robe_shade="navy", trim="tan", hat="cap", hat_color="tan", weapon="none", uniform="apron", hair="bark"), carpenter, 10, 10.0, -1, ("side",)),
    "fisher": (Look(robe="ocean", robe_light="sky", robe_shade="abyss", trim="cream", hat="cap", hat_color="yellow", weapon="none", beard="ash", hair="ash"), fisher, 24, 6.0, 18, ("side",)),
    "trainee": (Look(robe="ash", robe_light="mist", robe_shade="dusk", trim="red", hat="cap", hat_color="slate", weapon="none", hair="umber"), trainee, 12, 10.0, 6, ("side",)),
    "rower": (Look(robe="navy", robe_light="denim", robe_shade="night", trim="white", hat="cap", hat_color="tan", weapon="none", hair="umber"), rower, 10, 5.0, -1, ("down", "up", "side")),
}


def everyone() -> dict:
    from trades import TRADES      # řemesla používají pomůcky odsud, proto až tady
    return {**WORKERS, **TRADES}


def frames(name: str) -> list[list[Image.Image]]:
    look, paint, count, _, impact, facings = everyone()[name]
    rows = []
    for facing in facings:
        row = []
        for i in range(count):
            t = i / count
            sunk = 1 if impact >= 0 and impact <= i < impact + 2 else 0
            scene = Scene(look, Pose(hands=False, bob=sunk or (1 if impact < 0 and i % count >= count // 2 else 0), lean=sunk, blink=i == count - 1), facing)
            paint(scene, t)
            row.append(scene.image())
        rows.append(row)
    return rows


def build_all() -> list[str]:
    files = []
    for name, (_, _, count, fps, impact, facings) in everyone().items():
        sheet(frames(name)).save(out(f"sprites/workers/{name}.png"))
        meta = {"frame_size": [W, H], "directions": list(facings), "impact": impact, "animations": {"work": {"row": 0, "frames": count, "fps": fps, "loop": True}}}
        out(f"sprites/workers/{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8", newline="\n")
        files.append(f"sprites/workers/{name}.png")
    return files

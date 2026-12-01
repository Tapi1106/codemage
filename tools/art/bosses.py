"""Bossové (D-124): velké sprity 128×128 kreslené rendererem sculpt.py, animace idle / move / attack / hit /
death / charge (nabíjení silného útoku). Každý boss = funkce `draw(rig, p)` s pózou `p` (slovník čísel).
"""
from __future__ import annotations

import json
import math

from PIL import Image

from common import out, sheet
from sculpt import Rig, aura, dissolve, flash, tint_hurt

S = 128          # velikost rámečku bosse
GROUND = 123     # y chodidel

BOSS_ANIMS = {   # název: (fps, loop)
    "idle": (5.0, True), "move": (8.0, True), "attack": (12.0, False), "hit": (10.0, False),
    "death": (10.0, False), "charge": (10.0, True),
}


def P(**kw) -> dict:
    base = {"breath": 0.0, "arm_l": 0.0, "arm_r": 0.0, "lean": 0.0, "crouch": 0.0, "glow": 0.0, "step": 0.0,
            "t": 0.0, "charge": 0.0, "open": 0.0, "phase": 0}
    base.update(kw)
    return base


def _sparks_converge(rig: Rig, cx: float, cy: float, k: float, glow: str, n: int = 14, seed: int = 3) -> None:
    """Energie se stahuje do bodu (nabíjení): jiskry na spirále, k = 0..1 fáze snímku."""
    for i in range(n):
        a = math.tau * i / n + k * 1.7
        r = 50 - ((k * 30 + i * 11) % 44)
        rig.spark(cx + math.cos(a) * r, cy + math.sin(a) * r * 0.7, glow, 3 if i % 4 == 0 else (2 if i % 2 else 1))


def _slash(rig: Rig, i: int, glow: str) -> None:
    """Oblouk úderu před bossem (útok)."""
    for k in range(18):
        a = math.radians(-60 + k * 7 + (i - 3) * 25)
        r = 52 - abs(k - 9) * 0.6
        rig.spark(64 + math.cos(a) * r, 70 + math.sin(a) * r * 0.7, glow, 2 if 4 < k < 14 else 1)


def _burst(rig: Rig, cx: float, cy: float, r: float, glow: str, n: int = 12) -> None:
    for i in range(n):
        a = math.tau * i / n
        rig.spark(cx + math.cos(a) * r, cy + math.sin(a) * r * 0.8, glow, 3 if i % 3 == 0 else 2)


# =============================================================================== Strážce Typů
def _poly_c(cx, cy, pts):
    return [(cx + x, cy + y) for x, y in pts]


def guardian(rig: Rig, p: dict, mat="stone", accent=("cyan", "amber"), emblem=None, crystals=None) -> None:
    """Kamenný kolos: deskové kamenné tělo, hlava se dvěma tvářemi (int hranatá / double kulatá) zapuštěná
    mezi obřími rameny, runové jádro na hrudi se svítícími žilami, masivní pěsti, levitující úlomky."""
    b = p["breath"] * 1.5
    c = p["crouch"] * 8
    lean = p["lean"] * 5
    cx = 64 + lean
    top = 30 + c - b
    g1, g2 = accent
    core = [g1, "amber", "red"][min(int(p["phase"]), 2)] if p["phase"] else g1
    dark = "stone_dark" if mat == "stone" else mat
    # nohy – krátké a masivní
    st = p["step"]
    for side, sx in ((-1, cx - 18), (1, cx + 18)):
        lift = max(0.0, st * side) * 5
        rig.poly([(sx - 10, 84 + c), (sx + 10, 84 + c), (sx + 12, GROUND - 10 - lift), (sx - 11, GROUND - 10 - lift)], mat, z=1, cells=3)
        rig.poly([(sx - 15 + side * 2, GROUND - 12 - lift), (sx + 14 + side * 2, GROUND - 12 - lift), (sx + 16 + side * 2, GROUND - lift),
                  (sx - 16 + side * 2, GROUND - lift)], dark, z=1.5, cells=2)
    # pánev
    rig.poly([(cx - 24, 76 + c), (cx + 24, 76 + c), (cx + 20, 92 + c), (cx - 20, 92 + c)], dark, z=2, cells=3)
    # trup – široký hrudník zužující se do pasu
    rig.poly([(cx - 38, top + 12), (cx - 20, top + 4), (cx + 20, top + 4), (cx + 38, top + 12), (cx + 30, top + 38),
              (cx + 20, 82 + c), (cx - 20, 82 + c), (cx - 30, top + 38)], mat, z=3, cells=11)
    # ramena – obří balvany s kamennými hroty
    for side in (-1, 1):
        sx = cx + side * 38
        rig.poly([(sx - side * 16, top + 2), (sx + side * 2, top - 10), (sx + side * 16, top - 2), (sx + side * 18, top + 18),
                  (sx + side * 4, top + 26), (sx - side * 14, top + 18)], mat, z=4, cells=5)
        for k, (ox, h) in enumerate(((-4, 12), (6, 9))):
            bx = sx + side * ox
            if crystals:
                rig.poly([(bx - 4, top - 6), (bx + side * 3, top - 6 - h - p["glow"] * 2), (bx + 4, top - 6)], crystals, z=4.5, glow=True)
            else:
                rig.poly([(bx - 4, top - 5), (bx + side * 2, top - 5 - h), (bx + 4, top - 5)], dark, z=3.9)
    # hrudní runa (jádro)
    jy = top + 24
    rig.poly([(cx, jy - 13), (cx + 12, jy), (cx, jy + 13), (cx - 12, jy)], "stone_dark", z=5)
    gr = 7 + p["glow"] * 2
    rig.poly([(cx, jy - gr), (cx + gr * 0.75, jy), (cx, jy + gr), (cx - gr * 0.75, jy)], core, z=6, glow=True)
    # svítící žíly z jádra (silnější při záři)
    veins = ([(cx - 9, jy + 2), (cx - 19, jy + 9), (cx - 22, jy + 22)], [(cx + 9, jy - 2), (cx + 21, jy - 7), (cx + 28, jy + 4)],
             [(cx - 2, jy + 12), (cx - 1, jy + 26), (cx + 6, 80 + c)], [(cx - 6, jy - 9), (cx - 14, jy - 18)])
    for v in veins:
        rig.crack(v, depth=4)
    if p["glow"] > 0.25:
        for v in veins[: 2 + int(p["glow"] * 2)]:
            rig.line(v, GLOW_LINE[core])
    # paže (arm 0 = dole u těla, 1 = vzpažená)
    for side, arm in ((-1, p["arm_l"]), (1, p["arm_r"])):
        sx, sy = cx + side * 44, top + 12
        ang = math.radians(95 - arm * 140) if side > 0 else math.radians(85 + arm * 140)
        ex, ey = sx + math.cos(ang) * 22, sy + math.sin(ang) * 22
        rig.limb(sx, sy, ex, ey, 9, 8, mat, z=7, cells=3)
        fa = ang - side * math.radians(8 + 30 * arm)
        hx, hy = ex + math.cos(fa) * 18, ey + math.sin(fa) * 18
        hx = min(max(hx, 16), 112)
        rig.limb(ex, ey, hx, hy, 10, 12, mat, z=7.2, cells=3)
        # pěst – hranatý balvan
        rig.poly(_poly_c(hx, hy + 4, [(-12, -9), (2, -13), (13, -7), (14, 8), (2, 13), (-12, 9)]), dark, z=7.5, cells=4)
        for k in range(3):
            rig.crack([(hx - 9 + k * 6, hy - 2), (hx - 8 + k * 6, hy + 6)], depth=2)
        if p["glow"] > 0.6:
            rig.poly(_poly_c(hx, hy + 4, [(0, -4), (3, 0), (0, 4), (-3, 0)]), core, z=8, glow=True)
    # hlava zapuštěná mezi rameny: vlevo int (hranatá), vpravo double (kulatá)
    hy = top - 4
    rig.poly([(cx - 20, hy - 10), (cx - 1, hy - 12), (cx - 1, hy + 10), (cx - 18, hy + 9)], mat, z=9, cells=2)
    rig.ellipse(cx + 10, hy - 1, 11, 11, mat, z=9.1)
    # obočí – převis
    rig.poly([(cx - 22, hy - 8), (cx - 1, hy - 10), (cx - 1, hy - 5), (cx - 21, hy - 4)], dark, z=9.5)
    rig.poly([(cx + 0, hy - 8), (cx + 20, hy - 8), (cx + 21, hy - 4), (cx + 0, hy - 4)], dark, z=9.5)
    rig.crack([(cx - 1, hy - 12), (cx - 1, hy + 10)], depth=3)
    # oči: štěrbiny int, kulaté double
    rig.rect(cx - 17, hy - 3, cx - 12, hy - 1, g1, z=10, glow=True)
    rig.rect(cx - 9, hy - 3, cx - 4, hy - 1, g1, z=10, glow=True)
    rig.ellipse(cx + 6, hy - 1, 2, 2, g2, z=10, glow=True)
    rig.ellipse(cx + 15, hy - 1, 2, 2, g2, z=10, glow=True)
    rig.line([(cx - 16, hy + 5), (cx - 5, hy + 5)], "black")
    rig.line([(cx + 5, hy + 6), (cx + 15, hy + 6)], "black")
    if emblem:
        emblem(rig, cx, top, p)
    # levitující úlomky
    for i, (ox, oy) in enumerate(((-54, -8), (52, -2), (-50, 44), (54, 40))):
        fy = math.sin(p["t"] * math.tau + i * 1.7) * 3
        rig.poly(_poly_c(cx + ox, top + oy + fy, [(-4, -3), (1, -5), (5, -1), (3, 4), (-3, 4)]), mat, z=0.5 if i < 2 else 11, cells=1)
        if p["glow"] > 0.7:
            rig.spark(cx + ox, top + oy + fy + 6, core, 1)


# =============================================================================== Lavinový Golem
def avalanche_golem(rig: Rig, p: dict) -> None:
    guardian(rig, p, mat="ice", accent=("white", "cyan"), crystals="white")
    cx, top = 64 + p["lean"] * 5, 30 + p["crouch"] * 8 - p["breath"] * 1.5
    # sněhová čepice na ramenou a ledové rampouchy
    for side in (-1, 1):
        sx = cx + side * 38
        rig.poly([(sx - 14, top - 4), (sx + 14, top - 4), (sx + 10, top + 1), (sx - 10, top + 1)], "bone", z=4.2)
        for k in range(3):
            x = sx - 8 + k * 7
            rig.poly([(x - 2, top + 16), (x + 2, top + 16), (x, top + 24 + k % 2 * 3)], "ice", z=4.3)
    if p["glow"] > 0.5:
        for i in range(6):
            a = math.tau * i / 6 + p["t"] * 2
            rig.spark(cx + math.cos(a) * 46, top + 30 + math.sin(a) * 30, "white", 1 + i % 2)


# =============================================================================== Dvouhlavý Vlk
def _leg(rig, hx, hy, fx, fy, r, mat, z, back=False):
    """Psí noha: stehno → hlezno/zápěstí → tlapa (kloub dozadu u zadních nohou)."""
    kx = (hx + fx) / 2 + (-6 if back else 4)
    ky = (hy + fy) / 2 - 2
    rig.limb(hx, hy, kx, ky, r, r * 0.65, mat, z=z)
    rig.limb(kx, ky, fx, fy - 3, r * 0.6, r * 0.45, mat, z=z + 0.01)
    rig.poly([(fx - 4, fy - 4), (fx + 7, fy - 4), (fx + 8, fy), (fx - 5, fy)], mat, z=z + 0.02)


def two_headed_wolf(rig: Rig, p: dict, heads: int = 2) -> None:
    """Obří vlk z boku (hlavy vpravo): svalnaté tělo, hříva kostěných bodlin, dvě hlavy s rozevřenými
    tlamami a tesáky, rudé a zelené oči."""
    c = p["crouch"] * 7
    lunge = p["lean"] * 10
    st = p["step"]
    bx = 52 + lunge
    by = 66 + c - p["breath"]
    fur, dark = "stone", "fur"
    # ocas
    rig.limb(bx - 30, by - 4, bx - 46, by - 18 - p["breath"] * 3, 9, 6, dark, z=1)
    rig.limb(bx - 46, by - 18 - p["breath"] * 3, bx - 56, by - 34, 6, 2, dark, z=1.1)
    # zadní nohy
    _leg(rig, bx - 22, by + 2, bx - 30 - st * 6, GROUND, 9, dark, 2, back=True)
    _leg(rig, bx - 14, by + 4, bx - 18 + st * 6, GROUND, 10, fur, 3, back=True)
    # tělo – hrudník vpředu mohutnější
    rig.blob([(bx - 20, by - 2, 16), (bx - 4, by - 6, 19), (bx + 14, by - 10, 22)], fur, z=4)
    rig.blob([(bx - 2, by + 8, 10), (bx + 14, by + 6, 12)], "bone", z=4.1)   # světlé břicho
    # hříva kostěných bodlin
    for i in range(10):
        x = bx - 22 + i * 5.5
        h = 8 + (i % 3) * 4 + (8 if i in (6, 7, 8) else 0)
        rig.poly([(x - 4, by - 18 + (i < 5) * 4), (x + 3, by - 22 - h + (i < 5) * 4), (x + 4, by - 15 + (i < 5) * 4)], "bone", z=4.5)
    # přední nohy
    _leg(rig, bx + 12, by + 2, bx + 16 - st * 6 + lunge * 0.4, GROUND, 9, dark, 5)
    _leg(rig, bx + 22, by + 4, bx + 26 + st * 6 + lunge * 0.4, GROUND, 10, fur, 6)
    for k in range(3):
        rig.dot(bx + 32 + st * 6 + lunge * 0.4 + k * 2, GROUND, "white")
    # dvě hlavy (zadní výš, přední níž a blíž)
    jaw = p["open"] if p["open"] else (0.85 if p["arm_r"] > 0.5 else 0.25)
    head_list = ((bx + 30, by - 34, "red"), (bx + 40, by - 14, "lime")) if heads == 2 else ((bx + 36, by - 24, "amber"),)
    for k, (hx, hy, eye) in enumerate(head_list):
        hx += lunge * 0.5
        z0 = 6.5 + k * 2
        rig.limb(bx + 12, by - 10 - k * 2, hx - 6, hy + 4, 14, 11, fur, z=z0)
        rig.blob([(hx, hy, 13), (hx - 7, hy - 2, 12)], fur, z=z0 + 0.1)
        rig.poly([(hx - 14, hy - 6), (hx - 10, hy - 26), (hx - 2, hy - 10)], dark, z=z0 + 0.2)     # uši
        rig.poly([(hx - 5, hy - 10), (hx + 1, hy - 24), (hx + 6, hy - 8)], fur, z=z0 + 0.2)
        op = jaw * 10
        # horní čelist (čenich) a dolní čelist
        rig.poly([(hx + 2, hy - 8), (hx + 26, hy - 3 - op * 0.3), (hx + 28, hy + 3 - op * 0.3), (hx + 4, hy + 4)], fur, z=z0 + 0.3)
        rig.poly([(hx + 2, hy + 4), (hx + 23, hy + 6 + op), (hx + 21, hy + 10 + op), (hx, hy + 11)], dark, z=z0 + 0.25)
        if op > 2:
            rig.poly([(hx + 6, hy + 4), (hx + 24, hy + 2 - op * 0.3), (hx + 21, hy + 6 + op), (hx + 4, hy + 8)], "red", z=z0 + 0.26)
        for t in range(4):
            tx = hx + 9 + t * 4
            rig.poly([(tx, hy + 3 - t * 0.3), (tx + 2, hy + 3 - t * 0.3), (tx + 1, hy + 7)], "bone", z=z0 + 0.4)
            rig.poly([(tx, hy + 7 + op), (tx + 2, hy + 7 + op), (tx + 1, hy + 3 + op)], "bone", z=z0 + 0.4)
        rig.ellipse(hx + 27, hy - 1 - op * 0.3, 2, 2, "stone_dark", z=z0 + 0.45)
        rig.poly([(hx - 1, hy - 6), (hx + 7, hy - 4), (hx + 1, hy - 1)], eye, z=z0 + 0.5, glow=True)
        rig.crack([(hx - 8, hy - 8), (hx - 2, hy - 4)], depth=2)   # zamračené čelo
        if p["glow"] > 0.6:
            rig.spark(hx + 10, hy - 10, eye, 1)
    # jizvy
    rig.crack([(bx - 12, by - 12), (bx - 6, by + 2)], depth=2)
    rig.crack([(bx + 2, by - 14), (bx + 8, by - 2)], depth=2)


# =============================================================================== Archivář
def archivist(rig: Rig, p: dict) -> None:
    """Obří knihovník v kápi: plášť z pergamenových svitků, zlaté kování, prázdná tvář se dvěma světly,
    kolem levitují knihy, v rukou svítící svitek."""
    c = p["crouch"] * 6
    cx = 64 + p["lean"] * 5
    top = 22 + c - p["breath"] * 1.5
    # plášť (zvon)
    rig.poly([(cx - 18, top + 18), (cx + 18, top + 18), (cx + 38, GROUND - 2), (cx - 38, GROUND - 2)], "leather", z=2, cells=0)
    rig.poly([(cx - 12, top + 22), (cx + 12, top + 22), (cx + 18, GROUND - 2), (cx - 18, GROUND - 2)], "paper", z=2.5)
    for k in range(5):
        y = top + 34 + k * 14
        rig.line([(cx - 10 - k, y), (cx + 10 + k, y)], "bark")
        rig.line([(cx - 8 - k, y + 4), (cx + 4 + k, y + 4)], "rust")
    # zlaté lemy
    for side in (-1, 1):
        rig.poly([(cx + side * 12, top + 22), (cx + side * 14, top + 22), (cx + side * 20, GROUND - 2), (cx + side * 17, GROUND - 2)], "gold", z=2.6)
    # roztřepený lem pláště
    for i in range(9):
        x = cx - 36 + i * 9
        rig.poly([(x, GROUND - 4), (x + 9, GROUND - 4), (x + 4, GROUND + 2)], "leather", z=2.1)
    # ramena a kápě
    rig.blob([(cx - 22, top + 18, 12), (cx + 22, top + 18, 12), (cx, top + 12, 16)], "leather", z=3)
    rig.poly([(cx - 17, top + 10), (cx, top - 20), (cx + 17, top + 10), (cx + 12, top + 18), (cx - 12, top + 18)], "leather", z=4)
    rig.ellipse(cx, top + 4, 10, 11, "stone_dark", z=4.5)
    rig.ellipse(cx - 4, top + 3, 2, 3, "gold", z=5, glow=True)
    rig.ellipse(cx + 4, top + 3, 2, 3, "gold", z=5, glow=True)
    # paže se svitkem
    lift = (p["arm_l"] + p["arm_r"]) / 2
    for side in (-1, 1):
        rig.limb(cx + side * 24, top + 20, cx + side * 26, top + 46 - lift * 18, 7, 6, "leather", z=5)
        rig.ellipse(cx + side * 25, top + 48 - lift * 18, 5, 5, "bone", z=5.2)
    sy = top + 44 - lift * 18
    rig.rect(cx - 26, sy - 6, cx + 26, sy + 8, "paper", z=6)
    rig.ellipse(cx - 27, sy + 1, 3, 8, "wood", z=6.1)
    rig.ellipse(cx + 27, sy + 1, 3, 8, "wood", z=6.1)
    for k in range(3):
        rig.line([(cx - 20, sy - 2 + k * 4), (cx + 18 - k * 6, sy - 2 + k * 4)], "bark")
    if p["glow"] > 0.4:
        rig.rect(cx - 6, sy - 3, cx + 6, sy + 5, "gold", z=6.5, glow=True)
    # levitující knihy
    for i, (ox, oy, col) in enumerate(((-46, 10, "red"), (46, 0, "cloth_blue"), (-48, 52, "moss"), (48, 46, "purple"))):
        fy = math.sin(p["t"] * math.tau + i * 1.9) * 4
        bx, by = cx + ox, top + oy + fy
        rig.poly([(bx - 9, by - 6), (bx + 9, by - 8), (bx + 10, by + 5), (bx - 8, by + 7)], col, z=8)
        rig.line([(bx - 7, by + 5), (bx + 8, by + 3)], "cream")
        if p["glow"] > 0.6:
            rig.spark(bx, by - 12, "gold", 2)


# =============================================================================== Hydra
def hydra(rig: Rig, p: dict) -> None:
    """Bažinná hydra: slizové tělo v kaluži, tři šupinaté krky, hlavy s rohy a svítícíma očima."""
    c = p["crouch"] * 6
    cx = 64
    base = GROUND - 8
    # kaluž a tělo
    rig.ellipse(cx, GROUND - 3, 52, 7, "slime_blue", z=0.5)
    rig.blob([(cx - 22, base - 8 + c, 18), (cx + 22, base - 8 + c, 18), (cx, base - 16 + c, 24)], "teal", z=1)
    for i in range(5):
        rig.ellipse(cx - 30 + i * 15, base - 2, 6, 3, "slime_blue", z=1.2)
    heads = ((-30, "lime", 0.0), (0, "amber", 0.5), (30, "pink", 1.0))
    for k, (ox, eye, ph) in enumerate(heads):
        sway = math.sin(p["t"] * math.tau + ph * 2) * 4
        reach = (p["arm_r"] if k == 1 else (p["arm_l"] + p["arm_r"]) / 2) * 12
        hx = cx + ox * (1.35 + p["lean"] * 0.2) + sway
        hy = 30 - (8 if k == 1 else 0) + c - reach * 0.6 + p["lean"] * 10
        mx, my = cx + ox * 0.6, base - 38 + c
        z = 3 + (2 if k == 1 else 0)
        bend = (-10 if k == 0 else (10 if k == 2 else 0)) + sway
        m2x, m2y = (mx + hx) / 2 + bend, (my + hy) / 2 + 4
        rig.limb(cx + ox * 0.3, base - 20 + c, mx, my, 11, 10, "teal", z=z)
        rig.limb(mx, my, m2x, m2y, 10, 9, "teal", z=z + 0.05)
        rig.limb(m2x, m2y, hx, hy + 8, 9, 8, "teal", z=z + 0.1)
        rig.limb(mx + 4, my, m2x + 4, m2y, 4, 3, "bone", z=z + 0.06)   # světlé břišní šupiny
        for t in range(4):   # hřbetní ploutev
            tx, ty = mx + (hx - mx) * t / 4, my + (hy - my) * t / 4
            rig.poly([(tx - 3, ty - 5), (tx - 1, ty - 12), (tx + 3, ty - 5)], "moss", z=z - 0.05)
        # hlava
        rig.poly([(hx - 15, hy - 5), (hx + 2, hy - 13), (hx + 18, hy - 3), (hx + 16, hy + 7), (hx - 12, hy + 10)], "teal", z=z + 0.3)
        for t in range(4):
            rig.poly([(hx - 4 + t * 4, hy + 6), (hx - 2 + t * 4, hy + 6), (hx - 3 + t * 4, hy + 10)], "bone", z=z + 0.35)
        op = p["open"] * 6 if k == 1 else p["open"] * 4
        rig.poly([(hx - 8, hy + 6), (hx + 12, hy + 5 + op), (hx + 9, hy + 10 + op), (hx - 7, hy + 11)], "moss", z=z + 0.25)
        if op > 2:
            rig.poly([(hx - 6, hy + 6), (hx + 10, hy + 5), (hx + 8, hy + 8 + op)], "red", z=z + 0.26)
        rig.poly([(hx - 10, hy - 4), (hx - 18, hy - 16), (hx - 6, hy - 8)], "bone", z=z + 0.4)
        rig.poly([(hx + 2, hy - 9), (hx + 4, hy - 20), (hx + 8, hy - 7)], "bone", z=z + 0.4)
        rig.poly([(hx - 2, hy - 3), (hx + 5, hy - 4), (hx + 1, hy + 1)], eye, z=z + 0.5, glow=True)
        if p["glow"] > 0.5:
            rig.spark(hx + 12, hy + 12 + op, eye, 2)


# =============================================================================== Stín Dangling
def dangling_shadow(rig: Rig, p: dict) -> None:
    """Přízrak z Propasti ukazatelů: vznášející se roztřepený plášť s chapadly, lebka pod kápí,
    svítící oči, kolem visí přetržené řetězy (visící ukazatele) a nad hlavou svítí runa."""
    hover = math.sin(p["t"] * math.tau) * 3
    cx = 64 + p["lean"] * 6
    top = 26 + p["crouch"] * 5 + hover
    # chapadla pláště
    for i in range(7):
        x = cx - 30 + i * 10
        wig = math.sin(p["t"] * math.tau + i) * 4
        rig.limb(x, top + 62, x + wig, top + 90 + (i % 3) * 5, 5, 1.5, "shadow", z=1)
    rig.poly([(cx - 20, top + 14), (cx + 20, top + 14), (cx + 34, top + 66), (cx - 34, top + 66)], "purple", z=2)
    rig.poly([(cx - 8, top + 20), (cx + 8, top + 20), (cx + 10, top + 66), (cx - 10, top + 66)], "shadow", z=2.2)
    for side in (-1, 1):   # stříbrné lemy
        rig.line([(cx + side * 8, top + 20), (cx + side * 11, top + 66)], "mist")
        rig.line([(cx + side * 20, top + 14), (cx + side * 34, top + 66)], "ash")
    # ruce s drápy
    for side, arm in ((-1, p["arm_l"]), (1, p["arm_r"])):
        sx, sy = cx + side * 22, top + 20
        ex, ey = sx + side * (16 + arm * 6), sy + 18 - arm * 30
        rig.limb(sx, sy, ex, ey, 7, 5, "purple", z=3)
        for f in range(3):
            fx = ex + side * (2 + f * 3)
            rig.limb(ex, ey, fx + side * 2, ey - 8 + f * 3, 2, 1, "bone", z=3.2)
    # kápě a lebka
    rig.poly([(cx - 22, top + 18), (cx - 16, top - 10), (cx, top - 18), (cx + 16, top - 10), (cx + 22, top + 18)], "shadow", z=4)
    rig.ellipse(cx, top + 4, 11, 12, "bone", z=4.5)
    rig.ellipse(cx, top + 14, 7, 4, "bone", z=4.5)
    rig.ellipse(cx - 5, top + 3, 3, 3, "black" and "stone_dark", z=4.6)
    rig.ellipse(cx + 5, top + 3, 3, 3, "stone_dark", z=4.6)
    rig.ellipse(cx - 5, top + 3, 1.5, 1.5, "cyan", z=5, glow=True)
    rig.ellipse(cx + 5, top + 3, 1.5, 1.5, "cyan", z=5, glow=True)
    for t in range(4):
        rig.line([(cx - 5 + t * 3, top + 13), (cx - 5 + t * 3, top + 16)], "night")
    # runa nad hlavou
    gy = top - 26
    rig.poly([(cx, gy - 7 - p["glow"] * 2), (cx + 6, gy), (cx, gy + 7), (cx - 6, gy)], "pink", z=6, glow=True)
    # visící řetězy (dangling pointers)
    for i, ox in enumerate((-44, 44, -40, 40)):
        x0, y0 = cx + ox, top + (0 if i < 2 else 34)
        for k in range(5):
            y = y0 + k * 5 + math.sin(p["t"] * math.tau + i) * 2
            rig.rect(x0 - 1, y, x0 + 2, y + 3, "steel", z=7)
        rig.poly([(x0 - 3, y0 + 26), (x0 + 3, y0 + 26), (x0, y0 + 31)], "cyan" if i % 2 else "pink", z=7.2, glow=True)


# =============================================================================== Rytíř Dědičnosti
def inheritance_knight(rig: Rig, p: dict) -> None:
    """Obří rytíř v plátové zbroji: helmice s chocholem a svítícím hledím, štít se znakem dědičnosti
    (rodič → potomek), runový meč."""
    c = p["crouch"] * 7
    cx = 62 + p["lean"] * 5
    top = 26 + c - p["breath"] * 1.5
    st = p["step"]
    # nohy
    for side in (-1, 1):
        lift = max(0.0, st * side) * 4
        rig.limb(cx + side * 12, 80 + c, cx + side * 14, GROUND - 10 - lift, 9, 8, "steel", z=1)
        rig.poly([(cx + side * 14 - 9, GROUND - 12 - lift), (cx + side * 14 + 11, GROUND - 12 - lift), (cx + side * 14 + 12, GROUND - lift),
                  (cx + side * 14 - 10, GROUND - lift)], "steel", z=1.2)
        rig.ellipse(cx + side * 13, 92 + c, 6, 5, "gold", z=1.3)
    # tasety a tabard
    rig.poly([(cx - 22, 70 + c), (cx + 22, 70 + c), (cx + 26, 88 + c), (cx - 26, 88 + c)], "steel", z=2)
    rig.poly([(cx - 8, 66 + c), (cx + 8, 66 + c), (cx + 9, 100 + c), (cx, 104 + c), (cx - 9, 100 + c)], "red", z=2.2)
    # trup
    rig.poly([(cx - 26, top + 14), (cx + 26, top + 14), (cx + 22, 74 + c), (cx - 22, 74 + c)], "steel", z=3)
    rig.line([(cx, top + 18), (cx, 72 + c)], "white")
    rig.ellipse(cx, top + 34, 7, 7, "gold", z=3.5)
    # nárameníky
    for side in (-1, 1):
        rig.blob([(cx + side * 28, top + 16, 13)], "steel", z=4)
        for k in range(3):
            rig.poly([(cx + side * (20 + k * 7), top + 6), (cx + side * (23 + k * 7), top - 6 - (k == 1) * 4), (cx + side * (26 + k * 7), top + 7)], "steel", z=4.1)
        for k in range(3):
            rig.line([(cx + side * (20 + k * 4), top + 8 + k * 3), (cx + side * (34 + k), top + 12 + k * 3)], "navy")
    # helmice
    rig.poly([(cx - 13, top + 10), (cx - 13, top - 8), (cx, top - 14), (cx + 13, top - 8), (cx + 13, top + 10)], "steel", z=5)
    rig.rect(cx - 10, top - 3, cx + 10, top + 0, "black" and "stone_dark", z=5.5)
    rig.rect(cx - 8, top - 2, cx + 8, top - 1, "red", z=6, glow=True)
    for k in range(4):
        rig.line([(cx - 6 + k * 4, top + 3), (cx - 6 + k * 4, top + 8)], "night")
    # rohy helmice
    for side in (-1, 1):
        rig.limb(cx + side * 11, top - 6, cx + side * 24, top - 14, 4.5, 3, "bone", z=5.2)
        rig.limb(cx + side * 24, top - 14, cx + side * 27, top - 28, 3, 1, "bone", z=5.2)
    # chochol
    for k in range(5):
        rig.limb(cx, top - 13, cx - 10 - k * 4, top - 22 + k * 5 + math.sin(p["t"] * math.tau + k) * 2, 4, 2, "red", z=4.8)
    # levá ruka se štítem
    rig.limb(cx - 30, top + 20, cx - 36, top + 42, 7, 6, "steel", z=6)
    sx, sy = cx - 38, top + 46
    rig.poly([(sx - 16, sy - 20), (sx + 16, sy - 20), (sx + 16, sy + 4), (sx, sy + 20), (sx - 16, sy + 4)], "cloth_blue", z=7)
    rig.line([(sx - 16, sy - 20), (sx + 16, sy - 20), (sx + 16, sy + 4), (sx, sy + 20), (sx - 16, sy + 4), (sx - 16, sy - 20)], "gold")
    # znak: rodič → potomek (dva štítky a šipka)
    rig.rect(sx - 4, sy - 15, sx + 4, sy - 9, "gold", z=7.2)
    rig.line([(sx, sy - 8), (sx, sy - 2)], "gold")
    rig.poly([(sx - 3, sy - 3), (sx + 3, sy - 3), (sx, sy + 1)], "gold", z=7.2)
    rig.rect(sx - 6, sy + 2, sx + 6, sy + 8, "gold", z=7.2, glow=p["glow"] > 0.5)
    # pravá ruka s mečem (arm_r 0 = dolů, 1 = nad hlavou)
    arm = p["arm_r"]
    hx = cx + 34 + (1 - arm) * 2
    hy = top + 44 - arm * 52
    rig.limb(cx + 30, top + 20, hx, hy, 7, 6, "steel", z=8)
    ang = math.radians(-70 - arm * 60 + p["lean"] * 80)
    bx, by = hx + math.cos(ang) * 52, hy + math.sin(ang) * 52
    rig.limb(hx, hy, bx, by, 4.5, 2, "steel", z=8.5)
    rig.line([(hx + math.cos(ang) * 6, hy + math.sin(ang) * 6), (bx, by)], "cyan" if p["glow"] > 0.4 else "white")
    rig.limb(hx - 7 * math.sin(ang), hy + 7 * math.cos(ang), hx + 7 * math.sin(ang), hy - 7 * math.cos(ang), 2, 2, "gold", z=8.6)
    rig.ellipse(hx, hy, 4, 4, "gold", z=8.7)
    if p["glow"] > 0.6:
        rig.spark(bx, by, "cyan", 3)


# =============================================================================== Generický Mág
def generic_mage(rig: Rig, p: dict) -> None:
    """Mág Věže šablon: vysoký fialový plášť s hvězdami, kápě a plnovous, hůl s krystalem <T>,
    kolem obíhají runy šablon."""
    c = p["crouch"] * 5
    cx = 60 + p["lean"] * 5
    top = 20 + c - p["breath"] * 1.5
    rig.poly([(cx - 16, top + 24), (cx + 16, top + 24), (cx + 34, GROUND), (cx - 34, GROUND)], "purple", z=2)
    rig.poly([(cx - 6, top + 30), (cx + 6, top + 30), (cx + 10, GROUND), (cx - 10, GROUND)], "shadow", z=2.1)
    for k in range(4):
        rig.dot(cx - 22 + k * 13, top + 60 + (k % 2) * 18, "yellow")
        rig.dot(cx - 20 + k * 12, top + 80 - (k % 2) * 8, "cream")
    rig.line([(cx - 34, GROUND - 1), (cx + 34, GROUND - 1)], "gold")
    rig.blob([(cx - 18, top + 26, 10), (cx + 18, top + 26, 10)], "purple", z=3)
    # vousy
    rig.poly([(cx - 9, top + 18), (cx + 9, top + 18), (cx + 4, top + 46), (cx, top + 52), (cx - 4, top + 46)], "bone", z=4)
    # hlava a kápě s vysokým hrotem
    rig.ellipse(cx, top + 12, 9, 9, "flesh", z=3.5)
    rig.poly([(cx - 16, top + 16), (cx - 10, top - 2), (cx + 6, top - 30), (cx + 10, top - 2), (cx + 16, top + 16), (cx + 9, top + 12),
              (cx - 9, top + 12)], "purple", z=5)
    rig.ellipse(cx - 4, top + 11, 1.5, 1.5, "mint", z=6, glow=True)
    rig.ellipse(cx + 4, top + 11, 1.5, 1.5, "mint", z=6, glow=True)
    # paže + hůl
    arm = p["arm_r"]
    hx, hy = cx + 30, top + 40 - arm * 26
    rig.limb(cx + 18, top + 28, hx, hy, 6, 5, "purple", z=6)
    rig.limb(hx, hy - 34, hx + 1, GROUND - 2 - arm * 26, 2.5, 2.5, "wood", z=6.5)
    gy = hy - 40
    rig.poly([(hx - 6, gy + 6), (hx, gy - 10 - p["glow"] * 3), (hx + 6, gy + 6), (hx, gy + 10)], "mint", z=7, glow=True)
    rig.line([(hx - 3, gy - 1), (hx + 3, gy - 1)], "plum")
    rig.line([(hx, gy - 1), (hx, gy + 5)], "plum")
    rig.limb(cx - 18, top + 28, cx - 26, top + 48 - p["arm_l"] * 24, 6, 5, "purple", z=6)
    rig.ellipse(cx - 26, top + 50 - p["arm_l"] * 24, 4, 4, "flesh", z=6.2)
    # obíhající runy šablon
    for i in range(5):
        a = math.tau * i / 5 + p["t"] * math.tau * 0.5
        rx, ry = cx + math.cos(a) * 46, top + 54 + math.sin(a) * 16
        zz = 8 if math.sin(a) > 0 else 1
        rig.poly([(rx - 4, ry), (rx, ry - 5), (rx + 4, ry), (rx, ry + 5)], ["violet", "pink", "mint"][i % 3], z=zz, glow=True)


# =============================================================================== Undefined Behavior
def undefined_behavior(rig: Rig, p: dict) -> None:
    """Finální bestie Jádra: chitinový brouk-monstrum s mnoha očima, kusadly a glitchovými pruhy, které
    rozbíjejí jeho tvar. Křídla z rozbitých pixelů."""
    c = p["crouch"] * 6
    cx = 64 + p["lean"] * 6
    top = 34 + c - p["breath"] * 1.5
    t = p["t"]
    # křídla (polorozpadlá)
    for side in (-1, 1):
        rig.poly([(cx + side * 10, top + 10), (cx + side * 56, top - 14 + math.sin(t * math.tau) * 4), (cx + side * 50, top + 30),
                  (cx + side * 18, top + 36)], "purple", z=0.5)
        for k in range(4):
            rig.crack([(cx + side * (16 + k * 9), top + 4 + k * 2), (cx + side * (22 + k * 9), top + 30)], depth=2)
    # nohy
    for side in (-1, 1):
        for k in range(3):
            ph = math.sin(t * math.tau + k * 2 + side) * 3
            kx, ky = cx + side * (26 + k * 6), top + 34 + k * 6
            fx, fy = cx + side * (40 + k * 8), GROUND - 2
            rig.limb(cx + side * 10, top + 30 + k * 6, kx, ky - 10 + ph, 4, 3, "shadow", z=1 + k * 0.1)
            rig.limb(kx, ky - 10 + ph, fx, fy, 3, 1.5, "shadow", z=1.05 + k * 0.1)
    # zadeček a krunýř
    rig.ellipse(cx, top + 42, 28, 24, "shadow", z=2, cells=7)
    rig.ellipse(cx, top + 22, 26, 18, "purple", z=3, cells=5)
    rig.line([(cx, top + 6), (cx, top + 64)], "night")
    # hlava
    hy = top + 2
    rig.ellipse(cx, hy, 18, 13, "shadow", z=4)
    for i, (ex, ey, r) in enumerate(((-9, -3, 3), (9, -3, 3), (-4, -8, 2), (4, -8, 2), (0, 1, 4), (-14, 2, 2), (14, 2, 2))):
        rig.ellipse(cx + ex, hy + ey, r, r, "pink" if i % 2 else "cyan", z=5, glow=True)
    # kusadla
    op = 4 + p["open"] * 8 + p["arm_r"] * 4
    for side in (-1, 1):
        rig.poly([(cx + side * 6, hy + 10), (cx + side * (14 + op), hy + 18), (cx + side * (8 + op * 0.4), hy + 28),
                  (cx + side * (4 + op * 0.6), hy + 18)], "bone", z=5.5)
    # tykadla
    for side in (-1, 1):
        rig.limb(cx + side * 6, hy - 10, cx + side * 18, hy - 32 + math.sin(t * math.tau) * 3, 1.5, 1, "shadow", z=4)
        rig.ellipse(cx + side * 18, hy - 33 + math.sin(t * math.tau) * 3, 2, 2, "cyan", z=4.1, glow=True)
    # glitch pruhy (rozbitý obraz)
    rng = rig.rng
    for k in range(5 + int(p["glow"] * 4)):
        y = int(top - 10 + rng.random() * 80)
        x = int(cx - 40 + rng.random() * 50)
        wdt = 6 + int(rng.random() * 22)
        rig.line([(x, y), (x + wdt, y)], ["cyan", "pink", "white", "lime"][k % 4])


GLOW_LINE = {"cyan": "cyan", "amber": "amber", "red": "orange", "lime": "lime", "pink": "pink", "violet": "orchid",
             "white": "ice", "gold": "yellow", "mint": "mint"}


# =============================================================================== animace (společné)
def frames_for(draw, seed: int = 1, ember: str = "amber", charge_glow: str = "amber", **kw) -> list[list[Image.Image]]:
    def r(p, sparks=None):
        rig = Rig(S, S, seed)
        draw(rig, p, **kw)
        if sparks:
            sparks(rig)
        return rig.render()

    idle = [r(P(breath=math.sin(i / 4 * math.tau) * 0.5 + 0.5, t=i / 4, glow=0.3 + 0.3 * (i % 2))) for i in range(4)]
    move = [r(P(step=s, breath=0.3, t=i / 4, lean=0.15)) for i, s in enumerate((1, 0, -1, 0))]
    attack_poses = [P(arm_l=0.4, arm_r=0.4, crouch=0.2, glow=0.5), P(arm_l=0.9, arm_r=0.9, crouch=0.1, glow=0.8, lean=-0.3),
                    P(arm_l=1.0, arm_r=1.0, glow=1.0, lean=-0.4), P(arm_l=0.3, arm_r=0.3, lean=0.6, glow=1.0, crouch=0.3),
                    P(arm_l=0.1, arm_r=0.2, lean=0.4, glow=0.7, crouch=0.2), P(arm_l=0.0, arm_r=0.0, glow=0.4)]
    attack = []
    for i, pp in enumerate(attack_poses):
        f = r(pp, (lambda rig, i=i: (_burst(rig, 64 + 18, 70, 30 + i * 6, charge_glow), _slash(rig, i, charge_glow))) if i in (3, 4) else None)
        attack.append(aura(f, charge_glow, i, width=2, density=4) if i in (2, 3) else f)
    base = idle[0]
    hit = [flash(base), tint_hurt(base)]
    charge = []
    for i in range(4):
        pp = P(arm_l=0.55 + 0.05 * (i % 2), arm_r=0.55 + 0.05 * ((i + 1) % 2), crouch=0.45, glow=1.0, lean=-0.15,
               t=i / 4, phase=2 if i % 2 else 1)
        charge.append(aura(r(pp, lambda rig, i=i: _sparks_converge(rig, 64, 52, i / 4, charge_glow)), charge_glow, i))
    death_base = r(P(crouch=0.6, arm_l=0.1, arm_r=0.1, glow=1.0, lean=0.2))
    death = [flash(death_base, "cream"), death_base] + [dissolve(death_base, 0.15 + k * 0.17, ember, seed, rise=k * 2) for k in range(6)]
    return [idle, move, attack, hit, death, charge]


def write_boss(name: str, rows: list[list[Image.Image]]) -> str:
    meta = {"frame_size": [S, S], "directions": ["down"], "animations": {}}
    for i, anim in enumerate(BOSS_ANIMS):
        fps, loop = BOSS_ANIMS[anim]
        meta["animations"][anim] = {"row": i, "frames": len(rows[i]), "fps": fps, "loop": loop}
    sheet(rows).save(out(f"sprites/enemies/{name}.png"))
    out(f"sprites/enemies/{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8", newline="\n")
    return f"sprites/enemies/{name}.png"


BOSSES = {
    "type_guardian": lambda: frames_for(guardian, seed=11, ember="cyan", charge_glow="amber"),
    "two_headed_wolf": lambda: frames_for(two_headed_wolf, seed=12, ember="red", charge_glow="red"),
    "avalanche_golem": lambda: frames_for(avalanche_golem, seed=13, ember="white", charge_glow="white"),
    "archivist": lambda: frames_for(archivist, seed=14, ember="gold", charge_glow="gold"),
    "hydra": lambda: frames_for(hydra, seed=15, ember="lime", charge_glow="lime"),
    "dangling_shadow": lambda: frames_for(dangling_shadow, seed=16, ember="pink", charge_glow="pink"),
    "inheritance_knight": lambda: frames_for(inheritance_knight, seed=17, ember="gold", charge_glow="cyan"),
    "generic_mage": lambda: frames_for(generic_mage, seed=18, ember="mint", charge_glow="mint"),
    "undefined_behavior": lambda: frames_for(undefined_behavior, seed=19, ember="pink", charge_glow="pink"),
}


def build_all() -> list[str]:
    return [write_boss(name, fn()) for name, fn in BOSSES.items()]


if __name__ == "__main__":
    for path in build_all():
        print(path)

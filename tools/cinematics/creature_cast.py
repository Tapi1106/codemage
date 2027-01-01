"""Deset hranatých bossů podle herních spritů (stavebnice je v creature_block.py).

Měřítkem je hrdina: ze spritu se bere silueta, barvy a znaky (oči, trhliny, krystal, svitek, štít), ostatní je čistá plocha.
"""
from __future__ import annotations

import numpy as np

from creature_block import Blocks, both, cracks, gem, turned, zigzag


def nothing(_wall):
    pass


def base(color, share):
    """Tmavší spodek stěny (stín ze spritu)."""
    return lambda w: w.rect(0, 0, w.w, w.h*share, color)


def bars(color, *at, wide=.7, low=0., high=1.):
    """Svislé čáry: záhyby látky, prsty, zuby, hledí."""
    return lambda w: [w.rect(w.w*q-wide/2, w.h*low, w.w*q+wide/2, w.h*high, color) for q in at]


def rows(color, *at, tall=.6, edge=0.):
    return lambda w: [w.rect(edge, w.h*q-tall/2, w.w-edge, w.h*q+tall/2, color) for q in at]


def center(color, wide, rim=None):
    """Svislý pruh uprostřed (střed róby), rim = barva lemu."""
    def paint(w):
        c = w.w/2
        if rim:
            w.rect(c-wide/2-1.1, 0, c+wide/2+1.1, w.h, rim)
        w.rect(c-wide/2, 0, c+wide/2, w.h, color)
    return paint


def inner(color, edge):
    return lambda w: w.rect(edge, edge, w.w-edge, w.h-edge, color)


# ---------------------------------------------------------------------------------------------------------------- vlk
def two_headed_wolf(k: Blocks):
    m = k.model
    for name, d in dict(hl=-11, hr=11, fl=-13, fr=13).items():
        m.at(d, f"{name}_*")
    for n, d in (("a", -13.8), ("b", 13.8)):
        m.at(d, f"head_{n}", f"jaw_{n}", f"maw_{n}", f"eye_{n}")
    m.at(-8, "neck_a"), m.at(8, "neck_b")
    fur = "dusk"
    k.box("hind", (33, 58, 0), (36, 31, 29), fur, top=(.92, .84), every=zigzag("slate", 5, 5))
    k.box("chest", (66, 56, 0), (38, 41, 37), "ash", top=(.9, .8), every=zigzag("dusk", 5, 9))
    k.box("hind", (47, 67, 0), (24, 18, 22), "mist", low=(.8, .8))
    for bone, x, y, tall in (("hind", 21, 42, 10), ("hind", 29, 41, 13), ("hind", 37, 40, 15), ("hind", 45, 39, 13), ("chest", 53, 35, 15), ("chest", 61, 33, 13)):
        k.box(bone, (x-3, y-tall/2+2, 0), (6, tall, 5), "mist", up=turned(-28), top=(.1, .1))
    k.limb("tail_0", (27, 63, 0), (14.7, 52, 0), 12, 11, fur)
    k.limb("tail_1", (14.7, 52, 0), (5.3, 42, 0), 15, 13, fur)
    k.limb("tail_2", (5.3, 42, 0), (-4, 31, 0), 14, 12, "slate", k=.25)
    for n, x, x1, knee, heel, d in (("hl", 27, 29, 84, (12, 100), -11), ("hr", 35, 37, 86, (26, 100), 11)):
        k.limb(f"{n}_th_0", (x, 64, d), (x1, knee, d), 19, 14, fur, k=.8)
        k.limb(f"{n}_th_1", (x1, knee, d), (*heel, d), 12, 11, fur, k=.85)
        k.limb(f"{n}_sh", (*heel, d), (heel[0]+4, 119, d), 9.5, 9.5, "slate")
        paw(k, f"{n}_paw", heel[0]+7, d)
    for n, x, knee, shin, d in (("fl", 65, 80, 65, -13), ("fr", 74, 82, 79, 13)):
        k.limb(f"{n}_th_0", (x, 68, d), (x-2, knee, d), 15, 9, fur, over=1)
        k.limb(f"{n}_th_1", (x-2, knee, d), (shin, 109, d), 13.4, 12, fur, k=.9)
        k.limb(f"{n}_sh", (shin, 109, d), (shin+2, 119, d), 11, 11, "slate", over=1)
        paw(k, f"{n}_paw", shin+7, d)
    ruff = zigzag("dusk", 3, 6)
    k.limb("neck_a", (62, 58, -8), (73, 34, -13.8), 25, 21, "ash", over=3, every=ruff)
    k.limb("neck_b", (64, 55, 8), (90, 57, 13.8), 25, 21, "ash", over=3, every=ruff)
    for n, x, y, d, eye, light in (("a", 0, 0, -13.8, "amber", "yellow"), ("b", 17, 23, 13.8, "lime", "glow")):
        head = f"head_{n}"
        k.box(head, (75+x, 28+y, d), (24, 24, 24), fur, right=lambda w: w.rect(0, w.h*.72, w.w, w.h, "slate"))
        k.box(head, (67+x, 33+y, d), (13, 21, 28), "ash", every=ruff)
        k.box(head, (95+x, 30+y, d), (22, 11, 14), fur, top=(.96, .8))
        k.box(head, (106+x, 27+y, d), (6, 6.5, 9), "night")
        for s in (-1, 1):
            k.box(head, (69+x, 10+y, d+s*7.5), (10, 17, 7), "slate", up=(-.22, 1, s*.14), top=(.12, .2), right=lambda w: w.poly([(w.w*.25, 1), (w.w*.75, 1), (w.w*.5, w.h*.8)], "wine"))
            for tx, tall in ((103, 7), (96, 4.5), (90, 4.5)):
                k.box(head, (tx+x, 35+y+tall/2, d+s*5.2), (3.2, tall, 2.6), "white", low=(.2, .2), line=.4, shade=False)
            k.box(f"jaw_{n}", (99+x, 36+y, d+s*4.6), (3, 5, 2.4), "white", top=(.2, .2), line=.4, shade=False)
            k.box(f"eye_{n}", (84+x, 25+y, d+s*11.4), (9, 4.6, 2.6), eye, up=(-.28, 1, 0), line=.5, shade=False,
                  every=lambda w, c=light: w.rect(1, 1, 4, w.h-1, c).rect(4.4, .4, 6, w.h-.4, "black"))
        k.box(f"maw_{n}", (91+x, 36.5+y, d), (20, 3.5, 11), "red", shade=False)
        k.box(f"jaw_{n}", (91+x, 41+y, d), (22, 6, 12.5), "slate", top_=inner("red", 2))


def paw(k, bone, x, d):
    k.box(bone, (x+1, 118.3, d), (20, 9.4, 13), "ash", top=(.82, .92))
    for z in (-4, 0, 4):
        k.box(bone, (x+11.5, 121.2, d+z), (4.4, 3.4, 2.6), "white", top=(.5, .8), line=.4, shade=False)


# ---------------------------------------------------------------------------------------------------------------- kamenní kolosové
# Ve hře jeden sprite ve dvou barvách (Strážce typů, Lavinový golem), Strážce vzpomínek je jeho starý předchůdce.
CHEST = [(.2, .32), (.4, .45), (.36, 1)], [(.8, .3), (.62, .42)], [(.5, 0), (.5, .3)]
SPINE = [(.1, .6), (.45, .5), (.5, 0)], [(.45, .5), (.9, .75)]


def stone_limbs(k, stone, light, dark, q, spikes, glows=(), ink="night"):
    """Paže a nohy kolosa podle kloubů kostry; q = mohutnost, spikes(bone, x, y, s) postaví ozdobu ramene."""
    m = k.model
    fingers = bars("night", .25, .5, .75, wide=.8)
    for n, s in (("l", -1), ("r", 1)):
        a, f, h, g, e = (np.array(m.pivot(name)) for name in (f"arm_{n}", f"fore_{n}", f"fist_{n}", f"fing_{n}_0", f"fing_{n}_1"))
        x, y = a[0]-s*1.5*q, a[1]-9*q
        k.box(f"sh_{n}", (x, y, 0), (35*q, 27*q, 40*q), light, top=(.8, .8), front=cracks([(0, .55), (.4, .45), (.5, 0)], [(.4, .45), (.75, 1)], color=ink),
              sides=cracks([(0, .4), (.5, .55), (1, .45)], color=ink), back=cracks([(.3, 0), (.45, .6), (1, .5)], color=ink))
        spikes(f"sh_{n}", x, y-13*q, s)
        k.limb(f"arm_{n}", a, f, 20*q, 21*q, stone)
        mid = (f+h)/2
        k.box(f"fore_{n}", (mid[0], mid[1], 2), (26*q, h[1]-f[1]+3, 28*q), light, low=(1.06, 1.06),
              front=cracks([(0, .7), (.35, .6), (.4, 1)], [(.6, 0), (.7, .3), (1, .35)], color=ink), back=cracks([(0, .4), (.6, .55), (.7, 1)], color=ink))
        k.box(f"fore_{n}", (f[0]+s*13*q, f[1]-1, -2), (9*q, 10*q, 12*q), stone, up=turned(s*20), top=(.6, .6))
        if glows:
            k.box(f"glow_{n}", (mid[0], mid[1]+1, 2+14.6*q), (9, 9, 3), glows[s > 0], up=turned(45), shade=False, front=inner("white", 2.5))
        k.box(f"fist_{n}", (h[0], (h[1]+g[1])/2, 5), (27*q, g[1]-h[1]+4, 26*q), stone)
        k.box(f"fing_{n}_0", (g[0], (g[1]+e[1])/2, 11), (26.4*q, e[1]-g[1]+3, 11*q), dark, front=fingers, back=fingers)
        k.box(f"fing_{n}_1", (e[0], e[1]+3, 7), (25.4*q, 8*q, 14*q), dark, front=fingers, under=fingers)
        k.box(f"thumb_{n}", (h[0]-s*12*q, h[1]+8*q, 15*q), (8*q, 14*q, 9*q), stone)
        a, b, c = (np.array(m.pivot(name)) for name in (f"leg_{n}_0", f"leg_{n}_1", f"foot_{n}"))
        k.limb(f"leg_{n}_0", a, b, 22*q, 25*q, stone, every=cracks([(0, .5), (1, .35)], color=ink))
        k.limb(f"leg_{n}_1", b, (c[0], c[1]-1, 1), 20*q, 23*q, light, over=1)
        k.box(f"foot_{n}", (c[0], 123-6*q, 3), (30*q, 12*q, 38*q), dark, top=(.86, .82), front=cracks([(.35, 0), (.35, .7)], [(.65, 0), (.65, .7)], color=ink))


def square_head(k, bone, x, y, d, q, stone, light, dark):
    """Hranatá hlava: kvádr s rovnou přilbicí; y = střed obličeje."""
    k.box(bone, (x, y, d), (24*q, 18*q, 24*q), stone)
    k.box(bone, (x, y-10*q, d), (28*q, 6*q, 28*q), light)
    k.box(bone, (x, y-5.5*q, d+12*q), (25*q, 3.4*q, 4), dark)


def round_head(k, bone, x, y, d, q, stone, light, _dark):
    """Oblá hlava: dva zkřížené kvádry, čelenka a kupole."""
    k.box(bone, (x, y, d), (19*q, 18*q, 24*q), stone)
    k.box(bone, (x, y, d), (26*q, 14*q, 17*q), stone)
    k.box(bone, (x, y-7*q, d), (24*q, 4.4*q, 27*q), light)
    k.box(bone, (x, y-11.5*q, d), (19*q, 6*q, 19*q), light, top=(.7, .7))


def stone_eyes(k, bone, x, y, d, q, color, light, square):
    for s in (-1, 1):
        k.box(bone, (x+s*5.6*q, y, d), ((7 if square else 6.4)*q, (3.8 if square else 6.4)*q, 2), color, shade=False, line=.4,
              front=lambda w: w.rect(1, 1, w.w*.55, w.h-1, light))


def stone_jaw(k, n, x, y, d, q, color, dark):
    k.box(f"throat{n}", (x, y, d+3), (14*q, 3*q, 14*q), color, shade=False)
    k.box(f"jaw{n}", (x, y+3.6*q, d+1), (20*q, 5.6*q, 22*q), dark, front=cracks([(.33, 1), (.33, .2)], [(.66, 1), (.66, .2)]))


def crystal(k, x, y, d, q, color, light):
    k.box("torso", (x, y, d), (21*q, 21*q, 6), "night", up=turned(45))
    k.box("core", (x, y, d+3), (13*q, 13*q, 6), color, up=turned(45), front=lambda w: w.rect(2, 2, w.w-2, w.h-2, light).rect(4, 6, 7, 10, "white"))


def veins(k, y, d, color):
    for a, b in (((52, 8), (43, 12)), ((43, 12), (41, 22)), ((76, 5), (86, 10)), ((86, 10), (88, 20))):
        k.limb("veins", (a[0], y+a[1], d+.6), (b[0], y+b[1], d-.4), 1.8, 2, color, over=.6, shade=False, line=.3, frame="")


def type_guardian(k: Blocks):
    stone, light, dark = "dusk", "ash", "slate"
    k.box("pelvis", (64, 87, 0), (46, 17, 32), dark, low=(.8, .9), every=cracks([(.5, 1), (.5, 0)]))
    k.box("torso", (64, 57, 0), (46, 48, 35), stone, top=(1.34, 1.2), front=cracks(*CHEST), back=cracks(*SPINE), sides=cracks([(0, .5), (1, .42)]))
    for s in (-1, 1):
        k.box("torso", (64+s*16, 46, 20), (25, 18, 8), light, low=(.85, .8), front=cracks([(.5-.3*s, 1), (.5+.1*s, .4), (.5+.2*s, 0)]))
        k.box("torso", (64+s*15, 48, -21), (24, 27, 10), light, up=(s*.12, 1, 0), top=(.85, .7))
    crystal(k, 64, 57, 22, 1, "cyan", "ice")
    veins(k, 57, 19.8, "cyan")
    square_head(k, "head_a", 50.5, 21, 1, 1, stone, light, dark)
    round_head(k, "head_b", 77.5, 21, 1, 1, stone, light, dark)
    stone_eyes(k, "eyes_a", 50.5, 21, 13.4, 1, "cyan", "ice", True)
    stone_eyes(k, "eyes_b", 77.5, 21, 13.4, 1, "amber", "yellow", False)
    stone_jaw(k, "_a", 50.5, 29.6, 1, 1, "cyan", dark)
    stone_jaw(k, "_b", 77.5, 29.6, 1, 1, "amber", dark)

    def spikes(bone, x, y, s):
        for dx, dd, tall in ((5, 4, 16), (-6, 8, 11), (-3, -9, 14)):
            k.box(bone, (x+s*dx, y-tall/2+2, dd), (8, tall, 8), dark, up=turned(s*(14 if dx > 0 else -4)), top=(.12, .12))
    stone_limbs(k, stone, light, dark, 1, spikes, ("cyan", "amber"))
    for n, at, size in (("shard0", (8, 25, 4), 11), ("shard1", (121, 26, 4), 9), ("shard2", (5, 65, 12), 7), ("shard3", (124, 62, -8), 8)):
        k.box(n, at, (size, size, size*.9), stone, up=turned(24), top=(.7, .7))

    def lattice(w):
        w.clear()
        for q in np.linspace(0, 1, 7):
            w.rect(max(0, q*w.w-.7), 0, min(w.w, q*w.w+.7), w.h, "cyan").rect(0, max(0, q*w.h-.7), w.w, min(w.h, q*w.h+.7), "cyan")
    k.box("ward", (64, 89, 27), (62, 44, 1), "ice", frame="", line=0, shade=False, front=lattice, back=lattice, sides=lattice, caps=lattice)


def avalanche_golem(k: Blocks):
    stone, light, dark, ink = "sky", "cyan", "ocean", "abyss"
    k.box("pelvis", (64, 95, -1), (48, 16, 34), dark, low=(.8, .9), every=cracks([(.5, 1), (.5, 0)], color="abyss"))
    k.box("torso", (64, 63, -2), (52, 52, 38), stone, top=(1.35, 1.2), front=cracks(*CHEST, color=ink), back=cracks(*SPINE, color=ink))
    for n, s in ((0, -1), (1, 1)):
        k.box(f"plate_{n}", (64+s*18, 55, 20), (28, 20, 8), light, low=(.85, .8), front=cracks([(.5-.3*s, 1), (.5+.1*s, .4), (.5+.2*s, 0)], color=ink))
        k.box(f"plate_{n+3}", (64+s*17, 53, -24), (27, 32, 12), light, up=(s*.12, 1, 0), top=(.85, .7))
        for dx, tall in ((-6, 13), (6, 17)):
            k.box(f"plate_{n+3}", (64+s*17+dx, 40-tall/2, -24), (8, tall, 8), "white", up=(0, 1, -.35), top=(.12, .12))
    k.box("plate_2", (64, 41, 6), (50, 10, 26), dark, top=(.85, .85))
    crystal(k, 64, 66, 23, 1.05, "ice", "white")
    veins(k, 66, 20.2, "white")
    square_head(k, "head", 51.5, 36, 29, .94, stone, light, dark)
    round_head(k, "head", 76.5, 36, 29, .94, stone, light, dark)
    k.box("seam", (64, 37, 31), (2, 14, 18), "white", shade=False, line=.3)
    stone_eyes(k, "eyes", 51.5, 36, 40.8, .94, "white", "ice", True)
    stone_eyes(k, "eyes", 76.5, 36, 40.8, .94, "white", "ice", False)
    for x in (51.5, 76.5):
        stone_jaw(k, "", x, 44.2, 29, .94, "white", dark)

    def spikes(bone, x, y, s):
        k.box(bone, (x, y+1, 0), (38, 5, 42), "mist", top=(.9, .9))
        for dx, dd, tall in ((9, 5, 16), (-1, 10, 12), (2, -10, 20), (-10, -2, 13)):
            k.box(bone, (x+s*dx, y-tall/2+1, dd), (9, tall, 9), "white", up=turned(s*dx*1.2), top=(.12, .12))
    stone_limbs(k, stone, light, dark, 1.12, spikes, ink=ink)
    for n in "lr":
        x, y, _ = k.model.pivot(f"glow_{n}")
        k.box(f"glow_{n}", (x, y, 18.6), (9, 9, 3), "white", up=turned(45), shade=False)
    for n, at, size in (("shard0", (7, 40, 4), 11), ("shard1", (122, 34, 6), 12), ("shard2", (122, 80, 8), 8)):
        k.box(n, at, (size, size, size*.9), stone, up=turned(24), top=(.7, .7))


def memory_guardian(k: Blocks):
    m = k.model
    stone, light, dark = "dusk", "ash", "slate"

    def moss(w):                                                        # mech splývá shora v hranatých cípech
        w.rect(0, w.h*.72, w.w, w.h, "moss").rect(0, w.h-1.4, w.w, w.h, "leaf")
        for i, tall in enumerate((.5, .3, .6, .36)):
            w.rect(i*w.w/4+1, w.h*(1-tall), (i+1)*w.w/4-1, w.h*.74, "moss")
    k.box("pelvis", (64, 83, 0), (38, 16, 27), dark, low=(.8, .9), every=cracks([(.5, 1), (.5, 0)]))
    k.box("torso", (64, 57, 0), (38, 42, 30), stone, top=(1.36, 1.2), front=cracks(*CHEST), back=cracks(*SPINE))
    for s in (-1, 1):
        k.box("torso", (64+s*13.5, 46, 17.5), (21, 15, 7), light, low=(.85, .8), front=cracks([(.5-.3*s, 1), (.5+.1*s, .4), (.5+.2*s, 0)]))
        k.box("torso", (64+s*13, 47, -19), (21, 26, 10), light, up=(s*.12, 1, 0), top=(.85, .7), every=moss if s > 0 else cracks([(.2, 1), (.6, .3)]))
    crystal(k, 64, 54, 19.6, .9, "cyan", "ice")
    square_head(k, "head_a", 51, 26, 8, .86, stone, light, dark)
    round_head(k, "head_b", 76.5, 21, 8, .94, stone, light, dark)
    k.box("head_b", (76.5, 8, 8), (20, 3.6, 20), "moss", top=(.8, .8))
    stone_eyes(k, "eyes_a", 51, 26.5, 18.8, .86, "cyan", "ice", True)
    stone_eyes(k, "eyes_b", 76.5, 21.5, 19.8, .94, "amber", "yellow", False)
    stone_jaw(k, "_a", 51, 34, 7.6, .86, "cyan", dark)
    stone_jaw(k, "_b", 76.5, 30, 7.6, .92, "amber", dark)
    k.box("beard_0", (76.5, 38, 19), (14, 7, 4), "moss")
    k.box("beard_1", (76.5, 44, 19), (12, 8, 3.6), "leaf", low=(.3, .8))

    def shoulder(bone, x, y, s):
        if s > 0:
            k.box(bone, (x, y+2, 0), (31, 6, 36), "moss", top=(.85, .85), every=lambda w: w.rect(0, w.h-1.6, w.w, w.h, "leaf"))
            return
        for dx, dd, tall in ((4, 4, 11), (-5, -5, 8)):                    # ulámané trny
            k.box(bone, (x+s*dx, y-tall/2+2, dd), (7, tall, 7), dark, up=turned(s*10), top=(.3, .3))
    stone_limbs(k, stone, light, dark, .88, shoulder)
    k.limb("tree", (100, 24, -3), (100, 12, -3), 5, 5, "clay")
    k.box("tree", (100, 6, -3), (20, 11, 19), "leaf", top=(.85, .85))
    k.box("tree", (100, -2.4, -3), (12, 6, 12), "lime", top=(.8, .8))
    for n in "abcd":
        out = -9 if n == "d" else 8
        for i in range(3):
            a, b = m.pivot(f"vine_{n}_{i}"), m.tip(f"vine_{n}_{i}")
            k.limb(f"vine_{n}_{i}", (a[0], a[1], a[2]+out), (b[0], b[1], a[2]+out), 4.4, 2.2, "moss" if i % 2 else "leaf", over=.4, line=.5)


# ---------------------------------------------------------------------------------------------------------------- čaroděj
def generic_mage(k: Blocks):
    robe, trim, skin = "violet", "gold", "clay"
    panel, folds = center("plum", 16, "night"), bars("plum", .16, .84)
    hem = lambda w: w.rect(0, 0, w.w, 3, trim)
    k.box("torso", (64, 57, 0), (40, 28, 27), robe, top=(1.06, 1), front=panel)
    k.box("torso", (64, 44, 0), (34, 6, 25), "orchid", top=(.8, .8))
    for s in (-1, 1):
        k.box("torso", (64+s*21, 50, 0), (16, 18, 25), "orchid", up=(s*.16, 1, 0), top=(.75, .8))
    k.box("robe_0", (64, 72, 0), (43, 6, 30), "plum", front=lambda w: w.rect(w.w/2-4, .8, w.w/2+4, w.h-.8, trim).rect(w.w/2-2, 2, w.w/2+2, w.h-2, "umber"))
    k.box("robe_1", (64, 85, 0), (52, 26, 37), robe, top=(.8, .8), front=both(folds, panel), back=folds, sides=folds)
    k.box("robe_2", (64, 107.5, 0), (62, 25, 46), robe, top=(.86, .83), front=both(folds, panel, hem), back=both(folds, hem), sides=both(folds, hem))
    for s in (-1, 1):
        k.box("robe_2", (64+s*12, 119.5, 18), (13, 8, 17), "umber")
    # hlava: oči svítí ve stínu klobouku, pod nimi pruh tváře a bílý vous
    k.box("head", (64, 32, 2), (26, 22, 23), skin, every=lambda w: w.rect(0, w.h*.42, w.w, w.h, "night"))
    k.box("head", (64, 33, -5), (30, 24, 14), "mist", every=lambda w: w.rect(0, w.h*.7, w.w, w.h, "dusk"))
    for s in (-1, 1):
        k.box("eyes", (64+s*5.8, 30, 13.6), (5.2, 5, 2), "mint", shade=False, line=.3, front=lambda w: w.rect(1, 1, 3.4, 3.8, "white"))
    k.box("head", (64, 36.4, 15), (5.5, 5.6, 5), skin, top=(.7, .7))
    k.box("jaw", (64, 41, 13.6), (23, 4.6, 6), "white", low=(1.1, 1))
    strands = bars("ash", .3, .6, high=.8)
    k.box("beard_0", (64, 49, 13.6), (24, 14, 9), "mist", front=strands)
    k.box("beard_1", (64, 61, 16), (19, 14, 8), "mist", low=(.8, .9), front=strands)
    k.box("beard_2", (64, 74, 18), (15, 15, 7), "mist", low=(.25, .5))
    # klobouk: krempa, pás, ohnutá špička z článků
    k.box("head", (64, 23.4, 1), (50, 4.4, 46), robe, every=lambda w: w.rect(0, 0, w.w, 1.4, "plum"))
    k.box("head", (64, 14.5, 0), (38, 15, 35), robe, top=(.8, .8), every=lambda w: w.rect(0, 0, w.w, 4, "plum").rect(0, 3.4, w.w, 4.4, trim))
    k.limb("hat_0", (64.6, 9, 0), (65.8, -6, -3.4), 30, 27, robe, over=1.5, k=.7)
    k.limb("hat_1", (65.6, -5, -3.4), (72, -16.4, -7), 20, 19, robe, over=2, k=.68)
    k.limb("hat_2", (72, -16.4, -7), (85, -11, -7), 12.6, 11.6, "orchid", over=2, k=.4)
    # rukávy se zvonem, dlaň a prsty
    for n, s, sh, elbow, hand in (("l", -1, 43, 32, 28), ("r", 1, 85, 96, 99)):
        k.limb(f"arm_{n}_0", (sh, 50, 0), (elbow, 67, 4), 17, 17, robe)
        k.limb(f"arm_{n}_1", (elbow, 67, 4), (hand, 65, 20), 20, 19, robe, over=3, k0=.8)
        k.box(f"arm_{n}_1", (hand, 65.4, 19.5), (22, 21, 4), "orchid")
        k.box(f"arm_{n}_1", (hand, 65, 23), (11, 11, 6), skin)
        k.box(f"fing_{n}", (hand, 65, 27.5), (11.5, 10.5, 4), skin, front=rows("umber", .25, .5, .75))
        k.box(f"thumb_{n}", (hand-s*4, 59, 25), (5, 4.5, 8), skin)
    k.box("staff", (99, 66, 23), (5.5, 114, 5.5), "umber", every=rows("night", .2, .55, .8, tall=1.2))
    k.box("staff", (99, 10.6, 23), (9, 5, 9), "clay")
    k.box("crystal", (99, 4, 23), (12, 10, 12), "ice", low=(.55, .55), top=(1.15, 1.15), shade=False)
    k.box("crystal", (99, -7, 23), (13.8, 15, 13.8), "ice", top=(.1, .1), shade=False, sides=lambda w: w.rect(2, 1, 4, 5, "white"),
          front=lambda w: w.rect(4, 5.4, 9.8, 6.8, "abyss").rect(6.2, .6, 7.6, 6.8, "abyss"))            # písmeno T
    for i, color in enumerate(("pink", "ice", "pink", "ice", "pink")):
        x, y, _ = k.model.pivot(f"rune{i}")
        gem(k, f"rune{i}", (x, y, 0), 7.5, 12, color)


# ---------------------------------------------------------------------------------------------------------------- hydra
def hydra(k: Blocks):
    m = k.model
    skin, shade, plate = "mint", "teal", "ash"
    oval = lambda w: w.rect(w.w*.24, w.h*.5, w.w*.76, w.h*.74, "sky").rect(w.w*.28, w.h*.64, w.w*.7, w.h*.74, "cyan")
    k.box("body", (64, 97, 0), (66, 36, 50), skin, top=(.72, .72), every=base(shade, .5))
    for i, (x, d, w, dep) in enumerate(((98, 0, 30, 34), (82, 21, 36, 27), (46, 21, 36, 27), (30, 0, 30, 34), (46, -21, 36, 27), (82, -21, 36, 27))):
        k.box(f"coil_{i}", (x, 110, d), (w, 26, dep), skin, top=(.84, .8), every=both(base(shade, .46), oval))
    joints = [m.pivot(f"tail_{i}") for i in range(4)]+[m.tip("tail_3")]
    for i, w in enumerate((17, 14, 11, 9)):
        k.limb(f"tail_{i}", joints[i], joints[i+1], w, w, skin, over=2.5, k=.9, every=base(shade, .35))
    x, y, d = joints[4]
    k.box("tail_3", (x, y-5, d), (16, 12, 4), "leaf", top=(1.3, 1), low=(.4, 1))
    slab = lambda w: w.rect(w.w*.26, 1, w.w*.74, w.h-1, plate).rect(w.w*.26, 1, w.w*.32, w.h-1, "mist").rect(w.w*.68, 1, w.w*.74, w.h-1, "dusk")
    for n in range(3):
        joints = [m.pivot(f"n{n}_{i}") for i in range(8)]+[m.tip(f"n{n}_7")]
        for i in range(7):
            size = 21-i*.4
            k.limb(f"n{n}_{i}", joints[i], joints[i+1], size, size-1, skin, over=3.4, frame="x", front=slab if i < 4 else nothing, sides=base(shade, .3))
            if i in (1, 3, 5):                                          # zelené trny na hřbetě krku
                a, b = np.array(joints[i]), np.array(joints[i+1])
                way = (b-a)/np.linalg.norm(b-a)
                back = np.array((0., 0., -1.))+way*way[2]
                back /= np.linalg.norm(back)
                k.box(f"n{n}_{i}", (a+b)/2+back*(size/2+4), (7, 11, 7), "leaf", up=(back[0], -back[1]+.35, back[2]), top=(.12, .12))
        x, y, d = m.pivot(f"head{n}")
        eye, light = (("lime", "glow"), ("amber", "yellow"), ("orchid", "pink"))[n]
        h = f"head{n}"
        k.box(h, (x, y-4, d+4), (37, 21, 28), skin, top=(.84, .84), every=base(shade, .3))
        k.box(h, (x, y+2, d+22), (29, 10.5, 14), skin, top=(.86, .9), every=base(shade, .35),
              front=both(base(shade, .35), lambda w: w.rect(6, w.h*.6, 9, w.h*.8, "abyss").rect(w.w-9, w.h*.6, w.w-6, w.h*.8, "abyss")))
        for s in (-1, 1):
            k.box(h, (x+s*11, y-20, d-3), (8, 18, 8), plate, up=turned(s*26), top=(.12, .12))
            k.box(h, (x+s*21, y-3, d-3), (12, 16, 4), "leaf", up=turned(s*75), top=(.2, 1))
            for q in (4, 11):
                k.box(h, (x+s*q, y+9, d+26.4), (3.6, 6, 3), "white", low=(.2, .2), shade=False, line=.4)
            k.box(h, (x+s*13, y+9, d+18), (3, 5, 3.6), "white", low=(.2, .2), shade=False, line=.4)
        k.box(f"eye{n}", (x, y-8.6, d+17.6), (17, 9.6, 3), eye, low=(.08, 1), shade=False, line=.6)      # jedno trojúhelníkové oko jako ve spritu
        k.box(f"eye{n}", (x, y-9.6, d+18.6), (8, 4.6, 3), light, low=(.08, 1), shade=False, line=0, frame="")
        k.box(f"maw{n}", (x, y+7.6, d+13), (24, 3.4, 24), "red", shade=False)
        k.box(f"jaw{n}", (x, y+12.4, d+13), (27, 6.4, 28), shade, low=(.84, .9), top_=lambda w: w.rect(2, 2, w.w-2, w.h-2, "wine").rect(w.w*.3, 2, w.w*.7, w.h*.8, "red"))


# ---------------------------------------------------------------------------------------------------------------- Archivář
def archivist(k: Blocks):
    robe, dark, paper = "clay", "umber", "tan"
    folds = bars(dark, .12, .3, .7, .88, wide=1)
    k.box("torso", (64, 53, 0), (42, 28, 30), robe, top=(1.05, .95), every=folds)
    for s in (-1, 1):
        k.box("torso", (64+s*21, 48, 0), (18, 18, 27), robe, up=(s*.2, 1, 0), top=(.72, .8))
    k.box("cloak_0", (64, 64, 0), (46, 18, 32), dark, top=(.92, .92))
    k.box("cloak_1", (64, 82, 0), (56, 26, 38), robe, top=(.84, .86), every=folds)
    k.box("cloak_2", (64, 102, 0), (68, 22, 46), robe, top=(.85, .84), every=folds)
    for i, (x, d, w, dep) in enumerate(((98, 0, 8, 38), (82, 21, 30, 8), (46, 21, 30, 8), (30, 0, 8, 38), (46, -21, 30, 8), (82, -21, 30, 8))):
        k.box(f"hem_{i}", (x, 115, d), (w, 13, dep), dark, every=lambda w: w.rect(0, w.h*.55, w.w, w.h, robe))
        for q in (-.33, 0, .33):                                        # cípy roztřepeného lemu
            wide = w > dep
            k.box(f"hem_{i}", (x+q*w, 122, d) if wide else (x, 122, q*dep), (9, 6, dep) if wide else (w, 6, 11), dark, low=(.25, 1) if wide else (1, .25), line=.5)
    # kápě s temným otvorem a svítícíma očima
    k.box("hood", (64, 27, -1), (38, 32, 34), robe, top=(.84, .84), front=lambda w: w.rect(6, 1, w.w-6, w.h-6, dark).rect(8, 1, w.w-8, w.h-8, "night"))
    k.box("hood", (64, 42, 1), (40, 7, 35), dark, top=(.95, .95))
    k.box("hood", (64, 6, -3), (32, 13, 29), robe, top=(.4, .4))
    k.box("hood", (64, -3, -5), (13, 9, 12), robe, top=(.15, .15), up=(0, 1, -.3))
    for s in (-1, 1):
        k.box("eyes", (64+s*6, 27, 16.4), (6.4, 8, 2), "yellow", shade=False, line=0, frame="", front=inner("white", 1.6))
    for n, s, sh, elbow, hand in (("l", -1, 43, 31, 38), ("r", 1, 85, 97, 90)):
        k.limb(f"arm_{n}_0", (sh, 47, 1), (elbow, 63, 8), 19, 20, robe)
        k.limb(f"arm_{n}_1", (elbow, 63, 8), (hand, 67, 24), 20, 22, robe, over=3)
        k.box(f"arm_{n}_1", ((elbow+hand)/2-s, 80, 16), (17, 25, 20), robe, low=(.8, .7), every=lambda w: w.rect(0, 0, w.w, 3.4, "gold"))
        k.box(f"arm_{n}_1", (hand, 67, 27), (12, 12, 10), "peach", front=bars("rust", .25, .5, .75, high=.8))
    # svitek a dlouhá popsaná stránka
    k.box("scroll", (64, 67, 30), (58, 11, 10), paper, front=lambda w: w.rect(6, 3, w.w-6, 4.2, "rust").rect(10, 6.4, w.w-10, 7.6, "rust"))
    for s in (-1, 1):
        k.box("scroll", (64+s*33, 67, 30), (9, 14, 13), "clay")
        k.box("scroll", (64+s*39, 67, 30), (4, 7, 7), "gold")
    text = lambda w: w.rect(0, 0, 2, w.h, "gold").rect(w.w-2, 0, w.w, w.h, "gold").rect(5, 2.6, w.w-8, 3.8, "rust").rect(5, 6.6, w.w-5, 7.8, "rust")
    for n in range(4):
        k.box(f"page_{n}", (64, 77+n*12, 32.6-n*.3), (31, 12.4, 1.6), paper, frame="x", front=text, shade=False)
    k.box("page_3", (64, 119.5, 34), (33, 5, 5), paper)
    for name, x, y, d, color, edge in (("book0", 12, 42, 6, "red", "wine"), ("book3", 116, 66, 9, "violet", "plum")):          # otevřené knihy
        k.box(name, (x, y, d), (4, 19, 5), edge)
        for part, s in ((f"{name}_a", -1), (f"{name}_b", 1)):
            k.box(part, (x+s*8, y, d), (14, 20, 3), color)
            k.box(part, (x+s*7.4, y, d+2.6), (12, 17, 3), "white", front=rows("ash", .25, .45, .65, tall=1, edge=2))
    for name, x, y, d, color, edge in (("book1", 116, 20, -7, "denim", "navy"), ("book2", 12, 82, -4, "leaf", "moss")):          # zavřené knihy
        k.box(name, (x, y, d), (17, 21, 7), "white", line=.4)
        for z in (-4.2, 4.2):
            k.box(name, (x, y, d+z), (19, 23, 2), color, front=lambda w: w.rect(4, w.h*.4, w.w-4, w.h*.62, "gold"))
        k.box(name, (x-9, y, d), (2.4, 23, 10), edge)


# ---------------------------------------------------------------------------------------------------------------- stín
def dangling_shadow(k: Blocks):
    m = k.model
    robe, dark, bone = "violet", "plum", "mist"
    panel, folds = center("night", 16, "ash"), bars(dark, .1, .22, .78, .9, wide=1)
    k.box("torso", (64, 53, 0), (42, 26, 29), robe, top=(1.04, .95), front=both(folds, panel), back=folds)
    for s in (-1, 1):
        k.box("torso", (64+s*20, 49, 0), (18, 17, 26), "orchid", up=(s*.24, 1, 0), top=(.72, .8))
    k.box("cloak_0", (64, 60, 0), (45, 12, 32), robe, top=(.94, .94), front=both(folds, panel))
    k.box("cloak_1", (64, 71, 0), (54, 18, 37), robe, top=(.86, .88), front=both(folds, panel), back=folds, sides=folds)
    k.box("cloak_2", (64, 86, 0), (66, 20, 44), robe, top=(.84, .86), front=both(folds, panel), back=folds, sides=folds)
    for i, (x, d, w, dep) in enumerate(((97, 0, 7, 20), (87, 18, 18, 9), (64, 21, 30, 6), (41, 18, 18, 9), (31, 0, 7, 20), (41, -18, 18, 9), (64, -21, 30, 6), (87, -18, 18, 9))):
        k.box(f"hem_{i}", (x, 95, d), (w, 8, dep), dark, low=(.85, .85))
    for n in range(10):                                                 # cáry pláště: tři články do špičky
        for i, (w, low) in enumerate(((11, 1), (9.4, 1), (8, .2))):
            name = f"rag{n}_{i}"
            k.limb(name, m.pivot(name), m.tip(name), w, w*.9, robe if n % 2 else dark, over=1.4, k=low, frame="x" if i < 2 else "xy")
    # kápě a lebka
    k.box("hood", (64, 28, -2), (42, 36, 36), robe, top=(.8, .82), front=lambda w: w.rect(6, 0, w.w-6, w.h-5, dark).rect(8, 0, w.w-8, w.h-7, "night"))
    k.box("hood", (64, 45, 0), (46, 7, 37), dark, top=(.92, .94))
    k.box("hood", (64, 5, -3), (33, 11, 29), robe, top=(.3, .3))
    k.box("hood", (64, 25, 13), (22, 20, 9), bone, front=lambda w: w.rect(2.4, w.h*.3, 9.2, w.h*.66, "night").rect(w.w-9.2, w.h*.3, w.w-2.4, w.h*.66, "night")
          .rect(w.w/2-1.4, w.h*.1, w.w/2+1.4, w.h*.28, "night"))
    teeth = bars("night", .2, .4, .6, .8, wide=1)
    k.box("hood", (64, 36, 14), (15, 4, 7), bone, front=teeth)
    k.box("jaw", (64, 40.5, 13), (16, 5.4, 8), "ash", low=(.85, .9), front=teeth)
    for s in (-1, 1):
        k.box("eyes", (64+s*5.2, 25.2, 17.8), (4.6, 4.6, 1.6), "cyan", shade=False, line=0, frame="", front=inner("white", 1.2))
    for n, s, color in (("l", -1, "pink"), ("r", 1, "cyan")):
        x = lambda v: 64+s*v
        k.limb(f"arm_{n}_0", (x(20), 48, 0), (x(34), 60, 5), 17, 18, "orchid")
        k.limb(f"arm_{n}_1", (x(34), 60, 5), (x(38), 63, 18), 19, 20, "orchid", over=2.4)
        k.box(f"arm_{n}_1", (x(36.4), 74, 11), (15, 22, 16), robe, low=(.45, .6))
        k.box(f"arm_{n}_1", (x(38), 63, 23), (10, 10, 8), bone)
        k.box(f"fing_{n}", (x(38.6), 63, 28), (9.6, 10.4, 4), bone, front=rows("slate", .25, .5, .75))
        k.box(f"claw_{n}", (x(34), 63, 27), (3, 9.6, 5), "ash")
        k.box(f"thumb_{n}", (x(37.4), 56.6, 25), (8, 4, 7), bone)
        hole = lambda w: w.rect(2, 2.2, w.w-2, w.h-2.2, "night")
        for chain, count in (("ch", 5), ("end", 3)):
            for i in range(count):
                a, flat = m.pivot(f"{chain}_{n}_{i}"), i % 2 == 0
                k.box(f"{chain}_{n}_{i}", (a[0], a[1]+3.2, a[2]), (6 if flat else 3, 8.4, 3 if flat else 6), "ash", line=.5,
                      front=hole if flat else nothing, sides=nothing if flat else hole)
        a = m.pivot(f"ch_{n}_4")
        k.box(f"ch_{n}_4", (a[0], a[1]+12, a[2]), (13, 12, 6), color, low=(.08, .4), shade=False, front=lambda w: w.rect(4.6, 6, 8.4, 10, "white"))
    k.box("rune", (64, -7, 0), (17, 14, 6), "pink", low=(.06, .4), shade=False, front=lambda w: w.rect(5, 7, 12, 12, "white"))


# ---------------------------------------------------------------------------------------------------------------- brouk
def undefined_behavior(k: Blocks):
    m = k.model
    shell, dark, light = "violet", "plum", "orchid"
    k.box("thorax", (64, 58, -2), (42, 32, 38), shell, top=(.85, .85), low=(.9, .9), every=cracks([(0, .4), (.35, .5), (.5, 0)], [(.35, .5), (.6, 1)]))
    k.box("thorax", (64, 45, -4), (32, 9, 30), light, top=(.75, .75))
    k.box("abd_0", (64, 69, -24), (44, 34, 26), shell, top=(.86, 1), every=cracks([(0, .6), (1, .5)]))
    k.box("abd_1", (64, 78, -41), (47, 38, 28), dark, top=(.86, 1), every=cracks([(0, .6), (1, .5)]))
    k.box("abd_2", (64, 93, -52), (36, 28, 24), "slate", low=(.5, .6), every=cracks([(0, .5), (1, .6)]))
    # hlava se shlukem očí
    k.box("head", (64, 34, 6), (34, 27, 27), shell, top=(.8, .84), low=(.9, .95))
    k.box("head", (64, 49, 8), (24, 7, 21), dark, low=(.8, .85))
    for x, y, s, color in ((64, 40, 8.4, "cyan"), (54, 35, 7, "ice"), (74, 35, 7, "white"), (59.6, 27.4, 5.4, "cyan"), (69, 27.4, 5.4, "pink"), (49, 42.4, 5, "pink"), (79, 42.4, 5, "cyan")):
        k.box("eyes", (x, y, 20.2 if y > 30 else 18.8), (s, s, 4), color, shade=False, line=.5, front=lambda w: w.rect(w.w*.2, w.h*.5, w.w*.5, w.h*.8, "white"))
    ribs = bars(dark, .25, .5, .75, wide=1)
    for n, s in (("l", -1), ("r", 1)):
        x = lambda v: 64+s*v
        k.box(f"mand_{n}", (x(8.4), 53, 20), (9, 15, 9), "ash", up=turned(s*20))
        k.box(f"mand_{n}", (x(8), 63, 22), (8, 10, 8), "mist", low=(.12, .12), up=turned(-s*20))
        k.limb(f"ant_{n}_0", m.pivot(f"ant_{n}_0"), m.tip(f"ant_{n}_0"), 4.6, 4.6, dark, over=1)
        k.limb(f"ant_{n}_1", m.pivot(f"ant_{n}_1"), m.tip(f"ant_{n}_1"), 3.8, 3.8, shell, over=1)
        k.box(f"tip_{n}", m.pivot(f"tip_{n}"), (7, 7, 7), "cyan", shade=False, front=lambda w: w.rect(1.6, 3, 4, 5.4, "white"))
        # křídla: vějíř z rovných desek s tmavými žebry
        k.limb(f"wing_{n}", (x(12), 50, -9), (x(33), 38, -14), 30, 5, shell, over=1, k0=.6, every=ribs)
        k.limb(f"wtip_{n}", (x(32), 38, -14), (x(74), 20, -16), 50, 4, light, over=1, k0=.62, front=ribs, back=ribs)
        k.limb(f"hind_{n}", (x(12), 58, -12), (x(48), 82, -20), 26, 4, dark, over=1, k0=.5, front=ribs, back=ribs)
        for i in range(3):
            leg = f"{n}{i}"
            k.limb(f"{leg}_a", m.pivot(f"{leg}_a"), m.tip(f"{leg}_a"), 8.4, 7.6, shell, over=2.4)
            k.limb(f"{leg}_b", m.pivot(f"{leg}_b"), m.tip(f"{leg}_b"), 7, 6.6, dark, over=2, k=.7)
            a = m.pivot(f"{leg}_f")
            k.limb(f"{leg}_f", a, (a[0]+s*7, 121.6, a[2]), 5.6, 5.4, "slate", over=1, k=.4)
    for i, (w, h, color) in enumerate(((18, 2.4, "cyan"), (26, 2.4, "pink"), (8, 2.4, "glow"), (12, 2.4, "white"), (20, 2.4, "cyan"), (4, 4, "pink"), (2.4, 2.4, "glow"), (4, 4, "white"), (2.4, 2.4, "cyan"))):
        k.box(f"glitch{i}", m.pivot(f"glitch{i}"), (w, h, 2.4), color, shade=False, line=0, frame="")


# ---------------------------------------------------------------------------------------------------------------- rytíř
def inheritance_knight(k: Blocks):
    m = k.model
    steel, bright, blue, gold = "ash", "mist", "denim", "gold"
    fade, axis = base(blue, .3), bars("white", .5, wide=1.4)
    # kyrys s bílou osou a zlatým terčem
    k.box("torso", (64, 51, 0), (44, 38, 31), steel, top=(1.06, 1), low=(.92, .95), every=fade, front=both(fade, axis))
    k.box("torso", (64, 36, 0), (30, 6, 24), blue)
    k.box("torso", (64, 52, 16.2), (12, 12, 3), gold, up=turned(45))
    k.box("torso", (64, 52, 16.4), (12, 12, 3), gold, front=both(inner("amber", 3), axis))
    k.box("pelvis", (64, 76, 0), (46, 13, 32), blue, low=(1.08, 1.05), every=lambda w: w.rect(0, w.h-3, w.w, w.h, "umber"))
    for s in (-1, 1):
        k.box("pelvis", (64+s*17, 84, 3), (16, 11, 28), gold, low=(.8, .85))
    for i, (y, h, low) in enumerate(((82, 17, 1), (100, 20, .5))):
        k.box(f"tabard_{i}", (64, y, 17), (17, h, 3), "red", low=(low, 1), frame="xy" if i else "x", front=lambda w: w.rect(0, 0, 2, w.h, "wine").rect(w.w-2, 0, w.w, w.h, "wine"))
    # přilba s hledím, rohy a chocholem
    k.box("head", (64, 20, -1), (27, 28, 26), steel, top=(.9, .9), every=fade)
    k.box("head", (64, 5, -1), (17, 5, 25), bright)
    k.box("head", (64, 19.4, 13), (27, 4, 4), bright)
    k.box("visor", (64, 31, 12), (24, 11, 7), blue, low=(.85, .8), front=bars("night", .2, .4, .6, .8, wide=1.2, low=.14, high=.84))
    k.box("eyes", (64, 24, 12.6), (20, 3.4, 2), "orange", shade=False, line=.5, front=lambda w: w.rect(3, 1, 7, 2.4, "yellow").rect(w.w-7, 1, w.w-3, 2.4, "yellow"))
    for s in (-1, 1):
        k.box("head", (64+s*15, 14, -1), (6, 10, 10), gold)
        k.limb("head", (64+s*16, 14, -1), (64+s*25, 7, -1), 9, 9, bright, over=1, k=.8)
        k.limb("head", (64+s*24.4, 8.6, -1), (64+s*27, -7, -1), 7.4, 7.4, bright, over=1, k=.2)
    for i in range(5):
        for j, low in ((0, 1), (1, .3)):
            name = f"plume{i}_{j}"
            k.limb(name, m.pivot(name), m.tip(name), 6.4, 5.4, ("red", "brick", "red", "wine", "red")[i], over=1.4, k=low, line=.5)
    for n, s in (("l", -1), ("r", 1)):
        x = lambda v: 64+s*v
        k.box(f"sh_{n}", (x(26), 41, 0), (25, 21, 28), steel, top=(.84, .84), every=fade)
        k.box(f"sh_{n}", (x(26), 30, 0), (23, 4, 26), blue)
        for dx, dd, tall in ((-7, 4, 10), (1, -4, 15), (8, 4, 11)):
            k.box(f"sh_{n}", (x(26+dx), 29-tall/2, dd), (6, tall, 6), bright, up=turned(s*dx), top=(.12, .12))
        a, f, h = m.pivot(f"arm_{n}"), m.pivot(f"fore_{n}"), m.pivot(f"fist_{n}")
        k.limb(f"arm_{n}", a, f, 15, 15, steel, every=fade)
        k.limb(f"fore_{n}", f, h, 16, 16, bright, over=3)
        k.box(f"fist_{n}", (h[0], h[1], h[2]+2), (11, 11, 11), blue, front=rows("night", .3, .55, .8))
        a, b, c = m.pivot(f"leg_{n}_0"), m.pivot(f"leg_{n}_1"), m.pivot(f"foot_{n}")
        k.limb(f"leg_{n}_0", a, b, 19, 20, steel, every=fade)
        k.box(f"leg_{n}_1", (b[0], b[1], b[2]+8), (14, 11, 8), gold, top=(.8, .8))
        k.limb(f"leg_{n}_1", b, (c[0], 114, 0), 18, 20, bright, over=1, every=base(blue, .15))
        k.box(f"foot_{n}", (c[0]+s, 117.4, 3), (24, 11, 32), steel, top=(.8, .8), every=fade)

    def emblem(w):                                                      # štít s diagramem dědičnosti: rodič, šipka, potomek
        c = w.w/2
        w.rect(0, 0, w.w, w.h, "navy").rect(0, w.h-2, w.w, w.h, gold).rect(0, 0, 2, w.h, gold).rect(w.w-2, 0, w.w, w.h, gold)
        w.rect(c-5, w.h*.62, c+5, w.h*.84, gold).rect(c-3.6, w.h*.67, c+3.6, w.h*.79, "amber").rect(c-.7, w.h*.3, c+.7, w.h*.62, gold)
        w.rect(c-2.4, w.h*.28, c+2.4, w.h*.36, gold).rect(c-7, w.h*.06, c+7, w.h*.26, gold).rect(c-5.6, w.h*.1, c+5.6, w.h*.22, "amber")
    k.box("shield", (28.5, 60, 18), (34, 32, 4.4), "navy", front=emblem)
    k.box("shield", (28.5, 82, 18), (34, 13, 4.4), "navy", low=(.06, 1), front=lambda w: w.rect(0, 0, 2, w.h, gold).rect(w.w-2, 0, w.w, w.h, gold))
    # meč podél kosti
    a, b = np.array(m.pivot("sword")), np.array(m.tip("sword"))
    way = (b-a)/np.linalg.norm(b-a)
    up, fuller = (way[0], -way[1], way[2]), bars(steel, .5, wide=1.2)
    k.limb("sword", a-way*9, a+way*7, 4.4, 4.4, "umber", over=0)
    k.box("sword", a-way*10.5, (7, 5, 7), gold, up=up)
    k.box("sword", a+way*8, (22, 5, 7), gold, up=up)
    k.limb("sword", a+way*10, a+way*52, 9, 3.4, bright, over=0, front=fuller, back=fuller)
    k.limb("sword", a+way*52, a+way*59, 9, 3.4, bright, over=0, k=.1)
    for n in "lcr":
        for i in range(3):
            p, q = m.pivot(f"cape_{n}_{i}"), m.tip(f"cape_{n}_{i}")
            k.limb(f"cape_{n}_{i}", (p[0], p[1], p[2]-7+i), (q[0], q[1], q[2]-5), 17+i*2, 3, "wine", over=.8, frame="x" if i < 2 else "xy", every=center("red", 2))


BLOCKS = {f.__name__: f for f in (two_headed_wolf, type_guardian, avalanche_golem, memory_guardian, generic_mage, hydra, archivist, dangling_shadow,
                                  undefined_behavior, inheritance_knight)}

"""Středověké UI (D-022): pergamen, dřevo, železné kování, kožená kniha kouzel.

Vše jako 9-slice textury (StyleBoxTexture v Godotu): okraje se neroztahují, střed se opakuje/roztahuje.
"""
from __future__ import annotations

import json
import math
import random

from PIL import Image, ImageDraw

from common import blank, out
from palette import c

S = 48          # velikost 9-slice textury
M = 12          # okraj (margin) 9-slice


def _noise(img: Image.Image, colors: list[str], density: float, seed: int, box=None) -> None:
    rnd = random.Random(seed)
    px = img.load()
    x0, y0, x1, y1 = box or (0, 0, img.width, img.height)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y][3] and rnd.random() < density:
                px[x, y] = c(rnd.choice(colors))


def parchment() -> Image.Image:
    """Pergamen s potrhaným okrajem a tmavší obrubou."""
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    rnd = random.Random(4)
    d.rectangle([2, 2, S - 3, S - 3], fill=c("cream"))
    for i in range(2, S - 2):          # roztřepené okraje
        for edge in ((i, 2), (i, S - 3), (2, i), (S - 3, i)):
            if rnd.random() < 0.35:
                img.putpixel(edge, (0, 0, 0, 0))
    _noise(img, ["peach", "tan"], 0.08, 5)
    d.rectangle([4, 4, S - 5, S - 5], outline=c("tan"))
    d.rectangle([5, 5, S - 6, S - 6], outline=c("peach"))
    return img


def wood_panel() -> Image.Image:
    """Dřevěný panel s železnými rohy a nýty."""
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, S - 1, S - 1], fill=c("bark"))
    for y in range(3, S - 3, 6):
        d.line([(3, y), (S - 4, y)], fill=c("umber"))
        d.line([(3, y + 1), (S - 4, y + 1)], fill=c("clay"))
    _noise(img, ["umber", "clay"], 0.06, 6, (2, 2, S - 2, S - 2))
    d.rectangle([0, 0, S - 1, S - 1], outline=c("black"))
    d.rectangle([1, 1, S - 2, S - 2], outline=c("umber"))
    for (x, y) in [(1, 1), (S - 11, 1), (1, S - 11), (S - 11, S - 11)]:   # železné rohy
        d.rectangle([x, y, x + 9, y + 9], fill=c("slate"))
        d.rectangle([x, y, x + 9, y + 9], outline=c("black"))
        d.rectangle([x + 4, y + 4, x + 5, y + 5], fill=c("ash"))
    return img


def iron_frame() -> Image.Image:
    """Tmavá výplň s železným rámem (HUD prvky, sloty)."""
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, S - 1, S - 1], fill=c("black"))
    d.rectangle([2, 2, S - 3, S - 3], fill=c("night"))
    d.rectangle([0, 0, S - 1, S - 1], outline=c("ash"))
    d.rectangle([1, 1, S - 2, S - 2], outline=c("dusk"))
    d.rectangle([3, 3, S - 4, S - 4], outline=c("slate"))
    for (x, y) in [(2, 2), (S - 5, 2), (2, S - 5), (S - 5, S - 5)]:
        d.rectangle([x, y, x + 2, y + 2], fill=c("mist"))
    return img


def book() -> Image.Image:
    """Kožená vazba kouzelné knihy se zlatým kováním; uvnitř tmavá „stránka“ pro kód."""
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, S - 1, S - 1], fill=c("wine"))
    _noise(img, ["umber", "brick"], 0.07, 7)
    d.rectangle([0, 0, S - 1, S - 1], outline=c("black"))
    d.rectangle([2, 2, S - 3, S - 3], outline=c("gold"))
    d.rectangle([M - 2, M - 2, S - M + 1, S - M + 1], fill=c("black"))
    d.rectangle([M - 1, M - 1, S - M, S - M], fill=c("night"))
    for (x, y) in [(1, 1), (S - 8, 1), (1, S - 8), (S - 8, S - 8)]:
        d.polygon([(x, y), (x + 6, y), (x, y + 6)] if (x, y) == (1, 1) else
                  [(x + 6, y), (x + 6, y + 6), (x, y)] if y == 1 else
                  [(x, y + 6), (x + 6, y + 6), (x, y)] if x == 1 else
                  [(x + 6, y + 6), (x, y + 6), (x + 6, y)], fill=c("gold"))
    return img


def frame() -> Image.Image:
    """D-193: štíhlý středověký rám oken – tenké zlaté kování a úzký kožený pruh, uvnitř tmavá plocha.
    Okraj 6 px (místo 12 px u knihy), takže okno působí klidněji a víc místa zbude obsahu."""
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, S - 1, S - 1], fill=c("wine"))
    _noise(img, ["umber", "brick"], 0.06, 11)
    d.rectangle([0, 0, S - 1, S - 1], outline=c("black"))
    d.rectangle([1, 1, S - 2, S - 2], outline=c("gold"))
    d.rectangle([4, 4, S - 5, S - 5], fill=c("black"))
    d.rectangle([5, 5, S - 6, S - 6], fill=c("night"))
    _noise_rect(img, (6, 6, S - 7, S - 7), ["slate"], 0.012, 13)
    for (x, y) in [(1, 1), (S - 4, 1), (1, S - 4), (S - 4, S - 4)]:
        d.rectangle([x, y, x + 2, y + 2], fill=c("gold"))
        d.point((x + 1, y + 1), fill=c("umber"))
    return img


def _noise_rect(img, box, colors, amount, seed):
    import random
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if r.random() < amount:
                img.putpixel((x, y), c(r.choice(colors)))


def button(state: str) -> Image.Image:
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    base = {"normal": "bark", "hover": "clay", "pressed": "umber", "disabled": "slate"}[state]
    d.rectangle([0, 0, S - 1, S - 1], fill=c(base))
    d.line([(2, 2), (S - 3, 2)], fill=c("rust" if state != "disabled" else "dusk"))
    d.line([(2, S - 3), (S - 3, S - 3)], fill=c("umber" if state != "pressed" else "rust"))
    d.rectangle([0, 0, S - 1, S - 1], outline=c("black"))
    if state == "hover":
        d.rectangle([1, 1, S - 2, S - 2], outline=c("gold"))
    return img


def portrait_frame() -> Image.Image:
    """Kulatý železný rámeček portrétu (64×64)."""
    img = blank(64, 64)
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, 63, 63], fill=c("black"))
    d.ellipse([2, 2, 61, 61], fill=c("slate"))
    d.ellipse([5, 5, 58, 58], fill=c("ash"))
    d.ellipse([8, 8, 55, 55], fill=c("night"))
    for a in range(8):
        import math
        x = 32 + int(math.cos(a / 8 * math.tau) * 28)
        y = 32 + int(math.sin(a / 8 * math.tau) * 28)
        d.rectangle([x - 1, y - 1, x, y], fill=c("mist"))
    return img


def element_icons() -> Image.Image:
    """Ikony elementů 16×16 (oheň, voda, blesk, země, léčení, hack, neutrální).
    D-181: navíc jed, vítr, světlo, stín, arkána (hvězda) a zámek pro zamčený slot (indexy 7–12)."""
    icons = []
    for el, col, shape in [("neutral", "mist", "orb"), ("fire", "orange", "flame"), ("water", "sky", "drop"),
                           ("lightning", "yellow", "bolt"), ("earth", "rust", "rock"), ("heal", "lime", "cross"),
                           ("hack", "orchid", "brackets"), ("poison", "leaf", "venom"), ("wind", "mint", "swirl"),
                           ("light", "gold", "sun"), ("shadow", "violet", "moon"), ("arcane", "pink", "star"),
                           ("locked", "ash", "lock")]:
        i = blank(16, 16)
        d = ImageDraw.Draw(i)
        if shape == "flame":
            d.polygon([(8, 1), (13, 9), (11, 14), (5, 14), (3, 9)], fill=c(col))
            d.polygon([(8, 6), (10, 11), (6, 11)], fill=c("yellow"))
        elif shape == "drop":
            d.polygon([(8, 1), (13, 9), (8, 14), (3, 9)], fill=c(col))
            d.rectangle([6, 8, 7, 10], fill=c("ice"))
        elif shape == "bolt":
            d.polygon([(9, 1), (3, 9), (8, 9), (6, 15), (13, 6), (8, 6)], fill=c(col))
        elif shape == "rock":
            d.polygon([(3, 12), (5, 4), (11, 3), (14, 10), (11, 14)], fill=c(col))
        elif shape == "cross":
            d.rectangle([6, 2, 9, 13], fill=c(col))
            d.rectangle([2, 6, 13, 9], fill=c(col))
        elif shape == "brackets":
            d.line([(5, 2), (2, 8), (5, 13)], fill=c(col), width=2)
            d.line([(10, 2), (13, 8), (10, 13)], fill=c(col), width=2)
        elif shape == "venom":
            d.polygon([(8, 1), (13, 9), (8, 14), (3, 9)], fill=c(col))
            d.rectangle([7, 6, 9, 8], fill=c("glow"))
            d.rectangle([5, 10, 6, 11], fill=c("moss"))
        elif shape == "swirl":
            d.arc([2, 2, 13, 13], 200, 470, fill=c(col), width=2)
            d.arc([5, 5, 10, 10], 20, 290, fill=c("white"), width=2)
        elif shape == "sun":
            for k in range(8):
                a = k / 8 * math.tau
                d.line([(8 + math.cos(a) * 4, 8 + math.sin(a) * 4), (8 + math.cos(a) * 7, 8 + math.sin(a) * 7)], fill=c(col), width=2)
            d.ellipse([5, 5, 10, 10], fill=c("yellow"))
        elif shape == "moon":
            d.ellipse([2, 2, 13, 13], fill=c(col))
            d.ellipse([6, 1, 15, 11], fill=(0, 0, 0, 0))
        elif shape == "star":
            pts = []
            for k in range(10):
                a = -math.pi / 2 + k / 10 * math.tau
                r = 6.5 if k % 2 == 0 else 2.8
                pts.append((8 + math.cos(a) * r, 8 + math.sin(a) * r))
            d.polygon(pts, fill=c(col))
        elif shape == "lock":
            d.arc([4, 1, 11, 10], 180, 360, fill=c(col), width=2)
            d.rectangle([4, 5, 5, 7], fill=c(col))
            d.rectangle([10, 5, 11, 7], fill=c(col))
            d.rectangle([3, 7, 12, 14], fill=c("gold"))
            d.rectangle([7, 9, 8, 12], fill=c("umber"))
        else:
            d.ellipse([3, 3, 12, 12], fill=c(col))
        from common import outline
        icons.append(outline(i, "black"))
    sheet = blank(16 * len(icons), 16)
    for k, ic in enumerate(icons):
        sheet.alpha_composite(ic, (k * 16, 0))
    return sheet


def build_all() -> list[str]:
    files = {
        "ui/parchment.png": parchment(), "ui/wood_panel.png": wood_panel(), "ui/iron_frame.png": iron_frame(),
        "ui/book.png": book(), "ui/portrait_frame.png": portrait_frame(), "ui/element_icons.png": element_icons(),
        "ui/frame.png": frame(),
    }
    for st in ("normal", "hover", "pressed", "disabled"):
        files[f"ui/button_{st}.png"] = button(st)
    for path, img in files.items():
        img.save(out(path))
    out("ui/ui.json").write_text(json.dumps({"nine_slice_margin": M, "size": S}), encoding="utf-8", newline="\n")
    return list(files)


if __name__ == "__main__":
    for p in build_all():
        print(p)

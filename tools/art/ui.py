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
    """Pergamen: čistý list s tenkou dvojitou linkou a zlatými růžky, klidný podklad pro delší text (D-266)."""
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, S - 1, S - 1], fill=c("umber"))
    d.rectangle([1, 1, S - 2, S - 2], fill=c("tan"))
    d.rectangle([2, 2, S - 3, S - 3], fill=(246, 230, 199, 255))
    d.rectangle([4, 4, S - 5, S - 5], outline=c("peach"))
    _corners(d, "rust", "tan", 3)
    return img


def _corners(d: ImageDraw.ImageDraw, color: str, inner: str, at: int) -> None:
    """Rohová kování: úhelník a nýt. Stejný motiv mají všechna okna, tlačítka i pergamen."""
    e = S - 1 - at
    for x, y, sx, sy in [(at, at, 1, 1), (e, at, -1, 1), (at, e, 1, -1), (e, e, -1, -1)]:
        d.line([(x, y), (x + 4 * sx, y)], fill=c(color))
        d.line([(x, y), (x, y + 4 * sy)], fill=c(color))
        d.point((x + 2 * sx, y + 2 * sy), fill=c(inner))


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
    """Rám oken: jedna zlatá linka, tmavá klidná plocha a kované rohy (D-193, D-266)."""
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, S - 1, S - 1], fill=c("black"))
    d.rectangle([1, 1, S - 2, S - 2], outline=c("bark"))
    d.rectangle([2, 2, S - 3, S - 3], fill=(23, 19, 33, 255))
    _corners(d, "gold", "amber", 1)
    return img


def button(state: str) -> Image.Image:
    """Tlačítko: tmavá kůže s linkou; pod myší zlatá linka, stisknuté vínové. „primary“ je hlavní akce okna."""
    fill, line, top = {
        "normal": ((44, 36, 52, 255), c("bark"), (62, 51, 70, 255)),
        "hover": ((62, 49, 58, 255), c("gold"), (84, 66, 70, 255)),
        "pressed": ((74, 28, 38, 255), c("gold"), (52, 20, 30, 255)),
        "disabled": ((29, 25, 38, 255), (48, 42, 58, 255), (29, 25, 38, 255)),
        "primary": ((176, 124, 38, 255), c("yellow"), c("gold")),
        "primary_hover": ((206, 150, 48, 255), c("cream"), c("yellow")),
        "primary_pressed": ((140, 92, 30, 255), c("gold"), (120, 78, 26, 255)),
    }[state]
    img = blank(S, S)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, S - 1, S - 1], fill=c("black"))
    d.rectangle([1, 1, S - 2, S - 2], fill=fill, outline=line)
    d.line([(2, 2), (S - 3, 2)], fill=top)
    for x, y in [(0, 0), (S - 1, 0), (0, S - 1), (S - 1, S - 1)]:
        d.point((x, y), fill=(0, 0, 0, 0))      # seříznuté rohy
    return img


BUTTONS = ("normal", "hover", "pressed", "disabled", "primary", "primary_hover", "primary_pressed")


def widgets() -> Image.Image:
    """Ovládací prvky 16×16 v řadě: zaškrtnuto, nezaškrtnuto, volba ano, volba ne, šipka dolů, jezdec, jezdec pod myší,
    zavřít, šipka vpravo, odrážka."""
    cells = [blank(16, 16) for _ in range(10)]
    dark, line = (15, 12, 22, 255), c("bark")
    for k, on in ((0, True), (1, False)):
        d = ImageDraw.Draw(cells[k])
        d.rectangle([2, 2, 13, 13], fill=dark, outline=c("gold") if on else line)
        if on:
            d.line([(5, 8), (7, 10), (11, 5)], fill=c("yellow"))
            d.line([(5, 9), (7, 11), (11, 6)], fill=c("gold"))
    for k, on in ((2, True), (3, False)):
        d = ImageDraw.Draw(cells[k])
        d.ellipse([2, 2, 13, 13], fill=dark, outline=c("gold") if on else line)
        if on:
            d.ellipse([5, 5, 10, 10], fill=c("yellow"))
    d = ImageDraw.Draw(cells[4])
    for i in range(4):
        d.line([(4 + i, 6 + i), (11 - i, 6 + i)], fill=c("gold"))
    for k, col in ((5, "gold"), (6, "yellow")):
        d = ImageDraw.Draw(cells[k])
        d.polygon([(8, 1), (14, 7), (8, 13), (2, 7)], fill=c(col), outline=c("umber"))
        d.polygon([(8, 4), (11, 7), (8, 10), (5, 7)], fill=c("cream"))
    d = ImageDraw.Draw(cells[7])
    for o in (0, 1):
        d.line([(4 + o, 4), (11 + o, 11)], fill=c("cream"))
        d.line([(11 + o, 4), (4 + o, 11)], fill=c("cream"))
    d = ImageDraw.Draw(cells[8])
    for i in range(4):
        d.line([(6 + i, 4 + i), (6 + i, 11 - i)], fill=c("gold"))
    d = ImageDraw.Draw(cells[9])
    d.polygon([(8, 5), (11, 8), (8, 11), (5, 8)], fill=c("gold"))
    sheet = blank(16 * len(cells), 16)
    for k, cell in enumerate(cells):
        sheet.alpha_composite(cell, (k * 16, 0))
    return sheet


SECTION_ICONS = {      # . průhledná, # tmavý obrys doplní outline()
    "journal": ["", "", "..rcccccccccr", "..rcccccccccr", "...ctttttttc", "...ccccccccc", "...ctttttccc", "...ccccccccc",
                "...ctttttttc", "...ccccccccc", "...ctttccccc", "..rcccccccccr", "..rcccccccccr"],
    "character": ["", ".......v", "......vvv", ".....vvvvv", ".....vvvvvv", "....vvpppvv", "....vpkpkpv", "....vpppppv",
                  ".....ppppp", "....bbgggbb", "...bbbbgbbbb", "...bbbbgbbbb", "...bbbbgbbbb", "...bbbbbbbbb"],
    "skills": ["", ".......y", ".......y", "......yyy", "......yyy", ".yyyyyyyyyyyyy", "...yyycccyyy", "....yyycyyy",
               "....yyyyyyy", "...yyyy.yyyy", "...yyy...yyy", "..yy.......yy"],
    "knowledge": ["", "......lll", "....lllllll", "...llglllgll", "...lllllllll", "..llgllllllgl", "..lllllgllll", "...lllllllll",
                  "....llrrrll", "......rr", "......rr", "......rr", ".....rrrr", "...rrrrrrrr"],
    "map": ["", "", "..ccc....ccc", "..cclcccclcc", "..clllcctlcc", "..ccllccttcc", "..ccccccctcc", "..ccrcrcttcc", "..cccrcctccc",
            "..ccrcrctccc", "..cbbccctccc", "..cbbbcccccc", "..ccc....ccc"],
    "guide": ["", "", "..wwwwwwwwww", "..wrrrrrrrrw", "..wrryyyyrrw", "..wrryrryrrw", "..wrrrryyrrw", "..wrrrryrrrw", "..wrrrrrrrrw",
              "..wrrrryrrrw", "..wrrrrrrrrw", "..wwwwwwwwww", "..wcccccccccw", "..wwwwwwwwwww"],
    "grimoire": ["", "", ".vvvvv.vvvvvv", ".vccccvccccv", ".vcttcvcttcv", ".vccccvccccv", ".vctttvctttv", ".vccccvccccv", ".vcttcvcttcv",
                 ".vccccvccccv", ".vvvvvvvvvvv", "......v"],
    "save": ["", "", "..bbbbbbbbbb", "..bccccccbkb", "..bccccccbbb", "..bccccccbbb", "..bbbbbbbbbb", "..bbmmmmmmbb", "..bbmkkmmmbb",
             "..bbmkkmmmbb", "..bbmmmmmmbb", "..bbbbbbbbbb"],
    "settings": ["", "", "......mmm", "...mm.mmm.mm", "...mmmmmmmmm", "....mmkkkmm", "..mmmk...kmmm", "..mmmk...kmmm", "..mmmk...kmmm",
                 "....mmkkkmm", "...mmmmmmmmm", "...mm.mmm.mm", "......mmm"],
    "keys": ["", "", "", "..mmmmmmmmmm", "..mkkmkkmkkm", "..mkkmkkmkkm", "..mmmmmmmmmm", "..mkmkkkkmkm", "..mkmkkkkmkm", "..mmmmmmmmmm"],
    "resume": ["", "", "....g", "....ggg", "....ggggg", "....ggggggg", "....ggggggggg", "....ggggggggg", "....ggggggg", "....ggggg",
               "....ggg", "....g"],
    "quit": ["", "", "..wwwwwww", "..wkkkkkw", "..wkkkkkw..y", "..wkkkkkw..yy", "..wkkyyyyyyyyy", "..wkkyyyyyyyyy", "..wkkkkkw..yy",
             "..wkkkkkw..y", "..wkkkkkw", "..wkkkkkw", "..wwwwwww"],
}
LEGEND = {"c": "cream", "b": "denim", "t": "tan", "v": "violet", "p": "peach", "k": "black", "g": "gold", "y": "yellow",
          "l": "leaf", "r": "brick", "w": "clay", "m": "mist"}


def section_icons() -> Image.Image:
    """Ikony oddílů knihy mága 16×16 v pořadí SECTION_ICONS (deník, postava, dovednosti, znalosti, mapa, příručka,
    grimoár, uložení, nastavení, ovládání, pokračovat, odejít)."""
    from common import from_ascii, outline
    sheet = blank(16 * len(SECTION_ICONS), 16)
    for k, rows in enumerate(SECTION_ICONS.values()):
        cell = blank(16, 16)
        cell.alpha_composite(from_ascii([r.ljust(16, ".")[:16] for r in rows], LEGEND))
        sheet.alpha_composite(outline(cell, "black"), (k * 16, 0))
    return sheet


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
        "ui/frame.png": frame(), "ui/widgets.png": widgets(), "ui/section_icons.png": section_icons(),
    }
    for st in BUTTONS:
        files[f"ui/button_{st}.png"] = button(st)
    for path, img in files.items():
        img.save(out(path))
    out("ui/ui.json").write_text(json.dumps({"nine_slice_margin": M, "size": S}), encoding="utf-8", newline="\n")
    return list(files)


if __name__ == "__main__":
    for p in build_all():
        print(p)

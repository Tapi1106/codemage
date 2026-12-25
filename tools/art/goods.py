"""Ikony zboží, které není výstroj (D-273): lektvary, runa, svitek, ruda, nocleh a pytel vetešníka.

Spuštění: py -3.12 tools/art/goods.py. Pořadí musí odpovídat Market.GOODS_ORDER, poslední je mince nad obchodníkem.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from common import blank, outline, out
from palette import c

SIZE = 48


def _flask(d: ImageDraw.ImageDraw, color: str, light: str, shade: str) -> None:
    d.rectangle((20, 8, 27, 12), fill=c("bark"))
    d.rectangle((21, 13, 26, 20), fill=c("ice"))
    d.ellipse((11, 18, 36, 41), fill=c("ice"))
    d.pieslice((12, 19, 35, 40), 0, 180, fill=c(color))
    d.rectangle((13, 26, 34, 30), fill=c(color))
    d.pieslice((20, 20, 35, 40), 0, 90, fill=c(shade))
    d.rectangle((16, 28, 18, 33), fill=c(light))
    d.point([(22, 24), (27, 22), (25, 27)], fill=c(light))


def _rune(d: ImageDraw.ImageDraw) -> None:
    d.polygon([(15, 9), (31, 7), (37, 20), (33, 40), (14, 41), (10, 24)], fill=c("dusk"))
    d.polygon([(15, 9), (31, 7), (28, 12), (16, 14), (13, 24), (10, 24)], fill=c("ash"))
    d.line([(24, 15), (24, 33)], fill=c("cyan"), width=3)
    d.line([(24, 16), (31, 22), (24, 27)], fill=c("cyan"), width=3)


def _scroll(d: ImageDraw.ImageDraw) -> None:
    d.rectangle((13, 12, 34, 37), fill=c("cream"))
    d.rectangle((29, 14, 34, 37), fill=c("peach"))
    for y in (8, 36):
        d.rectangle((9, y, 38, y + 5), fill=c("tan"))
        d.rectangle((9, y + 4, 38, y + 5), fill=c("rust"))
    for y in (18, 23, 28):
        d.rectangle((17, y, 28 if y != 23 else 25, y + 1), fill=c("clay"))
    d.ellipse((26, 27, 34, 35), fill=c("violet"))
    d.rectangle((29, 30, 31, 32), fill=c("yellow"))


def _ore(d: ImageDraw.ImageDraw) -> None:
    d.polygon([(8, 34), (13, 20), (24, 12), (35, 19), (41, 33), (33, 41), (15, 41)], fill=c("slate"))
    d.polygon([(13, 20), (24, 12), (26, 22), (17, 29)], fill=c("ash"))
    d.polygon([(26, 22), (35, 19), (41, 33), (30, 33)], fill=c("dusk"))
    for x, y in ((18, 31), (29, 26), (24, 36), (33, 35)):
        d.polygon([(x, y - 3), (x + 3, y), (x, y + 3), (x - 3, y)], fill=c("amber"))
        d.point((x - 1, y - 1), fill=c("yellow"))


def _bed(d: ImageDraw.ImageDraw) -> None:
    d.rectangle((6, 14, 9, 40), fill=c("bark"))
    d.rectangle((38, 24, 41, 40), fill=c("bark"))
    d.rectangle((9, 31, 38, 36), fill=c("clay"))
    d.rectangle((10, 24, 37, 31), fill=c("white"))
    d.rectangle((19, 22, 38, 32), fill=c("brick"))
    d.rectangle((19, 22, 38, 24), fill=c("salmon"))
    d.rectangle((10, 20, 18, 25), fill=c("cream"))
    d.polygon([(28, 6), (33, 6), (28, 12), (33, 12)], fill=c("sky"))


def _sack(d: ImageDraw.ImageDraw) -> None:
    d.polygon([(18, 14), (29, 14), (38, 28), (36, 40), (12, 41), (9, 28)], fill=c("tan"))
    d.polygon([(25, 14), (29, 14), (38, 28), (36, 40), (28, 40)], fill=c("rust"))
    d.polygon([(15, 7), (24, 10), (32, 7), (29, 14), (18, 14)], fill=c("peach"))
    d.rectangle((17, 13, 30, 15), fill=c("wine"))
    d.arc((18, 21, 28, 31), 180, 80, fill=c("umber"), width=2)
    d.rectangle((23, 31, 24, 33), fill=c("umber"))
    d.rectangle((23, 35, 24, 36), fill=c("umber"))


def _coin(d: ImageDraw.ImageDraw) -> None:
    d.ellipse((8, 8, 39, 39), fill=c("amber"))
    d.ellipse((8, 8, 36, 36), fill=c("gold"))
    d.ellipse((12, 12, 35, 35), fill=c("yellow"))
    d.arc((12, 12, 35, 35), 20, 200, fill=c("rust"), width=2)
    d.polygon([(24, 15), (31, 24), (24, 33), (17, 24)], fill=c("rust"))
    d.polygon([(24, 18), (28, 24), (24, 30), (20, 24)], fill=c("cream"))


def build_all() -> list[str]:
    drawings = [lambda d: _flask(d, "red", "salmon", "wine"), lambda d: _flask(d, "sky", "cyan", "ocean"),
                _rune, _scroll, _ore, _bed, _sack, _coin]
    atlas: Image.Image = blank(SIZE * len(drawings), SIZE)
    for i, draw in enumerate(drawings):
        img = blank(SIZE, SIZE)
        draw(ImageDraw.Draw(img))
        atlas.paste(outline(img, "black"), (i * SIZE, 0))
    path = "sprites/items/goods.png"
    out(path).parent.mkdir(parents=True, exist_ok=True)
    atlas.save(out(path))
    return [path]


if __name__ == "__main__":
    print(*build_all())

"""Procedurální textury 16×16 pro kostkový svět (GridMap). Jen barvy palety, dithering a vzory."""
from __future__ import annotations

import json
import random

from PIL import Image, ImageDraw

from common import blank, out
from palette import c, save_palette_png

T = 16


def noise_tile(base: str, accents: list[tuple[str, float]], seed: int) -> Image.Image:
    rnd = random.Random(seed)
    img = Image.new("RGBA", (T, T), c(base))
    px = img.load()
    for y in range(T):
        for x in range(T):
            r = rnd.random()
            acc = 0.0
            for color, p in accents:
                acc += p
                if r < acc:
                    px[x, y] = c(color)
                    break
    return img


def grass(seed: int) -> Image.Image:
    img = noise_tile("leaf", [("moss", 0.18), ("lime", 0.07)], seed)
    rnd = random.Random(seed * 7 + 1)
    d = ImageDraw.Draw(img)
    for _ in range(5):   # stébla
        x, y = rnd.randrange(T), rnd.randrange(2, T)
        d.line([(x, y), (x, y - 1)], fill=c("lime"))
        img.putpixel((x, min(T - 1, y + 1)), c("moss"))
    return img


def flowers(seed: int) -> Image.Image:
    img = grass(seed)
    rnd = random.Random(seed + 99)
    for _ in range(4):
        x, y = rnd.randrange(1, T - 1), rnd.randrange(1, T - 1)
        col = rnd.choice(["yellow", "pink", "white", "cyan"])
        img.putpixel((x, y), c(col))
        img.putpixel((x, y + 1), c("moss"))
    return img


def dirt(seed: int) -> Image.Image:
    img = noise_tile("rust", [("clay", 0.22), ("tan", 0.08), ("bark", 0.05)], seed)
    return img


def sand(seed: int) -> Image.Image:
    return noise_tile("tan", [("peach", 0.2), ("rust", 0.06)], seed)


def stone_floor(seed: int) -> Image.Image:
    img = noise_tile("ash", [("dusk", 0.12), ("mist", 0.06)], seed)
    d = ImageDraw.Draw(img)
    # dlaždice 8×8 se spárami
    for i in (0, 8):
        d.line([(0, i), (T - 1, i)], fill=c("dusk"))
        d.line([(i, 0), (i, T - 1)], fill=c("dusk"))
    d.line([(1, 1), (6, 1)], fill=c("mist"))
    d.line([(9, 9), (14, 9)], fill=c("mist"))
    return img


def cobble(seed: int) -> Image.Image:
    img = Image.new("RGBA", (T, T), c("slate"))
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    for y0 in range(0, T, 4):                      # řady i kameny vyjdou přesně na šířku dlaždice, takže navazují
        x0 = rnd.randrange(0, 4)
        for w in rnd.sample([4, 5, 7], 3):
            col = rnd.choice(["ash", "dusk", "ash"])
            for shift in (0, -T):
                x = x0 + shift
                d.rectangle([x + 1, y0 + 1, x + w - 1, y0 + 3], fill=c(col))
                d.line([(x + 1, y0 + 1), (x + w - 2, y0 + 1)], fill=c("mist"))
            x0 += w
    return img


def wall_side(seed: int) -> Image.Image:
    """Bok kamenné kostky – cihlový vzor."""
    img = Image.new("RGBA", (T, T), c("slate"))
    d = ImageDraw.Draw(img)
    for row in range(4):
        y = row * 4
        off = 0 if row % 2 == 0 else 4
        for x in range(-off, T, 8):
            d.rectangle([x + 1, y + 1, x + 7, y + 3], fill=c("dusk"))
            d.line([(x + 1, y + 1), (x + 6, y + 1)], fill=c("ash"))
    return img


def wall_top(seed: int) -> Image.Image:
    """Vršek zdi – hrubé kamenné desky se světlejší hranou (odlišný od boku)."""
    img = noise_tile("dusk", [("ash", 0.15), ("slate", 0.1)], seed)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, T - 1, T - 1], outline=c("mist"))
    d.line([(0, T - 1), (T - 1, T - 1)], fill=c("slate"))
    d.line([(T - 1, 0), (T - 1, T - 1)], fill=c("slate"))
    d.line([(4, 5), (10, 5)], fill=c("slate"))
    d.line([(7, 10), (12, 10)], fill=c("slate"))
    return img


def pillar_side(seed: int) -> Image.Image:
    """Bok sloupu – svislé kanelování."""
    img = Image.new("RGBA", (T, T), c("ash"))
    d = ImageDraw.Draw(img)
    for x in range(0, T, 4):
        d.line([(x, 0), (x, T - 1)], fill=c("dusk"))
        d.line([(x + 1, 0), (x + 1, T - 1)], fill=c("mist"))
    d.line([(0, 0), (T - 1, 0)], fill=c("slate"))
    return img


def bark(seed: int) -> Image.Image:
    img = Image.new("RGBA", (T, T), c("bark"))
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    for x in range(0, T, 4):                       # rýhy přerušené pokaždé jinde, aby se nerýsovala hrana dlaždice
        x += rnd.randrange(0, 2)
        gap = rnd.randrange(T)
        d.line([(x, 0), (x, T - 1)], fill=c("umber"))
        for k in range(3):
            d.point((x, (gap + k) % T), fill=c("bark"))
        d.line([(x + 2, (gap + 5) % T), (x + 2, min(T - 1, (gap + 5) % T + 5))], fill=c("umber"))
        d.point((x + 1, rnd.randrange(T)), fill=c("clay"))
    return img


def leaves(seed: int) -> Image.Image:
    img = noise_tile("moss", [("leaf", 0.32), ("forest", 0.18), ("lime", 0.05)], seed)
    rnd = random.Random(seed)
    for _ in range(6):
        x, y = rnd.randrange(T), rnd.randrange(T)
        img.putpixel((x, y), c("forest"))
    return img


def grass_side(seed: int) -> Image.Image:
    """Bok travnaté kostky: hlína s travnatým okrajem nahoře."""
    img = dirt(seed)
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, T - 1, 2], fill=c("leaf"))
    for x in range(T):
        h = rnd.choice([3, 3, 4, 5])
        d.line([(x, 3), (x, h)], fill=c("moss"))
    d.line([(0, 0), (T - 1, 0)], fill=c("lime"))
    return img


def water(seed: int, frame: int = 0) -> Image.Image:
    img = noise_tile("ocean", [("sky", 0.1), ("abyss", 0.08)], seed)
    d = ImageDraw.Draw(img)
    for y in (3, 9, 14):
        x = (y * 3 + frame * 2) % T
        d.line([(x, y), (x + 3, y)], fill=c("cyan"))
    return img


def planks(seed: int) -> Image.Image:
    img = Image.new("RGBA", (T, T), c("bark"))
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img)
    for i in range(4):
        y = i * 4
        d.line([(0, y), (T - 1, y)], fill=c("umber"))
        d.line([(0, y + 1), (T - 1, y + 1)], fill=c("rust"))
        nx = rnd.randrange(2, T - 2)
        d.point((nx, y + 2), fill=c("umber"))
        cut = rnd.randrange(4, T - 4)
        d.line([(cut, y), (cut, y + 3)], fill=c("umber"))
    return img


def roof(seed: int) -> Image.Image:
    img = Image.new("RGBA", (T, T), c("wine"))
    d = ImageDraw.Draw(img)
    for i in range(4):
        y = i * 4
        off = 0 if i % 2 == 0 else 2
        for x in range(-off, T, 4):
            d.rectangle([x, y, x + 3, y + 3], outline=c("umber"), fill=c("red" if (x // 4 + i) % 3 else "wine"))
    return img


def code_stone(seed: int) -> Image.Image:
    """Kámen s vyrytými „znaky kódu“ (kompilační obelisky, dungeony)."""
    img = stone_floor(seed)
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    for y in (3, 6, 11):
        x = rnd.randrange(1, 5)
        w = rnd.randrange(4, 9)
        d.line([(x, y), (x + w, y)], fill=c("cyan"))
    return img


TILES = {
    # jméno: (funkce, seed)
    "grass_a": (grass, 1), "grass_b": (grass, 2), "grass_flowers": (flowers, 3),
    "grass_side": (grass_side, 4), "dirt": (dirt, 5), "sand": (sand, 6),
    "stone_floor": (stone_floor, 7), "cobble": (cobble, 8), "wall_side": (wall_side, 9),
    "water_0": (lambda s: water(s, 0), 10), "water_1": (lambda s: water(s, 1), 10),
    "planks": (planks, 11), "roof": (roof, 12), "code_stone": (code_stone, 13),
    "wall_top": (wall_top, 14), "pillar_side": (pillar_side, 15), "bark": (bark, 16), "leaves": (leaves, 17),
}


def shadow_blob() -> Image.Image:
    """Kulatý stín pod postavami (pixelový, 2 odstíny)."""
    img = blank(16, 8)
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, 15, 7], fill=(13, 11, 20, 110))
    d.ellipse([3, 2, 12, 5], fill=(13, 11, 20, 160))
    return img


def noise_texture() -> Image.Image:
    """Šedá šumová textura 32×32 pro jemnou zrnitost low-poly terénu (násobí barvu vrcholů)."""
    rnd = random.Random(3)
    img = Image.new("L", (32, 32))
    for y in range(32):
        for x in range(32):
            img.putpixel((x, y), int(255 * (0.5 + 0.5 * rnd.choice([0.0, 0.0, 0.15, -0.15, 0.3, -0.25]))))
    return img


def build_all() -> list[str]:
    names = list(TILES)
    cols = 4
    rows = (len(names) + cols - 1) // cols
    atlas = blank(cols * T, rows * T)
    meta = {"tile_size": T, "columns": cols, "tiles": {}}
    for i, name in enumerate(names):
        fn, seed = TILES[name]
        tile = fn(seed)
        x, y = (i % cols) * T, (i // cols) * T
        atlas.alpha_composite(tile, (x, y))
        tile.save(out(f"textures/tiles/{name}.png"))
        meta["tiles"][name] = [i % cols, i // cols]
    atlas.save(out("textures/tiles_atlas.png"))
    out("textures/tiles_atlas.json").write_text(json.dumps(meta, indent=2), encoding="utf-8", newline="\n")
    shadow_blob().save(out("textures/shadow.png"))
    noise_texture().save(out("textures/noise.png"))
    save_palette_png(out("palette.png"))
    return ["textures/tiles_atlas.png", "textures/shadow.png", "textures/noise.png", "palette.png"] + [f"textures/tiles/{n}.png" for n in names]


if __name__ == "__main__":
    for p in build_all():
        print(p)

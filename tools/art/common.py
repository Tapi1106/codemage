"""Sdílené pomocné funkce pro generování pixel-art assetů."""
from __future__ import annotations

import pathlib
import random
from typing import Iterable

from PIL import Image

from palette import RGBA, TRANSPARENT, c

ROOT = pathlib.Path(__file__).resolve().parents[2]
GAME = ROOT / "game"
ASSETS = GAME / "assets"


def out(rel: str) -> pathlib.Path:
    """Cesta do game/assets (adresáře se vytvoří)."""
    p = ASSETS / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def blank(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def from_ascii(rows: Iterable[str], legend: dict[str, str]) -> Image.Image:
    """Sprite z ASCII mapy. Znak '.' nebo ' ' = průhledný, jinak legend[znak] = jméno barvy."""
    rows = list(rows)
    w = max(len(r) for r in rows)
    img = blank(w, len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in ". ":
                continue
            img.putpixel((x, y), c(legend[ch]))
    return img


def outline(img: Image.Image, color: str = "black", diagonal: bool = False) -> Image.Image:
    """Obrys kolem neprůhledných pixelů (dovnitř průhledných okrajů)."""
    w, h = img.size
    src = img.load()
    res = img.copy()
    dst = res.load()
    offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if diagonal:
        offsets += [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    col = c(color)
    for y in range(h):
        for x in range(w):
            if src[x, y][3] != 0:
                continue
            for dx, dy in offsets:
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] != 0 and src[nx, ny] != col:
                    dst[x, y] = col
                    break
    return res


def paste(dst: Image.Image, src: Image.Image, x: int, y: int) -> None:
    dst.alpha_composite(src, (x, y))


def shift(img: Image.Image, dx: int, dy: int) -> Image.Image:
    res = blank(*img.size)
    res.paste(img, (dx, dy), img)
    return res


def recolor(img: Image.Image, mapping: dict[str, str]) -> Image.Image:
    """Přebarví podle jmen barev palety (např. plášť modrý → červený)."""
    m = {RGBA[a]: RGBA[b] for a, b in mapping.items()}
    res = img.copy()
    px = res.load()
    for y in range(res.height):
        for x in range(res.width):
            p = px[x, y]
            if p in m:
                px[x, y] = m[p]
    return res


def flash(img: Image.Image, color: str = "white") -> Image.Image:
    """Všechny neprůhledné pixely jednou barvou (zásah)."""
    res = img.copy()
    px = res.load()
    col = c(color)
    for y in range(res.height):
        for x in range(res.width):
            if px[x, y][3]:
                px[x, y] = col
    return res


def sheet(frames: list[list[Image.Image]]) -> Image.Image:
    """Sprite sheet: řádky = animace/směry, sloupce = snímky. Všechny snímky stejně velké."""
    fw, fh = frames[0][0].size
    cols = max(len(r) for r in frames)
    img = blank(fw * cols, fh * len(frames))
    for row, fr in enumerate(frames):
        for col, f in enumerate(fr):
            img.alpha_composite(f, (col * fw, row * fh))
    return img


def dither_noise(w: int, h: int, colors: list[str], seed: int, weights: list[float] | None = None) -> Image.Image:
    """Náhodný „šum“ z barev palety – základ procedurálních textur."""
    rnd = random.Random(seed)
    img = Image.new("RGBA", (w, h))
    px = img.load()
    cols = [c(n) for n in colors]
    for y in range(h):
        for x in range(w):
            px[x, y] = rnd.choices(cols, weights=weights)[0]
    return img


def upscale(img: Image.Image, k: int) -> Image.Image:
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


class ScaledDraw:
    """ImageDraw se zvětšením souřadnic (návrh v nízkém rozlišení → výstup ve vyšším, stejná hustota pixelů
    pro všechny postavy). Pixel návrhu = blok k×k (k může být neceločíselné, okraje se zaokrouhlí)."""

    def __init__(self, img: Image.Image, k: float) -> None:
        from PIL import ImageDraw
        self.img = img
        self.k = k
        self.d = ImageDraw.Draw(img)

    def s(self, v: float) -> int:
        return int(round(v * self.k))

    def rectangle(self, box, fill=None, outline=None) -> None:
        x0, y0, x1, y1 = box
        self.d.rectangle([self.s(x0), self.s(y0), self.s(x1 + 1) - 1, self.s(y1 + 1) - 1], fill=fill, outline=outline)

    def ellipse(self, box, fill=None, outline=None) -> None:
        x0, y0, x1, y1 = box
        self.d.ellipse([self.s(x0), self.s(y0), self.s(x1 + 1) - 1, self.s(y1 + 1) - 1], fill=fill, outline=outline)

    def polygon(self, pts, fill=None, outline=None) -> None:
        self.d.polygon([((x + 0.5) * self.k - 0.5, (y + 0.5) * self.k - 0.5) for x, y in pts], fill=fill, outline=outline)

    def line(self, pts, fill=None, width: int = 1) -> None:
        self.d.line([(self.s(x + 0.5), self.s(y + 0.5)) for x, y in pts], fill=fill, width=max(1, int(round(width * self.k))))

    def arc(self, box, start, end, fill=None) -> None:
        x0, y0, x1, y1 = box
        self.d.arc([self.s(x0), self.s(y0), self.s(x1 + 1) - 1, self.s(y1 + 1) - 1], start, end, fill=fill, width=max(1, int(self.k)))

    def point(self, xy, fill=None) -> None:
        x, y = xy
        self.d.rectangle([self.s(x), self.s(y), self.s(x + 1) - 1, self.s(y + 1) - 1], fill=fill)


def auto_shade(img: Image.Image, ramps: dict[str, tuple[str, str]]) -> Image.Image:
    """Třítónové stínování: pixely barvy X na levém/horním okraji tvaru dostanou světlejší tón,
    na pravém/dolním okraji (2 px) tmavší. ramps = {barva: (světlá, tmavá)} – jména z palety."""
    from palette import RGBA
    src = img.load()
    res = img.copy()
    dst = res.load()
    w, h = img.size
    table = {RGBA[k]: (RGBA[v[0]], RGBA[v[1]]) for k, v in ramps.items()}
    for y in range(h):
        for x in range(w):
            p = src[x, y]
            if p not in table:
                continue
            light, dark = table[p]
            def other(dx, dy):
                nx, ny = x + dx, y + dy
                return not (0 <= nx < w and 0 <= ny < h) or src[nx, ny] != p
            if other(1, 0) or other(2, 0) or other(0, 1):
                dst[x, y] = dark
            elif other(-1, 0) or other(0, -1):
                dst[x, y] = light
    return res

"""Efekty kouzel: projektily (8×8, 4 snímky) podle elementu, jiskry pro částice, štít, aura hackování."""
from __future__ import annotations

import json
import math

from PIL import Image, ImageDraw

from common import blank, out, sheet
from palette import ELEMENT_COLORS, c

# element: (jádro, střed, okraj)
ELEMENTS = {
    "neutral": ("white", "mist", "ash"),
    "fire": ("yellow", "amber", "orange"),
    "water": ("ice", "cyan", "sky"),
    "lightning": ("white", "yellow", "amber"),
    "earth": ("tan", "rust", "bark"),
    "heal": ("glow", "lime", "leaf"),
    "hack": ("pink", "orchid", "violet"),
}
ELEMENT_ORDER = ["neutral", "fire", "water", "lightning", "earth", "heal", "hack"]   # = enum Element


def orb(element: str, frame: int) -> Image.Image:
    core, mid, rim = ELEMENTS[element]
    img = blank(8, 8)
    d = ImageDraw.Draw(img)
    r = 3 if frame % 2 == 0 else 2
    d.ellipse([4 - r - 0, 4 - r, 3 + r, 3 + r], fill=c(rim))
    d.ellipse([3 - (r - 2), 3 - (r - 2), 4 + (r - 2), 4 + (r - 2)], fill=c(mid))
    d.rectangle([3, 3, 4, 4], fill=c(core))
    # rotující jiskra
    a = frame / 4 * math.tau
    x, y = int(round(3.5 + math.cos(a) * 3.4)), int(round(3.5 + math.sin(a) * 3.4))
    img.putpixel((min(7, max(0, x)), min(7, max(0, y))), c(core))
    return img


def bolt(frame: int) -> Image.Image:
    """Blesk – klikatá čára."""
    img = blank(8, 8)
    d = ImageDraw.Draw(img)
    pts = [(1, 0), (5, 2 + frame % 2), (2, 4), (6, 7)]
    d.line(pts, fill=c("yellow"), width=1)
    img.putpixel((3, 3), c("white"))
    return img


def spark(color: str) -> Image.Image:
    img = blank(4, 4)
    img.putpixel((1, 1), c(color))
    img.putpixel((2, 1), c(color))
    img.putpixel((1, 2), c(color))
    img.putpixel((2, 2), c("white"))
    return img


def ring(color: str, radius: int, size: int = 32) -> Image.Image:
    img = blank(size, size)
    d = ImageDraw.Draw(img)
    cx = size // 2
    d.ellipse([cx - radius, cx - radius, cx + radius - 1, cx + radius - 1], outline=c(color))
    return img


def flame(frame: int) -> Image.Image:
    """Plamen pochodně 8×12, 4 snímky."""
    img = blank(8, 12)
    d = ImageDraw.Draw(img)
    sway = [0, 1, 0, -1][frame]
    d.polygon([(1, 11), (6, 11), (5 + sway, 4), (3 + sway, 0), (2 + sway, 5)], fill=c("orange"))
    d.polygon([(2, 11), (5, 11), (4 + sway, 6), (3 + sway, 3)], fill=c("amber"))
    d.rectangle([3, 8, 4, 11], fill=c("yellow"))
    img.putpixel((3, 10), c("white"))
    return img


def build_all() -> list[str]:
    rows = []
    for el in ELEMENT_ORDER:
        rows.append([bolt(f) if el == "lightning" else orb(el, f) for f in range(4)])
    sheet(rows).save(out("sprites/effects/projectiles.png"))
    out("sprites/effects/projectiles.json").write_text(json.dumps({"frame_size": [8, 8], "elements": ELEMENT_ORDER, "frames": 4}), encoding="utf-8", newline="\n")
    sparks = sheet([[spark(ELEMENTS[el][1]) for el in ELEMENT_ORDER]])
    sparks.save(out("sprites/effects/sparks.png"))
    shield = sheet([[ring("cyan", r) for r in (10, 11, 12, 11)]])
    shield.save(out("sprites/effects/shield.png"))
    hack = sheet([[ring("orchid", r) for r in (8, 10, 12, 14)]])
    hack.save(out("sprites/effects/hack_aura.png"))
    sheet([[flame(f) for f in range(4)]]).save(out("sprites/effects/flame.png"))
    for el in ELEMENT_ORDER:
        spark(ELEMENTS[el][1]).save(out(f"sprites/effects/spark_{el}.png"))
    return ["sprites/effects/flame.png"] + [f"sprites/effects/spark_{el}.png" for el in ELEMENT_ORDER] + ["sprites/effects/projectiles.png", "sprites/effects/sparks.png", "sprites/effects/shield.png",
            "sprites/effects/hack_aura.png"]


if __name__ == "__main__":
    for p in build_all():
        print(p)

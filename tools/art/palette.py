"""Pevná 40barevná paleta CodeMage pro sprity, efekty a UI (3D svět má plynulé toon stínování – D-021)."""
from __future__ import annotations

from PIL import Image

# (jméno, hex) – pořadí určuje index v palette.png
COLORS: list[tuple[str, str]] = [
    # neutrální (tmavá noc → měsíční bílá)
    ("black", "#0d0b14"), ("night", "#1f1a2e"), ("slate", "#3a3352"), ("dusk", "#5d5778"),
    ("ash", "#8a86a3"), ("mist", "#c2c0d6"), ("white", "#f4f1ea"),
    # kůže / hlína
    ("umber", "#3d2321"), ("clay", "#6b3a2e"), ("rust", "#a8603f"), ("tan", "#d99a6c"), ("peach", "#f2cf9e"),
    # oheň
    ("wine", "#7a1f2b"), ("red", "#c2353f"), ("orange", "#f06e3c"), ("amber", "#f7a33b"), ("yellow", "#ffd15c"),
    # příroda
    ("forest", "#1d3b2a"), ("moss", "#2f6b3a"), ("leaf", "#5aa346"), ("lime", "#9bd45c"), ("glow", "#d8f08a"),
    # voda / obloha
    ("abyss", "#142240"), ("ocean", "#1f4f8c"), ("sky", "#3a8fd6"), ("cyan", "#6fd0f0"), ("ice", "#c5f2ff"),
    # magie
    ("plum", "#3b1f4f"), ("violet", "#6e3a8f"), ("orchid", "#a95bd1"), ("pink", "#e590e6"),
    # dřevo
    ("bark", "#57412f"),
    # teplé tóny (styl „zlaté hodiny“, D-021)
    ("navy", "#232a5c"), ("denim", "#3b4f9e"), ("teal", "#2f8f8a"), ("mint", "#8fe0c8"),
    ("brick", "#b8462e"), ("salmon", "#f28c6b"), ("gold", "#e8b23a"), ("cream", "#fff0c8"),
]

assert len(COLORS) == 40, len(COLORS)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


RGB: dict[str, tuple[int, int, int]] = {name: hex_to_rgb(h) for name, h in COLORS}
RGBA: dict[str, tuple[int, int, int, int]] = {name: (*rgb, 255) for name, rgb in RGB.items()}
TRANSPARENT = (0, 0, 0, 0)

# barvy úrovní předmětů (PLAN 5.5.2)
TIER_COLORS = {
    "common": "ash", "uncommon": "leaf", "rare": "sky", "epic": "orchid", "legendary": "amber", "mythic": "red",
}
# barvy elementů (PLAN 3.7)
ELEMENT_COLORS = {
    "neutral": "mist", "fire": "orange", "water": "sky", "lightning": "yellow", "earth": "bark",
    "heal": "lime", "hack": "orchid",
}


def c(name: str) -> tuple[int, int, int, int]:
    """Barva z palety podle jména (RGBA)."""
    return RGBA[name]


def nearest(rgb: tuple[int, ...]) -> tuple[int, int, int, int]:
    """Nejbližší barva palety – kvantizace procedurálních textur."""
    r, g, b = rgb[:3]
    best = min(RGB.values(), key=lambda p: (p[0] - r) ** 2 + (p[1] - g) ** 2 + (p[2] - b) ** 2)
    return (*best, 255)


def save_palette_png(path) -> None:
    img = Image.new("RGBA", (len(COLORS), 1))
    for i, (_, h) in enumerate(COLORS):
        img.putpixel((i, 0), (*hex_to_rgb(h), 255))
    img.save(path)


def check_image(img: Image.Image) -> list[tuple[int, int, int, int]]:
    """Vrátí barvy, které nejsou v paletě (průhledné pixely se ignorují)."""
    allowed = set(RGBA.values())
    bad = set()
    for px in img.convert("RGBA").getdata():
        if px[3] == 0:
            continue
        if (px[0], px[1], px[2], 255) not in allowed:
            bad.add(px)
    return sorted(bad)

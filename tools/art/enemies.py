"""Nepřátelé Regionu 1 (32×32) a boss Strážce Typů (64×64).

Nepřátelé jsou souměrní, proto mají jen jeden směr; animace: idle, move, attack, hit, death.
"""
from __future__ import annotations

import json
import math
from functools import partial

from PIL import Image, ImageDraw

from common import ScaledDraw, blank, flash, outline, out, recolor, sheet
from palette import c

ANIMS = {
    "idle": (2, 3.0, True),
    "move": (4, 8.0, True),
    "attack": (3, 10.0, False),
    "hit": (2, 10.0, False),
    "death": (4, 8.0, False),
}


# ---------------------------------------------------------------- Glitch Slime
def slime(squash: float = 0.0, look: str = "lime", eyes: bool = True, mouth: bool = False, size: int = 48) -> Image.Image:
    """Sliz s „poškozenými“ pixely (glitch). squash > 0 = rozpláclý, < 0 = protažený."""
    k = size / 32
    img = blank(size, size)
    d = ImageDraw.Draw(img)
    w = int((20 + 6 * squash) * k)
    h = int((15 - 5 * squash) * k)
    cx, bottom = size // 2, int(29 * k)
    top = bottom - h
    body = {"lime": ("lime", "leaf", "glow", "moss"), "cyan": ("cyan", "sky", "ice", "ocean"),
            "orchid": ("orchid", "violet", "pink", "plum")}[look]
    main, shade, light, dark = body
    d.ellipse([cx - w // 2, top, cx + w // 2, bottom + h // 3], fill=c(main))
    d.ellipse([cx - w // 2 + int(3 * k), top + h // 2, cx + w // 2, bottom + h // 3], fill=c(shade))
    # oříznout spodek (leží na zemi)
    d.rectangle([0, bottom + 1, size, size], fill=(0, 0, 0, 0))
    d.line([(cx - w // 2 + 2, bottom), (cx + w // 2 - 2, bottom)], fill=c(dark))
    d.rectangle([cx - w // 4, top + int(2 * k), cx - w // 4 + int(2 * k), top + int(3 * k)], fill=c(light))
    # glitch pixely
    for gx, gy in [(-6, 4), (5, 7), (-2, 9), (7, 3)]:
        x, y = cx + int(gx * k), top + int(gy * k * (h / (15 * k)))
        if top < y < bottom:
            img.putpixel((x, y), c("pink" if look == "lime" else "yellow"))
    if eyes:
        ey = top + max(3, h // 3)
        for ex in (-4, 3):
            d.rectangle([cx + int(ex * k), ey, cx + int(ex * k) + int(1 * k), ey + int(2 * k)], fill=c("black"))
            img.putpixel((cx + int(ex * k), ey), c("white"))
    if mouth and eyes:
        my = top + max(5, h // 2 + 2)
        d.rectangle([cx - int(3 * k), my, cx + int(2 * k), my + int(2 * k)], fill=c("black"))
        d.line([(cx - int(2 * k), my), (cx + int(1 * k), my)], fill=c("white"))
    return outline(img, "black")


def slime_frames(look: str, body_only: bool = False) -> list[list[Image.Image]]:
    draw = partial(slime, eyes=not body_only)
    idle = [draw(0.0, look), draw(0.15, look)]
    move = [draw(-0.2, look), draw(0.0, look), draw(0.3, look), draw(0.1, look)]
    attack = [draw(0.4, look), draw(-0.4, look, mouth=True), draw(0.0, look, mouth=True)]
    base = draw(0.0, look)
    hit = [flash(base), recolor(base, {"lime": "red", "leaf": "wine", "cyan": "red", "sky": "wine", "orchid": "red", "violet": "wine"})]
    death = [slime(0.6, look, eyes=False), slime(1.0, look, eyes=False), slime(1.4, look, eyes=False), _pixels_burst(look)]
    return [idle, move, attack, hit, death]


def _pixels_burst(look: str, size: int = 48) -> Image.Image:
    img = blank(size, size)
    k = size / 32
    col = {"lime": "lime", "cyan": "cyan", "orchid": "orchid"}[look]
    for i in range(12):
        a = i / 12 * math.tau
        r = 6 + (i % 3) * 3
        x, y = int((16 + math.cos(a) * r) * k), int((24 + math.sin(a) * r * 0.5) * k)
        for dx in range(int(k)):
            for dy in range(int(k)):
                img.putpixel((min(size - 1, x + dx), min(size - 1, y + dy)), c(col if i % 2 else "white"))
    return img


# ---------------------------------------------------------------- Bug (brouk)
def bug(step: int = 0, open_jaw: bool = False) -> Image.Image:
    img = blank(48, 48)
    d = ScaledDraw(img, 1.5)
    # nohy
    for i, lx in enumerate((10, 14, 18)):
        off = (step + i) % 2
        d.line([(lx, 22), (lx - 3, 26 + off)], fill=c("black"))
        d.line([(32 - lx, 22), (32 - lx + 3, 26 + (1 - off))], fill=c("black"))
    # krovky
    d.ellipse([8, 13, 24, 27], fill=c("wine"))
    d.ellipse([16, 14, 24, 27], fill=c("red"))
    d.line([(16, 14), (16, 27)], fill=c("black"))
    for x, y in [(11, 17), (20, 19), (12, 23), (19, 24)]:
        d.rectangle([x, y, x + 1, y + 1], fill=c("black"))
    # hlava s kusadly
    d.ellipse([11, 9, 21, 16], fill=c("night"))
    d.point((13, 12), fill=c("yellow"))
    d.point((18, 12), fill=c("yellow"))
    jaw = 2 if open_jaw else 0
    d.line([(12, 9), (10 - jaw, 6)], fill=c("ash"))
    d.line([(19, 9), (21 + jaw, 6)], fill=c("ash"))
    # tykadla
    d.line([(14, 9), (12, 3)], fill=c("black"))
    d.line([(17, 9), (19, 3)], fill=c("black"))
    return outline(img, "black")


def bug_frames() -> list[list[Image.Image]]:
    base = bug()
    idle = [bug(0), bug(1)]
    move = [bug(0), bug(1), bug(0), bug(1)]
    attack = [bug(0, True), bug(1, True), bug(0)]
    hit = [flash(base), recolor(base, {"wine": "orange", "red": "amber"})]
    death = []
    for k, ang in enumerate((30, 90, 150)):
        f = base.rotate(ang, resample=Image.NEAREST)
        death.append(f)
    death.append(_pixels_burst("orchid"))
    return [idle, move, attack, hit, death]


# ---------------------------------------------------------------- boss: Strážce Typů
def type_guardian(phase: int = 0, raise_arms: int = 0, glow: bool = False) -> Image.Image:
    """64×64 kamenný strážce se dvěma tvářemi: vlevo „int“ (hranatá), vpravo „double“ (kulatá)."""
    img = blank(96, 96)
    d = ScaledDraw(img, 1.5)
    stone, shade, light = "ash", "dusk", "mist"
    # nohy
    d.rectangle([20, 52, 27, 61], fill=c(shade))
    d.rectangle([36, 52, 43, 61], fill=c(shade))
    # tělo
    d.rectangle([14, 26, 49, 54], fill=c(stone))
    d.rectangle([36, 26, 49, 54], fill=c(shade))
    d.rectangle([14, 26, 17, 54], fill=c(light))
    # runa na hrudi (svítí podle fáze)
    rune = ["cyan", "amber", "red"][min(phase, 2)]
    d.rectangle([28, 34, 35, 45], fill=c("night"))
    d.rectangle([30, 36, 33, 43], fill=c(rune if glow or phase else "ocean"))
    # ruce
    ay = 30 - raise_arms * 8
    d.rectangle([6, ay, 13, ay + 18], fill=c(stone))
    d.rectangle([50, ay, 57, ay + 18], fill=c(shade))
    d.rectangle([5, ay + 16, 14, ay + 22], fill=c(light))
    d.rectangle([49, ay + 16, 58, ay + 22], fill=c(stone))
    # hlava: dvě tváře
    d.rectangle([15, 8, 31, 25], fill=c(stone))                     # int – hranatá
    d.ellipse([32, 8, 48, 25], fill=c(shade))                       # double – kulatá
    d.rectangle([19, 14, 21, 16], fill=c("cyan"))
    d.rectangle([25, 14, 27, 16], fill=c("cyan"))
    d.rectangle([19, 20, 27, 21], fill=c("night"))
    d.ellipse([36, 13, 39, 16], fill=c("amber"))
    d.ellipse([42, 13, 45, 16], fill=c("amber"))
    d.arc([37, 17, 45, 23], 20, 160, fill=c("night"))
    # nápisy „int“ / „dbl“ jako pixelové značky na čele
    for x in (17, 19, 21):
        d.point((x, 10), fill=c("cyan"))
    for x in (38, 40, 42):
        d.point((x, 10), fill=c("amber"))
    if glow:
        for x, y in [(10, 6), (54, 6), (31, 2), (4, 40), (60, 40)]:
            d.rectangle([x, y, x + 1, y + 1], fill=c("yellow"))
    return outline(img, "black")


def guardian_frames() -> list[list[Image.Image]]:
    base = type_guardian()
    idle = [type_guardian(), type_guardian(glow=True)]
    move = [type_guardian(), type_guardian(raise_arms=0), type_guardian(glow=True), type_guardian()]
    attack = [type_guardian(raise_arms=1), type_guardian(raise_arms=2, glow=True), type_guardian(raise_arms=1, phase=1)]
    hit = [flash(base), recolor(base, {"ash": "red", "dusk": "wine"})]
    death = []
    for k in range(3):
        f = blank(96, 96)
        squash = base.resize((96, 96 - 24 * (k + 1)), Image.NEAREST)
        f.alpha_composite(squash, (0, 24 * (k + 1)))
        death.append(f)
    rubble = blank(96, 96)
    dr = ScaledDraw(rubble, 1.5)
    for x, y, s in [(14, 54, 6), (26, 56, 8), (40, 54, 7), (50, 57, 4), (20, 58, 5)]:
        dr.rectangle([x, y, x + s, y + s // 2 + 2], fill=c("ash"))
        dr.line([(x, y), (x + s, y)], fill=c("mist"))
    death.append(outline(rubble, "black"))
    return [idle, move, attack, hit, death]


# ---------------------------------------------------------------- vlk (z boku, 48×48)
def wolf(step: int = 0, bite: bool = False, crouch: int = 0, two_heads: bool = False) -> Image.Image:
    img = blank(64, 64)
    d = ScaledDraw(img, 4 / 3)
    fur, shade, light = "dusk", "slate", "ash"
    y = 26 + crouch
    # nohy (střídání kroků)
    for i, lx in enumerate((12, 17, 29, 34)):
        off = (2 if (i + step) % 2 else -1) if step >= 0 else 0
        d.rectangle([lx + off, y + 8, lx + off + 2, 42], fill=c(shade if i % 2 else fur))
        d.rectangle([lx + off, 41, lx + off + 3, 42], fill=c("night"))
    # tělo
    d.ellipse([9, y - 2, 38, y + 12], fill=c(fur))
    d.ellipse([12, y + 4, 36, y + 12], fill=c(light))
    d.polygon([(9, y + 2), (2, y - 4 + (step % 2)), (4, y + 6)], fill=c(fur))           # ocas
    if two_heads:
        # Zadní hlava je výš a má jantarové oko, aby oba profily zůstaly zřetelné.
        d.polygon([(23, y - 3), (25, y - 13), (31, y - 17), (39, y - 15),
                   (43, y - 10), (37, y - 7), (32, y + 2)], fill=c(shade))
        d.polygon([(26, y - 12), (26, y - 21), (31, y - 16)], fill=c(fur))
        d.polygon([(34, y - 16), (35, y - 22), (38, y - 16)], fill=c(shade))
        d.polygon([(37, y - 12), (44, y - 11 + int(bite)), (38, y - 8)], fill=c(light))
        d.rectangle([34, y - 13, 35, y - 12], fill=c("amber"))
        if bite:
            d.point((41, y - 10), fill=c("white"))
    # hlava
    hx = 36
    d.polygon([(hx - 4, y - 6), (hx + 6, y - 8), (hx + 10, y + 1), (hx + 2, y + 6), (hx - 4, y + 4)], fill=c(fur))
    d.polygon([(hx + 6, y - 2), (hx + 12, y + 1 + (2 if bite else 0)), (hx + 6, y + 4)], fill=c(light))  # tlama
    d.polygon([(hx - 2, y - 6), (hx, y - 13), (hx + 3, y - 7)], fill=c(fur))           # ucho
    d.polygon([(hx + 2, y - 7), (hx + 5, y - 12), (hx + 6, y - 8)], fill=c(shade))
    d.point((hx + 4, y - 4), fill=c("yellow"))
    d.point((hx + 5, y - 4), fill=c("yellow"))
    if bite:
        d.point((hx + 9, y + 2), fill=c("white"))
        d.point((hx + 7, y + 3), fill=c("white"))
    return outline(img, "black")


def wolf_frames(two_heads: bool = False) -> list[list[Image.Image]]:
    draw = partial(wolf, two_heads=two_heads)
    base = draw()
    idle = [draw(-1), draw(-1, crouch=1)]
    move = [draw(0), draw(1), draw(0, crouch=1), draw(1, crouch=1)]
    attack = [draw(-1, crouch=2), draw(0, bite=True, crouch=-2), draw(-1, bite=True)]
    hit = [flash(base), recolor(base, {"dusk": "red", "slate": "wine"})]
    death = []
    for k in range(3):
        f = blank(64, 64)
        r = base.rotate(-30 * (k + 1), resample=Image.NEAREST, center=(32, 53))
        f.alpha_composite(r, (0, 2 * k))
        death.append(f)
    death.append(_pixels_burst("orchid", 64))
    return [idle, move, attack, hit, death]


# ---------------------------------------------------------------- golem (mechem porostlý kámen)
def golem_frames() -> list[list[Image.Image]]:
    rows = guardian_frames()
    out_rows = []
    for row in rows:
        new = []
        for f in row:
            g = recolor(f, {"cyan": "lime", "amber": "lime", "ocean": "forest", "mist": "ash", "ash": "dusk", "dusk": "slate"})
            px = g.load()
            dm = ScaledDraw(g, 1.5)
            # mech na ramenou a hlavě
            for (x, y) in [(16, 8), (17, 8), (18, 8), (40, 9), (41, 9), (8, 30), (9, 30), (10, 30), (52, 30), (53, 30),
                           (20, 26), (21, 26), (44, 26), (45, 26), (46, 26)]:
                if px[int(x * 1.5), int(y * 1.5)][3]:
                    dm.point((x, y), fill=c("leaf"))
            new.append(g)
        out_rows.append(new)
    return out_rows


GUARDIAN_VARIANTS = {
    "avalanche_golem": ({"ash": "cyan", "dusk": "ocean", "mist": "ice", "amber": "white"}, "ice"),
    "archivist": ({"ash": "bark", "dusk": "umber", "mist": "tan", "cyan": "cream", "amber": "gold"}, "paper"),
    "dangling_shadow": ({"ash": "violet", "dusk": "plum", "mist": "orchid", "cyan": "pink", "amber": "cyan"}, "chain"),
    "inheritance_knight": ({"ash": "denim", "dusk": "navy", "mist": "mist", "cyan": "white", "amber": "gold"}, "shield"),
    "generic_mage": ({"ash": "orchid", "dusk": "violet", "mist": "pink", "cyan": "ice", "amber": "mint"}, "rune"),
}


def guardian_variant(name: str) -> list[list[Image.Image]]:
    colors, emblem = GUARDIAN_VARIANTS[name]
    rows = [[recolor(frame, colors) for frame in row] for row in guardian_frames()]
    for row in rows[:3]:
        for frame in row:
            draw = ScaledDraw(frame, 1.5)
            if emblem == "ice":
                for x, height in ((18, 0), (24, 3), (43, 1)):
                    draw.polygon([(x - 4, 11), (x, height), (x + 5, 11)], fill=c("ice"))
                    draw.line([(x, height), (x + 2, 10)], fill=c("sky"))
            elif emblem == "paper":
                draw.rectangle([23, 33, 42, 48], fill=c("cream"))
                for y in (36, 40, 44):
                    draw.line([(26, y), (39, y)], fill=c("bark"))
            elif emblem == "chain":
                for i in range(5):
                    x, y = 23 + i * 4, 46 - i * 3
                    draw.rectangle([x, y, x + 4, y + 3], fill=c("cyan" if i != 2 else "night"))
            elif emblem == "shield":
                draw.polygon([(22, 32), (43, 32), (43, 45), (33, 52), (22, 45)], fill=c("gold"))
                draw.polygon([(25, 35), (40, 35), (40, 43), (33, 48), (25, 43)], fill=c("navy"))
                draw.line([(33, 38), (33, 45)], fill=c("white"))
            else:
                draw.polygon([(33, 29), (43, 40), (33, 51), (23, 40)], fill=c("plum"))
                draw.line([(33, 32), (40, 40), (33, 48), (26, 40), (33, 32)], fill=c("mint"))
                draw.rectangle([31, 38, 35, 42], fill=c("ice"))
    return rows


def hydra_frames() -> list[list[Image.Image]]:
    rows = slime_frames("cyan", body_only=True)
    heads = [slime(-0.1, look, mouth=True, size=16) for look in ("orchid", "cyan", "lime")]
    for row in rows[:3]:
        for index, frame in enumerate(row):
            draw = ImageDraw.Draw(frame)
            for i, head in enumerate(heads):
                x = 3 + i * 13
                y = 4 + (4 if i != 1 else 0) + (index % 2)
                draw.polygon([(x + 5, y + 8), (x + 11, y + 8), (25 + i * 3, 31),
                              (18 + i * 3, 31)], fill=c("teal"))
                frame.alpha_composite(head, (x, y))
    return rows


def undefined_behavior_frames() -> list[list[Image.Image]]:
    rows = [[recolor(frame, {"wine": "plum", "red": "violet", "yellow": "cyan"}) for frame in row] for row in bug_frames()]
    for row in rows[:3]:
        for index, frame in enumerate(row):
            draw = ImageDraw.Draw(frame)
            for x, y, width in [(4, 18, 7), (30, 25, 10), (7, 34, 9), (23, 15, 6)]:
                draw.rectangle([x, y + index, x + width, y + index + 1], fill=c("pink" if index % 2 else "cyan"))
    return rows


def dummy(tilt: int = 0, hit: bool = False, fall: int = 0) -> Image.Image:
    """Cvičný panák: slaměná figurína na kůlu s terčem na hrudi (48×48)."""
    img = blank(48, 48)
    d = ScaledDraw(img, 1.0)
    base_y = 44
    if fall:
        # padá dozadu: zkrácená výška
        dy = fall * 6
    else:
        dy = 0
    # kůl
    d.rectangle([22, 30 + dy, 25, base_y], fill=c("bark"))
    d.rectangle([24, 30 + dy, 25, base_y], fill=c("umber"))
    d.rectangle([17, base_y - 1, 30, base_y], fill=c("umber"))
    x = 24 + tilt
    # trup ze slámy
    body = "cream" if hit else "gold"
    d.rectangle([x - 8, 14 + dy, x + 7, 32 + dy], fill=c(body))
    d.rectangle([x + 3, 14 + dy, x + 7, 32 + dy], fill=c("rust" if not hit else "tan"))
    for yy in range(16 + dy, 32 + dy, 4):
        d.line([(x - 8, yy), (x + 7, yy)], fill=c("clay"))
    # ruce (příčka)
    d.rectangle([x - 14, 18 + dy, x + 13, 21 + dy], fill=c("bark"))
    d.rectangle([x - 16, 17 + dy, x - 13, 22 + dy], fill=c(body))
    d.rectangle([x + 12, 17 + dy, x + 15, 22 + dy], fill=c(body))
    # terč
    d.ellipse([x - 5, 19 + dy, x + 4, 28 + dy], fill=c("white"))
    d.ellipse([x - 3, 21 + dy, x + 2, 26 + dy], fill=c("brick"))
    d.rectangle([x - 1, 23 + dy, x, 24 + dy], fill=c("white"))
    # hlava – pytel s provázkem
    d.ellipse([x - 6, 3 + dy, x + 5, 15 + dy], fill=c(body))
    d.rectangle([x - 4, 13 + dy, x + 3, 14 + dy], fill=c("clay"))
    d.rectangle([x - 3, 8 + dy, x - 2, 9 + dy], fill=c("black"))
    d.rectangle([x + 1, 8 + dy, x + 2, 9 + dy], fill=c("black"))
    return outline(img, "black")


def dummy_frames() -> list[list[Image.Image]]:
    return [
        [dummy(0), dummy(0)],
        [dummy(0), dummy(0), dummy(0), dummy(0)],
        [dummy(0), dummy(0), dummy(0)],
        [dummy(-3, True), dummy(2, True)],
        [dummy(-2, True), dummy(-4, False, 1), dummy(-5, False, 2), dummy(-6, False, 2)],
    ]


def _write(name: str, rows: list[list[Image.Image]], size: int) -> None:
    meta = {"frame_size": [size, size], "directions": ["down"], "animations": {}}
    for i, (anim, (count, fps, loop)) in enumerate(ANIMS.items()):
        meta["animations"][anim] = {"row": i, "frames": count, "fps": fps, "loop": loop}
    sheet(rows).save(out(f"sprites/enemies/{name}.png"))
    out(f"sprites/enemies/{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8", newline="\n")


def build_all() -> list[str]:
    _write("slime", slime_frames("lime"), 48)
    _write("slime_blue", slime_frames("cyan"), 48)
    _write("bug", bug_frames(), 48)
    _write("type_guardian", guardian_frames(), 96)
    _write("wolf", wolf_frames(), 64)
    _write("golem", golem_frames(), 96)
    _write("dummy", dummy_frames(), 48)
    _write("two_headed_wolf", wolf_frames(two_heads=True), 64)
    _write("hydra", hydra_frames(), 48)
    _write("undefined_behavior", undefined_behavior_frames(), 48)
    for name in GUARDIAN_VARIANTS:
        _write(name, guardian_variant(name), 96)
    names = ("slime", "slime_blue", "bug", "type_guardian", "wolf", "golem", "dummy",
             "two_headed_wolf", "hydra", "undefined_behavior", *GUARDIAN_VARIANTS)
    return [f"sprites/enemies/{name}.png" for name in names]


if __name__ == "__main__":
    for p in build_all():
        print(p)

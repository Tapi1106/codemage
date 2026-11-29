"""Parametrický generátor humanoidních postav 32×32 (hráč, NPC).

Postava se skládá z částí (nohy, róba, ruce, hlava, vlasy, klobouk, hůl), které se kreslí
podle směru (down / up / side) a pózy (pohupování, krok, sesílání). Animace vznikají
transformacemi těchto parametrů; vše jen v barvách palety + černý obrys.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, replace

from PIL import Image, ImageDraw

from common import blank, flash, outline, out, recolor, sheet
from palette import c

FRAME = 48
DIRECTIONS = ["down", "up", "side"]


@dataclass
class Look:
    robe: str = "ocean"
    robe_light: str = "sky"
    robe_shade: str = "abyss"
    trim: str = "amber"
    skin: str = "peach"
    skin_shade: str = "tan"
    hair: str = "bark"
    hat: str = "wizard"         # wizard | hood | none | cap
    hat_color: str = "violet"
    hat_shade: str = "plum"
    hat_band: str = "amber"
    staff: bool = True
    gem: str = "cyan"
    beard: str | None = None    # barva vousů (starší NPC)
    boots: str = "umber"


@dataclass
class Pose:
    bob: int = 0          # posun těla dolů (dýchání / krok)
    step: int = 0         # -1 levá noha vpřed, +1 pravá, 0 stoj
    cast: int = 0         # 0 = nic, 1 = nápřah, 2 = hůl vpředu, 3 = záblesk
    lean: int = 0         # vodorovný posun těla (zásah)


def _rect(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, color: str) -> None:
    d.rectangle([x0, y0, x1, y1], fill=c(color))


def _poly(d: ImageDraw.ImageDraw, pts: list[tuple[int, int]], color: str) -> None:
    d.polygon(pts, fill=c(color))


def _px(img: Image.Image, x: int, y: int, color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c(color))


def _draw_hat(img: Image.Image, d: ImageDraw.ImageDraw, look: Look, direction: str, top: int, cx: int) -> None:
    """Klobouk; top = horní řádek hlavy (48px postava)."""
    if look.hat == "none":
        return
    if look.hat == "hood":
        _poly(d, [(cx - 10, top + 10), (cx - 9, top - 1), (cx, top - 4), (cx + 9, top - 1), (cx + 10, top + 10)], look.hat_color)
        _rect(d, cx + 5, top, cx + 9, top + 9, look.hat_shade)
        return
    if look.hat == "cap":
        _rect(d, cx - 9, top - 3, cx + 8, top + 2, look.hat_color)
        _rect(d, cx + 3, top - 3, cx + 8, top + 2, look.hat_shade)
        if direction == "down":
            _rect(d, cx - 10, top + 2, cx + 9, top + 3, look.hat_shade)
        elif direction == "side":
            _rect(d, cx, top + 2, cx + 12, top + 3, look.hat_shade)
        return
    brim = top + 2
    if direction == "side":
        _rect(d, cx - 12, brim, cx + 11, brim + 2, look.hat_color)
        _rect(d, cx - 12, brim + 2, cx + 11, brim + 2, look.hat_shade)
        _poly(d, [(cx - 7, brim), (cx + 6, brim), (cx + 1, brim - 10), (cx - 6, brim - 14), (cx - 10, brim - 12), (cx - 6, brim - 9)], look.hat_color)
        _poly(d, [(cx + 1, brim), (cx + 6, brim), (cx + 1, brim - 10)], look.hat_shade)
        _rect(d, cx - 7, brim - 2, cx + 5, brim - 1, look.hat_band)
        return
    _rect(d, cx - 13, brim, cx + 12, brim + 2, look.hat_color)
    _rect(d, cx - 13, brim + 2, cx + 12, brim + 2, look.hat_shade)
    _poly(d, [(cx - 8, brim), (cx + 7, brim), (cx + 2, brim - 10), (cx + 7, brim - 15), (cx - 1, brim - 12)], look.hat_color)
    _poly(d, [(cx + 1, brim), (cx + 7, brim), (cx + 2, brim - 10)], look.hat_shade)
    _rect(d, cx - 8, brim - 2, cx + 6, brim - 1, look.hat_band)
    if direction == "down":
        for dx, dy in [(-3, -6), (-4, -5), (-2, -5), (-3, -4)]:
            _px(img, cx + dx, brim + dy, "yellow")


def _draw_staff(img: Image.Image, d: ImageDraw.ImageDraw, look: Look, x: int, hand_y: int, pose: Pose) -> None:
    if not look.staff:
        return
    lift = 5 if pose.cast >= 1 else 0
    top = hand_y - 24 - lift
    bottom = hand_y + 9 - lift
    _rect(d, x, top, x + 1, bottom, "bark")
    _rect(d, x, top + 3, x + 1, top + 4, "clay")
    gem = "white" if pose.cast >= 3 else look.gem
    _rect(d, x - 2, top - 4, x + 3, top - 1, gem)
    _rect(d, x - 1, top - 5, x + 2, top - 5, gem)
    _px(img, x - 1, top - 3, "white")
    if pose.cast >= 2:
        for dx, dy in [(-4, -3), (5, -3), (0, -8)]:
            _px(img, x + dx, top + dy, "ice")
    if pose.cast >= 3:
        for dx, dy in [(-6, -3), (7, -3), (0, -10), (-4, -8), (5, -8), (-6, 1), (7, 1)]:
            _px(img, x + dx, top + dy, "yellow")


def draw(look: Look, direction: str, pose: Pose) -> Image.Image:
    img = blank(FRAME, FRAME)
    d = ImageDraw.Draw(img)
    cx = 24 + pose.lean
    b = pose.bob
    feet = 45

    # --- nohy / boty
    if direction == "side":
        f = 3 * pose.step
        _rect(d, cx - 3 + f, feet - 2, cx + 2 + f, feet, look.boots)
        _rect(d, cx - 3 - f, feet - 2, cx + 1 - f, feet, "black")
    else:
        ly = feet - (2 if pose.step < 0 else 0)
        ry = feet - (2 if pose.step > 0 else 0)
        _rect(d, cx - 6, ly - 2, cx - 2, ly, look.boots)
        _rect(d, cx + 1, ry - 2, cx + 5, ry, look.boots)

    # --- róba (krátké „chibi“ tělo)
    sh = 27 + b
    hem = 42
    if direction == "side":
        _poly(d, [(cx - 5, sh), (cx + 4, sh), (cx + 7, hem), (cx - 7, hem)], look.robe)
        _poly(d, [(cx - 5, sh), (cx - 2, sh), (cx - 3, hem), (cx - 7, hem)], look.robe_shade)
        _rect(d, cx - 7, hem - 1, cx + 7, hem, look.trim)
        _rect(d, cx - 5, 33 + b, cx + 5, 34 + b, look.trim)
    else:
        _poly(d, [(cx - 7, sh), (cx + 6, sh), (cx + 10, hem), (cx - 11, hem)], look.robe)
        _poly(d, [(cx + 2, sh), (cx + 6, sh), (cx + 10, hem), (cx + 3, hem)], look.robe_shade)
        _poly(d, [(cx - 7, sh), (cx - 5, sh), (cx - 9, hem), (cx - 11, hem)], look.robe_light)
        _rect(d, cx - 11, hem - 1, cx + 10, hem, look.trim)
        _rect(d, cx - 7, 33 + b, cx + 6, 34 + b, look.trim)
        if direction == "down":
            _rect(d, cx - 1, sh + 1, cx, 32 + b, look.trim)
            _rect(d, cx - 2, 33 + b, cx + 1, 34 + b, "yellow")      # přezka

    # --- velká hlava
    ht = 11 + b
    if direction == "side":
        _rect(d, cx - 6, ht + 2, cx + 6, ht + 15, look.skin)
        _rect(d, cx - 6, ht + 2, cx - 2, ht + 13, look.hair)
        _rect(d, cx + 7, ht + 9, cx + 7, ht + 10, look.skin)        # nos
        _rect(d, cx + 3, ht + 7, cx + 4, ht + 9, "black")           # oko
        _px(img, cx + 3, ht + 7, "white")
        _rect(d, cx + 1, ht + 11, cx + 2, ht + 11, "pink")
        _rect(d, cx - 1, ht + 13, cx + 6, ht + 15, look.skin_shade)
    else:
        _rect(d, cx - 8, ht + 2, cx + 7, ht + 15, look.skin)
        _rect(d, cx + 4, ht + 2, cx + 7, ht + 15, look.skin_shade)
        _rect(d, cx - 8, ht + 14, cx + 7, ht + 15, look.skin_shade)
        if direction == "down":
            _rect(d, cx - 8, ht + 2, cx - 7, ht + 10, look.hair)
            _rect(d, cx + 6, ht + 2, cx + 7, ht + 10, look.hair)
            _rect(d, cx - 6, ht + 3, cx + 5, ht + 4, look.hair)     # ofina
            for ex in (cx - 5, cx + 2):                             # velké oči
                _rect(d, ex, ht + 7, ex + 2, ht + 10, "black")
                _px(img, ex, ht + 7, "white")
                _px(img, ex + 1, ht + 7, "white")
            _rect(d, cx - 7, ht + 11, cx - 6, ht + 11, "pink")
            _rect(d, cx + 5, ht + 11, cx + 6, ht + 11, "pink")
            _rect(d, cx - 1, ht + 12, cx + 1, ht + 12, "clay")      # pusa
        else:
            _rect(d, cx - 8, ht + 2, cx + 7, ht + 15, look.hair)
            _rect(d, cx + 3, ht + 2, cx + 7, ht + 15, "umber" if look.hair != "umber" else "black")
    if look.beard and direction != "up":
        if direction == "side":
            _poly(d, [(cx, ht + 12), (cx + 6, ht + 12), (cx + 2, ht + 21)], look.beard)
        else:
            _poly(d, [(cx - 7, ht + 12), (cx + 6, ht + 12), (cx - 1, ht + 22)], look.beard)
            _rect(d, cx - 3, ht + 12, cx + 2, ht + 12, "clay")

    # --- ruce a hůl
    hand = 37 + b
    if direction == "side":
        ax = cx + 3 + (3 if pose.cast >= 2 else 0)
        ay = hand - (6 if pose.cast >= 1 else 0)
        _rect(d, cx, sh + 1, ax, ay - 1, look.robe_light)
        _rect(d, ax, ay, ax + 2, ay + 2, look.skin)
        _draw_staff(img, d, look, ax + 1, ay, pose)
    else:
        side = 1 if direction == "down" else -1
        lift = 6 if pose.cast >= 1 else 0
        lx, rx = cx - 11, cx + 8
        _rect(d, lx, sh + 1, lx + 3, hand - 1, look.robe if side > 0 else look.robe_shade)
        _rect(d, rx, sh + 1, rx + 3, hand - 1, look.robe_shade if side > 0 else look.robe)
        free = lx if side > 0 else rx
        _rect(d, free, hand, free + 3, hand + 2, look.skin)
        sx = rx + 1 if side > 0 else lx
        _rect(d, sx, hand - lift, sx + 3, hand + 2 - lift, look.skin)
        _draw_staff(img, d, look, sx + (2 if side > 0 else -1), hand - lift, pose)

    _draw_hat(img, d, look, direction, ht, cx)
    return outline(img, "black")


def _death_frames(base: Image.Image, look: Look) -> list[Image.Image]:
    frames = []
    for scale in (0.8, 0.55, 0.35):
        h = max(1, int(FRAME * scale))
        squashed = base.resize((FRAME + int((1 - scale) * 12), h), Image.NEAREST)
        f = blank(FRAME, FRAME)
        f.alpha_composite(squashed.crop((0, 0, min(FRAME, squashed.width), h)), (0, FRAME - h - 1))
        frames.append(f)
    # hromádka róby s kloboukem
    pile = blank(FRAME, FRAME)
    d = ImageDraw.Draw(pile)
    d.ellipse([10, 38, 38, 46], fill=c(look.robe))
    d.ellipse([18, 39, 38, 46], fill=c(look.robe_shade))
    if look.hat == "wizard":
        _poly(d, [(20, 39), (33, 39), (30, 28), (36, 25)], look.hat_color)
        _rect(d, 20, 38, 33, 39, look.hat_band)
    if look.staff:
        _rect(d, 5, 43, 19, 44, "bark")
        _rect(d, 3, 42, 6, 45, look.gem)
    frames.append(outline(pile, "black"))
    return frames


ANIMS = {
    # jméno: (snímky, fps, smyčka)
    "idle": (2, 2.5, True),
    "walk": (4, 8.0, True),
    "cast": (3, 10.0, False),
    "hit": (2, 10.0, False),
    "death": (4, 6.0, False),
}


def build_character(name: str, look: Look) -> dict:
    rows: list[list[Image.Image]] = []
    meta = {"frame_size": [FRAME, FRAME], "directions": DIRECTIONS, "animations": {}}
    row = 0
    for anim, (count, fps, loop) in ANIMS.items():
        meta["animations"][anim] = {"row": row, "frames": count, "fps": fps, "loop": loop}
        for direction in DIRECTIONS:
            if anim == "idle":
                frames = [draw(look, direction, Pose(bob=0)), draw(look, direction, Pose(bob=1))]
            elif anim == "walk":
                frames = [draw(look, direction, Pose(step=-1)), draw(look, direction, Pose(bob=1)),
                          draw(look, direction, Pose(step=1)), draw(look, direction, Pose(bob=1))]
            elif anim == "cast":
                frames = [draw(look, direction, Pose(cast=1)), draw(look, direction, Pose(cast=2)),
                          draw(look, direction, Pose(cast=3))]
            elif anim == "hit":
                base = draw(look, direction, Pose(lean=-1))
                frames = [flash(base, "white"), recolor(base, {look.robe: "red", look.robe_shade: "wine"})]
            else:
                frames = _death_frames(draw(look, direction, Pose()), look)
            rows.append(frames)
            row += 1
    img = sheet(rows)
    img.save(out(f"sprites/characters/{name}.png"))
    out(f"sprites/characters/{name}.json").write_text(json.dumps(meta, indent=2))
    return meta


LOOKS: dict[str, Look] = {
    "player": Look(),
    # NPC Regionu 1
    "npc_elder": Look(robe="slate", robe_light="dusk", robe_shade="night", hat="wizard", hat_color="ocean",
                      hat_shade="abyss", beard="mist", hair="mist", gem="lime"),
    "npc_smith": Look(robe="clay", robe_light="rust", robe_shade="umber", trim="ash", hat="cap", hat_color="bark",
                      hat_shade="umber", staff=False, skin="tan", skin_shade="rust", hair="black"),
    "npc_villager": Look(robe="moss", robe_light="leaf", robe_shade="forest", trim="tan", hat="hood",
                         hat_color="leaf", hat_shade="moss", staff=False),
    "npc_merchant": Look(robe="wine", robe_light="red", robe_shade="umber", trim="yellow", hat="cap",
                         hat_color="amber", hat_shade="rust", staff=False, hair="umber"),
}


def build_all() -> list[str]:
    built = []
    for name, look in LOOKS.items():
        build_character(name, look)
        built.append(f"sprites/characters/{name}.png")
    return built


if __name__ == "__main__":
    for p in build_all():
        print(p)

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

FRAME = 32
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
    """Klobouk; top = horní řádek hlavy."""
    if look.hat == "none":
        return
    if look.hat == "hood":
        _poly(d, [(cx - 6, top + 6), (cx - 5, top - 1), (cx, top - 3), (cx + 5, top - 1), (cx + 6, top + 6)], look.hat_color)
        _rect(d, cx + 3, top, cx + 5, top + 5, look.hat_shade)
        return
    if look.hat == "cap":
        _rect(d, cx - 5, top - 2, cx + 4, top + 1, look.hat_color)
        _rect(d, cx + 1, top - 2, cx + 4, top + 1, look.hat_shade)
        if direction != "up":
            _rect(d, cx - 5 if direction == "down" else cx, top + 1, cx + 4 if direction == "down" else cx + 6, top + 1, look.hat_shade)
        return
    brim_y = top + 1
    if direction == "side":
        # čarodějný klobouk z profilu – špička ohnutá dozadu (doleva)
        _rect(d, cx - 7, brim_y, cx + 6, brim_y + 1, look.hat_color)
        _rect(d, cx - 7, brim_y + 1, cx + 6, brim_y + 1, look.hat_shade)
        _poly(d, [(cx - 4, brim_y), (cx + 3, brim_y), (cx, brim_y - 6), (cx - 4, brim_y - 8), (cx - 6, brim_y - 7)], look.hat_color)
        _poly(d, [(cx, brim_y), (cx + 3, brim_y), (cx, brim_y - 6)], look.hat_shade)
        _rect(d, cx - 4, brim_y - 1, cx + 2, brim_y - 1, look.hat_band)
        return
    # zepředu / zezadu
    _rect(d, cx - 8, brim_y, cx + 7, brim_y + 1, look.hat_color)
    _rect(d, cx - 8, brim_y + 1, cx + 7, brim_y + 1, look.hat_shade)
    _poly(d, [(cx - 5, brim_y), (cx + 4, brim_y), (cx + 1, brim_y - 6), (cx + 4, brim_y - 9), (cx - 1, brim_y - 7)], look.hat_color)
    _poly(d, [(cx, brim_y), (cx + 4, brim_y), (cx + 1, brim_y - 6)], look.hat_shade)
    _rect(d, cx - 5, brim_y - 1, cx + 4, brim_y - 1, look.hat_band)
    if direction == "down":
        _px(img, cx - 2, brim_y - 3, "yellow")   # hvězdička na klobouku


def _draw_staff(img: Image.Image, d: ImageDraw.ImageDraw, look: Look, x: int, hand_y: int, pose: Pose) -> None:
    if not look.staff:
        return
    top = hand_y - 14 - (3 if pose.cast >= 1 else 0)
    bottom = hand_y + 6 - (3 if pose.cast >= 1 else 0)
    _rect(d, x, top, x, bottom, "bark")
    _rect(d, x, top + 2, x, top + 2, "clay")
    gem_color = "white" if pose.cast >= 3 else look.gem
    _rect(d, x - 1, top - 2, x + 1, top - 1, gem_color)
    _px(img, x, top - 3, gem_color)
    if pose.cast >= 2:
        _px(img, x - 2, top - 2, "ice")
        _px(img, x + 2, top - 2, "ice")
    if pose.cast >= 3:
        for dx, dy in [(-3, -2), (3, -2), (0, -5), (-2, -4), (2, -4)]:
            _px(img, x + dx, top + dy, "yellow")


def draw(look: Look, direction: str, pose: Pose) -> Image.Image:
    img = blank(FRAME, FRAME)
    d = ImageDraw.Draw(img)
    cx = 16 + pose.lean
    b = pose.bob
    feet_y = 29

    # --- nohy / boty
    if direction == "side":
        front = 2 * pose.step
        _rect(d, cx - 2 + front, feet_y - 1, cx + 1 + front, feet_y, look.boots)
        _rect(d, cx - 2 - front, feet_y - 1, cx + 0 - front, feet_y, "black")
    else:
        ly = feet_y - (1 if pose.step < 0 else 0)
        ry = feet_y - (1 if pose.step > 0 else 0)
        _rect(d, cx - 4, ly - 1, cx - 2, ly, look.boots)
        _rect(d, cx + 1, ry - 1, cx + 3, ry, look.boots)

    # --- róba
    shoulder_y = 15 + b
    hem_y = 27
    if direction == "side":
        _poly(d, [(cx - 3, shoulder_y), (cx + 3, shoulder_y), (cx + 5, hem_y), (cx - 5, hem_y)], look.robe)
        _poly(d, [(cx - 3, shoulder_y), (cx - 1, shoulder_y), (cx - 2, hem_y), (cx - 5, hem_y)], look.robe_shade)
        _rect(d, cx - 5, hem_y, cx + 5, hem_y, look.trim)
        _rect(d, cx - 3, 20 + b, cx + 4, 20 + b, look.trim)
    else:
        _poly(d, [(cx - 5, shoulder_y), (cx + 4, shoulder_y), (cx + 7, hem_y), (cx - 8, hem_y)], look.robe)
        _poly(d, [(cx + 1, shoulder_y), (cx + 4, shoulder_y), (cx + 7, hem_y), (cx + 2, hem_y)], look.robe_shade)
        _poly(d, [(cx - 5, shoulder_y), (cx - 4, shoulder_y), (cx - 7, hem_y), (cx - 8, hem_y)], look.robe_light)
        _rect(d, cx - 8, hem_y, cx + 7, hem_y, look.trim)
        _rect(d, cx - 5, 20 + b, cx + 4, 20 + b, look.trim)
        if direction == "down":
            _rect(d, cx - 1, shoulder_y + 1, cx, 19 + b, look.trim)   # lem uprostřed

    # --- hlava
    head_top = 7 + b
    if direction == "side":
        _rect(d, cx - 3, head_top + 2, cx + 3, head_top + 7, look.skin)
        _rect(d, cx - 3, head_top + 2, cx - 1, head_top + 7, look.hair)
        _px(img, cx + 4, head_top + 5, look.skin)          # nos
        _px(img, cx + 2, head_top + 4, "black")             # oko
        _px(img, cx - 2, head_top + 7, look.skin_shade)
    else:
        _rect(d, cx - 4, head_top + 2, cx + 3, head_top + 7, look.skin)
        _rect(d, cx + 2, head_top + 2, cx + 3, head_top + 7, look.skin_shade)
        if direction == "down":
            _rect(d, cx - 4, head_top + 2, cx - 4, head_top + 5, look.hair)
            _rect(d, cx + 3, head_top + 2, cx + 3, head_top + 5, look.hair)
            _px(img, cx - 2, head_top + 4, "black")
            _px(img, cx + 1, head_top + 4, "black")
            _px(img, cx - 3, head_top + 6, "pink")
            _px(img, cx + 2, head_top + 6, "pink")
        else:
            _rect(d, cx - 4, head_top + 2, cx + 3, head_top + 7, look.hair)
    if look.beard and direction != "up":
        if direction == "side":
            _poly(d, [(cx, head_top + 6), (cx + 3, head_top + 6), (cx + 1, head_top + 11)], look.beard)
        else:
            _poly(d, [(cx - 4, head_top + 6), (cx + 3, head_top + 6), (cx - 1, head_top + 12)], look.beard)

    # --- ruce a hůl
    hand_y = 22 + b
    if direction == "side":
        arm_x = cx + 2 + (2 if pose.cast >= 2 else 0)
        arm_y = hand_y - (4 if pose.cast >= 1 else 0)
        _rect(d, cx, shoulder_y + 1, arm_x, arm_y - 1, look.robe_light)
        _rect(d, arm_x, arm_y, arm_x + 1, arm_y + 1, look.skin)
        _draw_staff(img, d, look, arm_x + 1, arm_y, pose)
    else:
        staff_side = 1 if direction == "down" else -1   # hůl v pravé ruce (zezadu vlevo)
        raise_y = 4 if pose.cast >= 1 else 0
        lx, rx = cx - 7, cx + 5
        _rect(d, lx, shoulder_y + 1, lx + 1, hand_y - 1, look.robe if staff_side > 0 else look.robe_shade)
        _rect(d, rx, shoulder_y + 1, rx + 1, hand_y - 1, look.robe_shade if staff_side > 0 else look.robe)
        sx = rx + 1 if staff_side > 0 else lx
        free_x = lx if staff_side > 0 else rx
        _rect(d, free_x, hand_y, free_x + 1, hand_y + 1, look.skin)
        _rect(d, sx - (1 if staff_side > 0 else 0), hand_y - raise_y, sx + (0 if staff_side > 0 else 1), hand_y + 1 - raise_y, look.skin)
        _draw_staff(img, d, look, sx + staff_side, hand_y - raise_y, pose)

    _draw_hat(img, d, look, direction, head_top, cx)
    return outline(img, "black")


def _death_frames(base: Image.Image, look: Look) -> list[Image.Image]:
    frames = []
    for scale in (0.8, 0.55, 0.35):
        h = max(1, int(FRAME * scale))
        squashed = base.resize((FRAME + int((1 - scale) * 8), h), Image.NEAREST)
        f = blank(FRAME, FRAME)
        f.alpha_composite(squashed.crop((0, 0, min(FRAME, squashed.width), h)), (0, FRAME - h - 1))
        frames.append(f)
    # hromádka róby s kloboukem
    pile = blank(FRAME, FRAME)
    d = ImageDraw.Draw(pile)
    d.ellipse([7, 25, 25, 30], fill=c(look.robe))
    d.ellipse([12, 26, 25, 30], fill=c(look.robe_shade))
    if look.hat == "wizard":
        _poly(d, [(14, 26), (22, 26), (20, 19), (24, 17)], look.hat_color)
    if look.staff:
        _rect(d, 4, 28, 13, 28, "bark")
        _rect(d, 3, 27, 4, 28, look.gem)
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

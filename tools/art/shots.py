"""List animovaných střel monster. Všechny směrové tvary míří doprava."""
from __future__ import annotations

import json
import math

from common import out, sheet
from sculpt import Rig

SIZE = 24
FRAMES = 4
SWAY = (0, 1, 0, -1)
PULSE = (0, 1, 2, 1)


def stone(r, f):
    r.poly([(4, 11), (8, 6), (14, 5), (19, 9), (20, 14), (15, 18), (8, 17)], "stone", cells=4)
    r.crack([(8, 9), (12, 12), (11 + SWAY[f], 16)])


def note(r, f):
    r.ellipse(8, 17, 4, 2.5, "purple", rot=-0.45)
    r.limb(11, 16, 11, 5, 1, 1, "violet", 1, glow=True)
    r.poly([(11, 4), (19, 8 + SWAY[f]), (18, 12 + SWAY[f]), (16, 9), (11, 8)],
           "violet", 1, glow=True)
    r.spark(5, 10 - f, "pink")


def fluff(r, f):
    r.limb(5, 17 + SWAY[f], 14, 13, 0.6, 0.8, "wood")
    r.ellipse(15, 12, 3, 2, "paper", 1, rot=-0.4)
    for x, y in ((12, 5), (16, 4), (20, 6), (21, 10), (19, 15)):
        r.line([(14, 12), (x, y + SWAY[f])], "mist")
        r.dot(x, y + SWAY[f], "white")


def gust(r, f):
    r.poly([(2, 9), (14, 5), (19, 6), (22, 10), (20, 13), (12, 14),
            (17, 11), (17, 9), (13, 8)], "mint", glow=True)
    r.poly([(4 + f, 17), (14, 15), (16, 17), (12, 20), (10, 20), (12, 17)], "teal")
    r.line([(5 - f, 12), (10, 11)], "mint")


def beam(r, f):
    r.poly([(2, 12), (8, 10 - PULSE[f]), (17, 8), (22, 12), (17, 15), (8, 14)], "gold", glow=True)
    r.line([(4 + f, 12), (19, 12)], "white", 2)
    r.spark(15 + f, 6, "gold")


def coin(r, f):
    width = (7, 5, 3, 5)[f]
    r.ellipse(12, 12, width, 8, "gold")
    r.ellipse(12, 12, width - 2, 6, "gold", 1, flat=0.78)
    r.line([(12, 8), (12, 16)], "bark")
    r.dot(11, 8, "cream")


def acorn(r, f):
    r.ellipse(14, 13, 6, 5, "fur_warm", rot=0.22)
    r.poly([(4, 9), (9, 6), (12, 7), (13, 15), (10, 18), (5, 16)], "paper", 1, flat=0.54)
    r.limb(3, 10 + SWAY[f], 6, 11, 0.6, 0.9, "wood")
    for x, y in ((7, 9), (10, 8), (9, 12), (11, 15), (6, 15)):
        r.dot(x, y, "bark")
    r.dot(14 + f, 11, "tan")


def nut(r, f):
    r.poly([(4, 12), (7, 7), (14, 5), (19, 8), (20, 14), (15, 18), (8, 17)], "fur_warm")
    r.crack([(5, 12), (10, 9 + SWAY[f]), (15, 11), (19, 10)])
    r.crack([(6, 15), (11, 13), (17, 15)])


def star(r, f):
    pts = []
    for point in range(10):
        angle = math.tau * point / 10
        radius = (8 + 0.5 * PULSE[f]) if point % 2 == 0 else 3.8
        pts.append((12 + radius * math.cos(angle), 12 + radius * math.sin(angle)))
    r.poly(pts, "pink", glow=True)
    r.dot(12, 11, "white")


def arrow(r, f):
    r.poly([(3, 8 + SWAY[f]), (7, 8), (11, 12), (7, 15), (3, 15 - SWAY[f]), (5, 12)], "moss")
    r.limb(5, 12, 17, 12, 0.6, 0.6, "wood", 1)
    r.poly([(15, 8), (22, 12), (15, 16), (16, 12)], "steel", 2)
    r.line([(17, 11), (20, 12)], "mist")


def slime(r, f):
    r.poly([(2, 13), (8, 10), (12, 7 + SWAY[f]), (17, 7), (21, 10), (20, 14),
            (16, 17), (12, 16), (7, 15)], "slime")
    r.line([(14, 9), (17, 9)], "glow")
    r.dot(4 + f, 17, "leaf")


def bee(r, f):
    wing = (4, 7, 8, 6)[f]
    r.ellipse(10, wing, 4, 2, "bone", rot=0.45)
    r.ellipse(10, 23 - wing, 4, 2, "bone", rot=-0.45)
    r.poly([(2, 12), (7, 10), (7, 14)], "stone_dark")
    r.ellipse(10, 12, 6, 4, "gold", 1)
    r.ellipse(17, 12, 3.5, 3, "gold", 2)
    r.line([(8, 9), (9, 15)], "umber", 2)
    r.line([(12, 9), (13, 15)], "umber", 2)
    r.dot(18, 11, "black")


def snowball(r, f):
    r.blob([(8, 12, 4), (12, 11, 6), (15, 13, 4)], "bone", flat=0.94)
    r.dot(11 + f, 10, "white")
    r.dot(9, 13, "mist")
    r.spark(3 + SWAY[f], 9 + f, "white")


def ice_cube(r, f):
    r.poly([(4, 8), (11, 4), (19, 7), (20, 15), (13, 20), (5, 17)], "ice")
    r.poly([(4, 8), (11, 4), (19, 7), (12, 11)], "ice", 1, flat=0.95)
    r.poly([(12, 11), (19, 7), (20, 15), (13, 20)], "ice", 1, flat=0.42)
    r.line([(6, 9), (11, 11), (12, 17)], "cyan")
    r.dot(9 + f, 8, "ice")


def crystal(r, f):
    r.poly([(3, 12), (8, 6), (15, 6), (21, 12), (15, 18), (8, 17)], "purple")
    r.poly([(8, 6), (15, 6), (21, 12), (11, 10)], "violet", 1, glow=True)
    r.poly([(11, 10), (21, 12), (15, 18), (12, 15)], "purple", 1, flat=0.45)
    r.dot(11 + f, 9, "white")


def lightning(r, f):
    r.poly([(3, 15 + SWAY[f]), (10, 5), (11, 10), (16, 7), (16, 12), (22, 9),
            (15, 19), (14, 14), (9, 17), (9, 12)], "gold", glow=True)
    r.dot(11 + f, 13, "white")


def dynamite(r, f):
    r.limb(6, 14, 14, 11, 3, 3, "red")
    r.ellipse(15, 11, 2, 3, "red", 1, rot=-0.35, flat=0.72)
    r.line([(8, 11), (10, 16)], "umber", 2)
    r.line([(16, 10), (18, 8), (19, 5 + SWAY[f])], "tan")
    r.spark(19, 5 + SWAY[f], "amber", 1 + PULSE[f])


def bubble(r, f):
    width = 6 + SWAY[f]
    r.ellipse(13, 12, width, 7, "ice", flat=0.37)
    r.ellipse(13, 12, width - 2, 5, "ice", 1, flat=0.15)
    r.line([(10, 7), (8, 9), (8, 10)], "ice")
    r.dot(16, 16, "cyan")
    r.spark(3 + f, 15, "cyan")


def spine(r, f):
    r.poly([(3, 8 + SWAY[f]), (9, 9), (21, 13), (9, 15), (4, 14)], "bone")
    r.line([(6, 11), (11, 12), (18, 13)], "mist")
    r.line([(5, 9 + SWAY[f]), (6, 14)], "moss")


def pearl(r, f):
    r.ellipse(12, 12, 5.5, 5.5, "bone")
    r.line([(9, 10), (10, 9), (13, 9)], "white")
    r.spark(7 + 4 * f, (6, 4, 5, 8)[f], "pink")


def fish(r, f):
    r.poly([(3, 8 + SWAY[f]), (10, 12), (3, 16 - SWAY[f]), (4, 12)], "teal")
    r.poly([(9, 9), (13, 5), (16, 10)], "teal")
    r.ellipse(14, 12, 6, 3.5, "ice", 1)
    r.line([(9, 13), (13, 14), (17, 14)], "mint")
    r.dot(17, 11, "black")


def trident(r, f):
    r.limb(3, 12, 17, 12, 0.7, 0.7, "ice")
    r.poly([(12, 5), (20, 5), (18, 3), (22, 6), (20, 8), (15, 8), (15, 15),
            (20, 15), (22, 17), (18, 20), (20, 18), (12, 18)], "ice", 1)
    r.poly([(17, 10), (22, 12), (17, 14)], "cyan", 2, glow=True)
    r.dot(4 + 2 * f, 12, "ice")


def sun(r, f):
    pts = []
    for point in range(16):
        angle = math.tau * point / 16
        radius = 8.5 + 0.5 * SWAY[f] if point % 2 == 0 else 5.5
        pts.append((12 + radius * math.cos(angle), 12 + radius * math.sin(angle)))
    r.poly(pts, "amber", glow=True)
    r.ellipse(12, 12, 4, 4, "gold", 1, glow=True)
    r.dot(11, 10, "cream")


def rune(r, f):
    r.poly([(5, 4), (21, 12), (5, 20)], "violet", glow=True)
    r.poly([(8, 9), (15, 12), (8, 15)], "purple", 1, flat=0.1)
    r.dot(8 + f, 12, "white")


def flask(r, f):
    r.poly([(3, 9), (8, 9), (12, 5), (17, 5), (20, 10), (20, 14),
            (17, 18), (12, 18), (8, 14), (3, 14)], "ice")
    r.poly([(9, 13 + SWAY[f]), (18, 11), (18, 14), (16, 16), (12, 16)], "slime", 1)
    r.rect(3, 9, 5, 14, "wood", 1)
    r.line([(11, 8), (13, 7), (16, 7)], "ice")
    r.dot(15 + SWAY[f], 10 - PULSE[f], "glow")


def skull(r, f):
    r.poly([(5, 8), (9, 5), (15, 5), (19, 8), (19, 13), (16, 15),
            (16, 19), (8, 19), (8, 15), (5, 13)], "bone")
    r.line([(7, 11), (10, 12)], "night", 2)
    r.line([(14, 12), (17, 11)], "night", 2)
    r.dot(16, 11, "orchid" if f % 2 else "violet")
    r.dot(12, 14, "night")
    r.dot(10, 17, "slate")
    r.dot(14, 17, "slate")


def shadow(r, f):
    r.poly([(2, 17 + SWAY[f]), (8, 12), (4, 10), (11, 9), (14, 5), (19, 7),
            (21, 11), (19, 15), (13, 18), (7, 16)], "shadow", flat=0.65)
    r.line([(11, 13), (14, 11), (18, 10)], "orchid")
    r.dot(18, 10, "pink")
    r.dot(3 + f, 7, "violet")


def clock(r, f):
    r.ellipse(12, 12, 8, 8, "gold")
    r.ellipse(12, 12, 6, 6, "paper", 1, flat=0.9)
    for x, y in ((12, 7), (17, 12), (12, 17), (7, 12)):
        r.dot(x, y, "bark")
    hand = ((12, 8), (16, 10), (15, 15), (11, 16))[f]
    r.line([(9, 13), (12, 12), hand], "umber")


def cannonball(r, f):
    r.ellipse(12, 12, 8, 8, "steel", flat=0.34)
    r.line([(7, 11), (7, 9), (9, 7), (11, 7)], "ash")
    r.crack([(9 + SWAY[f], 6), (12 + SWAY[f], 9), (14 + SWAY[f], 14), (14, 18)])
    r.dot(9, 8, "mist")


def ember(r, f):
    r.poly([(2, 7 + SWAY[f]), (9, 9), (6, 5), (14, 7), (20, 9), (21, 12),
            (19, 16), (14, 18), (6, 16), (9, 13), (3, 12)], "fire")
    r.poly([(7, 12), (15, 9), (19, 12), (16, 15), (11, 14)], "amber", 1, glow=True)
    r.dot(14 + f, 12, "cream")


def mirror_shard(r, f):
    r.poly([(4, 7), (10, 4), (17, 6), (21, 12), (13, 19), (9, 13), (6, 15)], "steel")
    r.poly([(5, 7), (11, 6), (16, 7), (19, 12), (12, 16), (9, 11), (7, 12)], "ice", 1, flat=0.67)
    r.line([(8 + f, 8), (10 + f, 12)], "white")
    r.dot(17, 11, "pink")


# Stabilní pořadí řádků, rychlost animace a převalování za letu.
SHAPES = (
    (stone, 10, True), (note, 8, False), (fluff, 10, False), (gust, 14, False),
    (beam, 16, False), (coin, 12, True), (acorn, 8, True), (nut, 8, True),
    (star, 12, True), (arrow, 12, False), (slime, 12, False), (bee, 16, False),
    (snowball, 10, True), (ice_cube, 8, True), (crystal, 10, False),
    (lightning, 16, False), (dynamite, 14, True), (bubble, 10, False),
    (spine, 12, False), (pearl, 10, False), (fish, 12, False),
    (trident, 10, False), (sun, 12, True), (rune, 10, True),
    (flask, 10, True), (skull, 8, False), (shadow, 14, False),
    (clock, 8, False), (cannonball, 10, True), (ember, 14, False),
    (mirror_shard, 12, True),
)


def _sprite_frames(path, png_path, shapes):
    """Godot exportuje SpriteFrames i bez přístupu k doprovodnému JSON."""
    lines = [
        '[gd_resource type="SpriteFrames" format=3]',
        '',
        f'[ext_resource type="Texture2D" path="res://assets/{png_path}" id="1"]',
    ]
    animations = []
    spinning = []
    for name, info in shapes.items():
        frame_ids = []
        for frame in range(info["frames"]):
            frame_id = f"{name}_{frame}"
            lines.extend((
                '',
                f'[sub_resource type="AtlasTexture" id="{frame_id}"]',
                'atlas = ExtResource("1")',
                f'region = Rect2({frame * SIZE}, {info["row"] * SIZE}, {SIZE}, {SIZE})',
            ))
            frame_ids.append(
                f'{{"duration": 1.0, "texture": SubResource("{frame_id}")}}'
            )
        animations.append(
            '{\n"frames": [' + ",\n".join(frame_ids) +
            f'],\n"loop": true,\n"name": &"{name}",\n"speed": {info["fps"]}.0\n}}'
        )
        if info["spin"]:
            spinning.append(json.dumps(name))
    lines.extend((
        '',
        '[resource]',
        'animations = [' + ",\n".join(animations) + ']',
        'metadata/spinning = PackedStringArray(' + ", ".join(spinning) + ')',
        '',
    ))
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def build_all() -> list[str]:
    path = "sprites/effects/monster_shots"
    shapes = {}
    rows = []
    for row, (draw, fps, spin) in enumerate(SHAPES):
        shapes[draw.__name__] = {"row": row, "frames": FRAMES, "fps": fps, "spin": spin}
        frames = []
        for frame in range(FRAMES):
            rig = Rig(SIZE, SIZE)
            draw(rig, frame)
            frames.append(rig.render())
        rows.append(frames)
    sheet(rows).save(out(path + ".png"))
    out(path + ".json").write_text(json.dumps(shapes, indent=2) + "\n", encoding="utf-8", newline="\n")
    _sprite_frames(out(path + ".tres"), path + ".png", shapes)
    return [path + ext for ext in (".png", ".json", ".tres")]

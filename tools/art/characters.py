"""Parametrický generátor humanoidních postav 32×32 (hráč, NPC).

Postava se skládá z částí (nohy, róba, ruce, hlava, vlasy, klobouk, hůl), které se kreslí
podle směru (down / up / side) a pózy (pohupování, krok, sesílání). Animace vznikají
transformacemi těchto parametrů; vše jen v barvách palety + černý obrys.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, replace

from PIL import Image, ImageChops, ImageDraw

from common import ScaledDraw, auto_shade, blank, flash, outline, out, recolor, sheet
from palette import TIER_COLORS, c

EQUIPMENT_STYLES = 6

DESIGN = 48          # návrhová mřížka (souřadnice v kódu)
K = 4 / 3            # zvětšení na výstup 64 px (stejná hustota pixelů pro všechny postavy)
FRAME = 64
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
    hat: str = "wizard"         # wizard | hood | none | cap | chef
    hat_color: str = "violet"
    hat_shade: str = "plum"
    hat_band: str = "amber"
    staff: bool = True
    gem: str = "cyan"
    beard: str | None = None    # barva vousů (starší NPC)
    boots: str = "umber"
    weapon: str = "staff"       # staff | sword | spear | axe | hammer | book | none
    uniform: str = ""
    eyes: str = "normal"        # normal | sockets (kostlivec) | glow
    ears: bool = False          # špičaté uši (skřet)
    cuffs: str | None = None
    amulet: str | None = None
    right_ring: str | None = None
    left_ring: str | None = None
    staff_rank: int = 0
    armor_rank: int = 0
    equipment_style: int = 0
    mask: str | None = None     # šátek přes obličej (bandita)


@dataclass
class Pose:
    bob: int = 0          # posun těla dolů (dýchání / krok)
    step: int = 0         # -1 levá noha vpřed, +1 pravá, 0 stoj
    cast: int = 0         # 0 = nic, 1 = nápřah, 2 = hůl vpředu, 3 = záblesk
    lean: int = 0         # vodorovný posun těla (zásah)
    arm: int = 0          # švih rukou při chůzi (-1..1)
    sway: int = 0         # rozhoupání lemu róby
    blink: bool = False   # mrknutí
    squint: bool = False  # bolestivý výraz (zásah)
    hands: bool = True    # False = ruce kreslí někdo jiný (workers.py)
    swim: float = -1.0    # fáze plaveckého záběru 0..1; −1 = neplave
    tread: float = -1.0   # fáze šlapání vody na místě
    stow: float = -1.0    # 0 = hůl v ruce, 1 = hůl na zádech


def _rect(d, x0: int, y0: int, x1: int, y1: int, color: str) -> None:
    d.rectangle([x0, y0, x1, y1], fill=c(color))


def _poly(d, pts: list[tuple[int, int]], color: str) -> None:
    d.polygon(pts, fill=c(color))


def _px(img: Image.Image, x: int, y: int, color: str) -> None:
    """Pixel návrhu (48px mřížka) → blok ve výstupu."""
    x0, y0 = int(round(x * K)), int(round(y * K))
    x1, y1 = int(round((x + 1) * K)), int(round((y + 1) * K))
    for yy in range(y0, y1):
        for xx in range(x0, x1):
            if 0 <= xx < img.width and 0 <= yy < img.height:
                img.putpixel((xx, yy), c(color))


LIGHTER = {"violet": "orchid", "denim": "sky", "moss": "leaf", "bark": "clay", "night": "slate", "wine": "red",
           "clay": "rust", "ash": "mist", "slate": "dusk", "umber": "bark", "plum": "violet", "forest": "moss",
           "navy": "denim", "gold": "yellow", "brick": "salmon", "leaf": "lime", "peach": "cream", "tan": "peach",
           "mist": "white", "black": "night", "rust": "tan", "dusk": "ash", "ocean": "sky", "red": "salmon"}
DARKER = {"violet": "plum", "denim": "navy", "moss": "forest", "bark": "umber", "night": "black", "wine": "umber",
          "clay": "umber", "ash": "dusk", "slate": "night", "umber": "black", "plum": "night", "forest": "black",
          "navy": "night", "gold": "rust", "brick": "wine", "leaf": "moss", "peach": "tan", "tan": "rust",
          "mist": "ash", "black": "black", "rust": "clay", "dusk": "slate", "ocean": "abyss", "red": "wine",
          "cream": "peach", "sky": "ocean"}


def _shade(img: Image.Image, look: Look) -> Image.Image:
    """Víc barevných odstínů: světlý okraj vlevo/nahoře, stín vpravo/dole pro hlavní plochy postavy."""
    ramps = {}
    for col in {look.robe, look.hat_color, look.skin, look.hair, look.boots}:
        if col in LIGHTER and col in DARKER:
            ramps[col] = (LIGHTER[col], DARKER[col])
    ramps[look.skin] = (LIGHTER.get(look.skin, look.skin), look.skin_shade)
    return auto_shade(img, ramps)


def _draw_hat(img: Image.Image, d: ImageDraw.ImageDraw, look: Look, direction: str, top: int, cx: int) -> None:
    """Klobouk; top = horní řádek hlavy (48px postava)."""
    if look.hat == "none":
        return
    if look.hat in ("hood", "monk"):
        # přední lem kápě: kopule nad čelem a boční cípy kolem tváře (zadní část kreslí _hood_back)
        if direction == "up":
            _hood_back(d, look, top, cx, direction)
            return
        _poly(d, [(cx - 10, top + 5), (cx - 7, top - 2), (cx, top - 4), (cx + 7, top - 2), (cx + 10, top + 5)], look.hat_color)
        _poly(d, [(cx + 3, top - 3), (cx + 7, top - 2), (cx + 10, top + 5), (cx + 5, top + 5)], look.hat_shade)
        if direction == "down":
            _rect(d, cx - 10, top + 5, cx - 8, top + 15, look.hat_color)
            _rect(d, cx + 7, top + 5, cx + 10, top + 15, look.hat_shade)
            _rect(d, cx - 7, top + 5, cx + 6, top + 5, look.hat_shade)
        else:
            _rect(d, cx - 10, top + 5, cx - 4, top + 15, look.hat_color)
            _poly(d, [(cx - 10, top + 2), (cx - 14, top + 6), (cx - 10, top + 9)], look.hat_color)
        return
    if look.hat == "helmet":
        # rytířská přilba s průzorem a chocholem
        _rect(d, cx - 9, top - 2, cx + 8, top + 14, "mist")
        _rect(d, cx + 3, top - 2, cx + 8, top + 14, "ash")
        _rect(d, cx - 9, top - 2, cx + 8, top - 1, "white")
        if direction != "up":
            _rect(d, cx - 6 if direction == "down" else cx + 1, top + 6, cx + 6 if direction == "down" else cx + 8, top + 7, "black")
            _rect(d, cx - 1, top + 8, cx, top + 13, "ash") if direction == "down" else None
        _poly(d, [(cx - 2, top - 2), (cx + 2, top - 2), (cx + 4, top - 8), (cx - 3, top - 9)], look.hat_color)
        return
    if look.hat == "kettle":
        # okovaná přilba stráže se širokou krempou
        _rect(d, cx - 8, top - 3, cx + 7, top + 3, "ash")
        _rect(d, cx + 2, top - 3, cx + 7, top + 3, "dusk")
        _rect(d, cx - 12, top + 3, cx + 11, top + 4, "mist")
        _rect(d, cx - 12, top + 5, cx + 11, top + 5, "dusk")
        return
    if look.hat == "chef":
        # pekařská čepice: vysoký bílý toque s nadýchaným vrškem
        _rect(d, cx - 8, top - 4, cx + 7, top + 2, "white")
        _rect(d, cx + 3, top - 4, cx + 7, top + 2, "mist")
        for (x0, x1, y) in [(-10, -3, -9), (-4, 4, -11), (3, 9, -9)]:
            _rect(d, cx + x0, top + y, cx + x1, top - 4, "white")
        _rect(d, cx + 4, top - 9, cx + 9, top - 4, "mist")
        _rect(d, cx - 9, top + 1, cx + 8, top + 2, "cream")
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


def _hood_back(d: ImageDraw.ImageDraw, look: Look, top: int, cx: int, direction: str) -> None:
    """Zadní část kápě (za hlavou) – u pohledu zezadu překryje celou hlavu."""
    _poly(d, [(cx - 10, top + 15), (cx - 11, top + 4), (cx - 7, top - 2), (cx, top - 4), (cx + 7, top - 2),
              (cx + 10, top + 4), (cx + 10, top + 15)], look.hat_color)
    _poly(d, [(cx + 3, top - 3), (cx + 7, top - 2), (cx + 10, top + 4), (cx + 10, top + 15), (cx + 6, top + 15)], look.hat_shade)


def _draw_weapon(img: Image.Image, d: ImageDraw.ImageDraw, look: Look, x: int, hand_y: int, pose: Pose) -> None:
    lift = 5 if pose.cast >= 1 else 0
    w = look.weapon
    if w == "sword":
        top = hand_y - 16 - lift
        _rect(d, x, top, x + 1, hand_y - 2 - lift, "mist")
        _px(img, x, top, "white")
        _rect(d, x - 2, hand_y - 2 - lift, x + 3, hand_y - 1 - lift, "gold")
        _rect(d, x, hand_y - lift, x + 1, hand_y + 3 - lift, "bark")
    elif w == "spear":
        top = hand_y - 26 - lift
        _rect(d, x, top + 4, x + 1, hand_y + 9 - lift, "bark")
        _poly(d, [(x - 1, top + 4), (x + 2, top + 4), (x + 1, top), (x, top)], "mist")
    elif w == "axe":
        top = hand_y - 14 - lift
        _rect(d, x, top, x + 1, hand_y + 4 - lift, "bark")
        _poly(d, [(x + 2, top), (x + 7, top - 2), (x + 7, top + 6), (x + 2, top + 4)], "ash")
    elif w == "hammer":
        top = hand_y - 12 - lift
        _rect(d, x, top, x + 1, hand_y + 4 - lift, "bark")
        _rect(d, x - 2, top - 3, x + 4, top, "dusk")
    elif w == "book":
        _rect(d, x - 3, hand_y - 4, x + 3, hand_y + 3, "wine")
        _rect(d, x - 2, hand_y - 3, x + 2, hand_y + 2, "cream")
    elif w == "staff":
        _draw_staff(img, d, look, x, hand_y, pose)


def _draw_staff(img: Image.Image, d: ImageDraw.ImageDraw, look: Look, x: int, hand_y: int, pose: Pose) -> None:
    lift = 5 if pose.cast >= 1 else 0
    top = hand_y - 24 - lift
    bottom = hand_y + 9 - lift
    _rect(d, x, top, x + 1, bottom, "bark")
    _rect(d, x, top + 3, x + 1, top + 4, "clay")
    gem = "white" if pose.cast >= 3 else look.gem
    _rect(d, x - 2, top - 4, x + 3, top - 1, gem)
    _rect(d, x - 1, top - 5, x + 2, top - 5, gem)
    _px(img, x - 1, top - 3, "white")
    if look.staff_rank >= 2:
        _rect(d, x - 3, top - 1, x + 4, top, "mist" if look.staff_rank < 4 else "gold")
        _px(img, x - 3, top - 2, gem)
        _px(img, x + 4, top - 2, gem)
    if look.staff_rank >= 4:
        _rect(d, x - 4, top - 6, x - 3, top - 3, "gold")
        _rect(d, x + 4, top - 6, x + 5, top - 3, "gold")
    if look.equipment_style == 1:
        _poly(d, [(x - 3, top), (x - 5, top - 7), (x - 3, top - 6), (x, top)], "leaf")
        _px(img, x - 4, top - 5, gem)
    elif look.equipment_style == 2:
        _poly(d, [(x - 5, top - 3), (x, top - 9), (x + 5, top - 3), (x, top + 2)], "abyss")
        _poly(d, [(x - 3, top - 3), (x, top - 7), (x + 3, top - 3), (x, top)], gem)
        _px(img, x, top - 4, "white")
    elif look.equipment_style == 3:
        for spike in (-4, 0, 4):
            _rect(d, x + spike, top - (10 if spike == 0 else 7), x + spike + 1, top - 4, "gold")
        _rect(d, x - 4, top - 4, x + 5, top - 3, "gold")
        _px(img, x, top - 7, gem)
    elif look.equipment_style == 4:
        _poly(d, [(x - 6, top - 8), (x - 1, top - 11), (x - 2, top - 5),
                  (x + 4, top - 3), (x + 4, top), (x - 3, top), (x - 6, top - 4)], "violet")
        _rect(d, x - 1, top - 5, x + 2, top - 3, "ice")
    elif look.equipment_style == 5:
        _poly(d, [(x - 5, top), (x - 5, top - 6), (x - 2, top - 4),
                  (x, top - 10), (x + 2, top - 6), (x + 5, top - 8), (x + 5, top)], "red")
        _poly(d, [(x - 2, top - 1), (x + 1, top - 7), (x + 3, top - 1)], "amber")
        _px(img, x + 1, top - 3, gem)
    if pose.cast >= 2:
        for dx, dy in [(-4, -3), (5, -3), (0, -8)]:
            _px(img, x + dx, top + dy, "ice")
    if pose.cast >= 3:
        for dx, dy in [(-6, -3), (7, -3), (0, -10), (-4, -8), (5, -8), (-6, 1), (7, 1)]:
            _px(img, x + dx, top + dy, "yellow")


def _hand(d, look: Look, x: int, y: int, width: int, ring: str | None) -> None:
    _rect(d, x, y, x + width, y + 2, look.cuffs or look.skin)
    if ring:
        _rect(d, x, y + 1, x + 1, y + 2, ring)


def _stroke(d, look: Look, direction: str, pose: Pose, cx: int, sh: int, near: bool) -> None:
    """Jedna paže při kraulu: zepředu nahoru a před tělo, z boku celý kruh. Ruce se střídají."""
    turn = math.tau * (pose.swim + (0.0 if near else 0.5))
    if pose.tread >= 0.0:                   # obě ruce u hladiny rozhrnují vodu do stran a zpět
        wave = math.tau * pose.tread
        way = 1 if near else -1
        x, y = (cx, sh + 3) if direction == "side" else (cx + 7 * way, sh + 3)
        hx, hy = x + way * ((9 if direction == "side" else 6) + 4 * math.cos(wave)), y + 2 + 2 * math.sin(wave)
    elif direction == "side":
        x, y = cx, sh + 3
        hx, hy = x + 12 * math.cos(turn), y + 10 * math.sin(turn)
    else:
        way = 1 if near else -1
        x, y = cx + 7 * way, sh + 3
        hx, hy = x + way * (6 + 3 * math.cos(turn)), y + 3 - 14 * max(0.0, math.sin(turn))
    long = math.hypot(hx - x, hy - y) or 1.0
    px, py = -(hy - y) / long * 2, (hx - x) / long * 2
    _poly(d, [(x + px, y + py), (hx + px, hy + py), (hx - px, hy - py), (x - px, y - py)], look.robe_light if near else look.robe_shade)
    _hand(d, look, round(hx) - 1, round(hy) - 1, 3, look.right_ring if near else look.left_ring)


BACK = {"down": (2, 26, -38), "up": (1, 27, -38), "side": (-8, 26, 24)}     # hůl na zádech: střed od osy těla, výška, náklon


def _slung(img: Image.Image, look: Look, x: float, y: float, angle: float, pose: Pose) -> None:
    """Hůl natočená kolem svého středu, který leží v bodě x, y."""
    layer = blank(FRAME, FRAME)
    _draw_weapon(layer, ScaledDraw(layer, K), look, 24, 34, pose)
    layer = layer.rotate(angle, Image.NEAREST, translate=(round((x - 24) * K), round((y - 24) * K)))
    img.alpha_composite(layer)


def _stow(img: Image.Image, d, look: Look, direction: str, pose: Pose, cx: int, sh: int) -> None:
    """Hůl jde z ruky nad ramenem zešikma na záda; ruka ji pustí, až když je na místě."""
    t = pose.stow
    start = {"side": 4, "down": 11, "up": -12}[direction]
    side, height, angle = BACK[direction]
    x, y = cx + start + (side - start) * t, 27 + (height - 27) * t - 3 * math.sin(math.pi * t)
    _slung(img, look, x, y, angle * t, pose)
    if t < 0.85:
        shoulder = cx if direction == "side" else cx + (7 if start > 0 else -7)
        gx, gy = round(x), round(y + 10 - 6 * t)
        _poly(d, [(shoulder - 2, sh + 2), (shoulder + 2, sh + 2), (gx + 2, gy), (gx - 1, gy)], look.robe_light)
        _hand(d, look, gx - 1, gy - 1, 3, look.right_ring)


def draw(look: Look, direction: str, pose: Pose) -> Image.Image:
    img = blank(FRAME, FRAME)
    d = ScaledDraw(img, K)
    cx = 24 + pose.lean
    b = pose.bob
    feet = 45

    swims = pose.swim >= 0.0 or pose.tread >= 0.0
    behind = pose.stow > 0.5 and direction != "up"
    if behind:
        _stow(img, d, look, direction, pose, cx, 27 + b)
    if swims:                               # hůl má na zádech a vzdálenější paže je za tělem
        if direction != "up":
            _slung(img, look, cx + BACK[direction][0], BACK[direction][1] + b, BACK[direction][2], pose)
        if direction == "side":
            _stroke(d, look, direction, pose, cx, 27 + b, False)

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
        _poly(d, [(cx - 5, sh), (cx + 4, sh), (cx + 7 + pose.sway, hem), (cx - 7 + pose.sway, hem)], look.robe)
        _poly(d, [(cx - 5, sh), (cx - 2, sh), (cx - 3, hem), (cx - 7, hem)], look.robe_shade)
        _rect(d, cx - 7, hem - 1, cx + 7, hem, look.trim)
        _rect(d, cx - 5, 33 + b, cx + 5, 34 + b, look.trim)
    else:
        sw = pose.sway
        _poly(d, [(cx - 7, sh), (cx + 6, sh), (cx + 10 + sw, hem), (cx - 11 + sw, hem)], look.robe)
        _poly(d, [(cx + 2, sh), (cx + 6, sh), (cx + 10, hem), (cx + 3, hem)], look.robe_shade)
        _poly(d, [(cx - 7, sh), (cx - 5, sh), (cx - 9, hem), (cx - 11, hem)], look.robe_light)
        _rect(d, cx - 11, hem - 1, cx + 10, hem, look.trim)
        _rect(d, cx - 7, 33 + b, cx + 6, 34 + b, look.trim)
        if direction == "down":
            _rect(d, cx - 1, sh + 1, cx, 32 + b, look.trim)
            _rect(d, cx - 2, 33 + b, cx + 1, 34 + b, "yellow")      # přezka

    if look.uniform == "cloak":
        _poly(d, [(cx - 6, sh), (cx + 4, sh), (cx - 3, hem + 2),
                  (cx - 13 + pose.sway, hem)], "wine")
        _poly(d, [(cx - 6, sh), (cx - 3, sh), (cx - 10 + pose.sway, hem)], "red")
    elif look.uniform == "apron" and direction != "up":
        _poly(d, [(cx - 3, sh + 1), (cx + 4, sh + 1), (cx + 6, hem + 1),
                  (cx - 6, hem + 1)], "bark")
        _rect(d, cx - 3, sh + 8, cx + 3, sh + 11, "tan")
    elif look.uniform == "satchel":
        _poly(d, [(cx - 6, sh), (cx - 3, sh), (cx + 9, sh + 8), (cx + 6, sh + 10)], "bark")
        _rect(d, cx + 4, sh + 7, cx + 13, sh + 14, "umber")
        _rect(d, cx + 5, sh + 7, cx + 13, sh + 10, "tan")
        _rect(d, cx + 8, sh + 10, cx + 9, sh + 11, "gold")

    if look.armor_rank >= 2:
        metal = "gold" if look.armor_rank >= 4 else "ash"
        gleam = "cream" if look.armor_rank >= 4 else "mist"
        plate_x = cx + 1 if direction == "side" else cx - 5
        _poly(d, [(plate_x, sh + 1), (cx + 5, sh + 1), (cx + 6, sh + 5),
                  (cx, sh + 8), (plate_x, sh + 5)], metal)
        _rect(d, plate_x, sh + 1, cx + 5, sh + 2, gleam)
        if direction != "side":
            _rect(d, cx - 8, sh + 1, cx - 6, sh + 4, gleam)
            _rect(d, cx + 6, sh + 1, cx + 8, sh + 4, metal)

    if look.equipment_style == 1 and look.armor_rank:
        _poly(d, [(cx - 3, sh + 6), (cx + 4, sh + 5), (cx, sh + 13)], "leaf")
    elif look.equipment_style == 2 and look.armor_rank:
        _poly(d, [(cx, sh + 4), (cx + 4, sh + 8), (cx, sh + 12), (cx - 4, sh + 8)], "ice")
        _rect(d, cx, sh + 7, cx + 1, sh + 9, look.trim)
    elif look.equipment_style == 3 and look.armor_rank:
        _rect(d, cx - 4, sh + 8, cx + 4, sh + 10, "gold")
        for spike in (-4, 0, 4):
            _rect(d, cx + spike, sh + 5, cx + spike, sh + 8, "cream")

    elif look.equipment_style == 4 and look.armor_rank:
        _poly(d, [(cx - 7, sh + 3), (cx + 6, sh + 6), (cx + 4, sh + 10), (cx - 6, sh + 8)], "plum")
        _rect(d, cx - 1, sh + 5, cx + 1, sh + 6, "ice")
    elif look.equipment_style == 5 and look.armor_rank:
        for spike in (-4, 0, 4):
            _poly(d, [(cx + spike - 1, sh + 10), (cx + spike, sh + 5), (cx + spike + 2, sh + 10)], "orange")
        _rect(d, cx - 5, sh + 10, cx + 5, sh + 11, "wine")

    if look.amulet and direction != "up":
        _rect(d, cx, sh + 2, cx + 2, sh + 4, "gold")
        _rect(d, cx + 1, sh + 3, cx + 2, sh + 4, look.amulet)

    # --- velká hlava
    ht = 11 + b
    if look.hat in ("hood", "monk") and direction != "up":
        _hood_back(d, look, ht, cx, direction)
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
                if pose.blink or pose.squint:
                    _rect(d, ex, ht + 9, ex + 2, ht + 9, "black")
                    if pose.squint:
                        _px(img, ex + (0 if ex < cx else 2), ht + 8, "black")
                    continue
                _rect(d, ex, ht + 7, ex + 2, ht + 10, "black")
                if look.eyes == "normal":
                    _px(img, ex, ht + 7, "white")
                    _px(img, ex + 1, ht + 7, "white")
                elif look.eyes == "glow":
                    _px(img, ex + 1, ht + 8, "yellow")
                else:
                    _px(img, ex + 1, ht + 9, "red")
            if look.eyes == "sockets":
                _rect(d, cx - 3, ht + 12, cx + 2, ht + 13, "black")   # zuby
                for tx in range(cx - 3, cx + 3, 2):
                    _px(img, tx, ht + 12, look.skin)
            else:
                _rect(d, cx - 7, ht + 11, cx - 6, ht + 11, "pink")
                _rect(d, cx + 5, ht + 11, cx + 6, ht + 11, "pink")
                _rect(d, cx - 1, ht + 12, cx + 1, ht + 12, "clay")  # pusa
            if look.mask:
                _rect(d, cx - 8, ht + 10, cx + 7, ht + 15, look.mask)
        else:
            _rect(d, cx - 8, ht + 2, cx + 7, ht + 15, look.hair)
            _rect(d, cx + 3, ht + 2, cx + 7, ht + 15, "umber" if look.hair != "umber" else "black")
    if look.ears:
        for sx in ((-1, 1) if direction != "side" else (-1,)):
            ex = cx - 8 if sx < 0 else cx + 7
            _poly(d, [(ex, ht + 6), (ex + sx * 6, ht + 2), (ex, ht + 10)], look.skin)
    if look.beard and direction != "up":
        if direction == "side":
            _poly(d, [(cx, ht + 12), (cx + 6, ht + 12), (cx + 2, ht + 21)], look.beard)
        else:
            _poly(d, [(cx - 7, ht + 12), (cx + 6, ht + 12), (cx - 1, ht + 22)], look.beard)
            _rect(d, cx - 3, ht + 12, cx + 2, ht + 12, "clay")

    # --- ruce a hůl
    hand = 37 + b
    if pose.stow >= 0.0:
        if direction != "side":
            free = cx - 11 if direction == "down" else cx + 8
            _rect(d, free, sh + 1, free + 3, hand - 1, look.robe)
            _hand(d, look, free, hand, 3, look.left_ring)
        if not behind and direction != "up":
            _stow(img, d, look, direction, pose, cx, sh)
    elif swims:
        _stroke(d, look, direction, pose, cx, sh, True)
        if direction != "side":
            _stroke(d, look, direction, pose, cx, sh, False)
    elif not pose.hands:
        pass
    elif direction == "side":
        ax = cx + 3 + (3 if pose.cast >= 2 else 0) + pose.arm * 2
        ay = hand - (6 if pose.cast >= 1 else 0)
        _rect(d, cx, sh + 1, ax, ay - 1, look.robe_light)
        _hand(d, look, ax, ay, 2, look.right_ring)
        _draw_weapon(img, d, look, ax + 1, ay, pose)
    else:
        side = 1 if direction == "down" else -1
        lift = 6 if pose.cast >= 1 else 0
        lx, rx = cx - 11, cx + 8
        _rect(d, lx, sh + 1, lx + 3, hand - 1, look.robe if side > 0 else look.robe_shade)
        _rect(d, rx, sh + 1, rx + 3, hand - 1, look.robe_shade if side > 0 else look.robe)
        free = lx if side > 0 else rx
        fh = hand + pose.arm * 2
        _rect(d, free, sh + 1, free + 3, fh - 1, look.robe if side > 0 else look.robe_shade)
        _hand(d, look, free, fh, 3, look.left_ring)
        sx = rx + 1 if side > 0 else lx
        _hand(d, look, sx, hand - lift, 3, look.right_ring)
        _draw_weapon(img, d, look, sx + (2 if side > 0 else -1), hand - lift, pose)

    _draw_hat(img, d, look, direction, ht, cx)
    if direction == "up" and swims:         # zezadu leží hůl i přes kápi
        _slung(img, look, cx + BACK["up"][0], BACK["up"][1] + b, BACK["up"][2], pose)
    elif direction == "up" and pose.stow >= 0.0:
        _stow(img, d, look, direction, pose, cx, sh)
    return outline(_shade(img, look), "black")


def _death_frames(base: Image.Image, look: Look) -> list[Image.Image]:
    frames = []
    for scale in (0.8, 0.55, 0.35):
        h = max(1, int(FRAME * scale))
        squashed = base.resize((FRAME + int((1 - scale) * 16), h), Image.NEAREST)
        f = blank(FRAME, FRAME)
        f.alpha_composite(squashed.crop((0, 0, min(FRAME, squashed.width), h)), (0, FRAME - h - 1))
        frames.append(f)
    # hromádka róby s kloboukem
    pile = blank(FRAME, FRAME)
    d = ScaledDraw(pile, K)
    d.ellipse([10, 38, 38, 46], fill=c(look.robe))
    d.ellipse([18, 39, 38, 46], fill=c(look.robe_shade))
    if look.hat == "wizard":
        _poly(d, [(20, 39), (33, 39), (30, 28), (36, 25)], look.hat_color)
        _rect(d, 20, 38, 33, 39, look.hat_band)
    if look.weapon == "staff":
        _rect(d, 5, 43, 19, 44, "bark")
        _rect(d, 3, 42, 6, 45, look.gem)
    frames.append(outline(pile, "black"))
    return frames


ANIMS = {
    # jméno: (snímky, fps, smyčka)
    "idle": (4, 4.0, True),
    "walk": (6, 10.0, True),
    "cast": (4, 12.0, False),
    "hit": (3, 12.0, False),
    "death": (4, 7.0, False),
}
SWIM = {"swim": (8, 9.0, True), "tread": (8, 7.0, True), "stow": (5, 11.0, False)}      # umí jen hráč (D-277)


def character_sheet(look: Look, swims: bool = False) -> tuple[Image.Image, dict]:
    rows: list[list[Image.Image]] = []
    meta = {"frame_size": [FRAME, FRAME], "directions": DIRECTIONS, "animations": {}}
    row = 0
    for anim, (count, fps, loop) in {**ANIMS, **(SWIM if swims else {})}.items():
        meta["animations"][anim] = {"row": row, "frames": count, "fps": fps, "loop": loop}
        for direction in DIRECTIONS:
            if anim == "idle":
                frames = [draw(look, direction, Pose(bob=0)), draw(look, direction, Pose(bob=0)),
                          draw(look, direction, Pose(bob=1)), draw(look, direction, Pose(bob=1, blink=True))]
            elif anim == "walk":
                frames = [draw(look, direction, Pose(step=-1, arm=1, sway=1)),
                          draw(look, direction, Pose(step=-1, arm=1, bob=1, sway=1)),
                          draw(look, direction, Pose(step=0, arm=0, sway=0)),
                          draw(look, direction, Pose(step=1, arm=-1, sway=-1)),
                          draw(look, direction, Pose(step=1, arm=-1, bob=1, sway=-1)),
                          draw(look, direction, Pose(step=0, arm=0, sway=0))]
            elif anim == "cast":
                frames = [draw(look, direction, Pose(cast=1, bob=1)), draw(look, direction, Pose(cast=2)),
                          draw(look, direction, Pose(cast=3, lean=1)), draw(look, direction, Pose(cast=1))]
            elif anim == "swim":
                frames = [draw(look, direction, Pose(swim=i / count, bob=int(i % 4 > 1))) for i in range(count)]
            elif anim == "tread":
                frames = [draw(look, direction, Pose(tread=i / count, bob=int(2 <= i < 6))) for i in range(count)]
            elif anim == "stow":
                frames = [draw(look, direction, Pose(stow=(i + 0.5) / count)) for i in range(count)]
            elif anim == "hit":
                hurt = draw(look, direction, Pose(lean=-2, squint=True))
                frames = [flash(hurt, "white"), recolor(hurt, {look.robe: "red", look.robe_shade: "wine"}),
                          draw(look, direction, Pose(lean=-1, squint=True))]
            else:
                frames = _death_frames(draw(look, direction, Pose()), look)
            rows.append(frames)
            row += 1
    return sheet(rows), meta


def build_character(name: str, look: Look) -> None:
    img, meta = character_sheet(look, name == "player")
    img.save(out(f"sprites/characters/{name}.png"))
    out(f"sprites/characters/{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8", newline="\n")


LOOKS: dict[str, Look] = {
    # hráč: mág v kápi (vlastní design)
    "player": Look(robe="denim", robe_light="sky", robe_shade="navy", trim="gold", hat="hood", hat_color="violet",
                   hat_shade="plum", hair="bark", gem="cyan"),
    # NPC
    "npc_elder": Look(robe="slate", robe_light="dusk", robe_shade="night", hat="hood", hat_color="moss",
                      hat_shade="forest", beard="mist", hair="mist", gem="lime"),
    "npc_smith": Look(robe="clay", robe_light="rust", robe_shade="umber", trim="ash", hat="none", weapon="hammer", uniform="apron",
                      skin="tan", skin_shade="rust", hair="black", beard="black"),
    "npc_villager": Look(robe="moss", robe_light="leaf", robe_shade="forest", trim="tan", hat="none", weapon="none",
                         hair="gold"),
    "npc_merchant": Look(robe="wine", robe_light="red", robe_shade="umber", trim="gold", hat="cap", hat_color="gold",
                         hat_shade="rust", weapon="none", hair="umber"),
    "npc_monk": Look(robe="bark", robe_light="clay", robe_shade="umber", trim="tan", hat="monk", hat_color="bark",
                     hat_shade="umber", weapon="book", hair="umber"),
    "npc_knight": Look(robe="ash", robe_light="mist", robe_shade="dusk", trim="brick", hat="helmet", hat_color="brick",
                       weapon="sword", boots="dusk"),
    "npc_guard": Look(robe="denim", robe_light="sky", robe_shade="navy", trim="gold", hat="kettle", weapon="spear", uniform="cloak",
                      boots="dusk", beard="bark"),
    "npc_messenger": Look(robe="moss", robe_light="leaf", robe_shade="forest", trim="tan", hat="cap",
                          hat_color="sky", hat_shade="denim", weapon="none", uniform="satchel", hair="umber"),
    "npc_baker": Look(robe="cream", robe_light="white", robe_shade="tan", trim="clay", hat="chef", weapon="none",
                      hair="umber", skin="peach"),
    "npc_teacher": Look(robe="night", robe_light="dusk", robe_shade="black", trim="gold", hat="wizard",
                        hat_color="night", hat_shade="black", hat_band="gold", weapon="book", hair="mist", beard="mist"),
    # mistryně Ada (prolog): fialová róba, vysoký klobouk se zlatou páskou, bílé vlasy, hůl s jantarem
    "npc_ada": Look(robe="violet", robe_light="orchid", robe_shade="plum", trim="gold", hat="wizard", hat_color="plum",
                    hat_shade="night", hat_band="gold", hair="mist", gem="amber", weapon="staff"),
    # obyvatelé měst a obchodníci (D-273)
    "town_man": Look(robe="rust", robe_light="tan", robe_shade="clay", trim="cream", hat="none", weapon="none", hair="umber"),
    "town_woman": Look(robe="brick", robe_light="salmon", robe_shade="wine", trim="cream", hat="hood", hat_color="cream",
                       hat_shade="tan", weapon="none", hair="rust"),
    "town_maid": Look(robe="teal", robe_light="mint", robe_shade="abyss", trim="white", hat="none", weapon="none",
                      uniform="apron", hair="clay"),
    "town_farmer": Look(robe="bark", robe_light="tan", robe_shade="umber", trim="leaf", hat="cap", hat_color="yellow",
                        hat_shade="amber", weapon="none", skin="tan", skin_shade="rust", hair="umber"),
    "town_porter": Look(robe="ash", robe_light="mist", robe_shade="dusk", trim="clay", hat="cap", hat_color="clay",
                        hat_shade="umber", weapon="none", uniform="satchel", hair="black", beard="umber"),
    "town_sailor": Look(robe="navy", robe_light="denim", robe_shade="night", trim="white", hat="cap", hat_color="red",
                        weapon="none", beard="rust", hair="rust"),
    "town_noble": Look(robe="violet", robe_light="orchid", robe_shade="plum", trim="gold", hat="cap", hat_color="wine",
                       hat_shade="umber", weapon="none", uniform="cloak", hair="umber", amulet="gold"),
    "town_lady": Look(robe="ocean", robe_light="sky", robe_shade="abyss", trim="ice", hat="none", weapon="none",
                      hair="gold", amulet="pink", cuffs="white"),
    "town_old": Look(robe="dusk", robe_light="ash", robe_shade="slate", trim="tan", hat="none", weapon="staff", gem="bark",
                     hair="white", beard="white"),
    "town_scholar": Look(robe="navy", robe_light="denim", robe_shade="night", trim="cream", hat="cap", hat_color="night",
                         hat_shade="black", weapon="book", hair="bark"),
    "vendor_armorer": Look(robe="dusk", robe_light="ash", robe_shade="slate", trim="brick", hat="kettle", weapon="hammer",
                           uniform="apron", skin="tan", skin_shade="rust", beard="rust", hair="rust", cuffs="ash"),
    "vendor_wands": Look(robe="ocean", robe_light="cyan", robe_shade="abyss", trim="yellow", hat="wizard", hat_color="teal",
                         hat_shade="abyss", hat_band="yellow", weapon="staff", gem="yellow", staff_rank=3, beard="mist", hair="mist"),
    "vendor_jewels": Look(robe="plum", robe_light="violet", robe_shade="night", trim="yellow", hat="cap", hat_color="yellow",
                          hat_shade="gold", weapon="none", hair="black", amulet="cyan", right_ring="red", left_ring="lime"),
    "vendor_miner": Look(robe="umber", robe_light="bark", robe_shade="black", trim="amber", hat="kettle", weapon="axe",
                         skin="tan", skin_shade="rust", hair="black", beard="black"),
    "vendor_smuggler": Look(robe="night", robe_light="slate", robe_shade="black", trim="wine", hat="hood", hat_color="slate",
                            hat_shade="night", mask="wine", weapon="none", uniform="satchel", right_ring="gold"),
    "vendor_alchemist": Look(robe="moss", robe_light="lime", robe_shade="forest", trim="orchid", hat="hood", hat_color="violet",
                             hat_shade="plum", weapon="none", uniform="satchel", hair="orchid"),
    # humanoidní nepřátelé
    "enemy_skeleton": Look(robe="night", robe_light="slate", robe_shade="black", trim="ash", hat="none",
                           skin="mist", skin_shade="ash", hair="mist", eyes="sockets", weapon="sword", boots="ash"),
    "enemy_goblin": Look(robe="bark", robe_light="clay", robe_shade="umber", trim="rust", hat="none", skin="leaf",
                         skin_shade="moss", hair="forest", ears=True, eyes="glow", weapon="axe"),
    "enemy_bandit": Look(robe="umber", robe_light="bark", robe_shade="black", trim="clay", hat="hood",
                         hat_color="night", hat_shade="black", mask="wine", weapon="sword"),
}


ROBE_COLORS = [
    ("denim", "sky", "navy"), ("moss", "leaf", "forest"), ("ocean", "cyan", "abyss"),
    ("plum", "orchid", "night"), ("clay", "gold", "umber"), ("wine", "red", "night"),
]


def equipment_sheets() -> list[str]:
    """Pack independent changes for each equipment slot, including erasure masks."""
    look = LOOKS["player"]
    base, _ = character_sheet(look, True)
    width, height = base.size
    tiers = list(TIER_COLORS)
    outputs = []
    for slot in ("armor", "wand", "helmet", "boots", "gloves", "amulet", "ring1", "ring2"):
        style_count = EQUIPMENT_STYLES if slot in ("armor", "wand") else 1
        for style in range(style_count):
            atlas = blank(width * (len(tiers) + 1), height * 2)
            for column, tier in enumerate([None, *tiers]):
                if tier is None:
                    if slot == "armor":
                        variant = replace(look, robe="clay", robe_light="tan", robe_shade="umber", trim="bark")
                    elif slot == "wand":
                        variant = replace(look, weapon="none")
                    else:
                        continue
                else:
                    rank = tiers.index(tier)
                    color = TIER_COLORS[tier]
                    if slot == "armor":
                        robe, light, shade = ROBE_COLORS[rank]
                        variant = replace(look, robe=robe, robe_light=light, robe_shade=shade,
                                          trim="gold" if rank >= 4 or rank == 0 else color,
                                          armor_rank=rank if not style else rank + 1, equipment_style=style)
                    elif slot == "wand":
                        variant = replace(look, gem="cyan" if rank == 0 else color, staff_rank=rank, equipment_style=style)
                    elif slot == "helmet":
                        variant = replace(look, hat="kettle" if rank <= 1 else "helmet", hat_color=color)
                    else:
                        key = {"boots": "boots", "gloves": "cuffs", "amulet": "amulet",
                               "ring1": "right_ring", "ring2": "left_ring"}[slot]
                        variant = replace(look, **{key: color})
                image, _ = character_sheet(variant, True)
                difference = ImageChops.difference(base, image)
                mask = difference.getchannel(0)
                for channel in difference.split()[1:]:
                    mask = ImageChops.lighter(mask, channel)
                mask = mask.point([0] + [255] * 255)
                white = Image.new("RGBA", base.size, c("white"))
                atlas.paste(image, (column * width, 0), mask)
                atlas.paste(white, (column * width, height), mask)
            suffix = f"_{style}" if style else ""
            path = f"sprites/characters/equipment_{slot}{suffix}.png"
            atlas.save(out(path))
            outputs.append(path)
    return outputs


def equipment_icons() -> str:
    """Inventářové kresby celých předmětů ve stejných barvách a stylech jako postava."""
    rows = [(slot, style) for slot in ("armor", "wand") for style in range(EQUIPMENT_STYLES)]
    rows += [(slot, 0) for slot in ("helmet", "boots", "gloves", "amulet", "ring")]
    size = 48
    atlas = blank(size * len(TIER_COLORS), size * len(rows))
    for row, (slot, style) in enumerate(rows):
        for rank, (tier, color) in enumerate(TIER_COLORS.items()):
            img = blank(size, size)
            d = ImageDraw.Draw(img)
            if slot == "wand":
                look = replace(LOOKS["player"], gem="cyan" if rank == 0 else color,
                               staff_rank=rank, equipment_style=style)
                _draw_staff(img, d, look, 23, 35, Pose())
            elif slot == "armor":
                robe, light, shade = ROBE_COLORS[rank]
                _poly(d, [(16, 8), (31, 8), (37, 15), (33, 24), (38, 40),
                          (9, 40), (14, 24), (10, 15)], robe)
                _poly(d, [(16, 8), (21, 8), (19, 37), (10, 39), (16, 22)], light)
                _poly(d, [(29, 9), (34, 13), (31, 25), (37, 39), (28, 39)], shade)
                _rect(d, 12, 38, 35, 40, "gold" if rank >= 4 or rank == 0 else color)
                _rect(d, 15, 23, 32, 25, "gold" if rank >= 4 or rank == 0 else color)
                _rect(d, 22, 23, 25, 26, "yellow")
                if rank >= 2:
                    _poly(d, [(17, 12), (31, 12), (27, 21), (20, 21)], "gold" if rank >= 4 else "ash")
                if style == 1:
                    _poly(d, [(18, 30), (29, 28), (23, 36)], "leaf")
                elif style == 2:
                    _poly(d, [(23, 27), (28, 32), (23, 37), (18, 32)], "ice")
                elif style == 3:
                    _rect(d, 17, 32, 30, 34, "gold")
                    for x in (18, 23, 28):
                        _rect(d, x, 29, x + 1, 32, "cream")
                elif style == 4:
                    _poly(d, [(13, 30), (32, 27), (32, 34), (14, 37)], "plum")
                    _rect(d, 22, 30, 25, 32, "ice")
                elif style == 5:
                    for x in (17, 23, 29):
                        _poly(d, [(x - 2, 36), (x, 28), (x + 3, 36)], "orange")
            elif slot == "helmet":
                _poly(d, [(12, 30), (12, 17), (17, 12), (29, 12), (35, 17), (35, 30)], color)
                _rect(d, 8, 24, 39, 28, "ash" if rank >= 2 else color)
                _rect(d, 17, 27, 30, 30, "black")
                if rank >= 2:
                    _rect(d, 12, 29, 16, 34, color)
                    _rect(d, 31, 29, 35, 34, color)
                _rect(d, 17, 14, 29, 15, "mist")
            elif slot == "boots":
                for x in (11, 25):
                    _rect(d, x, 13, x + 8, 30, color)
                    _rect(d, x, 27, x + 11, 34, color)
                    _rect(d, x, 33, x + 11, 35, "bark")
                    _rect(d, x + 1, 15, x + 7, 17, "ash")
            elif slot == "gloves":
                for x in (10, 25):
                    _poly(d, [(x + 2, 14), (x + 9, 14), (x + 11, 22), (x + 9, 27),
                              (x + 9, 34), (x + 1, 34), (x + 1, 24), (x - 1, 20)], color)
                    _rect(d, x + 1, 29, x + 9, 32, "ash")
            elif slot == "amulet":
                _poly(d, [(9, 11), (23, 24), (38, 11), (38, 16), (23, 31), (9, 16)], "gold")
                _poly(d, [(23, 23), (30, 30), (23, 38), (16, 30)], "umber")
                _poly(d, [(23, 25), (28, 30), (23, 35), (18, 30)], color)
            else:
                d.ellipse((14, 19, 33, 37), outline=c("gold"), width=4)
                _poly(d, [(23, 11), (31, 17), (23, 25), (16, 17)], color)
                _px(img, 22, 15, "cream")
            atlas.alpha_composite(outline(img), (rank * size, row * size))
    path = "sprites/characters/equipment_icons.png"
    atlas.save(out(path))
    return path


def build_familiar() -> str:
    frames = []
    for wing_y, body_y in ((7, 0), (12, 1), (18, 2)):
        img = blank(32, 32)
        d = ImageDraw.Draw(img)
        for side in (-1, 1):
            d.polygon([(16, 13 + body_y), (16 + side * 13, wing_y),
                       (16 + side * 10, wing_y + 7), (16 + side * 5, 23 + body_y)], fill=c("violet"))
            d.line([(16 + side * 11, wing_y + 2), (16 + side * 5, 16 + body_y)], fill=c("orchid"), width=2)
        d.polygon([(11, 19 + body_y), (20, 19 + body_y), (17, 26 + body_y),
                   (14, 26 + body_y)], fill=c("plum"))
        d.ellipse((9, 8 + body_y, 22, 23 + body_y), fill=c("dusk"))
        d.polygon([(9, 12 + body_y), (9, 6 + body_y), (14, 10 + body_y)], fill=c("dusk"))
        d.polygon([(22, 12 + body_y), (22, 6 + body_y), (17, 10 + body_y)], fill=c("dusk"))
        d.ellipse((10, 11 + body_y, 16, 17 + body_y), fill=c("mist"))
        d.ellipse((15, 11 + body_y, 21, 17 + body_y), fill=c("mist"))
        d.rectangle((12, 13 + body_y, 13, 14 + body_y), fill=c("black"))
        d.rectangle((18, 13 + body_y, 19, 14 + body_y), fill=c("black"))
        d.polygon([(14, 16 + body_y), (17, 16 + body_y), (15, 20 + body_y)], fill=c("amber"))
        frames.append(outline(img, "black"))
    path = "sprites/characters/familiar_owl.png"
    sheet([frames]).save(out(path))
    return path


def build_all() -> list[str]:
    built = []
    for name, look in LOOKS.items():
        build_character(name, look)
        built.append(f"sprites/characters/{name}.png")
    built.extend(equipment_sheets())
    built.append(equipment_icons())
    built.append(build_familiar())
    return built


if __name__ == "__main__":
    for p in build_all():
        print(p)

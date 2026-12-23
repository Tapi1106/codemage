"""Modely království a krajiny (D-223): domy podle stylu království, hradby, věže, brány, velké hrady,
katedrály, radnice, venkovské stavby, pole, sady a vzdálená scenérie (pohoří, hrady na obzoru).

Spuštění: python tools/art/kingdom_models.py   → game/assets/models/*.glb
Styly: river (Město Funkcí – hrázděné domy, červené tašky), slate (Citadela Tříd – kámen, břidlice),
white (Město Hlaviček – bílé omítky, modré střechy, zlaté špice), rural (vesnice – došky, dřevo).
1 jednotka = 1 políčko mapy; počátek uprostřed podstavy; průčelí domů míří na +z.
"""
from __future__ import annotations

import math
import random
import zlib

from common import out
from lowpoly import Mesh, finish, gable_ends as _gable_ends, hexc, tone
from models import chimney, door, dormer, PLASTER, TIMBER, THATCH, IRON, WOOD, WOOD_DARK, STONE_DARK

STYLES = {
    "river": dict(stone=hexc("#b9a88c"), top=hexc("#d2c3a6"), base=hexc("#8a7c69"),
                  plaster=["#efe0bd", "#ead2a8", "#f3e8d0", "#e0c398", "#f0d9c0"], timber=hexc("#4e3324"),
                  roof=["#b85438", "#a4472f", "#c0623e", "#9c4a36"], cone=hexc("#a4472f"), banner=hexc("#b0302a"),
                  trim=hexc("#d8c9ad"), timbered=True, window=hexc("#f2c46c"), shutter=hexc("#3b6b4f")),
    "slate": dict(stone=hexc("#8f909a"), top=hexc("#aeb0b8"), base=hexc("#62636c"),
                  plaster=["#b9b6b0", "#a9a59f", "#c4c0b8", "#9f9b95"], timber=hexc("#33313a"),
                  roof=["#4f5a73", "#5d6b8a", "#434b60", "#56627c"], cone=hexc("#3d4559"), banner=hexc("#2f4f9a"),
                  trim=hexc("#c6c7cd"), timbered=False, window=hexc("#e8c36a"), shutter=hexc("#3a4a6a")),
    "white": dict(stone=hexc("#e2dbcd"), top=hexc("#f2ede3"), base=hexc("#b9ae9a"),
                  plaster=["#f6f2e8", "#f0e7d4", "#eef0ec", "#f5ead8", "#e9e2d2"], timber=hexc("#7a5b3c"),
                  roof=["#3e6aa8", "#2f5590", "#5577b0", "#36609c"], cone=hexc("#2f5590"), banner=hexc("#2f5590"),
                  trim=hexc("#d6a943"), timbered=False, window=hexc("#f5d27a"), shutter=hexc("#2f5590")),
    "rural": dict(stone=hexc("#9c97ad"), top=hexc("#bdb8cc"), base=hexc("#777586"),
                  plaster=["#efe0bd", "#e8d6b0", "#f1e4c8"], timber=hexc("#4e3324"),
                  roof=["#c9a25a", "#b8914e", "#d1ac68"], cone=hexc("#8a4b3a"), banner=hexc("#7a8a3a"),
                  trim=hexc("#bdb8cc"), timbered=True, window=hexc("#f2c46c"), shutter=hexc("#5a6b3a")),
}
GLASS_DARK = hexc("#2b2433")
DOOR = hexc("#6b4430")


def shade(c, k):
    return tuple(min(1.0, x * k) for x in c)


# ---------------------------------------------------------------- domy

def _windows(m: Mesh, st: dict, w: float, d: float, y: float, h: float, rnd, front=True, sides=True, lit=0.5, shift=0.0):
    """Řada oken v patře na průčelí (+z) a bocích."""
    cols = max(2, int(w / 0.75))
    for i in range(cols):
        x = w * ((i + 0.5) / cols - 0.5)
        if front:
            _window(m, st, x, y + h * 0.3, d / 2 + shift + 0.01, 0.36, h * 0.42, rnd.random() < lit, "z")
    if sides:
        rows = max(1, int(d / 0.95))
        for i in range(rows):
            z = d * ((i + 0.5) / rows - 0.5) + shift
            for sx in (-1, 1):
                _window(m, st, sx * (w / 2 + 0.01), y + h * 0.3, z, 0.32, h * 0.4, rnd.random() < lit * 0.6, "x", sx)


def _window(m: Mesh, st, x, y, z, ww, wh, lit, axis, sx=1):
    glass = st["window"] if lit else GLASS_DARK
    frame = st["timber"] if st["timbered"] else st["trim"]
    if axis == "z":
        m.box(x, y, z, ww, wh, 0.04, glass)
        m.box(x, y - 0.05, z + 0.03, ww + 0.12, 0.06, 0.1, frame)
        m.box(x, y + wh, z + 0.02, ww + 0.1, 0.05, 0.06, frame)
        m.box(x, y, z + 0.025, 0.035, wh, 0.02, frame)
        if lit and st["timbered"]:                              # truhlík s květinami
            m.box(x, y - 0.1, z + 0.11, ww + 0.08, 0.09, 0.12, shade(frame, 1.5))
            for k in range(4):
                m.box(x + (k - 1.5) * ww * 0.27, y - 0.02, z + 0.11 + 0.02 * (k % 2), ww * 0.2, 0.07, 0.08,
                      hexc(("#d8402e", "#5f9a3a", "#f2d05a", "#5f9a3a")[k]))
        if st is STYLES["slate"]:
            for dx in (-1, 1):                                  # kamenné ostění
                m.box(x + dx * (ww / 2 + 0.03), y, z + 0.02, 0.06, wh, 0.06, frame)
        else:
            for dx in (-1, 1):
                m.box(x + dx * (ww / 2 + 0.07), y, z + 0.02, 0.11, wh, 0.03, st["shutter"])
    else:
        m.box(x, y, z, 0.04, wh, ww, glass)
        m.box(x + sx * 0.03, y - 0.05, z, 0.1, 0.06, ww + 0.12, frame)
        m.box(x + sx * 0.02, y + wh, z, 0.06, 0.05, ww + 0.1, frame)
        for dz in (-1, 1):
            m.box(x + sx * 0.02, y, z + dz * (ww / 2 + 0.025), 0.05, wh, 0.05, frame)


def _back_window(m: Mesh, st, x, y, z, ww, wh, lit) -> None:
    """Okno v zadní stěně (−z ven)."""
    part = Mesh()
    _window(part, st, 0, 0, 0, ww, wh, lit, "z")
    m.merge(part, offset=(x, y, z), rot_y=180)


def _timber_frame(m: Mesh, st, w, d, y0, y1, shift=0.0, gap=None):
    """Hrázdění. gap = (y zdola, y shora) výška oken, kterou střední sloupek přeskočí; vzpěry jsou jen v rozích."""
    if not st["timbered"]:
        return
    t = st["timber"]
    hw, hd = w / 2 + 0.012, d / 2 + 0.012
    front = hd + shift
    h = y1 - y0
    for x in (-w / 2, w / 2):
        m.beam((x, y0, front), (x, y1, front), 0.08, t)
    for a, b in ([(y0, gap[0]), (gap[1], y1)] if gap else [(y0, y1)]):
        m.beam((0, a, front), (0, b, front), 0.08, t)
    m.beam((-w / 2, y1 - 0.04, front), (w / 2, y1 - 0.04, front), 0.09, t)
    m.beam((-w / 2, y0 + 0.04, front), (w / 2, y0 + 0.04, front), 0.09, t)
    for sx in (-1, 1):
        m.beam((sx * w / 2, y0 + h * 0.24, front), (sx * (w / 2 - h * 0.2), y0 + 0.04, front), 0.06, t)
        for z in (-d / 2 + shift, d / 2 + shift):
            m.beam((sx * hw, y0, z), (sx * hw, y1, z), 0.08, t)
        m.beam((sx * hw, y1 - 0.04, -d / 2 + shift), (sx * hw, y1 - 0.04, d / 2 + shift), 0.08, t)
        m.beam((sx * hw, y0 + 0.04, -d / 2 + shift), (sx * hw, y0 + 0.04, d / 2 + shift), 0.08, t)
        for sz in (-1, 1):
            m.beam((sx * hw, y0 + h * 0.24, sz * d / 2 + shift), (sx * hw, y0 + 0.04, sz * (d / 2 - h * 0.2) + shift), 0.06, t)


def _stepped_gable(m: Mesh, st, w, z, y, rise, color):
    """Stupňovitý štít (Město Hlaviček) na průčelí."""
    steps = 4
    for i in range(steps):
        frac = 1 - i / steps
        sw = w * frac
        m.box(0, y + rise * i / steps, z, sw, rise / steps + 0.02, 0.22, color)
        m.box(0, y + rise * (i + 1) / steps, z, sw + 0.06, 0.05, 0.26, st["trim"])
    m.cylinder(0, y + rise + 0.05, z, 0.07, 0.45, st["trim"], sides=6, r_top=0.0)


def kingdom_house(style: str, v: int) -> Mesh:
    """Městský dům 3×3 políčka; průčelí na +z. Varianty: 0 úzký štít do ulice, 1 vysunutá patra, 2 široký s vikýři,
    3 obchod s podloubím, 4 vysoký s arkýřem, 5 nárožní s věžičkou."""
    st = STYLES[style]
    rnd = random.Random(zlib.crc32(f"{style}{v}".encode()))   # hash() se mezi běhy mění
    m = Mesh()
    plaster = hexc(st["plaster"][v % len(st["plaster"])])
    roof_c = hexc(st["roof"][v % len(st["roof"])])
    w, d = [(2.35, 2.75), (2.55, 2.7), (2.85, 2.5), (2.75, 2.7), (2.3, 2.6), (2.6, 2.6)][v]
    floors = [2, 3, 2, 2, 3, 3][v]
    if style == "rural":
        floors = min(floors, 2)
    ground, upper = 2.15, 1.45 if style != "slate" else 1.5      # do přízemí se vejde postava 1,75 m (D-259)
    base_h = 0.3
    wall_h = ground + upper * (floors - 1)
    m.box(0, 0, 0, w + 0.12, base_h, d + 0.12, st["base"], top=st["top"])
    y = base_h
    jetty = 0.0
    for f in range(floors):
        fh = upper if f else ground
        ww, dd = w, d
        front_shift = 0.0
        if v == 1 and f > 0:
            jetty = 0.16 * f
            front_shift = jetty / 2
            dd = d + jetty
        body = plaster if not (style == "slate" and f == 0) else st["stone"]
        if v == 3 and f == 0:
            # podloubí: sloupy a stín pod klenbou
            m.box(0, y, -0.35, ww, fh, dd - 0.7, shade(plaster, 0.75))
            for x in (-ww / 2 + 0.12, -ww / 6, ww / 6, ww / 2 - 0.12):
                m.box(x, y, dd / 2 - 0.15, 0.2, fh, 0.24, st["stone"], top=st["top"])
            m.box(0, y + fh - 0.18, dd / 2 - 0.15, ww, 0.2, 0.26, st["stone"])
            back = -0.35 + (dd - 0.7) / 2 + 0.01
            door(m, 0, y, back, 0.74, 1.88, DOOR, st["timber"])
            for x in (-0.92, 0.92):                             # výkladce s pultem
                m.box(x, y + 0.95, back, 0.62, 0.78, 0.04, st["window"])
                for dx in (-0.33, 0.0, 0.33):
                    m.box(x + dx, y + 0.92, back + 0.02, 0.05, 0.84, 0.05, st["timber"])
                m.box(x, y + 1.73, back + 0.02, 0.74, 0.07, 0.07, st["timber"])
                m.box(x, y + 0.86, back + 0.12, 0.78, 0.06, 0.3, shade(st["timber"], 1.4))
                for dx in (-0.25, 0.25):
                    m.beam((x + dx, y + 0.6, back), (x + dx, y + 0.86, back + 0.22), 0.05, st["timber"])
            for a, b in ((-ww / 2 + 0.12, -ww / 6), (-ww / 6, ww / 6), (ww / 6, ww / 2 - 0.12)):   # náběhy oblouků
                m.beam((a + 0.06, y + fh - 0.46, dd / 2 - 0.15), (a + 0.36, y + fh - 0.12, dd / 2 - 0.15), 0.17, st["stone"])
                m.beam((b - 0.06, y + fh - 0.46, dd / 2 - 0.15), (b - 0.36, y + fh - 0.12, dd / 2 - 0.15), 0.17, st["stone"])
        else:
            m.box(0, y, front_shift, ww, fh, dd, body)
            _windows(m, st, ww, dd, y, fh, rnd, front=not (f == 0), sides=True, shift=front_shift)
            if f == 0:
                door_x = rnd.choice([-0.55, 0.0, 0.55])
                door(m, door_x, y, dd / 2 + 0.01, 0.74, 1.88, shade(DOOR, (0.85, 1.0, 1.15)[v % 3]),
                     st["timber"] if st["timbered"] else st["trim"], step=st["top"])
                for x in ((-0.85, 0.85) if door_x == 0 else (-door_x * 1.1,)):
                    _window(m, st, x, y + 0.85, dd / 2 + 0.01, 0.4, 0.7, rnd.random() < 0.6, "z")
            taken = (y, y + 1.98) if f == 0 and door_x == 0 else (y + fh * 0.26, y + fh * 0.78)
            _timber_frame(m, st, ww, dd, y, y + fh, front_shift, taken if f or door_x == 0 else None)
        # římsa mezi patry, pod střechou níž, aby neprošla krytinou
        cornice = y + fh - (0.04 if f + 1 < floors else 0.17)
        m.box(0, cornice, front_shift, ww + 0.1, 0.07, dd + 0.1, st["trim"] if not st["timbered"] else shade(st["timber"], 1.2))
        if v == 1 and f + 1 < floors:                           # krakorce pod vysunutým patrem
            front = dd / 2 + front_shift
            for x in (-ww / 2 + 0.1, 0.0, ww / 2 - 0.1):
                m.beam((x, y + fh - 0.3, front - 0.02), (x, y + fh - 0.05, front + 0.15), 0.1, st["timber"])
        y += fh
        if style == "slate" and f == 0:
            # nárožní kvádry
            for sx in (-1, 1):
                for sz in (-1, 1):
                    for k in range(5):
                        m.box(sx * w / 2, base_h + 0.02 + k * 0.42, sz * d / 2, 0.18, 0.3, 0.18, st["top"])
    top_d = d + jetty
    zc = jetty / 2
    rise = {"river": 1.6, "slate": 1.85, "white": 1.45, "rural": 1.15}[style] + (0.25 if v in (0, 4) else 0.0)
    roof = Mesh()
    if v in (0, 4):
        # hřeben kolmo na ulici → štít míří do ulice
        roof.gable_roof(top_d, w, 0, rise, roof_c, overhang=0.18, thickness=0.07, steps=8, tiles=8)
        m.merge(roof, offset=(0, y, zc), rot_y=90)
        if style == "white":
            _stepped_gable(m, st, w, zc + top_d / 2 + 0.05, y, rise, plaster)
        else:
            gable = Mesh()
            _gable_ends(gable, top_d, w, 0, rise, plaster)
            m.merge(gable, offset=(0, y, zc), rot_y=90)
            _window(m, st, 0, y + rise * 0.25, zc + top_d / 2 + 0.01, 0.3, 0.38, rnd.random() < 0.5, "z")
    else:
        roof.gable_roof(w, top_d, 0, rise, roof_c, overhang=0.2, thickness=0.07, steps=8, tiles=10)
        _gable_ends(roof, w, top_d, 0, rise, plaster)
        m.merge(roof, offset=(0, y, zc))
        if v in (2, 3) or style == "river":
            for dx in ((-0.7, 0.7) if w > 2.6 else (0.0,)):
                front = zc + top_d * 0.38
                dormer(m, dx, y + rise * 0.18, front, 0.52, 0.48, 0.9, plaster, shade(roof_c, 0.85))
                _window(m, st, dx, y + rise * 0.18 + 0.12, front + 0.01, 0.24, 0.28, rnd.random() < 0.5, "z")
    if v == 4:
        # arkýř na rohu průčelí
        ox, oz = w / 2 - 0.05, d / 2 - 0.05
        low = base_h + ground + 0.25
        m.cylinder(ox, low, oz, 0.38, y + 0.35 - low, plaster, sides=8)
        m.cylinder(ox, y + 0.35, oz, 0.48, 1.1, roof_c, sides=8, r_top=0.0)
        m.cylinder(ox, y + 0.29, oz, 0.42, 0.07, st["trim"], sides=8)
        m.cylinder(ox, low - 0.4, oz, 0.1, 0.4, st["stone"], sides=8, r_top=0.42)
        for k in range(floors - 1):
            for a in (math.pi / 8, 3 * math.pi / 8):
                part = Mesh()
                _window(part, st, 0, low + 0.3 + k * upper, 0.0, 0.2, 0.55, k == 0, "x", 1)
                m.merge(part, offset=(ox + math.cos(a) * 0.355, 0, oz + math.sin(a) * 0.355), rot_y=-math.degrees(a))
    if v == 5:
        # schodišťová věžička
        tx, tz = -w / 2 - 0.1, -d / 4
        th = base_h + wall_h + 0.9
        m.cylinder(tx, 0, tz, 0.5, th, st["stone"] if style != "river" else plaster, sides=8)
        m.cylinder(tx, th, tz, 0.62, 1.4, st["cone"], sides=8, r_top=0.0)
        for k in range(floors):
            m.box(tx - 0.46, 1.5 + k * upper, tz, 0.05, 0.42, 0.16, GLASS_DARK)
            m.box(tx - 0.47, 1.43 + k * upper, tz, 0.09, 0.07, 0.26, st["top"])
    # komín
    cx = rnd.choice([-w / 3, w / 3])
    chimney(m, cx, zc - top_d / 4, y + 0.2, y + rise + 0.45, 0.32, st["base"], st["top"])
    if v == 0:                                                  # kladka na půdu
        hoist = y + rise * 0.72
        m.box(0, hoist, zc + top_d / 2 + 0.22, 0.08, 0.08, 0.5, st["timber"])
        m.cylinder(0, hoist - 0.12, zc + top_d / 2 + 0.38, 0.05, 0.1, IRON, sides=6)
        m.box(0, hoist - 0.62, zc + top_d / 2 + 0.38, 0.02, 0.52, 0.02, hexc("#c9b48a"))
    if v == 3:                                                  # vývěsní štít obchodu
        m.box(w / 2 - 0.12, base_h + ground + 0.52, d / 2 + 0.3, 0.05, 0.05, 0.6, IRON)
        m.box(w / 2 - 0.12, base_h + ground + 0.12, d / 2 + 0.36, 0.05, 0.36, 0.36, st["banner"])
        m.box(w / 2 - 0.12, base_h + ground + 0.22, d / 2 + 0.36, 0.07, 0.16, 0.16, st["trim"])
    if style == "white" and v in (1, 2, 5):
        m.cylinder(0, y + rise - 0.02, zc, 0.04, 0.5, st["trim"], sides=4, r_top=0.0)
    return m


# ---------------------------------------------------------------- opevnění

def kwall(style: str) -> Mesh:
    """Vysoká hradba 1 políčko: ochoz, cimbuří s prolukami, zkosená patka, kvádry."""
    st = STYLES[style]
    m = Mesh()
    h = 4.2
    m.box(0, 0, 0, 1.02, 0.6, 1.5, st["base"], top=st["stone"])
    m.box(0, 0.6, 0, 1.02, h - 0.6, 1.2, st["stone"], top=st["top"])
    for k in range(7):
        y = 0.75 + k * 0.5
        off = 0.25 if k % 2 else -0.05
        for x in (-0.25 + off, 0.25 + off):
            if -0.5 < x < 0.5:
                for side in (-0.61, 0.61):
                    m.box(x, y, side, 0.46, 0.42, 0.04, shade(st["stone"], 0.92 + 0.12 * ((k + int(x * 4)) % 2)))
    m.box(0, h, 0, 1.02, 0.12, 1.34, st["top"])
    for side in (-0.55, 0.55):
        m.box(-0.25, h + 0.12, side, 0.42, 0.58, 0.24, st["stone"], top=st["top"])
    m.box(0.25, h + 0.12, 0.55, 0.12, 0.25, 0.24, st["stone"])
    m.box(0, h + 0.05, 0, 1.0, 0.06, 0.8, hexc("#7a6a58"))
    return m


def ktower(style: str) -> Mesh:
    """Okrouhlá hradební věž 3×3 s kuželovou střechou (slate: plochá s cimbuřím a praporem)."""
    st = STYLES[style]
    m = Mesh()
    r, h = 1.35, 7.2
    m.cylinder(0, 0, 0, r + 0.2, 1.0, st["base"], sides=12, r_top=r, top=st["stone"])
    m.cylinder(0, 1.0, 0, r, h - 1.0, st["stone"], sides=12, top=st["top"])
    m.cylinder(0, h - 0.3, 0, r + 0.18, 0.5, st["top"], sides=12)
    for i in range(12):
        a = i / 12 * math.tau
        if i % 2 == 0:
            m.box(math.cos(a) * (r + 0.02), h + 0.2, math.sin(a) * (r + 0.02), 0.34, 0.5, 0.34, st["stone"], top=st["top"])
    for y in (2.4, 4.2, 5.8):
        for a in (0.4, 2.5, 4.4):
            m.box(math.cos(a) * r, y, math.sin(a) * r, 0.1 if abs(math.sin(a)) > 0.7 else 0.14, 0.5, 0.1, GLASS_DARK)
    if style == "slate":
        m.cylinder(0, h + 0.2, 0, 0.9, 1.4, st["stone"], sides=8, top=st["top"])
        m.cylinder(0, h + 1.6, 0, 1.0, 1.2, st["cone"], sides=8, r_top=0.0)
        m.box(0, h + 2.7, 0, 0.05, 1.2, 0.05, IRON)
        m.box(0.28, h + 3.4, 0, 0.5, 0.35, 0.02, st["banner"])
    else:
        # střecha stojí uvnitř cimbuří (D-255: dřív skrz ni zuby prorůstaly)
        m.cylinder(0, h + 0.15, 0, r - 0.2, 2.9 if style == "white" else 2.4, st["cone"], sides=12, r_top=0.0)
        tip = h + (3.05 if style == "white" else 2.55)
        m.cylinder(0, tip - 0.15, 0, 0.06, 0.8, st["trim"], sides=4, r_top=0.0)
        if style == "white":
            m.blob(0, tip + 0.1, 0, 0.12, st["trim"], 3)
    return m


def gatehouse(style: str) -> Mesh:
    """Hlavní městská brána 3 políčka široká (průchod podél z): dvě hranolové věže, oblouk, mříž, erb."""
    st = STYLES[style]
    m = Mesh()
    for x in (-1.25, 1.25):
        m.box(x, 0, 0, 1.0, 6.4, 1.8, st["stone"], top=st["top"])
        m.box(x, 0, 0, 1.15, 0.7, 1.95, st["base"])
        for dz in (-0.7, 0.7):
            m.box(x, 6.4, dz, 1.0, 0.5, 0.4, st["stone"])
        roof = Mesh().gable_roof(1.1, 1.9, 0, 1.3, st["cone"], overhang=0.1, steps=4)
        if style != "slate":
            m.merge(roof, offset=(x, 6.4, 0))
        for y in (2.5, 4.3):
            m.box(x, y, 0.91, 0.14, 0.5, 0.04, GLASS_DARK)
    m.box(0, 3.0, 0, 1.5, 3.0, 1.7, st["stone"], top=st["top"])
    for x in (-0.55, 0.55):
        m.beam((x, 3.0, 0.86), (x * 0.4, 3.35, 0.86), 0.2, st["top"])
    m.box(0, 3.3, 0.86, 0.6, 0.2, 0.06, st["top"])
    for x in (-0.5, -0.25, 0.0, 0.25, 0.5):
        m.box(x, 2.0, 0.4, 0.06, 1.0, 0.06, IRON)
    m.box(0, 2.55, 0.4, 1.2, 0.06, 0.06, IRON)
    m.box(0, 4.3, 0.87, 0.7, 0.85, 0.05, st["banner"])
    m.box(0, 4.55, 0.9, 0.3, 0.3, 0.03, st["trim"])
    for x in (-0.45, 0.45):
        m.box(x, 6.0, 0, 0.35, 0.45, 1.7, st["stone"])
    return m


# ---------------------------------------------------------------- velké stavby

def grand_castle(style: str) -> Mesh:
    """Hrad na kopci (21×17 políček): obvodový palác, donjon, věže. Každý styl má jinou siluetu."""
    st = STYLES[style]
    m = Mesh()
    stone, top, roof = st["stone"], st["top"], st["cone"]
    m.box(0, 0, 0, 21.5, 0.6, 17.5, st["base"], top=stone)   # podstava širší než hradby (D-255)
    # hradby kolem nádvoří
    for x0, z0, x1, z1 in ((-10, -8, 10, -8), (-10, 8, 10, 8), (-10, -8, -10, 8), (10, -8, 10, 8)):
        length = math.hypot(x1 - x0, z1 - z0)
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        horiz = z0 == z1
        m.box(cx, 0.6, cz, length if horiz else 1.1, 4.6, 1.1 if horiz else length, stone, top=top)
        for k in range(int(length)):
            t = -length / 2 + k + 0.5
            if k % 2 == 0:
                m.box(cx + (t if horiz else 0), 5.2, cz + (0 if horiz else t), 0.5 if horiz else 1.15, 0.55, 1.15 if horiz else 0.5, stone, top=top)
    corner = Mesh().merge(ktower(style), scale=1.35)
    for x, z in ((-10, -8), (10, -8), (-10, 8), (10, 8)):
        m.merge(corner, offset=(x, 0.0, z))   # patky věží stojí na zemi
    # palácová křídla
    wings = {
        "river": [(-5.5, -4.5, 8.0, 5.5, 8.5), (5.0, -3.5, 7.0, 7.0, 10.0), (-6.0, 3.5, 6.0, 5.0, 7.0)],
        "slate": [(0, -4.8, 16.0, 5.0, 9.0), (-6.5, 2.0, 5.0, 8.0, 8.0), (6.5, 2.0, 5.0, 8.0, 8.0)],
        "white": [(0, -4.5, 12.0, 6.0, 10.5), (-6.5, 2.5, 5.0, 6.0, 8.5), (6.5, 2.5, 5.0, 6.0, 8.5)],
    }[style]
    for x, z, w, d, h in wings:
        m.box(x, 0.6, z, w, h, d, stone)
        m.box(x, 0.6 + h - 0.3, z, w + 0.2, 0.3, d + 0.2, top)
        r = Mesh().gable_roof(w, d, 0, 2.6 if style != "white" else 2.2, roof, overhang=0.2, steps=8, tiles=12)
        _gable_ends(r, w, d, 0, 2.6 if style != "white" else 2.2, stone)
        m.merge(r, offset=(x, 0.6 + h, z))
        for fl in range(1, int(h / 1.6)):
            for k in range(int(w / 1.2)):
                wx = x - w / 2 + 0.6 + k * 1.2
                m.box(wx, 0.6 + fl * 1.6, z + d / 2 + 0.01, 0.36, 0.7, 0.04, st["window"] if (k + fl) % 3 == 0 else GLASS_DARK)
                m.box(wx, 0.6 + fl * 1.6 - 0.06, z + d / 2 + 0.04, 0.5, 0.07, 0.1, top)
    # donjon / dominanta
    if style == "river":
        # vysoká okrouhlá věž s ochozem a barevnou helmicí (krumlovská silueta)
        m.cylinder(4.5, 0.6, 3.0, 2.0, 20.0, stone, sides=14)
        m.cylinder(4.5, 20.6, 3.0, 2.5, 0.6, top, sides=14)
        for i in range(14):
            a = i / 14 * math.tau
            m.box(4.5 + math.cos(a) * 2.4, 21.2, 3.0 + math.sin(a) * 2.4, 0.12, 1.0, 0.12, st["timber"])
        m.cylinder(4.5, 21.2, 3.0, 1.7, 2.4, hexc("#e9c26a"), sides=14)
        m.cylinder(4.5, 23.6, 3.0, 2.0, 1.4, roof, sides=14, r_top=1.2)
        m.cylinder(4.5, 25.0, 3.0, 1.2, 1.2, hexc("#e9c26a"), sides=14, r_top=0.6)
        m.cylinder(4.5, 26.2, 3.0, 0.6, 2.2, roof, sides=14, r_top=0.0)
        for y in (4, 8, 12, 16):
            for a in (0.3, 1.9, 3.5, 5.1):
                m.box(4.5 + math.cos(a) * 2.0, y, 3.0 + math.sin(a) * 2.0, 0.18, 0.9, 0.18, GLASS_DARK)
    elif style == "slate":
        # mohutný hranolový donjon s nárožními věžičkami
        m.box(0, 0.6, 1.5, 7.0, 22.0, 7.0, stone, top=top)
        for k in range(14):
            t = -3.25 + k * 0.5
            for s in (-3.4, 3.4):
                if k % 2 == 0:
                    m.box(t, 22.6, 1.5 + s, 0.45, 0.7, 0.4, stone)
                    m.box(s, 22.6, 1.5 + t, 0.4, 0.7, 0.45, stone)
        for sx in (-3.5, 3.5):
            for sz in (-2.0, 5.0):
                m.cylinder(sx, 16.0, sz, 0.9, 8.5, stone, sides=10, top=top)
                m.cylinder(sx, 24.5, sz, 1.05, 3.0, roof, sides=10, r_top=0.0)
        m.cylinder(0, 22.6, 1.5, 2.2, 6.5, roof, sides=4, r_top=0.0)
        for y in range(3, 21, 3):
            m.box(0, y, 5.03, 0.5, 1.2, 0.05, GLASS_DARK)
            m.box(3.53, y, 1.5, 0.05, 1.2, 0.5, GLASS_DARK)
    else:
        # bílý palác: štíhlé věže s modrými špicemi a zlatými makovicemi
        for x, z, rr, h in ((0, -1.0, 1.9, 24.0), (-4.0, 0.5, 1.2, 17.0), (4.0, 0.5, 1.2, 17.0), (-2.0, -5.0, 0.9, 14.0), (2.0, -5.0, 0.9, 14.0)):
            m.cylinder(x, 0.6, z, rr, h, stone, sides=12)
            m.cylinder(x, 0.6 + h - 0.2, z, rr + 0.25, 0.5, st["trim"], sides=12)
            m.cylinder(x, 0.6 + h + 0.3, z, rr + 0.15, rr * 4.2, roof, sides=12, r_top=0.0)
            m.blob(x, 0.6 + h + 0.3 + rr * 4.2, z, 0.25, st["trim"], 5)
            for y in range(3, int(h) - 1, 3):
                m.box(x, y, z + rr, 0.3, 1.1, 0.05, st["window"] if y % 2 else GLASS_DARK)
    # brána do nádvoří (+z)
    m.box(0, 0.6, 8.0, 3.2, 6.0, 1.6, stone, top=top)
    m.box(0, 0.6, 8.82, 1.8, 3.0, 0.05, hexc("#1f1a2e"))
    m.box(0, 4.2, 8.85, 1.0, 1.0, 0.04, st["banner"])
    for x in (-1.4, 1.4):
        m.box(x, 6.6, 8.0, 0.6, 0.6, 1.6, stone)
    for i in range(3):   # schody k bráně
        m.box(0, 0, 8.95 + i * 0.38, 2.6, 0.45 - i * 0.15, 0.4, st["base"], top=top)
    return m


def cathedral(style: str) -> Mesh:
    """Katedrála 9×17: trojlodí, transept, dvojvěžové průčelí (+z), růžicové okno, opěráky."""
    st = STYLES[style]
    m = Mesh()
    stone, top, roof = st["stone"], st["top"], hexc(st["roof"][1])
    m.box(0, 0, 0, 9.0, 0.5, 17.0, st["base"], top=stone)
    m.box(0, 0.5, -0.5, 5.0, 9.0, 14.0, stone)
    for sx in (-1, 1):
        m.box(sx * 3.3, 0.5, -0.5, 1.8, 5.0, 14.0, shade(stone, 0.95))
        r = Mesh().gable_roof(14.0, 1.8, 0, 1.0, shade(roof, 0.9), overhang=0.1, steps=4)
        m.merge(r, offset=(sx * 3.3, 5.5, -0.5), rot_y=90)
        for k in range(6):
            z = -6.5 + k * 2.3
            m.beam((sx * 4.5, 0.5, z), (sx * 3.0, 7.5, z), 0.35, top)
            m.box(sx * 4.25, 1.2, z + 1.1, 0.05, 2.8, 0.6, hexc("#6d5ba8") if k % 2 else hexc("#b0453b"))
            m.box(sx * 2.52, 6.0, z + 1.1, 0.05, 2.2, 0.55, hexc("#4f6fb0"))
    nave = Mesh().gable_roof(14.0, 5.0, 0, 3.4, roof, overhang=0.15, steps=10, tiles=14)
    _gable_ends(nave, 14.0, 5.0, 0, 3.4, stone)
    m.merge(nave, offset=(0, 9.5, -0.5), rot_y=90)
    # transept
    m.box(0, 0.5, -3.5, 9.0, 8.0, 3.6, stone)
    tr = Mesh().gable_roof(9.0, 3.6, 0, 2.8, roof, overhang=0.15, steps=8, tiles=10)
    _gable_ends(tr, 9.0, 3.6, 0, 2.8, stone)
    m.merge(tr, offset=(0, 8.5, -3.5))
    m.cylinder(0, 12.8, -3.5, 1.0, 5.5, roof, sides=8, r_top=0.0)
    # apsida
    m.cylinder(0, 0.5, -7.5, 2.5, 7.0, stone, sides=10)
    m.cylinder(0, 7.5, -7.5, 2.7, 2.8, roof, sides=10, r_top=0.0)
    # průčelí s věžemi
    for sx in (-1, 1):
        m.box(sx * 2.9, 0.5, 6.8, 2.6, 15.0, 2.6, stone, top=top)
        for y in (6.0, 9.0, 12.0):
            m.box(sx * 2.9, y, 8.11, 0.7, 1.8, 0.05, GLASS_DARK)
        m.box(sx * 2.9, 15.4, 6.8, 2.9, 0.4, 2.9, top)
        if style == "white":
            m.cylinder(sx * 2.9, 15.8, 6.8, 1.5, 9.0, roof, sides=8, r_top=0.0)
            m.blob(sx * 2.9, 24.9, 6.8, 0.3, st["trim"], 7)
        elif style == "slate":
            m.cylinder(sx * 2.9, 15.8, 6.8, 1.55, 7.0, roof, sides=4, r_top=0.0)
        else:
            m.cylinder(sx * 2.9, 15.8, 6.8, 1.4, 1.6, hexc("#e9c26a"), sides=8)
            m.cylinder(sx * 2.9, 17.4, 6.8, 1.6, 2.0, roof, sides=8, r_top=0.7)
            m.cylinder(sx * 2.9, 19.4, 6.8, 0.7, 4.8, roof, sides=8, r_top=0.0)
    m.box(0, 0.5, 7.4, 3.4, 10.0, 1.4, stone, top=top)
    m.cylinder(0, 7.0, 8.12, 1.25, 0.06, hexc("#b0453b"), sides=12)
    m.cylinder(0, 7.0, 8.16, 0.8, 0.06, hexc("#4f6fb0"), sides=12)
    m.box(0, 0.5, 8.12, 1.6, 3.6, 0.06, hexc("#1f1a2e"))
    m.box(0, 4.1, 8.12, 2.2, 0.35, 0.12, top)
    m.cylinder(0, 10.5, 7.4, 1.8, 2.2, stone, sides=3, r_top=0.0)
    return m


def town_hall(style: str) -> Mesh:
    """Radnice 7×5 s hodinovou věží a podloubím."""
    st = STYLES[style]
    m = Mesh()
    plaster = hexc(st["plaster"][0])
    roof = hexc(st["roof"][0])
    m.box(0, 0, 0, 7.0, 0.4, 5.0, st["base"], top=st["top"])
    m.box(0, 0.4, -0.4, 6.6, 7.0, 4.0, plaster)
    for x in (-2.8, -1.4, 0.0, 1.4, 2.8):
        m.box(x, 0.4, 1.95, 0.4, 2.4, 0.4, st["stone"], top=st["top"])
    m.box(0, 2.8, 1.95, 6.8, 0.4, 0.5, st["stone"])
    for fl in (3.6, 5.4):
        for x in (-2.4, -1.2, 0.0, 1.2, 2.4):
            _window(m, st, x, fl, 1.61, 0.45, 0.85, (x + fl) % 2 > 0.5, "z")
    r = Mesh().gable_roof(6.6, 4.0, 0, 2.4, roof, overhang=0.2, steps=8, tiles=12)
    _gable_ends(r, 6.6, 4.0, 0, 2.4, plaster)
    m.merge(r, offset=(0, 7.4, -0.4))
    m.box(0, 0.4, -0.4, 1.8, 13.5, 1.8, st["stone"], top=st["top"])
    m.cylinder(0, 10.5, 0.52, 0.65, 0.06, hexc("#f2ead0"), sides=12)
    m.box(0, 10.5, 0.58, 0.06, 0.5, 0.03, IRON)
    m.box(0.15, 10.75, 0.58, 0.4, 0.06, 0.03, IRON)
    m.box(0, 13.9, -0.4, 2.1, 0.3, 2.1, st["top"])
    m.cylinder(0, 14.2, -0.4, 1.4, 3.6, st["cone"], sides=4 if style == "slate" else 8, r_top=0.0)
    m.box(0, 17.6, -0.4, 0.05, 0.9, 0.05, IRON)
    m.box(0.25, 18.1, -0.4, 0.45, 0.3, 0.02, st["banner"])
    return m


def _turned(sides=8, **kwargs):
    """Mnohoboký válec natočený plochou (ne hranou) k +z, aby na něm mohly sedět dveře a okna."""
    part = Mesh()
    part.cylinder(0, kwargs["y"], 0, kwargs["r"], kwargs["h"], kwargs["color"], sides=sides,
                  r_top=kwargs.get("r_top"), top=kwargs.get("top"))
    return part


def fountain(style: str) -> Mesh:
    """Kašna: osmiboká nádrž s vodou, sloup s mísou a přepadající pramínky."""
    st = STYLES[style]
    water, jet = hexc("#5aa0c8"), hexc("#bfe3f2")
    m = Mesh()
    turn = math.degrees(math.pi / 8)
    body = Mesh()
    body.cylinder(0, 0, 0, 1.46, 0.14, st["base"], sides=8, top=shade(st["base"], 1.1))
    body.tube(0, 0.14, 0, 1.3, 0.5, 0.17, st["stone"], sides=8, floor=water, depth=0.14, top=st["top"])
    body.tube(0, 0.6, 0, 1.36, 0.09, 0.25, st["top"], sides=8, depth=0.07, floor=water)
    m.merge(body, rot_y=turn)
    for k in range(8):                                          # nárožní pilířky nádrže
        a = k * math.tau / 8 + math.pi / 8
        m.cylinder(math.cos(a) * 1.27, 0.1, math.sin(a) * 1.27, 0.12, 0.66, st["trim"], sides=6, top=st["top"])
    m.cylinder(0, 0.45, 0, 0.36, 0.32, st["base"], sides=8, r_top=0.24)
    m.cylinder(0, 0.77, 0, 0.17, 0.62, st["stone"], sides=8, r_top=0.14)
    m.cylinder(0, 1.06, 0, 0.21, 0.07, st["trim"], sides=8)
    m.cylinder(0, 1.39, 0, 0.16, 0.22, st["stone"], sides=8, r_top=0.56)
    m.tube(0, 1.61, 0, 0.64, 0.16, 0.1, st["top"], sides=8, floor=hexc("#7cc0e0"), depth=0.05)
    m.cylinder(0, 1.7, 0, 0.13, 0.34, st["trim"], sides=8, r_top=0.09)
    m.cylinder(0, 2.04, 0, 0.09, 0.09, st["stone"], sides=8, r_top=0.2)
    m.cylinder(0, 2.13, 0, 0.2, 0.05, st["trim"], sides=8)
    m.blob(0, 2.3, 0, 0.15, st["trim"], 9)
    for k in range(4):                                          # voda přepadá z mísy do nádrže
        a = k * math.tau / 4 + math.pi / 4
        arc = [(0.6, 1.72), (0.7, 1.75), (0.79, 1.6), (0.86, 1.2), (0.9, 0.55)]
        ring = lambda r, y, w: [(math.cos(a) * r + math.cos(a + i * math.tau / 5) * w, y,
                                 math.sin(a) * r + math.sin(a + i * math.tau / 5) * w) for i in range(5)]
        m.loft([ring(r, y, 0.03 + 0.012 * i) for i, (r, y) in enumerate(arc)], jet)
        m.cylinder(math.cos(a) * 0.9, 0.5, math.sin(a) * 0.9, 0.17, 0.035, jet, sides=7, r_top=0.1)
    return m


def _limb(m: Mesh, points, color, sides=6) -> None:
    """Zaoblený úd, látka nebo trup: [(x, y, z, poloměr x, poloměr z)] spojí uzavřenými díly."""
    ring = lambda x, y, z, rx, rz: [(x + math.cos(i / sides * math.tau) * rx, y, z + math.sin(i / sides * math.tau) * rz)
                                    for i in range(sides)]
    m.loft([ring(*p) for p in points], color)


def _plate(outline, half: float, color) -> Mesh:
    """Vypuklá deska v rovině z–y silná 2 × half (štít, čepel): outline = [(z, y)]."""
    return Mesh().loft([[(-half, y, z) for z, y in outline], [(half, y, z) for z, y in outline]], color)


def statue(style: str) -> Mesh:
    """Socha na podstavci: král s mečem (river), rytíř se štítem (slate), učená paní s knihou (white), sedlák s kosou (rural)."""
    st = STYLES[style]
    bronze = {"white": hexc("#d6c79a"), "rural": hexc("#8d8797")}.get(style, hexc("#6f8a72"))
    dark, light = shade(bronze, 0.78), shade(bronze, 1.14)
    m = Mesh()
    m.box(0, 0, 0, 1.3, 0.22, 1.3, st["base"], top=shade(st["base"], 1.1))
    m.box(0, 0.22, 0, 1.1, 0.14, 1.1, st["top"])
    m.box(0, 0.36, 0, 0.92, 0.86, 0.92, st["stone"], top=st["top"])
    for axis in range(4):                                       # vsazené desky s nápisem
        part = Mesh().box(0, 0.5, 0.465, 0.62, 0.56, 0.03, st["trim"])
        for k in range(3):
            part.box(0, 0.62 + 0.13 * k, 0.485, 0.42 - 0.1 * (k % 2), 0.035, 0.012, shade(st["base"], 0.8))
        m.merge(part, rot_y=90 * axis)
    m.box(0, 1.22, 0, 1.08, 0.12, 1.08, st["top"])
    y = 1.34
    m.cylinder(0, y, 0, 0.42, 0.06, dark, sides=8)
    y += 0.06
    skirt = style == "white"
    if skirt:
        _limb(m, [(0, y, 0, 0.34, 0.3), (0, y + 0.45, 0, 0.27, 0.24), (0, y + 0.98, 0, 0.17, 0.14)], dark, 8)
    else:
        for side in (-1, 1):
            _limb(m, [(side * 0.12, y, 0.02, 0.09, 0.09), (side * 0.12, y + 0.4, 0, 0.075, 0.08),
                      (side * 0.1, y + 0.95, 0, 0.11, 0.11)], dark)
            m.box(side * 0.12, y, 0.08, 0.15, 0.1, 0.3, dark)
        _limb(m, [(0, y + 0.55, 0, 0.27, 0.22), (0, y + 1.0, 0, 0.19, 0.15)], bronze, 8)      # suknice
    m.cylinder(0, y + 0.95, 0, 0.205, 0.07, light, sides=8)                                   # opasek
    _limb(m, [(0, y + 0.98, 0, 0.18, 0.14), (0, y + 1.25, 0, 0.235, 0.16), (0, y + 1.42, 0, 0.25, 0.14),
              (0, y + 1.5, 0, 0.1, 0.09)], bronze, 8)
    m.cylinder(0, y + 1.46, 0, 0.065, 0.12, bronze, sides=6)
    m.blob(0, y + 1.69, 0.01, 0.145, light, 3, 1.15)
    shoulder = y + 1.37

    def arm(side, elbow, hand):
        a, b, c = (side * 0.24, shoulder, 0), elbow, hand
        m.rod(a, b, 0.075, bronze, 6, 0.06)
        m.blob(*b, 0.065, bronze, 5)
        m.rod(b, c, 0.058, bronze, 6, 0.045)
        m.blob(*c, 0.06, light, 7)

    if style in ("river", "slate"):                             # plášť
        _limb(m, [(0, y + 0.18, -0.2, 0.33, 0.07), (0, y + 0.9, -0.17, 0.26, 0.06), (0, y + 1.43, -0.1, 0.22, 0.07)], dark, 8)
    if style == "river":
        for k in range(6):                                      # koruna
            a = k * math.tau / 6
            m.cylinder(math.cos(a) * 0.12, y + 1.8, 0.01 + math.sin(a) * 0.12, 0.03, 0.13, light, sides=4, r_top=0.0)
        m.cylinder(0, y + 1.77, 0.01, 0.145, 0.06, light, sides=8)
        hand = (0.42, y + 1.62, 0.16)
        arm(1, (0.44, y + 1.22, 0.1), hand)
        m.rod((hand[0], hand[1] - 0.14, hand[2]), (hand[0], hand[1] + 0.14, hand[2]), 0.03, dark, 6)
        m.box(hand[0], hand[1] + 0.12, hand[2], 0.26, 0.05, 0.07, light)
        m.box(hand[0], hand[1] + 0.17, hand[2], 0.08, 0.85, 0.03, light)
        m.beam((hand[0], hand[1] + 1.0, hand[2]), (hand[0], hand[1] + 1.12, hand[2]), 0.03, light)
        arm(-1, (-0.4, y + 1.12, 0.02), (-0.22, y + 0.98, 0.16))
    elif style == "slate":
        m.cylinder(0, y + 1.6, 0.01, 0.17, 0.2, dark, sides=8, r_top=0.15)                    # přilba s hledím
        m.cylinder(0, y + 1.8, 0.01, 0.15, 0.1, dark, sides=8, r_top=0.03)
        m.box(0, y + 1.68, 0.16, 0.2, 0.035, 0.04, shade(bronze, 0.45))
        arm(1, (0.36, y + 1.1, 0.12), (0.12, y + 0.98, 0.34))
        m.box(0.12, y + 0.02, 0.34, 0.075, 0.85, 0.03, light)                                  # meč opřený hrotem o zem
        m.box(0.12, y + 0.87, 0.34, 0.28, 0.05, 0.07, dark)
        m.rod((0.12, y + 0.9, 0.34), (0.12, y + 1.1, 0.34), 0.03, dark, 6)
        arm(-1, (-0.4, y + 1.12, 0.06), (-0.3, y + 0.96, 0.24))
        shield = _plate([(-0.2, 0.34), (-0.2, 0.0), (0.0, -0.3), (0.2, 0.0), (0.2, 0.34)], 0.03, bronze)
        shield.box(0.035, -0.12, 0, 0.02, 0.42, 0.06, light).box(0.035, 0.08, 0, 0.02, 0.06, 0.3, light)
        m.merge(shield, offset=(-0.36, y + 0.98, 0.28), rot_y=-115)
    elif style == "white":
        m.blob(0, y + 1.74, -0.07, 0.15, dark, 4)               # vlasy v drdolu
        m.blob(0, y + 1.86, -0.12, 0.08, dark, 6)
        arm(1, (0.34, y + 1.08, 0.1), (0.12, y + 1.12, 0.3))
        arm(-1, (-0.34, y + 1.08, 0.1), (-0.12, y + 1.12, 0.3))
        for side in (-1, 1):                                    # otevřená kniha
            page = Mesh().box(side * 0.12, 0, 0, 0.24, 0.035, 0.3, light).box(side * 0.125, -0.02, 0, 0.26, 0.02, 0.33, dark)
            m.merge(page, offset=(0, y + 1.17, 0.36), rot_x=22, rot_z=side * 10)
    else:
        m.cylinder(0, y + 1.76, 0.01, 0.27, 0.04, dark, sides=8)                               # slamák
        m.cylinder(0, y + 1.8, 0.01, 0.15, 0.13, dark, sides=8, r_top=0.1)
        arm(1, (0.38, y + 1.12, 0.12), (0.34, y + 1.28, 0.32))
        m.rod((0.34, y + 0.0, 0.34), (0.34, y + 2.02, 0.32), 0.03, dark, 6)                    # kosa
        blade = _plate([(-0.3, -0.02), (0.0, 0.03), (0.0, -0.07), (-0.3, -0.1)], 0.012, light)
        blade.merge(_plate([(-0.64, -0.2), (-0.3, -0.02), (-0.3, -0.1)], 0.012, light))
        m.merge(blade, offset=(0.34, y + 1.98, 0.32), rot_y=90)
        arm(-1, (-0.36, y + 1.08, 0.08), (-0.26, y + 0.94, 0.2))
        for k in range(7):                                      # snop pod paží
            a = k * math.tau / 7
            m.rod((-0.3 + math.cos(a) * 0.07, y + 0.62, 0.22 + math.sin(a) * 0.07),
                  (-0.3 + math.cos(a) * 0.12, y + 1.2, 0.22 + math.sin(a) * 0.12), 0.035, bronze if k % 2 else light, 5)
        m.cylinder(-0.3, y + 0.86, 0.22, 0.12, 0.06, dark, sides=7)
    return m


# ---------------------------------------------------------------- venkov

def _mill_sail(length: float) -> Mesh:
    """Jedno mlýnské křídlo podél +y: ráhno, příčky, obvodové lišty a plachta napnutá přes mříž."""
    m = Mesh()
    cloth = hexc("#efe6d0")
    m.beam((0, 0, 0), (0, length, 0), 0.11, WOOD_DARK)
    y0, y1 = length * 0.24, length - 0.06
    count = 7
    for k in range(count):
        y = y0 + (y1 - y0) * k / (count - 1)
        m.box(0.17, y - 0.02, 0.0, 0.74, 0.045, 0.045, WOOD)
    m.box(0.53, y0 - 0.05, 0.0, 0.045, y1 - y0 + 0.1, 0.055, WOOD_DARK)
    m.box(-0.18, y0 - 0.05, 0.0, 0.045, y1 - y0 + 0.1, 0.055, WOOD_DARK)
    top = y0 + (y1 - y0) * 0.84                                 # plachta je u špičky podkasaná, mříž vykukuje
    m.box(0.29, y0 + 0.03, 0.045, 0.42, top - y0 - 0.03, 0.035, cloth)
    m.rod((0.08, top, 0.06), (0.5, top, 0.06), 0.045, tone(cloth, 0.86), 6)
    return m


def windmill() -> Mesh:
    """Větrný mlýn holandského typu: kamenná podezdívka, osmiboká věž, otočná střecha s hřídelí a mřížová křídla."""
    m = Mesh()
    stone, cap = hexc("#8a8296"), hexc("#a9a3bd")
    turn = 22.5
    m.merge(_turned(y=0, r=1.36, h=0.42, color=stone, top=cap), rot_y=turn)
    m.merge(_turned(y=0.42, r=1.17, h=1.95, color=hexc("#a39c8f"), r_top=1.05), rot_y=turn)      # kamenné přízemí
    m.merge(_turned(y=2.37, r=1.12, h=0.1, color=TIMBER), rot_y=turn)
    m.merge(_turned(y=2.47, r=1.04, h=2.95, color=PLASTER, r_top=0.84), rot_y=turn)
    m.merge(_turned(y=5.36, r=0.95, h=0.12, color=TIMBER), rot_y=turn)
    for k in range(8):                                          # nárožní trámy věže
        a = k * math.tau / 8 + math.pi / 8
        m.beam((math.cos(a) * 1.04, 2.45, math.sin(a) * 1.04), (math.cos(a) * 0.85, 5.4, math.sin(a) * 0.85), 0.09, TIMBER)
    m.merge(_turned(y=5.48, r=1.08, h=0.62, color=THATCH, r_top=0.82), rot_y=turn)               # střecha ve dvou lomech
    m.merge(_turned(y=6.1, r=0.86, h=0.95, color=tone(THATCH, 0.88), r_top=0.12), rot_y=turn)
    m.cylinder(0, 7.0, 0, 0.1, 0.28, WOOD_DARK, sides=6, r_top=0.0)
    door(m, 0, 0.42, 1.045, 0.74, 1.82, DOOR, TIMBER, step=cap)
    for k, (y, side) in enumerate(((3.1, 0), (4.2, 0), (3.6, 90), (3.6, -90), (1.2, 90), (1.2, -90), (3.4, 180), (1.2, 180))):
        depth = 0.924 * (1.17 - 0.0615 * (y - 0.42) if y < 2.4 else 1.04 - 0.0678 * (y - 2.47)) - 0.015
        part = Mesh()
        _window(part, STYLES["rural"], 0, y, depth, 0.3, 0.46, k % 3 == 0, "z")
        m.merge(part, rot_y=side)
    hub_y, hub_z = 5.78, 1.42
    m.rod((0, hub_y, -0.3), (0, hub_y, hub_z + 0.16), 0.13, WOOD_DARK, 8)                        # hřídel
    m.box(0, hub_y - 0.42, 0.98, 0.5, 0.2, 0.24, TIMBER)                                         # ložisko v čele střechy
    m.box(0, hub_y - 0.22, hub_z - 0.03, 0.34, 0.44, 0.3, WOOD_DARK)
    m.cylinder(0, hub_y - 0.06, hub_z + 0.17, 0.07, 0.12, IRON, sides=6)
    for k in range(4):
        m.merge(_mill_sail(3.3), offset=(0, hub_y, hub_z + 0.05 - 0.12 * (k % 2)), rot_z=k * 90 + 17)
    for side in (-1, 1):                                        # ojnice, kterou se střecha natáčí po větru
        m.beam((side * 0.55, 5.6, -0.75), (0, 1.0, -2.0), 0.08, WOOD_DARK)
    m.beam((0, 5.75, -0.8), (0, 0.85, -2.1), 0.11, WOOD)
    m.box(0, 0, -2.08, 0.16, 1.0, 0.16, WOOD_DARK)
    for x, z, r in ((0.95, 1.35, 0.17), (1.2, 1.12, 0.15)):     # pytle s moukou u dveří
        m.cylinder(x, 0, z, r, 0.3, hexc("#d8c9a5"), sides=7, r_top=r * 0.85)
        m.cylinder(x, 0.3, z, r * 0.5, 0.09, hexc("#c4b48c"), sides=7, r_top=r * 0.75)
    return m


def _water_wheel(cx: float, cy: float, r: float, half: float) -> Mesh:
    """Vodní kolo s osou podél x: dva věnce s rameny, lopatky mezi nimi a hřídel."""
    m = Mesh()
    count = 12
    at = lambda a, k: (cy + math.sin(a) * k, math.cos(a) * k)
    for side in (-1, 1):
        x = cx + side * half
        for k in range(count):
            a0, a1 = k * math.tau / count, (k + 1) * math.tau / count
            section = [at(a0, r - 0.16), at(a0, r), at(a1, r), at(a1, r - 0.16)]
            m.loft([[(x - 0.035, y, z) for y, z in section], [(x + 0.035, y, z) for y, z in section]], tone(WOOD_DARK, 1.0 if k % 2 else 1.18))
        for k in range(3):                                      # ramena procházejí středem
            a = k * math.pi / 3 + 0.26
            m.beam((x, *at(a, 1 - r)), (x, *at(a, r - 0.1)), 0.08, WOOD)
    for k in range(count):
        a = (k + 0.5) * math.tau / count
        m.merge(Mesh().box(0, -0.14, 0, half * 2 - 0.04, 0.34, 0.045, WOOD), offset=(cx, *at(a, r - 0.1)),
                rot_x=90 - math.degrees(a))
    m.rod((cx - half - 0.35, cy, 0), (cx + half + 0.36, cy, 0), 0.11, WOOD_DARK, 8)
    return m


def watermill() -> Mesh:
    """Vodní mlýn: dům na kamenné podezdívce, kolo na spodní vodu a jeho vnější ložisko na pilíři v proudu."""
    m = Mesh()
    st = STYLES["rural"]
    stone, top = hexc("#777586"), hexc("#9c97ad")
    m.box(0, 0, 0, 2.94, 0.5, 3.8, stone, top=top)
    m.box(0, 0.5, 0, 2.74, 1.0, 3.6, hexc("#8f8a99"))                                            # kamenný spodek stěn
    m.box(0, 1.5, 0, 2.7, 1.45, 3.56, PLASTER)
    m.box(0, 1.46, 0, 2.82, 0.09, 3.68, TIMBER)
    _timber_frame(m, st, 2.7, 3.56, 1.5, 2.95)
    for x in (-0.68, 0.68):                                     # zadní stěna také hrázděná a s okny
        _back_window(m, st, x, 1.9, -1.785, 0.4, 0.56, x < 0)
    for x in (-1.35, 0.0, 1.35):
        m.beam((x, 1.5, -1.79), (x, 2.95, -1.79), 0.08, TIMBER)
    door(m, -0.62, 0.5, 1.81, 0.8, 1.88, DOOR, TIMBER, step=top)
    _window(m, st, 0.65, 1.62, 1.81, 0.44, 0.6, True, "z")
    for z in (-0.9, 0.9):
        _window(m, st, -1.36, 1.85, z, 0.4, 0.6, z > 0, "x", -1)
    roof = Mesh().gable_roof(3.56, 2.7, 0, 1.5, hexc("#8a4b3a"), overhang=0.28, thickness=0.08, steps=7, tiles=9)
    _gable_ends(roof, 3.56, 2.7, 0, 1.5, PLASTER)
    m.merge(roof, offset=(0, 2.95, 0), rot_y=90)
    _window(m, st, 0, 3.3, 1.8, 0.32, 0.42, True, "z")
    m.box(0, 4.02, 2.02, 0.09, 0.09, 0.62, TIMBER)                                               # kladka na pytle
    m.box(0, 3.35, 2.24, 0.025, 0.67, 0.025, hexc("#c9b48a"))
    chimney(m, -0.7, -1.0, 3.2, 4.75, 0.34, stone, top)
    cx, cy, r, half = 1.86, 0.72, 1.3, 0.3                      # hladina je 0,35 m pod břehem, lopatky do ní musí sahat (D-258)
    m.merge(_water_wheel(cx, cy, r, half))
    m.box(1.42, cy - 0.2, 0, 0.16, 0.4, 0.4, TIMBER)                                             # ložisko ve zdi
    m.box(2.42, 0, 0, 0.34, cy - 0.12, 0.62, stone, top=top)                                     # pilíř v proudu
    m.box(2.42, cy - 0.12, 0, 0.26, 0.07, 0.5, TIMBER)
    for z in (-0.17, 0.17):
        m.box(2.42, cy - 0.05, z, 0.22, 0.24, 0.1, TIMBER)
    for x, z in ((0.55, 2.12), (0.98, 2.16)):                   # pytle a mlýnský kámen u dveří
        m.cylinder(x, 0, z, 0.17, 0.32, hexc("#d8c9a5"), sides=7, r_top=0.14)
        m.cylinder(x, 0.32, z, 0.08, 0.09, hexc("#c4b48c"), sides=7, r_top=0.12)
    return m


def barn() -> Mesh:
    m = Mesh()
    red = hexc("#8a3f2f")
    m.box(0, 0, 0, 3.0, 0.3, 4.6, hexc("#777586"))
    m.box(0, 0.3, 0, 2.8, 2.3, 4.4, red)
    for z in (-2.2, -1.1, 0.0, 1.1, 2.2):
        for sx in (-1.41, 1.41):
            m.box(sx, 0.3, z, 0.05, 2.3, 0.08, WOOD_DARK)
    r = Mesh().gable_roof(4.4, 2.8, 0, 1.6, hexc("#5e3b27"), overhang=0.3, steps=6)
    _gable_ends(r, 4.4, 2.8, 0, 1.6, red)
    m.merge(r, offset=(0, 2.6, 0), rot_y=90)
    m.box(0, 0.3, 2.21, 1.4, 1.9, 0.05, WOOD_DARK)
    m.beam((-0.7, 0.3, 2.24), (0.7, 2.2, 2.24), 0.07, hexc("#e8d6b0"))
    m.beam((0.7, 0.3, 2.24), (-0.7, 2.2, 2.24), 0.07, hexc("#e8d6b0"))
    m.box(0, 3.0, 2.22, 0.5, 0.5, 0.05, hexc("#2b2433"))
    return m


def crop(kind: str) -> Mesh:
    """Jedno políčko pole: řádky obilí / zelí / vinice (průchozí)."""
    m = Mesh()
    rnd = random.Random(zlib.crc32(kind.encode()))
    if kind == "wheat":
        for row in range(3):
            z = -0.33 + row * 0.33
            for k in range(5):
                x = -0.4 + k * 0.2 + rnd.uniform(-0.03, 0.03)
                h = rnd.uniform(0.45, 0.6)
                c = hexc(rnd.choice(["#e2c45a", "#d6b24a", "#ecd27a"]))
                m.box(x, -0.5, z, 0.1, h + 0.5, 0.12, c, top=shade(c, 1.1))
                m.box(x, h, z, 0.13, 0.12, 0.15, hexc("#c9a040"))
    elif kind == "veg":
        for row in range(3):
            m.box(0, -0.6, -0.33 + row * 0.33, 1.0, 0.64, 0.2, hexc("#6b4a34"))     # záhonek, na svahu sahá pod zem
            for k in range(3):
                x, z = -0.33 + k * 0.33, -0.33 + row * 0.33
                m.blob(x, 0.12, z, 0.13, hexc(rnd.choice(["#5f9a3a", "#77b04a", "#4f8a3a"])), row * 3 + k, squash=0.75)
    elif kind == "vine":
        m.box(0, -1.0, -0.45, 0.06, 1.9, 0.06, WOOD_DARK)
        m.box(0, -1.0, 0.45, 0.06, 1.9, 0.06, WOOD_DARK)
        m.box(0, 0.8, 0, 0.03, 0.03, 0.95, WOOD_DARK)
        for k in range(4):
            m.blob(0, 0.6, -0.36 + k * 0.24, 0.17, hexc("#4f7f34"), k, squash=1.1)
            m.blob(0.08, 0.45, -0.3 + k * 0.24, 0.06, hexc("#5a2f6a"), k + 9)
    return m


def orchard_tree(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    m.cylinder(0, 0, 0, 0.1, 0.9, WOOD_DARK, sides=5, r_top=0.07)
    m.blob(0, 1.25, 0, 0.6, hexc("#5f9a3a" if seed % 2 else "#6aa046"), seed, squash=0.85)
    fruit = hexc("#d8402e" if seed % 2 else "#e6b03a")
    for _ in range(7):
        a = rnd.uniform(0, math.tau)
        m.blob(math.cos(a) * 0.5, rnd.uniform(1.0, 1.55), math.sin(a) * 0.5, 0.07, fruit, rnd.randint(0, 99))
    return m


def hedge() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.0, 0.9, 0.7, hexc("#4f7f34"), top=hexc("#6a9a44"))
    for k in range(3):
        m.blob(-0.33 + k * 0.33, 0.9, 0, 0.2, hexc("#5a8a3a"), k, squash=0.6)
    return m


def flowerbed() -> Mesh:
    m = Mesh()
    rnd = random.Random(4)
    m.box(0, -1.0, 0, 0.95, 1.12, 0.95, hexc("#6b4a34"))
    for _ in range(10):
        x, z = rnd.uniform(-0.38, 0.38), rnd.uniform(-0.38, 0.38)
        m.box(x, 0.12, z, 0.04, 0.2, 0.04, hexc("#4f7f34"))
        m.blob(x, 0.34, z, 0.07, hexc(rnd.choice(["#e05a7a", "#f2d05a", "#f2f2ea", "#b05ad0", "#ff8a3a"])), rnd.randint(0, 99))
    return m


# ---------------------------------------------------------------- vzdálená scenérie

def far_mountain(seed: int) -> Mesh:
    """Pohoří na obzoru (~70 × 30 m): skalní štíty se sněhem, nízký počet polygonů."""
    rnd = random.Random(seed)
    m = Mesh()
    rock = [hexc("#6f6a82"), hexc("#7d7695"), hexc("#625d74")]
    snow = hexc("#eef0f6")
    for k in range(5):
        cx = -30 + k * 15 + rnd.uniform(-4, 4)
        h = rnd.uniform(18, 34)
        r = rnd.uniform(10, 16)
        sides = 6
        base = [(cx + math.cos(a) * r * rnd.uniform(0.8, 1.15), 0, math.sin(a) * r * rnd.uniform(0.7, 1.0))
                for a in [i / sides * math.tau for i in range(sides)]]
        peak = (cx + rnd.uniform(-2, 2), h, rnd.uniform(-2, 2))
        for i in range(sides):
            a, b = base[i], base[(i + 1) % sides]
            col = rock[(i + k) % 3]
            m.tri(b, a, peak, shade(col, 0.85 + 0.2 * (i % 2)))
            # sněhová čepice
            t = 0.68
            sa = tuple(peak[j] + (a[j] - peak[j]) * (1 - t) for j in range(3))
            sb = tuple(peak[j] + (b[j] - peak[j]) * (1 - t) for j in range(3))
            m.tri(sb, sa, (peak[0], peak[1] + 0.05, peak[2]), snow)
    return m


def far_castle(seed: int) -> Mesh:
    """Silueta hradu na kopci na obzoru (~25 m vysoký)."""
    rnd = random.Random(seed)
    m = Mesh()
    hill = hexc("#5a7a4a")
    m.cylinder(0, 0, 0, 14, 6, hill, sides=9, r_top=7, top=hexc("#6a8a52"))
    stone = hexc("#a8a0b4")
    roof = hexc(rnd.choice(["#8b4333", "#4f5a73", "#3e6aa8"]))
    m.box(0, 6, 0, 9, 5, 6, stone, top=stone)
    for x, z in ((-4.5, -3), (4.5, -3), (-4.5, 3), (4.5, 3)):
        h = rnd.uniform(7, 11)
        m.cylinder(x, 6, z, 1.1, h, stone, sides=8)
        m.cylinder(x, 6 + h, z, 1.4, 3, roof, sides=8, r_top=0)
    m.box(1, 6, 0, 3, 13, 3, stone)
    m.cylinder(1, 19, 0, 2.3, 4, roof, sides=4, r_top=0)
    return m


def far_hills(seed: int) -> Mesh:
    """Zvlněné zalesněné kopce na obzoru (~80 m pás)."""
    rnd = random.Random(seed)
    m = Mesh()
    for k in range(7):
        cx = -36 + k * 12 + rnd.uniform(-3, 3)
        m.blob(cx, 0, rnd.uniform(-3, 3), rnd.uniform(9, 14), hexc(rnd.choice(["#4f6f3e", "#5a7a46", "#46663a"])), seed + k, squash=0.45)
        for t in range(6):
            a = rnd.uniform(0, math.tau)
            rr = rnd.uniform(2, 8)
            m.cylinder(cx + math.cos(a) * rr, rnd.uniform(2.5, 4.5), math.sin(a) * rr, 1.4, 4.5, hexc("#3a5a32"), sides=5, r_top=0)
    return m


def build_all() -> list[str]:
    models = {}
    for style in STYLES:
        for v in range(6):
            models[f"khouse_{style}_{v}"] = kingdom_house(style, v)
        models[f"castle_wall_{style}"] = kwall(style)
        models[f"tower_{style}"] = ktower(style)
        models[f"gatehouse_{style}"] = gatehouse(style)
        models[f"fountain_{style}"] = fountain(style)
        models[f"statue_{style}"] = statue(style)
        if style != "rural":
            models[f"grand_castle_{style}"] = grand_castle(style)
            models[f"cathedral_{style}"] = cathedral(style)
            models[f"town_hall_{style}"] = town_hall(style)
    models.update({
        "windmill": windmill(), "watermill": watermill(), "barn": barn(),
        "crop_wheat": crop("wheat"), "crop_veg": crop("veg"), "crop_vine": crop("vine"),
        "orchard_tree_0": orchard_tree(1), "orchard_tree_1": orchard_tree(2),
        "hedge": hedge(), "flowerbed": flowerbed(),
        "far_mountain_0": far_mountain(1), "far_mountain_1": far_mountain(2), "far_mountain_2": far_mountain(3),
        "far_castle_0": far_castle(4), "far_castle_1": far_castle(5), "far_hills_0": far_hills(6), "far_hills_1": far_hills(7),
    })
    for name, mesh in models.items():
        style = next((st for key, st in STYLES.items() if f"_{key}" in name), STYLES["rural"])
        finish(out(f"models/{name}.glb"), name, mesh, style["base"])
    return [f"models/{n}.glb" for n in models]


if __name__ == "__main__":
    paths = build_all()
    print(len(paths), "modelů")

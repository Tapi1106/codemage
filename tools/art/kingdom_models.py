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
from models import _clump, _faceted, chimney, door, dormer, PLASTER, TIMBER, THATCH, IRON, WOOD, WOOD_DARK, STONE_DARK

STYLES = {
    "river": dict(stone=hexc("#b9a88c"), top=hexc("#d2c3a6"), base=hexc("#8a7c69"),
                  plaster=["#efe0bd", "#ead2a8", "#f3e8d0", "#e0c398", "#f0d9c0"], timber=hexc("#4e3324"),
                  roof=["#b85438", "#a4472f", "#c0623e", "#9c4a36"], cone=hexc("#a4472f"), banner=hexc("#b0302a"),
                  trim=hexc("#d8c9ad"), timbered=True, window=hexc("#f2c46c"), shutter=hexc("#3b6b4f")),
    "slate": dict(stone=hexc("#8f909a"), top=hexc("#aeb0b8"), base=hexc("#62636c"),
                  plaster=["#b9b6b0", "#a9a59f", "#c4c0b8", "#9f9b95"], timber=hexc("#33313a"),
                  roof=["#4f5a73", "#5d6b8a", "#434b60", "#56627c"], cone=hexc("#3d4559"), banner=hexc("#2f4f9a"),
                  trim=hexc("#c6c7cd"), timbered=False, window=hexc("#e8c36a"), shutter=hexc("#3a4a6a")),
    "white": dict(stone=hexc("#cbc4b5"), top=hexc("#dfd8ca"), base=hexc("#a89e8b"),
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
        m.box(x, y + wh * 0.6, z + 0.024, ww, 0.03, 0.018, frame)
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
                m.box(x + dx * (ww / 2 + 0.015), y, z + 0.015, 0.03, wh, 0.04, frame)
                m.box(x + dx * (ww / 2 + 0.09), y, z + 0.02, 0.11, wh, 0.03, st["shutter"])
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
    rear = shift - hd
    for x in (-w / 2, 0, w / 2):
        m.beam((x, y0, rear), (x, y1, rear), 0.08, t)
    for y in (y0 + 0.04, y1 - 0.04):
        m.beam((-w / 2, y, rear), (w / 2, y, rear), 0.08, t)
    for sx in (-1, 1):
        m.beam((sx * w / 2, y0 + h * 0.24, front), (sx * (w / 2 - h * 0.2), y0 + 0.04, front), 0.06, t)
        m.beam((sx * w / 2, y1 - h * 0.24, rear), (sx * (w / 2 - h * 0.2), y1 - 0.04, rear), 0.06, t)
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
        m.box(0, y + rise * i / steps, z, sw, rise / steps + 0.02, 0.27, color)
        m.box(0, y + rise * (i + 1) / steps, z, sw + 0.06, 0.05, 0.31, st["trim"])
    m.cylinder(0, y + rise + 0.05, z, 0.07, 0.45, st["trim"], sides=6, r_top=0.0)


def _logs(m: Mesh, x, y, z, w, h, depth, r=0.075) -> None:
    """Vyrovnané dříví: čela polen míří na +z."""
    cols = max(1, int(w / (2 * r)))
    for row in range(max(1, int(h / (1.75 * r)))):
        for k in range(cols - row % 2):
            cx = x + (k + 0.5 * (row % 2) - (cols - 1) / 2) * 2 * r
            cy = y + r + row * 1.75 * r
            wood = shade(WOOD, (0.9, 1.05, 0.8)[(k + 2 * row) % 3])
            m.rod((cx, cy, z - depth / 2), (cx, cy, z + depth / 2 - 0.03 * ((k + row) % 2)), r, wood, sides=5)


def _hood(m: Mesh, x, y, z, w, reach, color, frame) -> None:
    """Stříška na vzpěrách nad dveřmi nebo hranicí dříví, spádem od stěny."""
    m.sheet([(x - w / 2, y - reach * 0.55, z + reach), (x + w / 2, y - reach * 0.55, z + reach),
             (x + w / 2, y, z), (x - w / 2, y, z)], 0.05, color, frame)
    for sx in (-1, 1):
        m.beam((x + sx * (w / 2 - 0.08), y - 0.38, z), (x + sx * (w / 2 - 0.08), y - reach * 0.55 - 0.04, z + reach - 0.04), 0.045, frame)


def _stack(m: Mesh, x, z, w, depth, y0, y1, color, cap) -> None:
    """Komínové těleso předsazené před zeď: široká patka, zkosení a průduch s hlavicí."""
    shoulder = y0 + (y1 - y0) * 0.62
    m.box(x, y0, z, w, shoulder - y0, depth, color)
    m.prism([(z + depth / 2, shoulder), (z - depth / 2, shoulder), (z - depth * 0.4, shoulder + 0.32), (z + depth * 0.4, shoulder + 0.32)],
            x - w / 2, x + w / 2, cap)
    for k in range(int((shoulder - y0) / 0.6)):                    # vystouplé kvádry
        side = 1 if k % 2 else -1
        m.box(x + side * w * 0.32, y0 + 0.12 + k * 0.6, z, w * 0.4, 0.24, depth + 0.05, tone(color, 1.08))
    chimney(m, x, z, shoulder, y1, min(w * 0.6, 0.36), color, cap)


def _rear(m: Mesh, st, v: int, w, d, base_h, ground, upper, floors, eave, rise, rnd) -> None:
    """Zadní průčelí: dveře do dvora, okna a drobné přístavky do 0,25 m od zdi (dům dál drží své 3 × 3 políčka).

    Kreslí se jako průčelí na +z a na konci se otočí."""
    r = Mesh()
    frame = st["timber"] if st["timbered"] else st["trim"]
    z = d / 2 + 0.01
    side = -1 if v % 2 else 1
    x = side * w * 0.26
    board = shade(st["timber"], 1.45)
    if v == 3:                                                      # vrata do skladu
        for sx in (-1, 1):
            door(r, sx * 0.4, base_h, z, 0.78, 1.8, shade(DOOR, 0.9), frame)
        r.box(0, 0, z + 0.05, 1.9, base_h, 0.14, st["top"])
    else:
        door(r, x, base_h, z, 0.7, 1.8, shade(DOOR, 0.85), frame)
        r.box(x, 0, z + 0.05, 0.9, base_h, 0.14, st["top"])
        if v != 2:
            _window(r, st, -x, base_h + 0.95, z, 0.38, 0.6, rnd.random() < 0.3, "z")
    for f in range(1, floors):
        y = base_h + ground + upper * (f - 1)
        for sx in (-1, 1):
            _window(r, st, sx * w * 0.26, y + upper * 0.3, z, 0.34, upper * 0.4, rnd.random() < 0.4, "z")
    if v in (0, 4):
        _stack(r, 0, z + 0.09, 0.5, 0.24, 0, eave + rise + 0.45, st["base"], st["top"])
    elif v == 1:                                                    # prevét na krakorcích
        y = base_h + ground + 0.2
        r.box(0, y, z + 0.1, 0.5, 1.0, 0.24, board)
        r.box(0, y + 0.62, z + 0.23, 0.1, 0.16, 0.012, GLASS_DARK)
        _hood(r, 0, y + 1.16, z, 0.6, 0.3, tone(board, 0.7), st["timber"])
        for sx in (-1, 1):
            r.beam((sx * 0.18, y - 0.26, z), (sx * 0.18, y + 0.02, z + 0.18), 0.07, st["timber"])
    elif v == 2:                                                    # dříví pod stříškou
        _logs(r, -x, base_h * 0.4, z + 0.1, 0.92, 0.95, 0.2)
        r.box(-x, 0, z + 0.1, 1.0, base_h * 0.4, 0.24, st["base"])
        for sx in (-1, 1):
            r.box(-x + sx * 0.5, 0, z + 0.1, 0.06, 1.42, 0.2, st["timber"])
        _hood(r, -x, 1.62, z, 1.16, 0.3, tone(board, 0.75), st["timber"])
    elif v == 5:                                                    # stříška nad dveřmi a sud na dešťovku
        if floors > 1:
            _hood(r, x, base_h + 2.2, z, 1.05, 0.3, tone(board, 0.75), st["timber"])
        r.cylinder(-x, 0, z + 0.17, 0.16, 0.52, board, sides=8, top=hexc("#3f6f8a"))
        for y in (0.1, 0.38):
            r.cylinder(-x, y, z + 0.17, 0.172, 0.04, IRON, sides=8)
    m.merge(r, rot_y=180)


def _quoins(m: Mesh, color, w, d, y0, y1, shift=0.0, size=0.18) -> None:
    """Nárožní kvádry na všech čtyřech rozích, střídavě dlouhé a krátké."""
    n = max(2, round((y1 - y0) / 0.42))
    h = (y1 - y0) / n
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k in range(n):
                a, b = (size * 1.5, size) if k % 2 else (size, size * 1.5)
                m.box(sx * (w / 2 + 0.02 - a / 2), y0 + k * h + 0.02, shift + sz * (d / 2 + 0.02 - b / 2), a, h - 0.04, b, color)


def _thatch(m: Mesh, w, d, y, rise, color, x=0.0, z=0.0, turn=False, gable=None, boards=None) -> None:
    """Došková střecha: silné vrstvy, svázaný hřeben s kozlíky; štíty omítnuté nebo z prken. turn = štít do ulice."""
    r = Mesh().gable_roof(w, d, 0, rise, color, overhang=0.24, thickness=0.2, steps=5)
    _gable_ends(r, w, d, 0, rise, gable or color)
    top = rise + 0.2 * 0.35 + 0.02
    n = max(3, round(w / 0.6))
    for k in range(n):                                              # kozlíky: překřížená dřeva drží hřeben
        px = (w + 0.2) * (k / (n - 1) - 0.5)
        for s in (-1, 1):
            r.beam((px + 0.03 * s, top - 0.14, -s * 0.26), (px + 0.03 * s, top + 0.2, s * 0.1), 0.05, tone(color, 0.62))
    if boards:
        for sx in (-1, 1):
            cols = 7
            for k in range(cols):
                pz = d * ((k + 0.5) / cols - 0.5)
                h = rise * (1 - (abs(pz) + d / cols / 2) / (d / 2)) - 0.02
                if h > 0.1:
                    r.box(sx * (w / 2 + 0.015), 0.0, pz, 0.05, h, d / cols - 0.025, tone(boards, 1.0 if k % 2 else 0.88))
    m.merge(r, offset=(x, y, z), rot_y=90 if turn else 0)


def rural_house(v: int) -> Mesh:
    """Venkovské stavení 3 × 3 políčka: 0 chalupa se štítem na náves, 1 patrový dům s přesahem, 2 dlouhá chalupa
    s přístavkem, 3 dům se zápražím, 4 dům s pavlačí, 5 chalupa s chlebovou pecí."""
    st = STYLES["rural"]
    rnd = random.Random(zlib.crc32(f"rural{v}".encode()))
    m = Mesh()
    plaster = hexc(st["plaster"][v % 3])
    straw = hexc(st["roof"][v % 3])
    timber = st["timber"]
    board = shade(timber, 1.5)
    base, ground, upper = 0.3, 2.15, 1.45

    def body(w, d, y, h, z=0.0, x=0.0, color=plaster, gap=None):
        part = Mesh().box(0, y, 0, w, h, d, color)
        _timber_frame(part, st, w, d, y, y + h, 0.0, gap)
        m.merge(part, offset=(x, 0, z))

    def sides(w, d, y, z=0.0, x=0.0):
        for sx in (-1, 1):
            _window(m, st, x + sx * (w / 2 + 0.01), y, z + sx * d * 0.22, 0.34, 0.55, rnd.random() < 0.4, "x", sx)

    if v == 0:
        w, d = 2.45, 2.7
        m.box(0, 0, 0, w + 0.12, base, d + 0.12, st["base"], top=st["top"])
        body(w, d, base, ground)
        door(m, -0.55, base, d / 2 + 0.01, 0.74, 1.88, DOOR, timber, step=st["top"])
        _window(m, st, 0.6, base + 0.95, d / 2 + 0.01, 0.46, 0.66, True, "z")
        sides(w, d, base + 1.0)
        eave, rise = base + ground, 1.85
        _thatch(m, d, w, eave, rise, straw, turn=True, gable=plaster, boards=board)
        m.box(0, eave + 0.42, d / 2 + 0.03, 0.56, 0.66, 0.06, shade(DOOR, 0.8))       # dvířka na půdu se žebříkem
        for sx in (-1, 1):
            m.box(sx * 0.32, eave + 0.38, d / 2 + 0.05, 0.07, 0.74, 0.07, timber)
        m.box(0, eave + 1.12, d / 2 + 0.05, 0.74, 0.07, 0.08, timber)
        _rear(m, st, 0, w, d, base, ground, upper, 1, eave, rise, rnd)
    elif v == 1:
        w, d, out_ = 2.55, 2.45, 0.22
        m.box(0, 0, -0.1, w + 0.12, base, d + 0.12, st["base"], top=st["top"])
        m.box(0, base, -0.1, w, ground, d, st["stone"], top=st["top"])
        _quoins(m, st["top"], w, d, base, base + ground, -0.1)
        front = d / 2 - 0.1
        door(m, 0.5, base, front + 0.01, 0.74, 1.88, DOOR, timber, step=st["top"])
        _window(m, st, -0.6, base + 0.9, front + 0.01, 0.46, 0.66, True, "z")
        sides(w, d, base + 1.0, -0.1)
        y = base + ground
        body(w, d + out_, y, upper, z=-0.1 + out_ / 2, gap=(y + 0.36, y + 1.16))
        for x in (-0.62, 0.62):
            _window(m, st, x, y + 0.42, front + out_ + 0.01, 0.38, 0.62, x > 0, "z")
        for x in (-w / 2 + 0.1, 0.0, w / 2 - 0.1):
            m.beam((x, y - 0.34, front - 0.02), (x, y - 0.03, front + out_ - 0.03), 0.1, timber)
        sides(w, d + out_, y + 0.42, -0.1 + out_ / 2)
        eave, rise = y + upper, 1.45
        _thatch(m, w, d + out_, eave, rise, straw, z=-0.1 + out_ / 2, gable=plaster)
        part = Mesh()
        _rear(part, st, 1, w, d, base, ground, upper, 2, eave, rise, rnd)
        m.merge(part, offset=(0, 0, -0.1))
        chimney(m, w / 3, -0.45, eave + 0.3, eave + rise + 0.45, 0.32, st["base"], st["top"])
    elif v == 2:
        w, d, z = 2.85, 1.95, 0.36
        m.box(0, 0, z, w + 0.12, base, d + 0.12, st["base"], top=st["top"])
        body(w, d, base, ground, z=z)
        front = z + d / 2 + 0.01
        door(m, 0.0, base, front, 0.74, 1.88, DOOR, timber, step=st["top"])
        for x in (-0.95, 0.95):
            _window(m, st, x, base + 0.95, front, 0.42, 0.62, x < 0, "z")
        for sx in (-1, 1):
            _window(m, st, sx * (w / 2 + 0.01), base + 1.0, z + 0.3 * sx, 0.34, 0.55, sx > 0, "x", sx)
        eave, rise = base + ground, 1.55
        _thatch(m, w, d, eave, rise, straw, z=z, gable=plaster, boards=board)
        # přístavek pod pultovou střechou: chlívek z prken na podezdívce
        back, deep = z - d / 2, 0.72
        m.box(0, 0, back - deep / 2, 2.5, 0.25, deep, st["base"], top=st["top"])
        m.box(0, 0.25, back - deep / 2, 2.4, 1.2, deep - 0.08, board)
        for k in range(8):
            m.box(-1.2 + 2.4 * k / 7, 0.25, back - deep + 0.02, 0.05, 1.22, 0.05, timber)
        m.sheet([(1.38, 1.42, back - deep - 0.14), (-1.38, 1.42, back - deep - 0.14), (-1.38, 1.96, back), (1.38, 1.96, back)],
                0.13, tone(straw, 0.9), tone(straw, 0.55))
        part = Mesh()
        door(part, 0.55, 0.25, 0.0, 0.62, 1.1, shade(DOOR, 0.85), timber)
        part.box(-0.5, 0.75, 0.0, 0.5, 0.3, 0.05, GLASS_DARK)
        for dx in (-0.12, 0.12):
            part.box(-0.5 + dx, 0.75, 0.03, 0.04, 0.3, 0.03, timber)
        part.box(-0.5, 0.69, 0.03, 0.62, 0.06, 0.08, timber)
        m.merge(part, offset=(0, 0, back - deep + 0.03), rot_y=180)
        for x in (-0.95, 0.95):                                     # trojúhelníky mezi přístavkem a zdí
            m.box(x, 1.4, back - 0.16, 0.5, 0.26, 0.3, board)
        chimney(m, -w / 3.2, z - 0.35, eave + 0.3, eave + rise + 0.45, 0.32, st["base"], st["top"])
    elif v == 3:
        w, d = 2.75, 2.7
        m.box(0, 0, 0, w + 0.12, base, d + 0.12, st["base"], top=board)
        body(w, 1.95, base, ground, z=-0.375)
        inner = 0.61
        door(m, 0.0, base, inner, 0.74, 1.88, DOOR, timber)
        m.box(0, 0, d / 2 + 0.2, 0.96, base * 0.55, 0.3, st["top"])
        for x in (-0.92, 0.92):
            _window(m, st, x, base + 0.95, inner, 0.42, 0.62, x > 0, "z")
        for sx in (-1, 1):
            _window(m, st, sx * (w / 2 + 0.01), base + 1.0, -0.6, 0.34, 0.55, sx < 0, "x", sx)
        front = d / 2 - 0.09
        for x in (-w / 2 + 0.08, -0.52, 0.52, w / 2 - 0.08):        # sloupky zápraží se vzpěrami
            m.box(x, base, front, 0.13, ground, 0.13, timber)
            for sx in (-1, 1):
                if abs(x + sx * 0.3) < w / 2:
                    m.beam((x, base + ground - 0.4, front), (x + sx * 0.3, base + ground - 0.04, front), 0.08, timber)
        for sx in (-1, 1):                                          # zábradlí a lavice
            m.box(sx * 0.91, base + 0.8, front, 0.72, 0.07, 0.09, board)
            for k in (-1, 0, 1):
                m.box(sx * 0.91 + k * 0.2, base, front, 0.05, 0.8, 0.05, board)
            m.box(sx * 0.92, base + 0.36, inner + 0.2, 0.7, 0.06, 0.26, board)
            for k in (-1, 1):
                m.box(sx * 0.92 + k * 0.26, base, inner + 0.2, 0.06, 0.36, 0.2, timber)
        y = base + ground
        body(w, d, y, upper, gap=(y + 0.36, y + 1.16))
        for x in (-0.85, 0.0, 0.85):
            _window(m, st, x, y + 0.42, d / 2 + 0.01, 0.36, 0.62, x < 0, "z")
        sides(w, d, y + 0.42)
        eave, rise = y + upper, 1.5
        _thatch(m, w, d, eave, rise, straw, gable=plaster)
        _rear(m, st, 3, w, d, base, ground, upper, 2, eave, rise, rnd)
        chimney(m, -w / 3, -0.5, eave + 0.3, eave + rise + 0.45, 0.32, st["base"], st["top"])
    elif v == 4:
        w, d, z = 2.5, 2.6, 0.0
        m.box(0, 0, 0, w + 0.12, base, d + 0.12, st["base"], top=st["top"])
        body(w, d, base, ground)
        door(m, 0.6, base, d / 2 + 0.01, 0.74, 1.88, DOOR, timber, step=st["top"])
        _window(m, st, -0.6, base + 0.9, d / 2 + 0.01, 0.46, 0.66, True, "z")
        sides(w, d, base + 1.0)
        y = base + ground
        m.box(0, y, 0, w + 0.16, 0.1, d + 0.16, board)               # podlaha pavlače
        y += 0.1
        body(w, 1.9, y, upper + 0.4, z=-0.35)
        inner = 0.61
        door(m, -0.55, y, inner, 0.66, 1.6, shade(DOOR, 0.9), timber)
        _window(m, st, 0.5, y + 0.6, inner, 0.42, 0.62, True, "z")
        for sx in (-1, 1):
            _window(m, st, sx * (w / 2 + 0.01), y + 0.6, -0.5, 0.34, 0.55, sx < 0, "x", sx)
        eave, rise = y + upper + 0.4, 1.35
        front = d / 2 - 0.04
        m.box(0, eave - 0.1, d / 2 - 0.35, w, 0.1, 0.72, board)     # strop nad pavlačí
        for x in (-w / 2 + 0.06, 0.0, w / 2 - 0.06):
            m.box(x, y, front, 0.1, eave - y - 0.1, 0.1, timber)
        rail = lambda a, b: (m.beam(a, b, 0.07, timber), m.beam((a[0], y + 0.1, a[2]), (b[0], y + 0.1, b[2]), 0.05, timber))
        rail((-w / 2 + 0.06, y + 0.8, front), (w / 2 - 0.06, y + 0.8, front))
        for k in range(9):
            if k != 4:
                m.box((k - 4) * 0.27, y + 0.1, front, 0.045, 0.7, 0.045, board)
        for sx in (-1, 1):
            rail((sx * (w / 2 - 0.06), y + 0.8, inner), (sx * (w / 2 - 0.06), y + 0.8, front))
            for k in (1, 2):
                m.box(sx * (w / 2 - 0.06), y + 0.1, inner + k * 0.21, 0.045, 0.7, 0.045, board)
            m.beam((sx * (w / 2 - 0.06), eave - 0.42, front), (sx * (w / 2 - 0.36), eave - 0.12, front), 0.07, timber)
        _thatch(m, w, d, eave, rise, straw, gable=plaster, boards=board)
        _rear(m, st, 4, w, d, base, ground, upper + 0.4, 2, eave, rise, rnd)
    else:
        w, d, x = 2.3, 2.5, 0.22
        m.box(x, 0, 0, w + 0.12, base, d + 0.12, st["base"], top=st["top"])
        body(w, d, base, ground, x=x)
        door(m, x + 0.5, base, d / 2 + 0.01, 0.74, 1.88, DOOR, timber, step=st["top"])
        _window(m, st, x - 0.55, base + 0.95, d / 2 + 0.01, 0.46, 0.66, True, "z")
        for dz in (-0.55, 0.55):
            _window(m, st, x + w / 2 + 0.01, base + 1.0, dz, 0.34, 0.55, dz > 0, "x", 1)
        # chlebová pec: podezdívka, hliněná kupole a komín u štítu
        ox, clay = x - w / 2 - 0.14, hexc("#c08a62")
        m.box(ox, 0, -0.45, 0.62, 0.7, 1.15, st["base"], top=st["top"])
        m.cylinder(ox, 0.7, -0.45, 0.5, 0.36, clay, sides=8, r_top=0.42)
        m.cylinder(ox, 1.06, -0.45, 0.42, 0.26, tone(clay, 0.94), sides=8, r_top=0.14)
        m.box(ox, 0.78, 0.0, 0.34, 0.3, 0.12, st["top"])
        m.box(ox, 0.8, 0.05, 0.22, 0.22, 0.05, hexc("#1f1a2e"))
        eave, rise = base + ground, 1.75
        _thatch(m, w, d, eave, rise, straw, x=x, gable=plaster, boards=board)
        chimney(m, x - w / 2 - 0.14, -0.72, 0.9, eave + rise + 0.2, 0.34, st["base"], st["top"])
        eye = Mesh()                                                # vikýř pod doškem
        dormer(eye, x, eave + 0.3, d * 0.44, 0.66, 0.6, 1.1, plaster, straw)
        _window(eye, st, x, eave + 0.52, d * 0.44 + 0.01, 0.28, 0.3, True, "z")
        m.merge(eye)
        part = Mesh()
        _rear(part, st, 5, w, d, base, ground, upper, 1, eave, rise, rnd)
        m.merge(part, offset=(x, 0, 0))
    return m


def kingdom_house(style: str, v: int) -> Mesh:
    """Městský dům 3×3 políčka; průčelí na +z. Varianty: 0 úzký štít do ulice, 1 vysunutá patra, 2 široký s vikýři,
    3 obchod s podloubím, 4 vysoký s arkýřem, 5 nárožní s věžičkou."""
    if style == "rural":
        return rural_house(v)
    st = STYLES[style]
    rnd = random.Random(zlib.crc32(f"{style}{v}".encode()))   # hash() se mezi běhy mění
    m = Mesh()
    plaster = shade(hexc(st["plaster"][v % len(st["plaster"])]), 0.9 if style == "white" else 1.0)
    roof_c = hexc(st["roof"][v % len(st["roof"])])
    w, d = [(2.35, 2.75), (2.55, 2.7), (2.85, 2.5), (2.75, 2.7), (2.3, 2.6), (2.6, 2.6)][v]
    floors = [2, 3, 2, 2, 3, 3][v]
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
            for sx in (-1, 1):
                _window(m, st, sx * (ww / 2 + 0.01), y + 0.95, -0.6, 0.36, 0.7, sx > 0, "x", sx)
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
        if style == "slate" and not (v == 3 and f == 0):
            _quoins(m, st["top"], ww, dd, y - fh, cornice, front_shift)
        if style == "white" and not (v == 3 and f == 0):            # nárožní lesény
            for sx in (-1, 1):
                for sz in (-1, 1):
                    m.box(sx * (ww / 2 - 0.08), y - fh, front_shift + sz * (dd / 2 - 0.08), 0.2, cornice - y + fh, 0.2, st["top"])
    top_d = d + jetty
    zc = jetty / 2
    rise = {"river": 1.6, "slate": 1.85, "white": 1.45}[style] + (0.25 if v in (0, 4) else 0.0)
    if style == "slate" and v not in (0, 4):                        # krakorce pod okapem
        for sz in (-1, 1):
            for k in range(6):
                m.box(w * ((k + 0.5) / 6 - 0.5), y - 0.34, zc + sz * (top_d / 2 + 0.05), 0.12, 0.2, 0.12, st["trim"])
    roof = Mesh()
    if v in (0, 4):
        # hřeben kolmo na ulici → štít míří do ulice
        roof.gable_roof(top_d, w, 0, rise, roof_c, overhang=0.18, thickness=0.07, steps=8, tiles=8)
        m.merge(roof, offset=(0, y, zc), rot_y=90)
        if style == "white":
            for sz in (-1, 1):
                _stepped_gable(m, st, w, zc + sz * (top_d / 2 + 0.08), y, rise, plaster)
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
    if v not in (0, 4):                                             # štítové domy ho mají předsazený vzadu
        chimney(m, rnd.choice([-w / 3, w / 3]), zc - top_d / 4, y + 0.2, y + rise + 0.45, 0.32, st["base"], st["top"])
    _rear(m, st, v, w, d, base_h, ground, upper, floors, y, rise, rnd)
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


# ---------------------------------------------------------------- oblouky, okna a střechy velkých staveb

def _arc(half: float, rise: float, n: int) -> list[tuple[float, float]]:
    """Body oblouku od −half do half; rise == half je půlkruh, vyšší rise lomený, nižší stlačený oblouk."""
    us = [-half * math.cos(math.pi * i / n) for i in range(n + 1)]
    if rise < half:
        return [(u, rise * math.sqrt(max(1 - (u / half) ** 2, 0.0))) for u in us]
    r = (rise * rise + half * half) / (2 * half)
    return [(u, math.sqrt(max(r * r - (abs(u) + r - half) ** 2, 0.0))) for u in us]


def _arch(m: Mesh, half, spring, rise, top, z0, z1, color, x=0.0, n=8, ring=None, width=0.2, out=0.07, faces=(1, -1)) -> None:
    """Klenutý průchod podél osy z: zdivo nad obloukem až po top; ring = barva klenáků vystupujících před zeď."""
    part = Mesh()
    inner = _arc(half, rise, n)
    for (ua, ya), (ub, yb) in zip(inner, inner[1:]):
        part.prism([(ub, spring + yb), (ua, spring + ya), (ua, top), (ub, top)], -z1, -z0, color,
                   [tone(color, 0.72), color, color, color])
    if ring:
        _voussoirs(part, inner, _arc(half + width, rise + width, n), spring, ring,
                   [(-z1 - out, -z1 + 0.05) if sign > 0 else (-z0 - 0.05, -z0 + out) for sign in faces])
    m.merge(part, offset=(x, 0, 0), rot_y=90)


def _voussoirs(part: Mesh, inner, outer, spring, color, spans) -> None:
    """Klenáky mezi vnitřním a vnějším obloukem; spans = úseky podél osy x (před otočením o 90°)."""
    for k in range(len(inner) - 1):
        section = [(inner[k + 1][0], spring + inner[k + 1][1]), (inner[k][0], spring + inner[k][1]),
                   (outer[k][0], spring + outer[k][1]), (outer[k + 1][0], spring + outer[k + 1][1])]
        for a, b in spans:
            part.prism(section, a, b, tone(color, 1.0 if k % 2 else 0.9))


def _lancet(m: Mesh, x, y, z, w, h, glass, frame, yaw=0.0, rise=None, n=4, bars=1) -> None:
    """Okno s obloukem (rise větší než w/2 = lomený): sklo, ostění, klenáky, parapet a pruty. yaw 0 míří na +z, 90 na +x."""
    part = Mesh()
    rise = rise or w * 0.85
    spring = h - rise
    shape = _arc(w / 2, rise, n)
    t = max(0.06, w * 0.12)
    curve = [(u, spring + v) for u, v in shape[1:-1]]
    arch = Mesh().prism([(w / 2, 0), (-w / 2, 0), (-w / 2, spring), *curve, (w / 2, spring)], -0.03, 0.02, glass)
    _voussoirs(arch, shape, _arc(w / 2 + t, rise + t, n), spring, frame, [(-0.08, 0.02)])
    part.merge(arch, rot_y=90)
    for sx in (-1, 1):
        part.box(sx * (w / 2 + t / 2), 0, 0.03, t, spring, 0.1, frame)
    part.box(0, -t, 0.05, w + 2.6 * t, t, 0.16, frame)
    for k in range(bars):
        part.box(w * ((k + 1) / (bars + 1) - 0.5), 0, 0.04, 0.05, h - rise * (0.12 if bars == 1 else 0.45), 0.03, frame)
    if bars:
        for k in range(max(1, int(spring / 0.75))):                 # příčky, u vysokých oken po 0,75 m
            part.box(0, spring - k * 0.75, 0.038, w, 0.05, 0.028, frame)
    m.merge(part, offset=(x, y, z), rot_y=yaw)


def _slit(m: Mesh, x, y, z, frame, yaw=0.0, h=0.6) -> None:
    """Střílna s kamenným ostěním."""
    part = Mesh().box(0, 0, 0, 0.1, h, 0.05, GLASS_DARK)
    for sx in (-1, 1):
        part.box(sx * 0.095, -0.02, 0.01, 0.09, h + 0.04, 0.08, frame)
    part.box(0, h, 0.01, 0.3, 0.09, 0.1, frame)
    part.box(0, -0.09, 0.015, 0.3, 0.09, 0.11, frame)
    m.merge(part, offset=(x, y, z), rot_y=yaw)


def _around(cx, cz, r, i, sides) -> tuple[float, float, float]:
    """Střed i-té stěny mnohobokého válce: (x, z, natočení +z ven)."""
    a = (i + 0.5) / sides * math.tau
    k = r * math.cos(math.pi / sides)
    return cx + math.cos(a) * k, cz + math.sin(a) * k, 90 - math.degrees(a)


def _frustum(m: Mesh, cx, y, cz, w0, d0, w1, d1, h, color) -> None:
    """Komolý jehlan s obdélníkovou podstavou w0 × d0 a vrškem w1 × d1."""
    def ring(w, d, yy):
        return [(cx - w / 2, yy, cz + d / 2), (cx + w / 2, yy, cz + d / 2), (cx + w / 2, yy, cz - d / 2), (cx - w / 2, yy, cz - d / 2)]
    lo, hi = ring(w0, d0, y), ring(w1, d1, y + h)
    faces = [(hi, color), (lo[::-1], tone(color, 0.6))]
    for i, light in enumerate((1.0, 0.84, 0.76, 0.94)):
        j = (i + 1) % 4
        faces.append(([lo[i], lo[j], hi[j], hi[i]], tone(color, light)))
    m.hull(faces)


def _hip(m: Mesh, cx, y, cz, w, d, rise, color, over=0.12, rows=5) -> None:
    """Valbová střecha s řadami krytiny; delší strana drží hřeben."""
    ridge = (max(w - d, 0.0) + 0.06, max(d - w, 0.0) + 0.06)
    size = lambda t: [(s + 2 * over) * (1 - t) + e * t for s, e in zip((w, d), ridge)]
    for i in range(rows):
        (wa, da), (wb, db) = size(i / rows), size((i + 1) / rows)
        _frustum(m, cx, y + rise * i / rows, cz, wa + 0.05, da + 0.05, wb, db, rise / rows, tone(color, 1.0 if i % 2 else 0.9))


def _spire(m: Mesh, cx, y, cz, r, h, color, sides=12, rows=5, flare=0.0) -> None:
    """Kuželová střecha z řad krytiny, u okapu mírně rozevřená."""
    radius = lambda t: r * (1 - t) + (flare * (1 - t / 0.25) if t < 0.25 else 0.0)
    for i in range(rows):
        a, b = i / rows, (i + 1) / rows
        m.cylinder(cx, y + h * a, cz, radius(a) + 0.035, h / rows, tone(color, 1.0 if i % 2 else 0.9), sides=sides,
                   r_top=radius(b) if i + 1 < rows else 0.0)


def _raised(m: Mesh, x, y, z, w, h, color, rnd, count, yaw=0.0, size=0.5) -> None:
    """Jednotlivé kvádry vystouplé ze stěny w × h (x, y, z = střed spodní hrany), ať plocha není hladká."""
    part = Mesh()
    for _ in range(count):
        sw = size * rnd.uniform(0.7, 1.25)
        part.box(rnd.uniform(-w / 2 + sw / 2, w / 2 - sw / 2), rnd.randrange(max(1, int(h / 0.42))) * 0.42, 0.0, sw, 0.34, 0.09,
                 tone(color, rnd.choice((0.9, 1.06, 1.12))))
    m.merge(part, offset=(x, y, z), rot_y=yaw)


def _merlons(m: Mesh, x, y, z, length, thick, color, cap, yaw=0.0, step=0.9, h=0.6) -> None:
    """Cimbuří: průběžná poprseň a zuby s krycí deskou."""
    part = Mesh()
    n = max(2, round(length / step))
    for k in range(n):
        px = length * ((k + 0.5) / n - 0.5)
        part.box(px, 0, 0, length / n * 0.56, h, thick, color)
        part.box(px, h, 0, length / n * 0.56 + 0.06, 0.08, thick + 0.06, cap)
    part.box(0, 0, 0, length, h * 0.36, thick * 0.9, color, top=cap)
    m.merge(part, offset=(x, y, z), rot_y=yaw)


def _rose(m: Mesh, x, y, z, r, outer, inner, frame, yaw=0.0) -> None:
    """Růžicové okno: kamenný kruh, dvě pole skla, paprsky a střed. y = střed kruhu."""
    n = 12
    ring = lambda k: [(math.cos(i / n * math.tau) * k, math.sin(i / n * math.tau) * k) for i in range(n)][::-1]
    flat = Mesh()
    flat.prism(ring(r), -0.03, 0.03, outer)
    flat.prism(ring(r * 0.62), -0.05, 0.03, inner)
    flat.prism(ring(r * 0.2), -0.12, 0.03, frame)
    big, small = ring(r + max(0.09, r * 0.14)), ring(r)
    for i in range(n):
        j = (i + 1) % n
        flat.prism([small[j], small[i], big[i], big[j]], -0.12, 0.03, tone(frame, 1.0 if i % 2 else 0.9))
    part = Mesh().merge(flat, rot_y=90)
    for i in range(n // 2):
        a = i / n * math.tau
        part.beam((-math.cos(a) * r, -math.sin(a) * r, 0.06), (math.cos(a) * r, math.sin(a) * r, 0.06), max(0.05, r * 0.07), frame)
    m.merge(part, offset=(x, y, z), rot_y=yaw)


# ---------------------------------------------------------------- opevnění

def kwall(style: str) -> Mesh:
    """Vysoká hradba 1 políčko: zkosená patka, kvádry na vazbu, ochoz na krakorcích a cimbuří s prolukami."""
    st = STYLES[style]
    m = Mesh()
    h = 4.2
    stone, top = st["stone"], st["top"]
    m.box(0, 0, 0, 1.02, 0.6, 1.5, st["base"], top=stone)
    m.box(0, 0.6, 0, 1.02, h - 0.6, 1.2, stone, top=top)
    joints = (0.12, -0.2, 0.3, -0.05, 0.22, -0.28, 0.05)            # spára v řadě; přes hranu dílce kámen pokračuje
    for k in range(7):
        y = 0.68 + k * 0.48
        for side in (-0.61, 0.61):
            for j, (a, b) in enumerate(((-0.51, joints[k] - 0.015), (joints[k] + 0.015, 0.51))):
                deep = 0.05 if (k + j) % 3 else 0.02
                m.box((a + b) / 2, y, side, b - a, 0.45, deep, tone(stone, (0.93, 1.05, 0.99, 1.1, 0.96)[(k * 2 + j) % 5]))
    for side in (-1, 1):                                            # krakorce pod ochozem
        for x in (-0.27, 0.23):
            m.box(x, h - 0.26, side * 0.66, 0.16, 0.26, 0.16, top)
    m.box(0, h, 0, 1.02, 0.12, 1.5, top)
    m.box(0, h + 0.12, 0, 1.02, 0.05, 0.9, hexc("#7a6a58"))
    for side in (-0.62, 0.62):
        m.box(0, h + 0.12, side, 1.02, 0.24, 0.24, stone, top=top)
        m.box(-0.23, h + 0.36, side, 0.5, 0.42, 0.24, stone)
        m.box(-0.23, h + 0.78, side, 0.56, 0.07, 0.3, top)
    return m


def ktower(style: str) -> Mesh:
    """Okrouhlá hradební věž 3×3: sokl, střílny s ostěním, ochoz na krakorcích, kuželová střecha
    (slate: nástavba s praporem, rural: dřevěné podsebití pod širokou střechou)."""
    st = STYLES[style]
    m = Mesh()
    rnd = random.Random(7)
    stone, top = st["stone"], st["top"]
    r, h, n = 1.35, 7.2, 12
    board = shade(st["timber"], 1.5)
    m.cylinder(0, 0, 0, r + 0.2, 1.0, st["base"], sides=n, r_top=r, top=stone)
    m.cylinder(0, 1.0, 0, r, h - 1.0, stone, sides=n, top=top)
    m.cylinder(0, 4.05, 0, r + 0.07, 0.14, top, sides=n)
    for i in range(n):
        x, z, yaw = _around(0, 0, r, i, n)
        window = i in (1, 4, 7, 10)
        for y in rnd.sample([1.25, 1.75, 3.55, 4.5, 6.0] if window else [1.25, 1.75, 2.25, 2.75, 3.3, 4.5, 5.0, 5.5, 6.0], 3):
            m.merge(Mesh().box(rnd.uniform(-0.1, 0.1), 0, 0, rnd.uniform(0.34, 0.48), 0.36, 0.07, tone(stone, rnd.choice((0.9, 1.07, 1.13)))),
                    offset=(x, y, z), rot_y=yaw)
        if window:
            _slit(m, x, 2.4 if i in (1, 7) else 2.7, z, top, yaw)
            _slit(m, x, 5.1, z, top, yaw, 0.5)
        x, z, yaw = _around(0, 0, r + 0.1, i, n)                    # krakorce pod ochozem
        m.merge(Mesh().box(0, 0, 0, 0.16, 0.36, 0.26, top), offset=(x, h - 0.66, z), rot_y=yaw)
        x, z, yaw = _around(0, 0, r + 0.08, i, n)                   # poprseň a zuby
        if style == "rural":                                        # prkenná stěna ochozu, každý druhý díl s okénkem
            part = Mesh()
            for k in range(3):
                part.box(-0.26 + 0.26 * k, -0.12, 0.02, 0.25, 0.7, 0.09, tone(board, (0.92, 1.08, 1.0)[(k + i) % 3]))
            part.box(-0.4, -0.2, 0.05, 0.12, 1.3, 0.14, st["timber"])
            part.box(0, 0.56, 0.02, 0.84, 0.09, 0.15, st["timber"])
            if i % 2:
                part.box(0, 0.65, 0.0, 0.8, 0.42, 0.07, tone(board, 0.86))
            m.merge(part, offset=(x, h + 0.2, z), rot_y=yaw)
            continue
        part = Mesh().box(0, 0, 0, 0.8, 0.2, 0.22, stone, top=top)
        if i % 2 == 0:
            part.box(0, 0.2, 0, 0.5, 0.36, 0.24, stone)
            part.box(0, 0.56, 0, 0.56, 0.07, 0.3, top)
        m.merge(part, offset=(x, h + 0.2, z), rot_y=yaw)
    m.cylinder(0, h - 0.3, 0, r + 0.22, 0.5, top, sides=n)
    if style == "slate":
        m.cylinder(0, h + 0.2, 0, 0.9, 1.4, stone, sides=8, top=top)
        for i in (0, 2, 4, 6):
            x, z, yaw = _around(0, 0, 0.9, i, 8)
            _slit(m, x, h + 0.75, z, top, yaw, 0.45)
        _spire(m, 0, h + 1.6, 0, 1.0, 1.3, st["cone"], sides=8, rows=4, flare=0.06)
        m.box(0, h + 2.75, 0, 0.05, 1.2, 0.05, IRON)
        m.box(0.28, h + 3.45, 0, 0.5, 0.35, 0.03, st["banner"])
    elif style == "rural":
        m.cylinder(0, h + 0.15, 0, r - 0.4, 1.2, stone, sides=n)
        m.cylinder(0, h + 1.27, 0, r + 0.16, 0.1, st["timber"], sides=n)
        _spire(m, 0, h + 1.33, 0, r + 0.2, 2.0, st["cone"], sides=n, rows=6, flare=0.12)
        m.cylinder(0, h + 3.2, 0, 0.05, 0.55, st["timber"], sides=5, r_top=0.02)
    else:
        # střecha stojí uvnitř cimbuří (D-255: dřív skrz ni zuby prorůstaly)
        tall = 2.9 if style == "white" else 2.4
        m.cylinder(0, h + 0.15, 0, r - 0.32, 0.35, stone, sides=n)
        _spire(m, 0, h + 0.42, 0, r - 0.24, tall, st["cone"], sides=n, rows=5, flare=0.05)
        m.cylinder(0, h + tall + 0.25, 0, 0.06, 0.75, st["trim"], sides=4, r_top=0.0)
        if style == "white":
            m.blob(0, h + tall + 0.5, 0, 0.12, st["trim"], 3)
    return m


def gatehouse(style: str) -> Mesh:
    """Hlavní městská brána 3 políčka široká (průchod podél z): dvě hranolové věže, klenutý průjezd s mříží v drážce
    a otevřenými vraty, padací díry pod cimbuřím, erb."""
    st = STYLES[style]
    m = Mesh()
    rnd = random.Random(12 if style == "rural" else 11)
    stone, top, base = st["stone"], st["top"], st["base"]
    board = shade(st["timber"], 1.5)
    h = 6.4
    for sx in (-1, 1):
        x = sx * 1.25
        m.box(x, 0, 0, 1.0, h, 1.8, stone, top=top)
        m.box(x, 0, 0, 1.15, 0.7, 1.95, base)
        for y in (3.45, h - 0.12):
            m.box(x, y, 0, 1.1, 0.12, 1.9, top)
        for sz in (-1, 1):
            for k in range(13):                                     # nároží
                a = 0.34 if k % 2 == 0 else 0.2
                m.box(sx * (1.77 - a / 2), 0.74 + k * 0.43, sz * 0.82, a, 0.36, 0.2, top)
            yaw = 0 if sz > 0 else 180
            for y in (1.9, 4.4):
                _slit(m, x, y, sz * 0.91, top, yaw)
            _raised(m, x, 0.8, sz * 0.88, 0.8, 5.2, stone, rnd, 7, yaw, 0.32)
        _slit(m, sx * 1.76, 4.9, 0, top, 90 * sx)
        _raised(m, sx * 1.73, 0.8, 0, 1.4, 5.2, stone, rnd, 6, 90 * sx, 0.4)
        if style == "slate":
            for sz in (-1, 1):
                _merlons(m, x, h, sz * 0.8, 1.0, 0.24, stone, top, step=0.5, h=0.5)
            _merlons(m, sx * 1.66, h, 0, 1.4, 0.24, stone, top, yaw=90, step=0.5, h=0.5)
            m.box(x, h, 0, 0.6, 0.06, 1.3, hexc("#7a6a58"))
        elif style == "rural":
            m.box(x, h, 0, 1.3, 0.12, 2.1, st["timber"])
            m.box(x, h + 0.12, 0, 1.2, 0.78, 2.0, board)
            for sz in (-1, 1):
                for k in range(5):                                  # svislá prkna, trámy a okénko
                    m.box(x - 0.48 + 0.24 * k, h + 0.12, sz * 1.0, 0.2, 0.78, 0.05, tone(board, (0.9, 1.1, 1.0)[k % 3]))
                m.box(x, h + 0.4, sz * 1.02, 0.26, 0.3, 0.05, GLASS_DARK)
                m.box(x, h + 0.34, sz * 1.03, 0.4, 0.06, 0.1, st["timber"])
                for k in (-0.55, 0.55):
                    m.box(x + k, h + 0.12, sz * 0.99, 0.12, 0.78, 0.12, st["timber"])
                    m.beam((x + k, h - 0.45, sz * 0.9), (x + k, h + 0.04, sz * 1.02), 0.1, st["timber"])
            for k in range(7):
                m.box(x + sx * 0.6, h + 0.12, -0.78 + 0.26 * k, 0.05, 0.78, 0.22, tone(board, (1.06, 0.9, 1.0)[k % 3]))
            m.box(x + sx * 0.62, h + 0.4, 0, 0.05, 0.3, 0.26, GLASS_DARK)
            m.box(x, h + 0.9, 0, 1.3, 0.1, 2.1, st["timber"])
            _hip(m, x, h + 1.0, 0, 1.2, 2.0, 1.3, st["cone"], over=0.18, rows=5)
        else:
            _hip(m, x, h, 0, 1.0, 1.8, 1.45, st["cone"], over=0.14, rows=5)
            for sz in (-1, 1):
                m.cylinder(x, h + 1.4, sz * 0.36, 0.05, 0.5, st["trim"], sides=4, r_top=0.0)
        # vrata otevřená podél stěny průjezdu a drážka mříže
        m.box(sx * 0.7, 0.02, -0.44, 0.06, 2.3, 0.72, DOOR)
        for y in (0.4, 1.2, 2.0):
            m.box(sx * 0.665, y, -0.44, 0.02, 0.07, 0.72, IRON)
        for sz in (-0.09, 0.09):
            m.box(sx * 0.735, 0, 0.45 + sz, 0.05, 2.3, 0.06, top)
        m.box(sx * 0.745, 0, 0.45, 0.02, 2.3, 0.12, GLASS_DARK)
    _arch(m, 0.75, 2.25, 0.75, 3.3, -0.85, 0.85, stone, n=8, ring=top, width=0.22, out=0.12)
    m.box(0, 3.3, 0, 1.5, 2.7, 1.7, stone, top=top)
    for k in range(-3, 4):                                          # vytažená mříž
        m.box(k * 0.2, 2.16, 0.45, 0.05, 0.9, 0.05, IRON)
        m.cylinder(k * 0.2, 2.02, 0.45, 0.0, 0.14, IRON, sides=4, r_top=0.04)
    for y in (2.24, 2.5, 2.76):
        m.box(0, y, 0.45, 1.44, 0.05, 0.06, IRON)
    for sz in (-1, 1):                                              # padací díry a cimbuří mezi věžemi
        for k in range(4):
            m.box(-0.57 + k * 0.38, 5.55, sz * 0.95, 0.16, 0.4, 0.26, top)
        m.box(0, 5.95, sz * 0.95, 1.5, 0.12, 0.32, top)
        if style == "rural":                                        # krytý můstek mezi věžemi
            for k in range(4):
                m.box(-0.54 + 0.36 * k, 6.07, sz * 0.97, 0.33, 0.5, 0.07, tone(board, (1.0, 0.9, 1.1)[k % 3]))
            m.box(0, 6.55, sz * 0.97, 1.46, 0.08, 0.12, st["timber"])
            for k in (-0.36, 0.36):
                m.box(k, 6.05, sz * 0.97, 0.1, 1.0, 0.11, st["timber"])
            m.box(0, 6.98, sz * 0.97, 1.46, 0.1, 0.12, st["timber"])
        else:
            _merlons(m, 0, 6.07, sz * 0.97, 1.46, 0.22, stone, top, step=0.5, h=0.5)
        for sx in (-1, 1):
            _lancet(m, sx * (0.5 if sz > 0 else 0.36), 4.35, sz * 0.86, 0.24, 0.75, st["window"] if sx > 0 else GLASS_DARK, top,
                    0 if sz > 0 else 180, bars=0)
    if style == "rural":
        m.gable_roof(1.36, 2.0, 7.06, 0.62, st["cone"], overhang=0.1, thickness=0.07, steps=4, truss=True)
    m.box(0, 4.2, 0.87, 0.5, 0.95, 0.05, st["banner"])
    m.box(0, 5.15, 0.9, 0.6, 0.07, 0.07, st["timber"])
    m.box(0, 4.5, 0.9, 0.24, 0.34, 0.04, st["trim"])
    return m


# ---------------------------------------------------------------- velké stavby

def _wing(m: Mesh, st, x, z, w, d, y0, h, rise, stone, roof, rnd, along="x") -> None:
    """Palácové křídlo: okna na všech stranách, nároží, římsy, střecha se štíty, vikýři a komínem."""
    top = st["top"]
    m.box(x, y0, z, w, h, d, stone)
    m.box(x, y0, z, w + 0.3, 0.7, d + 0.3, st["base"], top=top)
    m.box(x, y0 + h - 0.3, z, w + 0.3, 0.3, d + 0.3, top)
    levels = range(1, max(2, int(h / 2.4)))
    for fl in levels:
        if fl > 1:
            m.box(x, y0 + fl * 2.4 - 0.5, z, w + 0.12, 0.12, d + 0.12, top)
    for yaw, length, off in ((0, w, d / 2), (180, w, d / 2), (90, d, w / 2), (-90, d, w / 2)):
        side = Mesh()
        n = max(1, int(length / 1.7))
        for fl in levels:
            for k in range(n):
                _lancet(side, length * ((k + 0.5) / n - 0.5), y0 + fl * 2.4, 0.01, 0.5, 1.15,
                        st["window"] if rnd.random() < 0.35 else GLASS_DARK, top, rise=0.3)
        _raised(side, 0, y0 + 0.8, -0.02, length - 0.8, h - 1.4, stone, rnd, int(length * h / 7), 0, 0.6)
        a = math.radians(yaw)
        m.merge(side, offset=(x + math.sin(a) * off, 0, z + math.cos(a) * off), rot_y=yaw)
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k in range(int((h - 1.0) / 0.62)):
                a, b = (0.7, 0.42) if k % 2 else (0.42, 0.7)
                m.box(x + sx * (w / 2 + 0.04 - a / 2), y0 + 0.72 + k * 0.62, z + sz * (d / 2 + 0.04 - b / 2), a, 0.52, b, top)
    turn = along == "z"
    length, depth = (d, w) if turn else (w, d)
    r = Mesh().gable_roof(length, depth, 0, rise, roof, overhang=0.35, thickness=0.12, steps=9, tiles=max(8, int(length * 1.6)))
    _gable_ends(r, length, depth, 0, rise, stone)
    n = max(1, int(length / 2.6))
    for sz in (-1, 1):
        for k in range(n):
            part = Mesh()
            dormer(part, 0, rise * 0.12, depth * 0.40, 0.8, 0.85, depth * 0.3, stone, tone(roof, 0.9))
            _lancet(part, 0, rise * 0.12 + 0.18, depth * 0.40 + 0.01, 0.36, 0.6, st["window"] if (k + sz) % 2 else GLASS_DARK, top, rise=0.2, bars=0)
            r.merge(part, offset=(length * ((k + 0.5) / n - 0.5), 0, 0), rot_y=0 if sz > 0 else 180)
    for sx in (-1, 1):
        _lancet(r, sx * (length / 2 + 0.01), rise * 0.22, 0, 0.5, 0.95, GLASS_DARK, top, 90 * sx, rise=0.42, bars=0)
    chimney(r, length * 0.3, -depth * 0.14, rise * 0.45, rise + 0.9, 0.55, st["base"], top)
    m.merge(r, offset=(x, y0 + h, z), rot_y=90 if turn else 0)


def _round_tower(m: Mesh, st, x, y, z, r, h, stone, sides=12, every=3.2, first=3.0) -> None:
    """Oblý trup velké věže: pásové římsy a okna s ostěním kolem dokola."""
    top = st["top"]
    m.cylinder(x, y, z, r, h, stone, sides=sides, top=top)
    level = 0
    while first + level * every < h - 1.6:
        yy = y + first + level * every
        m.cylinder(x, yy - 0.55, z, r + 0.1, 0.18, top, sides=sides)
        for i in range(level % 2, sides, 3):
            wx, wz, yaw = _around(x, z, r + 0.01, i, sides)
            _lancet(m, wx, yy, wz, min(0.42, r * 0.3), 1.15, st["window"] if (i + level) % 4 == 0 else GLASS_DARK, top, yaw, bars=0)
        level += 1


def grand_castle(style: str) -> Mesh:
    """Hrad na kopci (21×17 políček): obvodový palác, donjon, věže. Každý styl má jinou siluetu."""
    st = STYLES[style]
    m = Mesh()
    rnd = random.Random(21)
    stone, top, roof = st["stone"], st["top"], st["cone"]
    m.box(0, 0, 0, 21.5, 0.6, 17.5, st["base"], top=stone)   # podstava širší než hradby (D-255)
    # hradby kolem nádvoří: opěráky, střílny, ochoz na krakorcích a cimbuří
    for yaw, length, off in ((0, 20.0, 8.0), (180, 20.0, 8.0), (90, 16.0, 10.0), (-90, 16.0, 10.0)):
        part = Mesh()
        part.box(0, 0.6, 0, length, 4.6, 1.1, stone, top=top)
        part.box(0, 0.6, 0.05, length, 0.8, 1.2, st["base"], top=top)
        n = round(length / 3.3)
        for k in range(n + 1):
            x = length * (k / n - 0.5)
            if abs(x) < length / 2 - 1.8 and (yaw or abs(x) > 2.9):
                part.box(x, 0.6, 0.62, 0.7, 3.1, 0.5, stone, top=top)
                part.prism([(0.87, 3.7), (0.37, 3.7), (0.37, 4.5)], x - 0.35, x + 0.35, top)
            mid = x + length / n / 2
            if k < n and (yaw or abs(mid) > 2.9) and abs(mid) < length / 2 - 1.8:
                _slit(part, mid, 2.5, 0.56, top, 0, 0.9)
        for k in range(int(length / 0.8)):
            part.box(-length / 2 + 0.4 + k * 0.8, 4.75, 0.6, 0.24, 0.45, 0.3, top)
        part.box(0, 5.2, 0, length, 0.18, 1.5, top)
        for side in (-0.62, 0.62):
            _merlons(part, 0, 5.38, side, length, 0.26, stone, top, step=1.0, h=0.65)
        _raised(part, 0, 1.5, 0.52, length - 3.0, 3.0, stone, rnd, int(length * 1.3), 0, 0.6)
        a = math.radians(yaw)
        m.merge(part, offset=(math.sin(a) * off, 0, math.cos(a) * off), rot_y=yaw)
    corner = Mesh().merge(ktower(style), scale=1.35)
    for x, z in ((-10, -8), (10, -8), (-10, 8), (10, 8)):
        m.merge(corner, offset=(x, 0.0, z))   # patky věží stojí na zemi
    # palácová křídla
    wings = {
        "river": [(-5.5, -4.5, 8.0, 5.5, 8.5, "x"), (5.0, -3.5, 7.0, 7.0, 10.0, "z"), (-6.0, 3.5, 6.0, 5.0, 7.0, "x")],
        "slate": [(0, -4.8, 16.0, 5.0, 9.0, "x"), (-6.5, 2.0, 5.0, 8.0, 8.0, "z"), (6.5, 2.0, 5.0, 8.0, 8.0, "z")],
        "white": [(0, -4.5, 12.0, 6.0, 10.5, "x"), (-6.5, 2.5, 5.0, 6.0, 8.5, "z"), (6.5, 2.5, 5.0, 6.0, 8.5, "z")],
    }[style]
    for x, z, w, d, h, along in wings:
        _wing(m, st, x, z, w, d, 0.6, h, 3.0 if style != "white" else 2.6, stone, roof, rnd, along)
    # donjon / dominanta
    if style == "river":
        # vysoká okrouhlá věž s arkádovým ochozem a barevnou helmicí (krumlovská silueta)
        x, z, gold = 4.5, 3.0, hexc("#e9c26a")
        m.cylinder(x, 0.6, z, 2.35, 1.6, st["base"], sides=14, r_top=2.0, top=top)
        _round_tower(m, st, x, 0.6, z, 2.0, 20.0, stone, 14)
        for i in range(14):
            wx, wz, yaw = _around(x, z, 2.2, i, 14)
            m.merge(Mesh().box(0, 0, 0, 0.26, 0.7, 0.5, top), offset=(wx, 19.9, wz), rot_y=yaw)
            wx, wz, yaw = _around(x, z, 2.45, i, 14)
            part = Mesh().box(0, 0, 0, 1.12, 0.75, 0.16, stone, top=top)
            _arch(part, 0.42, 1.55, 0.42, 2.25, -0.08, 0.08, stone, n=4)
            for sx in (-1, 1):
                part.box(sx * 0.49, 0.7, 0, 0.14, 1.6, 0.18, top)
            m.merge(part, offset=(wx, 21.1, wz), rot_y=yaw)
        m.cylinder(x, 20.6, z, 2.6, 0.5, top, sides=14)
        m.cylinder(x, 21.1, z, 1.7, 2.4, gold, sides=14)
        m.cylinder(x, 23.3, z, 2.62, 0.16, top, sides=14)
        _spire(m, x, 23.45, z, 2.45, 3.0, roof, sides=14, rows=5, flare=0.1)
        m.cylinder(x, 24.9, z, 1.25, 1.6, gold, sides=14, top=top)
        for i in range(0, 14, 2):
            wx, wz, yaw = _around(x, z, 1.25, i, 14)
            _lancet(m, wx, 25.25, wz, 0.26, 0.85, GLASS_DARK, top, yaw, bars=0)
        m.cylinder(x, 26.45, z, 1.42, 0.14, top, sides=14)
        _spire(m, x, 26.55, z, 1.35, 2.4, roof, sides=14, rows=5, flare=0.08)
        m.box(x, 28.8, z, 0.07, 1.4, 0.07, IRON)
        m.box(x + 0.42, 29.6, z, 0.8, 0.5, 0.03, st["banner"])
    elif style == "slate":
        # mohutný hranolový donjon s nárožními věžičkami
        m.box(0, 0.6, 1.5, 7.0, 22.0, 7.0, stone, top=top)
        _frustum(m, 0, 0.6, 1.5, 8.2, 8.2, 7.0, 7.0, 2.4, st["base"])
        for y in (7.6, 13.6, 18.4):
            m.box(0, y, 1.5, 7.25, 0.3, 7.25, top)
        for yaw in (0, 90, 180, -90):
            part = Mesh()
            for x in (-1.75, 1.75):                                 # lizény mezi okny
                part.box(x, 2.6, 0.08, 0.55, 18.6, 0.3, stone, top=top)
            for y, w, h in ((4.2, 0.6, 1.5), (9.2, 0.7, 2.0), (14.8, 0.9, 2.4), (19.3, 0.6, 1.4)):
                for x in ((0.0,) if w > 0.85 else (-0.85, 0.85)):
                    _lancet(part, x, y, 0.02, w, h, st["window"] if y > 14 else GLASS_DARK, top, rise=w * 0.8)
            for k in range(9):
                part.box(-3.2 + k * 0.8, 21.8, 0.2, 0.3, 0.8, 0.5, top)
            part.box(0, 22.6, 0.2, 7.6, 0.2, 0.6, top)
            _merlons(part, 0, 22.8, 0.32, 7.4, 0.32, stone, top, step=1.05, h=0.8)
            _raised(part, 0, 2.8, -0.02, 6.4, 18.5, stone, rnd, 40, 0, 0.7)
            a = math.radians(yaw)
            m.merge(part, offset=(math.sin(a) * 3.5, 0, 1.5 + math.cos(a) * 3.5), rot_y=yaw)
        for sx in (-3.5, 3.5):
            for sz in (-2.0, 5.0):
                m.cylinder(sx, 14.6, sz, 0.25, 1.4, top, sides=10, r_top=1.0)
                _round_tower(m, st, sx, 16.0, sz, 0.95, 8.5, stone, 10, first=2.4)
                m.cylinder(sx, 24.4, sz, 1.15, 0.22, top, sides=10)
                _spire(m, sx, 24.6, sz, 1.1, 3.2, roof, sides=10, rows=5, flare=0.08)
                m.cylinder(sx, 27.6, sz, 0.06, 0.7, st["trim"], sides=4, r_top=0.0)
        m.box(0, 22.6, 1.5, 4.4, 1.4, 4.4, stone)
        _hip(m, 0, 24.0, 1.5, 4.4, 4.4, 5.2, roof, over=0.3, rows=8)
        m.box(0, 29.0, 1.5, 0.08, 1.8, 0.08, IRON)
        m.box(0.55, 30.0, 1.5, 1.0, 0.65, 0.03, st["banner"])
    else:
        # bílý palác: štíhlé věže s modrými špicemi a zlatými makovicemi
        for x, z, rr, h in ((0, -1.0, 1.9, 24.0), (-4.0, 0.5, 1.2, 17.0), (4.0, 0.5, 1.2, 17.0), (-2.0, -5.0, 0.9, 14.0), (2.0, -5.0, 0.9, 14.0)):
            m.cylinder(x, 0.6, z, rr + 0.25, 1.4, st["base"], sides=12, r_top=rr, top=top)
            _round_tower(m, st, x, 0.6, z, rr, h, stone, 12)
            for i in range(12):
                wx, wz, yaw = _around(x, z, rr + 0.08, i, 12)
                m.merge(Mesh().box(0, 0, 0, rr * 0.16, 0.5, 0.26, st["trim"]), offset=(wx, 0.6 + h - 0.7, wz), rot_y=yaw)
            m.cylinder(x, 0.6 + h - 0.2, z, rr + 0.28, 0.3, st["trim"], sides=12)
            m.cylinder(x, 0.6 + h + 0.1, z, rr + 0.22, 0.45, stone, sides=12, top=top)
            _spire(m, x, 0.6 + h + 0.5, z, rr + 0.18, rr * 4.2, roof, sides=12, rows=7, flare=0.1)
            m.blob(x, 0.6 + h + 0.5 + rr * 4.2, z, 0.25, st["trim"], 5)
            m.cylinder(x, 0.7 + h + 0.5 + rr * 4.2, z, 0.06, 0.8, st["trim"], sides=4, r_top=0.0)
    # brána do nádvoří (+z): klenutý portál, spuštěná mříž, dvě věžice
    for sx in (-1, 1):
        m.box(sx * 1.35, 0.6, 8.0, 0.9, 6.0, 1.7, stone, top=top)
        m.cylinder(sx * 1.85, 0.0, 8.75, 0.62, 7.4, stone, sides=8, top=top)
        m.cylinder(sx * 1.85, 0.0, 8.75, 0.78, 1.2, st["base"], sides=8, r_top=0.62)
        m.cylinder(sx * 1.85, 7.3, 8.75, 0.78, 0.25, top, sides=8)
        _spire(m, sx * 1.85, 7.5, 8.75, 0.72, 1.9, roof, sides=8, rows=5, flare=0.06)
        for i in (1, 2):
            x, z, yaw = _around(sx * 1.85, 8.75, 0.62, i, 8)
            _slit(m, x, 2.8 + 1.6 * i, z, top, yaw)
    _arch(m, 0.9, 2.7, 0.9, 4.4, 7.2, 8.8, stone, n=8, ring=top, width=0.3, out=0.14, faces=(1,))
    m.box(0, 4.4, 8.0, 1.8, 2.2, 1.6, stone, top=top)
    m.box(0, 0.6, 8.56, 1.8, 3.1, 0.08, hexc("#1f1a2e"))
    for k in range(-3, 4):
        m.box(k * 0.26, 0.6, 8.68, 0.07, 3.1, 0.07, IRON)
    for y in (0.9, 1.5, 2.1, 2.7, 3.2):
        m.box(0, y, 8.68, 1.8, 0.07, 0.08, IRON)
    m.box(0, 4.75, 8.83, 0.9, 1.15, 0.05, st["banner"])
    m.box(0, 5.9, 8.86, 1.1, 0.08, 0.1, st["timber"])
    m.box(0, 5.1, 8.86, 0.4, 0.45, 0.04, st["trim"])
    _merlons(m, 0, 6.6, 8.7, 2.6, 0.26, stone, top, step=0.8, h=0.6)
    for i in range(3):   # schody k bráně
        m.box(0, 0, 8.95 + i * 0.38, 2.6, 0.45 - i * 0.15, 0.4, st["base"], top=top)
    return m


def cathedral(style: str) -> Mesh:
    """Katedrála 9×17: trojlodí, transept, dvojvěžové průčelí (+z) se stupňovitým portálem a rozetou, opěrný systém."""
    st = STYLES[style]
    m = Mesh()
    rnd = random.Random(31)
    stone, top, roof = st["stone"], st["top"], hexc(st["roof"][1])
    red, blue, violet = hexc("#b0453b"), hexc("#4f6fb0"), hexc("#6d5ba8")
    m.box(0, 0, 0, 9.0, 0.5, 17.0, st["base"], top=stone)
    m.box(0, 0.5, -0.5, 5.0, 9.0, 14.0, stone)
    m.box(0, 9.2, -0.5, 5.3, 0.3, 14.1, top)
    beside_transept = lambda z: -5.6 < z < -1.4                     # tady stojí příčná loď
    for sx in (-1, 1):
        side = 90 * sx
        aisle = shade(stone, 0.95)
        m.box(sx * 3.3, 0.5, -0.5, 1.8, 5.0, 14.0, aisle)
        m.box(sx * 3.3, 0.5, -0.5, 2.0, 0.6, 14.1, st["base"], top=top)
        m.box(sx * 3.3, 5.2, -0.5, 2.0, 0.3, 14.1, top)
        r = Mesh().gable_roof(14.0, 1.8, 0, 1.0, shade(roof, 0.9), overhang=0.1, steps=4, tiles=16)
        m.merge(r, offset=(sx * 3.3, 5.5, -0.5), rot_y=90)
        for k in range(6):
            z = -6.5 + k * 2.3
            if not beside_transept(z):                              # opěrák s fiálou a opěrný oblouk
                m.box(sx * 4.3, 0.5, z, 0.5, 4.4, 0.6, stone, top=top)
                m.box(sx * 4.3, 4.9, z, 0.6, 0.18, 0.7, top)
                m.box(sx * 4.3, 5.08, z, 0.34, 0.8, 0.4, stone)
                _spire(m, sx * 4.3, 5.88, z, 0.28, 1.1, top, sides=4, rows=2)
                m.beam((sx * 4.25, 5.3, z), (sx * 3.2, 7.35, z), 0.3, top)
                m.beam((sx * 3.25, 7.3, z), (sx * 2.45, 8.0, z), 0.3, top)
            z += 1.15
            if not beside_transept(z) and z < 5.4:
                _lancet(m, sx * 4.21, 1.4, z, 0.8, 3.1, violet if k % 2 else red, top, side)
                _lancet(m, sx * 2.51, 6.6, z, 0.7, 2.3, blue, top, side)
        _raised(m, sx * 4.19, 1.2, 2.0, 7.0, 3.6, aisle, rnd, 14, side, 0.45)
    nave = Mesh().gable_roof(14.0, 5.0, 0, 3.4, roof, overhang=0.2, thickness=0.12, steps=10, tiles=22)
    _gable_ends(nave, 14.0, 5.0, 0, 3.4, stone)
    m.merge(nave, offset=(0, 9.5, -0.5), rot_y=90)
    # transept s vlastními okny a štíty
    m.box(0, 0.5, -3.5, 9.0, 8.0, 3.6, stone)
    m.box(0, 0.5, -3.5, 9.2, 0.6, 3.8, st["base"], top=top)
    m.box(0, 8.2, -3.5, 9.2, 0.3, 3.8, top)
    tr = Mesh().gable_roof(9.0, 3.6, 0, 2.8, roof, overhang=0.2, thickness=0.12, steps=8, tiles=14)
    _gable_ends(tr, 9.0, 3.6, 0, 2.8, stone)
    m.merge(tr, offset=(0, 8.5, -3.5))
    for sx in (-1, 1):
        for z in (-4.35, -2.65):
            _lancet(m, sx * 4.51, 2.2, z, 0.75, 4.6, blue if z < -3 else red, top, 90 * sx)
        _rose(m, sx * 4.51, 9.5, -3.5, 0.6, red, blue, top, 90 * sx)
        for z in (-5.25, -1.75):
            m.box(sx * 4.4, 0.5, z, 0.5, 8.4, 0.5, stone, top=top)
            _spire(m, sx * 4.4, 8.9, z, 0.34, 1.5, top, sides=4, rows=3)
    m.cylinder(0, 11.0, -3.5, 1.1, 1.9, stone, sides=8, top=top)     # sanktusník nad křížením
    for i in range(8):
        x, z, yaw = _around(0, -3.5, 1.1, i, 8)
        _lancet(m, x, 11.75, z, 0.32, 0.9, GLASS_DARK, top, yaw, bars=0)
    m.cylinder(0, 12.9, -3.5, 1.25, 0.18, top, sides=8)
    _spire(m, 0, 13.05, -3.5, 1.2, 5.6, roof, sides=8, rows=7, flare=0.08)
    m.cylinder(0, 18.5, -3.5, 0.06, 0.8, st["trim"], sides=4, r_top=0.0)
    # apsida s okny a opěráky
    m.cylinder(0, 0.5, -7.5, 2.5, 7.0, stone, sides=10)
    m.cylinder(0, 0.5, -7.5, 2.65, 0.6, st["base"], sides=10, top=top)
    m.cylinder(0, 7.2, -7.5, 2.65, 0.3, top, sides=10)
    _spire(m, 0, 7.5, -7.5, 2.6, 2.8, roof, sides=10, rows=6, flare=0.08)
    for i in range(5, 10):
        x, z, yaw = _around(0, -7.5, 2.51, i, 10)
        _lancet(m, x, 1.9, z, 0.7, 4.4, (red, blue, violet)[i % 3], top, yaw)
        if i > 5:
            a = i / 10 * math.tau
            m.merge(Mesh().box(0, 0, 0, 0.34, 6.0, 0.5, stone, top=top),
                    offset=(math.cos(a) * 2.55, 0.5, -7.5 + math.sin(a) * 2.55), rot_y=90 - math.degrees(a))
    # průčelí s věžemi
    for sx in (-1, 1):
        x = sx * 2.9
        m.box(x, 0.5, 6.8, 2.6, 15.0, 2.6, stone, top=top)
        m.box(x, 0.5, 6.8, 2.8, 0.7, 2.8, st["base"], top=top)
        for y in (5.0, 8.4, 11.6):
            m.box(x, y, 6.8, 2.76, 0.2, 2.76, top)
        for cx in (-1, 1):                                          # nárožní opěráky s fiálami
            for cz in (-1, 1):
                m.box(x + cx * 1.18, 0.5, 6.8 + cz * 1.18, 0.44, 12.6, 0.44, stone, top=top)
                m.box(x + cx * 1.12, 15.8, 6.8 + cz * 1.12, 0.36, 0.7, 0.36, stone)
                _spire(m, x + cx * 1.12, 16.5, 6.8 + cz * 1.12, 0.28, 1.2, top, sides=4, rows=2)
        for yaw in (0, 180, 90, -90):
            part = Mesh()
            for y, h, glass in ((1.6, 2.8, violet), (5.7, 2.2, GLASS_DARK), (9.1, 2.0, GLASS_DARK), (12.2, 2.7, GLASS_DARK)):
                if (yaw == 180 and y < 9) or (yaw == -90 * sx and y < 11):
                    continue                                        # tady přiléhá loď
                if y > 12:                                          # zvonice: sdružená okna se žaluziemi
                    for t in (-0.42, 0.42):
                        _lancet(part, t, y, 0, 0.55, h, glass, top, bars=0)
                        for k in range(4):
                            part.box(t, y + 0.3 + k * 0.42, 0.04, 0.5, 0.06, 0.08, st["timber"])
                else:
                    _lancet(part, 0, y, 0, 0.8, h, glass, top)
            a = math.radians(yaw)
            m.merge(part, offset=(x + math.sin(a) * 1.31, 0, 6.8 + math.cos(a) * 1.31), rot_y=yaw)
        m.box(x, 15.4, 6.8, 2.9, 0.4, 2.9, top)
        if style == "white":
            _spire(m, x, 15.8, 6.8, 1.45, 9.0, roof, sides=8, rows=9, flare=0.06)
            m.blob(x, 24.9, 6.8, 0.3, st["trim"], 7)
        elif style == "slate":
            _hip(m, x, 15.8, 6.8, 2.3, 2.3, 7.0, roof, over=0.05, rows=8)
            m.cylinder(x, 22.6, 6.8, 0.07, 1.0, st["trim"], sides=4, r_top=0.0)
        else:
            m.cylinder(x, 15.8, 6.8, 1.25, 1.6, hexc("#e9c26a"), sides=8)
            for i in range(8):
                wx, wz, yaw = _around(x, 6.8, 1.25, i, 8)
                _lancet(m, wx, 16.1, wz, 0.4, 1.0, GLASS_DARK, top, yaw, bars=0)
            m.cylinder(x, 17.3, 6.8, 1.45, 0.16, top, sides=8)
            _spire(m, x, 17.4, 6.8, 1.4, 6.8, roof, sides=8, rows=8, flare=0.12)
            m.cylinder(x, 24.1, 6.8, 0.06, 0.9, st["trim"], sides=4, r_top=0.0)
    m.box(0, 0.5, 7.2, 3.4, 10.0, 1.2, stone, top=top)
    front = 7.8
    # stupňovitý portál: tři ustupující oblouky, dvoukřídlé dveře, tympanon
    for k, (half, depth) in enumerate(((1.35, 0.42), (1.12, 0.28), (0.9, 0.14))):
        color = (top, tone(stone, 0.94), st["trim"])[k]
        for sx in (-1, 1):
            m.box(sx * (half + 0.12), 0.5, front + depth / 2, 0.24, 2.3, depth, color)
        _arch(m, half, 2.8, half * 1.1, 2.8 + half * 1.1 + 0.02, front - 0.1, front, color, n=8, ring=color, width=0.24, out=depth, faces=(1,))
    m.box(0, 0.5, front + 0.03, 1.8, 2.3, 0.06, hexc("#1f1a2e"))
    _lancet(m, 0, 2.75, front + 0.02, 1.76, 1.05, violet, top, rise=0.98, n=8, bars=0)
    for sx in (-1, 1):
        door(m, sx * 0.43, 0.5, front + 0.07, 0.8, 2.15, DOOR, st["timber"])
    for i in range(2):                                              # schody před portálem
        m.box(0, 0, 8.6 + i * 0.32, 3.2, 0.34 - i * 0.17, 0.36, st["base"], top=top)
    m.box(0, 4.85, front + 0.1, 3.0, 0.22, 0.24, top)
    _rose(m, 0, 7.0, front + 0.02, 1.3, red, blue, top)
    m.box(0, 9.0, front + 0.1, 3.2, 0.2, 0.24, top)
    for k in range(5):                                              # galerie pod štítem
        _lancet(m, -1.12 + k * 0.56, 9.35, front + 0.02, 0.3, 0.9, GLASS_DARK, top, bars=0)
    gable = Mesh().prism([(1.7, 0.0), (-1.7, 0.0), (0.0, 2.4)], -0.5, 0.5, stone)
    m.merge(gable, offset=(0, 10.5, 7.2), rot_y=90)
    for sx in (-1, 1):
        m.beam((sx * 1.72, 10.5, 7.72), (0, 12.95, 7.72), 0.2, top)
        for t in (0.3, 0.6):
            m.blob(sx * 1.72 * (1 - t), 10.72 + 2.4 * t, 7.72, 0.13, top, 3)
    m.box(0, 11.0, 7.74, 0.14, 1.1, 0.08, st["trim"])
    m.box(0, 11.6, 7.74, 0.6, 0.14, 0.08, st["trim"])
    m.cylinder(0, 12.85, 7.6, 0.08, 1.0, st["trim"], sides=4, r_top=0.0)
    return m


def town_hall(style: str) -> Mesh:
    """Radnice 7×5: klenuté podloubí po celé šířce, sál, hodinová věž v průčelí s balkonem."""
    st = STYLES[style]
    m = Mesh()
    rnd = random.Random(41)
    plaster = shade(hexc(st["plaster"][0]), 0.9 if style == "white" else 1.0)
    stone, top, base = st["stone"], st["top"], st["base"]
    roof = hexc(st["roof"][0])
    board = shade(st["timber"], 1.5)
    w, back, front, mid = 6.6, -2.3, 2.2, 0.7                       # mid = zadní stěna podloubí
    d, zc = front - back, (front + back) / 2
    y1, y2, eave = 3.2, 5.4, 7.4
    m.box(0, 0, 0, 7.0, 0.4, 5.0, base, top=top)
    m.box(0, 0.4, (back + mid) / 2, w, y1 - 0.4, mid - back, plaster)
    # podloubí: pilíře a oblouky vpředu i na bocích
    bay = (w - 0.4) / 5
    for k in range(6):
        x = -w / 2 + 0.2 + k * bay
        m.box(x, 0.4, front - 0.2, 0.4, y1 - 0.4, 0.4, stone)
        m.box(x, 0.4, front - 0.2, 0.52, 0.3, 0.52, base, top=top)
        m.box(x, 2.2, front - 0.2, 0.5, 0.2, 0.5, top)
        if k < 5:
            _arch(m, bay / 2 - 0.2, 2.4, 0.42, y1, front - 0.4, front, stone, x=x + bay / 2, n=6, ring=top, width=0.13, out=0.06, faces=(1,))
    half = (front - 0.4 - mid) / 2
    for sx in (-1, 1):
        part = Mesh()
        _arch(part, half, 2.45, 0.5, y1, -0.2, 0.2, stone, n=6, ring=top, width=0.13, out=0.06, faces=(1,))
        m.merge(part, offset=(sx * (w / 2 - 0.2), 0, mid + half), rot_y=90 * sx)
    m.box(0, y1 - 0.12, mid + half, w - 0.8, 0.12, 2 * half, board)                           # strop podloubí s trámy
    for k in range(7):
        m.box(-w / 2 + 0.6 + k * (w - 1.2) / 6, y1 - 0.24, mid + half, 0.14, 0.13, 2 * half, st["timber"])
    wall = mid + 0.01
    for sx in (-1, 1):
        door(m, sx * 0.41, 0.4, wall, 0.78, 2.0, DOOR, st["timber"])
        for x in (1.75, 2.75):
            _lancet(m, sx * x, 1.15, wall, 0.62, 1.35, st["window"], top, rise=0.31)
        m.box(sx * 2.25, 0.4, mid + 0.25, 1.5, 0.45, 0.34, board)
    # sál v patře
    m.box(0, y1, zc, w, eave - y1, d, plaster)
    m.box(0, y1, zc, w + 0.24, 0.2, d + 0.24, top)
    m.box(0, y2, zc, w + 0.12, 0.12, d + 0.12, top)
    m.box(0, eave - 0.22, zc, w + 0.26, 0.22, d + 0.26, top)
    _quoins(m, top, w, d, y1 + 0.2, eave - 0.22, zc, 0.26)
    _quoins(m, top, w, mid - back, 0.4, y1, (back + mid) / 2, 0.26)
    pane = lambda share: st["window"] if rnd.random() < share else GLASS_DARK
    for y, h in ((y1 + 0.55, 1.35), (y2 + 0.4, 1.1)):
        for x in (-2.75, -1.75, 1.75, 2.75):
            _lancet(m, x, y, front + 0.01, 0.56, h, pane(0.5), top, rise=0.28)
        for x in (-2.6, -1.56, -0.52, 0.52, 1.56, 2.6):
            _lancet(m, x, y, back - 0.01, 0.52, h, pane(0.3), top, 180, rise=0.26)
        for sx in (-1, 1):
            for z in (-1.5, 0.0, 1.45):
                _lancet(m, sx * (w / 2 + 0.01), y, z, 0.52, h, pane(0.4), top, 90 * sx, rise=0.26)
    # zadní dveře a okna přízemí
    rear = Mesh()
    door(rear, 0, 0.4, 0, 0.86, 1.95, shade(DOOR, 0.9), st["timber"])
    for x in (-2.4, -1.3, 1.3, 2.4):
        _lancet(rear, x, 1.2, 0, 0.5, 1.2, GLASS_DARK, top, rise=0.25)
    m.merge(rear, offset=(0, 0, back - 0.01), rot_y=180)
    for sx in (-1, 1):
        for z in (-1.6, -0.3):
            _lancet(m, sx * (w / 2 + 0.01), 1.2, z, 0.5, 1.2, GLASS_DARK, top, 90 * sx, rise=0.25)
    rise = 2.6
    r = Mesh().gable_roof(w, d, 0, rise, roof, overhang=0.24, thickness=0.09, steps=9, tiles=14)
    _gable_ends(r, w, d, 0, rise, plaster)
    for sz in (-1, 1):
        for x in ((-2.2, 2.2) if sz > 0 else (-2.2, 0.0, 2.2)):
            part = Mesh()
            dormer(part, x, rise * 0.16, d * 0.40, 0.7, 0.66, 1.2, plaster, tone(roof, 0.88))
            _lancet(part, x, rise * 0.16 + 0.14, d * 0.40 + 0.01, 0.34, 0.46, pane(0.5), top, rise=0.17, bars=0)
            r.merge(part, rot_y=0 if sz > 0 else 180)
    for sx in (-1, 1):
        _lancet(r, sx * (w / 2 + 0.01), 0.55, 0, 0.5, 0.9, GLASS_DARK, top, 90 * sx, rise=0.25)
        chimney(r, sx * 2.7, -0.7, 1.2, rise + 0.6, 0.42, base, top)
    m.merge(r, offset=(0, eave, zc))
    # hodinová věž v líci průčelí, pod ní balkon nad vchodem
    tw = 1.8
    face = front + 0.04
    tz = face - tw / 2
    m.box(0, y1, tz, tw, 14.0 - y1, tw, stone, top=top)
    for y in (y2 + 1.9, 9.9, 12.0):
        m.box(0, y, tz, tw + 0.16, 0.16, tw + 0.16, top)
    _quoins(m, top, tw, tw, y1 + 0.2, 13.9, tz, 0.2)
    m.box(0, y1 + 0.02, face + 0.24, 1.9, 0.14, 0.62, top)
    for x in (-0.7, 0.0, 0.7):
        m.beam((x, y1 - 0.42, face - 0.02), (x, y1 + 0.02, face + 0.42), 0.14, top)
    for k in range(7):
        m.cylinder(-0.87 + k * 0.29, y1 + 0.16, face + 0.48, 0.05, 0.55, top, sides=6)
    m.box(0, y1 + 0.7, face + 0.48, 1.9, 0.1, 0.14, top)
    for sx in (-1, 1):
        m.box(sx * 0.88, y1 + 0.7, face + 0.22, 0.12, 0.1, 0.5, top)
        m.box(sx * 0.88, y1 + 0.16, face + 0.2, 0.08, 0.55, 0.08, top)
    door(m, 0, y1 + 0.18, face + 0.01, 0.7, 1.75, DOOR, st["timber"])
    m.box(0, y2 + 0.15, face + 0.02, 0.62, 1.1, 0.05, st["banner"])
    m.box(0, y2 + 1.25, face + 0.05, 0.8, 0.07, 0.09, st["timber"])
    m.box(0, y2 + 0.5, face + 0.05, 0.28, 0.34, 0.04, st["trim"])
    disc = [(math.cos(i / 12 * math.tau), math.sin(i / 12 * math.tau)) for i in range(12)][::-1]
    for yaw in (0, 90, 180, -90):                                   # ciferník a zvonice na čtyři strany
        clock = Mesh().prism([(u * 0.72, v * 0.72) for u, v in disc], -0.05, 0.03, st["trim"])
        clock.prism([(u * 0.62, v * 0.62) for u, v in disc], -0.07, 0.03, hexc("#f2ead0"))
        part = Mesh().merge(clock, offset=(0, 11.05, 0), rot_y=90)
        for u, v in disc:
            part.box(u * 0.52, 11.05 + v * 0.52 - 0.04, 0.075, 0.05, 0.08, 0.02, IRON)
        part.beam((0, 11.05, 0.09), (0.0, 11.48, 0.09), 0.05, IRON)
        part.beam((0, 11.05, 0.1), (0.3, 11.2, 0.1), 0.06, IRON)
        for x in (-0.4, 0.4):
            _lancet(part, x, 12.35, 0.01, 0.46, 1.2, GLASS_DARK, top, rise=0.23, bars=0)
        if yaw:
            _slit(part, 0, 9.0 if yaw == 180 else 8.6, 0.01, top)
        a = math.radians(yaw)
        m.merge(part, offset=(math.sin(a) * tw / 2, 0, tz + math.cos(a) * tw / 2), rot_y=yaw)
    m.box(0, 13.9, tz, 2.1, 0.3, 2.1, top)
    if style == "white":                                            # cibulová báň s lucernou, na rozích koule
        cone = st["cone"]
        for k, (r0, r1, h) in enumerate(((0.92, 1.12, 0.45), (1.12, 1.06, 0.4), (1.06, 0.72, 0.5), (0.72, 0.4, 0.4))):
            m.cylinder(0, 14.2 + (0.0, 0.45, 0.85, 1.35)[k], tz, r0, h, tone(cone, 1.0 if k % 2 else 0.92), sides=10, r_top=r1)
        m.cylinder(0, 15.75, tz, 0.46, 0.1, top, sides=8)
        m.cylinder(0, 15.85, tz, 0.24, 0.62, GLASS_DARK, sides=8)
        for k in range(8):
            a = (k + 0.5) / 8 * math.tau
            m.box(math.cos(a) * 0.31, 15.85, tz + math.sin(a) * 0.31, 0.09, 0.62, 0.09, top)
        m.cylinder(0, 16.47, tz, 0.44, 0.09, top, sides=8)
        for k, (r0, r1, h) in enumerate(((0.3, 0.42, 0.2), (0.42, 0.26, 0.3), (0.26, 0.05, 0.4))):
            m.cylinder(0, 16.56 + (0.0, 0.2, 0.5)[k], tz, r0, h, tone(cone, 1.0 if k % 2 else 0.92), sides=8, r_top=r1)
        m.blob(0, 17.55, tz, 0.14, st["trim"], 3)
    elif style == "slate":                                          # cimbuří a strmá valba, dole dva arkýře
        for yaw in (0, 90, 180, -90):
            a = math.radians(yaw)
            _merlons(m, math.sin(a) * 0.95, 14.2, tz + math.cos(a) * 0.95, 2.1, 0.2, stone, top, yaw, step=0.52, h=0.55)
        m.box(0, 14.2, tz, 1.44, 0.5, 1.44, stone)
        _hip(m, 0, 14.7, tz, 1.44, 1.44, 3.1, st["cone"], over=0.06, rows=7)
        for sx in (-1, 1):                                          # okrouhlé arkýře na nárožích průčelí
            x, z = sx * (w / 2 - 0.02), front - 0.02
            m.cylinder(x, 4.7, z, 0.06, 0.8, base, sides=8, r_top=0.5, top=top)
            m.cylinder(x, 5.5, z, 0.5, 2.5, stone, sides=8, top=top)
            for y in (5.5, 7.85):
                m.cylinder(x, y, z, 0.56, 0.14, top, sides=8)
            for i in range(8):
                ax, az, yaw = _around(x, z, 0.5, i, 8)
                if (ax - x) * sx > -0.1 and az - z > -0.1:
                    _slit(m, ax, 6.35, az, top, yaw, 0.6)
            _spire(m, x, 7.99, z, 0.56, 1.7, st["cone"], sides=8, rows=5, flare=0.06)
            m.cylinder(x, 9.6, z, 0.035, 0.45, st["trim"], sides=4, r_top=0.0)
    else:                                                           # štíhlá osmiboká jehla se čtyřmi věžičkami
        _spire(m, 0, 14.2, tz, 1.15, 3.6, st["cone"], sides=8, rows=7, flare=0.1)
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.box(sx * 0.88, 14.2, tz + sz * 0.88, 0.28, 0.5, 0.28, stone)
                _spire(m, sx * 0.88, 14.7, tz + sz * 0.88, 0.22, 0.7, st["trim"], sides=4, rows=2)
    m.box(0, 17.6, tz, 0.05, 0.9, 0.05, IRON)
    m.box(0.25, 18.1, tz, 0.45, 0.3, 0.03, st["banner"])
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
    if style == "slate":                                        # jehlan s koulí
        m.box(0, 1.7, 0, 0.34, 0.12, 0.34, st["trim"])
        _frustum(m, 0, 1.82, 0, 0.25, 0.25, 0.1, 0.1, 0.78, st["stone"])
        m.box(0, 2.6, 0, 0.17, 0.05, 0.17, st["trim"])
        m.blob(0, 2.74, 0, 0.1, st["trim"], 9)
    elif style == "white":                                      # druhá malá mísa a zlaté slunce
        m.cylinder(0, 1.7, 0, 0.1, 0.42, st["stone"], sides=8, r_top=0.08)
        m.cylinder(0, 2.1, 0, 0.09, 0.12, st["stone"], sides=8, r_top=0.32)
        m.tube(0, 2.22, 0, 0.36, 0.1, 0.06, st["top"], sides=8, floor=hexc("#7cc0e0"), depth=0.03)
        m.cylinder(0, 2.28, 0, 0.05, 0.2, st["trim"], sides=6)
        m.rod((0, 2.62, -0.05), (0, 2.62, 0.05), 0.16, st["trim"], 8)
        for k in range(8):
            a = k * math.tau / 8
            m.rod((math.cos(a) * 0.15, 2.62 + math.sin(a) * 0.15, 0), (math.cos(a) * 0.29, 2.62 + math.sin(a) * 0.29, 0), 0.045, st["trim"], 4, 0.0)
    elif style == "rural":                                      # hrubý balvan se čtyřmi chrliči a okovem
        _faceted(m, [(0, 1.7, 0, 0.24, 0.22), (0, 1.86, 0, 0.29, 0.27), (0, 2.06, 0, 0.22, 0.2), (0, 2.18, 0, 0.1, 0.09)], st["stone"], random.Random(5), sides=7)
        for k in range(4):
            a = k * math.tau / 4 + math.pi / 4
            m.rod((math.cos(a) * 0.2, 1.93, math.sin(a) * 0.2), (math.cos(a) * 0.4, 1.89, math.sin(a) * 0.4), 0.035, IRON, 6)
    else:                                                       # kamenná šiška
        m.cylinder(0, 1.7, 0, 0.13, 0.26, st["trim"], sides=8, r_top=0.09)
        m.cylinder(0, 1.96, 0, 0.09, 0.09, st["stone"], sides=8, r_top=0.2)
        for k, r in enumerate((0.2, 0.19, 0.155, 0.1)):
            m.cylinder(0, 2.05 + 0.1 * k, 0, r * 0.86, 0.1, tone(st["trim"], 0.94 + 0.08 * (k % 2)), sides=8, r_top=r)
        m.cylinder(0, 2.45, 0, 0.07, 0.12, st["trim"], sides=8, r_top=0.0)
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
    """Stodola 3×4,6: podezdívka, prkenné stěny mezi sloupky, vrata na pantech, seník s kladkou, šindelová střecha."""
    m = Mesh()
    red, cream = hexc("#8a3f2f"), hexc("#e8d6b0")
    base, top = hexc("#777586"), hexc("#bdb8cc")
    w, d, h, y0 = 2.8, 4.4, 2.3, 0.3
    m.box(0, 0, 0, 3.0, y0, 4.6, base, top=top)
    m.box(0, y0, 0, w, h, d, red)
    for sx in (-1, 1):
        for k in range(5):                                          # nosné sloupky se vzpěrami a prkna mezi nimi
            z = -d / 2 + k * d / 4
            m.box(sx * w / 2, y0, max(-d / 2 + 0.06, min(d / 2 - 0.06, z)), 0.1, h, 0.13, WOOD_DARK)
            if k < 4:
                for j in range(4):
                    m.box(sx * (w / 2 + 0.005), y0, z + d / 4 * (j + 0.5) / 4, 0.03, h, d / 16 - 0.03, tone(red, (1.05, 0.93, 1.0, 0.88)[(j + k) % 4]))
        m.box(sx * w / 2, y0 + h - 0.12, 0, 0.11, 0.12, d, WOOD_DARK)
        for z in (-1.65, 0.55):                                     # okénka s křížem
            m.box(sx * (w / 2 + 0.02), y0 + 1.15, z, 0.05, 0.5, 0.5, GLASS_DARK)
            for dy in (-0.05, 0.5):
                m.box(sx * (w / 2 + 0.035), y0 + 1.15 + dy, z, 0.08, 0.06, 0.62, cream)
            for dz in (-0.28, 0.0, 0.28):
                m.box(sx * (w / 2 + 0.035), y0 + 1.15, z + dz, 0.07 if dz else 0.05, 0.5, 0.05, cream)
    rise = 1.7
    r = Mesh().gable_roof(d, w, 0, rise, hexc("#5e3b27"), overhang=0.32, thickness=0.08, steps=8, tiles=14)
    _gable_ends(r, d, w, 0, rise, red)
    m.merge(r, offset=(0, y0 + h, 0), rot_y=90)
    for yaw in (0, 180):
        part = Mesh()
        z = d / 2
        for sx in (-1, 1):
            part.box(sx * (w / 2 - 0.05), y0, z, 0.12, h, 0.1, WOOD_DARK)
        part.box(0, y0 + h - 0.08, z, w, 0.14, 0.11, WOOD_DARK)
        for k in range(8):                                          # svislá prkna štítu
            x = w * ((k + 0.5) / 8 - 0.5)
            high = rise * (1 - (abs(x) + w / 16) / (w / 2)) - 0.03
            if high > 0.1:
                part.box(x, y0 + h + 0.06, z, w / 8 - 0.03, high, 0.05, tone(red, 1.0 if k % 2 else 0.9))
        if yaw == 0:
            part.box(0, y0, z + 0.01, 1.66, 2.02, 0.04, GLASS_DARK)
            for sx in (-1, 1):                                      # dvoukřídlá vrata s rámem a šikmou vzpěrou
                x = sx * 0.4
                part.box(x, y0 + 0.02, z + 0.04, 0.76, 1.94, 0.05, tone(red, 0.8))
                for yy in (0.02, 0.92, 1.82):
                    part.box(x, y0 + yy, z + 0.075, 0.76, 0.12, 0.04, cream)
                for dx in (-0.33, 0.33):
                    part.box(x + dx, y0 + 0.02, z + 0.072, 0.1, 1.92, 0.036, cream)
                part.beam((x - sx * 0.3, y0 + 0.14, z + 0.07), (x + sx * 0.3, y0 + 0.92, z + 0.07), 0.07, cream)
                part.beam((x - sx * 0.3, y0 + 1.04, z + 0.07), (x + sx * 0.3, y0 + 1.82, z + 0.07), 0.07, cream)
                part.box(sx * 0.86, y0, z + 0.03, 0.1, 2.06, 0.12, WOOD_DARK)
                part.box(sx * 0.08, y0 + 1.0, z + 0.11, 0.05, 0.22, 0.04, IRON)
            part.box(0, y0 + 2.0, z + 0.03, 1.94, 0.13, 0.15, WOOD_DARK)
            part.box(0, 0, z + 0.22, 1.7, 0.17, 0.3, base, top=top)
            part.box(0, y0 + h + 0.3, z + 0.03, 0.66, 0.72, 0.05, GLASS_DARK)      # seník: otvor, dvířka a kladka
            for sx in (-1, 1):
                part.box(sx * 0.37, y0 + h + 0.28, z + 0.05, 0.08, 0.78, 0.09, cream)
            part.box(0, y0 + h + 1.02, z + 0.05, 0.84, 0.08, 0.1, cream)
            part.box(0, y0 + h + 0.24, z + 0.07, 0.84, 0.07, 0.14, cream)
            for k in (-0.18, 0.02, 0.2):
                part.blob(k, y0 + h + 0.42, z + 0.05, 0.13, THATCH, 3, squash=0.8)
            hook = y0 + h + 1.2
            part.box(0, hook, z + 0.24, 0.1, 0.1, 0.62, WOOD_DARK)
            part.cylinder(0, hook - 0.12, z + 0.46, 0.06, 0.12, IRON, sides=6)
            part.rod((0, hook - 0.1, z + 0.46), (0, hook - 0.72, z + 0.46), 0.014, cream, sides=4)
            part.box(0, hook - 0.82, z + 0.46, 0.05, 0.1, 0.05, IRON)
        else:
            door(part, 0.6, y0, z + 0.02, 0.8, 1.85, tone(red, 0.8), cream)
            for x in (-0.65,):
                part.box(x, y0 + 1.0, z + 0.02, 0.6, 0.5, 0.05, GLASS_DARK)
                for dy in (-0.05, 0.5):
                    part.box(x, y0 + 1.0 + dy, z + 0.035, 0.74, 0.06, 0.09, cream)
                for dx in (-0.33, 0.0, 0.33):
                    part.box(x + dx, y0 + 1.0, z + 0.035, 0.06, 0.5, 0.07, cream)
            part.box(0, y0 + h + 0.5, z + 0.03, 0.4, 0.4, 0.05, GLASS_DARK)
            part.beam((-0.24, y0 + h + 0.46, z + 0.05), (0.24, y0 + h + 0.94, z + 0.05), 0.06, cream)
            part.beam((0.24, y0 + h + 0.46, z + 0.05), (-0.24, y0 + h + 0.94, z + 0.05), 0.06, cream)
        m.merge(part, rot_y=yaw)
    return m


def crop(kind: str) -> Mesh:
    """Jedno políčko pole: řádky obilí / zelí a mrkve / vinice (průchozí). Kreslí se po tisících, proto jen hrubé díly."""
    m = Mesh()
    rnd = random.Random(zlib.crc32(kind.encode()))
    if kind == "wheat":
        for row in range(3):
            for k in range(3):                                      # trs stébel, nahoře se rozbíhá do převislých klasů
                x = -0.33 + k * 0.33 + (0.08 if row % 2 else -0.08) + rnd.uniform(-0.03, 0.03)
                z = -0.33 + row * 0.33 + rnd.uniform(-0.04, 0.04)
                h, turn = rnd.uniform(0.44, 0.58), rnd.uniform(0, math.tau)
                straw = hexc(rnd.choice(["#c9a544", "#bd9a3c", "#d2b04c"]))
                _faceted(m, [(x, -0.5, z, 0.05, 0.05), (x + 0.03, h, z, 0.075, 0.075)], straw, rnd, sides=4, phase=turn)
                for j in range(3):
                    a = turn + j / 3 * math.tau
                    dx, dz, up = math.cos(a), math.sin(a), rnd.uniform(0.0, 0.07)
                    foot, belly, tip = 0.03, 0.065, 0.1
                    _faceted(m, [(x + 0.03 + dx * foot, h - 0.06, z + dz * foot, 0.02, 0.02),
                                 (x + 0.06 + dx * belly, h + 0.12 + up, z + dz * belly, 0.055, 0.055),
                                 (x + 0.13 + dx * tip, h + 0.29 + up, z + dz * tip, 0.0, 0.0)],
                             hexc("#ecd07a" if j else "#e2c060"), rnd, sides=3, phase=a)
    elif kind == "veg":
        for row in range(3):
            z = -0.33 + row * 0.33
            m.box(0, -0.6, z, 1.0, 0.64, 0.2, hexc("#6b4a34"))     # záhonek, na svahu sahá pod zem
            if row == 1:                                            # mrkvová nať
                for k in range(4):
                    x = -0.375 + k * 0.25
                    for j in range(3):
                        a = j / 3 * math.tau + k
                        m.rod((x, 0.02, z), (x + math.cos(a) * 0.09, 0.3 - 0.04 * j, z + math.sin(a) * 0.09), 0.03,
                              hexc("#6fae46" if j % 2 else "#5a9a3a"), sides=3, r_end=0.0)
                continue
            for k in range(3):                                      # hlávka v rozevřených listech
                x, leaf = -0.33 + k * 0.33, hexc(rnd.choice(["#4f8a3a", "#5f9a3a"]))
                _faceted(m, [(x, 0.03, z, 0.06, 0.06), (x, 0.13, z, 0.145, 0.145)], leaf, rnd, sides=6, phase=k)
                _faceted(m, [(x, 0.12, z, 0.1, 0.1), (x, 0.21, z, 0.05, 0.05)], hexc("#8fc460"), rnd, sides=5, phase=k)
    elif kind == "vine":
        for z in (-0.45, 0.45):
            m.box(0, -1.0, z, 0.06, 1.95, 0.06, WOOD_DARK)
        for y in (0.45, 0.82):
            m.box(0, y, 0, 0.025, 0.025, 0.95, WOOD_DARK)
        m.rod((0.02, -0.8, 0.03), (-0.03, 0.2, -0.04), 0.045, WOOD, sides=4)
        m.rod((-0.03, 0.18, -0.04), (0.02, 0.6, 0.05), 0.04, WOOD, sides=4)
        for k, (y, z, r) in enumerate(((0.62, -0.32, 0.2), (0.78, 0.0, 0.22), (0.6, 0.31, 0.21))):
            _faceted(m, [(0, y - r, z, r * 0.45, r * 0.5), (0, y, z, r * 0.8, r), (0, y + r * 0.8, z, r * 0.4, r * 0.55)],
                     hexc(("#4f7f34", "#5a8c3c", "#487630")[k]), rnd, sides=6, phase=k)
        for x, y, z in ((0.1, 0.54, -0.2), (-0.1, 0.56, 0.17), (0.1, 0.52, 0.3), (-0.1, 0.54, -0.34)):
            _faceted(m, [(x, y - 0.17, z, 0.0, 0.0), (x, y - 0.03, z, 0.06, 0.06), (x, y + 0.02, z, 0.04, 0.04)], hexc("#5a2f6a"), rnd, sides=5)
    return m


def orchard_tree(seed: int) -> Mesh:
    """Ovocný strom: lichý = jabloň se širokou nízkou korunou, sudý = hrušeň s vysokou korunou a hruškami."""
    rnd = random.Random(seed)
    m = Mesh()
    _faceted(m, [(0, 0, 0, 0.14, 0.14), (0.02, 0.72, 0, 0.085, 0.085)], WOOD, rnd, sides=5)
    pear = seed % 2 == 0
    crowns = [(-0.3, 1.22, 0.08, 0.42, 0.36, 0.42), (0.3, 1.3, -0.08, 0.42, 0.38, 0.44), (0.0, 1.62, 0.04, 0.42, 0.34, 0.4)]
    if pear:
        crowns = [(-0.12, 1.12, 0.1, 0.42, 0.32, 0.4), (0.13, 1.5, -0.08, 0.4, 0.36, 0.4), (0.0, 1.93, 0.03, 0.28, 0.36, 0.27)]
    for x, y, z, *_ in crowns[:2]:
        m.rod((0.02, 0.62, 0), (x, y, z), 0.06, WOOD, sides=4, r_end=0.03)
    leaf = hexc("#5f9a3a" if seed % 2 else "#6aa046")
    for i, (x, y, z, rx, ry, rz) in enumerate(crowns):
        _clump(m, x, y, z, rx, ry, rz, tone(leaf, (0.92, 1.0, 1.1)[i]), rnd)
    fruit = hexc("#d8402e" if seed % 2 else "#e6b03a")
    for k in range(11):
        x, y, z, rx, ry, rz = crowns[k % 3]
        a = k * 2.4
        px, pz, py = x + math.cos(a) * rx * 0.88, z + math.sin(a) * rz * 0.88, y - ry * 0.25 + 0.1 * (k % 3)
        if pear:
            _faceted(m, [(px, py - 0.08, pz, 0.035, 0.035), (px, py - 0.03, pz, 0.068, 0.068), (px, py + 0.03, pz, 0.045, 0.045), (px, py + 0.1, pz, 0.018, 0.018)], fruit, rnd, sides=5)
        else:
            _faceted(m, [(px, py - 0.07, pz, 0.03, 0.03), (px, py, pz, 0.07, 0.07), (px, py + 0.06, pz, 0.035, 0.035)], fruit, rnd, sides=5)
    return m


def hedge() -> Mesh:
    """Živý plot 1 políčko: hustý střed a nestejné chomáče, na krajích se dílce překrývají."""
    m = Mesh()
    rnd = random.Random(8)
    leaf = hexc("#4f7f34")
    m.box(0, 0, 0, 1.0, 0.66, 0.4, tone(leaf, 0.85))
    for x, r, h, k in ((-0.36, 0.38, 0.86, 1.0), (0.0, 0.36, 0.98, 1.14), (0.35, 0.39, 0.9, 1.06)):
        _faceted(m, [(x, 0, 0, r * 0.76, r * 0.9), (x, h * 0.55, 0, r * 0.78, r * 0.95), (x, h, 0, r * 0.4, r * 0.5)],
                 tone(leaf, k), rnd, sides=6, phase=0.5)
    return m


def flowerbed() -> Mesh:
    """Záhon v kamenné obrubě: trsy listů a květy na stoncích."""
    m = Mesh()
    rnd = random.Random(4)
    m.box(0, -1.0, 0, 0.86, 1.1, 0.86, hexc("#6b4a34"))
    for side in range(4):
        edge = Mesh()
        for k in range(3):
            edge.box(-0.31 + k * 0.31, -1.0, 0.44, 0.29, 1.13 + 0.03 * ((k + side) % 2), 0.13,
                     tone(hexc("#9c97ad"), (0.94, 1.08, 1.0)[(k + side) % 3]))
        m.merge(edge, rot_y=90 * side)
    for i in range(3):
        for j in range(3):
            x, z = (i - 1) * 0.25 + rnd.uniform(-0.05, 0.05), (j - 1) * 0.25 + rnd.uniform(-0.05, 0.05)
            h = rnd.uniform(0.3, 0.46)
            for k in range(2):
                a = rnd.uniform(0, math.tau)
                m.rod((x, 0.08, z), (x + math.cos(a) * 0.1, 0.26, z + math.sin(a) * 0.1), 0.035, hexc("#5a9a3e"), sides=3, r_end=0.0)
            m.rod((x, 0.08, z), (x, h, z), 0.014, hexc("#4f7f34"), sides=3)
            petals = hexc(rnd.choice(["#e05a7a", "#f2d05a", "#f2f2ea", "#b05ad0", "#ff8a3a"]))
            _faceted(m, [(x, h - 0.03, z, 0.02, 0.02), (x, h + 0.03, z, 0.085, 0.085)], petals, rnd, sides=6)
            _faceted(m, [(x, h + 0.025, z, 0.035, 0.035), (x, h + 0.055, z, 0.02, 0.02)], hexc("#f7e08a"), rnd, sides=5)
    return m


# ---------------------------------------------------------------- vzdálená scenérie

def far_mountain(seed: int) -> Mesh:
    """Pohoří na obzoru (~70 × 30 m): různě vysoké štíty s hřebeny, sněhem a předhůřím."""
    rnd = random.Random(seed)
    m = Mesh()
    rock = [hexc("#6f6a82"), hexc("#7d7695"), hexc("#625d74")]
    for k in range(6):
        x, z = -29 + k * 11.5 + rnd.uniform(-3, 3), rnd.uniform(-4, 4)
        h = rnd.uniform(24, 36) if k in (1, 2, 4) else rnd.uniform(14, 22)
        r = h * rnd.uniform(0.42, 0.52)
        px, pz = x + rnd.uniform(-2, 2), z + rnd.uniform(-1.5, 1.5)
        shape = lambda t: (x + (px - x) * t, h * t, z + (pz - z) * t)
        color, phase, around = rock[k % 3], rnd.uniform(0, 1), rnd.randrange(999)
        ring = lambda t, k1: (*shape(t), r * (1 - t) * k1, r * 0.85 * (1 - t) * k1)
        _faceted(m, [ring(0, 1.0), ring(0.4, 1.12), ring(0.97, 1.6)], color, random.Random(around), sides=7, phase=phase)
        if h > 18:
            _faceted(m, [ring(0.66, 1.3), ring(0.985, 2.6)], hexc("#eef0f6"), random.Random(around), sides=7, phase=phase)
        for s in (-1, 1):                                           # boční hřeben a předhůří
            fx, fz, fh = x + s * r * 0.55, z + rnd.uniform(3, 7) * s, h * rnd.uniform(0.3, 0.5)
            _faceted(m, [(fx, 0, fz, fh * 0.8, fh * 0.6), (fx, fh * 0.5, fz, fh * 0.5, fh * 0.36), (fx, fh, fz, 0.4, 0.4)],
                     tone(color, 0.9), rnd, sides=6, phase=rnd.uniform(0, 1))
    return m


def far_castle(seed: int) -> Mesh:
    """Silueta hradu na kopci na obzoru (~25 m vysoký): skalnatý kopec s lesem, hradba s věžemi, palác a donjon."""
    rnd = random.Random(seed)
    m = Mesh()
    _faceted(m, [(0, 0, 0, 15, 13), (0, 3.2, 0, 11.8, 10.2), (0, 6, 0, 7.6, 6.4)], hexc("#5a7a4a"), rnd, sides=9)
    for k in range(5):
        a = k * 1.3 + rnd.uniform(-0.2, 0.2)
        _faceted(m, [(math.cos(a) * 9.4, 1.5, math.sin(a) * 8.2, 2.4, 2.0), (math.cos(a) * 9.0, 4.8, math.sin(a) * 7.8, 1.2, 1.0)],
                 hexc("#7d7695"), rnd, sides=6)
    for k in range(16):
        a, t = rnd.uniform(0, math.tau), rnd.uniform(0.35, 0.8)
        x, z, y = math.cos(a) * 15 * t, math.sin(a) * 13 * t, 6 * (1 - t) * 0.95
        _tree_far(m, x, y, z, rnd)
    stone, roof = hexc("#a8a0b4"), hexc(rnd.choice(["#8b4333", "#4f5a73", "#3e6aa8"]))
    top = tone(stone, 1.15)
    for yaw, length, off in ((0, 9.0, 3.0), (180, 9.0, 3.0), (90, 6.0, 4.5), (-90, 6.0, 4.5)):
        wall = Mesh().box(0, 4.8, 0, length, 4.4, 0.9, stone, top=top)
        _merlons(wall, 0, 9.2, 0.2, length, 0.4, stone, top, step=1.0, h=0.7)
        a = math.radians(yaw)
        m.merge(wall, offset=(math.sin(a) * off, 0, math.cos(a) * off), rot_y=yaw)
    for x, z in ((-4.5, -3), (4.5, -3), (-4.5, 3), (4.5, 3)):
        h = rnd.uniform(6.5, 9.5)
        m.cylinder(x, 4.5, z, 1.15, h + 1.5, stone, sides=8, top=top)
        m.cylinder(x, 5.6 + h, z, 1.4, 0.4, top, sides=8)
        _spire(m, x, 6 + h, z, 1.35, 3.0, roof, sides=8, rows=3)
        for y in (8.5, 5.0 + h):
            m.box(x, y, z + (1.05 if z > 0 else -1.05), 0.35, 0.9, 0.1, GLASS_DARK)
    m.box(-2.0, 6, -0.4, 3.6, 5.4, 3.2, stone, top=top)
    hall = Mesh().gable_roof(3.6, 3.2, 0, 2.0, roof, overhang=0.25, thickness=0.15, steps=4)
    _gable_ends(hall, 3.6, 3.2, 0, 2.0, stone)
    m.merge(hall, offset=(-2.0, 11.4, -0.4))
    m.box(1.4, 6, 0, 3.0, 13, 3.0, stone, top=top)
    m.box(1.4, 18.6, 0, 3.4, 0.5, 3.4, top)
    _hip(m, 1.4, 19.1, 0, 3.0, 3.0, 4.2, roof, over=0.15, rows=5)
    for sz in (-1, 1):
        for y in (9.5, 12.5, 15.5):
            m.box(1.4, y, sz * 1.52, 0.5, 1.2, 0.08, GLASS_DARK)
        for x in (-2.9, -1.2):
            m.box(x, 9.0, -0.4 + sz * 1.62, 0.45, 1.1, 0.08, GLASS_DARK)
    m.box(0, 5.0, 3.5, 2.0, 3.0, 0.3, top)
    m.box(0, 5.0, 3.62, 1.2, 2.2, 0.12, hexc("#1f1a2e"))
    return m


def _tree_far(m: Mesh, x, y, z, rnd) -> None:
    """Strom v dálce: kužel nebo oblá koruna na krátkém kmeni zapuštěném do svahu."""
    m.cylinder(x, y - 0.8, z, 0.28, 2.0, WOOD_DARK, sides=4)
    if rnd.random() < 0.6:
        m.cylinder(x, y + 0.7, z, 1.3, 3.6, tone(hexc("#3a5a32"), rnd.uniform(0.9, 1.1)), sides=5, r_top=0.0)
    else:
        _faceted(m, [(x, y + 0.6, z, 0.8, 0.8), (x, y + 1.7, z, 1.3, 1.3), (x, y + 3.0, z, 0.6, 0.6)],
                 tone(hexc("#4f7a3e"), rnd.uniform(0.9, 1.1)), rnd, sides=5)


def far_hills(seed: int) -> Mesh:
    """Zvlněné zalesněné kopce na obzoru (~80 m pás); stromy stojí na povrchu kopce."""
    rnd = random.Random(seed)
    m = Mesh()
    for k in range(7):
        x, z, r = -36 + k * 12 + rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(9, 14)
        h = r * rnd.uniform(0.36, 0.5)
        rings = ((0.0, 1.0), (0.45, 0.86), (0.8, 0.56), (1.0, 0.2))
        _faceted(m, [(x, h * t, z, r * k1, r * 0.8 * k1) for t, k1 in rings], hexc(rnd.choice(["#4f6f3e", "#5a7a46", "#46663a"])), rnd, sides=9)
        for _ in range(7):
            a, q = rnd.uniform(0, math.tau), rnd.uniform(0.15, 0.85)
            for (t0, r0), (t1, r1) in zip(rings, rings[1:]):
                if r1 <= q <= r0:
                    y = h * (t0 + (t1 - t0) * (r0 - q) / (r0 - r1))
                    break
            else:
                y = h
            _tree_far(m, x + math.cos(a) * r * q * 0.93, y - 0.3, z + math.sin(a) * r * 0.8 * q * 0.93, rnd)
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

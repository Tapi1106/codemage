"""Filmové figurky: pixelové textury na stěny hranatých 3D postav.

Figurka je filmová podoba herního spritu: stejné barvy a oblečení (bere se z LOOKS v tools/art/characters.py),
ale je z kvádrů, takže ji kamera může obletět a světlo na ni vrhá stíny. Tady vznikají obrázky stěn
(hlava zepředu, z boku, zezadu, trup, róba, rukávy, klobouk, hůl) a nalepovací obličej (oči, obočí, ústa).
Výstup je atlas PNG a JSON, které čte film/puppet.py v Blenderu. Spouští to build.py.
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "art"))
from characters import DARKER, LIGHTER, LOOKS, Look  # noqa: E402
from palette import RGBA, TRANSPARENT, c  # noqa: E402

PX = 2      # pixelů na jednotku návrhu

#: Rozměry figurky v jednotkách návrhu (šířka, hloubka, výška). Čte je i film/puppet.py.
#: Filmové proporce: herní sprite má hlavu přes půl postavy; tady je hlava užší než ramena (asi 3,8 hlavy na výšku),
#: aby ruce, hůl a rekvizity měly kolem ní místo, a nohy jsou delší, ať má krok délku. Hranatá stylizace, barvy
#: a kresba obličeje zůstávají ze hry. Výška bez klobouku 106,5 j. (asi 1,44 m), bok 46 j. nad zemí.
#: "face" = zmenšení nalepovacího obličeje (oči, obočí, ústa) spolu s hlavou.
DIMS = {
    "head": [30, 27, 28], "neck": 1.5, "torso": [32, 19, 31], "belly": 13, "face": 0.86,
    "skirt_top": [32, 19], "skirt_bottom": [42, 28], "skirt_h": 41,
    "upper": [9, 9, 19], "fore_top": [9, 9], "fore_bottom": [12, 12], "fore_h": 17, "hand": [8, 8, 8],
    "boot": [11, 15, 9], "hips": 46, "hip_w": 7, "thigh": 20.5, "shin": 19.5, "ankle": 6.5, "leg": [9, 10],
    "eye": [5.8, 12.2], "brow": [5.8, 19.0], "mouth": [0, 4.2],
    "brim": [44, 3.5], "hat_low": [27, 18, 14], "hat_mid": [18, 8, 11], "hat_tip": [8, 3, 10],
    "cap_brim": [40, 37, 3], "cap": [33, 30, 10],
    "staff": [-48, 70], "unit": 0.0135,
}

# Rozměry sítě a herecký rejstřík. Atlas si ponechává společnou mřížku pro pixelové textury.
PERSONA = {
    "hero": dict(energy=1.04, lean=1.5, talk=[3, 5, 0], laugh=1),
    "ada": dict(energy=0.82, lean=3.0, talk=[4, 2, 1], laugh=0,
                dims=dict(torso=[30, 20, 30], hips=44, thigh=19.5, shin=18.5, skirt_top=[30, 20],
                          skirt_bottom=[45, 30], staff=[-46, 70])),
    "child": dict(energy=1.32, lean=4.0, talk=[2, 0, 4], laugh=2, cradle=True,
                  dims=dict(head=[39, 32, 34], face=1.04, eye=[7.4, 14.4], brow=[7.4, 22.6], mouth=[0, 5],
                            torso=[27, 18, 25], belly=11, hips=34, thigh=14.5, shin=13.5, skirt_top=[28, 19],
                            skirt_bottom=[36, 25], skirt_h=30, upper=[9, 9, 14.5], fore_h=12.5, hand_k=0.92)),
    # Vedlejší postavy. pace = násobek běžné rychlosti chůze, hunch = trvale ohnutá záda (°), stoop = hlava předsunutá před ramena, hand_k = velikost rukou.
    "npc_elder": dict(energy=0.62, pace=0.7, lean=3.0, hunch=9.0, talk=[3, 4, 1], laugh=1,
                      dims=dict(torso=[28, 20, 27], belly=12, hips=42, thigh=18.5, shin=17.5, skirt_top=[28, 21], skirt_bottom=[43, 31],
                                skirt_h=37, upper=[9, 9, 17], fore_h=15.5, stoop=4.0, staff=[-44, 60])),
    "npc_teacher": dict(energy=0.84, pace=0.92, lean=0.0, talk=[0, 4, 5, 1], laugh=0,
                        dims=dict(torso=[29, 18, 33], belly=14, neck=2.8, hips=50, thigh=22.5, shin=21.5, skirt_top=[29, 19],
                                  skirt_bottom=[40, 28], skirt_h=45, upper=[9, 9, 20], fore_h=18)),
    "npc_baker": dict(energy=1.12, lean=-1.0, talk=[1, 2, 4], laugh=2,
                      dims=dict(torso=[35, 25, 28], belly=12, neck=.8, hips=40, thigh=17.5, shin=16.5, hip_w=7.5, skirt_top=[38, 30],
                                skirt_bottom=[49, 38], skirt_h=35, upper=[10, 10, 16.5], fore_h=14.5, hand_k=1.02)),
    "npc_smith": dict(energy=0.9, pace=0.9, lean=2.5, talk=[5, 2, 0], laugh=0,
                      dims=dict(torso=[41, 25, 31], belly=13, neck=.4, hips=42, thigh=18.5, shin=17.5, hip_w=8.5, skirt_top=[36, 25],
                                skirt_bottom=[44, 32], skirt_h=37, upper=[12.5, 12.5, 18], fore_h=16.5, hand_k=1.32)),
    "npc_merchant": dict(energy=1.0, pace=0.86, lean=-2.5, talk=[1, 4, 2, 3], laugh=2,
                         dims=dict(torso=[36, 26, 30], belly=13, neck=.8, hips=43, thigh=19, shin=18, hip_w=7.5, skirt_top=[38, 30],
                                   skirt_bottom=[47, 37], skirt_h=38, upper=[10, 10, 18], fore_h=16, cap_brim=[40, 42, 3])),
    "npc_guard": dict(energy=0.78, pace=1.08, lean=-0.5, talk=[0, 5, 2], laugh=0,
                      dims=dict(torso=[40, 23, 33], belly=14, neck=2.0, hips=51, thigh=23, shin=22, hip_w=8.5, skirt_top=[36, 23],
                                skirt_bottom=[43, 30], skirt_h=46, upper=[11, 11, 20], fore_h=18, hand_k=1.14, cap_brim=[47, 47, 4],
                                staff=[-53, 76])),
    "npc_villager": dict(energy=1.05, pace=1.1, lean=1.0, talk=[0, 2, 4, 1], laugh=1,
                         dims=dict(torso=[31, 19, 30], belly=12.5, neck=2.2, hips=47, thigh=21, shin=20, skirt_top=[30, 20], skirt_bottom=[39, 27],
                                   skirt_h=42, upper=[9, 9, 19], fore_h=17)),
    "town_woman": dict(energy=0.98, lean=0.5, talk=[3, 0, 4], laugh=1,
                       dims=dict(torso=[27, 17, 28.5], belly=12, neck=2.0, hips=45, thigh=20, shin=19, hip_w=6.5, skirt_top=[26, 18],
                                 skirt_bottom=[51, 38], skirt_h=40, upper=[8, 8, 18], fore_h=16.5, hand_k=0.9)),
    "town_sailor": dict(energy=1.08, pace=1.12, lean=-1.0, talk=[2, 5, 1], laugh=0,
                        dims=dict(torso=[37, 23, 31], belly=13, neck=.6, hips=44, thigh=19.5, shin=18.5, hip_w=9.5, skirt_top=[36, 24],
                                  skirt_bottom=[43, 30], skirt_h=39, upper=[11, 11, 18.5], fore_h=17, hand_k=1.16, cap_brim=[40, 42, 3])),
}
PERSONA["npc_ada"] = PERSONA["ada"]


#: Kdo ve filmech hraje: hrdina, Ada, dítě a všechny postavy ze hry (npc_*, town_*, vendor_*).
CAST = {
    "hero": LOOKS["player"],
    "ada": LOOKS["npc_ada"],
    "child": replace(LOOKS["npc_villager"], hat="none", staff=False, weapon="none", hair="gold", trim="tan"),
    **{name: look for name, look in LOOKS.items() if not name.startswith(("enemy_", "player"))},
    "npc_guard": replace(LOOKS["npc_guard"], weapon="staff", gem="ash"),         # kopí se drží a nosí jako hůl
}


def lighter(color: str) -> str:
    return LIGHTER.get(color, color)


def darker(color: str) -> str:
    return DARKER.get(color, color)


class Tile:
    """Obrázek jedné stěny. Souřadnice v jednotkách návrhu od levého dolního rohu, y nahoru."""

    def __init__(self, w: float, h: float, base: str | None = None) -> None:
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (max(1, round(w * PX)), max(1, round(h * PX))), c(base) if base else TRANSPARENT)
        self.d = ImageDraw.Draw(self.img)

    def _y(self, y: float) -> int:
        return round((self.h - y) * PX)

    def rect(self, x0: float, y0: float, x1: float, y1: float, color: str) -> "Tile":
        left, top = round(x0 * PX), self._y(y1)
        self.d.rectangle([left, top, max(left, round(x1 * PX) - 1), max(top, self._y(y0) - 1)], fill=c(color))
        return self

    def poly(self, points: list[tuple[float, float]], color: str) -> "Tile":
        self.d.polygon([(round(x * PX), self._y(y)) for x, y in points], fill=c(color))
        return self

    def shade(self, *colors: str, light: int = 2, dark: int = 3) -> "Tile":
        """Světlý lem vlevo nahoře a tmavý vpravo dole na plochách daných barev (jako auto_shade ve hře)."""
        pixels = np.array(self.img)
        for color in colors:
            if color not in LIGHTER and color not in DARKER:
                continue
            mask = (pixels == np.array(RGBA[color], dtype=np.uint8)).all(axis=2)

            def missing(dx: int, dy: int, reach: int) -> np.ndarray:
                edge = np.zeros_like(mask)
                for k in range(1, reach + 1):
                    moved = np.zeros_like(mask)
                    sx, sy = dx * k, dy * k
                    src = mask[max(0, sy):mask.shape[0] + min(0, sy), max(0, sx):mask.shape[1] + min(0, sx)]
                    moved[max(0, -sy):mask.shape[0] + min(0, -sy), max(0, -sx):mask.shape[1] + min(0, -sx)] = src
                    edge |= ~moved
                return edge & mask

            shadow = missing(1, 0, dark) | missing(0, 1, dark - 1)
            glint = (missing(-1, 0, light) | missing(0, -1, light)) & ~shadow
            pixels[shadow] = RGBA[darker(color)]
            pixels[glint] = RGBA[lighter(color)]
        self.img = Image.fromarray(pixels, "RGBA")
        self.d = ImageDraw.Draw(self.img)
        return self

    def frame(self, color: str = "black") -> "Tile":
        """Tenký obrys stěny, aby hrany kvádrů držely kreslený styl."""
        self.d.rectangle([0, 0, self.img.width - 1, self.img.height - 1], outline=c(color))
        return self


def _head(look: Look) -> dict[str, Tile]:
    w, d, h = DIMS["head"]
    X, Z, D = w / 42, h / 38, d / 38            # kresba je navržená pro hlavu 42×38×38, tady se jen přepočítá
    hooded = look.hat in ("hood", "monk")
    cover = look.hat_color if hooded else look.hair
    skin, tiles = look.skin, {}
    front = Tile(w, h, cover)
    if hooded:
        front.rect(5 * X, 2 * Z, w - 5 * X, 30 * Z, skin).shade(skin, cover)
        front.rect(5 * X, 28.5 * Z, w - 5 * X, 30 * Z, darker(cover))
    else:
        front.rect(4 * X, 0, w - 4 * X, 31 * Z, skin).shade(skin, cover)
        front.rect(4 * X, 29.5 * Z, w - 4 * X, 31 * Z, darker(cover))
    front.rect(6 * X, 7 * Z, 11 * X, 10 * Z, "pink").rect(w - 11 * X, 7 * Z, w - 6 * X, 10 * Z, "pink")
    if look.beard:
        front.rect(8 * X, 0, w - 8 * X, 5 * Z, look.beard).rect(12 * X, 0, w - 12 * X, 8 * Z, look.beard)
    if look.mask:
        front.rect(5 * X, 2 * Z, w - 5 * X, 13 * Z, look.mask)
    tiles["head_front"] = front.frame()
    side = Tile(d, h, cover)                    # předek hlavy je vpravo
    if hooded:
        side.shade(cover).rect(d - 4 * D, 2 * Z, d, 30 * Z, darker(cover))
    else:
        side.rect(d - 15 * D, 0, d, 31 * Z, skin).shade(skin, cover)
        side.rect(d - 19 * D, 12 * Z, d - 15 * D, 19 * Z, look.skin_shade).rect(d - 9 * D, 7 * Z, d - 5 * D, 10 * Z, "pink")
        if look.beard:
            side.rect(d - 12 * D, 0, d, 6 * Z, look.beard)
    tiles["head_side"] = side.frame()
    back = Tile(w, h, cover).shade(cover)
    for x in (w * 0.26, w * 0.5, w * 0.74):
        back.rect(x - 0.5, 3 * Z, x + 0.5, 30 * Z, darker(cover))
    tiles["head_back"] = back.frame()
    tiles["head_top"] = Tile(w, d, cover).shade(cover).frame()
    tiles["head_bottom"] = Tile(w, d, look.skin_shade).frame()
    tiles["neck"] = Tile(12, 4, look.skin_shade)
    return tiles


def _body(look: Look) -> dict[str, Tile]:
    robe, trim = look.robe, look.trim
    w, d, h = DIMS["torso"]
    front = Tile(w, h, robe).shade(robe)
    m = w / 2
    front.poly([(m - 6, h), (m + 6, h), (m, h - 7)], darker(robe)).rect(m - 1.5, 7, m + 1.5, h - 6, trim)
    front.rect(0, 2, w, 7, trim).rect(0, 2, w, 3, darker(trim)).rect(m - 3, 1, m + 3, 8, lighter(trim))
    if look.amulet:
        front.rect(m - 2, h - 12, m + 2, h - 8, look.amulet)
    side = Tile(d, h, robe).shade(robe).rect(0, 2, d, 7, trim).rect(0, 2, d, 3, darker(trim))
    back = Tile(w, h, robe).shade(robe).rect(0, 2, w, 7, trim).rect(0, 2, w, 3, darker(trim))
    top = Tile(w, d, darker(robe)).rect(w / 2 - 6, d / 2 - 5, w / 2 + 6, d / 2 + 5, look.skin_shade)
    sw, sd = DIMS["skirt_bottom"]
    sh = DIMS["skirt_h"]

    def skirt(width: float, folds: tuple, line: bool) -> Tile:
        tile = Tile(width, sh, robe).shade(robe)
        for x in folds:
            tile.rect(x - 0.5, 7, x + 0.5, sh - 4, darker(robe))
        if line:
            tile.rect(width / 2 - 1.5, 5, width / 2 + 1.5, sh, trim)
        return tile.rect(0, 0, width, 5, trim).rect(0, 0, width, 1.5, darker(trim)).frame()

    uw, ud, uh = DIMS["upper"]
    fw = DIMS["fore_bottom"][0]
    fore = Tile(fw, DIMS["fore_h"], robe).shade(robe).rect(0, 0, fw, 3.5, look.cuffs or trim)
    bw, bd, bh = DIMS["boot"]
    hw, hd, hh = DIMS["hand"]
    lw, ld = DIMS["leg"]
    return {
        "leg": Tile(lw, DIMS["thigh"], darker(robe)).frame(), "leg_cap": Tile(lw, ld, darker(robe)).frame(),
        "torso_front": front.frame(), "torso_side": side.frame(), "torso_back": back.frame(), "torso_top": top.frame(),
        "skirt_front": skirt(sw, (11, sw - 11), True), "skirt_side": skirt(sd, (sd / 2,), False),
        "skirt_back": skirt(sw, (11, sw / 2, sw - 11), False), "skirt_bottom": Tile(sw, sd, darker(robe)).frame(),
        "upper": Tile(uw, uh, robe).shade(robe).frame(), "upper_cap": Tile(uw, ud, robe).shade(robe).frame(),
        "fore": fore.frame(), "fore_cap": Tile(fw, fw, darker(robe)).frame(),
        "hand": Tile(hw, hh, look.skin).shade(look.skin, light=1, dark=2).rect(2.5, 0, 3, 3.5, look.skin_shade)
        .rect(5.5, 0, 6, 3.5, look.skin_shade).frame(),
        "hand_cap": Tile(hw, hd, look.skin).shade(look.skin, light=1, dark=2).frame(),
        "boot_side": Tile(bd, bh, look.boots).shade(look.boots).rect(0, 0, bd, 1.5, "black").frame(),
        "boot_front": Tile(bw, bh, look.boots).shade(look.boots).rect(0, 0, bw, 1.5, "black").frame(),
        "boot_top": Tile(bw, bd, look.boots).shade(look.boots).frame(),
    }


def _hat(look: Look) -> dict[str, Tile]:
    color = look.hat_color
    if look.hat == "wizard":
        brim = DIMS["brim"][0]
        lw, mw, lh = DIMS["hat_low"]
        tw, _, th = DIMS["hat_tip"]
        low = Tile(lw, lh, color).shade(color).rect(0, 0, lw, 5, look.hat_band).rect(0, 0, lw, 1.5, darker(look.hat_band))
        low.rect(lw / 2 - 1.5, 6.5, lw / 2 + 1.5, lh - 1.5, look.hat_band).rect(lw / 2 - 3.5, 8.5, lw / 2 + 3.5, 10.5, look.hat_band)
        return {"brim": Tile(brim, brim, color).shade(color, light=3, dark=4).frame(),
                "brim_edge": Tile(brim, DIMS["brim"][1], darker(color)).frame(),
                "hat_low": low.frame(), "hat_mid": Tile(mw, DIMS["hat_mid"][2], color).shade(color).frame(),
                "hat_tip": Tile(tw, th, color).shade(color).frame(), "hat_cap": Tile(tw, tw, color).frame()}
    if look.hat in ("cap", "chef", "helmet", "kettle"):
        metal = look.hat in ("helmet", "kettle")
        color = "ash" if metal and color == "violet" else ("white" if look.hat == "chef" else color)
        bw, bd, bh = DIMS["cap_brim"]
        cw, cd, ch = DIMS["cap"]
        side = Tile(cw, ch, color).shade(color).rect(0, 0, cw, 3, darker(color))
        return {"cap_side": side.frame(), "cap_top": Tile(cw, cd, color).shade(color, light=3, dark=4).frame(),
                "cap_brim": Tile(bw, bh + 1, darker(color)).frame(),
                "cap_brim_top": Tile(bw, bd, darker(color)).shade(darker(color)).frame()}
    return {}


def _staff(look: Look) -> dict[str, Tile]:
    low, high = DIMS["staff"]
    shaft = Tile(3, high - low, "bark").rect(0, 0, 1, high - low, "clay").rect(0, -low - 4, 3, -low + 4, "umber")
    gem = Tile(10, 10, look.gem).shade(look.gem, light=2, dark=2).rect(2, 6, 4, 8, "white")
    return {"staff_shaft": shaft, "staff_ring": Tile(12, 4, look.trim).shade(look.trim).frame(), "staff_gem": gem.frame()}


def _face(look: Look) -> dict[str, Tile]:
    """Nalepovací obličej. Střed dlaždice sedí na místě oka, obočí nebo úst."""
    tiles = {}

    def new(name: str, w: float, h: float) -> Tile:
        tiles[name] = Tile(w, h)
        return tiles[name]

    new("eye_open", 6, 9).rect(0, 0, 6, 9, "black").rect(0, 6.5, 2, 9, "white")
    new("eye_wide", 7, 11).rect(0, 0, 7, 11, "black").rect(0, 8, 2.5, 11, "white").rect(5, 1.5, 6, 2.5, "ash")
    new("eye_half", 7, 7).rect(0.5, 0, 6.5, 5.5, "black").rect(0, 5.5, 7, 6.5, "umber")
    new("eye_closed", 7, 2).rect(0, 0, 7, 1.5, "umber")
    new("eye_happy", 7, 4).rect(0, 0, 1.5, 2, "umber").rect(1.5, 2, 5.5, 3.5, "umber").rect(5.5, 0, 7, 2, "umber")
    new("eye_sad", 6, 9).rect(0, 2, 6, 9, "black").rect(0, 7, 2, 9, "white").rect(0, 0, 6, 1, "cyan")
    if look.eyes == "glow":
        for name in ("eye_open", "eye_wide"):
            tiles[name].rect(1, 1, tiles[name].w - 1, tiles[name].h - 1, look.gem)
    new("brow", 8, 2).rect(0, 0, 8, 2, "ash" if look.hair in ("mist", "white") else "umber")
    new("mouth_neutral", 6, 2).rect(0, 0, 6, 1.5, "rust")
    new("mouth_smile", 11, 3).rect(1.5, 0, 9.5, 1.5, "rust").rect(0, 1.5, 1.5, 3, "rust").rect(9.5, 1.5, 11, 3, "rust")
    new("mouth_frown", 11, 3).rect(1.5, 1.5, 9.5, 3, "rust").rect(0, 0, 1.5, 1.5, "rust").rect(9.5, 0, 11, 1.5, "rust")
    new("mouth_open", 7, 6).rect(0, 0, 7, 6, "wine").rect(1.5, 0, 5.5, 1.5, "salmon")
    new("mouth_o", 5, 5).rect(0, 0, 5, 5, "wine")
    new("mouth_grin", 10, 4).rect(0, 0, 10, 4, "white").rect(0, 0, 10, 0.5, "rust").rect(0, 3.5, 10, 4, "rust")
    return tiles


def build_character(name: str, look: Look) -> tuple[Image.Image, dict]:
    """Atlas jedné postavy a popis: dlaždice → [x, y, šířka, výška] v pixelech atlasu."""
    tiles = {**_head(look), **_body(look), **_hat(look), **_face(look)}
    staff = look.staff and look.weapon == "staff"
    if staff:
        tiles.update(_staff(look))
    width, x, y, row, placed = 512, 1, 1, 0, {}
    for key, tile in sorted(tiles.items(), key=lambda item: -item[1].img.height):
        w, h = tile.img.size
        if x + w + 2 > width:
            x, y, row = 1, y + row + 2, 0
        placed[key] = (x, y)
        x, row = x + w + 2, max(row, h)
    atlas = Image.new("RGBA", (width, y + row + 2), TRANSPARENT)
    meta = {}
    for key, tile in tiles.items():
        px, py = placed[key]
        atlas.paste(tile.img, (px, py))
        meta[key] = [px, py, *tile.img.size]
    hat = look.hat if look.hat in ("wizard", "hood", "monk") else ("cap" if "cap_side" in tiles else "none")
    persona = PERSONA.get(name, {}).copy()
    dims = {**DIMS, **persona.pop("dims", {})}
    return atlas, {"name": name, "px": PX, "persona": persona, "dims": dims, "size": list(atlas.size), "tiles": meta, "hat": hat,
                   "staff": staff}


def build_all(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, look in CAST.items():
        atlas, meta = build_character(name, look)
        atlas.save(folder / f"{name}.png")
        (folder / f"{name}.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")


if __name__ == "__main__":
    build_all(Path(sys.argv[1]))

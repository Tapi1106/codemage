"""Rigy filmových bytostí: z čeho se boss skládá, kde má klouby a jak se má hýbat.

Soubor má dvě tváře:

1. **Popis rigů** (`RIGS`) – čistá data bez Blenderu i bez Pillow. Čte je `film/creature.py`.
2. **Výroba dílů** (`generate`) – běží v běžném Pythonu s Pillow (`py -3.12 tools/cinematics/film/rigs.py`).
   Bosse nakreslí jeho herním generátorem (`tools/art/bosses.py`), ale každý kreslicí tvar si zapamatuje zvlášť,
   takže díl těla (paže, čelist, článek krku) vyjde celý i tam, kde ho ve spritu něco zakrývá. Díly uloží jako
   atlas `build/cinematics/creatures/<boss>.png` + `.json`. `creature.py` si výrobu pustí sám, když atlas chybí.

Souřadnice v popisu jsou pixely herního spritu 128×128 (x doprava, y dolů, země y = 123) – stejné jako
v kreslicím kódu, takže klouby jdou opsat přímo z něj.

Jak přidat rig dalšího tvora: viz komentář u `RIGS` dole.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

GROUND = 123
CANVAS = (224, 192)          # díly se kreslí na větší plátno, ať se nic neuřízne (ocas vlka, runa stínu)
OFF = (48, 40)               # posun spritu na plátně; násobky 4 = stejný rastr stínování jako ve hře


# ----------------------------------------------------------------------------------------------------- stavebnice
def part(name, g, parent, pivot, depth=0.0, thick=6.0, **kw) -> dict:
    """Jeden díl. g = skupiny kreslicích tvarů (viz order), pivot = kloub ve spritu, depth = posun k divákovi
    (pixely), thick = největší půltloušťka reliéfu (pixely). Další: clip (řez), glow (svítí), surf (leží na povrchu
    jiného dílu), tip (konec kosti), maw (vnitřek tlamy), outline, free (hloubku neupravovat podle vrstev spritu),
    mount (kde na rodiči díl visí, když jinde než ve spritu – řetěz v ruce), pose (stálé pootočení: předklon, náklon,
    otočení ve stupních), deep / tip_deep (hloubka kloubu a konce kosti u sochaných těl), brittle (světlo ve spáře: při rozsypání zhasne), butt (u zbraně: kolik pixelů je od ruky ke spodnímu konci – tím dopadne na zem)."""
    return {"name": name, "g": [g] if isinstance(g, str) else list(g), "parent": parent, "pivot": tuple(pivot),
            "depth": depth, "thick": thick, **kw}


def half(point, normal, over=1.5):
    """Řez: zůstane polorovina od bodu ve směru normály (a ještě `over` pixelů za řezem – přesah pod sousední díl)."""
    length = math.hypot(*normal)
    return (tuple(point), (normal[0] / length, normal[1] / length), over)


def clip(*halves, discs=()):
    return {"half": list(halves), "disc": list(discs)}


def segments(name, g, parent, p0, p1, n, depth=0.0, thick=5.0, disc=None, over=1.5, step=-0.35, **kw) -> list[dict]:
    """Rozřeže tvar podél osy p0→p1 na n článků s klouby na ose (řetěz: ocas, chapadlo, plášť, stehno+holeň).

    disc = poloměr kloubového kolečka (u úzkých tvarů zakryje kloub při ohybu), over = přesah článku pod předchozí.
    step = o kolik je každý další článek hlouběji (další články se zasouvají pod předchozí)."""
    out = []
    ax = (p1[0] - p0[0], p1[1] - p0[1])
    for i in range(n):
        a = (p0[0] + ax[0] * i / n, p0[1] + ax[1] * i / n)
        b = (p0[0] + ax[0] * (i + 1) / n, p0[1] + ax[1] * (i + 1) / n)
        halves, discs = [], []
        if i > 0:
            halves.append(half(a, ax, over))
            if disc:
                discs.append((a, disc))
        if i < n - 1:
            halves.append(half(b, (-ax[0], -ax[1]), 0.5))
            if disc:
                discs.append((b, disc))
        out.append(part(f"{name}_{i}", g, parent if i == 0 else f"{name}_{i - 1}", a, depth + step * i, thick,
                        clip=clip(*halves, discs=discs), tip=b, **kw))
    return out


def chain(name, parts, freq=1.6, damp=0.5, gravity=0.0, limit=55.0, wave=0.0, drag=0.0, **kw) -> dict:
    """Řetěz se setrvačností (follow-through). freq = tuhost (Hz), gravity 0..1, wave = vlastní vlnění (stupně)."""
    return {"name": name, "parts": list(parts), "freq": freq, "damp": damp, "gravity": gravity, "limit": limit,
            "wave": wave, "drag": drag, **kw}


# ----------------------------------------------------------------------------------------------------- Kamenní kolosové
def stone_arm(tag, side, shoulder, elbow, wrist, knuckle, long=(8.5, 8.0), wide=11.0, sh=None) -> tuple[list[dict], dict]:
    """Paže kamenného kolosa: tři klouby (x, y, d) a ruka se dvěma články prstů a palcem (stopa grip je otevře)."""
    joint = lambda name, parent, a, b: part(name, [], parent, a[:2], deep=a[2], tip=b[:2], tip_deep=b[2])
    mid = (knuckle[0], knuckle[1] + long[0], knuckle[2] + 1.0)
    end = (mid[0], mid[1] + long[1] * .7, mid[2] - long[1] * .75)
    thumb = (wrist[0] - side * wide * .8, wrist[1] + 4.5, wrist[2] + 1.5)
    parts = [joint(f"arm_{tag}", sh or f"sh_{tag}", shoulder, elbow), joint(f"fore_{tag}", f"arm_{tag}", elbow, wrist),
             joint(f"fist_{tag}", f"fore_{tag}", wrist, mid), joint(f"fing_{tag}_0", f"fist_{tag}", knuckle, mid),
             joint(f"fing_{tag}_1", f"fing_{tag}_0", mid, end), joint(f"thumb_{tag}", f"fist_{tag}", thumb, end)]
    return parts, {"side": side, "parts": [f"arm_{tag}", f"fore_{tag}", f"fist_{tag}"],
                   "grip": [(f"fing_{tag}_0", 0, -16), (f"fing_{tag}_1", 0, -44), (f"thumb_{tag}", -20, -12)]}


def stone_leg(tag, side, hip, knee, ankle) -> tuple[list[dict], dict]:
    joint = lambda name, parent, a, b: part(name, [], parent, a[:2], deep=a[2], tip=b[:2], tip_deep=b[2])
    return ([joint(f"leg_{tag}_0", "pelvis", hip, knee), joint(f"leg_{tag}_1", f"leg_{tag}_0", knee, ankle),
             part(f"foot_{tag}", [], None, ankle[:2], deep=ankle[2])],
            {"side": side, "parts": [f"leg_{tag}_0", f"leg_{tag}_1"], "foot": f"foot_{tag}", "phase": 0.0 if side < 0 else 0.5})


def _type_guardian() -> dict:
    """Strážce typů (creature_type_guardian.py): dvě hlavy s vlastní čelistí, v předloktích výřezy (špičatý a kulatý),
    ke kterým patří dva z létajících kamenů. Stopa lock je zasune na místo, ward zavře mezi předloktími štít."""
    cx = 64
    parts = [part("pelvis", [], None, (cx, 86), deep=0.0), part("torso", [], "pelvis", (cx, 79), deep=0.0),
             part("core", [], "torso", (cx, 55), deep=21.6, glow=True), part("veins", [], "torso", (cx, 60), deep=0.0, glow=True)]
    arms, legs, heads = [], [], []
    for tag, side in (("a", -1), ("b", 1)):
        x = cx + side * 13.5
        parts += [part(f"head_{tag}", [], "torso", (x, 37), deep=3.0), part(f"jaw_{tag}", [], f"head_{tag}", (x, 31), deep=1.0),
                  part(f"eyes_{tag}", [], f"head_{tag}", (x, 21.5), deep=14.0, glow=True),
                  part(f"throat_{tag}", [], f"head_{tag}", (x, 29), deep=6.0, glow=True)]
        heads.append({"head": f"head_{tag}", "jaw": f"jaw_{tag}", "jaw_mode": "hinge", "jaw_deg": 30, "eyes": [f"eyes_{tag}"],
                      "throat": f"throat_{tag}", "mouth": (x, 32), "mouth_deep": 15.0, "side": side, "splay": 6.0,
                      "delay": 0.0 if side < 0 else 0.12, "lead": side < 0})
    for tag, side in (("l", -1), ("r", 1)):
        parts += [part(f"sh_{tag}", [], "torso", (cx + side * 27, 43), deep=0.0),
                  part(f"glow_{tag}", [], f"fore_{tag}", (cx + side * 44.5, 82), deep=12.0, glow=True)]
        more, arm = stone_arm(tag, side, (cx + side * 41, 47, 1.0), (cx + side * 43.5, 68, 1.0), (cx + side * 44.5, 91, 5.0), (cx + side * 44.5, 102, 7.0))
        parts += more
        arms.append(arm)
        more, leg = stone_leg(tag, side, (cx + side * 15, 88, 0.0), (cx + side * 17, 101.5, 1.5), (cx + side * 18, 114, 0.0))
        parts += more
        legs.append(leg)
    floaters = []
    for i, (x, y, d) in enumerate(((8, 24, 4), (121, 26, 4), (6, 66, 10), (124, 62, -8))):
        parts.append(part(f"shard{i}", [], None, (x, y), deep=d))
        floaters.append({"part": f"shard{i}", "kind": "bob", "depth": d})
    seat = {side: (cx + side * 44.5, 80.5, 13.4) for side in (-1, 1)}     # v rovině rámu; špičatý kámen patří doleva, kulatý doprava
    floaters[0]["dock"] = (("jam0", "fore_r", (cx + 44.5, 80.5, 21.0), (10, 6)), ("lock0", "fore_l", seat[-1], (16, 9)))
    floaters[1]["dock"] = (("jam1", "fore_l", (cx - 44.5, 80.5, 21.0), (16, -8)), ("lock1", "fore_r", seat[1], (22, -11)))
    parts.append(part("ward", [], "torso", (cx, 82), deep=27.0, glow=True))
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.0, "parts": parts, "body": "pelvis", "chest": "torso",
        "move": "walk", "heads": heads, "arms": arms, "legs": legs, "floaters": floaters, "shoulders": ["sh_l", "sh_r"],
        "grown": {"ward": "ward"}, "knuckles": 5.0,
        "style": {"attack": "slam", "arrive": "stride", "mass": 1.1, "hang": 6.0, "step": 17, "lift": 7, "stride_time": 1.3, "duty": 0.66, "stance": 1.5,
                  "crouch": 11, "roar": "big", "voice": "stone", "breath": 3.8, "turn": 60, "sway": 3.0, "heave": 2.4, "squat": 0.35},
    }


def _avalanche_golem() -> dict:
    """Lavinový golem (creature_avalanche_golem.py): hrbatý kolos, těžiště v ramenou, dlouhé paže, jedna široká hlava ze
    dvou přimrzlých půlek. Desky trupu mají vlastní kosti (plate_*), při pádu se rozsype na skutečné balvany."""
    cx = 64
    parts = [part("pelvis", [], None, (cx, 94), deep=-2.0), part("torso", [], "pelvis", (cx, 87), deep=-2.0),
             part("core", [], "torso", (cx, 66), deep=25.0, glow=True), part("veins", [], "torso", (cx, 60), deep=0.0, glow=True, brittle=True),
             part("head", [], "torso", (cx, 43), deep=14.0), part("jaw", [], "head", (cx, 46), deep=25.0),
             part("eyes", [], "head", (cx, 38), deep=42.0, glow=True), part("seam", [], "head", (cx, 38), deep=34.0, glow=True),
             part("throat", [], "head", (cx, 46), deep=34.0, glow=True)]
    for n, (x, y, d) in enumerate(((44, 58, 16), (86, 58, 16), (cx, 40, 14), (48, 50, -14), (82, 50, -14))):
        parts.append(part(f"plate_{n}", [], "torso", (x, y), deep=d))
    arms, legs = [], []
    for tag, side in (("l", -1), ("r", 1)):
        parts += [part(f"sh_{tag}", [], "torso", (cx + side * 32, 46), deep=0.0),
                  part(f"glow_{tag}", [], f"fore_{tag}", (cx + side * 50, 92), deep=13.0, glow=True, brittle=True)]
        more, arm = stone_arm(tag, side, (cx + side * 45, 55, 2.0), (cx + side * 50, 78, 2.5), (cx + side * 50, 102.5, 6.0), (cx + side * 50, 109, 9.0),
                              long=(6.4, 6.6), wide=13.4)
        parts += more
        arms.append(arm)
        more, leg = stone_leg(tag, side, (cx + side * 15, 95, -1.0), (cx + side * 18, 105.4, 1.6), (cx + side * 18.6, 115, 0.0))
        parts += more
        legs.append(leg)
    for p in parts:                                                  # shrbený: trup v předklonu, hlava a paže ho vyrovnají
        if p["name"] in ("torso", "head", "arm_l", "arm_r"):
            p["pose"] = ({"torso": 10.0, "head": -9.0}.get(p["name"], -12.0), 0.0, 0.0)
    floaters = []
    for i, (x, y, d) in enumerate(((7, 40, 4), (122, 34, 6), (122, 80, 8))):
        parts.append(part(f"shard{i}", [], None, (x, y), deep=d))
        floaters.append({"part": f"shard{i}", "kind": "bob", "depth": d})
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.15, "parts": parts, "body": "pelvis", "chest": "torso", "move": "walk",
        "heads": [{"head": "head", "jaw": "jaw", "jaw_mode": "hinge", "jaw_deg": 30, "eyes": ["eyes"], "throat": "throat", "mouth": (cx, 47),
                   "mouth_deep": 44.0}],
        "arms": arms, "legs": legs, "floaters": floaters, "shoulders": ["sh_l", "sh_r"], "knuckles": 5.0,
        "style": {"attack": "slam", "arrive": "stride", "mass": 1.25, "step": 15, "lift": 6, "stride_time": 1.45, "duty": 0.7, "stance": 1.0,
                  "crouch": 9, "roar": "huge", "voice": "stone", "breath": 4.4, "turn": 45, "sway": 3.4, "heave": 2.6, "surge": 0.25, "squat": 0.4},
    }


#: Šlahouny starého strážce: jméno, díl, závěs (vůči ose, y, hloubka) a délka článku; stejně je kreslí creature_memory_guardian.py.
OLD_VINES = (("vine_a", "sh_r", (44.5, 41, 7.0), 6.0), ("vine_b", "sh_r", (30, 40, 15.4), 5.0), ("vine_c", "torso", (-22, 41, 13.5), 5.4),
             ("vine_d", "sh_l", (-33, 53, -9.0), 6.0))


def _memory_guardian() -> dict:
    """Strážce vzpomínek (creature_memory_guardian.py): starý, vysoký a nahrbený. Levá hlava spí, pravé rameno je porostlé,
    levé propadlé, kulhá na levou nohu. Ruce umí jemně sevřít (stopa grip) a otočit dlaň vzhůru (wrist)."""
    cx = 64
    parts = [part("pelvis", [], None, (cx, 82), deep=0.0), part("torso", [], "pelvis", (cx, 77), deep=0.0, pose=(11.0, 0.0, 0.0)),
             part("core", [], "torso", (cx, 53.5), deep=21.6, glow=True),]
    heads = []
    for tag, (x, y), pose, eye, chin in (("b", (cx + 12.5, 35), (-6.0, 2.0, 0.0), 22, 31), ("a", (cx - 13, 37), (13.0, -13.0, 7.0), 27, 35)):
        parts += [part(f"head_{tag}", [], "torso", (x, y), deep=4.0, pose=pose), part(f"jaw_{tag}", [], f"head_{tag}", (x, chin), deep=4.0),
                  part(f"eyes_{tag}", [], f"head_{tag}", (x, eye), deep=19.0, glow=True), part(f"throat_{tag}", [], f"head_{tag}", (x, chin), deep=11.0, glow=True)]
        lead = tag == "b"
        heads.append({"head": f"head_{tag}", "jaw": f"jaw_{tag}", "jaw_mode": "hinge", "jaw_deg": 30 if lead else 20, "eyes": [f"eyes_{tag}"],
                      "throat": f"throat_{tag}", "mouth": (x, chin + 1), "mouth_deep": 18.0, "side": 1 if lead else -1, "splay": 2.0,
                      "delay": 0.0 if lead else 0.45, "lead": lead})
    parts += [part("beard_0", [], "jaw_b", (cx + 12.5, 34), deep=17.5, tip=(cx + 12.5, 40), tip_deep=17.5),
              part("beard_1", [], "beard_0", (cx + 12.5, 40), deep=17.5, tip=(cx + 12.5, 47), tip_deep=17.0)]
    arms, legs = [], []
    for tag, side, sh, at in (("r", 1, (27, 42), ((37, 46, 1.0), (41, 68, 1.0), (42, 91.5, 4.4), (42, 102, 6.4))),
                              ("l", -1, (24, 47), ((33, 51, 0.0), (38, 72.5, 1.0), (39, 94, 4.4), (39, 104, 6.4)))):
        parts.append(part(f"sh_{tag}", [], "torso", (cx + side * sh[0], sh[1]), deep=0.0))
        more, arm = stone_arm(tag, side, *((cx + side * x, y, d) for x, y, d in at), long=(8.5, 8.0) if side > 0 else (7.5, 7.0), wide=11.6 if side > 0 else 10.0)
        more[0]["pose"] = (-10.0, 0.0, 0.0)
        parts += more
        arms.append(arm)
    for tag, side in (("l", -1), ("r", 1)):
        more, leg = stone_leg(tag, side, (cx + side * 12, 84, 0.0), (cx + side * 13.6, 99.6, 1.6), (cx + side * 14.8, 114.6, 0.0))
        parts += more
        legs.append(leg)
    parts.append(part("tree", [], "sh_r", (cx + 36, 26.5), deep=-3.0, tip=(cx + 36, 13), tip_deep=-3.0))
    chains = [chain("beard", ["beard_0", "beard_1"], freq=1.3, damp=0.4, gravity=0.6, limit=40, drag=0.8),
              chain("tree", ["tree"], freq=2.2, damp=0.25, gravity=0.0, limit=14, wave=1.5, drag=0.8)]
    for name, host, (x, y, d), long in OLD_VINES:
        parts += [part(f"{name}_{n}", [], f"{name}_{n - 1}" if n else host, (cx + x, y + n * long), deep=d, tip=(cx + x, y + (n + 1) * long), tip_deep=d)
                  for n in range(3)]
        chains.append(chain(name, [f"{name}_{n}" for n in range(3)], freq=0.7, damp=0.3, gravity=1.0, limit=70, wave=2.0, drag=0.8))
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.3, "parts": parts, "body": "pelvis", "chest": "torso", "move": "walk",
        "heads": heads, "arms": arms[::-1], "legs": legs, "chains": chains, "shoulders": ["sh_l", "sh_r"], "knuckles": 5.0,
        "style": {"attack": "slam", "arrive": "stride", "mass": 1.15, "step": 16, "lift": 5, "stride_time": 1.7, "duty": 0.7, "stance": 2.0,
                  "crouch": 14, "roar": "big", "voice": "stone", "breath": 5.2, "turn": 40, "sway": 3.6, "heave": 3.0, "surge": 0.35, "squat": 0.3,
                  "limp": 0.4, "energy": 0.7, "glow": -0.45, "idle": 0.5, "gap": 0.6},
    }


# ----------------------------------------------------------------------------------------------------- Vlk
def _wolf_extra(tape, bosses):
    return []


def _wolf() -> dict:
    bx, by = 52, 66
    parts = [
        part("spine", [], None, (bx, 62), 0, 0),
        part("hind", ["body", "mane_h"], "spine", (bx, 62), 0, 12.5, clip=clip(half((bx, 62), (-1, 0), 0.0), discs=[((bx, 60), 19)])),
        part("chest", ["body", "belly", "mane_c"], "spine", (bx, 62), 0.3, 13.5,
             clip=clip(half((bx, 62), (1, 0), 0.0), discs=[((bx, 60), 19)])),
    ]
    parts += segments("tail", ["tail0", "tail1"], "hind", (24, 62), (-4, 32), 3, -0.5, 4, disc=6)
    legs = []
    for tag, hip, foot, back, near in (("hl", (26, 68), (15, GROUND), True, False), ("hr", (34, 70), (29, GROUND), True, True),
                                      ("fl", (65, 68), (66, GROUND), False, False), ("fr", (74, 70), (80, GROUND), False, True)):
        knee = (foot[0] - 3, 100) if back else (foot[0] - 1, 109)
        ankle = (foot[0] + 1, foot[1] - 4)
        depth, body = (11.0 if near else -11.0), ("hind" if back else "chest")
        # psí noha má tři články: stehno se v koleni láme vpřed, hlezno vzad (přední noha zrcadlově: loket a zápěstí)
        parts += segments(f"{tag}_th", f"{tag}_th", body, hip, knee, 2, depth, 8.5, disc=7.5, step=0.15)
        elbow = (hip[0] + (3 if back else -2), hip[1] + (16 if back else 12))
        parts[-2]["tip"] = parts[-1]["pivot"] = elbow
        parts += [
            part(f"{tag}_sh", f"{tag}_sh", f"{tag}_th_1", knee, depth + 0.4, 6.0, tip=ankle),
            part(f"{tag}_paw", f"{tag}_paw", None, ankle, depth + 0.7, 5.6),
        ]
        # chůze: zadní levá, přední levá, zadní pravá, přední pravá (noha s vyšší fází vykročí později)
        legs.append({"side": -1 if near else 1, "parts": [f"{tag}_th_0", f"{tag}_th_1", f"{tag}_sh"], "foot": f"{tag}_paw",
                     "phase": {"hl": 0.0, "fl": 0.25, "hr": 0.5, "fr": 0.75}[tag], "pole": -1 if back else 1,
                     "group": "hind" if back else "fore", "flex": (8.0, 75.0, 26.0) if back else (-10.0, 12.0, 28.0)})
    heads = []
    for tag, k, (hx, hy), depth in (("a", 0, (79, 30), -13.0), ("b", 1, (96, 53), 13.0)):
        base = (bx + 12, by - 10 - k * 2)
        parts += [
            part(f"neck_{tag}", f"neck_{tag}", "chest", base, depth * 0.75, 7.5, tip=(hx - 6, hy + 4)),
            part(f"maw_{tag}", f"jaw_{tag}", f"head_{tag}", (hx + 2, hy + 5), depth + 0.6, 3.0, maw=True, outline=False),
            part(f"jaw_{tag}", [f"jaw_{tag}", f"tl_{tag}"], f"head_{tag}", (hx + 2, hy + 5), depth + 0.6, 5.2, tip=(hx + 22, hy + 8)),
            part(f"head_{tag}", [f"head_{tag}", f"ear_{tag}", f"snout_{tag}", f"tu_{tag}", f"nose_{tag}"], f"neck_{tag}",
                 (hx - 6, hy + 4), depth + 0.8, 6.5, tip=(hx + 26, hy)),
            part(f"eye_{tag}", f"eye_{tag}", f"head_{tag}", (hx + 3, hy - 4), 0, 1.0, surf=f"head_{tag}", glow=True, outline=False),
        ]
        heads.append({"neck": [f"neck_{tag}"], "head": f"head_{tag}", "jaw": f"jaw_{tag}", "maw": f"maw_{tag}",
                      "jaw_mode": "hinge", "jaw_deg": 34, "eyes": [f"eye_{tag}"], "mouth": (hx + 24, hy + 4),
                      "delay": 0.0 if k else 0.3, "side": 1 if k == 0 else -1, "splay": 11.0, "lead": k == 1,
                      "lie": (0.9, 0.35)})
    head = lambda t: f"neck_{t} head_{t} ear_{t}*2 snout_{t} jaw_{t} " + f"tu_{t} tl_{t} " * 4 + f"nose_{t} eye_{t} "
    return {
        "draw": "two_headed_wolf", "seed": 12, "pose": {"open": 0.02},
        "order": "tail0 tail1 hl_th hl_sh hl_paw hr_th hr_sh hr_paw body belly mane_h*5 mane_c*5 fl_th fl_sh fl_paw fr_th fr_sh fr_paw "
                 + head("a") + head("b"),
        "view": "side", "origin": (bx, GROUND), "scale": 1.1, "parts": parts,
        "body": "spine", "spine": ("hind", "chest"), "move": "walk", "heads": heads, "legs": legs,
        "chains": [chain("tail", ["tail_0", "tail_1", "tail_2"], freq=1.8, damp=0.35, wave=9.0, limit=50)],
        "style": {"attack": "lunge", "arrive": "land", "mass": 0.75, "step": 21, "lift": 8, "stride_time": 1.05, "duty": 0.72,
                  "stance": 3.6, "crouch": 14, "roar": "big", "breath": 2.2, "pant": 0.2, "turn": 120, "sway": 1.2,
                  "heave": 3.4, "surge": 0.14, "floor": 19},
    }


# ----------------------------------------------------------------------------------------------------- Hydra
#: Osy krků hydry (x, y, hloubka k divákovi): vystoupají z hřbetu, prohnou se dozadu a hlavu vysunou dopředu.
HYDRA_NECKS = (((55, 92, -1), (46, 81, 5), (35, 69, 5), (27, 55, -3), (23, 42, -10), (22, 33, -8), (22, 32, 1)),
               ((64, 90, 5), (64, 76, 13), (64, 60, 11), (64, 44, 0), (64, 30, -6), (64, 22, -2), (64, 22, 8)),
               ((73, 92, -3), (81, 83, 2), (92, 73, 2), (101, 60, -5), (105, 47, -11), (106, 38, -8), (106, 37, 1)))
#: Ocas: z prstence těla dopředu a ven, špička se zvedá od země.
HYDRA_TAIL = ((101, 112, 6), (103, 113, 17), (110, 114, 27), (121, 115, 29), (130, 112, 23), (134, 104, 18), (133, 95, 18))


def curve(knots, count: int) -> list[tuple]:
    """Hladká křivka danými body, `count` bodů rovnoměrně podle délky (klouby krku a ocasu)."""
    k = [tuple(2 * a - b for a, b in zip(knots[0], knots[1])), *knots, tuple(2 * a - b for a, b in zip(knots[-1], knots[-2]))]
    fine = []
    for a, b, c, d in zip(k, k[1:], k[2:], k[3:]):
        for n in range(24):
            t = n / 24
            fine.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3)
                              for p, q, r, s in zip(a, b, c, d)))
    fine.append(tuple(knots[-1]))
    run = [0.0]
    for a, b in zip(fine, fine[1:]):
        run.append(run[-1] + math.dist(a, b))
    out, j = [], 0
    for n in range(count):
        want = run[-1] * n / (count - 1)
        while j < len(run) - 2 and run[j + 1] < want:
            j += 1
        t = (want - run[j]) / (run[j + 1] - run[j])
        out.append(tuple(a + (b - a) * t for a, b in zip(fine[j], fine[j + 1])))
    return out


def _hydra() -> dict:
    """Souvislé tělo (creature_hydra.py): závity leží na zemi a vlní se (coil), z nich rostou tři krky po osmi
    článcích a ocas. deep = hloubka kloubu, kterou si stavba bere odtud."""
    cx = 64
    parts = [part("body", [], None, (cx, 108), 0, 12)]
    coils = []
    for n in range(6):
        a = math.tau * n / 6
        parts.append(part(f"coil_{n}", [], "body", (cx + 36 * math.cos(a), 111), deep=23 * math.sin(a)))
        coils.append(f"coil_{n}")
    tail = curve(HYDRA_TAIL, 5)
    for n, (a, b) in enumerate(zip(tail, tail[1:])):
        parts.append(part(f"tail_{n}", [], f"tail_{n - 1}" if n else "coil_0", a[:2], deep=a[2], tip=b[:2], tip_deep=b[2]))
    heads = []
    for k, knots in enumerate(HYDRA_NECKS):
        line = curve(knots, 9)
        for n, (a, b) in enumerate(zip(line, line[1:])):
            parts.append(part(f"n{k}_{n}", [], f"n{k}_{n - 1}" if n else "body", a[:2], deep=a[2], tip=b[:2], tip_deep=b[2]))
        hx, hy, hd = line[-1]
        reach, eye = (22, 30, 34)[k], ((8, -5), (9, -6.5), (7, -5))[k]
        parts += [
            part(f"head{k}", [], f"n{k}_7", (hx, hy), deep=hd),
            part(f"jaw{k}", [], f"head{k}", (hx, hy + 3.5), deep=hd + 1),
            part(f"maw{k}", [], f"head{k}", (hx, hy + 3.5), deep=hd + 1),
            part(f"eye{k}", [], f"head{k}", (hx, hy + eye[1]), deep=hd + eye[0], glow=True),
            part(f"mark{k}", [], f"head{k}", (hx, hy - 9), deep=hd + 6, glow=True),
        ]
        heads.append({"neck": [f"n{k}_{n}" for n in range(8)], "head": f"head{k}", "jaw": f"jaw{k}", "maw": f"maw{k}",
                      "jaw_mode": "hinge", "jaw_deg": (46, 38, 34)[k], "eyes": [f"eye{k}"],
                      "mouth": (hx, hy + 3), "mouth_deep": hd + reach,
                      "delay": (0.35, 0.0, 0.7)[k], "side": k - 1, "sway": 8.0, "lead": k == 1, "follow": 0.2,
                      "lie": (0.66, 0.22) if k == 1 else (0.26, 0.84),
                      "back": (0.42, 0.74) if k == 1 else (0.74, 0.58)})
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.15,
        "parts": parts, "body": "body", "move": "slither", "heads": heads, "coils": coils,
        "chains": [chain("tail", [f"tail_{n}" for n in range(4)], freq=1.1, damp=0.4, wave=9.0, limit=45, ground=5.0)],
        "disc": {"rx": 72, "ry": 54},
        "style": {"attack": "strike", "arrive": "emerge", "mass": 0.9, "crouch": 8, "roar": "big", "voice": "reptile", "breath": 2.8, "anchor": .85,
                  "turn": 60, "speed": 0.9, "sway": 1.5, "squashy": True, "gap": 0.4, "hover": -6.0, "bob": 0.0, "tilt": 9.0},
    }


# ----------------------------------------------------------------------------------------------------- Archivář
def _archivist() -> dict:
    """Souvislý plášť (creature_archivist.py) na řetězu cloak, lem se vlní na šesti kloubech (coils). Obě ruce drží
    válec svitku, z něj visí pergamen (page). Knihy krouží kolem, otevřeným se hýbou obě desky."""
    cx = 64
    parts = [part("torso", [], None, (cx, 46), deep=0.0)]
    for n, (y0, y1) in enumerate(((44, 70), (70, 96), (96, 123))):
        parts.append(part(f"cloak_{n}", [], f"cloak_{n - 1}" if n else "torso", (cx, y0), tip=(cx, y1), deep=0.0))
    hems = []
    for n in range(6):
        a = math.tau * n / 6
        parts.append(part(f"hem_{n}", [], "cloak_2", (cx + 38 * math.cos(a), 116), deep=24 * math.sin(a)))
        hems.append(f"hem_{n}")
    parts += [part("hood", [], "torso", (cx, 41), deep=0.0, tip=(cx, 4)),
              part("eyes", [], "hood", (cx, 27), deep=8.0, glow=True)]
    for tag, side in (("l", -1), ("r", 1)):
        parts += [part(f"arm_{tag}_0", [], "torso", (cx + side * 21, 47), deep=1.0, tip=(cx + side * 33, 63), tip_deep=8.0),
                  part(f"arm_{tag}_1", [], f"arm_{tag}_0", (cx + side * 33, 63), deep=8.0, tip=(cx + side * 26, 67), tip_deep=26.0)]
    parts.append(part("scroll", [], "torso", (cx, 67), deep=27.0, butt=5.0))
    for n in range(4):
        parts.append(part(f"page_{n}", [], f"page_{n - 1}" if n else "scroll", (cx, 70 + 12 * n), deep=31.0 - 0.3 * n,
                          tip=(cx, 82 + 12 * n), tip_deep=30.7 - 0.3 * n))
    floaters = []
    for i, (ox, y) in enumerate(((-52, 42), (52, 20), (-52, 82), (52, 66))):
        x, d = cx + ox, (6, -8, -4, 9)[i]
        parts.append(part(f"book{i}", [], None, (x, y), deep=d))
        flaps = []
        if i in (0, 3):
            flaps = [f"book{i}_a", f"book{i}_b"]
            parts += [part(name, [], f"book{i}", (x, y), deep=d) for name in flaps]
        floaters.append({"part": f"book{i}", "kind": "orbit", "depth": d, "speed": 0.16, "flaps": flaps, "radius": 56, "dip": {20: 0.38, 42: 0.24}.get(y, 0.1)})
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.1, "parts": parts, "body": "torso", "move": "hover",
        "heads": [{"head": "hood", "eyes": ["eyes"], "mouth": (cx, 33), "mouth_deep": 12.0}], "coils": hems,
        "arms": [{"side": -1, "parts": ["arm_l_0", "arm_l_1"]}, {"side": 1, "parts": ["arm_r_0", "arm_r_1"]}],
        "held": [{"part": "scroll", "arms": [0, 1]}],
        "chains": [chain("cloak", ["cloak_0", "cloak_1", "cloak_2"], freq=1.1, damp=0.55, gravity=0.25, limit=22, drag=1.2, slump=1.0),
                   chain("page", [f"page_{n}" for n in range(4)], freq=1.0, damp=0.45, gravity=0.35, limit=60, wave=2.0, ground=1.0)],
        "floaters": floaters,
        "style": {"attack": "thrust", "arrive": "descend", "mass": 0.8, "crouch": 6, "roar": "big", "voice": "reptile", "breath": 4.0,
                  "hover": 3.0, "bob": 1.2, "turn": 60, "speed": 1.2, "sway": 1.0, "tilt": 12.0, "sink": 36},
    }


# ----------------------------------------------------------------------------------------------------- Stín
#: Cáry pod pláštěm: (úhel, poloměr 0..1 obvodu, délka, šířka). Úhel 90 = vpředu.
SHADOW_RAGS = ((78, .8, 33, 9), (116, .92, 40, 11), (156, .95, 34, 10), (194, .9, 42, 11), (232, .95, 33, 10), (270, .8, 41, 12),
               (308, .95, 35, 10), (346, .9, 40, 11), (24, .95, 33, 10), (54, .92, 43, 10))


def _shadow() -> dict:
    """Souvislý roztrhaný plášť (creature_dangling_shadow.py) na řetězu cloak, lem na osmi kloubech (coils), místo nohou
    deset cárů po třech článcích. V pěstech drží přetržené řetězy; prsty jdou otevřít stopou grip."""
    cx = 64
    parts = [part("torso", [], None, (cx, 46), deep=0.0)]
    for n, (y0, y1) in enumerate(((46, 62), (62, 78), (78, 98))):
        parts.append(part(f"cloak_{n}", [], f"cloak_{n - 1}" if n else "torso", (cx, y0), tip=(cx, y1), deep=0.0))
    hems = []
    for n in range(8):
        a = math.tau * n / 8
        parts.append(part(f"hem_{n}", [], "cloak_2", (cx + 34 * math.cos(a), 92), deep=22 * math.sin(a)))
        hems.append(f"hem_{n}")
    chains = [chain("cloak", ["cloak_0", "cloak_1", "cloak_2"], freq=1.0, damp=0.5, gravity=0.2, limit=24, drag=1.2, slump=1.0)]
    for i, (turn, ring, long, _) in enumerate(SHADOW_RAGS):
        a = math.radians(turn)
        x, d = cx + 29 * ring * math.cos(a), 18 * ring * math.sin(a)
        for n in range(3):
            y, spread = 80 + long * n / 3, 1 + .05 * n
            parts.append(part(f"rag{i}_{n}", [], f"rag{i}_{n - 1}" if n else "cloak_2", (cx + (x - cx) * spread, y), deep=d * spread,
                              tip=(cx + (x - cx) * (spread + .05), y + long / 3), tip_deep=d * (spread + .05)))
        chains.append(chain(f"rag{i}", [f"rag{i}_{n}" for n in range(3)], freq=0.8 + 0.1 * (i % 4), damp=0.3, gravity=0.25, wave=8.0,
                            limit=48, drag=1.5, phase=i * 1.3, flare=12.0, ground=1.0, turn=30.0))
    parts += [part("hood", [], "torso", (cx, 41), deep=0.0, tip=(cx, 6)),
              part("jaw", [], "hood", (cx, 33.5), deep=6.0),
              part("eyes", [], "hood", (cx, 27), deep=13.0, glow=True)]
    arms = []
    for tag, side in (("l", -1), ("r", 1)):
        elbow, fist = (cx + side * 34, 60), (cx + side * 38, 63)
        parts += [part(f"arm_{tag}_0", [], "torso", (cx + side * 20, 48), deep=0.0, tip=elbow, tip_deep=5.0),
                  part(f"arm_{tag}_1", [], f"arm_{tag}_0", elbow, deep=5.0, tip=fist, tip_deep=24.0),
                  part(f"fing_{tag}", [], f"arm_{tag}_1", (cx + side * 41.2, 63), deep=27.5),
                  part(f"claw_{tag}", [], f"fing_{tag}", (cx + side * 34.4, 63), deep=28.5),
                  part(f"thumb_{tag}", [], f"arm_{tag}_1", (cx + side * 40.6, 57.5), deep=21.0)]
        for n in range(5):
            y = 67 + 6.4 * n
            parts.append(part(f"ch_{tag}_{n}", [], f"ch_{tag}_{n - 1}" if n else f"arm_{tag}_1", (cx + side * 38, y), deep=24.0,
                              tip=(cx + side * 38, y + 6.4 + 7 * (n == 4)), tip_deep=24.0))
        for n in range(3):
            y = 62 + 6.4 * n
            parts.append(part(f"end_{tag}_{n}", [], f"end_{tag}_{n - 1}" if n else f"arm_{tag}_1", (cx + side * 36.6, y), deep=11.0,
                              tip=(cx + side * 36.6, y + 6.4), tip_deep=11.0))
        arms.append({"side": side, "parts": [f"arm_{tag}_0", f"arm_{tag}_1"],
                     "grip": [(f"fing_{tag}", 72, 0), (f"claw_{tag}", 66, 0), (f"thumb_{tag}", 20, 34)]})
        chains += [chain(f"ch_{tag}", [f"ch_{tag}_{n}" for n in range(5)], freq=0.35, damp=0.35, gravity=1.0, limit=60, drag=0.6,
                         ground=1.5, hand=side, reel=.4),
                   chain(f"end_{tag}", [f"end_{tag}_{n}" for n in range(3)], freq=0.45, damp=0.35, gravity=1.0, limit=60, drag=0.6)]
    parts.append(part("rune", [], None, (cx, -5), deep=0.0, glow=True))
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.2, "parts": parts, "body": "torso", "move": "hover",
        "heads": [{"head": "hood", "jaw": "jaw", "jaw_mode": "hinge", "jaw_deg": 38.0, "eyes": ["eyes"], "mouth": (cx, 38), "mouth_deep": 16.0}],
        "arms": arms, "coils": hems, "chains": chains,
        "floaters": [{"part": "rune", "kind": "bob", "depth": 0, "amp": 1.5}],
        "style": {"attack": "swipe", "arrive": "descend", "mass": 0.55, "crouch": 7, "roar": "small", "voice": "reptile", "breath": 3.2,
                  "hover": 5.0, "bob": 2.5, "turn": 110, "speed": 2.0, "sway": 2.0, "tilt": 12.0, "sink": 26},
    }


# ----------------------------------------------------------------------------------------------------- Rytíř
def _knight() -> dict:
    """Rytíř dědičnosti (creature_inheritance_knight.py): kostra lidská, zbroj z plátů. Meč i štít jsou pevně v ruce (upright 0),
    takže je vede paže a zápěstí (stopa wrist). Spodní díl přilby (visor) se při řevu odklopí jako čelist."""
    cx = 64
    joint = lambda name, parent, a, b, side: part(name, [], parent, (cx + side * a[0], a[1]), deep=a[2], tip=(cx + side * b[0], b[1]), tip_deep=b[2])
    parts = [part("pelvis", [], None, (cx, 77), deep=0.0), part("torso", [], "pelvis", (cx, 70), deep=0.0),
             part("head", [], "torso", (cx, 36), deep=-1.0, tip=(cx, 8)), part("visor", [], "head", (cx, 25.4), deep=-0.5),
             part("eyes", [], "head", (cx, 25.5), deep=9.6, glow=True)]
    arms, legs = [], []
    for tag, side, elbow, wrist, fist in (("l", -1, (31, 61, -3), (28, 67.5, 7), (26.5, 69.5, 10.5)), ("r", 1, (31, 61, -3), (34.5, 71, 7), (35.5, 75, 11))):
        parts += [part(f"sh_{tag}", [], "torso", (cx + side * 21, 43), deep=0.0), joint(f"arm_{tag}", f"sh_{tag}", (25, 45, 0), elbow, side),
                  joint(f"fore_{tag}", f"arm_{tag}", elbow, wrist, side), joint(f"fist_{tag}", f"fore_{tag}", wrist, fist, side)]
        arms.append({"side": side, "parts": [f"arm_{tag}", f"fore_{tag}", f"fist_{tag}"], "tool": "shield" if side < 0 else "sword", "upright": 0.0})
        more, leg = stone_leg(tag, side, (cx + side * 9.5, 79, 0.0), (cx + side * 12.5, 97, 2.0), (cx + side * 14.5, 115, -1.0))
        parts += more
        legs.append(leg)
    parts += [part("shield", [], "fore_l", (cx - 29.5, 64.5), deep=3.0, butt=22.0),
              part("sword", [], "fist_r", (cx + 35.5, 75), deep=11.0, tip=(cx + 50.0, 29.5), tip_deep=30.7, butt=10.0),
              part("tabard_0", [], "pelvis", (cx, 75), deep=14.6, tip=(cx, 91), tip_deep=15.2),
              part("tabard_1", [], "tabard_0", (cx, 91), deep=15.2, tip=(cx, 108), tip_deep=15.8)]
    chains = [chain("tabard", ["tabard_0", "tabard_1"], freq=1.3, damp=0.4, gravity=0.7, limit=55, drag=1.0, ground=1.0)]
    for tag, x, d in (("l", -20, 0.0), ("c", 0, -4.0), ("r", 20, 0.0)):                  # plášť: tři svislé pruhy po třech článcích
        for n, (y0, y1, d0, d1) in enumerate(((42, 64, -9, -14), (64, 88, -14, -17), (88, 112, -17, -19))):
            parts.append(part(f"cape_{tag}_{n}", [], f"cape_{tag}_{n - 1}" if n else "torso", (cx + x * (.7 + .15 * n), y0), deep=d0 + d,
                              tip=(cx + x * (.85 + .15 * n), y1), tip_deep=d1 + d))
        chains.append(chain(f"cape_{tag}", [f"cape_{tag}_{n}" for n in range(3)], freq=0.95, damp=0.45, gravity=0.6, limit=48, wave=2.0, drag=1.3,
                            phase=x * 0.02, ground=1.0))
    for k in range(5):                                                                    # chochol: stejné body jako plume() v kresbě
        s = k - 2
        a, m, e = (cx + s * .8, 7.4, -9.5), (cx + s * 3.4, 5.5 - 1.6 * (2 - abs(s)) + .8 * (k % 2), -19.5), (cx + s * 5.6, 21 + 3 * (k % 2) - abs(s) * 2, -27 + 1.5 * abs(s))
        parts += [part(f"plume{k}_0", [], "head", a[:2], deep=a[2], tip=m[:2], tip_deep=m[2]), part(f"plume{k}_1", [], f"plume{k}_0", m[:2], deep=m[2], tip=e[:2], tip_deep=e[2])]
        chains.append(chain(f"plume{k}", [f"plume{k}_0", f"plume{k}_1"], freq=1.5 + 0.15 * k, damp=0.3, gravity=0.3, limit=45, wave=4.0, drag=1.4, phase=k * 0.7))
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.25, "parts": parts, "body": "pelvis", "chest": "torso", "move": "walk",
        "heads": [{"head": "head", "eyes": ["eyes"], "jaw": "visor", "jaw_mode": "hinge", "jaw_deg": 20, "mouth": (cx, 32), "mouth_deep": 14.0}],
        "arms": arms, "legs": legs, "chains": chains, "shoulders": ["sh_l", "sh_r"],
        "style": {"attack": "slash", "arrive": "stride", "mass": 1.0, "step": 24, "lift": 8, "stride_time": 1.25, "duty": 0.64,
                  "stance": 2.5, "crouch": 14, "roar": "big", "breath": 3.6, "turn": 80, "sway": 2.5, "heave": 2.8, "squat": 0.3},
    }


# ----------------------------------------------------------------------------------------------------- Mág
def _mage() -> dict:
    """Čaroděj (creature_generic_mage.py): hábit na řetězu robe s vlnícím se lemem, plnovous a špička klobouku jako řetězy.
    Pravá ruka svírá hůl, levá gestikuluje (v klidu pootevřená). Kolem krouží broušené krystaly."""
    cx = 64
    parts = [part("torso", [], None, (cx, 48), deep=0.0)]
    for n, (y0, y1) in enumerate(((48, 72), (72, 97), (97, 122))):
        parts.append(part(f"robe_{n}", [], f"robe_{n - 1}" if n else "torso", (cx, y0), tip=(cx, y1), deep=0.0))
    hems = []
    for n in range(8):
        a = math.tau * n / 8
        parts.append(part(f"hem_{n}", [], "robe_2", (cx + 36 * math.cos(a), 116), deep=24 * math.sin(a)))
        hems.append(f"hem_{n}")
    parts += [part("head", [], "torso", (cx, 41), deep=2.0, tip=(cx, 20)),
              part("jaw", [], "head", (cx, 36), deep=3.0),
              part("eyes", [], "head", (cx, 28.9), deep=11.0, glow=True)]
    for n, (y0, d0, y1, d1) in enumerate(((43, 9.0, 55, 16.0), (55, 16.0, 67, 19.0), (67, 19.0, 79, 19.5))):
        parts.append(part(f"beard_{n}", [], f"beard_{n - 1}" if n else "jaw", (cx, y0), deep=d0, tip=(cx, y1), tip_deep=d1))
    for n, (p, d0, q, d1) in enumerate((((64.6, 8), 0.0, (65.6, -5), -3.4), ((65.6, -5), -3.4, (72, -16.4), -7.0), ((72, -16.4), -7.0, (86, -10), -7.6))):
        parts.append(part(f"hat_{n}", [], f"hat_{n - 1}" if n else "head", p, deep=d0, tip=q, tip_deep=d1))
    arms = []
    for tag, side, elbow, hand, deep in (("l", -1, (cx - 32, 67), (cx - 35, 66), 23.0), ("r", 1, (cx + 32, 66), (cx + 35, 64), 23.0)):
        parts += [part(f"arm_{tag}_0", [], "torso", (cx + side * 20, 49), deep=0.0, tip=elbow, tip_deep=4.0),
                  part(f"arm_{tag}_1", [], f"arm_{tag}_0", elbow, deep=4.0, tip=hand, tip_deep=deep),
                  part(f"fing_{tag}", [], f"arm_{tag}_1", (hand[0] + side * 3.7, hand[1]), deep=deep + 2.8),
                  part(f"claw_{tag}", [], f"fing_{tag}", (hand[0] - side * 1.4, hand[1]), deep=deep + 4.7),
                  part(f"thumb_{tag}", [], f"arm_{tag}_1", (hand[0] + side * 2.6, hand[1] - 4), deep=deep - 3.0)]
        arms.append({"side": side, "parts": [f"arm_{tag}_0", f"arm_{tag}_1"],
                     "grip": [(f"fing_{tag}", 70, 0), (f"claw_{tag}", 74, 0), (f"thumb_{tag}", 16, 26)], "open": 0.62 if side < 0 else 0.0})
    parts += [part("staff", [], "arm_r_1", (cx + 35, 64), deep=23.0, tip=(cx + 35, 12), tip_deep=23.0, butt=58.5),
              part("crystal", [], "staff", (cx + 35, 12.4), deep=23.0, glow=True)]
    arms[1].update(tool="staff", upright=0.9)
    floaters = []
    for i, height in enumerate((58, 34, 72, 44, 26)):
        a = math.tau * i / 5
        parts.append(part(f"rune{i}", [], None, (cx + math.cos(a) * 52, GROUND - height), deep=0.0, glow=True))
        floaters.append({"part": f"rune{i}", "kind": "ring", "angle": a, "radius": 52, "height": height, "speed": 0.12})
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.15, "parts": parts, "body": "torso", "move": "hover",
        "heads": [{"head": "head", "jaw": "jaw", "jaw_mode": "hinge", "jaw_deg": 24.0, "eyes": ["eyes"], "mouth": (cx, 40), "mouth_deep": 15.0}],
        "arms": arms, "coils": hems,
        "chains": [chain("robe", ["robe_0", "robe_1", "robe_2"], freq=1.1, damp=0.5, gravity=0.25, limit=20, drag=1.2, slump=1.0),
                   chain("beard", ["beard_0", "beard_1", "beard_2"], freq=1.5, damp=0.4, gravity=0.5, limit=30, drag=1.0, wave=1.5),
                   chain("hat", ["hat_0", "hat_1", "hat_2"], freq=2.0, damp=0.28, gravity=0.0, limit=42, wave=2.0)],
        "floaters": floaters,
        "style": {"attack": "thrust", "arrive": "descend", "mass": 0.7, "crouch": 6, "roar": "small", "voice": "stone", "breath": 3.6,
                  "hover": 1.8, "bob": 1.0, "turn": 70, "speed": 1.5, "sway": 1.0, "tilt": 12.0, "sink": 36},
    }


# ----------------------------------------------------------------------------------------------------- Undefined Behavior
def _bug() -> dict:
    """Hmyzí noční můra (creature_undefined_behavior.py): hruď nese hlavu, zadeček na řetězu abd, dva páry křídel (konce
    předních pruží) a šest nohou. Noha = stehno, holeň a chodidlo; do prostoru je rozestaví reach (do strany, dopředu)."""
    cx = 64
    parts = [part("thorax", [], None, (cx, 60), deep=0.0)]
    joints = ((66, -14.0), (77, -33.0), (90, -47.5), (101, -56.0))
    for n in range(3):
        parts.append(part(f"abd_{n}", [], f"abd_{n - 1}" if n else "thorax", (cx, joints[n][0]), deep=joints[n][1],
                          tip=(cx, joints[n + 1][0]), tip_deep=joints[n + 1][1]))
    wings, tips = [], []
    for tag, side in (("l", -1), ("r", 1)):
        parts += [part(f"wing_{tag}", [], "thorax", (cx + side * 13, 48), deep=-9.0),
                  part(f"wtip_{tag}", [], f"wing_{tag}", (cx + side * 33, 36), deep=-14.0, tip=(cx + side * 72, 17), tip_deep=-20.0),
                  part(f"hind_{tag}", [], "thorax", (cx + side * 12, 56), deep=-12.0)]
        tips.append(chain(f"wtip_{tag}", [f"wtip_{tag}"], freq=3.4, damp=0.3, limit=34, ground=1.5))
    wings = ["wing_l", "wing_r", "hind_l", "hind_r"]
    parts.append(part("head", [], "thorax", (cx, 47), deep=4.0, tip=(cx, 22)))
    parts += [part("eyes", [], "head", (cx, 33), deep=16.0, glow=True),
              part("mand_l", [], "head", (cx - 6.4, 46.4), deep=15.6), part("mand_r", [], "head", (cx + 6.4, 46.4), deep=15.6)]
    for tag, side in (("l", -1), ("r", 1)):
        parts += [part(f"ant_{tag}_0", [], "head", (cx + side * 5.6, 24.5), deep=13.5, tip=(cx + side * 12.4, 9), tip_deep=18.0),
                  part(f"ant_{tag}_1", [], f"ant_{tag}_0", (cx + side * 12.4, 9), deep=18.0, tip=(cx + side * 24.5, -3.4), tip_deep=17.5),
                  part(f"tip_{tag}", [], f"ant_{tag}_1", (cx + side * 24.5, -3.4), deep=17.5, glow=True)]
    legs = []
    for tag, side in (("l", -1), ("r", 1)):
        for k in range(3):
            deep = (9.0, 0.0, -9.0)[k]
            hip, knee, ankle = (cx + side * 13, 65), (cx + side * 37, 40 - 2 * k), (cx + side * 48, 109)
            parts += [part(f"{tag}{k}_a", [], "thorax", hip, deep=deep, tip=knee, tip_deep=deep),
                      part(f"{tag}{k}_b", [], f"{tag}{k}_a", knee, deep=deep, tip=ankle, tip_deep=deep),
                      part(f"{tag}{k}_f", [], f"{tag}{k}_b", ankle, deep=deep)]
            # dvě trojice nohou se střídají; v trojici jde vlna odzadu dopředu
            legs.append({"side": side, "parts": [f"{tag}{k}_a", f"{tag}{k}_b"], "foot": f"{tag}{k}_f",
                         "phase": (0.0 if (k + (side > 0)) % 2 == 0 else 0.5) + 0.06 * (2 - k), "pole": "up", "claw": k == 0,
                         "reach": ((-3.0, 5.0, 0.0)[k] * side, (21.0, 2.0, -20.0)[k])})
    floaters = []
    for k, (x, y, d) in enumerate(((36, 40, 24), (88, 62, 26), (50, 82, 20), (100, 34, 8), (76, 96, 6), (30, 70, 10), (94, 82, 14), (72, 18, 16), (46, 100, -6))):
        parts.append(part(f"glitch{k}", [], None, (x, y), deep=0.0, glow=True))
        floaters.append({"part": f"glitch{k}", "kind": "glitch", "depth": d})
    return {
        "sculpt": True, "view": "front", "origin": (cx, GROUND), "scale": 1.2, "parts": parts, "body": "thorax", "move": "walk",
        "heads": [{"head": "head", "jaw": ["mand_l", "mand_r"], "jaw_mode": "mandibles", "jaw_deg": 34, "eyes": ["eyes"],
                   "mouth": (cx, 62), "mouth_deep": 25.0}],
        "legs": legs, "wings": wings, "floaters": floaters,
        "chains": [chain("abd", ["abd_0", "abd_1", "abd_2"], freq=1.5, damp=0.45, gravity=0.25, limit=20, drag=0.8, wave=2.0, ground=9.0), *tips,
                   chain("ant_l", ["ant_l_0", "ant_l_1"], freq=2.2, damp=0.25, limit=45, wave=7.0, phase=0.0, ground=2.0),
                   chain("ant_r", ["ant_r_0", "ant_r_1"], freq=2.2, damp=0.25, limit=45, wave=7.0, phase=1.7, ground=2.0)],
        "style": {"attack": "pounce", "arrive": "land", "mass": 0.6, "step": 17, "lift": 10, "stride_time": 0.62, "duty": 0.6,
                  "stance": 3.0, "crouch": 13, "roar": "big", "voice": "beast", "breath": 1.8, "turn": 140, "sway": 1.4, "twitch": 1.0,
                  "wing_sweep": 20.0, "heave": 1.2, "squashy": True, "gap": 1.15, "floor": 19.0, "blink": False, "leave": 0.12},
    }


#: Popisy všech filmových bytostí. Klíč = jméno rigu pro `Creature(stage, "<jméno>")`.
#:
#: Nový tvor: 1) napiš funkci, která vrátí slovník jako ty výše – `draw` je jméno kreslicí funkce v tools/art/bosses.py,
#: `order` vyjmenuje její kreslicí tvary v pořadí volání a každému dá jméno skupiny (`jméno*3` = tři tvary po sobě);
#: 2) v `parts` slož díly ze skupin (rodič vždy dřív než potomek, pořadí = pořadí vrstev zezadu dopředu), kloub `pivot`
#: opiš z kreslicího kódu; 3) řekni, co je co: `body`, `heads`, `arms`, `legs`, `chains`, `floaters`; 4) `style` určí
#: chůzi, útok a příchod; 5) `py -3.12 tools/cinematics/film/rigs.py --sheet <složka>` vykreslí kontrolní list dílů.
RIGS: dict[str, dict] = {
    "type_guardian": _type_guardian(),
    "avalanche_golem": _avalanche_golem(),
    "memory_guardian": _memory_guardian(),               # ve hře týž sprite jako Strážce typů, ve filmu jeho starý předchůdce
    "two_headed_wolf": _wolf(),
    "hydra": _hydra(),
    "archivist": _archivist(),
    "dangling_shadow": _shadow(),
    "inheritance_knight": _knight(),
    "generic_mage": _mage(),
    "undefined_behavior": _bug(),
}


# ============================================================================================================== akce
# Vlastní řev, zásah, pád (a někde útok) každého bosse podle jeho stavby. Stopy ovládacích hodnot: klíče
# (čas, hodnota[, tvar]) – časy ve vteřinách (násobí se tempem tvora podle váhy), hodnoty viz `Creature._pose`.
# Bez tvaru je úsek plynulý (pohyb klíčem prochází), "in" zrychluje do klíče a tvrdě zastaví (úder), "out" vyrazí
# naplno a doznívá (reakce, odraz). Přípona #1 / #-1 = jen paže té strany, @k = jen k-tá hlava.
# Útok bez vlastních stop bere společný základ `creature.ATTACKS[style["attack"]]`.
def act(length: float, tracks: dict, events=(), **kw) -> dict:
    return {"len": length, "tracks": tracks, "events": list(events), **kw}


def each(name: str, points: list, count: int) -> dict:
    """Stejná stopa pro každou hlavu zvlášť (hlavy ji pak hrají se svým zpožděním)."""
    return {f"{name}@{k}": points for k in range(count)}


def _hydra_emerge(at=(.6, 2.3, 4.6), shake=2, back=-54) -> dict:
    """Z hladiny vychází hlava za hlavou: at = kdy (s) která hlava prorazí hladinu, shake = která se vztyčí výš a setřese vodu.
    Hřbet zůstává těsně pod vodou (back px). Brada jde první, oči se nad hladinou na chvíli zastaví, pak se zvedne krk."""
    tracks = {"shift_u": [(0, back)], "calm": [(0, .55), (min(at), .45), (max(at) + 1.5, 0)], "lean": [(0, 0)]}
    events = []
    for k, t in enumerate(at):
        high = -.16 if k == shake else -.03
        lead = max(.02, t - .35)
        eyes = (.56, .66, .56)[k]                                       # jak hluboko je hlava, když kouká jen očima nad hladinu
        tracks[f"dive@{k}"] = [(0, 1), (lead, 1), (t, eyes + .12, "in"), (t + .2, eyes - .03, "out"), (t + .66, eyes),
                               (t + 1.4, high - .05, "inout"), (t + 1.8, high + .02), (t + 2.4, 0)]
        tracks[f"head_pitch@{k}"] = [(0, -30), (t, -34), (t + .3, -24, "out"), (t + .62, -4), (t + 1.1, -16), (t + 1.6, 4), (t + 2.2, 0)]
        tracks[f"jaw@{k}"] = [(0, 0), (t + .62, 0), (t + 1.15, .34), (t + 1.7, .12), (t + 2.3, .05)]
        tracks[f"head_yaw@{k}"] = [(0, 0), (t + .3, 0), (t + .62, (1 - k) * 9), (t + 1.3, 0)]
        events.append((t + 1.05, "creature_move", f"head{k}", .5 + .15 * k, {"move": "breath"}))       # tři různě hluboké nádechy
        if k == shake:                                                  # setřesení: tlumený kmit, krk ho předává dolů
            s = t + 1.55
            tracks[f"head_roll@{k}"] = [(0, 0), (s, 0), (s + .11, 17), (s + .25, -19), (s + .39, 16), (s + .53, -12), (s + .68, 7), (s + .9, 0)]
            tracks[f"head_yaw@{k}"] += [(s, 0), (s + .16, -11), (s + .30, 12), (s + .45, -9), (s + .6, 5), (s + .9, 0)]
            tracks[f"dive@{k}"] = tracks[f"dive@{k}"][:-2] + [(s + .7, high), (s + 1.5, 0)]
            events.append((s, "creature_move", f"head{k}", 1.4, {"move": "scales", "gain": 2.5}))
    return act(max(at) + 3.2, tracks, sorted(events, key=lambda e: e[0]), hold=True, stagger=0, real=True, blend=.1)


def _hydra_menace(at=(.9, 1.6, 2.3), rise=1.5, hiss=2) -> dict:
    """Opře se trupem o břeh a zleva doprava skloní k protivníkovi bradu za bradou (at); hlava hiss krátce zasyčí. rise = za jak
    dlouho se hřbet zvedne nad vodu (plynule převezme pózu po emerge)."""
    tracks = {"shift_u": [(0, 0), (rise * .8, 5), (rise, 0, "in"), (rise + .16, 3, "out"), (rise + .5, 0)], "shift_f": [(0, 0), (rise, 7, "inout")],
              "lean": [(0, 0), (rise * .55, -5), (rise, 10, "in"), (rise + .2, 7, "out"), (rise + .7, 9)],
              "squash": [(0, 0), (rise * .6, -.06), (rise, .09, "in"), (rise + .25, -.02, "out"), (rise + .6, .02)],
              "tail": [(0, 0), (rise, 22), (rise + .8, -8), (rise + 1.6, 0)], "fan": [(0, 0), (rise, 5)]}
    events = [(rise, "impact", "body", .55), (.2, "creature_move", "body", .8, {"move": "scales"})]
    for k, t in enumerate(at):
        tracks[f"head_pitch@{k}"] = [(0, 0), (t, 0), (t + .22, -13, "out"), (t + .72, 27, "inout"), (t + .92, 21), (t + 1.6, 23)]
        tracks[f"head_up@{k}"] = [(0, 0), (t, 0), (t + .22, 5, "out"), (t + .76, -22, "inout"), (t + .95, -18), (t + 1.6, -19)]
        tracks[f"head_fwd@{k}"] = [(0, 0), (t, 0), (t + .22, -5, "out"), (t + .76, 21, "inout"), (t + .95, 18), (t + 1.6, 19)]
        if k == hiss:
            tracks[f"jaw@{k}"] = [(0, 0), (t + .6, 0), (t + .78, .95, "out"), (t + 1.35, .8), (t + 1.6, .08)]
            tracks[f"head_roll@{k}"] = [(0, 0), (t + .7, 0), (t + .85, 6), (t + 1.05, -5), (t + 1.25, 3), (t + 1.6, 0)]
            events.append((t + .78, "hiss", f"head{k}", .8, {"size": "big"}))
    return act(max(at) + 2.2, tracks, sorted(events, key=lambda e: e[0]), hold=True, stagger=0, real=True, blend=rise)


def _hydra_submerge(at=(.3, .7, 1.1), sink=1.0) -> dict:
    """Stáhne krky pod vodu, hlavu po hlavě (at), pak klesne i hřbet (sink = od kdy). Na hladině nezůstane nic."""
    end = max(at) + 1.0
    tracks = {"shift_u": [(0, 0), (sink, 2), (sink + 1.2, -92, "in2"), (end + 1.4, -92)], "calm": [(0, 0), (end, .7)],
              "fan": [(0, 0), (end, -8)], "lean": [(0, 0), (sink, -5), (sink + 1.0, 4)], "tail": [(0, 0), (sink, 24), (sink + 1.2, -20)]}
    events = [(sink + .25, "creature_move", "body", 1.4, {"move": "slime", "gain": 1.4})]
    for k, t in enumerate(at):
        tracks[f"dive@{k}"] = [(0, 0), (t, 0), (t + .24, -.1, "out"), (t + .95, 1, "in2")]
        tracks[f"head_pitch@{k}"] = [(0, 0), (t, 0), (t + .24, -12, "out"), (t + .8, 30, "inout"), (t + 1.1, 24)]
    return act(end + 1.6, tracks, sorted(events, key=lambda e: e[0]), hold=True, stagger=0, real=True, blend=1.1)


def _type_shield(jam=(1.5, 1.9), lock=(4.0, 4.9), relax=5.9) -> dict:
    """Typový štít: rozevře předloktí, takže jsou vidět oba výřezy (vlevo klín, vpravo kruh). Špičatý kámen (jam[0]) narazí na oblý
    okraj, kulatý (jam[1]) na klín; oba se zkusí natočit a odskočí. Pootočí předloktí, kameny se před hrudí vymění a zaklapnou
    (lock = dvě klapnutí), mezi předloktími se napne mříž pod bradami. V čase relax povolí pravou pěst a paže klesne."""
    j0, j1 = jam
    a, b = lock
    swap = max(jam) + .75                                               # tady obě hlavy pochopí, že kameny patří obráceně
    up = max(.6, min(jam) - .55)
    def tries(t, other):
        return [(0, 0), (max(0, t - 1.0), 0), (t, .97, "in"), (t + .09, .80, "out"), (t + .3, .97, "in"), (t + .38, .84, "out"), (swap, .80),
                (other - .25, 0, "inout")]
    def turns(t, way):
        return [(0, 0), (t, 0), (t + .12, 26 * way), (t + .3, -20 * way), (t + .42, 8 * way), (swap, 0)]
    def seats(t):
        return [(0, 0), (swap, 0), (t - .32, .86, "inout"), (t - .14, .87, "linear"), (t, 1, "in"), (t + 9, 1)]
    end = relax + 1.6
    lock_, click = max(lock), min(lock)
    tracks = {
        "crouch": [(0, 0), (up * .5, .35), (up, .22), (j0, .24), (j0 + .08, .38, "out"), (swap, .2), (click, .28), (lock_, .3), (lock_ + .1, .62, "out"), (lock_ + .6, .36), (end, .34)],
        "lean": [(0, 0), (up * .5, 7), (up, -2), (swap, 4), (click, 1), (lock_ - .1, -3), (lock_ + .1, 6, "out"), (lock_ + .6, 2), (end, 2)],
        "arm_raise": [(0, 0), (up * .45, 12), (up, 58), (swap, 56), (swap + .4, 66), (lock_ - .1, 60), (lock_ + .1, 50, "out"), (relax, 53)],
        "arm_swing": [(0, 0), (up * .45, 26), (up, 20), (lock_, 18), (relax, 18)],
        "elbow": [(0, 0), (up * .45, -30), (up, -140), (swap, -138), (swap + .4, -104), (click - .1, -130), (lock_ - .1, -132), (lock_ + .1, -142, "out"), (relax, -139)],
        "elbow_open": [(0, 0), (up, -14), (relax, -14)],
        "grip": [(0, 0), (up, -.2), (j0, -.2), (j0 + .1, .3, "out"), (swap, -.1), (lock_ - .1, .1), (lock_ + .08, -.2, "out"), (relax, -.15)],
        "jam0": tries(j0, a), "jam1": tries(j1, b), "jam0_turn": turns(j0, 1), "jam1_turn": turns(j1, -1),
        "lock0": seats(a), "lock1": seats(b),
        "ward": [(0, 0), (lock_ + .04, 0), (lock_ + .22, 1.30, "out"), (lock_ + .34, 1.12), (lock_ + .5, 1.2), (end, 1.2)],
        "ward_up": [(0, 19)], "ward_fwd": [(0, 4), (lock_, 4), (lock_ + .22, 9, "out"), (lock_ + .6, 6)],
        "head_yaw@0": [(0, 0), (up, 10), (j0 - .25, -34, "inout"), (swap - .2, -32), (swap + .3, 26, "inout"), (a, 24), (a + .5, 0)],
        "head_yaw@1": [(0, 0), (up, -10), (j1 - .25, 34, "inout"), (swap, 32), (swap + .45, -26, "inout"), (b, -24), (b + .5, 0)],
        "head_pitch": [(0, 0), (up, 4), (j0, 10), (swap, 8), (swap + .3, -6), (click, 10), (lock_, 9), (lock_ + .12, -9, "out"), (lock_ + .7, 0)],
        "head_roll@0": [(0, 0), (j0 + .4, 0), (j0 + .62, 13), (swap, 10), (swap + .4, 0)],
        "head_roll@1": [(0, 0), (j1 + .4, 0), (j1 + .62, -13), (swap + .1, -10), (swap + .5, 0)],
        "twist": [(0, 0), (j0 - .2, 6), (j0 + .06, 3, "out"), (j1, -6), (swap, 0), (a, -5), (b, 5), (b + .5, 0)],
        "tremble": [(0, 0), (j0 - .01, 0), (j0 + .03, .45, "out"), (j0 + .2, 0), (lock_, 0), (lock_ + .04, .8, "out"), (lock_ + .5, 0)],
        "glow": [(0, 0), (up, .4), (j0, .5), (j0 + .1, -.4, "out"), (swap, 0), (a, .2), (a + .05, .9, "out"), (a + .3, .3), (b, .4), (b + .05, 1.5, "out"), (b + .8, .4)],
        # povolená pravá paže: rameno, loket, prsty jdou po sobě
        "arm_raise#1": [(0, 0), (relax, 0), (relax + .25, 3), (relax + 1.1, -46, "inout"), (relax + 1.3, -41), (end, -42)],
        "elbow#1": [(0, 0), (relax + .12, 0), (relax + 1.2, 146, "inout"), (relax + 1.4, 138), (end, 141)],
        "grip#1": [(0, 0), (relax - .25, 0), (relax + .15, .75, "out"), (end, .45)],
        "shrug": [(0, 0), (up, 3), (relax, 2), (relax + .9, -2)],
    }
    return act(end, tracks, sorted([
        (up * .4, "stone", "body", .6, {"action": "scrape"}), (j0, "stone", "hand1", .7, {"action": "crack"}), (j0 + .3, "stone", "hand1", .35, {"action": "scrape"}),
        (j1, "stone", "hand0", .6, {"action": "crack"}), (swap + .1, "stone", "body", .5, {"action": "slide"}),
        (a, "impact", "seat0", .6, {"material": "stone"}), (b, "impact", "seat1", .9, {"material": "stone"}),
        (b + .06, "mechanism", "body", .8, {"action": "crystal_hum"}), (relax + .3, "stone", "hand1", .35, {"action": "scrape"})], key=lambda e: e[0]),
        hold=True, stagger=0, real=True)


FLASH = [(0, 0), (.04, 1.0, "out"), (.14, -.6), (.6, 0)]         # záblesk očí a jádra při zásahu

ACTS = {
    # ---- Strážce typů: chrámový kolos. Příchod = socha se probudí odspodu nahoru. Řev = rozevře náruč s otevřenými
    # dlaněmi a zařvou obě hlavy, oblá o chvilku později. Pád = noha po noze klesne, opře se o pěsti a hlavy zhasnou po sobě.
    # Štít = dva kameny zkusí cizí výřez, prohodí se, zaklapnou a mezi předloktími se zavře mříž.
    "type_guardian": {
        "arrive": act(3.6, {
            "crouch": [(0, .85), (.9, .85), (1.5, .55), (2.2, .1), (2.62, .42, "in"), (2.85, .2, "out"), (3.6, 0)],
            "lean": [(0, 25), (.9, 25), (1.6, 13), (2.15, -9), (2.62, 9, "in"), (2.85, 4, "out"), (3.6, 0)],
            "head_pitch": [(0, 25), (1.0, 25), (1.45, 4), (2.15, -14), (2.62, 8, "in"), (3.6, 0)],
            "head_yaw@0": [(0, 0), (1.3, 0), (1.7, -16), (2.3, 0)], "head_yaw@1": [(0, 0), (1.5, 0), (1.95, 16), (2.5, 0)],
            "arm_swing": [(0, 20), (.9, 20), (1.6, 8), (2.15, -18), (2.62, 18, "in"), (2.85, 10, "out"), (3.6, 0)],
            "arm_raise": [(0, -3), (1.0, -3), (2.15, 26), (2.62, 9, "in"), (3.6, 0)],
            "elbow_swing": [(0, 12), (1.0, 12), (2.15, 30), (2.62, 22, "in"), (3.6, 0)],
            "shrug": [(0, -3), (1.0, -3), (1.6, 3), (2.15, 5), (2.62, -2, "in"), (3.6, 0)],
            "stomp": [(0, 0), (1.75, 0), (2.25, .8), (2.38, .84, "linear"), (2.62, 0, "in2")],
            "shift_l": [(0, 0), (1.6, 0), (2.2, -5), (2.62, 1, "in2"), (3.1, 0)],
            "roll": [(0, 0), (1.6, 0), (2.2, -5), (2.62, 3, "in2"), (2.8, 1, "out"), (3.6, 0)],
            "scatter": [(0, -.6), (1.1, -.5), (2.1, .3), (2.62, .1), (2.7, .8, "out"), (3.6, 0)],
            "glow": [(0, -1.1), (.5, -1.1), (.75, -.4), (.9, -.8), (1.5, .3), (2.62, .9, "in"), (3.6, 0)],
            "tremble": [(0, 0), (.7, .15), (1.4, .5), (1.8, 0), (2.62, 0), (2.68, .7, "out"), (3.1, 0)],
            "calm": [(0, 1), (1.2, .9), (2.4, .2), (3.6, 0)],
        }, [(2.5, "whoosh", "foot", .5), (2.62, "impact", "foot", 1.1)]),
        "roar": act(3.2, {                                              # brána: předloktí o sebe třesknou, pak zařve hranatá hlava, po ní oblá; pěsti tlačí dolů
            "crouch": [(0, 0), (.42, .25), (.70, .5, "in2"), (.86, .3, "out"), (1.05, .5), (1.5, .3), (1.75, .52), (2.4, .3), (3.2, 0)],
            "lean": [(0, 0), (.42, -9), (.70, 11, "in2"), (.84, 5, "out"), (1.08, 17), (1.5, 9), (1.76, 19), (2.4, 7), (3.2, 0)],
            "twist": [(0, 0), (.6, 0), (1.08, -13), (1.45, -8), (1.76, 13), (2.3, 9), (3.2, 0)],
            "roll": [(0, 0), (.7, 0), (1.08, 4), (1.76, -5), (2.4, -2), (3.2, 0)],
            "shift_l": [(0, 0), (.7, 0), (1.08, -4), (1.76, 5), (2.5, 1), (3.2, 0)],
            "arm_swing": [(0, 0), (.42, 22), (.70, 40, "in2"), (.80, 36, "out"), (1.12, 12), (2.3, 10), (3.2, 0)],
            "arm_raise": [(0, 0), (.42, 34), (.70, 6, "in2"), (1.12, 24), (2.3, 22), (3.2, 0)],
            "elbow_swing": [(0, 0), (.42, 62), (.70, 84, "in2"), (1.12, 30), (2.3, 26), (3.2, 0)],
            "elbow_open": [(0, 0), (.42, 26), (.70, -52, "in2"), (.80, -40, "out"), (1.14, -4), (3.2, 0)],
            "grip": [(0, 0), (.42, .5), (.66, -.2), (2.4, -.1), (3.2, 0)],
            "shrug": [(0, 0), (.42, 3), (.7, -2, "in2"), (1.1, 2), (2.3, 1), (3.2, 0)],
            "head_pitch@0": [(0, 0), (.7, 12, "in"), (.95, -4), (1.08, -13, "out"), (1.5, -9), (1.85, 3), (3.2, 0)],
            "head_pitch@1": [(0, 0), (.7, 12, "in"), (1.5, 8), (1.76, -15, "out"), (2.25, -11), (2.7, 0), (3.2, 0)],
            "head_yaw@0": [(0, 0), (.9, 0), (1.1, 16, "out"), (1.55, 12), (1.85, -14), (2.5, -10), (3.2, 0)],
            "head_yaw@1": [(0, 0), (.9, 0), (1.1, 14), (1.5, 8), (1.78, -14, "out"), (2.3, -10), (3.2, 0)],
            "head_roll@0": [(0, 0), (1.0, 0), (1.2, 6), (1.5, -4), (1.9, 0)], "head_roll@1": [(0, 0), (1.7, 0), (1.92, -7), (2.2, 5), (2.6, 0)],
            "jaw@0": [(0, 0), (.86, .1), (1.06, 1.1, "in"), (1.3, .85), (1.5, 1.0), (1.7, .1)],
            "jaw@1": [(0, 0), (1.54, .1), (1.74, 1.15, "in"), (2.0, .9), (2.2, 1.05), (2.5, 0)],
            "glow": [(0, 0), (.6, -.4), (.72, 1.0, "in"), (.95, .2), (1.08, 1.0), (1.5, .4), (1.76, 1.3), (2.4, .4), (3.2, 0)],
            "scatter": [(0, 0), (.6, -.5), (.74, 1.1, "in"), (1.5, .4), (1.78, 1.0), (3.2, 0)],
            "tremble": [(0, 0), (.69, 0), (.73, .8, "out"), (.95, .1), (1.08, .6), (1.5, .3), (1.76, .8), (2.2, .4), (2.5, 0)],
        }, [(.70, "impact", "body", .9, {"material": "stone"}), (1.06, "roar", "mouth", .8), (1.74, "roar", "mouth", 1.0)]),
        "attack": act(2.8, {                                           # obě pěsti nad hlavy a dolů, trup jde za nimi
            "assist": [(0, 0), (.97, 0), (1.28, 1, "in2"), (1.8, 1), (2.4, 0)],
            "arm_swing#-1": [(0, 0), (.3, -20), (.84, 146), (.97, 154, "linear"), (1.28, 84, "in2"), (1.4, 76, "out"), (1.8, 72), (2.8, 0)],
            "arm_swing#1": [(0, 0), (.36, -20), (.93, 143), (1.10, 153, "linear"), (1.45, 84, "in2"), (1.57, 76, "out"), (1.95, 72), (2.8, 0)],
            "arm_raise": [(0, 0), (.3, 12), (.84, 20), (1.28, 4, "in2"), (2.8, 0)],
            "elbow_swing": [(0, 0), (.84, 44), (.97, 58, "linear"), (1.28, 10, "in2"), (1.8, 16), (2.8, 0)],
            "grip": [(0, 0), (.5, .7), (.84, -.2), (1.8, -.2), (2.4, 0)],
            # klouby pěstí se dlažby dotknou po sobě a přes každou dosedne její rameno
            "reach#-1": [(0, 0), (.97, 0), (1.28, 1, "in2"), (1.75, 1), (2.2, 0)], "reach#1": [(0, 0), (1.10, 0), (1.45, 1, "in2"), (1.95, 1), (2.4, 0)],
            "roll": [(0, 0), (.84, -3), (1.28, -7, "in2"), (1.45, 6, "in"), (1.6, 3, "out"), (2.0, 2), (2.8, 0)],
            "twist": [(0, 0), (.84, 6), (1.28, 9, "in2"), (1.45, -9, "in"), (1.7, -5), (2.8, 0)],
            "shift_f": [(0, 0), (.84, -5), (1.28, 7, "in2"), (1.8, 5), (2.8, 0)],
            "lean": [(0, 0), (.3, 8), (.84, -13), (.97, -16, "linear"), (1.28, 24, "in2"), (1.45, 29), (1.6, 24, "out"), (1.95, 25), (2.8, 0)],
            "crouch": [(0, 0), (.3, .5), (.84, -.05), (.97, -.1, "linear"), (1.28, .66, "in2"), (1.45, .85), (1.6, .62, "out"), (1.95, .68), (2.8, 0)],
            "head_pitch": [(0, 0), (.84, -12), (.97, -15, "linear"), (1.28, 10, "in2"), (1.42, -6, "out"), (2.8, 0)],
            "jaw": [(0, 0), (.84, .3), (1.2, 1, "in2"), (1.7, .5), (2.2, 0)],
            "glow": [(0, 0), (.97, .7), (1.28, 1.3, "in2"), (1.8, .4), (2.8, 0)],
            "scatter": [(0, 0), (.9, -.4), (1.26, -.2), (1.32, 1.2, "out"), (2.8, 0)],
            "tremble": [(0, 0), (1.26, 0), (1.3, .9, "out"), (1.65, 0)],
        }, [(1.12, "whoosh", "hand", .9), (1.28, "impact", "hand0", .8), (1.45, "impact", "hand1", .95)], effector="hand", aim="ground", range=53, spread=17, assist=(9, 5, 10)),
        "hit": act(1.3, {                                              # rána hned otočí jednu hlavu, pak teprve zvedne hrudník; předloktí jde před hruď
            "twist": [(0, 0), (.09, 0), (.3, 17, "out2"), (.6, 9), (.95, -3), (1.3, 0)],
            "lean": [(0, 0), (.11, 2), (.33, -14, "out2"), (.6, -5), (.9, 5), (1.3, 0)],
            "shift_f": [(0, 0), (.1, 0), (.34, -6, "out2"), (.65, -3), (1.3, 0)],
            "roll": [(0, 0), (.1, 0), (.3, -6, "out2"), (.65, 2), (1.3, 0)],
            "crouch": [(0, 0), (.14, .1), (.42, .55), (.9, .2), (1.3, 0)],
            "head_pitch@0": [(0, 0), (.10, -16, "out"), (.42, 9), (.8, 3), (1.3, 0)], "head_pitch@1": [(0, 0), (.16, 0), (.34, -18, "out2"), (.6, 6), (1.3, 0)],
            "head_yaw@0": [(0, 0), (.09, -38, "out"), (.3, -30), (.62, 8), (1.3, 0)], "head_yaw@1": [(0, 0), (.18, -4), (.36, -26, "out2"), (.7, 0)],
            "head_roll@0": [(0, 0), (.09, -13, "out"), (.4, 5), (.9, 0)],
            "arm_raise": [(0, 0), (.22, 30, "out2"), (.6, 10), (1.3, 0)],
            "elbow_swing#1": [(0, 0), (.24, 40), (.5, 72), (.85, 60), (1.3, 0)], "arm_swing#1": [(0, 0), (.24, 6), (.5, 34), (.85, 28), (1.3, 0)],
            "elbow_open#1": [(0, 0), (.24, 0), (.5, -46), (.85, -40), (1.3, 0)],
            "arm_swing#-1": [(0, 0), (.2, -24, "out2"), (.7, -4), (1.3, 0)],
            "grip": [(0, 0), (.14, .8, "out"), (.5, 0)],
            "jaw": [(0, 0), (.09, .8, "out"), (.5, .2), (1.0, 0)],
            "scatter": [(0, 0), (.1, 1.1, "out"), (1.2, 0)], "glow": FLASH,
        }, push=.2),
        "fall": act(4.2, {
            "lean": [(0, 0), (.2, -13, "out2"), (.6, -4), (1.05, 9, "in"), (1.2, 5, "out"), (1.75, 3), (2.4, 30, "in2"), (2.54, 25, "out"), (2.9, 28), (4.2, 29)],
            "shift_f": [(0, 0), (.2, -6, "out2"), (.7, -2), (1.75, 0), (2.4, 8, "in2"), (4.2, 8)],
            "shift_l": [(0, 0), (.5, 5), (1.05, -3, "in"), (1.6, 2), (2.4, 0)],
            "roll": [(0, 0), (.2, 6, "out2"), (.6, -6), (1.05, 7, "in"), (1.2, 4, "out"), (1.75, -3), (2.4, 2, "in2"), (4.2, 3)],
            "twist": [(0, 0), (.2, 14, "out2"), (.7, -6), (1.4, 5), (2.4, -4), (4.2, -5)],
            "kneel": [(0, 0), (.5, 0), (1.05, 1, "in2")],
            "crouch": [(0, 0), (.3, .1), (.6, .4), (1.05, .6, "in"), (1.75, .4), (2.4, .7, "in2"), (2.54, .55, "out"), (4.2, .6)],
            "arm_swing": [(0, 0), (.2, -22, "out2"), (1.05, 16, "in"), (1.75, 14), (2.4, 66, "in2"), (2.9, 62), (4.2, 60)],
            "arm_raise": [(0, 0), (.2, 34, "out2"), (1.05, 12, "in"), (1.75, 22), (2.4, 14, "in2"), (4.2, 15)],
            "elbow_swing": [(0, 0), (.2, 20), (1.05, 8), (2.4, 6, "in2"), (2.6, 18, "out"), (4.2, 24)],
            "grip": [(0, 0), (.2, 1, "out2"), (1.2, .2), (2.2, .9), (2.4, .7), (4.2, .5)],
            "touch": [(0, 0), (1.8, 0), (2.4, .35, "in2")],
            "head_pitch": [(0, 0), (.2, -22, "out2"), (1.05, 16, "in"), (1.6, -6)],
            "head_pitch@0": [(0, 0), (1.6, 0), (2.4, 14, "in"), (2.6, 24, "out"), (3.2, 36), (4.2, 38)],
            "head_pitch@1": [(0, 0), (1.6, 0), (2.4, 2, "in"), (3.0, -8), (3.5, 34, "in"), (3.62, 29, "out"), (4.2, 32)],
            "head_roll": [(0, 0), (.2, 10, "out2"), (1.05, -8), (1.6, 0), (3.4, -8), (4.2, -10)],
            "jaw": [(0, 0), (.1, 1, "out"), (.9, .5), (1.05, .8, "out"), (1.7, .4), (2.4, .7, "in"), (3.4, .3), (4.2, .3)],
            "shrug": [(0, 0), (1.05, -2), (2.4, 5, "in2"), (4.2, 4)],
            "glow": [(0, 0), (.08, .9, "out"), (.5, -.2), (.95, .3), (1.2, -.5), (1.6, 0), (2.4, -.5), (2.7, -.2), (3.5, -.9), (4.2, -1.08)],
            "drop": [(0, 0), (1.05, 0), (2.4, 1, "in")],
            "calm": [(0, 0), (1.2, .4), (3.2, .85), (4.2, 1)],
            "tremble": [(0, 0), (1.04, 0), (1.09, .7, "out"), (1.5, 0), (2.4, 0), (2.44, .9, "out"), (2.9, 0)],
        }, [(1.05, "impact", "body", .9), (2.4, "impact", "hand", 1.1)], hold=True, stagger=.3),
        "shield": _type_shield,
    },
    # ---- Lavinový golem: nejtěžší, všechno začíná v ramenou a ruce dobíhají. Příchod = hromada ledu, ze které se vytáhne
    # nejdřív jedno rameno, pak druhé. Řev = pěst za pěstí do země, pak se vztyčí. Útok = levá a hned po ní pravá pěst.
    # Pád = podlomí se, opře se o pěsti, ty povolí a celý se rozsype na balvany.
    "avalanche_golem": {
        "arrive": act(4.2, {
            "crouch": [(0, 1.7), (.7, 1.7), (1.5, 1.4), (1.9, 1.5), (2.7, .7), (3.3, -.05), (3.7, .25), (4.2, 0)],
            "lean": [(0, 47), (.7, 47), (1.5, 36), (1.9, 40), (2.7, 24), (3.35, -9), (3.75, 4), (4.2, 0)],
            "roll": [(0, 0), (.6, 0), (1.35, -15), (1.75, -9, "in"), (2.4, 12), (2.75, 7, "in"), (3.4, 0)],
            "twist": [(0, 0), (.6, 0), (1.35, 20), (1.75, 9, "in"), (2.4, -16), (2.75, -7, "in"), (3.5, 0)],
            "shift_l": [(0, 0), (.6, 0), (1.4, 5), (2.4, -6), (3.3, 0)],
            "head_pitch": [(0, 26), (1.2, 26), (2.0, -6), (2.8, 6), (3.35, -20), (3.8, 3), (4.2, 0)],
            "head_roll": [(0, 0), (2.9, 0), (3.1, 9), (3.3, -9), (3.5, 6), (3.8, 0)],
            "arm_swing#1": [(0, 26), (.7, 26), (1.35, 92), (1.75, 48, "in"), (2.7, 40), (3.35, -14), (3.8, 6), (4.2, 0)],
            "arm_raise#1": [(0, -4), (.7, -4), (1.35, 34), (1.75, 12, "in"), (3.35, 24), (4.2, 0)],
            "elbow_swing#1": [(0, 20), (.7, 20), (1.35, 36), (1.75, 4, "in"), (3.4, 16), (4.2, 0)],
            "arm_swing#-1": [(0, 26), (1.7, 26), (2.4, 88), (2.75, 44, "in"), (3.45, -10), (3.9, 7), (4.2, 0)],
            "arm_raise#-1": [(0, -4), (1.7, -4), (2.4, 32), (2.75, 12, "in"), (3.45, 22), (4.2, 0)],
            "elbow_swing#-1": [(0, 20), (1.7, 20), (2.4, 34), (2.75, 4, "in"), (3.5, 16), (4.2, 0)],
            "touch": [(0, .7), (.8, .5), (1.4, 0), (1.75, .8, "in"), (2.3, .3), (2.75, .8, "in"), (3.1, 0)],
            "jaw": [(0, 0), (2.9, 0), (3.35, .55), (3.9, 0)],
            "scatter": [(0, -.8), (2.8, -.5), (3.4, .6), (4.2, 0)],
            "glow": [(0, -1.1), (1.0, -1.1), (1.75, -.2, "in"), (2.4, -.5), (3.3, .8), (4.2, 0)],
            "tremble": [(0, 0), (.4, .1), (1.2, .5), (1.74, .2), (1.8, .8, "out"), (2.2, .1), (2.74, .1), (2.8, .8, "out"), (3.1, .35), (3.6, .3), (4.0, 0)],
            "calm": [(0, 1), (1.6, .9), (3.2, .2), (4.2, 0)],
        }, [(1.75, "impact", "hand", .9), (2.75, "impact", "hand", 1.0)]),
        "roar": act(3.6, {
            "arm_swing#-1": [(0, 0), (.55, 122), (.65, 126, "linear"), (.9, 50, "in2"), (1.02, 58, "out"), (1.3, 50), (1.75, -20), (2.7, -12), (3.6, 0)],
            "arm_swing#1": [(0, 0), (.35, -10), (.9, 126), (1.0, 131, "linear"), (1.26, 50, "in2"), (1.38, 57, "out"), (1.5, 50), (1.8, -20), (2.7, -12), (3.6, 0)],
            "elbow_swing#-1": [(0, 0), (.6, 50), (.9, 0, "in2"), (1.4, 10), (1.8, 34), (2.7, 28), (3.6, 0)],
            "elbow_swing#1": [(0, 0), (.95, 50), (1.26, 0, "in2"), (1.5, 8), (1.8, 34), (2.7, 28), (3.6, 0)],
            "arm_raise": [(0, 0), (.9, 14), (1.4, 14), (1.8, 58, "out2"), (2.3, 50), (2.7, 54), (3.6, 0)],
            "elbow": [(0, 0), (1.4, 0), (1.8, 26, "out2"), (2.7, 24), (3.6, 0)],
            "grip": [(0, 0), (1.4, 0), (1.85, 1, "out2"), (2.7, .9), (3.2, 0)],
            "roll": [(0, 0), (.55, -7), (.9, 8, "in2"), (1.26, -8, "in2"), (1.8, 0), (2.1, 3), (2.5, -3), (3.0, 0)],
            "twist": [(0, 0), (.6, -14), (.9, 8, "in2"), (1.26, -9, "in2"), (1.8, 0), (3.6, 0)],
            "lean": [(0, 0), (.55, -6), (.9, 24, "in2"), (1.05, 19, "out"), (1.26, 30, "in2"), (1.45, 27), (1.8, -17, "out2"), (2.2, -13), (2.7, -15), (3.6, 0)],
            "crouch": [(0, 0), (.5, .1), (.9, .9, "in2"), (1.05, .6, "out"), (1.26, 1.1, "in2"), (1.45, 1.1), (1.8, -.1, "out2"), (3.6, 0)],
            "head_pitch": [(0, 0), (.6, -8), (.9, 8, "in2"), (1.4, 16), (1.8, -26, "out2"), (2.2, -19), (2.7, -23), (3.6, 0)],
            "head_roll": [(0, 0), (1.8, 0), (2.05, 7), (2.3, -7), (2.55, 5), (2.9, 0)],
            "jaw": [(0, 0), (1.4, .05), (1.76, 1.15, "in"), (1.95, .95), (2.3, 1.1), (2.75, .9), (3.15, 0)],
            "scatter": [(0, 0), (.88, 0), (.94, .8, "out"), (1.24, .3), (1.32, 1, "out"), (1.8, 1.2), (3.6, 0)],
            "glow": [(0, 0), (.9, .6, "in2"), (1.4, -.2), (1.78, 1.4, "in"), (2.7, .9), (3.6, 0)],
            "tremble": [(0, 0), (.88, 0), (.93, .8, "out"), (1.2, .1), (1.3, 1, "out"), (1.6, .2), (1.85, 1), (2.7, .7), (3.1, 0)],
        }, [(.8, "whoosh", "hand", .6), (.9, "impact", "hand", 1.0), (1.26, "impact", "hand", 1.2), (1.78, "roar", "mouth", 1.0)]),
        "attack": act(3.3, {                                           # lavina: levá pěst, pravá pěst, celé tělo se svalí za nimi
            "assist": [(0, 0), (1.3, 0), (1.62, 1, "in2"), (2.2, 1), (2.9, 0)],
            "arm_swing#-1": [(0, 0), (.3, -24), (.86, 140), (.98, 147, "linear"), (1.27, 74, "in2"), (2.2, 66), (3.3, 0)],
            "arm_swing#1": [(0, 0), (.4, -30), (1.16, 146), (1.32, 154, "linear"), (1.62, 78, "in2"), (1.74, 70, "out"), (2.2, 68), (3.3, 0)],
            "elbow_swing#-1": [(0, 0), (.86, 44), (1.0, 52, "linear"), (1.27, 4, "in2"), (2.2, 12), (3.3, 0)],
            "elbow_swing#1": [(0, 0), (1.16, 46), (1.34, 56, "linear"), (1.62, 6, "in2"), (2.2, 12), (3.3, 0)],
            "arm_raise": [(0, 0), (.4, 18), (1.0, 20), (1.62, 4, "in2"), (3.3, 0)],
            "reach#-1": [(0, 0), (.98, 0), (1.27, 1, "in2"), (2.1, 1), (2.6, 0)],
            "reach#1": [(0, 0), (1.32, 0), (1.62, 1, "in2"), (2.1, 1), (2.6, 0)],
            "roll": [(0, 0), (.86, 9), (1.27, -7, "in2"), (1.4, -8), (1.62, 6, "in2"), (1.8, 2, "out"), (3.3, 0)],
            "twist": [(0, 0), (.86, -13), (1.27, 10, "in2"), (1.38, 12), (1.62, -7, "in2"), (2.2, -4), (3.3, 0)],
            "shift_l": [(0, 0), (.8, -5), (1.27, 4, "in2"), (1.62, -3, "in2"), (2.3, 0)],
            "shift_f": [(0, 0), (.86, -7), (1.27, 2, "in2"), (1.62, 8, "in2"), (2.2, 6), (3.3, 0)],
            "lean": [(0, 0), (.35, 8), (.95, -14), (1.27, 14, "in2"), (1.38, 8, "out"), (1.62, 33, "in2"), (1.76, 27, "out"), (2.2, 29), (3.3, 0)],
            "crouch": [(0, 0), (.35, .7), (.95, -.1), (1.27, .8, "in2"), (1.4, .5, "out"), (1.62, 1.3, "in2"), (1.78, 1.0, "out"), (2.2, 1.15), (3.3, 0)],
            "head_pitch": [(0, 0), (.95, -14), (1.27, -2, "in2"), (1.62, 6, "in2"), (1.9, -12, "out"), (3.3, 0)],
            "jaw": [(0, 0), (.9, .3), (1.27, .7, "in"), (1.6, 1.1, "in"), (2.1, .5), (2.7, 0)],
            "glow": [(0, 0), (1.0, .5), (1.62, 1.3, "in2"), (2.2, .4), (3.3, 0)],
            "scatter": [(0, 0), (1.25, 0), (1.31, .7, "out"), (1.6, .3), (1.68, 1.3, "out"), (3.3, 0)],
            "tremble": [(0, 0), (1.25, 0), (1.3, .5, "out"), (1.6, .1), (1.66, 1, "out"), (2.1, 0)],
        }, [(1.15, "whoosh", "hand", .7), (1.27, "impact", "hand", .7), (1.5, "whoosh", "hand", .9), (1.62, "impact", "hand", 1.3)],
            effector="hand", aim="ground", range=54, spread=17, assist=(9, 5, 10)),
        "hit": act(1.5, {                                              # skoro ho neposune: rameno uhne, tělo se zhoupne na druhou nohu
            "twist": [(0, 0), (.24, -20, "out2"), (.65, -8), (1.1, 4), (1.5, 0)],
            "roll": [(0, 0), (.24, 9, "out2"), (.7, -5), (1.1, 2), (1.5, 0)],
            "shift_l": [(0, 0), (.26, -7, "out2"), (.7, 4), (1.5, 0)],
            "lean": [(0, 0), (.22, -10, "out2"), (.6, 9), (1.0, 5), (1.5, 0)],
            "crouch": [(0, 0), (.2, .05), (.6, .4), (1.0, .2), (1.5, 0)],
            "head_pitch": [(0, 0), (.18, -18, "out2"), (.55, 12), (1.5, 0)], "head_roll": [(0, 0), (.2, 13, "out2"), (.5, -8), (.9, 0)],
            "arm_swing#1": [(0, 0), (.28, -26, "out2"), (.8, 14), (1.5, 0)], "arm_raise#1": [(0, 0), (.28, 26, "out2"), (.8, 6), (1.5, 0)],
            "arm_swing#-1": [(0, 0), (.3, 22, "out2"), (.75, 34), (1.5, 0)], "elbow_swing#-1": [(0, 0), (.4, 24), (.9, 8), (1.5, 0)],
            "touch": [(0, 0), (.4, 0), (.75, .4), (1.2, 0)],
            "jaw": [(0, 0), (.1, .9, "out"), (.6, .2), (1.2, 0)], "scatter": [(0, 0), (.1, 1.3, "out"), (1.4, 0)], "glow": FLASH,
        }, push=.12),
        "fall": act(4.4, {
            "lean": [(0, 0), (.24, -12, "out2"), (.7, 8), (1.15, 27, "in"), (1.3, 22, "out"), (1.8, 14), (2.35, 30, "in"), (3.0, 34)],
            "roll": [(0, 0), (.24, 8, "out2"), (.7, -9), (1.15, -4, "in"), (1.8, 7), (2.35, 3)],
            "twist": [(0, 0), (.24, 14, "out2"), (.8, -8), (1.8, 6), (2.35, 0)],
            "shift_l": [(0, 0), (.24, 5, "out2"), (.75, -6), (1.15, 0), (1.8, 4), (2.35, 0)],
            "crouch": [(0, 0), (.3, .1), (.7, .7), (1.15, 1.6, "in"), (1.3, 1.3, "out"), (1.8, 1.0), (2.35, 1.9, "in"), (3.0, 2.0)],
            "arm_swing": [(0, 0), (.24, -20, "out2"), (.7, 30), (1.15, 62, "in"), (1.8, 48), (2.35, 60, "in")],
            "arm_raise": [(0, 0), (.24, 26, "out2"), (1.15, 14, "in"), (2.35, 20)],
            "elbow_swing": [(0, 0), (.7, 24), (1.15, 4, "in"), (1.8, 8), (2.35, 40, "in")],
            "touch": [(0, 0), (.7, 0), (1.15, 1, "in"), (2.2, 1)],
            "head_pitch": [(0, 0), (.2, -22, "out2"), (1.15, 14, "in"), (1.8, -20), (2.35, 18, "in")],
            "head_roll": [(0, 0), (.22, 11, "out2"), (.8, -9), (1.5, 8), (2.35, 0)],
            "jaw": [(0, 0), (.1, 1, "out"), (.8, .4), (1.8, 1, "in"), (2.35, .3)],
            "glow": [(0, 0), (.08, .9, "out"), (.7, -.4), (1.15, .2, "in"), (1.5, -.6), (1.9, .4), (2.35, -.5), (3.2, -1.08)],
            "tremble": [(0, 0), (1.13, 0), (1.19, 1, "out"), (1.5, .2), (2.0, .7), (2.4, 1), (2.8, 0)],
            "drop": [(0, 0), (1.15, 0), (2.4, 1, "in")],
            "crumble": [(0, 0), (2.0, 0), (3.75, 1, "linear")],
            "calm": [(0, 0), (1.2, .3), (2.4, 1)],
        }, [(1.15, "impact", "hand", 1.0), (2.75, "impact", "body", 1.1), (3.1, "impact", "body", .8), (3.45, "impact", "body", .4)], hold=True, leg=1),
    },
    # ---- Strážce vzpomínek: prastarý a unavený, všechno ho stojí sílu. Příchod = stojící zřícenina otevře jedno oko, těžce se
    # narovná a zavrávorá. Řev = opře se rukou o koleno a táhle zasténá k nebi, spící hlava se probudí pozdě a hned zas klesne.
    # Útok = jedna ruka nad hlavu a dolů celou vahou. Pád = koleno, dlaň k hrudi, hlavy klesnou a krystal dotepe.
    # Podání (give) = sehne se a na otevřené dlani podá věc někomu maličkému; prsty řídí stopa grip.
    "memory_guardian": {
        "arrive": act(4.6, {
            "crouch": [(0, .8), (1.3, .8), (2.3, .5), (2.9, .62), (3.7, -.02), (4.1, .1), (4.6, 0)],
            "lean": [(0, 24), (1.3, 24), (2.3, 15), (2.9, 21), (3.75, -8), (4.2, 3), (4.6, 0)],
            "roll": [(0, 6), (1.4, 6), (2.3, -7), (2.9, -3), (3.6, 6), (4.1, -2), (4.6, 0)],
            "twist": [(0, 0), (1.5, 0), (2.3, 11), (3.0, 4), (3.7, -5), (4.6, 0)],
            "shift_l": [(0, 0), (1.6, 0), (2.4, 5), (3.6, -5), (4.2, 2), (4.6, 0)],
            "head_pitch@0": [(0, 24), (1.5, 24), (2.1, 3), (2.9, 9), (3.7, -13), (4.6, 0)],
            "head_yaw@0": [(0, 0), (1.9, 0), (2.4, -17), (3.0, 14), (3.7, 0)],
            "head_pitch@1": [(0, 24), (3.0, 24), (3.6, 7), (3.9, 10), (4.6, 0)],
            "arm_swing#1": [(0, 14), (1.6, 14), (2.35, 40), (2.9, 26), (3.8, -9), (4.6, 0)],
            "elbow_swing#1": [(0, 8), (1.6, 8), (2.35, 34), (2.9, 22), (3.8, 10), (4.6, 0)],
            "arm_swing#-1": [(0, 14), (2.9, 16), (3.9, -7), (4.6, 0)],
            "arm_raise": [(0, -2), (1.6, -2), (2.4, 10), (3.7, 14), (4.6, 0)],
            "shrug": [(0, -4), (1.6, -4), (2.4, 3), (3.7, 4), (4.6, 0)],
            "grip": [(0, .25), (2.0, .25), (2.6, -.1), (3.4, .7), (4.2, 0)],
            "jaw": [(0, 0), (3.0, 0), (3.6, .45), (4.2, 0)],
            "glow": [(0, -.6), (.9, -.6), (1.2, .3), (1.4, -.4), (1.9, .5), (3.6, .8), (4.6, 0)],
            "tremble": [(0, 0), (1.3, 0), (2.2, .55), (2.6, .1), (3.3, .45), (3.8, 0)],
            "calm": [(0, 1), (2.0, .85), (4.0, .2), (4.6, 0)],
        }, [(3.0, "impact", "hand", .25)]),
        "roar": act(4.0, {
            "crouch": [(0, 0), (.8, .72), (1.0, .75), (1.5, .3, "out2"), (2.6, .36), (4.0, 0)],
            "lean": [(0, 0), (.8, 24), (1.0, 25), (1.45, -5, "out2"), (2.0, -8), (2.6, -5), (3.2, 9), (4.0, 0)],
            "roll": [(0, 0), (.8, -6), (1.5, 5), (2.1, 2), (2.6, 5), (4.0, 0)],
            "twist": [(0, 0), (.8, 9), (1.5, -9), (2.6, -6), (4.0, 0)],
            "arm_swing#1": [(0, 0), (.8, 28), (1.6, 24), (2.8, 24), (4.0, 0)],
            "arm_raise#1": [(0, 0), (.8, 4), (1.6, 7), (2.8, 6), (4.0, 0)],
            "elbow_swing#1": [(0, 0), (.8, 18), (1.6, 10), (2.8, 12), (4.0, 0)],
            "arm_swing#-1": [(0, 0), (.8, 32), (1.5, 58, "out2"), (2.2, 66), (2.7, 58), (3.4, 14), (4.0, 0)],
            "arm_raise#-1": [(0, 0), (.8, 2), (1.5, 46, "out2"), (2.2, 52), (2.7, 48), (3.4, 8), (4.0, 0)],
            "elbow#-1": [(0, 0), (.8, -10), (1.5, 26, "out2"), (2.7, 22), (4.0, 0)],
            "elbow_swing#-1": [(0, 0), (.8, 46), (1.5, 26, "out2"), (2.2, 18), (2.7, 24), (4.0, 0)],
            "grip#-1": [(0, 0), (.8, .8), (1.5, -.15, "out2"), (2.4, .35), (2.8, 0)],
            "head_pitch@0": [(0, 0), (.8, 18), (1.0, 19), (1.4, -27, "out2"), (2.1, -31), (2.7, -25), (3.3, 14), (4.0, 0)],
            "head_roll@0": [(0, 0), (1.4, 0), (1.8, 6), (2.3, -5), (2.8, 3), (3.4, 0)],
            "head_pitch@1": [(0, 0), (1.35, 6), (1.65, -24, "out2"), (2.2, -20), (2.6, 14, "in"), (4.0, 0)],
            "jaw@0": [(0, 0), (1.0, 0), (1.35, 1.1, "out"), (1.8, 1), (2.2, 1.15), (2.7, .85), (3.2, 0)],
            "jaw@1": [(0, 0), (1.4, 0), (1.7, .95, "out"), (2.2, .8), (2.6, 0)],
            "shrug": [(0, 0), (.8, 4), (1.5, -2), (2.7, 1), (4.0, 0)],
            "glow": [(0, 0), (.8, -.35), (1.35, 1.5, "in"), (2.2, 1.0), (2.9, 0), (3.2, -.3), (4.0, 0)],
            "tremble": [(0, 0), (1.3, 0), (1.45, .7, "out"), (2.6, .5), (3.0, 0)],
        }, [(1.32, "roar", "mouth", .9)]),
        "attack": act(3.4, {
            "assist": [(0, 0), (1.35, 0), (1.72, 1, "in2"), (2.3, 1), (3.0, 0)],
            "arm_swing#1": [(0, 0), (.4, -16), (1.15, 142), (1.35, 152, "linear"), (1.72, 82, "in2"), (1.86, 75, "out"), (2.3, 72), (3.4, 0)],
            "arm_raise#1": [(0, 0), (.4, 8), (1.15, 16), (1.72, 3, "in2"), (3.4, 0)],
            "elbow_swing#1": [(0, 0), (1.15, 48), (1.35, 60, "linear"), (1.72, 8, "in2"), (2.3, 14), (3.4, 0)],
            "reach#1": [(0, 0), (1.35, 0), (1.72, 1, "in2"), (2.2, 1), (2.75, 0)],
            "grip#1": [(0, 0), (.6, .9), (1.2, -.2), (2.2, -.2), (3.0, 0)],
            "arm_swing#-1": [(0, 0), (.5, 14), (1.3, 16), (1.76, -12, "in2"), (2.3, -8), (3.4, 0)],
            "arm_raise#-1": [(0, 0), (1.3, 8), (1.72, 26, "in2"), (2.3, 18), (3.4, 0)],
            "elbow_swing#-1": [(0, 0), (1.3, 26), (1.8, 14, "in2"), (3.4, 0)],
            "twist": [(0, 0), (.5, -9), (1.2, -19), (1.35, -21, "linear"), (1.72, 15, "in2"), (1.9, 19, "out"), (2.3, 15), (3.4, 0)],
            "roll": [(0, 0), (1.2, -9), (1.72, 6, "in2"), (2.3, 4), (3.4, 0)],
            "shift_f": [(0, 0), (1.2, -5), (1.72, 7, "in2"), (2.3, 5), (3.4, 0)],
            "lean": [(0, 0), (.4, 7), (1.2, -10), (1.35, -12, "linear"), (1.72, 25, "in2"), (1.88, 21, "out"), (2.4, 24), (3.4, 0)],
            "crouch": [(0, 0), (.4, .4), (1.2, .02), (1.72, .68, "in2"), (1.9, .52, "out"), (2.4, .62), (3.4, 0)],
            "head_pitch@0": [(0, 0), (1.2, -13), (1.72, 7, "in2"), (1.9, -7, "out"), (2.6, 12), (3.4, 0)],
            "head_pitch@1": [(0, 0), (1.5, 4), (1.76, 15, "in2"), (1.95, 6, "out"), (3.4, 0)],
            "jaw@0": [(0, 0), (1.15, .35), (1.65, 1, "in2"), (2.3, .5), (2.9, 0)],
            "glow": [(0, 0), (1.35, .6), (1.72, 1.1, "in2"), (2.3, -.2), (3.4, 0)],
            "tremble": [(0, 0), (.6, .2), (1.3, .5), (1.4, 0), (1.72, 0), (1.76, .8, "out"), (2.1, 0)],
        }, [(1.54, "whoosh", "hand", .8), (1.72, "impact", "hand", 1.0)], effector="hand", aim="ground", arm=1, range=50, assist=(10, 12, 8)),
        "hit": act(1.9, {                                              # zavrávorá, dlaní si zakryje krystal a dlouho se rovná
            "lean": [(0, 0), (.22, -11, "out2"), (.6, 6), (1.0, 11), (1.9, 0)],
            "roll": [(0, 0), (.24, 7, "out2"), (.7, -5), (1.2, 3), (1.9, 0)],
            "twist": [(0, 0), (.22, -13, "out2"), (.7, 6), (1.9, 0)],
            "shift_f": [(0, 0), (.25, -6, "out2"), (.8, -2), (1.9, 0)],
            "shift_l": [(0, 0), (.3, -4), (.8, 4), (1.4, -1), (1.9, 0)],
            "crouch": [(0, 0), (.2, .1), (.65, .6), (1.2, .35), (1.9, 0)],
            "head_pitch@0": [(0, 0), (.18, -17, "out2"), (.55, 15), (1.1, 11), (1.9, 0)],
            "head_pitch@1": [(0, 0), (.24, -24, "out2"), (.6, 14), (.9, 3), (1.9, 0)],
            "head_yaw": [(0, 0), (.2, 14, "out2"), (.6, -5), (1.9, 0)],
            "arm_swing#1": [(0, 0), (.24, -20, "out2"), (.75, 36), (1.25, 36), (1.9, 0)],
            "elbow_swing#1": [(0, 0), (.24, 16), (.75, 62), (1.25, 62), (1.9, 0)],
            "elbow_open#1": [(0, 0), (.24, 0), (.75, -46), (1.25, -46), (1.9, 0)],
            "arm_raise": [(0, 0), (.24, 24, "out2"), (.75, 6), (1.9, 0)],
            "arm_swing#-1": [(0, 0), (.24, -18, "out2"), (.8, 14), (1.9, 0)],
            "jaw@0": [(0, 0), (.1, .8, "out"), (.7, .3), (1.3, 0)], "jaw@1": [(0, 0), (.16, .5, "out"), (.6, 0)],
            "glow": [(0, 0), (.05, .9, "out"), (.18, -.5), (.6, .1), (.8, -.35), (1.4, 0)],
        }, push=.25),
        "fall": act(5.4, {
            "lean": [(0, 0), (.24, -10, "out2"), (.8, 5), (1.45, 12, "in"), (1.62, 8, "out"), (2.4, 10), (3.4, 19), (4.6, 25), (5.4, 25)],
            "roll": [(0, 0), (.24, 6, "out2"), (.9, -6), (1.45, 4, "in"), (2.4, -2), (3.6, 3), (5.4, 4)],
            "twist": [(0, 0), (.24, -11, "out2"), (.9, 7), (1.45, 2), (3.0, 5), (5.4, 6)],
            "shift_l": [(0, 0), (.4, -5), (.95, 5), (1.45, 0)],
            "shift_f": [(0, 0), (.24, -5, "out2"), (1.45, 0), (3.4, 3), (5.4, 4)],
            "kneel": [(0, 0), (.7, 0), (1.45, 1, "in2")],
            "crouch": [(0, 0), (.3, .1), (.8, .5), (1.45, .55, "in"), (2.2, .35), (4.0, .5), (5.4, .5)],
            "arm_swing#1": [(0, 0), (.24, -16, "out2"), (1.45, 22, "in"), (2.5, 38), (3.4, 36), (4.4, 26, "in"), (4.55, 23, "out"), (5.4, 24)],
            "elbow_swing#1": [(0, 0), (.24, 16), (1.45, 24), (2.5, 60), (3.4, 58), (4.4, 6, "in"), (5.4, 8)],
            "elbow_open#1": [(0, 0), (1.45, 0), (2.5, -46), (3.4, -44), (4.4, 0, "in")],
            "arm_swing#-1": [(0, 0), (.24, -14, "out2"), (1.45, 30, "in"), (3.4, 32), (5.4, 34)],
            "elbow_swing#-1": [(0, 0), (1.45, 6), (3.4, 16), (5.4, 18)],
            "arm_raise": [(0, 0), (.24, 22, "out2"), (1.45, 12, "in"), (5.4, 9)],
            "grip": [(0, 0), (.24, .7, "out2"), (1.4, 0), (2.5, .4), (4.4, .2), (5.4, .15)],
            "head_pitch@0": [(0, 0), (.24, -18, "out2"), (1.45, 12, "in"), (1.9, -5), (2.6, 14), (3.1, 6), (4.4, 27), (5.4, 29)],
            "head_yaw@0": [(0, 0), (1.9, 0), (2.5, -12), (3.2, 4), (4.4, 8)],
            "head_pitch@1": [(0, 0), (.24, -14, "out2"), (1.45, 16, "in"), (1.7, 11), (2.6, 22), (5.4, 24)],
            "head_roll": [(0, 0), (.24, 7, "out2"), (1.45, -5), (4.4, -8), (5.4, -9)],
            "jaw@0": [(0, 0), (.12, .8, "out"), (1.0, .4), (1.45, .7, "out"), (2.4, .2), (3.2, .4), (4.4, .15)],
            "shrug": [(0, 0), (1.45, -3, "in"), (2.4, 1), (4.4, -4), (5.4, -4)],
            "glow": [(0, 0), (.08, .9, "out"), (.5, -.2), (1.45, .2), (2.2, -.3), (2.6, .7), (3.0, -.3), (3.4, .45), (3.9, -.4), (4.3, .1), (5.0, -.6)],
            "calm": [(0, 0), (1.6, .4), (3.4, .8), (5.0, 1)],
            "tremble": [(0, 0), (.6, .3), (1.4, .4), (1.48, .8, "out"), (2.0, 0)],
        }, [(1.45, "impact", "body", .9), (4.42, "impact", "hand", .35)], hold=True, stagger=.3),
        "kneel": act(2.4, {
            "kneel": [(0, 0), (.3, 0), (1.6, 1, "in2")], "crouch": [(0, 0), (.6, .4), (1.6, .5, "in"), (2.4, .4)],
            "lean": [(0, 0), (.6, 9), (1.6, 13), (2.4, 15)], "roll": [(0, 0), (.8, -5), (1.6, 2), (2.4, 0)],
            "arm_swing": [(0, 0), (1.6, 26), (2.4, 28)], "elbow_swing": [(0, 0), (2.4, 12)], "arm_raise": [(0, 0), (2.4, 8)],
            "head_pitch@0": [(0, 0), (.8, 6), (2.4, 12)], "head_pitch@1": [(0, 0), (1.7, 14), (2.4, 18)],
            "glow": [(0, 0), (2.4, -.2)], "calm": [(0, 0), (1.6, .7)],
        }, [(1.6, "impact", "body", .6)], hold=True),
        "give": act(3.4, {
            "crouch": [(0, 0), (1.2, .9), (2.2, 1.15), (3.4, 1.15)], "lean": [(0, 0), (1.2, 20), (2.2, 31), (3.4, 32)],
            "twist": [(0, 0), (1.2, -6), (2.2, 13), (3.4, 13)], "shift_f": [(0, 0), (2.2, 5)],
            "arm_swing#1": [(0, 0), (1.0, 40), (2.2, 54), (3.4, 52)], "elbow_swing#1": [(0, 0), (1.0, 52), (2.2, 26), (3.4, 27)],
            "elbow_open#1": [(0, 0), (1.0, -30), (2.2, -10), (3.4, -10)],
            "palm#1": [(0, 0), (.6, 0), (1.9, 165), (3.4, 170)], "wrist#1": [(0, 0), (1.0, 0), (2.2, -8), (3.4, -4)], "grip#1": [(0, 0), (.6, -.1), (2.3, 0), (3.0, .85), (3.4, .85)],
            "arm_swing#-1": [(0, 0), (1.6, 34), (3.4, 36)], "arm_raise#-1": [(0, 0), (1.6, 12), (3.4, 12)],
            "head_pitch@0": [(0, 0), (1.0, 10), (2.2, 6), (2.8, 12), (3.4, 9)], "head_roll@0": [(0, 0), (2.4, 0), (3.0, 9), (3.4, 8)],
            "glow": [(0, 0), (2.4, .2), (3.0, .7), (3.4, .5)], "calm": [(0, 0), (1.0, .7), (3.4, .8)],
        }, hold=True),
    },
    # ---- Dvouhlavý vlk: šelma. Řev = zapře se, hlavy vyhodí vzhůru jedna po druhé. Zásah = zakňučení a otřepání.
    # Pád = podlomí se přední nohy, převalí se na bok, nohy zacukají a dech slábne.
    "two_headed_wolf": {
        "roar": act(2.5, {
            "crouch": [(0, 0), (.41, .55), (.68, .15, "in"), (.82, .28, "out"), (1.7, .22), (2.5, 0)],
            "shift_f": [(0, 0), (.41, -5), (.68, 5, "in2"), (.82, 4, "out"), (1.7, 4), (2.5, 0)],
            "arch": [(0, 0), (.41, 9), (.68, -8, "in"), (.82, -5, "out"), (1.7, -6), (2.5, 0)],
            "lean": [(0, 0), (.41, 5), (.68, -7, "in"), (1.7, -5), (2.5, 0)],
            "head_pitch": [(0, 0), (.41, 16), (.68, -23, "in2"), (.82, -20, "out"), (1.25, -24), (1.7, -18), (2.5, 0)],
            "head_fwd": [(0, 0), (.41, -5), (.68, 9, "in"), (1.7, 7), (2.5, 0)],
            "head_up": [(0, 0), (.41, -4), (.68, 5, "in"), (1.7, 4), (2.5, 0)],
            "jaw": [(0, 0), (.45, .12), (.68, 1, "in"), (1.65, .92), (2.0, 0)],
            "tremble": [(0, 0), (.64, 0), (.72, 1, "out"), (1.6, .8), (1.9, 0)],
            "tail": [(0, 0), (.41, -14), (.7, 30, "in"), (1.7, 22), (2.5, 0)],
            "glow": [(0, 0), (.41, .2), (.68, 1, "in"), (1.7, .8), (2.5, 0)],
        }, [(.68, "roar", "mouth", 1.0)]),
        "hit": act(1.0, {
            "crouch": [(0, 0), (.12, .43, "out2"), (.4, .2), (1.0, 0)], "arch": [(0, 0), (.08, -10, "out"), (.45, 4), (1.0, 0)],
            "shift_f": [(0, 0), (.13, -6, "out2"), (.45, -3), (1.0, 0)], "roll": [(0, 0), (.08, -7, "out"), (.4, 3), (1.0, 0)],
            "head_pitch": [(0, 0), (.07, 18, "out"), (.3, -8), (.6, 5), (1.0, 0)],
            "head_roll": [(0, 0), (.08, 16, "out"), (.22, -12), (.38, 8), (.55, -4), (.8, 0)],
            "jaw": [(0, 0), (.07, .8, "out"), (.4, .2), (1.0, 0)], "tail": [(0, 0), (.1, -40, "out"), (1.0, 0)], "glow": FLASH,
        }),
        "fall": act(3.0, {
            "crouch": [(0, 0), (.1, .35, "out"), (.45, .1), (.9, 1.0, "in"), (1.3, .9)],
            "pitch": [(0, 0), (.1, -6, "out"), (.41, 3), (.9, 11, "in"), (1.5, 0)],
            "shift_l": [(0, 0), (.41, -4), (.9, 2), (1.5, 9, "in"), (1.62, 8, "out")],
            "roll": [(0, 0), (.41, -5), (.95, 10), (1.5, 84, "in"), (1.62, 78, "out"), (1.8, 81)],
            "floor": [(0, 0), (.95, 0), (1.5, 1, "in")],
            "legs_free": [(0, 0), (.9, 0), (1.3, 1)],
            "legs_fold": [(0, 0), (1.3, .1), (1.6, .35, "out"), (2.0, .25)],
            "legs_twitch": [(0, 0), (1.6, 0), (1.7, 1, "out"), (2.3, .3), (2.8, 0)],
            "head_pitch": [(0, 0), (.1, -20, "out"), (.9, 12), (1.5, 22, "in"), (1.65, 14, "out"), (2.0, 18)],
            "droop": [(0, 0), (1.0, 0), (1.55, 1, "in")],
            "jaw": [(0, 0), (.1, .9, "out"), (.9, .5), (1.6, .7, "out"), (2.4, .35)],
            "tail": [(0, 0), (.1, 30, "out"), (1.5, -40, "in"), (2.0, -50)],
            "limp": [(0, 0), (1.0, 0), (1.6, 1)],
            "glow": [(0, 0), (1.2, -.3), (2.6, -.9)],
            "calm": [(0, 0), (1.4, .3), (2.2, .55), (3.0, .8)],
        }, [(.92, "impact", "body", .6), (1.52, "impact", "body", 1.0)], hold=True),
    },
    # ---- Hydra: tři hlavy na hadích krcích. Příchod = hlavy prorazí hladinu, za nimi se vynoří závity. Řev = krky se
    # stáhnou do esa a hlavy vyrazí vzhůru jedna po druhé. Zásah = tělo se zhoupne a krky ucuknou. Pád = krajní hlavy
    # zvadnou a dopadnou jedna po druhé, prostřední se ještě vzepře a padne poslední.
    "hydra": {
        "emerge": _hydra_emerge, "menace": _hydra_menace, "submerge": _hydra_submerge,
        # výpad: krk se stáhne do esa, hlava vyrazí obloukem nad ostatními krky, sklapne na hraně cíle a hned se vrací
        "attack": act(2.5, {
            "coil": [(0, 0), (.3, .3), (.64, .85), (.86, .97, "linear"), (.96, .8, "in"), (1.2, 0, "linear"), (1.62, 0), (2.0, .16), (2.4, 0)],
            "reach": [(0, 0), (.86, 0), (.96, .1, "in"), (1.2, 1, "linear"), (1.27, 1), (1.5, .55, "inout"), (1.95, 0)],
            "lead_jaw": [(0, 0), (.45, .15), (.88, .55), (1.05, 1), (1.17, 1), (1.22, 0, "in"), (1.42, .05), (1.6, .35), (2.5, 0)],
            "jaw@0": [(0, 0), (.9, .1), (1.2, .55, "out"), (1.7, .35), (2.5, 0)], "jaw@2": [(0, 0), (.9, .1), (1.2, .7, "out"), (1.7, .3), (2.5, 0)],
            "fan": [(0, 0), (.62, 15), (1.3, 18), (1.8, 7), (2.5, 0)],
            "head_fwd@0": [(0, 0), (.7, -9), (1.25, -11), (2.5, 0)], "head_fwd@2": [(0, 0), (.7, -9), (1.25, -11), (2.5, 0)],
            "squash": [(0, 0), (.62, .1), (.88, .13, "linear"), (1.2, -.08, "in"), (1.3, .05, "out"), (1.8, 0)],
            "shift_f": [(0, 0), (.62, -7), (.88, -8.5, "linear"), (1.2, 7, "in"), (1.34, 3, "out"), (2.5, 0)],
            "lean": [(0, 0), (.62, -7), (.88, -8, "linear"), (1.2, 9, "in"), (1.36, 2, "out"), (2.5, 0)],
            "head_pitch": [(0, 0), (.62, 6), (1.2, 4, "in"), (1.45, -8, "out"), (2.5, 0)],
            "head_roll": [(0, 0), (1.22, 0), (1.3, 9, "out"), (1.42, -7), (1.56, 4), (1.76, 0)],
            "tail": [(0, 0), (.7, -26), (1.2, 34, "in"), (1.7, -8), (2.5, 0)],
            "glow": [(0, 0), (.8, .7), (1.2, 1, "in"), (2.5, 0)],
        }, [(1.0, "whoosh", "lead", .8), (1.2, "impact", "lead", .9)], effector="lead", range=100, stagger=.5, arc=(6, 0, 15)),
        # příchod v boji: hlavy z tůně jedna po druhé zleva doprava, pak hřbet (film má pomalejší emerge)
        "arrive": act(3.4, {
            "shift_u": [(0, -100), (.35, -60), (1.45, -52), (2.05, 7), (2.4, -2), (2.8, 0)],
            "dive@0": [(0, 1), (.1, .9), (.75, -.05, "inout"), (1.1, 0)], "dive@1": [(0, 1), (.62, 1), (1.3, -.05, "inout"), (1.65, 0)],
            "dive@2": [(0, 1), (1.15, 1), (1.85, -.1, "inout"), (2.3, 0)],
            "coil": [(0, 0), (1.7, 0), (2.1, .4), (2.5, 0)],
            "head_pitch": [(0, -34), (.9, -30), (1.5, -12), (1.95, 10), (2.5, 0)],
            "head_yaw@0": [(0, 0), (1.5, 18), (2.0, -10), (2.6, 0)], "head_yaw@2": [(0, 0), (1.5, -18), (2.0, 10), (2.6, 0)],
            "fan": [(0, -6), (1.0, -4), (1.7, 9), (2.6, 0)],
            "jaw": [(0, 0), (.8, .1), (1.7, .7), (2.3, .5), (2.9, 0)],
            "head_roll": [(0, 0), (1.5, 0), (1.62, 9, "out"), (1.76, -8), (1.92, 5), (2.2, 0)],
            "squash": [(0, -.06), (1.3, -.08), (1.75, .1), (2.2, -.02), (2.7, 0)],
            "tail": [(0, 0), (1.5, 30), (2.1, -14), (2.8, 0)],
            "calm": [(0, 1), (1.4, .8), (2.4, 0)],
        }, [(.3, "impact", "water_at0", .5), (.85, "impact", "water_at1", .6), (1.4, "impact", "water_at2", .7), (2.05, "impact", "body", .8)], stagger=0),
        "roar": act(3.4, {
            **each("coil", [(0, 0), (.35, .35), (.72, .85), (.92, 0, "in2"), (3.4, 0)], 3),
            "head_fwd": [(0, 0), (.72, -5), (.92, 13, "in2"), (1.06, 8, "out"), (1.45, 11), (2.0, 7), (3.0, 0)],
            "head_up": [(0, 0), (.72, -3), (.92, 11, "in2"), (1.06, 8, "out"), (1.45, 10), (2.0, 7), (3.0, 0)],
            "fan": [(0, 0), (.72, 6), (.92, 18, "in2"), (1.06, 15, "out"), (2.0, 14), (3.2, 0)],
            "head_pitch": [(0, 0), (.72, 20), (.92, -27, "in2"), (1.06, -20, "out"), (1.45, -26), (2.0, -19), (3.0, 0)],
            "head_roll": [(0, 0), (.92, 0), (1.15, 6), (1.45, -6), (1.8, 5), (2.2, 0)],
            "jaw": [(0, 0), (.6, .1), (.92, 1.1, "in"), (1.45, 1), (2.0, .95), (2.4, 0)],
            "squash": [(0, 0), (.72, .14), (.92, -.1, "in2"), (1.06, -.04, "out"), (2.0, -.05), (3.0, 0)],
            "lean": [(0, 0), (.72, 5), (.92, -8, "in2"), (2.0, -6), (3.0, 0)],
            "tail": [(0, 0), (.72, -20), (1.15, 28), (1.6, 16), (2.1, 24), (3.0, 0)],
            "tremble": [(0, 0), (.88, 0), (.98, 1, "out"), (2.0, .7), (2.3, 0)],
            "glow": [(0, 0), (.72, .2), (.92, 1, "in"), (2.0, .8), (3.0, 0)],
        }, [(.92, "roar", "lead", 1.0)], stagger=1.0, lag=.9),
        "hit": act(1.3, {
            **each("coil", [(0, 0), (.22, .5, "out2"), (.34, .42), (.75, .1), (1.3, 0)], 3),
            "squash": [(0, 0), (.19, .16, "out2"), (.4, -.05), (.75, .02), (1.3, 0)],
            "shift_f": [(0, 0), (.22, -11, "out2"), (.5, -4), (1.3, 0)],
            "roll": [(0, 0), (.20, 9, "out2"), (.4, -4), (.7, 2), (1.3, 0)], "twist": [(0, 0), (.20, 14, "out2"), (.5, -5), (1.3, 0)],
            "lean": [(0, 0), (.20, -13, "out2"), (.45, 3), (1.3, 0)],
            "fan": [(0, 0), (.22, 12, "out2"), (.6, 3), (1.3, 0)],
            "head_pitch": [(0, 0), (.19, -28, "out2"), (.4, 10), (.8, -3), (1.3, 0)],
            "head_yaw": [(0, 0), (.20, 22, "out2"), (.45, -8), (1.3, 0)],
            "head_roll": [(0, 0), (.16, 18, "out2"), (.28, -13), (.48, 8), (.7, -3), (1.0, 0)],
            "tail": [(0, 0), (.20, -35, "out2"), (.6, 12), (1.3, 0)],
            "jaw": [(0, 0), (.07, .95, "out"), (.5, .4), (1.2, 0)], "glow": FLASH,
        }, stagger=.18),
        "fall": act(4.2, {
            "coil@0": [(0, 0), (.24, .6, "out2"), (.5, .5), (.8, 0)], "coil@2": [(0, 0), (.24, .5, "out2"), (.8, .55), (1.2, 0)],
            "coil@1": [(0, 0), (.24, .7, "out2"), (.9, .3), (1.6, .75), (2.05, 0)],
            "droop@0": [(0, 0), (.42, 0), (1.12, 1, "in2"), (1.24, .91, "out"), (1.42, 1, "in"), (4.2, 1)],
            "droop@2": [(0, 0), (.8, 0), (1.5, 1, "in2"), (1.62, .91, "out"), (1.8, 1, "in"), (4.2, 1)],
            "droop@1": [(0, 0), (1.6, 0), (2.42, 1, "in2"), (2.56, .92, "out"), (2.76, 1, "in"), (4.2, 1)],
            "head_pitch": [(0, 0), (.20, -26, "out2"), (.5, -8), (4.2, 0)],
            "head_pitch@1": [(0, 0), (1.1, 8), (1.6, -26), (2.1, -6), (2.42, 6), (4.2, 4)],
            "head_roll": [(0, 0), (.20, 14, "out2"), (.4, -8), (.9, 0), (1.5, 9), (4.2, 11)],
            "jaw": [(0, 0), (.1, 1, "out"), (.8, .5), (1.6, .8), (2.42, .3), (2.5, .5, "out"), (3.2, .28), (4.2, .25)],
            "squash": [(0, 0), (.20, -.08, "out2"), (1.12, .05), (1.5, .1), (2.42, .26, "in"), (2.58, .17, "out"), (2.9, .21), (4.2, .22)],
            "lean": [(0, 0), (.22, -11, "out2"), (.9, 0), (1.6, -6), (2.42, 7, "in"), (4.2, 6)],
            "tail": [(0, 0), (.20, 34, "out2"), (.8, -20), (1.6, 24), (2.6, -10), (4.2, -14)],
            "limp": [(0, 0), (1.6, 0), (2.8, 1)],
            "glow": [(0, 0), (.08, .8, "out"), (1.0, -.1), (2.4, -.5), (3.6, -.95)],
            "calm": [(0, 0), (1.5, .4), (2.8, .8), (4.2, 1)],
        }, [(1.12, "impact", "mouth", .6), (1.5, "impact", "mouth", .6), (2.42, "impact", "lead", 1.0)], hold=True, stagger=0),
    },
    # ---- Visící stín: prázdný plášť s lebkou. Příchod = snese se schoulený, ruce u hrudi, pak se rozevře. Řev = stáhne
    # se do sebe, vymrští paže do V, otevře kostnaté dlaně a zakloní lebku. Útok = přetržený řetěz přes hlavu jako bič;
    # tělo zůstává vzpřímené a daleko, dosahuje jen řetěz. Pád = trhne to s ním, pěsti se otevřou, plášť se bez opory zhroutí.
    "dangling_shadow": {
        "arrive": act(3.4, {
            "shift_u": [(0, 118), (.5, 100), (1.7, -8), (2.25, 4), (3.1, 0)], "shift_f": [(0, -30), (1.6, 4), (2.4, 0)],
            "twist": [(0, 62), (1.2, 16), (1.9, -7), (2.7, 0)],
            "lean": [(0, 12), (1.4, 10), (1.95, -10), (2.6, 2), (3.3, 0)],
            "arm_swing": [(0, 34), (1.5, 30), (1.95, -16), (2.6, 4), (3.3, 0)], "arm_raise": [(0, -8), (1.5, -6), (1.95, 46), (2.5, 14), (3.3, 0)],
            "elbow_swing": [(0, 52), (1.5, 46), (2.0, 0)], "elbow_open": [(0, -24), (1.5, -20), (1.95, 26), (2.7, 0)],
            "head_pitch": [(0, 34), (1.55, 30), (2.05, -14), (2.8, 0)], "head_roll": [(0, 8), (1.6, 6), (2.3, -4), (3.2, 0)],
            "jaw": [(0, 0), (1.7, 0), (2.05, .55), (2.7, 0)],
            "flare": [(0, .8), (1.2, .6), (1.75, -.3), (2.05, .8), (2.7, .1), (3.3, 0)],
            "glow": [(0, -1), (1.5, -.8), (2.0, 1.2), (3.2, 0)], "scatter": [(0, .8), (1.5, .4), (2.6, 0)],
        }, [(1.55, "whoosh", "body", .6)]),
        "roar": act(3.0, {
            "shift_u": [(0, 0), (.62, -10), (.74, -11, "linear"), (.98, 15, "in2"), (1.14, 11, "out"), (1.5, 13), (2.1, 10), (3.0, 0)],
            "shift_f": [(0, 0), (.7, -5), (.98, 5, "in2"), (2.1, 2), (3.0, 0)],
            "lean": [(0, 0), (.62, 11), (.74, 12, "linear"), (.98, -12, "in2"), (2.1, -11), (3.0, 0)],
            "arm_raise": [(0, 0), (.62, -16), (.74, -18, "linear"), (.98, 98, "in2"), (1.14, 86, "out"), (1.5, 94), (2.1, 86), (2.9, 0)],
            "arm_swing": [(0, 0), (.62, 34), (.74, 36, "linear"), (.98, 22, "in2"), (2.1, 18), (2.9, 0)],
            "elbow": [(0, 0), (.62, 26), (.98, -14, "in2"), (2.1, -8), (2.9, 0)],
            "elbow_open": [(0, 0), (.62, -10), (.98, 44, "in2"), (2.1, 36), (2.9, 0)],
            "elbow_swing": [(0, 0), (.62, 30), (.98, -8, "in2"), (2.1, -4), (2.9, 0)],
            "grip": [(0, 0), (.7, -.05), (1.02, 1, "in2"), (1.6, .9), (2.1, .95), (2.55, 0)],
            "head_pitch": [(0, 0), (.62, 26), (.74, 28, "linear"), (.98, -24, "in2"), (1.14, -17, "out"), (1.5, -22), (2.1, -17), (3.0, 0)],
            "head_fwd": [(0, 0), (.7, -4), (.98, 7, "in2"), (2.1, 5), (3.0, 0)],
            "jaw": [(0, 0), (.6, .1), (.98, 1.15, "in2"), (1.95, 1.05), (2.4, 0)],
            "flare": [(0, 0), (.7, -.5), (.98, 1.5, "in2"), (1.4, 1.1), (1.8, 1.3), (2.2, .9), (3.0, 0)],
            "glow": [(0, 0), (.7, -.6), (.98, 1.6, "in2"), (2.0, 1.1), (3.0, 0)],
            "tremble": [(0, 0), (.96, 0), (1.03, 1, "out"), (1.9, .6), (2.3, 0)],
            "scatter": [(0, 0), (.96, 0), (1.06, 1, "out"), (3.0, 0)],
        }, [(.98, "roar", "mouth", 1.0)]),
        "attack": {"len": 2.7, "effector": "chain", "chain": -1, "arm": 0, "range": 60, "tracks": {
            "whip#-1": [(0, 0), (.28, 0), (.7, 1), (1.34, 1), (1.7, 0, "in")], "lash": [(0, 0), (.94, 0), (1.17, 1, "in")],
            "arm_raise#-1": [(0, 0), (.3, 26), (.78, 108), (.92, 116, "linear"), (1.14, 20, "in2"), (1.28, -4, "out"), (1.7, 0), (2.7, 0)],
            "arm_swing#-1": [(0, 0), (.3, -26), (.78, 34), (.92, 40, "linear"), (1.14, 74, "in2"), (1.28, 58, "out"), (1.7, 40), (2.7, 0)],
            "elbow#-1": [(0, 0), (.78, 46), (.92, 52, "linear"), (1.14, 0, "in2"), (2.7, 0)],
            "elbow_swing#-1": [(0, 0), (.78, 14), (.92, 18, "linear"), (1.14, -62, "in2"), (1.35, -56), (2.2, 0)],
            "arm_raise#1": [(0, 0), (.8, 24), (1.14, 58, "in2"), (1.7, 30), (2.7, 0)],
            "arm_swing#1": [(0, 0), (.8, 46), (1.14, -28, "in2"), (1.7, -12), (2.7, 0)],
            "elbow_open#1": [(0, 0), (.8, 0), (1.14, 40, "in2"), (2.4, 0)],
            "twist": [(0, 0), (.78, 30), (.92, 35, "linear"), (1.14, -20, "in2"), (1.3, -30, "out"), (1.8, -16), (2.7, 0)],
            "shift_u": [(0, 0), (.78, 9), (.92, 11, "linear"), (1.14, -5, "in2"), (1.5, -1, "out"), (2.7, 0)],
            "shift_f": [(0, 0), (.78, -11), (.92, -13, "linear"), (1.14, 14, "in2"), (1.3, 11, "out"), (2.7, 0)],
            "lean": [(0, 0), (.78, -10), (.92, -12, "linear"), (1.14, 12, "in2"), (1.35, 7, "out"), (2.7, 0)],
            "head_pitch": [(0, 0), (.78, -12), (1.14, 10, "in2"), (1.4, 2, "out"), (2.7, 0)],
            "jaw": [(0, 0), (.8, .3), (1.14, 1, "in2"), (1.6, .35), (2.4, 0)],
            "flare": [(0, 0), (.8, .5), (1.14, 1.2, "in2"), (1.5, .3), (2.7, 0)],
            "glow": [(0, 0), (.85, .8), (1.14, 1.4, "in2"), (2.7, 0)], "scatter": [(0, 0), (.85, .4), (1.14, 1, "in2"), (2.7, 0)],
        }, "events": [(1.0, "whoosh", "chain", .9), (1.17, "impact", "chain", .8)]},
        "hit": act(1.3, {
            "lean": [(0, 0), (.20, -12, "out2"), (.45, -5), (.8, 4), (1.3, 0)], "pitch": [(0, 0), (.20, -12, "out2"), (.5, 3), (1.3, 0)],
            "shift_f": [(0, 0), (.22, -16, "out2"), (.5, -7), (1.3, 0)], "shift_u": [(0, 0), (.20, 6, "out2"), (.5, -3), (1.3, 0)],
            "twist": [(0, 0), (.26, -30, "out2"), (.5, 9), (.9, -3), (1.3, 0)], "roll": [(0, 0), (.20, 10, "out2"), (.5, -4), (1.3, 0)],
            "arm_raise": [(0, 0), (.26, 62, "out2"), (.5, 18), (1.1, 0)], "arm_swing": [(0, 0), (.26, 26, "out2"), (.6, -4), (1.2, 0)],
            "elbow_open": [(0, 0), (.26, 34, "out2"), (.6, 0)], "grip": [(0, 0), (.26, .75, "out2"), (.6, 0)],
            "head_pitch": [(0, 0), (.19, -30, "out2"), (.45, 12), (.8, -3), (1.3, 0)], "head_roll": [(0, 0), (.20, 14, "out2"), (.45, -7), (1.0, 0)],
            "jaw": [(0, 0), (.17, 1, "out2"), (.5, .25), (1.0, 0)], "flare": [(0, 0), (.20, 1.3, "out2"), (.7, .1), (1.2, 0)],
            "glow": FLASH,
        }),
        "fall": act(3.8, {
            "shift_u": [(0, 0), (.22, 12, "out2"), (.7, 8), (1.0, 6), (1.6, 0, "in")], "shift_f": [(0, 0), (.22, -12, "out2"), (.9, -7), (3.8, -6)],
            "sink": [(0, 0), (.85, 0), (1.62, 1.62, "in2"), (1.76, 1.46, "out"), (1.98, 1.6, "in"), (2.6, 1.66)],
            "slump": [(0, 0), (1.15, 0), (1.75, .85, "in"), (2.6, 1)],
            "lean": [(0, 0), (.20, -12, "out2"), (.8, -4), (1.62, 9, "in"), (2.2, 12)],
            "pitch": [(0, 0), (.20, -12, "out2"), (.8, -2), (1.62, 12, "in"), (1.76, 9, "out"), (2.3, 20), (3.0, 23)],
            "roll": [(0, 0), (.20, 9, "out2"), (.8, -8), (1.62, 8), (2.4, 13)], "twist": [(0, 0), (.26, -26, "out2"), (.8, 10), (1.7, -4)],
            "arm_raise": [(0, 0), (.26, 88, "out2"), (.8, 66), (1.5, -4, "in"), (1.8, 14, "out"), (2.3, 6)],
            "arm_swing": [(0, 0), (.26, 20, "out2"), (.8, 34), (1.62, 18, "in"), (2.3, 26)],
            "elbow_open": [(0, 0), (.26, 40, "out2"), (.9, 20), (1.8, 12)], "elbow_swing": [(0, 0), (.8, 0), (1.7, 34, "in")],
            "grip": [(0, 0), (.26, 1, "out2"), (.8, .8), (1.6, .55)],
            "head_pitch": [(0, 0), (.19, -30, "out2"), (.9, -8), (1.62, 26, "in"), (1.78, 14, "out"), (2.4, 34), (3.2, 38)],
            "head_roll": [(0, 0), (.2, 14, "out2"), (.9, -10), (1.7, 8), (2.5, 17)],
            "head_up": [(0, 0), (1.2, 0), (1.8, -4, "in"), (2.6, -7)],
            "jaw": [(0, 0), (.17, 1.1, "out2"), (1.0, .7), (1.62, .2), (1.72, .7, "out"), (2.6, .45)],
            "flare": [(0, 0), (.20, 1.5, "out2"), (.8, .3), (1.5, 1.0, "in"), (1.9, .8), (2.8, .9)],
            "limp": [(0, 0), (.7, 0), (1.6, 1)],
            "glow": [(0, 0), (.08, .7, "out"), (.5, -.2), (.7, .3), (1.1, -.5), (1.4, 0), (1.9, -1), (3.4, -2.6)],
            "calm": [(0, 0), (1.0, .4), (2.4, 1)], "drop": [(0, 0), (.8, 0), (1.5, 1, "in")],
        }, [(1.60, "impact", "body", .5), (1.98, "impact", "body", .25)], hold=True),
    },
    # ---- Rytíř dědičnosti: ukázněný šermíř, každý pohyb začíná v nohách a končí pevným postojem. Příchod = klečí s mečem
    # vztyčeným u ramene, zvedne hlavu, vstane a zavře se za štít. Řev = praští hlavicí meče do štítu a rozevře se.
    # Útok = svislá rána, kterou uprostřed zabrzdí, a z ní boční oblouk. Pád = koleno, chce vstát, nejde to, štít klesne
    # a prázdná zbroj svěsí hlavu. Přísaha (oath) = natočí štít znakem k divákovi a zvedne meč.
    "inheritance_knight": {
        "arrive": act(3.8, {
            "kneel": [(0, 1), (1.4, 1), (2.3, 0)],
            "crouch": [(0, .1), (1.4, .3), (1.8, .5), (2.5, -.02), (2.9, .3), (3.8, 0)],
            "lean": [(0, 12), (1.1, 12), (1.7, 19), (2.4, -5), (2.9, 5), (3.8, 0)],
            "head_pitch": [(0, 27), (.8, 27), (1.3, 2), (2.0, -3), (2.5, -7), (3.0, 4), (3.8, 0)],
            "head_yaw": [(0, 0), (2.4, 0), (2.7, 14), (3.3, 0)],
            "arm_swing#1": [(0, 6), (1.4, 6), (2.3, 34), (2.75, -22), (3.1, -12), (3.8, 0)],
            "elbow_swing#1": [(0, 52), (1.4, 52), (2.3, 46), (2.75, 4), (3.8, 0)],
            "wrist#1": [(0, -34), (1.4, -34), (2.3, -20), (2.75, 14), (3.8, 0)],
            "arm_raise#1": [(0, 6), (2.3, 12), (2.75, 30), (3.8, 0)],
            "arm_swing#-1": [(0, 16), (1.5, 16), (2.3, -14), (2.85, 26, "in2"), (3.05, 19, "out"), (3.8, 0)],
            "elbow_swing#-1": [(0, 6), (1.5, 6), (2.85, 14, "in2"), (3.8, 0)],
            "arm_raise#-1": [(0, 6), (1.5, 6), (2.3, 26), (2.85, 2, "in2"), (3.8, 0)],
            "twist": [(0, 0), (1.5, 0), (2.3, -10), (2.85, 9, "in2"), (3.8, 0)],
            "glow": [(0, -1.1), (.7, -1.1), (.95, .8), (1.2, 0), (2.85, .7), (3.8, 0)],
            "calm": [(0, 1), (1.2, .8), (2.6, .1), (3.8, 0)],
        }, [(2.62, "whoosh", "tool", .5), (2.86, "impact", "hand", .3)]),
        "roar": act(3.0, {
            "crouch": [(0, 0), (.45, .3), (.75, .45, "in2"), (1.05, .35), (1.35, -.06, "out2"), (2.2, 0), (3.0, 0)],
            "lean": [(0, 0), (.45, -4), (.75, 9, "in2"), (1.05, 8), (1.38, -13, "out2"), (2.2, -10), (3.0, 0)],
            "twist": [(0, 0), (.45, 14), (.75, -9, "in2"), (1.05, -5), (1.38, 4, "out2"), (3.0, 0)],
            "arm_swing#1": [(0, 0), (.45, 22), (.75, 34, "in2"), (.86, 28, "out"), (1.05, 30), (1.4, 98, "out2"), (1.9, 92), (2.2, 96), (3.0, 0)],
            "arm_raise#1": [(0, 0), (.45, 34), (.75, 2, "in2"), (.86, 10, "out"), (1.05, 8), (1.4, 36, "out2"), (2.2, 34), (3.0, 0)],
            "elbow_open#1": [(0, 0), (.45, -20), (.75, -58, "in2"), (.86, -46, "out"), (1.05, -48), (1.4, 0, "out2"), (3.0, 0)],
            "elbow_swing#1": [(0, 0), (.45, 30), (.75, 26, "in2"), (1.05, 26), (1.4, 6, "out2"), (2.2, 8), (3.0, 0)],
            "wrist#1": [(0, 0), (.45, -20), (.75, -20), (1.4, -72, "out2"), (2.2, -70), (3.0, 0)],
            "arm_swing#-1": [(0, 0), (.45, 24), (1.05, 26), (1.4, -16, "out2"), (2.2, -12), (3.0, 0)],
            "arm_raise#-1": [(0, 0), (.45, 6), (1.05, 6), (1.4, 58, "out2"), (1.9, 52), (2.2, 55), (3.0, 0)],
            "elbow_open#-1": [(0, 0), (.45, -34), (1.05, -34), (1.4, 26, "out2"), (2.2, 22), (3.0, 0)],
            "head_pitch": [(0, 0), (.45, 8), (.75, 14, "in2"), (1.05, 13), (1.38, -22, "out2"), (1.8, -17), (2.2, -20), (3.0, 0)],
            "head_yaw": [(0, 0), (1.3, 0), (1.6, 9), (1.95, -8), (2.3, 0)],
            "jaw": [(0, 0), (1.05, 0), (1.36, 1.15, "out"), (1.8, .95), (2.2, 1.1), (2.6, 0)],
            "shrug": [(0, 0), (.75, 3, "in2"), (1.4, -2), (3.0, 0)],
            "glow": [(0, 0), (.75, .4), (1.36, 1.5, "in"), (2.2, 1), (3.0, 0)],
            "tremble": [(0, 0), (.74, 0), (.78, .5, "out"), (1.0, 0), (1.34, 0), (1.42, .7, "out"), (2.2, .4), (2.5, 0)],
        }, [(.75, "impact", "hand", .4), (1.34, "roar", "head", 1.0)]),
        "attack": act(3.2, {
            "assist": [(0, 0), (1.62, 0), (1.9, 1, "in2"), (2.1, 1), (2.7, 0)],
            "arm_swing#1": [(0, 0), (.3, -14), (.85, 122), (1.0, 128, "linear"), (1.24, 44, "in2"), (1.34, 51, "out"), (1.6, 48), (1.9, 62, "in2"), (2.2, 50), (3.2, 0)],
            "elbow_swing#1": [(0, 0), (.85, 26), (1.0, 34, "linear"), (1.24, 4, "in2"), (1.6, 24), (1.9, -4, "in2"), (3.2, 0)],
            "wrist#1": [(0, 0), (.85, -14), (1.0, -8, "linear"), (1.24, -64, "in2"), (1.34, -54, "out"), (1.6, -44), (1.9, -84, "in2"), (2.2, -78), (3.2, 0)],
            "arm_raise#1": [(0, 0), (.85, 22), (1.24, 2, "in2"), (1.62, 48), (1.9, 6, "in2"), (2.1, -20, "out"), (2.4, -16), (3.2, 0)],
            "reach#1": [(0, 0), (1.66, 0), (1.9, 1, "in2"), (2.12, 0, "out")],
            "elbow_open#1": [(0, 0), (1.34, 0), (1.62, 24), (1.9, -26, "in2"), (2.1, -74, "out"), (2.4, -66), (3.2, 0)],
            "arm_swing#-1": [(0, 0), (.85, 30), (1.24, -8, "in2"), (1.62, 22), (1.95, -20, "in2"), (2.3, -14), (3.2, 0)],
            "arm_raise#-1": [(0, 0), (.85, 4), (1.62, 6), (1.95, 34, "in2"), (2.3, 28), (3.2, 0)],
            "elbow_open#-1": [(0, 0), (.85, -28), (1.62, -20), (1.95, 12, "in2"), (3.2, 0)],
            "twist": [(0, 0), (.85, -8), (1.24, 4, "in2"), (1.34, 1, "out"), (1.62, -34), (1.9, 18, "in2"), (2.1, 36, "out"), (2.4, 30), (3.2, 0)],
            "shift_f": [(0, 0), (.85, -6), (1.24, 3, "in2"), (1.62, 0), (1.9, 9, "in2"), (2.3, 7), (3.2, 0)],
            "lean": [(0, 0), (.3, 6), (.85, -11), (1.0, -13, "linear"), (1.24, 9, "in2"), (1.34, 5, "out"), (1.62, 3), (1.9, 15, "in2"), (2.05, 12, "out"), (3.2, 0)],
            "crouch": [(0, 0), (.3, .35), (.85, -.05), (1.24, .45, "in2"), (1.62, .5), (1.9, .75, "in2"), (2.2, .6), (3.2, 0)],
            "roll": [(0, 0), (1.62, -4), (1.9, 5, "in2"), (3.2, 0)],
            "head_pitch": [(0, 0), (.85, -9), (1.24, 6, "in2"), (1.9, 2), (3.2, 0)],
            "head_yaw": [(0, 0), (1.34, 0), (1.62, 26), (1.9, -8, "in2"), (2.1, -20, "out"), (3.2, 0)],
            "jaw": [(0, 0), (1.6, 0), (1.88, .8, "in2"), (2.4, 0)],
            "glow": [(0, 0), (1.0, .5), (1.3, .2), (1.9, 1.2, "in2"), (3.2, 0)],
            "tremble": [(0, 0), (1.22, 0), (1.26, .8, "out"), (1.5, .2), (1.6, 0)],
        }, [(1.12, "whoosh", "tool", .7), (1.8, "whoosh", "tool", 1.0), (1.9, "impact", "tool", .9)], effector="tool", range=70, advance=8, assist=(12, 8, 8)),
        "hit": act(1.2, {                                              # štít stihne nastavit, rána ho odsune o krok dozadu
            "arm_swing#-1": [(0, 0), (.14, 40, "out2"), (.45, 26), (1.2, 0)],
            "elbow_open#-1": [(0, 0), (.14, -34, "out2"), (.45, -24), (1.2, 0)],
            "elbow_swing#-1": [(0, 0), (.14, 16, "out2"), (1.2, 0)],
            "shift_f": [(0, 0), (.2, -8, "out2"), (.6, -5), (1.2, 0)],
            "lean": [(0, 0), (.18, -12, "out2"), (.5, 8), (.85, 4), (1.2, 0)],
            "twist": [(0, 0), (.18, 17, "out2"), (.5, 9), (1.2, 0)],
            "crouch": [(0, 0), (.16, .15), (.42, .62), (.8, .3), (1.2, 0)],
            "head_pitch": [(0, 0), (.15, -15, "out2"), (.45, 12), (1.2, 0)],
            "head_yaw": [(0, 0), (.18, -16, "out2"), (.55, -5), (1.2, 0)],
            "arm_raise#1": [(0, 0), (.2, 28, "out2"), (.6, 14), (1.2, 0)],
            "arm_swing#1": [(0, 0), (.2, -24, "out2"), (.6, -10), (1.2, 0)],
            "wrist#1": [(0, 0), (.2, 14), (.6, -6), (1.2, 0)],
            "glow": FLASH,
        }, push=.35),
        "fall": act(5.0, {
            "lean": [(0, 0), (.2, -14, "out2"), (.6, 2), (1.05, 15, "in"), (1.2, 10, "out"), (1.7, 13), (2.35, 3), (2.75, 20, "in2"), (2.9, 15, "out"), (3.6, 21), (5.0, 23)],
            "roll": [(0, 0), (.2, 7, "out2"), (.7, -6), (1.05, 5, "in"), (1.7, 2), (2.35, -5), (2.75, 6, "in2"), (3.6, 5), (5.0, 6)],
            "twist": [(0, 0), (.2, 16, "out2"), (.7, -8), (1.05, 4), (2.35, -7), (2.75, 5, "in2"), (5.0, 6)],
            "shift_f": [(0, 0), (.2, -8, "out2"), (1.05, 0), (5.0, 2)],
            "shift_l": [(0, 0), (.45, -5), (.8, 4), (1.05, 0)],
            "kneel": [(0, 0), (.55, 0), (1.05, 1, "in2")],
            "crouch": [(0, 0), (.3, .1), (.7, .45), (1.05, .5, "in"), (1.6, .35), (2.35, -.25), (2.75, .5, "in2"), (2.9, .38, "out"), (5.0, .45)],
            "arm_swing#1": [(0, 0), (.2, -26, "out2"), (1.05, 24, "in"), (1.6, 22), (2.35, 36), (2.75, 16, "in2"), (3.6, 8), (5.0, 6)],
            "arm_raise#1": [(0, 0), (.2, 40, "out2"), (1.05, 26, "in"), (2.35, 24), (2.75, 34, "in2"), (5.0, 32)],
            "elbow_swing#1": [(0, 0), (.2, 10), (1.05, -8), (2.35, 8), (2.75, -22, "in2"), (5.0, -26)],
            "wrist#1": [(0, 0), (.2, 10), (1.05, -34, "in"), (2.35, -40), (2.75, -50, "in2"), (5.0, -54)],
            "arm_swing#-1": [(0, 0), (.2, -10, "out2"), (1.05, 22, "in"), (2.35, 34), (2.75, 14, "in2"), (3.6, 6), (5.0, 4)],
            "arm_raise#-1": [(0, 0), (.2, 10, "out2"), (1.05, 20, "in"), (2.35, 14), (2.75, 26, "in2"), (5.0, 26)],
            "elbow_open#-1": [(0, 0), (.2, 16), (1.05, 6), (2.75, 24, "in2"), (5.0, 26)],
            "head_pitch": [(0, 0), (.2, -20, "out2"), (1.05, 17, "in"), (1.5, 9), (2.35, -14), (2.75, 14, "in2"), (3.3, 16), (3.8, 33, "in"), (3.95, 28, "out"), (5.0, 31)],
            "head_roll": [(0, 0), (.2, 8, "out2"), (1.05, -6), (2.35, 5), (3.8, -9, "in"), (5.0, -11)],
            "shrug": [(0, 0), (1.05, -2), (2.35, 3), (2.75, -3, "in2"), (3.8, -5, "in"), (5.0, -5)],
            "jaw": [(0, 0), (.12, .7, "out"), (.8, .2), (1.6, 0), (2.35, .6), (2.8, .3), (3.8, .5, "in"), (5.0, .5)],
            "glow": [(0, 0), (.08, .8, "out"), (.5, -.2), (1.05, -.3), (2.3, .7), (2.8, -.3), (3.2, .1), (3.75, -1.0), (5.0, -1.1)],
            "tremble": [(0, 0), (1.04, 0), (1.09, .5, "out"), (1.4, 0), (1.8, .3), (2.35, .7), (2.7, 0), (2.76, .5, "out"), (3.1, 0)],
            "calm": [(0, 0), (1.2, .4), (3.8, 1)],
        }, [(1.06, "impact", "body", .8), (2.76, "impact", "body", .6), (3.8, "impact", "head", .2)], hold=True),
        "oath": act(3.2, {
            "crouch": [(0, 0), (.5, .25), (1.2, 0), (3.2, 0)], "lean": [(0, 0), (.5, 5), (1.2, -4), (3.2, -3)],
            "twist": [(0, 0), (.5, -8), (1.3, 16), (3.2, 15)],
            "arm_swing#-1": [(0, 0), (.5, 8), (1.3, 38), (3.2, 36)], "elbow_open#-1": [(0, 0), (1.3, -30), (3.2, -30)], "elbow_swing#-1": [(0, 0), (1.3, 10), (3.2, 10)],
            "arm_swing#1": [(0, 0), (.8, 10), (1.9, 34), (3.2, 34)], "elbow_swing#1": [(0, 0), (.8, 20), (1.9, 66), (3.2, 66)], "elbow_open#1": [(0, 0), (1.9, -26), (3.2, -26)],
            "wrist#1": [(0, 0), (1.9, -74), (3.2, -74)], "head_pitch": [(0, 0), (1.2, -5), (2.1, 8), (2.6, 9), (3.2, -3)],
            "glow": [(0, 0), (2.0, .3), (2.7, .9), (3.2, .5)], "calm": [(0, 0), (1.0, .6), (3.2, .5)],
        }, hold=True),
    },
    # ---- Generický Mág: stařec s holí. Příchod = vystoupí zpředu z přítmí a předvede čtvrtobrat holí (tool_roll, hůl jde
    # do vodorovna a zpět, nikdy kolem své osy). Řev = hůl nad hlavu, dlaň do nebe, krystaly se rozletí. Útok = nápřah
    # a kouzlo špičkou hole na cíl. Pád = podlomí se, pustí hůl, krystaly spadnou, klobouk mu sjede přes oči.
    "generic_mage": {
        "arrive": act(4.2, {
            "shift_f": [(0, -78), (1.5, 5), (2.0, 0)], "shift_u": [(0, 3), (.5, 5), (1.0, 2), (1.6, -3), (2.0, 0), (3.52, 3), (3.72, -1.6, "in2"), (3.9, .6, "out"), (4.2, 0)],
            "lean": [(0, 11), (1.1, 9), (1.75, -6), (2.3, -2), (2.9, 4), (3.5, -4), (3.74, 5, "in2"), (4.2, 0)],
            "twist": [(0, 24), (1.2, 10), (1.9, 0), (2.5, -14), (3.1, -10), (3.7, 4), (4.2, 0)],
            "arm_swing#1": [(0, 6), (1.7, 0), (2.2, 58), (3.1, 58), (3.5, 24), (3.72, -4, "in2"), (4.2, 0)],
            "elbow_swing#1": [(0, 0), (1.7, 0), (2.2, -46), (3.1, -46), (3.7, 0)], "arm_raise#1": [(0, 0), (1.7, 0), (2.2, 16), (3.1, 16), (3.6, 0)],
            "tool_roll": [(0, 0), (2.1, 0), (2.2, -7), (2.52, 94, "inout"), (2.66, 90), (3.0, 90), (3.42, 0, "inout"), (4.2, 0)],
            "arm_raise#-1": [(0, 8), (1.6, 4), (2.4, 34), (3.0, 40), (3.7, 6), (4.2, 0)], "arm_swing#-1": [(0, 14), (1.6, 0), (2.4, 24), (3.0, 20), (3.8, 0)],
            "elbow_open#-1": [(0, 0), (1.8, 0), (2.5, 40), (3.0, 44), (3.8, 0)], "grip#-1": [(0, 0), (1.8, 0), (2.5, .42), (3.0, .42), (3.8, 0)],
            "head_pitch": [(0, 18), (1.3, 14), (2.0, -8), (2.6, 2), (3.4, -4), (3.76, 7, "in2"), (4.2, 0)], "head_roll": [(0, 0), (2.0, 0), (2.7, 7), (3.4, 3), (4.0, 0)],
            "flare": [(0, -.2), (1.6, .5), (2.2, 0), (3.8, .15), (4.2, 0)], "glow": [(0, -.6), (1.6, .2), (2.5, 1.2), (3.3, .4), (3.74, 1.4, "in2"), (4.2, 0)],
            "scatter": [(0, -.4), (1.6, -.1), (2.6, .5), (3.5, .1), (3.8, .5, "out"), (4.2, 0)],
        }, [(2.3, "whoosh", "tool", .5), (3.22, "whoosh", "tool", .4), (3.72, "impact", "body", .35)]),
        "roar": act(3.2, {
            "shift_u": [(0, 0), (.62, -9), (.76, -10, "linear"), (1.0, 11, "in2"), (1.16, 7, "out"), (1.6, 9), (2.3, 6), (3.2, 0)],
            "shift_f": [(0, 0), (.7, -4), (1.0, 5, "in2"), (2.3, 2), (3.2, 0)],
            "lean": [(0, 0), (.62, 14), (.76, 15, "linear"), (1.0, -11, "in2"), (1.16, -7, "out"), (1.6, -10), (2.3, -7), (3.2, 0)],
            "twist": [(0, 0), (.7, 12), (1.0, -8, "in2"), (2.3, -5), (3.2, 0)],
            "arm_swing#1": [(0, 0), (.62, -16), (.76, -18, "linear"), (1.0, 96, "in2"), (1.14, 84, "out"), (1.6, 90), (2.3, 84), (3.1, 0)],
            "arm_raise#1": [(0, 0), (.7, 4), (1.0, 48, "in2"), (2.3, 44), (3.1, 0)],
            "elbow_swing#1": [(0, 0), (.62, 20), (1.0, 14, "in2"), (2.3, 12), (3.1, 0)],
            "tool#1": [(0, 0), (.7, 10), (1.0, -8, "in2"), (2.3, -6), (3.1, 0)], "tool_roll": [(0, 0), (.7, -4), (1.0, 26, "in2"), (1.2, 20, "out"), (2.3, 22), (3.1, 0)],
            "arm_raise#-1": [(0, 0), (.62, -10), (.76, -12, "linear"), (1.0, 84, "in2"), (1.14, 72, "out"), (1.6, 80), (2.3, 72), (3.1, 0)],
            "arm_swing#-1": [(0, 0), (.62, 28), (1.0, 16, "in2"), (2.3, 14), (3.1, 0)],
            "elbow_open#-1": [(0, 0), (.62, -12), (1.0, 40, "in2"), (2.3, 34), (3.1, 0)],
            "grip#-1": [(0, 0), (.62, -.55), (.76, -.6, "linear"), (1.04, .5, "in2"), (2.3, .42), (2.9, 0)],
            "head_pitch": [(0, 0), (.62, 22), (.76, 24, "linear"), (1.0, -17, "in2"), (1.16, -10, "out"), (1.6, -15), (2.3, -10), (3.2, 0)],
            "jaw": [(0, 0), (.7, .05), (.98, 1.1, "in2"), (1.6, .8), (2.1, .95), (2.6, 0)],
            "flare": [(0, 0), (.7, -.35), (1.0, 1.1, "in2"), (1.5, .7), (2.0, .85), (2.6, .2), (3.2, 0)],
            "scatter": [(0, 0), (.7, -.5), (1.0, 1, "in2"), (1.6, .9), (2.3, .6), (3.2, 0)],
            "glow": [(0, 0), (.7, -.4), (1.0, 1.8, "in2"), (1.2, 1.1), (1.45, 1.6), (1.8, 1.1), (2.2, 1.3), (3.2, 0)],
            "tremble": [(0, 0), (.96, 0), (1.04, .8, "out"), (2.1, .4), (2.5, 0)],
        }, [(1.0, "roar", "tool", 1.0)]),
        "attack": {"len": 2.8, "effector": "target", "range": 118, "tracks": {
            "arm_swing#1": [(0, 0), (.3, -8), (.86, 66), (1.0, 72, "linear"), (1.27, 74, "in2"), (1.42, 62, "out"), (1.8, 60), (2.7, 0)],
            "arm_raise#1": [(0, 0), (.86, 34), (1.0, 38, "linear"), (1.27, -6, "in2"), (1.8, -4), (2.7, 0)],
            "elbow_swing#1": [(0, 0), (.86, 44), (1.0, 50, "linear"), (1.27, -66, "in2"), (1.42, -52, "out"), (1.8, -52), (2.6, 0)],
            "tool#1": [(0, 0), (.86, -34), (1.0, -40, "linear"), (1.27, 0, "in2"), (2.7, 0)],
            "aim": [(0, 0), (1.0, 0), (1.27, 1, "in2"), (1.8, 1), (2.5, 0)],
            "arm_raise#-1": [(0, 0), (.86, 18), (1.0, 20), (1.27, 46, "in2"), (1.8, 34), (2.7, 0)],
            "arm_swing#-1": [(0, 0), (.86, 62), (1.0, 66, "linear"), (1.27, -20, "in2"), (1.8, -12), (2.7, 0)],
            "elbow_open#-1": [(0, 0), (1.0, 0), (1.27, 34, "in2"), (1.8, 26), (2.6, 0)], "grip#-1": [(0, 0), (.86, .45), (1.27, -.4, "in2"), (1.8, -.3), (2.6, 0)],
            "twist": [(0, 0), (.86, 24), (1.0, 28, "linear"), (1.27, -16, "in2"), (1.44, -22, "out"), (1.8, -16), (2.8, 0)],
            "lean": [(0, 0), (.86, -11), (1.0, -13, "linear"), (1.27, 13, "in2"), (1.44, 6, "out"), (1.8, 8), (2.8, 0)],
            "shift_f": [(0, 0), (.86, -8), (1.0, -10, "linear"), (1.27, 10, "in2"), (1.42, 3, "out"), (1.8, 4), (2.8, 0)],
            "shift_u": [(0, 0), (.86, 5), (1.27, -3, "in2"), (1.6, 0), (2.8, 0)],
            "head_pitch": [(0, 0), (.86, -8), (1.27, 8, "in2"), (1.5, 2, "out"), (2.8, 0)], "jaw": [(0, 0), (.95, .1), (1.27, .8, "in2"), (1.7, 0)],
            "flare": [(0, 0), (.9, .2), (1.27, 1, "in2"), (1.6, .3), (2.8, 0)],
            "scatter": [(0, 0), (.9, -.45), (1.27, .9, "in2"), (1.8, .4), (2.8, 0)],
            "glow": [(0, 0), (.9, 1), (1.27, 2, "in2"), (1.5, .6), (2.8, 0)],
        }, "events": [(1.14, "whoosh", "tool", .8), (1.3, "impact", "target", .8)]},
        "hit": act(1.4, {
            "lean": [(0, 0), (.20, -12, "out2"), (.45, -4), (.8, 4), (1.4, 0)], "pitch": [(0, 0), (.20, -9, "out2"), (.5, 2), (1.4, 0)],
            "shift_f": [(0, 0), (.22, -15, "out2"), (.5, -7), (1.4, 0)], "shift_u": [(0, 0), (.20, 4, "out2"), (.5, -3), (1.4, 0)],
            "twist": [(0, 0), (.24, -24, "out2"), (.6, 8), (1.0, -3), (1.4, 0)], "roll": [(0, 0), (.20, 8, "out2"), (.5, -3), (1.4, 0)],
            "arm_raise#1": [(0, 0), (.24, 30, "out2"), (.6, 6), (1.2, 0)], "arm_swing#1": [(0, 0), (.24, 18, "out2"), (.7, 0)],
            "tool_roll": [(0, 0), (.24, 26, "out2"), (.55, -8), (.9, 3), (1.3, 0)],
            "arm_raise#-1": [(0, 0), (.24, 62, "out2"), (.6, 16), (1.2, 0)], "elbow_open#-1": [(0, 0), (.24, 44, "out2"), (.7, 0)],
            "grip#-1": [(0, 0), (.2, .5, "out2"), (.8, 0)],
            "head_pitch": [(0, 0), (.19, -22, "out2"), (.45, 10), (.8, -3), (1.4, 0)], "head_roll": [(0, 0), (.20, 14, "out2"), (.45, -7), (1.0, 0)],
            "jaw": [(0, 0), (.17, 1, "out2"), (.5, .2), (.9, 0)], "flare": [(0, 0), (.20, .9, "out2"), (.7, .1), (1.2, 0)],
            "scatter": [(0, 0), (.18, 1, "out2"), (.7, .3), (1.4, 0)], "glow": FLASH,
        }),
        "fall": act(4.2, {
            "shift_u": [(0, 0), (.22, 5, "out2"), (.7, 2), (1.5, 0, "in")], "shift_f": [(0, 0), (.22, -13, "out2"), (.9, -9), (4.2, -8)],
            "sink": [(0, 0), (.7, 0), (.95, .12), (1.62, 1.0, "in2"), (1.76, .9, "out"), (1.98, .99, "in"), (4.2, 1.02)],
            "slump": [(0, 0), (.9, 0), (1.66, .92, "in"), (1.8, .82, "out"), (2.3, 1)],
            "lean": [(0, 0), (.20, -12, "out2"), (.8, 6), (1.2, -3), (1.66, 8, "in"), (2.4, 12)],
            "pitch": [(0, 0), (.20, -9, "out2"), (.8, 3), (1.62, 4), (2.1, 14), (2.9, 21), (4.2, 22)],
            "roll": [(0, 0), (.20, 8, "out2"), (.8, -7), (1.4, 5), (2.4, -5)], "twist": [(0, 0), (.24, -22, "out2"), (.8, 9), (1.7, -5)],
            "arm_raise#1": [(0, 0), (.24, 42, "out2"), (.8, 22), (1.6, -2, "in"), (2.3, 4)], "arm_swing#1": [(0, 0), (.24, 16, "out2"), (.8, 26), (1.62, 4, "in"), (2.4, 18)],
            "arm_raise#-1": [(0, 0), (.24, 70, "out2"), (.8, 44), (1.6, -4, "in"), (2.3, 4)], "arm_swing#-1": [(0, 0), (.24, 10, "out2"), (.8, 24), (1.62, 6, "in"), (2.4, 20)],
            "elbow_open#-1": [(0, 0), (.24, 46, "out2"), (.9, 24), (1.8, 0)],
            "grip#-1": [(0, 0), (.2, .5, "out2"), (1.2, .2), (2.0, -.1)], "grip#1": [(0, 0), (.3, 0), (.5, .9, "out"), (1.5, .6), (2.4, .5)],
            "tool_drop#1": [(0, 0), (.38, 0), (1.42, 1, "in"), (1.53, .93, "out"), (1.68, 1, "in")],
            "head_pitch": [(0, 0), (.19, -22, "out2"), (.9, 4), (1.2, -6), (1.66, 22, "in"), (1.82, 10, "out"), (2.5, 30), (3.3, 34)],
            "head_roll": [(0, 0), (.2, 14, "out2"), (.9, -8), (1.7, 5), (2.6, 13)],
            "jaw": [(0, 0), (.17, 1, "out2"), (.8, .4), (1.7, .5), (2.6, .15)],
            "flare": [(0, 0), (.20, .9, "out2"), (.8, .1), (1.5, .7, "in"), (2.0, .45), (3.0, .5)],
            "drop": [(0, 0), (.45, 0), (1.7, 1, "linear")], "scatter": [(0, 0), (.18, 1, "out2"), (.7, .5), (1.6, .2)],
            "limp": [(0, 0), (.8, 0), (1.7, 1)],
            "glow": [(0, 0), (.08, .7, "out"), (.4, -.4), (.6, .3), (.95, -.6), (1.25, 0), (1.8, -1), (3.4, -2.4)], "calm": [(0, 0), (1.1, .4), (2.6, 1)],
        }, [(1.43, "impact", "body", .35), (1.62, "impact", "body", .7), (1.98, "impact", "body", .3)], hold=True),
    },
    # ---- Archivář: vznáší se mezi knihami. Příchod = snese se s rozevlátým pláštěm. Řev = rozpřáhne paže, svitek zůstane
    # viset ve vzduchu, knihy se roztočí. Útok = kniha mu přiletí nad ruku a mrští jí. Zásah = zatočí to s ním, svitek
    # nadskočí. Pád = knihy popadají jedna po druhé, svitek mu vypadne, plášť splaskne.
    "archivist": {
        "arrive": act(3.4, {
            "shift_u": [(0, 150), (.5, 122), (1.75, -6), (2.3, 3), (3.0, 0)],
            "shift_f": [(0, -26), (1.6, 3), (2.3, 0)],
            "twist": [(0, -70), (1.2, -16), (1.9, 6), (2.6, 0)],
            "lean": [(0, 12), (1.1, 9), (1.75, -8), (2.4, 2), (3.0, 0)],
            "arm_raise": [(0, 34), (1.2, 40), (1.9, 6), (2.6, 0)],
            "elbow": [(0, 10), (1.4, 14), (2.4, 0)], "held_free": [(0, 1), (1.6, 1), (2.4, 0)],
            "held_up": [(0, 5), (1.3, 6), (2.1, -2), (2.7, 0)],
            "head_pitch": [(0, 20), (1.4, 16), (2.0, -8), (2.8, 0)],
            "flare": [(0, .9), (1.3, .8), (1.9, -.3), (2.5, .1), (3.1, 0)],
            "glow": [(0, -.2), (1.6, .2), (2.0, 1), (3.0, 0)],
            "scatter": [(0, .8), (1.4, .6), (2.2, -.1), (3.0, 0)],
        }, [(1.5, "whoosh", "body", .6)]),
        "roar": act(3.2, {
            "shift_u": [(0, 0), (.72, -7), (.94, 13, "in2"), (1.1, 9, "out"), (1.5, 12), (2.1, 9), (3.2, 0)],
            "shift_f": [(0, 0), (.72, -4), (.94, 6, "in2"), (2.1, 3), (3.2, 0)],
            "lean": [(0, 0), (.72, 15), (.94, -11, "in2"), (1.1, -8, "out"), (1.5, -11), (2.1, -8), (3.2, 0)],
            "held_free": [(0, 0), (.7, .7), (.9, 1), (2.2, 1), (2.9, 0)],
            "held_up": [(0, 0), (.72, -3), (.94, 5, "in2"), (1.5, 8), (2.1, 5), (2.9, 0)],
            "held_fwd": [(0, 0), (.72, -2), (.94, 9, "in2"), (1.5, 11), (2.1, 8), (2.9, 0)],
            "arm_raise": [(0, 0), (.72, -8), (.94, 74, "in2"), (1.08, 62, "out"), (1.5, 70), (2.1, 60), (2.9, 0)],
            "arm_swing": [(0, 0), (.72, 14), (.94, 6, "in2"), (1.5, 12), (2.1, 8), (2.9, 0)],
            "elbow": [(0, 0), (.72, 20), (.94, -14, "in2"), (2.1, -8), (2.9, 0)],
            "elbow_open": [(0, 0), (.72, -10), (.94, 88, "in2"), (1.5, 80), (2.1, 74), (2.9, 0)],
            "head_pitch": [(0, 0), (.72, 24), (.94, -20, "in2"), (1.1, -14, "out"), (1.5, -19), (2.1, -14), (3.2, 0)],
            "flare": [(0, 0), (.72, -.35), (.94, 1.2, "in2"), (1.5, .9), (2.1, .8), (3.2, 0)],
            "scatter": [(0, 0), (.72, -.45), (.94, .8, "in2"), (1.5, .95), (2.1, .6), (3.2, 0)],
            "glow": [(0, 0), (.72, -.4), (.94, 1.7, "in2"), (2.1, 1.2), (3.2, 0)],
            "tremble": [(0, 0), (.9, 0), (1.0, .7, "out"), (2.0, .4), (2.3, 0)],
        }, [(.94, "roar", "head", 1.0)]),
        "attack": {"len": 2.7, "effector": "book", "throw": 1, "range": 150, "tracks": {
            "grab": [(0, 0), (.2, 0), (.72, 1), (1.5, 1), (1.62, 0)],
            "held_free": [(0, 0), (.3, 1), (1.9, 1), (2.5, 0)], "held_up": [(0, 0), (.6, -4), (1.9, -3), (2.5, 0)],
            "arm_raise#1": [(0, 0), (.72, 58), (.94, 66, "linear"), (1.16, 22, "in2"), (1.3, 6, "out"), (1.8, 8), (2.5, 0)],
            "arm_swing#1": [(0, 0), (.3, 14), (.72, 74), (.94, 84, "linear"), (1.16, 50, "in2"), (1.3, 30, "out"), (1.8, 24), (2.5, 0)],
            "elbow_swing#1": [(0, 0), (.72, 34), (.94, 44, "linear"), (1.16, -8, "in2"), (1.8, 0), (2.5, 0)],
            "twist": [(0, 0), (.72, -20), (.94, -24, "linear"), (1.16, 16, "in2"), (1.32, 22, "out"), (1.8, 18), (2.7, 0)],
            "lean": [(0, 0), (.72, -10), (.94, -13, "linear"), (1.16, 15, "in2"), (1.3, 12, "out"), (2.7, 0)],
            "shift_f": [(0, 0), (.72, -7), (.94, -9, "linear"), (1.16, 10, "in2"), (1.32, 7, "out"), (2.7, 0)],
            "shift_u": [(0, 0), (.72, 7), (.94, 9, "linear"), (1.16, -4, "in2"), (1.5, -1, "out"), (2.7, 0)],
            "head_pitch": [(0, 0), (.72, -10), (1.16, 10, "in2"), (2.7, 0)],
            "throw": [(0, 0), (1.13, 0), (1.46, 1, "linear"), (1.52, 1), (1.7, .84, "out"), (2.6, 0)],
            "flare": [(0, 0), (.72, .5), (1.16, 1, "in2"), (1.4, .5, "out"), (2.7, 0)],
            "scatter": [(0, 0), (.72, .5), (1.16, 1, "in2"), (2.7, 0)],
            "glow": [(0, 0), (.94, .9), (1.16, 1.6, "in2"), (2.7, 0)],
        }, "events": [(1.13, "whoosh", "hand", .8), (1.46, "impact", "book", .8)]},
        "hit": act(1.3, {
            "lean": [(0, 0), (.20, -19, "out2"), (.4, -8), (.8, 4), (1.3, 0)], "shift_f": [(0, 0), (.22, -14, "out2"), (.5, -5), (1.3, 0)],
            "twist": [(0, 0), (.22, 34, "out2"), (.5, -9), (.9, 3), (1.3, 0)], "roll": [(0, 0), (.20, 8, "out2"), (.5, -3), (1.3, 0)],
            "arm_raise": [(0, 0), (.20, 46, "out2"), (.5, 14), (1.1, 0)], "elbow_open": [(0, 0), (.20, 60, "out2"), (.5, 20), (1.1, 0)], "held_free": [(0, 0), (.18, 1, "out2"), (.6, 1), (1.1, 0)],
            "held_up": [(0, 0), (.24, 11, "out2"), (.45, -4, "in"), (.7, 2), (1.1, 0)],
            "head_pitch": [(0, 0), (.19, -26, "out2"), (.4, 11), (.8, -3), (1.3, 0)], "head_roll": [(0, 0), (.20, 13, "out2"), (.4, -6), (1.0, 0)],
            "scatter": [(0, 0), (.20, 1.0, "out2"), (.6, .5), (1.3, 0)], "flare": [(0, 0), (.20, .9, "out2"), (.8, 0)], "glow": FLASH,
        }),
        "fall": act(4.0, {
            "shift_u": [(0, 0), (.24, 7, "out2"), (.6, 4), (1.4, 0)], "shift_f": [(0, 0), (.24, -7, "out2"), (.8, -4), (4.0, -3)],
            "drop": [(0, 0), (.3, 0), (1.6, 1, "linear")],
            "held_free": [(0, 0), (.20, 1, "out2"), (.9, 1)], "held_up": [(0, 0), (.26, 8, "out2"), (.8, 2)], "held_fwd": [(0, 0), (.8, 6)],
            "held_drop": [(0, 0), (.85, 0), (1.55, 1, "in"), (1.68, .93, "out"), (1.85, 1)],
            "sink": [(0, 0), (1.05, 0), (2.1, 1, "in2"), (2.24, .94, "out"), (2.55, .98), (4.0, 1)],
            "slump": [(0, 0), (1.5, 0), (2.25, 1, "in"), (2.5, .9), (3.4, 1)],
            "lean": [(0, 0), (.22, -17, "out2"), (.8, -4), (2.1, 14, "in"), (2.6, 22), (4.0, 24)],
            "roll": [(0, 0), (.22, 7, "out2"), (.8, -6), (2.1, 7), (4.0, 9)], "twist": [(0, 0), (.22, 18, "out2"), (.8, -8), (2.1, 6)],
            "head_pitch": [(0, 0), (.20, -26, "out2"), (1.0, 4), (2.1, 30, "in"), (2.25, 24, "out"), (2.7, 32), (4.0, 34)],
            "arm_raise": [(0, 0), (.22, 62, "out2"), (.9, 34), (1.8, 0), (2.4, -4)],
            "elbow_open": [(0, 0), (.22, 70, "out2"), (.9, 40), (2.0, 10)], "arm_swing": [(0, 0), (.9, 20), (2.1, -24), (4.0, -26)],
            "flare": [(0, 0), (.22, .8, "out2"), (1.0, .1), (1.9, .6), (2.4, .35)],
            "limp": [(0, 0), (1.0, 0), (2.1, 1)],
            "glow": [(0, 0), (.08, .8, "out"), (1.0, -.1), (2.1, -.5), (3.4, -.95)], "calm": [(0, 0), (1.4, .4), (2.8, 1)],
        }, [(1.1, "impact", "body", .3), (1.56, "impact", "body", .4), (2.12, "impact", "body", .7)], hold=True),
    },
    # ---- Undefined Behavior: hmyz, chyba v programu. Příchod = přiletí s bzukotem a tvrdě dosedne. Řev = vzepne se, přední
    # nohy zdvihne jako kosy, roztáhne křídla. Útok = skok a sek předníma, kusadla sklapnou před hrdinou. Zásah = škubne
    # to s ním a zabliká. Pád = převalí se na bok, křídla se složí, nohy se zkroutí k tělu a ještě chvíli cukají.
    "undefined_behavior": {
        "arrive": act(3.4, {
            "air_all": [(0, 1), (1.7, 0, "hold")], "air_pose": [(0, -1), (1.0, -.5, "linear"), (1.5, .3, "linear"), (1.7, 1, "linear")],
            "shift_u": [(0, 118), (.5, 88), (1.0, 62), (1.3, 58), (1.7, 0, "in2"), (3.4, 0)],
            "shift_f": [(0, -120), (.9, -34), (1.3, -14), (1.7, 0, "in"), (1.85, 5, "out"), (2.4, 0)],
            "shift_l": [(0, -30), (.5, 14), (.95, -9), (1.3, 3), (1.7, 0)], "roll": [(0, 14), (.5, -13), (.95, 8), (1.4, 0)],
            "pitch": [(0, -20), (.8, -12), (1.3, -17), (1.7, 8, "in"), (1.86, -3, "out"), (2.4, 0)],
            "crouch": [(0, 0), (1.7, .05), (1.88, 1.05, "out"), (2.2, .6), (2.9, 0)],
            "wing": [(0, 12), (1.3, 16), (1.7, 30), (1.95, -8, "out"), (2.6, 3), (3.2, 0)], "buzz": [(0, 1), (1.66, 1), (1.8, 0), (2.25, 0), (2.35, .7), (2.6, .5), (2.75, 0)],
            "head_pitch": [(0, 10), (1.3, 14), (1.88, 18, "out"), (2.4, -10), (3.0, 0)], "head_roll": [(0, 0), (2.2, 0), (2.4, 16, "out"), (2.7, 14), (2.82, -12, "out"), (3.1, 0)],
            "jaw": [(0, .2), (1.7, .4), (1.9, 0, "in"), (2.3, 0), (2.4, .8, "out"), (2.55, 0), (2.65, .7, "out"), (2.9, 0)],
            "scatter": [(0, 1), (1.6, .6), (1.74, 1.4, "out"), (2.6, 0)], "glow": [(0, .6), (1.7, 0), (1.8, 1.2, "out"), (2.6, 0)],
        }, [(.3, "whoosh", "body", .5), (1.35, "whoosh", "body", .6)]),
        "roar": act(3.0, {
            "crouch": [(0, 0), (.6, .8), (.74, .9, "linear"), (.98, -.45, "in2"), (1.12, -.2, "out"), (2.1, -.25), (3.0, 0)],
            "pitch": [(0, 0), (.6, 9), (.74, 11, "linear"), (.98, -27, "in2"), (1.12, -20, "out"), (1.5, -24), (2.1, -20), (2.6, 2), (3.0, 0)],
            "shift_f": [(0, 0), (.7, -7), (.98, 3, "in2"), (2.1, 0), (3.0, 0)],
            "claw": [(0, 0), (.74, 0), (1.0, 1, "in2"), (2.25, 1), (2.55, 0, "in")], "claw_fwd": [(0, 0), (1.0, 0), (1.25, .2), (1.5, -.06), (1.8, .22), (2.2, 0), (2.5, 1, "in2"), (2.7, 1)],
            "wing": [(0, 0), (.6, -14), (.74, -16, "linear"), (1.0, 30, "in2"), (1.14, 23, "out"), (2.1, 22), (2.8, 0)],
            "buzz": [(0, 0), (.95, 0), (1.1, 1, "out"), (2.1, .8), (2.3, 0)],
            "jaw": [(0, 0), (.7, .1), (.98, 1.15, "in2"), (1.4, .85), (1.6, 1.15), (1.85, .85), (2.05, 1.05), (2.4, 0)],
            "head_pitch": [(0, 0), (.62, 15), (.98, -4, "in2"), (2.1, 4), (3.0, 0)], "head_fwd": [(0, 0), (.7, -3), (.98, 5, "in2"), (2.1, 4), (3.0, 0)],
            "tremble": [(0, 0), (.4, .3), (.94, .5), (1.02, 1, "out"), (2.0, .7), (2.3, 0)],
            "scatter": [(0, 0), (.92, 0), (1.04, 1.5, "out"), (2.0, 1), (3.0, 0)],
            "glow": [(0, 0), (.7, -.3), (.98, .9, "in2"), (1.3, .1), (1.45, .9, "out"), (2.1, .5), (3.0, 0)],
        }, [(.98, "roar", "mouth", 1.0)]),
        "attack": {"len": 2.6, "effector": "mouth", "range": 34, "advance": "auto", "gap": .32, "tracks": {
            "crouch": [(0, 0), (.6, .95), (.78, 1.08, "linear"), (.86, 0, "out"), (1.16, 0), (1.3, 1.0, "out"), (1.7, .55), (2.6, 0)],
            "air": [(0, 0), (.82, 1, "hold"), (1.16, 0, "hold")], "air_pose": [(0, -1), (.82, -1), (1.0, 0, "linear"), (1.16, 1, "linear")],
            "shift_u": [(0, 0), (.82, 0), (.99, 25, "out2"), (1.16, 0, "in2"), (2.6, 0)], "surge": [(0, 0), (.82, 0), (1.16, 1, "linear")],
            "shift_f": [(0, 0), (.6, -9), (.8, -11, "linear"), (1.16, 5, "in"), (1.34, 2, "out"), (2.4, 0)],
            "claw": [(0, 0), (.62, 0), (.95, 1, "in"), (1.5, 1), (1.85, 0, "in")], "claw_fwd": [(0, 0), (.88, -.02), (1.18, 1, "in"), (1.85, 1)],
            "pitch": [(0, 0), (.6, 7), (.8, 5), (.97, -20), (1.16, 14, "in2"), (1.3, 8, "out"), (1.8, 2), (2.6, 0)],
            "wing": [(0, 0), (.6, -14), (.8, -16), (.9, 34, "out"), (1.16, 20), (1.3, -10, "out"), (1.8, 5), (2.6, 0)], "buzz": [(0, 0), (.5, .5), (.8, .8), (1.16, 1), (1.3, 0)],
            "jaw": [(0, 0), (.6, .3), (.95, 1.15, "out"), (1.13, 1.15), (1.18, -.1, "in"), (1.4, 0), (1.6, .5), (1.72, 0, "in"), (2.6, 0)],
            "head_pitch": [(0, 0), (.6, -8), (.97, -10), (1.16, 6, "in"), (1.4, 0), (2.6, 0)], "head_fwd": [(0, 0), (1.0, -2), (1.17, 6, "in2"), (1.5, 2), (2.4, 0)],
            "tremble": [(0, 0), (.4, .5), (.78, .9), (.84, 0)], "glow": [(0, 0), (.7, .3), (1.16, .8, "in"), (2.4, 0)],
            "scatter": [(0, 0), (.8, .5), (1.14, .4), (1.22, 1.5, "out"), (2.6, 0)],
        }, "events": [(.84, "whoosh", "mouth", .8), (1.15, "impact", "mouth", .9)]},
        "hit": act(1.2, {
            "pitch": [(0, 0), (.20, -17, "out2"), (.45, 6), (.8, -2), (1.2, 0)], "shift_f": [(0, 0), (.20, -13, "out2"), (.5, -5), (1.2, 0)],
            "roll": [(0, 0), (.20, 13, "out2"), (.4, -9), (.62, 5), (1.0, 0)], "crouch": [(0, 0), (.20, .5, "out2"), (.6, .2), (1.2, 0)],
            "wing": [(0, 0), (.20, 34, "out2"), (.5, -4), (.9, 0)], "buzz": [(0, 0), (.16, .6, "out2"), (.5, 0)],
            "head_pitch": [(0, 0), (.18, -20, "out2"), (.4, 12), (.8, 0)], "head_roll": [(0, 0), (.18, 16, "out2"), (.38, -12), (.6, 5), (1.0, 0)],
            "jaw": [(0, 0), (.16, 1.1, "out2"), (.4, .2), (.6, .5), (1.0, 0)], "scatter": [(0, 0), (.1, 1.7, "out2"), (1.0, 0)],
            "tremble": [(0, 0), (.1, 1, "out"), (.6, 0)], "glow": [(0, 0), (.05, 1, "out"), (.14, -.8), (.24, .5), (.34, -.5), (.7, 0)],
        }),
        "fall": act(4.0, {
            "shift_u": [(0, 0), (.22, 12, "out2"), (.5, 14), (1.0, 0, "in")], "shift_f": [(0, 0), (.22, -14, "out2"), (1.0, -54), (1.4, -60, "out")],
            "shift_l": [(0, 0), (1.0, 14, "in"), (1.4, 18, "out")],
            "roll": [(0, 0), (.22, 12, "out2"), (.5, 26), (1.02, 100, "in2"), (1.16, 90, "out"), (1.36, 101, "in"), (1.5, 98), (4.0, 99)],
            "pitch": [(0, 0), (.22, -20, "out2"), (.6, -12), (1.02, 2), (2.0, 0)], "yaw": [(0, 0), (.3, 6), (1.02, 24), (1.5, 28)],
            "floor": [(0, 0), (.4, 0), (1.02, 1, "in2"), (1.16, .82, "out"), (1.34, 1, "in")],
            "legs_free": [(0, 0), (.06, 0), (.5, 1)], "legs_fold": [(0, 0), (.3, -.25), (.7, -.1), (1.02, .3, "in"), (1.6, .55), (2.2, .75), (3.0, 1)],
            "legs_twitch": [(0, 0), (.3, .6), (1.0, 1), (1.8, .7), (2.5, .3), (2.9, .45), (3.2, 0)],
            "wing": [(0, 0), (.22, 40, "out2"), (.8, 10), (1.2, 0)], "buzz": [(0, 0), (.16, 1, "out2"), (.9, .9), (1.1, 0), (1.5, 0), (1.56, .5, "out"), (1.8, 0)],
            "wing_fold": [(0, 0), (.4, 0), (1.0, .92, "in"), (1.6, 1)],
            "head_pitch": [(0, 0), (.19, -22, "out2"), (.9, 4), (1.1, 14, "out"), (2.2, 22)], "head_roll": [(0, 0), (.2, 14, "out2"), (1.0, -8), (1.2, 6, "out"), (2.4, 4)],
            "jaw": [(0, 0), (.16, 1.15, "out2"), (1.0, .8), (1.5, .3), (2.0, .7), (2.8, .35)],
            "scatter": [(0, 0), (.1, 1.7, "out2"), (1.0, .8), (2.4, 0)], "tremble": [(0, 0), (.1, .8, "out"), (.7, .3), (1.04, 1, "out"), (1.6, .3), (2.2, 0)],
            "limp": [(0, 0), (.8, 0), (1.6, 1)],
            "glow": [(0, 0), (.08, .8, "out"), (.3, -.6), (.5, .4), (.8, -.5), (1.2, .1), (1.6, -.8), (1.9, -.1), (2.2, -1.2), (3.4, -2.8)], "calm": [(0, 0), (1.4, .2), (3.2, 1)],
        }, [(1.02, "impact", "body", .9), (1.34, "impact", "body", .4)], hold=True),
    },
}
for _name, _acts in ACTS.items():
    RIGS[_name]["acts"] = _acts


def expand(order: str) -> list[str]:
    names = []
    for token in order.split():
        name, _, count = token.partition("*")
        names += [name] * int(count or 1)
    return names


# ======================================================================================================= výroba dílů
def generate(out_dir: Path, sheet_dir: Path | None = None, only: list[str] | None = None) -> None:
    """Vyrobí atlasy dílů všech bossů. Běží v běžném Pythonu (Pillow), ne v Blenderu."""
    import numpy as np
    from PIL import Image, ImageDraw
    art = Path(__file__).resolve().parents[2] / "art"
    sys.path.insert(0, str(art))
    import bosses
    import sculpt
    from palette import RGB

    class Tape(sculpt.Rig):
        """Plátno, které si každý kreslicí tvar nechá zvlášť (i prázdný), aby seděla čísla tvarů."""

        def _add(self, mask, mat, z, glow=False, flat=None, rim=True, cells=0):
            self.parts.append(sculpt.Part(mask, mat, z, glow, flat, rim, cells))
            return mask

    W, H = CANVAS
    yy, xx = np.mgrid[0:H, 0:W]
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, rig in RIGS.items():
        if rig.get("sculpt") or rig.get("atlas", name) != name or (only and name not in only):
            continue
        tape = Tape(W, H, rig["seed"], 1.0, OFF[0], OFF[1])
        pose = bosses.P(glow=0.3, **rig.get("pose", {}))
        getattr(bosses, rig["draw"])(tape, pose)
        tint = rig.get("tint")
        if rig.get("extra"):
            rig["extra"](tape, bosses)
        groups = expand(rig["order"])
        if len(groups) != len(tape.parts):
            raise RuntimeError(f"{name}: order popisuje {len(groups)} tvarů, kreslicí kód jich udělal {len(tape.parts)}.")
        prims = tape.parts
        # kdo je v hotovém spritu na kterém pixelu nahoře → podle toho se detaily (praskliny, čáry) přidělí tvarům
        owner = np.full((H, W), -1, dtype=np.int32)
        for index in sorted(range(len(prims)), key=lambda i: prims[i].z):
            owner[prims[index].mask] = index
        detail_of: dict[int, list[int]] = {}
        for d_index, det in enumerate(tape.details):
            tmp = Image.new("L", (W, H), 0)
            if det[0] == "dot":
                if 0 <= det[1] < W and 0 <= det[2] < H:
                    tmp.putpixel((int(det[1]), int(det[2])), 255)
            else:
                ImageDraw.Draw(tmp).line([(float(x), float(y)) for x, y in det[1]], fill=255, width=det[3] if det[0] == "line" else 1)
            hit = owner[np.array(tmp) > 127]
            hit = hit[hit >= 0]
            if len(hit) == 0:
                continue
            counts = np.bincount(hit)
            targets = np.nonzero(counts)[0] if det[0] == "crack" else [int(counts.argmax())]
            for target in targets:
                detail_of.setdefault(int(target), []).append(d_index)
        images, records = {}, {}
        for spec in rig["parts"]:
            chosen = [i for i, g in enumerate(groups) if g in spec["g"] and prims[i].mask.any()]
            if not chosen:
                continue
            sub = sculpt.Rig(W, H, rig["seed"])
            sub.parts = [prims[i] for i in chosen]
            wanted = sorted({d for i in chosen for d in detail_of.get(i, [])})
            sub.details = [tape.details[d] for d in wanted]
            image = np.array(sub.render())
            if tint and not spec.get("glow"):                    # jiný odstín kamene (zvětralý strážce z prologu)
                image[..., :3] = np.clip(image[..., :3] * np.array(tint), 0, 255).astype(np.uint8)
            solid = np.zeros((H, W), dtype=bool)
            for i in chosen:
                solid |= prims[i].mask
            if not spec.get("outline", True):
                image[~solid, 3] = 0
            if spec.get("maw"):                                  # vnitřek tlamy: stejný tvar, rudý
                inner = sculpt._dist(solid, 4) >= 2
                image[..., :3] = np.where(inner[..., None], RGB["red"], RGB["wine"])
                image[~solid, 3] = 0
            cut = spec.get("clip")
            if cut:
                keep = np.ones((H, W), dtype=bool)
                for (px, py), (nx, ny), over in cut["half"]:
                    keep &= ((xx + 0.5 - px - OFF[0]) * nx + (yy + 0.5 - py - OFF[1]) * ny) >= -over
                for (cx, cy), radius in cut["disc"]:
                    keep |= np.hypot(xx + 0.5 - cx - OFF[0], yy + 0.5 - cy - OFF[1]) <= radius
                image[~keep, 3] = 0
            ys, xs = np.nonzero(image[..., 3] > 0)
            if len(xs) == 0:
                raise RuntimeError(f"{name}: díl {spec['name']} je po řezu prázdný.")
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            images[spec["name"]] = image[y0:y1, x0:x1]
            records[spec["name"]] = {"at": [int(x0 - OFF[0]), int(y0 - OFF[1])], "z": float(max(prims[i].z for i in chosen))}
        # atlas: díly v řadách
        width, x, y, row = 512, 1, 1, 0
        for key, image in images.items():
            h, w = image.shape[:2]
            if x + w + 1 > width:
                x, y, row = 1, y + row + 1, 0
            records[key]["rect"] = [x, y, w, h]
            x, row = x + w + 1, max(row, h)
        atlas = np.zeros((y + row + 1, width, 4), dtype=np.uint8)
        for key, image in images.items():
            ax, ay, w, h = records[key]["rect"]
            atlas[ay:ay + h, ax:ax + w] = image
        tmp_png, tmp_json = out_dir / f"{name}.png.tmp", out_dir / f"{name}.json.tmp"
        Image.fromarray(atlas, "RGBA").save(tmp_png, format="PNG")
        tmp_json.write_text(json.dumps({"parts": records}, indent=1), encoding="utf-8")
        tmp_png.replace(out_dir / f"{name}.png")
        tmp_json.replace(out_dir / f"{name}.json")
        if sheet_dir:
            _sheet(name, rig, images, records, sheet_dir, Image, np)
        print(f"{name}: {len(images)} dílů", flush=True)


def _sheet(name, rig, images, records, folder: Path, Image, np) -> None:
    """Kontrolní list: vlevo herní sprit, uprostřed díly složené zpět, vpravo díly rozložené od středu."""
    game = Path(__file__).resolve().parents[3] / "game" / "assets" / "sprites" / "enemies" / f"{rig.get('atlas', name)}.png"
    zoom, W, H = 3, CANVAS[0], CANVAS[1]
    sheet = Image.new("RGBA", (W * 3 * zoom, H * zoom), (58, 56, 70, 255))
    if game.exists():
        tile = Image.open(game).convert("RGBA").crop((0, 0, 128, 128))
        sheet.alpha_composite(tile.resize((128 * zoom, 128 * zoom), Image.NEAREST), (OFF[0] * zoom, OFF[1] * zoom))
    whole = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    apart = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ox, oy = rig["origin"][0], 70
    order = sorted(images, key=lambda k: next(s["depth"] for s in rig["parts"] if s["name"] == k))
    for key in order:
        image = Image.fromarray(images[key], "RGBA")
        x, y = records[key]["at"]
        whole.alpha_composite(image, (x + OFF[0], y + OFF[1]))
        h, w = images[key].shape[:2]
        mx, my = x + w / 2 - ox, y + h / 2 - oy
        px, py = int(x + OFF[0] + mx * 0.45), int(y + OFF[1] + my * 0.4)
        if 0 <= px and 0 <= py and px + w <= W and py + h <= H:
            apart.alpha_composite(image, (px, py))
    sheet.alpha_composite(whole.resize((W * zoom, H * zoom), Image.NEAREST), (W * zoom, 0))
    sheet.alpha_composite(apart.resize((W * zoom, H * zoom), Image.NEAREST), (W * 2 * zoom, 0))
    folder.mkdir(parents=True, exist_ok=True)
    sheet.convert("RGB").save(folder / f"_dily_{name}.png")


if __name__ == "__main__":
    import argparse
    import os
    parser = argparse.ArgumentParser(description="Vyrobí atlasy dílů filmových bytostí.")
    parser.add_argument("out", nargs="?", type=Path)
    parser.add_argument("--sheet", type=Path, help="složka pro kontrolní listy dílů")
    parser.add_argument("--only", nargs="*")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    work = Path(os.environ.get("CINE_WORK", root / "build" / "cinematics"))
    generate(args.out or work / "creatures", args.sheet, args.only)

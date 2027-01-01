"""Filmová figurka: hranatá 3D postava s pixelovými texturami, která se hýbe jako herec.

Je to filmová podoba herních spritů (stejné barvy a oblečení), ale z kvádrů a s klouby: boky, kolena, kotníky,
dva články páteře, krk, ramena, lokty a zápěstí. Scéna jí říká, kde je a co dělá – buď po snímcích (at, look_at,
watch, set), nebo rozvrhem akcí v čase (do). Zbytek dopočítá sama a pamatuje si ho mezi snímky:

- póza jde k cíli pružinami (oči rychle, hlava pomaleji, trup a boky nejpomaleji), takže mimo střih nic neskočí;
- chodidla stojí ve světě a přešlapují podle toho, kam se tělo hýbe a otáčí (chůze, běh, couvání, úkrok, otočka);
- otočení vede pohled: oči → hlava → hrudník → boky → nohy;
- gesta jsou vrstvy s náběhem a doběhem, sčítají se a prolínají;
- v klidu dýchá, přenáší váhu, mrká a rozhlíží se; klobouk, lem hábitu, paže a hůl dojíždějí se zpožděním;
- došlapy, klepnutí hole, šustění hábitu a dosednutí hlásí jako události pro zvuk a každý snímek zapisuje klouby
  do záznamu pro kontrolu pohybu.

Míry jsou v jednotkách návrhu (postava bez klobouku měří asi 108), úhly ve stupních. Místní osy postavy:
-Y dopředu, +X k ruce a (levá, drží hůl), +Z nahoru.
"""
from __future__ import annotations

import json
import math
import os
from bisect import bisect_left

import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

from . import kit, motion, people, touch
from .motion import GESTURES, Gesture, Springs, pad, smooth_damp, smoother, smoothstep, wobble, wrap
from .timeline import clamp, lerp, noise, rand, spline
from .touch import Prop, Ride

HOLD = (4.0, 70.0, 16.0, 0.0)       # paže, která drží hůl opřenou o zem (ruka stranou od těla, ať hůl nekříží hlavu)
REST = (5.0, 12.0, 5.0, 0.0)        # volně svěšená paže
CARRY = (16.0, 72.0, 12.0, 6.0)     # paže, která nese předmět: předloktí před tělem, ruka stranou od boku
PASS = (40.0, 96.0, -4.0, 36.0)     # přehmat hole: obě ruce se sejdou před tělem
STAFF_OUT, STAFF_FWD = 28.0, 14.0   # kde stojí hrot opřené hole: do strany a dopředu od osy těla (jednotky)
STAFF_LEAN = 9.0                    # náklon hole při chůzi, při kterém ji ruka zvedne ze země (°)
STAFF_TURN = 55.0                   # otáčení těla rychlejší než tohle (°/s) nese hůl v ruce, pomalejší ji nechá stát
#: Hábit: sloupce po obvodu (do strany, dozadu; -1..1) a prstence podél nohou (0 = pas, 0,5 = kolena, 1 = lem).
SKIRT_COLS = ((-1, -1), (-0.5, -1), (0, -1), (0.5, -1), (1, -1), (1, 0), (1, 1), (0.5, 1), (0, 1), (-0.5, 1), (-1, 1), (-1, 0))
SKIRT_RINGS = (0.0, 0.2, 0.5, 0.78, 1.0)

#: Póza, kterou scéna mění přes set(). Co nenastaví, vrací se sem (plynule, pružinou).
DEFAULTS = {
    "lean": 0.0,            # ohnutí trupu dopředu (+) nebo záklon (-); rozloží se na boky a dva články páteře
    "tilt": 0.0,            # úklon trupu do strany (+ k ruce a)
    "twist": 0.0,           # natočení hrudníku vůči bokům (+ k ruce a)
    "crouch": 0.0,          # 0..1 dřep (kolena se ohnou, trup se předkloní)
    "sit": 0.0,             # 0..1 sed: boky jdou dozadu a dolů na sedátko (viz seat), chodidla zůstávají
    "kneel": 0.0,           # 0..1 klek na jedno koleno (noha u ruky b ukročí dozadu)
    "lie": 0.0,             # 0..1 leh na zádech; cesta 0→1 vede přes dřep a sed, 1→0 je vstávání
    "seat": None,           # sedátko: bod ve světě (vršek klády), nebo None = 0,3 m vysoko těsně za postavou
    "bob": 0.0,             # zvednutí boků (jednotky)
    "shove": (0.0, 0.0),    # posun boků bez kroku (do strany k ruce a, dozadu), jednotky
    "hips": 0.0,            # natočení pánve pod trupem (stupně, + k ruce b); chodidla zůstávají, hrudník se natočí s ní
    "heels": 0.0,           # 0..1 stoj na špičkách
    "stride": 0.0,          # rozkročení: + noha a vpředu, noha b vzadu (jednotky); nohy si přešlápnou
    "hop": 0.0,             # výskok v metrech (chodidla se zvednou)
    "squash": 1.0,          # zmáčknutí postavy (1 = normál, <1 nižší)
    "head": 0.0,            # naklonění hlavy k rameni
    "nod": 0.0,             # -1 dívá se dolů, 1 nahoru
    "turn": 0.0,            # -1..1 otočení hlavy (+ k ruce a)
    "gaze": (0.0, 0.0),     # kam koukají oči, -1..1
    "eyes": "open",         # open, wide, half, closed, happy, sad (přechází přes mezisnímky)
    "blink": True,
    "brows": (0.0, 0.0),    # (zvednutí, sklon: + zamračení, - starost)
    "mouth": "neutral",     # neutral, smile, frown, open, o, grin (přechází přes mezisnímky)
    "jaw": 0.0,             # 0..1 otevření úst při řeči
    "arm_a": None,          # paže a: (rameno, loket, upažení[, vtočení]); None = klidová (drží hůl / visí / dle posedu)
    "arm_b": None,          # rameno 0 = visí, 90 = předpaží, 180 = vzpaží; vtočení + = předloktí před tělo
    "reach_a": None,        # cíl ruky ve světě (x, y, z); váha IK najíždí a dojíždí sama
    "reach_b": None,
    "wrist_a": (0.0, 0.0),  # zápěstí: (ohnutí do dlaně +, otočení dlaně vzhůru +)
    "wrist_b": (0.0, 0.0),
    "shrug": 0.0,           # 0..1 ramena k uším
    "hand_a": "fist",       # fist, open, point
    "hand_b": "open",
    "staff": "a",           # která ruka drží hůl: "a", "b" nebo None (hůl zmizí)
    "staff_rot": 0.0,       # předklon hole od svislice (hůl se zvedne ze země)
    "staff_tilt": 0.0,      # úklon hole do strany
    "staff_plant": None,    # True = hůl opřená o zem, False = nesená v ruce, None = podle situace
    "staff_rest": 0.0,      # 0..1 opřená hůl se horním koncem položí k rameni (uvolněný postoj, hůl dál od obličeje)
    "walk": None,           # zůstává kvůli starým scénám, nic nedělá (kroky řídí pohyb postavy)
    "open": 1.0,            # 0..1 hraní do kamery: hlava se od sledovaného cíle pootočí ke kameře (nejvýš 28°), oči zůstanou na cíli
    "alive": 1.0,           # síla samovolného pohybu (dech, váha, rozhlížení), 0 = socha
    "flash": 0.0,           # zbělání (zásah, kouzlo)
    "alpha": 1.0,
}

#: Doba dojezdu pružiny každého kanálu ve vteřinách: čím těžší část těla, tím delší.
SMOOTH = {
    "lean": 0.15, "tilt": 0.15, "twist": 0.15, "crouch": 0.16, "sit": 0.2, "kneel": 0.2, "lie": 0.22, "bob": 0.1,
    "shove": 0.14, "squash": 0.06, "head": 0.1, "nod": 0.1, "turn": 0.1, "gaze": 0.04, "brows": 0.07, "jaw": 0.03,
    "arm_a": 0.085, "arm_b": 0.085, "wrist_a": 0.07, "wrist_b": 0.07, "shrug": 0.08, "staff_rot": 0.1,
    "staff_tilt": 0.1, "staff_rest": 0.25, "open": 0.3, "alive": 0.3, "hop": 0.0, "stride": 0.0, "flash": 0.0, "alpha": 0.0, "hips": 0.09, "heels": 0.1,
}
MOVES = ("walk_to", "run_to", "step", "turn_to", "place", "stop")
ITEMS = ("drop", "ride")            # akce s věcmi, které nejsou gestem (pick_up, put_down, give a stow gesta jsou)
POSTURES = ("sit", "kneel", "crouch", "lie", "stand")
STATES = ("watch", "expression", "pose")
EYES = {"open": ("eye", 1.0), "wide": ("eye", 1.25), "half": ("eye", 0.55), "closed": ("eye", 0.0),
        "happy": ("happy", 1.0), "sad": ("sad", 1.0)}
KNEEL_Z, KNEEL_BACK = 21.5, 30.0


def T(x: float, y: float, z: float) -> Matrix:
    return Matrix.Translation((x, y, z))


def rot(pitch: float = 0.0, roll: float = 0.0, yaw: float = 0.0) -> Matrix:
    """Natočení kloubu ve stupních: pitch = předklon (kolem X), roll = úklon k ruce a (kolem Y), yaw = otočení (kolem Z)."""
    m = Matrix.Rotation(math.radians(yaw), 4, "Z") if yaw else Matrix.Identity(4)
    if roll:
        m = m @ Matrix.Rotation(math.radians(roll), 4, "Y")
    if pitch:
        m = m @ Matrix.Rotation(math.radians(pitch), 4, "X")
    return m


def _limb(top: Vector, bottom: Vector, front: Vector) -> Matrix:
    """Matice článku, který visí z bodu top do bodu bottom (místní -Z) a předkem (-Y) míří k front."""
    z = (top - bottom).normalized()
    y = -(front - z * front.dot(z))
    y = y.normalized() if y.length > 1e-5 else Vector((0, 1, 0))
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = top
    return m


class _Foot:
    """Chodidlo: stojí na místě ve světě, dokud neudělá krok."""

    def __init__(self, side: int) -> None:
        self.side = side                       # +1 = u ruky a (levé), -1 = u ruky b (pravé)
        self.pos, self.yaw = Vector((0.0, 0.0)), 0.0
        self.planted, self.u, self.dur, self.lift, self.mode = True, 0.0, 0.3, 4.0, "settle"
        self.from_pos, self.from_yaw, self.from_pitch = Vector((0.0, 0.0)), 0.0, 0.0
        self.h = self.pitch = 0.0
        self.goal = None                       # kam chodidlo letí (vyhlazeně, aby mu cíl při brzdění neuskočil)
        self.raw, self.from_h = None, 0.0      # cíl z minulého snímku; výška, ze které krok začal
        self.local = Vector((0.0, 0.0, 0.0))
        self.ankle = Vector((0.0, 0.0, 0.0))
        self.matrix = Matrix.Identity(4)


class _Action:
    def __init__(self, t: float, kind: str, args: tuple, kw: dict) -> None:
        self.t, self.kind, self.args, self.kw, self.started = t, kind, args, kw, False


def _pass_arc(side: float) -> tuple[float, float]:
    """Sklon předávané hole do strany a dopředu (na jednotku výšky). side: 1 = v ruce a, -1 = v ruce b."""
    over = 1.0 - side * side
    return side * (0.2 + 4.2 * over), 0.2 + 5.5 * over ** 1.6


def _pass_table(n: int = 400) -> list:
    """Ujetý úhel hlavice podél oblouku, aby se hůl při přehmatu otáčela rovnoměrně a nikde neškubla."""
    out, last = [], None
    for i in range(n + 1):
        side = 2.0 * i / n - 1.0
        now = Vector((*_pass_arc(side), 1.0)).normalized()
        out.append(((out[-1][0] + last.angle(now, 0.0)) if out else 0.0, side))
        last = now
    return [(angle / out[-1][0], side) for angle, side in out]


_PASS_TABLE = _pass_table()


def _pass_swing(side: float) -> tuple[float, float]:
    """Sklon hole v čase přehmatu (side jde rovnoměrně -1..1): rozjezd, stálá úhlová rychlost, dojezd."""
    x, r = (clamp(side, -1.0, 1.0) + 1.0) / 2.0, 0.34
    m = min(x, 1.0 - x)
    way = (m * m / (2 * r) if m < r else m - r / 2) / (1.0 - r)
    way = way if x < 0.5 else 1.0 - way
    i = min(max(bisect_left(_PASS_TABLE, (way,)), 1), len(_PASS_TABLE) - 1)
    (a, p), (b, q) = _PASS_TABLE[i - 1], _PASS_TABLE[i]
    return _pass_arc(lerp(p, q, clamp((way - a) / max(b - a, 1e-9))))


class Actor:
    """Jedna figurka. name = hero, ada, child nebo postava ze hry (npc_elder, town_farmer, vendor_wands…).

    scale = velikost (dítě asi 0,6): podle ní se řídí délka i rychlost kroků. seed odliší rytmus dechu, mrkání
    a gest, aby dvě postavy nehrály stejně. surface = povrch pod nohama pro zvuk kroků (grass, dirt, stone, wood,
    sand, snow, water). body = "blocks" (tělo z kvádrů, výchozí) nebo "sculpt" (sochané tělo, film/people.py); pohyb
    je stejný. Výchozí tělo přepne proměnná prostředí CINE_BODY. Kdo sochané tělo ještě nemá, zůstane z kvádrů.
    """

    def __init__(self, stage: kit.Stage, name: str, scale: float = 1.0, seed: int = 1, body: str | None = None) -> None:
        folder = kit.WORK / "puppets"
        meta = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
        self.stage, self.name, self.seed, self.meta = stage, name, seed, meta
        self.dims = dims = meta["dims"]
        self.size = scale
        self.unit = dims["unit"] * scale
        self.tag = tag = f"{name}{len(stage.tickers)}"
        self.mat = kit.puppet_material(folder / f"{name}.png", f"FilmPuppet_{tag}")
        self.has_staff, self.hat = meta["staff"], meta["hat"]
        self.surface = "grass"
        width, height = meta["size"]
        self._all, self._parts = [], {}

        def uv(tile: str, low: float = 0.0, high: float = 1.0):
            x, y, w, h = meta["tiles"][tile]
            e = 0.02
            v0, v1 = 1 - (y + h - e) / height, 1 - (y + e) / height
            return (x + e) / width, v0 + (v1 - v0) * low, (x + w - e) / width, v0 + (v1 - v0) * high

        def box(part: str, base, roof, h, z0=0.0, parent=None, at=(0, 0, 0), lean=0.0, cut=(0.0, 1.0), **tiles):
            faces = {face: uv(tile, *(cut if face in ("front", "back", "left", "right") else (0.0, 1.0)))
                     for face, tile in tiles.items()}
            mesh = kit.frustum(f"{tag}_{part}", base, roof, h, faces, z0, lean)
            mesh.materials.append(self.mat)
            obj = bpy.data.objects.new(f"{tag}_{part}", mesh)
            obj.parent, obj.location = parent, at
            stage.scene.collection.objects.link(obj)
            self._all.append(obj)
            if parent is None:
                self._parts[part] = obj
            return obj

        hw, hd, hh = dims["head"]
        tw, td, th = dims["torso"]
        belly = dims["belly"]
        chest = th - belly
        split = belly / th
        self.chest_h, self.belly_h = chest, belly
        sides = dict(left="torso_side", right="torso_side")
        box("pelvis", (tw - 1, td - 1), (tw - 1, td - 1), 9, -6, front="upper_cap", back="upper_cap", left="upper_cap",
            right="upper_cap", bottom="upper_cap")
        box("belly", (tw - 0.6, td - 0.6), (tw - 0.6, td - 0.6), belly + 3, 0, cut=(0.0, (belly + 3) / th),
            front="torso_front", back="torso_back", **sides)
        box("chest", (tw, td), (tw, td), chest, 0, cut=(split, 1.0), front="torso_front", back="torso_back",
            top="torso_top", bottom="torso_top", **sides)
        box("neck", (12, 10), (12, 10), dims["neck"] + 3, -1.5, front="neck", back="neck", left="neck", right="neck")
        self.head = head = box("head", (hw, hd), (hw, hd), hh, front="head_front", back="head_back", left="head_side",
                               right="head_side", top="head_top", bottom="head_bottom")
        self.decals, self.face = {}, {}
        for tile, (x, y, w, h) in meta["tiles"].items():
            if tile.startswith(("eye_", "mouth_")) or tile == "brow":
                w, h = w / meta["px"], h / meta["px"]
                mesh = kit.quad_mesh(f"{tag}_{tile}", -w / 2, -h / 2, w / 2, h / 2, uv(tile))
                mesh.materials.append(self.mat)
                self.decals[tile] = mesh
        for slot in ("eye_l", "eye_r", "brow_l", "brow_r", "mouth"):
            obj = bpy.data.objects.new(f"{tag}_{slot}", self.decals["brow"])
            obj.parent, obj.visible_shadow = head, False
            stage.scene.collection.objects.link(obj)
            self._all.append(obj)
            self.face[slot] = obj
        self.tip = None
        if self.hat == "wizard":
            bs, bt = dims["brim"]
            lw, mw, lh = dims["hat_low"]
            _, tw2, mh = dims["hat_mid"]
            _, top, tip_h = dims["hat_tip"]
            brim = box("brim", (bs, bs), (bs, bs), bt, parent=head, at=(0, 0, hh - 3), front="brim_edge", back="brim_edge",
                       left="brim_edge", right="brim_edge", top="brim", bottom="brim")
            box("hat_low", (lw, lw), (mw, mw), lh, parent=brim, at=(0, 0, bt), front="hat_low", back="hat_low",
                left="hat_low", right="hat_low")
            box("hat_mid", (mw, mw), (tw2, tw2), mh, parent=brim, at=(0, 0, bt + lh), lean=3, front="hat_mid",
                back="hat_mid", left="hat_mid", right="hat_mid")
            self.tip = box("hat_tip", (tw2, tw2), (top, top), tip_h, parent=brim, at=(0, 3, bt + lh + mh), lean=5,
                           front="hat_tip", back="hat_tip", left="hat_tip", right="hat_tip", top="hat_cap")
        elif self.hat == "cap":
            bw, bd, bh = dims["cap_brim"]
            cw, cd, ch = dims["cap"]
            box("cap_brim", (bw, bd), (bw, bd), bh, parent=head, at=(0, 0, hh - 1), front="cap_brim", back="cap_brim",
                left="cap_brim", right="cap_brim", top="cap_brim_top", bottom="cap_brim_top")
            box("cap", (cw, cd), (cw - 3, cd - 4), ch, parent=head, at=(0, 0, hh + 2), front="cap_side", back="cap_side",
                left="cap_side", right="cap_side", top="cap_top")
        uw, ud, uh = dims["upper"]
        fh = dims["fore_h"]
        hand_w, hand_d, hand_h = dims["hand"]
        self.thumb = {}
        for which in ("a", "b"):
            box(f"upper_{which}", (uw, ud), (uw, ud), uh + 2, -uh - 2, front="upper", back="upper", left="upper",
                right="upper", top="upper_cap", bottom="upper_cap")
            box(f"fore_{which}", dims["fore_bottom"], dims["fore_top"], fh, -fh, front="fore", back="fore", left="fore",
                right="fore", bottom="fore_cap", top="upper_cap")
            hand = box(f"hand_{which}", (hand_w, hand_d), (hand_w, hand_d), hand_h, -hand_h, front="hand", back="hand",
                       left="hand", right="hand", top="hand_cap", bottom="hand_cap")
            # Ukazování celou dlaní s palcem. Silueta je bezpečná i při pohledu na hřbet ruky.
            side = -1 if which == "a" else 1
            self.thumb[which] = box(f"thumb_{which}", (3, 4), (3, 4), 4, -4, hand,
                                    (side * hand_w * 0.53, -1, -2), front="hand_cap", back="hand_cap",
                                    left="hand_cap", right="hand_cap", top="hand_cap", bottom="hand_cap")
        self.arm_len = (uh, fh + hand_h / 2)
        lw, ld = dims["leg"]
        bw, bd, bh = dims["boot"]
        for which in ("a", "b"):
            # Pod hábitem je vidět jen lýtko a bota. Stehno a koleno se nekreslí (tvarují látku, viz _skirt), takže
            # nemůžou předkem prorazit.
            box(f"shin_{which}", (lw, ld), (lw, ld), dims["shin"] * 0.62, -dims["shin"] - 1, front="leg", back="leg",
                left="leg", right="leg", top="leg_cap", bottom="leg_cap")
            box(f"boot_{which}", (bw, bd), (bw, bd), bh, front="boot_front", back="boot_front", left="boot_side",
                right="boot_side", top="boot_top", bottom="boot_top")
        self._skirt_mesh(uv, tag)
        self.staff = None
        if self.has_staff:
            low, high = dims["staff"]
            self.staff = bpy.data.objects.new(f"{tag}_staff", None)
            stage.scene.collection.objects.link(self.staff)
            for part, size, h, z0, tile, caps in (("shaft", 3, high - low, low, "staff_shaft", False),
                                                  ("ring", 12, 4, high, "staff_ring", True),
                                                  ("gem", 10, 10, high + 4, "staff_gem", True)):
                extra = dict(top=tile, bottom=tile) if caps else {}
                box(part, (size, size), (size, size), h, z0, self.staff, front=tile, back=tile, left=tile, right=tile, **extra)
        shadow = bpy.data.meshes.new("blob")
        ring = [(math.cos(i / 12 * math.tau) * 0.42, math.sin(i / 12 * math.tau) * 0.42, 0) for i in range(12)]
        shadow.from_pydata(ring, [], [tuple(range(12))])
        self.shadow = stage.add(tag + "_shadow", shadow,
                                kit.flat_material("FilmBlob", fixed=(*kit.col("night")[:3], 0.3)), shadow=False)
        # ---- stav ----
        self.pos = Vector((0.0, 0.0, 0.0))
        self.ground = None          # výška země pod postavou, None = stejná jako pos.z
        self.facing = -90.0         # kam se má dívat: úhel ve stupních ve světě, 0 = +X, 90 = +Y
        self.yaw = -90.0            # kam je tělo opravdu otočené (dotáčí se za facing)
        self.visible = True
        self.p = dict(DEFAULTS)     # póza po vyhlazení (jen ke čtení)
        self.action = "idle"
        self._set, self._add, self._played, self._snap_keys = {}, {}, [], set()
        self._watch, self._faced, self._placed = None, False, False
        self._springs = Springs()
        self._fresh, self._shown, self._here = True, True, None
        self._vel, self._yaw_v, self._offset = Vector((0.0, 0.0)), 0.0, Vector((0.0, 0.0, 0.0))
        self.feet = {1: _Foot(1), -1: _Foot(-1)}
        self._moving, self._clock, self._next, self._landed, self._movek, self._runk = False, 0.0, 1, -9.0, 0.0, 0.0
        self._last_side, self._carry, self._facing_last = 0, False, -90.0
        self._stance = {"stride": 0.0, "kneel": False, "kside": -1, "lie": 0.0, "loose": False}
        self._w = {}                # stav málo tlumených pružin: jméno → [hodnota, rychlost]
        self._plan, self._keys, self._gestures, self._instant = [], set(), [], {}
        self._drive, self._turn, self._kick = None, None, None
        self._posture = {"from": {}, "to": {}, "t0": 0.0, "len": 1.0, "seat": None, "kside": -1, "via": 0.0, "look": 0.0}
        self._watch_state, self._expr, self._poses = None, None, []
        self._blink_at, self._blink_t0, self._eye_style, self._mouth, self._mouth_m = 0.0, -9.0, "eye", "neutral", 0.0
        self._gaze_last = None
        self._obstacles = []
        self._plant_w, self._staff_go, self._staff_sign = 1.0, None, 1
        self._staff = {"tip": None, "v": Vector((0.0, 0.0, 0.0)), "mode": "plant", "swing": None, "since": 0.0,
                       "side": None, "clear": Vector((0.0, 0.0, 0.0))}
        brim = dims["brim"][0] if self.hat == "wizard" else (dims["cap_brim"][0] if self.hat == "cap" else 0.0)
        self._staff_out = max(STAFF_OUT, math.hypot(brim, brim) * 0.5 - 1.0)      # hrot hole dál od těla, kdo má krempu
        self._staff_lean = 2.0 if brim == 0.0 else 4.5                            # opřená hůl se nahoře odklání od hlavy (°)
        self._head_boxes = [(dims["head"][0] / 2, dims["head"][1] / 2, 0.0, dims["head"][2], 5.0)]
        if self.hat == "wizard":
            self._head_boxes.append((brim / 2, brim / 2, dims["head"][2] - 3.0, dims["head"][2] - 3.0 + dims["brim"][1], 3.0))
        elif self.hat == "cap":
            self._head_boxes.append((brim / 2, dims["cap_brim"][1] / 2, dims["head"][2] - 1.0, dims["head"][2] + 2.0, 3.0))
        self._sk = None                 # hábit: poloměry a posuny vrcholů z minulého snímku (látka dojíždí)
        self._held = {}                 # předměty v rukou: "a" / "b" → Prop
        self._hand_w = {}               # matice dlaní ve světě z posledního snímku
        self._head_turn, self._head_base = None, None
        self._watch_point, self._watch_live = None, False
        #: povaha: dítě hraje naplno, dospělí střídměji; liší rozmach, tempo a zpoždění reakcí (0,6 klidná … 1,4 živá)
        self.persona = meta.get("persona", {})
        self.energy = self.persona.get("energy", round(0.8 + 0.35 * rand(seed, 17), 2))
        self._head_v = self._pitch_v = 0.0
        self._pitch = None
        self._pivot = None
        self._brake = -9.0
        self.face_k = dims.get("face", 1.0)
        self._shift, self._shift_to, self._shift_at = 0.0, 0.0, 0.0
        self._glance, self._glance_at = (0.0, 0.0, 0.0), 0.0
        self._cloth_at, self._was, self._turn_until = -9.0, {}, -9.0
        self._world = {}            # body ve světě z posledního snímku
        self._dance = None                      # předepsané kroky gesta (kouzlo): viz motion.CAST_STEPS
        self._fall, self._loose = None, None    # pád po zásahu (viz _fall_tick) a hůl, která při něm vypadla z ruky
        self._head_last = None
        self._touch, self._touch_state, self._touch_note = {}, {}, {}      # ruka → dotyk (film/touch.py)
        self.fingers = {}           # ruka → natočení dlaně a prsty pro sochané tělo, když se něčeho dotýká
        self._ride = None           # na čem postava jede (touch.Ride)
        self._chest_w = Matrix.Identity(4)
        self.sculpt = None
        if (body or os.environ.get("CINE_BODY", "blocks")) == "sculpt" and people.available(name):
            self.sculpt = people.Body(stage, self)
            for obj in self._all:                 # kvádry dál nesou klouby, jen se nekreslí
                obj.hide_render = True
        stage.tickers.append(self)
        self.tool = None            # knížka učitele, kladivo kováře: Prop v ruce od začátku (jde odložit, schovat, podat)
        if self.sculpt and self.sculpt.tool:
            self.tool = Prop(stage, self.sculpt.tool, floor=0.0, grip=self.sculpt.tool_grip)
            self.tool.take(self, "a")

    # ---- stavba --------------------------------------------------------------------------------
    def _skirt_mesh(self, uv, tag: str) -> None:
        """Hábit od pasu dolů: prstence po dvanácti vrcholech (pas, stehna, kolena, lýtka, lem), které se každý snímek
        přestaví podle těla a nohou (viz _skirt)."""
        mesh = bpy.data.meshes.new(f"{tag}_skirt")
        n, rings = len(SKIRT_COLS), len(SKIRT_RINGS)
        faces, uvs = [], []
        sides = (("skirt_front", 0, 4, False), ("skirt_side", 4, 2, True), ("skirt_back", 6, 4, False),
                 ("skirt_side", 10, 2, False))
        for r in range(rings - 1):
            high, low = r * n, (r + 1) * n
            for name, first, count, flip in sides:
                u0, v0, u1, v1 = uv(name, 1.0 - SKIRT_RINGS[r + 1], 1.0 - SKIRT_RINGS[r])
                if flip:
                    u0, u1 = u1, u0
                for k in range(count):
                    i, j = first + k, (first + k + 1) % n
                    faces.append((low + i, low + j, high + j, high + i))
                    ua, ub = u0 + (u1 - u0) * k / count, u0 + (u1 - u0) * (k + 1) / count
                    uvs.append(((ua, v0), (ub, v0), (ub, v1), (ua, v1)))
        base = (rings - 1) * n
        faces.append(tuple(base + i for i in reversed(range(n))))
        u0, v0, u1, v1 = uv("skirt_bottom")
        uvs.append(tuple((u0 + (u1 - u0) * (sx + 1) / 2, v0 + (v1 - v0) * (sy + 1) / 2) for sx, sy in reversed(SKIRT_COLS)))
        mesh.from_pydata([(0, 0, 0)] * (rings * n), [], faces)
        self._skirt_faces, self._poke = faces, 0.0
        layer = mesh.uv_layers.new(name="UVMap")
        corner = 0
        for quad in uvs:
            for pair in quad:
                layer.data[corner].uv = pair
                corner += 1
        mesh.materials.append(self.mat)
        self.skirt = bpy.data.objects.new(f"{tag}_skirt", mesh)
        self.stage.scene.collection.objects.link(self.skirt)
        self._all.append(self.skirt)

    # ---- řízení ze scény po snímcích -----------------------------------------------------------
    def reset(self) -> None:
        """Volá Stage před každým frame(): zahodí, co scéna nastavila minule (póza se k výchozí vrátí plynule)."""
        self._set, self._add, self._played, self._snap_keys = {}, {}, [], set()
        self._watch, self._faced, self._placed = None, False, False

    def at(self, pos, facing: float | None = None) -> "Actor":
        """Kde stojí (svět) a volitelně kam se má otočit. Kroky, rozjezd, běh i otáčení si dopočítá sama.

        Bez facing se při pohybu otáčí po směru; s facing drží směr (couvání, úkrok). Skok o víc než 0,5 m
        (nebo skok ve střihu, který nenavazuje na dosavadní pohyb) je přemístění: postava tam rovnou stojí.
        """
        self.pos = Vector(pos)
        self._placed = True
        if facing is not None:
            self.facing, self._faced = float(facing), True
        return self

    def look_at(self, target) -> "Actor":
        """Otočí se k bodu celým tělem: plynule, s přešlápnutím; pohled a hlava vedou."""
        d = self._spot(target) - self.pos
        if d.xy.length > 1e-4:
            self.facing, self._faced = math.degrees(math.atan2(d.y, d.x)), True
        return self

    def watch(self, target) -> "Actor":
        """Sleduje bod ve světě (nebo hlavu jiné postavy) očima a hlavou; při velkém úhlu přidá hrudník."""
        self._watch = target
        return self

    def set(self, snap: bool = False, **pose) -> "Actor":
        """Nastaví kanály pózy pro tento snímek (viz DEFAULTS). Póza k nim dojede pružinou; snap=True skočí hned."""
        for name, value in pose.items():
            if name == "play":
                self._played += list(value)
            elif name not in DEFAULTS:
                raise KeyError(f"Figurka nezná '{name}'.")
            else:
                self._set[name] = value
                if snap:
                    self._snap_keys.add(name)
        return self

    def add(self, **offsets) -> "Actor":
        """Přičte k číselným kanálům pózy (lean, nod, shrug…) hodnotu navíc pro tento snímek."""
        for name, value in offsets.items():
            if name not in DEFAULTS:
                raise KeyError(f"Figurka nezná '{name}'.")
            self._add[name] = value
        return self

    def play(self, name: str, t: float, strength: float = 1.0, **kw) -> "Actor":
        """Zahraje gesto z knihovny pro čas t od jeho začátku: a.play("laugh", t - 8.7). Volá se každý snímek."""
        if name not in GESTURES:
            raise KeyError(f"Gesto '{name}' v knihovně není.")
        self._played.append((name, t, dict(kw, strength=strength)))
        return self

    # ---- rozvrh akcí ---------------------------------------------------------------------------
    def do(self, t: float, kind: str, *args, **kw) -> "Actor":
        """Naplánuje akci na čas t (vteřiny filmu). Volá se jednou v build(); opakované volání se stejnými údaji nevadí.

        Pohyb:   do(t, "walk_to", bod | [body], speed=1.0, face="path" | "keep" | cíl, then=cíl)
                 do(t, "run_to", bod, speed=2.8) · do(t, "step", (vpřed, vlevo)) · do(t, "turn_to", cíl | úhel)
                 do(t, "place", bod, facing) · do(t, "stop")
        Postoj:  do(t, "sit", seat=bod, length=1.2) · "kneel" · "crouch" · "lie" · "stand"
        Stavy:   do(t, "watch", cíl | None) · do(t, "expression", eyes=…, mouth=…, brows=…, length=None)
                 do(t, "pose", length=None, blend=0.4, **kanály): póza se přes blend vteřin vmísí a stejně odejde;
                 nová póza starou vystřídá, do(t, "pose") bez kanálů ji zruší. staff="b" přehmátne hůl do druhé ruky.
        Gesta:   do(t, "talk", length=3, strength=1) · "laugh" · "nod" · "shake" · "wave" · "gasp" · "think" · "bow"
                 "cheer" · "shrug" · "shift_weight" · do(t, "hit", odkud, recover=True) · do(t, "point", cíl)
                 do(t, "fall", odkud, strength=1): zásah ho porazí na zem (asi 1,5 s) a hůl vypadne; "stand" ho zvedne
                 přes bok a klek i s holí (3,1 s), "lie" ho nechá ležet pro assist(). Rána má přijít zepředu.
                 "lie" a "stand" berou via="hip" (přes bok a ruku) nebo via="back" (rovně); samy přes bok jdou jen živé (energy > 1,15).
                 "offer_hand" · "pull_up" · do(t, "cast", cíl, form="quick"|"heavy"|"focus") · do(t, "listen", mluvčí, length=…)
                 do(t, "reach", cíl, hand="b", grab=True) · do(t, "gesture", jméno, síla)
        Předměty (Prop): do(t, "pick_up", předmět) · do(t, "put_down", bod) · do(t, "give", postava) · "stow" · "drop"
        Dotyk:   do(t, "reach", dveře | Spot(bod, normála), hand="b", length=2) položí celou dlaň a drží ji i v pohybu
        Jízda:   do(t, "ride", loďka | None): stojí na něčem, co se hýbe

        Akce začne přesně v čase t a na nic nečeká: sed, klek a leh plánuj až na dobu, kdy postava došla.
        Gesta stejné skupiny (např. dvě gesta paží) se prolnou, různá se sčítají. Každá postava hraje totéž gesto
        jinak: variantu, ruku a zpoždění určuje seed, rozmach a tempo temperament (actor.energy, 1 = běžný).
        """
        if kind == "gesture":
            kind, args = args[0], args[1:]
        kind = {"knocked_down": "fall"}.get(kind, kind)
        if kind not in MOVES + POSTURES + STATES + ITEMS and kind not in GESTURES:
            raise KeyError(f"Figurka nezná akci '{kind}'.")
        key = (round(t, 4), kind, repr(args), repr(sorted(kw.items())))
        if key not in self._keys:
            self._keys.add(key)
            self._plan.append(_Action(t, kind, args, dict(kw)))
            self._plan.sort(key=lambda a: a.t)
        return self

    def ride(self, obj, balance: float = 1.0) -> None:
        """Postaví se na něco, co se hýbe (loďka, padací most, plošina): objekt, věc nebo funkce → matice. Od té chvíle ho
        nese s sebou i s chodidly a tělo vyrovnává náklon a rozjezd. None = zase stojí na pevné zemi."""
        self._ride = None if obj is None else Ride(self, obj, balance)

    # ---- body ve světě -------------------------------------------------------------------------
    def avoid(self, lower, upper):
        """Nízká překážka ve světě (dva protilehlé rohy). Hůl přizvedne ještě před hranou."""
        self._obstacles.append((tuple(lower), tuple(upper)))
        return self

    def _carry_over(self, hand, tip):
        # Obálka spodní části tyče včetně tloušťky. Při přiblížení přesunout úchop níž po násadě.
        floor = tip.z
        for lo, hi in self._obstacles:
            if hand.z <= lo[2]:
                continue
            distance = max(max(lo[k] - max(hand[k], tip[k]), min(hand[k], tip[k]) - hi[k]) for k in (0, 1))
            weight = 1 - smoothstep(.08, .42, distance)
            floor = max(floor, lerp(tip.z, hi[2] + .072, weight))
        return floor

    def assist(self, at, partner, hand="b", other="a", length=3.35):
        """Nabídka, sevření, tah a povolení. Obě paže čtou tentýž bod ještě před řešením první z nich."""
        pair = {"actors": (self, partner), "hands": (hand, other)}
        for i, actor in enumerate(pair["actors"]):
            actor.do(at, "pull_up", pair=pair, role=i, hand=pair["hands"][i], length=length)
        partner.do(at + length * .385, "stand", length=length * .54)
        return self

    def _clasp(self, pair, role, t, lift):
        if pair.get("time") != t:
            a, b = [actor.shoulder_world(h) for actor, h in zip(pair["actors"], pair["hands"])]
            # Dlaně mají vlastní středy, palce na opačných stranách. Oblouk zůstává mezi rameny.
            span = b - a
            gap = sum(actor.unit for actor in pair["actors"]) * 3.25
            axis = span.normalized()
            mid = a.lerp(b, .5)
            drop = min(.18, max(.015, .55 - span.length * .5)) * (1 - .5 * lift)
            drop += .13 * smoothstep(.05, .3, a.z - b.z)         # dokud je partner níž, drží se pod jeho bradou, ne před tváří
            arm = min(sum(actor.arm_len) * actor.unit for actor in pair["actors"]) * .96 + gap * .5
            mid.z -= drop * smoothstep(0, .1, arm - span.length * .5)     # natažené paže už níž nedosáhnou
            mid.y -= .035
            pair.update(time=t, points=(mid - axis * (gap * .5), mid + axis * (gap * .5)))
        return pair["points"][role]

    def hand_world(self, which: str = "a") -> Vector:
        """Kde byla ruka v minulém snímku (svět). Hodí se pro jiskry z dlaně nebo pro předmět v ruce."""
        return self._world.get("hand_" + which, self.pos + Vector((0, 0, 0.6 * self.size))).copy()

    def head_world(self) -> Vector:
        """Střed hlavy v minulém snímku (svět): cíl pro kameru nebo pro watch() jiné postavy."""
        return self._world.get("head", self.pos + Vector((0, 0, 1.25 * self.size))).copy()

    def chest_world(self) -> Vector:
        return self._world.get("chest", self.pos + Vector((0, 0, 0.85 * self.size))).copy()

    def hips_world(self) -> Vector:
        return self._world.get("hips", self.pos + Vector((0, 0, 0.57 * self.size))).copy()

    def foot_world(self, which: str = "a") -> Vector:
        return self._world.get("foot_" + which, self.pos).copy()

    def shoulder_world(self, which: str = "b") -> Vector:
        return self._world.get("shoulder_" + which, self.pos + Vector((0, 0, 0.95 * self.size))).copy()

    def staff_top(self) -> Vector:
        """Drahokam na holi (svět), odkud létají kouzla."""
        return self._world.get("staff_top", self.hand_world("a")).copy()

    @property
    def staff_hand(self):
        """Ruka, která drží hůl ("a" / "b"), nebo None."""
        return self.p.get("staff") if self.has_staff else None

    @property
    def hands_free(self) -> bool:
        """Nedrží hůl ani žádný předmět (gesta pak hrají oběma rukama)."""
        return self.staff_hand is None and not self._held

    def free_hand(self) -> str:
        """Ruka pro gesto: ta, která nedrží hůl ani předmět. Kdo má obě volné, má svou oblíbenou podle seedu."""
        staff = self.staff_hand
        order = ("b", "a") if staff == "a" or (staff is None and rand(self.seed, 23) < 0.65) else ("a", "b")
        for hand in order:
            if hand != staff and hand not in self._held:
                return hand
        return order[0]

    def item_hand(self) -> str:
        """Ruka, která nese předmět (nebo volná ruka, když nic nenese)."""
        return next(iter(self._held), None) or self.free_hand()

    @property
    def is_talking(self) -> bool:
        """Právě mluví (běží gesto talk) – podle toho reaguje posluchač."""
        return any(g.name == "talk" and 0.1 < g.t < g.length - 0.2 for g, _, _, _ in self._gestures) or any(
            name == "talk" and 0.1 < t < kw.get("length", GESTURES["talk"][1]) - 0.2 for name, t, kw in self._played)

    def _spot(self, target) -> Vector:
        """Cíl jako místo na zemi: bod, postava (kde stojí) nebo funkce, která bod vrátí."""
        if isinstance(target, Actor):
            return target.pos + target._offset
        if hasattr(target, "where"):
            return target.where()
        if callable(target):
            target = target()
        return Vector(target)

    def point_of(self, target) -> Vector:
        """Cíl jako bod pohledu nebo dosahu: bod, postava (její hlava) nebo funkce."""
        if isinstance(target, Actor):
            return target.head_world()
        if hasattr(target, "where"):
            return target.where()
        if callable(target):
            target = target()
        return Vector(target)

    def aim(self, target, hand: str = "b", reach: float = 0.94, exact: bool = False) -> Vector:
        """Bod, kam má sáhnout ruka: ve směru cíle na daný díl délky paže; exact = přímo cíl, je-li na dosah."""
        if isinstance(target, Actor) and exact:
            goal = target.hand_world(hand) if target._world else target.chest_world()
        else:
            goal = self.point_of(target)
        shoulder = self.shoulder_world(hand)
        d = goal - shoulder
        far = sum(self.arm_len) * self.unit * reach
        if d.length < 1e-5 or (exact and d.length <= far):
            return goal
        return shoulder + d.normalized() * far

    def side_of(self, target) -> float:
        """Na které straně je cíl: -1 (u ruky b) až 1 (u ruky a)."""
        d = (self.point_of(target) - self.pos).xy
        if d.length < 1e-5:
            return 0.0
        a = math.radians(self.yaw)
        return clamp(d.normalized().dot(Vector((-math.sin(a), math.cos(a)))) * 1.5, -1, 1)

    def lowness(self, target) -> float:
        """Jak nízko je cíl: 0 = ve výši hrudi a výš, 1 = na zemi."""
        z = self.point_of(target).z - (self._here.z if self._here is not None else self.pos.z)
        return clamp(1.0 - z / (0.85 * self.size))

    def stretch(self, target, hand: str = "b") -> float:
        """Jak moc se musí tělo za bodem natáhnout: 0 = ruka na něj dosáhne z místa, 1 = je o půl metru dál."""
        far = (self.point_of(target) - self.shoulder_world(hand)).length
        return clamp((far - 0.85 * sum(self.arm_len) * self.unit) / (0.5 * self.size))

    def front_point(self, forward: float, up: float) -> Vector:
        """Bod před postavou (metry dopředu a nahoru, krát velikost postavy)."""
        a = math.radians(self.yaw)
        base = self._here if self._here is not None else self.pos
        return base + Vector((math.cos(a) * forward, math.sin(a) * forward, up)) * self.size

    def body_point(self, x: float, y: float, z: float) -> Vector:
        """Bod u těla v místních jednotkách návrhu (x k ruce a, -y dopředu, z od země): opasek, kapsa, hrudník."""
        a = math.radians(self.yaw)
        base = self._here if self._here is not None else self.pos
        return base + Vector((-math.sin(a) * x - math.cos(a) * y, math.cos(a) * x - math.sin(a) * y, z)) * self.unit

    # ---- rozvrh: spuštění a běh akcí -------------------------------------------------------------
    def _run_plan(self, now: float, dt: float):
        base, layers = {}, []
        self._contact = None
        for act in self._plan:
            if act.t > now + 1e-6:
                break
            if not act.started:
                act.started, act.started_at = True, now
                self._start(act, now)
        post = self._posture
        if post["to"]:
            w = smoothstep(0.0, 1.0, (now - post["t0"]) / post["len"])
            for name, goal in post["to"].items():
                base[name] = lerp(post["from"].get(name, 0.0), goal, w)
            if post["seat"] is not None:
                base["seat"] = post["seat"]
        if self._expr is not None and not (self._expr[1] is not None and now > self._expr[1]):
            base.update(self._expr[0])
        if self._fresh:                              # póza zadaná spolu s přemístěním platí rovnou, bez náběhu
            for item in self._poses:
                if item[2] is not None and item[2] <= now + item[3] + 1e-6:
                    item[2] = now - 1.0
                elif now - item[1] < 1e-6:
                    item[1] = now - item[3]
        self._poses = [item for item in self._poses if item[2] is None or now <= item[2]]
        for kw, t0, end, blend in self._poses:       # póza z rozvrhu je vrstva: najede a odjede plynule
            w = smoothstep(0.0, blend, now - t0) * (1.0 if end is None else 1.0 - smoothstep(end - blend, end, now))
            layer = {}
            for key, value in kw.items():
                if key in ("arm_a", "arm_b", "wrist_a", "wrist_b"):
                    layer[key] = (value, 1.0)
                elif isinstance(value, (str, bool)) or DEFAULTS.get(key) in (0.0, (0.0, 0.0)):
                    layer[key] = value
                else:
                    base[key] = value
            layers.append((layer, w, "pose"))
        if self._watch is None and self._watch_state is not None:
            self._watch = self._watch_state
        alive = []
        for item in self._gestures:
            g, t0, group, fade = item
            g.t = now - t0
            w = 1.0 if fade is None else 1.0 - smoothstep(0.0, 0.28, now - fade)
            if g.t > g.length or w <= 0.0:
                continue
            alive.append(item)
            self._item_hook(g)
            layers.append((GESTURES[g.name][0](g), w, g.name))
        self._gestures = alive
        for name, t, kw in self._played:
            fn, default, _ = GESTURES[name]
            key = (name, repr(sorted((k, repr(v)) for k, v in kw.items())))
            g = self._instant.get(key)
            if g is None:
                kw2 = dict(kw)
                g = self._instant[key] = Gesture(name, kw2.pop("length", default), kw2.pop("strength", 1.0),
                                                 self.seed * 7919 + len(self._instant) * 31 + 5, self, kw2)
            g.t = t
            if 0.0 <= t <= g.length:
                self._item_hook(g)
                layers.append((fn(g), 1.0, name))
        if not self._placed:
            self._drive_step(dt)
        if self._kick is not None:
            k = self._kick
            x = now - k["t0"]
            end = 0.3 if k["recover"] else 1.0
            amount = spline(x, k.get("keys") or [(0, 0), (0.28, 1.0), (0.5, 1.04), (1.3, end)], free=False)
            self._offset = k["base"] + k["dir"] * (k["dist"] * amount)
            if x > k.get("len", 1.3):
                self._kick = None
        if not self._faced and self._turn is not None and (self._drive is None or self._drive["face"] != "path"):
            self._face_to(self._turn)
        return base, layers

    def _item_hook(self, g: Gesture) -> None:
        """Okamžik, kdy gesto předmět uchopí, položí, předá nebo schová (časy jsou v motion.ITEM_HOOKS)."""
        touch.hook(self, g, g.t, {"pick_up": motion.PICK_GRAB, "put_down": motion.PUT_AT, "give": motion.GIVE_AT,
                                  "stow": motion.STOW_AT, "reach": motion.reach_grab},
                   {name: GESTURES[name][1] for name in motion.ITEM_HOOKS})

    def _begin(self, kind: str, now: float, kw: dict, strength: float = 1.0, length: float | None = None, salt: float = 0.0):
        """Spustí gesto z knihovny: gesto téže skupiny, které ještě běží, se prolne do nového."""
        fn, default, group = GESTURES[kind]
        if kind == "reach":
            group = "reach_" + kw.get("hand", "b")
        for item in self._gestures:
            if item[2] == group and item[3] is None:
                item[3] = now
        if kind in ("put_down", "give", "stow"):                 # gesta s předmětem hraje ruka, která ho nese
            kw.setdefault("hand", self.item_hand())
        g = Gesture(kind, default if length is None else length, strength,
                    self.seed * 7919 + len(self._keys) * 131 + int(salt * 97), self, kw)
        self._gestures.append([g, now, group, None])
        return g

    def _face_to(self, target) -> None:
        if isinstance(target, (int, float)):
            self.facing = float(target)
            return
        d = self._spot(target) - (self.pos + self._offset)
        if d.xy.length > 1e-3:
            self.facing = math.degrees(math.atan2(d.y, d.x))

    def _start(self, act: _Action, now: float) -> None:
        kind, args, kw = act.kind, act.args, dict(act.kw)
        if kind in ("walk_to", "run_to", "step"):
            self.pos = self.pos + self._offset
            self._offset, self._kick = Vector((0.0, 0.0, 0.0)), None
            face = kw.get("face", "path")
            if kind == "step":
                move = args[0] if isinstance(args[0], (tuple, list)) else (args[0], 0.0)
                a = math.radians(self.yaw)
                fwd, left = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
                points, face = [self.pos + (fwd * move[0] + left * move[1]) * self.size], kw.get("face", "keep")
            else:
                goal = args[0]
                many = isinstance(goal, (list, tuple)) and len(goal) > 0 and not isinstance(goal[0], (int, float))
                points = [self._spot(p) for p in goal] if many else [self._spot(goal)]
            speed = kw.get("speed", (2.8 if kind == "run_to" else 0.72 if kind == "step" else 1.0) * math.sqrt(self.size) * self.persona.get("pace", 1.0))
            first = points[0] - self.pos
            start_dir = first.xy.normalized() if first.xy.length > 1e-4 else Vector((1.0, 0.0))
            self._drive = {"points": points, "i": 0, "speed": speed, "face": face, "then": kw.get("then"),
                           "v": min(self._vel.length, 1.6 * speed + 1.2), "dir": self._vel.normalized() if self._vel.length > 0.6 else start_dir, "from": self.pos.copy(), "hold": 0.0}
            if kind == "step" and kw.get("prepare", True):          # úkrok: nejdřív přenese váhu, teprve pak vykročí
                travel = first.xy.length / max(0.05, speed)
                self._drive["hold"] = 0.34 * math.sqrt(self.size)
                self._begin("shift_weight", now, {"move": tuple(move), "hold": self._drive["hold"], "travel": travel},
                            length=self._drive["hold"] + travel + 0.75, salt=act.t)
            elif kind != "step" and self._drive["v"] < 0.15 and kw.get("prepare", True):
                hold = 0.22 / self.energy
                self._drive["hold"] = hold
                self._begin("shift_weight", now, {"move": (0.32, 0.15), "hold": hold, "travel": 0.5},
                            length=hold + 1.0, salt=act.t)
            if face == "path":
                self._turn = None
            elif face != "keep":
                self._turn = face
        elif kind == "turn_to":
            self._turn = args[0]
        elif kind == "place":
            self.pos = self._spot(args[0])
            self._offset, self._kick, self._drive = Vector((0.0, 0.0, 0.0)), None, None
            facing = args[1] if len(args) > 1 else kw.get("facing")
            if facing is not None:
                self.facing, self._turn = float(facing), None
            self._fresh = True
        elif kind == "stop":
            self._drive = None
        elif kind == "drop":
            hands = [kw["hand"]] if "hand" in kw else list(self._held)
            for hand in hands:
                if hand in self._held:
                    self._held[hand].release()
        elif kind == "ride":
            self.ride(args[0] if args else None, **kw)
        elif kind in POSTURES and self._fall and not self._fall.get("up"):
            self._fall_end(kind, now, kw)
        elif kind in POSTURES:
            post = self._posture
            current = {name: lerp(post["from"].get(name, 0.0), goal, smoothstep(0.0, 1.0, (now - post["t0"]) / post["len"]))
                       for name, goal in post["to"].items()}
            goal = {"sit": 0.0, "kneel": 0.0, "crouch": 0.0, "lie": 0.0}
            if kind != "stand":
                goal[kind] = float(kw.get("amount", 1.0))
            was = max(current, key=lambda n: abs(current[n] - goal[n])) if current else kind
            default = {"sit": 1.2, "kneel": 1.1, "crouch": 0.7, "lie": 2.4}[kind if kind != "stand" else was]
            if "lie" in (kind, was) and kind != was:
                default = 3.2 if kind == "lie" else 3.0
            post.update({"from": current, "to": goal, "t0": now, "len": max(0.1, kw.get("length", default))})
            if "lie" in (kind, was):
                # Leh a vstávání: via="hip" jde přes bok (−1/+1 = strana), "back" rovně; dítě chodí přes bok samo od sebe.
                # Nejdřív se podívá, kam dá ruku, teprve pak tam přenese váhu.
                free = -1.0 if self.staff_hand == "a" else 1.0 if self.staff_hand == "b" else (1.0 if rand(self.seed, 73) > 0.5 else -1.0)
                via = kw.get("via", "hip" if self.energy > 1.15 else "back")
                post.update(via=free if via == "hip" else 0.0 if via == "back" else float(via), look=free)
            if kind == "sit":
                post["seat"] = kw.get("seat")
            if kind == "kneel":
                post["kside"] = 1 if kw.get("side", "b") == "a" else -1
        elif kind == "watch":
            self._watch_state = args[0] if args else None
        elif kind == "expression":
            length = kw.pop("length", None)
            self._expr = (kw, None if length is None else now + length) if kw else None
        elif kind == "pose":
            length, blend = kw.pop("length", None), max(0.05, kw.pop("blend", 0.4))
            for item in self._poses:                              # dosavadní pózy odjedou, nová najede
                if item[2] is None or item[2] > now + item[3]:
                    item[2] = now + item[3]
            if kw:
                self._poses.append([kw, now, None if length is None else now + max(length, 2 * blend), blend])
        else:
            fn, default, group = GESTURES[kind]
            if kind in motion.TARGETED and args:
                kw.setdefault("target", args[0])
                args = args[1:]
            strength = kw.pop("strength", args[0] if args else 1.0)
            length = kw.pop("length", default)
            self._begin(kind, now, kw, strength, length, act.t)
            if kind == "give" and isinstance(kw.get("target"), Actor):       # příjemce si pro předmět sám sáhne
                kw["target"]._begin("take", now, {"target": self, "hand": kw.get("to", "b"), "from": kw.get("hand", "b")},
                                    length=length, salt=act.t)
            self._dance = None
            if kind == "cast":
                self._cast_steps(now, kw, length)
            if kind in ("hit", "fall"):
                source = kw.get("target", kw.get("source"))
                a = math.radians(self.yaw)
                away = -Vector((math.cos(a), math.sin(a), 0.0))
                if source is not None:
                    d = (self.pos + self._offset) - self._spot(source)
                    if d.xy.length > 1e-3:
                        away = Vector((d.x, d.y, 0.0)).normalized()
                    kw.setdefault("side", clamp(-away.dot(Vector((-math.sin(a), math.cos(a), 0.0))) * 1.4, -1, 1))
                self._kick = {"t0": now, "dir": away, "dist": kw.get("back", 0.36) * strength * self.size,
                              "recover": kw.get("recover", False), "base": self._offset.copy()}
                if kind == "fall":
                    # Padá na volnou ruku, hůl odletí na druhou stranu. Tělo se přitom dotočí proti ráně, ať dopadne na záda.
                    sign = kw.get("sign") or (-1 if self.staff_hand == "a" else 1 if self.staff_hand == "b" else 1 if rand(self.seed, 71) > 0.5 else -1)
                    self._gestures[-1][0].kw["sign"] = sign
                    self._fall = {"t0": now, "sign": sign, "mode": "fall", "frame": None, "said": set()}
                    self._kick.update(dist=0.5 * strength * self.size, recover=False, keys=[(0, 0), (0.12, 0.2), (0.42, 0.88), (0.75, 1.0)])
                    self._drive, self._turn = None, math.degrees(math.atan2(-away.y, -away.x))

    def _cast_steps(self, now: float, kw: dict, length: float) -> None:
        """Kroky kouzla ve stoje: chodidla dostanou cíle ve světě, tělo se nad nimi posune (motion.CAST_STEPS)."""
        plan = motion.CAST_STEPS[kw.get("form", "quick")]
        if kw.get("target") is not None:
            d = self.point_of(kw["target"]) - (self.pos + self._offset)
            if d.xy.length > 0.2:
                self._turn = math.degrees(math.atan2(d.y, d.x))
        if self._drive is not None or any(self._posture["to"].values()) or not kw.get("steps", True):
            return
        a = math.radians(self.yaw if self._turn is None else self._turn)
        fwd, left = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
        rear = -1 if (self.staff_hand or "a") == "b" else 1            # vzadu je noha na straně hole
        base, u = (self.pos + self._offset).xy, self.unit
        k = self.dims["hips"] / 46.0
        steps = []
        for x0, x1, which, ahead, wide, yaw, lift in plan["feet"]:
            side = rear if which == "rear" else -rear
            at = base + (fwd.xy * (ahead * k) + left.xy * (side * wide)) * u
            steps.append([now + x0 * length, side, at, math.degrees(a) + side * yaw, (x1 - x0) * length, lift])
        self._dance = {"steps": steps, "end": now + length, "goal": {}}
        self._kick = {"t0": now, "dir": fwd, "dist": k * u, "recover": False, "base": self._offset.copy(), "len": length,
                      "keys": [(x * length, v) for x, v in plan["body"]]}

    def _drive_step(self, dt: float) -> None:
        """Chůze k cíli: omezené zrychlení, oblouky v zatáčkách, dojezd přesně do bodu."""
        d = self._drive
        if d is None:
            return
        if d.get("hold", 0.0) > 0.0:                      # předjímání: tělo se nejdřív nachystá
            d["hold"] -= dt
            return
        pts, i = d["points"], d["i"]
        to = (pts[i] - self.pos).xy
        dist = to.length
        last = i == len(pts) - 1
        rest = dist + sum((pts[k + 1] - pts[k]).xy.length for k in range(i, len(pts) - 1))
        acc, dec = 2.4 * self.size ** 0.5, 2.0 * self.size ** 0.5
        want_v = min(d["speed"], math.sqrt(2 * dec * max(0.0, rest)) + 0.05)
        desired = to / dist if dist > 1e-5 else d["dir"]
        if d["face"] == "path":
            heading = math.degrees(math.atan2(desired.y, desired.x))
            if d["v"] < 0.5:                          # cíl za zády: nejdřív se otoč, pak vyraz
                want_v *= smoothstep(115.0, 45.0, abs(wrap(heading - self.yaw)))
            if d["v"] < 0.15:
                self.facing = heading
        angle = math.atan2(d["dir"].x * desired.y - d["dir"].y * desired.x, d["dir"].dot(desired))
        limit = math.radians(lerp(420.0, 150.0, clamp(d["v"] / 1.4))) * dt
        turn = clamp(angle, -limit, limit)
        c, s = math.cos(turn), math.sin(turn)
        d["dir"] = Vector((d["dir"].x * c - d["dir"].y * s, d["dir"].x * s + d["dir"].y * c))
        d["v"] += clamp(want_v - d["v"], -dec * 1.6 * dt, acc * dt)
        step = d["v"] * dt
        if last and (dist <= step * 1.05 or dist < 0.012):
            self.pos = pts[i].copy()
            self._drive = None
            if d["then"] is not None:
                self._turn = d["then"]
            return
        if not last and dist < max(0.3 * self.size, step * 1.5):
            d["i"] += 1
        move = d["dir"] * step
        z = lerp(self.pos.z, pts[i].z, clamp(step / max(step, dist)))
        self.pos = Vector((self.pos.x + move.x, self.pos.y + move.y, z))
        if d["face"] == "path" and d["v"] > 0.15:
            self.facing = math.degrees(math.atan2(d["dir"].y, d["dir"].x))

    # ---- chodidla --------------------------------------------------------------------------------
    def _home(self, side: int, at: Vector, yaw: float, movek: float):
        """Kde má chodidlo stát, když tělo stojí v bodě at a je otočené o yaw (svět)."""
        st = self._stance
        lx, ly, splay = side * lerp(7.0, 4.6, movek), -side * st["stride"] * 0.5, side * 5.0
        if st["kneel"]:
            if side == st["kside"]:
                lx, ly, splay = side * 6.5, ly + KNEEL_BACK, 0.0
            else:
                ly -= 10.0
        splay += side * 14.0 * st["lie"]
        a = math.radians(yaw)
        fwd, left = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        return at + (left * lx - fwd * ly) * self.unit, yaw + splay

    def _swing(self, foot: _Foot, dur: float, lift: float, mode: str) -> None:
        foot.planted, foot.u, foot.dur, foot.lift, foot.mode = False, 0.0, max(0.12, dur), lift, mode
        foot.from_pos, foot.from_yaw, foot.from_pitch, foot.from_h = foot.pos.copy(), foot.yaw, foot.pitch, foot.h
        foot.goal = foot.raw = None

    def _feet_step(self, stage: kit.Stage, here: Vector, dt: float, now: float, reset: bool, hop: float) -> None:
        u, vel, rate = self.unit, self._vel, self._yaw_v
        xy = here.xy
        st = self._stance
        tsize = math.sqrt(self.size)
        vn = vel.length / tsize
        dance = self._dance
        if dance and (now > dance["end"] or self._drive is not None or st["loose"] or st["kneel"] or reset):
            dance = self._dance = None
        blocked = st["loose"] or st["kneel"] or dance is not None
        self._moving = (not blocked) and vn > (0.14 if self._moving else 0.24)
        target_k = smoothstep(0.15, 0.6, vn) if self._moving else 0.0
        self._movek += (target_k - self._movek) * min(1.0, dt * 8)
        self._runk = runk = smoothstep(1.4, 1.75, vn) if dance is None else 0.0     # výpad při kouzle není běh
        movek = self._movek
        if reset:
            for foot in self.feet.values():
                foot.pos, foot.yaw = self._home(foot.side, xy, self.yaw, movek)
                foot.planted, foot.h, foot.pitch = True, 0.0, 0.0
            self._clock, self._moving, self._landed = 0.0, False, now
        # Chůze škáluje s délkou nohou, běh méně: dospělý asi 2,6 a dítě 2,9 kroku za vteřinu (rychleji by jen cupitalo).
        cadence = lerp((1.5 + 0.5 * vn) / tsize, (2.55 + 0.2 * (vn - 2.0)) / math.sqrt(tsize), runk)
        period = 1.0 / cadence
        # Kratší opora při rychlé chůzi před zatáčkou. Nesnaží se udržet patu za dosahem kyčle.
        turn_load = smoothstep(55, 140, abs(rate)) * smoothstep(.7, 1.15, vn)
        period *= 1 - .16 * turn_load * (1 - runk)
        swing = period * lerp(.78, 1.48, runk)
        ahead = lerp(period * 0.5, (2 * period - swing) * 0.5, runk)
        self._step_period = period
        feet = self.feet
        if self._moving:
            if not self._was.get("moving"):
                back = {s: (feet[s].pos - xy).dot(vel) for s in (1, -1)}
                a = math.radians(self.yaw)
                lateral = vel.dot(Vector((-math.sin(a), math.cos(a))))
                air = [f for f in feet.values() if not f.planted]
                if air:                                 # rozdělané přešlápnutí doběhne jako první krok chůze
                    for f in air:
                        f.mode = "gait"
                    self._next = -air[0].side
                elif now - self._landed < 0.25 and self._last_side:
                    self._next = -self._last_side       # právě došlápla jedna noha: vykročí druhá
                elif abs(back[1] - back[-1]) > 0.02 * vel.length:
                    self._next = 1 if back[1] < back[-1] else -1
                elif abs(lateral) > 0.3 * vel.length:
                    self._next = 1 if lateral > 0 else -1
                else:
                    self._next = 1 if rand(int(now * 10), self.seed) > 0.5 else -1
                self._clock = period
            self._clock += dt
            foot, other = feet[self._next], feet[-self._next]
            if vel.length > 1e-4 and foot.planted and (other.planted or runk > 0.5):      # noha zůstala moc vzadu: vykročí hned
                lag = (xy - foot.pos).dot(vel) / vel.length
                if lag > 0.49 * vel.length * (2 * period - swing) + 0.04 * self.size:
                    self._clock = max(self._clock, period)
            if self._clock >= period and foot.planted and (other.planted or runk > 0.5):
                self._swing(foot, swing, (lerp(4.5, 9.5, runk) + 2.0 * clamp(vn)) * min(1.0, self.dims["hips"] / 44), "gait")
                self._clock = min(self._clock - period, 0.5 * period)
                self._next = -self._next
                if foot.side == -self._staff_sign:
                    self._staff_go = swing
        else:
            self._clock = 0.0
            if dance:
                for step in [q for q in dance["steps"] if q[0] <= now + 1e-6]:
                    dance["steps"].remove(step)
                    dance["goal"][step[1]] = (step[2], step[3])
                    self._swing(feet[step[1]], step[4], step[5], "dance")
            elif all(f.planted for f in feet.values()) and now - self._landed > 0.06 * tsize:
                tol_p, tol_y = (0.3, 70.0) if st["loose"] else (0.095, 24.0)
                worst, worst_n, worst_e = None, 1.0, 0.0
                for foot in feet.values():
                    hp, hy = self._home(foot.side, xy + vel * 0.25, self.yaw + clamp(rate * 0.22, -40, 40), 0.0)
                    err = (foot.pos - hp).length
                    n = max(err / (tol_p * self.size), abs(wrap(foot.yaw - hy)) / tol_y)
                    if n > worst_n:
                        worst, worst_n, worst_e = foot, n, err
                if worst is not None:
                    far = clamp(worst_e / (0.3 * self.size))
                    self._swing(worst, (0.24 + 0.14 * far) * tsize, 3.0 + 4.5 * far, "settle")
        self._was["moving"] = self._moving
        a = math.radians(self.yaw)
        fwd, left = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        vf = vel.dot(fwd)
        half = max(8.0, vel.length * period * 0.5 / u)
        going = clamp(abs(vf) / (0.5 * tsize)) * movek
        for foot in feet.values():
            if not foot.planted:
                # Stojící noha už nestačí: letící došlápne dřív, ať se tělo od chodidla neodtrhne.
                late = feet[-foot.side]
                stretch = (late.pos - xy).length / (0.62 * self.dims["hips"] * u) if late.planted and foot.mode != "dance" else 0.0
                foot.u += dt / foot.dur * (1.0 + 1.6 * smoothstep(0.95, 1.25, stretch) * (1 - runk))
                rem = max(0.0, 1.0 - foot.u) * foot.dur
                if foot.mode == "dance" and dance:
                    tp, ty = dance["goal"][foot.side]
                elif foot.mode == "gait":
                    # běžec chodidlo před dopadem stahuje pod sebe, nenatahuje ho daleko dopředu
                    tp, ty = self._home(foot.side, xy + vel * (rem * (1 - 0.5 * runk) + ahead), self.yaw + clamp(rate * rem, -50, 50), movek)
                else:
                    tp, ty = self._home(foot.side, xy + vel * (rem + 0.12), self.yaw + clamp(rate * (rem + 0.2), -55, 55), 0.0)
                if foot.raw is not None and (tp - foot.raw).length > 0.1 * self.size + 2.0 * vel.length * dt:
                    # cíl kroku uskočil (začal klek, tělo se jinak postavilo): krok se dokončí z místa, kde noha je
                    foot.from_pos, foot.from_yaw, foot.from_pitch, foot.from_h = foot.pos.copy(), foot.yaw, foot.pitch, foot.h
                    foot.u, foot.dur, foot.goal = 0.0, max(0.6 * foot.dur, 0.24 * tsize), None
                foot.raw = tp
                foot.goal = tp if foot.goal is None else foot.goal.lerp(tp, 1.0 - math.exp(-dt / 0.045))
                tp = foot.goal
                if foot.u >= 1.0 - 1e-6:
                    foot.pos, foot.yaw, foot.planted, foot.h = tp, ty, True, 0.0
                    self._landed, self._last_side = now, foot.side
                    if foot.mode == "gait":
                        foot.pitch = (-11.0 if vf > 0 else 8.0) * going * (1 - runk)
                        power = clamp(lerp(0.5, 0.95, runk) + 0.12 * vn)
                    else:
                        power = 0.24 + 0.2 * clamp(foot.lift / 7.5)
                    stage.emit("step", pos=(foot.pos.x, foot.pos.y, here.z), strength=clamp(power * (0.6 + 0.4 * self.size)),
                               actor=self.tag, surface=self.surface, foot="l" if foot.side > 0 else "r",
                               run=foot.mode == "gait" and runk > 0.5)
                else:
                    x = foot.u
                    s = x * x * (3 - 2 * x)
                    if foot.mode == "gait":
                        # Sbalit patu pod tělo dřív, než se opěrná noha odlepí.
                        s = lerp(s, x + .055 * math.sin(math.tau * x), runk)
                    foot.pos = foot.from_pos.lerp(tp, s)
                    foot.yaw = foot.from_yaw + wrap(ty - foot.from_yaw) * s
                    foot.h = foot.from_h * (1 - s) + foot.lift * math.sin(math.pi * x ** 0.85)
                    p0 = foot.from_pitch
                    if foot.mode == "gait" and vf >= 0:
                        walk = spline(x, [(0, p0), (0.3, max(p0 * 0.7, 20.0 * going)), (0.78, -14.0 * going), (1, -11.0 * going)])
                        run = spline(x, [(0, p0), (.23, 53.0), (.72, -3.0), (1, 0.0)])
                        foot.pitch = lerp(walk, run, runk)
                    elif foot.mode == "gait":
                        foot.pitch = spline(x, [(0, p0), (0.4, 18.0 * going), (1, 8.0 * going)])
                    else:
                        foot.pitch = lerp(p0, self._foot_rest(foot), s) + 12.0 * math.sin(math.pi * x) * clamp(foot.lift / 6)
            d = foot.pos - xy
            lx, ly = d.dot(left) / u, -d.dot(fwd) / u
            if foot.planted:
                goal = self._foot_rest(foot)
                if dance:                         # noha zůstala za tělem: odrazí se ze špičky a pata se zvedne
                    goal = max(goal, 52.0 * smoothstep(9.0, 30.0, ly - self.p.get("shove", (0, 0))[1]))
                if self._moving and not blocked:
                    if vf >= 0:
                        goal = max(goal, 46.0 * smoothstep(0.4 * half, 1.25 * half, ly) * going)
                    else:
                        goal = min(goal, -24.0 * smoothstep(0.4 * half, 1.25 * half, -ly) * going)
                foot.pitch += clamp(goal - foot.pitch, -300.0 * dt, 300.0 * dt)
            lift = foot.h + max(0.0, hop - 1.5)
            pitch = foot.pitch + clamp(hop * 2.5, 0, 35)
            yaw_rel = wrap(foot.yaw - self.yaw)
            pivot = -7.5 if pitch >= 0 else 7.5
            foot.matrix = T(lx, ly, lift) @ rot(yaw=yaw_rel) @ T(0, pivot, 0) @ rot(pitch=pitch) @ T(0, -pivot, 0)
            foot.local = Vector((lx, ly, lift))
            foot.ankle = foot.matrix @ Vector((0.0, 2.5, self.dims["ankle"]))

    def _foot_rest(self, foot: _Foot) -> float:
        """Sklon chodidla v klidu podle postoje: v kleku je zadní noha na špičce, v lehu špičky vzhůru, v dřepu paty nahoře."""
        p, st = self.p, self._stance
        if st["kneel"] and foot.side == st["kside"]:
            return lerp(25.0, 90.0, clamp(p["kneel"]))
        return 34.0 * clamp(p["heels"]) + 20.0 * clamp(p["crouch"]) * (1 - clamp(p["lie"] * 2)) - 72.0 * smoothstep(0.62, 1.0, p["lie"])

    # ---- výpočet snímku --------------------------------------------------------------------------
    def _wob(self, name: str, target: float, omega: float, zeta: float, dt: float, limit: float, reset: bool) -> float:
        state = self._w.setdefault(name, [0.0, 0.0])
        if reset:
            state[0], state[1] = 0.0, 0.0
        else:
            state[0], state[1] = wobble(state[0], state[1], target, omega, zeta, dt)
            state[0] = clamp(state[0], -limit, limit)
        return state[0]

    def _show(self, shown: bool) -> None:
        if shown == self._shown:
            return
        self._shown = shown
        self.shadow.hide_render = not shown
        if self.sculpt:
            self.sculpt.show(shown)
            if self.tool and self.tool.holder and self.tool.holder[0] is self:
                self.tool.obj.hide_render = not shown
            return
        for obj in self._all:
            obj.hide_render = not shown
        if self.staff:
            for obj in self.staff.children:
                obj.hide_render = not shown

    def tick(self, stage: kit.Stage) -> None:
        dims, dt, now, u = self.dims, stage.dt, stage.time, self.unit
        shown = self.visible and self._set.get("alpha", 1.0) > 0.01
        self._show(shown)
        # I za střihem musí doběhnout pohon, čas gest a předání předmětů. Skryté kroky nezvučí.
        if self._ride is not None:
            self._ride.step(self, dt, self._fresh)
        base, layers = self._run_plan(now, dt)
        if not shown:
            self.yaw = self.facing
            self._fresh = True
            stage.note("actors", self.tag, {"pos": [round(v, 3) for v in self.pos], "facing": round(self.yaw, 2),
                                            "visible": False, "scale": self.size, "joints": {},
                                            "planted": {"l": False, "r": False}, "action": "hidden"})
            return
        spot = self.pos + self._offset
        ground = spot.z if self.ground is None else self.ground
        self._floor = ground + 3.0 * u
        here = Vector((spot.x, spot.y, ground))
        moved = (here - self._here).length if self._here is not None else 0.0
        teleport = self._fresh or moved > 0.5 or (stage.is_cut and moved > 0.05 + self._vel.length * dt * 1.5)
        snap = teleport  # změna objektivu sama neruší rychlost hlavy, mrknutí ani doběh látky
        if snap:
            self._blink_t0 = -9.0
            self._blink_at = now + 0.45 + 2.8 * rand(int(now * 10), self.seed)
            self._brake = -9.0
            if teleport:                          # otočka rozjetá před střihem (střih do pohybu) pokračuje dál
                self._pivot = None
        if teleport:
            self._vel = Vector((0.0, 0.0))
        else:
            self._vel += ((here - self._here).xy / dt - self._vel) * (1 - math.exp(-dt / 0.07))
        self._here = here.copy()
        tsize = math.sqrt(self.size)
        speed = self._vel.length
        if self._placed and not self._faced and self._turn is None and speed / tsize > 0.3:
            self.facing = math.degrees(math.atan2(self._vel.y, self._vel.x))   # scéna vede polohu: tělo se točí po směru
        # ---- cíle pózy: výchozí ← postoj a stavy z rozvrhu ← scéna; pak pružiny -----------------
        goal = dict(DEFAULTS)
        goal.update(base)
        goal.update(self._set)
        add, off = self._add, {}                 # add = přírůstky ze scény (jdou přes pružiny), off = vrstvy gest
        over, blends, reach, watch, watch_w = {}, [], {}, self._watch, 1.0 if self._watch is not None else 0.0
        label = None
        for pose, w, name in layers:
            if name not in ("shift_weight", "pose"):
                label = name
            for key, value in pose.items():
                if key in ("arm_a", "arm_b", "wrist_a", "wrist_b"):
                    blends.append((key, value[0], value[1] * w))
                elif key in ("reach_a", "reach_b"):
                    point, rw = Vector(value[0]), value[1] * w
                    if key in reach and rw + reach[key][1] > 1e-6:      # dvě gesta téže ruky se prolnou podle vah
                        point = reach[key][0].lerp(point, rw / (rw + reach[key][1]))
                        rw = max(rw, reach[key][1])
                    reach[key] = (point, rw)
                elif key == "watch":
                    gw = value[1] * w
                    if gw > 0.02 and (self._watch is None or gw > 0.5):
                        watch, watch_w = value[0], (gw if self._watch is None else 1.0)
                elif isinstance(value, (str, bool)):
                    if w > 0.5:
                        over[key] = value
                elif isinstance(value, tuple):
                    old = off.get(key, (0.0,) * len(value))
                    off[key] = tuple(a + b * w for a, b in zip(old, value))
                else:
                    off[key] = off.get(key, 0.0) + value * w
        # otočení těla: pohled vede, boky dojíždějí omezenou rychlostí
        err = wrap(self.facing - self.yaw)
        restaged = self._faced and stage.is_cut and abs(wrap(self.facing - self._facing_last)) > 20.0   # střih a scéna postavu přetočila
        self._facing_last = self.facing
        if not snap and abs(err) > 60 and self._pivot is None and not self._moving:
            self._pivot = (now, self.yaw, err, 0.44 + abs(err) / 235)
            self._blink(now + 0.035)
        if self._pivot:
            start, initial, arc, duration = self._pivot
            if abs(wrap(initial + arc - self.facing)) > 8 or now > start + duration + 0.15:
                self._pivot = None
        if teleport or restaged:
            turned = abs(err) > 20.0
            self.yaw, self._yaw_v, err = self.facing, 0.0, 0.0
        else:
            turned = False
            k = self._movek
            new, self._yaw_v = smooth_damp(self.yaw, self._yaw_v, self.yaw + err, lerp(0.34, 0.2, k), dt, lerp(135.0, 250.0, k))
            if self._pivot:
                # Chodidla a boky se zapojí až po očích a hlavě.
                new = initial + arc * smoother((now - start - 0.14) / duration)
                self._yaw_v = (new - self.yaw) / dt
            self.yaw = new
            err = wrap(self.facing - self.yaw)
        lead = clamp(err, -120.0, 120.0)
        springs, p = self._springs, {}
        num = {}
        for name, value in goal.items():
            if name in SMOOTH and not isinstance(value, (str, bool)) and value is not None:
                num[name] = value
        num["twist"] = num["twist"] + clamp(lead * 0.25, -24, 24)
        if self._pivot:
            num["twist"] *= smoother((now - start - 0.08) / 0.35)
        num["turn"] = num["turn"] + clamp(lead * 0.45, -52, 52) / 60.0
        num["gaze"] = (num["gaze"][0] + clamp(lead / 35.0, -1, 1), num["gaze"][1])
        for name, value in num.items():
            if name in add:
                extra = add[name]
                value = tuple(a + b for a, b in zip(value, extra)) if isinstance(value, tuple) else value + extra
            p[name] = springs.step(name, value, SMOOTH[name], dt, snap or name in self._snap_keys)
        look = (p["turn"], p["nod"], p["gaze"])  # pohled před gesty: sledování cíle ho nahradí, gesta se přičtou
        for name, value in off.items():
            if name in p:
                p[name] = tuple(a + b for a, b in zip(p[name], value)) if isinstance(value, tuple) else p[name] + value
        for name in ("eyes", "blink", "mouth", "hand_a", "hand_b", "staff", "staff_plant", "seat"):
            p[name] = over.get(name, goal[name])
        if self._ride is not None:
            self._ride.balance_pose(p)
        if self._touch or self._touch_state.get("level"):
            touch.assist(self, p, dt)
        if self._fall and self._expr is None:
            self._fall_face(p, now)
        self.p = p
        C, S, K, L = clamp(p["crouch"], 0, 1.2), clamp(p["sit"]), clamp(p["kneel"]), clamp(p["lie"])
        life = clamp(p["alive"])
        # ---- postoj nohou a kroky ----------------------------------------------------------------
        st = self._stance
        kneel_goal = goal["kneel"]                # noha ukročí hned, jak klek začne, a vrátí se v půlce vstávání
        st["kneel"] = kneel_goal > (0.15 if kneel_goal >= springs.get("kneel", 0.0) - 1e-4 else 0.5)
        st["kside"] = self._posture["kside"]
        st["lie"] = smoothstep(0.62, 1.0, L)
        st["loose"] = S > 0.4 or L > 0.25
        st["stride"] = p["stride"]
        hop = p["hop"] / u + max(0.0, spot.z - ground) / u
        was_moving = self._moving
        fallen = self._fall_tick(stage, here, now, dt, teleport) if self._fall else None
        if fallen:
            st["loose"], st["stride"], self._vel, hop = True, 0.0, self._vel * (1 - fallen["w"]), 0.0
        if fallen and not teleport:               # padajícímu vedou nohy klíče pádu
            self._moving, self._runk, self._movek = False, 0.0, self._movek * (1 - min(1.0, dt * 8))
        else:
            self._feet_step(stage, here, dt, now, teleport or turned, hop)
        if fallen:
            self._fall_feet(fallen, here)
        movek, runk = self._movek, self._runk
        feet = self.feet
        calm = (1 - movek) * life
        if was_moving and not self._moving and not teleport:      # zastavení: trup a paže ještě dojedou a usadí se
            self._brake = now
            push = 0.7 if springs.get("_vf", 0) >= 0 else -0.5
            self._w.setdefault("surge", [0.0, 0.0])[1] += 48.0 * push
            self._w.setdefault("dip", [0.0, 0.0])[1] -= 20.0 * push
        # ---- klid: dech, přenášení váhy, rozhlížení -----------------------------------------------
        settle = spline(now - self._brake, [(0, 0), (0.14, 1), (0.39, -0.38), (0.72, 0)])
        breath = math.sin(now * math.tau / ((3.0 + 0.5 * rand(1, self.seed)) / self.energy) + self.seed * 1.7) * life
        if now >= self._shift_at or teleport:
            k = int(now * 3) + self.seed * 101
            self._shift_to = (rand(k, self.seed) * 2 - 1) * (1.0 if rand(k + 1, self.seed) > 0.3 else 0.3)
            self._shift_at = now + 1.5 + 1.35 * rand(k + 2, self.seed)
        self._shift = springs.step("_shift", self._shift_to * calm * (1 - max(S, L, K)), 0.55, dt, teleport)
        if now >= self._glance_at:
            k = int(now * 5) + self.seed * 53
            away = rand(k, self.seed) > 0.45
            self._glance = ((rand(k + 1, self.seed) * 2 - 1) * 0.6, (rand(k + 2, self.seed) - 0.4) * 0.3, 1.0) if away \
                else (0.0, 0.0, 0.0)
            self._glance_at = now + (0.5 + 0.9 * rand(k + 3, self.seed) if away else 1.4 + 1.8 * rand(k + 3, self.seed))
        # ---- boky a páteř --------------------------------------------------------------------------
        squash = p["squash"]
        stand = dims["hips"]
        pz, py, px = stand - 20.0 * C - 1.3 * movek - 2.0 * runk, 5.0 * C, 0.0
        lean_auto, trunk, curl, head_curl = 20.0 * C, 0.0, 0.0, 0.0
        seat = self._seat_local(p["seat"], here)
        px, py, pz = lerp(px, seat[0], S), lerp(py, seat[1], S), lerp(pz, seat[2], S)
        lean_auto += 30.0 * math.sin(math.pi * S) ** 1.3 - 3.0 * S
        pz, py = lerp(pz, KNEEL_Z, K), py + 3.0 * K
        lean_auto += 13.0 * math.sin(math.pi * K) + 3.0 * K
        if L > 0:                                 # leh: dřep → sed na zemi → záda se pokládají článek po článku → hlava
            pz = spline(L, [(0, pz), (0.35, 17.0), (0.6, 7.5), (1, 9.5)])
            py = spline(L, [(0, py), (0.35, 8.0), (0.6, 21.0), (1, 34.5)])
            lean_auto += spline(L, [(0, 0), (0.35, 40.0), (0.6, 8.0), (1, 0)])
            trunk = spline(L, [(0, 0), (0.35, 0), (0.6, -24.0), (0.82, -68.0), (1, -90.0)])
            curl = spline(L, [(0, 0), (0.45, 0), (0.62, 12.0), (0.84, 34.0), (1, 0)])
            head_curl = spline(L, [(0, 0), (0.5, 0), (0.7, 16.0), (0.9, 30.0), (1, 0)])
            px += self._posture["via"] * spline(L, [(0, 0), (0.35, 5.0), (0.6, 7.0), (1, 0)])
        hunch = self.persona.get("hunch", 0.0) * (1 - L)      # trvale ohnutá záda; hlava se zvedne, aby se dívala před sebe
        curl += hunch
        a = math.radians(self.yaw)
        fwd, left = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        vf, vs = self._vel.dot(fwd), self._vel.dot(left)
        accel = springs.step("_vf", vf, 0.12, dt, teleport)             # zrychlení se pozná z rozdílu rychlostí
        surge = self._wob("surge", clamp((vf - accel) * 10.0, -8.0, 8.0), 9.5, 0.42, dt, 12.0, teleport)
        dip = self._wob("dip", 0.0, 10.5, 0.45, dt, 4.0, teleport)
        bank = springs.step("_bank", clamp(self._yaw_v * vf * 0.03, -5.0, 5.0) * movek, 0.2, dt, teleport)
        lean_walk = (2.5 + 2.5 * clamp(speed / tsize)) * movek * (1 - runk) + 13.0 * runk + surge
        gl, gr = feet[1], feet[-1]
        stride_now = clamp((gr.local.y - gl.local.y) / 30.0, -1.3, 1.3) * movek
        lift_l, lift_r = clamp(gl.h / max(1.0, gl.lift)), clamp(gr.h / max(1.0, gr.lift))
        sway = springs.step("_sway", -1.7 * (lift_l - lift_r) * movek + 3.0 * self._shift, 0.09, dt, teleport)
        roll_walk = springs.step("_roll", 3.6 * (lift_l - lift_r) * movek - 3.4 * self._shift, 0.09, dt, teleport)
        hips_yaw = springs.step("_hipyaw", -7.0 * stride_now, 0.07, dt, teleport)
        chest_yaw = springs.step("_chestyaw", 12.0 * stride_now * (1 + 0.5 * runk), 0.1, dt, teleport)
        # těžiště se při chůzi houpe (nejníž, když stojí obě nohy), při běhu se odráží
        bob_gait = (max(lift_l, lift_r) - 0.45) * 2.2 * movek * (1 - runk)
        # Skutečný překryv obou švihů, včetně změny kadence při brzdění.
        flight = min(lift_l, lift_r)
        bob_gait += runk * (-2.3 + 9.5 * smoothstep(0, .48, flight))
        still = life * (1 - movek) * (1 - smoothstep(0.6, 1.0, L))
        lean = p["lean"] + lean_auto + lean_walk - 2.3 * breath + self.persona.get("lean", 0) * still + 4 * settle + 2.1 * noise(now * 0.26, self.seed + 61) * still
        pz += (0.65 + 0.3 * L) * breath - 1.8 * settle
        curl += L * (3 * breath + 2 * noise(now, self.seed))
        px += sway + p["shove"][0] + 2.0 * noise(now * 0.29, self.seed + 64) * still
        py += p["shove"][1] + 3.2 * math.sin(math.radians(clamp(lean, -60, 80) * 0.75)) * (1 - S) * (1 - L)
        pz = pz * squash + p["bob"] + hop + bob_gait + dip + 6.0 * clamp(p["heels"])
        limit = (dims["thigh"] + dims["shin"]) * 0.985
        reach_z = 1e9
        for foot in feet.values():
            flat = math.hypot(foot.ankle.x - (px + foot.side * dims["hip_w"]), foot.ankle.y - py)
            reach_z = min(reach_z, foot.ankle.z + math.sqrt(max(limit * limit - flat * flat, (0.25 * limit) ** 2)) + 1.0)
        if reach_z < pz:
            pz = lerp(max(reach_z, pz - 8.0), pz, smoothstep(0.3, 0.6, L))
        pz_before = springs.get("_pz", pz)
        pz = springs.step("_pz", pz, 0.05, dt, snap)
        drop = (pz - pz_before) / dt * u
        tilt = p["tilt"] + bank + 2.4 * noise(now * 0.21, self.seed + 62) * still
        roll = self._posture["via"] * spline(L, [(0, 0), (0.28, 9.0), (0.55, 24.0), (0.8, 12.0), (1, 0)]) if L > 0 else 0.0
        tilt += roll
        twist = p["twist"] - 0.8 * roll + (0.0 if self._fresh else springs.get("_assist", 0.0)) + 2.9 * noise(now * 0.18, self.seed + 63) * still
        pelvis = T(px, py, pz) @ rot(trunk + lean * 0.25, roll_walk + tilt * 0.3, hips_yaw + twist * 0.15 + p["hips"])
        belly = pelvis @ T(0, 0, 1) @ rot(lean * 0.35 + curl * 0.45, tilt * 0.35 - roll_walk * 0.6,
                                          twist * 0.4 + chest_yaw * 0.5 - hips_yaw * 0.5)
        chest = belly @ T(0, 0, self.belly_h * squash) @ rot(lean * 0.4 + curl * 0.55, tilt * 0.35 - roll_walk * 0.6,
                                                             twist * 0.45 + chest_yaw * 0.5 - hips_yaw * 0.5)
        root = Matrix.Translation(here) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @ Matrix.Scale(u, 4)
        if fallen:
            fallen["curl"] += 2.6 * breath * fallen["w"]
            pelvis, belly, chest = self._fall_body(fallen, root, (pelvis, belly, chest), squash)
            local = pelvis.translation
            px, py, pz = local.x, local.y, local.z
        # ---- nohy ------------------------------------------------------------------------------------
        knees, legs, hips = {}, {}, {}
        fall_poles = self._fall.setdefault("poles", {}) if fallen else {}
        turned_pole = pelvis.to_3x3() @ Vector((0.0, -1.0, 0.15)) if fallen else None      # koleno padajícího míří, kam pánev
        pole_base = Vector((0.0, -1.0, 0.35 + 1.2 * smoothstep(0.5, 1.0, L)))
        kneel_w = smoothstep(0.0, 0.35, K)
        for foot in feet.values():
            hip = pelvis @ Vector((foot.side * dims["hip_w"], 0.0, -1.0))
            pole = pole_base + Vector((foot.side * 0.14, 0.0, 0.0))
            if foot.side == st["kside"] and kneel_w > 0:      # koleno klečící nohy míří k zemi (plynule, ať neskočí)
                pole = pole.lerp(Vector((foot.side * 0.1, -1.0, -0.5 * K)), kneel_w)
            if fallen:
                out3 = pelvis.to_3x3() @ Vector((foot.side * 0.16, 0.0, 0.0))
                aim = turned_pole + out3
                aim = fall_poles[foot.side] = fall_poles.get(foot.side, aim).lerp(aim, 1 - math.exp(-dt / 0.07))
                pole = pole.normalized().lerp(aim, fallen["w"])
            knee, ankle = self._leg_ik(hip, foot.ankle, pole)
            which = "a" if foot.side > 0 else "b"
            knees[which], hips[which] = (knee, ankle), hip
            front = (knee - (hip + ankle) * 0.5)
            front = front if front.length > 0.5 else Vector((0, -1, 0))
            legs[f"thigh_{which}"] = _limb(hip, knee, front)
            legs[f"shin_{which}"] = _limb(knee, ankle, front)
            legs[f"boot_{which}"] = Matrix.Translation(ankle - foot.ankle) @ foot.matrix      # bota se od nohy neodtrhne
        # ---- hlava a pohled ------------------------------------------------------------------------
        hh = dims["head"][2]
        neck_at = Vector((0.0, 1.0 - dims.get("stoop", 0.0), self.chest_h * squash + dims["neck"]))      # shrbený má hlavu před rameny
        chest_w = self._chest_w = root @ chest
        turn, nodv, gaze = look
        idle_turn = (noise(now * 0.31, self.seed + 21) * 0.1 + self._glance[0] * 0.12 * self._glance[2]) * calm
        idle_nod = (noise(now * 0.27, self.seed + 22) * 0.09 + self._glance[1] * 0.1 * self._glance[2]) * calm
        glance = springs.step("_glance", (self._glance[0] * calm, self._glance[1] * calm), 0.05, dt, snap)
        ww = springs.step("_watch_w", watch_w if watch is not None else 0.0, 0.18, dt, snap)
        if watch is not None:
            self._watch_point = self.point_of(watch)
        if self._watch_point is not None and (watch is not None or ww > 0.004):
            # Sledování cíle. Když ho scéna vypne, hlava se k poslednímu cíli dívá dál a váha ww ji plynule pustí.
            point = self._watch_point
            local = chest_w.to_3x3().inverted() @ (point - chest_w @ (neck_at + Vector((0, 0, hh / 2))))
            want_yaw = math.degrees(math.atan2(local.x, -local.y))
            want_pitch = math.degrees(math.atan2(local.z, max(1e-4, math.hypot(local.x, local.y))))
            if watch is not None:
                if self._gaze_last is not None and abs(wrap(want_yaw - self._gaze_last)) > 28.0 and not snap:
                    self._blink(now)                          # velký skok pohledu = mrknutí
                self._gaze_last = want_yaw
            else:
                self._gaze_last = None
            fresh = snap or not self._watch_live
            self._watch_live = True
            # cíl za zády: hlava se nepřehodí přes záda z ramene na rameno, ale vrátí se dopředu a přejde na druhou stranu
            ahead = 1.0 - smoothstep(110.0, 155.0, abs(want_yaw))
            aim_yaw = clamp(want_yaw, -78, 78) * 0.86 * ahead
            head_yaw = springs.step("_hyaw", aim_yaw + self._open_to_camera(chest_w, aim_yaw) * p["open"], 0.12, dt, fresh)
            head_pitch = springs.step("_hpitch", clamp(want_pitch * 0.8, -30 + 16 * movek, 32), 0.12, dt, fresh)
            eye = springs.step("_eye", (clamp((want_yaw - head_yaw) / 28.0, -1, 1),
                                        clamp((want_pitch - head_pitch) / 24.0, -1, 1)), 0.035, dt, fresh)
            # Po přemístění začne přitočení hrudníku od nuly a najede plynule (skok by v druhém snímku škubl rameny).
            assist = clamp((abs(want_yaw) - 45.0) * 0.4, 0.0, 22.0) * (1 if want_yaw > 0 else -1) * ww
            springs.step("_assist", 0.0 if self._fresh else assist, 0.2, dt, self._fresh)
            turn, nodv = lerp(turn, head_yaw / 60.0, ww), lerp(nodv, head_pitch / 26.0, ww)
            gaze = (lerp(gaze[0], eye[0], ww), lerp(gaze[1], eye[1], ww))
        else:
            self._watch_live, self._gaze_last, self._watch_point = False, None, None
            springs.step("_assist", 0.0, 0.2, dt, snap)
        if self._posture["look"] and L < 0.98:        # ohlédne se po místě, kam se opře
            glance_at = (now - self._posture["t0"]) / 0.95
            peek = math.sin(math.pi * clamp(glance_at)) ** 1.5 * (1 - self._was.get("lie", 0.0) * 0.5)
            turn, nodv = turn + 0.8 * self._posture["look"] * peek, nodv - 0.55 * peek
        turn -= chest_yaw * 0.85 / 60.0 * (1 - ww)                # hlava při chůzi nejde s rameny, dívá se dál vpřed
        gaze = (gaze[0] + glance[0] * (1 - 0.6 * ww), gaze[1] + glance[1] * (1 - 0.6 * ww))
        turn += off.get("turn", 0.0) + idle_turn * (1 - 0.7 * ww)
        nodv += off.get("nod", 0.0) + idle_nod * (1 - 0.6 * ww) + breath * 0.055
        if "gaze" in off:
            gaze = (gaze[0] + off["gaze"][0], gaze[1] + off["gaze"][1])
        gaze = (clamp(gaze[0], -1.2, 1.2), clamp(gaze[1], -1.2, 1.2))
        ahead_w = (chest_w.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized()
        base = math.degrees(math.atan2(ahead_w.y, ahead_w.x)) if ahead_w.xy.length > 0.35 else None
        if self._pivot and base is not None and ww < 0.01:
            # Oči už jsou na cíli. Hlava opisuje hladkou křivku s drobným přejezdem.
            x = (now - start) / duration
            sweep = smoother(x / 0.82) + 0.018 * (smoother(x / 0.8) - smoother((x - 0.8) / 0.25))
            turn = wrap(initial + arc * sweep - base) / 60.0 + idle_turn
        if self._head_turn is not None and not snap:
            carried = wrap(base - self._head_base) if base is not None and self._head_base is not None else 0.0
            delta, self._head_v = motion.follow_angle((turn - self._head_turn) * 60 + carried, self._head_v, dt)
            turn = self._head_turn + (delta - carried) / 60
        else:
            self._head_v = self._pitch_v = 0.0
        self._head_turn, self._head_base = turn, base
        head_pitch_total = -nodv * 26.0 - lean * 0.4 * (1 - L) + 16.0 * smoothstep(0.7, 1.0, L) + head_curl - 0.9 * hunch * (1 - 0.85 * ww)
        if self._pitch is not None and not snap:
            delta, self._pitch_v = motion.follow_angle(head_pitch_total - self._pitch, self._pitch_v, dt, 22)
            head_pitch_total = self._pitch + delta
        self._pitch = head_pitch_total
        head_m = chest @ T(*neck_at) @ rot(head_pitch_total, p["head"] + noise(now * 0.5, self.seed + 7) * 1.6 * life,
                                           turn * 60.0)
        if fallen:
            head_m = self._fall_head(fallen, chest, neck_at, head_m)
        self._head_w = root @ head_m
        self._head_inv = self._head_w.inverted()
        # ---- paže ------------------------------------------------------------------------------------
        holder = p["staff"] if self.has_staff else None
        sd, loose_staff = self._staff, self._loose_tick(stage, root, now, dt) if self._loose else None
        if loose_staff and not loose_staff["held"]:
            holder = p["staff"] = None                       # hůl leží na zemi, dokud si pro ni nesáhne
        side_goal = self._loose["side"] if self._loose else 1.0 if holder != "b" else -1.0
        if sd["side"] is None or teleport:        # rozdělaný přehmat pokračuje i přes střih
            sd["side"] = side_goal
        else:                                     # přehmat: hůl přejde z ruky do ruky za 1,9 s
            sd["side"] += clamp(side_goal - sd["side"], -dt / 0.97, dt / 0.97)
        passing = smoothstep(0.0, 0.7, 1.0 - abs(sd["side"])) if holder else 0.0
        # Přebírající ruka nejdřív uchopí tyč nad dlaní té původní; ta pak hned povolí a vrátí se k boku.
        q = 0.5 + 0.5 * sd["side"] * side_goal
        taker = "a" if side_goal > 0 else "b"
        on_rod = {w: (smoothstep(0.08, 0.42, q) if w == taker else 1.0 - smoothstep(0.53, 0.74, q)) * passing for w in "ab"}
        if passing > 0:
            on_rod[taker] = max(on_rod[taker], passing * smoothstep(0.4, 0.5, q))
        main, sign_m = ("a", 1) if sd["side"] >= 0 else ("b", -1)
        self._staff_sign = sign_m
        # Úhel hole sleduje sedání. Až když leží na zemi, dlaň smí povolit.
        lw = smoothstep(0.02, 0.62, L) if holder else 0.0
        lay_rel = smoothstep(0.64, 0.84, L) if holder else 0.0
        seat_arm = (15.0, 60.0, 5.0, 14.0)
        loose = tuple(lerp(x, y, max(S, K * 0.8)) for x, y in zip(REST, seat_arm))
        if L > 0:
            loose = spline(L, [(0, loose), (0.35, (50.0, 25.0, 10.0, 0.0)), (0.6, (-32.0, 14.0, 16.0, 0.0)),
                               (1, (6.0, 10.0, 12.0, 0.0))])
        arms, wrists = {}, {}
        chest_point = chest_w @ Vector((0.0, 0.0, self.chest_h * 0.5))
        cv = (chest_point - self._world.get("chest", chest_point)) / dt if not teleport else Vector((0.0, 0.0, 0.0))
        drag_f = self._wob("drag_f", clamp(-cv.xy.dot(fwd) * 9.0, -16, 7), 12.0, 0.45, dt, 22.0, teleport)
        drag_s = self._wob("drag_s", clamp(-cv.xy.dot(left) * 7.0, -12, 12), 12.0, 0.45, dt, 16.0, teleport)
        swing_amp = lerp(17.0, 27.0, runk) * clamp(speed / tsize + 0.3, 0.4, 1.2)
        swing = self._wob("swing", stride_now * swing_amp, 20.0, 0.55, dt, 50.0, teleport)
        for which, sign in (("a", 1), ("b", -1)):
            kind = HOLD if holder == which else (CARRY if which in self._held else REST)
            if goal[f"arm_{which}"] is None:
                target = loose if kind is REST else (lerp(HOLD, loose, lw) if kind is HOLD else CARRY)
            else:
                target = pad(goal[f"arm_{which}"])
            arm = list(springs.step(f"arm_{which}", target, SMOOTH["arm_a"], dt, snap or f"arm_{which}" in self._snap_keys))
            wrist = list(p[f"wrist_{which}"])
            busy = springs.step(f"_busy_{which}", 0.0 if goal[f"arm_{which}"] is None else 1.0, 0.1, dt, snap)
            if self.persona.get("cradle") and not holder:
                cradle = springs.step("_cradle_" + which, float(bool(self._held)), 0.15, dt, snap)
                # Dítě přidržuje knížku u hrudi z obou stran.
                tucked = (27 + 3 * breath + 3 * stride_now, 78, 3, 36)
                arm = list(lerp(arm, tucked, cradle))
                busy = max(busy, cradle * 0.9)
            for key, pose, w in blends + (self._fall_arms(fallen) if fallen else []):
                if key == f"arm_{which}":
                    arm = [lerp(x, y, w) for x, y in zip(arm, pad(pose))]
                    busy = max(busy, w)
                elif key == f"wrist_{which}":
                    wrist = [lerp(x, y, w) for x, y in zip(wrist, pose)]
            if passing > 0:
                arm = [lerp(x, y, on_rod[which]) for x, y in zip(arm, PASS)]
                busy = max(busy, on_rod[which])
            free = 1.0 - busy
            carry = 1.0 if kind is REST else (0.2 + 0.8 * lw if kind is HOLD else 0.3)   # ruka s holí či předmětem se nehoupe
            arm[0] += (-swing * sign * carry + drag_f) * free + 2.4 * breath + 8.0 * settle * free
            if kind is HOLD:
                arm[1] += 13.0 * (1 - self._plant_w) * (1 - runk) * (1 - lw) * free     # nesená hůl se zvedne ze země
            arm[1] += (lerp(6.0, 43.0, runk) * movek * carry + max(0.0, -swing * sign) * 0.5) * free \
                + noise(now * 0.4, self.seed + 30 + sign) * 2.5 * calm
            arm[2] += -drag_s * sign * free + 0.8 * breath + noise(now * 0.33, self.seed + 40 + sign) * 1.5 * calm
            arm[2] += 13 * runk * free * carry
            arms[which], wrists[which] = (arm, busy), wrist
        shrug = p["shrug"] * 3.4 + 1.65 * breath
        ik = {}
        for which in ("a", "b"):
            fresh = springs.get(f"_reach_w_{which}") < 0.02      # nové natažení začíná u svého cíle, ne u toho minulého
            rw = springs.step(f"_reach_w_{which}", 1.0 if goal[f"reach_{which}"] is not None else 0.0, 0.14, dt, snap)
            point = None
            if goal[f"reach_{which}"] is not None:
                point = Vector(springs.step(f"_reach_p_{which}", tuple(goal[f"reach_{which}"]), 0.07, dt, snap or fresh))
            elif rw > 0.001 and f"_reach_p_{which}" in springs.x:
                point = Vector(springs.get(f"_reach_p_{which}"))
            if f"reach_{which}" in reach:
                gp, gw = reach[f"reach_{which}"]
                point = gp if point is None or rw < 0.001 else point.lerp(gp, gw / max(1e-6, gw + rw))
                rw = max(rw, gw)
            ik[which] = (point, rw if point is not None else 0.0)
        if fallen:
            which, point, w = self._fall_reach(fallen)
            ik[which] = (point if ik[which][0] is None else ik[which][0].lerp(point, w), max(w, ik[which][1]))
        # opora o ruce: při lehání a vstávání ze země se dlaně opřou za tělem, při sedání a vstávání ze sedátka vedle boků
        prop_lie = spline(L, [(0, 0), (0.36, 0), (0.5, 1.0), (0.86, 1.0), (0.97, 0), (1, 0)]) if L > 0 else 0.0
        prop_sit = smoothstep(0.15, 0.65, S) * (1 - clamp(L * 3))
        for which, sign in (("b", -1), ("a", 1)):
            support = max(prop_lie, prop_sit) * (1.0 - arms[which][1])
            if which in self._held or (holder == which and prop_lie <= prop_sit):
                support = 0.0                     # ruka s předmětem se neopírá; ruka s holí se při sedání opírá o hůl
            elif holder == which:
                support *= lay_rel                # při lehání nejdřív položí hůl, teprve pak se opře
            if support <= 0.001:
                continue
            if prop_lie > prop_sit:
                spot_l = Vector((sign * (23.0 + 3.0 * rand(3, self.seed + sign)), 38.0 + (5.0 if which == "a" else 0.0), 4.2))
            else:
                spot_l = Vector((seat[0] + sign * 19.0, seat[1] - 4.0, seat[2] + 0.5))
            target = root @ spot_l
            point, rw = ik[which]
            support *= 1.0 - rw
            if support > 0.001:
                ik[which] = (target if point is None else point.lerp(target, support / (support + rw)), max(rw, support))
        # ---- hůl: hrot stojí ve světě nebo jde za rukou; hůl vede vždy od hrotu k dlani, takže nikdy neskočí -------
        staff_m, solved = None, {}
        fwd3, left3 = Vector((fwd.x, fwd.y, 0.0)), Vector((left.x, left.y, 0.0))
        if holder:
            grip = -dims["staff"][0] * u
            up3 = Vector((0.0, 0.0, 1.0))
            fk = {which: root @ self._arm_fk(self._shoulder(chest, sign, shrug, squash), arms[which][0], wrists[which], sign)[2]
                  @ Vector((0, 0, -4)) for which, sign in (("a", 1), ("b", -1)) if which == main or passing > 0}
            share = smoother(0.5 - (sd["side"] * side_goal) / 0.24)           # podíl ruky, která hůl pouští
            share = (share if taker == "b" else 1.0 - share) if passing > 0 else (1.0 if main == "a" else 0.0)   # podíl ruky a
            # Hlavice jde obloukem: ze strany dolů dopředu a na druhou stranu, takže tyč neprojde před obličejem.
            over = 1.0 - sd["side"] ** 2
            swing = _pass_swing(sd["side"])
            pass_dir = (up3 + left3 * swing[0] + fwd3 * swing[1]).normalized()
            along = {w: (8.0 if w == taker else -8.0) * u * passing for w in "ab"}
            hand_fk = fk[main] if passing <= 0 else fk["b"].lerp(fk["a"], share)
            busy = arms[main][1]
            want = p["staff_plant"]
            if want is None:
                want = busy < 0.3 and ik[main][1] < 0.3 and abs(p["staff_rot"]) + abs(p["staff_tilt"]) < 3.0 \
                    and runk < 0.5 and hop < 2.0
            want = bool(want) and passing < 0.05
            clear = sd["clear"]
            free_dir = (Matrix.Rotation(a + math.pi / 2, 3, "Z") @ (rot(p["staff_rot"], p["staff_tilt"]).to_3x3() @ up3))
            free_dir = (free_dir + clear + fwd3 * (0.09 * movek * (1 - runk))).normalized()   # nesená hůl míří lehce vpřed
            # Ruka níž než délka hole: hůl si drží směr a projede dlaní nahoru, hrot končí tam, kde její osa protne zem.
            low = max(0.0, hand_fk.z - here.z) / max(free_dir.z, 1e-4) if free_dir.z > 0 else grip
            free_tip = hand_fk - free_dir * min(grip, low)
            if self._obstacles and self._carry_over(hand_fk, free_tip) > free_tip.z + .002:
                want = False
            if loose_staff and loose_staff["mode"] == "rise":     # zvedaná hůl má hrot celou dobu na zemi
                tip = loose_staff["tip"].copy()
                sd.update(tip=tip.copy(), mode="plant", swing=None, since=now, v=Vector((0.0, 0.0, 0.0)))
                want = True
            else:
                tip = self._staff_tip(stage, here, dt, now, teleport or turned, hand_fk, want, sign_m, free_tip,
                                      0.035 if busy > 0.3 else 0.07, lw)
            rest_dir = up3 + left3 * (sign_m * math.tan(math.radians(self._staff_lean))) + fwd3 * math.tan(math.radians(3.0))
            lean_dir = up3 - left3 * (sign_m * math.tan(math.radians(3.0))) - fwd3 * math.tan(math.radians(7.0))
            rest_raw = rest_dir.lerp(lean_dir, clamp(p["staff_rest"])) + left3 * (0.45 * sway * u / grip) + fwd3 * (0.008 * breath)
            rest_dir = (rest_raw + clear).normalized()
            pivot_dir = hand_fk - tip
            pivot_dir = pivot_dir.normalized() if pivot_dir.length > 1e-5 else up3
            cap = math.sin(math.radians(STAFF_LEAN + 6.0))
            cw = springs.step("_staff_cap", 1.0 if want else 0.0, 0.1, dt, snap)     # mez povolí plynule, ne skokem
            if cw > 0.001 and (pivot_dir.z < 0 or pivot_dir.xy.length > cap):       # opřená hůl se nepoloží víc, než ruka udrží
                flat = pivot_dir.xy.normalized() * cap
                pivot_dir = pivot_dir.lerp(Vector((flat.x, flat.y, math.sqrt(1 - cap * cap))), cw).normalized()
            planted = want and not self._moving and (sd["mode"] == "plant" or sd["swing"] is not None)
            pw = springs.step("_plant", 1.0 if planted else 0.0, 0.16, dt, snap) * (1 - passing)
            self._plant_w = pw
            plan_dir = pivot_dir.lerp(rest_dir, pw).normalized()
            self._staff_clear(hand_fk, tip, plan_dir if want else free_dir, grip, pw, dt, snap, left3 * sign_m)
            if snap:                              # po střihu platí odklon od hlavy hned, ne až od dalšího snímku
                plan_dir = pivot_dir.lerp((rest_raw + sd["clear"]).normalized(), pw).normalized()
            hold = tip + plan_dir * grip
            gw = pw
            if lw > 0:
                # Sklopení kolem hrotu, který klouže po zemi vedle těla. Dlaň opisuje čtvrtkružnici.
                theta = lw * math.pi / 2
                laid_at = root @ Vector((sign_m * 31, 24, 3.2))
                laid_dir = -fwd3
                slide = root @ Vector((sign_m * 31, -STAFF_FWD - 10 * lw, 3.2 * lw))
                lay_dir = (up3 * math.cos(theta) + laid_dir * math.sin(theta)).normalized()
                lay_grip = slide + lay_dir * grip
                w = smoothstep(0, 0.19, L)
                hold = hold.lerp(lay_grip, w)
                gw = max(pw, w) * (1 - lay_rel)
            if passing > 0:
                # Dlaně svírají tyč nad sebou, u pasu před tělem. Původní ruka povolí dřív.
                cross = root @ Vector((sd["side"] * 21, -29 - 5 * over, 52 - 3 * over))
                for which in ("a", "b"):
                    if which != main:
                        old, rw = ik[which]
                        grasp = cross + pass_dir * along[which]
                        ik[which] = (grasp if old is None else old.lerp(grasp, on_rod[which]), max(rw, on_rod[which]))
                hold = hold.lerp(cross + pass_dir * along[main], passing)
                gw = max(gw, passing)
            point, rw = ik[main]
            if gw > 0.001:
                point = hold if point is None else point.lerp(hold, gw * (1 - rw))
                ik[main] = (point, max(rw, gw))
        if loose_staff:
            # Sahá po ležící holi a pak ji drží: ruka jde za tyčí, tyč za svou polohou mezi zemí a běžným držením.
            which = "a" if self._loose["side"] > 0 else "b"
            grasp = loose_staff["tip"] + loose_staff["dir"] * (-dims["staff"][0] * u)
            old, w = ik[which][0], loose_staff["reach"]
            ik[which] = (grasp if old is None else old.lerp(grasp, w), lerp(ik[which][1], 1.0, w))
        for which, sign in (("a", 1), ("b", -1)):
            solved[which] = self._arm(chest, root, which, sign, arms[which][0], wrists[which], ik[which], shrug, squash)
            self._hand_w[which] = root @ solved[which][2]
        if self._touch:
            touch.apply(self, root, chest, solved, shrug, squash, dt, snap)
        if holder:
            hands = {which: self._hand_w[which] @ Vector((0, 0, -4)) for which in ("a", "b")}
            if passing > 0:
                hands = {w: hands[w] - pass_dir * along[w] for w in hands}
            hand = hands["b"].lerp(hands["a"], share)
            real = hand - tip
            dist = real.length
            direction = real / dist if dist > 1e-5 else plan_dir
            if direction.z < 0.05:                # ruka pod hrotem: hůl zůstane aspoň vodorovně
                direction = Vector((direction.x, direction.y, 0.05)).normalized()
            # Hrot nemůže při otáčení těla dohánět ruku přes celý oblouk. Omezujeme sklon
            # výsledné tyče (včetně chyby dosahu IK), nikoli jen plán opřené hole.
            free = smoothstep(0.05, 0.55, busy) * (1 - passing)
            vertical = direction.xy
            slope = math.sin(math.radians(11 + 9 * smoothstep(0.08, 0.3, sd["clear"].length) * (1 - movek) ** 3))
            if vertical.length > slope:
                flat = vertical.normalized() * slope
                upright = Vector((flat.x, flat.y, math.sqrt(1 - slope ** 2)))
                direction = upright.lerp(direction, free).normalized()
            if passing > 0:
                direction = direction.lerp((pass_dir + sd["clear"]).normalized(), smoothstep(0.0, 0.32, 1.0 - abs(sd["side"]))).normalized()
            if lw > 0:
                direction = direction.lerp(lay_dir, smoothstep(0, 0.2, L)).normalized()
            # Po tyči lze přehmátnout níž při dřepu. Při pokládání i zvedání je hrot na podlaze.
            height = max(0, hand.z - ground)
            depth = min(grip, height / max(direction.z, 1e-4))
            if lw > 0:
                depth = lerp(depth, grip, lw)
            if passing > 0:                       # při přehmatu drží hůl níž u konce: spodek nejde do hábitu
                depth = lerp(depth, lerp(34.0, 20.0, over ** 2) * u, passing)
            if self._obstacles and direction.z > .1:
                floor_z = self._carry_over(hand, hand - direction * depth)
                depth = min(depth, max(0, (hand.z - floor_z) / direction.z))
            origin = hand + direction * (grip - depth)
            if lay_rel > 0.001:
                origin, direction = origin.lerp(laid_at, lay_rel), direction.lerp(laid_dir, lay_rel).normalized()
            origin.z = max(origin.z, ground + grip * direction.z)
            y_axis = direction.cross(left3)
            y_axis = y_axis.normalized() if y_axis.length > 1e-4 else fwd3 * -1.0
            x_axis = y_axis.cross(direction)
            staff_m = Matrix((x_axis, y_axis, direction)).transposed().to_4x4() @ Matrix.Scale(u, 4)
            staff_m.translation = origin
        if loose_staff:
            to = loose_staff["dir"]
            at = loose_staff["tip"] + to * (-dims["staff"][0] * u)
            if holder:
                at, to = at.lerp(origin, loose_staff["mix"]), to.lerp(direction, loose_staff["mix"]).normalized()
            staff_m = self._staff_matrix(at, to, left3)
            if loose_staff["done"]:
                self._loose = None
        # ---- hábit -----------------------------------------------------------------------------------
        hem_x = self._wob("hem_x", clamp(-vs / u * 0.05, -9, 9), 11.0, 0.42, dt, 13.0, teleport)
        hem_y = self._wob("hem_y", clamp(vf / u * 0.05, -9, 9), 11.0, 0.42, dt, 13.0, teleport)
        hem_yaw = self._wob("hem_yaw", clamp(-self._yaw_v * 0.07, -24, 24), 10.0, 0.4, dt, 32.0, teleport)
        self._skirt(belly, pelvis, hips, knees, Vector((hem_x, hem_y, 0.0)), hem_yaw, dt, snap, legs)
        hem_speed = math.hypot(self._w["hem_x"][1], self._w["hem_y"][1]) * u
        rustle = clamp(max(hem_speed / 0.9, abs(self._w["hem_yaw"][1]) / 170.0, abs(drop) / 1.1))
        if rustle > 0.5 and now - self._cloth_at > 0.5 and not snap:
            self._cloth_at = now
            stage.emit("cloth", pos=tuple(root @ Vector((px, py, pz * 0.5))), strength=round(rustle, 3), actor=self.tag)
        # ---- zápis do objektů --------------------------------------------------------------------------
        breathe = Matrix.Diagonal((squash ** -0.5, squash ** -0.5 * (1 + 0.045 * breath), squash * (1 + 0.016 * breath), 1.0))
        flat = Matrix.Diagonal((squash ** -0.5, squash ** -0.5, squash, 1.0))
        parts = self._parts
        parts["pelvis"].matrix_world = root @ pelvis
        parts["belly"].matrix_world = root @ belly @ flat
        parts["chest"].matrix_world = root @ chest @ breathe
        parts["neck"].matrix_world = root @ chest @ T(0, 1, self.chest_h * squash)
        head_s = 1 + (squash - 1) * 0.5
        parts["head"].matrix_world = root @ head_m @ Matrix.Diagonal((head_s ** -0.5, head_s ** -0.5, head_s, 1.0))
        grips = {}
        for which in ("a", "b"):
            up_m, fore_m, hand_m = solved[which]
            parts[f"upper_{which}"].matrix_world = root @ up_m
            parts[f"fore_{which}"].matrix_world = root @ fore_m
            shape = p[f"hand_{which}"]
            if which in self._held or (holder == which and lay_rel < 0.5 and passing < 0.5):
                shape = "fist"                    # ruka, která něco drží, zůstává sevřená
            elif passing > 0.02:
                shape = "fist" if on_rod[which] > 0.8 * passing else "open"
            open_ = springs.step(f"_open_{which}", 1.0 if shape in ("open", "palm", "point") else 0.0, 0.06, dt, snap)
            parts[f"hand_{which}"].matrix_world = root @ hand_m @ Matrix.Diagonal(
                (lerp(1.0, 0.9, open_), lerp(1.0, 0.5, open_), lerp(1.0, 1.35, open_), 1.0))
            self.thumb[which].scale = (0.55 + open_, 1.0, 0.75 + 0.25 * open_)
            grips[which] = (open_, (holder == which and lay_rel < 0.5) or (passing > 0.5 and on_rod[which] > 0.8 * passing), which in self._held)
        for name, matrix in legs.items():
            if name in parts:                         # stehno se nekreslí
                parts[name].matrix_world = root @ matrix
        self.skirt.matrix_world = root
        if self.staff:
            for obj in self.staff.children:
                obj.hide_render = staff_m is None or self.sculpt is not None
            if staff_m is not None:
                self.staff.matrix_world = staff_m
        self._face(p, gaze, now, dt, snap, life)
        if self.sculpt:
            spine = {"pelvis": pelvis, "belly": belly @ flat, "chest": chest @ breathe,
                     "head": head_m @ Matrix.Diagonal((head_s ** -0.5, head_s ** -0.5, head_s, 1.0))}
            self.sculpt.pose(root, spine, solved, legs, grips, staff_m, self._net, dt, snap)
        head_w = root @ head_m
        head_c = head_w @ Vector((0, 0, hh / 2))
        hv = (head_c - self._head_last) / dt if (self._head_last is not None and not teleport) else Vector((0.0, 0.0, 0.0))
        self._head_last = head_c.copy()
        if self.tip:
            hl = head_w.to_3x3().normalized().inverted() @ hv
            tip_p = self._wob("tip_p", clamp(hl.y * 9.0 - hl.z * 5.0, -22, 22), 11.0, 0.28, dt, 30.0, teleport)
            tip_r = self._wob("tip_r", clamp(-hl.x * 9.0, -22, 22), 11.0, 0.28, dt, 30.0, teleport)
            self.tip.rotation_euler = (math.radians(tip_p), math.radians(tip_r + noise(now * 0.8, self.seed + 3) * 2.5), 0)
        for mat in self.sculpt.mats if self.sculpt else (self.mat,):
            nodes = mat.node_tree.nodes
            nodes["flash"].inputs["Factor"].default_value = 0.5 * clamp(p["flash"])      # i při plném záblesku zůstane poznat tvář a barvy
            nodes["fade"].inputs[1].default_value = clamp(p["alpha"])
        size = clamp(1.0 - (spot.z - ground + p["hop"]) * 0.25, 0.3, 1.0) * u / 0.0135
        blob = root @ Vector((px, py * 0.6, 0.0))
        self.shadow.location = (blob.x, blob.y, ground + 0.015)
        self.shadow.scale = (size, size * (1 + L), 1)
        # ---- události těla a záznam ----------------------------------------------------------------------
        was = self._was
        if not snap:
            hips_at = tuple(root @ Vector((px, py, pz)))
            for name, value, edge, power, how in (("sit", S, 0.9, 0.5, "sit"), ("kneel", K, 0.88, 0.45, "kneel"),
                                                  ("lie", L, 0.55, 0.45, "sit"), ("lie2", L, 0.92, 0.65, "land")):
                if was.get(name, value) < edge <= value and self._fall is None:      # pád hlásí dopady sám
                    stage.emit("body", pos=hips_at, strength=power * (0.6 + 0.4 * self.size), actor=self.tag, action=how)
            if was.get("hop", 0.0) > 1.5 >= hop:
                for foot in feet.values():
                    stage.emit("step", pos=(foot.pos.x, foot.pos.y, ground), strength=clamp(0.9 * (0.6 + 0.4 * self.size)),
                               actor=self.tag, surface=self.surface, foot="l" if foot.side > 0 else "r")
        was.update({"sit": S, "kneel": K, "lie": L, "lie2": L, "hop": hop})
        world = self._world
        world["head"], world["chest"] = head_c, chest_point
        world["hips"] = root @ Vector((px, py, pz))
        for which, sign in (("a", 1), ("b", -1)):
            world["hand_" + which] = root @ solved[which][2] @ Vector((0, 0, -4))
            world["elbow_" + which] = root @ solved[which][1] @ Vector((0, 0, 0))
            world["shoulder_" + which] = root @ solved[which][0] @ Vector((0, 0, 0))
            world["foot_" + which] = Vector((feet[sign].pos.x, feet[sign].pos.y, ground + feet[sign].local.z * u))
        if staff_m is not None:
            world["staff_top"] = staff_m @ Vector((0, 0, dims["staff"][1] + 9))
            world["staff_tip"] = staff_m @ Vector((0, 0, dims["staff"][0]))
        else:
            world.pop("staff_top", None)
            world.pop("staff_tip", None)
        stepping = any(not f.planted for f in feet.values())
        if abs(self._yaw_v) > 25.0 or (stepping and abs(err) > 4.0):
            self._turn_until = now + 0.3
        if self._fall and not (fallen and fallen["w"] < 0.05):
            action = "fall" if self._fall["mode"] == "fall" else "rise"
        elif L > 0.5:
            action = "lie"
        elif S > 0.5:
            action = "sit"
        elif K > 0.5:
            action = "kneel"
        elif C > 0.5:
            action = "crouch"
        elif self._kick is not None:
            action = "hit"                        # vrávorá po zásahu: kroky nejsou chůze
        elif self._moving:
            action = "run" if runk > 0.5 else "walk"
        elif now < self._turn_until:
            action = "turn"                       # otáčí se na místě: kroky v tu chvíli nejsou chůze
        elif stepping:
            action = label or "settle"            # přešlápnutí na místě (usazení po chůzi, úkrok, rozkročení)
        else:
            action = label or "idle"
        self.action = action
        self._fresh = False
        r3 = lambda v: [round(c, 3) for c in v]
        facing_head = (head_w.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized()
        hem_dir = (root.to_3x3() @ self._sk["hem"]).normalized()
        stage.note("actors", self.tag, {
            "pos": r3(spot), "facing": round(self.yaw, 2), "visible": True, "scale": round(self.size, 3),
            "joints": {"head": r3(head_c), "chest": r3(chest_point), "hips": r3(world["hips"]),
                       "hand_l": r3(world["hand_a"]), "hand_r": r3(world["hand_b"]),
                       "foot_l": r3(world["foot_a"]), "foot_r": r3(world["foot_b"]),
                       "staff_top": r3(world["staff_top"]) if "staff_top" in world else None},
            "planted": {"l": feet[1].planted and hop < 1.5, "r": feet[-1].planted and hop < 1.5}, "action": action,
            # údaje navíc pro kontrolu: kam míří hlava a lem, kde jsou lokty a hrot hole, jak velká je hlava
            "extra": {"avoid": self._obstacles, "contact": self._contact, "teleport": teleport, "lid": round(self._lid, 3), "gaze": [round(c, 3) for c in gaze],
                      "pass": round(passing, 3), "laid": round(lw, 3), "gesture": label,
                      "knee_l": r3(root @ knees["a"][0]), "knee_r": r3(root @ knees["b"][0]),
                      "item": r3(next(iter(self._held.values())).where()) if self._held else None,
                      "touch": {("l" if w == "a" else "r"): dict(self._touch_note.get(w, {})) for w in self._touch} or None,
                      "plan_late": round(max((now - act.t for act in self._plan if act.started and
                                              getattr(act, "started_at", None) == now), default=0), 3),
                      "head_dir": [round(c, 4) for c in facing_head], "hem_dir": [round(c, 4) for c in hem_dir],
                      "elbow_l": r3(world["elbow_a"]), "elbow_r": r3(world["elbow_b"]),
                      "staff_tip": r3(world["staff_tip"]) if "staff_tip" in world else None,
                      "boot_hits": self.sculpt.boot_hits if self.sculpt else None,
                      "low": round(max(C, S, K, L), 2),    # jak hluboko je v podřepu, sedu, kleku či lehu (lem pak leží na botách)
                      "poke": round(self._poke, 2),        # o kolik noha čouhá skrz hábit
                      "head_r": round(0.5 * max(dims["head"][0], dims["head"][1]) * u, 3)}})

    # ---- pád a vstávání ------------------------------------------------------------------------------
    def _fall_end(self, kind: str, now: float, kw: dict) -> None:
        """Konec ležení po pádu: "stand" zvedne postavu přes bok do kleku, "lie" předá tělo běžnému lehu (pro assist)."""
        fall = self._fall
        rise = kind == "stand"
        fall.update(mode="rise" if rise else "lie", t1=now, k=kw.get("length", motion.RISE_LEN) / motion.RISE_LEN,
                    base=dict(fall["pose"]), glide=self._offset.copy())
        name = "kneel" if rise else "lie"
        amount = 1.0 if rise else float(kw.get("amount", 1.0))
        self._posture.update({"from": {name: amount}, "to": {**dict.fromkeys(("sit", "kneel", "crouch", "lie"), 0.0), name: amount},
                              "t0": now - 9.0, "len": 1.0, "kside": fall["sign"], "seat": None})
        self._snap_keys |= {"sit", "kneel", "crouch", "lie"}
        if self._loose:
            self._loose.update(t1=now, k=fall["k"], mode=fall["mode"])

    def _fall_tick(self, stage, here: Vector, now: float, dt: float, reset: bool) -> dict | None:
        """Póza padající, ležící nebo vstávající postavy v soustavě, která se ve chvíli ztráty opory zastavila ve světě.
        Vrací kanály motion.FALL / RISE a váhu w, s jakou platí místo běžné pózy."""
        fall, t = self._fall, now - self._fall["t0"]
        if t < motion.FALL_LOSE:
            return None
        u, sign = self.unit, fall["sign"]
        if fall["frame"] is None:
            fall["frame"] = Matrix.Translation(here) @ Matrix.Rotation(math.radians(self.yaw + 90.0), 4, "Z") @ Matrix.Scale(u, 4)
            fall["yaw"] = self.yaw
            self._turn, self.facing, self._yaw_v = None, self.yaw, 0.0
            fall["feet"] = {}
            fwd, left = self._axes_xy()
            for foot in self.feet.values():               # foot.local platí pro minulý snímek, tělo se od té doby posunulo
                d = (foot.pos - here.xy) / u
                fall["feet"]["near" if foot.side == sign else "far"] = (d.dot(left) * sign, -d.dot(fwd), foot.h, foot.pitch,
                                                                        wrap(foot.yaw - self.yaw) * sign)
            if self.has_staff and self.staff_hand:
                self._drop_staff(now)

        def say(name: str, at: float, clock: float, kind: str, where, strength: float, **info) -> None:
            if clock >= at and name not in fall["said"]:
                fall["said"].add(name)
                stage.emit(kind, pos=tuple(fall["frame"] @ Vector((where[0] * sign, where[1], where[2]))),
                           strength=round(strength * (0.6 + 0.4 * self.size), 3), actor=self.tag, **info)

        if fall["mode"] == "fall":
            pose = fall["pose"] = motion.fall_pose(t, fall["feet"])
            w = smoothstep(motion.FALL_LOSE, motion.FALL_LOSE + 0.17, t)
            say("hand", motion.FALL_HAND, t, "body", motion.FALL_CATCH, 0.45, part="hand")
            say("hip", motion.FALL_HIP, t, "body", (9, 31, 3), 0.8, part="seat")
            say("back", motion.FALL_BACK, t, "body", (12, 72, 3), 1.0, part="back")
            say("near", 1.14, t, "step", (18, 5, 0), 0.5, surface=self.surface, foot="l" if sign > 0 else "r")
            say("far", 1.27, t, "step", (-2, 1, 0), 0.6, surface=self.surface, foot="r" if sign > 0 else "l")
        elif fall["mode"] == "lie":
            pose, w = dict(fall["base"]), 1.0 - smoothstep(0.0, 0.6, now - fall["t1"])
            if w <= 0.0:
                self._fall = None
                return None
        else:
            x = (now - fall["t1"]) / fall["k"]
            pose = motion.fall_pose(x, {}, motion.RISE, fall["base"])
            w = 1.0 - smoothstep(motion.RISE_KNEEL - 0.2, motion.RISE_KNEEL + 0.15, x)
            shift = fall["frame"].to_3x3() @ Vector((0.0, motion.RISE_SHIFT, 0.0))     # postava vstane kousek dál, než stála
            self._kick, self._offset = None, fall["glide"].lerp(fall["glide"] + shift, smoothstep(0.15, 1.3, x))
            fall["home"] = smoothstep(1.35, 1.85, x)
            say("push", 1.3, x, "body", (5, 30, 10), 0.4, action="rise")
            say("knee", 1.9, x, "body", (6, 49, 1), 0.45, part="knee")
            if x >= motion.RISE_KNEEL and not fall.get("up"):
                fall["up"] = True
                self._start(_Action(now, "stand", (), {"length": (motion.RISE_LEN - motion.RISE_KNEEL) * fall["k"]}), now)
            if w <= 0.0:
                self._fall = None
                return None
        if fall["mode"] == "fall" and t > motion.FALL_REST:        # leží a rychle, mělce oddychuje; ruka na břiše se zvedá s ním
            tide = math.sin((t - motion.FALL_REST) * math.tau / 1.7) * smoothstep(motion.FALL_REST, motion.FALL_REST + 0.8, t)
            arm = pose["far_arm"]
            pose = fall["pose"] = dict(pose, curl=pose["curl"] + 2.4 * tide, pz=pose["pz"] + 0.5 * tide, head=pose["head"] + 1.8 * tide,
                                       far_arm=(arm[0] + 3.5 * tide, arm[1] - 2.0 * tide, *arm[2:]))
        return dict(pose, w=w, sign=sign, frame=fall["frame"], mode=fall["mode"], home=fall.get("home", 0.0), clock=t)

    def _fall_face(self, p: dict, now: float) -> None:
        """Tvář: při dopadu zavře oči, chvíli leží s bolestí, při vstávání zabere. Výraz ze scény (express) má přednost."""
        fall, t = self._fall, now - self._fall["t0"]
        if fall["mode"] == "fall" and t > motion.FALL_BACK - 0.08:
            p["eyes"], p["mouth"], p["blink"] = "closed" if t < motion.FALL_REST + 0.1 else "half", "frown", False
            p["brows"] = (p["brows"][0] - 0.8, p["brows"][1] + (2.6 if t < motion.FALL_REST + 0.1 else -2.0))
        elif fall["mode"] != "fall":
            x = (now - fall["t1"]) / fall["k"]
            if fall["mode"] == "rise" and x < 1.6:
                p["eyes"], p["mouth"] = "half" if x < 0.2 or 1.05 < x < 1.4 else "open", "frown"
                p["brows"] = (p["brows"][0] - 0.6, p["brows"][1] + 2.0 * smoothstep(0.1, 0.5, x))

    def _axes_xy(self) -> tuple[Vector, Vector]:
        """Směr vpřed a vlevo na zemi podle natočení postavy."""
        a = math.radians(self.yaw)
        return Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))

    def _fall_feet(self, fall: dict, here: Vector) -> None:
        fwd, left = self._axes_xy()
        for foot in self.feet.values():
            x, y, h, pitch, yaw = fall["near" if foot.side == fall["sign"] else "far"]
            at = fall["frame"] @ Vector((x * fall["sign"], y, 0.0))
            pos, yaw = at.xy, self._fall["yaw"] + yaw * fall["sign"] if self._fall else foot.yaw
            home = fall["home"] if fall["mode"] != "lie" else 1.0 - fall["w"]
            if home > 0:                          # na konci vstávání dosednou chodidla přesně tam, kde je má klek
                hp, hy = self._home(foot.side, here.xy, self.yaw, 0.0)
                pos, yaw = pos.lerp(hp, home), yaw + wrap(hy - yaw) * home
                pitch = lerp(pitch, self._foot_rest(foot), home)
            still = foot.planted and (pos - foot.pos).length < 0.002
            foot.pos, foot.yaw, foot.pitch, foot.h = pos, yaw, pitch, h
            foot.planted = still if fall["mode"] == "fall" and fall["clock"] > 0.8 else h < 0.05 and (still or home >= 1.0 or (pos - foot.pos).length < 0.002)
            d = pos - here.xy
            foot.local = Vector((d.dot(left) / self.unit, -d.dot(fwd) / self.unit, h))
            pivot = -7.5 if pitch >= 0 else 7.5
            foot.matrix = T(*foot.local) @ rot(yaw=wrap(yaw - self.yaw)) @ T(0, pivot, 0) @ rot(pitch=pitch) @ T(0, -pivot, 0)
            foot.ankle = foot.matrix @ Vector((0.0, 2.5, self.dims["ankle"]))
        self._landed = self.stage.time

    def _fall_body(self, fall: dict, root: Matrix, normal: tuple, squash: float) -> tuple:
        """Pánev, břicho a hrudník z klíčů pádu smíchané s běžnou pózou; povrch těla se opře o zem, neprojde jí."""
        m, dims = fall["sign"], self.dims
        k = dims["hips"] / 46.0                   # dítě má menší tělo, klíče jsou na dospělého
        rel = root.inverted() @ fall["frame"]
        turned = rel.to_3x3().normalized().to_4x4()
        at = rel @ Vector((fall["px"] * m, fall["py"], fall["pz"] * k))
        pelvis = Matrix.Translation(at) @ turned @ rot(yaw=fall["yaw"] * m) @ rot(pitch=fall["pitch"]) @ rot(yaw=fall["spin"] * m)
        curl, bend, twist = fall["curl"], fall["bend"] * m, fall["twist"] * m
        belly = pelvis @ T(0, 0, 1) @ rot(curl * 0.45, bend * 0.45, twist * 0.4)
        chest = belly @ T(0, 0, self.belly_h * squash) @ rot(curl * 0.55, bend * 0.55, twist * 0.6)
        tw, td, _ = dims["torso"]
        low = min((part @ Vector((sx * tw * wide, back, z))).z - r for part, wide, back, z, r in (
            (pelvis, 0.42, td * 0.36, -2.0, 2.0), (pelvis, 0.46, 0.0, 0.0, 2.0), (chest, 0.40, td * 0.36, 3.0, 2.0),
            (chest, 0.40, td * 0.36, self.chest_h - 4.0, 2.0), (chest, 0.62, 1.0, self.chest_h - 4.0, 4.0)) for sx in (-1, 1))
        lift = T(0, 0, max(0.0, 0.4 - low))
        w = smoothstep(0.0, 1.0, fall["w"])
        out = []
        for old, new in zip(normal, (lift @ pelvis, lift @ belly, lift @ chest)):
            q = old.to_quaternion().slerp(new.to_quaternion(), w).to_matrix().to_4x4()
            q.translation = old.translation.lerp(new.translation, w)
            out.append(q)
        # po smíchání ať klouby na sebe zase přesně navazují
        out[1].translation = out[0] @ Vector((0, 0, 1))
        out[2].translation = out[1] @ Vector((0, 0, self.belly_h * squash))
        return tuple(out)

    def _fall_head(self, fall: dict, chest: Matrix, neck_at: Vector, normal: Matrix) -> Matrix:
        """Hlava při pádu: švihne za tělem a o zem se opře týlem (kapuce, krempa), nezaboří se do ní."""
        m, (hw, hd, hh) = fall["sign"], self.dims["head"]
        points = [Vector((x, hd / 2 + 1.0, z)) for x in (-hw * 0.3, hw * 0.3) for z in (5.0, hh * 0.55, hh - 4.0)]
        points += [Vector((s * hw / 2, 2.0, z)) for s in (-1, 1) for z in (6.0, hh * 0.6)]
        if self.hat == "wizard":
            brim = self.dims["brim"][0] / 2
            points += [Vector((math.sin(q) * brim, math.cos(q) * brim, hh - 2.0)) for q in (-1.0, -0.5, 0.0, 0.5, 1.0)]

        def made(tuck: float) -> Matrix:
            return chest @ T(*neck_at) @ rot(fall["head"] + tuck, fall["head_roll"] * m, fall["head_turn"] * m)

        def clear(tuck: float) -> bool:
            head = made(tuck)
            return min((head @ q).z for q in points) >= 0.6

        low, high = 0.0, 60.0
        if not clear(0.0):
            for _ in range(9):
                mid = (low + high) / 2
                low, high = (low, mid) if clear(mid) else (mid, high)
            low = high
        head = made(low)
        w = smoothstep(motion.FALL_LOSE, motion.FALL_LOSE + 0.4, fall["clock"]) if fall["mode"] == "fall" else smoothstep(0.0, 1.0, fall["w"])
        q = normal.to_quaternion().slerp(head.to_quaternion(), w).to_matrix().to_4x4()
        # krk je pružný: hlava dojíždí za tělem, náraz o zem ji neškubne
        last = self._fall.get("neck")
        turned = q.to_quaternion()
        if last is not None:
            turned = last.slerp(turned, lerp(1.0, 0.5, w))
        self._fall["neck"] = turned
        q = turned.to_matrix().to_4x4()
        q.translation = head.translation
        return q

    def _fall_arms(self, fall: dict) -> list:
        near, far = ("a", "b") if fall["sign"] > 0 else ("b", "a")
        w = smoothstep(0.0, 1.0, fall["w"])
        return [(f"arm_{near}", fall["near_arm"], w), (f"arm_{far}", fall["far_arm"], w)]

    def _fall_reach(self, fall: dict) -> tuple:
        """Ruka, která tlumí pád nebo se při vstávání opírá: bod na zemi a váha dosahu."""
        m = fall["sign"]
        x, y, z = motion.FALL_CATCH if fall["mode"] == "fall" else motion.RISE_CATCH
        return "a" if m > 0 else "b", fall["frame"] @ Vector((x * m, y, z)), fall["catch"] * fall["w"]

    def _drop_staff(self, now: float) -> None:
        """Hůl vypadne z ruky: hrot zůstane skoro na místě a tyč se překlopí dozadu vedle padajícího těla."""
        u, top, tip = self.unit, self._world.get("staff_top"), self._world.get("staff_tip")
        if top is None or tip is None:
            return
        side = 1 if self.staff_hand == "a" else -1
        frame = self._fall["frame"]
        turn = frame.to_3x3().normalized()
        self._loose = {"t0": now, "side": side, "tip0": tip.copy(), "dir0": (top - tip).normalized(),
                       "tip1": frame @ Vector((side * 31.0, -8.0, 1.7)), "way": turn @ Vector((side * 0.2, 0.98, 0.0)).normalized(),
                       "lean": max(0.12, (top - tip).normalized().angle(Vector((0, 0, 1)), 0.0)), "rate": 1.9, "hits": 0,
                       "t1": None, "k": 1.0, "mode": "fall"}

    def _loose_tick(self, stage, root: Matrix, now: float, dt: float) -> dict:
        """Puštěná hůl: tyč se kácí kolem hrotu vlastní tíhou, dvakrát odskočí a zůstane ležet, dokud ji ruka nevezme."""
        s, u = self._loose, self.unit
        long = (self.dims["staff"][1] - self.dims["staff"][0]) * u
        for _ in range(4):
            if s["hits"] < 3:
                s["rate"] += 1.5 * 9.81 / long * math.sin(s["lean"]) * dt / 4
                s["lean"] += s["rate"] * dt / 4
                if s["lean"] >= math.pi / 2:
                    s["lean"], s["hits"] = math.pi / 2, s["hits"] + 1
                    if s["hits"] < 3:
                        top = s["tip1"] + s["way"] * long
                        stage.emit("staff_tap", pos=tuple(top), strength=(0.95, 0.5)[s["hits"] - 1], actor=self.tag, surface=self.surface)
                    s["rate"] = -0.24 * abs(s["rate"]) if s["hits"] < 3 else 0.0
        k = smoothstep(0.0, 0.42, now - s["t0"])
        flat = Vector((s["dir0"].x, s["dir0"].y, 0.0))
        flat = flat.normalized() if flat.length > 1e-3 else s["way"]
        way = flat.lerp(s["way"], k)
        way = way.normalized() if way.length > 0.05 else s["way"]
        if s["hits"]:
            way = s["way"]
        tip = s["tip0"].lerp(s["tip1"], k)
        tip.z += 5.0 * u * math.sin(math.pi * clamp((now - s["t0"]) / 0.42))
        x = -1.0 if s["t1"] is None else (now - s["t1"]) / s["k"]
        mode = s["mode"]
        to = (way * math.sin(s["lean"]) + Vector((0, 0, 1)) * math.cos(s["lean"])).normalized()
        out = {"tip": tip, "dir": to, "mode": mode, "held": False, "reach": 0.0, "mix": 0.0, "done": False}
        if x >= 0.0 and mode == "lie":
            w = smoothstep(0.0, 0.6, x)
            out.update(held=True, mix=w, reach=w * (1 - w), done=w >= 1.0)
        elif x >= 0.0:
            # Zvedaná hůl: hrot zůstane na zemi a přisune se k noze, tyč se napřímí a nakonec splyne s běžným držením.
            up, end = math.radians(motion.track(x, motion.RISE["staff"])), motion.RISE_KNEEL
            home = root @ Vector((s["side"] * self._staff_out, -STAFF_FWD, 0.0))
            w = smoothstep(end - 0.45, end + 0.15, x)
            out.update(held=x >= motion.RISE_GRAB, reach=smoothstep(0.1, motion.RISE_GRAB, x) * (1 - w), mix=w, done=w >= 1.0,
                       tip=tip.lerp(home, smoothstep(0.75, end, x)), dir=(way * math.cos(up) + Vector((0, 0, 1)) * math.sin(up)).normalized())
        return out

    def _staff_matrix(self, origin: Vector, direction: Vector, side: Vector) -> Matrix:
        y_axis = direction.cross(side)
        y_axis = y_axis.normalized() if y_axis.length > 1e-4 else Vector((0, 1, 0))
        m = Matrix((y_axis.cross(direction), y_axis, direction)).transposed().to_4x4() @ Matrix.Scale(self.unit, 4)
        m.translation = origin
        return m

    # ---- části výpočtu -----------------------------------------------------------------------------
    def _open_to_camera(self, chest_w: Matrix, yaw: float) -> float:
        """O kolik stupňů pootočit hlavu ke kameře, aby tvář byla ze tří čtvrtin, ne z profilu (jako to dělá herec na
        jevišti). Hlavu, která je ke kameře čelem nebo úplně zády, nechá být."""
        cam = chest_w.to_3x3().inverted() @ (self.stage.cam.matrix_world.translation - chest_w.translation)
        away = wrap(yaw - math.degrees(math.atan2(cam.x, -cam.y)))
        pull = clamp((abs(away) - 48.0) * 0.8, 0.0, 28.0) * (1.0 - smoothstep(108.0, 145.0, abs(away)))
        return clamp(yaw - math.copysign(pull, away), -78, 78) - yaw

    def _seat_local(self, seat, here: Vector):
        """Kde jsou boky vsedě (místní jednotky): podle sedátka ve světě, jinak 0,3 m vysoko těsně za postavou."""
        if seat is None:
            return 0.0, 15.0, 0.3 / self.dims["unit"] + 3.5
        d = Vector(seat) - here
        a = math.radians(self.yaw)
        lx = (-math.sin(a) * d.x + math.cos(a) * d.y) / self.unit
        ly = -(math.cos(a) * d.x + math.sin(a) * d.y) / self.unit
        return clamp(lx, -14, 14), clamp(ly, 4, 30), max(5.0, d.z / self.unit + 3.5)

    def _arm_fk(self, shoulder: Matrix, arm, wrist, sign: int):
        raise_, bend, out, roll = arm
        q = Quaternion((1, 0, 0), math.radians(-raise_)) @ Quaternion((0, 1, 0), math.radians(-out * sign)) \
            @ Quaternion((0, 0, 1), math.radians(-roll * sign))
        e = Quaternion((1, 0, 0), math.radians(-bend))
        return self._arm_chain(shoulder, (q, e), wrist, sign)

    def _arm_chain(self, shoulder: Matrix, qe, wrist, sign: int):
        q, e = qe
        upper = shoulder @ q.to_matrix().to_4x4()
        fore = upper @ T(0, 0, -self.arm_len[0]) @ e.to_matrix().to_4x4()
        hand = fore @ T(0, 0, -self.dims["fore_h"]) @ rot(-wrist[0], 0.0, wrist[1] * sign)
        return upper, fore, hand

    def _shoulder(self, chest: Matrix, sign: int, shrug: float, squash: float) -> Matrix:
        dims = self.dims
        return chest @ T(sign * (dims["torso"][0] / 2 + dims["upper"][0] / 2 - 0.5), 0, self.chest_h * squash - 4 + shrug)

    def _arm(self, chest: Matrix, root: Matrix, which: str, sign: int, arm, wrist, ik, shrug: float, squash: float):
        """Paže: úhly z pózy, případně smíchané s dosahem na bod ve světě (váha 0..1)."""
        shoulder = self._shoulder(chest, sign, shrug, squash)
        raise_, bend, out, roll = arm
        q = Quaternion((1, 0, 0), math.radians(-raise_)) @ Quaternion((0, 1, 0), math.radians(-out * sign)) \
            @ Quaternion((0, 0, 1), math.radians(-roll * sign))
        e = Quaternion((1, 0, 0), math.radians(-bend))
        qe = self._arm_ik(root, shoulder, sign, q, e, *ik)
        chain = self._arm_chain(shoulder, qe, wrist, sign)
        for _ in range(3):                                          # ruka ani předloktí nesmí do hlavy, ruka pod zem
            fix = self._clear(root @ chain[2] @ Vector((0, 0, -4)), root @ chain[1].translation)
            if fix is None:
                break
            qe = self._arm_ik(root, shoulder, sign, *qe, *fix)
            chain = self._arm_chain(shoulder, qe, wrist, sign)
        return chain

    def _clear(self, hand: Vector, fore: Vector | None = None):
        """Ruka (nebo předloktí) uvnitř hlavy či krempy, nebo ruka pod zemí: vrátí bod, kam ruku odsunout, a váhu
        (roste s hloubkou, takže nic neskočí)."""
        soft = 3.0
        if hand.z < self._floor:
            deep = (self._floor - hand.z) / self.unit
            return Vector((hand.x, hand.y, self._floor + soft * self.unit)), deep / (deep + soft)
        worst = None
        for point in ([hand] if fore is None else [hand.lerp(fore, i / 6) for i in range(7)]):
            if point is None:
                continue
            h = self._head_inv @ point
            for hx, hy, z0, z1, m in self._head_boxes:
                m += 1.5
                ways = ((h.y + hy + m, Vector((0, -1, 0))), (hx + m - abs(h.x), Vector((1 if h.x >= 0 else -1, 0, 0))),
                        (h.z - z0 + m, Vector((0, 0, -1))), (z1 + m - h.z, Vector((0, 0, 1))), (hy + m - h.y, Vector((0, 1, 0))))
                deep = min(item[0] for item in ways)
                if deep > 0 and (worst is None or deep > worst[0]):
                    # U hrany dvou stěn se směry mísí, jinak by ruka přeskočila z jedné strany hlavy na druhou.
                    share = [math.exp((deep - d) / 1.5) for d, _way in ways]
                    push = sum((way * ((d + soft) * k) for (d, way), k in zip(ways, share)), Vector((0, 0, 0))) / sum(share)
                    worst = (deep, push)
        if worst is None:
            return None
        deep, push = worst
        return hand + self._head_w.to_3x3() @ push, deep / (deep + soft)

    def _arm_ik(self, root: Matrix, shoulder: Matrix, sign: int, q: Quaternion, e: Quaternion, point, w: float):
        """Natočení ramene a lokte smíchané s dosahem na bod ve světě (váha 0..1)."""
        if point is not None and w > 0.001:
            upper, fore = self.arm_len
            local = (root @ shoulder).inverted() @ point
            far = max(1e-6, local.length)
            w *= smoothstep(3.0, 11.0, far)                             # bod těsně u ramene: směr paže by přeskakoval
            dist = clamp(far, abs(upper - fore) + 0.5, upper + fore - 0.3)
            direction = local / far
            inner = math.acos(clamp((upper ** 2 + dist ** 2 - fore ** 2) / (2 * upper * dist), -1, 1))
            pole = Vector((sign * 0.45, 1.0, -0.7))
            axis = direction.cross(pole)
            axis = axis.normalized() if axis.length > 1e-5 else Vector((1, 0, 0))
            upper_dir = Quaternion(axis, inner) @ direction
            fore_dir = (direction * dist - upper_dir * upper).normalized()
            q_ik = Vector((0, 0, -1)).rotation_difference(upper_dir)
            e_ik = q_ik.inverted() @ Vector((0, 0, -1)).rotation_difference(fore_dir)
            q, e = q.slerp(q_ik, clamp(w)), e.slerp(e_ik, clamp(w))
        return q, e

    def _leg_ik(self, hip: Vector, ankle: Vector, pole: Vector):
        """Koleno pro nohu z boku ke kotníku: ohýbá se směrem pole. Vrací (koleno, kotník na dosah)."""
        a, b = self.dims["thigh"], self.dims["shin"]
        d = ankle - hip
        far = max(1e-5, d.length)
        dist = clamp(far, abs(a - b) + 0.5, a + b - 0.05)
        direction = d / far
        along = (a * a + dist * dist - b * b) / (2 * dist)
        side = math.sqrt(max(0.0, a * a - along * along))
        perp = pole - direction * pole.dot(direction)
        perp = perp.normalized() if perp.length > 1e-5 else Vector((0, -1, 0))
        return hip + direction * along + perp * side, hip + direction * dist

    def _staff_clear(self, hand: Vector, tip: Vector, direction: Vector, grip: float, pw: float, dt: float, snap: bool,
                     out: Vector) -> None:
        """Hůl nesmí vést přes hlavu ani krempu: změří, o kolik by do nich zajela, a odkloní ji (plynule, pružinou).

        Měří se hůl bez odklonu, takže se odklon sám neovlivňuje a nekmitá. Výsledek (malý vodorovný vektor, který se
        přičte ke směru hole) platí od příštího snímku.
        """
        u = self.unit
        clean = (direction - self._staff["clear"]).normalized()
        base = (hand - clean * grip).lerp(tip, pw)
        center = self._head_w @ Vector((0.0, 0.0, self.dims["head"][2] * 0.5))
        need, best = 0.0, out
        for along in (10.0, 26.0, 42.0, 58.0, 72.0, 84.0):          # body od dlaně po krystal (jednotky nad úchopem)
            q = base + clean * (grip + along * u)
            h = self._head_inv @ q
            for hx, hy, z0, z1, m in self._head_boxes:
                if not (z0 - m - 4.0 < h.z < z1 + m + 4.0 and abs(h.x) < hx + m and abs(h.y) < hy + m):
                    continue
                away = Vector((q.x - center.x, q.y - center.y, 0.0))
                away = away.normalized() if away.length > 1e-4 else out
                local = self._head_inv.to_3x3() @ away
                local = local / max(1e-9, local.length)
                exit_ = min(((hx + m - h.x * (1 if local.x >= 0 else -1)) / max(1e-4, abs(local.x))),
                            ((hy + m - h.y * (1 if local.y >= 0 else -1)) / max(1e-4, abs(local.y))))
                lever = lerp(along, along + grip / u, pw)            # nesená hůl se točí v dlani, opřená kolem hrotu
                angle = (exit_ + 1.5) / max(8.0, lever)
                if angle > need:
                    need, best = angle, away
        target = best * min(need, 0.42)
        if need <= 0.0:
            target = self._staff_unmask(base, clean, grip, pw, center, out)
        clear = self._staff["clear"]
        if snap:
            self._staff["clear"], self._staff["clear_v"] = target, Vector((0.0, 0.0, 0.0))
            return
        if target.dot(clear) < 0.0 and clear.length > 0.03:
            # Hlava přešla na druhou stranu hole: hůl zůstane na své straně a uhne tam víc. Přehodit ji znamená
            # projet s ní přes obličej.
            target = clear.normalized() * min(0.42, max(clear.length, target.length))
        # kriticky tlumená pružina: odklon se rozjede i zastaví plynule (rychleji, když hůl do hlavy teprve najíždí)
        omega = 2.0 / (0.1 if target.length > clear.length else 0.3)
        x = omega * dt
        decay = 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x)
        offset = clear - target
        velocity = self._staff.get("clear_v") or Vector((0.0, 0.0, 0.0))
        temp = (velocity + offset * omega) * dt
        self._staff["clear_v"] = (velocity - temp * omega) * decay
        self._staff["clear"] = target + (offset + temp) * decay

    def _staff_unmask(self, base: Vector, clean: Vector, grip: float, pw: float, center: Vector, out: Vector) -> Vector:
        """Hůl mezi kamerou a obličejem: vrátí odklon (vodorovný vektor), který ji v obraze posune vedle hlavy.

        Loutka se tu staví ke kameře, jak to dělá animátor: hůl, která vede přes tvář, nakloní o pár stupňů stranou
        (opřenou víc, nesenou míň). Zezadu a když je hůl za hlavou, nedělá nic.
        """
        cam = self.stage.cam.matrix_world
        eye, axes = cam.translation, cam.to_3x3()
        right, ahead = (axes @ Vector((1.0, 0.0, 0.0))).normalized(), (axes @ Vector((0.0, 0.0, -1.0))).normalized()
        to_cam = eye - center
        depth = -to_cam.dot(ahead)
        face = (self._head_w.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized()
        if depth < 0.5 or face.dot(to_cam.normalized()) < -0.15:
            return Vector((0.0, 0.0, 0.0))
        u, hh = self.unit, self.dims["head"][2]
        radius = (0.5 * math.hypot(self.dims["head"][0], self.dims["head"][1]) * 0.8 + 2.5) * u
        side = right - Vector((0.0, 0.0, right.z))
        side = side.normalized() if side.length > 1e-4 else Vector((1.0, 0.0, 0.0))
        need, way = 0.0, side
        for along in (26.0, 42.0, 58.0, 72.0):
            q = base + clean * (grip + along * u)
            z = (self._head_inv @ q).z
            if not -2.0 < z < hh + 2.0:
                continue
            dq = (q - eye).dot(ahead)
            if dq <= 0.2 or dq > depth + 0.02:               # hůl za hlavou obličej nezakrývá
                continue
            sx = (q - eye).dot(right) * depth / dq - (center - eye).dot(right)
            if abs(sx) >= radius:
                continue
            sign = (1.0 if sx >= 0 else -1.0) if abs(sx) > 0.15 * radius else (1.0 if out.dot(side) >= 0 else -1.0)
            lever = lerp(along, along + grip / u, pw)
            angle = (radius - abs(sx)) / u / max(8.0, lever)
            if angle > need:
                need, way = angle, side * sign
        return way * min(need, lerp(0.17 + 0.13 * (1 - self._movek) ** 3, 0.27, pw))

    def _skirt(self, belly: Matrix, pelvis: Matrix, hips: dict, knees: dict, sway: Vector, hem_yaw: float, dt: float,
               reset: bool, limbs: dict) -> None:
        """Přestaví hábit. Osy každého prstence drží tělo (ne rozestup kotníků), takže se lem nepřeklápí.

        Prstenec je obdélník kolem osy hábitu; nohy ho jen vyboulí (přes nohu je látka napnutá, vedle ní povolí šikmo).
        Strana u každé nohy jde mírně za ní nahoru a dolů, vyboulení povoluje se zpožděním jako látka a lem dojíždí
        (sway, hem_yaw). Na ležících nebo sedících nohou látka shora přilehne a na zemi se rozloží.
        """
        dims = self.dims
        tw, td = dims["skirt_top"]
        bw, bd = dims["skirt_bottom"]
        cols, rings = len(SKIRT_COLS), len(SKIRT_RINGS)
        ex0 = (pelvis.to_3x3() @ Vector((1, 0, 0))).normalized()
        if self._fall and self._fall["frame"] is not None:      # pánev se přetáčí na bok, ale lem drží chodidla: nesmí se zkroutit
            ex0 = ex0.lerp(Vector((1, 0, 0)), 0.7).normalized()
        legs = []
        for which in ("a", "b"):
            knee, ankle = knees[which]
            shin = ankle - knee
            shin = shin.normalized() if shin.length > 1e-4 else Vector((0, 0, -1))
            legs.append((hips[which], knee, ankle + shin * 2.6))

        def along(leg, s: float) -> Vector:
            return leg[0].lerp(leg[1], s / 0.5) if s <= 0.5 else leg[1].lerp(leg[2], (s - 0.5) / 0.5)

        # Osa hábitu: na stojících nohou visí látka rovně z boků k lemu (pokrčené koleno ji jen vyboulí zevnitř),
        # na zvednutých stehnech (sed, dřep, klek) jde osa přes kolena.
        rise = sum(1.0 + (leg[1] - leg[0]).normalized().z for leg in legs) * 0.5
        run = self._runk
        bend = smoothstep(0.1, 0.42, rise) * (1.0 - run)      # v běhu je nahoře jen jedno stehno: látka přes ně visí
        tops, ends = (legs[0][0] + legs[1][0]) * 0.5, (legs[0][2] + legs[1][2]) * 0.5
        lean = (ends - tops).to_2d()              # v běhu chodidla odlétají dozadu, osa hábitu se ale nakloní jen málo
        if lean.length > 5.0 and bend < 1.0:
            free = lean.normalized() * (5.0 + (lean.length - 5.0) * 0.25)
            free = tops.to_2d() + free.lerp(lean, bend)
            ends = Vector((free.x, free.y, ends.z))
        ends = ends.lerp(tops, 0.2 * run)         # rozběhnutý hábit vylétne, lem je výš a nohy jsou vidět
        mids = [belly @ Vector((0, 0, 2.2))]
        for s in SKIRT_RINGS[1:]:
            mids.append(tops.lerp(ends, s).lerp((along(legs[0], s) + along(legs[1], s)) * 0.5, bend))
        # Vzorky podél stehna a lýtka: látka přes ně visí, takže koleno neproráží předek ani mezi prstenci.
        samples = [] if bend > 0.98 else [leg[i].lerp(leg[i + 1], q) for leg in legs for i, qs in
                                          ((0, (0.35, 0.55, 0.75, 0.9, 1.0)), (1, (0.15, 0.35, 0.55, 0.75, 0.95))) for q in qs]
        gaps = [SKIRT_RINGS[min(k + 1, rings - 1)] * dims["skirt_h"] - SKIRT_RINGS[k] * dims["skirt_h"] for k in range(rings)]
        state = self._sk
        if state is None or reset:
            state = self._sk = {"r": [[None] * cols for _ in range(rings)], "a": [[None, None] for _ in range(rings)],
                                "hem": Vector((1, 0, 0))}
        verts = [belly @ Vector((sx * (tw * 0.5 + 0.35), sy * (td * 0.5 + 0.35), 2.2)) for sx, sy in SKIRT_COLS]
        toes = [self.feet[side].matrix @ Vector((0.0, -3.0, z)) for side in (1, -1) for z in (1.5, 7.0)]
        lag = 1.0 if reset else 1.0 - math.exp(-dt / 0.055)
        for k in range(1, rings):
            s = SKIRT_RINGS[k]
            mid = mids[k] + sway * s ** 1.5
            normal = mids[min(k + 1, rings - 1)] - mids[k - 1]
            normal = normal.normalized() if normal.length > 1e-4 else Vector((0, 0, -1))
            if k == rings - 1:                    # u krátkých nohou při odrazu nesmí lem řídit jen poslední úsek špiček
                normal = normal.lerp((mids[k] - mids[1]).normalized(), 0.95).normalized()
            ex = ex0 - normal * ex0.dot(normal)
            ex = ex.normalized() if ex.length > 1e-4 else Vector((1, 0, 0))
            if hem_yaw:
                ex = Matrix.Rotation(math.radians(hem_yaw * s), 3, normal) @ ex
            back = ex.cross(normal)
            half_w, half_d = lerp(tw * 0.5 + 0.35, bw * 0.5, s ** 0.8), lerp(td * 0.5 + 0.35, bd * 0.5, s ** 0.8)
            points = [(along(leg, s), 7.5) for leg in legs]
            shift = [(points[0][0] - mid).dot(normal), (points[1][0] - mid).dot(normal)]
            if k == rings - 1:
                points += [(toe, 6.6) for toe in toes]
                state["hem"] = ex
            # Kde v rovině prstence jsou nohy. Noha zvednutá vysoko nad prstenec (běh) látku netlačí ven: vykoukne pod lemem.
            floor = max(shift)
            discs = []
            for center, radius in points:
                d = center - mid
                hold = 1.0 - smoothstep(9.0, 20.0, floor - d.dot(normal))
                discs.append((d.dot(ex), d.dot(back), radius, hold))
            memo = state["a"][k]
            for i in (0, 1):                      # strana u nohy jde za ní, ale lem se nakloní jen mírně (látka, ne deska)
                goal = max(shift[i], floor - lerp(3.0, 30.0, bend))
                memo[i] = goal if memo[i] is None or reset else memo[i] + (goal - memo[i]) * lag
            for n, point in enumerate(samples):
                d = point - mid
                below = d.dot(normal) - memo[2 * n // len(samples)]       # pod prstencem (+) nebo nad ním (−); pod kolenem visí látka skoro svisle
                near = 1.0 - smoothstep(0.35, 1.15, below / max(gaps[k], 1.0)) if below > 0 else 1.0 - 0.3 * smoothstep(8.0, 34.0, -below)
                if near > 0.0:
                    discs.append((d.dot(ex), d.dot(back), 7.6, near * (1.0 - bend)))
            flat = 1.0 - abs(normal.z)            # 0 = postava stojí, 1 = nohy leží vodorovně
            release = 1.0 - math.exp(-dt / (0.04 + 0.13 * s))

            def spread(base: float, need: float, outward: Vector) -> float:
                """Rozměr prstence do jedné strany: střih hábitu, nebo víc, když tam tlačí noha; shora látka přilehne."""
                if flat > 0.05 and outward.z > 0:
                    base = lerp(base, max(4.0, min(base, need + 1.5)), clamp(outward.z * flat * 1.6))
                return max(base, need)

            wide = {sx: spread(half_w, max(lerp(-half_w, sx * cx + r, h) for cx, _, r, h in discs), ex * sx) for sx in (1, -1)}
            for i, (sx, sy) in enumerate(SKIRT_COLS):
                x = sx * wide[1 if sx >= 0 else -1]
                y = 0.0
                if sy:                            # přední a zadní díl: přes nohu napnutý, vedle ní povolí šikmo zpět
                    need = max(lerp(-half_d, sy * cy + r - 0.5 * max(0.0, abs(x - cx) - 9.0), h) for cx, cy, r, h in discs)
                    y = sy * spread(half_d, need, back * sy)
                    if sx == 0 and flat > 0.05 and back.z * sy > 0:
                        y -= sy * 1.2 * flat      # mezi koleny se látka lehce prověsí
                old = state["r"][k][i]
                if old is not None and not reset:     # ven hned, zpátky se zpožděním
                    x = x if abs(x) >= abs(old[0]) else old[0] + (x - old[0]) * release
                    y = y if abs(y) >= abs(old[1]) else old[1] + (y - old[1]) * release
                state["r"][k][i] = (x, y)
                share = 0.5 + 0.5 * clamp(sx * 1.4, -1, 1)
                v = mid + ex * x + back * y + normal * (memo[0] * share + memo[1] * (1 - share))
                if v.z < 0.7:
                    v.z = 0.7
                verts.append(v)
        self._poke = self._tuck(verts, limbs, mids[-1] - mids[1], 1.0 - bend) if bend < 0.95 else 0.0
        self._net = verts
        mesh = self.skirt.data
        mesh.vertices.foreach_set("co", [c for v in verts for c in v])
        mesh.update()

    def _tuck(self, verts: list, limbs: dict, down: Vector, weight: float) -> float:
        """Kde by hrana stehna, lýtka nebo boty prorazila látku, tam ji vytlačí ven. Vrací, o kolik lýtko či bota čouhá i potom
        (v jednotkách návrhu; bota pod lemem se nepočítá). weight 0 = sed a klek, tam látku vedou osy prstenců."""
        lw, ld = self.dims["leg"]
        bw, bd, bh = self.dims["boot"]
        points = []
        for part, m in limbs.items():
            if part.startswith("boot"):
                points += [(m @ Vector((sx * bw / 2, y, z)), True) for sx in (1, -1) for y in (-bd / 2, bd / 2) for z in (bh * 0.6, bh)]
                continue
            length = self.dims["thigh" if part.startswith("thigh") else "shin"]
            shin = part.startswith("shin")
            first = 0.0 if shin else 0.3
            points += [(m @ Vector((sx * lw / 2, sy * ld / 2, -length * q)), shin and q >= 0.5) for sx in (1, 0, -1) for sy in (-1, 1)
                       for q in (first, 0.5, 0.75, 1.0)]
        n, faces = len(SKIRT_COLS), self._skirt_faces
        down, worst, start = down.normalized(), 0.0, [v.copy() for v in verts]
        for turn in range(5):
            tree, worst = BVHTree.FromPolygons(verts, faces), 0.0
            push = {}
            for p, seen in points:
                at, normal, face, _ = tree.find_nearest(p)
                if at is None or face >= n * (len(SKIRT_RINGS) - 1):
                    continue
                depth = (p - at).dot(normal)
                ring = face // n
                edge = sum(((verts[i] - p).dot(down) for i in faces[face][:2])) * 0.5
                if depth <= -0.35 or depth > 16.0 or (ring == len(SKIRT_RINGS) - 2 and edge < 0.4):
                    continue                      # uvnitř, daleko mimo (vykopnutá noha), nebo už pod lemem
                worst = max(worst, depth) if seen else worst
                out = normal - down * normal.dot(down)
                if out.length < 0.2:
                    continue
                out.normalize()
                for i in faces[face]:
                    if i >= n and push.get(i, (0.0, out))[0] < depth + 0.7:
                        push[i] = (depth + 0.7, out)
            if not push or turn == 4:
                break
            for i, (depth, out) in push.items():
                moved = verts[i] + out * depth * weight - start[i]
                if moved.length > 8.0:            # látka se vyboulí, ale nevystřelí do špičky
                    moved *= 8.0 / moved.length
                verts[i] = start[i] + moved
        return worst * weight

    def _staff_tip(self, stage, here: Vector, dt: float, now: float, reset: bool, hand: Vector, want: bool, sign: int,
                   free_tip: Vector, follow: float, laid: float = 0.0) -> Vector:
        """Hrot hole. Opřená hůl (want) stojí hrotem ve světě; nesená jde hrotem za rukou (free_tip) s malým zpožděním.

        Při stání hrot stojí vedle nohy a přenese se, když se tělo vzdálí nebo otočí. Při chůzi se hůl nese: s krokem
        protější nohy se hrot švihem opře kousek před rukou, tělo ho přejde, a jakmile se hůl nakloní o STAFF_LEAN,
        ruka ji zvedne. Hrot se vždy pohybuje spojitě (švih, pružina), režimy mění jen to, kam míří.
        """
        sd, u = self._staff, self.unit
        grip = -self.dims["staff"][0] * u
        tsize = math.sqrt(self.size)
        a = math.radians(self.yaw)
        fwd, left = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
        vel = Vector((self._vel.x, self._vel.y, 0.0))

        def home(lead: float) -> Vector:
            spin = Matrix.Rotation(math.radians(clamp(self._yaw_v * (lead + 0.1), -50, 50)), 3, "Z")
            return here + spin @ ((left * (sign * self._staff_out) + fwd * STAFF_FWD) * u) + vel * lead

        def swing(dur: float) -> None:
            sd["swing"] = {"u": 0.0, "dur": max(0.14, dur), "from": sd["tip"].copy()}

        if sd["tip"] is None or reset:
            sd.update(tip=home(0.0) if want else free_tip.copy(), mode="plant" if want else "air", swing=None,
                      v=Vector((0.0, 0.0, 0.0)), since=now)
        go, self._staff_go = self._staff_go, None
        if laid > 0:
            sd["swing"] = None
            return sd["tip"]
        mode = sd["mode"]
        turning = abs(self._yaw_v) > (STAFF_TURN * 0.45 if mode == "air" else STAFF_TURN) and not self._moving
        feet_down = all(f.planted for f in self.feet.values())
        if not want:
            mode, sd["swing"] = "air", None
        elif sd["swing"] is None:
            if mode == "plant":
                if self._moving:
                    flat = Vector((hand.x - sd["tip"].x, hand.y - sd["tip"].y, 0.0))
                    lean = math.degrees(math.atan2(flat.dot(vel.normalized()) if vel.length > 1e-4 else 0.0, grip))
                    if go is not None:
                        swing(go)
                    elif lean > STAFF_LEAN:
                        mode = "air"
                elif turning:
                    mode = "air"
                else:
                    off = (sd["tip"] - home(0.0)).length
                    if (feet_down and off > 0.10 * self.size) or off > 0.3 * self.size:
                        swing(0.3 * tsize)
            elif self._moving:
                if go is not None:
                    swing(go)
            elif not turning and (feet_down or now - sd["since"] > 0.6):
                swing(0.3 * tsize)
        if mode != sd["mode"]:
            sd["mode"], sd["since"] = mode, now
        tip = sd["tip"]
        if sd["swing"] is not None:
            sw = sd["swing"]
            rem = max(0.0, 1.0 - sw["u"] - dt / sw["dur"]) * sw["dur"]
            if self._moving and vel.length > 1e-3:               # opře se kousek před rukou a trochu stranou
                ahead = grip * math.sin(math.radians(2.0))       # skoro svisle: hůl se při chůzi naklání jen dopředu
                goal = Vector((hand.x, hand.y, 0.0)) + vel * rem + vel.normalized() * ahead + left * (sign * 1.5 * u)
            else:
                goal = home(0.1)
            goal.z = here.z
            if sw.get("raw") is not None and (goal - sw["raw"]).length > 0.1 * self.size + 2.0 * vel.length * dt:
                sw.update(u=0.0, dur=max(0.2, 0.26 * tsize), goal=None)      # cíl uskočil: švih se dokončí odsud
                sw["from"] = sd["tip"].copy()
            sw["raw"] = goal
            sw["goal"] = goal = goal if sw.get("goal") is None else sw["goal"].lerp(goal, 1.0 - math.exp(-dt / 0.06))
            sw["u"] += dt / sw["dur"]
            if sw["u"] >= 1.0 - 1e-6:
                tip, sd["swing"], sd["mode"], sd["since"] = goal, None, "plant", now
                stage.emit("staff_tap", pos=tuple(goal), strength=round(clamp(0.32 + 0.3 * self._movek), 3), actor=self.tag,
                           surface=self.surface)
            else:
                x = sw["u"]
                s = x * x * (3 - 2 * x)
                tip = sw["from"].lerp(goal, s) + Vector((0, 0, 5.0 * u * math.sin(math.pi * x)))
            sd["v"] = Vector((0.0, 0.0, 0.0))
        elif sd["mode"] == "air":
            v = sd["v"]
            out = []
            ease = lerp(0.16, follow, smoothstep(0.0, 0.4, now - sd["since"]))   # právě zvednutý hrot se rozjíždí pozvolna
            for i in range(3):
                x, v[i] = smooth_damp(tip[i], v[i], free_tip[i], ease, dt)
                out.append(x)
            tip = Vector(out)
        else:
            tip = Vector((tip.x, tip.y, here.z))
        if tip.z < here.z:
            tip.z = here.z
        sd["tip"] = tip
        return tip

    def _blink(self, at: float) -> None:
        # Podněty od očí, otočky a spontánního mrkání sdílejí jednu dobu klidu.
        if at - self._blink_t0 > 0.65:
            self._blink_t0 = at
        self._blink_at = max(self._blink_at, at + 0.75)

    def _face(self, p: dict, gaze, now: float, dt: float, snap: bool, life: float) -> None:
        """Obličej: oči a ústa přecházejí mezi výrazy přes mezisnímky (přivření, zmenšení), mrkání je náhodné."""
        dims, springs, fk = self.dims, self._springs, self.face_k
        style, opening = EYES.get(p["eyes"], EYES["open"])
        if snap:
            self._eye_style = style
        if style != self._eye_style:                          # jiný tvar oka: přes zavření
            opening = 0.0
            if springs.get("_lid", 1.0) < 0.14:
                self._eye_style = style
        if p["blink"] and life > 0 and now >= self._blink_at:
            k = int(now * 7) + self.seed * 13
            self._blink(now)
            self._blink_at = now + 2.2 + 3.6 * rand(k + 1, self.seed)
        since = now - self._blink_t0
        blink = 0.0
        if 0 <= since < 0.21 and p["blink"]:
            blink = smoothstep(0.0, 0.07, since) * (1 - smoothstep(0.1, 0.21, since))
        lid = springs.step("_lid", opening, 0.045, dt, snap) * (1 - blink)
        self._lid = lid
        style = self._eye_style
        if self.sculpt:
            lift, slant = p["brows"]
            self.sculpt.jaw = self.sculpt.face.pose(fk, lid, style, gaze, (lift - 1.2 * blink, slant), p["mouth"], clamp(p["jaw"]),
                                                    0.0 if p["mouth"] != "smile" else 1.0, dt, snap)
            return
        if lid < 0.14:
            mesh, sz = self.decals["eye_closed"], 1.0
        elif style == "happy":
            mesh, sz = self.decals["eye_happy"], lerp(0.55, 1.0, clamp(lid))
        elif style == "sad":
            mesh, sz = self.decals.get("eye_sad", self.decals["eye_open"]), clamp(lid, 0.2, 1.1)
        elif lid > 1.1:
            mesh, sz = self.decals["eye_wide"], lid * 9.0 / 11.0
        else:
            mesh, sz = self.decals["eye_open"], lid
        front = -dims["head"][1] / 2 - 0.3
        ex, ez = dims["eye"]
        bx, bz = dims["brow"]
        lift, slant = p["brows"]
        for tag, sign in (("l", -1), ("r", 1)):
            obj = self.face[f"eye_{tag}"]
            obj.data = mesh
            obj.location = (sign * ex + gaze[0] * 1.5 * fk, front, ez + gaze[1] * 1.2 * fk)
            obj.scale = (fk, 1, sz * fk)
            obj = self.face[f"brow_{tag}"]
            obj.location = (sign * bx, front, bz + (lift + 1.6 * max(0.0, lid - 1.0) * 4 - 1.2 * blink) * fk)
            obj.rotation_euler = (0, math.radians(-sign * slant * 2.8), 0)      # + = vnitřní konce dolů, zamračení
            obj.scale = (fk, 1, fk)
        shape = p["mouth"]
        if snap:
            self._mouth, self._mouth_m = shape, 1.0
        if shape != self._mouth:
            self._mouth_m -= dt / 0.07
            if self._mouth_m <= 0.0:
                self._mouth, self._mouth_m = shape, 0.0
        else:
            self._mouth_m = min(1.0, self._mouth_m + dt / 0.08)
        shape, m, jaw = self._mouth, self._mouth_m, clamp(p["jaw"])
        mouth = self.face["mouth"]
        if shape in ("neutral", "smile", "frown") and jaw > 0.12:
            mouth.data = self.decals["mouth_open"]
            mouth.scale = ((0.7 + 0.3 * jaw) * fk, 1, (0.25 + 0.75 * jaw) * fk)
        elif shape == "neutral":
            mouth.data, mouth.scale = self.decals["mouth_neutral"], (fk, 1, fk)
        else:
            mouth.data = self.decals.get(f"mouth_{shape}", self.decals["mouth_neutral"])
            grow = (0.8 + 0.3 * jaw) if shape in ("open", "o", "grin") and jaw > 0 else 1.0
            mouth.scale = (lerp(0.55, 1.0, m) * fk, 1, lerp(0.3, 1.0, m) * grow * fk)
        mouth.location = (dims["mouth"][0], front, dims["mouth"][1])


# ---- gesta pro řízení po snímcích ---------------------------------------------------------------
# Zůstávají kvůli starým scénám: actor.set(**puppet.talk(t - 2.0, length=3)). Nové scény píší actor.play(...) nebo
# actor.do(t, "talk", ...). Každé vrací odkaz na gesto z knihovny (film/motion.py), ne hotovou pózu.

def _legacy(name: str):
    def gesture(t: float, length: float | None = None, energy: float = 1.0) -> dict:
        kw = {"strength": energy}
        if length is not None:
            kw["length"] = length
        return {"play": ((name, t, kw),)}
    gesture.__doc__ = GESTURES[name][0].__doc__
    return gesture


talk, wave, nod, shake, laugh, gasp = (_legacy(n) for n in ("talk", "wave", "nod", "shake", "laugh", "gasp"))
cast, cheer, think, bow = (_legacy(n) for n in ("cast", "cheer", "think", "bow"))


def cheer_height(t: float, length: float = 1.4) -> float:
    """Výskok už dělá gesto cheer samo (kanál hop); zůstává jen kvůli starým scénám."""
    return 0.0

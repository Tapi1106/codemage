"""Kontrola pohybu filmových předělů: pásy snímků, linter, souhrn více filmů a samotest.

py -3.12 tools/cinematics/check.py <film> strips [--step 2] [--cols 4 --rows 4] [--follow tag]   pásy po záběrech
py -3.12 tools/cinematics/check.py <film> lint [--strict]                                        report.json + report.md
py -3.12 tools/cinematics/check.py <film>                                                        pásy i linter
py -3.12 tools/cinematics/check.py all summary                                                   tabulka všech filmů
py -3.12 tools/cinematics/check.py --selftest                                                    umělé vady musí být nalezeny

Vstup je pracovní složka filmu build/cinematics/<film>/ (snímky f_*.png, meta.json, trace.json, events.json,
sound.wav). Bez snímků (--dry, build/cinematics/dry/<film>/) běží jen kontroly ze záznamu trace.json. Složku
pracovních souborů lze přepsat proměnnou CINE_WORK jako u build.py. Výstup jde do build/cinematics/check/<film>/.

Prahy jsou pojmenované konstanty hned pod tímto textem; ladí se tam. Každý nález má čas, záběr, postavu a naměřenou
hodnotu. Závažnost: "chyba" (rozbité, s --strict vrací kód 1), "varování" (zkontrolovat okem), "info" (údaj k porovnání
mezi filmy). Záznamy postav píše loutka: {"pos", "facing", "visible", "scale", "joints", "planted", "action"},
bossové mají pod "creatures" vlastní jména kloubů; kontroly postav se spustí, jen když v trace jsou. Loutka navíc
píše "extra" (směr hlavy a lemu hábitu, lokty, hrot hole, poloměr hlavy): z něj se hlídá škubnutí hlavy, přetočení
lemu a hůl či předloktí v hlavě; check_contacts z něj měří dotyky (bota × hotová látka, hůl × kulisa, předmět × ruka, sevřené
ruce dvojice) a návaznost pózy přes střih. Bossové píšou "check" (konce paží a zbraní, čím útočí, látka pod zemí, svítící záře):
z něj se hlídá přeskočený švih, útok mimo obraz, látka pod podlahou a záře vedle svého zdroje. Z událostí kroků se měří kadence a
délka kroku; report má tabulku čísel po postavách.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(os.environ.get("CINE_WORK", ROOT / "build" / "cinematics"))

# ---- prahy: kamera --------------------------------------------------------------------------------------------------
SHOT_MIN_S = 0.8            # kratší záběr je varování (vložka, ve které se nic nestihne)
SHOT_STATIC_MAX_S = 5.0     # delší záběr s nehybnou kamerou je varování
STATIC_MOVE_M = 0.05        # "nehybná" kamera: celkový posun menší než to (m) ...
STATIC_TURN_DEG = 1.0       # ... natočení menší než to (°) ...
STATIC_FOV_DEG = 0.5        # ... a změna zorného úhlu menší než to (°)
CAM_SPIKE_RATIO = 4.0       # skok kamery: krok snímku je víc než N× medián sousedů ...
CAM_SPIKE_MOVE_M = 0.12     # ... a zároveň o víc než tolik metrů
CAM_SPIKE_TURN_DEG = 2.0    # ... nebo o tolik stupňů (natočení)
CAM_SPIKE_FOV_DEG = 1.0     # ... nebo o tolik stupňů zorného úhlu
CAM_BREAK_MS = 3.0          # lom rychlosti: rychlost kamery se mezi 3 snímky před a po změní o víc než (m/s)
CAM_BREAK_DPS = 60.0        # totéž pro rychlost otáčení pohledu (°/s)
CAM_BREAK_MERGE_S = 0.3     # lomy blíž u sebe se slučují do jednoho nálezu
MOTION_SPAN_S = 3.0         # úsek na začátku a na konci filmu, ze kterého se určí směr pohybu kamery
MOTION_MIN_M = 0.8          # posun (m) od kterého se pohyb pojmenuje (jeřáb, nájezd, jízda)
MOTION_MIN_DEG = 10.0       # natočení (°) od kterého se pojmenuje švenk či sklopení
MOTION_MIN_FOV_DEG = 5.0    # změna zorného úhlu (°) pro zoom
# ---- prahy: postavy a bytosti --------------------------------------------------------------------------------------
JOINT_JUMP_RATIO = 4.0      # skok kloubu: krok snímku je víc než N× medián sousedů ...
JOINT_JUMP_MIN_M = 0.15     # ... a zároveň větší než tolik metrů za snímek
ROOT_JUMP_MIN_M = 0.4       # skok středu postavy (pos) za snímek mimo střih (m)
SLIDE_M = 0.015             # klouzání ukotveného chodidla: posun za snímek větší než tolik metrů
TURN_DPS = 400.0            # otočka rychlejší než tolik stupňů za vteřinu
FROZEN_S = 0.8              # zamrzlá postava: tak dlouho bez pohybu ...
FROZEN_EPS_M = 0.01         # ... všechny klouby zůstanou v kouli o tomto poloměru (m); dech se tím nechytá
FROZEN_FADE_MAX = 0.3       # při zatmívání (fade větší než to) se zamrzlost neměří
HEAD_RADIUS_M = 0.2         # poloměr hlavy při měřítku 1 (hlava figurky ~0,4 m); násobí se "scale"
HEAD_MAX_FRAC = 0.25        # hlava přes větší část šířky obrazu je varování
OFFSCREEN_S = 0.5           # akce mimo obraz kratší než to se neřeší
VIEW_MARGIN = 0.0           # okraj obrazu (podíl šířky), uvnitř kterého se bod už nepočítá jako "v obraze"
IDLE_ACTIONS = ("", "idle", "none")
WALK_ACTIONS = ("walk", "run")
GROUND_ACTIONS = ("sit", "crouch", "kneel", "lie", "fall", "rise")
CUT_KEEP_M = 0.3            # postava, která se při střihu nepohnula o víc, má přes střih spojitý pohyb (okolí skoku se bere i za střihem)
HEAD_ACCEL = 6.0            # změna úhlové rychlosti za snímek při 24 fps (°/snímek²)
HEAD_CRUISE = 8.0           # od této rychlosti (°/snímek) hledáme mechanicky rovné dávky
STAFF_WALK = 12.0           # sklon od svislice ve stupních při chůzi
LEG_POKE = 4.0              # o kolik jednotek návrhu smí koleno či bota vyčnívat skrz hábit, než je to chyba
STAFF_POP = 9.0             # náklon za snímek, při kterém už se musí pohybovat i ruka (°)
HEAD_SPIN_DEG = 15.0        # hlava se za snímek otočí o víc než tolik stupňů (360 °/s): chyba vždy
HEAD_SPIKE_DEG = 10.0       # ... nebo o víc než tolik a zároveň N× víc než okolí (jednosnímkové škubnutí)
HEM_SPIN_DEG = 30.0         # lem hábitu se za snímek pootočí o víc než tolik stupňů (obrátí se naruby)
LIMB_HEAD_FRAC = 0.8        # hůl nebo předloktí blíž středu hlavy než tento podíl jejího poloměru
LIMB_HEAD_MIN_S = 0.08      # ... aspoň po tuhle dobu
DRIFT_M = 0.004             # stojící chodidlo ujede od místa došlapu o víc než tolik metrů (při měřítku 1)
BOOT_HITS = 20              # trojúhelníky hotové látky protnuté botou (v podřepu a na zemi lem na botách leží, tam se neměří)
LOW_POSE = 0.25             # od takové hloubky podřepu, sedu či kleku lem na botách leží
BOX_DEEP_M = 0.03           # jak hluboko smí hůl či chodidlo do objemu kulisy, než je to chyba
ITEM_FAR_M = 0.20           # předmět se pohne, ale nejbližší ruka je od něj dál (při měřítku 1): přiletěl sám
CLASP_M = (0.03, 0.15)      # vzdálenost dvou sevřených dlaní: pod mezí splynou, nad mezí svírají vzduch
CLASP_NEAR_M = 1.6          # starší záznam bez údaje o dotyku: partner tahu je do této vzdálenosti
HEAD_CUT_DEG = 25.0         # o kolik víc než tělo se smí hlava natočit přes střih uprostřed děje
HAND_CUT_M = 0.25           # ... a o kolik smí ruka vůči tělu uskočit
CADENCE = (1.2, 3.4)        # kroků za vteřinu při chůzi a běhu dospělé postavy (menší postava kmitá rychleji: × √měřítko)
STEP_GAP_S = (0.05, 0.8)    # dva došlapy jdou za sebou jako kroky, když je mezi nimi tolik času
STEP_MIN_STRENGTH = 0.45    # slabší došlap je přešlap, ne krok
# ---- prahy: bossové (záznam "check" z film/creature.py) ---------------------------------------------------------------
BOSS_SWING = 0.47           # ruka či zbraň při útoku urazí za snímek (24 sn./s) víc než tento podíl své délky: švih není vidět
BOSS_JERK = 0.62            # totéž mimo útok (řev, zásah, pád)
BOSS_OUT_FRAMES = 4         # útočící ruka, zbraň nebo hlava mimo obraz aspoň tolik snímků za sebou, když je tělo v záběru
BOSS_CLOTH = (0.02, 0.04)   # látka pod zemí: větší podíl vrcholů látky než první číslo a zároveň hlouběji než druhé (m)
GLOW_LAG = (0.002, 0.004)   # záře leží na místě, kde ruka byla minulý snímek (blíž než první, m), a od té dnešní je dál než druhé
GLOW_BIRTH = (0.25, 1.6)    # záře se rozsvítí poblíž ruky či zbraně, ale ne na ní: vzdálenost mezi těmito mezemi (m)
# ---- prahy: obraz --------------------------------------------------------------------------------------------------
DARK_MEAN = 0.12            # tmavý záběr: průměrný jas (0..1) pod tímto ...
DARK_P90 = 0.25             # ... a 90. percentil jasu pod tímto (mimo zatmívačky)
BLACK_MEAN = 0.03           # skoro černý snímek mimo zatmívání
BLOWN_MEAN = 0.88           # přepálený snímek: průměrný jas nad tímto ...
BLOWN_FRAC = 0.5            # ... nebo víc než tolik pixelů nad 0,97
FLASH_DELTA = 0.2           # záblesk: jas snímku vyskočí nad okolí (±8 snímků) o víc než tolik a zase klesne
FLASH_FRAC = 0.12           # nebo podíl bílých pixelů (nad 0,97) vyskočí nad okolí o víc než tolik
FLASH_MAX_FRAMES = 8        # nejdelší záblesk (snímků)
BRIGHT_STEP = 0.2           # skok jasu: průměr 3 snímků po proti 3 před se liší o víc než tolik
FADE_EPS = 0.05             # fade nad tímto = probíhá zatmívačka
IMAGE_MIN_COVER = 0.5       # kontroly obrazu jen když existuje aspoň tento podíl snímků
# ---- prahy: zvuk ---------------------------------------------------------------------------------------------------
WALK_MIN_S = 0.5            # chůze kratší než to se ke krokům nepočítá
STEP_KINDS = ("step", "footstep", "krok")
STEP_MATCH_S = 0.15         # krok v události a chůze v trace se párují s tolerancí

# ---- pásy ----------------------------------------------------------------------------------------------------------
STRIP_TILE_W = 320
STRIP_COLS = 4
STRIP_ROWS = 4
FOLLOW_MIN_VISIBLE = 0.5    # výřez sledující postavu jen když je aspoň v takovém podílu políček v obraze
FOLLOW_MIN_FRAC = 0.22      # nejmenší šířka výřezu jako podíl šířky obrazu
FOLLOW_PAD = 1.5            # rezerva kolem kloubů


# ---- načtení --------------------------------------------------------------------------------------------------------
class Film:
    """Jeden film: záznam trace, meta, události a (když jsou) snímky."""

    def __init__(self, name: str, folder: Path, trace: dict, meta: dict, events: list, dry: bool = False) -> None:
        self.name, self.folder, self.meta, self.events, self.dry = name, folder, meta, events, dry
        self.fps = float(trace.get("fps", 24))
        self.frames = trace["frames"]
        n = len(self.frames)
        self.n = n
        size = meta.get("size") or [1280, 544]
        self.size = (int(size[0]), int(size[1]))
        self.aspect_h = self.size[1] / self.size[0]
        self.images = {i: folder / f"f_{i:05d}.png" for i in range(n) if (folder / f"f_{i:05d}.png").exists()}
        cuts = [i for i, f in enumerate(self.frames) if f.get("cut")]
        if not cuts or cuts[0] != 0:
            cuts.insert(0, 0)
        self.shots = [(a, b) for a, b in zip(cuts, cuts[1:] + [n])]  # [a, b) v indexech snímků
        self.series = build_series(self.frames)

    def t(self, i: int) -> float:
        return float(self.frames[i]["t"])

    def shot_of(self, i: int) -> int:
        for k, (a, b) in enumerate(self.shots):
            if a <= i < b:
                return k + 1
        return len(self.shots)

    def shot_end_t(self, k: int) -> float:
        return self.t(self.shots[k][1] - 1) + 1.0 / self.fps if self.shots[k][1] > self.shots[k][0] else self.t(self.shots[k][0])


def load_film(name: str, dry: bool = False) -> Film:
    """Najde pracovní složku filmu (build/cinematics/<film>, jinak dry/<film>) a načte ji."""
    candidates = [WORK / "dry" / name] if dry else [WORK / name, WORK / "dry" / name]
    for folder in candidates:
        if (folder / "trace.json").exists():
            trace = json.loads((folder / "trace.json").read_text(encoding="utf-8"))
            meta = json.loads((folder / "meta.json").read_text(encoding="utf-8")) if (folder / "meta.json").exists() else {}
            events = json.loads((folder / "events.json").read_text(encoding="utf-8")) if (folder / "events.json").exists() else []
            return Film(name, folder, trace, meta, events, dry=folder.parent.name == "dry")
    raise SystemExit(f"Film {name}: chybí trace.json ve složkách {', '.join(str(c) for c in candidates)}")


class Series:
    """Časová řada jedné postavy či bytosti poskládaná ze záznamů snímků (NaN tam, kde záznam chybí)."""

    def __init__(self, kind: str, tag: str, n: int) -> None:
        self.kind, self.tag, self.n = kind, tag, n
        self.has = np.zeros(n, bool)
        self.visible = np.zeros(n, bool)
        self.pos = np.full((n, 3), np.nan)
        self.facing = np.full(n, np.nan)
        self.scale = np.ones(n)
        self.joints: dict[str, np.ndarray] = {}
        self.planted: dict[str, np.ndarray] = {}
        self.action: list[str] = [""] * n
        self.extra: dict[str, np.ndarray] = {}      # vektory z "extra" (head_dir, hem_dir, elbow_l, elbow_r, staff_tip)
        self.head_r = np.full(n, np.nan)            # poloměr hlavy z "extra", když ho loutka píše

    def vector(self, name: str) -> np.ndarray:
        return self.extra.setdefault(name, np.full((self.n, 3), np.nan))

    def head_radius(self, i: int) -> float:
        return float(self.head_r[i]) if np.isfinite(self.head_r[i]) else HEAD_RADIUS_M * float(self.scale[i])

    def joint(self, name: str) -> np.ndarray:
        return self.joints.setdefault(name, np.full((self.n, 3), np.nan))

    def plant(self, name: str) -> np.ndarray:
        return self.planted.setdefault(name, np.zeros(self.n, bool))

    @property
    def label(self) -> str:
        return f"{self.tag}" if self.kind == "actors" else f"{self.tag} (bytost)"


def build_series(frames: list) -> dict[tuple[str, str], Series]:
    out: dict[tuple[str, str], Series] = {}
    n = len(frames)
    for i, frame in enumerate(frames):
        for kind in ("actors", "creatures"):
            for tag, rec in (frame.get(kind) or {}).items():
                s = out.setdefault((kind, tag), Series(kind, tag, n))
                s.has[i] = True
                s.visible[i] = bool(rec.get("visible", True))
                if rec.get("pos") is not None:
                    s.pos[i] = rec["pos"]
                if rec.get("facing") is not None:
                    s.facing[i] = rec["facing"]
                s.scale[i] = float(rec.get("scale", 1.0) or 1.0)
                s.action[i] = str(rec.get("action") or "")
                for name, p in (rec.get("joints") or {}).items():
                    s.joint(name)[i] = p
                for name, on in (rec.get("planted") or {}).items():
                    s.plant(name)[i] = bool(on)
                for name, v in (rec.get("extra") or {}).items():
                    if name == "head_r" and isinstance(v, (int, float)):
                        s.head_r[i] = float(v)
                    elif isinstance(v, (list, tuple)) and len(v) == 3 and isinstance(v[0], (int, float)):
                        s.vector(name)[i] = v
    return out


# ---- geometrie ------------------------------------------------------------------------------------------------------
def project(film: Film, frame: dict, point) -> tuple[float, float, float] | None:
    """Promítne světový bod kamerou snímku do obrazu: (x, y v pixelech, hloubka v m) nebo None za kamerou."""
    cam, fwd, right = (np.asarray(frame[k], float) for k in ("cam", "forward", "right"))
    up = np.cross(right, fwd)
    d = np.asarray(point, float) - cam
    z = float(d @ fwd)
    if z < 0.05 or not np.isfinite(z):
        return None
    half = z * math.tan(math.radians(float(frame["fov"])) / 2)
    nx, ny = float(d @ right) / half, float(d @ up) / (half * film.aspect_h)
    return (nx + 1) / 2 * film.size[0], (1 - ny) / 2 * film.size[1], z


def in_view(film: Film, frame: dict, point) -> bool:
    p = project(film, frame, point)
    if p is None:
        return False
    m = VIEW_MARGIN * film.size[0]
    return m <= p[0] <= film.size[0] - m and m <= p[1] <= film.size[1] - m


def ang(a, b) -> float:
    """Úhel mezi dvěma vektory ve stupních."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    c = float(a @ b) / max(1e-12, float(np.linalg.norm(a) * np.linalg.norm(b)))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def wrap(d: float) -> float:
    return (d + 180.0) % 360.0 - 180.0


# ---- nálezy ---------------------------------------------------------------------------------------------------------
class Report:
    def __init__(self, film: Film) -> None:
        self.film = film
        self.findings: list[dict] = []
        self.tempo: dict = {}
        self.audio: dict = {}
        self.actors: dict[str, dict] = {}       # naměřená čísla po postavách (nejhorší hodnoty za celý film)
        self.notes: list[str] = []

    def worst(self, who: str, key: str, value: float, t: float, low: bool = False) -> None:
        """Zapamatuje nejhorší (největší, s low nejmenší) hodnotu měření key u postavy a čas, kdy nastala."""
        if not math.isfinite(value):
            return
        row = self.actors.setdefault(who, {})
        if key not in row or (value < row[key][0] if low else value > row[key][0]):
            row[key] = (round(float(value), 4), round(float(t), 2))

    def add(self, severity: str, code: str, i: int, text: str, who: str = "", value=None, t_end: float | None = None) -> None:
        f = self.film
        item = {"severity": severity, "code": code, "t": round(f.t(i), 3), "shot": f.shot_of(i), "who": who,
                "value": value, "text": text}
        if t_end is not None:
            item["t_end"] = round(t_end, 3)
        self.findings.append(item)

    def count(self, severity: str) -> int:
        return sum(1 for x in self.findings if x["severity"] == severity)

    def by_code(self) -> Counter:
        return Counter(x["code"] for x in self.findings if x["severity"] != "info")


def runs(indices) -> list[list[int]]:
    """Seskupí souvislé indexy do úseků."""
    out: list[list[int]] = []
    for i in sorted(indices):
        if out and i - out[-1][-1] <= 1:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def neighbor_median(vals: np.ndarray, i: int, lo: int, hi: int, k: int = 3) -> float:
    """Medián hodnot kolem i (±k snímků, bez i) uvnitř [lo, hi); NaN když nic není."""
    idx = [j for j in range(max(lo, i - k), min(hi, i + k + 1)) if j != i and np.isfinite(vals[j])]
    return float(np.median(vals[idx])) if idx else float("nan")


# ---- kontroly: kamera -----------------------------------------------------------------------------------------------
def motion_label(film: Film, a: int, b: int) -> str:
    """Pojmenuje pohyb kamery mezi snímky a a b: jeřáb, nájezd, jízda, švenk, sklopení, zoom."""
    fa, fb = film.frames[a], film.frames[b]
    disp = np.asarray(fb["cam"], float) - np.asarray(fa["cam"], float)
    fwd_a, fwd_b = np.asarray(fa["forward"], float), np.asarray(fb["forward"], float)
    head = fwd_a[:2] / max(1e-9, np.linalg.norm(fwd_a[:2]))
    along, lateral = float(disp[:2] @ head), float(disp[0] * head[1] - disp[1] * head[0])  # lateral > 0: vpravo
    parts = []
    if disp[2] > MOTION_MIN_M:
        parts.append("jeřáb vzhůru")
    elif disp[2] < -MOTION_MIN_M:
        parts.append("jeřáb dolů")
    if along > MOTION_MIN_M:
        parts.append("nájezd")
    elif along < -MOTION_MIN_M:
        parts.append("odjezd dozadu")
    if lateral > MOTION_MIN_M:
        parts.append("jízda vpravo")
    elif lateral < -MOTION_MIN_M:
        parts.append("jízda vlevo")
    yaw = wrap(math.degrees(math.atan2(fwd_b[1], fwd_b[0]) - math.atan2(fwd_a[1], fwd_a[0])))
    pitch = math.degrees(math.asin(max(-1, min(1, fwd_b[2])))) - math.degrees(math.asin(max(-1, min(1, fwd_a[2]))))
    if yaw < -MOTION_MIN_DEG:
        parts.append("švenk vpravo")
    elif yaw > MOTION_MIN_DEG:
        parts.append("švenk vlevo")
    if pitch > MOTION_MIN_DEG:
        parts.append("zvednutí pohledu")
    elif pitch < -MOTION_MIN_DEG:
        parts.append("sklopení pohledu")
    dfov = float(fb["fov"]) - float(fa["fov"])
    if dfov > MOTION_MIN_FOV_DEG:
        parts.append("zoom ven")
    elif dfov < -MOTION_MIN_FOV_DEG:
        parts.append("zoom dovnitř")
    return " + ".join(parts) if parts else "statika"


def check_camera(film: Film, rep: Report) -> None:
    fr = film.frames
    cam = np.array([f["cam"] for f in fr], float)
    fwd = np.array([f["forward"] for f in fr], float)
    fov = np.array([f["fov"] for f in fr], float)
    for k, (a, b) in enumerate(film.shots):
        length = b - a
        dur = length / film.fps
        if dur < SHOT_MIN_S and length > 0:
            rep.add("varování", "kratky_zaber", a, f"záběr trvá jen {dur:.2f} s (méně než {SHOT_MIN_S} s)", value=round(dur, 2),
                    t_end=film.t(a) + dur)
        if length < 3:
            continue
        move = np.full(length, np.nan)
        turn = np.full(length, np.nan)
        dfov = np.full(length, np.nan)
        for j in range(1, length):
            move[j] = float(np.linalg.norm(cam[a + j] - cam[a + j - 1]))
            turn[j] = ang(fwd[a + j], fwd[a + j - 1])
            dfov[j] = abs(fov[a + j] - fov[a + j - 1])
        for label, vals, ratio, floor, unit in (("posunu", move, CAM_SPIKE_RATIO, CAM_SPIKE_MOVE_M, "m"),
                                                ("natočení", turn, CAM_SPIKE_RATIO, CAM_SPIKE_TURN_DEG, "°"),
                                                ("zorného úhlu", dfov, CAM_SPIKE_RATIO, CAM_SPIKE_FOV_DEG, "°")):
            for j in range(1, length):
                med = neighbor_median(vals, j, 1, length)
                if np.isfinite(vals[j]) and vals[j] > ratio * (0 if math.isnan(med) else med) + floor:
                    rep.add("chyba", "cam_skok", a + j, f"skok kamery uvnitř záběru: krok {label} {vals[j]:.2f} {unit} za snímek"
                            f" (okolí {0 if math.isnan(med) else med:.3f})", who="kamera", value=round(float(vals[j]), 3))
        # lom rychlosti: průměrná rychlost před a po (3 snímky)
        v = np.full((length, 3), np.nan)
        w = np.full((length, 3), np.nan)
        for j in range(1, length):
            v[j] = (cam[a + j] - cam[a + j - 1]) * film.fps
            w[j] = np.degrees(fwd[a + j] - fwd[a + j - 1]) * film.fps
        for name, arr, limit, unit in (("pohybu", v, CAM_BREAK_MS, "m/s"), ("pohledu", w, CAM_BREAK_DPS, "°/s")):
            hits = []
            for j in range(4, length - 2):
                before, after = arr[j - 3:j].mean(axis=0), arr[j:j + 3].mean(axis=0)
                d = float(np.linalg.norm(after - before))
                if d > limit:
                    hits.append((j, d))
            merged: list[tuple[int, float]] = []
            for j, d in hits:
                if merged and (j - merged[-1][0]) / film.fps <= CAM_BREAK_MERGE_S:
                    if d > merged[-1][1]:
                        merged[-1] = (j, d)
                else:
                    merged.append((j, d))
            for j, d in merged:
                rep.add("varování", "cam_lom", a + j, f"lom rychlosti {name} kamery o {d:.1f} {unit} během 3 snímků",
                        who="kamera", value=round(d, 2))
        total_move = float(np.linalg.norm(cam[b - 1] - cam[a]))
        total_turn = ang(fwd[b - 1], fwd[a])
        total_fov = float(abs(fov[b - 1] - fov[a]))
        peak_move = float(np.nanmax(np.linalg.norm(cam[a:b] - cam[a], axis=1)))
        if dur > SHOT_STATIC_MAX_S and peak_move < STATIC_MOVE_M and total_turn < STATIC_TURN_DEG and total_fov < STATIC_FOV_DEG:
            rep.add("varování", "nehybny_zaber", a, f"dlouhý záběr {dur:.1f} s s nehybnou kamerou", who="kamera",
                    value=round(dur, 1), t_end=film.t(a) + dur)
    # počáteční a závěrečný pohyb kamery: údaj k porovnání mezi filmy
    span = max(2, round(MOTION_SPAN_S * film.fps))
    a0, b0 = film.shots[0]
    a1, b1 = film.shots[-1]
    start = motion_label(film, a0, min(b0 - 1, a0 + span)) if b0 - a0 > 2 else "?"
    end = motion_label(film, max(a1, b1 - 1 - span), b1 - 1) if b1 - a1 > 2 else "?"
    rep.tempo["start_motion"], rep.tempo["end_motion"] = start, end
    rep.add("info", "zaver_kamery", max(0, film.n - 1), f"závěrečný pohyb kamery: {end} (začátek filmu: {start})", who="kamera", value=end)


# ---- kontroly: postavy ----------------------------------------------------------------------------------------------
def head_points(s: Series) -> str | None:
    for name in ("head",):
        if name in s.joints:
            return name
    return None


def check_actors(film: Film, rep: Report) -> None:
    fps = film.fps
    for s in film.series.values():
        for a, b in film.shots:
            idx = [i for i in range(a, b) if s.has[i]]
            if not idx:
                continue
            _check_series_shot(film, rep, s, a, b, fps)
        _check_frozen(film, rep, s)
        _check_screen(film, rep, s)


def _joint_step(arr: np.ndarray, a: int, b: int) -> np.ndarray:
    step = np.full(b - a, np.nan)
    for j in range(1, b - a):
        step[j] = float(np.linalg.norm(arr[a + j] - arr[a + j - 1]))
    return step


def _seg_dist(point: np.ndarray, p: np.ndarray, q: np.ndarray) -> float:
    """Vzdálenost bodu od úsečky p–q."""
    u = q - p
    k = max(0.0, min(1.0, float((point - p) @ u) / max(1e-9, float(u @ u))))
    return float(np.linalg.norm(point - p - k * u))


def _continues(s: Series, i: int) -> bool:
    """Pohyb postavy pokračuje přes střih na snímku i (střih mění kameru; postavu scéna nepřestavěla)."""
    if not (0 < i < s.n and s.has[i] and s.has[i - 1] and s.visible[i] and s.visible[i - 1]):
        return False
    d = float(np.linalg.norm(s.pos[i] - s.pos[i - 1]))
    return bool(np.isfinite(d) and d < CUT_KEEP_M * float(s.scale[i]))


def _check_series_shot(film: Film, rep: Report, s: Series, a: int, b: int, fps: float) -> None:
    length = b - a
    both = np.array([False] + [bool(s.visible[a + j] and s.visible[a + j - 1] and s.has[a + j] and s.has[a + j - 1])
                              for j in range(1, length)])
    # okolí pro medián sahá i za střih, když tam pohyb postavy plynule pokračuje (švih nohy přes střih není skok)
    a0 = max(0, a - 3) if _continues(s, a) else a
    b0 = min(s.n, b + 3) if _continues(s, b) else b
    tracked = list(s.joints.items()) + [(k, s.extra[k]) for k in ("staff_tip",) if k in s.extra]
    # skok středu postavy
    if s.pos is not None:
        step = _joint_step(s.pos, a, b)
        for j in range(1, length):
            if both[j] and np.isfinite(step[j]) and step[j] > ROOT_JUMP_MIN_M:
                rep.add("chyba", "postava_skok", a + j, f"{s.label} skočila o {step[j]:.2f} m za jeden snímek", who=s.label,
                        value=round(float(step[j]), 3))
    # skok kloubu: nejhorší kloub snímku
    worst: dict[int, tuple[float, str, float]] = {}
    for name, arr in tracked:
        wide = _joint_step(arr, a0, b0)
        if a0 < a and not _continues(s, a):
            wide[a - a0] = np.nan
        step = wide[a - a0:a - a0 + length]
        root = _joint_step(s.pos, a, b)
        for j in range(1, length):
            if not both[j] or not np.isfinite(step[j]):
                continue
            # pro tabulku čísel: posun kloubu vůči postavě (pohyb celé postavy se odečte)
            own = float(np.linalg.norm((arr[a + j] - arr[a + j - 1]) - (s.pos[a + j] - s.pos[a + j - 1])))
            rep.worst(s.label, "kloub_m", own if np.isfinite(own) else float(step[j] - (root[j] if np.isfinite(root[j]) else 0)),
                      film.t(a + j))
            med = neighbor_median(wide, j + a - a0, 1, b0 - a0)
            med = 0.0 if math.isnan(med) else med
            if step[j] > JOINT_JUMP_RATIO * med + 0.05 and step[j] > JOINT_JUMP_MIN_M:
                if j not in worst or step[j] > worst[j][0]:
                    worst[j] = (float(step[j]), name, med)
    # úsek skoků kloubu ve dvou po sobě jdoucích snímcích (tam a zpět) je jeden nález
    for run in runs(worst):
        j = max(run, key=lambda q: worst[q][0])
        d, name, med = worst[j]
        rep.add("chyba", "kloub_skok", a + j, f"{s.label}: kloub {name} se posunul o {d:.2f} m za snímek (okolí {med:.3f} m)",
                who=s.label, value=round(d, 3))
    # klouzání ukotveného chodidla
    for key, flags in s.planted.items():
        arr = next((s.joints[c] for c in (key, "foot_" + key, key + "_foot") if c in s.joints), None)
        if arr is None:
            continue
        bad = {}
        for j in range(1, length):
            i = a + j
            if flags[i] and flags[i - 1] and both[j]:
                d = float(np.linalg.norm(arr[i] - arr[i - 1]))
                if np.isfinite(d) and d > SLIDE_M:
                    bad[j] = d
        for run in runs(bad):
            total = sum(bad[j] for j in run)
            rep.add("chyba", "klouzani", a + run[0], f"{s.label}: chodidlo {key} klouže při dotyku se zemí, "
                    f"až {max(bad[j] for j in run) * 100:.1f} cm za snímek, celkem {total * 100:.1f} cm",
                    who=s.label, value=round(max(bad[j] for j in run), 4), t_end=film.t(a + run[-1]))
        # pomalé ujíždění: stojící chodidlo se vzdálí od místa, kam došláplo
        drift, home = {}, None
        for j in range(length):
            i = a + j
            if not (flags[i] and s.has[i] and s.visible[i] and np.all(np.isfinite(arr[i]))):
                home = None
                continue
            if home is None:
                home = arr[i]
                continue
            d = float(np.linalg.norm((arr[i] - home)[:2])) / float(s.scale[i])
            rep.worst(s.label, "skluz_m", d, film.t(i))
            if d > DRIFT_M and j not in bad:
                drift[j] = d
        for run in runs(drift):
            peak = max(drift[j] for j in run)
            if peak > SLIDE_M:                      # rychlé klouzání už hlásí chyba výše
                continue
            rep.add("varování", "skluz", a + run[0], f"{s.label}: stojící chodidlo {key} ujelo od místa došlapu o "
                    f"{peak * 1000:.1f} mm (mez {DRIFT_M * 1000:.0f} mm)", who=s.label, value=round(peak, 4),
                    t_end=film.t(a + run[-1]))
    # rychlost otáčení
    bad_turn = {}
    for j in range(1, length):
        i = a + j
        if both[j] and np.isfinite(s.facing[i]) and np.isfinite(s.facing[i - 1]):
            dps = abs(wrap(float(s.facing[i] - s.facing[i - 1]))) * fps
            rep.worst(s.label, "otocka_dps", dps, film.t(i))
            if dps > TURN_DPS:
                bad_turn[j] = dps
    for run in runs(bad_turn):
        total = sum(abs(wrap(float(s.facing[a + j] - s.facing[a + j - 1]))) for j in run)
        peak = max(bad_turn[j] for j in run)
        rep.add("chyba", "otocka", a + run[0], f"{s.label}: otočka {total:.0f}° za {len(run) / fps:.2f} s, špička {peak:.0f}°/s "
                f"(mez {TURN_DPS:.0f}°/s)", who=s.label, value=round(peak), t_end=film.t(a + run[-1]))
    # ruka v hlavě
    hname = head_points(s)
    if hname and s.kind == "actors":
        for hand in ("hand_l", "hand_r"):
            if hand not in s.joints:
                continue
            bad_h = {}
            for j in range(length):
                i = a + j
                if s.visible[i] and np.all(np.isfinite(s.joints[hand][i])) and np.all(np.isfinite(s.joints[hname][i])):
                    d = float(np.linalg.norm(s.joints[hand][i] - s.joints[hname][i]))
                    radius = HEAD_RADIUS_M * float(s.scale[i])
                    if d < radius:
                        bad_h[j] = d / radius
            for run in runs(bad_h):
                if len(run) < 2:
                    continue
                rep.add("varování", "ruka_v_hlave", a + run[0], f"{s.label}: {hand} je uvnitř hlavy "
                        f"({min(bad_h[j] for j in run) * 100:.0f} % poloměru) po {len(run) / fps:.2f} s",
                        who=s.label, value=round(min(bad_h[j] for j in run), 2), t_end=film.t(a + run[-1]))
    _check_extra(film, rep, s, a, b, both)


def _spin(arr: np.ndarray, a: int, b: int) -> np.ndarray:
    """Úhel (°), o který se směrový vektor pootočí mezi sousedními snímky záběru."""
    out = np.full(b - a, np.nan)
    for j in range(1, b - a):
        if np.all(np.isfinite(arr[a + j])) and np.all(np.isfinite(arr[a + j - 1])):
            out[j] = ang(arr[a + j], arr[a + j - 1])
    return out


def _check_extra(film: Film, rep: Report, s: Series, a: int, b: int, both: np.ndarray) -> None:
    """Kontroly z údajů "extra" loutky: škubnutí hlavy, přetočení lemu, hůl a předloktí v hlavě."""
    length, fps = b - a, film.fps
    for key, code, text, limit, spike in (("head_dir", "hlava_skok", "hlava se otočila", HEAD_SPIN_DEG, HEAD_SPIKE_DEG),
                                          ("hem_dir", "lem_skok", "lem hábitu se pootočil", HEM_SPIN_DEG, None)):
        if key not in s.extra:
            continue
        spin = _spin(s.extra[key], a, b)
        bad = {}
        for j in range(1, length):
            if not both[j] or not np.isfinite(spin[j]):
                continue
            rep.worst(s.label, key, float(spin[j]), film.t(a + j))
            med = neighbor_median(spin, j, 1, length)
            med = 0.0 if math.isnan(med) else med
            if spin[j] > limit or (spike is not None and spin[j] > spike and spin[j] > JOINT_JUMP_RATIO * med + 5.0):
                bad[j] = float(spin[j])
        for run in runs(bad):
            j = max(run, key=lambda q: bad[q])
            rep.add("chyba", code, a + j, f"{s.label}: {text} o {bad[j]:.0f}° za snímek ({bad[j] * fps:.0f} °/s)",
                    who=s.label, value=round(bad[j], 1), t_end=film.t(a + run[-1]))
    hname = head_points(s)
    if not hname or s.kind != "actors":
        return
    head = s.joints[hname]
    _check_acting(film, rep, s, a, b, both)
    limbs = []
    if "staff_tip" in s.extra and "staff_top" in s.joints:
        limbs.append(("hul_v_hlave", "hůl", s.extra["staff_tip"], s.joints["staff_top"]))
    for side in ("l", "r"):
        if "elbow_" + side in s.extra and "hand_" + side in s.joints:
            limbs.append(("predlokti_v_hlave", "předloktí " + side, s.extra["elbow_" + side], s.joints["hand_" + side]))
    for code, label, p, q in limbs:
        bad = {}
        for j in range(length):
            i = a + j
            if not (s.visible[i] and np.all(np.isfinite(head[i])) and np.all(np.isfinite(p[i])) and np.all(np.isfinite(q[i]))):
                continue
            ratio = _seg_dist(head[i], p[i], q[i]) / max(1e-6, s.head_radius(i))
            rep.worst(s.label, code, ratio, film.t(i), low=True)
            if ratio < LIMB_HEAD_FRAC:
                bad[j] = ratio
        for run in runs(bad):
            if len(run) / fps < LIMB_HEAD_MIN_S:
                continue
            rep.add("varování", code, a + run[0], f"{s.label}: {label} prochází hlavou "
                    f"({min(bad[j] for j in run) * 100:.0f} % poloměru od středu) po {len(run) / fps:.2f} s",
                    who=s.label, value=round(min(bad[j] for j in run), 2), t_end=film.t(a + run[-1]))


def _check_acting(film: Film, rep: Report, s: Series, a: int, b: int, both: np.ndarray) -> None:
    """Měření v rámci jediného záběru. Starší záznamy nemají všechny potřebné kanály."""
    issues = {}

    def mark(i, code, message, value):
        issues.setdefault((code, message), {})[i] = float(value)

    head = s.joints[head_points(s)]
    fps = film.fps
    if "head_dir" in s.extra:
        vectors = s.extra["head_dir"][a:b]
        velocity = np.cross(vectors[:-1], vectors[1:]) * (180 / math.pi * fps / 24)
        speed = np.linalg.norm(velocity, axis=1)
        for j in range(2, b - a):
            if not (both[j] and both[j - 1]):
                continue
            accel = np.linalg.norm(velocity[j - 1] - velocity[j - 2]) * fps / 24
            if accel > HEAD_ACCEL:
                mark(a + j, "hlava_zrychleni", "prudká změna otáčení hlavy (°/snímek² při 24 fps)", accel)
            if j >= 4 and both[j - 2] and both[j - 3]:      # vrchol hladkého zvonu se za 4 snímky změní víc, omezovač ne
                span = speed[j - 4:j]
                if span.min() > HEAD_CRUISE and np.ptp(span) < 0.25:
                    mark(a + j - 3, "hlava_radar", "otáčení hlavy stálou rychlostí (°/snímek při 24 fps)", span.mean())

    hands = [s.joints["hand_" + side] for side in "lr" if "hand_" + side in s.joints]
    staff = "staff_tip" in s.extra and "staff_top" in s.joints
    if staff:
        shaft = s.joints["staff_top"] - s.extra["staff_tip"]
        spin = _spin(shaft, a, b)
    for i in range(a, b):
        if not s.visible[i]:
            continue
        frame = film.frames[i]
        extra = frame["actors"][s.tag].get("extra") or {}
        if extra.get("plan_late", 0) > 1.1 / fps:
            mark(i, "pozde_po_strihu", "opožděné spuštění akce z rozvrhu (s)", extra["plan_late"])
        if extra.get("poke", 0) > LEG_POKE:
            mark(i, "noha_v_habitu", "noha proráží hábit (jednotky návrhu)", extra["poke"])
        scale = s.scale[i]
        if staff and np.all(np.isfinite(shaft[i])):
            tilt = ang(shaft[i], np.array([0, 0, 1]))
            if s.action[i] == "walk" and tilt > STAFF_WALK:
                mark(i, "hul_chuze", "příliš velký náklon hole při chůzi (°)", tilt)
            if both[i - a] and hands and spin[i - a] * fps / 24 > STAFF_POP:
                near = min(hands, key=lambda h: _seg_dist(h[i], s.extra["staff_tip"][i], s.joints["staff_top"][i]))
                if np.linalg.norm(near[i] - near[i - 1]) * fps < 0.7 * scale:
                    mark(i, "hul_sama", "hůl se přetáčí u nehybné ruky (°/snímek)", spin[i - a])
        if "item" in s.extra and np.isfinite(s.extra["item"][i]).all() and "hips" in s.joints:
            hips = s.joints["hips"][i]
            for end in (s.joints.get("chest"), s.extra.get("knee_l"), s.extra.get("knee_r")):
                if end is not None and _seg_dist(s.extra["item"][i], hips, end[i]) < 0.115 * scale:
                    mark(i, "predmet_v_tele", "střed drženého předmětu je v těle nebo stehně", 1)
        q = project(film, frame, head[i])
        if q is None:
            continue
        x, y, depth = q
        w, h = film.size
        radius = s.head_radius(i) * w / (2 * depth * math.tan(math.radians(frame["fov"] / 2)))
        if not (-radius < x < w + radius and -radius < y < h + radius):
            continue
        edge = min(x, w - x, y, h - y)
        if edge < radius:
            mark(i, "oriznuta_hlava", "okraj záběru ořezává hlavu (podíl poloměru)", 1 - edge / radius)
        view = np.asarray(frame["cam"]) - head[i]
        if "head_dir" not in s.extra or s.extra["head_dir"][i] @ view < 0.2 * np.linalg.norm(view):
            continue
        # Ořízneme segment rovinou procházející hlavou, teprve pak promítneme jeho viditelnou část.
        for start, end, code in (("staff_tip", "staff_top", "hul_pres_tvar"),
                                 ("elbow_l", "hand_l", "ruka_pres_tvar"), ("elbow_r", "hand_r", "ruka_pres_tvar")):
            if start not in s.extra or end not in s.joints:
                continue
            p0, p1 = s.extra[start][i], s.joints[end][i]
            z0, z1 = (p0 - head[i]) @ frame["forward"], (p1 - head[i]) @ frame["forward"]
            if not math.isfinite(z0 + z1) or min(z0, z1) >= 0:
                continue
            if z0 > 0:
                p0 = p0 + (p1 - p0) * (z0 / (z0 - z1))
            elif z1 > 0:
                p1 = p1 + (p0 - p1) * (z1 / (z1 - z0))
            u, v = project(film, frame, p0), project(film, frame, p1)
            if u and v:
                ratio = _seg_dist(np.array([x, y]), np.array(u[:2]), np.array(v[:2])) / radius
                if ratio < 0.75:
                    mark(i, code, "zákryt tváře před kamerou (podíl poloměru)", 1 - ratio)
    for (code, message), bad in issues.items():
        for run in runs(bad):
            if code == "oriznuta_hlava" and len(run) / fps < 0.2:
                continue
            value = max(bad[i] for i in run)
            rep.add("chyba", code, run[0], f"{s.label}: {message}, maximum {value:.2f}", who=s.label,
                    value=round(value, 3), t_end=film.t(run[-1]))


def _box_depth(p: np.ndarray, q: np.ndarray, box) -> float:
    """Jak hluboko (m) vede úsečka p–q uvnitř kvádru; 0 = mimo."""
    lo, hi = np.asarray(box[0], float), np.asarray(box[1], float)
    pts = p + (q - p) * np.linspace(0, 1, 61)[:, None]
    inside = np.minimum(pts - lo, hi - pts)
    inside[:, 2] = hi[2] - pts[:, 2]                  # kulisa stojí na zemi: zespodu se do ní nevchází
    return max(0.0, float(inside.min(axis=1).max()))


def check_contacts(film: Film, rep: Report) -> None:
    """Dotyky a návaznost: hotová látka proti botě, hůl a chodidlo proti kulise, předmět v ruce, sevřené ruce dvojice, střih."""
    issues: dict = {}

    def mark(tag, i, code, message, value):
        issues.setdefault((tag, code, message), {})[i] = float(value)

    pulls: dict[str, int] = {}
    last = None
    for i, frame in enumerate(film.frames):
        seen = {tag: a for tag, a in (frame.get("actors") or {}).items() if a.get("visible") and a.get("joints")}
        actors = {tag: a for tag, a in seen.items() if a.get("extra")}
        cut = frame.get("cut") or last is None
        for tag, a in actors.items():
            extra, joints, scale = a["extra"], {k: np.array(v, float) for k, v in a["joints"].items()}, float(a.get("scale", 1.0))
            before = last.get(tag) if last else None
            hits = max(extra.get("boot_hits") or (0,))
            if hits > BOOT_HITS and a["action"] not in GROUND_ACTIONS and extra.get("low", 0.0) < LOW_POSE:
                mark(tag, i, "bota_v_latce", "bota proráží hotový hábit (protnuté trojúhelníky)", hits)
            for box in extra.get("avoid") or ():
                if extra.get("staff_tip") and "staff_top" in joints:
                    deep = _box_depth(np.array(extra["staff_tip"], float), joints["staff_top"], box)
                    if deep > BOX_DEEP_M:
                        mark(tag, i, "hul_v_kulise", "hůl prochází kulisou (hloubka v m)", deep)
                for foot in ("foot_l", "foot_r"):
                    deep = _box_depth(joints[foot], joints[foot], box) if foot in joints else 0.0
                    if deep > BOX_DEEP_M:
                        mark(tag, i, "noha_v_kulise", "chodidlo je uvnitř kulisy (hloubka v m)", deep)
            hands = [joints[k] for k in ("hand_l", "hand_r") if k in joints]
            if extra.get("item") and hands:
                item = np.array(extra["item"], float)
                far = min(float(np.linalg.norm(item - h)) for h in hands) / scale
                old = before["extra"].get("item") if before and not cut else None
                if far > ITEM_FAR_M and (old is None or np.linalg.norm(item - np.array(old, float)) > 0.01):
                    mark(tag, i, "vzdaleny_uchop", "předmět se hýbe bez dotyku ruky (vzdálenost v m)", far)
            # sevřené ruce: loutka hlásí dvojici a okamžik sevření, u starších záznamů se pozná tah z názvu gesta
            pulls[tag] = pulls.get(tag, 0) + 1 if extra.get("gesture") == "pull_up" else 0
            gap = None
            if extra.get("contact"):
                other, mine, theirs, held = extra["contact"]
                if held and other in seen:
                    side = {"a": "hand_l", "b": "hand_r"}
                    gap = np.linalg.norm(joints[side[mine]] - np.array(seen[other]["joints"][side[theirs]]))
            elif "contact" not in extra and pulls[tag] and a["action"] == "pull_up":
                near = [b for t, b in seen.items() if t != tag and b["action"] in ("lie", "reach", "pull_up")
                        and math.dist(b["pos"], a["pos"]) < CLASP_NEAR_M]
                if near:
                    gap = min(np.linalg.norm(h - np.array(b["joints"][k])) for b in near for h in hands for k in ("hand_l", "hand_r"))
            if gap is not None:
                if gap / scale > CLASP_M[1]:
                    mark(tag, i, "ruce_rozpojene", "ruce dvojice se při tahu nedotýkají (vzdálenost v m)", gap)
                elif gap / scale < CLASP_M[0]:
                    mark(tag, i, "ruce_splynule", "sevřené dlaně splynuly v jednu (vzdálenost v cm)", gap * 100)
            # střih uprostřed děje: čas běží dál, takže i póza musí navázat (přemístění postavy hlásí loutka)
            if cut and before and not extra.get("teleport") and math.dist(a["pos"], before["pos"]) < CUT_KEEP_M / 2:
                turned = abs(wrap(a["facing"] - before["facing"]))
                if extra.get("head_dir") and before["extra"].get("head_dir"):
                    spin = ang(np.array(extra["head_dir"], float), np.array(before["extra"]["head_dir"], float)) - turned
                    if spin > HEAD_CUT_DEG:
                        mark(tag, i, "strih_hlava", "hlava přes střih přeskočí proti tělu (°)", spin)
                for hand in ("hand_l", "hand_r"):
                    if hand in joints and hand in before["joints"] and turned < 10:
                        jump = float(np.linalg.norm((joints[hand] - a["pos"]) - np.subtract(before["joints"][hand], before["pos"])))
                        if jump > HAND_CUT_M * scale:
                            mark(tag, i, "strih_ruka", "ruka přes střih přeskočí (m)", jump)
        last = actors
    for (tag, code, message), bad in issues.items():
        label = film.series[("actors", tag)].label
        for run in runs(bad):
            value = max(bad[i] for i in run) if code != "ruce_splynule" else min(bad[i] for i in run)
            rep.add("chyba", code, run[0], f"{label}: {message}, nejhůř {value:.2f}", who=label, value=round(value, 3), t_end=film.t(run[-1]))


def _body_points(s: Series, i: int) -> list:
    pts = [s.joints[k][i] for k in s.joints if np.all(np.isfinite(s.joints[k][i]))]
    if not pts and np.all(np.isfinite(s.pos[i])):
        pts = [s.pos[i], s.pos[i] + np.array([0, 0, 1.4 * s.scale[i]])]
    return pts


def _check_frozen(film: Film, rep: Report, s: Series) -> None:
    """Zamrzlá postava: v obraze, nezatmívá se a všechny klouby zůstanou v malé kouli déle než FROZEN_S."""
    if not s.joints and not np.any(np.isfinite(s.pos)):
        return
    names = sorted(k for k in s.joints if k != "staff_top")
    anchor, start = None, 0

    def vec(i):
        if names:
            return np.concatenate([s.joints[k][i] for k in names])
        return s.pos[i]

    def close(end: int) -> None:
        if anchor is not None and (end - start) / film.fps >= FROZEN_S:
            rep.add("varování", "zamrzla", start, f"{s.label}: {(end - start) / film.fps:.1f} s bez pohybu kloubů "
                    f"(do {FROZEN_EPS_M * 100:.0f} cm), v záběru {film.shot_of(start)}", who=s.label,
                    value=round((end - start) / film.fps, 2), t_end=film.t(end - 1))

    for i in range(film.n):
        ok = s.has[i] and s.visible[i] and np.all(np.isfinite(vec(i))) and film.frames[i].get("fade", 0) <= FROZEN_FADE_MAX
        if ok:
            pts = _body_points(s, i)
            ok = any(in_view(film, film.frames[i], p) for p in pts)
        if not ok:
            close(i)
            anchor = None
            continue
        v = vec(i)
        if anchor is None:
            anchor, start = v, i
            continue
        dist = float(np.max(np.linalg.norm((v - anchor).reshape(-1, 3), axis=1)))
        if dist > FROZEN_EPS_M or film.frames[i].get("cut"):
            close(i)
            anchor, start = v, i
    close(film.n)


def _check_screen(film: Film, rep: Report, s: Series) -> None:
    """Akce mimo obraz a příliš velká hlava."""
    off = {}
    big = {}
    hname = head_points(s)
    for i in range(film.n):
        if not (s.has[i] and s.visible[i]):
            continue
        frame = film.frames[i]
        if s.action[i] not in IDLE_ACTIONS:
            pts = _body_points(s, i)
            if pts and not any(in_view(film, frame, p) for p in pts):
                off[i] = s.action[i]
        if hname and s.kind == "actors" and np.all(np.isfinite(s.joints[hname][i])):
            p = project(film, frame, s.joints[hname][i])
            if p is not None:
                frac = HEAD_RADIUS_M * float(s.scale[i]) / (p[2] * math.tan(math.radians(float(frame["fov"])) / 2))
                r_px = frac * film.size[0] / 2          # hlava celá mimo obraz se nepočítá
                seen = -r_px <= p[0] <= film.size[0] + r_px and -r_px <= p[1] <= film.size[1] + r_px
                if frac > HEAD_MAX_FRAC and seen:
                    big[i] = frac
    for run in runs(off):
        if len(run) / film.fps >= OFFSCREEN_S:
            rep.add("varování", "mimo_obraz", run[0], f"{s.label} dělá akci „{off[run[0]]}“ mimo obraz po {len(run) / film.fps:.1f} s",
                    who=s.label, value=round(len(run) / film.fps, 2), t_end=film.t(run[-1]))
    for run in runs(big):
        rep.add("varování", "velka_hlava", run[0], f"hlava {s.label} zabírá až {max(big[i] for i in run) * 100:.0f} % šířky obrazu "
                f"(mez {HEAD_MAX_FRAC * 100:.0f} %)", who=s.label, value=round(max(big[i] for i in run), 3), t_end=film.t(run[-1]))


# ---- kontroly: obraz ------------------------------------------------------------------------------------------------
def image_stats(film: Film) -> dict[int, tuple[float, float, float]]:
    """Pro každý existující snímek: (průměrný jas, 90. percentil, podíl pixelů nad 0,97), jas 0..1."""
    stats = {}
    for i, path in film.images.items():
        with Image.open(path) as im:
            im = im.convert("L")
            im = im.resize((max(1, im.width // 4), max(1, im.height // 4)), Image.BILINEAR)
            arr = np.asarray(im, float) / 255.0
        stats[i] = (float(arr.mean()), float(np.percentile(arr, 90)), float((arr > 0.97).mean()))
    return stats


def check_images(film: Film, rep: Report) -> None:
    if not film.images:
        rep.notes.append("Bez snímků: kontroly obrazu (jas, záblesky) se přeskočily.")
        return
    if len(film.images) < IMAGE_MIN_COVER * film.n:
        rep.notes.append(f"Snímků je jen {len(film.images)} z {film.n}: kontroly obrazu se přeskočily.")
        return
    st = image_stats(film)
    mean = np.full(film.n, np.nan)
    p90 = np.full(film.n, np.nan)
    frac = np.full(film.n, np.nan)
    for i, (m, p, f) in st.items():
        mean[i], p90[i], frac[i] = m, p, f
    fade = np.array([float(f.get("fade", 0) or 0) for f in film.frames])
    rep.tempo["mean_luma"] = round(float(np.nanmean(mean)), 3)
    for k, (a, b) in enumerate(film.shots):
        free = [i for i in range(a, b) if np.isfinite(mean[i]) and fade[i] <= FADE_EPS]
        if len(free) >= 3:
            m, p = float(np.mean(mean[free])), float(np.mean(p90[free]))
            if m < DARK_MEAN and p < DARK_P90:
                rep.add("varování", "tmavy_zaber", a, f"tmavý záběr: průměrný jas {m:.2f}, 90. percentil {p:.2f}", who=f"záběr {k + 1}",
                        value=round(m, 3), t_end=film.t(b - 1))
        for run in runs(i for i in range(a, b) if np.isfinite(mean[i]) and mean[i] < BLACK_MEAN and fade[i] <= FADE_EPS):
            rep.add("chyba", "cerny_snimek", run[0], f"skoro černý obraz mimo zatmívání po {len(run) / film.fps:.2f} s "
                    f"(jas {float(np.mean(mean[run])):.3f})", who=f"záběr {k + 1}", value=round(float(np.mean(mean[run])), 3),
                    t_end=film.t(run[-1]))
        blown = [i for i in range(a, b) if np.isfinite(mean[i]) and fade[i] <= FADE_EPS and (mean[i] > BLOWN_MEAN or frac[i] > BLOWN_FRAC)]
        for run in runs(blown):
            rep.add("varování", "prepaleny", run[0], f"přepálený obraz po {len(run) / film.fps:.2f} s (jas {float(np.max(mean[run])):.2f}, "
                    f"{float(np.max(frac[run])) * 100:.0f} % pixelů bílých)", who=f"záběr {k + 1}",
                    value=round(float(np.max(mean[run])), 3), t_end=film.t(run[-1]))
        # záblesk: krátký vzestup jasu nad okolí; skok jasu: trvalá změna uvnitř záběru
        flashed = set()
        for i in range(a, b):
            if not np.isfinite(mean[i]):
                continue
            around = [j for j in list(range(max(a, i - FLASH_MAX_FRAMES - 4), max(a, i - FLASH_MAX_FRAMES)))
                      + list(range(min(b, i + FLASH_MAX_FRAMES), min(b, i + FLASH_MAX_FRAMES + 4))) if np.isfinite(mean[j])]
            if around and (mean[i] - float(np.median(mean[around])) > FLASH_DELTA
                           or frac[i] - float(np.median(frac[around])) > FLASH_FRAC):
                flashed.add(i)
        for run in runs(flashed):
            if len(run) <= FLASH_MAX_FRAMES:
                peak = max(run, key=lambda q: mean[q] + frac[q])
                rep.add("varování", "zablesk", peak, f"záblesk přes obraz: jas {float(mean[peak]):.2f}, "
                        f"{float(frac[peak]) * 100:.0f} % bílých pixelů, po {len(run) / film.fps:.2f} s",
                        who=f"záběr {k + 1}", value=round(float(mean[peak]), 3), t_end=film.t(run[-1]))
        for i in range(a + 3, b - 2):
            win = [mean[i - 3:i], mean[i:i + 3]]
            if any(not np.all(np.isfinite(w)) for w in win) or i in flashed:
                continue
            if abs(fade[i + 2] - fade[i - 3]) > 0.1:
                continue
            d = float(np.mean(win[1]) - np.mean(win[0]))
            if abs(d) > BRIGHT_STEP and not any(j in flashed for j in range(i - 3, i + 3)):
                rep.add("varování", "skok_jasu", i, f"prudká změna jasu uvnitř záběru o {d:+.2f}", who=f"záběr {k + 1}", value=round(d, 3))


# ---- kontroly: tempo a zvuk -----------------------------------------------------------------------------------------
def check_tempo(film: Film, rep: Report) -> None:
    rows = []
    for k, (a, b) in enumerate(film.shots):
        t0 = film.t(a)
        t1 = film.shot_end_t(k)
        rows.append({"shot": k + 1, "from": round(t0, 2), "to": round(t1, 2), "len": round(t1 - t0, 2),
                     "motion": motion_label(film, a, b - 1) if b - a > 2 else "?"})
    lens = [r["len"] for r in rows]
    rep.tempo.update(shots=rows, cuts=len(rows) - 1, shortest=min(lens), longest=max(lens),
                     mean_len=round(sum(lens) / len(lens), 2), duration=round(film.shot_end_t(len(film.shots) - 1), 2))


def check_audio(film: Film, rep: Report) -> None:
    kinds = Counter(e.get("kind", "?") for e in film.events)
    rep.audio["events"] = dict(sorted(kinds.items()))
    rep.audio["sound_wav"] = (film.folder / "sound.wav").exists()
    steps = sorted(e["t"] for e in film.events if str(e.get("kind")) in STEP_KINDS)
    walks = []
    for s in film.series.values():
        for run in runs(i for i in range(film.n) if s.has[i] and s.visible[i] and s.action[i] in WALK_ACTIONS):
            if len(run) / film.fps >= WALK_MIN_S:
                walks.append((film.t(run[0]), film.t(run[-1]) + 1 / film.fps, s.label, run[0]))
    if not film.events and not walks:
        return
    for t0, t1, who, i in walks:
        if not any(t0 - STEP_MATCH_S <= t <= t1 + STEP_MATCH_S for t in steps):
            rep.add("varování", "chuze_bez_kroku", i, f"{who} chodí {t1 - t0:.1f} s, ale v událostech není žádný krok", who=who,
                    value=round(t1 - t0, 2), t_end=t1)
    if any(s.action.count("walk") for s in film.series.values()):
        span = max(1, round(STEP_MATCH_S * film.fps))
        for e in film.events:
            if str(e.get("kind")) not in STEP_KINDS:
                continue
            t = e["t"]
            if any(t0 - STEP_MATCH_S <= t <= t1 + STEP_MATCH_S for t0, t1, _, _ in walks):
                continue
            # krok mimo chůzi je v pořádku, když postava zrovna něco dělá (otáčí se, usazuje, sedá, dostala ránu…)
            i = min(film.n - 1, max(0, round(t * film.fps)))
            who = [s for s in film.series.values() if e.get("actor") in (None, s.tag)]
            if any(s.has[k] and s.action[k] not in IDLE_ACTIONS for s in who
                   for k in range(max(0, i - span), min(film.n, i + span + 1))):
                continue
            rep.add("info", "krok_bez_chuze", i, f"krok v čase {t:.2f} s, když nikdo nechodí", value=round(t, 2))
    check_gait(film, rep)


def check_gait(film: Film, rep: Report) -> None:
    """Kadence a délka kroku z událostí došlapů (jen když události nesou jméno postavy a nohu)."""
    low, high = CADENCE
    for s in film.series.values():
        steps = sorted((e for e in film.events if str(e.get("kind")) in STEP_KINDS and e.get("actor") == s.tag),
                       key=lambda e: e["t"])
        if len(steps) < 3:
            continue
        scale = float(np.median(s.scale[s.has])) if np.any(s.has) else 1.0
        gaps, lengths, at = [], [], []
        for e, f in zip(steps, steps[1:]):
            gap = f["t"] - e["t"]
            strong = min(float(e.get("strength", 1.0)), float(f.get("strength", 1.0))) > STEP_MIN_STRENGTH
            if STEP_GAP_S[0] < gap < STEP_GAP_S[1] and e.get("foot") != f.get("foot") and strong:
                gaps.append(gap)
                at.append(f["t"])
                if e.get("pos") and f.get("pos"):
                    lengths.append(math.dist(e["pos"][:2], f["pos"][:2]) / scale)
        if not gaps:
            continue
        pairs = [(g + h) / 2 for g, h in zip(gaps, gaps[1:])] or gaps       # po dvou krocích: snímky čas kroku zaokrouhlují
        cadence = [1.0 / g for g in pairs]
        row = rep.actors.setdefault(s.label, {})
        row["kroku"] = len(steps)
        row["kadence"] = (round(min(cadence), 2), round(max(cadence), 2), round(sum(cadence) / len(cadence), 2))
        if lengths:
            row["delka_kroku"] = (round(min(lengths), 2), round(max(lengths), 2), round(sum(lengths) / len(lengths), 2))
        norm = math.sqrt(scale)
        if min(cadence) * norm < low or max(cadence) * norm > high:
            k = max(range(len(cadence)), key=lambda q: max(low - cadence[q] * norm, cadence[q] * norm - high))
            i = min(film.n - 1, max(0, round(at[min(k, len(at) - 1)] * film.fps)))
            rep.add("varování", "kadence", i, f"{s.label}: kadence kroků {min(cadence):.2f}–{max(cadence):.2f} kroku/s je mimo "
                    f"{low}–{high} (při měřítku 1)", who=s.label, value=round(cadence[k], 2))


# ---- kontroly: bossové ----------------------------------------------------------------------------------------------
def check_bosses(film: Film, rep: Report) -> None:
    """Hlídá hraní bossů: přeskočený švih, útočící část mimo obraz, látku pod zemí a záři odtrženou od zdroje."""
    pace = 24.0 / film.fps
    for tag in sorted({tag for f in film.frames for tag in f.get("creatures") or {}}):
        found: dict[tuple, dict[int, float]] = {}
        before, lit = None, []
        for i, frame in enumerate(film.frames):
            rec = (frame.get("creatures") or {}).get(tag) or {}
            now = rec.get("check")
            if not now or not rec.get("visible", True):
                before, lit = None, []
                continue
            attack = rec.get("action") == "attack"
            root, tips = np.array(now["root"]), {k: np.array(v[:3]) for k, v in now["tips"].items()}
            old = {k: np.array(v[:3]) for k, v in before["tips"].items()} if before else {}
            for name, at in tips.items():
                if name in old and not frame.get("cut"):
                    step = float(np.linalg.norm((at - root) - (old[name] - np.array(before["root"])))) / max(0.1, now["tips"][name][3]) / pace
                    if step > (BOSS_SWING if attack else BOSS_JERK):
                        found.setdefault(("boss_svih" if attack else "boss_skok", name), {})[i] = step
            middle = root + (0.0, 0.0, 0.5 * now["height"])
            if attack and in_view(film, frame, middle):
                for name in now["busy"]:
                    at = tips[name] if name in tips else np.array(now["heads"][name])
                    if not in_view(film, frame, at):
                        found.setdefault(("boss_mimo_obraz", name), {})[i] = 1.0
            share, depth = now["cloth"]
            if share > BOSS_CLOTH[0] and depth > BOSS_CLOTH[1]:
                found.setdefault(("latka_pod_zemi", ""), {})[i] = depth
            glows = [np.array(g) for g in now["glows"]]
            staffs = [np.array(j) for r in (frame.get("actors") or {}).values() for name, j in (r.get("joints") or {}).items()
                      if name == "staff_top" and r.get("visible", True)]
            for g in glows:
                near = min((float(np.linalg.norm(g - at)) for at in tips.values()), default=9.0)
                was = min((float(np.linalg.norm(g - at)) for at in old.values()), default=9.0)
                born = len(glows) > len(lit) and not any(np.linalg.norm(g - q) < 1.0 for q in lit)
                born = born and not any(np.linalg.norm(g - q) < near for q in staffs)          # hrdinovo kouzlo vyletí z jeho hole
                if (was < GLOW_LAG[0] and near > GLOW_LAG[1]) or (born and GLOW_BIRTH[0] < near < GLOW_BIRTH[1]):
                    found.setdefault(("zare_mimo_zdroj", ""), {})[i] = near
            before, lit = now, glows
        texts = {"boss_svih": "švih není vidět, {name} urazí za snímek {v:.0%} své délky",
                 "boss_skok": "{name} přeskočí, za snímek urazí {v:.0%} své délky",
                 "boss_mimo_obraz": "při útoku je {name} mimo obraz po {n} snímků",
                 "latka_pod_zemi": "látka je až {v:.2f} m pod zemí",
                 "zare_mimo_zdroj": "záře svítí {v:.3f} m vedle ruky či zbraně, která ji má vydávat (nastav ji přes boss.carry nebo boss.after)"}
        for (code, name), hits in found.items():
            for run in runs(hits):
                if code == "boss_mimo_obraz" and len(run) < BOSS_OUT_FRAMES:
                    continue
                worst = max(hits[i] for i in run)
                rep.add("varování" if code in ("boss_skok", "boss_mimo_obraz") else "chyba", code, run[0], f"{tag} (bytost): "
                        + texts[code].format(name=name, v=worst, n=len(run)), who=f"{tag} (bytost)", value=round(worst, 3), t_end=film.t(run[-1]))


# ---- lint -----------------------------------------------------------------------------------------------------------
def lint(film: Film) -> Report:
    rep = Report(film)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        check_camera(film, rep)
        check_actors(film, rep)
        check_bosses(film, rep)
        check_contacts(film, rep)
        check_images(film, rep)
        check_tempo(film, rep)
        check_audio(film, rep)
    rep.findings.sort(key=lambda x: (x["t"], x["code"]))
    if not film.series:
        rep.notes.append("V trace nejsou záznamy postav: kontroly postav a chůze se přeskočily.")
    return rep


def write_report(rep: Report, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    f = rep.film
    data = {"film": f.name, "dry": f.dry, "duration": rep.tempo.get("duration"), "fps": f.fps,
            "errors": rep.count("chyba"), "warnings": rep.count("varování"), "tempo": rep.tempo, "audio": rep.audio,
            "actors": rep.actors, "notes": rep.notes, "findings": rep.findings}
    (out / "report.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# Kontrola pohybu: {f.name}", "",
             f"Chyb: **{data['errors']}**, varování: **{data['warnings']}**, záběrů: {len(f.shots)}, "
             f"délka {rep.tempo.get('duration')} s, {f.fps:g} sn./s" + (" (jen záznam --dry, bez snímků)" if not f.images else ""), ""]
    lines += [f"- {n}" for n in rep.notes] + ([""] if rep.notes else [])
    lines += ["## Nálezy", ""]
    real = [x for x in rep.findings if x["severity"] != "info"]
    if real:
        lines += ["| čas | záběr | závažnost | kód | kdo | hodnota | popis |", "|---|---|---|---|---|---|---|"]
        for x in real:
            span = f"{x['t']:.2f}" + (f"–{x['t_end']:.2f}" if x.get("t_end") and x["t_end"] - x["t"] > 0.04 else "")
            lines.append(f"| {span} s | {x['shot']} | {x['severity']} | {x['code']} | {x['who']} | {x['value']} | {x['text']} |")
    else:
        lines.append("Žádné.")
    lines += ["", "## Údaje", ""] + [f"- {x['text']}" for x in rep.findings if x["severity"] == "info"]
    lines += ["", "## Tempo", "", "| záběr | od | do | délka | pohyb kamery |", "|---|---|---|---|---|"]
    for r in rep.tempo["shots"]:
        lines.append(f"| {r['shot']} | {r['from']} | {r['to']} | {r['len']} s | {r['motion']} |")
    lines += ["", f"Střihů {rep.tempo['cuts']}, nejkratší záběr {rep.tempo['shortest']} s, nejdelší {rep.tempo['longest']} s, "
              f"průměr {rep.tempo['mean_len']} s."]
    if rep.actors:
        def cell(row: dict, key: str, unit: float, fmt: str) -> str:
            if key not in row:
                return "–"
            return f"{row[key][0] * unit:{fmt}} ({row[key][1]:.2f} s)"

        def span(row: dict, key: str) -> str:
            return f"{row[key][0]:.2f}–{row[key][1]:.2f} (ø {row[key][2]:.2f})" if key in row else "–"

        lines += ["", "## Postavy: nejhorší naměřené hodnoty", "",
                  "| postava | kloub vůči tělu, cm/sn. | skluz stojící nohy, mm | otočka těla, °/s | hlava, °/sn. | lem, °/sn. | "
                  "hůl od středu hlavy, × poloměr | předloktí od středu hlavy, × poloměr | kadence, kroku/s | délka kroku, m |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for who in sorted(rep.actors):
            row = rep.actors[who]
            lines.append(f"| {who} | {cell(row, 'kloub_m', 100, '.1f')} | {cell(row, 'skluz_m', 1000, '.1f')} | "
                         f"{cell(row, 'otocka_dps', 1, '.0f')} | {cell(row, 'head_dir', 1, '.1f')} | {cell(row, 'hem_dir', 1, '.1f')} | "
                         f"{cell(row, 'hul_v_hlave', 1, '.2f')} | {cell(row, 'predlokti_v_hlave', 1, '.2f')} | "
                         f"{span(row, 'kadence')} | {span(row, 'delka_kroku')} |")
    if rep.audio:
        lines += ["", "## Zvukové události", ""]
        lines.append(", ".join(f"{k}: {v}" for k, v in rep.audio["events"].items()) or "žádné události")
        lines.append(f"sound.wav: {'ano' if rep.audio['sound_wav'] else 'ne'}")
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---- pásy -----------------------------------------------------------------------------------------------------------
def font(size: int) -> ImageFont.ImageFont:
    for name in ("arial.ttf", "C:/Windows/Fonts/arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def stamp(draw: ImageDraw.ImageDraw, xy, text: str, fnt) -> None:
    box = draw.textbbox(xy, text, font=fnt)
    draw.rectangle((box[0] - 2, box[1] - 1, box[2] + 2, box[3] + 1), fill=(0, 0, 0))
    draw.text(xy, text, font=fnt, fill=(255, 235, 120))


def follow_crop(film: Film, s: Series, i: int, im: Image.Image) -> Image.Image | None:
    """Výřez obrazu kolem postavy: promítne její klouby kamerou, vezme jejich okolí v poměru stran obrazu."""
    pts = []
    for p in _body_points(s, i):
        q = project(film, film.frames[i], p)
        if q:
            pts.append(q[:2])
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    sx, sy = im.width / film.size[0], im.height / film.size[1]
    cx, cy = (min(xs) + max(xs)) / 2 * sx, (min(ys) + max(ys)) / 2 * sy
    w = max((max(xs) - min(xs)) * sx * FOLLOW_PAD, (max(ys) - min(ys)) * sy * FOLLOW_PAD / film.aspect_h, FOLLOW_MIN_FRAC * im.width)
    w = min(w, im.width)
    h = w * film.aspect_h
    x0 = min(max(0, cx - w / 2), im.width - w)
    y0 = min(max(0, cy - h / 2), im.height - h)
    return im.crop((round(x0), round(y0), round(x0 + w), round(y0 + h)))


def make_sheets(film: Film, shot: int, picks: list[int], title: str, out: Path, stem: str, cols: int, rows: int, tile_w: int,
                cropper=None) -> list[Path]:
    tile_h = round(tile_w * film.aspect_h)
    per = cols * rows
    pages = [picks[k:k + per] for k in range(0, len(picks), per)]
    fnt, head_font = font(max(11, tile_w // 22)), font(max(13, tile_w // 17))
    made = []
    for n, page in enumerate(pages):
        head_h = round(head_font.size * 2.0)
        sheet = Image.new("RGB", (cols * tile_w, head_h + ((len(page) + cols - 1) // cols) * tile_h), (18, 18, 22))
        draw = ImageDraw.Draw(sheet)
        label = f"{title}   list {n + 1}/{len(pages)}" if len(pages) > 1 else title
        draw.text((6, head_h // 4), label, font=head_font, fill=(235, 235, 235))
        for q, i in enumerate(page):
            with Image.open(film.images[i]) as im:
                im = im.convert("RGB")
                if cropper:
                    im = cropper(i, im) or im
                tile = im.resize((tile_w, tile_h), Image.LANCZOS)
            x, y = (q % cols) * tile_w, head_h + (q // cols) * tile_h
            sheet.paste(tile, (x, y))
            d = ImageDraw.Draw(sheet)
            stamp(d, (x + 4, y + 3), f"{film.t(i):.2f} s", fnt)
            if film.frames[i].get("cut"):
                stamp(d, (x + tile_w - tile_w // 6, y + 3), "střih", fnt)
            d.rectangle((x, y, x + tile_w - 1, y + tile_h - 1), outline=(18, 18, 22))
        path = out / (f"{stem}.png" if len(pages) == 1 else f"{stem}_{n + 1}.png")
        sheet.save(path)
        made.append(path)
    return made


def strips(film: Film, step: int, cols: int, rows: int, tile_w: int, follow: str | None, with_follow: bool, out: Path) -> list[Path]:
    if not film.images:
        raise SystemExit(f"Film {film.name}: bez snímků nejdou pásy vytvořit (jen záznam --dry).")
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("shot_*.png"):
        old.unlink()
    made = []
    for k, (a, b) in enumerate(film.shots):
        picks = [i for i in range(a, b, step) if i in film.images]
        if not picks:
            continue
        t0, t1 = film.t(a), film.shot_end_t(k)
        title = (f"Záběr {k + 1}/{len(film.shots)}   {t0:.2f}–{t1:.2f} s   délka {t1 - t0:.2f} s   "
                 f"každý {step}. snímek = {film.fps / step:g} sn./s   {film.name}")
        made += make_sheets(film, k + 1, picks, title, out, f"shot_{k + 1:02d}", cols, rows, tile_w)
        tag_series = choose_follow(film, a, b, follow) if with_follow else None
        if tag_series is not None:
            s = tag_series
            seen = [i for i in picks if s.has[i] and s.visible[i] and any(in_view(film, film.frames[i], p) for p in _body_points(s, i))]
            if len(seen) >= FOLLOW_MIN_VISIBLE * len(picks) and seen:
                made += make_sheets(film, k + 1, seen, title + f"   výřez: {s.label}", out, f"shot_{k + 1:02d}_follow_{s.tag}",
                                    cols, rows, tile_w, cropper=lambda i, im, s=s: follow_crop(film, s, i, im))
    return made


def choose_follow(film: Film, a: int, b: int, forced: str | None) -> Series | None:
    best, best_n = None, 0
    for s in film.series.values():
        if forced and s.tag != forced:
            continue
        if not s.joints:
            continue
        seen = sum(1 for i in range(a, b) if s.has[i] and s.visible[i] and any(in_view(film, film.frames[i], p) for p in _body_points(s, i)))
        if seen > best_n:
            best, best_n = s, seen
    return best


# ---- souhrn ---------------------------------------------------------------------------------------------------------
def summary(names: list[str] | None, dry: bool = False) -> int:
    if not names:
        found = {p.parent.name for p in WORK.glob("*/trace.json") if p.parent.name not in ("dry", "check")}
        found |= {p.parent.name for p in (WORK / "dry").glob("*/trace.json")}
        names = sorted(found)
    rows, skipped = [], []
    for name in names:
        try:
            film = load_film(name, dry)
        except SystemExit:
            skipped.append(name)
            continue
        rep = lint(film)
        write_report(rep, WORK / "check" / name)
        rows.append((name, rep))
    out = WORK / "check"
    out.mkdir(parents=True, exist_ok=True)
    head = ["| film | délka | záběrů | nejkr. | nejdl. | chyby | varování | nejčastější nález | začátek kamery | závěr kamery |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    lines = list(head)
    ends = Counter()
    for name, rep in rows:
        top = ", ".join(f"{c}×{n}" for c, n in rep.by_code().most_common(3)) or "–"
        t = rep.tempo
        ends[t["end_motion"]] += 1
        lines.append(f"| {name} | {t['duration']} s | {t['cuts'] + 1} | {t['shortest']} | {t['longest']} | {rep.count('chyba')} | "
                     f"{rep.count('varování')} | {top} | {t['start_motion']} | {t['end_motion']} |")
    text = "\n".join(lines)
    repeated = [f"„{k}“: {v}× z {len(rows)} filmů" for k, v in ends.most_common() if v > 1]
    tail = ("\n\nOpakující se závěr kamery: " + "; ".join(repeated)) if repeated else ""
    if skipped:
        tail += "\n\nBez trace.json (přeskočeno): " + ", ".join(skipped)
    (out / "summary.md").write_text("# Souhrn kontroly pohybu\n\n" + text + tail + "\n", encoding="utf-8")
    print(text + tail)
    return 0


# ---- samotest -------------------------------------------------------------------------------------------------------
def _synthetic(defects: bool) -> tuple[dict, list, dict]:
    """Umělý film 12 s, 24 sn./s, dva záběry (střih v 6,0 s). S defects=True obsahuje vady, jinak je čistý."""
    fps, n = 24, 288
    frames = []
    hero_pos = lambda t: np.array([min(t, 6.0) * 1.2, 0.0, 0.0])
    stride = 1.2  # m za cyklus kroku (1 s)

    def foot_x(t: float, off: float) -> tuple[float, bool]:
        cyc, u = divmod(t + off, 1.0)
        if u < 0.5:
            return cyc * stride - off * stride + 0.0, True
        k = (u - 0.5) / 0.5
        k = (1 - math.cos(math.pi * k)) / 2
        return (cyc + k) * stride - off * stride, False

    frozen_hero = {}
    for i in range(n):
        t = i / fps
        walking = t < 6.0
        tt = min(t, 6.0 - 1 / fps) if not walking else t
        root = hero_pos(t)
        # kamera: v 1. záběru jede s hrdinou, ve 2. pomalu couvá od stojícího hrdiny
        if walking:
            cam = root + np.array([1.0, -6.0, 1.6])
            target = root + np.array([0, 0, 1.0])
        else:
            cam = hero_pos(6.0) + np.array([2.5, 6.0 + 0.3 * (t - 6.0), 1.6])
            target = hero_pos(6.0) + np.array([0.5, 0, 1.0])
        if defects and i >= 48:
            cam = cam + np.array([0.35, 0, 0])  # skok kamery o 35 cm ve 2,0 s
        fwd = target - cam
        fwd /= np.linalg.norm(fwd)
        right = np.cross(fwd, [0, 0, 1])
        right /= np.linalg.norm(right)
        # hrdina
        breathe = 0.04 * math.sin(2 * math.pi * t / 2.0)
        swing = math.sin(2 * math.pi * tt) * 0.2 if walking else 0.0
        fl, pl = foot_x(tt, 0.0)
        fr, pr = foot_x(tt, 0.5)
        if not walking:
            fl, pl = frozen_hero.setdefault("fl", foot_x(5.99, 0.0))
            fr, pr = frozen_hero.setdefault("fr", foot_x(5.99, 0.5))
        if defects and 72 <= i < 78 and pl:
            fl += 0.03 * (i - 71)  # klouzání ukotvené nohy
        facing = 0.0
        if 8.0 <= t:
            if defects:
                facing = 120.0 if i >= 8 * fps + 3 else 40.0 * (i - 8 * fps)  # otočka 120° za 3 snímky
            else:
                facing = 120.0 * min(1.0, (t - 8.0) / 1.5)
        hand_r = root + np.array([0.25, swing, 0.8 + breathe])
        if defects and i == 5 * fps:  # kloub skočí o 0,6 m na jediný snímek
            hand_r = hand_r + np.array([0.0, 0.0, 0.6])
        head = root + np.array([0, 0, 1.35 + breathe])
        if defects and 9.0 <= t < 9.5:
            hand_r = head + np.array([0.02, 0, 0.0])  # ruka v hlavě
        # údaje "extra": hlava a lem se otáčejí s tělem; ve vadném filmu se lem ve 4,0 s obrátí a hůl v 10,0–10,5 s projde hlavou
        look = np.array([math.cos(math.radians(facing)), math.sin(math.radians(facing)), 0.0])
        hem = -look if defects and i >= 4 * fps else look
        staff_x = 0.0 if defects and 10.0 <= t < 10.5 else 0.3
        extra = {"head_dir": look.tolist(), "hem_dir": hem.tolist(), "head_r": 0.2,
                 "elbow_l": (root + [-0.25, 0, 1.05]).tolist(), "elbow_r": (root + [0.25, 0, 1.05]).tolist(),
                 "staff_tip": (root + [staff_x, 0, 0.0]).tolist()}
        hero = {"pos": root.tolist(), "facing": facing, "visible": True, "scale": 1.0,
                "joints": {"head": head.tolist(), "chest": (root + [0, 0, 1.0 + breathe]).tolist(), "hips": (root + [0, 0, 0.7]).tolist(),
                           "hand_l": (root + [-0.25, -swing, 0.8 + breathe]).tolist(), "hand_r": hand_r.tolist(),
                           "foot_l": [fl, root[1] + 0.1, 0.0], "foot_r": [fr, root[1] - 0.1, 0.0],
                           "staff_top": (root + [staff_x, 0, 1.8]).tolist()},
                "planted": {"l": bool(pl), "r": bool(pr)}, "action": "walk" if walking else "idle", "extra": extra}
        # postava, která v 2. záběru stojí
        base = hero_pos(6.0) + np.array([1.8, 0.6, 0.0])
        sway = 0.0 if (defects and t >= 7.0) else 0.06 * math.sin(2 * math.pi * t / 2.0)
        # ruka švihne přes střih v 6,0 s a hned za ním dojede: plynulý pohyb, který nesmí vyjít jako skok kloubu
        reach = 0.17 * min(7, max(0, i - 138)) + sum(d for k, d in ((145, 0.03), (146, 0.02), (147, 0.01)) if i > k)
        npc = {"pos": base.tolist(), "facing": 180.0, "visible": i >= 138, "scale": 1.0,
               "joints": {"head": (base + [0, 0, 1.35]).tolist(), "chest": (base + [0, 0, 1.0]).tolist(),
                          "hips": (base + [0, 0, 0.7]).tolist(), "hand_l": (base + [-0.25, reach, 0.8 + sway]).tolist(),
                          "hand_r": (base + [0.25, 0, 0.8 - sway]).tolist(), "foot_l": (base + [0, 0.1, 0]).tolist(),
                          "foot_r": (base + [0, -0.1, 0]).tolist(), "staff_top": (base + [0.3, 0, 1.8]).tolist()},
               "planted": {"l": True, "r": True}, "action": "idle"}
        # dotyky: v čistém filmu hrdina nese předmět, drží partnera za ruku a hůl míjí kulisu
        extra.update(boot_hits=[2, 5] if not 20 <= i < 24 else [60, 0], low=0.0 if not 20 <= i < 24 else 0.4, teleport=i == 0, avoid=[[[2.0, 0.5, 0.0], [3.0, 0.9, 0.4]]], contact=None)
        if 200 <= i < 206:
            extra["item"] = (np.array(hero["joints"]["hand_l"]) - [0.06, 0.0, 0.02]).tolist()
        if 262 <= i < 274:
            extra["contact"] = ["npc", "a", "b", True]
            npc["joints"]["hand_r"] = (np.array(hero["joints"]["hand_l"]) - [0.08, 0, 0]).tolist()
        npc["action"] = "reach" if 255 <= i < 281 else "idle"
        if 255 <= i < 262:
            npc["joints"]["hand_r"] = (np.array(npc["joints"]["hand_r"]) + (np.array(hero["joints"]["hand_l"]) - [0.08, 0, 0] - npc["joints"]["hand_r"]) * ((i - 254) / 8)).tolist()
        if 274 <= i < 281:
            npc["joints"]["hand_r"] = (np.array(npc["joints"]["hand_r"]) + (np.array(hero["joints"]["hand_l"]) - [0.08, 0, 0] - npc["joints"]["hand_r"]) * ((281 - i) / 8)).tolist()
        if defects:
            if 110 <= i <= 112:
                extra.update(boot_hits=[0, 60], low=0.1)
            if 20 <= i <= 60:
                extra["avoid"] = [[[1.0, -0.4, 0.0], [2.4, 0.4, 0.4]]]
            if 200 <= i <= 202:
                extra["item"] = (root + [0.8, 0, 0.1 * (i - 199)]).tolist()
            if 262 <= i < 266:
                extra["contact"][1] = "b"
            if 266 <= i < 270:
                npc["joints"]["hand_r"] = hero["joints"]["hand_l"]
            if i >= 144 and i < 147:
                extra["head_dir"] = [0.0, 1.0, 0.0]
                hero["joints"]["hand_l"] = (root + [-0.25, 0.4, 1.2]).tolist()
            if 12 <= i <= 20:
                angle = math.radians((i - 12) * 12)
                extra["head_dir"] = [math.cos(angle), math.sin(angle), 0]
            if 29 <= i <= 35:
                extra["staff_tip"] = (root + [1.1, 0, 0]).tolist()
            if 46 <= i <= 48:
                extra["item"] = hero["joints"]["chest"]
            if 84 <= i <= 91:
                hero["joints"]["head"] = (head + right * 2.2).tolist()
            if 60 <= i <= 63:
                extra["poke"] = 7.0
            if i == 144:
                extra["plan_late"] = 1.2
            if i == 167:
                extra["staff_tip"] = (root + [1.1, 0, 0]).tolist()
            if 250 <= i <= 256:
                pos = head + 0.4 * (cam - head) / np.linalg.norm(cam - head)
                extra["staff_tip"] = (pos - [0, 0, 1.2]).tolist()
                hero["joints"]["staff_top"] = (pos + [0, 0, 0.4]).tolist()
                hero["joints"]["hand_l"] = pos.tolist()
        # boss: v 1,0 s švihne, v 2,0–2,3 s útočí rukou nad obrazem, v 3,0 s mu klesne plášť pod zem, ve 4,0 s záře zůstane o snímek pozadu
        den = root + np.array([0.0, 3.0, 0.0])
        lift = (lambda k: 0.9 * math.sin(k / 30.0) + (1.4 * min(1.0, max(0.0, (k - 23) / 2.0)) if defects else 0.0))
        paw = lambda k: hero_pos(k / fps) + np.array([0.5, 3.0, 1.2 + 0.2 * lift(k)])
        fist = paw(i) + (np.array([0.0, 0.0, 9.0]) if defects and (48 <= i < 56 or i == 200) else 0.0)
        boss = {"pos": den.tolist(), "visible": True, "action": "attack" if 12 <= i < 60 else "idle",
                "joints": {"head": (den + [0, 0, 2.0 + breathe]).tolist()}, "check": {
            "root": den.tolist(), "tips": {"hand0": fist.tolist() + [0.3 if defects else 1.2]}, "heads": {"head0": (den + [0, 0, 2.0]).tolist()},
            "busy": ["hand0", "head0"] if 12 <= i < 60 else [], "cloth": [0.2, 0.3] if defects and 72 <= i < 80 else [0.0, 0.0],
            "glows": [paw(i - 1 if defects else i).tolist()] if 96 <= i < 110 else [], "height": 2.4}}
        frames.append({"t": round(t, 4), "cut": i in (0, 6 * fps), "fov": 40.0, "cam": [round(float(v), 4) for v in cam],
                       "forward": [round(float(v), 5) for v in fwd], "right": [round(float(v), 5) for v in right], "fade": 0.0,
                       "actors": {"hero": hero, "npc": npc}, "creatures": {"boss": boss}})
    # čistý film: došlapy po 0,5 s (2 kroky/s); kroky při otočce v 8,2 a 8,7 s jsou vysvětlené akcí "turn"
    events = [] if defects else [{"t": round(0.5 * k + 0.25, 3), "kind": "step", "strength": 1.0, "actor": "hero",
                                  "foot": "lr"[k % 2], "pos": [0.6 * k, 0.0, 0.0]} for k in range(12)]
    if not defects:
        events += [{"t": 8.2, "kind": "step", "strength": 0.5, "actor": "hero", "foot": "l", "pos": [7.2, 0.1, 0.0]},
                   {"t": 8.7, "kind": "step", "strength": 0.5, "actor": "hero", "foot": "r", "pos": [7.2, -0.1, 0.0]}]
        for i, frame in enumerate(frames):
            if 8.0 <= i / fps < 9.5:
                frame["actors"]["hero"]["action"] = "turn"
    return {"fps": fps, "cuts": [0.0, 6.0], "frames": frames}, events, {"size": [1280, 544]}


def _sound_trace() -> tuple[dict, list]:
    """Umělý záznam pro přejímku zvuku: vlk se dvěma tlamami v detailu, úder řetězem, kouzlo na hůl a přistání hmyzu.
    Události jsou obecné, jak je hlásí rig (rána do kamene, dupnutí, krok) – bez choreografie jsou všechny špatně."""
    fps, frames = 24, []
    for i in range(8 * fps):
        t = i / fps
        shot = int(t // 2)                                        # čtyři dvouvteřinové záběry, v každém jeden tvor
        local = t - 2 * shot
        here = {"pos": [0, 0, 0], "visible": True, "action": "idle", "jaw": 0.0, "mouth": [0, 0, 1.5], "feet": {}, "planted": {}}
        if shot == 0:                                             # detail: tlamy se otevřou v 0,5 s
            here.update(jaw=0.0 if local < 0.5 else 0.5, joints={"maw_a": [-0.3, 0, 1.5], "maw_b": [0.3, 0, 1.5], "fl_paw": [0, 0, 0]})
        elif shot == 1:                                           # řetěz švihne k hrdinovi, zásah v 1,0 s záběru
            at = [1.5 * min(1.0, local), 0, 1.0]
            here.update(action="attack", effector=at, strike=[1.5, 0, 1.0], joints={"ch_r_4": at, "robe_1": [0, 0, 0.5], "claw_r": [0, 0, 1]})
        elif shot == 2:                                           # kouzlo: místo zásahu stojí celou dobu
            here.update(action="attack", effector=[1.5, 0, 1.0], strike=[1.5, 0, 1.0], joints={"staff": [0, 0, 1.6], "robe_1": [0, 0, 0.5]})
        else:                                                     # hmyz: šest nohou ve vzduchu, v 1,0 s dosedne
            feet = {str(k): [0.4 * k - 1, 0, 0] for k in range(6)}
            here.update(feet=feet, planted={k: local >= 1.0 for k in feet}, joints={"mand_l": [0, 0, 1], "torso": [0, 0, 1]})
        frames.append({"t": round(t, 4), "cut": i % (2 * fps) == 0, "fov": 40.0, "cam": [0.5, -5.0, 1.2], "forward": [0, 1, 0], "right": [1, 0, 0],
                       "actors": {"hero": {"pos": [1.5, 0, 0], "visible": True, "joints": {"staff_top": [1.6, 0, 1.7], "chest": [1.5, 0, 1.0]}}},
                       "creatures": {f"tvor{shot}": here}})
    events = [{"t": 3.0, "kind": "impact", "actor": "tvor1", "pos": [1.5, 0, 1.0], "strength": 1.0, "material": "stone"},
              {"t": 5.0, "kind": "stomp", "actor": "tvor2", "pos": [1.5, 0, 1.0], "strength": 1.0, "surface": "stone"},
              {"t": 7.0, "kind": "step", "actor": "tvor3", "pos": [0, 0, 0], "strength": 1.0, "surface": "stone"}]
    return {"fps": fps, "frames": frames}, events


def selftest_sound() -> list:
    """Přejímka zvuku musí v obecných událostech najít chybějící hlas, řetěz, kouzlo i nohy, po choreografii mlčet
    a poznat ruch utopený v hudbě. Zvuky se nevyrábějí, stačí jejich jména a časy."""
    from sound import action, events as ev_mod, mix
    trace, events = _sound_trace()
    cam = mix.Camera(trace, 8.0, 16 / 9)

    def heard(evs):
        return [mix.Instance(k, e["kind"], cue.sound, e["t"], 0, np.zeros((1, 2)), cue.layer, cue.important, cue.main, False, 0.0, "peak",
                             actor=e.get("actor", ""), head=str(e.get("head", ""))) for k, e in enumerate(evs) for cue in ev_mod.resolve(e)]
    plain = action.coverage(events, trace, cam, heard(events))[1]
    done = action.coverage(events, trace, cam, heard(action.choreograph(events, trace, cam)))[1]
    problems = [f"přejímka zvuku po choreografii hlásí: {line}" for line in done]
    for label, part in (("obě tlamy v detailu", "hlava b"), ("řetěz", "úder (chain)"), ("kouzlo", "úder (spell)"), ("nohy hmyzu", "přistání na nohy")):
        found = any(part in line for line in plain)
        print(f"  {'OK ' if found else 'CHYBÍ'} zvuk: {label}")
        if not found:
            problems.append(f"přejímka zvuku nenašla: {label}")
    n, r = mix.SR, np.random.default_rng(1)
    noise = r.normal(0, 0.05, (n, 2))
    burst = r.normal(0, 0.05, (4800, 2)) * np.exp(-np.arange(4800) / 1200)[:, None]
    for level, want in ((0.4, True), (2.0, False)):
        step = mix.Instance(0, "step", "step_stone", 0.5, n // 2, burst * level, "foley", False, True, False, 0.0, "peak")
        if bool(mix.foley_under_music([step], noise, n)[1]) != want:
            problems.append(f"krok {level:g}× hudba: kontrola utopených ruchů má říct {'vada' if want else 'v pořádku'}")
    return problems
# Snímky ze čtvrtého posudku (zkouška pohybu v5), na kterých dřívější kontrola mlčela: kód nálezu, snímek filmu, záznam postav.
REVIEW_CASES = (
    ("bota_v_latce", "M286", (
        {"child2": {"pos": [6.862, -10.068, 0.05], "facing": -35.87, "visible": True, "scale": 0.6, "action": "run",
             "joints": {"foot_l": [6.685, -9.894, 0.068], "foot_r": [7.028, -10.234, 0.065]}, "extra": {"boot_hits": [89, 78]}}},
    )),
    ("hul_v_kulise", "M454", (
        {"ada1": {"pos": [9.867, -9.864, 0.05], "facing": -6.39, "visible": True, "scale": 1.0, "action": "walk",
             "joints": {"staff_top": [10.307, -9.487, 1.74]}, "extra": {"staff_tip": [10.0, -9.582, 0.083], "avoid": [[[9.15, -9.81, 0.05], [10.85, -9.39, 0.35]]]}}},
    )),
    ("vzdaleny_uchop", "M699-701", (
        {"hero0": {"pos": [12.02, -10.42, 0.05], "facing": -55.99, "visible": True, "scale": 1.0, "action": "kneel",
             "joints": {"hand_l": [12.476, -10.388, 0.697], "hand_r": [12.148, -10.709, 0.323]}, "extra": {"item": None}}},
        {"hero0": {"pos": [12.02, -10.42, 0.05], "facing": -55.99, "visible": True, "scale": 1.0, "action": "kneel",
             "joints": {"hand_l": [12.476, -10.388, 0.697], "hand_r": [12.148, -10.708, 0.322]}, "extra": {"item": [12.32, -10.74, 0.05]}}},
        {"hero0": {"pos": [12.02, -10.42, 0.05], "facing": -55.99, "visible": True, "scale": 1.0, "action": "kneel",
             "joints": {"hand_l": [12.477, -10.388, 0.697], "hand_r": [12.149, -10.708, 0.32]}, "extra": {"item": [12.286, -10.738, 0.116]}}},
    )),
    ("ruce_rozpojene", "M937", (
        {"hero0": {"pos": [11.6, -10.3, 0.05], "facing": -146.0, "visible": True, "scale": 1.0, "action": "lie",
             "joints": {"hand_l": [11.526, -10.65, 0.631], "hand_r": [11.636, -9.771, 0.107]}, "extra": {}},
         "ada1": {"pos": [10.94, -10.63, 0.05], "facing": -8.0, "visible": True, "scale": 1.0, "action": "pull_up",
             "joints": {"hand_l": [11.225, -10.21, 0.668], "hand_r": [11.369, -10.74, 0.678]}, "extra": {"gesture": "pull_up"}}},
    )),
    ("ruce_splynule", "M960", (
        {"hero0": {"pos": [11.6, -10.3, 0.05], "facing": -146.0, "visible": True, "scale": 1.0, "action": "reach",
             "joints": {"hand_l": [11.138, -10.729, 0.793], "hand_r": [11.386, -9.939, 0.66]}, "extra": {}},
         "ada1": {"pos": [10.94, -10.63, 0.05], "facing": -8.0, "visible": True, "scale": 1.0, "action": "pull_up",
             "joints": {"hand_l": [11.117, -10.233, 0.712], "hand_r": [11.138, -10.723, 0.798]}, "extra": {"gesture": "pull_up"}}},
    )),
    ("strih_hlava", "M180-181", (
        {"hero0": {"pos": [9.541, -11.338, 0.05], "facing": 156.0, "visible": True, "scale": 1.0, "action": "idle",
             "joints": {"hand_l": [9.352, -11.617, 0.484], "hand_r": [9.499, -10.888, 0.697]}, "extra": {"head_dir": [-0.9307, 0.3553, -0.0865]}}},
        {"hero0": {"pos": [9.541, -11.338, 0.05], "facing": 156.0, "visible": True, "scale": 1.0, "action": "idle",
             "joints": {"hand_l": [9.349, -11.616, 0.487], "hand_r": [9.501, -10.888, 0.697]}, "extra": {"head_dir": [-0.7032, -0.7101, -0.0357]}}},
    )),
)


def selftest() -> int:
    """Čistý umělý záznam nesmí mít žádný nález, vadný musí mít všechny nasazené vady. Totéž pro přejímku zvuku."""
    clean_trace, clean_events, meta = _synthetic(False)
    bad_trace, bad_events, _ = _synthetic(True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, trace, dark in (("cisty", clean_trace, False), ("vadny", bad_trace, True)):
            folder = Path(tmp) / name
            folder.mkdir()
            for i in range(len(trace["frames"])):
                level = 100 if i < 144 or not dark else 12      # vadný film: 2. záběr je tmavý
                if dark and 100 <= i < 103:
                    level = 255                                 # a v 1. záběru je třísnímkový záblesk
                Image.new("L", (64, 27), level).save(folder / f"f_{i:05d}.png")
        clean = lint(Film("selftest_cisty", Path(tmp) / "cisty", clean_trace, meta, clean_events))
        bad = lint(Film("selftest_vadny", Path(tmp) / "vadny", bad_trace, meta, bad_events))
    problems = []
    real = [x for x in clean.findings if x["severity"] != "info"]
    for x in real:
        problems.append(f"čistý záznam má nález {x['code']} v {x['t']} s: {x['text']}")
    if any(x["code"] == "krok_bez_chuze" for x in clean.findings):
        problems.append("čistý záznam: krok při otočce (akce turn) vyšel jako krok bez chůze")
    gait = clean.actors.get("hero", {})
    if not (1.9 <= gait.get("kadence", (0, 0, 0))[2] <= 2.1 and 0.55 <= gait.get("delka_kroku", (0, 0, 0))[2] <= 0.65):
        problems.append(f"čistý záznam: kadence a délka kroku nevyšly (2 kroky/s, 0,6 m): {gait}")
    expected = {"cam_skok": "skok kamery", "kloub_skok": "skok kloubu", "klouzani": "klouzání chodidla", "otocka": "rychlá otočka",
                "zamrzla": "zamrzlá postava", "zablesk": "záblesk", "tmavy_zaber": "tmavý záběr", "ruka_v_hlave": "ruka v hlavě", "chuze_bez_kroku": "chůze bez kroků",
                "hlava_skok": "škubnutí hlavy", "lem_skok": "přetočení lemu", "hul_v_hlave": "hůl v hlavě",
                "predlokti_v_hlave": "předloktí v hlavě", "hlava_radar": "rovnoměrná otočka hlavy",
                "hlava_zrychleni": "škubnutí krku", "hul_chuze": "nakloněná hůl", "hul_sama": "samovolná hůl",
                "hul_pres_tvar": "hůl před tváří", "ruka_pres_tvar": "ruka před tváří",
                "pozde_po_strihu": "opožděná akce", "predmet_v_tele": "předmět v těle", "noha_v_habitu": "noha skrz hábit",
                "bota_v_latce": "bota skrz hotovou látku", "hul_v_kulise": "hůl v kulise", "noha_v_kulise": "noha v kulise",
                "vzdaleny_uchop": "předmět přiletěl sám", "ruce_rozpojene": "sevření naprázdno", "ruce_splynule": "splynulé dlaně",
                "strih_hlava": "skok hlavy přes střih", "strih_ruka": "skok ruky přes střih", "oriznuta_hlava": "ořez tváře",
                "boss_svih": "přeskočený švih bosse", "boss_skok": "skok ruky bosse", "boss_mimo_obraz": "útočící ruka mimo obraz",
                "latka_pod_zemi": "látka pod zemí", "zare_mimo_zdroj": "záře mimo zdroj"}
    codes = {x["code"] for x in bad.findings}
    for code, label in expected.items():
        mark = "OK " if code in codes else "CHYBÍ"
        print(f"  {mark} {label} ({code})")
        if code not in codes:
            problems.append(f"vadný záznam: {label} nenalezena")
    print(f"  čistý záznam: {len(real)} nálezů; vadný: {len(bad.findings)} nálezů")
    for code, where, shots in REVIEW_CASES:
        frames = [{"t": i / 24, "cut": i == 0 or code.startswith("strih"), "fov": 40.0, "cam": [0, 0, 0], "forward": [0, 1, 0],
                   "right": [1, 0, 0], "actors": actors} for i, actors in enumerate(shots)]
        rep = Report(Film("posudek", Path("."), {"fps": 24, "frames": frames}, meta, []))
        check_contacts(rep.film, rep)
        found = {x["code"] for x in rep.findings}
        print(f"  {'OK ' if code in found else 'CHYBÍ'} snímek z posudku {where} ({code})")
        if code not in found:
            problems.append(f"snímek z posudku {where}: {code} nenalezeno")
    # měření času: vady jsou nasazené v 2,0 s (kamera), 3,0–3,25 s (klouzání), 5,0 s (kloub), 8,0 s (otočka), 7,0 s (zamrzlá)
    for code, lo, hi in (("cam_skok", 1.9, 2.1), ("klouzani", 2.9, 3.4), ("kloub_skok", 4.9, 5.1), ("otocka", 7.9, 8.3),
                         ("zamrzla", 6.9, 8.6), ("ruka_v_hlave", 8.9, 9.1), ("hlava_skok", 7.9, 8.3), ("lem_skok", 3.9, 4.1),
                         ("hul_v_hlave", 9.9, 10.1), ("predlokti_v_hlave", 8.9, 9.1)):
        if not any(x["code"] == code and lo <= x["t"] <= hi for x in bad.findings):
            problems.append(f"{code}: nález není v očekávaném čase {lo}–{hi} s")
    problems += selftest_sound()
    if problems:
        print("SAMOTEST SELHAL:\n  " + "\n  ".join(problems))
        return 1
    print("Samotest prošel.")
    return 0


# ---- příkazy --------------------------------------------------------------------------------------------------------
def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film", nargs="?", help="id filmu, nebo all pro souhrn všech")
    ap.add_argument("command", nargs="?", choices=["strips", "lint", "summary", "all"], default="all")
    ap.add_argument("--step", type=int, default=2, help="každý kolikátý snímek do pásu (2 = 12 sn./s)")
    ap.add_argument("--cols", type=int, default=STRIP_COLS)
    ap.add_argument("--rows", type=int, default=STRIP_ROWS)
    ap.add_argument("--tile", type=int, default=STRIP_TILE_W, help="šířka políčka v pixelech")
    ap.add_argument("--follow", help="tag postavy pro výřez (jinak se vybere sama)")
    ap.add_argument("--no-follow", action="store_true", help="bez výřezů sledujících postavu")
    ap.add_argument("--dry", action="store_true", help="použít záznam z build/cinematics/dry/<film>")
    ap.add_argument("--strict", action="store_true", help="návratový kód 1, když lint najde chyby")
    ap.add_argument("--selftest", action="store_true", help="ověří linter na umělém záznamu s úmyslnými vadami")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not args.film:
        ap.error("chybí id filmu (nebo all summary, nebo --selftest)")
    if args.film == "all":
        return summary(None, args.dry)
    if args.command == "summary":
        return summary([args.film], args.dry)
    film = load_film(args.film, args.dry)
    out = WORK / "check" / film.name
    code = 0
    if args.command in ("strips", "all"):
        if film.images:
            made = strips(film, max(1, args.step), args.cols, args.rows, args.tile, args.follow, not args.no_follow, out)
            print(f"Pásy: {len(made)} listů v {out}")
        elif args.command == "strips":
            print("Bez snímků nejdou pásy vytvořit.")
            return 1
    if args.command in ("lint", "all"):
        rep = lint(film)
        write_report(rep, out)
        print(f"{film.name}: chyb {rep.count('chyba')}, varování {rep.count('varování')}; záběrů {len(film.shots)}, "
              f"závěr kamery: {rep.tempo['end_motion']}; report v {out / 'report.md'}")
        if args.strict and rep.count("chyba"):
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main())

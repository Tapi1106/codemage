"""Mixér filmové zvukové stopy (numpy): kulisa, ruchy, smyčky, efekty, hudba → −18 LUFS, špička ≤ −2,5 dBTP
(rezerva pro AAC a Vorbis; hotový soubor hlídá build.py).

Vstup: META scény (klíč "sound", staré "audio"/"music" ještě fungují), události z events.json a záznam kamery
z trace.json. Každá událost se převede na zvuky knihovny, jejich bod synchronizace se zarovná na čas události,
hlasitost a strana se spočítají z polohy vůči kameře v každém snímku (přes střih s přechodem), zdroje mimo
obraz jsou tišší a blíž středu, přidá se dozvuk prostoru.

Hierarchie: ruchy (kroky, látka) obraz jen podpírají – nejsou nejhlasitější vrstvou a pod důležitými efekty
ustoupí. Hudba se ztlumí jen krátce pod náběhem důležité události (ne pod celým jejím dozněním) a jen ve
středním pásmu. Podklad (kulisa a souvislé smyčky) ve středním pásmu jemně uhne i drobným dějům – ťuknutí hole,
šustnutí látky, nabíjení kouzla, pohyb tvora – aby byly slyšet i z notebooku. Souvislá smyčka (oheň, potok)
nepumpuje: její hlasitost se podle polohy kamery mění jen pomalu a v omezeném rozsahu a přes střih neskočí.
Došlap a ťuknutí hole téže postavy ve stejném snímku se o zlomek snímku rozestoupí (jinak se slijí do jedné
rány) a tvor má jedno hrdlo: nový hlas (řev) nechá předchozí (vrčení) rychle doznít.
Než se události převedou na zvuky, projde je choreografie (action.py): co je v záznamu animace vidět, dostane vlastní
zvuk, a drobnosti mimo obraz ustoupí. Hudba uhne pod tlapou nebo nohou tvora (FOOT_DUCK_*), pod výbojem ustoupí ruchy
(BLAST_*). Hotový mix pak přejímá action.coverage() (má každý viditelný děj svůj zvuk?) a foley_under_music().
Kulisy a smyčky se skládají pro každý film zvlášť (seed = id scény), stejně jako výběr variant.
Celek prochází horní propustí 30 Hz. Nakonec se změří hlasitost a stopa se zkontroluje (viz check()).
"""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import action, boss_score, dsp, events as ev_mod, film_score, library, reverb, voices
from .dsp import SR

ROOT = Path(__file__).resolve().parents[3]
GAME = Path(os.environ.get("CINE_GAME", ROOT / "game"))
MUSIC_DIRS = (GAME / "assets" / "music", GAME / "assets" / "audio")

TARGET_LUFS = -18.0
CEILING_DBTP = -2.5            # strop omezovače: AAC a Vorbis špičku zvednou o 0,5–1,5 dB a hotový film smí mít nejvýš −1 dBTP
LIMIT_LOOK = 0.002             # s: předstih a dojezd omezovače – stáhne jen samotnou špičku, ne celý úder
LIMIT_RELEASE = 0.05
MUSIC_LUFS = -27.0             # hudba před ztlumením a před výslednou normalizací
AMB_GAIN = -20.0               # kulisa (normovaná na −20 LUFS) → ~−40 LUFS: podklad, pod kterým jsou slyšet detaily
FLOOR_GAIN = -24.0             # náhradní kulisa místa, když scéna žádnou nezadá
REF_DIST = 3.0                 # do této vzdálenosti od kamery plná hlasitost
CUT_XFADE = 0.15               # přechod hlasitosti a strany krátkého zvuku přes střih
LOOP_XFADE = 0.5               # totéž u souvislých smyček (oheň nesmí přes střih přeskočit ze strany na stranu)
LOOP_PAN = 0.5                 # souvislé smyčky jsou ve stereu jen napůl do strany
OFFSCREEN_DB = 7.0             # o kolik je tišší zdroj mimo obraz (důležité události o polovinu)
OFFSCREEN_FOLEY_DB = 3.0       # ruchy postavy mimo obraz (nohy pod okrajem záběru): o málo tišší, ale celé
OFFSCREEN_LOOP_DB = 4.0        # souvislá smyčka mimo obraz (oheň za zády kamery) ustoupí jen mírně – jinak pumpuje
OFFSCREEN_SPAN = 12.0          # stupňů za okrajem obrazu, na kterých útlum naběhne
LOOP_DIST_SLOPE = 0.4          # smyčky slábnou se vzdáleností pomaleji než jednotlivé zvuky (0,6)…
LOOP_FLOOR_DB = -10.0          # …a nejvýš o tolik
LOOP_SMOOTH = 3.0              # s: okno, kterým se uvnitř záběru vyhladí změna hlasitosti a strany smyčky (≈ τ 1,5 s)
LOOP_CUT_JUMP = 1.8            # dB: o víc smyčka na střihu neskočí; zbytek rozdílu dožene plynule (LOOP_EASE)
LOOP_EASE = 2.0                # s: časová konstanta, se kterou se smyčka po střihu dotáhne na úroveň podle polohy
LOOP_SHOT_RANGE = 9.0          # dB: kontrola – o víc se smyčka uvnitř jednoho záběru změnit nesmí (měřeno na zvuku)
LOOP_CUT_MAX = 6.0             # dB: kontrola – o víc smyčka na střihu skočit nesmí (měřeno na zvuku)
LOOP_RIDE = 0.8                # jak velkou část vlastního pomalého kolísání smyčky mix vyrovná (0 = nic)
LOOP_RIDE_MAX = 6.0            # dB: nejvíc, o kolik smyčku při vyrovnávání zesílí nebo zeslabí
BED_DUCK_DB = 2.5              # o kolik podklad (kulisa + smyčky) uhne pod drobnými i důležitými ději
BED_DUCK_BAND = (100.0, 4000.0)
ROAR_OVER_MUSIC = 7.0          # LU: o kolik je řev bosse hlasitější než hudba
ROAR_DUCK = 7.0                # dB: o kolik pod řevem ustoupí hudba
TAIL = 0.8                     # závěrečná doznívačka celé stopy
AUDIBLE_BANDS = ((150, 600), (600, 2500), (2500, 12000))   # pásma pro kontrolu slyšitelnosti (Hz)
DUCK_DEPTH = 4.0               # dB: ztlumení hudby pod náběhem důležité události
DUCK_WINDOW = 0.3              # s: jak dlouhý úsek po nástupu zvuku ztlumení řídí
DUCK_BAND = (100.0, 4000.0)    # hudba uhýbá jen v tomhle pásmu (basy a třpyt hrají dál)
FOOT_DUCK_DB = 3.0             # dB: hudba uhne ve FOOT_DUCK_BAND pod došlapem tvora, který je v obraze (tlapa, noha)
FOOT_DUCK_BAND = (250.0, 1100.0)
FOOT_DUCK_TIME = (0.025, 0.15)  # s: náběh a návrat
BLAST_FOLEY_DB = 4.0           # dB: o tolik navíc ustoupí ruchy pod výbojem nebo dopadem kouzla…
BLAST_STAFF_DB = 6.0           # …a ťuknutí hole ještě víc, ať se výboj nečte jako rána holí
BLAST_TIME = 0.22              # s
FOLEY_OVER_MUSIC_DB = -3.0     # kontrola: ruch v obraze smí být nad 200 Hz nejvýš o tolik pod hudbou (100 ms kolem vrcholu)
MUSIC_LOW_SHELF = -5.0         # dB pod 80 Hz u hudby ve filmu (soubor hry se nemění; jinak mix duní)
STEP_MIN_GAP = (0.31, 0.2)     # s: nejkratší rozestup znějících kroků jedné postavy (chůze, běh)
STEP_RATE_MAX = (3.0, 4.6)     # kroků/s: víc scéna hlásit nemá (chůze, běh)
LOW_SHARE_MAX = 0.15           # podíl energie stopy pod 80 Hz
IMPORTANT_DB = 3.0             # o kolik musí důležitá událost vystoupit nad okolí (i na malých reproduktorech)
LAPTOP_BAND = (180.0, 14000.0)                  # co zahraje notebook: horní propust 180 Hz (4. řád), dolní 14 kHz
FINE_BANDS = tuple(200.0 * 2 ** (k / 3) for k in range(16))          # třetinooktávy 200 Hz – 6,3 kHz
FINE_DB = {"important": 6.0, "plain": 5.0, "soft": 4.0}              # o kolik musí událost vystoupit v nejlepším pásmu
FINE_SOFT = ("cloth", "gear", "paper", "gasp")                       # jemné ruchy
STEP_BODY_BANDS = (200.0, 1300.0)               # krok musí být slyšet i tělem, ne jen cvaknutím ve výškách
STEP_BODY_DB = 3.0
WEAK = 0.45                    # událost hlášená slabší než takhle (šoupnutí nohou na místě) je jemný ruch
VOICE_KINDS = ("roar", "growl", "hiss", "snarl")
VOICE_FADE = 0.15              # za jak dlouho dozní předchozí hlas tvora, když začne nový
STAGGER = 0.03                 # o kolik se posune ťuknutí hole (výstroj), když padne do stejného snímku jako došlap
STAGGER_KINDS = ("staff_tap", "gear")
FOLEY_UNDER_LU = 4.0           # o kolik LU musejí být ruchy (krátkodobě) pod celkem; META["sound"]["foley_under_lu"]


@dataclass
class Instance:
    event: int
    kind: str
    sound: str
    t: float                   # čas události
    start: int                 # první vzorek ve stopě
    data: np.ndarray           # stereo, už s polohou a hlasitostí
    layer: str
    important: bool
    main: bool
    quiet: bool
    sync: float
    sync_kind: str             # peak | rise | onset | loop
    dist: float | None = None
    audit: dict = field(default_factory=dict)      # posudek zvuku z knihovny (čistý tón, podzvuk, useknutí)
    actor: str = ""
    curve: tuple | None = None                     # jen smyčky: (časy snímků, hlasitost v dB podle polohy kamery)
    weak: bool = False                             # film ho hlásí slabě (síla pod WEAK): stačí mu práh jemných ruchů
    head: str = ""                                 # která hlava vícehlavého tvora mluví
    seen: bool = True                              # zdroj je v okamžiku události v obraze


@dataclass
class Result:
    audio: np.ndarray
    report: dict
    instances: list = field(default_factory=list)


# =================================================================================================
# Popis zvuku scény
# =================================================================================================
def config(meta: dict, warnings: list) -> dict:
    """Klíč META["sound"]; staré META["audio"] a META["music"] převede (s varováním)."""
    cfg = dict(meta.get("sound") or {})
    legacy = {k: meta[k] for k in ("audio", "music") if meta.get(k)}
    if legacy:
        warnings.append("META['audio'] a META['music'] jsou zastaralé – popiš zvuk klíčem META['sound'] a události "
                        "st.emit(); staré zvuky se míchají jen jako pevné začátky souborů bez polohy.")
        if "audio" in legacy:
            cfg.setdefault("legacy", [(float(t), name, float(g)) for t, name, g in legacy["audio"]])
        name, gain = (legacy["music"] if isinstance(legacy["music"], (list, tuple)) else (legacy["music"], 0.6)) \
            if "music" in legacy else ("", 0.0)
        if Path(name).stem.startswith("amb_") and "ambience" not in cfg:     # herní kulisa, ne hudba
            cfg["ambience"] = [(0.0, 1e9, "game:" + name, min(1.0, gain / 0.25))]
        elif name and "music" not in cfg:
            cfg["music"] = [{"file": name, "at": 0.0, "from": 0.0, "gain": 20 * math.log10(max(gain, 1e-3) / 0.5),
                             "fade_in": 0.6, "fade_out": 1.5, "snap": False}]
        cfg.setdefault("reverb", "none")
    if isinstance(cfg.get("music"), dict):
        cfg["music"] = [cfg["music"]]
    reverb_cfg = cfg.get("reverb", "open")
    segments = [(0.0, 1e9, reverb_cfg)] if isinstance(reverb_cfg, str) else [tuple(s) for s in reverb_cfg]
    for _, _, name in segments:
        if name not in reverb.PRESETS:
            raise ValueError(f"Neznámý dozvuk '{name}' (známé: {', '.join(reverb.PRESETS)}).")
    cfg["reverb_segments"] = segments
    return cfg


def preset_at(cfg: dict, t: float) -> str:
    for a, b, name in cfg["reverb_segments"]:
        if a <= t < b:
            return name
    return cfg["reverb_segments"][-1][2]


# =================================================================================================
# Kamera a prostor
# =================================================================================================
class Camera:
    """Kamera snímek po snímku z trace.json."""

    def __init__(self, trace: dict | None, duration: float, aspect: float = 16 / 9) -> None:
        self.ok = bool(trace and trace.get("frames"))
        self.fps = trace.get("fps", 24) if trace else 24
        if not self.ok:
            return
        fr = trace["frames"]
        self.times = np.array([f["t"] for f in fr])
        self.cam = np.array([f["cam"] for f in fr], dtype=float)
        self.fwd = np.array([f["forward"] for f in fr], dtype=float)
        self.right = np.array([f["right"] for f in fr], dtype=float)
        self.fov = np.array([f.get("fov", 40.0) for f in fr], dtype=float)
        self.up = np.cross(self.right, self.fwd)
        self.aspect = float(aspect)
        self.cuts = [f["t"] for f in fr[1:] if f.get("cut")]

    def frames(self, t0: float, t1: float) -> np.ndarray:
        a = max(0, int(math.floor(t0 * self.fps)) - 1)
        b = min(len(self.times), int(math.ceil(t1 * self.fps)) + 2)
        return np.arange(a, max(a + 1, b)).clip(0, len(self.times) - 1)

    def outside(self, pos, idx: np.ndarray) -> np.ndarray:
        """O kolik stupňů je místo za okrajem obrazu (0 = je vidět). Počítá se vodorovně i svisle: kroky postavy,
        kterou kamera bere od pasu nahoru, jsou pod obrazem."""
        d = np.asarray(pos, dtype=float)[None, :] - self.cam[idx]
        x, y, z = ((d * axis[idx]).sum(axis=1) for axis in (self.right, self.up, self.fwd))
        half_h = self.fov[idx] / 2
        half_v = np.degrees(np.arctan(np.tan(np.radians(half_h)) / self.aspect))
        az, el = np.degrees(np.arctan2(x, z)), np.degrees(np.arctan2(y, np.hypot(x, z)))
        return np.maximum(0.0, np.maximum(np.abs(az) - half_h, np.abs(el) - half_v))

    def place_db(self, pos, idx: np.ndarray, offscreen_db: float = OFFSCREEN_DB, width: float = 1.0,
                 slope: float = 0.6, floor: float = -20.0) -> tuple:
        """Pro snímky idx: (hlasitost v dB, strana −1…1, vzdálenost). Zdroj mimo obraz je tišší (o offscreen_db)
        a blíž středu: mix se řídí pozorností diváka, ne jen geometrií."""
        d = np.asarray(pos, dtype=float)[None, :] - self.cam[idx]
        dist = np.linalg.norm(d, axis=1)
        x = (d * self.right[idx]).sum(axis=1)
        z = (d * self.fwd[idx]).sum(axis=1)
        az = np.degrees(np.arctan2(x, z))
        half = self.fov[idx] / 2
        off = np.clip(self.outside(pos, idx) / OFFSCREEN_SPAN, 0, 1)
        pan = np.clip(az / (half * 1.6), -1, 1) * 0.9 * width * (1 - 0.4 * off)
        g_db = 20 * np.log10(REF_DIST / np.maximum(dist, REF_DIST)) * slope   # filmová perspektiva: mírnější než 1/r
        g_db = np.maximum(g_db, floor)
        g_db -= offscreen_db * off + np.where(np.abs(az) > 100, 2.0, 0.0) * (offscreen_db / OFFSCREEN_DB)
        return g_db, pan, dist

    def place(self, pos, idx: np.ndarray, offscreen_db: float = OFFSCREEN_DB, width: float = 1.0) -> tuple:
        """Pro snímky idx: (zisk L, zisk R, vzdálenost)."""
        g_db, pan, dist = self.place_db(pos, idx, offscreen_db, width)
        gl, gr = stereo_gains(g_db, pan)
        return gl, gr, dist

    def steady(self, idx: np.ndarray, g_db: np.ndarray, pan: np.ndarray) -> tuple:
        """Souvislá smyčka nesmí pumpovat: uvnitř záběru se její hlasitost i strana mění jen pomalu (klouzavý průměr
        LOOP_SMOOTH) a na střihu hlasitost skočí nejvýš o LOOP_CUT_JUMP – zbytek rozdílu dožene plynule."""
        t = self.times[idx]
        g_db, pan = np.array(g_db, dtype=float), np.array(pan, dtype=float)
        edges = [0] + [int(np.searchsorted(t, c)) for c in self.cuts if t[0] < c <= t[-1]] + [len(t)]
        k = max(1, int(round(LOOP_SMOOTH * self.fps)) | 1)
        carry = None                                    # hlasitost na konci předchozího záběru (po úpravách)
        for a, b in zip(edges[:-1], edges[1:]):
            if b <= a:
                continue
            for curve in (g_db, pan):
                padded = np.concatenate([np.full(k // 2, curve[a]), curve[a:b], np.full(k // 2, curve[b - 1])])
                curve[a:b] = np.convolve(padded, np.ones(k) / k, mode="valid")
            if carry is not None:
                jump = g_db[a] - carry
                extra = jump - float(np.clip(jump, -LOOP_CUT_JUMP, LOOP_CUT_JUMP))
                g_db[a:b] -= extra * np.exp(-(t[a:b] - t[a]) / LOOP_EASE)
            carry = g_db[b - 1]
        return g_db, pan


def stereo_gains(g_db, pan) -> tuple:
    """Hlasitost (dB) a strana (−1…1) → zisky levého a pravého kanálu (stálý výkon)."""
    g = 10 ** (np.asarray(g_db) / 20)
    a = (np.asarray(pan) + 1) * math.pi / 4
    return g * np.cos(a) * math.sqrt(2), g * np.sin(a) * math.sqrt(2)


def spatialize(cam: Camera, pos, mono: np.ndarray, start: int, offscreen_db: float = OFFSCREEN_DB,
               loop: bool = False) -> tuple[np.ndarray, float, tuple | None]:
    """Mono zvuk od vzorku start → stereo s hlasitostí a stranou podle kamery (plynule i přes střih).
    Souvislé smyčky (loop) jsou ve stereu užší, mění se pomalu a v menším rozsahu (viz Camera.steady) a přes
    střih přecházejí půl sekundy. Vrací (stereo, vzdálenost, u smyček průběh hlasitosti pro kontrolu)."""
    n = len(mono)
    t0, t1 = start / SR, (start + n) / SR
    idx = cam.frames(t0, t1)
    curve = None
    if loop:
        g_db, pan, dist = cam.place_db(pos, idx, offscreen_db, LOOP_PAN, LOOP_DIST_SLOPE, LOOP_FLOOR_DB)
        g_db, pan = cam.steady(idx, g_db, pan)
        gl, gr = stereo_gains(g_db, pan)
        curve = (cam.times[idx].copy(), g_db.copy())
    else:
        gl, gr, dist = cam.place(pos, idx, offscreen_db, 1.0)
    xfade = LOOP_XFADE if loop else CUT_XFADE
    ft = cam.times[idx]
    st = (start + np.arange(n)) / SR
    if len(idx) == 1:
        cl, cr = np.full(n, gl[0]), np.full(n, gr[0])
    else:
        # hodnota snímku platí od jeho času do dalšího (schod), plynulost dodá přechod níž a krátké vyhlazení
        k = np.clip(np.searchsorted(ft, st, side="right") - 1, 0, len(ft) - 1)
        cl, cr = gl[k], gr[k]
        for c in cam.cuts:
            if t0 + 0.03 < c < t1:
                i = int(round((c - t0) * SR))
                j = min(n, i + int(xfade * SR))
                if i <= 0 or j <= i:
                    continue
                w = np.linspace(0, 1, j - i)
                for chan in (cl, cr):
                    old = chan[i - 1]
                    chan[i:j] = old + (chan[i:j] - old) * w
        cl, cr = dsp.smooth(cl, 0.3 if loop else 0.012), dsp.smooth(cr, 0.3 if loop else 0.012)
    sync_dist = float(np.median(dist))
    return np.stack([mono * cl, mono * cr], axis=1), sync_dist, curve


def air(mono: np.ndarray, dist: float | None) -> np.ndarray:
    """Pohlcování výšek vzduchem podle vzdálenosti."""
    if dist is None:
        return mono
    fc = 20000.0 / (1 + dist / 12.0) ** 0.8
    return dsp.lowpass(mono, fc, 1) if fc < 14000 else mono


# =================================================================================================
# Hudba
# =================================================================================================
_DECODED: dict = {}


def music_file(name: str) -> Path:
    if ".." in name or "/" in name or "\\" in name:          # jen jméno souboru, žádné podsložky
        raise ValueError(f"Hudba '{name}': jen jméno souboru z game/assets/music nebo game/assets/audio/music_*.wav.")
    for folder in MUSIC_DIRS:
        path = folder / name
        if path.exists() and (folder.name == "music" or name.startswith("music_")):
            return path
    raise FileNotFoundError(f"Hudba {name} ve hře není (hledá se v game/assets/music a game/assets/audio/music_*.wav).")


def onsets(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Nástupy (doby) v hudbě: spektrální tok, vrcholy → časy (s) a síla."""
    mono = x.mean(axis=1) if x.ndim == 2 else x
    hop, size = 512, 2048
    win = np.hanning(size)
    count = max(1, (len(mono) - size) // hop)
    frames = np.lib.stride_tricks.sliding_window_view(mono, size)[::hop][:count] * win
    mag = np.log1p(np.abs(np.fft.rfft(frames, axis=1)) * 10)
    flux = np.maximum(np.diff(mag, axis=0), 0).sum(axis=1)
    flux = np.concatenate([[0], flux])
    local = np.convolve(flux, np.ones(9) / 9, mode="same")
    peaks = [i for i in range(1, len(flux) - 1) if flux[i] >= flux[i - 1] and flux[i] > flux[i + 1] and flux[i] > local[i] * 1.3]
    times = np.array([(i * hop + size / 2) / SR for i in peaks])
    return times, flux[peaks] if peaks else np.array([])


def music_track(entry: dict, duration: float, n: int, warnings: list) -> tuple[np.ndarray, dict]:
    """Střih jedné skladby do stopy filmu: odkud, kdy nastoupí, konec na dobu s doznívačkou."""
    path = music_file(entry["file"])
    if path not in _DECODED:
        _DECODED[path] = library.decode(path, 2)
    src = _DECODED[path]
    at = float(entry.get("at", 0.0))
    begin = float(entry.get("from", 0.0))
    fade_in = float(entry.get("fade_in", 1.0))
    fade_out = float(entry.get("fade_out", 2.0))
    end = float(entry["to"]) if entry.get("to") is not None else duration - fade_out - 0.3
    file_end = begin + (end - at)
    info = {"file": entry["file"], "at": at, "from": begin, "end_planned": round(end, 3)}
    if entry.get("snap", True):
        times, power = onsets(src[int(max(0, begin) * SR):int((file_end + 1.0) * SR)])
        times = times + begin
        near = [(p * (1.0 - 0.6 * abs(tt - file_end)), tt) for tt, p in zip(times, power) if -0.8 <= tt - file_end <= 0.3]
        if near:
            file_end = max(near)[1]
            end = at + (file_end - begin)
        else:
            warnings.append(f"Hudba {entry['file']}: kolem konce není výrazná doba, končí bez přichycení.")
    info["end"] = round(end, 3)
    ring = fade_out
    seg_len = int((file_end - begin + ring) * SR)
    a = int(begin * SR)
    seg = src[a:a + seg_len]
    if len(seg) < seg_len:                  # krátká skladba: smyčka
        seg = library.tile(src, seg_len, a % len(src))
    seg = seg.copy()
    t = np.arange(len(seg)) / SR
    gain = np.ones(len(seg))
    if fade_in > 0:
        gain *= np.clip(t / fade_in, 0, 1) ** 2
    after = t - (file_end - begin)
    decay = np.where(after > 0, np.exp(-5.0 * np.maximum(after, 0) / max(ring, 0.1)), 1.0)
    gain *= decay * np.clip((ring - np.maximum(after, 0)) / 0.08, 0, 1)
    played = seg[: int((file_end - begin) * SR)]
    level = dsp.loudness(played)["integrated"] if len(played) > SR else -20.0
    # ve filmu hudba pod 80 Hz ustoupí (jinak s ní mix duní a na malých reproduktorech je to ztracená energie);
    # soubor hry se nemění. Skladba s těžkými basy dostane šelf silnější, nejvýš −10 dB.
    shelf_db = float(entry.get("low_shelf", MUSIC_LOW_SHELF))
    low = dsp.band_share(played if len(played) > SR else seg, 0.1, 80)
    if "low_shelf" not in entry and low > 0.25:
        shelf_db = max(-10.0, shelf_db - 10 * math.log10(low / 0.25))
    seg = dsp.shape(seg, lambda f: dsp.shelf(f, 80.0, shelf_db, high=False) * dsp._hp(f, dsp.SUB_CUT, 4))
    played = seg[: int((file_end - begin) * SR)]
    level = dsp.loudness(played)["integrated"] if len(played) > SR else -20.0
    seg = seg * gain[:, None] * dsp.undb(MUSIC_LUFS - level + float(entry.get("gain", 0.0)))
    info["low_shelf_db"] = round(shelf_db, 1)
    # doznívačka: poslední doba se pošle do dlouhého dozvuku, ať hudba dozní místo useknutí
    tail_from = max(0, int((file_end - begin - 0.25) * SR))
    send = np.zeros_like(seg)
    send[tail_from:] = seg[tail_from:]
    seg = seg + reverb.apply(np.concatenate([send, np.zeros((int(2.5 * SR), 2))]), "hall")[:len(seg)] * 2.5
    out = np.zeros((n, 2))
    dsp.place(out, seg, int(at * SR))
    info["level_in_file"] = round(level, 1)
    return out, info


# =================================================================================================
# Hlavní míchání
# =================================================================================================
def _attack_release(x: np.ndarray, attack: float, release: float, block: int = 240) -> np.ndarray:
    """Vyhlazení řídicí křivky: rychle nahoru, pomalu dolů (hodnoty ≥ 0)."""
    m = len(x) // block + 1
    blocks = np.array([x[i * block:(i + 1) * block].max() if i * block < len(x) else 0.0 for i in range(m)])
    a, r = 1 - math.exp(-block / (attack * SR)), 1 - math.exp(-block / (release * SR))
    out, level = np.empty(m), 0.0
    for i, v in enumerate(blocks):
        level += (v - level) * (a if v > level else r)
        out[i] = level
    return np.interp(np.arange(len(x)), np.arange(m) * block + block / 2, out)


def thin_steps(events: list, warnings: list) -> list:
    """Kroky jedné postavy nesmějí znít jako kulomet: co přijde dřív než za 0,31 s (běh 0,2 s) po předchozím
    znějícím kroku, se vynechá. Správně má hustotu kroků opravit scéna – kontrola ji hlásí jako vadu."""
    last: dict = {}
    kept, dropped = [], {}
    for ev in events:
        if ev.get("kind") != "step":
            kept.append(ev)
            continue
        who = ev.get("actor", "")
        gap = STEP_MIN_GAP[1 if ev.get("run") else 0]
        if who in last and ev["t"] - last[who] < gap:
            dropped[who] = dropped.get(who, 0) + 1
            continue
        last[who] = ev["t"]
        kept.append(ev)
    for who, count in dropped.items():
        warnings.append(f"Kroky postavy '{who or '?'}' jsou hlášené příliš hustě – {count} jich mix vynechal.")
    return kept


def stagger(events: list) -> list:
    """Dva ruchy téže postavy hlášené ve stejném snímku (došlap a ťuknutí hole) nezazní na stejný vzorek: slily by
    se do jedné rány a jeden by druhý zakryl. Drobnější ruch se proto posune o STAGGER – méně než jeden snímek,
    v obraze to není poznat a ucho rozliší dva doteky se zemí."""
    steps: dict = {}
    for ev in events:
        if ev.get("kind") == "step":
            steps.setdefault(ev.get("actor", ""), []).append(ev["t"])
    out = []
    for ev in events:
        if ev.get("kind") in STAGGER_KINDS and any(abs(ev["t"] - t) < 0.5 * STAGGER for t in steps.get(ev.get("actor", ""), [])):
            ev = dict(ev, t=ev["t"] + STAGGER)
        out.append(ev)
    return sorted(out, key=lambda e: e["t"])


def one_voice(instances: list) -> None:
    """Tvor má jedno hrdlo (vícehlavý jedno na hlavu): když začne nový hlas (řev po vrčení), předchozí hlas téhož tvora během VOICE_FADE
    dozní – dva hlasy přes sebe by zněly jako dva tvorové a nový nástup by zanikl."""
    last: dict = {}
    for inst in sorted(instances, key=lambda i: i.t):
        if inst.kind not in VOICE_KINDS:
            continue
        key = (inst.actor or inst.sound.split("_", 1)[-1], inst.head)
        prev = last.get(key)
        if prev is not None:
            end = int(inst.t * SR) - prev.start
            if 0 < end < len(prev.data):
                k = min(end, int(VOICE_FADE * SR))
                data = prev.data[:end].copy()
                data[-k:] *= (np.cos(np.linspace(0, math.pi / 2, k)) ** 2)[:, None]
                prev.data = data
        last[key] = inst


def step_rates(events: list) -> dict:
    """Nejvyšší hustota hlášených kroků každé postavy (kroků/s v okně 2 s) a to, zda běží."""
    out: dict = {}
    for who in {e.get("actor", "") for e in events if e.get("kind") == "step"}:
        mine = [e for e in events if e.get("kind") == "step" and e.get("actor", "") == who]
        times = np.array(sorted(e["t"] for e in mine))
        best = 0.0
        for i, t in enumerate(times):
            inside = times[(times >= t) & (times < t + 2.0)]
            if len(inside) >= 4:
                best = max(best, (len(inside) - 1) / max(1e-6, inside[-1] - inside[0]))
        out[who or "?"] = {"rate": round(best, 2), "run": all(e.get("run") for e in mine), "count": len(times)}
    return out


def boss_roars(events: list) -> list:
    """Řevy bossů z událostí filmu (roar, howl hlášené bossem): [(čas, boss, délka)]. Boss zařve znovu nejdřív za 4 s – akce řevu
    hlásí víc vrcholů, ale hlas je jeden."""
    found: list = []
    for e in sorted((e for e in events if e.get("kind") in ("roar", "howl") and e.get("actor") in voices.VOICES), key=lambda e: e["t"]):
        if not any(boss == e["actor"] and e["t"] - t < 4.0 for t, boss, _ in found):
            found.append((float(e["t"]), e["actor"], float(e.get("length", 0.0))))
    return found


def score(meta: dict, events: list, duration: float | None = None) -> Result:
    """Zvuk filmu: hudba ze hry a řev bossů. Zadavatel kroky, ruchy, kulisy ani mluvené hlasy ve filmech nechce, význam nesou titulky.
    Film bosse s předpisem v boss_score.FILMS dostane místo toho dramatickou filmovou hudbu a efekty z nahrávek (boss_score.render).

    Jediná skladba hraje od začátku do konce filmu (z META["sound"]["music"] platí file, from, gain a náběhy);
    víc skladeb si drží vlastní časy at a to. Pod řevem (sound/voices.py) hudba ustoupí o ROAR_DUCK dB."""
    if meta.get("id") in boss_score.FILMS:          # film bosse: vlastní hudba a efekty podle předpisu v boss_score.py
        return boss_score.render(meta["id"], float(duration or meta["duration"]), events)
    if meta.get("id") in film_score.FILMS:          # příběh nebo živel s vlastní filmovou skladbou (film_score.py): jen hudba
        return film_score.render(meta["id"], float(duration or meta["duration"]))
    warnings: list = []
    duration = float(duration or meta["duration"])
    n = int(round(duration * SR))
    pieces = [dict(p) for p in config(meta, warnings).get("music", [])]
    warnings = [w for w in warnings if "zastaralé" not in w]
    if len(pieces) == 1:
        pieces[0].pop("to", None)
        pieces[0].update(at=0.0, fade_in=min(1.2, float(pieces[0].get("fade_in", 1.2))))
    music, info, problems = np.zeros((n, 2)), [], []
    for piece in pieces:
        track, about = music_track(piece, duration, n, warnings)
        music += track
        info.append(about)
    if not np.any(music):
        raise ValueError("Film nemá hudbu – doplň META['sound']['music'].")
    quiet = _longest_run(np.abs(music).max(axis=1)[:int((duration - 2.0) * SR)] < dsp.undb(-55.0)) if duration > 3 else 0.0
    if quiet > 0.5:
        problems.append(f"hudba uprostřed filmu na {quiet:.1f} s utichne")
    # řev: zarovná se nástup hlasu (ne vrchol), hlasitost se měří proti hudbě kolem něj
    speech, roars = np.zeros((n, 2)), boss_roars(events)
    level = dsp.loudness(music)["integrated"]
    for t, boss, length in roars:
        voice = voices.roar(boss, length)
        at = int((t - 0.12) * SR)
        dsp.place(speech, voice * dsp.undb(level + ROAR_OVER_MUSIC - dsp.loudness(voice)["integrated"]), at)
    if roars:
        key = np.clip(dsp.envelope(speech, 0.05) / max(1e-9, float(dsp.envelope(speech, 0.05).max())) * 4.0, 0.0, 1.0)
        music = music * dsp.undb(-ROAR_DUCK * dsp.smooth(key, 0.6))[:n, None]
    total = dsp.highpass(music + speech, dsp.SUB_CUT, 4)[:n] * dsp.fades(np.ones(n), 0.02, TAIL)[:, None]
    gain, out = 0.0, total
    for _ in range(4):
        gain += TARGET_LUFS - dsp.loudness(out)["integrated"]
        out = dsp.limit(total * dsp.undb(gain), CEILING_DBTP, LIMIT_LOOK, LIMIT_RELEASE)
    loud = dsp.loudness(out)
    if abs(loud["integrated"] - TARGET_LUFS) > 1.0:
        problems.append(f"hlasitost {loud['integrated']:.1f} LUFS místo {TARGET_LUFS:g}")
    return Result(out, {"lufs": loud["integrated"], "lra": loud["lra"], "music": info, "roars": [{"t": round(t, 2), "boss": b} for t, b, _ in roars],
                        "warnings": warnings, "problems": problems, "ok": not problems, "master_gain_db": round(gain, 2)}, [])


def mix(meta: dict, events: list, trace: dict | None, duration: float | None = None) -> Result:
    warnings: list = []
    duration = float(duration or meta["duration"])
    n = int(round(duration * SR))
    cfg = config(meta, warnings)
    seed = str(meta.get("id", ""))
    size = meta.get("size") or (16, 9)
    cam = Camera(trace, duration, size[0] / max(1, size[1]))
    if events and not cam.ok:
        warnings.append("Chybí trace.json – zvuky jsou bez polohy (uprostřed, bez útlumu vzdáleností).")
    buses = {"foley": np.zeros((n, 2)), "fx": np.zeros((n, 2)), "loop": np.zeros((n, 2))}
    sends: dict[str, np.ndarray] = {}
    instances: list[Instance] = []
    memory: dict = {}
    ordered = sorted(action.choreograph(ev_mod.with_gestures(events, trace), trace, cam, cfg), key=lambda e: e["t"])
    for index, ev in enumerate(stagger(thin_steps(ordered, warnings))):
        cues = ev_mod.resolve(ev, warnings)  # zakázaný hlas musí shodit i sestavení s chybným časem
        if not 0 <= ev["t"] <= duration:
            warnings.append(f"Událost {ev['kind']} v {ev['t']} s je mimo film – vynechána.")
            continue
        for cue in cues:
            inst = _render_cue(cue, ev, index, cam, cfg, duration, n, memory, seed)
            if inst is None:
                continue
            instances.append(inst)
    one_voice(instances)
    duck = _duck_curve(cfg, instances, n)
    bed = dsp.undb(_bed_duck(instances, n))             # podklad uhne i drobným dějům (jen ve středním pásmu)
    # pod náběhem důležité události ustoupí i ruchy; souvislé smyčky (oheň, potok) jen málo – ty už uhýbají
    # s podkladem (viz _bed_duck) a dvojí ztlumení by s nimi pumpovalo
    blast = _blast_curve(instances, n)
    gains = {"foley": dsp.undb(duck["auto"] * 1.25 - BLAST_FOLEY_DB * blast), "fx": None, "loop": dsp.undb(duck["auto"] * 0.3)}
    for inst in instances:
        if inst.layer == "foley" and blast[min(n - 1, max(0, int(inst.t * SR)))] > 0.5:
            inst.quiet = True                               # ustupuje schválně, kontrola slyšitelnosti ho nechce zpátky
        data = inst.data
        if gains[inst.layer] is not None and not inst.important and inst.kind != "gasp":
            a, b = max(0, inst.start), min(n, inst.start + len(data))
            if b <= a:
                continue
            data = data.copy()
            data[a - inst.start:b - inst.start] *= gains[inst.layer][a:b, None]
            if inst.kind == "staff_tap":
                data[a - inst.start:b - inst.start] *= dsp.undb((BLAST_FOLEY_DB - BLAST_STAFF_DB) * blast[a:b])[:, None]
            inst.data = data
        if inst.layer == "loop":
            # Měření na střihu musí vidět i útlum středů pod akcemi.
            a, b = max(0, inst.start), min(n, inst.start + len(data))
            if b > a:
                segment = data[a - inst.start:b - inst.start]
                segment += dsp.bandpass(segment, *BED_DUCK_BAND, 2) * (bed[a:b] - 1.0)[:, None]
        dsp.place(buses[inst.layer], data, inst.start)
        preset = preset_at(cfg, inst.t)
        wet = 0.7 if inst.dist is None else 0.5 + 0.9 * min(1.0, inst.dist / 14.0)
        sends.setdefault(preset, np.zeros((n, 2)))
        dsp.place(sends[preset], data * wet, inst.start)
    for t, name, gain in cfg.get("legacy", []):
        _legacy_cue(buses["fx"], t, name, gain, warnings)
    wet_bus = np.zeros((n, 2))
    for preset, send in sends.items():
        wet_bus += reverb.apply(send, preset)
    amb_bus = _ambience(cfg, duration, n, warnings, seed)
    music_bus, music_info = np.zeros((n, 2)), []
    for entry in cfg.get("music", []):
        track, info = music_track(entry, duration, n, warnings)
        music_bus += track
        music_info.append(info)
    if np.any(music_bus):                   # hudba uhne jen ve středním pásmu; basy a třpyt hrají dál
        mid = dsp.bandpass(music_bus, DUCK_BAND[0], DUCK_BAND[1], 2)
        music_bus = (music_bus - mid) + mid * dsp.undb(duck["total"])[:, None]
        feet = dsp.bandpass(music_bus, *FOOT_DUCK_BAND, 2)
        music_bus += feet * (dsp.undb(-FOOT_DUCK_DB * _foot_curve(instances, n)) - 1.0)[:, None]
    amb_bus *= dsp.undb(duck["total"] * 0.35)[:, None]
    if np.any(amb_bus):
        amb_bus += dsp.bandpass(amb_bus, *BED_DUCK_BAND, 2) * (bed - 1.0)[:, None]
    layers = {"amb": amb_bus, "foley": buses["foley"], "loop": buses["loop"], "fx": buses["fx"], "reverb": wet_bus,
              "music": music_bus}
    total = dsp.highpass(sum(layers.values()), dsp.SUB_CUT, 4)        # pod 30 Hz nic
    edge = dsp.fades(np.ones(n), 0.02, float(cfg.get("tail", TAIL)))
    total = total * edge[:, None]
    gain = 0.0
    for _ in range(3):                     # normalizace a omezovač (omezovač hlasitost mírně ubere)
        now = dsp.loudness(total * dsp.undb(gain))["integrated"]
        gain += TARGET_LUFS - now
        out = dsp.limit(total * dsp.undb(gain), CEILING_DBTP, LIMIT_LOOK, LIMIT_RELEASE)
        final = dsp.loudness(out)["integrated"]
        if abs(final - TARGET_LUFS) < 0.2:
            break
        gain += TARGET_LUFS - final
        out = dsp.limit(total * dsp.undb(gain), CEILING_DBTP, LIMIT_LOOK, LIMIT_RELEASE)
        if abs(dsp.loudness(out)["integrated"] - TARGET_LUFS) < 0.2:
            break
    master = dsp.undb(gain)
    report = check(out, instances, layers, edge, master, cfg, duration, total * master, ordered, duck,
                   cam.cuts if cam.ok else [])
    acts, missing = action.coverage(ev_mod.with_gestures(events, trace), trace, cam, instances)
    drowned = foley_under_music(instances, layers["music"], n)
    report.update(acts=acts, foley_vs_music=drowned[0], problems=report["problems"] + missing + drowned[1])
    report["ok"] = not report["problems"]
    report.update(music=music_info, duck_max_db=round(float(-duck["total"].min()), 1) if n else 0.0,
                  warnings=warnings + report.get("warnings", []), master_gain_db=round(gain, 2),
                  reverb=[list(s) for s in cfg["reverb_segments"]], seed=seed)
    return Result(out, report, instances)


def _render_cue(cue, ev, index, cam, cfg, duration, n, memory, seed: str = "") -> Instance | None:
    spec = library.SPECS.get(cue.sound)
    variants = spec.variants if spec else 1
    params = {k: v for k, v in cue.params.items() if k != "until"}
    pitch, gjit = ev_mod.jitter(cue, ev, seed)
    pos = ev.get("pos")
    located = pos is not None and cam.ok
    looping = bool(spec and spec.loop) or (cue.sound.startswith("game:amb_"))
    if looping:
        until = cue.params.get("until", -1.0)
        length = cue.length if cue.length else ((until if until > 0 else duration) - ev["t"])
        length = max(0.2, min(length, duration - ev["t"] + 1.0))
        if spec:        # smyčka vyrobená pro tenhle film a tohle místo: nic se neopakuje, filmy se liší
            sound = library.texture(cue.sound, length, f"{seed}/{round(float(ev['t']), 2)}/{pos}")
            data = ride(sound.data[:int(length * SR)])
        else:
            sound = library.get(cue.sound)
            data = library.tile(sound.data, int(length * SR), int(ev_mod._hash(seed, "loop", cue.sound, ev["t"]) * len(sound.data)))
        data = dsp.fades(data, cue.fade, cue.fade)
        sync = 0.0
    else:
        variant = cue.variant if cue.variant is not None else ev_mod.variant_for(cue, ev, variants, memory, seed)
        sound = library.get(cue.sound, variant, **params)
        data = dsp.repitch(sound.data, pitch)
        sync = sound.sync * len(data) / max(1, len(sound.data))
    gain = sound.gain + cue.gain + gjit
    mono = data if data.ndim == 1 else data.mean(axis=1)
    if abs(cue.bright) > 0.3 and not looping:      # síla události mění i barvu: slabá je temnější, silná jasnější
        mono = dsp.shape(mono, lambda f: dsp.shelf(f, 1500.0, cue.bright))
    if located:
        dist = float(np.linalg.norm(np.asarray(pos) - cam.cam[min(len(cam.cam) - 1, int(round(ev["t"] * cam.fps)))]))
        mono = air(mono, dist)
    # vzduch ubere výšky; u zvuků s více podobnými vrcholy (úder + dunění) se pak vrchol může přesunout,
    # proto se bod synchronizace přepočítá z toho, co bude skutečně slyšet
    if sound.sync_kind == "peak":
        sync = dsp.peak_time(mono)
    elif sound.sync_kind == "rise":
        sync = dsp.rise_time(mono)
    start = int(round((ev["t"] - sync) * SR))
    curve = None
    seen = not located or float(cam.outside(pos, np.array([min(len(cam.times) - 1, max(0, int(round(ev["t"] * cam.fps))))]))[0]) <= 1.0
    if located:
        # mimo obraz: ruchy postavy (nohy pod okrajem záběru) jen o málo tišší a celé, důležité události o polovinu
        off_db = OFFSCREEN_LOOP_DB if looping else OFFSCREEN_FOLEY_DB if cue.layer == "foley" else \
            OFFSCREEN_DB * (0.5 if cue.important else 1.0)
        stereo, dist, curve = spatialize(cam, pos, mono, start, off_db, looping)
        if sound.sync_kind in ("peak", "rise"):    # pohyb kamery mění hlasitost i během zvuku: ještě jednou
            heard = (dsp.peak_time if sound.sync_kind == "peak" else dsp.rise_time)(stereo)
            if abs(heard - sync) > 0.005:
                sync = heard
                start = int(round((ev["t"] - sync) * SR))
                stereo, dist, curve = spatialize(cam, pos, mono, start, off_db, looping)
    else:
        dist = None
        stereo = np.stack([mono, mono], axis=1)
    if preset_at(cfg, ev["t"]) == "memory":       # vzpomínka: zvuk jako z dálky času (užší pásmo)
        stereo = dsp.bandpass(stereo, 250, 5000, 1)
    stereo = stereo * dsp.undb(gain)
    return Instance(index, ev["kind"], cue.sound, float(ev["t"]), start, stereo, cue.layer, cue.important, cue.main,
                    bool(ev.get("quiet", False)), sync, sound.sync_kind, dist, sound.audit, ev.get("actor", ""), curve,
                    float(ev.get("strength", 1.0)) < WEAK, str(ev.get("head", "")), seen)


def _legacy_cue(bus: np.ndarray, t: float, name: str, gain: float, warnings: list) -> None:
    path = library.GAME_AUDIO / name
    if name.startswith("../music/"):
        path = MUSIC_DIRS[0] / name.split("/", 2)[-1]
    if not path.exists():
        raise FileNotFoundError(f"Zvuk {name} ve hře není.")
    if Path(name).stem.startswith(library.GAME_FORBIDDEN_HINT):
        warnings.append(f"Starý zvuk {name} je znělka z UI nebo herní pípnutí – ve filmu nepatří.")
    data = library.decode(path, 2)
    data = dsp.fades(data, 0.005, min(0.3, len(data) / SR / 3))
    dsp.place(bus, data * gain * dsp.undb(-6), int(t * SR))


def _amb_piece(name: str, seconds: float, seed: str, start: float) -> np.ndarray:
    """Kus kulisy pro tenhle film: syntetická se vyrobí ze seedu filmu, herní se přehraje od místa podle filmu."""
    k = int(seconds * SR)
    if name.startswith("game:"):
        sound = library.get(name)
        return library.tile(sound.data, k, int(ev_mod._hash(seed, "amb", name, start) * len(sound.data)))
    return library.texture(f"amb_{name}", seconds, f"{seed}/{round(start, 2)}").data[:k]


def _ambience(cfg: dict, duration: float, n: int, warnings: list, seed: str = "") -> np.ndarray:
    """Kulisa: úseky (od, do, jméno, síla) s prolínačkami; kde žádná není, hraje tichá kulisa místa."""
    bus = np.zeros((n, 2))
    cover = np.zeros(n)
    segments = cfg.get("ambience", [])
    if not segments:
        warnings.append("Scéna nemá kulisu (META['sound']['ambience']) – hraje jen tichý podklad podle dozvuku.")
    for seg in segments:
        a, b, name = float(seg[0]), float(seg[1]), seg[2]
        strength = float(seg[3]) if len(seg) > 3 else 1.0
        fade = float(seg[4]) if len(seg) > 4 else 1.0
        a, b = max(0.0, a), min(duration, b)
        if b <= a:
            continue
        piece = _amb_piece(name, b - a, seed, a)
        k = len(piece)
        piece = dsp.fades(piece, fade if a > 0 else 0.4, fade if b < duration - 0.01 else 0.0)
        level = dsp.undb(AMB_GAIN + 20 * math.log10(max(strength, 1e-3)))
        dsp.place(bus, piece * level, int(a * SR))
        cover[int(a * SR):int(a * SR) + k] = np.maximum(cover[int(a * SR):int(a * SR) + k], strength)
    # podklad místa tam, kde kulisa chybí (nikdy digitální ticho)
    missing = cover < 0.05
    if missing.any():
        for a_, b_, preset in cfg["reverb_segments"]:
            lo, hi = int(max(0, a_) * SR), int(min(duration, b_) * SR)
            if hi <= lo or not missing[lo:hi].any():
                continue
            piece = _amb_piece(reverb.PRESETS[preset]["bed"], (hi - lo) / SR, seed, lo / SR)
            mask = dsp.smooth(missing[lo:hi].astype(float), 0.5)[:len(piece)]
            bus[lo:lo + len(piece)] += piece * mask[:, None] * dsp.undb(AMB_GAIN + FLOOR_GAIN + 16)
    return bus


def _duck_curve(cfg: dict, instances: list, n: int) -> dict:
    """Ztlumení hudby (dB ≤ 0): krátce pod náběhem důležitých efektů a řevu, plus ručně zadané úseky cfg['duck'].

    Klíčem je jen prvních 0,3 s po nástupu zvuku (ne celé doznění) – jinak by dlouhý řev nebo dunění držely hudbu
    dole celé vteřiny a vrchol scény by byl bez hudby. Návrat je rychlý (0,25 s).
    Vrací {"auto": samočinné, "total": včetně ručních úseků}."""
    depth = float(cfg.get("duck_depth", DUCK_DEPTH))
    key = np.zeros(n)
    for inst in instances:
        if not inst.important:
            continue
        span = int((max(inst.sync, 0.0) + DUCK_WINDOW) * SR)
        piece = inst.data[:span + int(0.08 * SR)]
        env = dsp.envelope(piece, 0.02)
        k = min(len(env), int(0.08 * SR))
        if k > 1:
            env[-k:] *= np.linspace(1, 0, k)
        a, b = max(0, inst.start), min(n, inst.start + len(env))
        if b > a:
            key[a:b] += env[a - inst.start:b - inst.start] ** 2
    key_db = 10 * np.log10(np.maximum(key, 1e-12))
    amount = np.clip((key_db - (-40.0)) / 14.0, 0, 1)
    auto = -depth * _attack_release(amount, 0.02, 0.25)
    total = auto.copy()
    for item in cfg.get("duck", []):
        a, b, d = float(item[0]), float(item[1]), float(item[2])
        t = np.arange(n) / SR
        w = np.clip(np.minimum((t - a) / 0.3, (b - t) / 0.3), 0, 1)
        total = np.minimum(total, -abs(d) * w)
    return {"auto": auto, "total": total}


def _blast_curve(instances: list, n: int) -> np.ndarray:
    """0..1: kde právě vybuchl výboj nebo dopad kouzla (náběh 10 ms před ním, BLAST_TIME drží, pak návrat 150 ms)."""
    out, t = np.zeros(n), np.arange(n) / SR
    for inst in instances:
        if inst.sound.startswith(("release_", "impact_", "parry")) and inst.important:
            out = np.maximum(out, np.interp(t, [inst.t - 0.02, inst.t - 0.005, inst.t + BLAST_TIME, inst.t + BLAST_TIME + 0.15], [0, 1, 1, 0]))
    return out


def _foot_curve(instances: list, n: int) -> np.ndarray:
    """0..1: kde v obraze dosedá tlapa nebo noha tvora – hudba tam uhne ve FOOT_DUCK_BAND."""
    key = np.zeros(n)
    for inst in instances:
        if inst.sound.startswith(("paw_", "leg")) and inst.seen and not inst.quiet:
            key[max(0, int((inst.t - 0.03) * SR)):max(0, int((inst.t + 0.06) * SR))] = 1.0
    return _attack_release(key, *FOOT_DUCK_TIME) if key.any() else key


def foley_under_music(instances: list, music: np.ndarray, n: int) -> tuple[list, list]:
    """Neutopí se ruch v hudbě? Každý ruch, který je v obraze (krok, tlapa, noha, hůl, tělo), se porovná jen s hudbou:
    energie nad 200 Hz (níž notebook nehraje) v okně −25…+75 ms kolem vrcholu ruchu."""
    if not np.any(music):
        return [], []
    heard = dsp.highpass(music, 200, 4)
    rows, weak = [], []
    for inst in instances:
        if inst.kind not in ("step", "leg", "staff_tap", "body") or not inst.seen or inst.quiet or inst.weak:
            continue
        x = dsp.highpass(inst.data, 200, 4)
        top = int(np.argmax(dsp.envelope(x, 0.01)))
        a, b = max(0, top - int(0.025 * SR), -inst.start), min(len(x), top + int(0.075 * SR), n - inst.start)
        if b - a < 480:
            continue
        own, bed = float(np.mean(x[a:b] ** 2)), float(np.mean(heard[inst.start + a:inst.start + b] ** 2))
        rows.append({"t": round(inst.t, 3), "sound": inst.sound, "over_music_db": round(10 * math.log10(max(own, 1e-14) / max(bed, 1e-14)), 1)})
        if rows[-1]["over_music_db"] < FOLEY_OVER_MUSIC_DB:
            weak.append(rows[-1])
    if not weak:
        return rows, []
    worst = min(weak, key=lambda r: r["over_music_db"])
    return rows, [f"ruchy se topí v hudbě: {len(weak)} z {len(rows)} je nad 200 Hz pod hudbou o víc než {-FOLEY_OVER_MUSIC_DB:g} dB "
                  f"(nejhůř {worst['sound']} v {worst['t']:.2f} s: {worst['over_music_db']:+.1f} dB)"]


def _bed_duck(instances: list, n: int) -> np.ndarray:
    """Ztlumení podkladu (dB ≤ 0) pod ději, které mají být slyšet: efekty a ruchy kromě kroků (ty by podklad
    rozhoupaly v rytmu chůze). Řídí ho obálka zvuku – podklad uhne, dokud děj zní, a do 0,4 s se vrátí."""
    key = np.zeros(n)
    for inst in instances:
        if inst.layer == "loop" or inst.sync_kind == "loop" or inst.kind == "step" or inst.quiet:
            continue
        env = dsp.envelope(inst.data[:int(3.0 * SR)], 0.02)
        a, b = max(0, inst.start), min(n, inst.start + len(env))
        if b > a:
            key[a:b] += env[a - inst.start:b - inst.start] ** 2
    key_db = 10 * np.log10(np.maximum(key, 1e-12))
    return -BED_DUCK_DB * _attack_release(np.clip((key_db + 56.0) / 12.0, 0, 1), 0.03, 0.4)


# =================================================================================================
# Kontrola
# =================================================================================================
def _frame_gain(mix_band: np.ndarray, stem_band: np.ndarray, frame: int) -> float:
    """O kolik dB zvuk zvedne mix v jednom pásmu: průměr tří nejlepších 10ms rámců okna."""
    k = len(mix_band) // frame
    if k < 1:
        return -99.0
    e_mix = (mix_band[:k * frame].reshape(k, frame) ** 2).sum(axis=1)
    e_rest = ((mix_band[:k * frame] - stem_band[:k * frame]).reshape(k, frame) ** 2).sum(axis=1)
    ratio = 10 * np.log10(np.maximum(e_mix, 1e-20) / np.maximum(e_rest, 1e-20))
    return float(np.sort(ratio)[-3:].mean())


def _third(x: np.ndarray, centre: float) -> np.ndarray:
    return dsp.bandpass(x, centre / 2 ** (1 / 6), centre * 2 ** (1 / 6), 3)


def _laptop(x: np.ndarray) -> np.ndarray:
    return dsp.lowpass(dsp.highpass(x, LAPTOP_BAND[0], 4), LAPTOP_BAND[1], 2)


def ride(data: np.ndarray, amount: float = None, window: float = 1.0) -> np.ndarray:
    """Souvislá smyčka drží úroveň: její vlastní pomalé dýchání (oheň se rozhoří a přitlumí o 8–10 dB) se v mixu
    zmenší na necelou polovinu, jako když ji mixér vede rukou. Řídí se střední úrovní (medián desetimilisekundových
    hladin přes `window`), takže jednotlivá lusknutí a prasknutí zůstanou, jak jsou, a nic kolem nich nepumpuje."""
    amount = LOOP_RIDE if amount is None else amount
    hop = SR // 100
    k = len(data) // hop
    if k < 4 * int(window * 100) or amount <= 0:
        return data
    power = (data[:k * hop] ** 2).reshape(k, hop, -1).mean(axis=(1, 2))
    w = int(window * 100) | 1
    level = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(power, w // 2, mode="reflect"), w), axis=1)
    level_db = 10 * np.log10(np.maximum(level, 1e-14))
    ref = float(np.median(level_db))
    g_db = np.clip(-(level_db - ref) * amount, -LOOP_RIDE_MAX, LOOP_RIDE_MAX)
    g_db = np.convolve(np.pad(g_db, 30, mode="edge"), np.ones(61) / 61, mode="valid")       # 0,6 s: žádné trhání
    gain = dsp.undb(np.interp(np.arange(len(data)), (np.arange(k) + 0.5) * hop, g_db))
    return data * (gain if data.ndim == 1 else gain[:, None])


def loop_report(instances: list, cuts: list) -> tuple[list, list]:
    """Souvislé smyčky, jak opravdu znějí v mixu (včetně vlastního dýchání a ztlumení pod efekty): největší skok
    hlasitosti na střihu (0,3 s před střihem proti 0,6–0,9 s po něm) a největší rozpětí okamžité hlasitosti
    (okno 0,4 s) uvnitř jednoho záběru. K tomu totéž jen z průběhu podle kamery (camera_*)."""
    rows, problems = [], []
    for inst in instances:
        if inst.sync_kind != "loop":
            continue
        t0, t1 = inst.start / SR, (inst.start + len(inst.data)) / SR
        t, g = inst.curve if inst.curve is not None else (np.array([t0, t1]), np.zeros(2))
        heard = dsp._k_weight(inst.data)

        def level(a: float, b: float) -> float:
            seg = heard[max(0, int((a - t0) * SR)):max(0, int((b - t0) * SR))]
            return 10 * math.log10(max(1e-14, float((seg ** 2).sum(axis=1).mean()))) if len(seg) else -140.0
        steady = (t0 + 1.0, t1 - 1.0)                       # náběh a doznění smyčky se nepočítají
        inside = [c for c in cuts if steady[0] + 0.3 < c < steady[1] - 0.9]
        jumps = [level(c + 0.6, c + 0.9) - level(c - 0.3, c) for c in inside]
        edges = [steady[0]] + [c for c in cuts if steady[0] < c < steady[1]] + [steady[1]]
        spans = []
        for a, b in zip(edges[:-1], edges[1:]):
            marks = np.arange(a + 0.1, b - 0.5, 0.25)
            if len(marks) >= 2:
                values = [level(m, m + 0.4) for m in marks]
                spans.append(max(values) - min(values))
        cam_jumps = [float(np.interp(c + LOOP_XFADE + 0.1, t, g) - np.interp(c - 0.05, t, g)) for c in cuts if t[0] < c < t[-1]]
        cam_edges = [float(t[0])] + [c for c in cuts if t[0] < c < t[-1]] + [float(t[-1]) + 1e-6]
        cam_spans = [float(np.ptp(g[(t >= a) & (t < b)])) for a, b in zip(cam_edges[:-1], cam_edges[1:]) if np.any((t >= a) & (t < b))]
        row = {"sound": inst.sound, "t": round(inst.t, 2), "cut_jump_db": round(max((abs(j) for j in jumps), default=0.0), 1),
               "shot_range_db": round(max(spans, default=0.0), 1),
               "camera_jump_db": round(max((abs(j) for j in cam_jumps), default=0.0), 1),
               "camera_range_db": round(max(cam_spans, default=0.0), 1)}
        rows.append(row)
        if row["cut_jump_db"] > LOOP_CUT_MAX:
            problems.append(f"smyčka {inst.sound} skáče na střihu o {row['cut_jump_db']:.1f} dB (smí {LOOP_CUT_MAX:g})")
        if row["shot_range_db"] > LOOP_SHOT_RANGE:
            problems.append(f"smyčka {inst.sound} se uvnitř záběru změní o {row['shot_range_db']:.1f} dB "
                            f"(smí {LOOP_SHOT_RANGE:g}) – pumpuje")
    return rows, problems


BALANCE_BANDS = (("sub30", 0.1, 30), ("low", 30, 80), ("bass", 80, 250), ("mid", 250, 2000), ("high", 2000, 6000),
                 ("air", 6000, 24000))


def _longest_run(mask: np.ndarray) -> float:
    """Nejdelší souvislý úsek (s), kde mask platí."""
    edges = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    starts, ends = np.nonzero(edges == 1)[0], np.nonzero(edges == -1)[0]
    return float((ends - starts).max()) / SR if len(starts) else 0.0


def _short_term(x: np.ndarray, window: float = 3.0, step: float = 0.5) -> np.ndarray:
    """Krátkodobá hlasitost (LUFS) po krocích: K-vážený výkon v klouzavém okně."""
    k = dsp._k_weight(x)
    power = np.concatenate([[0.0], np.cumsum((k ** 2).sum(axis=1))])
    w, s = int(window * SR), int(step * SR)
    starts = np.arange(0, max(1, len(x) - w + 1), s)
    return -0.691 + 10 * np.log10(np.maximum((power[np.minimum(starts + w, len(x))] - power[starts]) / w, 1e-20))


def check(out: np.ndarray, instances: list, layers: dict, edge: np.ndarray, master: float, cfg: dict,
          duration: float, pre: np.ndarray | None = None, events: list | None = None, duck: dict | None = None,
          cuts: list | None = None) -> dict:
    """Změří stopu a najde vady. Hlídá to, co uslyší divák i přísný posuzovatel:

    hlasitost a špičku, useknutý konec, digitální ticho, časování a slyšitelnost událostí, čisté tóny a podzvuk
    v použitých zvucích knihovny i podobnost jejich variant, spektrální rovnováhu (basy pod 80 Hz), mono
    kompatibilitu, hustotu kroků, zdvojené a překrývající se události, hierarchii vrstev (ruchy nesmějí být
    nejhlasitější), délku ztlumení hudby a skoky souvislých smyček na střihu i uvnitř záběru.

    Slyšitelnost se měří dvakrát: hrubě (široká pásma, 100 ms) a jemně tak, jak zvuk uslyší divák u notebooku –
    po filtru 180 Hz–14 kHz, v třetinooktávách 200 Hz–6,3 kHz a 10ms rámcích kolem vrcholu zvuku; počítá se
    nejlepší pásmo. Důležitá událost musí vystoupit o 6 dB, běžná o 5, jemný ruch o 4. Krok musí být slyšet
    i tělem (200–1300 Hz), ne jen cvaknutím ve výškách. Posuzuje se i nabíjení kouzla (vedlejší zvuk události)."""
    problems, notes = [], []
    loud = dsp.loudness(out)
    tp = dsp.true_peak(out)
    n = len(out)
    if abs(loud["integrated"] - TARGET_LUFS) > 1.0:
        problems.append(f"hlasitost {loud['integrated']} LUFS mimo cíl {TARGET_LUFS} ±1 LU")
    if tp > -1.0:
        problems.append(f"skutečná špička {tp:.2f} dBTP nad −1 dBTP")
    end_db = dsp.db(dsp.rms(out[-int(0.1 * SR):]))
    if end_db > -50:
        problems.append(f"useknutý konec: posledních 100 ms má {end_db:.1f} dBFS (má být pod −50)")
    win = int(0.02 * SR)
    m = (n - int(0.15 * SR)) // win
    blocks = out[:m * win].reshape(m, win, 2)
    level = 10 * np.log10(np.maximum((blocks ** 2).mean(axis=(1, 2)), 1e-20))
    silences, run = [], 0
    for i, quiet in enumerate(np.append(level < -70, False)):
        if quiet:
            run += 1
        elif run:
            if run * win / SR > 0.3:
                silences.append([round((i - run) * win / SR, 2), round(i * win / SR, 2)])
            run = 0
    for a, b in silences:
        problems.append(f"digitální ticho {a}–{b} s")
    # ---- barva celku ---------------------------------------------------------------------------------
    mono = out.mean(axis=1)
    balance = {name: round(dsp.band_share(mono, lo, hi), 4) for name, lo, hi in BALANCE_BANDS}
    low80 = balance["sub30"] + balance["low"]
    if low80 > LOW_SHARE_MAX:
        problems.append(f"dunivý mix: {low80 * 100:.0f} % energie pod 80 Hz (smí {LOW_SHARE_MAX * 100:.0f} %)")
    if balance["sub30"] > 0.01:
        problems.append(f"podzvuk: {balance['sub30'] * 100:.1f} % energie pod 30 Hz")
    if balance["mid"] < 0.2:
        problems.append(f"propadlé středy: jen {balance['mid'] * 100:.0f} % energie ve 250–2000 Hz")
    if balance["high"] + balance["air"] < 0.02:
        problems.append(f"tupý mix: jen {(balance['high'] + balance['air']) * 100:.1f} % energie nad 2 kHz")
    small = dsp.small_speaker(pre if pre is not None else out)
    small_loss = dsp.loudness(dsp.small_speaker(out))["integrated"] - loud["integrated"]
    if small_loss < -4.0:
        problems.append(f"na malých reproduktorech stopa zeslábne o {-small_loss:.1f} LU (smí 4)")
    mid_p, side_p = dsp.rms(mono), dsp.rms((out[:, 0] - out[:, 1]) / 2)
    mono_db = dsp.db(mid_p / max(1e-12, math.sqrt(mid_p ** 2 + side_p ** 2)))
    worst_band = (0.0, 0)
    for fc in (125, 250, 500, 1000, 2000, 4000, 8000):
        band = dsp.bandpass(out, fc / 1.41, fc * 1.41, 3)
        bm, bs = dsp.rms(band.mean(axis=1)), dsp.rms((band[:, 0] - band[:, 1]) / 2)
        loss = dsp.db(bm / max(1e-12, math.sqrt(bm ** 2 + bs ** 2)))
        if loss < worst_band[0]:
            worst_band = (loss, fc)
    if mono_db < -3.5:
        problems.append(f"v mono stopa ztrácí {-mono_db:.1f} dB (kanály jdou proti sobě)")
    if worst_band[0] < -6.0:
        problems.append(f"v mono se ztrácí pásmo {worst_band[1]} Hz ({-worst_band[0]:.1f} dB)")
    # ---- vrstvy: ruchy obraz podpírají, nepřehlušují -----------------------------------------------------
    scaled = {name: bus * master * edge[:, None] for name, bus in layers.items() if np.any(bus)}
    layer_loud = {name: dsp.loudness(bus)["integrated"] for name, bus in scaled.items()}
    foley_over = None
    if "foley" in scaled:
        st_total, st_foley = _short_term(out), _short_term(scaled["foley"])
        k = int(np.argmax(st_foley - st_total))
        foley_over = round(float((st_foley - st_total)[k]), 1)
        under = float(cfg.get("foley_under_lu", FOLEY_UNDER_LU))       # tichá scéna bez hudby si může říct o méně
        if foley_over > -under and st_foley[k] > -45:
            problems.append(f"ruchy přehlušují: kolem {k * 0.5 + 1.5:.1f} s jsou jen {-foley_over:.1f} LU pod celkem "
                            f"(mají být aspoň {under:g} LU – jsou podporou obrazu, ne hlavní vrstvou)")
    # ---- hudba: ztlumení jen krátce -------------------------------------------------------------------
    duck_run = _longest_run(duck["auto"] < -3.0) if duck is not None else 0.0
    if duck_run > 1.5:
        problems.append(f"hudba je ztlumená {duck_run:.1f} s v kuse (smí 1,5 s – jen pod náběhem události)")
    # ---- kroky a překryvy ------------------------------------------------------------------------------
    rates = step_rates(events or [])
    for who, info in rates.items():
        limit = STEP_RATE_MAX[1 if info["run"] else 0]
        if info["rate"] > limit:
            problems.append(f"kroky postavy '{who}': {info['rate']:.1f} kroku/s (chůze má asi 1,8, nejvýš {limit:g}) – "
                            f"scéna hlásí kroky příliš hustě")
    mains = sorted((i for i in instances if i.main and i.sync_kind != "loop"), key=lambda i: i.t)
    for a, b in zip(mains, mains[1:]):
        gap = b.t - a.t
        if gap < 0.04 and a.kind == b.kind and a.kind != "leg" and a.sound == b.sound and a.actor == b.actor and a.event != b.event:
            problems.append(f"zdvojená událost {a.kind} ({a.sound}) v {a.t:.2f} a {b.t:.2f} s")
        elif gap < 0.12 and a.important and b.important and a.event != b.event and (a.actor != b.actor or not a.actor):
            notes.append(f"Důležité události {a.kind} ({a.t:.2f} s) a {b.kind} ({b.t:.2f} s) se překrývají – slyšet bude "
                         f"hlavně silnější z nich.")
    # ---- zvuky knihovny: čistý tón, podzvuk, useknutí ------------------------------------------------------
    seen = set()
    for inst in instances:
        for line in inst.audit.get("problems", []):
            if (inst.sound, line) not in seen:
                seen.add((inst.sound, line))
                problems.append(f"zvuk knihovny {inst.sound}: {line}")
    for name in sorted({i.sound for i in instances if i.sound in library.SPECS}):
        problems += [f"zvuk knihovny {name}: {line}" for line in library.kind_review(name)[1]]
    # ---- souvislé smyčky: skok na střihu, pumpování uvnitř záběru -------------------------------------------
    loops, loop_problems = loop_report(instances, cuts or [])
    problems += loop_problems
    # ---- události: časování a slyšitelnost ---------------------------------------------------------------
    threshold = float(cfg.get("audible_db", 1.0))
    soft = {"cloth": 0.5, "staff_tap": 0.7, "gear": 0.5, "paper": 0.5}     # jemné ruchy stačí slyšet o trochu méně
    # slyšitelnost se měří před omezovačem: ten krátké špičky stáhne, takže by odečtená stopa
    # neseděla na mix a ostré zvuky (lusknutí) by vycházely „pod okolím“
    pre = out if pre is None else pre
    # maskování probíhá v kritických pásmech: zvuk je slyšet, když vystoupí aspoň v jednom pásmu
    # (lusknutí ohně se ve výškách neztratí ani mezi kroky, které mají sílu ve středech)
    bands = [dsp.bandpass(pre, lo, hi, 2) for lo, hi in AUDIBLE_BANDS]
    laptop = _laptop(pre.mean(axis=1))
    fine_mix = [_third(laptop, c) for c in FINE_BANDS]
    frame = int(0.01 * SR)
    rows, step_body = [], {}
    for inst in instances:
        if inst.sync_kind == "loop" or not (inst.main or inst.sound.startswith("charge_")):
            continue
        stem = np.zeros((n, 2))
        dsp.place(stem, inst.data * master, inst.start)
        stem *= edge[:, None]
        env = dsp.envelope(stem, 0.012)            # stejné vyhlazení jako peak_time() v knihovně
        lo, hi = max(0, inst.start), min(n, inst.start + len(inst.data))
        if hi <= lo or env[lo:hi].max() <= 0:
            if not inst.quiet:
                problems.append(f"{inst.kind} ({inst.sound}) v {inst.t:.2f} s nemá ve stopě slyšitelnou část")
            continue
        # jemná slyšitelnost na notebooku: nejlepší třetinooktáva, 10ms rámce, okno −20…+80 ms kolem vrcholu zvuku
        top = lo + int(np.argmax(env[lo:hi]))
        w0, w1 = max(0, top - int(0.02 * SR)), min(n, top + int(0.08 * SR))
        p0 = max(0, w0 - 4800)
        piece_l = _laptop(stem[p0:w1 + 4800].mean(axis=1))
        fine, fine_hz, body_db = -99.0, 0.0, -99.0
        for centre, band in zip(FINE_BANDS, fine_mix):
            v = _frame_gain(band[w0:w1], _third(piece_l, centre)[w0 - p0:][:w1 - w0], frame)
            if v > fine:
                fine, fine_hz = v, centre
            if STEP_BODY_BANDS[0] <= centre <= STEP_BODY_BANDS[1]:
                body_db = max(body_db, v)
        foreground = inst.important or inst.kind in ("creature_move", "gasp", "chain") or inst.sound.startswith("charge_")
        need_fine = FINE_DB["important"] if foreground else FINE_DB["soft" if inst.kind in FINE_SOFT or inst.weak else "plain"]
        if not inst.main:                           # vedlejší zvuk události (nabíjení kouzla): jen slyšitelnost
            rows.append({"t": round(inst.t, 3), "kind": inst.kind, "sound": inst.sound, "fine_db": round(fine, 1),
                         "fine_hz": round(fine_hz), "dist": None if inst.dist is None else round(inst.dist, 1)})
            if not inst.quiet and fine < need_fine:
                problems.append(f"{inst.kind} ({inst.sound}) v {inst.t:.2f} s na notebooku zaniká: v nejlepší třetinooktávě "
                                f"({fine_hz:.0f} Hz) vystoupí jen o {fine:.1f} dB (má {need_fine:g})")
                rows[-1]["masked"] = True
            continue
        t_ev = int(inst.t * SR)
        if inst.sync_kind == "loop":
            peak, offset_ms = t_ev, 0.0
        else:
            if inst.sync_kind == "peak":    # bod synchronizace = vrchol obálky celého zvuku
                peak = lo + int(np.argmax(env[lo:hi]))
            elif inst.sync_kind == "rise":  # dlouhý zvuk: kdy poprvé dosáhne poloviny síly
                peak = lo + int(np.argmax(env[lo:hi] >= env[lo:hi].max() * dsp.RISE_LEVEL))
            else:                           # jiný zadaný bod: vrchol poblíž
                a, b = max(lo, t_ev - int(0.06 * SR)), min(hi, t_ev + int(0.06 * SR))
                peak = a + int(np.argmax(env[a:b])) if b > a else t_ev
            offset_ms = (peak - t_ev) / SR * 1000
        a, b = max(0, peak - int(0.025 * SR)), min(n, peak + int(0.075 * SR))
        pad_a = max(0, a - 2400)
        piece = stem[pad_a:b + 2400]
        gain_db = -99.0
        for (lo_f, hi_f), band in zip(AUDIBLE_BANDS, bands):
            s_b = dsp.bandpass(piece, lo_f, hi_f, 2)[a - pad_a:][:b - a]
            e_mix = float((band[a:b] ** 2).sum())
            e_rest = float(((band[a:b] - s_b) ** 2).sum())
            gain_db = max(gain_db, 10 * math.log10(max(e_mix, 1e-20) / max(e_rest, 1e-20)))
        row = {"t": round(inst.t, 3), "kind": inst.kind, "sound": inst.sound, "offset_ms": round(offset_ms, 1),
               "above_db": round(gain_db, 2), "fine_db": round(fine, 1), "fine_hz": round(fine_hz),
               "dist": None if inst.dist is None else round(inst.dist, 1),
               "level_db": round(dsp.db(float(env[lo:hi].max())), 1)}
        if inst.kind == "step":
            row["body_db"] = round(body_db, 1)
            if not inst.quiet:
                step_body.setdefault(inst.actor or "?", []).append(body_db)
        if inst.important and inst.kind != "loop":
            # malé reproduktory (notebook, telefon): celé pásmo po horní propusti 150 Hz, okno kolem nástupu
            s_small = dsp.small_speaker(piece)[a - pad_a:][:b - a]
            e_mix = float((small[a:b] ** 2).sum())
            e_rest = float(((small[a:b] - s_small) ** 2).sum())
            row["small_db"] = round(10 * math.log10(max(e_mix, 1e-20) / max(e_rest, 1e-20)), 2)
        if inst.kind != "loop":
            if abs(offset_ms) > 42:
                problems.append(f"{inst.kind} v {inst.t:.2f} s: vrchol zvuku {offset_ms:+.0f} ms od události")
            need = max(threshold, IMPORTANT_DB) if inst.important else soft.get(inst.kind, min(threshold, 0.7) if inst.weak else threshold)
            if not inst.quiet:
                if gain_db < need:
                    problems.append(f"{inst.kind} ({inst.sound}) v {inst.t:.2f} s zaniká: přidá jen {gain_db:.2f} dB nad okolí"
                                    f" (má {need:g})")
                    row["masked"] = True
                elif inst.important and row["small_db"] < IMPORTANT_DB:
                    problems.append(f"{inst.kind} ({inst.sound}) v {inst.t:.2f} s zaniká na malých reproduktorech: po horní "
                                    f"propusti 150 Hz přidá jen {row['small_db']:.2f} dB (má {IMPORTANT_DB:g})")
                    row["masked"] = True
                elif fine < need_fine:
                    problems.append(f"{inst.kind} ({inst.sound}) v {inst.t:.2f} s na notebooku zaniká: v nejlepší třetinooktávě "
                                    f"({fine_hz:.0f} Hz) vystoupí jen o {fine:.1f} dB (má {need_fine:g})")
                    row["masked"] = True
        rows.append(row)
    for who, values in step_body.items():           # kroky musejí mít tělo – aspoň dva ze tří
        thin = sum(1 for v in values if v < STEP_BODY_DB)
        if thin * 3 > len(values):
            problems.append(f"kroky postavy '{who}' nemají tělo: {thin} z {len(values)} vystoupí ve 200–1300 Hz o méně než "
                            f"{STEP_BODY_DB:g} dB – je slyšet jen cvaknutí")
    limiter_db = round(max(0.0, dsp.db(float(np.abs(pre).max())) - CEILING_DBTP), 1)
    if limiter_db > 6.0:
        notes.append(f"Omezovač stahuje špičky až o {limiter_db} dB – některý zvuk je v mixu příliš ostrý nebo hlasitý.")
    return {"lufs": loud["integrated"], "lra": loud["lra"], "short_max": loud["short_max"], "true_peak": round(tp, 2),
            "end_db": round(end_db, 1), "limiter_db": limiter_db,
            "silences": silences, "layers": layer_loud, "events": rows, "loops": loops, "balance": balance,
            "low80": round(low80, 4), "small_speaker_lu": round(small_loss, 2), "mono_db": round(mono_db, 2),
            "mono_worst_band": [round(worst_band[0], 2), worst_band[1]], "foley_over_lu": foley_over,
            "duck_longest_s": round(duck_run, 2), "steps": rates, "warnings": notes,
            "problems": problems, "ok": not problems}

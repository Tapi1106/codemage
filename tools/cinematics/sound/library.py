"""Knihovna filmových zvuků: jména, kategorie, varianty, bod synchronizace, výchozí hlasitost a mezipaměť.

Každý zvuk se syntetizuje deterministicky (seed = jméno + varianta) a uloží do build/cinematics/sound/lib
(necommituje se). Klíč mezipaměti obsahuje otisk zdrojáků syntézy, takže se po úpravě sám přegeneruje.

Úroveň: krátké zvuky se normují podle slyšené hlasitosti (K-váha a horní propust 100 Hz, nejhlasitějších
50 ms = −12 dBFS), takže basový zvuk nevyjde „hlasitě v číslech a potichu v uších“. Smyčky a kulisy na
−20 LUFS po horní propusti 150 Hz. Náběhy se neořezávají: když by špička vyšla příliš vysoko, ztiší se celý
zvuk (lusknutí zůstane lusknutím). Každý zvuk projde horní propustí 30 Hz a dostane posudek (audit) – čistý
tón, podzvuk, useknutý konec (i surový konec generátoru před úpravou), slyšitelnost na malých reproduktorech,
ostrost těžkých zvuků; míchání pak posudky použitých zvuků kontroluje. Míchání k úrovni přičte výchozí
hlasitost druhu (`gain`), sílu události a vzdálenost.

Nad jednotlivými zvuky stojí posudek celé knihovny (review): varianty jednoho druhu se musejí lišit průběhem
nebo barvou (ne jen výškou), druhy téže rodiny (kouzla podle živlu, dopady podle materiálu, těžké údery, hlasy
a pohyby tvorů) nesmějí znít zaměnitelně a „složené“ zvuky (dupnutí, dopady, bouchnutí) nesmějí být jediný
šumový záblesk. Vady z obou posudků shazují `build.py --sound-lib`.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import ambience, creatures, dsp, magic, synth
from .dsp import SR

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CACHE = Path(os.environ.get("CINE_WORK", ROOT / "build" / "cinematics")) / "sound" / "lib"
GAME_AUDIO = Path(os.environ.get("CINE_GAME", ROOT / "game")) / "assets" / "audio"

ONE_SHOT_REF = -12.0       # dBFS, K-vážená RMS nejhlasitějších 50 ms
LOOP_REF = -20.0           # LUFS (po horní propusti 150 Hz)
SNAP_TO_PEAK = 0.08        # zadaný bod synchronizace blíž vrcholu než tohle → bere se vrchol
CREST_DB = 12.0            # špička krátkého zvuku smí být o tolik nad úrovní (tedy nejvýš 0 dBFS); ostřejší zvuk
                           # (lusknutí, ťuknutí) se ztiší celý, takže jeho náběh nemusí ořezávat omezovač mixu
LOOP_CREST_DB = 20.0       # smyčky: jen pojistka proti ojedinělé špičce
TONE_MAX = 13.0            # dB: nejvyšší dovolené vyčnívání čistého tónu u zvuků, které tónové být nemají
SUB_MAX = 0.01             # podíl energie pod 30 Hz
TAIL_MAX = -45.0           # dB vůči vrcholu: úroveň těsně před koncem (jinak je zvuk useknutý)
SMALL_SPEAKER_MIN = -6.0   # dB: o kolik smí těžký zvuk zeslábnout po horní propusti 150 Hz
RAW_TAIL_MAX = -40.0       # dB vůči vrcholu: tak hlasitě smí generátor znít ve svých posledních 20 ms (finish() je pojistka)
VARIANT_SHAPE_MAX = 0.9    # varianty druhu: korelace průběhů smí být nejvýš tolik…
VARIANT_COLOR_MIN = 3.0    # …ledaže se liší barvou aspoň o tolik dB (třetinooktávová pásma)
FAMILY_COLOR_MIN = 4.0     # dB: druhy téže rodiny se musejí lišit barvou…
FAMILY_SHAPE_MAX = 0.8     # …nebo průběhem (korelace obálek nejvýš tolik)
BURST_MAX = 0.78           # složený zvuk: nejvyšší podíl „stálé spektrum × obálka“ (šum s obálkou má 0,785)
BURST_PLAIN_MAX = 0.84     # ostatní zvuky delší než BURST_FROM; zvon a kov znějí stálým spektrem z podstaty (tónové stropy)
BURST_FROM = 0.35          # s: kratší zvuk (ťuknutí, krok) je jeden děj a stavbu mít nemusí

#: Herní zvuky, které filmy smějí použít (filmové rány, dunění, tep, kulisy). UI znělky, pípací hlasy a herní
#: kroky jsou zakázané – ve filmu zní herně.
GAME_ALLOWED = {"sfx_cine_impact", "sfx_cine_rumble", "sfx_cine_whoosh", "sfx_heartbeat", "sfx_bell", "sfx_page_open",
                "sfx_page_close", "sfx_roar_beast", "sfx_roar_stone", "sfx_roar_shadow", "sfx_roar_knight",
                "amb_abyss", "amb_forest", "amb_swamp", "amb_mountains", "amb_forge", "amb_village", "amb_city"}
GAME_FORBIDDEN_HINT = ("sfx_level_up", "sfx_quest", "sfx_click", "sfx_ui_", "sfx_voice_", "step_", "sfx_item",
                       "sfx_skill_learn", "sfx_hack", "sfx_coin", "sfx_error", "sfx_tests")


@dataclass
class Spec:
    name: str
    category: str              # foley | fx | creature | amb
    make: object               # funkce (r, **params) -> pole nebo (pole, sync)
    params: dict = field(default_factory=dict)
    variants: int = 4
    gain: float = 0.0          # výchozí hlasitost v mixu (dB k normované úrovni)
    loop: bool = False
    stereo: bool = False
    about: str = ""
    tonal: float = TONE_MAX            # nejvyšší dovolený čistý tón (dB)
    heavy: bool = False        # těžký zvuk: musí zůstat slyšet i po horní propusti 150 Hz
    compound: bool = False     # složený děj (rána + drť + úlomky…): nesmí být jeden šumový záblesk (BURST_MAX)
    sharp: float = 0.0         # nejmenší podíl energie ve 2–8 kHz (prásk tvrdého materiálu); 0 = nehlídá se
    lowcut: float = 0.0        # Hz: horní propust hotového zvuku (dlouhé hluboké tělo by na reproduktorech jen bralo rezervu)


@dataclass
class Sound:
    name: str
    data: np.ndarray           # mono (n,) nebo stereo (n, 2), 48 kHz
    sync: float                # bod synchronizace v sekundách od začátku
    category: str
    gain: float
    loop: bool = False
    sync_kind: str = "peak"    # peak = vrchol obálky, rise = dosažení poloviny síly, onset = jiný zadaný bod
    audit: dict = field(default_factory=dict)


SPECS: dict[str, Spec] = {}


def _add(name, category, make, params=None, variants=4, gain=0.0, loop=False, stereo=False, about="",
         tonal=TONE_MAX, heavy=False, compound=False, sharp=0.0, lowcut=0.0):
    if tonal is None:  # i záměrně znělé zvuky mají strop
        tonal = 22.0
        if name == "bell":
            tonal = 62.0
        elif name == "hit_metal":
            tonal = 46.0
        elif name in ("mech_portcullis", "mech_crystal_hum", "water_drip", "water_drop"):
            tonal = 34.0
        elif name.endswith("_light") or name == "dishes":
            tonal = 28.0
    SPECS[name] = Spec(name, category, make, params or {}, variants, gain, loop, stereo, about, tonal, heavy, compound, sharp, lowcut)


# ---- foley --------------------------------------------------------------------------------------------------
for _s in synth.SURFACES:
    _add(f"step_{_s}", "foley", synth.step, {"surface": _s}, 8, -13 + {"grass": 2, "stone": 1}.get(_s, 0), about=f"krok, povrch {_s}",
         tonal=None if _s in ("water", "mud") else TONE_MAX)
    _add(f"step_{_s}_heavy", "foley", synth.step, {"surface": _s, "heavy": True}, 8, -11 + {"grass": 2, "stone": 1}.get(_s, 0),
         about=f"těžký krok (dospělý ve zbroji), {_s}", tonal=None if _s in ("water", "mud") else TONE_MAX)
    _add(f"stomp_{_s}", "fx", synth.stomp, {"surface": _s}, 6, -3, about=f"dupnutí obra/bosse, {_s}", heavy=True,
         tonal=None if _s in ("water", "mud") else TONE_MAX, compound=True, sharp=0.12 if _s in ("stone", "gravel", "wood") else 0.0)
    _add(f"staff_tap_{_s}", "foley", synth.staff_tap, {"surface": _s}, 4, -9 if _s in ("stone", "wood", "gravel") else -7.5, about=f"ťuknutí holí, {_s}",
         tonal=None if _s in ("water", "mud") else TONE_MAX)
    _add(f"paw_{_s}", "foley", synth.paw, {"surface": _s}, 8, -10, about=f"došlap velké tlapy, {_s}",
         tonal=None if _s in ("water", "mud") else TONE_MAX)
_add("cloth", "foley", synth.cloth, {}, 8, -16, about="šustnutí hábitu")
_add("cloth_heavy", "foley", synth.cloth, {"heavy": True, "length": 0.7}, 6, -14, about="těžká látka, plášť")
_add("startle", "foley", synth.startle, {}, 6, -9, about="trhnutí oděvu při leknutí", compound=True)
for _a in ("sit", "kneel", "catch", "fall", "land", "rise"):
    _add(f"body_{_a}", "foley", synth.body, {"action": _a}, 4, -13, about=f"tělo: {_a}", heavy=_a != "rise")
for _a in synth.GEAR:
    _add(f"gear_{_a}", "foley", synth.gear, {"kind": _a}, 6, -18, about=f"výstroj: {_a}",
         tonal=None if _a in ("armor", "chain", "trinkets", "leather") else TONE_MAX)
for _a in synth.PAPER:
    _add(f"paper_{_a}", "foley", synth.paper, {"action": _a}, 5, -18, about=f"papír: {_a}")
# ---- zvuky, které si volají filmové akce samy (viz action.py) --------------------------------------------------
_add("chain_swing", "fx", synth.chain_work, {"action": "swing"}, 4, -8, about="řetěz se rozvine do švihu")
_add("chain_hit", "fx", synth.chain_work, {"action": "hit"}, 4, -6, about="řetěz zasáhne", tonal=22.0)
_add("chain_touch", "fx", synth.chain_work, {"action": "touch"}, 5, -13, about="ruka pohne řetězem", tonal=22.0)
_add("leg", "foley", synth.leg, {}, 8, -10, about="hmyzí noha dosedne")
_add("parry", "fx", synth.parry, {}, 4, -7, about="kouzlo nebo zbraň zasáhne dřevěnou hůl")
for _m in synth.CRASH:
    _add(f"crash_{_m}", "fx", synth.crash, {"material": _m}, 4, -4, about=f"velké tělo dopadne na zem ({_m})", heavy=True,
         tonal=22.0 if _m == "armor" else TONE_MAX)
# ---- dřevo, kámen, dveře, mechanismy, voda, oheň ----------------------------------------------------------
for _a in ("creak", "knock", "break"):
    _add(f"wood_{_a}", "fx", synth.wood, {"action": _a}, 4, -10, about=f"dřevo: {_a}", tonal=None if _a == "creak" else TONE_MAX)
for _a in ("scrape", "crack", "slide"):
    _add(f"stone_{_a}", "fx", synth.stone, {"action": _a}, 4, -8, about=f"kámen: {_a}", heavy=_a != "scrape",
         compound=_a == "crack", sharp=0.12 if _a == "crack" else 0.0)
for _a in ("open", "close", "slam"):
    _add(f"door_{_a}", "fx", synth.door, {"action": _a}, 3 if _a != "slam" else 4, -10, about=f"dveře: {_a}", tonal=None,
         heavy=_a == "slam", compound=_a == "slam", sharp=0.08 if _a == "slam" else 0.0)
    _add(f"gate_{_a}", "fx", synth.door, {"action": _a, "size": "gate"}, 3 if _a != "slam" else 4, -6, about=f"brána: {_a}",
         tonal=None, heavy=_a == "slam", compound=_a == "slam", sharp=0.08 if _a == "slam" else 0.0, lowcut=69 if _a == "slam" else 0)
for _a in synth.MECHANISMS:
    _add(f"mech_{_a}", "fx", synth.mechanism, {"action": _a}, 3, -9, about=f"mechanismus: {_a}",
         tonal=None if _a in ("lever", "chain", "gears", "portcullis", "crystal_hum", "crystal_break") else TONE_MAX,
         heavy=_a in ("portcullis", "stone_door"), compound=_a in ("portcullis", "stone_door", "lever"))
for _a, _z in (("splash", "small"), ("splash", "big"), ("drop", "small"), ("drip", "small"), ("wade", "small")):
    _nm = f"water_{_a}" + (f"_{_z}" if _a == "splash" else "")
    _add(_nm, "fx", synth.water, {"action": _a, "size": _z}, 6 if _a != "wade" else 3,
         {"splash": -8 if _z == "small" else -4, "drop": -14, "drip": -16, "wade": -12}[_a], about=f"voda: {_a} {_z}",
         tonal=None)                   # bubliny a kapky tónové jsou (Minnaert), ale každá jinde
_add("fire_pop", "fx", synth.fire, {"action": "pop"}, 8, -4, about="lusknutí v ohni")
_add("fire_ignite", "fx", synth.fire, {"action": "ignite"}, 3, -8, about="vzplanutí", lowcut=69)
_add("fire_extinguish", "fx", synth.fire, {"action": "extinguish"}, 3, -10, about="uhašení, zasyčení")
# ---- smyčky (poziční) --------------------------------------------------------------------------------------
for _l, _g in (("campfire", -12), ("torch", -16), ("lantern", -22), ("stream", -16), ("river", -14), ("bubbling", -16),
               ("shore", -14), ("rain", -14)):
    _add(f"loop_{_l}", "fx", getattr(ambience, f"loop_{_l}"), {}, 1, _g, loop=True, about=f"smyčka: {_l}",
         tonal=None if _l in ("stream", "river", "bubbling", "shore", "rain") else TONE_MAX)
for _e in magic.ELEMENTS:
    _add(f"loop_aura_{_e}", "fx", magic.aura, {"element": _e}, 1, -14, loop=True, about=f"trvalý zvuk živlu {_e} (aura, paprsek)",
         tonal=None if _e in ("poison", "light") else (16.0 if _e == "arcane" else TONE_MAX))
# ---- kulisy (stereo) ----------------------------------------------------------------------------------------
AMBIENCES = ambience.AMBIENCES
for _a in AMBIENCES:
    _add(f"amb_{_a}", "amb", ambience.amb, {"name": _a}, 1, -16, loop=True, stereo=True, about=f"kulisa: {_a}", tonal=None)
# ---- svisty, rány, zvony ------------------------------------------------------------------------------------
WHOOSH_LENGTHS = (0.4, 0.8, 1.4)
for _w in WHOOSH_LENGTHS:
    _add(f"whoosh_{_w}", "fx", synth.whoosh, {"length": _w}, 6, -10, about=f"svist {_w} s (vrchol se losuje)")
_add("rumble", "fx", synth.rumble, {"length": 2.5}, 3, -8, about="dunění země", heavy=True, lowcut=69)
for _m in ("stone", "earth", "wood", "metal", "body"):
    _add(f"hit_{_m}", "fx", synth.hit, {"material": _m}, 4, -6, about=f"dopad: {_m}", heavy=_m != "metal",
         tonal=None if _m == "metal" else TONE_MAX, compound=_m in ("stone", "earth", "wood"),
         sharp={"stone": 0.12, "wood": 0.1}.get(_m, 0.0))
_add("bell", "fx", synth.bell, {}, 3, -10, about="zvon", tonal=None)
_add("dishes", "foley", synth.dishes, {}, 6, -13, about="cinknutí misek na stole", tonal=None, compound=True)
for _d, _g in (("near", -5), ("mid", -10), ("far", -15)):
    _add(f"thunder_{_d}", "fx", synth.thunder, {"distance": _d}, 4, _g, about=f"hrom: {_d}", heavy=True)
# ---- magie --------------------------------------------------------------------------------------------------
for _e in magic.ELEMENTS:
    _t = None if _e in ("poison", "light") else (16.0 if _e == "arcane" else TONE_MAX)   # bubliny jedu, sbor světla; arkána smí mírně zvonit
    _add(f"charge_{_e}", "fx", magic.charge, {"element": _e, "length": 1.0}, 3, -12, about=f"nabíjení {_e} (konec = výstřel)", tonal=_t,
         lowcut=69 if _e == "fire" else 0)
    _add(f"release_{_e}", "fx", magic.release, {"element": _e}, 4, -8, about=f"výboj {_e}", tonal=_t,
         compound=_e in ("earth", "ice"), sharp=0.12 if _e in ("earth", "ice") else 0.0)
    _add(f"impact_{_e}", "fx", magic.impact, {"element": _e}, 4, -4, about=f"dopad {_e}", tonal=_t,
         heavy=_e in ("fire", "ice", "lightning", "earth", "shadow", "arcane"),
         compound=_e in ("fire", "ice", "lightning", "earth", "arcane"), sharp={"ice": 0.12, "earth": 0.08}.get(_e, 0.0))
    _add(f"sparkle_{_e}", "fx", magic.sparkle, {"element": _e}, 4, -16, about=f"třpyt {_e}", tonal=_t)
    _add(f"flick_{_e}", "fx", magic.flick, {"element": _e}, 4, -9, about=f"kouzlo {_e} se zrodí na holi", tonal=22.0)
    _add(f"flight_{_e}", "fx", magic.flight, {"element": _e}, 4, -12, about=f"střela {_e} letí", tonal=22.0)
_add("thread", "fx", magic.thread, {}, 4, -20, about="vlákno světla se napne", tonal=28.0)
_add("dissolve", "fx", magic.dissolve, {"length": 1.8}, 4, -8, about="rozpad tvora v prach", compound=True)
# ---- tvorové a bossové ---------------------------------------------------------------------------------------
for _z in creatures.SIZES:
    for _c in creatures.KINDS:
        _add(f"roar_{_z}_{_c}", "creature", creatures.roar, {"size": _z, "creature": _c}, 4, -3, about=f"řev {_z} {_c}", tonal=None)
        _add(f"growl_{_z}_{_c}", "creature", creatures.growl, {"size": _z, "creature": _c}, 3, -2, about=f"vrčení {_z} {_c}", tonal=None)
    _add(f"hiss_{_z}", "creature", creatures.hiss, {"size": _z}, 3, -6, about=f"syčení plaza {_z}")
    _add(f"howl_{_z}", "creature", creatures.howl, {"size": _z}, 3, -6, about=f"vytí {_z}", tonal=None)
for _m in creatures.SNARLS:
    for _c in creatures.KINDS:
        _add(f"snarl_{_m}_{_c}", "creature", creatures.snarl, {"mode": _m, "creature": _c}, 4, {"low": -5, "high": -6, "snap": -4}[_m],
             about=f"krátký hlas v detailu: {_m} {_c}", tonal=None)
for _c in creatures.BITES:
    _add(f"bite_{_c}", "creature", creatures.bite, {"kind": _c}, 4, -6.5, about=f"čelisti sklapnou: {_c}")
_add("buzz", "creature", creatures.buzz, {}, 4, -11, about="třepot blanitých křídel", tonal=22.0)
for _m in creatures.MOVES:
    _add(f"move_{_m}", "creature", creatures.move, {"kind": _m}, 4, -10, about=f"pohyb tvora: {_m}", tonal=None if _m == "breath" else TONE_MAX)
# Hlasy lidských postav ve filmech nejsou (repliky nesou titulky) – jen tvorové a bossové.

#: Rodiny druhů, které nesmějí znít zaměnitelně (posudek knihovny je porovnává každý s každým).
FAMILIES = {
    "kouzla – nabíjení": [f"charge_{_e}" for _e in magic.ELEMENTS],
    "kouzla – výboj": [f"release_{_e}" for _e in magic.ELEMENTS],
    "kouzla – dopad": [f"impact_{_e}" for _e in magic.ELEMENTS],
    "kouzla – třpyt": [f"sparkle_{_e}" for _e in magic.ELEMENTS],
    "dopady podle materiálu": [f"hit_{_m}" for _m in ("stone", "earth", "wood", "metal", "body")],
    "těžké údery": ["stomp_stone", "hit_stone", "hit_earth", "impact_earth", "release_earth", "door_slam", "gate_slam",
                    "mech_portcullis"],
    "tvorové": ["roar_big_beast", "roar_big_reptile", "roar_big_stone", "growl_big_beast", "growl_big_reptile",
                "growl_big_stone", "hiss_big", "move_stone", "stone_scrape", "roar_big_insect", "growl_big_insect", "buzz"],
    "dvě hlavy": ["snarl_low_beast", "snarl_high_beast", "snarl_snap_beast"],
    "akce proti dupnutí": ["stomp_stone", "chain_hit", "parry", "crash_cloth", "crash_chitin", "impact_light", "leg"],
    "kroky podle povrchu": [f"step_{_s}" for _s in ("stone", "gravel", "dirt", "grass", "sand", "leaves", "snow")],
}


# ---- mezipaměť ----------------------------------------------------------------------------------------------
def _fingerprint() -> str:
    h = hashlib.sha1()
    for mod in ("dsp.py", "synth.py", "magic.py", "creatures.py", "ambience.py", "library.py"):
        h.update((HERE / mod).read_bytes())
    return h.hexdigest()[:10]


_FP = None
_MEMO: dict = {}


def _key(name: str, variant: int, params: dict) -> str:
    global _FP
    if _FP is None:
        _FP = _fingerprint()
    extra = hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest()[:8]
    return f"{name}__v{variant}__{extra}__{_FP}"


def heard_level(data: np.ndarray) -> float:
    """Slyšená úroveň krátkého zvuku (dB): K-váha + horní propust 100 Hz, nejhlasitějších 50 ms."""
    k = dsp.highpass(dsp._k_weight(data if data.ndim == 2 else data[:, None]), 100, 2)
    return dsp.db(float(dsp.envelope(k if data.ndim == 2 else k[:, 0], 0.05).max()))


def normalize(data: np.ndarray, loop: bool) -> np.ndarray:
    data = dsp.highpass(data, dsp.SUB_CUT, 4)                    # pod 30 Hz nic: podzvuk jen žere rezervu
    if loop:
        level = dsp.loudness(dsp.highpass(data, 150, 2))["integrated"]
        data = data * dsp.undb(LOOP_REF - level)
        return _tame(data, LOOP_REF + LOOP_CREST_DB)
    data = data * dsp.undb(ONE_SHOT_REF - heard_level(data))
    over = dsp.db(float(np.abs(data).max())) - (ONE_SHOT_REF + CREST_DB)
    return data * dsp.undb(-over) if over > 0 else data          # ostrý zvuk se ztiší celý, náběh zůstane


def _tame(data: np.ndarray, ceiling_db: float) -> np.ndarray:
    """Pojistka u smyček: zkrotí ojedinělou špičku vysoko nad úrovní textury."""
    if dsp.db(float(np.abs(data).max())) <= ceiling_db:
        return data
    stereo = data.ndim == 2
    out = dsp.limit(data if stereo else data[:, None], ceiling_db, lookahead=0.002, release=0.03)
    return out if stereo else out[:, 0]


def finish(data: np.ndarray) -> np.ndarray:
    """Začátek a konec krátkého zvuku: žádné cvaknutí na začátku, ticho na konci se ořízne, konec dojede.

    Když generátor skončí, dokud zvuk ještě zní, nechá se doznít (plynulý pokles o 66 dB během čtvrt sekundy),
    takže žádný zvuk nekončí střihem. Za posledním slyšitelným místem zůstane 60 ms ticha."""
    env = dsp.envelope(data, 0.005)
    top = float(env.max())
    if top <= 0:
        return data
    if float(env[-int(0.01 * SR):].max()) > top * 10 ** (-50 / 20):
        k = min(len(data) // 2, int(0.25 * SR))
        data = data.copy()
        data[-k:] *= 10 ** (-3.3 * np.linspace(0, 1, k))
        env = dsp.envelope(data, 0.005)
    loud = np.nonzero(env > top * 10 ** (-66 / 20))[0]
    end = int(loud[-1]) + int(0.06 * SR)
    data = data[:end] if end <= len(data) else np.concatenate([data, np.zeros(end - len(data))])
    peak = float(np.abs(data).max())
    if abs(float(data[0])) > 0.001 * peak:
        # náběh od nuly: co nejdelší, ale jen do nástupu zvuku (úder začínající hned dostane půl milisekundy)
        onset = int(np.argmax(np.abs(data) > 0.1 * peak))
        data = dsp.fades(data, min(0.008, max(0.0005, 0.8 * onset / SR)), 0.0)
    return dsp.fades(data, 0.0, min(0.03, len(data) / SR / 4))


def audit(data: np.ndarray, spec: Spec | None = None, raw_tail: float | None = None) -> dict:
    """Posudek zvuku: čistý tón, podzvuk, basy, slyšitelnost na malých reproduktorech, začátek a konec,
    surový konec generátoru (raw_tail, dB), ostrost a stavba. U krátkých zvuků si posudek uloží i barvu (pásma)
    a průběh (obálku) – z nich review() počítá podobnost variant a druhů."""
    mono = data if data.ndim == 1 else data.mean(axis=1)
    tone, where = dsp.tone_prominence(mono)
    full = dsp.rms(mono)
    out = {"tone_db": round(tone, 1), "tone_hz": round(where), "sub30": round(dsp.band_share(mono, 0.1, 30), 4),
           "low80": round(dsp.band_share(mono, 0.1, 80), 3),
           "small_db": round(dsp.db(dsp.rms(dsp.highpass(mono, 150, 4)) / max(full, 1e-12)), 1),
           "crest_db": round(dsp.db(float(np.abs(mono).max()) / max(full, 1e-12)), 1)}
    if data.ndim == 2:
        mid, side = dsp.rms(data.mean(axis=1)), dsp.rms((data[:, 0] - data[:, 1]) / 2)
        out["mono_db"] = round(dsp.db(mid / max(1e-12, math.sqrt(mid ** 2 + side ** 2))), 1)
        out["lr_corr"] = round(float(np.corrcoef(data[:, 0], data[:, 1])[0, 1]), 3)
    if spec is None or not spec.loop:
        peak = float(dsp.envelope(mono, 0.05).max())
        out["tail_db"] = round(dsp.db(dsp.rms(mono[-int(0.04 * SR):-int(0.012 * SR)])) - dsp.db(peak), 1)
        out["head_db"] = round(dsp.db(float(np.abs(mono[:48]).max())) - dsp.db(float(np.abs(mono).max())), 1)
        out["sharp"] = round(dsp.band_share(mono, 2000, 8000), 3)
        out["burst"] = round(dsp.one_burst(mono), 3)
        out["bands"] = [round(float(v), 1) for v in dsp.third_octaves(mono)]
        out["shape"] = [round(float(v), 4) for v in dsp.shape_curve(mono)]
        if raw_tail is not None:
            out["raw_tail_db"] = round(raw_tail, 1)
    problems = []
    if spec is not None:
        if out.get("raw_tail_db", -99) > RAW_TAIL_MAX:
            problems.append(f"generátor končí střihem: jeho posledních 20 ms má {out['raw_tail_db']:.0f} dB pod vrcholem "
                            f"(smí {RAW_TAIL_MAX:g}; zvuk má doznít sám, ne až v knihovně)")
        if spec.sharp and out.get("sharp", 1.0) < spec.sharp:
            problems.append(f"tupý úder: ve 2–8 kHz jen {out['sharp'] * 100:.0f} % energie (má aspoň {spec.sharp * 100:.0f} %)")
        allowed = spec.tonal + (2.0 if len(mono) < 0.25 * SR else 0.0)   # krátký zvuk = hrubý odhad
        if tone > allowed:
            problems.append(f"čistý tón {where:.0f} Hz vyčnívá o {tone:.0f} dB (smí {allowed:.0f})")
        if out["sub30"] > SUB_MAX:
            problems.append(f"{out['sub30'] * 100:.1f} % energie pod 30 Hz")
        if out.get("tail_db", -99) > TAIL_MAX:
            problems.append(f"useknutý konec ({out['tail_db']:.0f} dB pod vrcholem)")
        if abs(float(mono[0])) > 0.05 * float(np.abs(mono).max()) and not spec.loop:
            problems.append(f"cvaknutí na začátku (první vzorek {dsp.db(abs(float(mono[0])) / float(np.abs(mono).max())):.0f} dB pod špičkou)")
        if spec.heavy and out["small_db"] < SMALL_SPEAKER_MIN:
            problems.append(f"na malých reproduktorech zeslábne o {-out['small_db']:.0f} dB (smí {-SMALL_SPEAKER_MIN:.0f})")
        if out.get("mono_db", 0) < -4.5:
            problems.append(f"v mono ztrácí {-out['mono_db']:.1f} dB")
    out["problems"] = problems
    return out


def _synthesize(spec: Spec, params: dict, seed: str):
    r = dsp.rng(seed)
    out = spec.make(r, **params)
    data, sync = out if isinstance(out, tuple) else (out, None)
    data = np.asarray(data, dtype=np.float64)
    if not spec.stereo and data.ndim == 2:
        data = data.mean(axis=1)
    return data, sync


def get(name: str, variant: int = 0, **override) -> Sound:
    """Zvuk z knihovny (z mezipaměti, jinak ho vyrobí). override mění parametry syntézy (např. délku)."""
    if name.startswith("game:"):
        return game_sound(name[5:])
    spec = SPECS.get(name)
    if spec is None:
        raise KeyError(f"Zvuk '{name}' v knihovně není.")
    params = dict(spec.params, **override)
    variant = variant % max(1, spec.variants)
    key = _key(name, variant, params)
    if key in _MEMO:
        return _MEMO[key]
    CACHE.mkdir(parents=True, exist_ok=True)
    npy, meta = CACHE / f"{key}.npy", CACHE / f"{key}.json"
    if npy.exists() and meta.exists():
        data, info = np.load(npy), json.loads(meta.read_text(encoding="utf-8"))
        sync, kind, report = info["sync"], info.get("kind", "peak"), info.get("audit", {})
    else:
        data, sync = _synthesize(spec, params, f"{name}/{variant}/{json.dumps(params, sort_keys=True)}")
        raw_tail = None
        if not spec.loop:                               # surový konec generátoru, než ho finish() uhladí
            data = dsp.highpass(data, dsp.SUB_CUT, 4)
            env = dsp.envelope(data, 0.005)
            raw_tail = dsp.db(float(env[-int(0.02 * SR):].max()) / max(1e-12, float(env.max())))
            if spec.lowcut:
                data = dsp.highpass(data, spec.lowcut, 3)
        data = loopable(data) if spec.loop else finish(data)
        data = normalize(data, spec.loop).astype(np.float32)
        if spec.loop:
            sync, kind = 0.0, "loop"
        elif sync == "rise":
            sync, kind = dsp.rise_time(data), "rise"
        elif sync is None:
            sync, kind = dsp.peak_time(data), "peak"
        elif abs(sync - dsp.peak_time(data)) < SNAP_TO_PEAK:
            # úder (výboj, dopad): událost patří k nejhlasitějšímu místu, ne k prvnímu cvaknutí
            sync, kind = dsp.peak_time(data), "peak"
        else:
            kind = "onset"                              # vědomě jiný bod (např. konec nabíjení)
        report = audit(data.astype(np.float64), spec, raw_tail)
        np.save(npy, data)
        meta.write_text(json.dumps({"sync": float(sync), "kind": kind, "audit": report}, ensure_ascii=False), encoding="utf-8")
    sound = Sound(name, data.astype(np.float64), float(sync), spec.category, spec.gain, spec.loop, kind, report)
    _MEMO[key] = sound
    return sound


def texture(name: str, seconds: float, seed: str) -> Sound:
    """Smyčka nebo kulisa vyrobená přímo pro jeden film: v potřebné délce a ze seedu filmu. Nic se v ní
    neopakuje a dva filmy ji nemají stejnou. (Do mezipaměti na disk se neukládá – je pro každý film jiná.)"""
    spec = SPECS[name]
    seconds = float(max(12, math.ceil(seconds + 0.5)))
    key = ("texture", name, seconds, seed)
    if key not in _MEMO:
        data, _ = _synthesize(spec, dict(spec.params, seconds=seconds), f"{name}/{seed}/{seconds}")
        data = normalize(dsp.fades(data, 0.01, 0.01), True)
        _MEMO[key] = Sound(name, data, 0.0, spec.category, spec.gain, True, "loop", audit(data, spec))
    return _MEMO[key]


def loopable(x: np.ndarray, fade: float = 1.5) -> np.ndarray:
    """Smyčka bez švu: konec se prolne do začátku stejným výkonem (nekorelovaný šum by se při prolnutí stejným
    ziskem propadl o 3 dB)."""
    k = int(fade * SR)
    if len(x) < 3 * k:
        return x
    a = np.linspace(0, np.pi / 2, k)
    up, down = np.sin(a), np.cos(a)
    if x.ndim == 2:
        up, down = up[:, None], down[:, None]
    body = x[:len(x) - k].copy()
    body[:k] = x[:k] * up + x[len(x) - k:] * down
    return body


def tile(sound: np.ndarray, n: int, offset: int = 0) -> np.ndarray:
    """Smyčka natažená na n vzorků (od místa offset ve smyčce)."""
    reps = (n + offset) // len(sound) + 2
    big = np.concatenate([sound] * reps, axis=0)
    return big[offset:offset + n]


def decode(path: Path, channels: int = 2) -> np.ndarray:
    """Soubor hry (ogg/wav) → float pole 48 kHz přes ffmpeg."""
    done = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", str(channels), "-ar", str(SR), "-"],
                          capture_output=True, check=True)
    data = np.frombuffer(done.stdout, dtype=np.float32).astype(np.float64)
    return data.reshape(-1, channels) if channels > 1 else data


def game_sound(file: str) -> Sound:
    stem = Path(file).stem
    if stem not in GAME_ALLOWED:
        hint = " (znělka z UI nebo herní pípnutí – ve filmu zakázané)" if stem.startswith(GAME_FORBIDDEN_HINT) else ""
        raise KeyError(f"Herní zvuk '{file}' není mezi povolenými pro filmy{hint}.")
    key = f"game_{stem}"
    if key in _MEMO:
        return _MEMO[key]
    path = next((p for p in (GAME_AUDIO / f"{stem}.ogg", GAME_AUDIO / f"{stem}.wav") if p.exists()), None)
    if path is None:
        raise KeyError(f"Herní zvuk {file} ve hře není.")
    loop = stem.startswith("amb_")
    data = decode(path, 2 if loop else 1)
    data = loopable(data) if loop else finish(data)
    data = normalize(data, loop)
    sound = Sound("game:" + stem, data, 0.0 if loop else dsp.peak_time(data), "amb" if loop else "fx",
                  -16 if loop else -8, loop, "loop" if loop else "peak", audit(data))
    _MEMO[key] = sound
    return sound


def catalog() -> list[dict]:
    return [{"name": s.name, "category": s.category, "variants": s.variants, "gain": s.gain, "loop": s.loop,
             "about": s.about} for s in SPECS.values()]


def kind_review(name: str) -> tuple[dict, list[str]]:
    """Posudek jednoho druhu přes všechny varianty: liší se varianty průběhem nebo barvou? Je složený zvuk
    opravdu složený? Vrací (míry, vady). Smyčky a kulisy se skládají pro každý film zvlášť – ty se neposuzují."""
    spec = SPECS[name]
    if spec.loop:
        return {}, []
    reports = [get(name, v).audit for v in range(spec.variants)]
    pairs = [(a, b) for i, a in enumerate(reports) for b in reports[i + 1:]]
    info, problems = {"burst": round(float(np.median([r["burst"] for r in reports])), 3),
                      "seconds": round(float(np.median([len(get(name, v).data) for v in range(spec.variants)])) / SR, 2)}, []
    if pairs:
        info["shape"] = round(float(np.mean([dsp.shape_match(np.array(a["shape"]), np.array(b["shape"])) for a, b in pairs])), 3)
        info["color"] = round(float(np.mean([dsp.color_distance(a["bands"], b["bands"]) for a, b in pairs])), 2)
        if info["shape"] > VARIANT_SHAPE_MAX and info["color"] < VARIANT_COLOR_MIN:
            problems.append(f"varianty jsou skoro stejné: průběhy se shodují na {info['shape']:.2f} (smí {VARIANT_SHAPE_MAX:g}) "
                            f"a barva se liší jen o {info['color']:.1f} dB (má aspoň {VARIANT_COLOR_MIN:g})")
    if spec.compound and info["burst"] >= BURST_MAX:
        problems.append(f"jeden šumový záblesk: stálé spektrum × obálka vysvětlí {info['burst'] * 100:.0f} % zvuku "
                        f"(složený zvuk má mít pod {BURST_MAX * 100:.0f} %)")
    elif spec.tonal < 30 and info["burst"] >= BURST_PLAIN_MAX and info["seconds"] >= BURST_FROM:
        problems.append(f"šum s obálkou: stálé spektrum × obálka vysvětlí {info['burst'] * 100:.0f} % zvuku (smí {BURST_PLAIN_MAX * 100:.0f} %)")
    return info, problems


def family_review() -> list[str]:
    """Druhy téže rodiny (FAMILIES) každý s každým: musejí se lišit barvou (≥ 4 dB) nebo průběhem (≤ 0,8).
    Porovnávají se stejnolehlé varianty a bere se průměr."""
    problems = []
    for family, names in FAMILIES.items():
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                k = min(SPECS[a].variants, SPECS[b].variants, 3)
                ra, rb = [get(a, v).audit for v in range(k)], [get(b, v).audit for v in range(k)]
                color = float(np.mean([dsp.color_distance(x["bands"], y["bands"]) for x, y in zip(ra, rb)]))
                shape = float(np.mean([dsp.shape_match(np.array(x["shape"]), np.array(y["shape"])) for x, y in zip(ra, rb)]))
                if color < FAMILY_COLOR_MIN and shape > FAMILY_SHAPE_MAX:
                    problems.append(f"{a} a {b} ({family}) znějí zaměnitelně: barva se liší o {color:.1f} dB "
                                    f"(má aspoň {FAMILY_COLOR_MIN:g}) a průběhy se shodují na {shape:.2f} (smí {FAMILY_SHAPE_MAX:g})")
    return problems


def review() -> list[str]:
    """Posudek celé knihovny: podobnost variant, stavba složených zvuků a zaměnitelnost druhů v rodinách."""
    problems = []
    for name in SPECS:
        problems += [f"{name}: {p}" for p in kind_review(name)[1]]
    return problems + family_review()


def build_all(progress=None) -> tuple[int, list[str]]:
    """Vyrobí celou knihovnu; vrací (počet zvuků, vady z posudků jednotlivých zvuků i z posudku knihovny)."""
    count, problems = 0, []
    for spec in SPECS.values():
        for v in range(spec.variants):
            sound = get(spec.name, v)
            problems += [f"{spec.name} (varianta {v}): {p}" for p in sound.audit.get("problems", [])]
            count += 1
        if progress:
            progress(spec.name)
    return count, problems + review()

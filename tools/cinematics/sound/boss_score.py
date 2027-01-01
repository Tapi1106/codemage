"""Zvuk filmů před bossy: dramatická filmová hudba (CC0), efekty ze skutečných nahrávek a řev z voices.py.

Každý film má v FILMS předpis: okamžiky děje (časy z konstant scény), hudbu (střihy skladby tak, aby její vrchol padl na řev
a poslední úder ke konci filmu) a efekty (čas, nahrávka, výřez, zisk, strana, rychlost, dozvuk). Časy efektů i hudby se píšou
buď číslem (sekundy filmu), nebo dvojicí ("okamžik", posun): okamžiky jsou časy dnešního děje a `shift` filmu je posune
všechny najednou, až film dostane delší úvod. mix.score() tenhle předpis použije, když pro film existuje; ostatní filmy
(příběhy, živly) zůstávají jen s hudbou.

Hudba: úseky skladby (Piece) jdou za sebou, sousední úseky se na předělu prolnou krátkým přechodem (xfade); vrchol skladby
se umístí tak, aby padl na řev. Efekty (Cue) se zarovnají bodem synchronizace (nástup, vrchol, konec výřezu) na čas události
v obraze; pod řevem a pod velkými údery hudba ustoupí. Celek: −18 LUFS, špička ≤ −2,5 dBTP před kódováním.

  py -3.12 -m sound.boss_score boss_two_headed_wolf --video <náhled.mp4> --out <složka>     (z tools/cinematics)
  … zapíše <složka>/<film>.mp4 (obraz beze změny, jen nová stopa), do <složka>/_work/<film>/ WAV, zprávu a spektrogram.
"""
from __future__ import annotations

import argparse
import functools
import json
import math
import shutil
import subprocess
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

from . import dsp, library, reverb, voices
from .dsp import SR

RECORDINGS = Path(__file__).resolve().parent / "recordings"
TARGET_LUFS = -18.0
CEILING_DBTP = -2.5            # jako mix.py: kodek špičku zvedne, hotový soubor smí mít nejvýš −1 dBTP (hlídá build.guard_peak)
MUSIC_LUFS = -23.0             # skladba před střihem (integrovaná hlasitost celého souboru); zisky úseků jsou vůči tomu
MUSIC_LOW_SHELF = -4.0         # dB pod 80 Hz: místo pro hluboké údery efektů
LEVEL_RANGE = 7.0              # LU: o víc nesmí být tichá část hudby pod její nejhlasitější částí (notebook); vrchol zůstává vrcholem
LEVEL_MAX = 24.0               # dB: nejvíc, o kolik vyrovnání tichou část zvedne
LEVEL_WINDOW = 1.5             # s: okno měření a vyhlazení vyrovnání
FX_PEAK_DB = -8.0              # špička efektu po normalizaci (gain=0) před výslednou normalizací
ROAR_OVER_MUSIC = 4.0          # LU: řev nad hudbou kolem něj
ROAR_DUCK = 7.0                # dB: o kolik pod řevem hudba ustoupí
FX_DUCK = 3.5                  # dB: o kolik hudba ustoupí pod velkým efektem
EDGE = 0.02                    # s: náběh stopy
SYNC_TOLERANCE = 1 / 24        # s: zvuk smí začít do jednoho snímku od děje v obraze


@dataclass(frozen=True)
class Cue:
    """Jeden efekt: `at` = čas ve filmu (s) nebo ("okamžik", posun); `rec` = nahrávka v recordings/fx bez přípony."""
    at: float | tuple
    rec: str
    what: str                      # co je v tu chvíli v obraze (do zprávy)
    a: float = 0.0                 # výřez z nahrávky od (s)
    b: float = 0.0                 # … do (0 = do konce)
    gain: float = 0.0              # dB vůči FX_PEAK_DB
    pan: float = 0.0               # −1 vlevo … 1 vpravo
    speed: float = 1.0             # < 1 pomaleji a níž (větší věc)
    sync: str = "onset"            # který bod výřezu padne na `at`: onset | peak | end | start
    fade: tuple = (0.01, 0.4)      # náběh a doznění výřezu (s)
    hp: float = 0.0                # horní propust (Hz, 0 = žádná)
    lp: float = 0.0                # dolní propust (Hz, 0 = žádná)
    room: str = ""                 # dozvuk (reverb.PRESETS), "" = suchý
    big: bool = True               # velký zvuk: hudba pod ním ustoupí a kontroluje se, že vystoupí nad ni


@dataclass(frozen=True)
class Piece:
    """Úsek skladby: ve filmu od `at` do `to`, ve skladbě od `start` (čas, který hraje v okamžiku `at`)."""
    at: float | tuple
    to: float | tuple
    start: float
    note: str = ""                 # co ve skladbě je (do zprávy)
    gain: float = 0.0              # dB
    fade_in: float = 0.0
    fade_out: float = 0.0
    ride: tuple = ()               # ((čas filmu, dB), …): plynulá změna hlasitosti uvnitř úseku
    music: str = ""                # jiná skladba než film.music (úvod z jiné nahrávky), "" = skladba filmu


@dataclass(frozen=True)
class Film:
    boss: str                      # hlas z voices.VOICES
    moments: dict                  # okamžik → čas v dnešním filmu (s), z konstant scény
    shift: float                   # o kolik se dnešní děj posune (nový úvod před ním); 0 = film beze změny
    music: str                     # skladba v recordings/film bez přípony
    pieces: tuple
    cues: tuple
    roars: tuple = ()              # ((čas | ("okamžik", posun), délka s), …); délka 0 = celý řev
    room: str = "hall"             # dozvuk místa pro podporu řevu
    xfade: float = 0.4             # s: prolnutí sousedních úseků hudby
    music_low_shelf: float = MUSIC_LOW_SHELF
    level_range: float = LEVEL_RANGE   # LU: rozsah hlasitosti hudby po vyrovnání (viz _level)
    ceiling: float = CEILING_DBTP      # dBTP: strop špičky mixu (níž, když kodek v náhledu špičku zvedá příliš)

    def when(self, at) -> float:
        if isinstance(at, (int, float)):
            return float(at)
        name, delta = at
        return self.moments[name] + self.shift + float(delta)


# =================================================================================================
# Předpisy filmů
# =================================================================================================
#: Dvouhlavý Vlk (scenes/boss_two_headed_wolf.py, náhled z 30. 12., 52,0 s): nový úvod 0–18,6 s (příchod po cestě, keř, zajíček),
#: starý děj posunutý o shift = 12,4 s. Okamžiky níže jsou časy starého filmu z konstant scény:
#: Dvouhlavý Vlk (scenes/boss_two_headed_wolf.py, náhled z 30. 12., 52,0 s): nový úvod 0–18,6 s (příchod po cestě, keř, zajíček),
#: starý děj posunutý o shift = 12,4 s. Druhé kolo (zvuk_bossu2.md): jedna skladba od začátku do konce, pět velkých zvuků,
#: vlk vyje jako skutečný vlk.
WOLF = Film(
    boss="two_headed_wolf", shift=12.4, music="night_attack", room="forest",
    moments={
        "start": 0.0,              # tma → průlet lesem (náběh obrazu do 0,9 s)
        "walk": 6.2,               # střih: učeň zepředu
        "catch": 9.35,             # pata došlápne na list
        "boot": 10.0,              # střih: za botou
        "eyes_amber": 11.75,       # v mezeře mezi kmeny se otevřou jantarové oči
        "eyes_green": 12.4,        # … a po nich zelené
        "paws": 14.4,              # střih: tlapy u země, vlk jde ke kameře
        "howl_shot": 18.6,         # střih: podhled proti měsíci, hlava jde nahoru
        "howl": 19.75,             # otevře se první tlama (scéna: VOICE)
        "freeze": 24.6,            # střih: učeň strne
        "leaf": 27.6,              # střih: s listem
        "free": 28.35,             # pata list pustí, vítr ho nese
        "faces": 32.4,             # střih: dvě hlavy zblízka
        "land": 33.0,              # list dosedne do trávy
        "teeth": 33.8,             # zelená hlava odkryje zuby (LEAF + 2,6 … 3,4 → vrchol kolem FACES + 1,4)
        "leap_shot": 35.6,         # střih: přes cestu, vlk se plíží
        "crouch": 36.35,           # začíná skok: hrudník k zemi (LEAP_AT + 0,75)
        "leap": 38.45,             # přední tlapy opouštějí zem, švih (LEAP + 2,10)
        "push": 38.58,             # odraz zadních, drny (LEAP_AT + 2,98)
        "dark": 39.02,             # tma
        "end": 39.6,
    },
    # Night Attack (výřez od 55 s skladby): dlouhé plíživé napětí 78–110 s skladby, nejtišší nádech 104–110 s (vlk jde ke kameře),
    # velký nástup 110,14 s přesně na vytí, pak plný zvuk; úder 125,65 s těsně před skokem. Časy níže jsou skladba − 55.
    pieces=(
        Piece(0.0, ("end", 0.0), start=22.99, fade_in=1.0, fade_out=0.4,
              note="jedna skladba: plíživé napětí pod cestou a očima, nádech pod tlapami, nástup na vytí, plný zvuk až do skoku"),
    ),
    cues=(
        Cue(("eyes_amber", 0.0), "rev_boom", "v mezeře mezi kmeny se otevřou oči – obrácený úder dolehne na oči", sync="peak", gain=-6.0, room="forest"),
        Cue(("howl", 0.0), "cine_impact_1", "první tlama se otevře – vytí a hluboký úder (nástup hudby)", gain=-2.0, room="forest"),
        Cue(("teeth", 0.0), "wolf_growl", "zelená hlava odkryje zuby – vrčení skutečného vlka", a=0.0, b=4.0, gain=-7.0, pan=0.3, fade=(0.1, 1.0), big=False, room="forest"),
        Cue(("leap", 0.0), "heavy_whoosh", "vlk vyráží ze země", gain=-3.0, room="forest"),
        Cue(("dark", 0.05), "boom_tail", "dopad za tmou – poslední úder, dozní s filmem", gain=0.0, room="forest"),
    ),
    roars=((("howl", 0.0), 0.0),),
)

#: Lavinový Golem (scenes/boss_avalanche_golem.py, náhled z 30. 12. 17:53, 51,0 s): nový úvod 0–20 s (výstup přes hranu srázu, tři hroudy
#: Lavinový Golem (scenes/boss_avalanche_golem.py, náhled z 30. 12., 51,0 s): nový úvod 0–13 s (příchod zimní cestou, tři hroudy
#: sněhu z větve 12,1 / 15,0 / 18,2 nese hudba), starý děj posunutý o shift = 13,0 s. Druhé kolo: jedna skladba, velké zvuky jen
#: na tři rány, zvednutí, hrom na hlas, lavinu, tři dupnutí a úder.
GOLEM = Film(
    boss="avalanche_golem", shift=13.0, music="ice_and_snow", room="open",
    moments={
        "start": 0.0,              # (starý začátek; v novém filmu uprostřed úvodu – hudba starého děje teď začíná až u první rány)
        "knock1": 7.4,             # první rána, golema ještě nikdo nevidí (hromada u brány); v novém filmu se při ní na učně sesype sníh z větve
        "knock2": 9.6,             # druhá rána …
        "slip": 9.72,              # … hromada sjede po svahu (do 10,8)
        "knock3": 11.8,            # třetí rána
        "rise": 13.2,              # střih: hromada se zvedá
        "crack": 14.0,             # hromada praskne, vyrazí rameno
        "roar": 17.4,              # střih: golem zepředu, nadechuje se
        "voice": 19.4,             # otevře tlamu (ROAR + VOICE_IN)
        "slide": 20.2,             # lavina se utrhne
        "wave": 24.2,              # střih: široký záběr, lavina jde dolů
        "buried": 23.3,            # lavina golema zahalí
        "step1": 27.95,            # tři shodné záběry: dupnutí vždy ve stejné chvíli záběru
        "step2": 30.15,
        "step3": 32.35,
        "face": 33.2,              # střih: tvář golema zblízka
        "fourth": 34.55,           # tady by měla přijít čtvrtá rána – nepřijde
        "attack": 36.32,           # golem udeří pěstmi (FISTS + 0,72)
        "dark": 37.75,
        "end": 38.0,
    },
    # Ice and Snow (výřez od začátku skladby): tiché zimní smyčce, nádech 41–44 s skladby (golem se nadechuje), velký nástup 44,82 s
    # přesně na hlas, pak plné smyčce bez ostrých úderů (údery nesou efekty).
    pieces=(
        Piece(0.0, ("end", 0.0), start=12.42, fade_in=1.0, fade_out=0.4,
              note="jedna skladba: tiché smyčce pod příchodem a ranami, nádech pod nádechem golema, nástup na hlas, plné smyčce do úderu"),
    ),
    cues=(
        Cue(("knock1", 0.0), "debris_crash", "první rána z hromady u brány", b=3.5, gain=-3.0, pan=-0.2, room="open"),
        Cue(("knock2", 0.0), "debris_crash", "druhá rána", b=3.5, gain=-3.0, pan=-0.1, speed=0.95, room="open"),
        Cue(("knock3", 0.0), "debris_crash", "třetí rána", b=3.5, gain=-2.0, pan=0.0, speed=1.05, room="open"),
        Cue(("rise", 0.0), "quake_crack", "hromada se zvedá a praská, vyrazí rameno", b=6.0, gain=-2.0, fade=(0.2, 1.5), room="open"),
        Cue(("voice", 0.0), "thunder_crack", "golem otevře tlamu – hrom s nájezdem (vrchol hudby i hlasu)", sync="peak", gain=-1.0, room="open"),
        Cue(("slide", 0.0), "avalanche_roar", "lavina se utrhne a jde dolů", b=9.0, gain=-5.0, fade=(0.3, 3.0), room="open"),
        Cue(("step1", 0.0), "giant_step", "první dupnutí", gain=-1.0, room="open"),
        Cue(("step2", 0.0), "giant_step", "druhé dupnutí", gain=-1.0, room="open"),
        Cue(("step3", 0.0), "giant_step", "třetí dupnutí", gain=-1.0, room="open"),
        Cue(("attack", 0.0), "avalanche_hit", "pěsti dopadnou – poslední úder", gain=0.0, room="open"),
        Cue(("attack", 0.0), "avalanche_hit2", "… a lavina za ním, dozní s filmem", sync="peak", gain=-4.0, big=False, room="open"),
    ),
    roars=((("voice", 0.0), 0.0),),
)

#: Hydra (scenes/boss_hydra.py, náhled z 30. 12., 50,0 s): nový úvod 0–20 s (učeň přeskáče tůň po kamenech a na břehu sleduje,
#: jak kameny mizí v pořadí hlav), starý děj posunutý o shift = 10,4 s (RINGS ve scéně). Časy úvodu jsou zapsané přímo podle
#: Hydra (scenes/boss_hydra.py, náhled z 31. 12., 50,0 s): nový úvod 0–20 s (skoky po kamenech 5,18 / 7,86 / 9,51 / 11,30 a kameny
#: mizející 12,60 / 16,00 / 17,75 nese hudba – nejtišší místo skladby padne na první kámen), starý děj posunutý o shift = 10,4 s
#: (RINGS ve scéně). Druhé kolo: jedna skladba, velké zvuky jen na hlavy, hlas, spršku, výpady a dopad.
HYDRA = Film(
    boss="hydra", shift=10.4, music="satin_danger", room="forest",
    moments={
        "start": 0.0,              # (starý jeřáb nad bažinou; v novém filmu ho nahrazuje příchod po kamenech)
        "bank": 5.8,               # učeň u břehu
        "rings": 9.6,              # střih: hladina
        "ring1": 10.9,             # kruhy na hladině
        "ring2": 11.8,
        "ring3": 12.7,
        "rise": 14.2,              # střih: hladina se vzdouvá
        "head1": 15.1,             # hlavy prorazí hladinu
        "head2": 16.5,
        "head3": 17.9,
        "roar": 20.0,              # střih: tři hlavy, nadechují se
        "voice": 21.55,            # první tlama se otevře (řev začíná ROAR + 0,05, hlas o VOICE_IN později)
        "spray": 27.2,             # střih: hydra prská vodu, učeň utíká (od 28,6)
        "burst": 29.4,             # bahno stříká pod nohama
        "strikes": 32.3,           # střih: výpady
        "hit1": 33.75,             # dopad prvního výpadu
        "hit2": 35.05,             # dopad druhého
        "know": 35.9,              # střih: učeň ví, která hlava přijde
        "lunge": 37.8,             # třetí hlava se napřahuje a vyráží
        "dark": 39.38,             # tma
        "hit3": 39.46,             # dopad třetí hlavy (pár snímků po tmě)
        "end": 39.6,
    },
    # Satin Danger (výřez od 28 s skladby): plíživé napětí, nejtišší 41–44 s skladby (první kámen se potápí), nástupy 50,52 s na záběr
    # hladiny a 58,66 s u třetí hlavy, vrchol 62,42 s přesně na hlas, pak plný zvuk. Časy níže jsou skladba − 28.
    pieces=(
        Piece(0.0, ("end", 0.0), start=2.47, fade_in=1.0, fade_out=0.4,
              note="jedna skladba: plíživé napětí pod kameny, ztišení u prvního potopeného, sílí pod kruhy a hlavami, vrchol na hlas"),
    ),
    cues=(
        Cue(("head1", 0.0), "water_surge", "hladina se vzdouvá – masa vody roste až k proražení", sync="peak", b=7.0, gain=-3.0, fade=(1.0, 1.5), big=False, room="forest"),
        Cue(("head1", 0.0), "dive_splash", "hlavy prorazí hladinu – jedno velké vynoření", a=0.1, b=4.8, gain=0.0, room="forest"),
        Cue(("voice", 0.0), "low_impact", "první tlama se otevře – hluboký úder (vrchol hudby i hlasu)", gain=-1.0, room="forest"),
        Cue(("spray", 0.0), "jump_splash", "hydra prská vodu", a=0.3, b=4.2, gain=-5.0, pan=0.2, fade=(0.1, 1.0), big=False, room="forest"),
        Cue(("hit1", 0.0), "whoosh_boom", "první výpad – švih hlavy dolů a úder", sync="peak", gain=-1.0, pan=-0.2, room="forest"),
        Cue(("hit1", 0.0), "splash_loud", "… šplouch bahna", gain=-4.0, pan=-0.2, big=False, room="forest"),
        Cue(("hit2", 0.0), "whoosh_boom", "druhý výpad", sync="peak", gain=0.0, pan=0.2, speed=1.05, room="forest"),
        Cue(("hit2", 0.0), "splash_loud", "… šplouch bahna", gain=-3.0, pan=0.2, speed=0.95, big=False, room="forest"),
        Cue(("hit3", 0.0), "whoosh_low", "třetí hlava vyráží – hluboký švih až do dopadu", sync="peak", gain=-2.0, room="forest"),
        Cue(("hit3", 0.0), "huge_impact", "dopad třetí hlavy – poslední úder, dozní s filmem", gain=0.0, room="forest"),
    ),
    roars=((("voice", 0.0), 0.0),),
)

#: Stín Dangling (scenes/boss_dangling_shadow.py, náhled z 30. 12., 53,3 s): nový úvod 0–18,8 s (portál dohasíná, hra se stínem na zdi,
#: rychlé mávnutí a opožděný stín, ztuhnutí, bliknutí pochodně, zlaté světlo niti), starý děj posunutý o shift = 17,5 s (LATER ve scéně);
#: Stín Dangling (scenes/boss_dangling_shadow.py, náhled ve frontě, 47,1 s): nový úvod (portál, hra se stínem na zdi, ztuhnutí 13,3,
#: stín se utrhne 14,95, sjíždí po zdi, pochodně hasnou, oči 22,4, odtéká k bráně 23,5, tůň 26,1, hlava 26,4, boss celý 27,9),
#: starý děj od řevu posunutý o shift = 11,35 s (LATER ve scéně); časy úvodu jsou zapsané přímo. Druhé kolo: jedna skladba,
#: která od utržení stínu plynule roste až k bossovi, šest velkých zvuků, místo řevu bručivý nelidský hlas.
SHADOW = Film(
    boss="dangling_shadow", shift=11.35, music="the_abyss", room="arena",
    moments={
        "roar": 18.0,              # střih: Stín zblízka
        "voice": 19.15,            # otevře tlamu (ROAR + VOICE_IN); vlna prachu
        "behind": 21.5,            # střih: zezadu
        "wind": 24.6,              # střih: vítr, učeň s nití
        "fist": 27.2,              # střih: pěst se světlem
        "grab": 28.35,             # pěst světlo sevře
        "open": 29.35,             # otočí se k nám a otevře prázdnou dlaň
        "lower": 31.0,             # dlaň klesne
        "rush": 31.8,              # střih: Stín vyráží
        "dive": 32.65,             # Stín se vleje do dlažby
        "torch5": 33.7,            # poslední pochodně
        "torch6": 34.5,
        "dark": 35.1,              # stín dosáhne k botám
        "end": 35.75,
    },
    # The Abyss (výřez od začátku skladby): od 2,75 s souvislý pomalý růst až k nástupu 26,67 s (stín odtéká k bráně, 23,5),
    # údery 29,74 s přesně na hlavu v tůni (26,4) a 33,83 s přesně na hlas (30,5), pak temný tep po 2,05 s až do konce.
    pieces=(
        Piece(0.0, ("end", 0.0), start=3.3, fade_in=1.0, fade_out=0.4,
              note="jedna skladba: od portálu a hry se stínem plynule roste, nástup u brány, úder na hlavu v tůni a na hlas, tep do tmy"),
    ),
    cues=(
        Cue(14.95, "rev_boom", "úvod: pochodeň blikne a stín se utrhne ze zdi – obrácený úder", sync="peak", gain=-5.0, room="arena"),
        Cue(27.9, "metal_riser", "úvod: stín odtéká k bráně, z tůně roste tělo – kovový nájezd až k celému bossovi", sync="end", gain=-6.0, fade=(0.5, 0.1), big=False, room="arena"),
        Cue(("voice", 0.0), "sub_drop", "otevře tlamu – hluboký propad (vrchol hudby i hlasu)", gain=-2.0, room="arena"),
        Cue(("grab", 0.0), "cine_impact_2", "pěst světlo sevře", gain=-3.0, room="arena"),
        Cue(("dive", 0.0), "whoosh_dark", "Stín se vleje do dlažby", gain=-3.0, room="arena"),
        Cue(("dark", 0.05), "boom_tail", "stín dosáhne k botám – poslední úder, dozní s filmem", gain=0.0, room="arena"),
    ),
    roars=((("voice", 0.0), 0.0),),
)

#: Rytíř Dědičnosti (scenes/boss_inheritance_knight.py, náhled z 28. 12., 37,8 s). Scéna už má delší úvod (56,9 s, děj posunutý
#: Rytíř Dědičnosti (scenes/boss_inheritance_knight.py, náhled ve frontě, 57,5 s): nový úvod 0–21,2 s (průchod mezi brněními,
#: nakřivená přilba, přilba se sama otočí 19,2–20,4 – nese hudba), starý děj posunutý o shift = 19,7 s (S ve scéně; příchod do arény
#: je o 1,5 s kratší). Druhé kolo: jedna skladba, velké zvuky jen na stín, dupnutí, meč a hlas, vítr, seky a skok.
KNIGHT = Film(
    boss="inheritance_knight", shift=19.7, music="behind_the_sword", room="arena",
    ceiling=-3.0,                      # AAC v náhledu zvedl špičku z −2,5 na −1,1 dBTP; cíl po kodeku −1,5
    moments={
        "start": 0.0,              # nádvoří
        "face": 6.2,               # střih: učeň zepředu
        "shadow": 9.9,             # střih: shora, stín rytíře padne na učně
        "risen": 13.6,             # střih: rytíř stojí na koruně brány (vstal)
        "dust": 14.5,              # dupnutí, prach z koruny brány
        "kin1": 17.35,             # předkové se rozsvěcují: vlevo, vpravo, dál vlevo, dál vpravo
        "kin2": 17.95,
        "kin3": 18.6,
        "kin4": 19.1,
        "roar_in": 20.15,          # řev začíná těsně před střihem
        "roar": 20.6,              # střih: rytíř s předky řve
        "voice": 21.87,            # hlas (ROAR_IN + 1,72: hlava v řevu)
        "flinch": 26.6,            # střih: učeň ucukne
        "stroke": 28.6,            # střih: společný sek
        "swing": 28.75,            # začátek seku
        "hit": 31.7,               # vlny dolétnou k holi učně (SWING + 2,95), jiskry
        "turn": 32.8,              # střih: učeň se otáčí
        "side": 33.85,             # boční vlna dolétne (TURN + 1,05)
        "leap_at": 35.2,           # střih: rytíř skáče
        "off": 36.35,              # odraz
        "dark": 37.45,
        "end": 37.8,
    },
    # Behind the Sword (výřez od 12 s skladby): temný tichý začátek pod brněními, pomalu sílí, nástup 41,87 s skladby na stín (socha
    # vstává), údery 48,16 u předků, 54,17 přesně na hlas, 58,66 na vítr; pod seky skladba drží. Časy níže jsou skladba − 12.
    pieces=(
        Piece(0.0, ("end", 0.0), start=0.5, fade_in=1.5, fade_out=0.4,
              note="jedna skladba: temný tichý začátek mezi brněními, sílí nádvořím, nástup na stín, úder na hlas, drží seky a skok"),
    ),
    cues=(
        Cue(("risen", 0.0), "accent_dark", "stín po dlažbě vzhůru ke bráně – temný nájezd do vstání", a=1.0, b=5.3, sync="end", gain=-7.0, fade=(0.5, 0.3), big=False, room="arena"),
        Cue(("dust", 0.0), "cine_impact_4", "dupnutí, prach z koruny brány", gain=-2.0, room="arena"),
        Cue(("roar_in", 0.0), "sword_draw", "meč vzhůru", gain=-3.0, room="arena"),
        Cue(("voice", 0.0), "braam_hit", "hlas – braam a úder (vrchol hudby)", gain=-1.0, room="arena"),
        Cue(("flinch", 0.0), "rafaga", "vítr se opře do hábitu", gain=-5.0, fade=(0.3, 1.5), room="arena"),
        Cue(("swing", 0.0), "pass_whoosh", "společný sek – švih", gain=-6.0, big=False, room="arena"),
        Cue(("hit", 0.0), "sword_heavy", "vlny mečů dolétnou k holi", a=3.0, b=5.2, gain=-1.0, room="arena"),
        Cue(("hit", 0.0), "cine_impact_5", "… úder", gain=-3.0, room="arena"),
        Cue(("side", 0.0), "sword_heavy", "boční vlna dolétne", a=0.2, b=2.4, gain=-2.0, pan=0.4, room="arena"),
        Cue(("dark", 0.05), "riser_slam", "odraz z brány a dopad za tmou – nájezd a poslední úder", sync="peak", gain=0.0, room="arena"),
    ),
    roars=((("voice", 0.0), 0.0),),
)

#: Poslední boss (scenes/boss_undefined_behavior.py, 31. 12., 51,9 s): portál, kotouč zatmění, kamínky, tvor leze z díry v kotouči,
#: dopad, řev, svět se vychýlí, tvor vyrazí. Druhé kolo (zvuk_bossu2.md, varianta C): jedna temná skladba, šest velkých zvuků,
#: nový skřek tvora. Žádné kroky, kamínky ani glitche – ty nese hudba.
UNDEFINED = Film(
    boss="undefined_behavior", shift=0.0, music="alien_invasion", room="arena",
    moments={
        "open": 1.1,               # portál se otevírá (do 2,1)
        "through": 3.2,            # učeň prochází
        "shut": 4.7,               # portál se zavírá (do 5,5)
        "twitch": 10.75,           # kotouč cukne
        "hit": 14.1,               # hůl zavadí o první kamínek (dopad 14,55)
        "push": 17.1,              # strčení do druhého kamínku, zastaví se ve vzduchu a stoupá
        "eyes": 22.0,              # rozsvítí se oči (další do 23,9)
        "grip": 24.9,              # nohy přes okraj (do 27,4), tělo se souká ven 25,5–28,4
        "leap": 29.15,             # odraz
        "touch": 30.2,             # DOPAD
        "stand": 32.2,             # vzpřímení (do 33,5)
        "voice": 36.35,            # ŘEV
        "wings": 41.55,            # křídla se skládají (do 42,75)
        "staff": 42.2,             # učeň chytí hůl a opře ji o zem
        "tilt": 44.4,              # svět se vychyluje (do 49,0)
        "land": 50.5,              # druhý kamínek dopadne a tvor vyrazí
        "dark": 51.2,
        "end": 51.9,
    },
    # Alien Invasion (výřez od 18 s): 19–38 s řídký cizí tep skoro v tichu (portál, kotouč, kamínky), bez vlastních zvuků;
    # nástup 40,83 s na oči (21,73), ztišení 46–49 s pod soukáním těla, velký nástup 49,24 s na dopad (30,14), tep na vzpřímení,
    # 55,27 s těsně před řevem, útlum 56–60 s pod řevem, 60,06 s na skládání křídel (40,96), 64–66 s útlum, 69,66 s na výpad (50,56).
    pieces=(
        Piece(0.0, ("end", 0.0), start=19.1 - 18.0, fade_in=0.8, fade_out=0.5,
              note="řídký cizí tep, nástup na oči, ztišení před dopadem, velký nástup na dopad, útlum pod řevem, nástup na výpad"),
    ),
    cues=(
        Cue(2.1, "portal_swirl", "portál se otevře", sync="peak", gain=-5.0, fade=(0.3, 0.3), room="arena"),
        Cue(("shut", 0.0), "warp_sweep", "portál se zavře", b=3.0, gain=-5.0, fade=(0.05, 1.2), room="arena"),
        Cue(("eyes", 0.0), "braam_hit", "rozsvítí se oči", gain=-5.0, room="arena"),
        Cue(("touch", 0.0), "whoosh_impact", "odraz a DOPAD tvora", sync="peak", gain=0.0, room="arena"),
        Cue(("touch", 0.0), "huge_impact", "… váha dopadu", gain=-3.0, room="arena"),
        Cue(("voice", 0.0), "cine_impact_1", "řev – úder", gain=-1.0, room="arena"),
        Cue(("tilt", 0.0), "quake_rumble", "svět se vychyluje", a=1.5, b=8.0, gain=-7.0, fade=(1.0, 2.0), big=False, room="arena"),
        Cue(("land", 0.0), "synth_boom", "kamínek dopadne, tvor vyrazí – poslední úder", gain=0.0, room="arena"),
    ),
    roars=((("voice", 0.0), 0.0),),
)

#: Archivář (scenes/boss_archivist.py, 31. 12., 56,6 s): průchod pod zvednutou mříží, sloupce knih, list v dlani (27,9),
#: ztuhnutí (30,8), vír (32,6), oči (35,7), rozlet víru a zjevení (36,65); starý děj od řevu dál posunutý o shift = 20,6 s.
#: Druhé kolo (zvuk_bossu2.md, zvolená varianta C): jedna temná skladba od začátku do konce, sedm velkých zvuků
#: a místo řevu hluboký nelidský hlas.
ARCHIVIST = Film(
    boss="archivist", shift=20.6, music="cursed_intro", room="hall",
    # Obraz 56,6 s: průchod pod mříží, list v dlani (27,9), ztuhnutí (30,8), vytržení (32,25), vír (32,6), oči (35,7),
    # ROZLET víru a zjevení (36,65), nájezd na tvář (38,4). Časy do víru jsou v cues absolutně; momenty od řevu dál +20,6 s.
    moments={
        "roar": 20.2,              # střih: řev (40,8)
        "voice": 22.0,             # nástup hlasu (42,6); výbuch papíru
        "gale": 27.0,              # střih: vichr (47,6)
        "seal": 29.4,              # střih: pečeť (50,0)
        "first": 29.85,            # znaky se rozsvěcují (50,45)
        "second": 30.5,            # (51,1)
        "click": 31.45,            # malý znak zapadne do středního (52,05)
        "third": 31.85,            # (52,45)
        "lock": 32.8,              # oba do velkého (53,4)
        "last": 33.6,              # střih: poslední (54,2)
        "shove": 34.6,             # pečeť vyrazí (55,2)
        "dark": 35.5,              # (56,1)
        "end": 36.0,               # (56,6)
    },
    # Cursed Intro, jedna skladba se dvěma úseky: temný úvod, pod mříží a knihou ztichne (8–12 s filmu), nástup 14 s skladby
    # na nakloněný sloupec, útlum do ztuhnutí, velký nástup 33,26 s skladby na vír (32,6) – hudba při víru roste; na očích
    # (35,7) se stáhne do tichého nádechu před stejným nástupem (skladba 32,31–33,26 s), který s velkým úderem padne přesně
    # na rozlet 36,65; úder 39,21 s skladby na hlas (42,6), 53,10 s u pečeti (56,45 – až za tmou, hudba končí ve tmě).
    pieces=(
        Piece(0.0, 35.7, start=0.66, fade_in=0.8, ride=((34.4, 0.0), (35.7, -3.0)),
              note="temný úvod, ticho pod knihou, nástup na vír, růst až k očím"),
        Piece(35.7, ("end", 0.0), start=32.31, fade_out=0.4,
              note="tichý nádech na očích, velký nástup na rozlet víru, úder na hlas, pulz až do tmy"),
    ),
    cues=(
        Cue(5.0, "impact_deep", "úvod: mříž za učněm dopadne", gain=-3.0, room="hall"),
        Cue(32.25, "whoosh_cape", "vír vytrhne list z prstů a roztočí papíry", gain=-4.0, room="hall"),
        Cue(36.65, "riser_mid", "oči svítí – nájezd do rozletu", sync="peak", gain=-5.0, fade=(0.5, 0.3), big=False, room="hall"),
        Cue(36.65, "dark_hit", "rozlet víru a zjevení – hlavní úder (nástup hudby)", sync="peak", gain=-1.0, room="hall"),
        Cue(("voice", 0.0), "cine_impact_2", "nástup hlasu – druhý vrchol", gain=-1.0, room="hall"),
        Cue(("gale", 0.0), "storm_gust", "vichr knihovnou", gain=-5.0, fade=(0.3, 1.5), room="hall"),
        Cue(("lock", 0.0), "hit_verb_dark", "oba znaky zapadnou do velkého", gain=-3.0, room="hall"),
        Cue(("shove", 0.0), "whoosh_impact", "pečeť vyrazí – poslední úder", sync="peak", gain=0.0, room="hall"),
    ),
    roars=((("voice", 0.0), 0.0),),
)


#: Generický Mág (scenes/boss_generic_mage.py, náhled ve frontě, 52,0 s): nový úvod 0–26,2 s (schody, klobouk, dvě krychle,
#: klobouk vyskočí 18,82), starý děj posunutý o shift = 18,0 s. Druhé kolo: jedna skladba, velké zvuky jen na klobouk, zjevení,
#: tři čtvrtobraty, hlas a útok; místo řevu cizí nelidský hlas.
MAGE = Film(
    boss="generic_mage", shift=18.0, music="mothership", room="arena",
    moments={
        "start": 0.0,              # let k věži
        "nose": 5.0,               # střih: nos učně
        "stack": 8.2,              # střih: složená postava z tvarů
        "part": 11.15,             # postava se rozestoupí, jiskry
        "reveal": 12.8,            # střih: Mág odhalen
        "tricks": 16.6,            # střih: kousky
        "turn1": 17.35,            # Mágovy tři čtvrtobraty; tvar odpoví o 0,30 s později
        "turn2": 18.55,
        "turn3": 19.75,
        "try": 21.2,               # střih: učeň zkouší
        "mine": 22.75,             # učňův čtvrtobrat
        "roar": 24.8,              # střih: řev
        "voice": 26.15,            # otevře se tlama
        "flinch": 30.4,            # střih: učeň ucukne
        "charge": 32.0,            # střih: útok
        "strike": 33.35,           # Mág vypustí tvary
        "dark": 33.75,
        "end": 34.0,
    },
    # Mothership (výřez od 50 s skladby): tiché cizí napětí pod schody a kloboukem, nástup 83,0 s skladby přesně na zjevení Mága
    # (29,15), pak plný zvuk, hustý kolem hlasu. Časy níže jsou skladba − 50.
    pieces=(
        Piece(0.0, ("end", 0.0), start=3.9, fade_in=1.0, fade_out=0.4,
              note="jedna skladba: tiché cizí napětí pod schody a kloboukem, nástup na zjevení, plný zvuk pod triky, hlasem a útokem"),
    ),
    cues=(
        Cue(18.82, "pass_whoosh", "úvod: klobouk vyskočí z podstavce a frnkne pryč", gain=-6.0, pan=0.3, room="arena"),
        Cue(("part", 0.0), "braam_long", "postava z tvarů se rozestoupí a z dlažby vyjede Mág – braam (nástup hudby)", b=9.0, gain=-3.0, fade=(0.05, 2.0), room="arena"),
        Cue(("turn1", 0.0), "heavy_whoosh", "první čtvrtobrat holí", gain=-9.0, pan=-0.3, big=False, room="arena"),
        Cue(("turn2", 0.0), "heavy_whoosh", "druhý", gain=-9.0, pan=0.0, speed=1.05, big=False, room="arena"),
        Cue(("turn3", 0.0), "heavy_whoosh", "třetí", gain=-9.0, pan=0.3, speed=0.95, big=False, room="arena"),
        Cue(("voice", 0.0), "accent_dark", "hůl vzhůru, tvary rostou, obloha temní – temný nájezd do hlasu", a=1.0, b=5.3, sync="end", gain=-7.0, fade=(0.5, 0.3), big=False, room="arena"),
        Cue(("voice", 0.0), "electric_punch", "otevře se tlama – elektrický úder (vrchol hudby i hlasu)", gain=-1.0, room="arena"),
        Cue(("strike", 0.0), "magic_blast", "Mág vypustí tvary", b=3.5, gain=-3.0, room="arena"),
        Cue(("strike", 0.05), "synth_boom", "… poslední úder, dozní s filmem", gain=0.0, room="arena"),
    ),
    roars=((("voice", 0.0), 0.0),),
)

#: Strážce Typů (scenes/boss_type_guardian.py, náhled z 30. 12. 16:42, 36,0 s). Delší začátek vzniká jinde (55–62 s);
#: Strážce Typů (scenes/boss_type_guardian.py, náhled ve frontě, 56,0 s): nový úvod 0–29,15 s (portál, spící socha, ťukání
#: drahokamem 19,62 / 20,08 / 20,54 a pokrčení ramen nese hudba), starý děj posunutý o shift = 20,0 s. Druhé kolo: jedna skladba,
#: velké zvuky jen na portál, rozsvícení, zvednutí a dupnutí, pěsti, hlas, vlnu prachu a nápřah.
GUARDIAN = Film(
    boss="type_guardian", shift=20.0, music="rulers_of_our_lands", room="arena",
    moments={
        "start": 0.0,              # nádvoří pevnosti
        "shield": 5.8,             # střih: štít sochy
        "behind": 9.15,            # střih: zezadu
        "rise": 13.2,              # střih: socha se zvedá
        "lift": 13.65,             # odlepení od země, prach
        "stomp": 15.45,            # dupnutí
        "roar": 16.8,              # střih: řev
        "clash": 17.95,            # pěsti o sebe
        "voice": 18.2,             # otevřou se tlamy a začne hlas
        "gust": 23.2,              # střih: desky štítu se rozlétnou
        "shapes": 25.4,            # střih: tvary
        "try": 26.15,              # trojúhelník narazí na čtvercový výřez
        "click1": 27.25,           # tvary zapadnou: trojúhelník, kruh, čtverec
        "click2": 27.7,
        "click3": 28.15,
        "spark": 28.6,             # střih: jiskra
        "cast": 29.55,             # jiskra opustí hůl
        "swallow": 29.95,          # zmizí ve štítu
        "gem": 30.8,               # střih: drahokam
        "same": 32.0,              # střih: totéž
        "smash": 33.2,             # střih: pěsti nahoru
        "dark": 35.62,             # tma, pár snímků před dopadem pěstí
        "end": 36.0,
    },
    # Rulers of Our Lands (výřez od 46 s skladby): vznešený stálý tep (pod příchodem ztišený jízdou hlasitosti), nádech 81–83,5 s
    # skladby (socha se zvedá a dupne), nástup 84 s pod řevem, úder 86,31 s přesně na hlas, údery 96,81 / 97,56 s u jiskry
    # a 103,56 s u tmy. Časy níže jsou skladba − 46.
    pieces=(
        Piece(0.0, ("end", 0.0), start=2.11, fade_in=1.0, fade_out=0.4, ride=((0.0, -6.0), (29.15, -6.0), (33.2, 0.0)),
              note="jedna skladba: ztišený tep pod příchodem a ťukáním, nádech pod zvednutím, nástup pod řevem, úder na hlas, drží až do tmy"),
    ),
    cues=(
        Cue(0.0, "drone_sweep", "úvod: portál se rozzáří a učeň z něj vystoupí", sync="start", b=8.0, gain=-10.0, fade=(0.3, 2.0), big=False, room="arena"),
        Cue(("rise", 0.0), "metal_riser", "spáry, tvary a oči se rozsvěcují – kovový nájezd do zvednutí", sync="end", gain=-7.0, fade=(0.5, 0.1), big=False, room="arena"),
        Cue(("lift", 0.0), "quake_rumble", "štít se odlepí od dlažby – dunění", a=1.5, b=8.0, gain=-6.0, fade=(0.2, 1.5), big=False, room="arena"),
        Cue(("stomp", 0.0), "giant_step", "noha dupne", gain=1.0, room="arena"),
        Cue(("clash", 0.0), "rock_destroy", "pěsti o sebe", gain=-2.0, room="arena"),
        Cue(("clash", 0.0), "dramatic_hit", "… úder", gain=-3.0, room="arena"),
        Cue(("voice", 0.0), "bay_hit", "otevřou se tlamy – nájezd a úder (vrchol hudby i hlasu)", sync="peak", gain=-1.0, room="arena"),
        Cue(("gust", 0.0), "strong_gust", "desky štítu se rozlétnou, vlna prachu", b=11.5, gain=-5.0, fade=(0.2, 3.0), room="arena"),
        Cue(("dark", 0.05), "riser_slam", "pěsti nad hlavy a dopad za tmou – nájezd a poslední úder", sync="peak", gain=0.0, room="arena"),
    ),
    roars=((("voice", 0.0), 0.0),),
)

FILMS = {
    "boss_two_headed_wolf": WOLF,
    "boss_avalanche_golem": GOLEM,
    "boss_hydra": HYDRA,
    "boss_dangling_shadow": SHADOW,
    "boss_inheritance_knight": KNIGHT,
    "boss_undefined_behavior": UNDEFINED,
    "boss_archivist": ARCHIVIST,
    "boss_generic_mage": MAGE,
    "boss_type_guardian": GUARDIAN,
}


# =================================================================================================
# Nahrávky
# =================================================================================================
@functools.lru_cache(maxsize=None)
def recording(kind: str, name: str) -> np.ndarray:
    """fx → mono, film → stereo; 48 kHz, float."""
    path = RECORDINGS / kind / f"{name}.ogg"
    if not path.exists():
        raise FileNotFoundError(f"Chybí nahrávka {path.relative_to(RECORDINGS.parent)} – pusť py -3.12 -m sound.fetch_cc0 prepare.")
    return library.decode(path, 1 if kind == "fx" else 2)


def _clip(cue: Cue) -> tuple[np.ndarray, float]:
    """Výřez efektu po úpravách (mono, špička podle FX_PEAK_DB + gain) a jeho bod synchronizace (s od začátku výřezu)."""
    x = recording("fx", cue.rec)
    a, b = int(cue.a * SR), int(cue.b * SR) if cue.b else len(x)
    x = x[a:b]
    if cue.speed != 1.0:
        n = int(len(x) / cue.speed)
        x = np.interp(np.arange(n) * cue.speed, np.arange(len(x)), x)
    if cue.hp:
        x = dsp.highpass(x, cue.hp, 3)[:len(x)]
    if cue.lp:
        x = dsp.lowpass(x, cue.lp, 3)[:len(x)]
    x = dsp.fades(x, cue.fade[0], cue.fade[1])
    x = x / max(1e-9, float(np.percentile(np.abs(x), 99.9))) * dsp.undb(FX_PEAK_DB + cue.gain)
    if cue.sync == "onset":
        sync = dsp.rise_time(x)
    elif cue.sync == "peak":
        sync = dsp.peak_time(x)
    elif cue.sync == "end":
        sync = len(x) / SR - cue.fade[1] * 0.5
    else:
        sync = 0.0
    return x, sync


# =================================================================================================
# Hudba
# =================================================================================================
def _music(film: Film, duration: float, n: int) -> tuple[np.ndarray, list]:
    sources: dict = {}

    def source(name: str) -> np.ndarray:
        if name not in sources:
            src = recording("film", name)
            sources[name] = src * dsp.undb(MUSIC_LUFS - dsp.loudness(src)["integrated"])
        return sources[name]

    out = np.zeros((n, 2))
    info = []
    pieces = list(film.pieces)
    for i, piece in enumerate(pieces):
        name = piece.music or film.music
        src = source(name)
        at, to = film.when(piece.at), min(film.when(piece.to), duration)
        prev_seam = i > 0 and abs(film.when(pieces[i - 1].to) - at) < 1e-6
        next_seam = i + 1 < len(pieces) and abs(film.when(pieces[i + 1].at) - to) < 1e-6
        lead = film.xfade / 2 if prev_seam else 0.0           # přesah pro prolnutí s předchozím úsekem
        trail = film.xfade / 2 if next_seam else 0.0
        f0 = piece.start - lead
        seg_from, seg_to = int(f0 * SR), int((piece.start + (to - at) + trail) * SR)
        if seg_from < 0 or seg_to > len(src):
            raise ValueError(f"Hudba {name}: úsek {piece.note!r} sahá mimo výřez skladby ({f0:.2f}–{seg_to / SR:.2f} s).")
        seg = src[seg_from:seg_to].copy()
        t = np.arange(len(seg)) / SR + (at - lead)              # čas ve filmu
        gain = np.full(len(seg), piece.gain)
        if piece.ride:
            times, dbs = zip(*piece.ride)
            gain = gain + np.interp(t, times, dbs)
        seg *= dsp.undb(gain)[:, None]
        if lead:
            seg[:int(film.xfade * SR)] *= np.sin(np.linspace(0, math.pi / 2, int(film.xfade * SR)))[:, None]
        if trail:
            seg[-int(film.xfade * SR):] *= np.cos(np.linspace(0, math.pi / 2, int(film.xfade * SR)))[:, None]
        seg = dsp.fades(seg, piece.fade_in, piece.fade_out)
        dsp.place(out, seg, int((at - lead) * SR))
        info.append({"music": name, "film": [round(at, 2), round(to, 2)], "file": [round(piece.start, 2), round(piece.start + (to - at), 2)],
                     "note": piece.note, "seam_in": round(at, 2) if prev_seam else None})
    out = dsp.shape(out, lambda f: dsp.shelf(f, 80.0, film.music_low_shelf, high=False) * dsp._hp(f, dsp.SUB_CUT, 4))[:n]
    return _level(out, film.level_range), info


def _level(music: np.ndarray, range_lu: float) -> np.ndarray:
    """Vyrovnání: tiché části hudby zvedne tak, aby nebyly víc než range_lu pod nejhlasitější částí (krátkodobá hlasitost,
    okno LEVEL_WINDOW). Hlasité části se nemění, takže vrchol na řevu zůstává nejsilnější; ticho (nádech před úderem) zůstává
    tichem, protože zvedá jen to, co hraje."""
    k = dsp._k_weight(music)
    power = np.concatenate([[0.0], np.cumsum((k ** 2).sum(axis=1))])
    w, step = int(LEVEL_WINDOW * SR), int(0.1 * SR)
    starts = np.arange(0, max(1, len(music) - w + 1), step)
    st = -0.691 + 10 * np.log10(np.maximum((power[np.minimum(starts + w, len(music))] - power[starts]) / w, 1e-20))
    playing = st > st.max() - 45.0                       # co opravdu hraje (ne ticho a náběhy)
    if not playing.any():
        return music
    need = np.where(playing, np.clip(st.max() - range_lu - st, 0.0, LEVEL_MAX), 0.0)
    curve = np.interp(np.arange(len(music)) / SR, starts / SR + LEVEL_WINDOW / 2, need)
    return music * dsp.undb(dsp.smooth(curve, LEVEL_WINDOW))[:len(music), None]


# =================================================================================================
# Celek
# =================================================================================================
@dataclass
class Result:
    audio: np.ndarray
    report: dict
    instances: list = field(default_factory=list)


def _short(x: np.ndarray, t0: float, t1: float) -> float:
    seg = x[max(0, int(t0 * SR)):int(t1 * SR)]
    return dsp.loudness(seg)["integrated"] if len(seg) > int(0.4 * SR) else -99.0


def _momentary(x: np.ndarray, t0: float, t1: float) -> float:
    """Nejhlasitější okamžik (okno 0,4 s, K-vážení) mezi t0 a t1 – krátký úder se nesmí utopit v průměru."""
    seg = x[max(0, int(t0 * SR)):int(t1 * SR)]
    if len(seg) < int(0.4 * SR):
        return -99.0
    k = dsp._k_weight(seg if seg.ndim == 2 else seg[:, None])
    power = np.concatenate([[0.0], np.cumsum((k ** 2).sum(axis=1))])
    w, s = int(0.4 * SR), int(0.05 * SR)
    starts = np.arange(0, len(seg) - w + 1, s)
    return float((-0.691 + 10 * np.log10(np.maximum((power[starts + w] - power[starts]) / w, 1e-20))).max())


def render(film_id: str | Film, duration: float, events: list | None = None) -> Result:
    film = film_id if isinstance(film_id, Film) else FILMS[film_id]
    n = int(round(duration * SR))
    music, music_info = _music(film, duration, n)
    fx, wet, duck_key = np.zeros((n, 2)), {}, np.zeros(n)
    cues_report = []
    for cue in film.cues:
        t = film.when(cue.at)
        mono, sync = _clip(cue)
        left, right = math.sqrt((1 - cue.pan) / 2), math.sqrt((1 + cue.pan) / 2)
        stereo = np.stack([mono * left, mono * right], axis=1)
        start = int(round((t - sync) * SR))
        dsp.place(fx, stereo, start)
        if cue.room:
            wet.setdefault(cue.room, np.zeros((n, 2)))
            dsp.place(wet[cue.room], stereo * 0.6, start)
        if cue.big:
            env = dsp.envelope(mono, 0.03)
            key = np.zeros(n)
            dsp.place(key, env / max(1e-9, float(env.max())), start)
            duck_key = np.maximum(duck_key, key)
        # kontrola: kde zvuk ve stopě opravdu nastoupí (50 % obálky) proti času v obraze
        placed = np.zeros(n)
        dsp.place(placed, mono, start)
        a, b = max(0, start), min(n, start + len(mono))
        rise = (dsp.rise_time(placed[a:b]) + a / SR) if b > a else -1.0
        heard = rise if cue.sync == "onset" else (t if cue.sync in ("peak", "end") else a / SR)
        cues_report.append({"what": cue.what, "rec": cue.rec, "sync": cue.sync, "t_image": round(t, 3), "t_sound": round(heard, 3),
                            "diff_ms": round((heard - t) * 1000, 1), "starts": round(a / SR, 2), "ends": round(b / SR, 2),
                            "gain": cue.gain, "big": cue.big})
    wet_bus = sum((reverb.apply(send, room) for room, send in wet.items()), np.zeros((n, 2)))
    # řev: nástup hlasu na čas; hlasitost nad hudbou kolem něj
    speech, roar_info = np.zeros((n, 2)), []
    for at, length in film.roars:
        t = film.when(at)
        voice = voices.roar(film.boss, length)
        local = max(_short(music, t, t + 4.0), dsp.loudness(music)["integrated"])
        dsp.place(speech, voice * dsp.undb(local + ROAR_OVER_MUSIC - dsp.loudness(voice)["integrated"]), int((t - 0.12) * SR))
        roar_info.append({"t": round(t, 2), "boss": film.boss, "music_lufs": round(local, 1)})
    if np.any(speech):
        env = dsp.envelope(speech, 0.05)
        key = np.clip(env / max(1e-9, float(env.max())) * 4.0, 0.0, 1.0)
        music = music * dsp.undb(-ROAR_DUCK * dsp.smooth(key, 0.6))[:n, None]
    if np.any(duck_key):
        music = music * dsp.undb(-FX_DUCK * dsp.smooth(np.clip(duck_key * 2.5, 0, 1), 0.25))[:n, None]
    total = dsp.highpass(music + fx + wet_bus + speech, dsp.SUB_CUT, 4)[:n] * dsp.fades(np.ones(n), EDGE, 0.05)[:, None]
    gain, out = 0.0, total
    for _ in range(4):
        gain += TARGET_LUFS - dsp.loudness(out)["integrated"]
        out = dsp.limit(total * dsp.undb(gain), film.ceiling, 0.002, 0.05)
    master = dsp.undb(gain)
    loud = dsp.loudness(out)
    problems: list = []
    if abs(loud["integrated"] - TARGET_LUFS) > 1.0:
        problems.append(f"hlasitost {loud['integrated']:.1f} LUFS místo {TARGET_LUFS:g}")
    peak = dsp.true_peak(out)
    if peak > film.ceiling + 0.3:
        problems.append(f"špička {peak:.1f} dBTP nad stropem {film.ceiling:g}")
    # velký efekt musí vystoupit nad hudbu (0,5 s kolem bodu synchronizace), nástup do jednoho snímku od obrazu
    for c in cues_report:
        a, b = c["t_image"] - 0.1, c["t_image"] + 0.8
        over = _momentary(fx * master, a, b) - _momentary(music * master, a, b)
        c["fx_over_music_lu"] = round(over, 1)
        if c["big"] and over < 0.0:
            problems.append(f"efekt „{c['what']}“ v {c['t_image']} s je {-over:.1f} LU pod hudbou")
        if c["sync"] == "onset" and abs(c["diff_ms"]) > SYNC_TOLERANCE * 1000:
            problems.append(f"efekt „{c['what']}“ nastupuje {c['diff_ms']:+.0f} ms od obrazu")
    # ticho uprostřed filmu (mimo poslední 2 s) jen krátké
    env = np.abs(out[:int(max(0, duration - 2.0) * SR)]).max(axis=1) if duration > 3 else np.zeros(0)
    quiet = _longest_run(env < dsp.undb(-55.0))
    if quiet > 1.0:
        problems.append(f"stopa uprostřed filmu na {quiet:.1f} s utichne")
    if events:
        seen = sorted(round(float(e["t"]), 2) for e in events if e.get("kind") in ("roar", "howl"))
        for r in roar_info:
            if not any(abs(t - r["t"]) < 0.1 for t in seen):
                problems.append(f"řev v {r['t']} s nesedí na events.json ({seen})")
    report = {"film": film_id if isinstance(film_id, str) else film.boss, "lufs": loud["integrated"], "lra": loud["lra"], "true_peak": round(peak, 2), "master_gain_db": round(gain, 2),
              "shift": film.shift, "music": {"file": film.music, "pieces": music_info}, "cues": cues_report, "roars": roar_info,
              "warnings": [], "problems": problems, "ok": not problems}
    return Result(out, report)


def _longest_run(mask: np.ndarray) -> float:
    if not len(mask):
        return 0.0
    edges = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    starts, ends = np.where(edges == 1)[0], np.where(edges == -1)[0]
    return float((ends - starts).max()) / SR if len(starts) else 0.0


# =================================================================================================
# Přímý běh: náhled → náhled s novou stopou
# =================================================================================================
def _duration(video: Path) -> float:
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                            "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True).stdout.strip()
    return float(probe)


def loudness_curve(audio: np.ndarray, step: float = 0.5) -> list:
    """Krátkodobá hlasitost po krocích (okno 1 s) – průběh proti obrazu do zprávy."""
    out = []
    for t in np.arange(0.0, len(audio) / SR - 0.5, step):
        out.append([round(float(t), 1), round(_short(audio, t, t + 1.0), 1)])
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("film", choices=sorted(FILMS))
    parser.add_argument("--video", type=Path, required=True, help="hotový náhled (MP4); obraz se nepřekódovává")
    parser.add_argument("--out", type=Path, required=True, help="složka pro náhled s novou stopou")
    parser.add_argument("--events", type=Path, help="events.json filmu (kontrola času řevu)")
    args = parser.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import build  # noqa: E402  (mux, measure, guard_peak)
    from . import preview
    work = args.out / "_work" / args.film
    work.mkdir(parents=True, exist_ok=True)
    duration = _duration(args.video)
    events = json.loads(args.events.read_text(encoding="utf-8")) if args.events else None
    result = render(args.film, duration, events)
    track = preview.write_wav(work / "sound.wav", result.audio)
    report = dict(result.report, duration=duration, ffmpeg=build.measure(track), curve=loudness_curve(result.audio))
    preview.spectrogram(track, work / "sound.png", 1600, 400)
    target = args.out / f"{args.film}.mp4"
    shutil.copyfile(args.video, target)
    build.mux(target, track, build.AUDIO_CODEC[target.suffix])
    report["files"] = {target.name: build.guard_peak(target, track, work, check=False)}
    (work / "sound_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{args.film}: {report['lufs']:.1f} LUFS, špička {report['true_peak']} dBTP v mixu, ffmpeg {report['ffmpeg']}")
    print(f"  {'co je v obraze':52s} {'obraz':>7s} {'zvuk':>7s} {'rozdíl':>8s} {'nad hudbou':>10s}")
    for c in report["cues"]:
        print(f"  {c['what'][:52]:52s} {c['t_image']:7.2f} {c['t_sound']:7.2f} {c['diff_ms']:+7.0f}ms {c['fx_over_music_lu']:+9.1f} LU")
    for r in report["roars"]:
        print(f"  řev {r['boss']} v {r['t']} s (hudba kolem {r['music_lufs']} LUFS)")
    for line in report["problems"]:
        print(f"  VADA: {line}")
    print(f"  → {target}")


if __name__ == "__main__":
    main()

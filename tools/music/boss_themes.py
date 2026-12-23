"""Bossové skladby CodeMage (D-190) – každý boss má vlastní téma ve středověkém, hrdinském a epickém stylu.

Předloha: Boss.mp3 od zadavatele (rychlé ostinato ~150 BPM, moll, hutné bicí, žestě a sbor).
Spuštění:  python tools/music/boss_themes.py [boss_id ...]   → game/assets/music/boss_<id>.ogg

Stavba každé skladby (smyčka bez švu):
  úvod (4 takty – nástup bosse v cinematicu: braam, tympány, sbor)
  A  (8 taktů – ostinato smyčců, bicí, bas) → B → A → C → B → A' → přechod
  B  (8 taktů – leitmotiv bosse v žestích / dřevech + sbor)
  C  (8 taktů – zlom: polovina tempa bicích, sbor a variace motivu)
  A' (8 taktů – tutti: motiv v oktávách, protihlas)
  přechod (4 takty – návrat na začátek)
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import orchestra as o  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "game", "assets", "music")

SCALES = {
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "harmonic": [0, 2, 3, 5, 7, 8, 11],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
}

# Každý boss: tónika (MIDI), stupnice, tempo, akordy (stupně 1–7 po taktech, opakují se), leitmotiv
# [(stupeň, délka v dobách)] – stupně mohou jít přes oktávu (8 = tónika o oktávu výš), sólový nástroj,
# styl ostinata a bicích, zvláštní barvy.
THEMES: dict[str, dict] = {
    "type_guardian": dict(  # Strážce Typů – první souboj, hrdinský, srozumitelný
        root=50, scale="minor", bpm=142, chords=[1, 6, 3, 7], lead="brass",
        motif=[(1, 1), (5, 1), (4, 0.5), (3, 0.5), (4, 1), (5, 2), (3, 1), (2, 1), (1, 2)],
        ostinato="gallop", drums="march", colors=["anvil"]),
    "two_headed_wolf": dict(  # Dvouhlavý vlk – divoké lesní honění, dvě hlavy = otázka a odpověď dvou rohů
        root=52, scale="dorian", bpm=152, chords=[1, 7, 6, 7], lead="brass",
        motif=[(1, 0.5), (1, 0.5), (3, 1), (5, 1), (4, 1), (3, 0.5), (2, 0.5), (1, 1), (7, 1), (1, 2)],
        ostinato="16ths", drums="tribal", colors=["answer", "flute"]),
    "avalanche_golem": dict(  # Lavinový golem – těžký, kamenný, pomalejší a drtivý
        root=48, scale="minor", bpm=118, chords=[1, 6, 4, 5], lead="brass",
        motif=[(1, 2), (1, 1), (3, 1), (2, 2), (1, 1), (7, 1), (1, 3), (5, 1)],
        ostinato="stomp", drums="taiko", colors=["anvil", "braam_every"]),
    "archivist": dict(  # Archivář – tajemný, hodinový mechanismus, cembalo a sbor
        root=57, scale="harmonic", bpm=132, chords=[1, 4, 5, 1, 6, 4, 5, 5], lead="choir",
        motif=[(5, 1), (6, 0.5), (5, 0.5), (4, 1), (3, 1), (2, 0.5), (3, 0.5), (4, 1), (7, 2)],
        ostinato="arp", drums="clock", colors=["pluck", "bells"]),
    "hydra": dict(  # Hydra – bažina, plazivý chromatický motiv, hluboké bubny
        root=54, scale="phrygian", bpm=136, chords=[1, 2, 1, 7], lead="flute",
        motif=[(1, 1), (2, 0.5), (1, 0.5), (7, 1), (1, 1), (3, 0.5), (2, 0.5), (1, 1), (5, 2)],
        ostinato="3-3-2", drums="tribal", colors=["choir_low"]),
    "dangling_shadow": dict(  # Stín Dangling – temný, šepoty, disonance
        root=47, scale="locrian", bpm=124, chords=[1, 2, 6, 5], lead="strings_high",
        motif=[(1, 1.5), (2, 0.5), (1, 1), (5, 1), (6, 2), (5, 1), (2, 1)],
        ostinato="8ths", drums="sparse", colors=["whisper", "choir_low"]),
    "inheritance_knight": dict(  # Rytíř Dědičnosti – nejvíc středověký: pochod, fanfáry trubek
        root=55, scale="minor", bpm=146, chords=[1, 4, 7, 3, 6, 4, 5, 5], lead="brass",
        motif=[(1, 0.75), (1, 0.25), (1, 0.5), (3, 0.5), (5, 1), (5, 0.75), (4, 0.25), (3, 0.5), (4, 0.5), (5, 2), (8, 2)],
        ostinato="gallop", drums="march", colors=["fanfare", "organ"]),
    "generic_mage": dict(  # Generický mág – arkánní, arpeggia harfy, zvony, sbor
        root=49, scale="harmonic", bpm=150, chords=[1, 6, 4, 5], lead="choir",
        motif=[(1, 1), (3, 1), (5, 1), (8, 1), (7, 0.5), (6, 0.5), (5, 1), (4, 1), (5, 2)],
        ostinato="arp", drums="tribal", colors=["pluck", "bells"]),
    "undefined_behavior": dict(  # Undefined Behavior – finále: celý orchestr, sbor, digitální zádrhele
        root=51, scale="minor", bpm=160, chords=[1, 6, 3, 7, 1, 6, 4, 5], lead="brass",
        motif=[(1, 1), (5, 1), (8, 1), (7, 0.5), (6, 0.5), (5, 1), (6, 1), (4, 1), (5, 1), (3, 1), (2, 1), (1, 2)],
        ostinato="16ths", drums="march", colors=["glitch", "choir_high", "braam_every"]),
}

SECTIONS = [("intro", 4), ("A", 8), ("B", 8), ("A", 8), ("C", 8), ("B", 8), ("A2", 8), ("turn", 4)]


def note(th, degree: int, octave: int = 0) -> int:
    sc = SCALES[th["scale"]]
    d = degree - 1
    return th["root"] + 12 * (octave + d // 7) + sc[d % 7]


def chord(th, degree: int, octave: int = 0) -> list[int]:
    return [note(th, degree + k, octave) for k in (0, 2, 4)]


def compose(boss: str) -> str:
    th = THEMES[boss]
    bars = sum(b for _, b in SECTIONS)
    s = o.Score(th["bpm"], bars, tail=4.5)
    for name, kw in {
        "pad": dict(pan=0.0, reverb=0.45, gain=0.9, width=0.012),
        "bass": dict(pan=0.0, reverb=0.15, gain=1.0),
        "ost": dict(pan=-0.35, reverb=0.3, gain=0.8, width=0.006),
        "ost2": dict(pan=0.35, reverb=0.3, gain=0.55, width=0.006),
        "lead": dict(pan=0.1, reverb=0.45, gain=1.15),
        "lead2": dict(pan=-0.25, reverb=0.45, gain=0.75),
        "choir": dict(pan=0.0, reverb=0.7, gain=1.0, width=0.018),
        "drums": dict(pan=0.0, reverb=0.22, gain=1.0),
        "perc": dict(pan=0.3, reverb=0.3, gain=0.7),
        "fx": dict(pan=0.0, reverb=0.55, gain=0.8, width=0.01),
    }.items():
        s.bus(name, **kw)
    beat0 = 0.0
    chords = th["chords"]
    bpb = s.bpb
    for sec, nbars in SECTIONS:
        for bar in range(nbars):
            b0 = beat0 + bar * bpb
            deg = chords[bar % len(chords)]
            _bar(s, th, sec, bar, nbars, b0, deg)
        _section_marks(s, th, sec, beat0, nbars)
        beat0 += nbars * bpb
    wav = os.path.join("/tmp", f"boss_{boss}.wav")
    s.render(wav)
    out = os.path.join(OUT, f"boss_{boss}.ogg")
    o.to_ogg(wav, out)
    return out


def satb(th, deg) -> list[int]:
    """Čtyřhlasý sbor: bas (tónika −1 okt.), tenor (kvinta), alt (tónika), soprán (tercie +1 okt.)."""
    r, third, fifth = chord(th, deg, 0)
    return [r - 12, fifth - 12, r, third + 12 if sec_high(th) else third]


def sec_high(th) -> bool:
    return th["root"] < 54


def _bar(s, th, sec, bar, nbars, b0, deg):
    bpb = s.bpb
    bar_len = s.beat(bpb)
    full = sec in ("A", "B", "A2")
    epic = sec in ("B", "A2")
    colors = th["colors"]
    # --- smyčcový podklad v oktávách + nízké žestě (trombóny) v epických částech
    vel_pad = 0.6 if sec == "intro" else (0.85 if sec != "C" else 0.75)
    for m in chord(th, deg, -1):
        s.add("pad", b0, o.strings(m, bar_len * 0.98, vel_pad, bright=0.7, attack=0.3 if sec != "A2" else 0.12))
    if epic or sec == "intro":
        for m in chord(th, deg, -2)[:2]:
            s.add("pad", b0, o.brass(m, bar_len * 0.95, 0.55 if sec == "intro" else 0.7, bright=0.6))
    if epic or sec == "C":   # vysoké smyčcové tremolo
        for m in chord(th, deg, 1)[::2]:
            s.add("ost2", b0, o.tremolo(m, bar_len * 0.98, 0.8 if epic else 0.6))
    bass_m = note(th, deg, -2)
    if sec == "intro":
        s.add("bass", b0, o.strings(bass_m, bar_len, 1.0, bright=0.6, attack=0.5))
        s.add("bass", b0, o.brass(bass_m - 12, bar_len, 0.6, bright=0.5))
    else:
        for k in range(bpb * 2):  # osminový bas (kontrabasy) + zdvojení
            if th["ostinato"] == "stomp" and k % 2:
                continue
            s.add("bass", b0 + k * 0.5, o.spiccato(bass_m + (12 if (k % 4 == 3 and full) else 0), s.beat(0.45), 0.95, bright=0.7))
            if k % 4 == 0:
                s.add("bass", b0 + k * 0.5, o.spiccato(bass_m - 12, s.beat(0.9), 0.8, bright=0.5))
    # --- ostinato
    if sec != "intro":
        _ostinato(s, th, b0, deg, sec)
    # --- žesťové údery v A (sforzanda na akcentech)
    if sec in ("A", "A2"):
        ch = chord(th, deg, 0)
        for off in ((0, 2.5) if bar % 2 == 0 else (0, 1.5, 3)):
            for m in (ch[0] - 12, ch[1] - 12, ch[0]):
                s.add("lead2", b0 + off, o.brass_stab(m, 0.75))
    # --- bicí
    _drums(s, th, sec, bar, nbars, b0)
    # --- melodie (leitmotiv) v B, A2, variace v C
    if sec in ("B", "A2", "C"):
        phrase_bar = bar % 4
        if phrase_bar in (0, 2):
            _motif(s, th, sec, b0, answer=(phrase_bar == 2))
    # --- sbor: čtyřhlas v B, C, A2 a úvodu; skandování v A
    if sec in ("B", "C", "A2", "intro"):
        vel = 0.6 if sec == "intro" else (0.95 if epic else 0.85)
        for m in satb(th, deg):
            s.add("choir", b0, o.choir(m, bar_len * 0.97, vel))
    if sec == "A" and bar % 2 == 1:
        for m in satb(th, deg)[1:3]:
            for off in (0, 0.75, 1.5):
                s.add("choir", b0 + 2 + off, o.chant(m, s.beat(0.5), 0.8))
    # --- zvláštní barvy
    if "pluck" in colors and sec in ("A", "B", "C", "A2"):
        ch = chord(th, deg, 1)
        seq = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1]] * 2
        step = bpb / 8
        for k in range(8):
            s.add("ost2", b0 + k * step, o.pluck(seq[k], s.beat(step), 0.7, bright=0.65))
    if "bells" in colors and bar % 2 == 0 and sec in ("intro", "B", "A2"):
        s.add("fx", b0, o.bell(note(th, deg, 1), 1.0, 0.8))
    if "anvil" in colors and sec in ("A", "A2") and bar % 2 == 1:
        s.add("perc", b0 + 3, o.anvil(0.9))
    if "whisper" in colors and bar % 4 == 0:
        s.add("fx", b0, o.whisper(s.beat(bpb * 3), 0.9))
    if "glitch" in colors and sec in ("A", "A2", "C") and bar % 4 == 3:
        s.add("fx", b0 + 2.5, o.glitch(note(th, deg, 1), s.beat(1.5), 0.9))
    if "organ" in colors and sec in ("C", "A2"):
        for m in chord(th, deg, 0):
            s.add("pad", b0, o.organ(m, bar_len * 0.95, 0.7))
    if "flute" in colors and sec == "C" and bar % 2 == 1:
        s.add("lead2", b0 + 2, o.flute(note(th, deg + 4, 1), s.beat(2), 0.7))


def _ostinato(s, th, b0, deg, sec):
    style = th["ostinato"]
    ch = chord(th, deg, 0)
    vel = 0.75 if sec == "C" else 1.0
    if style == "gallop":
        pattern = [(0, 0.5), (0.5, 0.25), (0.75, 0.25)] * 1
        for beat in range(s.bpb):
            for off, ln in pattern:
                m = ch[0] if off == 0 else ch[(beat + 1) % 3]
                s.add("ost", b0 + beat + off, o.spiccato(m, s.beat(ln), vel))
    elif style == "16ths":
        seq = [ch[0], ch[0], ch[1], ch[0], ch[2], ch[0], ch[1], ch[0]]
        for k in range(s.bpb * 4):
            s.add("ost", b0 + k * 0.25, o.spiccato(seq[k % 8], s.beat(0.25), vel * (1.0 if k % 4 == 0 else 0.7)))
    elif style == "8ths":
        seq = [ch[0], ch[1], ch[0], ch[2]]
        for k in range(s.bpb * 2):
            s.add("ost", b0 + k * 0.5, o.spiccato(seq[k % 4], s.beat(0.5), vel * 0.85, bright=0.8))
    elif style == "3-3-2":
        for off in (0, 1.5, 3.0):
            s.add("ost", b0 + off, o.spiccato(ch[0], s.beat(0.75), vel))
            s.add("ost", b0 + off + 0.75, o.spiccato(ch[1], s.beat(0.5), vel * 0.7))
    elif style == "stomp":
        for off in (0, 0.75, 2.0, 2.75):
            s.add("ost", b0 + off, o.spiccato(ch[0] - 12, s.beat(0.6), vel * 1.1, bright=0.7))
            s.add("ost2", b0 + off, o.spiccato(ch[0], s.beat(0.6), vel * 0.8, bright=0.7))
    elif style == "arp":
        seq = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[2], ch[1]]
        for k in range(s.bpb * 2):
            s.add("ost", b0 + k * 0.5, o.spiccato(seq[k % 8], s.beat(0.5), vel * 0.8, bright=0.9))


def _taiko_ens(s, at, vel, pitch):
    """Soubor taiko bubnů – tři nástroje mírně rozhozené v čase a výšce."""
    s.add("drums", at, o.taiko(vel, pitch))
    s.add("drums", at + 0.012, o.taiko(vel * 0.8, pitch * 0.82))
    s.add("perc", at + 0.02, o.taiko(vel * 0.5, pitch * 1.35))


def _drums(s, th, sec, bar, nbars, b0):
    style = th["drums"]
    last = bar == nbars - 1
    low = 44 if style == "taiko" else 50
    if sec == "intro":
        s.add("drums", b0, o.timpani(note(th, 1, -2), 1.0))
        _taiko_ens(s, b0, 1.0, low)
        if bar >= nbars - 2:   # víření tympánů a taiko do nástupu
            for k in range(8):
                s.add("drums", b0 + 2 + k * 0.25, o.timpani(note(th, 1, -2), 0.3 + 0.09 * k))
            if last:
                for k in range(8):
                    _taiko_ens(s, b0 + 2 + k * 0.25, 0.35 + 0.08 * k, low + 6)
        return
    half = sec == "C"
    if sec in ("A", "B", "A2"):
        for k in range(s.bpb * 4):
            s.add("perc", b0 + k * 0.25, o.shaker(1.0 if k % 2 == 0 else 0.6))
    if half:
        _taiko_ens(s, b0, 1.0, low)
        _taiko_ens(s, b0 + 2.5 if bar % 2 else b0 + 2, 0.8, low)
    elif style in ("march", "tribal", "taiko"):
        hits = [0, 1.5, 2, 3] if style != "taiko" else [0, 0.75, 2, 2.75]
        for h in hits:
            _taiko_ens(s, b0 + h, 1.0 if h == 0 else 0.8, low)
        if style == "march":
            for k in range(8):
                s.add("perc", b0 + k * 0.5, o.snare(0.4 if k % 2 else 0.65, tight=True))
            s.add("perc", b0 + 3.75, o.snare(0.45, tight=True))
        if style == "tribal":
            for k in range(8):
                if k % 3 != 2:
                    s.add("perc", b0 + k * 0.5, o.frame_drum(0.75 if k % 2 == 0 else 0.5))
    elif style == "clock":
        _taiko_ens(s, b0, 0.9, 56)
        _taiko_ens(s, b0 + 2, 0.7, 56)
        for k in range(16):
            s.add("perc", b0 + k * 0.25, o.snare(0.18 if k % 4 else 0.3, tight=True))
    elif style == "sparse":
        _taiko_ens(s, b0, 1.0, 42)
        _taiko_ens(s, b0 + 2.5, 0.7, 42)
    if bar % 4 == 0:
        s.add("drums", b0, o.timpani(note(th, 1, -2), 0.9))
    if last:   # bubnová gradace do další části – šestnáctiny s crescendem
        for k in range(8):
            _taiko_ens(s, b0 + 2 + k * 0.25, 0.4 + 0.08 * k, low + 8)


def _motif(s, th, sec, b0, answer=False):
    lead = th["lead"]
    octave = 0 if lead in ("brass", "choir") else 1
    if sec == "C":
        octave += 1 if lead != "flute" else 0
    t = 0.0
    motif = th["motif"]
    for i, (deg, ln) in enumerate(motif):
        if t >= 8:
            break
        d = deg + (2 if answer and i >= len(motif) // 2 and "answer" not in th["colors"] else 0)
        m = note(th, d, octave)
        dur = s.beat(min(ln, 8 - t) * 0.95)
        vel = 0.95 if sec != "C" else 0.75
        sig = {"brass": lambda: o.brass(m, dur, vel), "flute": lambda: o.flute(m, dur, vel),
               "choir": lambda: o.choir(m, dur, vel * 1.1),
               "strings_high": lambda: o.strings(m + 12, dur, vel * 1.1, bright=1.0, attack=0.08)}[lead]()
        bus = "lead2" if ("answer" in th["colors"] and answer) else "lead"
        s.add(bus, b0 + t, sig)
        if lead in ("brass", "flute", "strings_high") and sec != "C":   # lesní rohy o oktávu níž
            s.add("lead2", b0 + t, o.brass(m - 12, dur, 0.6))
        if sec == "A2":  # tutti: motiv i v oktávě smyčců a sborem
            s.add("lead2", b0 + t, o.strings(m + 12, dur, 0.7, bright=1.0, attack=0.05))
            s.add("choir", b0 + t, o.choir(m, dur, 0.7))
        if "fanfare" in th["colors"] and sec == "B":
            s.add("lead2", b0 + t, o.brass(note(th, d + 2, octave), dur, 0.6))
        t += ln


def _section_marks(s, th, sec, beat0, nbars):
    end = beat0 + nbars * s.bpb
    if sec == "intro":
        s.add("fx", beat0, o.epic_hit(1.0))
        s.add("fx", beat0, o.braam(note(th, 1, -1), s.beat(6), 1.0))
        s.add("fx", beat0 + 8, o.epic_hit(0.9))
        s.add("fx", beat0 + 8, o.braam(note(th, 6 if th["scale"] != "phrygian" else 2, -1), s.beat(6), 0.95))
        s.add("fx", end - 8, o.riser(s.beat(8), 1.0))
        s.add("fx", end - 4, o.cymbal_swell(s.beat(4), 1.0))
    elif sec in ("A", "B", "A2"):
        s.add("fx", beat0, o.crash(1.0))
        s.add("fx", beat0, o.epic_hit(0.9 if sec != "A2" else 1.0))
        if "braam_every" in th["colors"] or sec != "A":
            s.add("fx", beat0, o.braam(note(th, 1, -1), s.beat(3), 0.8))
        s.add("fx", end - 8, o.riser(s.beat(8), 0.8))
        s.add("fx", end - 2, o.cymbal_swell(s.beat(2), 0.9))
    elif sec == "C":
        s.add("fx", beat0, o.crash(0.7))
        s.add("fx", beat0, o.braam(note(th, 6, -1), s.beat(6), 0.7))
        s.add("fx", end - 8, o.riser(s.beat(8), 1.0))
        s.add("fx", end - 4, o.cymbal_swell(s.beat(4), 1.0))
    elif sec == "turn":
        s.add("fx", beat0, o.epic_hit(0.8))
        s.add("fx", end - 8, o.riser(s.beat(8), 0.9))
        s.add("fx", end - 4, o.cymbal_swell(s.beat(4), 0.9))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for boss in (sys.argv[1:] or list(THEMES)):
        print(compose(boss))

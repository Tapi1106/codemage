"""Hudba regionů CodeMage (D-195) – klidnější středověké skladby k průzkumu, stejný nástrojový svět jako bossové.

Spuštění:  python tools/music/region_themes.py [region ...]   → game/assets/music/<region>.ogg

Stavba (smyčka bez švu, ~2–2,5 min):
  úvod (4 takty: prodleva a loutna)  → A (8: loutna, smyčce, bas) → B (8: melodie v hlavním nástroji)
  → A' (8: melodie ve smyčcích, lehké bubny) → C (8: zklidnění, druhý nástroj) → B' (8: plné obsazení)
  → přechod (4)
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import orchestra as o  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "game", "assets", "music")

SCALES = {
    "ionian": [0, 2, 4, 5, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "harmonic": [0, 2, 3, 5, 7, 8, 11],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
}

# motiv = dvoutaktová fráze [(stupeň, doby)], odpověď = druhá fráze; lead/lead2 = nástroje;
# accomp = styl doprovodu loutny; drums = none | frame | march | pulse; colors = zvláštní barvy
THEMES: dict[str, dict] = {
    "village": dict(  # Vesnice Proměnných – vlídná, tanečná (3/4 by bylo moc; lehký houpavý 4/4)
        root=62, scale="ionian", bpm=96, chords=[1, 5, 6, 4], lead="flute", lead2="pluck_hi",
        motif=[(5, 1), (6, 0.5), (5, 0.5), (3, 1), (1, 1), (2, 1), (3, 0.5), (4, 0.5), (5, 2)],
        answer=[(6, 1), (5, 0.5), (4, 0.5), (3, 1), (2, 1), (3, 1), (2, 1), (1, 2)],
        accomp="dance", drums="frame", colors=["shaker", "bells_soft"]),
    "forest": dict(  # Les Podmínek – tajemný, ale přátelský; flétna nad loutnou
        root=57, scale="dorian", bpm=88, chords=[1, 7, 4, 1, 6, 7, 1, 1], lead="flute", lead2="strings",
        motif=[(1, 1), (3, 1), (5, 1.5), (4, 0.5), (3, 1), (2, 1), (1, 2)],
        answer=[(5, 1), (6, 1), (7, 1), (6, 0.5), (5, 0.5), (4, 1), (3, 1), (2, 2)],
        accomp="arp", drums="frame", colors=["birds"]),
    "mountains": dict(  # Smyčkové hory – široké, rohy přes údolí
        root=55, scale="mixolydian", bpm=84, chords=[1, 7, 4, 1], lead="horn", lead2="flute",
        motif=[(1, 1.5), (5, 0.5), (5, 2), (6, 1), (5, 1), (4, 1), (5, 1)],
        answer=[(4, 1.5), (3, 0.5), (2, 1), (1, 1), (7, 1), (1, 1), (2, 2)],
        accomp="broad", drums="march", colors=["timp"]),
    "swamp": dict(  # Bažina Polí – mlhavá, plíživá, nízká loutna a šepot
        root=52, scale="phrygian", bpm=76, chords=[1, 2, 1, 7], lead="strings_low", lead2="flute",
        motif=[(1, 1), (2, 1), (1, 1), (7, 1), (1, 2), (3, 1), (2, 1)],
        answer=[(5, 1), (4, 0.5), (3, 0.5), (2, 1), (1, 1), (2, 2), (1, 2)],
        accomp="sparse", drums="pulse", colors=["drone", "whisper"]),
    "tower": dict(  # Věž Šablon – arkánní, zvony a harfa, „mechanismus“
        root=57, scale="harmonic", bpm=100, chords=[1, 6, 4, 5], lead="bell", lead2="choir",
        motif=[(1, 1), (3, 1), (5, 1), (7, 1), (8, 2), (7, 1), (5, 1)],
        answer=[(6, 1), (5, 1), (4, 1), (3, 1), (2, 1), (3, 1), (7, 2)],
        accomp="arp", drums="none", colors=["clock", "choir_pad"]),
    "abyss": dict(  # Propast Ukazatelů – temná, hluboká, ozvěny
        root=50, scale="locrian", bpm=70, chords=[1, 2, 6, 5], lead="strings_low", lead2="choir",
        motif=[(1, 2), (2, 1), (1, 1), (5, 2), (4, 2)],
        answer=[(6, 2), (5, 1), (3, 1), (2, 2), (1, 2)],
        accomp="sparse", drums="pulse", colors=["drone", "whisper", "choir_pad"]),
    "core": dict(  # Jádro – poslední region, napjatý tep, blízko finále
        root=51, scale="minor", bpm=118, chords=[1, 6, 3, 7], lead="strings", lead2="horn",
        motif=[(1, 1), (5, 1), (4, 0.5), (3, 0.5), (2, 1), (3, 1), (1, 1), (7, 2)],
        answer=[(3, 1), (4, 1), (5, 1), (6, 0.5), (5, 0.5), (4, 1), (3, 1), (2, 2)],
        accomp="pulse", drums="march", colors=["choir_pad", "timp"]),
    "council": dict(  # Rada / Citadela – vznešená, varhany a fanfára
        root=55, scale="ionian", bpm=80, chords=[1, 4, 5, 1, 6, 4, 5, 5], lead="horn", lead2="organ",
        motif=[(1, 1), (3, 1), (5, 2), (6, 1), (5, 1), (4, 1), (3, 1)],
        answer=[(2, 1), (3, 1), (4, 2), (3, 1), (2, 1), (1, 2)],
        accomp="broad", drums="march", colors=["organ_pad", "bells_soft"]),
    "workshop": dict(  # Kovárna / Dílna – rytmická, kovadlina do taktu
        root=53, scale="dorian", bpm=104, chords=[1, 4, 1, 7], lead="pluck_hi", lead2="flute",
        motif=[(1, 0.5), (1, 0.5), (3, 1), (4, 1), (5, 1), (4, 0.5), (3, 0.5), (2, 1), (1, 2)],
        answer=[(5, 0.5), (5, 0.5), (6, 1), (5, 1), (4, 1), (3, 1), (2, 1), (1, 2)],
        accomp="dance", drums="frame", colors=["anvil"]),
}

SECTIONS = [("intro", 4), ("A", 8), ("B", 8), ("A2", 8), ("C", 8), ("B2", 8), ("turn", 4)]


def note(th, degree: float, octave: int = 0) -> int:
    sc = SCALES[th["scale"]]
    d = int(degree) - 1
    return th["root"] + 12 * (octave + d // 7) + sc[d % 7]


def chord(th, degree: int, octave: int = 0) -> list[int]:
    return [note(th, degree + k, octave) for k in (0, 2, 4)]


def _voice(kind: str, m: int, dur: float, vel: float):
    if kind == "flute":
        return o.flute(m + 12, dur, vel)
    if kind == "horn":
        return o.brass(m, dur, vel * 0.8, bright=0.55)
    if kind == "strings":
        return o.strings(m, dur, vel * 1.1, bright=0.75, attack=0.12)
    if kind == "strings_low":
        return o.strings(m - 12, dur, vel * 1.2, bright=0.6, attack=0.2)
    if kind == "bell":
        return o.bell(m + 12, dur, vel * 1.2)
    if kind == "choir":
        return o.choir(m, dur, vel * 1.1)
    if kind == "organ":
        return o.organ(m, dur, vel * 1.2)
    if kind == "pluck_hi":
        return o.pluck(m + 12, dur, vel, bright=0.6)
    return o.pluck(m, dur, vel)


def compose(region: str) -> str:
    th = THEMES[region]
    bars = sum(b for _, b in SECTIONS)
    s = o.Score(th["bpm"], bars, tail=5.0)
    for name, kw in {
        "pad": dict(pan=0.0, reverb=0.55, gain=0.7, width=0.014),
        "bass": dict(pan=0.0, reverb=0.2, gain=0.85),
        "lute": dict(pan=-0.3, reverb=0.35, gain=0.95, width=0.006),
        "lead": dict(pan=0.15, reverb=0.5, gain=1.1),
        "lead2": dict(pan=-0.2, reverb=0.5, gain=0.8),
        "drums": dict(pan=0.0, reverb=0.25, gain=0.7),
        "fx": dict(pan=0.25, reverb=0.65, gain=0.7, width=0.01),
    }.items():
        s.bus(name, **kw)
    beat0 = 0.0
    for sec, nbars in SECTIONS:
        for bar in range(nbars):
            b0 = beat0 + bar * s.bpb
            deg = th["chords"][bar % len(th["chords"])]
            _bar(s, th, sec, bar, b0, deg)
        beat0 += nbars * s.bpb
    wav = os.path.join("/tmp", f"region_{region}.wav")
    s.render(wav, reverb_seconds=3.6, target_rms=0.16)
    out = os.path.join(OUT, f"{region}.ogg")
    o.to_ogg(wav, out)
    return out


def _bar(s, th, sec, bar, b0, deg):
    bpb = s.bpb
    bar_len = s.beat(bpb)
    colors = th["colors"]
    quiet = sec in ("intro", "C", "turn")
    # podklad smyčců
    vel_pad = 0.45 if quiet else 0.6
    for m in chord(th, deg, -1):
        s.add("pad", b0, o.strings(m, bar_len * 0.98, vel_pad, bright=0.55, attack=0.6))
    if "organ_pad" in colors and sec in ("B", "B2", "C"):
        for m in chord(th, deg, 0):
            s.add("pad", b0, o.organ(m, bar_len * 0.95, 0.55))
    if "choir_pad" in colors and sec in ("intro", "B2", "C"):
        for m in chord(th, deg, 0)[:2]:
            s.add("pad", b0, o.choir(m, bar_len * 0.97, 0.55))
    if "drone" in colors:
        s.add("bass", b0, o.strings(note(th, 1, -2), bar_len, 0.55, bright=0.4, attack=0.8))
    # bas
    bass_m = note(th, deg, -2)
    if sec == "intro":
        s.add("bass", b0, o.pluck(bass_m, bar_len, 0.8, bright=0.3))
    else:
        for off in ((0, 2) if th["accomp"] != "pulse" else (0, 1, 2, 3)):
            s.add("bass", b0 + off, o.pluck(bass_m, s.beat(1.8), 0.9 if off == 0 else 0.7, bright=0.35))
    # loutna
    _lute(s, th, sec, b0, deg)
    # bicí
    _drums(s, th, sec, bar, b0)
    # melodie
    phrase = bar % 4
    if sec in ("B", "B2", "A2") and phrase in (0, 2):
        motif = th["motif"] if phrase == 0 else th["answer"]
        kind = th["lead"] if sec != "A2" else ("strings" if th["lead"] != "strings" else "flute")
        _phrase(s, th, "lead", kind, motif, b0, 0.9 if sec != "B2" else 1.0)
        if sec == "B2":
            _phrase(s, th, "lead2", th["lead2"], motif, b0, 0.55, octave=-1)
    if sec == "C" and phrase == 0:
        _phrase(s, th, "lead2", th["lead2"], th["answer"], b0, 0.7)
    # barvy
    if "bells_soft" in colors and bar % 4 == 0 and sec in ("intro", "B", "B2"):
        s.add("fx", b0, o.bell(note(th, 1, 1), 1.5, 0.45))
    if "clock" in colors and sec != "intro":
        for k in range(bpb * 2):
            s.add("fx", b0 + k * 0.5, o.pluck(note(th, 5 if k % 2 else 1, 2), s.beat(0.25), 0.25, bright=0.9))
    if "whisper" in colors and bar % 4 == 1:
        s.add("fx", b0, o.whisper(s.beat(bpb * 2), 0.5))
    if "birds" in colors and bar % 2 == 1 and sec != "turn":
        for k, d in enumerate((5, 6, 5, 8)):
            s.add("fx", b0 + 2.5 + k * 0.125, o.flute(note(th, d, 2), s.beat(0.1), 0.25))
    if "anvil" in colors and sec in ("A", "A2", "B2"):
        s.add("drums", b0 + 1, o.anvil(0.45))
        s.add("drums", b0 + 3, o.anvil(0.35))
    if "timp" in colors and bar % 4 == 3 and sec in ("A2", "B2"):
        s.add("drums", b0 + 3, o.timpani(note(th, 1, -2), 0.7))


def _lute(s, th, sec, b0, deg):
    if sec == "turn" and False:
        return
    ch = chord(th, deg, 0)
    style = th["accomp"]
    vel = 0.55 if sec in ("intro", "C") else 0.75
    if style == "arp":
        seq = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[2], ch[1]]
        for k in range(8):
            s.add("lute", b0 + k * 0.5, o.pluck(seq[k], s.beat(0.6), vel * (1.0 if k % 4 == 0 else 0.75), bright=0.5))
    elif style == "dance":
        for off, m in ((0, ch[0] - 12), (1, ch[1]), (1.5, ch[2]), (2, ch[0] - 12), (3, ch[1]), (3.5, ch[2])):
            s.add("lute", b0 + off, o.pluck(m, s.beat(0.5), vel * (1.0 if off in (0, 2) else 0.7), bright=0.55))
    elif style == "broad":
        for k, m in enumerate(ch):
            s.add("lute", b0 + k * 0.08, o.pluck(m, s.beat(3.5), vel, bright=0.45))
        s.add("lute", b0 + 2, o.pluck(ch[2] + 12, s.beat(1.5), vel * 0.6, bright=0.5))
    elif style == "pulse":
        for k in range(8):
            s.add("lute", b0 + k * 0.5, o.spiccato(ch[0] if k % 2 == 0 else ch[1], s.beat(0.4), vel * 0.7, bright=0.7))
    else:  # sparse
        s.add("lute", b0, o.pluck(ch[0], s.beat(2), vel, bright=0.35))
        s.add("lute", b0 + 2.5, o.pluck(ch[2], s.beat(1.5), vel * 0.7, bright=0.35))


def _drums(s, th, sec, bar, b0):
    style = th["drums"]
    if style == "none" or sec == "intro":
        return
    soft = 0.6 if sec in ("C", "turn") else 1.0
    if style == "frame":
        for off, v in ((0, 1.0), (1.5, 0.6), (2, 0.85), (3.5, 0.5)):
            s.add("drums", b0 + off, o.frame_drum(v * soft * 0.8))
        if "shaker" in th["colors"]:
            for k in range(8):
                s.add("drums", b0 + k * 0.5, o.shaker(0.6 if k % 2 else 0.35))
    elif style == "march":
        s.add("drums", b0, o.frame_drum(0.9 * soft))
        for off in (1, 3):
            s.add("drums", b0 + off, o.snare(0.35 * soft, tight=True))
        if bar % 2 == 1:
            s.add("drums", b0 + 3.5, o.snare(0.25 * soft, tight=True))
    elif style == "pulse":
        s.add("drums", b0, o.frame_drum(0.7 * soft))
        s.add("drums", b0 + 2, o.frame_drum(0.45 * soft))


def _phrase(s, th, bus, kind, motif, b0, vel, octave=0):
    t = 0.0
    for deg, ln in motif:
        m = note(th, deg, octave)
        s.add(bus, b0 + t, _voice(kind, m, s.beat(ln * 0.95), vel))
        t += ln


if __name__ == "__main__":
    names = sys.argv[1:] or list(THEMES)
    for n in names:
        print("hotovo:", compose(n))

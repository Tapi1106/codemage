"""Procedurální středověké chiptune (loutna = Karplus-Strong, flétna = sinus s vibratem) a SFX.

Výstup: 16bit mono WAV 22 050 Hz do game/assets/audio/. Vše deterministické (seedy), vlastní skladby.
"""
from __future__ import annotations

import math
import struct
import wave

import numpy as np

from common import out

SR = 22050


def write_wav(rel: str, data: np.ndarray) -> str:
    data = np.clip(data, -1.0, 1.0)
    pcm = (data * 32000).astype("<i2")
    with wave.open(str(out(rel)), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return rel


def note_freq(n: str) -> float:
    """'D4', 'F#3', 'Bb4' → Hz."""
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    semi = names[n[0]]
    i = 1
    if n[i] == "#":
        semi += 1
        i += 1
    elif n[i] == "b":
        semi -= 1
        i += 1
    octave = int(n[i:])
    midi = 12 * (octave + 1) + semi
    return 440.0 * 2 ** ((midi - 69) / 12)


def env(n: int, attack: float, release: float) -> np.ndarray:
    e = np.ones(n)
    a = max(1, int(attack * SR))
    r = max(1, int(release * SR))
    e[:a] = np.linspace(0, 1, a)
    e[-r:] *= np.linspace(1, 0, r)
    return e


def lute(freq: float, dur: float, seed: int = 0, bright: float = 0.5) -> np.ndarray:
    """Karplus-Strong drnkaná struna (loutna)."""
    n = int(dur * SR)
    period = max(2, int(SR / freq))
    rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, period)
    out_ = np.zeros(n)
    decay = 0.994 + 0.004 * (1.0 - bright)
    for i in range(n):
        k = i % period
        out_[i] = buf[k]
        buf[k] = decay * 0.5 * (buf[k] + buf[(k + 1) % period])
    return out_ * env(n, 0.002, min(0.08, dur / 3)) * 0.6


def flute(freq: float, dur: float, seed: int = 0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * math.pi * 5.2 * t) * np.clip(t * 3, 0, 1)
    phase = 2 * math.pi * freq * np.cumsum(vib) / SR
    tone = np.sin(phase) + 0.18 * np.sin(2 * phase) + 0.06 * np.sin(3 * phase)
    rng = np.random.default_rng(seed)
    breath = rng.normal(0, 1, n) * 0.04
    return (tone + breath) * env(n, 0.05, min(0.12, dur / 3)) * 0.32


def drum(dur: float = 0.25, pitch: float = 70.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = pitch * (1 + 2.5 * np.exp(-t * 30))
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.8


def drone(freq: float, dur: float) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * math.pi * freq * t) + 0.5 * np.sin(2 * math.pi * freq * 1.5 * t)
    return s * 0.08 * env(n, 1.0, 1.0)


def mix_at(track: np.ndarray, sound: np.ndarray, start: float) -> None:
    i = int(start * SR)
    j = min(len(track), i + len(sound))
    if i < len(track):
        track[i:j] += sound[: j - i]


def compose(melody: list[tuple[str, float]], chords: list[list[str]], beat: float, bars: int, beats_per_bar: int,
            seed: int, with_drum: bool = False, drone_note: str | None = None, arp_pattern=(0, 1, 2, 1)) -> np.ndarray:
    total = bars * beats_per_bar * beat
    track = np.zeros(int(total * SR) + SR)
    # loutna: arpeggio akordů
    for bar in range(bars):
        chord = chords[bar % len(chords)]
        for b in range(beats_per_bar):
            idx = arp_pattern[b % len(arp_pattern)]
            f = note_freq(chord[idx % len(chord)])
            mix_at(track, lute(f, beat * 1.6, seed + bar * 7 + b), (bar * beats_per_bar + b) * beat)
    # flétna: melodie (délky v dobách, '-' = pauza)
    t = 0.0
    for k, (n, length) in enumerate(melody):
        if n != "-":
            mix_at(track, flute(note_freq(n), length * beat * 0.95, seed + k), t)
        t += length * beat
        if t >= total:
            break
    if with_drum:
        for b in range(bars * beats_per_bar):
            if b % 2 == 0:
                mix_at(track, drum(0.3, 60), b * beat)
            elif b % 4 == 3:
                mix_at(track, drum(0.15, 140) * 0.5, b * beat)
    if drone_note:
        mix_at(track, drone(note_freq(drone_note), total), 0.0)
    track = track[: int(total * SR)]
    return track / max(1e-6, np.max(np.abs(track))) * 0.8


def village_theme() -> np.ndarray:
    """D dorská, živý „jig“ ve 6/8 – tržiště a slunce."""
    chords = [["D3", "A3", "D4"], ["C3", "G3", "C4"], ["D3", "A3", "F4"], ["A2", "E3", "A3"]]
    mel = [("A4", 1), ("B4", 0.5), ("C5", 0.5), ("D5", 1), ("C5", 1), ("A4", 1), ("G4", 1),
           ("A4", 1.5), ("F4", 0.5), ("E4", 1), ("D4", 2), ("-", 1),
           ("F4", 1), ("G4", 1), ("A4", 1), ("C5", 1), ("B4", 1), ("A4", 1),
           ("G4", 1), ("E4", 1), ("C4", 1), ("D4", 3)]
    return compose(mel * 2, chords, 0.32, 16, 6, 11, arp_pattern=(0, 1, 2, 1, 2, 1))


def forest_theme() -> np.ndarray:
    """A moll, pomalá a tajemná – flétna nad bordunem."""
    chords = [["A2", "E3", "C4"], ["G2", "D3", "B3"], ["F2", "C3", "A3"], ["E2", "B2", "G#3"]]
    mel = [("E5", 2), ("D5", 1), ("C5", 1), ("B4", 2), ("A4", 2), ("-", 1), ("C5", 1), ("B4", 1), ("G4", 1),
           ("A4", 4), ("E4", 2), ("G4", 1), ("A4", 1), ("B4", 3), ("G#4", 1), ("A4", 4)]
    return compose(mel * 2, chords, 0.5, 12, 4, 23, drone_note="A2", arp_pattern=(0, 2, 1, 2))


def boss_theme() -> np.ndarray:
    """E frygická, rychlé ostinato loutny + buben."""
    chords = [["E3", "B3", "E4"], ["F3", "C4", "F4"], ["E3", "B3", "G4"], ["D3", "A3", "F4"]]
    mel = [("E5", 0.5), ("F5", 0.5), ("E5", 0.5), ("D5", 0.5), ("C5", 1), ("B4", 1), ("-", 0.5), ("B4", 0.5),
           ("C5", 0.5), ("D5", 0.5), ("E5", 2), ("G5", 1), ("F5", 1), ("E5", 1), ("D5", 1), ("E5", 2)]
    return compose(mel * 3, chords, 0.24, 16, 4, 37, with_drum=True, arp_pattern=(0, 1, 2, 1))


def softened_loop(track: np.ndarray) -> np.ndarray:
    """Jemné okraje omezí lupnutí při přechodu na první vzorek smyčky."""
    count = int(0.012 * SR)
    ramp = np.linspace(0, 1, count)
    track[:count] *= ramp
    track[-count:] *= ramp[::-1]
    return track


def mountains_theme() -> np.ndarray:
    """Pomalé ozvěny flétny a otevřené kvinty v horách."""
    chords = [["D3", "A3", "D4"], ["G2", "D3", "A3"], ["F3", "C4", "G4"], ["A2", "E3", "D4"]]
    melody = [
        ("A4", 2), ("D5", 2), ("F5", 1), ("E5", 2), ("D5", 1),
        ("C5", 2), ("A4", 2), ("G4", 1), ("A4", 2), ("-", 1),
        ("D5", 2), ("E5", 1), ("F5", 1), ("A5", 2), ("F5", 2),
        ("E5", 2), ("C5", 2), ("D5", 3), ("-", 1),
    ]
    return compose(melody * 2, chords, 0.63, 16, 4, 53, arp_pattern=(0, 2, 1, 2))


def workshop_theme() -> np.ndarray:
    """Krok loutny a bubnu pro dílny druhého dějství."""
    chords = [["G2", "D3", "G3"], ["C3", "G3", "E4"], ["E3", "B3", "G4"], ["D3", "A3", "F#4"]]
    melody = [
        ("G4", 1), ("B4", 0.5), ("D5", 0.5), ("B4", 1), ("G4", 1),
        ("A4", 1), ("C5", 1), ("E5", 1), ("C5", 1),
        ("B4", 1), ("D5", 1), ("G5", 1), ("D5", 1),
        ("F#5", 1), ("E5", 0.5), ("D5", 0.5), ("A4", 1), ("-", 1),
    ]
    return compose(melody * 4, chords, 0.4, 16, 4, 71, with_drum=True)


def council_theme() -> np.ndarray:
    """Slavnostní varianta pro Síň Mistrů."""
    chords = [["C3", "G3", "C4"], ["A2", "E3", "C4"], ["F3", "C4", "A4"], ["G2", "D3", "B3"]]
    melody = [
        ("C5", 1.5), ("E5", 0.5), ("G5", 2), ("A5", 1), ("G5", 1), ("E5", 2),
        ("F5", 1), ("A5", 1), ("G5", 2), ("D5", 1), ("B4", 1), ("C5", 2),
        ("E5", 1), ("G5", 1), ("C6", 2), ("A5", 1), ("G5", 1), ("E5", 2),
        ("F5", 1), ("E5", 1), ("D5", 2), ("B4", 1), ("D5", 1), ("C5", 2),
    ]
    return compose(melody * 2, chords, 0.46, 16, 4, 97, arp_pattern=(0, 1, 2, 2))


# ---------------------------------------------------------------- SFX

def noise(n: int, seed: int) -> np.ndarray:
    return np.random.default_rng(seed).uniform(-1, 1, n)


def lowpass(x: np.ndarray, a: float) -> np.ndarray:
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def sfx_footstep(surface: str, variant: int) -> np.ndarray:
    n = int(0.11 * SR)
    t = np.arange(n) / SR
    if surface == "grass":
        s = lowpass(noise(n, 10 + variant), 0.25) * np.exp(-t * 45) * 1.4
    elif surface == "stone":
        s = noise(n, 20 + variant) * np.exp(-t * 90) * 0.7 + np.sin(2 * math.pi * (900 + 80 * variant) * t) * np.exp(-t * 120) * 0.4
    elif surface == "wood":
        s = np.sin(2 * math.pi * (180 + 15 * variant) * t) * np.exp(-t * 50) + lowpass(noise(n, 30 + variant), 0.3) * np.exp(-t * 60) * 0.6
    else:  # dirt
        s = lowpass(noise(n, 40 + variant), 0.12) * np.exp(-t * 35) * 1.8
    return s * 0.6


def sfx_cast() -> np.ndarray:
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 500 + 1400 * t / 0.35
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.15) * 0.4 + noise(n, 1) * 0.05 * np.exp(-t * 8)


def sfx_fire() -> np.ndarray:
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    return lowpass(noise(n, 2), 0.35) * np.exp(-t * 9) * 1.2


def sfx_hit() -> np.ndarray:
    return drum(0.18, 110) + noise(int(0.18 * SR), 3) * 0.15 * np.exp(-np.arange(int(0.18 * SR)) / SR * 30)


def sfx_death() -> np.ndarray:
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = 600 * np.exp(-t * 4) + 60
    return np.sign(np.sin(2 * math.pi * np.cumsum(f) / SR)) * env(n, 0.005, 0.3) * 0.25


def sfx_chord(notes: list[str], dur: float, seed: int) -> np.ndarray:
    track = np.zeros(int(dur * SR) + SR)
    for i, n in enumerate(notes):
        mix_at(track, lute(note_freq(n), dur, seed + i, bright=0.7), i * 0.06)
    return track[: int(dur * SR)] * 0.6


def sfx_click() -> np.ndarray:
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * math.pi * 1200 * t) * np.exp(-t * 120) * 0.4


def sfx_shatter() -> np.ndarray:
    """Rozbité kouzlo: tříštivý šum + klesající zvonění."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    crack = noise(n, 11) * np.exp(-t * 14) * 0.7
    f = 1800 * np.exp(-t * 2.5) + 220
    ring = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5) * 0.35
    return crack + ring + drum(0.9, 55)[:n] * 0.6


def sfx_level_up() -> np.ndarray:
    return sfx_chord(["C4", "E4", "G4", "C5", "E5"], 1.2, 12)


def sfx_swing() -> np.ndarray:
    """Švih útoku monstra: krátký filtrovaný šum s klesajícím „vzduchem“ (D-124)."""
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    whoosh = lowpass(noise(n, 31), 0.18 + 0.5 * np.exp(-t * 18).mean()) * np.sin(np.pi * t / 0.22) * 1.5
    return whoosh * 0.55


def sfx_charge() -> np.ndarray:
    """Nabíjení silného útoku bosse: stoupající hučení s chvěním a jiskřením (2,4 s)."""
    dur = 2.4
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 70 + 260 * (t / dur) ** 1.6
    hum = np.sin(2 * math.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * math.pi * np.cumsum(f * 2.01) / SR)
    trem = 0.75 + 0.25 * np.sin(2 * math.pi * (6 + 18 * t / dur) * t)
    crackle = noise(n, 41) * (np.random.default_rng(42).random(n) < 0.004 + 0.02 * t / dur) * 0.8
    return (hum * trem * (0.15 + 0.35 * t / dur) + crackle) * env(n, 0.2, 0.05) * 0.6


def sfx_boom() -> np.ndarray:
    """Výstřel nabitého útoku: hluboký úder a třesk."""
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    body = drum(1.1, 48)[:n] * 1.3
    crack = noise(n, 51) * np.exp(-t * 10) * 0.6
    sub = np.sin(2 * math.pi * (40 + 30 * np.exp(-t * 6)) * t) * np.exp(-t * 3) * 0.7
    return (body + crack + sub) * 0.55


def sfx_bell() -> np.ndarray:
    """Úder zvonu: nesouzvučné alikvóty kovu s dlouhým dozvukem (D-149)."""
    dur = 2.2
    n = int(dur * SR)
    t = np.arange(n) / SR
    base = 196.0
    parts = [(0.5, 0.6, 1.2), (1.0, 1.0, 2.2), (1.19, 0.5, 2.8), (1.5, 0.45, 3.5), (2.0, 0.35, 4.5), (2.74, 0.25, 6.0)]
    out_ = sum(a * np.sin(2 * math.pi * base * r * t) * np.exp(-t * d) for r, a, d in parts)
    strike = noise(n, 61) * np.exp(-t * 60) * 0.5
    return (out_ * 0.32 + strike) * env(n, 0.002, 0.2)


def _rx(kind: str) -> np.ndarray:
    """Zvuky reakcí elementů (D-151) – každá rodina reakcí zní jinak, aby šla poznat i v chumlu."""
    rng = np.random.default_rng(sum(map(ord, kind)))
    if kind == "steam":           # syčení páry
        n = int(0.7 * SR); t = np.arange(n) / SR
        return noise(n, 71) * (1 - lowpass(np.ones(n), 0.001)) * np.exp(-t * 3) * 0.5 + noise(n, 72) * np.exp(-t * 4) * 0.25
    if kind == "zap":             # elektrický výboj
        n = int(0.45 * SR); t = np.arange(n) / SR
        saw = ((t * 90) % 1.0) * 2 - 1
        buzz = np.sign(np.sin(2 * math.pi * 55 * t)) * 0.4 + saw * 0.3
        crack = noise(n, 73) * (rng.random(n) < 0.03) * 1.2
        return (buzz * np.exp(-t * 7) + crack * np.exp(-t * 5)) * 0.55
    if kind == "magma":           # hluboký výbuch
        n = int(0.9 * SR); t = np.arange(n) / SR
        return (drum(0.9, 42)[:n] * 1.2 + lowpass(noise(n, 74), 0.05) * np.exp(-t * 4) * 1.5) * 0.5
    if kind == "frost":           # křišťálové tříštění
        n = int(0.8 * SR); t = np.arange(n) / SR
        bells = sum(np.sin(2 * math.pi * f * t) * np.exp(-t * (6 + i)) for i, f in enumerate((1760, 2349, 2960, 3520)))
        return (bells * 0.18 + noise(n, 75) * np.exp(-t * 25) * 0.4) * 0.8
    if kind == "toxic":           # bublání jedu
        n = int(0.8 * SR); t = np.arange(n) / SR
        out_ = np.zeros(n)
        for k in range(9):
            st = int(rng.random() * 0.6 * SR); ln = int(0.07 * SR)
            if st + ln < n:
                tt = np.arange(ln) / SR
                out_[st:st + ln] += np.sin(2 * math.pi * (180 + 500 * tt / 0.07 + rng.random() * 120) * tt) * np.exp(-tt * 30)
        return out_ * 0.45
    if kind == "thunder":         # hrom
        n = int(1.2 * SR); t = np.arange(n) / SR
        return (noise(n, 76) * np.exp(-t * 30) * 0.8 + lowpass(noise(n, 77), 0.02) * np.exp(-t * 2.2) * 3.0) * 0.5
    if kind == "radiant":         # zářivý akord
        return sfx_chord(["A5", "C#6", "E6", "A6"], 0.8, 78) * 0.7
    # void – obrácené nasátí
    n = int(0.7 * SR); t = np.arange(n) / SR
    sweep = np.sin(2 * math.pi * np.cumsum(400 - 340 * t / 0.7) / SR)
    return (sweep * (t / 0.7) ** 2 + lowpass(noise(n, 79), 0.1) * (t / 0.7) * 0.6) * 0.5


# ---------------------------------------------------------------- D-176: epická kouzla

def grit(x: np.ndarray, drive: float = 2.5) -> np.ndarray:
    """Měkké zkreslení (tanh) – zvuk je drsnější a „tlustší“, vrcholy se normalizují."""
    y = np.tanh(x * drive) / math.tanh(drive)
    peak = float(np.max(np.abs(y))) or 1.0
    return y / peak * 0.92


def _t(dur: float) -> tuple[int, np.ndarray]:
    n = int(dur * SR)
    return n, np.arange(n) / SR


def sweep(f0: float, f1: float, dur: float, shape: float = 1.0) -> np.ndarray:
    n, t = _t(dur)
    f = f0 + (f1 - f0) * (t / dur) ** shape
    return np.sin(2 * math.pi * np.cumsum(f) / SR)


def whoosh(dur: float, seed: int, a: float = 0.08, b: float = 0.01, decay: float = 7.0) -> np.ndarray:
    n, t = _t(dur)
    nz = noise(n, seed)
    band = lowpass(nz, a) - lowpass(nz, b)
    return band * np.exp(-t * decay) * (1 - np.exp(-t * 60)) * 3.0


def lowpass_var(x: np.ndarray, a: np.ndarray) -> np.ndarray:
    """Dolní propust s koeficientem proměnným v čase (filtrový švih)."""
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += float(a[i]) * (v - acc)
        y[i] = acc
    return y


def thump(dur: float, f0: float = 90.0, f1: float = 40.0) -> np.ndarray:
    n, t = _t(dur)
    f = f1 + (f0 - f1) * np.exp(-t * 25)
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def crackle(n: int, seed: int, density: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return noise(n, seed + 1) * (rng.random(n) < density)


def pad(x: np.ndarray, n: int) -> np.ndarray:
    return np.pad(x, (0, max(0, n - len(x))))[:n]


def sfx_cast_reflex() -> np.ndarray:
    """Rychlé seslání: stoupající zátah, šum a úder na konci."""
    n, t = _t(0.5)
    rise = (sweep(180, 1500, 0.5, 1.6) + 0.5 * sweep(360, 3000, 0.5, 1.6)) * (t / 0.5) ** 1.5 * 0.5
    air = whoosh(0.5, 101, 0.12, 0.02, 3.0) * (t / 0.5) * 0.5
    snap = pad(np.zeros(int(0.38 * SR)), int(0.38 * SR))
    snap = np.concatenate([snap, thump(0.12, 160, 60) * 1.2])
    return grit(rise + air + pad(snap, n), 2.2) * env(n, 0.01, 0.06)


def sfx_cast_ritual() -> np.ndarray:
    """Rituál: hluboký chorál, který nabývá, a třpyt nahoře."""
    n, t = _t(1.2)
    drone = sum(np.sin(2 * math.pi * f * t + i) for i, f in enumerate((110, 110.7, 165, 220.5))) * 0.25
    shimmer = sum(np.sin(2 * math.pi * f * t) * (0.5 + 0.5 * np.sin(2 * math.pi * 7 * t + i)) for i, f in enumerate((1320, 1760, 1980))) * 0.06
    air = whoosh(1.2, 102, 0.06, 0.01, 1.2) * 0.4
    swell = (t / 1.2) ** 1.2
    tail = np.concatenate([np.zeros(int(1.05 * SR)), thump(0.15, 140, 50)])
    return grit((drone + shimmer + air) * swell + pad(tail, n), 2.0) * env(n, 0.05, 0.1)


def sfx_cast_ancient() -> np.ndarray:
    """Prastaré kouzlo: hluboký úder, temný sbor, stoupání a třesk."""
    n, t = _t(1.8)
    sub = np.sin(2 * math.pi * (38 + 20 * np.exp(-t * 3)) * t) * np.exp(-t * 1.5) * 0.9
    choir = sum(lowpass(((t * f) % 1.0) * 2 - 1, 0.2) for f in (73.4, 73.9, 110.0, 146.8, 147.5)) * 0.18
    rise = sweep(120, 900, 1.8, 2.2) * (t / 1.8) ** 2 * 0.35
    crack = np.concatenate([np.zeros(int(1.55 * SR)), noise(int(0.25 * SR), 103) * np.exp(-np.arange(int(0.25 * SR)) / SR * 18)])
    return grit(sub + choir * (0.3 + t / 1.8) + rise + pad(crack, n) * 0.9, 3.0) * env(n, 0.005, 0.15)


def sfx_shot(kind: str) -> np.ndarray:
    """Výstřel podle elementu: společný švih a úder + textura elementu."""
    dur = 0.45
    n, t = _t(dur)
    base = whoosh(dur, 110 + len(kind), 0.1, 0.015, 9.0) * 0.6 + pad(thump(0.1, 120, 55), n) * 0.7
    if kind == "fire":
        tex = lowpass(noise(n, 111), 0.25) * np.exp(-t * 6) * 1.4 + crackle(n, 112, 0.02) * np.exp(-t * 5) * 0.8
    elif kind == "ice":
        tex = sum(np.sin(2 * math.pi * f * t) * np.exp(-t * (10 + i * 3)) for i, f in enumerate((2093, 2637, 3136, 4186))) * 0.25 \
            + (noise(n, 113) - lowpass(noise(n, 113), 0.3)) * np.exp(-t * 14) * 0.5
    elif kind == "lightning":
        buzz = np.sign(np.sin(2 * math.pi * (70 + 400 * np.exp(-t * 20)) * t)) * 0.5
        tex = buzz * np.exp(-t * 9) + crackle(n, 114, 0.05) * np.exp(-t * 6) * 1.2
    elif kind == "earth":
        tex = np.sin(2 * math.pi * np.cumsum(55 + 30 * np.exp(-t * 8)) / SR) * np.exp(-t * 5) * 1.0 \
            + lowpass(noise(n, 115), 0.04) * np.exp(-t * 4) * 2.0
    elif kind == "poison":
        tex = np.zeros(n)
        rng = np.random.default_rng(116)
        for _ in range(7):
            st = int(rng.random() * 0.3 * SR); ln = int(0.05 * SR)
            tt = np.arange(ln) / SR
            tex[st:st + ln] += np.sin(2 * math.pi * (220 + 700 * tt / 0.05 + rng.random() * 150) * tt) * np.exp(-tt * 40)
        tex = tex * 0.6 + (noise(n, 117) - lowpass(noise(n, 117), 0.2)) * np.exp(-t * 10) * 0.3
    elif kind == "wind":
        nz = noise(n, 118)
        tex = (lowpass_var(nz, 0.02 + 0.2 * (t / dur)) - lowpass(nz, 0.01)) * np.exp(-t * 4) * 4.0
    elif kind == "light":
        tex = sum(np.sin(2 * math.pi * f * t) for f in (880, 1108.7, 1318.5, 1760)) * np.exp(-t * 7) * 0.2 \
            + sweep(1200, 2400, dur, 0.5) * np.exp(-t * 9) * 0.2
    elif kind == "shadow":
        tex = (sweep(220, 70, dur, 0.7) + 0.6 * sweep(226, 72, dur, 0.7)) * (1 - np.exp(-t * 20)) * np.exp(-t * 4) * 0.6 \
            + lowpass(noise(n, 119), 0.03) * np.exp(-t * 3) * 1.5
    else:  # arcane
        mod = np.sin(2 * math.pi * 37 * t) * 4
        tex = np.sin(2 * math.pi * np.cumsum(900 - 500 * t / dur) / SR + mod) * np.exp(-t * 7) * 0.6
    return grit(base + tex, 2.4) * env(n, 0.003, 0.08)


def sfx_impact(kind: str) -> np.ndarray:
    """Zásah podle elementu: tvrdý úder + textura elementu."""
    dur = {"earth": 0.8, "lightning": 0.7, "fire": 0.7, "shadow": 0.6}.get(kind, 0.55)
    n, t = _t(dur)
    hit = pad(thump(0.25, 150, 45), n) * 1.1 + noise(n, 120) * np.exp(-t * 50) * 0.6
    if kind == "fire":
        tex = (lowpass(noise(n, 121), 0.08) * 2.5 + crackle(n, 122, 0.03) * 0.8) * np.exp(-t * 4)
    elif kind == "ice":
        tex = sum(np.sin(2 * math.pi * f * t) * np.exp(-t * (7 + i * 2)) for i, f in enumerate((1568, 2349, 2960, 3729, 4699))) * 0.25 \
            + noise(n, 123) * np.exp(-t * 22) * 0.7
    elif kind == "lightning":
        tex = noise(n, 124) * np.exp(-t * 28) * 1.2 + lowpass(noise(n, 125), 0.02) * np.exp(-t * 3) * 2.5
    elif kind == "earth":
        tex = pad(drum(0.8, 40), n) * 1.3 + lowpass(noise(n, 126), 0.03) * np.exp(-t * 3) * 2.5
    elif kind == "poison":
        tex = (noise(n, 127) - lowpass(noise(n, 127), 0.25)) * np.exp(-t * 9) * 0.8 + sweep(400, 120, dur, 0.6) * np.exp(-t * 10) * 0.4
    elif kind == "wind":
        nz = noise(n, 128)
        tex = (lowpass_var(nz, 0.25 - 0.2 * t / dur) - lowpass(nz, 0.01)) * np.exp(-t * 5) * 3.0
    elif kind == "light":
        tex = sum(np.sin(2 * math.pi * f * t) for f in (1046.5, 1318.5, 1568, 2093)) * np.exp(-t * 5) * 0.2
    elif kind == "shadow":
        rev = sweep(60, 300, dur, 2.0) * (t / dur) ** 2 * 0.6
        tex = rev + lowpass(noise(n, 129), 0.05) * (t / dur) * 1.2
    else:
        tex = np.sin(2 * math.pi * np.cumsum(700 + 500 * np.exp(-t * 12)) / SR + 3 * np.sin(2 * math.pi * 29 * t)) * np.exp(-t * 6) * 0.6
    return grit(hit + tex, 2.6) * env(n, 0.002, 0.1)


SPELL_SOUNDS = ("arcane", "fire", "ice", "lightning", "earth", "poison", "wind", "light", "shadow")


def build_all() -> list[str]:
    files = [
        write_wav("audio/music_village.wav", softened_loop(village_theme())),
        write_wav("audio/music_forest.wav", softened_loop(forest_theme())),
        write_wav("audio/music_boss.wav", softened_loop(boss_theme())),
        write_wav("audio/music_mountains.wav", softened_loop(mountains_theme())),
        write_wav("audio/music_workshop.wav", softened_loop(workshop_theme())),
        write_wav("audio/music_council.wav", softened_loop(council_theme())),
        write_wav("audio/sfx_cast.wav", sfx_cast_reflex()),
        write_wav("audio/sfx_cast_ritual.wav", sfx_cast_ritual()),
        write_wav("audio/sfx_cast_ancient.wav", sfx_cast_ancient()),
        write_wav("audio/sfx_fire.wav", sfx_fire()),
        write_wav("audio/sfx_hit.wav", sfx_hit()),
        write_wav("audio/sfx_death.wav", sfx_death()),
        write_wav("audio/sfx_hack_open.wav", sfx_chord(["E4", "G4", "B4", "D5"], 0.9, 5)),
        write_wav("audio/sfx_hack_ok.wav", sfx_chord(["C5", "E5", "G5", "C6"], 0.7, 6)),
        write_wav("audio/sfx_error.wav", sfx_chord(["E3", "F3"], 0.5, 7)),
        write_wav("audio/sfx_click.wav", sfx_click()),
        write_wav("audio/sfx_shatter.wav", sfx_shatter()),
        write_wav("audio/sfx_level_up.wav", sfx_level_up()),
        write_wav("audio/sfx_swing.wav", sfx_swing()),
        write_wav("audio/sfx_charge.wav", sfx_charge()),
        write_wav("audio/sfx_boom.wav", sfx_boom()),
        write_wav("audio/sfx_bell.wav", sfx_bell()),
    ] + [write_wav(f"audio/sfx_rx_{k}.wav", _rx(k)) for k in ("steam", "zap", "magma", "frost", "toxic", "thunder", "radiant", "void")] \
      + [write_wav(f"audio/sfx_shot_{k}.wav", sfx_shot(k)) for k in SPELL_SOUNDS] \
      + [write_wav(f"audio/sfx_impact_{k}.wav", sfx_impact(k)) for k in SPELL_SOUNDS]
    for surface in ("grass", "stone", "wood", "dirt"):
        for v in range(3):
            files.append(write_wav(f"audio/step_{surface}_{v}.wav", sfx_footstep(surface, v)))
    return files


if __name__ == "__main__":
    for f in build_all():
        print(f)

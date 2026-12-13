"""Malý orchestrální syntezátor pro hudbu CodeMage (D-190).

Nástroje jsou vlnové tabulky s omezeným pásmem (aditivní syntéza předpočítaná do jedné periody),
čtené fázovým akumulátorem – rychlé i v numpy. Bicí jsou ze šumu a klesajících sinusovek.
Mix: sběrnice nástrojů → panoráma → konvoluční dozvuk (syntetická odezva) → jemné omezení.
Smyčka je bez švu: dozvuk, který přesahuje konec, se přičte na začátek.
"""
from __future__ import annotations

import math
import subprocess
from dataclasses import dataclass, field

import numpy as np
from scipy.signal import fftconvolve, lfilter, butter, sosfilt

SR = 44100
TABLE = 2048
RNG = np.random.default_rng(7)


def midi_hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


# --------------------------------------------------------------- vlnové tabulky

_tables: dict = {}


def _table(kind: str, f0: float, bright: float = 1.0) -> np.ndarray:
    """Jedna perioda tvaru 'kind' pro základní frekvenci f0 (harmonické jen pod ~10 kHz)."""
    nmax = max(1, int(min(10000.0, SR / 2.2) / f0))
    key = (kind, nmax, round(bright, 2))
    if key in _tables:
        return _tables[key]
    t = np.arange(TABLE) / TABLE
    w = np.zeros(TABLE)
    for n in range(1, nmax + 1):
        if kind == "saw":
            a = 1.0 / n
        elif kind == "square":
            a = (1.0 / n) if n % 2 else 0.0
        elif kind == "brass":
            a = (1.0 / n) * (1.0 if n < 3 else 1.25)
        elif kind == "choir":
            fr = n * f0
            # formanty samohlásky „á“ + „ó“ (zjednodušeně)
            a = sum(g * math.exp(-((fr - c) / bw) ** 2) for c, bw, g in
                    ((750, 140, 1.0), (1150, 180, 0.55), (2600, 300, 0.25), (450, 120, 0.5))) / math.sqrt(n)
        elif kind == "flute":
            a = {1: 1.0, 2: 0.22, 3: 0.08, 4: 0.03}.get(n, 0.0)
        elif kind == "organ":
            a = {1: 1.0, 2: 0.7, 3: 0.3, 4: 0.5, 6: 0.25, 8: 0.3}.get(n, 0.0)
        else:  # sine
            a = 1.0 if n == 1 else 0.0
        # tmavost: strmější ořez vyšších harmonických
        a *= math.exp(-(n - 1) * (0.022 / max(bright, 0.05)))
        if a:
            w += a * np.sin(2 * math.pi * n * t + (0.0 if kind != "choir" else RNG.uniform(0, 6.28)))
    w /= max(1e-9, np.abs(w).max())
    _tables[key] = w
    return w


def _osc(kind: str, f0: float, n: int, bright=1.0, vibrato=0.0, vib_rate=5.0, detune_c=0.0,
         glide_from: float | None = None, glide_t: float = 0.05) -> np.ndarray:
    tab = _table(kind, f0, bright)
    t = np.arange(n) / SR
    f = np.full(n, f0 * 2 ** (detune_c / 1200))
    if vibrato:
        f *= 1 + vibrato * np.sin(2 * math.pi * vib_rate * t + RNG.uniform(0, 6.28)) * np.clip(t / 0.4, 0, 1)
    if glide_from:
        k = np.clip(t / glide_t, 0, 1)
        f *= (glide_from / f0) ** (1 - k)
    phase = (np.cumsum(f) / SR + RNG.uniform(0, 1)) % 1.0
    return np.interp(phase * TABLE, np.arange(TABLE + 1), np.append(tab, tab[0]))


def adsr(n: int, a: float, d: float, s: float, r: float, hold: float) -> np.ndarray:
    """Obálka: náběh a, pokles d na úroveň s, držení do 'hold' s, doznění r."""
    t = np.arange(n) / SR
    env = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip((t - hold) / max(r, 1e-4), 0, None)
    env = env * np.where(t > hold, np.exp(-rel * 4.0), 1.0)
    return env


# --------------------------------------------------------------- nástroje (vrací mono signál)

_BOW = butter(2, [2000, 7000], "bandpass", fs=SR, output="sos")


def shaker(vel=1.0):
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, 7000, "highpass", fs=SR, output="sos"), RNG.normal(0, 1, n))
    return noise * np.exp(-t * 45) * 0.12 * vel

def strings(m, dur, vel=1.0, bright=0.8, attack=0.25):
    n = int((dur + 0.9) * SR)
    f = midi_hz(m)
    sig = sum(_osc("saw", f, n, bright, vibrato=0.004, vib_rate=5.2, detune_c=dc) for dc in (-7, 0, 6))
    return sig * adsr(n, attack, 0.6, 0.85, 0.5, dur) * 0.22 * vel


def spiccato(m, dur, vel=1.0, bright=1.1):
    n = int((dur + 0.25) * SR)
    f = midi_hz(m)
    sig = sum(_osc("saw", f, n, bright, detune_c=dc) for dc in (-5, 4))
    t = np.arange(n) / SR
    bow = sosfilt(_BOW, RNG.normal(0, 1, n)) * np.exp(-t * 60) * 0.35
    return (sig + bow) * adsr(n, 0.006, 0.09, 0.25, 0.08, dur * 0.7) * 0.32 * vel


def brass(m, dur, vel=1.0, bright=0.9):
    n = int((dur + 0.5) * SR)
    f = midi_hz(m)
    soft = sum(_osc("brass", f, n, 0.35, vibrato=0.003, detune_c=dc, glide_from=f * 0.985, glide_t=0.06) for dc in (-4, 4))
    hard = sum(_osc("brass", f, n, bright * 1.6, vibrato=0.003, detune_c=dc, glide_from=f * 0.985, glide_t=0.06) for dc in (-4, 4))
    t = np.arange(n) / SR
    k = np.clip(np.exp(-t / 0.35) * vel, 0, 1)  # filtrová obálka – ostrý náběh, pak měkčí
    sig = soft * (1 - k) + hard * k
    return sig * adsr(n, 0.05, 0.4, 0.8, 0.25, dur) * 0.26 * vel


def choir(m, dur, vel=1.0):
    n = int((dur + 1.2) * SR)
    f = midi_hz(m)
    sig = sum(_osc("choir", f, n, 1.0, vibrato=0.006, vib_rate=4.6 + i * 0.3, detune_c=dc) for i, dc in enumerate((-9, -2, 5, 11)))
    return sig * adsr(n, 0.45, 1.0, 0.9, 0.8, dur) * 0.16 * vel


def flute(m, dur, vel=1.0):
    n = int((dur + 0.4) * SR)
    f = midi_hz(m)
    sig = _osc("flute", f, n, 1.0, vibrato=0.007, vib_rate=5.5)
    breath = sosfilt(butter(2, [f * 0.8, min(f * 6, 16000)], "bandpass", fs=SR, output="sos"), RNG.normal(0, 1, n)) * 0.08
    return (sig + breath) * adsr(n, 0.06, 0.3, 0.85, 0.2, dur) * 0.28 * vel


def organ(m, dur, vel=1.0):
    n = int((dur + 0.6) * SR)
    sig = _osc("organ", midi_hz(m), n, 1.0, detune_c=0) + 0.5 * _osc("organ", midi_hz(m), n, 1.0, detune_c=4)
    return sig * adsr(n, 0.1, 0.5, 0.9, 0.4, dur) * 0.14 * vel


def pluck(m, dur, vel=1.0, damp=0.996, bright=0.5):
    """Loutna / harfa – Karplus-Strong přes lfilter."""
    f = midi_hz(m)
    N = max(2, int(round(SR / f - 0.5)))
    n = int((dur + 1.5) * SR)
    burst = np.zeros(n)
    exc = RNG.uniform(-1, 1, N)
    exc = lfilter([bright, 1 - bright], [1], exc)
    burst[:N] = exc
    a = np.zeros(N + 2)
    a[0] = 1.0
    a[N] = -damp * 0.5
    a[N + 1] = -damp * 0.5
    y = lfilter([1.0], a, burst)
    y /= max(1e-9, np.abs(y[: int(0.05 * SR)]).max())
    return y * adsr(n, 0.001, 2.0, 1.0, 0.3, dur + 0.8) * 0.3 * vel


def bell(m, dur, vel=1.0):
    n = int((dur + 2.5) * SR)
    f = midi_hz(m)
    t = np.arange(n) / SR
    sig = sum(a * np.sin(2 * math.pi * f * r * t) * np.exp(-t * d) for r, a, d in
              ((1, 1, 1.2), (2.0, 0.6, 1.6), (2.76, 0.45, 2.2), (5.4, 0.25, 3.5), (8.9, 0.12, 5.0)))
    return sig * 0.12 * vel


def timpani(m, vel=1.0):
    n = int(1.6 * SR)
    f = midi_hz(m)
    t = np.arange(n) / SR
    fr = f * (1 + 0.08 * np.exp(-t * 30))
    body = np.sin(2 * math.pi * np.cumsum(fr) / SR) * np.exp(-t * 2.4)
    body += 0.4 * np.sin(2 * math.pi * np.cumsum(fr * 1.5) / SR) * np.exp(-t * 4)
    hit = sosfilt(butter(2, 900, "lowpass", fs=SR, output="sos"), RNG.normal(0, 1, n)) * np.exp(-t * 35) * 0.6
    return (body + hit) * 0.55 * vel


def taiko(vel=1.0, pitch=52.0):
    n = int(1.1 * SR)
    t = np.arange(n) / SR
    fr = pitch * (1 + 1.6 * np.exp(-t * 28))
    body = np.sin(2 * math.pi * np.cumsum(fr) / SR) * np.exp(-t * 5.0)
    skin = sosfilt(butter(2, [80, 600], "bandpass", fs=SR, output="sos"), RNG.normal(0, 1, n)) * np.exp(-t * 22)
    return np.tanh((body * 1.3 + skin * 0.9) * 1.4) * 0.6 * vel


def snare(vel=1.0, tight=False):
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, [1500, 9000], "bandpass", fs=SR, output="sos"), RNG.normal(0, 1, n))
    tone = np.sin(2 * math.pi * 190 * t) * np.exp(-t * 30)
    return (noise * np.exp(-t * (38 if tight else 18)) + tone * 0.5) * 0.35 * vel


def frame_drum(vel=1.0):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * math.pi * 95 * (1 + 0.3 * np.exp(-t * 40)) * t) * np.exp(-t * 9)
    slap = sosfilt(butter(2, [300, 2500], "bandpass", fs=SR, output="sos"), RNG.normal(0, 1, n)) * np.exp(-t * 30)
    return (body + slap * 0.6) * 0.4 * vel


def anvil(vel=1.0):
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    sig = sum(a * np.sin(2 * math.pi * f * t) * np.exp(-t * d) for f, a, d in
              ((1530, 1, 3), (2710, 0.7, 4), (4120, 0.5, 6), (5880, 0.3, 8)))
    return sig * 0.1 * vel


def cymbal_swell(dur, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, 5000, "highpass", fs=SR, output="sos"), RNG.normal(0, 1, n))
    return noise * (t / dur) ** 2.5 * 0.18 * vel


def crash(vel=1.0):
    n = int(3.0 * SR)
    t = np.arange(n) / SR
    noise = sosfilt(butter(2, 3500, "highpass", fs=SR, output="sos"), RNG.normal(0, 1, n))
    return noise * np.exp(-t * 1.4) * 0.2 * vel


def braam(m, dur, vel=1.0):
    """Hluboký filmový „braam“ – oktávy nízkých žesťů s otevírajícím se filtrem."""
    n = int((dur + 1.0) * SR)
    sig = np.zeros(n)
    for mm in (m - 12, m, m + 7):
        sig += sum(_osc("saw", midi_hz(mm), n, 1.4, detune_c=dc) for dc in (-8, 0, 8))
    t = np.arange(n) / SR
    cut = 120 + 2600 * np.clip(t / 0.5, 0, 1) * np.exp(-np.clip(t - 0.6, 0, None) * 0.8)
    # časově proměnný filtr po blocích
    out = np.zeros(n)
    blk = 1024
    zi = None
    for i in range(0, n, blk):
        sos = butter(2, max(80.0, float(cut[i])), "lowpass", fs=SR, output="sos")
        if zi is None:
            zi = np.zeros((sos.shape[0], 2))
        out[i:i + blk], zi = sosfilt(sos, sig[i:i + blk], zi=zi)
    return np.tanh(out * 0.9) * adsr(n, 0.02, 1.0, 0.8, 0.8, dur) * 0.45 * vel


def tremolo(m, dur, vel=1.0):
    """Smyčcové tremolo (vysoké housle) – napětí v epických pasážích."""
    n = int((dur + 0.6) * SR)
    f = midi_hz(m)
    sig = sum(_osc("saw", f, n, 1.1, detune_c=dc) for dc in (-6, 0, 7))
    t = np.arange(n) / SR
    trem = 0.6 + 0.4 * np.abs(np.sin(2 * math.pi * 7.5 * t + RNG.uniform(0, 6)))
    return sig * trem * adsr(n, 0.12, 0.5, 0.9, 0.35, dur) * 0.15 * vel


def chant(m, dur, vel=1.0):
    """Krátký úder sboru („Ha!“) – rytmické skandování."""
    n = int((dur + 0.5) * SR)
    f = midi_hz(m)
    sig = sum(_osc("choir", f, n, 1.0, detune_c=dc) for dc in (-8, 0, 9))
    t = np.arange(n) / SR
    breath = sosfilt(_BOW, RNG.normal(0, 1, n)) * np.exp(-t * 25) * 0.5
    return (sig + breath) * adsr(n, 0.02, 0.15, 0.35, 0.15, dur * 0.8) * 0.3 * vel


def brass_stab(m, vel=1.0):
    """Ostrý žesťový akordový úder (sforzando)."""
    n = int(0.9 * SR)
    f = midi_hz(m)
    sig = sum(_osc("brass", f, n, 2.0, detune_c=dc, glide_from=f * 0.97, glide_t=0.03) for dc in (-6, 0, 6))
    return np.tanh(sig * 0.8) * adsr(n, 0.01, 0.18, 0.15, 0.2, 0.25) * 0.4 * vel


def riser(dur, vel=1.0):
    """Stoupající šum a tón před vrcholem (gradace)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = RNG.normal(0, 1, n)
    out = np.zeros(n)
    for i in range(0, n, 1024):
        c = 300 + 6000 * (i / n) ** 2
        out[i:i + 1024] = sosfilt(butter(2, [c * 0.7, min(c * 1.5, 18000)], "bandpass", fs=SR, output="sos"), noise[i:i + 1024])
    tone = np.sin(2 * math.pi * np.cumsum(110 * 2 ** (3 * t / dur)) / SR) * 0.3
    return (out + tone) * (t / dur) ** 2 * 0.35 * vel


def epic_hit(vel=1.0):
    """Filmový úder: vrstvený taiko + sub + šum."""
    n = int(2.5 * SR)
    t = np.arange(n) / SR
    sub = np.sin(2 * math.pi * np.cumsum(38 * (1 + 1.2 * np.exp(-t * 18))) / SR) * np.exp(-t * 1.8)
    body = np.zeros(n)
    tk = taiko(1.0, 46)
    body[: len(tk)] += tk
    crack = sosfilt(butter(2, [150, 6000], "bandpass", fs=SR, output="sos"), RNG.normal(0, 1, n)) * np.exp(-t * 9)
    return np.tanh((sub * 1.4 + body + crack * 0.6) * 1.3) * 0.7 * vel


def whisper(dur, vel=1.0):
    n = int(dur * SR)
    noise = RNG.normal(0, 1, n)
    t = np.arange(n) / SR
    center = 1200 + 900 * np.sin(2 * math.pi * 0.7 * t)
    out = np.zeros(n)
    blk = 2048
    for i in range(0, n, blk):
        c = float(center[i])
        out[i:i + blk] = sosfilt(butter(2, [c * 0.7, c * 1.3], "bandpass", fs=SR, output="sos"), noise[i:i + blk])
    return out * np.sin(np.pi * t / dur) ** 2 * 0.12 * vel


def glitch(m, dur, vel=1.0):
    """Digitální zádrhel – nasekaná čtvercová vlna se skoky výšky (Undefined Behavior)."""
    n = int(dur * SR)
    out = np.zeros(n)
    seg = int(SR * 0.045)
    for i in range(0, n, seg):
        mm = m + RNG.choice([0, 0, 12, -12, 7, 1, 6])
        k = min(seg, n - i)
        out[i:i + k] = _osc("square", midi_hz(mm), k, 1.2) * (0.0 if RNG.random() < 0.25 else 1.0)
    return out * adsr(n, 0.005, 0.3, 0.7, 0.05, dur) * 0.12 * vel


# --------------------------------------------------------------- mix

@dataclass
class Bus:
    pan: float = 0.0          # -1 vlevo … 1 vpravo
    reverb: float = 0.25      # podíl dozvuku
    gain: float = 1.0
    width: float = 0.0        # malé zpoždění jednoho kanálu (šířka)
    buf: np.ndarray = field(default=None)


class Score:
    """Plátno skladby v taktech; noty se vkládají v dobách (beat) při daném tempu."""

    def __init__(self, bpm: float, bars: int, beats_per_bar: int = 4, tail: float = 4.0):
        self.bpm = bpm
        self.bpb = beats_per_bar
        self.length = bars * beats_per_bar * 60.0 / bpm
        self.n = int(self.length * SR)
        self.total = self.n + int(tail * SR)
        self.buses: dict[str, Bus] = {}

    def beat(self, b: float) -> float:
        return b * 60.0 / self.bpm

    def bus(self, name, **kw) -> Bus:
        if name not in self.buses:
            b = Bus(**kw)
            b.buf = np.zeros(self.total)
            self.buses[name] = b
        return self.buses[name]

    def add(self, bus: str, at_beat: float, sig: np.ndarray):
        b = self.buses[bus]
        i = int(self.beat(at_beat) * SR)
        if i >= self.total:
            return
        k = min(len(sig), self.total - i)
        b.buf[i:i + k] += sig[:k]

    def render(self, path_wav: str, reverb_seconds=3.2, target_rms=0.24):
        ir_n = int(reverb_seconds * SR)
        t = np.arange(ir_n) / SR
        irl = RNG.normal(0, 1, ir_n) * np.exp(-t * 6.9 / reverb_seconds)
        irr = RNG.normal(0, 1, ir_n) * np.exp(-t * 6.9 / reverb_seconds)
        lp = butter(1, 6500, "lowpass", fs=SR, output="sos")
        irl, irr = sosfilt(lp, irl), sosfilt(lp, irr)
        irl[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
        irr[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
        irl /= np.sqrt((irl ** 2).sum())
        irr /= np.sqrt((irr ** 2).sum())
        L = np.zeros(self.total)
        R = np.zeros(self.total)
        send = np.zeros(self.total)
        for b in self.buses.values():
            s = b.buf * b.gain
            gl = math.cos((b.pan + 1) * math.pi / 4)
            gr = math.sin((b.pan + 1) * math.pi / 4)
            d = int(b.width * SR)
            L += s * gl * 1.414
            r = s * gr * 1.414
            if d:
                r = np.concatenate([np.zeros(d), r[:-d]])
            R += r
            send += s * b.reverb
        wetL = fftconvolve(send, irl)[: self.total] * 2.2
        wetR = fftconvolve(send, irr)[: self.total] * 2.2
        L += wetL
        R += wetR
        # bezešvá smyčka: vše za koncem smyčky se přičte na začátek
        tail = self.total - self.n
        L[:tail] += L[self.n:]
        R[:tail] += R[self.n:]
        L, R = L[: self.n], R[: self.n]
        # odstranění stejnosměrné složky, kompresní „lepidlo“ a hlasitost
        hp = butter(2, 28, "highpass", fs=SR, output="sos")
        L, R = sosfilt(hp, L), sosfilt(hp, R)
        rms = math.sqrt(((L ** 2 + R ** 2) / 2).mean())
        g = target_rms / max(rms, 1e-9)
        L, R = np.tanh(L * g * 1.1) / 1.1, np.tanh(R * g * 1.1) / 1.1
        peak = max(np.abs(L).max(), np.abs(R).max())
        if peak > 0.97:
            L, R = L * 0.97 / peak, R * 0.97 / peak
        data = (np.stack([L, R], axis=1) * 32767).astype(np.int16)
        import wave
        with wave.open(path_wav, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(data.tobytes())


def to_ogg(wav: str, ogg: str, quality: int = 5) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", str(quality), ogg], check=True)

"""Zvuky cinematicu příchodu bosse (D-190): dunění země, svist kamery, dopad a řev podle druhu bosse.

Spuštění: python tools/music/cinematic_sfx.py  → game/assets/audio/sfx_cine_*.wav, sfx_roar_*.wav
"""
from __future__ import annotations

import math
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, os.path.dirname(__file__))
import orchestra as o  # noqa: E402

SR = o.SR
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "game", "assets", "audio")
rng = np.random.default_rng(11)


def save(name: str, x: np.ndarray) -> str:
    x = x / max(1e-9, np.abs(x).max()) * 0.92
    path = os.path.abspath(os.path.join(OUT, "sfx_" + name + ".wav"))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    return path


def t_axis(dur):
    n = int(dur * SR)
    return n, np.arange(n) / SR


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def low(x, f):
    return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)


def rumble():
    n, t = t_axis(3.2)
    x = low(rng.normal(0, 1, n), 120) * 3.0 + low(rng.normal(0, 1, n), 400) * 0.6
    x += np.sin(2 * math.pi * 38 * t) * 0.4
    grains = np.zeros(n)
    for _ in range(40):  # padající kamínky
        i = rng.integers(0, n - 4000)
        grains[i:i + 3000] += band(rng.normal(0, 1, 3000), 800, 3000) * np.exp(-np.arange(3000) / 400) * rng.uniform(0.2, 0.6)
    envl = np.clip(t / 0.8, 0, 1) * np.clip((3.2 - t) / 0.9, 0, 1)
    return np.tanh((x + grains) * envl * 1.5)


def whoosh():
    n, t = t_axis(1.4)
    x = rng.normal(0, 1, n)
    out = np.zeros(n)
    for i in range(0, n, 1024):
        c = 300 + 2500 * math.sin(math.pi * min(1.0, i / n))
        out[i:i + 1024] = band(x[i:i + 1024], c * 0.6, c * 1.6)
    return out * np.sin(np.pi * t / 1.4) ** 2


def impact():
    n, t = t_axis(2.2)
    boom = np.sin(2 * math.pi * np.cumsum(45 * (1 + 2 * np.exp(-t * 20))) / SR) * np.exp(-t * 2.5)
    crack = band(rng.normal(0, 1, n), 200, 5000) * np.exp(-t * 14)
    return np.tanh((boom * 1.6 + crack * 0.8) * 1.3)


def formant_voice(f0, dur, formants, breath=0.25, jitter=0.012, seed=1):
    """Hlas tvora: zdroj s plynule se měnící výškou (glotální pulzy = měkký pilový tón, ne bzučák)
    protažený rezonancemi hrdla (formanty), s dechem a jemným chvěním. f0 a formanty jsou funkce času."""
    r = np.random.default_rng(seed)
    n, t = t_axis(dur)
    pitch = f0(t) * (1 + jitter * np.convolve(r.normal(0, 1, n), np.ones(800) / 800, mode="same") * 20)
    ph = np.cumsum(pitch) / SR
    # měkký zdroj: součet prvních harmonických s klesající amplitudou (zaoblený tvar vlny)
    src = sum(np.sin(2 * math.pi * k * ph) / k ** 1.6 for k in range(1, 14))
    src += breath * r.normal(0, 1, n)
    out = np.zeros(n)
    blk = 1024
    for i in range(0, n, blk):
        tt = t[i]
        seg = src[i:i + blk]
        acc = np.zeros(len(seg))
        for fc, bw, g in formants(tt):
            acc += band(seg, max(40.0, fc - bw / 2), fc + bw / 2) * g
        out[i:i + blk] = acc
    return out


def space(x, seconds=1.6, wet=0.35):
    """Prostor arény – krátký dozvuk, aby řev nezněl „na sucho“."""
    n = int(seconds * SR)
    tt = np.arange(n) / SR
    ir = low(rng.normal(0, 1, n), 5000) * np.exp(-tt * 6.9 / seconds)
    ir /= np.sqrt((ir ** 2).sum())
    from scipy.signal import fftconvolve
    tail = fftconvolve(x, ir)
    out = np.zeros(len(tail))
    out[: len(x)] += x
    return out + tail * wet * 3.0


def roar_beast():
    """Dvouhlavý vlk: táhlé vytí dvou hlav (druhá o kvintu výš a později), před ním zavrčení."""
    dur = 3.4
    howl = lambda base: (lambda t: base * (1 + 0.55 * np.clip(t / 0.5, 0, 1) - 0.12 * np.clip((t - 1.6) / 1.4, 0, 1)) * (1 + 0.012 * np.sin(2 * math.pi * 5.2 * t)))
    vowel = lambda t: [(700 + 250 * min(1.0, t / 0.6), 260, 1.0), (1150 - 300 * min(1.0, t / 1.5), 300, 0.45), (2600, 400, 0.12)]
    a = formant_voice(howl(330), dur, vowel, breath=0.18, seed=3)
    b = formant_voice(howl(495), dur, vowel, breath=0.18, seed=4)
    n, t = t_axis(dur)
    env_a = np.clip(t / 0.35, 0, 1) * np.clip((dur - t) / 1.2, 0, 1)
    shift = int(0.45 * SR)
    env_b = np.zeros(n)
    env_b[shift:] = env_a[: n - shift]
    b = np.concatenate([np.zeros(shift), b[: n - shift]])
    # krátké zavrčení na začátku (nízké, pomalu modulované – žádný bzukot)
    gn, gt = t_axis(0.9)
    growl = low(rng.normal(0, 1, gn), 320) * (0.6 + 0.4 * np.sin(2 * math.pi * 9 * gt)) * np.sin(np.pi * gt / 0.9)
    x = a * env_a + b * env_b * 0.8
    x[: gn] += growl * 0.9
    return space(x, 2.2, 0.45)


def roar_hydra():
    """Hydra: syčení několika hlav a hluboký hrdelní řev."""
    dur = 3.2
    n, t = t_axis(dur)
    roar = formant_voice(lambda tt: 70 + 25 * np.sin(np.pi * np.clip(tt / 2.4, 0, 1)), dur,
                         lambda tt: [(420, 220, 1.0), (850, 260, 0.6), (1900, 400, 0.2)], breath=0.6, seed=5)
    hiss = np.zeros(n)
    for k, start in enumerate((0.0, 0.35, 0.8)):
        hn = int(1.6 * SR)
        i = int(start * SR)
        ht = np.arange(hn) / SR
        h = sosfilt(butter(2, [3500 + 800 * k, 9000], "bandpass", fs=SR, output="sos"), rng.normal(0, 1, hn)) * np.sin(np.pi * ht / 1.6) ** 1.5
        hiss[i:i + hn] += h[: n - i]
    env = np.clip((t - 0.6) / 0.4, 0, 1) * np.clip((dur - t) / 1.0, 0, 1)
    return space(roar * env * 1.2 + hiss * 0.5, 2.0, 0.4)


def roar_stone():
    """Golem / Strážce: hluboké skřípavé zahučení kamene, praskání a dunivý výdech."""
    dur = 3.2
    n, t = t_axis(dur)
    groan = formant_voice(lambda tt: 48 + 10 * np.sin(np.pi * np.clip(tt / 2.6, 0, 1)), dur,
                          lambda tt: [(300, 200, 1.0), (620, 240, 0.5), (1300, 300, 0.15)], breath=0.4, jitter=0.03, seed=6)
    crack = np.zeros(n)
    for _ in range(26):
        i = int(rng.uniform(0.1, 2.6) * SR)
        ln = int(rng.uniform(0.02, 0.08) * SR)
        g = band(rng.normal(0, 1, ln), 600, 4000) * np.exp(-np.arange(ln) / (ln / 4))
        crack[i:i + ln] += g[: n - i] * rng.uniform(0.3, 1.0)
    sub = np.sin(2 * math.pi * np.cumsum(34 + 6 * np.sin(2 * math.pi * 0.7 * t)) / SR) * 0.5
    env = np.clip(t / 0.5, 0, 1) * np.clip((dur - t) / 1.0, 0, 1)
    return space((groan * 1.3 + sub) * env + crack * 0.5, 2.4, 0.45)


def roar_magic():
    """Archivář / mág: magický nádech, akord a zvon."""
    n, t = t_axis(2.6)
    x = np.zeros(n)
    for m in (57, 60, 64, 69, 72):
        sig = o.choir(m, 1.8, 0.9)[:n]
        x[: len(sig)] += sig
    b = o.bell(81, 1.0, 1.0)[:n]
    x[: len(b)] += b
    swell = o.cymbal_swell(1.2, 1.0)
    x[: len(swell)] += swell
    return space(x, 2.0, 0.4)


def roar_shadow():
    """Stín: obrácený šepot a hluboký pád."""
    n, t = t_axis(2.6)
    w = o.whisper(2.6, 1.0)[:n][::-1]
    fall = np.sin(2 * math.pi * np.cumsum(220 * np.exp(-t * 1.2) + 40) / SR) * np.exp(-np.clip(t - 1.8, 0, None) * 3) * np.clip(t / 1.2, 0, 1)
    return space(w * 2.5 + fall * 0.8, 2.0, 0.4)


def roar_knight():
    """Rytíř: válečný roh a zvonění meče."""
    n, t = t_axis(2.6)
    horn = o.brass(46, 1.6, 1.0)[:n] + 0.7 * o.brass(53, 1.6, 0.9)[:n]
    x = np.zeros(n)
    x[: len(horn)] += horn
    ring = o.anvil(1.0)[:n]
    x[: len(ring)] += ring * 2.0
    return space(x, 2.0, 0.4)


def roar_glitch():
    """Undefined Behavior: digitální zadrhávání, šum a pád do basu."""
    n, t = t_axis(2.6)
    g = o.glitch(63, 2.0, 1.0)[:n]
    x = np.zeros(n)
    x[: len(g)] += g * 4
    x += band(rng.normal(0, 1, n), 2000, 8000) * (rng.random(n) < 0.02) * 2
    x += np.sin(2 * math.pi * np.cumsum(90 * np.exp(-t * 0.8) + 30) / SR) * np.clip((t - 1.2) / 0.3, 0, 1) * np.exp(-np.clip(t - 1.8, 0, None) * 3)
    return space(x, 2.0, 0.4)

if __name__ == "__main__":
    for name, fn in [("cine_rumble", rumble), ("cine_whoosh", whoosh), ("cine_impact", impact),
                     ("roar_beast", roar_beast), ("roar_hydra", roar_hydra), ("roar_stone", roar_stone), ("roar_magic", roar_magic),
                     ("roar_shadow", roar_shadow), ("roar_knight", roar_knight), ("roar_glitch", roar_glitch)]:
        print(save(name, fn()))

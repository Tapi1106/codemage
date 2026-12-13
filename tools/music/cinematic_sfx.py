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


def roar_beast():
    """Zvířecí řev (vlk, hydra): hrubý tón s formanty, stoupá a klesá."""
    n, t = t_axis(2.4)
    f = 110 + 60 * np.sin(np.pi * np.clip(t / 2.0, 0, 1)) - 30 * t
    ph = np.cumsum(f) / SR
    raw = (2 * (ph % 1.0) - 1) + 0.6 * rng.normal(0, 1, n)
    x = band(raw, 250, 900) * 1.2 + band(raw, 1100, 2200) * 0.6 + low(raw, 200) * 0.8
    x *= 1 + 0.4 * np.sin(2 * math.pi * 28 * t)  # chrapot
    env = np.clip(t / 0.25, 0, 1) * np.exp(-np.clip(t - 1.4, 0, None) * 2.5)
    return np.tanh(x * env * 2.2)


def roar_stone():
    """Golem / Strážce: drcení kamene a hluboké zavrčení."""
    n, t = t_axis(2.6)
    growl = np.sin(2 * math.pi * np.cumsum(55 + 15 * np.sin(2 * math.pi * 3 * t)) / SR)
    grind = band(rng.normal(0, 1, n), 120, 1500) * (0.5 + 0.5 * np.abs(np.sin(2 * math.pi * 7 * t)))
    env = np.clip(t / 0.3, 0, 1) * np.exp(-np.clip(t - 1.6, 0, None) * 2.0)
    return np.tanh((growl * 1.2 + grind) * env * 2.0)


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
    return x


def roar_shadow():
    """Stín: obrácený šepot a hluboký pád."""
    n, t = t_axis(2.6)
    w = o.whisper(2.6, 1.0)[:n][::-1]
    fall = np.sin(2 * math.pi * np.cumsum(220 * np.exp(-t * 1.2) + 40) / SR) * np.exp(-np.clip(t - 1.8, 0, None) * 3) * np.clip(t / 1.2, 0, 1)
    return w * 2.5 + fall * 0.8


def roar_knight():
    """Rytíř: válečný roh a zvonění meče."""
    n, t = t_axis(2.6)
    horn = o.brass(46, 1.6, 1.0)[:n] + 0.7 * o.brass(53, 1.6, 0.9)[:n]
    x = np.zeros(n)
    x[: len(horn)] += horn
    ring = o.anvil(1.0)[:n]
    x[: len(ring)] += ring * 2.0
    return x


def roar_glitch():
    """Undefined Behavior: digitální zadrhávání, šum a pád do basu."""
    n, t = t_axis(2.6)
    g = o.glitch(63, 2.0, 1.0)[:n]
    x = np.zeros(n)
    x[: len(g)] += g * 4
    x += band(rng.normal(0, 1, n), 2000, 8000) * (rng.random(n) < 0.02) * 2
    x += np.sin(2 * math.pi * np.cumsum(90 * np.exp(-t * 0.8) + 30) / SR) * np.clip((t - 1.2) / 0.3, 0, 1) * np.exp(-np.clip(t - 1.8, 0, None) * 3)
    return x


if __name__ == "__main__":
    for name, fn in [("cine_rumble", rumble), ("cine_whoosh", whoosh), ("cine_impact", impact),
                     ("roar_beast", roar_beast), ("roar_stone", roar_stone), ("roar_magic", roar_magic),
                     ("roar_shadow", roar_shadow), ("roar_knight", roar_knight), ("roar_glitch", roar_glitch)]:
        print(save(name, fn()))

"""Dozvuk podle prostoru: syntetická stereo impulzní odezva (rané odrazy + doznívající šum po pásmech).

Presety: open, forest, village, arena, hall, cave, memory (vzpomínka/vize), none.
"""
from __future__ import annotations

import math

import numpy as np

from . import dsp
from .dsp import SR

#: rt60 (s) pro basy/středy/výšky, předzpoždění (s), rané odrazy (počet, rozptyl s), úroveň dozvuku (dB)
PRESETS = {
    "open":    {"rt": (0.35, 0.3, 0.2), "pre": 0.012, "early": (3, 0.03), "wet": -20, "bed": "meadow_day"},
    "forest":  {"rt": (0.6, 0.55, 0.3), "pre": 0.015, "early": (10, 0.08), "wet": -17, "bed": "forest_day"},
    "village": {"rt": (0.9, 0.75, 0.45), "pre": 0.02, "early": (6, 0.12), "wet": -16, "bed": "meadow_day"},
    "arena":   {"rt": (1.6, 1.3, 0.8), "pre": 0.025, "early": (12, 0.09), "wet": -13, "bed": "room_arena"},
    "hall":    {"rt": (2.2, 1.9, 1.1), "pre": 0.03, "early": (14, 0.07), "wet": -12, "bed": "room_hall"},
    "cave":    {"rt": (3.2, 2.6, 1.2), "pre": 0.02, "early": (18, 0.06), "wet": -10, "bed": "room_cave"},
    "memory":  {"rt": (3.6, 3.4, 2.6), "pre": 0.05, "early": (8, 0.1), "wet": -8, "bed": "memory"},
    "none":    {"rt": (0.0, 0.0, 0.0), "pre": 0.0, "early": (0, 0.0), "wet": -99, "bed": "room_hall"},
}

_CACHE: dict = {}


def impulse(name: str) -> np.ndarray | None:
    """Stereo impulzní odezva presetu (deterministická); None = bez dozvuku."""
    p = PRESETS[name]
    if p["rt"][1] <= 0:
        return None
    if name in _CACHE:
        return _CACHE[name]
    r = dsp.rng("reverb/" + name)
    length = max(p["rt"]) * 1.25 + p["pre"]
    n = dsp.n_of(length)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    for c in range(2):
        noise = r.standard_normal(n)
        tail = np.zeros(n)
        bands = ((0, 300), (300, 3000), (3000, 20000))
        for (lo, hi), rt in zip(bands, p["rt"]):
            part = dsp.bandpass(noise, max(lo, 20), hi, 2) if lo else dsp.lowpass(noise, hi, 2)
            tail += part * np.exp(-6.9 * t / max(rt, 0.05))
        onset = np.clip((t - p["pre"]) / 0.03, 0, 1) ** 2
        tail *= onset
        count, spread = p["early"]
        for k in range(count):
            at = p["pre"] + r.uniform(0.002, spread)
            g = r.uniform(0.3, 1.0) * math.exp(-at / max(spread, 1e-3)) * 2.5
            i = int(at * SR)
            if i < n:
                out[i, c] += g * (1 if r.random() < 0.5 else -1)
        out[:, c] += tail / max(1e-9, math.sqrt((tail ** 2).sum())) * 6
    out /= math.sqrt((out ** 2).sum() / 2)
    out = dsp.highpass(out, 80, 2)
    _CACHE[name] = out
    return out


def apply(send: np.ndarray, name: str) -> np.ndarray:
    """Pošle stereo signál do dozvuku presetu; vrací jen dozvuk (úroveň podle presetu)."""
    ir = impulse(name)
    if ir is None or not np.any(send):
        return np.zeros_like(send)
    wet = np.stack([dsp.convolve(send[:, c], ir[:, c])[:len(send)] for c in range(2)], axis=1)
    return wet * dsp.undb(PRESETS[name]["wet"])

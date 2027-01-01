"""Hlasy bossů: řev každého bosse složený ze skutečných nahrávek (recordings/, původ a licence v CREDITS.md).

Zadavatel chce ve filmech jen hudbu a titulky, a k tomu řev bossů (vlk vyje). Umělé hlasy zněly divně, proto jsou základem
opravdové nahrávky: vrstvy se složí a přidá se dozvuk místa. Druhé kolo (zvuk_bossu2.md): hotové nahrávky tvorů v rychlosti
0,75–1,1, nejvýš tři vrstvy; kdo není šelma (Archivář, …), má místo řevu hluboký nelidský hlas.

  py -3.12 -m sound.voices <složka>     (z tools/cinematics) – zapíše ukázku každého bosse a obrázek spektra
"""
from __future__ import annotations

import functools
import subprocess
import sys
from pathlib import Path

import numpy as np

from . import dsp, reverb
from .dsp import SR

RECORDINGS = Path(__file__).resolve().parent / "recordings"

#: boss → vrstvy (nahrávka, od s, do s, rychlost, dB, zpoždění s, úpravy). Rychlost 0,7 = o 6 půltónů níž a o 43 % delší.
#: úpravy: lp/hp = propust v Hz, pan = strana (−1..1), drive = drsnost, helm = ozvěna přilby, chop = trhání (s), swell = pozvolný náběh (s)
VOICES = {
    "two_headed_wolf": [("wolf_howl_1", 0.0, 7.0, 0.85, 0.0, 0.0, {"pan": -0.35}),              # jedna hlava začne…
                        ("wolf_howl_2", 0.0, 4.2, 0.78, -2.0, 0.9, {"pan": 0.4})],              # …druhá se níž přidá
    "hydra": [("dragon_big", 0.0, 3.8, 0.90, 0.0, 0.0, {}),                                    # jeden velký tvor
              ("dragon_body", 0.0, 2.9, 0.85, -5.0, 0.1, {"lp": 400})],
    "type_guardian": [("monster_roar", 0.0, 4.5, 0.9, 0.0, 0.0, {"pan": -0.3}),                  # dvě hlavy
                      ("low_roar", 0.0, 4.4, 0.85, -1.0, 0.3, {"pan": 0.3}),
                      ("dragon_ire", 0.0, 3.5, 0.8, -7.0, 0.0, {"lp": 500, "swell": 0.3})],      # hrudník
    "avalanche_golem": [("dragon_deep", 2.0, 11.0, 0.8, 0.0, 0.0, {}),                           # dlouhý řev jako lavina
                        ("dragon_roar1", 0.8, 4.5, 0.8, -2.0, 0.3, {}),
                        ("deep_growl", 0.5, 4.0, 0.85, -6.0, 0.0, {"lp": 400})],
    "memory_guardian": [("bison_1", 0.0, 1.3, 0.30, 0.0, 0.0, {}),
                        ("grizzly_1", 0.0, 5.4, 0.50, -3.0, 0.4, {}),
                        ("elk_1", 0.0, 3.2, 0.33, -13.0, 0.8, {"lp": 1500, "swell": 1.2}),      # dávný hlas v kameni
                        ("dragons_mouth", 0.0, 8.0, 0.7, -8.0, 0.0, {"lp": 400, "swell": 0.8})],
    "inheritance_knight": [("devil_beast", 0.5, 4.6, 0.85, 0.0, 0.0, {"helm": 0.5}),            # nelidský hlas v přilbě (ne šelma)
                           ("deep_growl", 0.5, 4.0, 0.8, -5.0, 0.15, {"helm": 0.5})],
    "dangling_shadow": [("demon_grumble", 0.0, 5.0, 0.9, 0.0, 0.0, {"pan": -0.2}),                # bručivý nelidský hlas (ne šelma)
                        ("growl_low", 0.0, 3.5, 0.85, -4.0, 0.2, {"lp": 1500, "pan": 0.3}),
                        ("steam", 0.0, 5.0, 1.0, -18.0, 0.0, {"hp": 900, "swell": 1.5})],         # syčení
    "generic_mage": [("alien_vocal", 1.5, 7.0, 0.9, 0.0, 0.0, {}),                               # cizí nelidský hlas (ne šelma)
                     ("demon_grumble", 0.0, 5.0, 1.0, -8.0, 0.0, {"lp": 2500})],
    "archivist": [("throat_chant", 0.4, 4.7, 0.85, 0.0, 0.3, {"lp": 4000}),                     # hrdelní nelidský hlas (ne šelma)
                  ("sea_monster", 0.6, 5.5, 0.90, -4.0, 0.3, {"lp": 600}),                       # hloubka pod ním
                  ("beast_breath", 2.0, 5.2, 1.0, -10.0, 0.0, {"hp": 300, "swell": 0.5})],        # nádech, do kterého hlas vstoupí
    "undefined_behavior": [("monster_screech", 0.0, 4.2, 0.90, 0.0, 0.0, {"pan": -0.2}),
                           ("monster_rattle", 0.0, 2.8, 0.95, -6.0, 0.1, {"pan": 0.3, "hp": 600}),
                           ("monster_low", 0.5, 4.2, 0.85, -3.0, 0.0, {"lp": 300})],
}
ROOM = {"two_headed_wolf": "forest", "hydra": "forest"}          # ostatní: síň
#: Hotové nahrávky tvorů z Freesoundu (sound/fetch_cc0.py VOICE): bez odšumění.
PRODUCED = ("throat_chant", "sea_monster", "beast_breath", "dragon_deep", "dragon_roar1",
            "deep_growl", "monster_roar", "low_roar", "dragon_ire", "alien_vocal", "demon_grumble", "devil_beast", "growl_low",
            "monster_screech", "monster_low", "monster_rattle", "dragon_big", "dragon_body")


@functools.lru_cache(maxsize=None)
def recording(name: str) -> np.ndarray:
    """Nahrávka v mono 48 kHz zbavená šumu pozadí (z každého pásma se odečte jeho nejtišší desetina)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(RECORDINGS / f"{name}.ogg"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    if name not in ("steam", "dragons_mouth") and name not in PRODUCED:   # hotové nahrávky tvorů jsou bez šumu
        x = denoise(x)
    return x / max(1e-9, float(np.percentile(np.abs(x), 99.5)))


def denoise(x: np.ndarray, floor: float = 0.06) -> np.ndarray:
    size, hop = 2048, 512
    win = np.hanning(size + 1)[:-1]
    y = np.concatenate([np.zeros(size), x, np.zeros(size)])
    starts = range(0, len(y) - size, hop)
    spec = np.array([np.fft.rfft(y[i:i + size] * win) for i in starts])
    mag = np.abs(spec)
    active = mag.sum(axis=1) > 1e-6
    noise = np.percentile(mag[active], 10, axis=0)
    gain = np.clip(1 - (1.6 * noise / np.maximum(mag, 1e-12)) ** 2, floor ** 2, 1.0) ** 0.5
    k = np.array([0.25, 0.5, 0.25])
    gain = np.apply_along_axis(lambda g: np.convolve(g, k, "same"), 0, gain)
    out, norm = np.zeros(len(y)), np.zeros(len(y))
    for i, s in zip(starts, spec * gain):
        out[i:i + size] += np.fft.irfft(s) * win
        norm[i:i + size] += win ** 2
    return (out / np.maximum(norm, 1e-3))[size:-size]


def _layer(spec) -> tuple[np.ndarray, int]:
    name, a, b, speed, gain, delay, fx = spec
    x = recording(name)[int(a * SR):int(b * SR)]
    n = int(len(x) / speed)
    x = np.interp(np.arange(n) * speed, np.arange(len(x)), x)
    if "hp" in fx:
        x = dsp.highpass(x, fx["hp"], 3)
    if "lp" in fx:
        x = dsp.lowpass(x, fx["lp"], 3)
    x = x[:n] / max(1e-9, float(np.percentile(np.abs(x), 99.5)))
    if "drive" in fx:
        x = np.tanh(x * fx["drive"]) / np.tanh(fx["drive"])
    if "chop" in fx:                                           # poškozený program: kousky se zasekávají a vypadávají
        r, step, out, i = dsp.rng(f"chop {name}"), int(fx["chop"] * SR), x.copy(), 0
        while i + step < n:
            k = int(step * r.uniform(0.5, 1.6))
            roll = r.random()
            if roll < 0.35 and i > k:
                out[i:i + k] = x[i - k:i][:len(out[i:i + k])]
            elif roll < 0.5:
                out[i:i + k] *= 0.05
            i += k
        x = dsp.lowpass(out, 9000)[:n]
    if "helm" in fx:                                           # uvnitř přilby: krátké kovové odrazy
        for d, g in ((0.0031, 1.0), (0.0047, 0.8), (0.0079, 0.6)):
            k = int(d * SR)
            y = x.copy()
            for i in range(1, 9):
                y[k * i:] += x[:n - k * i] * (fx["helm"] * g) ** i
            x = y / (1 + fx["helm"] * g)
    x = dsp.fades(x, max(0.04, fx.get("swell", 0.0)), min(0.5, 0.25 * n / SR))
    left, right = np.sqrt((1 - fx.get("pan", 0.0)) / 2), np.sqrt((1 + fx.get("pan", 0.0)) / 2)
    return np.stack([x * left, x * right], axis=1) * dsp.undb(gain), int(delay * SR)


@functools.lru_cache(maxsize=None)
def roar(boss: str, length: float = 0.0) -> np.ndarray:
    """Řev bosse ve stereu, špička 1 (length = zkrátit na tolik sekund, 0 = celý)."""
    parts = [_layer(s) for s in VOICES[boss]]
    out = np.zeros((max(len(x) + at for x, at in parts) + int(2.5 * SR), 2))
    for x, at in parts:
        dsp.place(out, x, at)
    if length:
        k = int(length * SR)
        out[:k] = dsp.fades(out[:k], 0.0, min(0.8, length * 0.4))
        out[k:] = 0
    out = np.stack([dsp.highpass(out[:, c], 45, 2)[:len(out)] for c in (0, 1)], axis=1)
    wet = reverb.apply(out, ROOM.get(boss, "hall"))
    out[:min(len(out), len(wet))] += wet[:len(out)]
    return dsp.fades(out, 0.0, 1.0) / float(np.abs(out).max())


if __name__ == "__main__":
    from . import preview
    folder = Path(sys.argv[1])
    for boss in VOICES:
        x = roar(boss)
        wav = preview.write_wav(folder / f"{boss}.wav", x * 0.7)
        preview.spectrogram(wav, folder / f"{boss}.png", 700, 220)
        print(f"{boss}: {len(x) / SR:.1f} s, {dsp.loudness(x * 0.7)['integrated']:.1f} LUFS")

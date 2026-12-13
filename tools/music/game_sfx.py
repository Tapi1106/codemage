"""Zvuky hry (D-195): úkoly, mince, předměty, truhla, dovednost, testy, zásah hráče, tlukot srdce, okna,
„hlasy“ postav v rozhovoru, obláček smrti nepřítele a zvukové kulisy regionů (smyčky).

Spuštění: python tools/music/game_sfx.py
  → game/assets/audio/sfx_*.wav (krátké, mono)  a  game/assets/audio/amb_*.ogg (smyčky 24 s, stereo)
Vše vlastní syntézou, žádné cizí nahrávky.
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, os.path.dirname(__file__))
import orchestra as o  # noqa: E402
from cinematic_sfx import formant_voice as _formant_voice, space  # noqa: E402


def formant_voice(f0, dur, formants, breath=0.25, seed=1):
    """Pohodlnější obal: f0 a formanty [(střed Hz, zisk, šířka Hz)] jako konstanty."""
    fixed = [(fc, bw, g) for fc, g, bw in formants]
    return _formant_voice(lambda t: np.full_like(t, float(f0)), dur, lambda _tt: fixed, breath=breath, seed=seed)

SR = o.SR
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "game", "assets", "audio"))
rng = np.random.default_rng(195)


def t_axis(dur):
    n = int(dur * SR)
    return n, np.arange(n) / SR


def band(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lowpass(x, f):
    return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)


def highpass(x, f):
    return sosfilt(butter(2, f, "highpass", fs=SR, output="sos"), x)


def place(total: float, parts) -> np.ndarray:
    out = np.zeros(int(total * SR))
    for at, sig in parts:
        i = int(at * SR)
        k = min(len(sig), len(out) - i)
        if k > 0:
            out[i:i + k] += sig[:k]
    return out


def save(name: str, x: np.ndarray, peak=0.9) -> str:
    x = x / max(1e-9, np.abs(x).max()) * peak
    fade = min(len(x), int(0.01 * SR))
    x[-fade:] *= np.linspace(1, 0, fade)
    path = os.path.join(OUT, "sfx_" + name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    return path


def save_loop(name: str, L: np.ndarray, R: np.ndarray, peak=0.6) -> str:
    m = max(np.abs(L).max(), np.abs(R).max(), 1e-9)
    L, R = L / m * peak, R / m * peak
    wav = f"/tmp/amb_{name}.wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.stack([L, R], axis=1) * 32767).astype(np.int16).tobytes())
    path = os.path.join(OUT, f"amb_{name}.ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "3", path], check=True)
    return path


# ------------------------------------------------------------------ krátké zvuky

def fanfare(notes, step, voice="brass", vel=1.0):
    parts = []
    for i, m in enumerate(notes):
        dur = step * (2.5 if i == len(notes) - 1 else 0.9)
        sig = o.brass(m, dur, vel, bright=0.8) if voice == "brass" else o.pluck(m, dur, vel, bright=0.6)
        parts.append((i * step, sig))
    return place(step * len(notes) + 1.6, parts)


def quest_accept():
    # krátké „ta-dá“ – loutna a roh, otevřené (kvinta nahoru)
    lute = fanfare([62, 66, 69], 0.09, "pluck", 0.9)
    horn = place(1.2, [(0.18, o.brass(62, 0.55, 0.7, bright=0.6)), (0.18, o.brass(69, 0.55, 0.6, bright=0.6))])
    return space(lute[: len(horn)] + horn * 0.8, 1.2, 0.3)


def quest_done():
    # vítězná fanfára: trubky + zvon
    tr = fanfare([60, 64, 67, 72], 0.13, "brass", 1.0)
    chord = place(len(tr) / SR, [(0.52, o.brass(m, 0.9, 0.7, bright=0.9)) for m in (60, 64, 67)])
    bell = place(len(tr) / SR, [(0.52, o.bell(84, 1.0, 0.9))])
    return space(tr + chord * 0.7 + bell * 0.6, 1.8, 0.35)


def coin():
    n, t = t_axis(0.35)
    s = sum(a * np.sin(2 * math.pi * f * t) * np.exp(-t * d) for f, a, d in ((2093, 1, 18), (3136, 0.6, 22), (4186, 0.4, 30)))
    s2 = np.concatenate([np.zeros(int(0.06 * SR)), s[: n - int(0.06 * SR)]]) * 0.8
    return s + s2


def item():
    # třpytivé arpeggio (zvonky) – sebrání předmětu
    return space(place(0.9, [(i * 0.05, o.bell(m, 0.4, 0.8 - i * 0.1)) for i, m in enumerate((76, 81, 84, 88))]), 1.0, 0.3)


def chest_open():
    # vrznutí pantu (třecí šum s klouzavou výškou) + ťuknutí víka
    n, t = t_axis(0.9)
    f = 320 + 260 * np.sin(np.minimum(t / 0.6, 1) * math.pi * 0.5) + 40 * np.sin(2 * math.pi * 23 * t)
    phase = np.cumsum(2 * math.pi * f / SR)
    creak = np.sign(np.sin(phase)) * 0.3 + np.sin(phase * 2) * 0.3
    creak = band(creak * (0.6 + 0.4 * rng.random(n)), 250, 2500) * np.exp(-((t - 0.3) / 0.3) ** 2)
    thud_n, tt = t_axis(0.35)
    thud = np.sin(2 * math.pi * 110 * tt) * np.exp(-tt * 18) + band(rng.normal(0, 1, thud_n), 200, 1200) * np.exp(-tt * 40) * 0.5
    return place(1.1, [(0.0, creak), (0.62, thud)])


def skill_learn():
    # stoupající harfa + zvonek + třpyt
    harp = place(1.6, [(i * 0.06, o.pluck(m, 0.5, 0.8, bright=0.7)) for i, m in enumerate((60, 64, 67, 71, 72, 76, 79, 84))])
    shimmer = place(1.6, [(0.5, o.bell(91, 0.8, 0.5)), (0.55, o.bell(96, 0.6, 0.35))])
    return space(harp + shimmer, 1.6, 0.4)


def tests_pass():
    return space(place(1.0, [(0.0, o.pluck(72, 0.3, 0.9, bright=0.7)), (0.1, o.pluck(76, 0.3, 0.9, bright=0.7)),
                             (0.2, o.pluck(79, 0.6, 1.0, bright=0.7)), (0.2, o.bell(91, 0.5, 0.4))]), 1.0, 0.3)


def tests_fail():
    # dva klesající tóny, tlumené (ne zlé, jen „ještě ne“)
    return space(place(0.9, [(0.0, o.pluck(64, 0.3, 0.9, bright=0.3)), (0.16, o.pluck(60, 0.5, 0.9, bright=0.3))]), 0.8, 0.2)


def hurt():
    # tupý úder + krátké vydechnutí (formanty „uh“)
    n, t = t_axis(0.45)
    thump = np.sin(2 * math.pi * (95 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 14)
    hit = band(rng.normal(0, 1, n), 400, 3000) * np.exp(-t * 45) * 0.7
    grunt = formant_voice(170, 0.28, [(520, 1.0, 90), (1100, 0.5, 120), (2400, 0.2, 200)], breath=0.5, seed=3)
    return place(0.6, [(0.0, thump + hit), (0.03, grunt * 0.8)])


def heartbeat():
    n, t = t_axis(0.22)
    beat = np.sin(2 * math.pi * 52 * t) * np.exp(-t * 22) + np.sin(2 * math.pi * 80 * t) * np.exp(-t * 35) * 0.5
    return place(0.8, [(0.0, beat), (0.24, beat * 0.75)])


def ui_click():
    n, t = t_axis(0.06)
    return band(rng.normal(0, 1, n), 1500, 6000) * np.exp(-t * 120) + np.sin(2 * math.pi * 1800 * t) * np.exp(-t * 90) * 0.4


def page(open_: bool):
    # šustnutí pergamenu: filtrovaný šum s pohybem
    n, t = t_axis(0.42)
    env = np.sin(np.clip(t / 0.42, 0, 1) * math.pi) ** (0.7 if open_ else 1.4)
    sweep = np.linspace(1200, 3800, n) if open_ else np.linspace(3600, 1100, n)
    noise = rng.normal(0, 1, n)
    out = np.zeros(n)
    hop = 512
    for i in range(0, n, hop):
        seg = noise[i:i + hop * 2]
        f = sweep[min(i, n - 1)]
        out[i:i + len(seg)] += band(seg, f * 0.6, min(f * 1.6, 15000))[: len(out[i:i + len(seg)])] * np.hanning(len(seg))[: len(out[i:i + len(seg)])]
    crackle = (rng.random(n) < 0.004) * rng.normal(0, 3, n)
    return (out + band(crackle, 2000, 9000) * 0.4) * env


def voice(f0, formants, seed):
    # krátká „slabika“ pro text rozhovoru (nesrozumitelné mumlání, jako ve hrách)
    return formant_voice(f0, 0.085, formants, breath=0.15, seed=seed) * np.hanning(int(0.085 * SR))


def enemy_poof():
    n, t = t_axis(0.5)
    puff = lowpass(rng.normal(0, 1, n), 1800) * (1 - np.exp(-t * 80)) * np.exp(-t * 9)
    pop = np.sin(2 * math.pi * (300 - 200 * t) * t) * np.exp(-t * 25) * 0.5
    return puff + pop


# ------------------------------------------------------------------ zvukové kulisy (smyčky 24 s)

LOOP_S = 24.0


def loop_noise(color_lo, color_hi, wobble=0.0, seed=0):
    r = np.random.default_rng(seed)
    n = int(LOOP_S * SR)
    x = band(r.normal(0, 1, n + SR), color_lo, color_hi)
    if wobble:
        t = np.arange(n + SR) / SR
        x *= 0.6 + 0.4 * np.sin(2 * math.pi * t / LOOP_S * 3 + seed) * wobble + 0.4 * (1 - wobble)
    # bezešvá smyčka: přesah se prolne do začátku
    ramp = np.linspace(0, 1, SR)
    x[:SR] = x[:SR] * ramp + x[n:n + SR] * (1 - ramp)
    return x[:n]


def scatter(events, count, seed, fn, pan_spread=0.8):
    r = np.random.default_rng(seed)
    n = int(LOOP_S * SR)
    L, R = np.zeros(n), np.zeros(n)
    for _ in range(count):
        at = r.uniform(0, LOOP_S)
        sig = fn(r)
        p = r.uniform(-pan_spread, pan_spread)
        i = int(at * SR)
        for buf, g in ((L, math.cos((p + 1) * math.pi / 4)), (R, math.sin((p + 1) * math.pi / 4))):
            for k in range(len(sig)):   # obtočení přes konec smyčky
                pass
            seg = sig * g
            end = i + len(seg)
            if end <= n:
                buf[i:end] += seg
            else:
                buf[i:] += seg[: n - i]
                buf[: end - n] += seg[n - i:]
    return L, R


def bird(r):
    base = r.uniform(2600, 4200)
    parts = []
    for k in range(r.integers(2, 6)):
        n, t = t_axis(r.uniform(0.05, 0.12))
        f = base * (1 + r.uniform(-0.15, 0.2)) + r.uniform(-600, 900) * t / t[-1]
        parts.append((k * r.uniform(0.08, 0.16), np.sin(np.cumsum(2 * math.pi * f / SR)) * np.hanning(n) * 0.3))
    return place(1.2, parts)


def frog(r):
    f0 = r.uniform(140, 260)
    out = []
    for k in range(r.integers(2, 4)):
        n, t = t_axis(0.11)
        s = np.sign(np.sin(2 * math.pi * f0 * t)) * np.hanning(n)
        out.append((k * 0.16, band(s, f0, f0 * 6) * 0.4))
    return place(0.7, out)


def bubble(r):
    n, t = t_axis(0.12)
    f = r.uniform(300, 700) * (1 + 2.5 * t / 0.12)
    return np.sin(np.cumsum(2 * math.pi * f / SR)) * np.exp(-t * 30) * 0.4


def drip(r):
    n, t = t_axis(0.5)
    f = r.uniform(900, 1700)
    return space(np.sin(2 * math.pi * f * t * (1 + 0.3 * np.exp(-t * 60))) * np.exp(-t * 40) * 0.5, 1.4, 0.6)[:int(0.9 * SR)]


def hammer(r):
    n, t = t_axis(0.8)
    ring = sum(a * np.sin(2 * math.pi * f * r.uniform(0.97, 1.03) * t) * np.exp(-t * d)
               for f, a, d in ((1450, 1, 6), (2620, 0.6, 8), (3900, 0.35, 11)))
    return ring * 0.35 + band(r.normal(0, 1, n), 600, 4000) * np.exp(-t * 60) * 0.5


def bell_far(r):
    return lowpass(o.bell(int(r.choice([55, 57, 60, 62])), 2.0, 0.6), 2500)


def chatter(r):
    # vzdálený ruch hlasů – formantové mumlání
    f0 = r.uniform(110, 230)
    parts = [(k * 0.11, formant_voice(f0 * r.uniform(0.9, 1.1), 0.1, [(r.uniform(400, 800), 1, 120), (r.uniform(1000, 1800), 0.5, 150)],
                                      breath=0.3, seed=int(r.integers(0, 999))) * 0.12) for k in range(r.integers(3, 8))]
    return lowpass(place(1.2, parts), 2200)


def ambience(name: str):
    n = int(LOOP_S * SR)
    if name == "forest":
        wind = loop_noise(200, 1200, 0.8, 1) * 0.25
        L, R = scatter(None, 22, 2, bird)
        return wind + L, wind * 0.95 + R
    if name == "village":
        wind = loop_noise(150, 900, 0.6, 3) * 0.2
        L, R = scatter(None, 9, 4, bird)
        L2, R2 = scatter(None, 6, 5, chatter)
        return wind + L * 0.7 + L2, wind + R * 0.7 + R2
    if name == "mountains":
        a = loop_noise(120, 900, 1.0, 6) * 0.5
        b = loop_noise(600, 3000, 1.0, 7) * 0.12
        return a + b, a * 0.9 + loop_noise(600, 3000, 1.0, 8) * 0.12
    if name == "swamp":
        base = loop_noise(80, 500, 0.5, 9) * 0.2
        L, R = scatter(None, 14, 10, frog)
        L2, R2 = scatter(None, 30, 11, bubble)
        return base + L + L2 * 0.6, base + R + R2 * 0.6
    if name == "city":
        base = loop_noise(150, 1500, 0.4, 12) * 0.18
        L, R = scatter(None, 16, 13, chatter)
        L2, R2 = scatter(None, 2, 14, bell_far, 0.4)
        return base + L + L2 * 0.6, base + R + R2 * 0.6
    if name == "abyss":
        t = np.arange(n) / SR
        hum = (np.sin(2 * math.pi * 55 * t) + 0.5 * np.sin(2 * math.pi * 82.5 * t)) * (0.6 + 0.4 * np.sin(2 * math.pi * t / LOOP_S * 2))
        air = loop_noise(60, 400, 0.7, 15) * 0.5
        L, R = scatter(None, 12, 16, drip)
        return hum * 0.25 + air + L, hum * 0.25 + air + R
    if name == "forge":
        t = np.arange(n) / SR
        fire = loop_noise(200, 3000, 0.3, 17) * 0.25
        crack = band((np.random.default_rng(18).random(n) < 0.0015) * np.random.default_rng(19).normal(0, 2, n), 1500, 8000)
        L, R = scatter(None, 10, 20, hammer, 0.5)
        roar = loop_noise(40, 200, 0.5, 21) * 0.3
        return fire + crack * 0.3 + roar + L, fire + crack * 0.3 + roar + R
    raise ValueError(name)


AMBIENCES = ["forest", "village", "mountains", "swamp", "city", "abyss", "forge"]


def main():
    shorts = {
        "quest_accept": quest_accept(), "quest_done": quest_done(), "coin": coin(), "item": item(),
        "chest_open": chest_open(), "skill_learn": skill_learn(), "tests_pass": tests_pass(), "tests_fail": tests_fail(),
        "hurt": hurt(), "heartbeat": heartbeat(), "ui_click": ui_click(), "page_open": page(True), "page_close": page(False),
        "voice_low": voice(105, [(600, 1, 110), (1000, 0.6, 130), (2500, 0.2, 200)], 31),
        "voice_mid": voice(160, [(700, 1, 110), (1200, 0.6, 140), (2600, 0.2, 200)], 32),
        "voice_high": voice(240, [(850, 1, 120), (1500, 0.6, 150), (2900, 0.25, 210)], 33),
        "enemy_poof": enemy_poof(),
    }
    for name, x in shorts.items():
        print(save(name, x))
    for name in AMBIENCES:
        L, R = ambience(name)
        print(save_loop(name, L, R))


if __name__ == "__main__":
    main()

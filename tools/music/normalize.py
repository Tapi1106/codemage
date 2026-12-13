"""D-195: srovnání hlasitosti hudby (EBU R128). Regiony −18 LUFS, bossové −15 LUFS (o něco hutnější, ale ne o 10 dB).
Volitelně zkrátí dlouhou skladbu na bezešvou smyčku (boss.ogg: 43 min → ~3 min).
Spuštění: python tools/music/normalize.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MUSIC = os.path.join(ROOT, "game", "assets", "music")
REGION_LUFS = -18.0
BOSS_LUFS = -15.0
LOOP = {"boss.ogg": 180.0}   # skladba → délka smyčky v sekundách


def loudness(path: str) -> float:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    data = json.loads(out[out.rindex("{"):out.rindex("}") + 1])
    return float(data["input_i"])


def decode(path: str) -> tuple[np.ndarray, int]:
    tmp = "/tmp/_norm.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-ac", "2", "-ar", "44100", tmp], check=True)
    with wave.open(tmp) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768
    return x, sr


def encode(x: np.ndarray, sr: int, path: str) -> None:
    tmp = "/tmp/_norm_out.wav"
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "3" if os.path.basename(path).startswith("amb_") else "5", path], check=True)


def make_loop(x: np.ndarray, sr: int, seconds: float, fade: float = 3.0) -> np.ndarray:
    n, f = int(seconds * sr), int(fade * sr)
    body = x[: n + f].copy()
    ramp = np.linspace(0, 1, f)[:, None]
    # konec smyčky se prolne do začátku → bez švu
    body[:f] = body[:f] * ramp + body[n:n + f] * (1 - ramp)
    return body[:n]


def main() -> None:
    for name in sorted(os.listdir(MUSIC)):
        if not name.endswith(".ogg"):
            continue
        path = os.path.join(MUSIC, name)
        target = BOSS_LUFS if name.startswith("boss") else REGION_LUFS
        x, sr = decode(path)
        if name in LOOP and len(x) > LOOP[name] * sr * 1.5:
            x = make_loop(x, sr, LOOP[name])
            encode(x, sr, path)
        now = loudness(path)
        gain = 10 ** ((target - now) / 20)
        if abs(target - now) < 0.4:
            print(f"{name}: {now:.1f} LUFS – beze změny")
            continue
        y = x * gain
        peak = np.abs(y).max()
        if peak > 0.98:   # měkký limiter místo ořezu
            y = np.tanh(y / 0.98) * 0.98
        encode(y, sr, path)
        print(f"{name}: {now:.1f} → {loudness(path):.1f} LUFS")


if __name__ == "__main__":
    sys.exit(main())

"""Ukázky knihovny pro poslech a kontrolu: WAV s variantami za sebou a spektrogram (ffmpeg showspectrumpic).

  py -3.12 -m sound.preview <složka> [vzor …]      (spouštět z tools/cinematics)
"""
from __future__ import annotations

import fnmatch
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

from . import dsp, library
from .dsp import SR


def write_wav(path: Path, data: np.ndarray) -> Path:
    """16bit PCM WAV (mono nebo stereo), s jemným ditherem."""
    path.parent.mkdir(parents=True, exist_ok=True)
    x = data if data.ndim == 2 else data[:, None]
    q = np.clip(x * 32767 + np.random.default_rng(0).uniform(-0.5, 0.5, x.shape), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(x.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(q.tobytes())
    return path


def spectrogram(wav: Path, png: Path, width: int = 1200, height: int = 360) -> Path:
    png.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-lavfi",
                    f"showspectrumpic=s={width}x{height}:legend=1:fscale=log:scale=log:color=intensity:mode=combined:"
                    "drange=90", str(png)], check=True)
    return png


def describe(x: np.ndarray) -> dict:
    """Měřítka barvy a tvaru zvuku: délka nad −30 dB, náběh, těžiště spektra, podíl basů, plochost, crest."""
    x = x if x.ndim == 1 else x.mean(axis=1)
    env = dsp.envelope(x, 0.005)
    top = env.max()
    above = np.nonzero(env > top * 10 ** (-30 / 20))[0]
    peak = int(env.argmax())
    rise = np.nonzero(env[:peak + 1] < top * 0.1)[0]
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    band = (f > 30) & (f < 16000)
    p = spec[band]
    return {"length": round((above[-1] - above[0]) / SR, 3) if len(above) else 0.0,
            "attack_ms": round((peak - (rise[-1] if len(rise) else 0)) / SR * 1000, 1),
            "centroid": round(float((f[band] * p).sum() / p.sum())),
            "low200": round(float(spec[(f > 30) & (f < 200)].sum() / p.sum()), 3),
            "flatness": round(float(np.exp(np.mean(np.log(p + 1e-20))) / np.mean(p)), 4),
            "crest_db": round(dsp.db(np.abs(x).max() / max(dsp.rms(x), 1e-12)), 1)}


DEMO_GAIN = -7.0     # dB: knihovna drží náběhy až +6 dBFS nad úrovní (v mixu je stáhne hlasitost druhu), WAV by je ořízl


def demo(name: str, gap: float = 0.35, loop_seconds: float = 20.0) -> np.ndarray:
    """Ukázka zvuku: varianty za sebou; smyčky a kulisy 20 s tak, jak se skládají do filmu (seed „ukazka“)."""
    spec = library.SPECS[name]
    if spec.loop:
        return library.texture(name, loop_seconds, "ukazka").data[:int(loop_seconds * SR)]
    parts = []
    for v in range(spec.variants):
        s = library.get(name, v).data
        parts += [s, np.zeros(int(gap * SR))]
    return np.concatenate(parts) * dsp.undb(DEMO_GAIN)


def main() -> None:
    folder = Path(sys.argv[1])
    patterns = sys.argv[2:] or ["*"]
    for name in library.SPECS:
        if not any(fnmatch.fnmatch(name, p) for p in patterns):
            continue
        data = demo(name)
        wav = write_wav(folder / "knihovna" / f"{name}.wav", data)
        spectrogram(wav, folder / "spektra" / f"{name}.png")
        print(name, describe(library.get(name, 0).data if not library.SPECS[name].loop else data))


if __name__ == "__main__":
    main()

"""Zpracování signálu jen v numpy (bez scipy): filtry přes FFT, STFT, rezonance, hlas, měření hlasitosti.

Filtry se počítají ve frekvenční oblasti. Tvarové filtry (dolní/horní/pásmová propust, ekvalizér) jsou
nulové fáze; IIR filtry pro měření (K-váha) se vyhodnotí přesně přes FFT s dost dlouhým doplněním nulami.
"""
from __future__ import annotations

import math

import numpy as np

SR = 48000
SUB_CUT = 30.0             # pod tímhle kmitočtem zvuky filmu nic nemají (podzvuk jen žere rezervu a duní)


# ---- základ ---------------------------------------------------------------------------------------
def rng(seed) -> np.random.Generator:
    if isinstance(seed, str):
        import hashlib
        seed = int.from_bytes(hashlib.sha256(seed.encode("utf-8")).digest()[:8], "little")
    return np.random.default_rng(seed)


def n_of(seconds: float) -> int:
    return max(1, int(round(seconds * SR)))


def t_axis(seconds: float) -> np.ndarray:
    return np.arange(n_of(seconds)) / SR


def db(x: float) -> float:
    return 20 * math.log10(max(float(x), 1e-12))


def undb(d) -> np.ndarray | float:
    return 10 ** (np.asarray(d) / 20) if np.ndim(d) else 10 ** (d / 20)


def pad_to(x: np.ndarray, n: int) -> np.ndarray:
    if len(x) >= n:
        return x[:n]
    shape = (n - len(x),) + x.shape[1:]
    return np.concatenate([x, np.zeros(shape, dtype=x.dtype)])


def place(track: np.ndarray, sound: np.ndarray, start: int, gain=1.0) -> None:
    """Přičte zvuk do stopy od vzorku start (ořízne, co přesahuje)."""
    a, b = max(0, start), min(len(track), start + len(sound))
    if b > a:
        track[a:b] += sound[a - start:b - start] * gain


def fades(x: np.ndarray, fade_in: float = 0.0, fade_out: float = 0.0) -> np.ndarray:
    x = x.copy()
    n = len(x)
    for length, rising in ((fade_in, True), (fade_out, False)):
        k = min(n, int(length * SR))
        if k > 1:
            w = np.sin(np.linspace(0, math.pi / 2, k)) ** 2
            if rising:
                x[:k] = (x[:k].T * w).T
            else:
                x[n - k:] = (x[n - k:].T * w[::-1]).T
    return x


def smooth(x: np.ndarray, seconds: float) -> np.ndarray:
    """Klouzavý průměr (obálky, plynulé křivky)."""
    k = max(1, int(seconds * SR))
    if k <= 1:
        return x
    c = np.cumsum(np.concatenate([[0.0], x]))
    out = (c[k:] - c[:-k]) / k
    head = k // 2
    return np.concatenate([np.full(head, out[0]), out, np.full(len(x) - len(out) - head, out[-1])])


def envelope(x: np.ndarray, seconds: float = 0.01) -> np.ndarray:
    """Obálka (RMS v klouzavém okně) mono i sterea."""
    p = x ** 2 if x.ndim == 1 else (x ** 2).mean(axis=1)
    return np.sqrt(np.maximum(smooth(p, seconds), 0.0))


def peak_time(x: np.ndarray, seconds: float = 0.012) -> float:
    return float(np.argmax(envelope(x, seconds))) / SR


RISE_LEVEL = 0.5   # na půl síly je náběh strmý, takže bod je stabilní (na 90 % by plató ujíždělo o desítky ms)


def rise_time(x: np.ndarray, level: float = RISE_LEVEL, seconds: float = 0.012) -> float:
    """Kdy obálka poprvé dosáhne level × maxima (nástup dlouhých zvuků: řev, vrčení)."""
    env = envelope(x, seconds)
    return float(np.argmax(env >= env.max() * level)) / SR


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x ** 2))) if len(x) else 0.0


# ---- šumy ---------------------------------------------------------------------------------------------
def white(n: int, r: np.random.Generator) -> np.ndarray:
    return r.standard_normal(n)


def colored(n: int, r: np.random.Generator, slope_db: float = -3.0) -> np.ndarray:
    """Šum se spádem slope_db na oktávu (−3 růžový, −6 hnědý), normovaný na RMS 1."""
    spec = np.fft.rfft(r.standard_normal(n))
    raw = np.fft.rfftfreq(n, 1 / SR)
    f = np.maximum(raw, 40.0)
    # pod 40 Hz už spád neroste a pod 30 Hz šum strmě padá: žádný podzvuk (hnědý šum by ho jinak měl nejvíc)
    spec *= (f / 1000.0) ** (slope_db / 6.0206) * _hp(raw, SUB_CUT, 4)
    spec[0] = 0.0
    x = np.fft.irfft(spec, n)
    return x / max(1e-12, rms(x))


# ---- filtry ve frekvenční oblasti --------------------------------------------------------------------
def _response(x: np.ndarray, mag, extra: float = 0.05) -> np.ndarray:
    n = len(x)
    m = 1 << int(math.ceil(math.log2(n + int(extra * SR) + 16)))
    f = np.fft.rfftfreq(m, 1 / SR)
    h = mag(f)
    if x.ndim == 1:
        return np.fft.irfft(np.fft.rfft(x, m) * h, m)[:n]
    return np.fft.irfft(np.fft.rfft(x, m, axis=0) * h[:, None], m, axis=0)[:n]


def _lp(f, fc, order):
    return 1.0 / np.sqrt(1.0 + (f / max(fc, 1.0)) ** (2 * order))


def _hp(f, fc, order):
    ff = np.maximum(f, 1e-3)
    return 1.0 / np.sqrt(1.0 + (max(fc, 1.0) / ff) ** (2 * order))


def lowpass(x, fc, order=2):
    return _response(x, lambda f: _lp(f, fc, order))


def highpass(x, fc, order=2):
    return _response(x, lambda f: _hp(f, fc, order))


def bandpass(x, lo, hi, order=2):
    return _response(x, lambda f: _lp(f, hi, order) * _hp(f, lo, order))


def peaking(f, fc, q, gain_db):
    """Zvon ekvalizéru (magnituda), pro skládání do tvaru: x = shape(x, lambda f: peaking(...) * ...)."""
    g = 10 ** (gain_db / 20) - 1
    return 1 + g / (1 + ((f - fc) / (fc / q / 2)) ** 2)


def shelf(f, fc, gain_db, high=True):
    """Šelf ekvalizéru (magnituda): nad fc (high) nebo pod fc zesílí/zeslabí o gain_db, plynule."""
    g = 10 ** (gain_db / 20)
    w = 1.0 / (1.0 + (np.maximum(f, 1e-3) / fc) ** 2)        # 1 dole, 0 nahoře
    return (g + (1 - g) * w) if high else (1 + (g - 1) * w)


def shape(x, mag):
    return _response(x, mag)


def tilt(x, db_per_octave):
    return _response(x, lambda f: (np.maximum(f, 20) / 1000.0) ** (db_per_octave / 6.0206))


def contour(x, points):
    """Barva zvuku lomenou křivkou: points = [(Hz, dB), …], mezi body lineárně v logaritmu kmitočtu, za kraji drží."""
    fx = np.log2([p[0] for p in points])
    gy = [p[1] for p in points]
    return _response(x, lambda f: 10 ** (np.interp(np.log2(np.maximum(f, 10.0)), fx, gy) / 20))


def resonance(f, fc, bw):
    """Magnituda dvoupólového rezonátoru (formant), DC = 1."""
    return fc ** 2 / np.sqrt((fc ** 2 - f ** 2) ** 2 + (bw * f) ** 2)


def iir(x: np.ndarray, b, a, tail: float = 1.0) -> np.ndarray:
    """Kauzální IIR filtr (b, a) vyhodnocený přes FFT; tail = jak dlouho odezva doznívá (doplnění nulami)."""
    n = len(x)
    m = 1 << int(math.ceil(math.log2(n + int(tail * SR) + 16)))
    w = np.exp(-2j * np.pi * np.fft.rfftfreq(m))
    num = sum(bk * w ** k for k, bk in enumerate(b))
    den = sum(ak * w ** k for k, ak in enumerate(a))
    h = num / den
    if x.ndim == 1:
        return np.fft.irfft(np.fft.rfft(x, m) * h, m)[:n]
    return np.fft.irfft(np.fft.rfft(x, m, axis=0) * h[:, None], m, axis=0)[:n]


def convolve(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    n = len(a) + len(b) - 1
    m = 1 << int(math.ceil(math.log2(n)))
    return np.fft.irfft(np.fft.rfft(a, m) * np.fft.rfft(b, m), m)[:n]


# ---- STFT (časově proměnné filtry, formanty) -----------------------------------------------------------
FRAME, HOP = 1024, 256


def stft_filter(x: np.ndarray, mag_at) -> np.ndarray:
    """Časově proměnný filtr: mag_at(t, f) vrací magnitudu pro čas t (s) a frekvence f (Hz) jednoho okna."""
    n = len(x)
    win = np.hanning(FRAME + 1)[:-1]
    padded = np.concatenate([np.zeros(FRAME), x, np.zeros(FRAME + HOP)])
    out = np.zeros(len(padded))
    norm = np.zeros(len(padded))
    f = np.fft.rfftfreq(FRAME, 1 / SR)
    for start in range(0, len(padded) - FRAME, HOP):
        seg = padded[start:start + FRAME] * win
        t = (start + FRAME / 2 - FRAME) / SR
        spec = np.fft.rfft(seg) * mag_at(t, f)
        out[start:start + FRAME] += np.fft.irfft(spec, FRAME) * win
        norm[start:start + FRAME] += win ** 2
    out = out / np.maximum(norm, 1e-6)
    return out[FRAME:FRAME + n]


# ---- tvary a obálky ------------------------------------------------------------------------------------
def adsr(n: int, attack: float, decay: float, sustain: float = 0.0, release: float = 0.0, curve: float = 1.0) -> np.ndarray:
    """Obálka: náběh, pokles na sustain (exponenciálně s časovou konstantou decay), dojezd na konci."""
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1) ** curve
    d = sustain + (1 - sustain) * np.exp(-np.maximum(t - attack, 0) / max(decay, 1e-4))
    e = a * d
    if release > 0:
        k = min(n, int(release * SR))
        e[n - k:] *= np.linspace(1, 0, k) ** 2
    return e


def bell_env(n: int, peak: float, rise_pow: float = 2.0, fall: float = 0.25) -> np.ndarray:
    """Obálka s vrcholem v čase peak (s): pomalý náběh, rychlejší pád (svisty, nabíjení)."""
    t = np.arange(n) / SR
    up = np.clip(t / max(peak, 1e-3), 0, 1) ** rise_pow
    down = np.exp(-np.maximum(t - peak, 0) / max(fall, 1e-3))
    return up * down


def decay_sine(freq, seconds, tau, phase=0.0, chirp=0.0):
    """Tlumená sinusovka (mód rezonance, bublina). chirp = relativní změna frekvence za sekundu."""
    t = t_axis(seconds)
    f = freq * (1 + chirp * t)
    return np.sin(2 * math.pi * np.cumsum(f) / SR + phase) * np.exp(-t / tau)


def modal(excitation: np.ndarray, modes, seconds: float) -> np.ndarray:
    """Rezonující těleso: buzení protažené sadou módů [(frekvence, doba doznění, hlasitost)]."""
    t = t_axis(seconds)
    m = np.asarray(list(modes), dtype=float).reshape(-1, 3)
    ir = np.zeros(len(t))
    for k in range(0, len(m), 16):          # po částech, ať se u dlouhých doznění nealokují stovky MB
        f, tau, g = m[k:k + 16, 0:1], m[k:k + 16, 1:2], m[k:k + 16, 2:3]
        ir += (g * np.sin(2 * math.pi * f * t[None, :]) * np.exp(-t[None, :] / tau)).sum(axis=0)
    return convolve(excitation, ir)[:len(excitation) + len(t) - 1]


def mode_bank(r, lo: float, hi: float, count: int, q=(8.0, 20.0), slope: float = 0.0, tau_max: float = 1.0):
    """Hustá sada neharmonických módů mezi lo a hi (Hz): náhodné kmitočty (mimo jakékoli ladění), doznění podle
    jakosti q (τ = Q / πf), hlasitost se spádem slope dB/okt. Hodně módů s nízkou jakostí = těleso, ne tón."""
    freqs = np.exp(r.uniform(math.log(lo), math.log(hi), count))
    qs = r.uniform(q[0], q[1], count)
    taus = np.minimum(qs / (math.pi * freqs), tau_max)
    gains = r.uniform(0.4, 1.0, count) * (freqs / lo) ** (slope / 6.0206)
    return np.stack([freqs, taus, gains], axis=1)


def band_noise(n: int, r, lo: float, hi: float, slope_db: float = -3.0, order: int = 2) -> np.ndarray:
    """Šum v pásmu lo–hi se spádem slope_db/okt., RMS 1. Filtruje se před obálkou (žádné předznění náběhu)."""
    spec = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    spec *= (np.maximum(f, 20.0) / 1000.0) ** (slope_db / 6.0206) * _lp(f, hi, order) * _hp(f, max(lo, SUB_CUT), order)
    spec[0] = 0.0
    x = np.fft.irfft(spec, n)
    return x / max(1e-12, rms(x))


def band_split(x: np.ndarray, lo: float, hi: float, count: int) -> tuple[np.ndarray, np.ndarray]:
    """Rozdělí zvuk na `count` sousedních pásem mezi lo a hi (Hz, dělení po stejných intervalech); krajní pásma berou
    i to, co je pod lo a nad hi. Součet pásem dá zase původní zvuk. Vrací (pásma, jejich středy)."""
    n = len(x)
    m = 1 << int(math.ceil(math.log2(n + int(0.05 * SR) + 16)))
    f = np.log2(np.maximum(np.fft.rfftfreq(m, 1 / SR), 1.0))
    centres = np.log2(lo) + (np.arange(count) + 0.5) * (np.log2(hi) - np.log2(lo)) / count
    where = np.interp(f, centres, np.arange(count))                     # poloha kmitočtu mezi středy pásem
    spec = np.fft.rfft(x, m)
    out = np.empty((count, n))
    for k in range(count):
        out[k] = np.fft.irfft(spec * np.sin(0.5 * np.pi * np.clip(1 - np.abs(where - k), 0, 1)) ** 2, m)[:n]
    return out, 2 ** centres


def live(x: np.ndarray, r, seconds: float = 0.04, depth: float = 0.7, lo: float = 150.0, hi: float = 9000.0,
         count: int = 6) -> np.ndarray:
    """Živá textura: tření, látka, dech, vítr ani plamen nedrží stálou barvu – každé pásmo sílí a slábne po svém
    (turbulence, jednotlivé doteky). seconds = jak rychle, depth = jak moc. Úroveň celku zůstane."""
    bands, _ = band_split(x, lo, hi, count)
    before = rms(x)
    out = sum(b * np.clip(1 + depth * 1.2 * wander(len(x), r, seconds * r.uniform(0.7, 1.4)), 0.04, 2.8) for b in bands)
    return out * (before / max(1e-12, rms(out)))


def ricker(fc: float, seconds: float = 0.06) -> np.ndarray:
    """Tlakový pulz (Rickerova vlnka) se středem fc: jeden širokopásmový „buch“, žádný tón."""
    n = n_of(seconds)
    t = np.arange(n) / SR - min(seconds / 2, 1.2 / fc)
    a = (math.pi * fc * t) ** 2
    return (1 - 2 * a) * np.exp(-a) * np.minimum(1.0, np.arange(n) / 24.0)


def grain_field(n: int, r, rate, tau: float = 0.002, amp_pow: float = 2.0) -> np.ndarray:
    """Husté zrnění vektorově: bílý šum × řada náhodných krátkých obálek. rate = zrnek/s (číslo nebo pole)."""
    hits = (r.random(n) < np.asarray(rate) / SR) * r.random(n) ** amp_pow
    k = max(2, int(tau * 6 * SR))
    env = convolve(hits, np.exp(-np.arange(k) / (tau * SR)))[:n]
    return r.standard_normal(n) * env


def wander(n: int, r, seconds: float, depth: float = 1.0) -> np.ndarray:
    """Pomalé náhodné bloudění kolem nuly (směrodatná odchylka ≈ depth), vyhlazené na seconds."""
    k = max(1, int(seconds * SR))
    if k >= n:
        return np.full(n, float(r.standard_normal()) * depth * 0.5)
    step = max(1, k // 8)
    m = n // step + 3
    coarse = smooth_plain(r.standard_normal(m + 16), 8)[:m]
    coarse = coarse / max(1e-9, coarse.std())
    return np.interp(np.arange(n) / step, np.arange(m), coarse) * depth


def smooth_plain(x: np.ndarray, k: int) -> np.ndarray:
    """Klouzavý průměr přes k vzorků (stejná délka)."""
    if k <= 1:
        return x
    return np.convolve(x, np.ones(k) / k, mode="same")


def grains(seconds: float, r, rate: float, length=(0.001, 0.006), lo=800, hi=6000, amp_pow: float = 2.0,
           env=None) -> np.ndarray:
    """Zrnité praskání: Poissonův proud krátkých šumových zrnek (oheň, sníh, štěrk, šustění)."""
    n = n_of(seconds)
    out = np.zeros(n)
    count = r.poisson(rate * seconds)
    times = np.sort(r.uniform(0, seconds, count))
    for t0 in times:
        if env is not None and r.random() > env(t0):
            continue
        k = n_of(r.uniform(*length))
        g = r.standard_normal(k) * np.exp(-np.arange(k) / (k / 3.5)) * (r.random() ** amp_pow)
        place(out, g, int(t0 * SR))
    return bandpass(out, lo, hi) if lo or hi else out


def bubble(radius_mm: float, seconds: float = 0.06, r=None, rise: float = 1.0) -> np.ndarray:
    """Minnaertova bublina: tón f ≈ 3,26 kHz / poloměr v mm, stoupá a rychle doznívá."""
    f = 3260.0 / max(radius_mm, 0.3)
    tau = max(0.004, min(0.05, 0.02 * (radius_mm / 3) ** 0.8))
    return decay_sine(f, seconds, tau, chirp=rise * 3.0)       # frekvence stoupá, jak bublina vyplouvá


def resample(x: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    if sr_in == sr_out:
        return x
    n_out = int(round(len(x) * sr_out / sr_in))
    if x.ndim == 1:
        return _rs1(x, n_out)
    return np.stack([_rs1(x[:, c], n_out) for c in range(x.shape[1])], axis=1)


def _rs1(x: np.ndarray, n_out: int) -> np.ndarray:
    spec = np.fft.rfft(x)
    m = n_out // 2 + 1
    if m <= len(spec):
        spec = spec[:m]
    else:
        spec = np.concatenate([spec, np.zeros(m - len(spec), dtype=complex)])
    return np.fft.irfft(spec, n_out) * (n_out / len(x))


def repitch(x: np.ndarray, semitones: float) -> np.ndarray:
    """Změní výšku i délku (jako zrychlená páska) – variace opakovaných zvuků."""
    if abs(semitones) < 1e-3:
        return x
    ratio = 2 ** (semitones / 12)
    n_out = max(2, int(round(len(x) / ratio)))
    pos = np.arange(n_out) * ratio
    idx = np.minimum(pos.astype(int), len(x) - 2)
    frac = pos - idx
    if x.ndim == 1:
        return x[idx] * (1 - frac) + x[idx + 1] * frac
    return x[idx] * (1 - frac)[:, None] + x[idx + 1] * frac[:, None]


# ---- měření barvy (kontrola knihovny a mixu) ------------------------------------------------------------
def spectrum(x: np.ndarray, nfft: int = 4096) -> tuple[np.ndarray, np.ndarray]:
    """Průměrné výkonové spektrum (Welch, Hannovo okno, poloviční překryv): (kmitočty, výkon)."""
    x = x if x.ndim == 1 else x.mean(axis=1)
    if len(x) < nfft:
        x = np.pad(x, (0, nfft - len(x)))
    win = np.hanning(nfft)
    starts = range(0, len(x) - nfft + 1, nfft // 2)
    acc = sum(np.abs(np.fft.rfft(x[s:s + nfft] * win)) ** 2 for s in starts)
    return np.fft.rfftfreq(nfft, 1 / SR), acc / max(1, len(starts))


def tone_prominence(x: np.ndarray) -> tuple[float, float]:
    """Nejvýraznější čistý tón: o kolik dB vyčnívá špička spektra nad medián svého okolí (±1/3 oktávy).

    Šum a hustá tělesa dávají do ~12 dB; jediný zřetelný tón („pípnutí“, marimba, sinusovka) 20–70 dB.
    Počítají se jen složky do 30 dB pod maximem a mezi 60 Hz a 16 kHz. Vrací (dB, Hz)."""
    f, p = spectrum(x)
    lp = 10 * np.log10(p + 1e-20)
    lo_i, hi_i = np.searchsorted(f, f / 1.26), np.searchsorted(f, f * 1.26)
    use = np.nonzero((f >= 60) & (f <= 16000) & (lp >= lp[(f >= 100) & (f <= 16000)].max() - 30))[0]
    best, where = 0.0, 0.0
    for i in use:
        d = lp[i] - float(np.median(lp[lo_i[i]:max(hi_i[i], lo_i[i] + 1)]))
        if d > best:
            best, where = d, float(f[i])
    return best, where


def third_octaves(x: np.ndarray, lo: float = 40.0, count: int = 27, nfft: int = 2048) -> np.ndarray:
    """Barva zvuku pro porovnávání: hladiny (dB) třetinooktávových pásem od lo z průměrného spektra."""
    if len(x) < nfft:
        x = np.pad(x, (0, nfft - len(x)))
    frames = np.lib.stride_tricks.sliding_window_view(x, nfft)[::nfft // 4] * np.hanning(nfft)
    power = (np.abs(np.fft.rfft(frames, axis=1)) ** 2).mean(axis=0)
    f = np.fft.rfftfreq(nfft, 1 / SR)
    edges = lo * 2 ** (np.arange(count + 1) / 3)
    return np.array([10 * math.log10(float(power[(f >= a) & (f < b)].sum()) + 1e-20) for a, b in zip(edges[:-1], edges[1:])])


def color_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Rozdíl barvy dvou zvuků (dB): střední kvadratický rozdíl hladin pásem bez ohledu na celkovou hlasitost."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    return float(np.sqrt(np.mean((d - d.mean()) ** 2)))


def shape_curve(x: np.ndarray, seconds: float = 2.0) -> np.ndarray:
    """Průběh zvuku pro porovnávání: obálka 10 ms po 5 ms od začátku, nejvýš `seconds` po vrcholu, vrchol = 1."""
    env = envelope(x, 0.01)[::SR // 200]
    top = float(env.max())
    return env[:int(np.argmax(env)) + int(seconds * 200)] / top if top > 0 else env[:1]


def shape_match(a: np.ndarray, b: np.ndarray) -> float:
    """Korelace průběhů dvou zvuků (z shape_curve) po zarovnání vrcholů; 1 = stejný tvar obálky."""
    ia, ib = int(np.argmax(a)), int(np.argmax(b))
    if ia > ib:
        a = a[ia - ib:]
    else:
        b = b[ib - ia:]
    n = min(len(a), len(b), 400)
    if n < 4 or float(np.std(a[:n])) < 1e-9 or float(np.std(b[:n])) < 1e-9:
        return 1.0
    return float(np.corrcoef(a[:n], b[:n])[0, 1])


def one_burst(x: np.ndarray) -> float:
    """Jak moc je zvuk „jeden šumový záblesk“: podíl energie spektrogramu (94 Hz–18,7 kHz), který vysvětlí jediný
    součin stálé spektrum × obálka. Šum s jakoukoli obálkou a filtrem dá ≈ 0,785; zvuk složený z dílčích dějů
    s různou barvou v různých chvílích (šplouchnutí, tříštění, úlomky) vyjde níž."""
    nfft = 1024
    x = np.pad(x, (nfft // 2, max(nfft // 2, nfft - len(x))))            # i náběh hned na začátku souboru se musí započítat
    frames = np.lib.stride_tricks.sliding_window_view(x[:int(6.0 * SR)], nfft)[::256] * np.hanning(nfft)
    sv = np.linalg.svd(np.abs(np.fft.rfft(frames, axis=1))[:, 2:400], compute_uv=False)
    return float(sv[0] ** 2 / max(1e-30, float((sv ** 2).sum())))


def band_share(x: np.ndarray, lo: float, hi: float) -> float:
    """Podíl energie (0..1) v pásmu lo–hi Hz."""
    x = x if x.ndim == 1 else x.mean(axis=1)
    spec = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    total = float(spec[f > 0].sum())
    return float(spec[(f >= lo) & (f < hi)].sum()) / total if total > 0 else 0.0


def small_speaker(x: np.ndarray, cutoff: float = 150.0) -> np.ndarray:
    """Model malých reproduktorů (notebook, telefon): strmá horní propust, nad 14 kHz nic."""
    return lowpass(highpass(x, cutoff, 4), 14000, 2)


# ---- měření hlasitosti (ITU-R BS.1770-4 / EBU R128) ----------------------------------------------------
def _k_weight(x: np.ndarray) -> np.ndarray:
    # Koeficienty K-váhy přepočtené pro 48 kHz (BS.1770): shelving + RLB horní propust.
    b1, a1 = (1.53512485958697, -2.69169618940638, 1.19839281085285), (1.0, -1.69065929318241, 0.73248077421585)
    b2, a2 = (1.0, -2.0, 1.0), (1.0, -1.99004745483398, 0.99007225036621)
    return iir(iir(x, b1, a1, 0.2), b2, a2, 1.0)


def loudness(x: np.ndarray) -> dict:
    """Integrovaná hlasitost (LUFS), krátkodobé maximum a LRA; x je stereo (n, 2) nebo mono při 48 kHz."""
    x = x if x.ndim == 2 else x[:, None]
    k = _k_weight(x)
    block, step = int(0.4 * SR), int(0.1 * SR)
    power = (k ** 2).sum(axis=1)
    c = np.concatenate([[0.0], np.cumsum(power)])
    starts = np.arange(0, max(1, len(power) - block + 1), step)
    z = (c[np.minimum(starts + block, len(power))] - c[starts]) / block
    lk = -0.691 + 10 * np.log10(np.maximum(z, 1e-20))
    gated = z[lk > -70]
    if not len(gated):
        return {"integrated": -99.0, "short_max": -99.0, "lra": 0.0}
    rel = -0.691 + 10 * math.log10(gated.mean()) - 10
    final = z[(lk > -70) & (lk > rel)]
    integrated = -0.691 + 10 * math.log10(final.mean()) if len(final) else -99.0
    sblock = int(3 * SR)
    sstarts = np.arange(0, max(1, len(power) - sblock + 1), step)
    sz = (c[np.minimum(sstarts + sblock, len(power))] - c[sstarts]) / sblock
    sl = -0.691 + 10 * np.log10(np.maximum(sz, 1e-20))
    sg = sl[sl > -70]
    if len(sg):
        sg = sg[sg > (-0.691 + 10 * math.log10(np.mean(10 ** ((sg + 0.691) / 10))) - 20)]
    lra = float(np.percentile(sg, 95) - np.percentile(sg, 10)) if len(sg) > 1 else 0.0
    return {"integrated": round(integrated, 2), "short_max": round(float(sl.max()), 2), "lra": round(lra, 2)}


def true_peak(x: np.ndarray, oversample: int = 4) -> float:
    """Skutečná špička (dBTP) z převzorkování ×4."""
    x = x if x.ndim == 2 else x[:, None]
    best = 0.0
    edge = 256
    for c in range(x.shape[1]):
        for start in range(0, len(x), SR * 4):
            a = max(0, start - edge)
            seg = x[a:start + SR * 4 + edge, c]
            up = _rs1(seg, len(seg) * oversample)
            lo = (start - a) * oversample                 # okraje úseku (Gibbsův jev) se nepočítají
            hi = min(len(up), (start - a + SR * 4) * oversample)
            best = max(best, float(np.abs(up[lo:hi]).max()) if hi > lo else 0.0)
    return db(best)


def limit(x: np.ndarray, ceiling_db: float = -1.5, lookahead: float = 0.004, release: float = 0.08) -> np.ndarray:
    """Omezovač s předstihem na skutečnou špičku: zeslabí jen to, co by přesáhlo strop."""
    ceil = undb(ceiling_db)
    up = np.stack([_rs1(x[:, c], len(x) * 4) for c in range(x.shape[1])], axis=1)
    peak = np.abs(up).max(axis=1).reshape(-1, 4).max(axis=1)
    need = np.minimum(1.0, ceil / np.maximum(peak, 1e-9))
    k = max(1, int(lookahead * SR))
    win = np.lib.stride_tricks.sliding_window_view(np.concatenate([need, np.ones(k)]), k + 1).min(axis=1)[:len(need)]
    # zpětný klouzavý průměr minim v okně předstihu: každý člen průměru pokrývá i aktuální vzorek,
    # takže zisk nikdy nepřekročí potřebu a přitom se mění plynule
    c = np.concatenate([np.zeros(1), np.cumsum(np.concatenate([np.ones(k), win]))])
    gain = (c[k + 1:] - c[1:len(c) - k]) / k
    gain = np.minimum(gain[:len(need)], need)
    blk = 32
    blocks = gain[:len(gain) // blk * blk].reshape(-1, blk).min(axis=1)
    rel = 1 - math.exp(-blk / (release * SR))
    level, held = 1.0, np.empty(len(blocks))
    for i, low in enumerate(blocks):        # pomalý dojezd zisku zpět k 1
        level = min(low, level + (1 - level) * rel)
        held[i] = level
    curve = np.interp(np.arange(len(gain)), np.arange(len(held)) * blk + blk / 2, held)
    return x * np.minimum(curve, gain)[:, None]

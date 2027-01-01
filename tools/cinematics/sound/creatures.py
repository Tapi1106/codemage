"""Hlasy a pohyby tvorů a bossů (lidské postavy ve filmech hlas nemají – jejich repliky nesou titulky).

Hlas je znělý (řada hlasivkových pulzů s malým chvěním), ne šum – ale není to podladěný člověk: hlas se
chvílemi láme do zdvojené periody, krátce vypadává, trhá ho nepravidelné chrčení, hrdlo má formanty tvora
(první vysoko, silný třetí kolem 2–3 kHz) a výška, délka i průběh se losují. Druhy se liší stavbou:
  beast    hrudní řev: plný znělý hlas, hruď pod ním
  reptile  hluboké znělé dunění, nad ním hrdelní sykot a zrnité nepravidelné chrastění
  stone    dutý roh ze skály: znělý hlas s úzkými rezonancemi; kamení pod ním jen tiše drhne a praská
Každý boss může mít vlastní profil hlasu (údaj `profile` události) – stálé rysy tvora, na kterých se varianty
jednotlivých řevů liší jen průběhem.
  insect   žádné hrdlo: blána drnčí (160–600 Hz), krunýř drhne v nepravidelných dávkách (0,8–2,2 kHz) a kusadla cvakají
Krátké hlasy v detailu (snarl) mají tři podoby: low = hluboké zavrčení, high = druhá hlava výš a s třením, snap =
trhnutí před útokem. Tvor se dvěma hlavami tak má dva různé hlasy.
"""
from __future__ import annotations

import math

import numpy as np

from .dsp import (SR, adsr, band_noise, bell_env, colored, contour, convolve, grain_field, grains, highpass, live, lowpass, n_of,
                  pad_to, place, rng, stft_filter, wander)
from .dsp import undb as dsp_undb
from .synth import bubbles, cloth, chitin, layer, lvl, nb, paper, scrape, settle, splash, struck, u

SIZES = ("small", "big", "huge")
KINDS = ("beast", "reptile", "stone", "insect")
SNARLS = ("low", "high", "snap")                # krátký hlas v detailu: první hlava, druhá hlava, trhnutí před útokem
BITES = ("beast", "insect")
MOVES = ("stone", "scales", "wings", "breath", "sniff", "claws", "pant", "slime", "archive")

#: (základní výška Hz, délka s, měřítko formantů) podle velikosti
_SIZE = {"small": (175.0, 1.25, 1.4), "big": (96.0, 2.1, 1.0), "huge": (68.0, 2.9, 0.8)}
#: formanty (Hz), jejich šířky a síly. Nejsou to lidské samohlásky: první formant je vysoko (rozevřená tlama,
#: 450–850 Hz) a třetí kolem 2–3,5 kHz je skoro stejně silný jako první – to dává řevu „kovový“ řez tvora.
_TRACT = {
    "beast":   ((590.0, 1250.0, 2350.0, 3400.0), (150.0, 220.0, 300.0, 520.0), (1.0, 0.55, 0.6, 0.18)),
    "reptile": ((820.0, 2100.0, 3600.0, 5600.0), (300.0, 480.0, 650.0, 900.0), (1.0, 0.7, 0.6, 0.4)),
    "stone":   ((480.0, 940.0, 1900.0, 2800.0), (110.0, 170.0, 240.0, 400.0), (1.0, 0.45, 0.5, 0.12)),
    "insect":  ((430.0, 1050.0, 1750.0, 2600.0), (220.0, 380.0, 520.0, 700.0), (1.0, 0.8, 0.6, 0.25)),
}


def profile_of(creature: str, size: str, profile: str = "") -> dict:
    """Stálé rysy hlasu jednoho tvora (stejné pro všechny jeho řevy)."""
    p = rng(f"voice/{creature}/{size}/{profile}")
    base, length, scale = _SIZE[size]
    formants, widths, amps = _TRACT[creature]
    return {
        "f0": base * p.uniform(0.88, 1.15) * {"beast": 1.0, "reptile": 0.85, "stone": 0.9, "insect": 0.7}[creature],
        "length": length * p.uniform(0.9, 1.1),
        "formants": [f * scale * p.uniform(0.9, 1.12) for f in formants],
        "widths": [w * scale ** 0.5 * p.uniform(0.9, 1.25) for w in widths],
        "amps": [a * p.uniform(0.8, 1.2) for a in amps],
        "rough_rate": p.uniform(22, 48),          # hrubé chvění (trhnutí za sekundu)
        "rough": p.uniform(0.3, 0.55) * {"beast": 0.75, "reptile": 0.7, "stone": 0.7, "insect": 0.8}[creature],
        "sub": p.uniform(0.5, 0.9) * (0.6 if creature == "beast" else 1.0),    # síla zdvojování periody, když se hlas láme
        "noise": {"beast": -16.0, "reptile": -14.0, "stone": -10.0, "insect": -10.0}[creature] + p.uniform(-1.5, 1.5),   # dech vůči hlasu (dB)
        "tilt": p.uniform(-0.4, 0.4) + {"beast": 0.0, "reptile": 0.3, "stone": -0.2, "insect": 0.0}[creature],
    }


def rattle(r, n: int, rate: float, jitter: float = 0.2, tau: float = 0.3) -> np.ndarray:
    """Nepravidelné trhání (chrčení, chrastítko plaza): řada krátkých rázů, jejichž rozestup kolísá o ± jitter
    a síla se losuje – žádná pravidelná (čtvercová ani sinusová) modulace. Vrací obálku 0..1."""
    speed = rate * np.clip(1 + 0.3 * wander(n, r, 0.4), 0.5, 1.6)
    out = np.zeros(n)
    at = r.uniform(0, 1 / rate)
    while at < n / SR:
        i = int(at * SR)
        out[i] = r.uniform(0.35, 1.0)
        at += (1 + r.uniform(-jitter, jitter)) / float(speed[i])
    k = n_of(4 * tau / rate)
    env = convolve(out, np.exp(-np.arange(k) / (tau / rate * SR)))[:n]
    return np.clip(env, 0.0, 1.0)


def voice(r, f0: np.ndarray, chaos: np.ndarray, sub_level: float, noise_db: float, open_q: float = 0.75) -> tuple:
    """Znělý zdroj hlasu tvora: řada pulzů s malým chvěním periody (1–3 %). Nepravidelnost se nepřidává šumem,
    ale tak, jak se láme skutečný hlas: v úsecích chaosu se zdvojí perioda (hluboké chrčení pod základní výškou)
    a hlas krátce vypadne. Dech (šum) je aspoň 7 dB pod hlasem a proudí jen otevřenou hlasivkou.
    Vrací (zdroj s RMS ≈ 1, otevření hlasivek 0..1)."""
    n = len(f0)
    broken = np.clip((chaos - 0.45) / 0.3, 0.0, 1.0)
    src, opening = pulses(r, f0, 0.012 + 0.018 * chaos, 0.12, sub_level * broken, open_q)
    src = src / max(1e-9, float(np.sqrt(np.mean(src ** 2))))
    gaps = np.ones(n)
    for _ in range(r.poisson(1.5 * n / SR)):                         # hlas se krátce zadrhne
        c, w = r.uniform(0, n / SR), r.uniform(0.012, 0.03)
        gaps *= 1 - r.uniform(0.4, 0.9) * np.exp(-((np.arange(n) / SR - c) / w) ** 2) * (chaos > 0.3)
    return src * gaps + colored(n, r, -4.0) * dsp_undb(noise_db) * (0.4 + 0.6 * opening), opening


def pulses(r, f0: np.ndarray, jitter: np.ndarray, shimmer: float, sub: np.ndarray, open_q: float = 0.7) -> tuple:
    """Hrubé hlasivkové pulzy. jitter = roztřesení periody (pole 0..0,3), sub = zdvojování periody (pole 0..1:
    každý druhý pulz zeslábne a opozdí se – vznikne hluboké chrčení pod základní výškou)."""
    n = len(f0)
    f = f0 * np.clip(1 + jitter * wander(n, r, 0.011), 0.4, 2.2)
    phase = np.cumsum(f) / SR
    cycle = np.floor(phase).astype(int)
    odd = (cycle % 2).astype(float)
    phase = phase - 0.12 * sub * odd                                     # každý druhý pulz se opozdí
    p = phase % 1.0
    amp = (1 + shimmer * r.standard_normal(cycle.max() + 3)[cycle]) * (1 - 0.75 * sub * odd)
    tp, tn = open_q * 0.75, open_q * 0.25
    g = np.where(p < tp, 0.5 * (1 - np.cos(np.pi * p / tp)), np.where(p < tp + tn, np.cos(0.5 * np.pi * (p - tp) / tn), 0.0))
    flow = g * np.clip(amp, 0.0, 3.0)
    return np.diff(flow, prepend=flow[0]) * SR / np.maximum(f, 25), g


def tract(x: np.ndarray, r, formants, widths, opening: np.ndarray, move: float = 0.25, amps=(1.0, 0.7, 0.4, 0.25)) -> np.ndarray:
    """Hrdlo tvora: formanty, které se hýbou s otevřením tlamy (F1) a samy od sebe (ostatní)."""
    n = len(x)
    t = np.arange(n) / SR
    drift = [np.exp(move * np.tanh(wander(n, r, 0.2))) for _ in formants]
    drift[0] = drift[0] * (0.78 + 0.45 * opening)

    def mag(tt, f):
        ff = np.maximum(f, 1.0)
        h = np.full_like(f, 0.015)
        for fc, bw, a, d in zip(formants, widths, amps, drift):
            c = fc * float(np.interp(tt, t, d))
            h += a / np.sqrt(1 + ((ff ** 2 - c ** 2) / (bw * ff)) ** 2)
        return h * np.sqrt(1 + (f / 900) ** 2) / (1 + (f / 7000) ** 2)
    return stft_filter(x, mag)


def _contour(r, n: int, length: float) -> tuple[np.ndarray, np.ndarray]:
    """Vylosuje průběh síly a výšky řevu (pokaždé jiný tvar: náběh, jeden či dva vrcholy, zlomy výšky)."""
    t = np.arange(n) / SR
    attack = r.uniform(0.05, 0.15)
    shape = r.integers(0, 4)
    if shape == 0:       # jeden dlouhý řev, který ke konci slábne
        pts_t, pts_v = [0, attack, 0.55 * length, length], [0, 1, r.uniform(0.6, 0.9), 0]
    elif shape == 1:     # krátké zavrčení a pak hlavní řev
        a = r.uniform(0.18, 0.3) * length
        pts_t = [0, attack, a, a + attack, r.uniform(0.6, 0.75) * length, length]
        pts_v = [0, r.uniform(0.5, 0.8), r.uniform(0.15, 0.3), 1, r.uniform(0.5, 0.8), 0]
    elif shape == 2:     # stupňuje se až skoro do konce
        pts_t, pts_v = [0, attack, r.uniform(0.6, 0.75) * length, length], [0, r.uniform(0.55, 0.75), 1, 0]
    else:                # dva vrcholy
        m = r.uniform(0.4, 0.55) * length
        pts_t, pts_v = [0, attack, m, m + 0.12 * length, length], [0, 1, r.uniform(0.35, 0.55), r.uniform(0.8, 1.0), 0]
    env = np.interp(t, pts_t, pts_v) ** 0.8
    env = env * (1 + 0.12 * wander(n, r, 0.08)).clip(0.6, 1.4)
    # výška: 3–5 opěrných bodů, tu a tam zlom (hlas přeskočí)
    k = int(r.integers(3, 6))
    xs = np.sort(np.concatenate([[0.0, 1.0], r.uniform(0.1, 0.9, k - 2)])) * length
    ys = r.uniform(0.72, 1.25, k)
    ys[0], ys[-1] = r.uniform(0.7, 0.95), r.uniform(0.5, 0.8)
    pitch = np.interp(t, xs, ys) * (1 + 0.05 * wander(n, r, 0.1))
    if r.random() < 0.6:
        a = r.uniform(0.2, 0.7) * length
        b = a + r.uniform(0.08, 0.3) * length
        pitch = np.where((t > a) & (t < b), pitch * r.uniform(1.25, 1.6), pitch)
    return env, pitch


def roar(r, size: str = "big", creature: str = "beast", profile: str = ""):
    """Řev tvora: znělý hlas (pulzy hlasivek, které se chvílemi lámou do chrčení), hrdlo se silným formantem
    kolem 2–3 kHz, nepravidelné hrubé trhání a jen tence dechu. Druhy se liší stavbou:
      beast    hrudní řev – nejplnější hlas, hruď duní pod ním
      reptile  hluboké znělé dunění, nad kterým syčí hrdlo a chrastí (zrnitě, nepravidelně)
      stone    dutý „roh ze skály“ – znělý hlas s úzkými rezonancemi, kamení pod ním jen tiše drhne a praská
    Bod synchronizace je nástup (dosažení poloviny síly)."""
    P = profile_of(creature, size, profile)
    # tvor zůstává týž, ale každý řev má jinak otevřenou tlamu a jinou barvu
    P = dict(P, formants=[f * r.uniform(0.9, 1.12) for f in P["formants"]], tilt=P["tilt"] + r.uniform(-0.6, 0.6),
             rough=P["rough"] * r.uniform(0.7, 1.3))
    length = P["length"] * r.uniform(0.75, 1.3)
    n = n_of(length)
    env, pitch = _contour(r, n, length)
    if creature == "insect":
        return highpass(stridor(r, env, P, pitch, clicks=r.uniform(9, 15)), 90, 2) * adsr(n, 0.004, 5.0, 1.0, 0.2), "rise"
    f0 = P["f0"] * r.uniform(0.94, 1.07) * pitch
    chaos = np.clip((0.35 if creature == "stone" else 0.27) + 0.55 * wander(n, r, 0.18), 0.0, 1.0)   # kde se hlas láme
    src, opening = voice(r, f0, chaos, P["sub"], P["noise"])
    x = tract(src * env, r, P["formants"], P["widths"], env, 0.25, P["amps"])
    x = np.tanh(u(x) * 2.4) * (1 - P["rough"] * rattle(r, n, P["rough_rate"], 0.3, 0.45) * (0.5 + 0.5 * env))
    parts = [(u(x), 0.0, 1.0)]
    if creature == "beast":              # hruď: temná rezonance pod hlasem, jen podklad
        parts.append((u(band_noise(n, r, 90, 300, -3) * env), 0.0, 0.12 if size != "small" else 0.06))
    elif creature == "reptile":          # hrdelní sykot a zrnité chrastění nad znělým duněním
        hiss_ = tract(colored(n, r, 0.5) * env ** 1.5, r, [f * 2.2 for f in P["formants"][:3]], [w * 2.5 for w in P["widths"][:3]], env)
        shake = 0.3 + 0.7 * rattle(r, n, r.uniform(24, 40), 0.25, 0.35)
        parts = [(u(lowpass(x, 1000, 1)), 0.0, 1.0), (u(highpass(hiss_, 2200, 2) * shake), 0.0, 0.22)]
    elif creature == "stone":            # kamení pod hlasem tiše drhne a sem tam praskne
        grind = band_noise(n, r, 300, 2500, -2.5) * env * (0.5 + 0.7 * wander(n, r, 0.03)).clip(0.05, 2.0)
        crack = pad_to(grains(length, r, r.uniform(15, 35), (0.002, 0.012), 700, 5000, 1.5), n) * env
        parts = [(u(lowpass(x, 2800, 1)), 0.0, 1.0), (u(grind), 0.0, 0.1), (u(crack), 0.0, 0.15)]      # dutě: bez ostrého vršku
    # tlama a jazyk se během řevu pořád hýbou: jednotlivá pásma hlasu se otevírají a zavírají, výška drží
    out = live(layer(*parts), r, r.uniform(0.1, 0.17), 0.85, 150, 6000, 6)
    tilt_ = 10 ** (P["tilt"] * np.log2(np.maximum(np.fft.rfftfreq(len(out), 1 / SR), 50) / 800) / 20)
    out = np.fft.irfft(np.fft.rfft(out) * tilt_, len(out))
    return highpass(out, 60, 2) * adsr(len(out), 0.004, 5.0, 1.0, 0.2), "rise"


def tame(x: np.ndarray, crest: float = 4.5) -> np.ndarray:
    """Zaoblí ojedinělé jehly (cvaknutí, ráz hrdla), které trčí nad hlas – jinak je v mixu musí krotit omezovač."""
    top = crest * float(np.sqrt(np.mean(x ** 2)))
    return np.tanh(x / top) * top if top > 0 else x


def stridor(r, env: np.ndarray, P: dict, pitch=1.0, clicks: float = 8.0, open_: float = 1.0) -> np.ndarray:
    """Hlas hmyzu nejde z hrdla: blána pod krunýřem nepravidelně drnčí (160–600 Hz), zuby krunýře o sebe drhnou
    v dávkách (0,8–2,2 kHz) a kusadla suše cvakají (10–30 ms). clicks = cvaknutí za sekundu, open_ = podíl tření."""
    n = len(env)
    rate = P["f0"] * pitch * (1 + 0.16 * wander(n, r, 0.05))
    src, opening = pulses(r, rate, np.full(n, 0.07), 0.35, np.clip(0.5 * wander(n, r, 0.12), 0, 1), 0.55)
    membrane = highpass(tract(src * env, r, [230.0, 400.0, 580.0], [90.0, 130.0, 170.0], opening, 0.3, (0.8, 1.0, 0.8)), 170, 3)
    teeth = grain_field(n, r, r.uniform(500, 900) * np.clip(1 + 0.6 * wander(n, r, 0.08), 0.2, 2.0), 0.0016, 1.2)
    bursts = rattle(r, n, r.uniform(11, 19), 0.5, r.uniform(0.35, 0.6)) ** 1.3
    rub = lowpass(highpass(teeth, 800, 2), 2200, 2) * bursts * env
    out = [(u(membrane) * (0.55 + 0.45 * rattle(r, n, r.uniform(20, 34), 0.4, 0.5)), 0.0, 1.0), (u(rub), 0.0, 1.15 * open_ * lvl(r, 2))]
    seconds, at = n / SR, r.uniform(0.02, 0.09)
    while at < seconds * 0.92:
        level = float(env[min(n - 1, int(at * SR))])
        out.append((u(chitin(r, r.uniform(1.0, 1.7))), at, r.uniform(0.25, 0.75) * level * open_))
        at += r.uniform(0.35, 1.9) / clicks
    return tame(live(pad_to(layer(*out), n)[:n], r, r.uniform(0.05, 0.09), 0.7, 160, 3500, 5))


def snarl(r, mode: str = "low", size: str = "big", creature: str = "beast", profile: str = ""):
    """Krátký hlas otevřené tlamy v detailu. low = hluboké zavrčení (150–500 Hz, náběh 60–100 ms), high = druhá hlava
    výš (400–1100 Hz) s třením v hrdle 1,4–2,6 kHz, snap = trhnutí 120–250 ms, když tlama prudce vyjede do útoku."""
    P = profile_of(creature, size, profile)
    scale = {"small": 1.3, "big": 1.0, "huge": 0.88}[size] * r.uniform(0.92, 1.1)
    hold = r.uniform(0.14, 0.24) if mode == "snap" else r.uniform(0.38, 0.68)
    n = n_of(hold + 0.1)
    t = np.arange(n) / SR
    attack = r.uniform(0.03, 0.05) if mode == "snap" else r.uniform(0.06, 0.1)
    env = np.interp(t, [0, attack, hold * r.uniform(0.5, 0.7), hold, hold + 0.1], [0, 1, r.uniform(0.6, 0.95), 0.25, 0]) ** 1.1
    if creature == "insect":
        x = stridor(r, env, P, {"low": 0.85, "high": 1.35, "snap": 1.6}[mode], clicks=18.0, open_={"low": 0.6, "high": 1.2, "snap": 1.4}[mode])
        return x * adsr(n, 0.004, 5.0, 1.0, 0.07), "rise"
    tone = {"low": 0.8, "high": 1.45, "snap": 1.25}[mode]
    glide = np.interp(t, [0, hold], [1.0, r.uniform(1.2, 1.45) if mode == "snap" else r.uniform(0.82, 1.05)])
    f0 = P["f0"] * tone * glide * r.uniform(0.94, 1.08) * (1 + 0.07 * wander(n, r, 0.05))
    src, _ = voice(r, f0, np.clip((0.5 if mode == "low" else 0.42) + 0.4 * wander(n, r, 0.07), 0, 1), P["sub"], P["noise"] + 1.0, 0.78)
    formants = {"low": (300.0, 520.0, 1050.0), "high": (520.0, 920.0, 1900.0), "snap": (430.0, 1050.0, 2100.0)}[mode]
    x = tract(src * env, r, [f * scale for f in formants], [110.0, 170.0, 320.0], env, 0.28, (1.0, 0.95, 0.5))
    purr = 0.35 + 0.65 * rattle(r, n, r.uniform(17, 26) if mode == "low" else r.uniform(27, 40), 0.35, 0.5)
    x = np.tanh(u(x) * 2.2) * purr
    parts = [(u(lowpass(x, 1500, 1) if mode == "low" else x), 0.0, 1.0)]
    if mode == "low":                                                       # sliny a dech v zavřeném hrdle
        parts.append((u(band_noise(n, r, 500, 1700, -2.0) * env * rattle(r, n, r.uniform(14, 22), 0.4, 0.3)), 0.0, 0.3))
    else:                                                       # vzduch se dře o jazyk a zuby
        rub = band_noise(n, r, 1400, 2600, -1.5) * env ** 1.4 * np.clip(0.45 + 0.8 * wander(n, r, 0.012), 0.03, 2.0)
        parts.append((u(rub), 0.0, 0.34 if mode == "high" else 0.42))
    out = live(layer(*parts), r, r.uniform(0.05, 0.09), 0.7, 150, 4500, 5)
    return highpass(out, 110, 2) * adsr(len(out), 0.004, 5.0, 1.0, 0.07), "rise"


def bite(r, kind: str = "beast"):
    """Čelisti sklapnou: šelmě se srazí tesáky (dvě tvrdá klapnutí a dutina čenichu), hmyzu se střihnou kusadla."""
    if kind == "insect":
        n = n_of(r.uniform(0.05, 0.09))
        shear = band_noise(n, r, 1100, 3200, -1.5) * np.linspace(0.1, 1, n) ** 2 * np.clip(0.5 + 0.9 * wander(n, r, 0.004), 0.05, 2) * adsr(n, 0.001, 5, 1, 0.006)
        at = n / SR
        return layer((u(shear), 0.0, 0.5), (u(chitin(r, 1.5)), at, 1.0), (u(chitin(r, 1.1)), at + r.uniform(0.012, 0.03), 0.6),
                     (u(nb(r, 0.12, 260, 720, 0.001, 0.015, -1)), at, 0.6)), at + 0.002
    parts = [(u(nb(r, 0.14, 210, 620, 0.001, r.uniform(0.014, 0.022), -1)), 0.0, 0.9)]
    at = 0.0
    for k in range(int(r.integers(2, 5))):
        clack = nb(r, 0.03, 1100, 3600, 0.0002, r.uniform(0.0015, 0.0035), -1)
        parts += [(u(clack), at, r.uniform(0.6, 1.0) * 0.75 ** k), (u(struck(r, clack, 900, 2800, 7, (5, 10), 0.04, -1)), at, 0.45 * 0.75 ** k)]
        at += r.uniform(0.007, 0.022)
    parts.append((settle(u(bubbles(r, 0.09, 5, 1.5, 5.0)), 0.05), 0.02, 0.14))            # sliny
    return settle(layer(*parts), 0.05), 0.003


def buzz(r, length: float = 0.8, size: str = "big"):
    """Třepot blanitých křídel: každý kmit je plácnutí blány (kmitočet kolísá, síla se losuje), nad ním šelestí žilky.
    Není to tón včely – velká křídla kmitají pomalu a nepravidelně."""
    big = {"small": 0.65, "big": 1.0, "huge": 1.3}[size]
    n = n_of(length + 0.16)
    t = np.arange(n) / SR
    env = np.interp(t, [0, 0.07, length * 0.8, length, length + 0.16], [0, 1, 0.85, 0.5, 0]) * np.clip(1 + 0.3 * wander(n, r, 0.12), 0.3, 1.6)
    beat = r.uniform(26, 38) / big * np.interp(t, [0, 0.12, length], [0.75, 1.0, r.uniform(0.8, 1.05)]) * (1 + 0.1 * wander(n, r, 0.06))
    phase = np.cumsum(beat) / SR
    k = np.floor(phase).astype(int)
    slap = np.exp(-(phase % 1.0) * r.uniform(3.5, 5.5)) * r.uniform(0.35, 1.0, k.max() + 2)[k]
    slap = lowpass(slap, 900, 1)
    membrane = band_noise(n, r, 190, 900, -2.0) * slap
    veins = band_noise(n, r, 900, 3400, -2.0) * slap ** 1.6 * np.clip(0.5 + 0.8 * wander(n, r, 0.01), 0.05, 2.0)
    out = live((u(membrane) + 0.55 * u(veins)) * env, r, 0.05, 0.6, 190, 4000, 5)
    return out * adsr(n, 0.004, 5.0, 1.0, 0.14), "rise"


def _throat(r, n: int) -> np.ndarray:
    """Hrdlo zabírá po skupinách pulzů (80–180 ms), každá jinak silná a mezi nimi síla jen poklesne: obálka 0..1."""
    t = np.arange(n) / SR
    env, at = np.zeros(n), 0.0
    while at < n / SR:
        d, amp = r.uniform(0.08, 0.18), r.uniform(0.45, 1.0)
        env = np.maximum(env, amp * np.interp(t, [at, at + 0.02, at + d * 0.6, at + d + 0.05], [0, 1, 0.8, 0]))
        at += d + r.uniform(0.02, 0.09)
    return env


def growl(r, size: str = "big", creature: str = "beast", profile: str = ""):
    """Vrčení: tentýž hlas jako v řevu, ale se zavřenou tlamou – níž, temněji (bez horního formantu) a po
    jednotlivých nepravidelných dávkách pulzů (chrčení), takže se od řevu liší barvou i průběhem. I tak nese
    dost středů, aby bylo slyšet z malých reproduktorů."""
    P = profile_of(creature, size, profile)
    P = dict(P, formants=[f * r.uniform(0.9, 1.12) for f in P["formants"]])
    length = {"small": 1.0, "big": 1.4, "huge": 1.8}[size] * r.uniform(0.7, 1.35)
    n = n_of(length)
    if creature == "insect":
        env = bell_env(n, length * r.uniform(0.25, 0.5), 0.8, length * 0.4) * (0.35 + 0.65 * _throat(r, n))
        return highpass(stridor(r, env, P, 0.8, clicks=r.uniform(5, 9), open_=0.75), 90, 2) * adsr(n, 0.004, 5.0, 1.0, 0.2), "rise"
    t = np.arange(n) / SR
    skew = r.uniform(0.5, 1.8)
    env = np.sin(np.pi * np.clip(t / length, 0, 1) ** skew) ** 0.7
    if r.random() < 0.5:                                               # vrčení ve dvou nádeších
        env = env * (1 - r.uniform(0.5, 0.85) * np.exp(-((t - r.uniform(0.35, 0.65) * length) / (0.06 * length)) ** 2))
    purr = (0.3 + 0.7 * rattle(r, n, r.uniform(15, 27), 0.3, 0.5)) * (0.22 + 0.78 * _throat(r, n))     # chrčení ve skupinách
    f0 = P["f0"] * 0.74 * (1 + 0.06 * wander(n, r, 0.2)) * r.uniform(0.92, 1.1) * np.interp(t, [0, length], [1.0, r.uniform(0.8, 1.1)])
    chaos = np.clip(0.4 + 0.5 * wander(n, r, 0.15), 0.0, 1.0)
    src, opening = voice(r, f0, chaos, P["sub"], P["noise"] - 1.0, 0.8)
    formants = [P["formants"][0] * 0.72, P["formants"][1] * 0.8, P["formants"][2], P["formants"][3]]
    soft = creature != "stone"                                          # kámen má tlamu tuhou
    mouth = np.clip(0.4 + (0.75 if soft else 0.5) * wander(n, r, r.uniform(0.2, 0.5) * (0.8 if soft else 1.0)), 0.0, 1.0)        # tlama se pootevírá: barva se během vrčení mění
    x = tract(src * env * purr, r, formants, P["widths"], mouth, 0.42 if soft else 0.3, (1.0, 1.4 if soft else 0.95, 0.28, 0.08))
    # zavřená tlama: kámen a plaz vrčí temně (plazovi zůstane jen tichý sykot), šelma o něco jasněji
    x = lowpass(np.tanh(u(x) * 2.0), {"stone": r.uniform(1200, 1600), "reptile": r.uniform(900, 1300)}.get(creature, r.uniform(2000, 3000)), 2)
    parts = [(u(x), 0.0, 1.0)]
    if creature == "stone":
        parts += [(u(band_noise(n, r, 400, 2600, -2.5) * env * purr), 0.0, 0.3),
                  (u(pad_to(grains(length, r, r.uniform(18, 34), (0.004, 0.02), 300, 2600, 1.5), n) * env), 0.0, 0.4)]       # drť v hrdle
    elif creature == "reptile":
        parts.append((u(band_noise(n, r, 2200, 8000, -1.0) * env * (0.3 + 0.7 * rattle(r, n, r.uniform(22, 36), 0.25, 0.35))), 0.0, 0.12))
    out = tame(live(layer(*parts), r, r.uniform(0.09, 0.15), 0.85, 120, 4000, 5))
    return highpass(out, 70, 2) * adsr(len(out), 0.004, 5.0, 1.0, 0.22), "rise"


def hiss(r, size: str = "big"):
    """Syčení plaza (hydra, had): šum ve výškách přes pohyblivé hrdlo s náporem na začátku; chrastění je zrnité
    a nepravidelné (řada krátkých rázů s kolísavým rozestupem a silou), ne pravidelné sekání."""
    length = {"small": 0.9, "big": 1.4, "huge": 1.9}[size] * r.uniform(0.65, 1.35)
    scale = _SIZE[size][2] * r.uniform(0.8, 1.25)                     # jinak otevřená tlama: jiná barva syku
    n = n_of(length)
    env = adsr(n, r.uniform(0.02, 0.15), r.uniform(0.3, 0.9) * length, r.uniform(0.15, 0.6), 0.25 * length)
    if r.random() < 0.5:                                              # syk ve dvou náporech
        t = np.arange(n) / SR
        env = env * (1 - r.uniform(0.5, 0.85) * np.exp(-((t - r.uniform(0.3, 0.6) * length) / (0.07 * length)) ** 2))
    x = tract(colored(n, r, r.uniform(0.0, 1.5)) * env, r, [1500 * scale, 3600 * scale, 6200 * scale],
              [r.uniform(600, 1200), r.uniform(1100, 1900), 2200.0], env, 0.35)
    # vzduch uniká po zrnech 15–35 ms s mezerami 25–90 ms; s klesajícím tlakem zrna řídnou a slábnou
    t, puffs, at = np.arange(n) / SR, np.zeros(n), r.uniform(0.0, 0.02)
    while at < length:
        d, w = r.uniform(0.015, 0.035), at / length
        puffs = np.maximum(puffs, r.uniform(0.55, 1.0) * np.interp(t, [at, at + 0.004, at + d, at + d + 0.02], [0, 1, 0.75, 0]))
        at += d + r.uniform(0.025, 0.055) * (1 + 0.6 * w)
    pressure = np.interp(t, [0, 0.12, length], [1.0, 1.0, r.uniform(0.35, 0.6)])
    depth = np.clip(0.55 + 0.35 * wander(n, r, 0.2), 0.1, 0.92)
    x = contour(u(x) * pressure * (1 - depth * (1 - puffs)), [(1200, 0.0), (3000, 0.0), (3500, -3.0), (4500, -3.0), (5500, 0.0), (12000, r.uniform(-7.0, 1.0))])
    dry = band_noise(n, r, 800, 1600, -1.0) * np.exp(-t / r.uniform(0.09, 0.2)) * np.clip(0.5 + 0.8 * wander(n, r, 0.012), 0.05, 2.0)   # jazyk a šupiny na začátku
    out = live(x, r, 0.06, 0.8, 1200, 11000) + u(dry) * float(np.abs(x).max()) * r.uniform(0.25, 0.6) * np.minimum(1, t / 0.012)
    return highpass(out, 700, 2) * adsr(n, 0.004, 5.0, 1.0, 0.1), "rise"


def howl(r, size: str = "big"):
    """Vytí (vlk): hlas vystoupá, drží a klesá; je zpěvný, ale dechový a mírně roztřesený (smí být tónový)."""
    base = {"small": 520.0, "big": 400.0, "huge": 300.0}[size] * r.uniform(0.9, 1.12)
    length = r.uniform(2.2, 3.4)
    n = n_of(length)
    t = np.arange(n) / SR
    a, b = r.uniform(0.25, 0.5), r.uniform(0.6, 0.8) * length
    pitch = np.interp(t, [0, a, b, length], [r.uniform(0.6, 0.75), 1.0, r.uniform(0.97, 1.05), r.uniform(0.65, 0.8)])
    f0 = base * pitch * (1 + 0.012 * wander(n, r, 0.12))
    env = np.interp(t, [0, 0.12, a, b, length], [0, 0.5, 1, 0.85, 0]) ** 0.9
    src, opening = pulses(r, f0, np.full(n, 0.012), 0.08, np.zeros(n), 0.6)
    source = src * 0.12 + colored(n, r, -1.0) * (0.02 + 0.03 * opening)
    x = tract(source * env, r, [560.0, 1150.0, 2500.0, 3500.0], [140.0, 180.0, 300.0, 400.0], env, 0.12)
    return highpass(u(x), 120, 2) * adsr(n, 0.004, 5.0, 1.0, 0.15), "rise"


def move(r, kind: str = "stone", size: str = "big"):
    """Pohyb tvora včetně vlčích tlap, mokré hydry a listin archiváře."""
    big = {"small": 0.7, "big": 1.0, "huge": 1.35}[size]
    if kind == "claws":
        parts = [(u(nb(r, 0.16, 150, 920, 0.002, 0.02)), 0.012, 0.55)]
        at = 0.0
        for _ in range(r.integers(3, 6)):
            scratch = nb(r, 0.046, 1400, 7900, 0.0002, r.uniform(0.001, 0.006), -1)
            parts.append((u(struck(r, scratch, 920 / big, 6100, 9, (8, 24))), at, r.uniform(0.52, 1)))
            at += r.uniform(0.006, 0.029) * big
        return layer(*parts), 0.012
    if kind == "pant":
        parts, at = [], 0.0
        for _ in range(r.integers(2, 5)):
            duration = r.uniform(0.14, 0.26) * big
            m = n_of(duration + 0.06)                                     # výdech tlamou: hrdlo se při něm zavírá
            air = tract(colored(m, r, -5.0), r, [r.uniform(420, 700) / big, r.uniform(1200, 1900) / big, 3000.0], [260.0, 420.0, 800.0],
                        np.linspace(1.0, 0.0, m), 0.35)
            air = live(air, r, 0.03, 0.6, 250, 4000) * bell_env(m, 0.05, 1.3, duration * 0.3) * adsr(m, 0.0, 5.0, 1.0, 0.04)
            parts += [(u(air), at, r.uniform(0.61, 1.0)),
                      (u(nb(r, 0.15, 1450, 5400, 0.016, 0.03)), at + duration, r.uniform(0.25, 0.6))]
            at += duration + r.uniform(0.08, 0.19)
        return settle(layer(*parts), 0.04), "rise"
    if kind == "slime":
        length = big * r.uniform(0.48, 0.84)
        pull = scrape(r, length, 110, 1250, 0.57)
        wet = bubbles(r, length, 34, 2.5, 10.0)
        return layer((u(pull), 0, 0.82), (u(wet), 0.046, 0.64),
                     (u(splash(r, 0.6 * big, 42)), length * r.uniform(0.55, 0.9), 0.8)), "rise"
    if kind == "archive":
        return layer((u(cloth(r, 0.67 * big, True)), 0, 0.84),
                     (u(paper(r, "rustle")[0]), r.uniform(0.045, 0.24), 0.87),
                     (u(paper(r, "page")[0]), r.uniform(0.26, 0.59), 0.58)), "rise"
    if kind == "stone":          # kamenné tělo se pohne: drhnutí, drcení a pár prasknutí
        length = r.uniform(0.8, 1.3) * big
        grindy = scrape(r, length, 180 / big, 3600, 0.7)
        n = len(grindy)
        cracks = pad_to(grains(length, r, r.uniform(25, 45), (0.003, 0.014), 500, 5000, 1.6), n) * bell_env(n, length * 0.25, 1.2, length * 0.25)
        knocks = np.zeros(n)
        for _ in range(r.integers(2, 5)):
            place(knocks, u(nb(r, 0.15, 130 / big, 1100, 0.002, r.uniform(0.015, 0.035), -2)) * r.uniform(0.4, 1.0), int(r.uniform(0.02, 0.4) * length * SR))
        grindy = grindy * np.interp(np.arange(n) / n, [0.0, 0.35, 0.8], [1.0, 1.0, 0.2])     # klouby zaberou, pak už se tělo jen dosouvá
        return u(grindy) * 0.9 + u(cracks) * 0.4 + u(knocks) * 0.6, "rise"         # událost = kdy se tělo dá do pohybu
    if kind == "scales":         # šupiny po kameni: suché chrastivé sunutí
        length = r.uniform(0.8, 1.3) * big
        n = n_of(length)
        env = bell_env(n, length * r.uniform(0.3, 0.5), 1.3, length * 0.22) * adsr(n, 0.01, 5.0, 1.0, 0.2)
        slide = band_noise(n, r, 1200, 8000, -1.5) * env * (0.5 + 0.6 * wander(n, r, 0.025)).clip(0.05, 1.8)
        rattle_ = highpass(grain_field(n, r, 500 * env + 20, 0.0012, 1.5), 1500, 2)
        drag = band_noise(n, r, 200, 1200, -3) * env
        return settle(live(u(slide) * 0.8 + u(rattle_) * 0.6 + u(drag) * 0.35, r, 0.04, 0.8), 0.15), None
    if kind == "wings":          # mávnutí křídel: dvě tři temná plácnutí vzduchu se svistem
        parts, at = [], 0.0
        for k in range(r.integers(2, 4)):
            flap = nb(r, 0.4, 90 / big ** 0.5, 800, r.uniform(0.02, 0.04), r.uniform(0.05, 0.09), -2.5)
            m = n_of(0.3 * big)                                           # po plácnutí blány sviští vzduch přes letky
            air = live(band_noise(m, r, 700, 5500, -1.5), r, 0.03, 0.8, 700, 5500) * bell_env(m, 0.1 * big, 1.6, 0.06 * big)
            parts += [(u(flap), at, r.uniform(0.5, 0.8)), (u(air), at + 0.05, r.uniform(0.5, 0.8))]
            at += r.uniform(0.28, 0.42) * big
        return layer(*parts), None
    if kind == "breath":         # výdech velkého tvora: šum přes hrdlo s temným chvěním
        length = r.uniform(0.8, 1.2) * big
        n = n_of(length)
        env = adsr(n, r.uniform(0.06, 0.12), length * 0.35, 0.15, length * 0.35)
        x = tract(colored(n, r, -1.5) * env, r, [420 / big, 1100 / big, 2400.0], [260.0, 400.0, 700.0], env, 0.2)
        flutter = np.clip(0.7 + 0.5 * wander(n, r, 0.03), 0.2, 1.4)
        return live(u(x), r, 0.07, 0.8, 250, 7000) * flutter * adsr(n, 0.004, 5.0, 1.0, 0.15), "rise"
    if kind == "sniff":          # čenichání: dva tři krátké nádechy
        parts, at = [], 0.0
        for _ in range(r.integers(2, 4)):
            m = n_of(r.uniform(0.14, 0.22))                               # nozdry se stahují: nádech se zostřuje
            puff = tract(colored(m, r, -1.0), r, [900 / big, 2300 / big, 4200.0], [500.0, 700.0, 1100.0], np.linspace(0.0, 1.0, m), 0.35)
            parts.append((u(live(puff, r, 0.025, 0.7, 500, 6000) * bell_env(m, 0.07, 1.4, 0.04) * adsr(m, 0.0, 5.0, 1.0, 0.02)), at, r.uniform(0.6, 1.0)))
            at += r.uniform(0.18, 0.3)
        return settle(layer(*parts), 0.06), None
    raise ValueError(kind)

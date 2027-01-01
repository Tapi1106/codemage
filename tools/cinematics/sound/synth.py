"""Syntéza filmových zvuků (deterministická, seed). Každá funkce vrací mono pole při 48 kHz, nebo (pole, sync),
kde sync je bod synchronizace v sekundách od začátku (jinak se vezme vrchol obálky).

Zvuky jsou stavěné jako skutečné děje, ne jako tóny:
- úder = tlakový pulz + šumové tělo 80–400 Hz + klepnutí ve středech + ostrý náběh + drť povrchu
  (žádná sinusovka „808“, žádný podzvuk – těžký zvuk musí být slyšet i z reproduktorů notebooku);
- tělesa (dřevo, kámen, kov) = desítky hustých neharmonických módů s nízkou jakostí buzené šumem, ne jeden tón;
- voda = Minnaertovy bubliny, oheň = shluky praskání nad turbulentním šumem plamene.
Kouzla jsou v magic.py, tvorové v creatures.py, smyčky a kulisy v ambience.py.
Hlasy lidských postav knihovna záměrně nemá: repliky ve filmech nesou titulky.
"""
from __future__ import annotations

import math

import numpy as np

from .dsp import (SR, adsr, band_noise, band_share, band_split, bandpass, bell_env, bubble, colored, contour, grain_field, grains, live, lowpass,
                  modal, mode_bank, n_of, pad_to, place, resonance, ricker, shape, smooth, stft_filter, t_axis, tilt, wander)


def u(x: np.ndarray) -> np.ndarray:
    """Normuje na špičku 1 (aby váhy při skládání vrstev něco znamenaly)."""
    m = float(np.abs(x).max()) if len(x) else 0.0
    return x / m if m > 1e-12 else x


def add(*parts) -> np.ndarray:
    """Sečte pole různé délky (kratší se doplní tichem)."""
    n = max(len(p) for p in parts)
    return sum(pad_to(p, n) for p in parts)


def mix(n: int, *parts) -> np.ndarray:
    """Složí vrstvy [(signál, začátek v s, váha)] do pole délky n vzorků (co přesahuje, ořízne)."""
    out = np.zeros(n)
    for sig, start, w in parts:
        place(out, sig * w, int(round(start * SR)))
    return out


def layer(*parts) -> np.ndarray:
    """Složí vrstvy [(signál, začátek v s, váha)]; délku určí nejdelší vrstva, takže se nic neusekne."""
    n = max(int(round(max(start, 0.0) * SR)) + len(sig) for sig, start, _ in parts)
    return mix(n, *parts)


def nb(r, seconds: float, lo: float, hi: float, attack: float = 0.001, tau: float = 0.02, slope: float = -3.0,
       sustain: float = 0.0, damp: float = 0.65) -> np.ndarray:
    """Šumový úder v pásmu, konec vždy dojede do nuly. Každé skutečné těleso tlumí výšky rychleji než hloubky,
    proto má každé pásmo vlastní doznění: tau platí pro střed pásma a s kmitočtem klesá mocninou `damp`. Úder tak
    začne ostře a ztemní, místo aby jeden stálý šum jen slábl."""
    n = n_of(seconds)
    release = min(seconds * 0.3, 0.25)
    x = band_noise(n, r, lo, hi, slope)
    count = int(round(math.log2(hi / lo) * 1.3))
    if count < 2 or sustain or damp <= 0:
        return x * adsr(n, attack, tau, sustain, release=release)
    bands, centres = band_split(x, lo, hi, count)
    centre = math.sqrt(lo * hi)
    return sum(b * adsr(n, attack, float(np.clip(tau * (centre / f) ** damp, tau * 0.25, tau * 3.0)), 0.0, release=release)
               for b, f in zip(bands, centres))


def struck(r, excitation: np.ndarray, lo: float, hi: float, count: int, q=(8.0, 18.0), seconds: float = 0.15,
           slope: float = -3.0) -> np.ndarray:
    """Těleso rozezněné úderem: hustá sada krátkých neharmonických módů (dřevo, kámen, tyč)."""
    return modal(excitation, mode_bank(r, lo, hi, count, q, slope), seconds)


def sweep_noise(r, seconds: float, f_from: float, f_to: float, q: float = 1.2, slope: float = -1.0) -> np.ndarray:
    """Šum v pásmu, jehož střed plynule jede z f_from do f_to (svisty, vítr, nabíjení)."""
    x = colored(n_of(seconds), r, slope)
    total = seconds

    def mag(t, f):
        w = min(max(t / total, 0.0), 1.0)
        fc = f_from * (f_to / f_from) ** w
        return resonance(f, fc, fc / q) * (1 / (1 + (fc / np.maximum(f, 1)) ** 2) * 0.5 + 0.5)
    return stft_filter(x, mag)


def settle(x: np.ndarray, seconds: float = 0.12) -> np.ndarray:
    """Konec děje ve zvuku samém: pohyb dobrzdí, posledních `seconds` plynule klesne do ticha a zvuk dozní
    (25 ms ticha), takže generátor nikdy nekončí střihem a knihovna ho nemusí dodatečně stahovat."""
    k = min(len(x) // 2, n_of(seconds))
    x = x.copy()
    x[-k:] *= 10 ** (-3.6 * np.linspace(0, 1, k) ** 1.4)
    return np.concatenate([x, np.zeros(n_of(0.025))])


def lvl(r, db: float = 4.0) -> float:
    """Náhodný poměr vrstvy (± db): každá varianta má jinak namíchané tělo, prásk a drť."""
    return 10 ** (r.uniform(-db, db) / 20)


def sharpen(x: np.ndarray, r, least: float = 0.15, most: float = 0.25) -> np.ndarray:
    """Ostrost tvrdého úderu: když losování vrstev vyjde tupě (ve 2–8 kHz méně než `least` energie), zvedne prásk,
    drť a úlomky tak, aby pásmo neslo vylosovaný podíl mezi `least` a `most`. Jasnější varianty nechá být."""
    for _ in range(3):
        have = band_share(x, 2000, 8000)
        if have >= least or have <= 1e-6:
            break
        want = r.uniform(least * 1.1, most)
        gain = math.sqrt(want * (1 - have) / ((1 - want) * have))
        x = shape(x, lambda f: 1 + (gain - 1) / ((1 + (1800 / np.maximum(f, 1)) ** 6) * (1 + (f / 9000) ** 6)))
    return x


def stone_balance(x, r):
    """Masivní kámen má ostrý kontakt, ale výšky nesmí přehlušit rezonanci bloku."""
    target = r.uniform(0.13, 0.175)
    for _ in range(4):
        share = band_share(x, 2000, 8000)
        if 0.12 <= share <= 0.18 or not 0 < share < 1:
            break
        scale = math.sqrt(target * (1 - share) / ((1 - target) * share))
        x = shape(x, lambda f: 1 + (scale - 1) / (1 + (1750 / np.maximum(f, 1)) ** 8))
    return x


def fracture(r, lo: float = 900.0, hi: float = 9000.0, hits=None, spread=(0.004, 0.02), tau=(0.0015, 0.006),
          slope: float = -1.0) -> np.ndarray:
    """Prásknutí tvrdého materiálu: hlavní lom a několik mikroúderů 4–20 ms po něm, každý v jiném pásmu a jinak
    silný (lom se šíří trhaně). Počet i rozestupy se losují, takže dvě prásknutí nemají stejný průběh."""
    parts = [(u(nb(r, 0.05, lo, hi, 0.0002, r.uniform(*tau), slope)), 0.0, 1.0)]
    at = 0.0
    for k in range(int(r.integers(2, 6)) if hits is None else hits):
        at += r.uniform(*spread)
        f = math.exp(r.uniform(math.log(lo), math.log(hi * 0.5)))
        parts.append((u(nb(r, 0.04, f, min(f * r.uniform(2.5, 5.0), 15000.0), 0.0002, r.uniform(*tau), slope)), at,
                      r.uniform(0.25, 0.85) * 0.85 ** k))
    return layer(*parts)


def chips(r, seconds: float, count: int, lo: float = 1200.0, hi: float = 7000.0, q=(5.0, 14.0), power: float = 1.5) -> np.ndarray:
    """Odlétající úlomky: každý je ťuknutí kamínku (šumový cvak přes dvě tři krátké rezonance jinde) a zhruba
    třetina jich ještě jednou dvakrát odskočí se zkracujícím se rozestupem. Nejvíc jich padá hned po úderu."""
    out = np.zeros(n_of(seconds + 0.35))
    for _ in range(count):
        at = seconds * r.random() ** power
        f = np.exp(r.uniform(math.log(lo), math.log(hi), 3))
        modes = np.stack([f, r.uniform(q[0], q[1], 3) / (math.pi * f), r.uniform(0.4, 1.0, 3)], axis=1)
        exc = nb(r, 0.004, lo * 0.6, min(hi * 2, 15000.0), 0.0001, r.uniform(0.0005, 0.0015), -0.5)
        chip = add(u(modal(exc, modes, 0.03)), u(exc) * 0.6)
        amp = r.uniform(0.2, 1.0) * (1 - 0.6 * at / seconds)
        gap = r.uniform(0.04, 0.12)
        for b in range(1 + (int(r.integers(1, 3)) if r.random() < 0.35 else 0)):
            place(out, chip * amp, int(at * SR))
            at, amp, gap = at + gap, amp * r.uniform(0.35, 0.6), gap * r.uniform(0.5, 0.7)
    return out


def crush(r, seconds: float, lo: float = 900.0, hi: float = 7000.0, rate: float = 900.0, fall: float = 0.1) -> np.ndarray:
    """Drcení pod tíhou: hrubý šum materiálu, který se láme po kusech (hrbolatá obálka, žádné hladké „pššš“),
    a husté zrnění, které rychle řídne (kamínky a zrna se přeskupují)."""
    n = n_of(seconds)
    t = np.arange(n) / SR
    lumps = np.clip(0.45 + 0.9 * wander(n, r, r.uniform(0.008, 0.02)), 0.03, 2.2)
    grind = band_noise(n, r, lo, hi, -1.5) * np.exp(-t / fall) * lumps
    grit = bandpass(grain_field(n, r, rate * np.exp(-t / (fall * 1.5)) + rate * 0.03, r.uniform(0.0015, 0.004), 1.3), lo, hi)
    return live(u(grind) + u(grit) * 0.6, r, 0.035, 0.75) * adsr(n, 0.0, 5.0, 1.0, seconds * 0.4)


def heavy(r, size: float = 1.0, body=(85.0, 360.0), tau: float = 0.11, knock=(260.0, 1400.0), knock_w: float = 0.75,
          pulse_w: float = 0.55):
    """Spodní vrstva těžkého úderu: tlakový pulz, šumové tělo 80–400 Hz a klepnutí ve středech (žádný tón).

    Je to jen váha úderu – charakter (prásk kamene, drť, tříštění, plamen, řinčení) dodává volající vlastními
    vrstvami a tahle vrstva má nést menší část energie. Pod basem je nosné tělo 230–430 Hz (45–100 ms): to z rány
    zbude na notebooku, který hloubku nezahraje. Délka těla, strmost náběhu i poměr složek se losují.
    Vrací (signál, čas úderu). size > 1 = větší hmota (nižší pulz); tau = doznění těla."""
    fp = r.uniform(88, 120) / size ** 0.4
    lead = 1.2 / fp
    tau = tau * r.uniform(0.7, 1.3)
    attack = r.uniform(0.001, 0.008)
    out = layer((u(ricker(fp, 2.6 / fp + 0.01)), 0.0, pulse_w * lvl(r, 3)),
                (u(nb(r, tau * 6 + 0.15, body[0], body[1] * r.uniform(0.8, 1.25), attack, tau, -1.5)), max(0.0, lead - attack), 0.85),
                (u(nb(r, 0.22, 230, 430, 0.002, r.uniform(0.017, 0.032), -0.5)), max(0.0, lead - 0.002), 0.85 * lvl(r, 2)),
                (u(nb(r, tau * 2.5 + 0.05, knock[0], knock[1] * r.uniform(0.75, 1.3), 0.0015, tau * r.uniform(0.2, 0.45), -2.0)),
                 lead - 0.002, knock_w * lvl(r, 4)))
    return out, lead


def reflections(r, dry: np.ndarray, at: float, count=(2, 4), cutoff: float = 2600.0) -> list:
    """Nejbližší odrazy tvrdé rány od podlahy a stěn: 2–3 slabší a temnější kopie po 25–100 ms, každá jinak daleko."""
    out, t = [], at
    for k in range(int(r.integers(*count))):
        t += r.uniform(0.025, 0.05) * (1 + 0.35 * k)
        out.append((lowpass(dry, cutoff * r.uniform(0.7, 1.2), 1), t, r.uniform(0.2, 0.34) * 0.75 ** k))
    return out


def thud(r, weight: float = 1.0, tau: float = 0.04, lo: float = 85.0) -> np.ndarray:
    """Tupý dopad těla nebo měkké hmoty: šumové tělo 85–380 Hz a žuchnutí ve středech (bez tónu)."""
    return layer((u(nb(r, tau * 6 + 0.08, lo, 380, 0.005, tau, -1.5)), 0.0, 1.0),
                 (u(nb(r, tau * 3 + 0.05, 300, 1600, 0.002, tau * 0.35, -2.0)), 0.001, 0.6 * weight))


# =================================================================================================
# Ruchy postav (foley)
# =================================================================================================
SURFACES = ("grass", "dirt", "stone", "wood", "sand", "snow", "water", "gravel", "leaves", "mud")
SOFT = ("grass", "sand", "snow", "water", "leaves", "mud")


def _texture(r, surface: str, k: float, heavy_: bool) -> np.ndarray:
    """Zvuk povrchu jednoho došlapu (bez těla); vždy dozní do ticha."""
    x = _surface(r, surface, k, heavy_)
    if surface != "water":                                      # zrna, stébla a kamínky se lámou po částech
        x = live(x, r, 0.022, 0.8)
    return x * adsr(len(x), 0.0, 5.0, 1.0, 0.5 * len(x) / SR) ** 1.5


def _surface(r, surface: str, k: float, heavy_: bool) -> np.ndarray:
    if surface == "grass":       # stébla: měkké zrnění 600–5000 Hz a šustnutí, nic syčivého nad 6,5 kHz
        n = n_of(0.22 * k)
        e = adsr(n, 0.004, 0.05 * k, release=0.05)
        crunch = grains(0.22 * k, r, 1800, (0.0006, 0.003), 600, 5000, 1.6) * e
        swish = band_noise(n, r, 500, 4500, -3) * adsr(n, 0.008, 0.045 * k, release=0.05)
        return lowpass(u(crunch) * 0.8 + u(swish) * 0.5, 6500, 2)
    if surface == "dirt":        # hlína: zrnitý skřípot, žuchnutí
        n = n_of(0.16 * k)
        grit = grains(0.16 * k, r, 700, (0.0006, 0.004), 500, 4600, 1.5) * bell_env(n, 0.03 * k, 1.2, 0.045 * k)
        puff = band_noise(n, r, 150, 700, -3) * adsr(n, 0.002, 0.02 * k, release=0.04)
        return u(grit) * 0.7 + u(puff) * 0.6
    if surface == "stone":       # kámen: široké tvrdé cvaknutí podrážky, zrnko písku, šoupnutí – nic nezvoní
        click = nb(r, 0.03, 800, 6500, 0.0003, r.uniform(0.0015, 0.003), -2.0)
        grit = struck(r, click[:n_of(0.004)], 1400, 6500, 16, (5, 11), 0.03, -3)
        n = n_of(0.16 * k)
        scuff = band_noise(n, r, 900, 6000, -2) * bell_env(n, 0.05, 1.5, 0.03) * (0.3 if r.random() < 0.6 else 0.08)
        return layer((u(click), 0, 1.0), (u(grit), 0, 0.18), (scuff * adsr(n, 0.001, 1.0, 1.0, 0.05), 0.02, 1.0))
    if surface == "wood":        # prkno: úder rozezní desku – desítky krátkých módů, žádná „marimba“
        click = nb(r, 0.012, 400, 6000, 0.0003, 0.0014, -1.5)
        floor = np.random.default_rng(7411)          # tatáž podlaha pro všechny kroky: výška desek neskáče
        modes = mode_bank(floor, 95, 2600, 26, (7, 16), -3.5)
        modes[:, 0] *= r.uniform(0.97, 1.03)
        modes[:, 2] *= r.uniform(0.6, 1.0, len(modes))
        board = modal(click, modes, 0.14)
        knock = nb(r, 0.09 * k, 140, 1300, 0.0008, 0.016 * k, -2.5)
        out = layer((u(click), 0, 0.45), (u(board), 0, 0.8), (u(knock), 0, 0.7))
        if r.random() < 0.3:        # tu a tam zavrže
            out = layer((out, 0, 1.0), (u(creak(r, 0.2, 0.9, "floor")), 0.05, 0.16))
        return out
    if surface == "sand":        # písek: měkké, hluboké křupnutí
        n = n_of(0.2 * k)
        crunch = grains(0.2 * k, r, 3600, (0.0004, 0.002), 300, 3500, 1.3) * bell_env(n, 0.03, 1.2, 0.06 * k)
        return u(crunch) * 0.9 + u(band_noise(n, r, 120, 500, -3) * adsr(n, 0.003, 0.03, release=0.05)) * 0.4
    if surface == "snow":        # sníh: stlačování – křupání, které zesílí a odezní (vrzavé zrnění)
        n = n_of(0.3 * k)
        env = bell_env(n, r.uniform(0.05, 0.09) * k, 1.3, 0.09 * k)
        crunch = grains(0.3 * k, r, 3000, (0.0005, 0.0025), 350, 3200, 1.2) * env          # tupé křupání, ne syčení
        squeak = band_noise(n, r, r.uniform(700, 1000), r.uniform(1500, 2100), 0) * env * (0.6 + 0.6 * wander(n, r, 0.012)).clip(0.05, 2.0)
        return lowpass(u(crunch) + u(squeak) * 0.55, 4500, 2) * adsr(n, 0.001, 1.0, 1.0, 0.06)
    if surface == "water":       # mělká voda: šplouchnutí, bubliny, kapky
        return splash(r, 0.6 * k, 30)
    if surface == "gravel":      # štěrk: kamínky se pod botou drtí a cvakají o sebe
        length = r.uniform(0.28, 0.4) * k                               # kamínky se přesýpají déle než trvá došlap
        n = n_of(length)
        env = bell_env(n, r.uniform(0.03, 0.07) * k, 1.2, r.uniform(0.07, 0.13) * k)
        stones = grains(length, r, 420, (0.0015, 0.007), 1100, 6500, 1.4) * env
        crunch = band_noise(n, r, 450, 2400, -2) * env * (0.5 + 0.8 * wander(n, r, 0.01)).clip(0.05, 2.0)
        pebbles = pad_to(chips(r, length * 0.7, int(r.integers(3, 8)), 1500, 6000, (4.0, 10.0)), n)   # jednotlivé kamínky cvaknou
        return (u(stones) * 0.9 + u(crunch) * 0.6 + u(pebbles) * 0.5) * adsr(n, 0.001, 1.0, 1.0, 0.08)
    if surface == "leaves":      # suché listí: křehké šustění a lámání
        n = n_of(0.3 * k)
        env = bell_env(n, 0.04 * k, 1.2, 0.09 * k)
        crisp = grains(0.3 * k, r, 1500, (0.0003, 0.002), 2200, 10000, 1.3) * env          # křehké lámání: hlavně výšky
        rustle = band_noise(n, r, 1500, 8000, -1) * env
        return lowpass(u(crisp) * 0.9 + u(rustle) * 0.45, 11000, 2) * adsr(n, 0.001, 1.0, 1.0, 0.06)
    if surface == "mud":         # bláto: mlasknutí, přisátí a pár bublin
        n = n_of(0.3 * k)
        squelch = band_noise(n, r, 200, 1400, -3) * bell_env(n, 0.03 * k, 1.3, 0.05 * k)
        suck = sweep_noise(r, 0.3 * k, 350, 1500, 3.0, -2) * bell_env(n, 0.12 * k, 2.0, 0.04 * k)
        bub = bubbles(r, 0.2 * k, 8, 2.0, 7.0)
        return layer((u(squelch), 0, 0.9), (u(suck), 0, 0.5), (u(bub), 0.03, 0.35))
    raise ValueError(surface)


def child_step(r, surface: str):
    """Krok dítěte: lehká nožka v botičce – tělo 220–420 Hz (20–40 ms) a za ním krátká špička 1,4–3 kHz (5–10 ms).
    Váha se střídá (jednou víc pata, jindy špička), takže řada kroků není stejný klapot."""
    heel = r.random() < 0.5
    toe = r.uniform(0.045, 0.085)
    body_ = nb(r, 0.12, 220, 420, 0.003, r.uniform(0.007, 0.013), -1.0)
    tip = nb(r, 0.04, 1400, 3000, 0.0006, r.uniform(0.002, 0.0035), -1.0)
    return layer((u(body_), 0.012, 1.0 if heel else 0.75), (u(tip), 0.012, 0.16 if heel else 0.24), (u(_texture(r, surface, 0.6, False)), 0.014, 0.2 * lvl(r, 3)),
                 (u(nb(r, 0.09, 260, 520, 0.002, r.uniform(0.005, 0.009), -1.0)), 0.012 + toe, 0.4 if heel else 0.62),
                 (u(tip), 0.012 + toe, 0.2)), 0.016


def step(r, surface: str = "stone", heavy: bool = False, run: bool = False, child: bool = False):
    """Krok: pata (tělo došlapu 90–320 Hz, podrážka, povrch), po 35–110 ms špička (slabší) a tu a tam šoupnutí.
    Tělo nese váhu kroku – bez něj by z kroku zbylo jen cvaknutí. heavy = dospělý ve zbroji, ne obr (ten má stomp)."""
    if child:
        return child_step(r, surface)
    k = 1.35 if heavy else 1.0
    lead = 0.03 if r.random() < 0.3 else 0.014                       # někdy noha před došlapem šoupne
    toe = lead + r.uniform(0.06, 0.125) * (0.6 if run else 1.0)
    soft = surface in SOFT
    w_body, w_sole, w_tex = lvl(r, 3), lvl(r, 3), lvl(r, 3)
    parts = []
    if lead > 0.02:
        n = n_of(0.05)
        parts.append((u(band_noise(n, r, 700, 5000, -2) * np.linspace(0, 1, n) ** 2 * adsr(n, 0.0, 5.0, 1.0, 0.008)), lead - 0.05 + 0.012,
                      0.12 * w_tex))
    for when, amp in ((lead, 1.0), (toe, r.uniform(0.6, 0.9))):
        tb = r.uniform(0.016, 0.026) * (1.15 if heavy else 1.0) * (1.0 if amp == 1.0 else 0.7)
        body = nb(r, tb * 6 + 0.05, 90 / k, r.uniform(280, 380), r.uniform(0.002, 0.005), tb, -1.5)   # tělo došlapu, bez tónu
        if heavy:
            body = layer((u(body), 0.006, 1.0), (u(ricker(r.uniform(115, 150), 0.03)), 0.0, 0.5))
        sole = nb(r, 0.09 * k, 260, r.uniform(1300, 2000), 0.001, r.uniform(0.01, 0.018) * k, -2.0)   # podrážka: střed
        tex = _texture(r, surface, k * (1.0 if amp == 1.0 else 0.8), heavy)
        # Pata nese váhu, špička hlavně ohýbá podrážku a shrne povrch.
        heel = amp == 1.0
        parts += [(u(body), when - (0.006 if heavy else 0.0), (0.78 if heel else 0.1) * amp * w_body * (1.15 if heavy else 1.0)
                   * {"gravel": 0.6, "leaves": 0.6, "snow": 0.75}.get(surface, 1.0)),      # sypký povrch došlap tlumí
                  (u(sole), when, (0.6 if heel else 0.3) * amp * w_sole * {"wood": 0.5, "water": 0.3, "mud": 0.3}.get(surface, 1.0)),
                  (u(tex), when + (0.016 if soft and heel else 0), (0.42 if heel else 1.25) * amp * w_tex
                   * {"wood": 1.0 if heel else 0.55}.get(surface, 1.0))]
        if surface == "wood":                                     # podpatek ostře klapne o prkno, špička po něm sjede
            tick = nb(r, 0.02, 1800, 8000, 0.0002, r.uniform(0.0015, 0.003), -1.0)
            slide = band_noise(n_of(0.09), r, 1100, 6000, -2) * bell_env(n_of(0.09), 0.03, 1.3, 0.02)
            parts += [(u(tick), when, (0.55 if heel else 0.3) * amp * w_tex)]
            if not heel:
                parts.append((u(live(slide, r, 0.015, 0.7)), when + 0.01, 0.4 * amp * w_tex))
    out = lowpass(layer(*parts), 12000, 2)
    return sharpen(out, r, 0.07, 0.14) if surface == "wood" else out, lead + 0.004


def stomp(r, surface: str = "stone"):
    """Dupnutí obra. Stavba: (někdy) dosednutí paty → hlavní rána (váha těla) → prásk a drcení povrchu → úlomky,
    které odletí a dopadnou → (někdy) dosednutí desky → doznění země. Tvrdý povrch práská a drtí se ve výškách,
    měkký mlaskne nebo zašustí. Co se losuje: zda a kdy přijde pata a dosednutí, délka těla, strmost náběhu,
    poměr vrstev a počet úlomků – dvě dupnutí proto nemají stejný průběh ani barvu."""
    hard = surface in ("stone", "wood", "gravel")
    t0 = r.uniform(0.05, 0.15) if r.random() < 0.55 else 0.0
    core, lead = heavy(r, 1.7, (70, 330), r.uniform(0.05, 0.12), (220, 1300))
    at = t0 + lead
    parts = [(core, t0, 0.6 if hard else 0.5)]
    if t0:                                                          # pata nebo hrana chodidla dosedne dřív
        pre, pl = heavy(r, 1.2, (85, 380), r.uniform(0.03, 0.05), (260, 1600))
        parts += [(pre, max(0.0, at - t0 - pl), r.uniform(0.4, 0.9))]
    if hard:
        grind = r.uniform(0.5, 1.1)
        parts += [(u(fracture(r, 600, 9000, None, (0.004, 0.022), (0.002, 0.007))), at - 0.001, 0.85 * lvl(r)),
                  (u(crush(r, grind, 1000, 7500, r.uniform(700, 1500), r.uniform(0.09, 0.3))), at + 0.003, 0.65 * lvl(r)),
                  (u(struck(r, nb(r, 0.01, 300, 5000, 0.0003, 0.002), 260, 3200, 22, (4, 9), 0.07, -3)), at, 0.45 * lvl(r)),
                  (u(chips(r, r.uniform(0.5, 1.1), int(r.integers(6, 18)), 1100, 7000)), at + r.uniform(0.04, 0.12), 0.85 * lvl(r))]
        if r.random() < 0.5:                                        # prasklina doběhne: druhé, slabší puknutí
            parts.append((u(fracture(r, 900, 8000, None, (0.005, 0.03), (0.002, 0.006))), at + r.uniform(0.09, 0.3), r.uniform(0.25, 0.6)))
    else:
        parts += [(u(nb(r, 0.12, 900, 5000, 0.001, r.uniform(0.006, 0.014), -1.5)), at, 0.6 * lvl(r)),      # plesknutí o povrch: krátké
                  (u(nb(r, 0.5, 250, 1300, 0.004, r.uniform(0.03, 0.07), -2)), at, 0.55 * lvl(r)),
                  (u(crush(r, r.uniform(0.35, 0.8), 500, 5000, r.uniform(500, 1100), r.uniform(0.06, 0.2))), at + 0.003, 0.5 * lvl(r)),
                  # hroudy a drny, které rána vyhodí a které dopadnou zpátky
                  (u(chips(r, r.uniform(0.6, 1.3), int(r.integers(9, 20)), 240, 2600, (3.0, 8.0), 1.0)), at + r.uniform(0.05, 0.14), 1.0 * lvl(r))]
    surf = _texture(r, surface if surface != "water" else "mud", r.uniform(1.6, 2.8), True)
    parts.append((u(surf), at + (r.uniform(0.0, 0.03) if not hard else 0.0), (0.45 if hard else 0.9) * lvl(r)))
    if r.random() < 0.55:                                           # deska nebo zem po ráně ještě dosedne
        parts.append((u(thud(r, 0.9, r.uniform(0.03, 0.05), 80)), at + r.uniform(0.11, 0.34), r.uniform(0.35, 0.85)))
    n = n_of(r.uniform(1.2, 2.0))
    tail = band_noise(n, r, 90, 480, -2) * adsr(n, 0.04, r.uniform(0.2, 0.38), release=0.5) * (1 + 0.5 * wander(n, r, 0.12)).clip(0.3, 2)
    parts.append((u(tail), at, r.uniform(0.1, 0.2)))
    if hard:                                                        # první odrazy od podlahy a stěn
        parts += reflections(r, u(fracture(r, 500, 5000, 1, (0.004, 0.02), (0.003, 0.008), -1.5)), at)
    out = tilt(layer(*parts), r.uniform(-1.5, 1.5))                 # tvrdší nebo měkčí došlap: celek jasnější či temnější
    if surface == "stone":
        out = stone_balance(contour(out, [(60, -2), (120, 0), (320, 2.5), (700, -1), (1500, -2), (5000, 1), (10000, -4)]), r)
    elif hard:
        # obr: hluboká rána a nad ní prásk – středy mezi nimi ustoupí (tím se liší od dveří, suti i kouzel)
        out = sharpen(contour(out, [(50, 0.0), (160, 2.0), (330, 2.0), (600, -2.0), (1100, -2.0), (3000, 1.0), (9000, 0.0)]), r, 0.15, 0.25)
    if surface == "water":
        out = layer((out, 0, 1.0), (u(splash(r, 1.6, 120)), at, 0.8))
    return out, at


def cloth(r, length: float = 0.5, heavy: bool = False):
    """Šustnutí hábitu: dvě tři vlny látky (pásmový šum, jasnější při rychlejším pohybu) a drobné zmačkání."""
    n = n_of(length + 0.15)
    t = np.arange(n) / SR
    env = np.zeros(n)
    for _ in range(r.integers(2, 4)):
        c = r.uniform(0.15, 0.85) * length
        w = r.uniform(0.06, 0.16)
        env += r.uniform(0.4, 1.0) * np.exp(-((t - c) / w) ** 2)
    env /= env.max()
    env *= adsr(n, 0.004, 1.0, 1.0, 0.05)
    hi = 3300 if heavy else 5200
    base = colored(n, r, -1.5)
    sw = stft_filter(base, lambda tt, f: (1 / (1 + (f / (hi * (0.6 + 0.4 * float(np.interp(tt, t, env))))) ** 4))
                     * (1 / (1 + (300 / np.maximum(f, 1)) ** 2)))
    crinkle = grains(length + 0.15, r, 260, (0.0005, 0.003), 1800, 7000, 2.0)
    # Okraj rukávu došvihne a přeloží se, když pohyb paže už brzdí.
    fold = nb(r, 0.22, 180 if heavy else 340, 1150, 0.012, 0.032)
    return layer((u(live(sw, r, 0.05, 0.85, 300, 7000) * env), 0, 0.88), (u(crinkle * env), 0.016, 0.41),
                 (u(fold), length * r.uniform(0.6, 0.92), 0.65))


def startle(r, heavy: bool = False):
    """Rychlé trhnutí pláště: rameno napne šev, vlna projde látkou a lem se dvakrát přeloží."""
    body_ = nb(r, 0.24, 200, 700 if heavy else 850, 0.008, r.uniform(0.02, 0.034), -1.0)     # látka na těle: 60–110 ms
    hem = nb(r, 0.12, 1200, 2500, 0.004, r.uniform(0.009, 0.019), -1.0)                      # lem došvihne o chvíli později
    tension = nb(r, 0.06, 1400, 4200, 0.004, 0.007, -1.5)
    late = r.uniform(0.012, 0.06)
    parts = [(u(tension), 0.016, 0.3 * lvl(r, 3)), (u(body_), 0.018, 1.0), (u(hem), 0.018 + late, 0.7 * lvl(r, 4)),
             (u(cloth(r, r.uniform(0.16, 0.34), heavy)), r.uniform(0.05, 0.12), 0.45 * lvl(r, 4))]
    if r.random() < 0.6:                                           # rukáv nebo plášť se ještě jednou zhoupne
        parts.append((u(nb(r, 0.2, 260, r.uniform(700, 1500), 0.012, r.uniform(0.015, 0.035), -1.0)), r.uniform(0.09, 0.19), r.uniform(0.25, 0.6)))
    return layer(*parts), 0.026


def staff_tap(r, surface: str = "stone"):
    """Ťuknutí holí: ostré „tok“ – cvak hrotu, rozezněná dřevěná tyč (husté krátké módy, žádný tón) a jen lehké
    tělo. Někdy hrot odskočí (druhé slabší ťuknutí) nebo po zemi krátce škrtne; na měkkém povrchu zašustí."""
    hard = surface in ("stone", "wood", "gravel")
    click = nb(r, 0.03, 1500 if hard else 350, 9000 if hard else 3500, 0.0002, r.uniform(0.002, 0.005) if hard else 0.004, -1.0)
    rod = struck(r, click, r.uniform(550, 850), 3600, 30, (5, 9), 0.1, -1.0)       # „tok“ tyče: hlavně 0,8–3 kHz
    knock = nb(r, 0.06, 500, 4500, 0.0004, r.uniform(0.004, 0.008), -1.5)
    body = nb(r, 0.08, 140, 480, 0.002, r.uniform(0.006, 0.01), -2.0)
    one = layer((u(click), 0, {"stone": 0.9, "gravel": 0.75, "wood": 0.5}.get(surface, 0.6) * lvl(r, 3)), (u(rod), 0.002, (0.7 if hard else 0.45) * lvl(r, 3)), (u(knock), 0, 0.5 * lvl(r)),
                (u(body), 0, (0.1 if hard else 0.3) * lvl(r, 3)))
    parts = [(one, 0.0, 1.0)]
    if r.random() < 0.45:                                           # hrot odskočí
        parts.append((tilt(one, -1.0), r.uniform(0.03, 0.075), r.uniform(0.2, 0.5)))
    if hard:
        # Vibrace postupuje od hrotu dříkem. Po cvaku zůstane dutá dřevěná odezva.
        stem = struck(r, nb(r, 0.02, 250, 1400, 0.001, 0.006, -1), r.uniform(260, 420), r.uniform(1100, 1700), 18, (6, 12), 0.2, -2.0)
        parts.append((u(stem), r.uniform(0.025, 0.05), r.uniform(0.2, 0.42)))
    if surface == "gravel":                                         # hrot rozhodí kamínky: 1–3 odskoky částic a krátké tělo hromádky
        firm = r.uniform(0.0, 1.0)                                  # tvrdší nebo měkčí podklad: jiný poměr cvaku a těla
        parts[0] = (tilt(one, 2.0 * firm - 1.0), 0.0, 0.75 + 0.35 * firm)
        parts.append((u(nb(r, 0.16, 320, 650, 0.002, r.uniform(0.01, 0.018), -1.0)), 0.001, 0.75 - 0.35 * firm))
        at = 0.0
        for k in range(int(r.integers(1, 4)) + 1):
            at += r.uniform(0.008, 0.016) if k == 0 else r.uniform(0.008, 0.03)
            f = r.uniform(1600, 2600)
            parts.append((u(nb(r, 0.03, f, f * r.uniform(1.4, 1.75), 0.0004, r.uniform(0.0012, 0.004), -0.5)), at, r.uniform(0.35, 0.95) * 0.85 ** k))
        parts.append((u(chips(r, r.uniform(0.04, 0.12), int(r.integers(2, 6)), 1600, 4500, (3.0, 8.0))), r.uniform(0.02, 0.05), r.uniform(0.25, 0.55)))
    if hard and surface != "gravel" and r.random() < 0.35:          # škrtnutí hrotu o kámen
        n = n_of(r.uniform(0.04, 0.09))
        parts.append((u(band_noise(n, r, 1500, 8000, -1) * bell_env(n, 0.015, 1.2, 0.02) * adsr(n, 0.0, 5.0, 1.0, 0.03)), 0.006, r.uniform(0.15, 0.4)))
    if surface in SOFT or surface == "dirt":
        # měkká zem: hrot se zaboří (zašustí, mlaskne) – jednou krátce, jindy se zavrtí a povrch doznívá déle
        # hrot se zaboří hned, nebo se po dosednutí ještě zavrtí (povrch se ozve o chvíli později a déle)
        parts.append((u(_texture(r, surface if surface != "water" else "mud", r.uniform(0.45, 1.5), False)),
                      r.uniform(0.0, 0.012) if r.random() < 0.5 else r.uniform(0.025, 0.08), 0.6 * lvl(r, 6)))
        if r.random() < 0.4:
            parts.append((u(_texture(r, surface if surface != "water" else "mud", 0.5, False)), r.uniform(0.05, 0.14), r.uniform(0.2, 0.45)))
    out = tilt(layer(*parts), r.uniform(-1.2, 1.2) * (1.0 if hard else 1.8))
    return sharpen(out, r, 0.14, 0.3) if hard else out, 0.002        # jednou ťukne ostřeji, jindy tupěji


def body(r, action: str = "sit"):
    """Tělo: dosed (sit), klek (kneel), zachycení na ruce nebo předloktí (catch), záda dosednou na zem (fall),
    doskok na nohy (land), vstání (rise). Každá část těla dosedá jinak: předloktí krátce ve středech, záda níž a déle."""
    if action == "catch":
        return layer((u(nb(r, 0.16, 250, 650, 0.002, r.uniform(0.008, 0.015), -1.0)), 0.0, 1.0),
                     (u(nb(r, 0.05, 900, 2400, 0.0008, 0.005, -1.5)), 0.0, 0.32 * lvl(r, 2)), (u(cloth(r, r.uniform(0.18, 0.28))), 0.012, 0.3 * lvl(r, 2))), 0.004
    if action == "sit":
        return layer((u(cloth(r, 0.45)), 0, 0.6), (u(thud(r, 0.8, r.uniform(0.03, 0.045))), 0.3, 1.0),
                     (u(cloth(r, 0.3)), 0.32, 0.3)), 0.31
    if action == "kneel":
        knee = layer((u(thud(r, 1.2, 0.022, 100)), 0, 1.0), (u(nb(r, 0.03, 600, 3500, 0.0005, 0.004)), 0, 0.3))
        return layer((u(cloth(r, 0.35)), 0, 0.5), (u(knee), 0.22, 1.0)), 0.225
    if action == "fall":
        hit_ = layer((u(nb(r, 0.3, 170, 340, 0.004, r.uniform(0.017, 0.028), -0.5)), 0, 1.0), (u(thud(r, 1.0, r.uniform(0.03, 0.045))), 0, 0.6),
                     (u(nb(r, 0.14, 800, 1600, 0.003, r.uniform(0.012, 0.022), -1.0)), 0.004, 0.45))      # záda v oděvu
        bounce = thud(r, 0.9, 0.028, 100)
        scatter = grains(0.6, r, 300, (0.001, 0.005), 600, 4000, 1.5) * adsr(n_of(0.6), 0.01, 0.12, release=0.15)
        return layer((u(cloth(r, 0.4)), 0, 0.5), (u(hit_), 0.3, 1.0), (u(bounce), 0.48, 0.45),
                     (u(scatter), 0.3, 0.3), (u(cloth(r, 0.3)), 0.35, 0.4)), 0.302
    if action == "land":
        hit_ = thud(r, 1.1, r.uniform(0.035, 0.05))
        return layer((u(hit_), 0.02, 1.0), (u(_texture(r, "dirt", 1.2, True)), 0.02, 0.6),
                     (u(cloth(r, 0.3)), 0.05, 0.35)), 0.022
    if action == "rise":
        return cloth(r, 0.7, True) * 0.9, None
    raise ValueError(action)


GEAR = ("armor", "chain", "leather", "cloak", "trinkets")


def clink(r, lo: float = 1500.0, hi: float = 9000.0, count: int = 14, tau=(0.008, 0.06)) -> np.ndarray:
    """Cinknutí kovu o kov: ostrý cvak a hrst krátkých neharmonických módů (plech, kroužky, přezka)."""
    click = nb(r, 0.006, 1500, 12000, 0.0001, 0.0006, 0.0)
    f = np.exp(r.uniform(math.log(lo), math.log(hi), count))
    modes = np.stack([f, r.uniform(tau[0], tau[1], count) * (lo / f) ** 0.4, r.uniform(0.3, 1.0, count)], axis=1)
    return layer((u(click), 0, 0.5), (u(modal(click, modes, tau[1] * 5)), 0, 1.0), (u(nb(r, 0.03, lo, hi, 0.0002, 0.004, -1.0)), 0, 0.5))


def gear(r, kind: str = "armor"):
    """Výstroj při pohybu: zbroj (pláty), kroužková košile, kůže a řemeny, plášť ve větru, drobnosti na opasku."""
    if kind == "armor":          # pláty o sebe: dvě tři tupá cinknutí, zadrnčení, vrznutí řemene
        parts = [(u(nb(r, 0.12, 200, 1500, 0.002, 0.02, -2)), 0.0, 0.5)]
        at = 0.0
        for _ in range(r.integers(2, 5)):
            parts.append((u(clink(r, 700, 6000, 34, (0.006, 0.03))), at, r.uniform(0.4, 1.0)))
            at += r.uniform(0.03, 0.12)
        parts.append((u(creak(r, 0.25, 1.4, "door")), 0.04, 0.12))
        return layer(*parts), None
    if kind == "chain":          # kroužková košile: sprška drobných cinknutí
        length = r.uniform(0.45, 0.7)
        n = n_of(length)
        env = bell_env(n, length * r.uniform(0.2, 0.4), 1.2, length * 0.25)
        out = np.zeros(n + n_of(0.2))
        for _ in range(r.integers(18, 30)):
            at = r.uniform(0, length)
            ring = layer((u(nb(r, 0.02, 1300, 3000, 0.0002, r.uniform(0.001, 0.003), -0.5)), 0, 0.9),       # styk kroužků
                         (contour(u(clink(r, 1600, 9000, 7, (0.004, 0.022))), [(1500, 0.0), (3000, 0.0), (4500, -4.0), (9000, -5.0)]), 0.001, 0.8))
            place(out, u(ring) * float(np.interp(at, np.arange(n) / SR, env))
                  * r.uniform(0.2, 1.0), int(at * SR))
        return out + pad_to(u(grain_field(n, r, 900 * env, 0.0012)) * 0.25, len(out)), None
    if kind == "leather":        # kůže a řemeny: krátké zavrzání a měkké tření
        length = r.uniform(0.35, 0.6)
        rub = band_noise(n_of(length), r, 400, 3500, -3) * bell_env(n_of(length), length * 0.4, 1.5, length * 0.2)
        return layer((u(creak(r, length, r.uniform(1.1, 1.6), "door")), 0, 0.7), (settle(u(rub), 0.08), 0, 0.5)), None
    if kind == "cloak":          # plášť ve větru: dvě tři plácnutí těžké látky
        parts, at = [], 0.0
        for _ in range(r.integers(2, 4)):
            flap = nb(r, 0.3, 120, 1800, 0.012, r.uniform(0.04, 0.07), -3)
            parts += [(u(flap), at, r.uniform(0.5, 1.0)), (u(cloth(r, 0.3, True)), at, 0.5)]
            at += r.uniform(0.18, 0.35)
        return layer(*parts), None
    if kind == "trinkets":       # drobnosti na opasku: pár tichých ťuknutí a cinknutí
        parts, at = [], 0.0
        for _ in range(r.integers(2, 5)):
            small = clink(r, 2500, 10000, 12, (0.003, 0.012)) if r.random() < 0.6 else nb(r, 0.04, 500, 4000, 0.0005, 0.006)
            parts.append((u(small), at, r.uniform(0.3, 1.0)))
            at += r.uniform(0.04, 0.16)
        return settle(layer(*parts), 0.04), None
    raise ValueError(kind)


# =================================================================================================
# Dřevo, kámen, dveře, papír, mechanismy
# =================================================================================================
def creak(r, seconds: float = 0.9, pitch: float = 1.0, kind: str = "door") -> np.ndarray:
    """Vrzání: trhavé tření (stick-slip). Dveřní pant 150–700 pulzů/s, podlaha 90–250; výška klouže s pohybem
    a tření se chvílemi zadrhne. Pulzy jsou dvojpólové (bez stejnosměrné složky) a rozeznívají dřevo; když se
    pohyb zastaví, dřevo ještě krátce dozní."""
    n = n_of(seconds)
    t = np.arange(n) / SR
    lo, hi = (150.0, 700.0) if kind == "door" else (90.0, 250.0)
    glide = np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** r.uniform(0.6, 1.8)
    top = lo + (hi - lo) * r.uniform(0.45, 1.0)
    rate = (lo + (top - lo) * glide) * pitch * (1 + 0.05 * wander(n, r, 0.004)) * (1 + 0.2 * wander(n, r, 0.25)).clip(0.5, 1.6)
    phase = np.cumsum(np.maximum(rate, 25)) / SR
    pulses = np.diff(np.floor(phase), prepend=0.0) * (0.5 + 0.5 * r.random(n))
    hold = np.clip(0.6 + 1.2 * wander(n, r, 0.12), 0.0, 1.0)             # tření se zadrhává
    env = np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** 0.6 * np.clip((seconds - t) / (0.18 * seconds), 0, 1) ** 2
    pulses = np.diff(pulses * hold, prepend=0.0) * env
    wood_ = mode_bank(r, 350 * pitch, 4500 * pitch, 16, (5, 12), -3.0)
    out = modal(pulses, wood_, 0.06)
    rasp = pad_to(band_noise(n, r, 900, 6000, -2) * smooth(np.abs(pulses), 0.004), len(out))
    return u(out) + u(rasp) * 0.2


def wood(r, action: str = "knock"):
    if action == "creak":
        return u(creak(r, r.uniform(0.8, 1.3), r.uniform(0.85, 1.15), "door" if r.random() < 0.6 else "floor")), None
    if action == "knock":        # zaklepání na dřevo: krátké, husté „tok“
        click = nb(r, 0.015, 900, 7500, 0.0003, r.uniform(0.0012, 0.0025), -1.0)
        board = struck(r, click, r.uniform(180, 320), 3600, 28, (7, 16), 0.16, r.uniform(-3.0, -1.5))
        knock = nb(r, 0.1, r.uniform(220, 380), r.uniform(1500, 2800), 0.0008, r.uniform(0.008, 0.018), -2.0)
        cavity = nb(r, 0.24, 155, r.uniform(390, 610), 0.004, r.uniform(0.014, 0.032), -1)
        fibre = fracture(r, 900, 2600, int(r.integers(1, 4)), (0.003, 0.011), (0.0015, 0.0045), -1.5)     # vlákna povolí: 8–35 ms
        mode = r.uniform(280, 520)                                                                     # hlavní mód desky, pružný
        bend = struck(r, click, mode, mode * 1.28, 6, (14, 26), 0.2, -1.0)
        bend = bend * adsr(len(bend), 0.0, 5.0, 1.0, 0.08)
        out = layer((u(click), 0, 0.8 * lvl(r)), (u(fibre), 0.0005, 0.7 * lvl(r)), (u(board), 0.002, 0.5 * lvl(r)), (u(bend), 0.001, 0.8 * lvl(r, 3)),
                    (u(knock), 0, 0.4 * lvl(r)), (u(cavity), r.uniform(0.009, 0.035), r.uniform(0.2, 0.45)))
        if r.random() < 0.5:                                        # kloub nebo předmět se ještě jednou dotkne
            out = layer((out, 0, 1.0), (tilt(out, -1.5), r.uniform(0.035, 0.09), r.uniform(0.25, 0.55)))
        return sharpen(out, r, 0.07, 0.13), 0.003
    if action == "break":
        n = n_of(1.0)
        snaps = np.zeros(n)
        for i in range(r.integers(5, 9)):
            place(snaps, u(nb(r, 0.03, 800, 9000, 0.0002, 0.0018, -1)) * r.uniform(0.3, 1.0),
                  int((0.02 + 0.05 * i * r.random()) * SR))
        splinter = grains(0.5, r, 900, (0.0005, 0.003), 1500, 8000) * adsr(n_of(0.5), 0.005, 0.12, release=0.12)
        board = struck(r, snaps[:n_of(0.2)], 150, 2600, 22, (6, 14), 0.2, -3)
        crack = nb(r, 0.2, 200, 1200, 0.002, 0.03, -2)
        return layer((u(snaps), 0, 1.0), (u(splinter), 0.01, 0.5), (u(board), 0, 0.6), (u(crack), 0.02, 0.5)), None
    raise ValueError(action)


def scrape(r, seconds: float, lo: float = 250.0, hi: float = 4200.0, weight: float = 0.5) -> np.ndarray:
    """Drhnutí kamene o kámen: hrubé tření ve středech, zrnění a tíha 80–300 Hz; pohyb se trhá (zadrhnutí),
    na konci zpomalí, ztmavne a kámen dosedne."""
    n = n_of(seconds)
    t = np.arange(n) / SR
    speed = np.clip(np.minimum(t / (0.12 * seconds), (seconds - t) / (0.35 * seconds)), 0, 1) ** 1.6
    speed = speed * np.clip(0.75 + 0.6 * wander(n, r, r.uniform(0.08, 0.2)), 0.15, 1.5)        # trhaný pohyb
    rough = np.clip(0.6 + 0.5 * wander(n, r, 0.02), 0.05, 2.0)
    base = colored(n, r, -2)
    fric = stft_filter(base, lambda tt, f: (1 / (1 + (f / (lo * 2 + (hi - lo * 2) * float(np.interp(tt, t, speed)))) ** 4))
                       * (1 / (1 + (lo / np.maximum(f, 1)) ** 4))) * rough
    grit = pad_to(grains(seconds, r, 500, (0.001, 0.006), 700, 5000, 1.5), n)
    groan = band_noise(n, r, 80, 320, -3) * (0.7 + 0.5 * wander(n, r, 0.08)).clip(0.2, 1.6)
    return settle(live(u(fric) * 0.8 + u(grit) * 0.5 + u(groan) * weight, r, 0.06, 0.8, 90, 6000) * speed, 0.1)


def stone(r, action: str = "crack"):
    if action == "scrape":       # drhnutí kamene o kámen
        return scrape(r, r.uniform(1.0, 1.5)), None
    if action == "crack":        # puknutí: trhaný lom ve středech a výškách, krátké tělo, pak drobení (někdy pukne dvakrát)
        snap = fracture(r, 500, 9000, None, (0.004, 0.03), (0.002, 0.007), -1.5)
        body_ = nb(r, 0.4, 100, 420, r.uniform(0.001, 0.006), r.uniform(0.03, 0.08), -1.5)
        knock = struck(r, nb(r, 0.01, 300, 5000, 0.0003, 0.002), 300, 3000, 20, (4, 9), 0.05, -3)
        crumble = crush(r, r.uniform(0.5, 1.2), 900, 6000, r.uniform(100, 320), r.uniform(0.1, 0.3))
        parts = [(u(snap), 0, 1.0), (u(body_), 0, 0.5 * lvl(r)), (u(knock), 0, 0.5 * lvl(r)), (u(crumble), r.uniform(0.02, 0.08), 0.4 * lvl(r))]
        if r.random() < 0.5:
            parts.append((u(fracture(r, 700, 8000, None, (0.004, 0.02), (0.002, 0.006), -1.5)), r.uniform(0.08, 0.3), r.uniform(0.3, 0.7)))
        return stone_balance(layer(*parts), r), 0.002
    if action == "slide":        # sesuv: hrnoucí se kamení (rány ve středech) nad temným duněním
        dur = r.uniform(2.2, 3.4)
        n = n_of(dur)
        t = np.arange(n) / SR
        env = bell_env(n, dur * r.uniform(0.15, 0.4), 1.5, dur * r.uniform(0.2, 0.32)) * adsr(n, 0.01, 1.0, 1.0, 0.6)
        low = band_noise(n, r, 55, r.uniform(220, 380), -3) * env * (1 + 0.5 * wander(n, r, 0.1)).clip(0.3, 2)
        rocks = np.zeros(n)
        for _ in range(int(r.integers(45, 110))):
            at = r.uniform(0.05, dur * 0.75)
            w = float(np.interp(at, t, env))
            rock = layer((u(nb(r, 0.12, 150, 1400, 0.001, r.uniform(0.008, 0.03), -2)), 0, 1.0),
                         (u(nb(r, 0.03, 800, 6000, 0.0003, 0.003)), 0, 0.5))
            place(rocks, rock * w * r.uniform(0.2, 1.0) ** 1.5, int(at * SR))
        grind = band_noise(n, r, r.uniform(220, 450), r.uniform(2200, 4200), r.uniform(-3.0, -1.5)) * env * (0.6 + 0.5 * wander(n, r, 0.03)).clip(0.1, 1.8)
        return live(u(low) * r.uniform(0.4, 0.65) + u(rocks) * r.uniform(0.6, 0.95) + u(grind) * r.uniform(0.3, 0.6), r, 0.12, 0.8, 90, 4000), None
    raise ValueError(action)


def door(r, action: str = "open", size: str = "door"):
    """Dveře a brána. Bouchnutí není „rána do bubnu“: křídlo plácne o zárubeň (dřevité prásknutí a rozezněná deska),
    zadrnčí kování a rám; brána k tomu řinčí železem a rána se vrátí ozvěnou."""
    big = size == "gate"
    p = 0.6 if big else 1.0
    latch = clink(r, 1800, 8000, 10, (0.005, 0.03))
    click = nb(r, 0.02, 150, 3500, 0.0005, 0.003, -2)
    slam_tau = (0.09 if big else 0.045) * r.uniform(0.5, 1.6)
    # deska křídla: hluboké módy doznívají desítky ms, vysoké jen pár ms – rána proto není jeden šumový záblesk
    thud_b = layer((u(nb(r, slam_tau * 6 + 0.1, 80 * p + 15, 380, r.uniform(0.002, 0.006), slam_tau, -1.5)), 0, 0.28 * lvl(r)),
                   (u(struck(r, click, 120 * p, 2800 * p, 30, (12, 30), 0.4, -2)), 0, 1.1 * lvl(r)),
                   (u(nb(r, 0.25, 230, 430, 0.002, r.uniform(0.018, 0.034), -0.5)), 0, 0.8 * lvl(r, 2)),       # nosné tělo desky
                   (u(nb(r, 0.15, 300, 1800, 0.001, 0.012, -2)), 0, 0.3))
    if action == "open":
        dur = (2.2 if big else 1.3) * r.uniform(0.8, 1.2)
        return layer((u(latch), 0, 0.4 if not big else 0.0), (u(creak(r, dur, p * r.uniform(0.9, 1.1))), 0.08, 1.0)), None
    if action == "close":
        at = (0.9 if big else 0.45) * r.uniform(0.8, 1.25)
        # západka zaskočí: suché cvaknutí 0,9–2,8 kHz (6–18 ms), křídlo dosedne a rána se dvakrát třikrát odrazí
        snap = layer((u(nb(r, 0.05, 900, 2800, 0.0003, r.uniform(0.002, 0.006), -0.5)), 0, 1.0), (u(latch), 0.002, 0.45 * lvl(r)))
        shut = contour(u(thud_b), [(50, -9.0), (90, -4.0), (150, 0.0), (330, 1.5), (1000, 1.0), (4000, 1.0)])
        lag = r.uniform(0.018, 0.06)
        return layer((u(creak(r, at, p * 1.1)), 0, 0.5 * lvl(r)), (shut, at, 1.0), (u(snap), at + lag, 0.75 * lvl(r, 3)),
                     *reflections(r, shut, at)), at + 0.002
    if action == "slam":
        clap = fracture(r, 350 * p + 100, 6000, None, (0.003, 0.015), (0.002, 0.006), -1.5)       # dřevo o dřevo
        rattle = grains(0.4, r, r.uniform(120, 300), (0.002, 0.01), 300, 4000) * adsr(n_of(0.4), 0.003, r.uniform(0.06, 0.14), release=0.1)
        frame = chips(r, r.uniform(0.3, 0.7), int(r.integers(5, 12)), 500, 4500, (4.0, 12.0), 1.0)  # zárubeň a kování zadrnčí
        parts = [(u(thud_b), 0.004, 1.0), (u(clap), 0.004, 0.6 * lvl(r)), (u(rattle), r.uniform(0.012, 0.04), 0.4 * lvl(r)),
                 (u(latch), r.uniform(0.015, 0.06), 0.6 * lvl(r)), (u(frame), r.uniform(0.02, 0.06), 1.0 * lvl(r))]
        if big:                                                     # železo brány: mříže se rozezní a dlouho drnčí
            iron = clink(r, 300, 3800, 54, (0.06, 0.35))
            parts[0] = (u(thud_b), 0.004, 0.7)
            parts += [(u(iron), 0.006, 0.8 * lvl(r)), (u(clink(r, 500, 4500, 34, (0.05, 0.25))), r.uniform(0.09, 0.2), r.uniform(0.3, 0.6))]
            for _ in range(int(r.integers(4, 10))):                 # pruty a řetěz po ráně ještě drnčí o sebe
                parts.append((u(clink(r, r.uniform(600, 1500), r.uniform(3500, 6500), 24, (0.01, 0.07))), r.uniform(0.05, 0.9) ** 1.3,
                              r.uniform(0.2, 0.5)))
            boom, lead = heavy(r, 1.5, (70, 300), 0.1, (220, 1200))
            parts.append((boom, max(0.0, 0.004 - lead), 0.4 * lvl(r, 3)))
        dry = tilt(layer(*parts), r.uniform(-1.2, 1.2))             # tvrdší nebo měkčí rána
        # dveře jsou prkno: plný střed, výšky rychle ubývají; brána duní dole a železo řinčí ve vyšších středech
        dry = contour(dry, [(50, 4.0), (130, 4.0), (420, -2.0), (900, 0.0), (2600, 3.0), (5000, 0.0), (9000, -8.0)] if big else
                      [(60, -4.0), (150, 2.0), (500, 3.0), (2000, 1.0), (4000, -3.0), (8000, -10.0)])
        dry = sharpen(dry, r, 0.1, 0.2)                             # vždy s plácnutím dřeva o dřevo
        if r.random() < 0.6:                                        # křídlo se odrazí: zárubeň klepne a kování zadrnčí (ne druhá rána)
            back = layer((u(nb(r, 0.12, 280, 1700, 0.001, r.uniform(0.012, 0.025), -2)), 0, 1.0),
                         (u(clink(r, 1500, 7000, 8, (0.005, 0.03))), r.uniform(0.0, 0.02), 0.5 * lvl(r)),
                         (u(chips(r, 0.25, int(r.integers(2, 6)), 600, 5000, (4.0, 10.0))), 0.01, 0.5 * lvl(r)))
            dry = layer((dry, 0, 1.0), (u(back), r.uniform(0.07, 0.2) * (1.5 if big else 1.0), r.uniform(0.3, 0.6)))
        echo = lowpass(dry, 1800 if big else 2500, 1)
        # křídlo před ranou letí: vzduch zasviští a pant krátce zaskřípe, teprve pak plácne o zárubeň
        swing = r.uniform(0.14, 0.32) * (1.5 if big else 1.0)
        k = n_of(swing)
        air = band_noise(k, r, 180 * p, 2200, -2) * np.linspace(0, 1, k) ** r.uniform(1.6, 3.0) * adsr(k, 0.0, 5.0, 1.0, 0.012)
        hinge = pad_to(creak(r, swing, p * r.uniform(1.0, 1.3)), k)[:k] * np.linspace(0, 1, k) * adsr(k, 0.0, 5.0, 1.0, 0.02)
        return layer((u(air), 0, r.uniform(0.2, 0.4)), (u(hinge), 0, r.uniform(0.1, 0.35)), (dry, swing, 1.0),
                     (echo, swing + r.uniform(0.09, 0.16) * (1.6 if big else 1.0), r.uniform(0.08, 0.18))), swing + 0.005
    raise ValueError(action)


PAPER = ("page", "rustle", "book_close", "scroll")


def paper(r, action: str = "page"):
    """Papír: otočení stránky, šustění listů, zaklapnutí knihy, rozvinutí svitku."""
    def sheet(length, bright=1.0):
        n = n_of(length)
        t = np.arange(n) / SR
        env = np.zeros(n)
        for _ in range(r.integers(2, 5)):
            env += r.uniform(0.3, 1.0) * np.exp(-((t - r.uniform(0.1, 0.9) * length) / r.uniform(0.02, 0.07)) ** 2)
        env = env / env.max() * adsr(n, 0.003, 1.0, 1.0, 0.04)
        rustle = band_noise(n, r, 1200 * bright, 9500, -1.0) * env
        crackle = pad_to(grains(length, r, 500, (0.0003, 0.002), 2000, 10000, 1.8), n) * env
        flex = nb(r, 0.18, 290, 1450, 0.008, 0.026, -1.5)
        return layer((settle(live(u(rustle) * 0.8 + u(crackle) * 0.6, r, 0.03, 0.8, 900, 11000), 0.06), 0, 1),
                     (u(flex), length * r.uniform(0.3, 0.78), 0.68))
    if action == "page":         # stránka: nadzvednutí, přejetí vzduchem, dosednutí
        length = r.uniform(0.35, 0.5)
        flick = nb(r, 0.04, 1500, 9000, 0.0005, 0.005, -1)
        return layer((sheet(length), 0, 1.0), (u(flick), length * 0.85, 0.5)), length * 0.85
    if action == "rustle":
        return sheet(r.uniform(0.5, 0.9), 0.8), None
    if action == "book_close":   # zaklapnutí: měkké plesknutí desek a výdech stránek
        slap = layer((u(nb(r, 0.2, 130, 700, 0.002, 0.022, -2)), 0, 1.0), (u(nb(r, 0.05, 700, 5000, 0.0005, 0.006, -2)), 0, 0.6))
        return layer((sheet(0.25), 0, 0.4), (u(slap), 0.2, 1.0), (u(nb(r, 0.25, 800, 5000, 0.01, 0.05)), 0.2, 0.2)), 0.202
    if action == "scroll":       # svitek: dlouhé suché rozvinutí
        length = r.uniform(0.9, 1.3)
        n = n_of(length)
        rasp = band_noise(n, r, 900, 8000, -1.5) * bell_env(n, length * 0.5, 1.2, length * 0.2) * \
            (0.6 + 0.5 * wander(n, r, 0.03)).clip(0.1, 1.6)
        return layer((settle(live(u(rasp), r, 0.05, 0.9, 700, 10000), 0.15), 0, 0.8), (sheet(length), 0, 0.6)), None
    raise ValueError(action)


MECHANISMS = ("lever", "chain", "gears", "portcullis", "stone_door", "crystal_hum", "crystal_break")


def shatter(r, seconds: float, count: int, lo: float = 2000.0, hi: float = 10000.0, spread: float = 0.12,
            q=(25.0, 70.0)) -> np.ndarray:
    """Tříštění: desítky střepů, každý je šumové cinknutí s vlastními krátkými rezonancemi (žádné ladění).
    q = jakost rezonancí: led a sklo cinkají krátce a každý střep jinde, takže nevznikne tón ani akord."""
    out = np.zeros(n_of(seconds) + n_of(0.15))
    for _ in range(count):
        at = r.exponential(spread)
        if at > seconds:
            continue
        exc = nb(r, 0.004, lo * 0.7, 14000, 0.0001, 0.0008, 0.0)
        f = np.exp(r.uniform(math.log(lo), math.log(hi), r.integers(4, 8)))
        modes = np.stack([f, r.uniform(q[0], q[1], len(f)) / (math.pi * f), r.uniform(0.3, 1.0, len(f))], axis=1)
        shard = add(u(modal(exc, modes, 0.06)), u(exc) * 0.7)
        place(out, shard * r.uniform(0.15, 1.0) * math.exp(-at / (spread * 2.5)), int(at * SR))
    return out


def mechanism(r, action: str = "lever"):
    """Mechanismy: páka, řetěz, ozubená kola, padací mříž, kamenné dveře, krystal (hučení, rozbití)."""
    if action == "lever":        # páka: zaskřípění, tah a zaklapnutí západky
        pull = r.uniform(0.3, 0.55)
        clunk = layer((u(nb(r, 0.2, 120, 450, 0.002, r.uniform(0.02, 0.035), -1.5)), 0, 0.6 * lvl(r)),
                      (u(fracture(r, 900, 8000, int(r.integers(1, 3)), (0.004, 0.015), (0.002, 0.005))), 0, 0.9 * lvl(r)),
                      (u(struck(r, nb(r, 0.01, 300, 5000, 0.0003, 0.002), 300, 3500, 18, (6, 14), 0.1, -2.5)), 0, 0.6))
        return layer((u(creak(r, pull, 0.8, "door")), 0, 0.45 * lvl(r)), (clunk, pull, 1.0),
                     (u(clink(r, 1200, 7000, 16, (0.01, 0.06))), pull + r.uniform(0.0, 0.03), 0.6 * lvl(r))), pull + 0.002
    if action == "chain":        # řetěz: těžké články přejíždějí přes hranu
        length = r.uniform(1.2, 1.8)
        out = np.zeros(n_of(length + 0.3))
        at = 0.0
        while at < length:
            link = layer((u(clink(r, 700, 5000, 14, (0.01, 0.06))), 0, 1.0), (u(nb(r, 0.05, 200, 1200, 0.0008, 0.008)), 0, 0.5))
            place(out, link * r.uniform(0.3, 1.0), int(at * SR))
            at += r.uniform(0.025, 0.09)
        return out, None
    if action == "gears":        # ozubená kola: pravidelné klapání rohatky s chvěním a temné mletí
        length = r.uniform(1.3, 2.4)
        n = n_of(length)
        out = np.zeros(n + n_of(0.2))
        rate = r.uniform(5.5, 13)
        size, metal = r.uniform(0.6, 1.7), r.uniform(0.15, 0.9)      # velké dřevěné kolo, nebo drobná kovová rohatka
        teeth = r.uniform(0.35, 1.0, int(r.integers(5, 9)))          # každý zub zabírá jinak a po otočce se to vrátí
        at, k = 0.0, 0
        while at < length:
            bite = float(teeth[k % len(teeth)])
            tick = layer((u(nb(r, 0.03, 500 / size, 5000 / size, 0.0003, 0.003 * size, -1.5)), 0, 1.0),
                         (u(clink(r, 1300 / size, 5000 / size, 8, (0.004, 0.02))), r.uniform(0.0, 0.004), metal),
                         (u(nb(r, 0.06, 150 / size ** 0.5, 700 / size ** 0.5, 0.001, 0.01 * size)), 0, 0.6 * size))
            place(out, tick * bite * r.uniform(0.8, 1.0), int(at * SR))
            at += 1 / rate * r.uniform(0.85, 1.15)
            k += 1
        low = r.uniform(110, 400)
        grind = band_noise(n, r, low, low * r.uniform(3.5, 8), r.uniform(-3.5, -1.5)) * (0.5 + 0.4 * wander(n, r, 0.05)).clip(0.1, 1.5) * adsr(n, 0.1, 1.0, 1.0, 0.3)
        return out + pad_to(u(grind) * r.uniform(0.25, 0.6), len(out)), None
    if action == "portcullis":   # padací mříž: řinčivý sjezd a těžký dopad do kamene
        fall = r.uniform(0.65, 0.95)
        out = [(mechanism(r, "chain")[0][:n_of(fall)] * adsr(n_of(fall), 0.01, 1.0, 1.0, 0.03), 0.0, 0.5)]
        slam, lead = heavy(r, 1.6, (75, 340), r.uniform(0.07, 0.11), (240, 1500))
        out += [(slam, fall - lead, 0.3 * lvl(r, 3)), (u(clink(r, 500, 6000, 34, (0.03, 0.45))), fall, 1.1 * lvl(r, 3)),
                (u(fracture(r, 700, 9000, None, (0.004, 0.02), (0.002, 0.007))), fall - 0.001, 0.4 * lvl(r)),
                (u(chips(r, 0.7, int(r.integers(4, 10)), 1200, 7000)), fall + 0.04, 0.25 * lvl(r))]
        hop, amp = fall, 1.0
        for _ in range(int(r.integers(2, 5))):                      # mříž poskočí a znovu dosedne, pokaždé slaběji a dřív
            hop += r.uniform(0.08, 0.2) * amp ** 0.5
            amp *= r.uniform(0.4, 0.65)
            out.append((u(clink(r, r.uniform(500, 1400), r.uniform(3500, 8000), 14, (0.02, 0.15))), hop, 1.0 * amp))
        # železná mříž: řinčí ve středech a výškách, dole jen krátce žuchne
        return contour(layer(*out), [(60, -5.0), (160, -2.0), (500, 0.0), (1500, 4.0), (4500, 4.0), (9000, 0.0)]), fall
    if action == "stone_door":   # kamenná deska: dlouhé drhnutí a dosednutí
        length = r.uniform(1.8, 2.4)
        stop, lead = heavy(r, 1.5, (75, 340), r.uniform(0.06, 0.1), (240, 1400))
        at = length - 0.15
        return layer((u(scrape(r, length, 200, 3200, 0.8)), 0, 0.8 * lvl(r, 3)), (stop, at - lead, 0.6 * lvl(r, 3)),
                     (u(fracture(r, 600, 8000, None, (0.004, 0.02), (0.002, 0.007))), at - 0.001, 0.6 * lvl(r)),
                     (u(chips(r, 0.5, int(r.integers(3, 9)), 1200, 7000)), at + 0.03, 0.2 * lvl(r))), None
    if action == "crystal_hum":  # krystal: zvonivé hučení – šumem buzené neharmonické rezonance, které se chvějí
        length = 2.4
        n = n_of(length)
        f = np.exp(r.uniform(math.log(900), math.log(7000), 9))
        f = np.concatenate([f, f * 2 ** (r.uniform(10, 35, len(f)) / 1200)])         # rozladěné dvojice
        modes = np.stack([f, r.uniform(0.02, 0.06, len(f)), r.uniform(0.3, 1.0, len(f))], axis=1)
        exc = band_noise(n, r, 700, 9000, 0.0) * bell_env(n, length * 0.45, 1.5, length * 0.18)
        hum = modal(exc, modes, 0.6)[:n + n_of(0.5)]
        air = pad_to(band_noise(n, r, 2500, 10000, -1) * bell_env(n, length * 0.45, 1.5, length * 0.18), len(hum))
        return u(hum) + u(air) * 0.12, None
    if action == "crystal_break":        # krystal pukne (někdy napřed naskočí prasklina) a rozsype se – pokaždé jinak dlouho
        snap = fracture(r, 1200, 12000, None, (0.003, 0.02), (0.001, 0.004), -0.5)
        pre = r.uniform(0.06, 0.2) if r.random() < 0.5 else 0.0
        dur, fall = r.uniform(0.6, 1.3), r.uniform(0.12, 0.4)
        parts = [(u(snap), pre, 1.0), (u(shatter(r, dur, int(r.integers(40, 100)), 1800, 10000, r.uniform(0.06, 0.2), (40.0, 130.0))), pre + 0.002, 0.8 * lvl(r)),
                 (u(nb(r, 0.3, 250, 1500, 0.002, r.uniform(0.02, 0.04), -2)), pre, 0.4 * lvl(r)),
                 (u(grain_field(n_of(dur), r, 900 * np.exp(-np.arange(n_of(dur)) / (fall * SR)), 0.0015)), pre + 0.02, 0.3 * lvl(r))]
        if pre:
            parts.append((u(fracture(r, 2000, 12000, 2, (0.003, 0.012), (0.001, 0.003), -0.5)), 0.0, r.uniform(0.3, 0.6)))
        return layer(*parts), pre + 0.002
    raise ValueError(action)


# =================================================================================================
# Voda a oheň
# =================================================================================================
def bubbles(r, seconds: float, count: int, rmin: float = 1.0, rmax: float = 6.0, env=None) -> np.ndarray:
    out = np.zeros(n_of(seconds + 0.06))
    for _ in range(count):
        at = r.uniform(0, seconds)
        if env is not None and r.random() > env(at):
            continue
        radius = math.exp(r.uniform(math.log(rmin), math.log(rmax)))
        place(out, bubble(radius, 0.06, r, r.uniform(0.5, 1.5)) * r.uniform(0.2, 1.0) * (radius / rmax) ** 0.3, int(at * SR))
    return out


def splash(r, size: float = 1.0, count: int = 60) -> np.ndarray:
    """Šplouchnutí: náraz na hladinu (šum), vír bublin, za chvíli dopadající kapky."""
    slap = nb(r, 0.3 * size + 0.15, 250, 7000, 0.0008, 0.03 * size + 0.01, -2)
    body_ = nb(r, 0.35, 110, 500 + 300 / size, 0.002, 0.04 * size, -2)
    bub = bubbles(r, 0.35 * size + 0.05, count, 0.8, 7 * size ** 0.5 + 2, env=lambda a: math.exp(-a / (0.18 * size + 0.04)))
    drops = bubbles(r, 0.5 * size, int(12 * size), 0.6, 2.5)
    hiss = nb(r, 0.5 * size + 0.2, 2500, 9000, 0.02, 0.12 * size, -1)
    return settle(layer((u(slap), 0, 0.9), (u(body_), 0, 0.6), (u(bub), 0.005, 0.8), (u(drops), 0.15 * size + 0.08, 0.3),
                        (u(hiss), 0.01, 0.15)), 0.06)


def plink(r, f0: float, octaves: float, tau: float) -> np.ndarray:
    """Kapka do vody: tón bubliny, který během doznění vystoupá až o oktávu."""
    t = t_axis(tau * 7)
    f = f0 * 2 ** (octaves * np.clip(t / (tau * 3), 0, 1) ** 0.7)
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / tau) * np.minimum(1, t / 0.0008)


def water(r, action: str = "splash", size: str = "small"):
    s = {"small": 0.5, "big": 1.6}.get(size, 1.0)
    if action == "splash":
        return splash(r, s, int(50 * s + 20)), 0.006
    if action == "drop":         # kapka do vody: cvrnknutí o hladinu a stoupající „plink“ bubliny
        first = r.uniform(0.002, 0.006)                                     # styk s hladinou 2–6 ms, bublina 20–70 ms, rozstřik
        parts = [(u(nb(r, 0.02, 1800, 7000, 0.0002, first / 3)), 0, r.uniform(0.25, 0.6)),
                 (u(plink(r, r.uniform(700, 1400), r.uniform(0.35, 1.0), r.uniform(0.007, 0.024))), first, 1.0),
                 (u(bubbles(r, 0.1, int(r.integers(2, 6)), 0.8, 2.4)), 0.02, r.uniform(0.15, 0.4))]
        at = first
        for k in range(int(r.integers(1, 4))):
            at += r.uniform(0.015, 0.055)
            parts.append((u(plink(r, r.uniform(1300, 2900), r.uniform(0.2, 0.8), r.uniform(0.003, 0.009))), at, r.uniform(0.15, 0.5) * 0.8 ** k))
        return settle(layer(*parts), 0.04), 0.008
    if action == "drip":         # kapání v jeskyni: čistší, výš
        return layer((u(plink(r, r.uniform(1300, 2200), r.uniform(0.4, 0.9), r.uniform(0.012, 0.025))), 0.002, 1.0),
                     (u(nb(r, 0.006, 3000, 10000, 0.0002, 0.0005)), 0, 0.2),
                     (u(bubble(r.uniform(1.2, 4), 0.24, r)), r.uniform(0.018, 0.085), r.uniform(0.22, 0.55))), 0.006
    if action == "wade":         # brodění: protažené šplouchání
        n = n_of(1.0)
        swirl = band_noise(n, r, 300, 4000, -1) * bell_env(n, 0.25, 1.2, 0.25) * adsr(n, 0.01, 1.0, 1.0, 0.2)
        return add(u(swirl) * 0.5, u(bubbles(r, 0.9, 80, 1, 6, env=lambda a: math.exp(-((a - 0.25) / 0.3) ** 2))) * 0.8), None
    raise ValueError(action)


def crackles(r, seconds: float, rate: float, big: float = 0.15, clustered: float = 0.6) -> np.ndarray:
    """Praskání dřeva v ohni: dřevité cvaky v pásmu 0,7–9 kHz (lognormální síla). Nepřicházejí rovnoměrně –
    část (clustered) se sype ve shlucích po 0,2–1,5 s, mezi nimi jsou pauzy (jako když chytne tříska)."""
    n = n_of(seconds)
    out = np.zeros(n)
    total = r.poisson(rate * seconds)
    times = list(r.uniform(0, seconds, int(total * (1 - clustered))))
    left = total - len(times)
    while left > 0:
        centre, width = r.uniform(0, seconds), r.uniform(0.2, 1.5)
        k = min(left, int(r.integers(3, 30)))
        times += list(centre + r.exponential(width / 3, k))
        left -= k
    for at in times:
        if not 0 <= at < seconds:
            continue
        amp = min(1.0, r.lognormal(-2.2, 0.9))
        k = n_of(r.uniform(0.0006, 0.004))
        click = r.standard_normal(k) * np.exp(-np.arange(k) / (k / 4))
        if r.random() < big:         # větší lusknutí: krátce se ozve dřevo (pár hustých módů, ne tón)
            f = r.uniform(700, 2600, 4)
            click = pad_to(click, n_of(0.02)) + modal(click, np.stack([f, r.uniform(0.002, 0.006, 4), r.uniform(0.3, 0.8, 4)], axis=1), 0.02)[:n_of(0.02)] * 0.5
            amp = min(1.0, amp * 3)
        place(out, click * amp, int(at * SR))
    return bandpass(out, 700, 9000, 2)


def flame(r, seconds: float, flutter: float = 1.0, breathe: float = 0.0) -> np.ndarray:
    """Hučení plamene: turbulentní šum 90–900 Hz s nepravidelným plápoláním a syčením; breathe = pomalé
    dýchání ohně (± dB v periodách 2–8 s)."""
    n = n_of(seconds)
    roar_ = band_noise(n, r, 110, 900, -4, 3)                       # pod 100 Hz oheň skoro nic nemá
    mod = 0.6 + 0.4 * np.clip(wander(n, r, 0.08, 0.8) * flutter, -1, 1)
    hiss = band_noise(n, r, 2000, 8000, -1)
    out = live(u(roar_ * mod) + u(hiss * mod) * 0.1, r, 0.07, 0.6)          # každý jazyk plamene hučí jinak vysoko
    if breathe > 0:
        out = out * 10 ** (np.clip(wander(n, r, 3.0, breathe * 0.6), -breathe, breathe) / 20)
    return out


def fire_pop(r) -> np.ndarray:
    """Lusknutí polena: dřevité prasknutí 0,8–6 kHz, krátká ozva dřeva, pár jisker (ne bílý šum)."""
    snap = nb(r, 0.02, 800, 6000, 0.0002, r.uniform(0.0012, 0.0025), -2.0)
    woody = struck(r, snap[:n_of(0.006)], 600, 2600, 10, (6, 14), 0.03, -2)
    low = nb(r, 0.05, 220, 900, 0.0006, 0.006, -2)
    sparks = lowpass(crackles(r, 0.25, 60, 0.0), 9000, 2) * adsr(n_of(0.25), 0.002, 0.08, release=0.08)
    return layer((u(snap), 0, 1.0), (u(woody), 0, 0.6), (u(low), 0, 0.35), (settle(u(sparks), 0.04), 0.015, 0.4))


def fire(r, action: str = "pop"):
    if action == "pop":
        return fire_pop(r), 0.001
    if action == "ignite":       # vzplanutí: nádech vzduchu, „vuf“ plamene, rozhoření
        n = n_of(1.6)
        woof = sweep_noise(r, 1.6, r.uniform(220, 380), r.uniform(1900, 3800), r.uniform(0.6, 1.1), -1.5) * \
            bell_env(n, r.uniform(0.08, 0.2), 1.5, r.uniform(0.25, 0.45)) * adsr(n, 0.01, 1.0, 1.0, 0.4)
        puff = nb(r, 0.6, 100, 400, 0.03, r.uniform(0.06, 0.11), -1.5)
        return layer((u(live(woof, r, 0.07, 0.8, 120, 4000)), 0, 1.0), (u(puff), 0.06, r.uniform(0.25, 0.4)),
                     (u(crackles(r, 1.2, r.uniform(50, 130))) * adsr(n_of(1.2), 0.05, 0.5, release=0.3), 0.14, r.uniform(0.6, 1.0)),
                     (u(flame(r, 1.4)) * adsr(n_of(1.4), 0.15, 0.5, release=0.4), 0.1, r.uniform(0.25, 0.45))), None
    if action == "extinguish":   # uhašení: zasyčení páry, poslední praskání, výdech kouře
        n = n_of(1.3)
        hiss = band_noise(n, r, 1800, 9000, -1) * adsr(n, 0.01, r.uniform(0.22, 0.32), release=0.3) * (0.7 + 0.4 * wander(n, r, 0.02)).clip(0.2, 1.5)
        puff = nb(r, 0.5, 120, 600, 0.01, 0.07, -3)
        return layer((u(live(hiss, r, 0.05, 0.8, 1200, 12000)), 0, 1.0), (u(puff), 0, 0.4), (u(crackles(r, 0.9, 50, 0.1)) * adsr(n_of(0.9), 0.005, 0.25, release=0.3), 0.03, 0.4)), 0.02
    raise ValueError(action)


# =================================================================================================
# Svisty, rány, zvony
# =================================================================================================
def whoosh(r, length: float = 0.8):
    """Svist: pásmový šum s Dopplerovým obloukem. Losuje se nejen barva (pásmo, jas, hvízdnutí), ale i průběh:
    kde je vrchol, jak strmě nabíhá a odeznívá, zda vzduch pleská (chvění) a zda se švih vrátí druhým slabším
    obloukem. Bod synchronizace je vrchol."""
    peak = length * r.uniform(0.3, 0.8)
    n = n_of(length + 0.3)
    x = colored(n, r, r.uniform(-2.5, 0.0))
    lo, hi = r.uniform(150, 700), r.uniform(1200, 6000)
    q = r.uniform(0.7, 2.6)
    width = length * r.uniform(0.15, 0.5)
    doppler = 2 ** (r.uniform(1.0, 4.0) / 12)                     # průlet: výška po vrcholu klesne
    whistle = r.uniform(0.0, 0.5) if r.random() < 0.6 else 0.0
    fw = r.uniform(1800, 4500)

    def mag(t, f):
        w = math.exp(-((t - peak) / width) ** 2)
        shift = doppler ** (-math.tanh((t - peak) / (length * 0.15)))
        fc = (lo + (hi - lo) * w) * shift
        return resonance(f, fc, fc / q) * 0.7 + 0.3 * (1 / (1 + (f / (fc * 2.5)) ** 4)) + \
            whistle * w * resonance(f, fw * shift, fw / 14) * 0.08
    env = bell_env(n, peak, r.uniform(0.9, 3.6), length * r.uniform(0.06, 0.3))
    if r.random() < 0.4:                                          # švih se vrátí: druhý slabší oblouk
        t = np.arange(n) / SR
        back = peak + length * r.uniform(0.25, 0.5)
        env = env + r.uniform(0.3, 0.7) * np.exp(-((t - back) / (length * r.uniform(0.06, 0.14))) ** 2)
    if r.random() < 0.5:                                          # vzduch pleská
        env = env * (1 + r.uniform(0.3, 0.7) * wander(n, r, r.uniform(0.015, 0.04))).clip(0.15, 2.0)
    trail = nb(r, length * 0.7, 120, 650, 0.018, length * 0.085, -1.5)
    air = live(stft_filter(x, mag), r, r.uniform(0.04, 0.1), r.uniform(0.3, 0.7))              # vír: pásma vzduchu kolísají zvlášť
    return layer((u(air * env * adsr(n, 0.005, 5.0, 1.0, 0.22)), 0, 1),
                 (u(trail), peak + length * r.uniform(0.07, 0.2), r.uniform(0.38, 0.64))), peak


def rumble(r, length: float = 2.5):
    """Dunění země: temný šum 45–250 Hz, k tomu mletí a posouvání kamení ve středech (aby bylo slyšet i bez basů)."""
    n = n_of(length)
    env = bell_env(n, length * r.uniform(0.3, 0.45), 1.3, length * 0.25) * adsr(n, 0.02, 1.0, 1.0, length * 0.3)
    deep = band_noise(n, r, 45, 260, -3, 3) * (0.8 + 0.4 * wander(n, r, 0.15)).clip(0.3, 1.6)
    grind = band_noise(n, r, 200, 1600, -2.5) * (0.6 + 0.6 * wander(n, r, 0.05)).clip(0.1, 1.8)
    rocks = pad_to(grains(length, r, r.uniform(30, 50), (0.003, 0.015), 400, 3500, 2.0), n)
    knocks = np.zeros(n)
    for _ in range(int(length * r.uniform(4, 7))):
        place(knocks, u(nb(r, 0.12, 140, 900, 0.002, r.uniform(0.012, 0.03), -2)) * r.uniform(0.3, 1.0),
              int(r.uniform(0.05, length * 0.8) * SR))
    return live(u(deep) * 0.8 + u(grind) * 0.55 + u(rocks) * 0.25 + u(knocks) * 0.5, r, 0.12, 0.85, 60, 3000) * env, None


def hit(r, material: str = "stone"):
    """Fyzický dopad (bez magie). Každý materiál má vlastní stavbu, ne společné „bum“:
    stone  prásk ve středech a výškách (hlavní složka), krátké tělo, rozezněný blok, úlomky, které odskakují
    earth  měkké žuchnutí bez prásku, sprška hlíny a hroudy, které dopadají o chvíli později
    wood   úder do desky: dřevité prásknutí, husté módy, zadrnčení
    metal  řinčení: desítky neharmonických módů se záznějemi
    body   pád těla"""
    if material == "stone":
        core, lead = heavy(r, 1.1, (95, 380), r.uniform(0.03, 0.055), (300, 2200), 0.9, 0.4)
        snap = fracture(r, 700, 10000, None, (0.004, 0.02), (0.002, 0.008))
        block = struck(r, nb(r, 0.01, 300, 5000, 0.0003, 0.002), 280, 3600, 22, (4, 10), 0.07, -2.5)
        grind = crush(r, r.uniform(0.25, 0.6), 1000, 8000, r.uniform(600, 1400), r.uniform(0.05, 0.14))
        weight = nb(r, 0.3, 150, 320, 0.002, r.uniform(0.012, 0.027), -0.5)             # tělo kamene 35–80 ms
        parts = [(core, 0, 0.35 * lvl(r, 3)), (u(weight), lead, 0.45 * lvl(r, 3)), (u(snap), lead - 0.001, 1.0 * lvl(r, 3)),
                 (u(block), lead, 0.5 * lvl(r)), (u(grind), lead + 0.003, 0.35 * lvl(r))]
        for at in np.sort(r.uniform(0.025, 0.14, int(r.integers(3, 7)))):                 # odštípnuté kusy: shluk hned po ráně
            f = r.uniform(1500, 3200)
            parts.append((u(chips(r, 0.012, 1, f, min(6000.0, f * r.uniform(1.6, 2.4)), (4.0, 10.0))), lead + at, r.uniform(0.6, 1.5) * (1 - 2.5 * at)))
        parts.append((u(chips(r, r.uniform(0.3, 0.7), int(r.integers(3, 8)), 1300, 7000)), lead + r.uniform(0.1, 0.2), 0.5 * lvl(r)))
        out = layer(*parts)
        return stone_balance(out, r), lead
    if material == "earth":
        core, lead = heavy(r, 1.3, (80, 340), r.uniform(0.07, 0.12), (220, 1000), 0.8, 0.5)
        n = n_of(r.uniform(0.5, 0.9))
        spray = bandpass(grain_field(n, r, r.uniform(900, 1800) * bell_env(n, r.uniform(0.04, 0.1), 1.3, r.uniform(0.08, 0.18)) + 10,
                                     r.uniform(0.002, 0.005), 1.4), 300, 2800) * adsr(n, 0.0, 5.0, 1.0, 0.25)
        parts = [(core, 0, 0.65), (u(_texture(r, "dirt", 2.0, True)), lead, 0.7 * lvl(r)), (u(spray), lead + 0.01, 0.6 * lvl(r)),
                 (u(nb(r, 0.1, 900, 4500, 0.001, r.uniform(0.006, 0.012), -1.5)), lead, 0.5 * lvl(r)),          # krátké plesknutí
                 (u(chips(r, r.uniform(0.5, 1.1), int(r.integers(8, 18)), 240, 2600, (3.0, 8.0), 1.0)), lead + r.uniform(0.04, 0.12), 0.9 * lvl(r))]
        for _ in range(int(r.integers(2, 7))):                         # hroudy dopadají zpátky
            parts.append((u(thud(r, 0.7, r.uniform(0.012, 0.025), 110)), lead + r.uniform(0.12, 0.6), r.uniform(0.2, 0.6)))
        return lowpass(layer(*parts), r.uniform(2800, 4500), 2), lead     # hlína nepráská: bez výšek
    if material == "wood":
        knock, _ = wood(r, "knock")
        clap = fracture(r, 500, 7000, int(r.integers(1, 4)), (0.003, 0.012), (0.002, 0.005), -1.5)
        rattle = grains(0.35, r, r.uniform(100, 260), (0.002, 0.008), 400, 4000) * adsr(n_of(0.35), 0.003, r.uniform(0.05, 0.12), release=0.1)
        splinters = chips(r, r.uniform(0.15, 0.35), int(r.integers(2, 6)), 700, 3200, (4.0, 10.0))       # třísky: tišší a temnější než kámen
        mode = r.uniform(280, 500)
        bend = struck(r, nb(r, 0.012, 250, 3000, 0.0003, 0.002, -1), mode, mode * 1.3, 7, (16, 30), 0.22, -1.0)      # deska pruží 45–95 ms
        out = layer((knock, 0, 0.6), (u(clap), 0.001, 0.7 * lvl(r)), (u(bend), 0.001, 0.5 * lvl(r, 3)),
                    (u(nb(r, 0.25, 90, 400, 0.003, r.uniform(0.025, 0.045), -1.5)), 0, 0.3 * lvl(r)),
                    (u(rattle), r.uniform(0.02, 0.05), 0.7 * lvl(r)), (u(splinters), r.uniform(0.02, 0.07), 0.6 * lvl(r)),
                    (u(fracture(r, 700, 2800, 2, (0.006, 0.03), (0.002, 0.005), -1.5)), r.uniform(0.05, 0.13), r.uniform(0.4, 0.8)))      # deska ještě praskne
        return sharpen(out, r, 0.09, 0.24), 0.003
    if material == "metal":     # řinčení: desítky neharmonických módů a drnčivý šum
        click = nb(r, 0.006, 1000, 12000, 0.0001, 0.0006, 0.0)
        f = np.exp(r.uniform(math.log(260), math.log(9000), 44))
        f = np.concatenate([f, f[:14] * 2 ** (r.uniform(6, 30, 14) / 1200)])           # zázněje dvojic
        # vysoké módy v kovu mizí první (nad 4 kHz do desítek ms) – jinak z rány zbude jedna pískavá čára
        modes = np.stack([f, r.uniform(0.12, 0.6, len(f)) * r.uniform(0.6, 1.3) * (300 / f) ** 0.45 / (1 + (f / 3600) ** 2), r.uniform(0.3, 1.0, len(f))], axis=1)
        ring = modal(click, modes, 1.8)
        clang = nb(r, 0.25, 500, 8000, 0.0005, 0.03, -1.5)
        body_ = nb(r, 0.2, 120, 600, 0.002, 0.03, -2)
        out = layer((u(click), 0, 0.5), (u(nb(r, 0.03, 1300, 3000, 0.0002, r.uniform(0.0015, 0.003), -0.5)), 0, 0.7 * lvl(r, 2)), (u(ring), 0, 1.0),
                    (u(clang), 0, 0.5 * lvl(r, 3)), (u(body_), 0, 0.4 * lvl(r, 3)))
        at = 0.0
        for k in range(int(r.integers(1, 4))):                      # kusy kovu o sebe ještě jednou dvakrát zadrnčí
            at += r.uniform(0.045, 0.16)
            out = layer((out, 0, 1.0), (u(clink(r, 500, 3800, 18, (0.02, 0.07))), at, r.uniform(0.2, 0.5) * 0.8 ** k))
        return out * adsr(len(out), 0.0, 5.0, 1.0, 0.4), 0.003
    if material == "body":
        return body(r, "fall")
    raise ValueError(material)


def dishes(r):
    """Keramika položená na dřevo. Po dosednutí ještě cinkne okraj o druhou misku."""
    hit_ = nb(r, 0.02, 700, 9500, 0.0002, 0.001)
    modes = mode_bank(r, r.uniform(700, 1400), 7200, 13, (60, 170), -1.5)
    parts = [(u(nb(r, 0.25, 190, 1100, 0.001, 0.02)), 0, 0.58),
             (u(modal(hit_, modes, 0.57)), 0, 1.0)]
    at = r.uniform(0.035, 0.14)
    for k in range(r.integers(1, 4)):
        ring = struck(r, hit_, 1700, 8100, 11, (85, 200), 0.35, -1.0)
        parts.append((u(ring), at, 0.78 * 0.66 ** k))
        at += r.uniform(0.03, 0.085)
    return layer(*parts), 0.004


def thunder(r, distance="near"):
    """Čas události je příchod zvuku. V dálce mizí prásk a prodlužují se odrazy od terénu."""
    cutoff, crack, delay = {"near": (9500, 1.0, 0.04), "mid": (2700, 0.56, 0.15), "far": (850, 0.22, 0.33)}[distance]
    parts = [(u(fracture(r, 380, 11000, 7, (0.008, 0.045), (0.003, 0.013))), 0, crack),
             (u(nb(r, 0.88, 85, 1250, 0.008, 0.11, -1.5)), 0, 0.62)]
    at = delay
    for _ in range(r.integers(6, 11)):
        n = n_of(r.uniform(0.85, 1.55))
        rolling = band_noise(n, r, 72, r.uniform(360, 1030), -2.0)
        rolling *= np.clip(0.55 + wander(n, r, 0.052), 0.04, 1.6)
        rolling *= adsr(n, r.uniform(0.012, 0.12), r.uniform(0.12, 0.29), release=0.46)
        parts.append((u(live(rolling, r, 0.09, 0.8, 80, 1500, 5)), at, r.uniform(0.36, 0.78) * math.exp(-at / 1.4)))
        at += r.uniform(0.08, 0.31) + 0.5 * delay
    return lowpass(layer(*parts), cutoff, 3), 0.012


def bell(r):
    """Zvon: neharmonické částkové tóny (hum, prima, tercie, kvinta, nominála…) ve dvojicích se záznějemi,
    úder paličky a dlouhé doznění až do ticha. (Zvon tónový být má – jediný takový zvuk mimo ptáky a kapky.)"""
    f = r.uniform(180, 300)
    ratios = (0.5, 1.0, 1.19, 1.5, 2.0, 2.52, 2.66, 3.01, 4.1, 5.43, 6.8)
    taus = (2.6, 2.2, 1.7, 1.3, 1.4, 0.8, 0.7, 0.55, 0.4, 0.25, 0.18)
    amps = (0.6, 1.0, 0.7, 0.4, 0.8, 0.35, 0.3, 0.25, 0.15, 0.1, 0.08)
    length = 9.0
    t = t_axis(length)
    ring = np.zeros(len(t))
    for k, tau, a in zip(ratios, taus, amps):
        beat = r.uniform(0.3, 1.6)                                  # litý zvon není dokonale kruhový: dvojice
        for df, w in ((-beat / 2, 1.0), (beat / 2, r.uniform(0.4, 0.9))):
            ring += a * w * np.sin(2 * math.pi * (f * k + df) * t) * np.exp(-t / (tau * r.uniform(0.9, 1.1)))
    ring *= np.minimum(1.0, t / 0.002)
    strike = nb(r, 0.03, 1200, 9000, 0.0003, 0.003, -1)
    clang = struck(r, strike, 800, 7000, 20, (15, 40), 0.15, -2)
    out = layer((u(ring), 0, 1.0), (u(strike), 0, 0.3), (u(clang), 0, 0.25))
    return out * adsr(len(out), 0.0, 20.0, 1.0, 3.0), 0.004


# =================================================================================================
# Řetěz, tlapa, náraz těla, kontakt s holí – zvuky, které si filmové akce volají samy (viz action.py)
# =================================================================================================
CHAIN_WORK = ("swing", "hit", "touch")


def link(r, lo: float = 2200.0, hi: float = 4500.0, tau=(0.004, 0.018)) -> np.ndarray:
    """Dotyk dvou článků řetězu: 3–8 ms styk kovu 1,3–3 kHz a pár krátkých módů – drobný a pokaždé jinde."""
    touch = nb(r, 0.02, 1300, 3000, 0.0002, r.uniform(0.0015, 0.004), -1.0)
    f = np.exp(r.uniform(math.log(lo), math.log(hi), 7))
    modes = np.stack([f, r.uniform(tau[0], tau[1], 7), r.uniform(0.3, 1.0, 7)], axis=1)
    return layer((u(touch), 0, 0.8), (u(modal(touch[:n_of(0.006)], modes, tau[1] * 6)), 0, 0.7))


def chain_work(r, action: str = "swing"):
    """Řetěz jako zbraň a jako předmět v ruce:
    swing  rozvinutí – články kloužou přes sebe (700–1800 Hz, 120–220 ms) a 4–8krát se dotknou, čím dál hustěji;
    hit    zásah – krátký tvrdý úder kovu (4–9 ms), malé tělo a 100–180 ms nepravidelného dozvuku článků;
    touch  prsty nebo ruka řetězem pohnou – jeden čitelný dotyk 1,5–3 kHz a dva tři články, které dosednou."""
    if action == "swing":
        length = r.uniform(0.17, 0.25)
        n = n_of(length + 0.06)
        t = np.arange(n) / SR
        peak = length * r.uniform(0.62, 0.8)
        env = np.where(t < peak, (t / peak) ** r.uniform(1.1, 1.9), np.exp(-(t - peak) / (length * 0.16)))
        slide = band_noise(n, r, 700, 1800, -1.0) * np.clip(0.45 + 0.9 * wander(n, r, r.uniform(0.006, 0.012)), 0.04, 2.0)
        parts = [(settle(u(slide * env), 0.03), 0.0, 1.0)]
        for k in np.sort(r.uniform(0.12, 1.0, int(r.integers(4, 9)))) ** 0.7:
            parts.append((u(link(r)), k * length, r.uniform(0.3, 0.75) * (0.5 + 0.5 * k)))
        air = nb(r, 0.2, 240, 900, 0.05, 0.03, -2)                    # váha řetězu žene vzduch
        parts.append((u(air), max(0.0, peak - 0.06), 0.3))
        return layer(*parts), None
    if action == "hit":
        strike = nb(r, 0.05, 900, 6000, 0.0002, r.uniform(0.002, 0.0045), -1.5)
        f = np.exp(r.uniform(math.log(620), math.log(5200), 22))
        modes = np.stack([f, r.uniform(0.012, 0.045, 22) * (900 / f) ** 0.55 / (1 + (f / 3600) ** 4), r.uniform(0.3, 1.0, 22)], axis=1)
        ring = modal(strike[:n_of(0.009)], modes, 0.3)
        weight = nb(r, 0.16, 190, 620, 0.001, r.uniform(0.014, 0.024), -1.5)
        parts = [(u(strike), 0.0, 1.0), (u(ring), 0.0, 0.7 * lvl(r, 2)), (u(weight), 0.0, 0.75 * lvl(r, 2))]
        at = 0.0
        for k in range(int(r.integers(4, 8))):                        # články doklapou, pokaždé v jiném rozestupu
            at += r.uniform(0.014, 0.042)
            parts.append((u(link(r, 1600, 4200, (0.006, 0.022))), at, r.uniform(0.3, 0.7) * 0.8 ** k))
        return layer(*parts), 0.002
    if action == "touch":
        parts = [(u(nb(r, 0.04, 1500, 3000, 0.0006, r.uniform(0.004, 0.008), -1.0)), 0.0, 0.9), (u(link(r, 1500, 3200)), 0.001, 0.9),
                 (u(nb(r, 0.09, 380, 1100, 0.002, 0.012, -1.5)), 0.0, 0.35)]
        at = r.uniform(0.035, 0.07)
        lo = r.uniform(1100, 2300)
        for k in range(int(r.integers(2, 5))):
            parts.append((u(link(r, lo, lo * 2.2)), at, r.uniform(0.3, 0.8) * 0.85 ** k))
            at += r.uniform(0.03, 0.1)
        n = n_of(r.uniform(0.09, 0.18))                                # článek sjede po článku
        slide = band_noise(n, r, 700, 1800, -1.0) * bell_env(n, 0.04, 1.2, 0.04) * np.clip(0.4 + 1.0 * wander(n, r, 0.006), 0.02, 2.0)
        parts.append((settle(u(slide), 0.04), r.uniform(0.0, 0.03), r.uniform(0.25, 0.55)))
        return layer(*parts), 0.002
    raise ValueError(action)


def paw(r, surface: str = "grass"):
    """Došlap velké tlapy: měkké tělo polštářků 180–400 Hz (25–65 ms), stlačený povrch 0,8–2 kHz (30–90 ms)
    a o 15–50 ms později drápy, které se zachytí (1,8–4 kHz). Není to bota: žádná pata a špička."""
    tau = r.uniform(0.012, 0.022)
    pad = layer((u(nb(r, tau * 6 + 0.05, r.uniform(165, 215), r.uniform(340, 460), r.uniform(0.003, 0.007), tau, -1.0)), 0.0, 1.0),
                (u(nb(r, tau * 5 + 0.05, 90, 210, 0.005, tau * 1.2, -1.5)), 0.0, 0.4))
    press = r.uniform(0.05, 0.12)
    n = n_of(press + 0.05)
    squash = band_noise(n, r, 800, 2000, -1.5) * bell_env(n, press * 0.35, 1.2, press * 0.3) * \
        np.clip(0.5 + 0.8 * wander(n, r, 0.006), 0.05, 2.0) * adsr(n, 0.001, 5.0, 1.0, 0.03)
    top = _texture(r, surface, r.uniform(0.7, 1.1), True)
    parts = [(u(pad), 0.0, 1.0), (u(squash), 0.004, r.uniform(0.35, 1.0)), (u(top), 0.006, r.uniform(0.2, 0.75)),
             (u(nb(r, tau * 5 + 0.05, 200, 520, 0.004, tau * 0.8, -1.5)), r.uniform(0.025, 0.08), r.uniform(0.2, 0.9))]      # váha se převalí přes prsty
    at = r.uniform(0.015, 0.05)
    for k in range(int(r.integers(2, 5))):
        parts.append((u(nb(r, 0.03, 1800, 4000, 0.0004, r.uniform(0.002, 0.005), -1.0)), at, r.uniform(0.2, 0.42) * 0.85 ** k))
        at += r.uniform(0.004, 0.018)
    return lowpass(layer(*parts), 7000, 2), 0.008


CRASH = ("cloth", "chitin", "fur", "armor")


def crash(r, material: str = "cloth"):
    """Velké tělo dopadne na zem: váha (90–420 Hz) a to, z čeho tělo je. Kámen má stomp a hit_stone.
    cloth hábit a kosti pod ním · chitin krunýř lupne, nohy a blány doklapou · fur měkká masa · armor pláty."""
    core = layer((u(nb(r, 0.5, 90, 300, 0.005, r.uniform(0.04, 0.07), -1.5)), 0.0, 0.9),
                 (u(nb(r, 0.35, 230, 620, 0.003, r.uniform(0.022, 0.04), -1.5)), 0.001, 0.9 * lvl(r, 2)))
    parts = [(u(core), 0.0, 1.0)]
    if material == "cloth":
        parts += [(u(cloth(r, r.uniform(0.3, 0.5), True)), 0.01, 0.55), (u(nb(r, 0.2, 800, 1700, 0.004, 0.022, -2)), 0.004, 0.4 * lvl(r, 3)),
                  (u(nb(r, 0.3, 240, 900, 0.004, 0.03, -2)), r.uniform(0.09, 0.17), 0.45)]
    elif material == "chitin":
        at = 0.0
        for k in range(int(r.integers(5, 10))):
            parts.append((u(chitin(r)), at, r.uniform(0.35, 0.85) * 0.9 ** k))
            at += r.uniform(0.012, 0.075)
        n = n_of(r.uniform(0.25, 0.4))
        wing = band_noise(n, r, 500, 2600, -2) * bell_env(n, 0.05, 1.3, 0.08) * np.clip(0.4 + 1.1 * wander(n, r, 0.008), 0.02, 2.0)
        parts.append((settle(u(wing), 0.05), 0.03, 0.4))
    elif material == "fur":
        parts += [(u(nb(r, 0.3, 300, 1300, 0.006, 0.04, -3)), 0.004, 0.45), (u(thud(r, 0.9, 0.04, 90)), r.uniform(0.12, 0.2), 0.45)]
    elif material == "armor":
        at = 0.0
        for k in range(int(r.integers(4, 8))):
            parts.append((u(clink(r, 500, 4200, 26, (0.01, 0.06))), at, r.uniform(0.4, 0.9) * 0.85 ** k))
            at += r.uniform(0.03, 0.13)
    else:
        raise ValueError(material)
    return layer(*parts), 0.008


def chitin(r, size: float = 1.0) -> np.ndarray:
    """Dotyk tvrdého krunýře o zem: suché 8–14ms ťuknutí 0,9–3,3 kHz s krátkou dutou ozvou – není to kov ani podrážka."""
    tap = nb(r, 0.03, 900 / size ** 0.3, 3300, 0.0003, r.uniform(0.0025, 0.0045), -1.0)
    shell = struck(r, tap[:n_of(0.006)], 850 / size ** 0.3, 3300, 9, (4, 9), 0.04, -1.5)
    return layer((u(tap), 0, 1.0), (u(shell), 0, 0.7))


def leg(r):
    """Hmyzí noha dosedne: tvrdý hrot (chitin), hned za ním tíha těla v kloubu 170–420 Hz (50–100 ms) a zadření drápku."""
    tau = r.uniform(0.016, 0.03)
    parts = [(u(chitin(r)), 0.0, 1.0), (u(nb(r, tau * 5 + 0.04, 170, 420, 0.003, tau, -1.0)), 0.003, r.uniform(0.6, 0.95))]
    if r.random() < 0.6:
        parts.append((u(nb(r, 0.03, 1300, 3400, 0.0005, 0.003, -1.0)), r.uniform(0.018, 0.045), r.uniform(0.2, 0.45)))
    return layer(*parts), 0.003


def parry(r):
    """Něco zasáhne dřevěnou hůl: suchý kontakt 8–15 ms (0,9–3,8 kHz) a krátká ozva dříku. Žádná rána do země."""
    tick = nb(r, 0.04, 900, 3800, 0.0002, r.uniform(0.003, 0.005), -1.5)
    rod = struck(r, tick[:n_of(0.008)], r.uniform(420, 560), 1900, 16, (6, 11), 0.12, -2.0)
    parts = [(u(tick), 0, 0.9 * lvl(r, 2)), (u(rod), 0.001, 0.75 * lvl(r, 2)), (u(nb(r, 0.12, 260, 620, 0.001, 0.016, -1.5)), 0, 0.45 * lvl(r, 3))]
    at = 0.0
    for k in range(int(r.integers(1, 3))):                              # hůl se zachvěje v ruce
        at += r.uniform(0.022, 0.06)
        parts.append((tilt(u(rod), r.uniform(-1.5, 0.5)), at, r.uniform(0.2, 0.5) * 0.8 ** k))
    return layer(*parts), 0.002

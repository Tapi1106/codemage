"""Smyčky v prostoru (oheň, voda) a stereo kulisy míst.

Kulisa není basové hučení: má vzduch (růžový šum 200–6000 Hz), pohyb (poryvy, pomalé dýchání úrovně) a drobné
události (kapky, vzdálené ozvy, šelest, ptáci s vlastním repertoárem). Všechno se dá vyrobit v libovolné délce
ze seedu – mix si kulisu a smyčky skládá pro každý film zvlášť (seed z id scény), takže dva filmy nikdy nemají
stejný les ani stejný oheň a nic se po 22 s neopakuje.
"""
from __future__ import annotations

import math

import numpy as np

from . import creatures
from .dsp import (contour, SR, adsr, band_noise, bandpass, bell_env, bubble, colored, convolve, envelope, fades, grain_field, highpass, lowpass,
                  modal, n_of, place, rng, stft_filter, wander)
from .synth import (bubbles, chips, clink, cloth, crackles, creak, fire_pop, flame, layer, nb, plink, splash, stone, thud, u,
                    wood)


def _swell(n: int, r, db: float, period: float) -> np.ndarray:
    """Pomalé dýchání úrovně: ± db v periodách kolem period sekund."""
    return 10 ** (np.clip(wander(n, r, period, db * 0.6), -db, db) / 20)


# =================================================================================================
# Smyčky (oheň, voda) – poziční zdroje
# =================================================================================================
def loop_campfire(r, seconds: float = 24.0) -> np.ndarray:
    """Táborák, který žije: plamen dýchá (±4 dB v periodách 2–8 s), praskání přichází ve shlucích s pauzami,
    občas luskne poleno a jednou za čas se polena sesednou (žuchnutí, sprška jisker, oheň se rozhoří)."""
    n = n_of(seconds)
    live = _swell(n, r, 4.0, 2.5)
    rush = band_noise(n, r, 400, 4500, -2) * (0.5 + 0.5 * np.clip(0.5 + wander(n, r, 0.05), 0, 1))
    out = (u(flame(r, seconds)) * 0.22 + u(rush) * 0.16) * live + u(crackles(r, seconds, 26, 0.15, 0.75)) * (0.55 + 0.45 * live)
    for _ in range(r.poisson(seconds * 0.3)):
        place(out, u(fire_pop(r)) * r.uniform(0.3, 0.8), int(r.uniform(0, max(0.1, seconds - 0.4)) * SR))
    at = r.uniform(3.0, 9.0)
    while at < seconds - 2.5:                                    # sesednutí polen
        k = n_of(2.2)
        settle = layer((u(nb(r, 0.4, 110, 700, 0.004, r.uniform(0.04, 0.07), -2)), 0, 0.5),
                       (u(wood(r, "knock")[0]), r.uniform(0.02, 0.08), 0.3),
                       (u(crackles(r, 1.2, 70, 0.3, 0.2)) * adsr(n_of(1.2), 0.01, 0.35, release=0.4), 0.03, 0.9),
                       (u(band_noise(k, r, 1500, 8000, -1) * bell_env(k, 0.25, 1.5, 0.5) * adsr(k, 0.01, 5.0, 1.0, 0.6)), 0.0, 0.18))
        place(out, settle * r.uniform(0.6, 1.0), int(at * SR))
        at += r.uniform(8.0, 20.0)
    return out


def loop_torch(r, seconds: float = 24.0) -> np.ndarray:
    """Pochodeň: plápolání plamene ve větru (víc šumění, méně praskání), poryvy ji rozfoukají."""
    n = n_of(seconds)
    live = _swell(n, r, 5.0, 1.5)
    rush = band_noise(n, r, 300, 3500, -2) * (0.4 + 0.6 * np.clip(0.5 + wander(n, r, 0.04), 0, 1))
    return (u(flame(r, seconds, 1.6)) * 0.4 + u(rush) * 0.35) * live + u(crackles(r, seconds, 8, 0.05, 0.7)) * 0.6


def loop_lantern(r, seconds: float = 24.0) -> np.ndarray:
    """Plamínek lucerny: tiché chvění plamene, sem tam zapraská knot."""
    n = n_of(seconds)
    flick = band_noise(n, r, 250, 2500, -3) * (0.5 + 0.5 * np.clip(0.5 + wander(n, r, 0.06), 0, 1)) * _swell(n, r, 3.0, 1.2)
    return u(flick) * 0.5 + u(band_noise(n, r, 2500, 8000, -1)) * 0.04 + u(crackles(r, seconds, 3, 0.0, 0.5)) * 0.4


def loop_stream(r, seconds: float = 24.0) -> np.ndarray:
    """Potok: hustý proud bublin a šum proudící vody; proud se pomalu přelévá (±2,5 dB) a občas zabublá hlouběji."""
    n = n_of(seconds)
    bub = bubbles(r, seconds, int(seconds * 240), 0.7, 5.0)[:n] * _swell(n, r, 2.5, 1.5)
    rush = band_noise(n, r, 250, 6000, -2) * _swell(n, r, 2.5, 2.2)
    gurgle = bubbles(r, seconds, int(seconds * 10), 4.0, 10.0, env=lambda a: 0.5 + 0.5 * math.sin(a * 0.9))[:n]
    return (u(bub) * 0.9 + u(rush) * 0.5 + u(gurgle) * 0.35) * _swell(n, r, 4.2, 3.8)


def loop_river(r, seconds: float = 24.0) -> np.ndarray:
    """Řeka: široký šum vody až do výšek (pěna), hluboké bubliny a pomalé vlnění; žádný podzvuk."""
    n = n_of(seconds)
    rush = band_noise(n, r, 90, 2500, -3) * _swell(n, r, 2.0, 3.0)
    foam = band_noise(n, r, 1500, 8000, -1.5) * _swell(n, r, 3.0, 1.2)
    bub = bubbles(r, seconds, int(seconds * 420), 1.5, 9.0)[:n]
    out = (u(rush) * 0.8 + u(foam) * 0.3 + u(bub) * 0.5) * _swell(n, r, 4.8, 4.5)
    at = r.uniform(0.5, 3.0)                                        # tu a tam vlnka plácne o kámen (80–250 ms, 0,7–2,3 kHz)
    while at < seconds - 0.4:
        k = n_of(r.uniform(0.08, 0.25))
        lap = band_noise(k, r, 700, 2300, -1.5) * np.sin(np.pi * np.arange(k) / k) ** 1.4 * np.clip(0.5 + 0.8 * wander(k, r, 0.012), 0.05, 2.0)
        place(out, u(lap) * r.uniform(0.9, 1.8), int(at * SR))
        at += r.uniform(1.2, 5.5)
    return out


def loop_bubbling(r, seconds: float = 24.0) -> np.ndarray:
    """Bublání bažiny nebo jedu: řídké velké bubliny, žblunknutí a mlaskavý šum."""
    n = n_of(seconds)
    bub = bubbles(r, seconds, int(seconds * 14), 4.0, 14.0)[:n]
    gurgle = band_noise(n, r, 120, 700, -4) * (0.5 + 0.5 * np.clip(0.5 + wander(n, r, 0.15), 0, 1))
    small = bubbles(r, seconds, int(seconds * 25), 1.0, 4.0)[:n]
    # plyn se hromadí a vyvěrá po dávkách: chvíle klidu střídají chvíle, kdy to pořádně zabublá
    boil = (1 + 0.4 * wander(n, r, 1.8)).clip(0.25, 2.2)
    return (u(bub) + u(gurgle) * 0.3 + u(small) * 0.5) * boil


def loop_shore(r, seconds: float = 24.0) -> np.ndarray:
    """Voda u břehu: vlnky nepravidelně přicházejí, zašumí, přelijí se po kamenech a s bubláním ustoupí."""
    n = n_of(seconds)
    out = u(band_noise(n, r, 200, 3000, -3)) * 0.12
    at = r.uniform(0.0, 2.0)
    while at < seconds:
        length = r.uniform(1.8, 3.2)
        k = n_of(length)
        wash = band_noise(k, r, 250, 3800, -2.5) * bell_env(k, length * r.uniform(0.3, 0.45), 1.6, length * 0.25)
        hiss = band_noise(k, r, 2200, 8000, -1) * bell_env(k, length * 0.5, 3.0, length * 0.15)
        back = bubbles(r, length, int(60 * length), 1.0, 6.0, env=lambda a: min(1.0, max(0.0, (a - length * 0.4) / (length * 0.3))))[:k]
        wave = (u(wash) * 0.9 + u(hiss) * 0.35 + u(back) * 0.4) * adsr(k, 0.02, 5.0, 1.0, length * 0.3)
        place(out, wave * r.uniform(0.5, 1.0), int(at * SR))
        if r.random() < 0.4:
            place(out, u(splash(r, 0.4, 20)) * r.uniform(0.15, 0.4), int((at + length * 0.45) * SR))
        at += r.uniform(2.6, 5.5)
    return out


def loop_rain(r, seconds: float = 24.0) -> np.ndarray:
    """Déšť: husté ťukání kapek, šum deště v dálce a tu a tam hlasitější kapka z okapu."""
    n = n_of(seconds)
    live = _swell(n, r, 2.5, 3.0)
    drops = bandpass(grain_field(n, r, 2600 * live, 0.0009, 1.6), 1500, 10000)
    bed = band_noise(n, r, 500, 7000, -1.5) * live
    out = u(drops) * 0.8 + u(bed) * 0.4
    for _ in range(r.poisson(seconds * 1.2)):
        place(out, u(plink(r, r.uniform(900, 2200), r.uniform(0.4, 0.9), r.uniform(0.012, 0.03))) * r.uniform(0.1, 0.35),
              int(r.uniform(0, max(0.1, seconds - 0.3)) * SR))
    return out


LOOPS = ("campfire", "torch", "lantern", "stream", "river", "bubbling", "shore", "rain")


# =================================================================================================
# Zvířata v kulisách
# =================================================================================================
BIRD_SPECIES = 16


def _species(k: int) -> dict:
    """Druh ptáka: vlastní výška, repertoár 2–4 slabik (tvar, délka, rozsah), barva a stavba fráze.
    Slabiky jsou krátké (15–80 ms) a rychle klouzají (desítky až stovky kHz za sekundu) jako u skutečných pěvců;
    trylek je řada opakovaných slabik, ne střídání dvou tónů."""
    p = rng(f"bird/{k}")
    shapes = ("up", "down", "arch", "dip", "chirp", "buzz")
    syll = [{"shape": shapes[p.integers(0, len(shapes))], "dur": p.uniform(0.015, 0.08), "span": p.uniform(0.35, 1.6),
             "rel": p.uniform(0.75, 1.3)} for _ in range(p.integers(2, 5))]
    return {"base": math.exp(p.uniform(math.log(2200), math.log(4600))), "syll": syll, "trill": p.uniform(80, 220),
            "h2": p.uniform(0.1, 0.32), "h3": p.uniform(0.02, 0.12), "phrase": (int(p.integers(3, 7)), int(p.integers(7, 16))),
            "gap": (p.uniform(0.012, 0.035), p.uniform(0.04, 0.13)), "repeat": p.random() < 0.65, "breath": p.uniform(0.04, 0.08)}


def bird_song(r, species: int) -> np.ndarray:
    """Jedna fráze ptačího zpěvu podle repertoáru druhu (každé zazpívání je trochu jiné): krátké klouzavé slabiky
    s druhou a třetí harmonickou a dechem, opakované v trylcích s mírně kolísajícím rozestupem a silou."""
    s = _species(species % BIRD_SPECIES)
    out = []
    base = s["base"] * r.uniform(0.96, 1.04)
    count = int(r.integers(s["phrase"][0], s["phrase"][1] + 1))
    pick = int(r.integers(0, len(s["syll"])))
    swell = r.uniform(0.6, 1.6)
    for i in range(count):
        if not s["repeat"] or r.random() < 0.2:
            pick = int(r.integers(0, len(s["syll"])))
        sy = s["syll"][pick]
        dur = sy["dur"] * r.uniform(0.85, 1.15)
        k = n_of(dur)
        x = np.arange(k) / k
        f0 = base * sy["rel"] * r.uniform(0.98, 1.02)
        shape, span = sy["shape"], min(sy["span"], r.uniform(8000.0, 10500.0) / f0 - 1)     # zpěv nevyjede nad 8–10 kHz
        if shape == "up":
            f = f0 * (1 + span * x)
        elif shape == "down":
            f = f0 * (1 + span * (1 - x))
        elif shape == "arch":
            f = f0 * (1 + span * np.sin(np.pi * x))
        elif shape == "dip":
            f = f0 * (1 + span * (1 - np.sin(np.pi * x)))
        elif shape == "chirp":                       # prudký sjezd, který se na konci zhoupne zpět
            f = f0 * (1 + span * (1 - x) ** 2 + 0.2 * span * x ** 3)
        else:                                        # buzz: drsná slabika – rychlé chvění výšky
            f = f0 * (1 + 0.5 * span * (1 - x) + 0.12 * span * np.sin(2 * np.pi * s["trill"] * x * dur))
        ph = 2 * math.pi * np.cumsum(np.minimum(f, 11000.0)) / SR
        env = np.sin(np.pi * x) ** r.uniform(0.5, 1.5)
        note = (np.sin(ph) + s["h2"] * np.sin(2 * ph) + s["h3"] * np.sin(3 * ph)) * env
        note = note + band_noise(k, r, f0 * 0.7, min(f0 * 3, 14000.0), 0) * env * s["breath"]
        out.append(note * r.uniform(0.6, 1.0) * (0.5 + 0.5 * math.sin(math.pi * (i + 0.5) / count) ** swell))
        out.append(np.zeros(n_of(r.uniform(*s["gap"]))))
    return np.concatenate(out)


def cricket(r, seconds: float, carrier: float, rate: float) -> np.ndarray:
    """Cvrček: cvrknutí ze tří až pěti rychlých tahů křídla. Každý tah je krátké zadrnčení (nosná se dvěma
    harmonickými a šumem, která během tahu lehce klesne), rozestupy a výška se chvějí, občas se odmlčí."""
    n = n_of(seconds)
    out = np.zeros(n)
    at = r.uniform(0, 1 / rate)
    while at < seconds:
        if r.random() < 0.04:                               # odmlka
            at += r.uniform(1.0, 4.0)
            continue
        f = carrier * r.uniform(0.985, 1.015)
        for k in range(int(r.integers(3, 6))):
            m = n_of(r.uniform(0.011, 0.017))
            x = np.arange(m) / m
            ph = 2 * math.pi * np.cumsum(f * (1.07 - 0.17 * x) * (1 + 0.004 * r.standard_normal(m))) / SR
            pulse = (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.25 * r.standard_normal(m)) * np.sin(np.pi * x) ** 1.5
            place(out, pulse * r.uniform(0.6, 1.0), int((at + k * 0.032 * r.uniform(0.92, 1.08)) * SR))
        at += 1 / rate * r.uniform(0.85, 1.15)
    return out


def owl(r) -> np.ndarray:
    """Sova: dvě až tři houknutí – skoro čistý tón 400–700 Hz s měkkým nasazením, bez hlasových formantů."""
    parts = []
    f = r.uniform(420, 660)
    for dur in [r.uniform(0.2, 0.3)] + [r.uniform(0.45, 0.7)] * int(r.integers(1, 3)):
        k = n_of(dur)
        x = np.arange(k) / k
        ph = 2 * math.pi * np.cumsum(f * (1 + 0.035 * np.sin(np.pi * x) - 0.02 * x)) / SR
        env = np.minimum(1, x / 0.12) * np.minimum(1, (1 - x) / 0.35) ** 1.5
        parts += [(np.sin(ph) + 0.05 * np.sin(2 * ph)) * env + band_noise(k, r, 300, 1500, -3) * env * 0.02,
                  np.zeros(n_of(r.uniform(0.25, 0.45)))]
    return np.concatenate(parts)


def frog(r) -> np.ndarray:
    """Žába: dvě až čtyři zakvákání – hrubé pulzy 55–110 Hz přes nafouklý hrdelní vak (rezonance 0,5–2 kHz)."""
    rate = r.uniform(55, 110)
    centre = r.uniform(600, 1500)
    f = np.exp(r.uniform(math.log(centre * 0.7), math.log(centre * 1.7), 7))
    modes = np.stack([f, r.uniform(0.003, 0.008, 7), r.uniform(0.4, 1.0, 7)], axis=1)
    out, at = [], 0.0
    for _ in range(r.integers(2, 5)):
        dur = r.uniform(0.12, 0.32)
        k = n_of(dur)
        speed = rate * (1 + 0.15 * np.linspace(0, 1, k)) * (1 + 0.06 * wander(k, r, 0.01))
        pulses_ = np.diff(np.diff(np.floor(np.cumsum(speed) / SR), prepend=0.0) * (0.6 + 0.4 * r.random(k)), prepend=0.0)
        croak = modal(pulses_, modes, 0.03)[:k] * np.sin(np.pi * np.arange(k) / k) ** 0.6
        out += [u(croak), np.zeros(n_of(r.uniform(0.08, 0.25)))]
    return np.concatenate(out)


def bark(r) -> np.ndarray:
    """Vzdálený pes: dvě až čtyři krátká štěknutí (hrubý hlas, žádná slova)."""
    out = []
    base = r.uniform(240, 420)
    for _ in range(r.integers(2, 5)):
        k = n_of(r.uniform(0.09, 0.16))
        x = np.arange(k) / k
        env = np.sin(np.pi * x) ** 0.5 * np.minimum(1, x / 0.08)
        src, opening = creatures.pulses(r, base * (1.25 - 0.4 * x), np.full(k, 0.08), 0.3, np.full(k, 0.3), 0.7)
        w = creatures.tract((src * 0.12 + colored(k, r, -1) * 0.04) * env, r, [750.0, 1500.0, 2600.0], [260.0, 380.0, 600.0], env, 0.1)
        out += [u(np.tanh(u(w) * 2)), np.zeros(n_of(r.uniform(0.12, 0.35)))]
    return np.concatenate(out)


def woodpecker(r) -> np.ndarray:
    """Datel: krátká dávka rychlých ťuknutí do kmene."""
    rate, count = r.uniform(16, 24), int(r.integers(7, 15))
    out = np.zeros(n_of(count / rate + 0.3))
    knock = u(wood(r, "knock")[0])
    for k in range(count):
        place(out, knock * (0.5 + 0.5 * math.sin(math.pi * (k + 0.5) / count)) * r.uniform(0.8, 1.0), int(k / rate * r.uniform(0.98, 1.02) * SR))
    return out


def hammer(r) -> np.ndarray:
    """Vzdálená kovárna: pár úderů kladiva na kovadlinu (dva tři rázy, odskok)."""
    out = np.zeros(n_of(4.0))
    at = 0.0
    for _ in range(r.integers(3, 7)):
        hit_ = layer((u(clink(r, 900, 6000, 22, (0.03, 0.2))), 0, 1.0), (u(nb(r, 0.1, 200, 1500, 0.001, 0.015, -2)), 0, 0.6))
        place(out, hit_ * r.uniform(0.7, 1.0), int(at * SR))
        if r.random() < 0.6:
            place(out, hit_ * 0.3, int((at + r.uniform(0.11, 0.16)) * SR))
        at += r.uniform(0.55, 0.8)
        if at > 3.4:
            break
    return out


def murmur(r, n: int) -> np.ndarray:
    """Vzdálený ruch lidí bez řeči: šum v pásmu hlasu s nepravidelným slabičným rytmem (žádná slova, žádný hlas)."""
    syll = np.clip(0.4 + 0.8 * wander(n, r, 0.09), 0.0, 1.6) * np.clip(0.6 + 0.6 * wander(n, r, 1.5), 0.1, 1.4)
    return lowpass(band_noise(n, r, 250, 1800, -4) * syll, 1500, 2)


def far(x: np.ndarray, r, cutoff: float = 2500.0, tail: float = 0.3) -> np.ndarray:
    """Zvuk z dálky: bez výšek a rozmazaný odrazy prostoru."""
    k = n_of(tail)
    ir = r.standard_normal(k) * np.exp(-np.arange(k) / (tail * SR / 5)) * 0.12
    ir[0] = 1.0
    return lowpass(convolve(x, ir), cutoff, 1)


# =================================================================================================
# Stereo kulisy
# =================================================================================================
def _pan(sig: np.ndarray, p: float) -> np.ndarray:
    a = (p + 1) * math.pi / 4
    return np.stack([sig * math.cos(a), sig * math.sin(a)], axis=1)


def _scatter(r, seconds: float, maker, per_second: float, level=(0.3, 1.0), width: float = 0.9) -> np.ndarray:
    """Rozmístí jednotlivé zvuky (ptáky, kapky) náhodně v čase i v prostoru sterea. Nic nepřetéká přes konec."""
    n = n_of(seconds)
    out = np.zeros((n, 2))
    for _ in range(r.poisson(per_second * seconds)):
        s = maker()
        if len(s) >= n:
            continue
        start = int(r.uniform(0, n - len(s)))
        out[start:start + len(s)] += _pan(s * r.uniform(*level), r.uniform(-width, width))
    return out


def _diffuse(r, n: int, make) -> np.ndarray:
    """Dva nezávislé kanály téže textury se společným středem: široký prostor, který se v mono neztratí
    (korelace kanálů ≈ 0,7; žádné zpoždění mezi kanály, takže ani hřebenový filtr)."""
    a, b = make(r), make(r)
    return np.stack([a * 0.7 + b * 0.3, a * 0.3 + b * 0.7], axis=1)[:n]


def _air(n: int, r, lo: float = 200.0, hi: float = 6000.0, slope: float = -3.0) -> np.ndarray:
    """Vzduch prostoru: růžový šum ve středech a výškách, který pomalu dýchá."""
    return band_noise(n, r, lo, hi, slope) * _swell(n, r, 2.0, 3.0)


def _leaves(r, n: int, strength: float = 1.0) -> np.ndarray:
    """Listí ve větru: šum, který v poryvech sílí a jasní, s drobným zrněním jednotlivých listů."""
    gust = np.clip(0.5 + 0.5 * wander(n, r, 1.2) * strength, 0.08, 1.7)
    grain = bandpass(grain_field(n, r, 500 * gust ** 2, 0.002, 1.5), 2000, 10000)
    return band_noise(n, r, 700, 8000, -1.5) * gust + grain * 0.35


def _wind(r, n: int, strength: float = 1.0) -> np.ndarray:
    """Vítr: tělo 80–600 Hz a syčivá vrstva 1–6 kHz, která sílí a jasní s poryvy (v poryvu je vítr slyšet hlavně
    jako sykot), a hvízdnutí ve škvíře."""
    gust = np.clip(0.6 + 0.45 * wander(n, r, 1.5) * strength, 0.25, 1.6)        # poryvy, ale vítr nikdy neutichne docela
    body = band_noise(n, r, 80, 600, -4) * gust
    t = np.arange(n) / SR
    hiss = stft_filter(colored(n, r, -1.5), lambda tt, f: (1 / (1 + (f / (2200 + 3800 * float(np.interp(tt, t, gust)) / 1.6)) ** 4))
                       * (1 / (1 + (900 / np.maximum(f, 1)) ** 4))) * gust ** 1.5 * np.clip(0.75 + 0.35 * wander(n, r, 0.25), 0.3, 1.4)
    fw, wob = r.uniform(600, 900), r.uniform(0.25, 0.5)
    whistle = stft_filter(colored(n, r, 0), lambda tt, f: (90 * f) / np.sqrt(
        ((fw + 250 * math.sin(tt * wob + 1.3)) ** 2 - f ** 2) ** 2 + (90 * f) ** 2 + 1e-9)) * gust ** 2
    return u(body) * 0.65 + u(hiss) * 1.3 + u(whistle) * 0.1 * strength


def _birds(r, seconds: float, species: int, rate: float, level: float = 0.4) -> np.ndarray:
    """Několik ptáků, každý svého druhu, na svém místě a ve své vzdálenosti. Zpívají v nepravidelných chvílích,
    chvíli jeden mlčí a pak zazpívá dvakrát po sobě; vzdálenější jsou tišší, temnější a rozmazaní lesem."""
    n = n_of(seconds)
    out = np.zeros((n, 2))
    for _ in range(species):
        kind, pan, dist = int(r.integers(0, BIRD_SPECIES)), r.uniform(-0.95, 0.95), r.uniform(0.2, 1.0)
        at = r.uniform(0, 3.0 / max(rate, 1e-3))
        while at < seconds:
            song = bird_song(r, kind) * level * dist
            song = contour(song, [(5000, 0.0), (8000, -2.5), (11000, -4.0)])      # jas ptáků nesmí bodat nad celou kulisou
            if dist < 0.6:
                song = far(song, r, 3500 + 7000 * dist, 0.25)
            start = int(at * SR)
            if start + len(song) < n:
                out[start:start + len(song)] += _pan(song, pan)
            at += len(song) / SR + (r.uniform(0.5, 1.6) if r.random() < 0.3 else r.exponential(species / max(rate, 1e-3)) + 0.4)
    return out


def _crickets(r, seconds: float, count: int, level=(0.06, 0.2), carrier=(4000, 5200)) -> np.ndarray:
    """Sbor cvrčků: každý jedinec má o pár procent jinou výšku i tempo a sedí jinde; hlasy pomalu sílí a slábnou."""
    out = np.zeros((n_of(seconds), 2))
    centre = r.uniform(*carrier)
    for _ in range(count):
        # jedinci (a druhy) se liší výškou o desítky procent: sbor je pás cvrkání, ne jeden společný tón
        c = cricket(r, seconds, centre * math.exp(r.uniform(-0.2, 0.2)), r.uniform(1.0, 3.4)) * r.uniform(*level)
        c = c * _swell(len(c), r, 5.0, 4.0)
        # jedinec přelézá a vítr jeho hlas nosí: místo ve stereu se pomalu hýbe, sbor není nehybná stěna v 4,5–5 kHz
        a = (np.clip(r.uniform(-0.9, 0.9) + 0.35 * wander(len(c), r, r.uniform(3.0, 6.0)), -1, 1) + 1) * math.pi / 4
        out += np.stack([c * np.cos(a), c * np.sin(a)], axis=1)
    return out


def hopper(r, seconds: float, rate: float) -> np.ndarray:
    """Kobylka: suché šumové cvrkání 8–15 kHz v dávkách (sled rychlých škrtnutí), žádný tón."""
    n = n_of(seconds)
    out = np.zeros(n)
    lo = r.uniform(7000, 9500)
    at = r.uniform(0, 2.0)
    while at < seconds:
        length = r.uniform(0.25, 1.1)
        k = min(n - int(at * SR), n_of(length))
        if k > 100:
            strokes = 0.25 + 0.75 * creatures.rattle(r, k, r.uniform(45, 90), 0.15, 0.4)
            burst = band_noise(k, r, lo, 15000, 0.0) * strokes * np.sin(np.pi * np.arange(k) / k) ** 0.5
            out[int(at * SR):int(at * SR) + k] += burst * r.uniform(0.5, 1.0)
        at += length + r.uniform(0.3, 2.5) / rate
    return out


def _hoppers(r, seconds: float, count: int, level=(0.03, 0.08)) -> np.ndarray:
    out = np.zeros((n_of(seconds), 2))
    for _ in range(count):
        out += _pan(hopper(r, seconds, r.uniform(0.6, 1.5)) * r.uniform(*level), r.uniform(-1, 1))
    return out


def _events(r, seconds: float, makers, per_10s: float, level=(0.5, 1.0), width: float = 0.9) -> np.ndarray:
    """Vzácné vzdálené události prostoru (kapka, vrznutí, kamínek, ozvěna): per_10s jich přijde za deset sekund,
    každá jinde ve stereu, v nepravidelných rozestupech (ne dvě těsně po sobě). makers = dvojice (síla, výrobce);
    síla je úroveň nejhlasitějších 30 ms události (podklad kulisy má kolem 0,15), takže dlouhý povzdech průvanu
    a krátké puknutí kamene se dají vyvážit stejným měřítkem."""
    n = n_of(seconds)
    out = np.zeros((n, 2))
    at = r.uniform(0.5, 10.0 / per_10s)
    while at < seconds - 0.2:
        gain, make = makers[int(r.integers(0, len(makers)))]
        s = make()
        start = int(at * SR)
        s = s[:max(0, n - start)]
        if len(s) > 2000:
            s = fades(s, 0.0, min(0.05, len(s) / SR / 3)) / max(1e-9, float(envelope(s, 0.03).max()))
            out[start:start + len(s)] += _pan(s * gain * r.uniform(*level), r.uniform(-width, width))
        at += r.uniform(0.35, 1.75) * 10.0 / per_10s
    return out


def _breathe(n: int, r, db: float = 3.0) -> np.ndarray:
    """Pomalé dýchání prostoru: úroveň kulisy se v periodách 5–20 s zvedá a klesá o ± db (průvan, vzdálený ruch)."""
    slow = wander(n, r, r.uniform(5.0, 9.0), 1.0) + 0.6 * wander(n, r, r.uniform(12.0, 20.0), 1.0)
    return 10 ** (np.clip(slow * db * 0.55, -db * 1.3, db * 1.3) / 20)[:, None]


def _echo(r, x: np.ndarray, taps: int = 3, first: float = 0.11, gain: float = 0.4) -> np.ndarray:
    """Zvuk s ozvěnou velkého prostoru: několik slábnoucích, čím dál temnějších odrazů."""
    out = np.zeros(len(x) + n_of(first * (taps + 1) * 1.4))
    place(out, x, 0)
    at, g, piece = 0.0, 1.0, x
    for _ in range(taps):
        at += first * r.uniform(0.8, 1.4)
        g *= gain
        piece = lowpass(piece, 3000, 1)
        place(out, piece * g, n_of(at))
    return out


def _trickle(r, seconds: float, lo: float = 800.0, hi: float = 6000.0) -> np.ndarray:
    """Sypající se písek a drť ze zdi: zrnění, které se rozběhne a dozní."""
    k = n_of(seconds)
    return u(bandpass(grain_field(k, r, 320 * bell_env(k, seconds * r.uniform(0.15, 0.35), 1.2, seconds * 0.22), 0.002), lo, hi))


def _pebble(r) -> np.ndarray:
    """Kamínek, který odskáče po kameni."""
    return u(chips(r, r.uniform(0.35, 0.8), int(r.integers(3, 8)), 900, 5500))


def _flutter(r, soft: float = 1.0) -> np.ndarray:
    """Zatřepetání křídel (pták vzlétne z větve, netopýr): řada měkkých mávnutí, která zrychlí a vzdálí se."""
    count = int(r.integers(5, 12))
    rate = r.uniform(9, 15)
    out = np.zeros(n_of(count / rate + 0.25))
    for k in range(count):
        m = n_of(r.uniform(0.03, 0.055))
        flap = band_noise(m, r, 500 * soft, 5500 * soft, -2) * np.sin(np.pi * np.arange(m) / m) ** 1.5
        place(out, flap * (1.0 - 0.6 * k / count) * r.uniform(0.7, 1.0), int(k / rate * (1 - 0.15 * k / count) * SR))
    return u(out)


def _rustle(r) -> np.ndarray:
    """Zašustění v listí nebo trávě (zvíře, pád šišky, poryv v jednom keři)."""
    seconds = r.uniform(0.25, 1.0)
    k = n_of(seconds)
    env = bell_env(k, seconds * r.uniform(0.1, 0.4), 1.3, seconds * 0.25) * np.clip(0.5 + 0.8 * wander(k, r, 0.04), 0.05, 1.6)
    return u(bandpass(grain_field(k, r, 900 * env, 0.0015, 1.4), 1400, 9500) + band_noise(k, r, 900, 7000, -1.5) * env * 0.25)


def _critter(r) -> np.ndarray:
    """Něco malého se pohne v podrostu (120–400 ms): dvě tři zašustění listí za sebou, ne souvislý šelest."""
    parts, at = [], 0.0
    for _ in range(int(r.integers(2, 4))):
        k = n_of(r.uniform(0.05, 0.13))
        parts.append((u(band_noise(k, r, 900, 5200, -2.0) * np.sin(np.pi * np.arange(k) / k) ** 1.2 * np.clip(0.3 + 1.1 * wander(k, r, 0.005), 0.0, 2.2)), at, r.uniform(0.5, 1.0)))
        at += r.uniform(0.07, 0.15)
    return layer(*parts)


def _sigh(r, lo: float = 350.0, hi: float = 1800.0) -> np.ndarray:
    """Povzdech průvanu ve škvíře: šum, který se během vteřiny dvou zvedne a klesne (a trochu při tom zjasní)."""
    seconds = r.uniform(1.4, 3.2)
    k = n_of(seconds)
    env = np.sin(np.pi * np.arange(k) / k) ** r.uniform(1.5, 3.0)
    t = np.arange(k) / SR
    fc = lo * 1.5 + (hi - lo * 1.5) * env
    x = stft_filter(colored(k, r, -2), lambda tt, f: (1 / (1 + (f / float(np.interp(tt, t, fc))) ** 4)) * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)))
    return u(x * env)


def caw(r) -> np.ndarray:
    """Vzdálená vrána: dvě až čtyři chraplavá zakrákání (hrubý hlas se šumem, žádný tón)."""
    out = []
    base = r.uniform(380, 520)
    for _ in range(int(r.integers(2, 5))):
        k = n_of(r.uniform(0.16, 0.3))
        x = np.arange(k) / k
        env = np.sin(np.pi * x) ** 0.6
        src, _open = creatures.pulses(r, base * (1.1 - 0.25 * x), np.full(k, 0.15), 0.6, np.full(k, 0.6), 0.6)
        w = creatures.tract((src * 0.1 + colored(k, r, -1) * 0.08) * env, r, [1100.0, 1900.0, 3100.0], [300.0, 420.0, 650.0], env, 0.1)
        out += [u(np.tanh(u(w) * 2.5)), np.zeros(n_of(r.uniform(0.12, 0.3)))]
    return np.concatenate(out)


AMBIENCES = ("room_arena", "room_hall", "room_cave", "forest_day", "forest_night", "meadow_day", "meadow_night",
             "wind", "river", "swamp_night", "memory", "village_day", "village_night", "ruins", "temple",
             "underground", "abyss")


def amb(r, name: str, seconds: float = 24.0) -> np.ndarray:
    """Stereo kulisa v libovolné délce. Úroveň se normuje až v knihovně. Pod 60 Hz se ořízne – kulisa má být
    vzduch a děje, ne dunění."""
    return highpass(_amb(r, name, seconds), 60, 3)


def _amb(r, name: str, seconds: float) -> np.ndarray:
    n = n_of(seconds)

    def ev(makers, per_10s, level=(0.5, 1.0), width=0.9):
        return _events(r, seconds, makers, per_10s, level, width)

    if name == "room_arena":         # kamenná aréna: vzduch velkého prostoru, průvan ve škvírách, vzdálené ozvy kamene
        bed = _diffuse(r, n, lambda rr: u(band_noise(n, rr, 80, 380, -4)) * 0.4 + u(_air(n, rr)) * 0.5 +
                       u(band_noise(n, rr, 350, 1600, -3) * np.clip(0.3 + 0.7 * wander(n, rr, 1.1), 0.0, 1.5) ** 2) * 0.3)
        return bed * _breathe(n, r, 3.0) + ev([
            (0.6, lambda: _echo(r, far(stone(r, "crack")[0], r, 3500, 0.5), 3, 0.14)),
            (0.55, lambda: _echo(r, far(_pebble(r), r, 5000, 0.4), 2, 0.12)),
            (0.6, lambda: _echo(r, lowpass(u(thud(r, 1.0, r.uniform(0.05, 0.09))), 500, 2), 3, 0.17, 0.45)),
            (0.3, lambda: far(_trickle(r, r.uniform(0.5, 1.2)), r, 5000, 0.3)),
            (0.25, lambda: _sigh(r)),
            (0.45, lambda: _echo(r, u(plink(r, r.uniform(1200, 2000), r.uniform(0.4, 0.9), r.uniform(0.012, 0.025))), 3, 0.12))], 2.6)
    if name == "room_hall":          # síň: tichý vzduch s výškami, dřevo pracuje, průvan, korouhev, vzdálené dveře
        bed = _diffuse(r, n, lambda rr: u(band_noise(n, rr, 90, 500, -4)) * 0.3 + u(_air(n, rr, 250, 7000)) * 0.55)
        return bed * _breathe(n, r, 2.6) + ev([
            (0.32, lambda: far(creak(r, r.uniform(0.3, 0.7), r.uniform(0.6, 0.9), "floor"), r, 3500, 0.5)),
            (0.6, lambda: far(u(wood(r, "knock")[0]), r, 3500, 0.6)),
            (0.6, lambda: _echo(r, lowpass(u(thud(r, 0.8, r.uniform(0.04, 0.07))), 700, 2), 2, 0.1, 0.4)),
            (0.22, lambda: far(u(cloth(r, r.uniform(0.5, 0.9), True)), r, 5000, 0.3)),
            (0.25, lambda: _sigh(r, 450, 2400)),
            (0.3, lambda: far(_trickle(r, r.uniform(0.15, 0.4), 2000, 7000), r, 6000, 0.2)),
            (0.6, lambda: far(u(wood(r, "knock")[0]), r, 5000, 0.3))], 2.4)
    if name == "room_cave":          # jeskyně: chladný vzduch, kapky s ozvěnou, vzdálené crčení, kamínky, netopýr
        bed = _diffuse(r, n, lambda rr: u(band_noise(n, rr, 70, 320, -4)) * 0.45 + u(_air(n, rr, 300, 5000)) * 0.4)

        def drip():
            d = u(plink(r, r.uniform(1300, 2200), r.uniform(0.4, 0.9), r.uniform(0.012, 0.025)))
            return _echo(r, d, 3, 0.11, 0.4) * 0.45

        def plunk():
            return _echo(r, u(plink(r, r.uniform(450, 800), r.uniform(0.6, 1.0), r.uniform(0.03, 0.05))), 3, 0.13, 0.4)
        trickle = _diffuse(r, n, lambda rr: u(bubbles(rr, seconds, int(seconds * 12), 1.0, 4.0)[:n]) * 0.12 * _swell(n, rr, 4, 4))
        return bed * _breathe(n, r, 2.2) + _scatter(r, seconds, drip, 0.5, width=0.8) + trickle + ev([
            (0.5, plunk),
            (0.55, lambda: _echo(r, far(_pebble(r), r, 5000, 0.5), 3, 0.13)),
            (0.25, lambda: far(stone(r, "slide")[0], r, 1400, 0.6)),
            (0.3, lambda: far(_flutter(r), r, 6000, 0.3)),
            (0.25, lambda: _sigh(r, 250, 1400)),
            (0.6, lambda: _echo(r, far(stone(r, "crack")[0], r, 3000, 0.5), 3, 0.15))], 2.0)
    if name == "forest_day":         # les ve dne: listí v poryvech, ptáci několika druhů, datel, vrána, křídla, šustění
        bed = _diffuse(r, n, lambda rr: u(_leaves(rr, n)) * 0.6 + u(band_noise(n, rr, 100, 450, -4)) * 0.25)
        return bed * _breathe(n, r, 2.0) + _birds(r, seconds, int(r.integers(6, 10)), 1.2, 0.38) + ev([
            (0.35, lambda: _rustle(r)),
            (0.35, lambda: _rustle(r)),
            (0.45, lambda: far(woodpecker(r), r, 4500, 0.3)),
            (0.5, lambda: far(u(wood(r, "break")[0][:n_of(0.3)]), r, 4500, 0.2)),
            (0.22, lambda: far(caw(r), r, 3200, 0.5)),
            (0.3, lambda: _flutter(r))], 3.0)
    if name == "forest_night":       # les v noci: tiché listí, cvrčci, sova, šustění, občas něco praskne
        bed = _diffuse(r, n, lambda rr: u(_leaves(rr, n, 0.6)) * 0.4 + u(band_noise(n, rr, 100, 400, -4)) * 0.12)
        return bed * _breathe(n, r, 2.0) + _crickets(r, seconds, 8, (0.06, 0.2), (4100, 5000)) + ev([
            (0.12, lambda: far(owl(r), r, 3000, 0.5)),
            (0.35, lambda: _rustle(r)),
            (0.5, lambda: far(u(wood(r, "break")[0][:n_of(0.25)]), r, 3500, 0.3)),
            (0.3, lambda: far(_flutter(r, 0.8), r, 5000, 0.3)),
            (0.55, lambda: far(_critter(r), r, 6000, 0.2)),
            (0.7, lambda: far(_critter(r), r, 4500, 0.3)),
            (0.35, lambda: _rustle(r))], 2.8)
    if name == "meadow_day":         # louka ve dne: vítr v trávě, ptáci z dálky, kobylky, čmelák
        bed = _diffuse(r, n, lambda rr: u(_wind(rr, n, 0.6)) * 0.5 + u(_leaves(rr, n, 0.5)) * 0.4)
        return bed * _breathe(n, r, 2.8) + _birds(r, seconds, int(r.integers(3, 6)), 0.6, 0.3) + _hoppers(r, seconds, 5) + ev([
            (0.3, lambda: _rustle(r)), (0.25, lambda: _flutter(r)), (0.22, lambda: far(caw(r), r, 2800, 0.5))], 1.2)
    if name == "meadow_night":       # louka v noci: sbor cvrčků, tichý vítr, šustnutí v trávě
        bed = _diffuse(r, n, lambda rr: u(_wind(rr, n, 0.3)) * 0.4 + u(_leaves(rr, n, 0.3)) * 0.2)
        return bed * _breathe(n, r, 3.0) + _crickets(r, seconds, 14, (0.04, 0.2), (4000, 5200)) * _breathe(n, r, 2.5) + \
            _hoppers(r, seconds, 2, (0.02, 0.05)) + \
            ev([(0.3, lambda: _rustle(r)), (0.12, lambda: far(owl(r), r, 2500, 0.5)), (0.25, lambda: _flutter(r, 0.8))], 1.5)
    if name == "wind":
        return _diffuse(r, n, lambda rr: _wind(rr, n, 1.2))
    if name == "river":
        return _diffuse(r, n, lambda rr: loop_river(rr, seconds)[:n])
    if name == "swamp_night":        # bažina v noci: bublání, žáby na několika místech, cvrčci, žblunknutí
        bed = _diffuse(r, n, lambda rr: u(band_noise(n, rr, 100, 500, -4)) * 0.3 + u(_air(n, rr, 400, 5000)) * 0.25)
        bub = _scatter(r, seconds, lambda: u(bubble(r.uniform(5, 12), 0.1, r)) * 0.22, 1.5)
        frogs = np.zeros((n, 2))
        for _ in range(int(r.integers(3, 6))):
            pan, lvl_ = r.uniform(-0.9, 0.9), r.uniform(0.12, 0.3)
            at = r.uniform(0, 6.0)
            while at < seconds - 2.0:
                f = far(frog(r), r, 3500, 0.2) * lvl_
                frogs[int(at * SR):int(at * SR) + len(f)] += _pan(f, pan)[:n - int(at * SR)]
                at += r.uniform(2.5, 9.0)
        plops = _scatter(r, seconds, lambda: far(u(splash(r, 0.4, 15)), r, 4000, 0.2) * 0.12, 0.05)
        return bed * _breathe(n, r, 3.8) + bub + frogs + plops + _crickets(r, seconds, 7, (0.03, 0.09), (3800, 4600))
    if name == "memory":             # vzpomínka / vize: nehmotný vzduch a třpytivý prach, žádný tón ani akord
        def veil(rr):
            shimmer = band_noise(n, rr, 1500, 9000, -1.5) * np.clip(0.55 + 0.5 * wander(n, rr, 1.4), 0.05, 1.5)
            warm = band_noise(n, rr, 220, 1100, -3) * np.clip(0.6 + 0.4 * wander(n, rr, 2.2), 0.1, 1.4)
            dust = bandpass(grain_field(n, rr, 260 * np.clip(0.6 + 0.6 * wander(n, rr, 1.0), 0.05, 1.8), 0.004, 1.5), 3500, 12000)
            return u(shimmer) * 0.5 + u(warm) * 0.45 + u(dust) * 0.35
        return _diffuse(r, n, veil)
    if name == "village_day":        # vesnice ve dne: vzduch, ptáci, vzdálená kovárna, pes, vrznutí vozu, ruch bez řeči
        bed = _diffuse(r, n, lambda rr: u(_air(n, rr, 200, 6000)) * 0.4 + u(_leaves(rr, n, 0.4)) * 0.3 + u(murmur(rr, n)) * 0.22)
        return bed * _breathe(n, r, 2.0) + _birds(r, seconds, int(r.integers(3, 6)), 0.6, 0.26) + ev([
            (0.4, lambda: far(hammer(r), r, 3000, 0.4)),
            (0.28, lambda: far(bark(r), r, 2500, 0.4)),
            (0.32, lambda: far(creak(r, r.uniform(0.4, 0.9), 0.8), r, 2500, 0.3)),
            (0.6, lambda: far(u(wood(r, "knock")[0]), r, 2500, 0.4)),
            (0.22, lambda: far(caw(r), r, 3000, 0.5)),
            (0.3, lambda: _flutter(r))], 2.0)
    if name == "village_night":      # vesnice v noci: cvrčci, tichý vítr, vzdálený pes, okenice, vrznutí, sova
        bed = _diffuse(r, n, lambda rr: u(_wind(rr, n, 0.4)) * 0.35 + u(_air(n, rr, 300, 5000)) * 0.25)
        return bed * _breathe(n, r, 2.5) + _crickets(r, seconds, 7, (0.03, 0.12)) + ev([
            (0.28, lambda: far(bark(r), r, 2000, 0.5)),
            (0.32, lambda: far(creak(r, r.uniform(0.4, 0.8), 0.8), r, 2200, 0.3)),
            (0.12, lambda: far(owl(r), r, 2500, 0.5)),
            (0.6, lambda: far(u(wood(r, "knock")[0]), r, 2000, 0.5)),
            (0.6, lambda: _echo(r, lowpass(u(thud(r, 0.8, 0.05)), 600, 2), 1, 0.12, 0.3)),
            (0.35, lambda: _rustle(r))], 1.8)
    if name == "ruins":              # ruiny: vítr ve škvírách zdiva, suchá tráva, drolící se kamínky
        bed = _diffuse(r, n, lambda rr: u(_wind(rr, n, 1.0)) * 0.6 + u(_leaves(rr, n, 0.5)) * 0.25 + u(_air(n, rr, 300, 6000)) * 0.2)
        return bed + ev([(0.3, lambda: _trickle(r, r.uniform(0.5, 1.1))),
                         (0.6, lambda: far(stone(r, "crack")[0], r, 4000, 0.3)),
                         (0.55, lambda: far(_pebble(r), r, 5000, 0.3)),
                         (0.35, lambda: _rustle(r)),
                         (0.22, lambda: far(caw(r), r, 2500, 0.6))], 1.6)
    if name == "temple":             # chrám: tichý vysoký vzduch, kapka, povzdech průvanu, vzdálené dřevo a látka
        bed = _diffuse(r, n, lambda rr: u(_air(n, rr, 400, 9000, -2.5)) * 0.5 + u(band_noise(n, rr, 100, 400, -4)) * 0.2 +
                       u(band_noise(n, rr, 500, 2500, -3) * np.clip(0.3 + 0.7 * wander(n, rr, 2.0), 0.0, 1.5) ** 2) * 0.2)
        return bed * _breathe(n, r, 2.0) + ev([
            (0.45, lambda: _echo(r, u(plink(r, r.uniform(1300, 2000), 0.6, 0.02)), 4, 0.16, 0.5)),
            (0.6, lambda: _echo(r, far(u(wood(r, "knock")[0]), r, 2500, 0.8), 3, 0.18, 0.45)),
            (0.25, lambda: _sigh(r, 500, 3000)),
            (0.22, lambda: far(u(cloth(r, r.uniform(0.5, 0.9), True)), r, 5000, 0.5)),
            (0.32, lambda: _echo(r, far(creak(r, r.uniform(0.4, 0.8), 0.7), r, 2500, 0.6), 2, 0.2, 0.4)),
            (0.55, lambda: _echo(r, far(_pebble(r), r, 5000, 0.6), 3, 0.16))], 1.8)
    if name == "underground":        # podzemí: těžký vzduch, kapky, vzdálené sesuvy, řetěz, kamínky
        bed = _diffuse(r, n, lambda rr: u(band_noise(n, rr, 70, 300, -4)) * 0.5 + u(_air(n, rr, 250, 4000)) * 0.35)
        return bed * _breathe(n, r, 3.0) + \
            _scatter(r, seconds, lambda: far(u(plink(r, r.uniform(1100, 1900), 0.6, 0.02)), r, 4000, 0.6) * 0.3, 0.25) + ev([
                (0.25, lambda: far(stone(r, "slide")[0], r, 1200, 0.6)),
                (0.55, lambda: _echo(r, far(_pebble(r), r, 4500, 0.5), 3, 0.12)),
                (0.6, lambda: _echo(r, far(stone(r, "crack")[0], r, 3000, 0.5), 3, 0.13)),
                (0.6, lambda: _echo(r, lowpass(u(thud(r, 1.0, r.uniform(0.06, 0.1))), 400, 2), 3, 0.15, 0.5)),
                (0.4, lambda: far(u(clink(r, 900, 5000, 16, (0.02, 0.12))), r, 3500, 0.6)),
                (0.3, lambda: far(_trickle(r, r.uniform(0.6, 1.4)), r, 4000, 0.4))], 2.2)
    if name == "abyss":              # propast: táhlý vítr z hloubky, dutý nářek ve skále, padající kamínky
        def deep(rr):
            gust = np.clip(0.55 + 0.5 * wander(n, rr, 2.2), 0.2, 1.6)
            fm, wob = rr.uniform(220, 380), rr.uniform(0.15, 0.3)
            moan = stft_filter(colored(n, rr, -1), lambda tt, f: (60 * f) / np.sqrt(
                ((fm + 80 * math.sin(tt * wob)) ** 2 - f ** 2) ** 2 + (60 * f) ** 2 + 1e-9)) * gust ** 2
            return u(band_noise(n, rr, 70, 500, -4) * gust) * 0.7 + u(moan) * 0.25 + u(_air(n, rr, 500, 6000) * gust) * 0.25
        return _diffuse(r, n, deep) + ev([(0.55, lambda: _echo(r, far(_pebble(r), r, 3500, 0.9), 4, 0.2, 0.5)),
                                          (0.6, lambda: _echo(r, far(stone(r, "crack")[0], r, 2500, 0.9), 4, 0.22, 0.5))], 1.0)
    raise ValueError(name)

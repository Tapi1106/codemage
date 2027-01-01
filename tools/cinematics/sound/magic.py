"""Kouzla podle živlu: nabíjení (vrcholí ve výstřelu), výboj, dopad, třpyt a trvalá aura.

Žádné čisté tóny a žádné stupnice – kouzlo nesmí znít jako znělka z menu ani ladit či neladit s hudbou.
Každý živel má fyzikální předlohu:
  fire       turbulentní šum plamene, nádech vzduchu, shluky praskání
  ice        praskání a skřípění ledu, tříštění střepů, mrazivý syk
  lightning  prásknutí výboje s ozvěnou, sršení oblouku (roztřesené pulzy), hrom
  wind       modulovaný pásmový šum, poryvy, hvízdnutí ve škvíře
  earth      mletí a drhnutí kamení ve středech, štěrk, těžký dopad
  poison     bublání, syčení a šumění kyseliny, mlasknutí
  shadow     dech a šepot (pohyblivé široké formanty), temný šum s pohybem, vtažení před ranou
  light      jemné třpytivé zrní ve výškách a rozjasňující se vzduch
  arcane     neharmonické zvonivé rezonance buzené šumem, rozladěné dvojice (zázněje) a šumové tělo
"""
from __future__ import annotations

import math

import numpy as np

from .dsp import (SR, adsr, band_noise, bandpass, bell_env, colored, contour, convolve, grain_field, grains, highpass, live, lowpass,
                  modal, n_of, pad_to, place, stft_filter, tilt, wander)
from .synth import (_texture, add, bubbles, chips, crackles, crush, fire_pop, flame, fracture, heavy, layer, lvl, nb, settle, sharpen,
                    shatter, sweep_noise, thud, u, whoosh)

ELEMENTS = ("fire", "ice", "lightning", "wind", "earth", "poison", "shadow", "light", "arcane")


def _rise(n: int, power: float = 2.2) -> np.ndarray:
    return (np.arange(n) / max(1, n - 1)) ** power


def _bp(f, fc, bw):
    """Pásmová rezonance (vrchol 1 na fc, na obě strany padá) – formant dechu, hvízdnutí, zvonivá rezonance."""
    return (bw * f) / np.sqrt((fc ** 2 - f ** 2) ** 2 + (bw * f) ** 2 + 1e-9)


def glints(r, seconds: float, rate, lo: float = 4000.0, hi: float = 12000.0, q=(20.0, 55.0),
           soft: float = 0.0012) -> np.ndarray:
    """Třpyt: zrnka světla – měkké šumové záblesky, každý s vlastní krátkou rezonancí jinde (nic se neopakuje,
    takže nevzniká tón ani akord). rate = zrnek za sekundu (číslo, nebo funkce času)."""
    n = n_of(seconds)
    out = np.zeros(n + n_of(0.08))
    peak = rate if not callable(rate) else max(rate(a) for a in np.linspace(0, seconds, 50))
    for at in np.sort(r.uniform(0, seconds, r.poisson(peak * seconds))):
        if callable(rate) and r.random() > rate(at) / max(peak, 1e-9):
            continue
        k = n_of(r.uniform(0.002, 0.005))
        exc = r.standard_normal(k) * np.sin(np.pi * np.arange(k) / k) ** 2 * np.minimum(1, np.arange(k) / (soft * SR))
        f = np.exp(r.uniform(math.log(lo), math.log(hi), 3))
        modes = np.stack([f, r.uniform(q[0], q[1], 3) / (math.pi * f), r.uniform(0.4, 1.0, 3)], axis=1)
        g = add(u(modal(exc, modes, 0.05)), u(highpass(exc, lo * 0.7)) * 0.6)
        place(out, g * r.uniform(0.15, 1.0) ** 1.5, int(at * SR))
    return out


def arc_buzz(r, n: int, rate=110.0, jitter: float = 0.1, top: float = 3200.0) -> np.ndarray:
    """Bzučení elektrického oblouku: výboj přeskočí asi 100–120× za sekundu, takže zní hluboké drnčení
    s harmonickými do ~3 kHz (ne syčení). Perioda se chvěje, síla výbojů kolísá a některé vypadnou – proto je
    to drsné „bzzzt“, ne čistý tón."""
    rate = np.broadcast_to(np.asarray(rate, dtype=float), (n,))
    speed = rate * np.clip(1 + jitter * wander(n, r, 0.012) + 0.5 * jitter * wander(n, r, 0.15), 0.4, 2.0)
    phase = np.cumsum(speed) / SR
    pulses = np.diff(np.floor(phase), prepend=0.0) * (0.35 + 0.65 * r.random(n)) * (r.random(n) > 0.08)
    k = n_of(0.006)
    t = np.arange(k) / SR
    thump = convolve(pulses, np.exp(-t / 0.0004))[:n]                                      # ráz výboje
    snap = r.standard_normal(n) * convolve(pulses, np.exp(-t / 0.0007))[:n]                # a jeho prasknutí (pokaždé jiné)
    return bandpass(thump + 0.8 * snap, 85, top, 1)


def _snaps(r, n: int, rate) -> np.ndarray:
    """Drobné jiskření: ostrá kratičká prasknutí (středy a výšky, bez syčivého vršku)."""
    return bandpass(grain_field(n, r, rate, 0.0005, 1.5), 1200, 7000, 2)


def ice_creak(r, seconds: float) -> np.ndarray:
    """Skřípnutí ledu: trhavé tření vysoko (300–1400 pulzů/s) přes krátké rezonance ledu."""
    n = n_of(seconds)
    t = np.arange(n) / SR
    rate = r.uniform(300, 700) * (1 + r.uniform(0.3, 1.2) * np.sin(np.pi * t / seconds) ** 2) * (1 + 0.08 * wander(n, r, 0.003))
    pulses = np.diff(np.diff(np.floor(np.cumsum(rate) / SR), prepend=0.0) * (0.4 + 0.6 * r.random(n)), prepend=0.0)
    f = np.exp(r.uniform(math.log(1500), math.log(8000), 12))
    modes = np.stack([f, r.uniform(8, 20, 12) / (math.pi * f), r.uniform(0.3, 1.0, 12)], axis=1)
    return modal(pulses, modes, 0.02)[:n] * np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** 0.7


def breath(r, seconds: float, f1=(280.0, 620.0), f2=(1000.0, 2200.0), slope: float = -2.0) -> np.ndarray:
    """Dech / šepot stínu: šum přes dva široké formanty, které se pomalu a nezávisle pohybují."""
    n = n_of(seconds)
    a, b = wander(n, r, 0.35), wander(n, r, 0.25)
    t = np.arange(n) / SR
    c1 = (f1[0] * f1[1]) ** 0.5 * (f1[1] / f1[0]) ** (0.5 * np.tanh(a))
    c2 = (f2[0] * f2[1]) ** 0.5 * (f2[1] / f2[0]) ** (0.5 * np.tanh(b))

    def mag(tt, f):
        x1, x2 = float(np.interp(tt, t, c1)), float(np.interp(tt, t, c2))
        return _bp(f, x1, x1 * 0.7) + 0.55 * _bp(f, x2, x2 * 0.5) + 0.05
    return stft_filter(colored(n, r, slope), mag)


def inharmonic(r, lo: float, hi: float, count: int, tau, detune=(18.0, 50.0)) -> np.ndarray:
    """Zvonivé těleso arkány: náhodné neharmonické částkové kmitočty (mimo jakékoli ladění), každý jako
    rozladěná dvojice (zázněje, chvění). Vrací módy pro modal()."""
    f = np.exp(r.uniform(math.log(lo), math.log(hi), count))
    f = np.concatenate([f, f * 2 ** (r.uniform(detune[0], detune[1], count) * r.choice((-1, 1), count) / 1200)])
    taus = r.uniform(tau[0], tau[1], len(f)) * (lo / f) ** 0.35
    return np.stack([f, taus, r.uniform(0.3, 1.0, len(f))], axis=1)


def ring_noise(r, n: int, lo: float, hi: float, count: int, q: float = 50.0, glide: float = 0.0) -> np.ndarray:
    """Šumem buzené neharmonické rezonance (jako přejetý okraj skla nebo činel): zvoní, ale chvěje se a nedrží
    přesnou výšku. glide = o kolik půltónů se celé těleso během zvuku posune."""
    f0 = np.exp(r.uniform(math.log(lo), math.log(hi), count))
    f0 = np.concatenate([f0, f0 * 2 ** (r.uniform(20, 50, count) / 1200)])
    amp = r.uniform(0.3, 1.0, len(f0))
    seconds = n / SR

    def mag(tt, f):
        shift = 2 ** (glide * min(max(tt / seconds, 0.0), 1.0) / 12)
        h = np.full_like(f, 0.02)
        for fc, a in zip(f0 * shift, amp):
            h += a * _bp(f, fc, fc / q)
        return h
    return stft_filter(band_noise(n, r, lo * 0.6, hi * 1.5, -1.0), mag)


def _env(n: int, centre: float = 0.25, width: float = 0.25) -> np.ndarray:
    t = np.arange(n) / SR
    return np.exp(-((t - centre) / width) ** 2)


#: jak látka živlu kolísá v čase: (rychlost, hloubka, od Hz, do Hz) pro live() – oblouk blesku poskakuje rychle,
#: sbor světla se přelévá pomalu, vítr a stín mezi tím
MOTION = {"fire": (0.05, 0.45, 150, 8000), "ice": (0.03, 0.5, 1200, 10000), "lightning": (0.03, 0.75, 120, 8000),
          "wind": (0.06, 0.8, 200, 8000), "earth": (0.045, 0.75, 100, 5000), "poison": (0.04, 0.4, 200, 8000),
          "shadow": (0.09, 0.85, 100, 4000), "light": (0.13, 0.95, 300, 8000), "arcane": (0.07, 0.75, 200, 8000)}


def _moving(make, r, element: str, **kw):
    """Vyrobí kouzlo a rozhýbe jeho barvu podle živlu (viz MOTION)."""
    x, sync = make(r, element, **kw)
    seconds, depth, lo, hi = MOTION[element]
    return live(x, r, seconds, depth, lo, hi), sync


def charge(r, element: str, length: float = 1.0):
    return _moving(_charge, r, element, length=length)


def release(r, element: str):
    return _moving(_release, r, element)


def impact(r, element: str):
    return _moving(_impact, r, element)


def sparkle(r, element: str):
    return _moving(_sparkle, r, element)


# =================================================================================================
def choir(r, n: int, f0: float, q: float = 70.0, bright: float = 0.0,
          partials=(1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 16.0)) -> np.ndarray:
    """Měkký „sbor“ světla: dech (šum) rozezní řadu rezonancí nad jedním losovaným, neladěným základem. Zní
    zpěvně a tónově, ale není to sinusovka ani akord: každá rezonance je rozladěná dvojice (zázněje), skupiny
    hlasů sílí a slábnou nezávisle a jas se pomalu otevírá (bright = o kolik oktáv)."""
    seconds = n / SR
    out = np.zeros(n)
    for g in range(3):                                              # tři skupiny hlasů, každá dýchá po svém
        mine = [p for i, p in enumerate(partials) if i % 3 == g]
        f = np.array([f0 * p * 2 ** (c / 1200) for p in mine for c in (r.uniform(-14, -4), r.uniform(4, 14))])
        modes = np.stack([f, q / (math.pi * f), np.repeat([1 / p ** 0.3 for p in mine], 2) * r.uniform(0.6, 1.0, len(f))], axis=1)
        breath_ = band_noise(n, r, f0 * 0.6, 12000, 0.0) * (0.75 + 0.35 * wander(n, r, r.uniform(0.15, 0.4))).clip(0.2, 1.6)
        out += modal(breath_, modes, min(0.6, 8 * q / (math.pi * f0)))[:n]
    air = band_noise(n, r, 2500, 9000, -2.0)
    out = u(out) + u(air) * 0.06
    if bright:
        out = stft_filter(out, lambda tt, f: 1 / (1 + (f / (900 * 2 ** (bright * min(max(tt / seconds, 0.0), 1.0)))) ** 2))
    return out


def _swell_to(n: int, L: float, power: float, dip: float = 0.11) -> np.ndarray:
    """Obálka nabíjení: sílí až těsně před výstřel, pak se síla prudce „nadechne“ zpět (krátké ztišení), aby
    výboj vyskočil z ticha. Vrchol je `dip` sekund před koncem L."""
    t = np.arange(n) / SR
    top = max(0.05, L - dip)
    return np.where(t < top, np.clip(t / top, 0, 1) ** power, np.exp(-np.maximum(t - top, 0) / 0.028)) * np.minimum(1.0, t / 0.05)


def _charge(r, element: str, length: float = 1.0):
    """Nabíjení: zesiluje a zjasňuje se, vrcholí desetinu sekundy před výstřelem a stáhne se do ticha (konec =
    bod synchronizace výboje). Každý živel má jinou látku: oheň hučí a praská, led křupe a skřípe, blesk bzučí,
    země mele kamení, světlo zpívá, stín dýchá…"""
    L = max(0.3, length)
    n = n_of(L + 0.1)
    t = np.arange(n) / SR
    rise = _swell_to(n, L, r.uniform(1.4, 2.6))
    w = np.clip(t / L, 0, 1)
    e = element
    if e == "fire":              # plamen se nadechuje: plápolavé hučení se rozjasňuje, praskání houstne
        top = r.uniform(1800, 3000)
        roar = stft_filter(colored(n, r, -3), lambda tt, f: 1 / (1 + (f / (300 + top * min(1, max(tt, 0) / L) ** 2)) ** 4))
        flap = np.clip(0.6 + 0.7 * wander(n, r, r.uniform(0.02, 0.04)), 0.1, 1.8)              # plamen pleská
        x = u(roar * flap) * 0.8 + u(crackles(r, L + 0.1, r.uniform(110, 190), 0.25)) * (0.3 + 0.7 * w) * 0.9
    elif e == "ice":             # led roste: křehké praskání a skřípání 2–6 kHz houstne, krystaly cinkají
        x = u(bandpass(grain_field(n, r, 60 + r.uniform(500, 900) * w ** 1.5, 0.0012), 1800, 6500, 2)) * 0.6
        for _ in range(int(L * r.uniform(6, 10))):
            at = L * r.uniform(0.05, 0.97) ** 0.6
            place(x, u(ice_creak(r, r.uniform(0.08, 0.25))) * (0.3 + 0.7 * at / L) * r.uniform(0.4, 1.0), int(at * SR))
        for _ in range(int(L * r.uniform(5, 9))):
            at = L * r.uniform(0.1, 1.0) ** 0.5
            place(x, u(fracture(r, 1500, 7000, int(r.integers(1, 4)), (0.003, 0.012), (0.001, 0.003), -2.0)) * r.uniform(0.3, 0.9), int(at * SR))
        x = x[:n] + u(shatter(r, L, int(L * r.uniform(14, 24)), 2000, 6500, L * 0.6, (30.0, 80.0)))[:n] * w * 0.5
        # led má i hmotu: blok pod pnutím vrzá ve středech (450–1100 Hz) – jinak je z nabíjení jen syčení
        block = band_noise(n, r, 450, 1100, -1.0) * np.clip(0.35 + 0.95 * wander(n, r, r.uniform(0.012, 0.03)), 0.03, 2.0)
        x = contour(u(x) + u(block) * (0.35 + 0.65 * w) * r.uniform(0.3, 0.45), [(400, 1.0), (1100, 2.0), (2000, 2.0), (2800, 0.0), (3500, -3.0), (4500, -3.0), (6000, -1.0)])
    elif e == "lightning":       # oblouk se rozhořívá: bzučení sílí a stoupá, výboje přeskakují čím dál častěji
        base = r.uniform(92, 118)
        buzz = arc_buzz(r, n, base * (1 + r.uniform(0.15, 0.4) * w), r.uniform(0.08, 0.14))
        buzz = stft_filter(buzz, lambda tt, f: 1 / (1 + (f / (500 + 3500 * min(1.0, max(tt, 0.0) / L) ** 1.5)) ** 2))   # oblouk se rozjasňuje
        x = u(buzz) * (0.7 + 0.4 * wander(n, r, 0.04)).clip(0.2, 1.5)
        for _ in range(int(L * r.uniform(5, 9))):                  # nepravidelné přeskoky jisker
            at = L * r.uniform(0.1, 1.0) ** 0.5
            place(x, u(fracture(r, 800, 6000, int(r.integers(0, 3)), (0.003, 0.01), (0.001, 0.003), -2.5)) * r.uniform(0.3, 0.9), int(at * SR))
        x = x[:n]
    elif e == "wind":            # vítr se stáčí: šum stoupá, poryvy, hvízdnutí ve škvíře
        gust = (0.7 + 0.4 * wander(n, r, 0.1)).clip(0.2, 1.5)
        fw, top = r.uniform(700, 1000), r.uniform(1200, 2200)
        whistle = stft_filter(colored(n, r, 0), lambda tt, f: _bp(f, fw + top * max(tt, 0) / L, (fw + top * max(tt, 0) / L) / 8))
        x = u(sweep_noise(r, L + 0.1, r.uniform(250, 400), r.uniform(2200, 3200), 1.5, -1)) * gust + u(whistle) * w * 0.22
    elif e == "earth":           # kamení se dává do pohybu: temné mletí, kameny o sebe ťukají, země duní
        grind = band_noise(n, r, 150, 1300, -3.0) * (0.6 + 0.6 * wander(n, r, 0.03)).clip(0.1, 1.8)
        low = band_noise(n, r, 55, 240, -3, 3) * (0.8 + 0.4 * wander(n, r, 0.12)).clip(0.3, 1.6)
        x = u(grind) * 0.8 + u(low) * 0.5
        for _ in range(int(L * r.uniform(7, 12))):
            at = L * r.uniform(0.05, 1.0) ** 0.6
            place(x, u(nb(r, 0.12, 180, 1600, 0.001, r.uniform(0.008, 0.025), -2)) * (0.3 + 0.7 * at / L) * r.uniform(0.3, 0.8), int(at * SR))
        x = lowpass(x[:n], 3000, 2)
    elif e == "poison":          # jed vře: bubliny houstnou, kyselina šumí a prská
        bub = bubbles(r, L, int(r.uniform(160, 240) * L), 2, 10, env=lambda a: (a / L) ** 1.5)[:n]
        fizz = highpass(grain_field(n, r, 300 + r.uniform(2500, 3500) * w, 0.0007), 3000, 2)
        gurgle = band_noise(n, r, 150, 800, -3) * (0.5 + 0.7 * wander(n, r, 0.04)).clip(0.05, 1.8)
        x = pad_to(u(bub), n) + u(fizz) * 0.4 + u(gurgle) * 0.4
    elif e == "shadow":          # stín se nadechuje: šepot a dech sílí, temný šum se valí blíž
        dark = band_noise(n, r, 70, 320, -3) * (0.8 + 0.4 * wander(n, r, 0.1)).clip(0.3, 1.6)
        x = u(breath(r, L + 0.1)) * (0.6 + 0.5 * wander(n, r, 0.15)).clip(0.1, 1.6) + u(dark) * 0.5 * w
    elif e == "light":           # světlo se sbírá: sbor se rozeznívá a otevírá, třpyt houstne
        sing = choir(r, n, r.uniform(300, 520), r.uniform(50, 90), r.uniform(1.5, 2.5))
        gl = glints(r, L, lambda a: 8 + 70 * (a / L) ** 1.5, 2500, 8000)[:n]
        x = u(sing) + pad_to(u(gl), n) * (0.2 + 0.5 * w) * 0.8
    elif e == "arcane":          # arkána se rozechvívá: šumem buzené zvonivé rezonance stoupají a chvějí se
        hum = ring_noise(r, n, r.uniform(160, 300), r.uniform(2500, 4500), 7, r.uniform(35, 60), r.uniform(2.0, 5.0))
        body_ = sweep_noise(r, L + 0.1, r.uniform(500, 900), r.uniform(3500, 5500), 2.0, -1)
        x = u(hum) * (0.75 + 0.35 * wander(n, r, 0.07)).clip(0.2, 1.5) + u(body_) * 0.35
    else:
        raise ValueError(e)
    return x[:n] * rise, L


def fireball(r, seconds: float, top: float, fall: float) -> np.ndarray:
    """Plamen, který vyšlehne: hučení se bleskově otevře do výšek a zase ztemní, přitom nepravidelně pleská
    (plamen trhá vzduch) – to je to, čím se oheň liší od svistu větru nebo od rány do země."""
    n = n_of(seconds)
    t = np.arange(n) / SR
    opening = 250 + top * np.exp(-t / fall) * np.minimum(1.0, t / 0.02)
    # žár na začátku syčí ve výškách bez spodku, pak plamen ztemní do hučení: barva se během šlehu převrátí
    gush = stft_filter(colored(n, r, -1.5), lambda tt, f: (1 / (1 + (f / float(np.interp(tt, t, opening))) ** 2))
                       * (1 / (1 + (max(110.0, 0.3 * float(np.interp(tt, t, opening))) / np.maximum(f, 1)) ** 4)))
    flap = np.clip(0.55 + 0.8 * wander(n, r, r.uniform(0.015, 0.035)), 0.08, 2.0)
    gush = u(gush) + u(band_noise(n, r, 1500, 7000, -1.5) * np.exp(-t / (fall * 0.8))) * r.uniform(0.15, 0.3)     # sykot žáru
    return gush * flap * np.exp(-t / (fall * 1.6)) * np.minimum(1.0, t / r.uniform(0.006, 0.02)) * adsr(n, 0.0, 5.0, 1.0, seconds * 0.35)


#: barva ohně: dole hučí plamen, nahoře praská a syčí – střed (kde zní vítr a zem) ustupuje
FIRE_VOICE = [(60, 0.0), (200, 3.0), (500, 1.0), (1200, -4.0), (2500, -1.0), (5000, 5.0), (9000, 4.0), (14000, 0.0)]


def _release(r, element: str):
    """Výboj: okamžik, kdy kouzlo vyletí (krátký, vrchol na začátku). Stavba je u každého živlu jiná."""
    e = element
    if e == "fire":              # plamen vyšlehne: lupnutí zážehu, pleskavý šleh, sprška praskání, dohořívání
        L = r.uniform(0.9, 1.5)
        burn = flame(r, L, 1.6) * adsr(n_of(L), 0.05, r.uniform(0.3, 0.6), release=0.4)
        out = layer((u(nb(r, 0.05, 500, 5000, 0.0005, 0.004, -2)), 0, 0.45 * lvl(r)),
                    (u(fireball(r, L, r.uniform(2200, 4200), r.uniform(0.07, 0.16))), 0.002, 1.0),
                    (u(crackles(r, L, r.uniform(110, 200), 0.25)) * adsr(n_of(L), 0.003, r.uniform(0.25, 0.5), release=0.3),
                     r.uniform(0.01, 0.05), 1.4 * lvl(r)),
                    (u(burn), 0.03, 0.5 * lvl(r)))
        out = contour(out, FIRE_VOICE)
        pops = [(u(fire_pop(r)), r.uniform(0.12, L - 0.2), r.uniform(0.2, 0.5)) for _ in range(int(r.integers(1, 4)))]    # plamen za sebou prská
        return layer((out, 0, 1.0), *pops), None
    if e == "ice":               # led pukne a rozletí se: ostrý lom, křupnutí, střepy cinkají
        snap = fracture(r, 1500, 9000, None, (0.003, 0.014), (0.0015, 0.004), -1.5)
        crunch = nb(r, 0.12, 300, 1800, 0.0008, 0.018, -2)
        out = layer((u(snap), 0, 1.0), (u(crunch), 0, 0.6 * lvl(r)),
                    (u(shatter(r, r.uniform(0.4, 0.7), int(r.integers(26, 44)), 2200, 8000, r.uniform(0.05, 0.11), (30.0, 80.0))), 0.002, 0.75 * lvl(r)),
                    (u(ice_creak(r, r.uniform(0.08, 0.18))), r.uniform(0.02, 0.1), 0.25 * lvl(r)))
        return contour(out, [(60, 0.0), (1200, 0.0), (2200, -2.5), (5000, -2.5), (8000, 0.0)]), 0.002      # čelo je měkčí než dopad
    if e == "lightning":         # prásknutí výboje: lom s tělem, trhavé dozvuky, bzučení oblouku, odraz
        parts = [(u(nb(r, 0.09, 500, 9000, 0.0001, r.uniform(0.003, 0.006), -2.5)), 0.0, 1.0),
                 (u(nb(r, 0.2, 110, 900, 0.0005, r.uniform(0.02, 0.04), -2)), 0.0, 0.7 * lvl(r))]
        at = 0.0
        for k in range(int(r.integers(1, 6))):                      # výboj se trhá: několik dalších lomů (někdy až po chvíli)
            at += r.uniform(0.006, 0.07)
            parts.append((u(nb(r, 0.06, 700, 8000, 0.0001, r.uniform(0.002, 0.008), -2.0)), at, r.uniform(0.35, 0.95) * 0.85 ** k))
        n = n_of(r.uniform(0.35, 0.6))
        buzz = arc_buzz(r, n, r.uniform(105, 150), 0.12) * adsr(n, 0.002, r.uniform(0.08, 0.16), release=0.15)
        parts.append((u(buzz), 0.008, 0.8 * lvl(r)))
        # výboj trhá vzduch: nejjasnější zvuk z kouzel (výšky až nahoru), dole jen bzučení oblouku
        dry = contour(layer(*parts), [(60, -6.0), (120, 0.0), (400, -3.0), (2000, 0.0), (6000, 4.0), (14000, 5.0)])
        echo = lowpass(dry, 2000, 1)                                # odraz od okolí: tlumený, o chvíli později
        return layer((dry, 0, 1.0), (echo, r.uniform(0.07, 0.12), 0.22), (echo, r.uniform(0.17, 0.26), 0.1)), 0.001
    if e == "wind":              # dva poryvy: plný střed a o chvilku později ostřejší okraj, pokaždé v jiném poměru
        body_, peak = whoosh(r, r.uniform(0.32, 0.5))
        a, b, late = r.uniform(0.065, 0.13), r.uniform(0.065, 0.13), r.uniform(0.02, 0.06)
        k = n_of(0.4)
        g1 = band_noise(k, r, 350, 950, -1.0) * bell_env(k, a * 0.4, 1.3, a * 0.45) * np.clip(0.6 + 0.6 * wander(k, r, 0.01), 0.1, 2)
        g2 = band_noise(k, r, 1200, 2800, -1.0) * bell_env(k, b * 0.4, 1.3, b * 0.45) * np.clip(0.6 + 0.6 * wander(k, r, 0.007), 0.1, 2)
        at = max(0.0, peak - a * 0.4)
        side = r.choice((-1, 1)) * r.uniform(1.5, 3.0)               # ±3–6 dB mezi poryvy
        out = layer((u(body_), 0, 0.45), (u(g1), at, 10 ** (side / 20)), (u(g2), at + late, 0.8 * 10 ** (-side / 20)))
        return out * adsr(len(out), 0.0, 5.0, 1.0, 0.1), None
    if e == "earth":             # kámen vyrazí ze země: lom, drcení a sprška kamínků; tělo je jen váha
        core, lead = heavy(r, 1.1, (90, 360), r.uniform(0.03, 0.08), (250, 1500))
        pre = r.uniform(0.07, 0.2) if r.random() < 0.5 else 0.0      # někdy se zem napřed zadrhne, než kámen vyrazí
        at = pre + lead
        parts = [(core, pre, 0.55 * lvl(r, 3)), (u(fracture(r, 500, 6000, None, (0.004, 0.02), (0.002, 0.007), -1.5)), at - 0.001, 0.9 * lvl(r)),
                 (u(crush(r, r.uniform(0.3, 0.9), 600, 5000, r.uniform(600, 1200), r.uniform(0.05, 0.25))), at + 0.003, 0.7 * lvl(r)),
                 (u(chips(r, r.uniform(0.4, 0.9), int(r.integers(6, 16)), 900, 5500)), at + r.uniform(0.03, 0.1), 0.6 * lvl(r)),
                 (u(_texture(r, "dirt", r.uniform(1.2, 2.4), True)), at, 0.4 * lvl(r))]
        if pre:
            k = n_of(pre + 0.02)
            parts.append((u(band_noise(k, r, 300, 3000, -2) * np.linspace(0, 1, k) ** 2 * np.clip(0.5 + 0.8 * wander(k, r, 0.01), 0.05, 2.0)
                            * adsr(k, 0.0, 5.0, 1.0, 0.02)), lead, r.uniform(0.25, 0.5)))
        if r.random() < 0.5:                                         # kámen se ještě jednou zlomí
            parts.append((u(fracture(r, 700, 7000, None, (0.004, 0.02), (0.002, 0.006), -1.5)), at + r.uniform(0.08, 0.25), r.uniform(0.3, 0.65)))
        out = contour(tilt(layer(*parts), r.uniform(-1.6, 1.6)), [(60, -8.0), (150, -3.0), (600, 1.0), (2200, 3.0), (5000, 1.0), (10000, -5.0)])
        return sharpen(out, r, 0.15, 0.3), at                        # kámen: lom a drť ve středech, žádné dunění
    if e == "poison":            # plivnutí jedu: syk, mlasknutí, bubliny
        n = n_of(0.7)
        hiss = band_noise(n, r, 2000, 9000, 0) * adsr(n, 0.008, r.uniform(0.14, 0.22), release=0.2) * (0.7 + 0.5 * wander(n, r, 0.015)).clip(0.1, 1.6)
        splat = nb(r, 0.2, 250, 2200, 0.002, 0.03, -2)
        return layer((u(hiss), 0, 0.8), (u(splat), 0, 0.5), (u(bubbles(r, 0.4, 40, 1, 5)), 0.01, 0.6),
                     (u(bubbles(r, 0.15, 3, 9, 14)), 0.0, 0.5)), None
    if e == "shadow":            # výdech stínu: dech klesá do tmy, tlumené žuchnutí vzduchu, šepot
        L = r.uniform(0.7, 1.2)
        n = n_of(L)
        f_top, f_end = r.uniform(1100, 1600), r.uniform(200, 320)
        fall = stft_filter(colored(n, r, -1), lambda tt, f: _bp(f, f_top * (f_end / f_top) ** min(1, max(tt, 0) / (L * 0.7)),
                                                              f_top * (f_end / f_top) ** min(1, max(tt, 0) / (L * 0.7)) * 0.8))
        fall = fall * adsr(n, r.uniform(0.015, 0.06), r.uniform(0.15, 0.4), release=0.25) * (0.75 + 0.4 * wander(n, r, 0.06)).clip(0.2, 1.6)
        puff = nb(r, 0.5, 70, 300, 0.02, r.uniform(0.06, 0.12), -2)
        wl = r.uniform(0.5, 0.9)
        return lowpass(layer((u(fall), 0, 1.0), (u(puff), 0, 0.6 * lvl(r)),
                             (u(breath(r, wl)) * adsr(n_of(wl), 0.03, 0.18, release=0.2), r.uniform(0.02, 0.2), 0.4 * lvl(r))), 4000, 2), None
    if e == "light":             # záblesk: sbor světla se rozezní a dozní, sprška třpytu
        L = r.uniform(0.6, 1.0)
        n = n_of(L)
        sing = choir(r, n, r.uniform(380, 640), r.uniform(60, 100)) * adsr(n, r.uniform(0.004, 0.02), r.uniform(0.12, 0.3), release=0.3)
        rate = r.uniform(60, 120)
        gl = glints(r, 0.8, lambda a: rate * math.exp(-a / r.uniform(0.15, 0.3)), 2500, 8000)
        return layer((u(sing), 0, 1.0), (u(nb(r, 0.25, 600, 4000, 0.004, 0.04, -2.5)), 0, 0.3 * lvl(r)), (u(gl), 0.03, 0.9 * lvl(r))), None
    if e == "arcane":            # rozeznění: šumový úder rozechvěje neharmonické rezonance, které sjedou a doznějí
        n = n_of(r.uniform(0.8, 1.1))
        base = r.uniform(240, 520)
        ring = ring_noise(r, n, base, base * r.uniform(9, 14), 9, r.uniform(26, 38), -r.uniform(1.5, 4.0))
        ring = ring * adsr(n, 0.002, r.uniform(0.1, 0.3), release=0.3) * (1 + 0.35 * wander(n, r, r.uniform(0.02, 0.05))).clip(0.3, 1.8)
        k = n_of(0.5)
        sweep = sweep_noise(r, 0.5, r.uniform(2200, 3400), r.uniform(350, 600), 2.5, -1) * adsr(k, 0.004, r.uniform(0.07, 0.18), release=0.15)
        # jiskření je vlastní děj, ne vršek dozvuku: hrst zrn na začátku, pak už jen řídké doskoky
        fr = band_noise(k, r, 2200, 7000, -1.0) * np.exp(-np.arange(k) / (r.uniform(0.02, 0.045) * SR)) * np.clip(0.3 + 1.2 * wander(k, r, 0.004), 0, 2.5)
        # dozvuk pálí v uchu jen chvilku: po 50–120 ms ustoupí 2,7–4,1 kHz a vršek se každých 30–70 ms přelije
        t = np.arange(n) / SR
        shimmer = 1 + 0.45 * wander(n, r, r.uniform(0.03, 0.07))
        top = bandpass(ring, 2700, 4100, 2)
        dip = np.interp(t, [0, r.uniform(0.05, 0.12), 0.2], [0.0, 0.2, 0.42])
        ring = ring - top * (dip + np.clip(1 - shimmer, -0.3, 0.5))
        return layer((u(ring), 0, 0.8), (u(nb(r, 0.3, 700, 5000, 0.001, 0.03, -1.5)), 0, 0.55 * lvl(r)), (u(fr), 0.002, 0.4 * lvl(r)),
                     (u(sweep), r.uniform(0.0, 0.06), 0.5 * lvl(r)), (u(nb(r, 0.3, 130, 460, 0.004, 0.05, -1.5)), 0, 0.4)), None
    raise ValueError(e)


def _impact(r, element: str):
    """Dopad kouzla. Každý živel dopadá jinak a nemá společné „bum“: oheň vybuchne plamenem a hoří, led se
    tříští, blesk práskne a hřmí, země drtí a sype kamení, stín vtáhne vzduch a tupě udeří, světlo se rozezní…"""
    e = element
    if e == "fire":              # výbuch plamene: měkké „vuf“, pleskavý šleh, sprška praskání, hořící doznění
        L = r.uniform(1.2, 1.7)
        whump = nb(r, 0.6, 90, r.uniform(500, 900), r.uniform(0.008, 0.02), r.uniform(0.05, 0.09), -2.5)
        burn = flame(r, L, 1.5, 2.0) * adsr(n_of(L), 0.08, r.uniform(0.3, 0.6), release=0.5)
        out = layer((u(whump), 0, 0.5 * lvl(r, 3)), (u(fireball(r, L, r.uniform(3000, 5500), r.uniform(0.1, 0.22))), 0.004, 1.0),
                    (u(crackles(r, L, r.uniform(120, 220), 0.3)) * adsr(n_of(L), 0.01, r.uniform(0.3, 0.6), release=0.4), r.uniform(0.02, 0.08), 1.4 * lvl(r)),
                    (u(burn), 0.05, 0.5 * lvl(r)))
        out = contour(out, FIRE_VOICE)
        pops = [(u(fire_pop(r)), r.uniform(0.15, L - 0.2), r.uniform(0.25, 0.6)) for _ in range(int(r.integers(2, 6)))]   # žhavé kousky doprskávají
        return layer((out, 0, 1.0), *pops), 0.012
    if e == "ice":               # led se roztříští: lom, křupnutí bloku, kaskáda střepů, dopadající úlomky
        snap = fracture(r, 1200, 10000, None, (0.004, 0.02), (0.002, 0.005), -1.0)
        block = nb(r, 0.25, 200, 2200, 0.001, r.uniform(0.02, 0.04), -2)
        n = n_of(1.0)
        falling = bandpass(grain_field(n, r, r.uniform(500, 900) * np.exp(-np.arange(n) / (r.uniform(0.2, 0.4) * SR)), 0.0015, 1.5), 1500, 8000)
        shards = [(u(chips(r, 0.012, 1, 2000, 5000, (3.0, 8.0))), float(at), r.uniform(0.45, 0.8))        # 2–3 velké kusy hned po ráně
                  for at in np.sort(r.uniform(0.025, 0.07, int(r.integers(2, 4))))]
        return layer((u(snap), 0, 1.0), *shards, (u(block), 0, 0.6 * lvl(r)), (u(nb(r, 0.3, 90, 380, 0.003, r.uniform(0.03, 0.05), -1.5)), 0, 0.35 * lvl(r, 3)),
                     (u(shatter(r, r.uniform(0.7, 1.1), int(r.integers(60, 95)), 1800, 9000, r.uniform(0.09, 0.18), (25.0, 80.0))), 0.002, 0.9 * lvl(r)),
                     (u(falling) * adsr(n, 0.0, 5.0, 1.0, 0.4), r.uniform(0.03, 0.12), 0.35 * lvl(r))), 0.002
    if e == "lightning":         # úder blesku: prásknutí, hrom se valí a odráží, zbytkové bzučení oblouku
        k = n_of(r.uniform(0.15, 0.3))                               # prásknutí není jeden cvak: vzduch se trhá desítky ms
        tear = band_noise(k, r, 500, 10000, -0.5) * np.exp(-np.arange(k) / (r.uniform(0.02, 0.05) * SR)) * \
            np.clip(0.4 + 1.0 * wander(k, r, 0.004), 0.0, 2.5) * adsr(k, 0.0, 5.0, 1.0, 0.08)
        snap = layer((u(nb(r, 0.1, 500, 11000, 0.0001, 0.006, -1.5)), 0, 1.0), (u(tear), 0.001, 0.9),
                     (u(nb(r, 0.06, 900, 9000, 0.0001, 0.003, -1.5)), r.uniform(0.012, 0.05), 0.6))
        n = n_of(r.uniform(1.5, 2.2))
        lumps = (0.5 + 0.9 * wander(n, r, r.uniform(0.06, 0.12))).clip(0.05, 2.2)       # hrom se valí nepravidelně
        roll = band_noise(n, r, 65, 700, -3.5) * adsr(n, 0.02, r.uniform(0.35, 0.65), release=0.5) * lumps
        k = n_of(r.uniform(0.6, 1.0))
        buzz = arc_buzz(r, k, r.uniform(100, 140), 0.12) * adsr(k, 0.01, r.uniform(0.15, 0.3), release=0.3)
        parts = [(u(snap), 0, 1.0), (u(nb(r, 0.4, 80, 500, 0.002, r.uniform(0.04, 0.08), -2)), 0, 0.35 * lvl(r, 3)),
                 (u(roll), 0.01, 0.2 * lvl(r, 3)), (u(lowpass(roll, 900, 1)), r.uniform(0.18, 0.3), 0.08),
                 (u(buzz), 0.02, 0.7 * lvl(r))]
        for _ in range(int(r.integers(2, 5))):                       # výboj ještě několikrát přeskočí
            parts.append((u(fracture(r, 900, 10000, int(r.integers(1, 3)), (0.003, 0.015), (0.001, 0.004), -1.0)),
                          r.uniform(0.05, 0.45), r.uniform(0.25, 0.6)))
        # Vlastní prásk blesku je široký, odrazy a vzdálené větvení ztrácejí výšky.
        return lowpass(layer(*parts), 5400, 3), 0.003
    if e == "wind":              # náraz větru: poryv, pleskání vzduchu, svist okolo
        n = n_of(1.3)
        flutter = (0.6 + 0.6 * wander(n, r, r.uniform(0.012, 0.025))).clip(0.1, 1.8)
        gust = band_noise(n, r, 200, r.uniform(3000, 4200), -2.5) * adsr(n, 0.006, r.uniform(0.2, 0.3), release=0.35) * flutter
        puff = nb(r, 0.5, 85, 340, 0.01, 0.09, -1.5)
        w, peak = whoosh(r, 0.9)
        wind = layer((u(gust), 0.006, 0.9), (u(puff), 0, 0.6), (u(nb(r, 0.1, 300, 2000, 0.002, 0.02)), 0.004, 0.5),
                     (u(w), 0.05, 0.52))
        return lowpass(wind, 3600, 2), 0.012
    if e == "earth":             # balvan dopadne: těžká rána, lom kamene, drcení, kaskáda suti a hlíny, doznění země
        core, lead = heavy(r, 1.2, (90, 380), r.uniform(0.06, 0.1), (240, 1400))
        n = n_of(r.uniform(1.2, 1.8))
        tail = band_noise(n, r, 60, 450, -3) * adsr(n, 0.03, 0.35, release=0.5) * (1 + 0.5 * wander(n, r, 0.1)).clip(0.3, 2)
        slide = r.uniform(0.9, 1.6)                                    # suť se po ráně ještě dlouho sype a přeskupuje
        parts = [(core, 0, 0.55), (u(fracture(r, 450, 6500, None, (0.004, 0.025), (0.002, 0.008), -1.5)), lead - 0.001, 0.7 * lvl(r)),
                 (u(crush(r, slide, 350, 4500, r.uniform(700, 1400), r.uniform(0.3, 0.6))), lead + 0.003, 1.0 * lvl(r)),
                 (u(chips(r, slide, int(r.integers(14, 30)), 500, 4500, (3.0, 9.0), 0.8)), lead + r.uniform(0.04, 0.12), 0.75 * lvl(r)),
                 (u(_texture(r, "dirt", 2.4, True)), lead, 0.5 * lvl(r)), (u(tail), lead, 0.25)]
        for _ in range(int(r.integers(3, 8))):                         # větší kusy dopadají později
            parts.append((u(thud(r, 1.0, r.uniform(0.015, 0.03), 100)), lead + r.uniform(0.15, 1.0), r.uniform(0.15, 0.45)))
        # hlína a kamení: plný střed, málo hlubokého dunění a žádné ostré výšky (ty patří lomu kamene a ledu)
        out = contour(layer(*parts), [(50, -6.0), (120, -2.0), (300, 3.0), (1300, 3.0), (3000, 0.0), (6000, -6.0), (11000, -14.0)])
        return sharpen(out, r, 0.1, 0.16), lead
    if e == "poison":            # jed se rozstříkne: mlasknutí, bubliny, kyselina syčí a doprskává
        splat = layer((u(nb(r, 0.3, 200, 2400, 0.002, r.uniform(0.03, 0.05), -2.5)), 0, 1.0), (u(nb(r, 0.3, 90, 340, 0.005, 0.05, -1.5)), 0, 0.6),
                      (u(nb(r, 0.06, 1500, 8000, 0.0005, 0.006, -1)), 0, 0.4))
        n = n_of(1.4)
        decay = np.exp(-np.arange(n) / (r.uniform(0.3, 0.45) * SR))
        fizz = highpass(grain_field(n, r, 4000 * decay + 30, 0.0007), 3000, 2) * (0.3 + 0.7 * decay) * adsr(n, 0.02, 1.0, 1.0, 0.3)
        return layer((u(splat), 0, 1.0), (u(bubbles(r, 0.7, 90, 1, 8, env=lambda a: math.exp(-a / 0.3))), 0.01, 0.6),
                     (u(fizz), 0.03, 0.4)), 0.003
    if e == "shadow":            # stín udeří: pomalé vtažení vzduchu, tupá temná rána bez prásku, šepot se rozplyne
        pre = r.uniform(0.3, 0.55)
        k = n_of(pre)
        swell = lowpass(breath(r, pre, (200, 420), (600, 1100))[:k], 900, 2) * np.linspace(0, 1, k) ** r.uniform(2.0, 4.0)
        boom = nb(r, 1.0, 70, r.uniform(260, 420), r.uniform(0.01, 0.03), r.uniform(0.1, 0.2), -2.5)
        dark = nb(r, 1.2, 100, r.uniform(500, 1100), 0.006, r.uniform(0.13, 0.26), -3.5)
        wl = r.uniform(1.0, 1.7)
        whisper = breath(r, wl) * adsr(n_of(wl), 0.05, r.uniform(0.25, 0.5), release=0.5)
        parts = [(u(swell), 0, 0.6 * lvl(r, 3)), (u(boom), pre, 1.0), (u(dark), pre, 0.7 * lvl(r)),
                 (u(whisper), pre + r.uniform(0.02, 0.12), 0.45 * lvl(r))]
        if r.random() < 0.5:                                        # temnota udeří ještě jednou, slaběji (jako tep)
            parts.append((u(nb(r, 0.6, 70, 300, 0.02, r.uniform(0.06, 0.12), -2.5)), pre + r.uniform(0.2, 0.38), r.uniform(0.35, 0.7)))
        return lowpass(layer(*parts), r.uniform(1500, 3200), 2), pre
    if e == "light":             # světlo se rozlije: měkký rozkvět sboru, kaskáda třpytu, dlouhé doznívání
        # dotyk 10–20 ms (1,6–3 kHz), tělo 90–180 ms (400–1000 Hz) a za ním dozvuk, který se otevře a zavře
        n = n_of(r.uniform(0.9, 1.3))
        t = np.arange(n) / SR
        touch = nb(r, 0.06, 1600, 3000, 0.0006, r.uniform(0.004, 0.008), -1.0)
        body_ = nb(r, 0.4, 400, 1000, 0.003, r.uniform(0.03, 0.055), -0.5)
        c, w = r.uniform(0.09, 0.2), r.uniform(0.1, 0.2)
        sing = choir(r, n, r.uniform(330, 560), r.uniform(45, 75)) * (0.35 * np.exp(-t / 0.1) + np.exp(-((t - c) / w) ** 2) + 0.12 * np.exp(-t / 0.35)) \
            * np.minimum(1.0, t / 0.006) * adsr(n, 0.0, 5.0, 1.0, 0.4)
        rate = r.uniform(70, 130)
        return layer((u(touch), 0, 0.75 * lvl(r, 2)), (u(body_), 0, 1.0), (u(nb(r, 0.3, 190, 420, 0.004, 0.03, -1)), 0, 0.4 * lvl(r)), (u(sing), 0, 0.85),
                     (u(glints(r, 0.8, lambda a: rate * math.exp(-a / r.uniform(0.15, 0.35)), 2200, 7000)), 0.01, 0.35 * lvl(r))), 0.004
    if e == "arcane":            # arkána udeří: šumová rána rozezní velké neharmonické těleso, zázněje, třpytivý dojezd
        n = n_of(r.uniform(1.8, 2.3))
        base = r.uniform(150, 280)
        gong = ring_noise(r, n, base, base * r.uniform(14, 22), 13, r.uniform(28, 42), -r.uniform(1.0, 3.0))
        gong = gong * adsr(n, 0.003, r.uniform(0.3, 0.6), release=0.6) * (1 + 0.3 * wander(n, r, r.uniform(0.04, 0.09))).clip(0.4, 1.7)
        wash = nb(r, 0.6, 800, 9000, 0.001, r.uniform(0.04, 0.09), -1)
        return layer((u(nb(r, 0.4, 85, 380, 0.004, r.uniform(0.05, 0.08), -1.5)), 0, 0.5 * lvl(r, 3)), (u(nb(r, 0.15, 250, 1800, 0.0015, 0.02, -2)), 0, 0.5),
                     (u(gong), 0, 0.8 * lvl(r)), (u(wash), 0, 0.55 * lvl(r)),
                     (u(glints(r, 0.9, lambda a: 90 * math.exp(-a / 0.3), 1500, 6000, (30.0, 70.0))), r.uniform(0.03, 0.1), 0.3 * lvl(r))), 0.004
    raise ValueError(e)


#: střední pásmo živlu pro drobné děje na holi (zrození a let střely): od Hz, do Hz
VOICE_BAND = {"fire": (330, 1600), "ice": (900, 3400), "lightning": (600, 3200), "wind": (400, 1900), "earth": (230, 950), "poison": (300, 1400),
              "shadow": (190, 850), "light": (450, 1200), "arcane": (480, 1900)}


def _matter(r, n: int, element: str) -> np.ndarray:
    """Krátký kus látky živlu bez obálky (světlo zpívá, arkána zvoní, ostatní se trhá podle svého)."""
    lo, hi = VOICE_BAND[element]
    if element == "light":
        return choir(r, n, r.uniform(430, 620), r.uniform(25, 45), partials=(1.0, 2.0, 3.0, 4.0))
    if element == "arcane":
        return ring_noise(r, n, lo, hi, 7, r.uniform(18, 30))
    if element == "lightning":
        return arc_buzz(r, n, r.uniform(110, 150), 0.14)
    grain = {"fire": 0.012, "ice": 0.004, "wind": 0.03, "earth": 0.007, "poison": 0.01, "shadow": 0.05}[element]
    return band_noise(n, r, lo, hi, -1.5) * np.clip(0.5 + 0.9 * wander(n, r, grain), 0.04, 2.2)


def flick(r, element: str = "light"):
    """Kouzlo se zrodí na špičce hole: drobný impulz (10–25 ms, 1–3 kHz) a tělo živlu (120–230 ms), které zhasne."""
    length = r.uniform(0.12, 0.23)
    n = n_of(length + 0.12)
    t = np.arange(n) / SR
    body_ = _matter(r, n, element) * np.minimum(1, t / 0.012) * np.exp(-np.maximum(t - length * 0.45, 0) / (length * 0.32)) * adsr(n, 0, 5, 1, 0.08)
    tip = {"shadow": (500, 1500), "earth": (700, 2200)}.get(element, (1000, 3000))
    fizz = band_noise(n, r, tip[0], tip[1] * 1.4, -1.5) * np.exp(-t / 0.05) * np.clip(0.2 + 1.2 * wander(n, r, 0.004), 0.0, 2.5) * np.minimum(1, t / 0.01)
    return layer((u(nb(r, 0.05, *tip, 0.0008, r.uniform(0.004, 0.009), -1.0)), 0, 1.0), (u(fizz) * adsr(n, 0, 5, 1, 0.1), 0.01, 0.4), (u(body_), 0.002, 0.95)), 0.004


def flight(r, element: str = "light"):
    """Střela kouzla letí (120–160 ms): vzduch s barvou živlu sílí, zjasňuje se a těsně před cílem utichne."""
    length = r.uniform(0.12, 0.16)
    n = n_of(length + 0.05)
    t = np.arange(n) / SR
    top = length * r.uniform(0.5, 0.85)
    env = np.interp(t, [0, top, length, length + 0.05], [0.08, 1.0, 0.3, 0.0]) ** r.uniform(0.9, 1.8) * np.clip(0.75 + 0.5 * wander(n, r, 0.012), 0.2, 1.6)
    lo, hi = VOICE_BAND[element]
    rush = sweep_noise(r, length + 0.05, lo * r.uniform(0.9, 1.5), hi * r.uniform(0.9, 1.8), 1.3, -1.0)[:n]
    return settle(layer((u(pad_to(rush, n) * env), 0, 1.0), (u(_matter(r, n, element) * env), 0, 0.7 * lvl(r, 4))), 0.04), None


def thread(r):
    """Vlákno světla se napne mezi prsty (200–350 ms, 500–1500 Hz): měkký zpěvný náběh bez úderu, pak se ztratí."""
    length = r.uniform(0.24, 0.38)
    n = n_of(length + 0.2)
    t = np.arange(n) / SR
    env = np.interp(t, [0, length * 0.45, length, length + 0.2], [0, 1, 0.45, 0]) ** 1.3
    sing = choir(r, n, r.uniform(520, 680), r.uniform(16, 26), r.uniform(1.6, 2.4), (1.0, 1.5, 2.0, 2.5, 3.0))
    silk = band_noise(n, r, 700, 1700, -1.0) * np.clip(0.4 + 0.9 * wander(n, r, 0.014), 0.03, 2.0)       # tření vlákna o prsty
    return lowpass(layer((u(sing * env), 0, 1.0), (u(silk * env ** 1.5), r.uniform(0.03, 0.08), 0.8)), 3200, 2)[:n] * adsr(n, 0.0, 5.0, 1.0, 0.12), "rise"


def dissolve(r, length: float = 1.8):
    """Rozpad tvora v prach: tělo se rozdrolí po kusech (drť, která řídne), průvan ho odnese (vzdech, který stoupá
    a slábne) a poslední zrnka dopadnou na zem. Bez tónu a bez hlasu. Synchronizace = začátek rozpadu."""
    n = n_of(length + 0.5)
    t = np.arange(n) / SR
    crumble = crush(r, length * r.uniform(0.6, 0.95), 400, 5000, r.uniform(700, 1300), length * r.uniform(0.2, 0.4))
    k = n_of(length)
    sigh = sweep_noise(r, length, r.uniform(350, 600), r.uniform(3500, 6000), 1.0, -1.5) * np.sin(np.pi * np.arange(k) / k) ** r.uniform(0.6, 1.2)
    dust = bandpass(grain_field(n, r, 500 * np.exp(-t / (length * 0.6)) * np.clip(0.5 + 0.8 * wander(n, r, 0.15), 0.05, 2.0), 0.002, 1.4),
                    2500, 11000) * adsr(n, 0.05, 5.0, 1.0, 0.4)
    parts = [(u(crumble), 0.0, 0.9 * lvl(r)), (u(sigh), r.uniform(0.0, 0.15), 0.6 * lvl(r)), (u(dust), 0.02, 0.4 * lvl(r)),
             (u(chips(r, length, int(r.integers(6, 16)), 700, 5000, (3.0, 9.0), 0.9)), r.uniform(0.05, 0.2), 0.5 * lvl(r))]
    for _ in range(int(r.integers(1, 4))):                           # větší kusy odpadnou a žuchnou
        parts.append((u(thud(r, 0.8, r.uniform(0.02, 0.04), 100)), r.uniform(0.1, length * 0.8), r.uniform(0.25, 0.6)))
    return settle(layer(*parts), 0.15), "rise"


def _sparkle(r, element: str):
    """Třpyt: drobné jiskření kolem kouzla (asi 0,8 s), tvar podle živlu."""
    L = r.uniform(0.7, 0.95)
    n = n_of(L)
    c, w = r.uniform(0.18, 0.35), r.uniform(0.18, 0.28)
    env = _env(n, c, w) * adsr(n, 0.002, 1.0, 1.0, 0.15)
    at = lambda a: math.exp(-((a - c) / w) ** 2)
    e = element
    if e == "fire":
        x = crackles(r, L, r.uniform(200, 320), 0.2) * env + u(band_noise(n, r, 600, 4000, -3)) * env * 0.02
    elif e == "ice":             # ledové jehličky: drobné cinkání střepů a mrazivé praskání
        x = u(glints(r, L, lambda a: 70 * at(a), 2500, 9000, (25.0, 65.0), 0.0003)[:n]) + \
            u(bandpass(grain_field(n, r, 1200 * env, 0.0006), 3000, 11000)) * 0.5
    elif e == "lightning":       # zbytkové výboje: krátká zabzučení oblouku a jiskry
        x = u(arc_buzz(r, n, r.uniform(110, 170), 0.14) * np.clip(0.2 + 1.2 * wander(n, r, 0.05), 0.0, 1.6) ** 2) * env + u(_snaps(r, n, 180 * env)) * 0.5
    elif e == "wind":            # vírek: dechnutí vzduchu s chvěním
        x = band_noise(n, r, 1200, 8000, -1) * env * (0.6 + 0.5 * wander(n, r, 0.02)).clip(0.1, 1.6)
    elif e == "earth":           # kamínky: suché ťukání a sypání
        x = pad_to(grains(L, r, r.uniform(120, 180), (0.002, 0.008), 900, 6500, 1.5, at), n) + \
            u(bandpass(grain_field(n, r, 600 * env, 0.001), 800, 5000)) * 0.02
    elif e == "poison":          # bublinky a šumění
        x = u(bubbles(r, L, 70, 0.8, 4, at)[:n]) + u(highpass(grain_field(n, r, 1500 * env, 0.0007), 3500, 2)) * 0.35
    elif e == "shadow":          # šepot pozpátku: dechnutí, které se vtáhne zpět
        x = (breath(r, L, (350, 800), (1200, 2600))[:n] * env)[::-1]
        x = settle(u(lowpass(x, 3500)) + u(bandpass(grain_field(n, r, 300 * env, 0.004), 600, 3000))[::-1] * 0.3, 0.1)
    elif e == "light":           # třpyt: zrnka světla nad tichým sborem
        x = u(glints(r, L, lambda a: 80 * at(a), 2500, 8500)[:n]) + u(choir(r, n, r.uniform(500, 800), r.uniform(50, 80)) * env) * 0.6
    elif e == "arcane":          # jiskření arkány: drobná neharmonická cinknutí s šumem
        x = np.zeros(n + n_of(0.3))
        for a in np.sort(r.uniform(0, L, r.poisson(40 * L))):
            if r.random() > at(a):
                continue
            exc = nb(r, 0.006, 800, 9000, 0.0003, 0.001, 0.0)
            base = r.uniform(900, 3200)
            ting = modal(exc, inharmonic(r, base, base * 3.2, 5, (0.005, 0.016)), 0.12)
            place(x, add(u(ting), u(exc) * 0.4) * r.uniform(0.3, 1.0), int(a * SR))
        x = u(x) + pad_to(u(band_noise(n, r, 1500, 8000, -1) * env) * 0.12, len(x))
        x = x * adsr(len(x), 0.0, 5.0, 1.0, 0.2)
    else:
        raise ValueError(e)
    return x, None


def aura(r, element: str, seconds: float = 12.0) -> np.ndarray:
    """Trvalý zvuk živlu, který se nadechuje: síla se nepravidelně přelévá v řádu sekund a s ní i jas."""
    x = _aura(r, element, seconds)
    depth = {"poison": 0.3, "earth": 0.3, "lightning": 0.4, "fire": 0.25, "ice": 0.2}.get(element, 0.0)
    if not depth:
        return x
    swell = (1 + depth * wander(len(x), r, r.uniform(1.6, 2.4))).clip(0.25, 2.2)
    dark = lowpass(x, 1200, 1)
    return dark * swell + (x - dark) * swell ** 1.5


def _aura(r, element: str, seconds: float = 12.0) -> np.ndarray:
    """Trvalý zvuk živlu (aura, paprsek, štít, kanálování): ustálená textura bez začátku a konce (smyčka)."""
    n = n_of(seconds)
    slow = lambda depth=0.35, period=1.2: (1 + depth * wander(n, r, period)).clip(0.25, 1.9)
    e = element
    if e == "fire":
        rush = band_noise(n, r, 350, 3500, -2) * (0.5 + 0.5 * np.clip(0.5 + wander(n, r, 0.05), 0, 1))
        return u(flame(r, seconds, 1.5, 3.0)) * 0.6 + u(rush) * 0.3 + u(crackles(r, seconds, 25, 0.1)) * 0.5
    if e == "ice":
        x = u(band_noise(n, r, 2500, 10000, -0.5) * slow(0.4, 0.8)) * 0.3 + \
            u(bandpass(grain_field(n, r, 500 * slow(0.6, 0.5), 0.0008), 2500, 11000)) * 0.8
        for _ in range(int(seconds * 1.5)):
            place(x, u(ice_creak(r, r.uniform(0.08, 0.25))) * r.uniform(0.15, 0.5), int(r.uniform(0, seconds - 0.3) * SR))
        return x
    if e == "lightning":
        return u(arc_buzz(r, n, r.uniform(95, 125) * slow(0.12, 0.4), 0.12) * slow(0.5, 0.15)) + u(_snaps(r, n, 40 * slow(0.8, 0.3))) * 0.5
    if e == "wind":
        gust = slow(0.5, 0.9)
        whistle = stft_filter(colored(n, r, 0), lambda tt, f: _bp(f, 900 + 350 * math.sin(tt * 0.9 + 1.0), 120))
        return u(band_noise(n, r, 150, 1200, -3) * gust) + u(band_noise(n, r, 1200, 7000, -2) * gust ** 2) * 0.4 + u(whistle * gust ** 2) * 0.12
    if e == "earth":
        grind = band_noise(n, r, 150, 1500, -2.5) * (0.6 + 0.6 * wander(n, r, 0.04)).clip(0.1, 1.8)
        return u(grind) * 0.8 + u(band_noise(n, r, 55, 240, -3, 3) * slow(0.4, 0.3)) * 0.5 + \
            u(pad_to(grains(seconds, r, 90, (0.002, 0.01), 400, 3500, 1.6), n)) * 0.5
    if e == "poison":
        return u(bubbles(r, seconds, int(seconds * 60), 1.5, 10)[:n]) + \
            u(highpass(grain_field(n, r, 1800 * slow(0.5, 0.4), 0.0007), 3000, 2)) * 0.35 + \
            u(band_noise(n, r, 150, 800, -3) * (0.5 + 0.7 * wander(n, r, 0.05)).clip(0.05, 1.8)) * 0.3
    if e == "shadow":
        swell = (0.55 + 0.45 * np.sin(2 * math.pi * np.cumsum((0.28 * slow(0.3, 2.0))) / SR)) ** 1.5      # dýchání
        return u(breath(r, seconds) * swell) + u(band_noise(n, r, 70, 320, -3) * slow(0.4, 0.5)) * 0.4
    if e == "light":
        return u(choir(r, n, r.uniform(320, 480), 80.0) * slow(0.3, 1.5)) + u(glints(r, seconds, 14, 2500, 8500)[:n]) * 0.4
    if e == "arcane":            # žije: dvě tělesa se pomalu rozlaďují proti sobě, barva se přelévá, občas zajiskří
        a = ring_noise(r, n, r.uniform(180, 320), r.uniform(2800, 4200), 6, 45.0, 3.0 * math.sin(r.uniform(0, 6)))
        b = ring_noise(r, n, r.uniform(240, 420), r.uniform(3200, 5200), 6, 38.0, -4.0 * math.sin(r.uniform(0, 6)))
        cross = 0.5 + 0.5 * np.sin(2 * math.pi * np.cumsum(r.uniform(0.1, 0.25) * slow(0.4, 3.0)) / SR)
        hum = u(a) * cross + u(b) * (1 - cross)
        t = np.arange(n) / SR
        swing = stft_filter(hum, lambda tt, f: 1 / (1 + (f / (1400 * 2 ** (0.9 * math.sin(tt * 0.9 + 1.0) + 0.5 * float(np.interp(tt, t, cross))))) ** 2))
        out = u(swing * slow(0.4, 0.6)) + u(band_noise(n, r, 1200, 8000, -1.5) * slow(0.4, 0.6)) * 0.1
        for _ in range(r.poisson(seconds * 0.5)):
            sp, _s = sparkle(r, "arcane")
            place(out, u(sp) * r.uniform(0.15, 0.4), int(r.uniform(0, max(0.1, seconds - 1.5)) * SR))
        return out
    raise ValueError(e)

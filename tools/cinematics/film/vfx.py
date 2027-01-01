"""Hotové filmové efekty: scéna je jen umístí a spustí.

Všechno stojí na částicích s kresleným tvarem (fx.Soft), měkkých stuhách (fx.Trails) a kouscích geometrie (střepy,
krystaly, kameny). Efekt se postaví jednou v build() a pak už běží sám – stav se počítá v tick(), který Stage volá
každý snímek. Náhoda je stálá (seed), film vyjde pokaždé stejně. Efekty, které jsou slyšet, hlásí událost pro zvuk
(stage.emit) s časem vrcholu.

Zásady, které drží efekty pohromadě se světem z hranatých plošek:
  * hmota (kouř, prach, pára, mraky) jsou kreslené chomáče s čitelným obrysem (tvary puff a chunk), ne rozmazané koule;
    měkké zůstává jen světlo (záře, paprsky, mlha);
  * každý efekt má příčinu a zdroj: kouzlo se nabije u hole, letí a dopadne (Bolt), šplouchne to, co do vody spadlo,
    prach se zvedne pod nohou, která došlápla;
  * světla efektů svítí na okolí měkce (kit.FilmLight) – žádné kotouče na zemi.

Trvalé efekty (běží od začátku filmu, už rozhořelé):
  Fire(st, at, size, kind="campfire"|"torch"|"brazier"|"candle")  oheň s jádrem, jazyky, kouřem, uhlíky a světlem
  Smoke(st, at | [body], rate, size, color, wind)                  kouř z komínů a ohnišť
  Motes(st, center, extent, kind="dust"|"pollen"|"fireflies"|"magic")  prach ve světle, pyl, světlušky
  Leaves(st, center, extent), Snow(st, …), Rain(st, …)             padající listí, sníh, déšť
  GroundFog(st, center, extent), GodRays(st, at, toward, …)        mlha při zemi, snopy světla korunami
  Ripples(st, surface | body)                                       kroužky na hladině (jen tam, kde je voda)
Jednorázové (time=… ve stavbě, nebo fire() přímo z frame):
  Bolt(st, element).cast(actor, target, time)   střela živlu: nabití u hole → let s ocasem → dopad (Impact)
  Impact(st, element, at, time)          dopad/výbuch živlu: fire, ice, lightning, wind, earth, poison, shadow,
                                         light, arcane – vrcholí v čase time a hlásí "impact" (u větru "whoosh")
  Charge(st, element)                    kouzlo se nabíjí v dlani nebo u hole (amount 0..1 každý snímek), hlásí "cast"
  Sparks(st).burst(at, …), Dust(st).puff(at) / .burst(at) / .follow(actor)
  Shockwave(st).fire(at, radius), Splash(st).fire(at), Flash(st, at).fire(), Lightning(st).strike(a, b, time)
Pomůcka: Surface(st, center, radius) – výška země a maska hladiny kolem místa (déšť, kroužky, šplouchnutí, mlha).
"""
from __future__ import annotations

import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from . import kit
from .fx import Glow, Soft, Trails, jagged
from .motion import CAST_PEAK, GESTURES
from .timeline import clamp, noise, rand

V = Vector
TAU = math.tau

#: Barvy živlů (z palety): jádro, tělo, okraj.
ELEMENT_COLORS = {
    "fire": ("white", "amber", "red"), "ice": ("white", "ice", "cyan"), "lightning": ("white", "ice", "sky"),
    "wind": ("white", "mint", "teal"), "earth": ("peach", "tan", "rust"), "poison": ("glow", "lime", "moss"),
    "shadow": ("pink", "violet", "plum"), "light": ("white", "cream", "yellow"), "arcane": ("white", "pink", "orchid"),
}
FIRE = [(0.0, "white", 1.5), (0.15, "yellow", 1.3), (0.4, "amber", 1.1), (0.7, "orange", 0.9), (1.0, "red", 0.6)]
EMBERS = [(0.0, "yellow", 1.6), (0.4, "amber", 1.3), (0.8, "orange", 1.0), (1.0, "red", 0.6)]
#: Kouř: u zdroje tmavý, cestou světlá a řídne. Neutrální šedá (šedé z palety jdou do fialova).
SMOKE = [(0.0, (0.03, 0.028, 0.03)), (0.3, (0.1, 0.097, 0.1)), (1.0, (0.33, 0.325, 0.335))]
#: Kouř ohniště a komína: těsně nad plamenem tmavý a teplý, pak čistě šedý a čím výš, tím světlejší.
COLUMN = [(0.0, (0.12, 0.08, 0.06)), (0.07, (0.15, 0.145, 0.14)), (0.3, (0.34, 0.34, 0.35)), (1.0, (0.62, 0.62, 0.64))]


def _v(x) -> Vector:
    return V(tuple(x))


def _np(x) -> np.ndarray:
    return np.array(tuple(x), np.float32)


def _col(name, alpha: float = 1.0) -> np.ndarray:
    return np.array(kit.col(name, alpha), np.float32)


class Effect:
    """Základ efektu. Do seznamu tickerů se zapíše dřív než jeho částice, aby se nové částice vykreslily hned."""

    def __init__(self, st: kit.Stage) -> None:
        self.st = st
        self.strength = 1.0
        self.visible = True
        st.tickers.append(self)

    def tick(self, st: kit.Stage) -> None:
        pass


def _lamp(st, at, color, radius: float, shadow: bool = False):
    """Světlo efektu: zhasnuté, bez stínu (záblesky a kouzla stín nepotřebují a stíny světel jsou drahé)."""
    lamp = st.lamp(tuple(at), color, 0.0, radius=radius)
    lamp.data.use_shadow = shadow
    return lamp


def _rate(acc: float, rate: float, dt: float) -> tuple[int, float]:
    """Kolik částic vypustit při dané rychlosti (za vteřinu), se zlomky přenesenými do dalšího snímku."""
    acc += rate * dt
    n = int(acc)
    return n, acc - n


def _flicker(t: float, seed: int, amount: float = 1.0) -> float:
    """Mihotání plamene: rychlé neklidné kolísání kolem 1."""
    return 1.0 + amount * (0.22 * noise(t * 7.0, seed) + 0.12 * noise(t * 17.0, seed + 1) + 0.06 * noise(t * 31.0, seed + 2))


def _pixels(st, points: np.ndarray, pixels: float) -> np.ndarray:
    """Šířka ve světě, která v daných bodech vyjde na obraze na daný počet pixelů (blesk je stejně silný blízko
    i daleko)."""
    cam = _np(st.cam.matrix_world.translation)
    fwd = _np(st.camera_axes()[2])
    depth = np.maximum((np.asarray(points, np.float32) - cam) @ fwd, 0.3)
    return pixels * depth * 2.0 * math.tan(st.cam.data.angle * 0.5) / st.scene.render.resolution_x


# ======================================================================================================
# Země a hladina
# ======================================================================================================

_GROUND = ("FILMWORLD", "FILMWATER", "ground")


def _is_water(obj) -> bool:
    if obj.name.startswith("FILMWATER") or obj.name.startswith("water"):
        return True
    mats = obj.data.materials if obj.type == "MESH" else ()
    return bool(mats) and mats[0] is not None and mats[0].name.startswith("FilmWater")


def ground_ray(st, x: float, y: float, default: float = 0.0, graph=None) -> tuple[float, bool]:
    """Výška terénu nebo hladiny pod bodem x, y a zda je tam voda – stromy, keře, kameny a postavy se přeskočí."""
    graph = graph or bpy.context.evaluated_depsgraph_get()
    origin = Vector((x, y, 2000.0))
    for _ in range(12):
        hit, loc, _n, _i, obj, _m = st.scene.ray_cast(graph, origin, Vector((0, 0, -1)))
        if not hit:
            return default, False
        water = _is_water(obj)
        if water or obj.name.startswith(_GROUND):
            return loc.z, water
        origin = loc - Vector((0, 0, 0.01))
    return default, False


class Surface:
    """Výška země a maska hladiny v okolí bodu, změřené jednou při stavbě scény (paprsky shora na mřížce).

    Efekty podle ní pokládají věci na terén a poznají, kde je voda: kroužky a šplouchnutí se kreslí jen na hladině,
    kapky deště dopadají na skutečný povrch, mlha kopíruje terén.
      height(x, y) → výška země nebo hladiny,   wet(x, y) → 0..1 (1 = voda, k břehu plynule klesá),
      level = výška hladiny (None, když tu voda není),   water_points() → body hladiny dál od břehu (N×3).
    center = střed, radius = polovina strany čtverce, step = krok mřížky v metrech (u tůně 0,25, jinak stačí 0,5)."""

    def __init__(self, st, center, radius: float = 12.0, step: float = 0.5) -> None:
        graph = bpy.context.evaluated_depsgraph_get()
        n = int(2 * radius / step) + 1
        self.x0, self.y0, self.step, self.n = center[0] - radius, center[1] - radius, step, n
        z = np.zeros((n, n), np.float32)
        wet = np.zeros((n, n), np.float32)
        base = center[2] if len(center) > 2 else 0.0
        for j in range(n):
            for i in range(n):
                z[j, i], wet[j, i] = ground_ray(st, self.x0 + i * step, self.y0 + j * step, base, graph)
        self.z, self.mask = z, wet
        self.level = float(np.median(z[wet > 0.5])) if (wet > 0.5).any() else None

    def _sample(self, grid: np.ndarray, x, y) -> np.ndarray:
        fx = np.clip((np.asarray(x, np.float32) - self.x0) / self.step, 0, self.n - 1.001)
        fy = np.clip((np.asarray(y, np.float32) - self.y0) / self.step, 0, self.n - 1.001)
        i, j = fx.astype(np.int32), fy.astype(np.int32)
        u, w = fx - i, fy - j
        return (grid[j, i] * (1 - u) + grid[j, i + 1] * u) * (1 - w) + (grid[j + 1, i] * (1 - u) + grid[j + 1, i + 1] * u) * w

    def height(self, x, y):
        return self._sample(self.z, x, y)

    def wet(self, x, y):
        return np.clip(self._sample(self.mask, x, y) * 2.0 - 1.0, 0.0, 1.0)

    def at(self, x: float, y: float, lift: float = 0.0) -> Vector:
        """Bod na zemi (nebo hladině) pod x, y."""
        return V((x, y, float(self.height(x, y)) + lift))

    def water_points(self, margin: int = 1) -> np.ndarray:
        inside = self.mask > 0.5
        for _ in range(margin):
            grown = inside.copy()
            grown[1:, :] &= inside[:-1, :]
            grown[:-1, :] &= inside[1:, :]
            grown[:, 1:] &= inside[:, :-1]
            grown[:, :-1] &= inside[:, 1:]
            inside = grown
        j, i = np.nonzero(inside)
        return np.stack([self.x0 + i * self.step, self.y0 + j * self.step, self.z[j, i]], axis=1).astype(np.float32)


# ======================================================================================================
# Oheň a kouř
# ======================================================================================================

class Fire(Effect):
    """Kreslený oheň: jeden vedoucí jazyk s jasným jádrem, kolem něj pár menších, které každý po svém rostou
    a utrhnou se, nad nimi stoupají plamínky, uhlíky a vrstvy kouře, na okolí svítí mihotavé světlo.
    Hoří už od prvního snímku.

    kind: campfire (táborák, plamen ~1 m), torch (pochodeň: úzký vysoký plamen), brazier (žárovnice), candle (svíčka).
    size násobí rozměr. light = bodové světlo, které mihotá s plamenem (.lamp), power = jeho síla, pit = ohniště
    (polena a kruh kamenů; jen táborák a žárovnice). Vlastnosti at, strength (0 = uhasne) jde měnit každý snímek;
    wind = vítr ohýbá plameny a odnáší kouř."""

    #: druh: šířka a výška hlavního jazyka (m), jazyky (posun do strany v šířkách, výška, šířka), kouř, uhlíky, světlo
    KINDS = {
        "campfire": (0.27, 1.05, ((0.0, 1.0, 1.0), (-0.85, 0.6, 0.78), (0.9, 0.52, 0.72), (-0.35, 0.4, 0.62),
                                  (0.45, 0.36, 0.6)), True, True, 1.0),
        "torch": (0.085, 0.44, ((0.0, 1.0, 1.0), (0.4, 0.5, 0.65)), True, True, 0.3),
        "brazier": (0.18, 0.62, ((0.0, 1.0, 1.0), (-0.8, 0.6, 0.78), (0.8, 0.52, 0.72)), True, True, 0.55),
        "candle": (0.022, 0.09, ((0.0, 1.0, 1.0),), False, False, 0.035),
    }
    #: vrstvy jazyka od vnější: barva, šířka, výška, posun ke kameře (m)
    LAYERS = (("red", 1.0, 1.0, 0.0), ("orange", 0.8, 0.84, 0.02), ("amber", 0.58, 0.62, 0.04), ("yellow", 0.36, 0.4, 0.06))

    def __init__(self, st, at, size: float = 1.0, kind: str = "campfire", light: bool = True, power: float = 1.0,
                 smoke: bool | None = None, embers: bool | None = None, wind=(0.0, 0.0, 0.0), pit: bool = True,
                 seed: int = 0) -> None:
        super().__init__(st)
        width, height, tongues, has_smoke, has_embers, glow = self.KINDS[kind]
        self.at, self.kind, self.seed, self.size = _v(at), kind, seed, size
        self.width, self.height, self.tongues, self.wind = width * size, height * size, tongues, _np(wind)
        self.glow_size = glow * size
        h = self.height
        n = len(tongues) * len(self.LAYERS)
        self.flame = Soft(st, n, "flame", "mix", manual=True, stretch=1.0, near=0.3, max_screen=0.6, seed=seed,
                          name="fire_tongues")
        self.flame.seed_of[:] = np.random.default_rng(seed + 5).random(n)
        self.core = Soft(st, len(tongues), "flame", "add", manual=True, stretch=1.0, near=0.3, max_screen=0.6,
                         seed=seed + 1, name="fire_core")
        # utržené plamínky: vyletí ze špičky jazyka, zúží se a zhasnou
        self.licks = Soft(st, 60, "flame", "mix", size=[(0, 1.0), (0.5, 0.6), (1, 0.12)], alpha=[(0, 1), (0.5, 0.9), (1, 0)],
                          colors=[(0, "amber"), (0.4, "orange"), (1.0, "red")], buoyancy=0.6, drag=3.0,
                          stretch=0.07, near=0.3, seed=seed + 2, name="fire_licks")
        # kouř: hustě vypouštěné malé chomáče, které se překrývají do souvislého sloupce; cestou rostou a řídnou
        self.smoke = Soft(st, 220, "puff", "lit", size=[(0, 0.6), (0.2, 1.0), (1, 4.2)],
                          alpha=[(0, 0), (0.025, 0.5), (0.35, 0.32), (0.7, 0.13), (1, 0)], colors=COLUMN,
                          buoyancy=0.35, drag=0.5, turbulence=0.14, spin=8, near=0.8, max_screen=0.3, seed=seed + 3,
                          name="fire_smoke") if (has_smoke if smoke is None else smoke) else None
        self.embers = Soft(st, 90, "glow", "add", size=[(0, 1.0), (1, 0.5)],
                           alpha=[(0, 0), (0.05, 1), (0.7, 0.8), (1, 0)], colors=EMBERS, buoyancy=0.9, drag=1.1,
                           turbulence=2.4, stretch=0.05, seed=seed + 4, name="fire_embers") \
            if (has_embers if embers is None else embers) else None
        self.glow = Glow(st, self.at, "amber", 0.0, 0.0)
        self.lamp = _lamp(st, self.at + V((0, 0, 0.5 * h)), kit.mix("orange", "amber", 0.4)[:3], 0.15 * h + 0.05, shadow=kind != "candle") \
            if light else None
        self.power = power
        self._acc = [0.0, 0.0]
        self._cycle = [None] * len(tongues)
        self._warm = False
        self.pit = _fire_pit(st, self.at, size, seed) if pit and kind in ("campfire", "brazier") else []
        # ohořelá země kolem ohniště: tmavý střed, kolem něj šedý popel s nepravidelným okrajem
        self.char = Soft(st, 5, "puff", "lit", facing="ground", manual=True, near=0.4, max_screen=4.0, name="fire_char") \
            if self.pit and kind == "campfire" else None
        if self.char is not None:
            rng = np.random.default_rng(seed + 77)
            angle = rng.uniform(0, TAU, 5)
            reach = np.array((0.0, 0.0, 0.42, 0.5, 0.46)) * size
            spots = np.stack([self.at.x + np.cos(angle) * reach, self.at.y + np.sin(angle) * reach,
                              self.at.z + 0.012 + 0.003 * np.arange(5)], axis=1).astype(np.float32)
            tones = np.array([(0.075, 0.062, 0.055, 0.6), (0.022, 0.018, 0.017, 0.85), (0.05, 0.042, 0.038, 0.5),
                              (0.06, 0.05, 0.045, 0.45), (0.03, 0.025, 0.023, 0.5)], np.float32)
            self.char.show(spots, np.array((1.02, 0.72, 0.42, 0.36, 0.4), np.float32) * size, tones)
            self.char.seed_of[:], self.char.rot[:] = rng.random(5), angle

    def _shape(self, t: float) -> list:
        """Jazyky v čase t: (posun do strany, výška, šířka, náklon, číslo cyklu). Každý jazyk roste, na vrcholu se
        utrhne a spadne zpět – výška ohně se proto pořád mění a špičky se střídají."""
        out = []
        for i, (dx, tall, wide) in enumerate(self.tongues):
            cyc = t * (1.25 + 0.7 * rand(i, self.seed + 40)) + rand(i, self.seed + 41)
            k = math.floor(cyc)
            x = cyc - k
            grow = 0.58 + 0.42 * (x / 0.78) ** 0.7 if x < 0.78 else 1.0 - 0.42 * ((x - 0.78) / 0.22) ** 1.5
            peak = 0.74 + 0.26 * rand(k * 13 + i, self.seed + 42)
            high = tall * peak * grow * (1.0 + 0.07 * noise(t * 11.0 + i * 5.0, self.seed + 43))
            lean = 0.16 * noise(t * 2.1 + i * 7.0, self.seed + 44) + 0.06 * noise(t * 6.7 + i * 3.0, self.seed + 45)
            out.append((dx, high, wide * (1.08 - 0.16 * grow), lean, k, x))
        return out

    def _emit(self, t: float, dt: float, shape=None) -> None:
        h, w, base, k = self.height, self.width, _np(self.at), self.strength
        wind = self.wind
        if self.smoke is not None:
            n, self._acc[0] = _rate(self._acc[0], (14.0 + 14.0 * (h > 0.6)) * k, dt)
            if n:
                self.smoke.emit(n, base + np.array((0, 0, 0.72 * h), np.float32),
                                velocity=(wind[0] * 0.4, wind[1] * 0.4, 0.75 + 0.35 * h), speed=0.05,
                                size=0.12 * h + 0.03, life=3.8 + 1.4 * (h > 0.6), jitter=0.035 * h, variety=0.25)
        if self.embers is not None:
            n, self._acc[1] = _rate(self._acc[1], (3.0 + 9.0 * max(0.0, noise(t * 1.3, self.seed + 5))) * k * min(1.0, h + 0.3), dt)
            if n:
                self.embers.emit(n, base + np.array((0, 0, 0.5 * h), np.float32),
                                 velocity=(wind[0] * 0.5, wind[1] * 0.5, 1.0 * h + 0.5), speed=0.5, size=0.01 + 0.007 * h,
                                 life=1.5, jitter=0.5 * w, variety=0.6)

    def _meander(self, t: float, dt: float) -> None:
        """Sloupec kouře se vlní jako celek: boční posun závisí jen na výšce a čase, takže sousední chomáče jdou
        spolu (žádné cukání jednotlivých chomáčů do stran) a vítr ho nahoře odnáší víc než u ohně."""
        smoke = self.smoke
        if smoke is None:
            return
        live = smoke.age < smoke.life
        if not live.any():
            return
        z = smoke.pos[live, 2] - self.at.z
        reach = np.clip(z / 1.5, 0.0, 1.5) * dt
        smoke.pos[live, 0] += (0.2 * np.sin(z * 0.9 - t * 0.8 + self.seed) + self.wind[0] * 0.25) * reach
        smoke.pos[live, 1] += (0.2 * np.cos(z * 0.7 - t * 0.6 + self.seed * 2.0) + self.wind[1] * 0.25) * reach

    def tick(self, st) -> None:
        for layer in (self.licks, self.smoke, self.embers):
            if layer is not None:
                layer.wind = self.wind * (0.35 if layer is self.smoke else 0.4)
                layer.visible = self.visible            # skrytý oheň hoří dál (nezačne pak od nuly), jen není vidět
        if not self._warm:                              # předběhnout: na začátku filmu už kouř stoupá
            self._warm = True
            dt = 1.0 / st.fps
            for k in range(int(5.5 * st.fps)):
                t = -5.5 + k * dt
                self._emit(t, dt)
                self._meander(t, dt)
                for layer in (self.smoke, self.embers):
                    if layer is not None:
                        layer.step(dt, t)
        t, s, h, w = st.time, self.strength, self.height, self.width
        self._emit(t, st.dt)
        self._meander(t, st.dt)
        right, _up, fwd = st.camera_axes()
        side = _np(V((right.x, right.y, 0.0)).normalized())
        to_cam = -_np(fwd)
        up = np.array((0, 0, 1), np.float32)
        base = _np(self.at) + up * 0.04 * h
        bend = float(np.clip(self.wind[:2] @ side[:2], -3, 3)) * 0.12
        pos, size, vel, col, cpos, csize, cvel, ccol = [], [], [], [], [], [], [], []
        for i, (dx, high, wide, lean, cycle, x) in enumerate(self._shape(t)):
            high, wide = high * h * (0.25 + 0.75 * s), wide * w * (0.5 + 0.5 * s)
            lean = max(-0.25, min(0.25, lean + bend))                   # jazyk se nikdy nepoloží na bok
            direction = up * math.cos(lean) + side * math.sin(lean)
            root = base + side * (dx * w) + to_cam * (0.03 * i)
            for name, kw, kh, shift in self.LAYERS:
                # jazyk je vždy vyšší než širší: jinak by se kreslil neprotažený, špičkou do strany
                half_w, half_h = wide * kw, max(1.25 * wide * kw, 0.5 * high * kh)
                pos.append(root + direction * half_h + to_cam * shift)
                size.append(half_w)
                vel.append(direction * (2.0 * (half_h - half_w) + 1e-3))
                col.append((*kit.col(name)[:3], 1.0 if s > 0.03 else 0.0))
            half_w, half_h = wide * 0.24, max(1.25 * wide * 0.24, 0.5 * high * 0.26)
            cpos.append(root + direction * half_h + to_cam * 0.08)
            csize.append(half_w)
            cvel.append(direction * (2.0 * (half_h - half_w) + 1e-3))
            ccol.append((*kit.col("white")[:3], 0.75 * s))
            if self._cycle[i] is not None and x >= 0.78 > self._cycle[i][1] and cycle == self._cycle[i][0] and s > 0.2:
                # jazyk dorostl: ze špičky se utrhne malý plamínek, hned se zúží a zhasne
                tip = root + direction * (high * 0.8)
                self.licks.emit(1, tip, velocity=tuple(direction * (0.8 * h + 0.3) + self.wind * 0.3),
                                speed=0.12 * h, spread=(1, 1, 0.2), size=wide * 0.2, life=0.24, jitter=wide * 0.12,
                                variety=0.3)
            self._cycle[i] = (cycle, x)
        fl = self.flame
        fl.show(np.array(pos, np.float32), np.array(size, np.float32), np.array(col, np.float32))
        fl.vel[:len(vel)] = vel
        fl.phase[:] = (t * 0.55 + fl.seed_of * 3.0) % 8.0
        fl.visible = self.visible
        co = self.core
        co.show(np.array(cpos, np.float32), np.array(csize, np.float32), np.array(ccol, np.float32))
        co.vel[:len(cvel)] = cvel
        co.phase[:] = (t * 0.55) % 8.0
        co.visible = self.visible
        for part in self.pit:
            part.hide_render = not self.visible
        if self.char is not None:
            self.char.visible = self.visible
        f = _flicker(t, self.seed)
        self.glow.at = self.at + V((0, 0, 0.42 * h))
        self.glow.size = (0.55 * h + 0.12) * (0.92 + 0.08 * f) * (0.4 + 0.6 * s)
        # ve dne oheň okolí skoro nebarví (slunce ho přesvítí), v noci je hlavním světlem
        day = st.day_level()
        self.glow.power = 0.17 * f * s * (1.0 if self.visible else 0.0) * (1.0 - 0.6 * day)
        if self.lamp is not None:
            sway = V((noise(t * 3.1, self.seed + 7), noise(t * 2.7, self.seed + 8), 0)) * 0.06 * h
            self.lamp.location = self.at + V((0, 0, 0.5 * h + 0.1)) + sway
            self.lamp.data.energy = 165.0 * self.power * (h ** 1.2 + 0.06) * f * s * self.visible * (1.0 - 0.8 * day)


def log_mesh(name: str, length: float, radius: float, colors=("bark", "umber", "bark", "clay")):
    """Poleno: šestiboký hranol podél osy X, čela světlejší (dřevo)."""
    verts, faces = [], []
    for end in (-0.5, 0.5):
        for k in range(6):
            a = k / 6 * TAU
            verts.append((end * length, math.cos(a) * radius, math.sin(a) * radius))
    faces = [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)] + [tuple(range(5, -1, -1)), tuple(range(6, 12))]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    _paint_faces(mesh, list(colors[:2]) * 3 + ["tan", "tan"])
    return mesh


def _fire_pit(st, at: Vector, size: float, seed: int) -> list:
    """Ohniště: polena zkřížená do stříšky a kruh kamenů kolem."""
    rng = np.random.default_rng(seed + 300)
    parts = []
    for k in range(5):
        a = k / 5 * TAU + rng.normal() * 0.15
        obj = st.add("log", log_mesh(f"log{seed}_{k}", 0.75 * size, 0.06 * size), st.toon)
        obj.location = at + V((math.cos(a) * 0.2 * size, math.sin(a) * 0.2 * size, 0.1 * size))
        obj.rotation_euler = (0.0, math.radians(-28.0), a + math.pi)
        parts.append(obj)
    count = 10
    for k in range(count):
        a = k / count * TAU + rng.normal() * 0.08
        obj = st.add("stone", rock_mesh(f"pitstone{seed}_{k}", 0.12 * size, seed + k, ("slate", "dusk", "slate", "ash")),
                     st.toon)
        obj.location = at + V((math.cos(a) * 0.5 * size, math.sin(a) * 0.5 * size, 0.03 * size))
        obj.rotation_euler = (0.0, 0.0, float(rng.uniform(0, TAU)))
        parts.append(obj)
    return parts


class Smoke(Effect):
    """Kouř z komínů a ohnišť: kreslené chomáče stoupají, rostou, vítr je stáčí a nahoře se rozplynou. Už od začátku
    filmu.

    at = bod nebo seznam bodů (komíny), rate = chomáčů za vteřinu z každého zdroje (pod 8 se sloupec trhá na
    jednotlivé chomáče), color = barva z palety (nebo přechod; výchozí neutrální šedá), size = šířka sloupce
    u zdroje, rise = rychlost stoupání, opacity = krytí."""

    def __init__(self, st, at, rate: float = 10.0, size: float = 0.3, color=None, wind=(0.5, 0.2, 0.0),
                 rise: float = 0.8, life: float = 6.0, opacity: float = 0.55, seed: int = 0) -> None:
        super().__init__(st)
        one = isinstance(at, Vector) or (isinstance(at, (tuple, list)) and isinstance(at[0], (int, float)))
        self.sources = np.array([tuple(at)] if one else [tuple(p) for p in at], np.float32)
        self.rate, self.size, self.rise, self.life = rate, size, rise, life
        cap = int(len(self.sources) * rate * life * 1.2) + 16
        colors = COLUMN[1:] if color is None else ([color, kit.mix(color, "mist", 0.4)[:3]] if isinstance(color, str) else color)
        self.soft = Soft(st, cap, "puff", "lit", size=[(0, 0.5), (0.2, 1.0), (1, 3.2)],
                         alpha=[(0, 0), (0.06, opacity), (0.4, opacity * 0.7), (0.75, opacity * 0.3), (1, 0)],
                         colors=colors, buoyancy=0.2, drag=0.4, turbulence=0.14, spin=8, wind=wind, near=1.0,
                         max_screen=0.3, seed=seed, name="smoke")
        self._acc = np.zeros(len(self.sources))
        self._warm = False

    def _emit(self, dt: float) -> None:
        for i, src in enumerate(self.sources):
            n, self._acc[i] = _rate(self._acc[i], self.rate * self.strength, dt)
            if n:
                self.soft.emit(n, src, velocity=(0, 0, self.rise), speed=0.05, size=self.size * 0.5, life=self.life,
                               jitter=0.04, variety=0.3)

    def tick(self, st) -> None:
        if not self._warm:
            self._warm = True
            self.soft.warm(self.life, lambda t, dt: self._emit(dt), st.fps)
        self.soft.visible = self.visible
        self._emit(st.dt)


class Sparks(Effect):
    """Jiskry a žhavé uhlíky: jasné tečky protažené po směru letu, padají a dohasínají."""

    def __init__(self, st, colors=EMBERS, gravity: float = -6.0, count: int = 500, ground=None, seed: int = 0) -> None:
        super().__init__(st)
        self.soft = Soft(st, count, "glow", "add", size=[(0, 1.0), (1, 0.4)], alpha=[(0, 0), (0.04, 1), (0.6, 0.85), (1, 0)],
                         colors=colors, gravity=gravity, drag=1.0, stretch=0.045, ground=ground, bounce=0.35,
                         turbulence=0.8, seed=seed, name="sparks")

    def burst(self, at, n: int = 40, speed: float = 4.0, up: float = 1.5, size: float = 0.018, life: float = 0.9,
              colors=None) -> None:
        self.soft.emit(n, at, velocity=(0, 0, up), speed=speed, size=size, life=life, colors=colors, variety=0.6, power=1.4)


class Dust(Effect):
    """Prach od kroků a dopadů: hranaté chomáče (ladí s terénem z plošek), které se po zemi rozkutálejí do
    nepravidelných laloků, zpomalí, sednou a rozpadnou se.

    color = barva z palety (hlína pod nohama), ground = výška země (None = kde vznikly). shape "puff" (kreslený
    obláček), "chunk" (hranatý úlomek – drť, štěrk) nebo "smoke" (měkký závoj zvířeného prachu)."""

    def __init__(self, st, color="tan", ground=None, count: int = 400, shape: str = "puff", seed: int = 0) -> None:
        super().__init__(st)
        self.ground, self.seed = ground, seed
        self.soft = Soft(st, count, shape, "lit", size=[(0, 0.35), (0.2, 1.0), (1, 1.35)],
                         alpha=[(0, 0), (0.06, 0.6), (0.5, 0.45), (1, 0)],
                         colors=[(0, kit.mix(color, "cream", 0.3)[:3]), (0.4, kit.mix(color, "cream", 0.55)[:3]),
                                 (1.0, kit.mix(color, "white", 0.65)[:3])], gravity=-0.6,
                         drag=3.0, turbulence=0.3, spin=120, ground=ground, near=0.6, max_screen=0.2, seed=seed,
                         name="dust")
        self._follow: list = []
        self._seen = 0

    def puff(self, at, strength: float = 1.0, direction=None) -> None:
        """Obláček od kroku nebo došlapu: pár malých chomáčů odlétne od nohy (direction = kam, výchozí do stran)."""
        n = int(3 + 3 * strength)
        push = (0.0, 0.0, 0.0) if direction is None else tuple(_v(direction).normalized() * 0.7 * strength)
        self.soft.emit(n, at, velocity=(push[0], push[1], 0.5 * strength), speed=0.6 * strength, spread=(1, 1, 0.3),
                       size=0.07 + 0.05 * strength, life=0.9, jitter=(0.05, 0.05, 0.01), variety=0.5)

    def burst(self, at, radius: float = 0.4, strength: float = 1.0) -> None:
        """Prach od dopadu: několik nestejných laloků se vyvalí po zemi do stran (ne pravidelný prstenec), menší
        chomáče doletí dál, velké zůstanou u středu a zvednou se."""
        rng = self.soft.rng()
        at = _np(at)
        lobes = int(5 + 2 * strength)
        angles = np.sort(rng.uniform(0, TAU, lobes))
        for a in angles:
            reach = rng.uniform(0.45, 1.0)
            n = int(rng.integers(3, 6 + int(2 * strength)))
            for k in range(n):
                f = (k + rng.random()) / n                      # 0 u středu, 1 čelo laloku
                b = a + rng.normal() * 0.22
                out = np.array((math.cos(b), math.sin(b), 0.0), np.float32)
                speed = (1.2 + 4.2 * f) * reach * strength
                self.soft.emit(1, at + out * radius * rng.uniform(0.1, 0.9), velocity=tuple(out * speed + np.array(
                    (0, 0, (0.9 - 0.6 * f) * strength), np.float32)), speed=0.3, spread=(1, 1, 0.4),
                               size=(0.27 - 0.13 * f) * (0.6 + 0.4 * strength) * rng.uniform(0.7, 1.2),
                               life=1.5 - 0.5 * f + 0.4 * rng.random(), variety=0.2)
        self.soft.emit(int(4 + 3 * strength), at + np.array((0, 0, 0.12), np.float32), velocity=(0, 0, 0.9 * strength),
                       speed=0.5 * strength, spread=(1, 1, 0.5), size=0.28 * (0.6 + 0.4 * strength), life=1.8,
                       jitter=radius * 0.4, variety=0.4)

    def follow(self, actor, strength: float = 0.7) -> None:
        """Obláček pod nohou postavy pokaždé, když došlápne (puppet.Actor hlásí kroky; prach vznikne přesně v místě
        a čase došlapu a odlétne dozadu proti směru chůze)."""
        self._follow.append((actor, strength))

    def tick(self, st) -> None:
        events = st.events
        if self._seen > len(events):
            self._seen = 0
        for event in events[self._seen:]:
            if event.get("kind") != "step" or event.get("pos") is None:
                continue
            for actor, strength in self._follow:
                if event.get("actor") == actor.tag:
                    back = math.radians(actor.facing + 180.0)
                    power = strength * (0.5 + float(event.get("strength", 0.5)))
                    self.puff(V(event["pos"]) + V((0, 0, 0.03)), power, direction=(math.cos(back), math.sin(back), 0.0))
        self._seen = len(events)


# ======================================================================================================
# Vzduch: prach ve světle, světlušky, listí, sníh, déšť, mlha, paprsky
# ======================================================================================================

def _wrap(p: np.ndarray, center: np.ndarray, extent: np.ndarray) -> np.ndarray:
    """Body v nekonečně se opakujícím boxu kolem center (stálý déšť, sníh, listí bez začátku a konce)."""
    return center + np.mod(p - center + extent * 0.5, extent) - extent * 0.5


def _hash(a: np.ndarray, salt: float) -> np.ndarray:
    """Stálá náhoda 0..1 pro pole čísel (místa dopadů kapek, úskoky světlušek)."""
    return np.mod(np.sin(a * 12.9898 + salt * 78.233) * 43758.5453, 1.0).astype(np.float32)


class _Field(Effect):
    """Pole částic jako funkce času (bez simulace, bez rozjezdu): body v boxu kolem středu nebo kamery."""

    def __init__(self, st, count: int, center, extent, follow_camera: bool, seed: int, **soft) -> None:
        super().__init__(st)
        self.count, self.follow, self.seed = count, follow_camera, seed
        self.center, self.extent = _np(center if center is not None else (0, 0, 0)), _np(extent)
        rng = np.random.default_rng(seed + 991)
        self.r = rng.random((count, 6)).astype(np.float32)
        self.soft = Soft(st, count, manual=True, seed=seed, **soft)
        self.soft.seed_of[:] = self.r[:, 0]

    def middle(self, st) -> np.ndarray:
        if not self.follow:
            return self.center
        _, _, fwd = st.camera_axes()
        return _np(st.cam.matrix_world.translation + fwd * (self.extent[0] * 0.35)) + np.array(
            (0, 0, self.center[2]), np.float32)


class Motes(_Field):
    """Drobné částice ve vzduchu: kind = dust (prach v paprscích), pollen (pyl), fireflies (světlušky: poletují
    v úskocích, rozsvěcují se a zhasínají, každá má měkkou záři a pár z nich svítí na okolí – lights), magic
    (třpytivé jiskřičky). center/extent = box, kde se vznášejí."""

    KINDS = {"dust": (["cream", "peach", "white"], "soft", 0.016, 0.35, 0.15),
             "pollen": (["glow", "cream", "white"], "soft", 0.02, 0.5, 0.25),
             "fireflies": (["glow", "lime", "yellow", "glow"], "glow", 0.03, 2.2, 0.5),
             "magic": (["pink", "cyan", "white", "orchid"], "star", 0.07, 1.3, 0.4)}

    def __init__(self, st, center, extent=(12, 12, 3), count: int = 160, kind: str = "dust", lights: int = 0,
                 seed: int = 0) -> None:
        palette, shape, size, power, wander = self.KINDS[kind]
        super().__init__(st, count, center, extent, False, seed, shape=shape, blend="add", near=0.6, name=f"motes_{kind}")
        self.kind, self.size, self.power, self.wander = kind, size, power, wander
        table = np.array([kit.col(c) for c in palette], np.float32)
        self.colors = table[(self.r[:, 5] * len(table)).astype(int) % len(table)]
        self.halo = Soft(st, count, "soft", "add", manual=True, near=0.8, max_screen=0.2, name="firefly_halo") \
            if kind == "fireflies" else None
        self.lamps = [_lamp(st, self.center, "lime", 0.05) for _ in range(lights)]

    def tick(self, st) -> None:
        t, r = st.time, self.r
        p = self.center + (r[:, :3] - 0.5) * self.extent
        w = self.wander
        p = p + np.stack([np.sin(t * (0.21 + 0.3 * r[:, 3]) + r[:, 4] * 9) * w * 2,
                          np.sin(t * (0.17 + 0.3 * r[:, 4]) + r[:, 3] * 7) * w * 2,
                          np.sin(t * (0.23 + 0.2 * r[:, 5]) + r[:, 0] * 5) * w], axis=1).astype(np.float32)
        level = np.full(self.count, self.power, np.float32)
        size = self.size * (0.6 + 0.4 * r[:, 2])
        if self.kind == "fireflies":
            # úskoky: světluška chvíli visí na místě a pak rychle přeletí o kus dál
            cyc = t * (0.35 + 0.35 * r[:, 3]) + r[:, 4] * 7.0
            k = np.floor(cyc)
            x = cyc - k
            go = np.clip(x / 0.28, 0, 1)
            go = (go * go * (3 - 2 * go))[:, None]
            idx = np.arange(self.count, dtype=np.float32)

            def hop(kk):
                return np.stack([_hash(kk * 3.1 + idx, 1.0), _hash(kk * 5.3 + idx, 2.0), _hash(kk * 7.7 + idx, 3.0)],
                                axis=1) - 0.5

            p = p + (hop(k - 1) * (1 - go) + hop(k) * go) * np.array((2.4, 2.4, 0.9), np.float32)
            blink = np.clip(np.sin(t * (0.7 + 0.9 * r[:, 3]) + r[:, 4] * 20) * 1.5 + 0.1, 0, 1) ** 1.5
            level = level * blink * (0.5 + 0.8 * r[:, 1])
            size = self.size * (0.45 + 0.9 * r[:, 2] ** 2)
            hc = self.colors.copy()
            hc[:, 3] = 0.16 * level * self.strength
            self.halo.show(p, size * 3.6, hc)
            self.halo.visible = self.visible
        elif self.kind in ("dust", "magic"):
            level = level * (0.55 + 0.45 * np.sin(t * (1.5 + 2 * r[:, 3]) + r[:, 5] * 30))
        color = self.colors.copy()
        color[:, 3] = level * self.strength
        self.soft.visible = self.visible
        self.soft.show(p, size, color)
        self.soft.rot[:] = t * 0.5 + r[:, 0] * 6
        for i, lamp in enumerate(self.lamps):
            lamp.location = tuple(p[i])
            lamp.data.energy = 0.45 * float(level[i]) / self.power * self.strength * self.visible


class Leaves(_Field):
    """Padající listí: lístky různých tvarů se třepotají, točí a vítr je unáší. Box kolem center, nebo kolem kamery."""

    def __init__(self, st, center=None, extent=(16, 16, 7), count: int = 140, colors=("leaf", "lime", "gold", "amber", "moss"),
                 wind=(0.8, 0.3, 0.0), fall: float = 0.7, size: float = 0.06, seed: int = 0) -> None:
        super().__init__(st, count, center, extent, center is None, seed, shape="leaf", blend="lit", near=1.5,
                         max_screen=0.03, flutter=1.3, name="leaves")
        table = np.array([kit.col(c) for c in colors], np.float32)
        self.colors = table[(self.r[:, 5] * len(table)).astype(int) % len(table)]
        self.wind, self.fall, self.size = _np(wind), fall, size
        self.soft.param[:] = self.r[:, 2]                   # šířka lístku: každý jiný

    def tick(self, st) -> None:
        t, r = st.time, self.r
        mid = self.middle(st)
        drift = self.wind * t + np.array((0, 0, -self.fall), np.float32) * t * (0.7 + 0.6 * r[:, 3:4])
        sway = np.stack([np.sin(t * (1.3 + r[:, 4]) + r[:, 0] * 9), np.cos(t * (1.1 + r[:, 3]) + r[:, 1] * 9),
                         0.25 * np.sin(t * (2.1 + r[:, 5]) + r[:, 2] * 9)], axis=1).astype(np.float32) * 0.45
        p = _wrap(mid + (r[:, :3] - 0.5) * self.extent + drift + sway, mid, self.extent)
        color = self.colors.copy()
        color[:, 3] = self.strength
        self.soft.visible = self.visible
        self.soft.show(p, self.size * (0.6 + 0.6 * r[:, 2]), color)
        self.soft.rot[:] = r[:, 0] * TAU + t * (1.5 + 2.5 * r[:, 4]) * np.sign(r[:, 3] - 0.5)
        self.soft.age[:] = t * (0.6 + 0.8 * r[:, 1])        # třepotání: lístek se k divákovi natáčí plochou i hranou


class Snow(_Field):
    """Sněžení kolem kamery (nebo v boxu kolem center): husté vločky v celé hloubce záběru – vzadu drobné tečky,
    vpředu větší vločky, které padají rychleji a jsou lehce protažené pádem. Žádná vločka není na obraze větší než
    pár pixelů (u objektivu nevznikají rozmazané kotouče). Jsou nasvícené scénou: studeně bílé, jen těsně u ohně
    a pod lucernou zezlátnou. strength 0..1 = kolik vloček padá (sněžení začíná pár vločkami a houstne).

    count = počet vloček (7000 = husté sněžení, 3000 = řídké), size = velikost vločky v metrech, fall = rychlost pádu (m/s),
    pixels = (nejmenší, největší) poloměr vločky na obraze v pixelech."""

    def __init__(self, st, center=None, extent=(24, 24, 10), count: int = 7000, size: float = 0.022, fall: float = 0.9,
                 wind=(0.4, 0.15, 0.0), pixels=(0.9, 3.4), seed: int = 0) -> None:
        super().__init__(st, count, center, extent, center is None, seed, shape="soft", blend="lit", near=0.5,
                         stretch=0.02, name="snow")
        self.size, self.fall, self.wind, self.pixels = size, fall, _np(wind), pixels
        self.color = _col("white")
        self.color[:3] *= 2.8                               # i v noční tmě zůstane vločka světlá

    def tick(self, st) -> None:
        t, r = st.time, self.r
        mid = self.middle(st)
        speed = (0.7 + 0.6 * r[:, 3:4])
        fall = (self.wind + np.array((0, 0, -self.fall), np.float32)) * speed
        sway = np.stack([np.sin(t * (0.8 + r[:, 4]) + r[:, 0] * 9), np.cos(t * (0.7 + r[:, 3]) + r[:, 1] * 9),
                         np.zeros(self.count)], axis=1).astype(np.float32) * 0.25
        p = _wrap(mid + (r[:, :3] - 0.5) * self.extent + fall * t + sway, mid, self.extent)
        color = np.tile(self.color, (self.count, 1))
        color[:, 3] = (0.55 + 0.45 * r[:, 4]) * np.clip((self.strength - r[:, 5]) * 6.0, 0, 1)
        pixel = _pixels(st, p, 1.0)                         # kolik metrů je v místě vločky jeden pixel
        size = np.clip(self.size * (0.5 + 1.0 * r[:, 2] ** 2), pixel * self.pixels[0], pixel * self.pixels[1])
        self.soft.visible = self.visible
        self.soft.show(p, size.astype(np.float32), color)
        self.soft.vel[:] = fall


class Rain(_Field):
    """Déšť s hloubkou: blízké dlouhé čárky kolem kamery, v dálce závoje, které táhnou krajinou, na zemi drobná
    šplíchnutí tam, kde kapky dopadly, a na vodě kroužky.

    surface = vfx.Surface (kapky dopadají na skutečný terén a kroužky jsou jen na hladině), nebo ground = výška
    rovné země. speed = rychlost pádu, wind = šikmost deště, veils = počet závojů v dálce, strength 0..1 = hustota.
    Zatažené nebe (tmavší světlo, mlha) nastavuje scéna: place.daylight(0.6, haze=1.5), st.grade(...)."""

    def __init__(self, st, center=None, extent=(22, 22, 12), count: int = 2600, speed: float = 11.0, wind=(1.8, 0.6, 0.0),
                 surface=None, ground=None, splashes: int = 260, rings: int = 40, veils: int = 12, color="mist",
                 seed: int = 0) -> None:
        super().__init__(st, count, center, extent, center is None, seed, shape="soft", blend="mix", near=1.2,
                         stretch=0.05, name="rain")
        self.speed, self.wind, self.surface, self.ground = speed, _np(wind), surface, ground
        self.color = _col(color)
        has_floor = surface is not None or ground is not None
        self.splash = Soft(st, splashes, "soft", "mix", manual=True, near=0.8, name="rain_splash") \
            if has_floor and splashes else None
        self.spots = surface.water_points(1) if surface is not None else np.zeros((0, 3), np.float32)
        self.rings = Trails(st, rings * 26, "add", near=0.6, name="rain_rings") if len(self.spots) and rings else None
        self.ring_count = rings
        self.veils = Trails(st, veils * 9, "mix", near=4.0, name="rain_veils") if veils else None
        self.veil_count = veils
        self.rv = np.random.default_rng(seed + 17).random((max(veils, 1), 5)).astype(np.float32)

    def _floor(self, x, y):
        if self.surface is not None:
            return self.surface.height(x, y)
        return np.full(len(x), self.ground, np.float32)

    def tick(self, st) -> None:
        t, r, k = st.time, self.r, self.strength
        mid = self.middle(st)
        fall = self.wind + np.array((0, 0, -self.speed), np.float32)
        p = _wrap(mid + (r[:, :3] - 0.5) * self.extent + fall * t * (0.85 + 0.3 * r[:, 3:4]), mid, self.extent)
        color = np.tile(self.color, (self.count, 1))
        color[:, 3] = (0.3 + 0.45 * r[:, 4]) * np.clip((k - r[:, 5] * 0.85) * 8.0, 0, 1)
        self.soft.visible = self.visible
        self.soft.show(p, 0.004 + 0.006 * r[:, 2], color)
        self.soft.vel[:] = fall * (0.7 + 0.9 * r[:, 4:5])                   # různě dlouhé čárky
        cam = _np(st.cam.matrix_world.translation)
        if self.splash is not None:
            # šplíchnutí: bílá tečka vyskočí z místa dopadu a zmizí během pár snímků
            m = self.splash.count
            idx = np.arange(m, dtype=np.float32)
            cyc = t * 4.5 + self.r[:m, 3] * 10
            n = np.floor(cyc)
            ph = cyc - n
            x = mid[0] + (_hash(n * 1.7 + idx, 3.0) - 0.5) * self.extent[0] * 0.8
            y = mid[1] + (_hash(n * 2.3 + idx, 4.0) - 0.5) * self.extent[1] * 0.8
            z = self._floor(x, y) + 0.02 + 0.07 * np.sin(ph * math.pi)
            c = np.tile(_col("white"), (m, 1))
            c[:, 3] = (1 - ph) ** 1.5 * 0.75 * np.clip((k - self.r[:m, 5] * 0.85) * 8.0, 0, 1)
            self.splash.visible = self.visible
            self.splash.show(np.stack([x, y, z], axis=1).astype(np.float32), 0.012 + 0.03 * ph, c)
        if self.rings is not None:
            self.rings.clear()
            self.rings.visible = self.visible
            ice = _col("ice")
            for i in range(self.ring_count):
                cyc = t * 1.7 + rand(i, self.seed + 5) * 10
                n = math.floor(cyc)
                ph = cyc - n
                if rand(n * 31 + i, self.seed + 6) > k:
                    continue
                spot = self.spots[int(rand(n * 17 + i, self.seed + 7) * len(self.spots)) % len(self.spots)]
                at = (spot[0] + (rand(n * 3 + i, self.seed + 8) - 0.5) * 0.3, spot[1] + (rand(n * 5 + i, self.seed + 9) - 0.5) * 0.3,
                      spot[2] + 0.015)
                ice[3] = 0.6 * (1 - ph) ** 1.6 * min(1.0, ph * 10)
                self.rings.ring(at, 0.03 + 0.3 * ph, 0.022 + 0.02 * ph, ice, points=24, wobble=0.05, seed=i,
                                mask=self.surface.wet)
        if self.veils is not None:
            # závoje: široké šikmé pásy deště 16–45 m od kamery, táhnou po větru a střídají hustotu
            self.veils.clear()
            self.veils.visible = self.visible
            box = np.array((70.0, 70.0, 1.0), np.float32)
            slant = fall / self.speed
            for i in range(self.veil_count):
                rv = self.rv[i]
                base = _wrap(np.array((rv[0] * 70, rv[1] * 70, 0), np.float32) + self.wind * 3.0 * t, cam * np.array(
                    (1, 1, 0), np.float32), box)
                dist = float(np.linalg.norm(base[:2] - cam[:2]))
                show = clamp((dist - 12.0) / 6.0) * clamp((36.0 - dist) / 8.0)
                if show <= 0.01 or k <= 0.01:
                    continue
                if self.surface is not None or self.ground is not None:
                    foot = float(self._floor(base[:1], base[1:2])[0])
                else:
                    foot = float(mid[2]) - 2.0
                u = np.linspace(0, 1, 8)
                high = 13.0 + 6.0 * rv[2]
                pts = np.array((base[0], base[1], foot), np.float32) - np.outer((1 - u) * high / max(-slant[2], 0.2), slant)
                c = np.tile(self.color, (8, 1))
                c[:, 3] = (0.1 + 0.1 * rv[3]) * show * k * np.sin(np.clip(u * 1.15, 0, 1) * math.pi) ** 0.6 * (
                    0.7 + 0.3 * math.sin(t * 0.8 + rv[4] * 20))
                self.veils.line(pts, 3.0 + 5.0 * rv[4], c)


class GroundFog(_Field):
    """Mlha při zemi: dlouhé nízké cáry, které se pomalu valí po větru, převalují se a mění tvar. Drží se u země
    (do kolen až pasu, nikdy nezakryje stavbu) a je nasvícená scénou: měsíc ji postříbří, studená zůstává i v noci
    u ohně – teple se zbarví jen v okruhu asi dvou metrů od plamene nebo lucerny.
    center/extent = oblast (z = jak vysoko mlha nejvýš sahá), density = krytí, size = výška cáru, length = jeho
    délka, surface = vfx.Surface (mlha kopíruje terén)."""

    def __init__(self, st, center, extent=(30, 30, 0.7), count: int = 46, color=(0.62, 0.68, 0.78), density: float = 0.3,
                 size: float = 0.42, length: float = 4.5, wind=(0.3, 0.1, 0.0), surface=None, ground=None, seed: int = 0) -> None:
        super().__init__(st, count, center, extent, False, seed, shape="smoke", blend="lit", near=2.2, max_screen=1.6,
                         stretch=1.0, name="ground_fog")
        self.density, self.size, self.length, self.wind, self.surface = density, size, length, _np(wind), surface
        self.color = _col(color)
        self.floor = self.center[2] if ground is None else ground

    def tick(self, st) -> None:
        t, r, e = st.time, self.r, self.extent
        flat = np.array((1, 1, 0), np.float32)
        p = _wrap(self.center + (r[:, :3] - 0.5) * e * flat + self.wind * t * (0.6 + 0.8 * r[:, 3:4]), self.center,
                  e * np.array((1, 1, 100), np.float32))
        half_h = np.minimum(self.size * (0.6 + 0.7 * r[:, 3]), e[2] * 0.5)
        half_l = np.maximum(self.length * (0.5 + 0.9 * r[:, 4]), half_h)
        floor = self.surface.height(p[:, 0], p[:, 1]) if self.surface is not None else self.floor
        p[:, 2] = floor + half_h * 0.8 + (e[2] - 2.0 * half_h) * 0.6 * r[:, 2] ** 2       # většina cárů leží na zemi
        edge = np.minimum(e[0] * 0.5 - np.abs(p[:, 0] - self.center[0]), e[1] * 0.5 - np.abs(p[:, 1] - self.center[1]))
        color = np.tile(self.color, (self.count, 1))
        color[:, 3] = self.density * (0.6 + 0.4 * np.sin(t * 0.3 + r[:, 4] * 9)) * np.clip(edge / 3.0, 0, 1) * self.strength
        self.soft.visible = self.visible
        self.soft.show(p, half_h, color)
        wind = self.wind / (np.linalg.norm(self.wind) + 1e-6)
        along = wind * np.where(r[:, 5:6] > 0.5, 1.0, -1.0) + np.array((0, 0, 1), np.float32) * (r[:, 1:2] - 0.5) * 0.12
        self.soft.vel[:] = along * (2.0 * (half_l - half_h))[:, None]
        self.soft.phase[:] = (t * 0.07 + r[:, 0] * 5.0) % 8.0            # cár se pomalu převaluje (šum v tvaru)


class GodRays(Effect):
    """Snopy světla skrz koruny (okno, mraky): štíhlé rovnoběžné pruhy světla, ve kterých se třpytí prach. Každý snop
    padá mezerou mezi korunami, kterou slunce opravdu prosvítá (hledá se paprskem od země ke slunci: místo je osluněné
    a hned vedle ho koruna stíní). Rozsvěcí se teprve v korunách – nad nimi je světlo všude a snop vidět není, takže
    nikdy nezačíná v otevřeném nebi – a k zemi slábne do světlé skvrny. Je složený z několika vláken různé šířky,
    jejichž síla se nezávisle přelévá, jak se hýbou větve. Snopy stojí v prostoru na svém místě, takže je bližší
    stromy zakryjí – neleží přes popředí jako závoj.

    at = střed osvětleného místa na zemi, toward = odkud světlo jde (směr ke slunci; None = skutečné slunce scény),
    spread = šířka svazku na zemi, count = nejvýš kolik snopů, width = šířka snopu, color z palety, power = jas,
    surface = vfx.Surface (skvrny leží na terénu). length = největší délka snopu. occluders=False (okno, díra ve
    stropě): snopy se nehledají, začínají length nad zemí. Nejlíp vyniknou v protisvětle před lesem ve stínu; kamera
    ať se dívá zhruba 40–70° stranou od slunce, jinak se snopy zkrátí."""

    STRANDS = ((-0.3, 0.4), (0.1, 0.22), (0.42, 0.3))        # (posun, šířka) vláken v šířkách snopu
    STRAND_POWER = (0.7, 1.0, 0.55)

    def __init__(self, st, at, toward=None, length: float = 13.0, spread: float = 5.0, count: int = 6,
                 color="cream", power: float = 0.27, width: float = 0.5, motes: int = 140, pools: bool = True,
                 surface=None, occluders: bool = True, seed: int = 0) -> None:
        super().__init__(st)
        self.at, self.toward = _v(at), _v(toward).normalized() if toward is not None else None
        self.length, self.spread, self.count, self.power, self.width, self.seed = length, spread, count, power, width, seed
        self.color, self.surface, self.occluders = _col(color), surface, occluders
        self.trails = Trails(st, count * len(self.STRANDS) * 15, "add", near=1.5, name="godrays")
        self.pools = Soft(st, count, "soft", "add", facing="ground", manual=True, near=1.0, max_screen=1.0,
                          name="godray_pools") if pools else None
        self.dust = Soft(st, motes, "soft", "add", manual=True, near=0.7, name="godray_dust") if motes else None
        self.rm = np.random.default_rng(seed + 61).random((max(motes, 1), 5)).astype(np.float32)
        self.shafts = None      # (pata, kde snop svítí naplno, kde už není vidět, šířka) – hledají se při prvním snímku

    def _blocked(self, st, graph, origin: Vector):
        """Co stojí mezi bodem a sluncem: None = nic (osluněno), jinak vzdálenost k překážce (koruna, skála, zeď)."""
        start = origin.copy()
        for _ in range(6):
            hit, loc, _n, _i, obj, _m = st.scene.ray_cast(graph, start, self.toward, distance=self.length * 3.0)
            if not hit:
                return None
            if obj.visible_shadow and not obj.hide_render:      # částice a stuhy stín nevrhají: přeskočit
                return (loc - origin).length
            start = loc + self.toward * 0.02
        return None

    def _find(self, st) -> list:
        rng = np.random.default_rng(self.seed + 7)
        toward = self.toward
        side = toward.cross(V((0, 0, 1)))
        side = side.normalized() if side.length > 1e-3 else V((1, 0, 0))
        other = toward.cross(side).normalized()

        def spot():
            a, d = rng.uniform(0, TAU), math.sqrt(rng.random()) * self.spread * 0.5
            x, y = self.at.x + math.cos(a) * d, self.at.y + math.sin(a) * d
            z = float(self.surface.height(x, y)) if self.surface is not None else ground_ray(st, x, y, self.at.z)[0]
            return V((x, y, z + 0.05)), self.width * (0.55 + 0.9 * rng.random())

        found = []
        if self.occluders:
            graph = bpy.context.evaluated_depsgraph_get()
            for _ in range(self.count * 40):
                foot, w = spot()
                probe = foot + V((0, 0, 0.3))
                if self._blocked(st, graph, probe) is not None:
                    continue                                    # místo je ve stínu: snop sem nedopadne
                near = [self._blocked(st, graph, probe + (side * sx + other * sy) * gap)
                        for gap in (w, w + 0.8) for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                near = [d for d in near if d is not None and d > 1.2]
                if not near:
                    continue                                    # otevřené nebe: nic tu snop nevytváří
                full = min(float(np.percentile(near, 25)), self.length * 0.75)      # naplno pod korunami, které mezeru tvoří
                if all((foot - f).length > 0.9 * (w + fw) for _k, f, _r, _t, fw in found):
                    found.append((len(near), foot, full, min(self.length, full + 1.0), w))
            found.sort(key=lambda item: -item[0])
            found = found[:self.count]
        if len(found) < 2:                                      # nic nestíní (okno, mraky): snopy dané délky
            found = []
            for i in range(self.count):
                foot, w = spot()
                top = self.length * (0.8 + 0.4 * rand(i, self.seed + 3))
                found.append((0, foot, top * 0.75, top, w))
        return [(_np(foot), full, top, w) for _k, foot, full, top, w in found]

    @staticmethod
    def _profile(d, full, top):
        """Jas podél snopu (d = vzdálenost od země): v koruně se plynule rozsvítí, pod ní je nejsilnější, k zemi slábne."""
        a = np.clip((top - d) / np.maximum(top - full, 1e-3), 0, 1)
        return a * a * (3 - 2 * a) * (0.22 + 0.78 * np.clip(d / np.maximum(full, 1e-3), 0, 1) ** 0.8)

    def tick(self, st) -> None:
        self.trails.clear()
        for layer in (self.trails, self.pools, self.dust):
            if layer is not None:
                layer.visible = self.visible
        if not self.visible or self.strength <= 0:
            for layer in (self.pools, self.dust):
                if layer is not None:
                    layer.size[:] = 0
            return
        if self.toward is None:
            self.toward = st.sun_obj.rotation_euler.to_matrix() @ V((0.0, 0.0, 1.0))
        if self.shafts is None:
            self.shafts = self._find(st)
        t = st.time
        toward = _np(self.toward)
        across = np.cross(toward, _np(st.camera_axes()[2]))                 # napříč snopem v rovině obrazu
        across /= np.linalg.norm(across) + 1e-6
        feet, levels = [], []
        for i, (base, full, top, w) in enumerate(self.shafts):
            foot = base + across * (0.1 * noise(t * 0.4 + i * 5.3, self.seed + 6))
            # síla snopu se přelévá (větve se hýbou); každé vlákno se k tomu chvěje samo
            level = self.power * (0.35 + 0.65 * (0.5 + 0.5 * noise(t * 0.7 + i * 3.1, self.seed + 4))) * self.strength
            feet.append(foot), levels.append(level)
            d = np.linspace(top, 0.0, 14)
            prof = self._profile(d, full, top)
            for k, ((shift, wide), power) in enumerate(zip(self.STRANDS, self.STRAND_POWER)):
                own = 0.55 + 0.45 * noise(t * 1.1 + i * 2.3 + k * 7.7, self.seed + 8)
                pts = foot[None, :] + np.outer(d, toward) + across * (w * shift * (1.0 + 0.06 * d[:, None]))
                c = np.tile(self.color, (14, 1))
                c[:, 3] = level * power * own * prof
                self.trails.line(pts, w * wide * (1.15 - 0.02 * d), c)
        n = len(self.shafts)
        feet_a, level_a = np.array(feet, np.float32), np.array(levels, np.float32)
        full_a, top_a, wide_a = (np.array([item[k] for item in self.shafts], np.float32) for k in (1, 2, 3))
        if self.pools is not None:
            c = np.tile(self.color, (n, 1))
            c[:, 3] = level_a * 0.35
            self.pools.show(feet_a, wide_a * 1.1, c)
        if self.dust is not None:
            m, rm = self.dust.count, self.rm
            own = (rm[:, 0] * n).astype(int) % n
            d = np.mod(rm[:, 1] - t * 0.02 * (rm[:, 2] - 0.3), 1.0) * full_a[own] * 0.9 + 0.1
            deep = np.cross(toward, across)
            off = ((np.sin(t * (0.3 + 0.4 * rm[:, 3]) + rm[:, 4] * 30) * rm[:, 3])[:, None] * across
                   + (np.cos(t * (0.25 + 0.4 * rm[:, 4]) + rm[:, 3] * 30) * rm[:, 2])[:, None] * deep) * (wide_a[own] * 0.6)[:, None]
            p = feet_a[own] + d[:, None] * toward + off
            c = np.tile(self.color, (m, 1))
            twinkle = 0.45 + 0.55 * np.sin(t * (1.2 + 2.5 * rm[:, 2]) + rm[:, 4] * 40)
            c[:, 3] = level_a[own] * 3.4 * self._profile(d, full_a[own], top_a[own]) * np.clip(twinkle, 0, 1)
            self.dust.show(p.astype(np.float32), 0.008 + 0.012 * rm[:, 3], c)


class Ripples(Effect):
    """Kroužky na hladině (kapky, ryby, hmyz): na náhodných místech vody vznikají a rozbíhají se dvojice tenkých
    kroužků s nepravidelným obrysem. Kreslí se jen tam, kde je voda – u břehu kroužek zeslábne a skončí.

    surface = vfx.Surface místa (odtud místa i maska hladiny); bez ní spots = body hladiny (N×3). rate = jak často
    na jednom místě, size = kam až kroužek doběhne (m)."""

    def __init__(self, st, surface=None, spots=None, count: int = 14, rate: float = 0.3, size: float = 0.6,
                 color="ice", seed: int = 0) -> None:
        super().__init__(st)
        self.surface = surface
        self.spots = surface.water_points(2) if surface is not None and spots is None else np.asarray(spots, np.float32)
        if surface is not None and not len(self.spots):
            self.spots = surface.water_points(0)
        self.count, self.rate, self.size, self.seed = count, rate, size, seed
        self.color = _col(color)
        self.trails = Trails(st, count * 2 * 30, "add", near=0.5, name="ripples")

    def tick(self, st) -> None:
        self.trails.clear()
        self.trails.visible = self.visible
        if not len(self.spots):
            return
        mask = self.surface.wet if self.surface is not None else None
        c = self.color.copy()
        for i in range(self.count):
            cyc = st.time * self.rate * (0.7 + 0.6 * rand(i, self.seed + 3)) + (i * 0.618) % 1.0
            n = math.floor(cyc)
            ph = cyc - n
            spot = self.spots[int(rand(n * 977 + i, self.seed + 1) * len(self.spots)) % len(self.spots)]
            at = (spot[0], spot[1], spot[2] + 0.015)
            big = self.size * (0.6 + 0.6 * rand(n * 13 + i, self.seed + 2))
            for lag in (0.0, 0.22):
                x = (ph - lag) / (1 - lag)
                if x <= 0:
                    continue
                c[3] = 0.55 * (1 - x) ** 1.6 * min(1.0, x * 8) * self.strength * (1.0 - 0.4 * (lag > 0))
                self.trails.ring(at, 0.03 + big * x, 0.02 + 0.03 * x, c, points=28, wobble=0.06, seed=i + n, mask=mask)


# ======================================================================================================
# Jednorázové: záblesk, rázová vlna, šplouchnutí, blesk
# ======================================================================================================

class Flash(Effect):
    """Záblesk, který neschová děj: krátké silné světlo na okolí (plochy se rozsvítí a vrhnou stíny) a malá záře
    v místě události. Žádná bílá vrstva přes obraz.

    fire(t=None) nebo time=… ve stavbě; length = jak dlouho doznívá, power = síla světla, size = poloměr záře,
    screen = zesvětlení celého obrazu (výchozí 0 = žádné; nejvýš 0,2)."""

    def __init__(self, st, at, color="white", power: float = 1.0, size: float = 0.7, length: float = 0.4,
                 time: float | None = None, screen: float = 0.0, shadow: bool = True) -> None:
        super().__init__(st)
        self.at, self.color, self.power, self.size, self.length = _v(at), color, power, size, length
        self.time, self.screen = time, min(0.2, screen)
        self.glow = Glow(st, self.at, color, 0.0, 0.0)
        self.lamp = _lamp(st, self.at, color, 0.3, shadow=shadow)
        self.t0 = None

    def fire(self, at=None, t=None) -> None:
        if at is not None:
            self.at = _v(at)
        self.t0 = self.st.time if t is None else t

    def level(self, t: float) -> float:
        if self.t0 is None or t < self.t0:
            return 0.0
        x = (t - self.t0) / self.length
        return 0.0 if x >= 1 else (1 - x) ** 2.2 * min(1.0, (t - self.t0) * 60 + 0.4)

    def tick(self, st) -> None:
        if self.time is not None and self.t0 is None and st.time >= self.time:
            self.fire(t=self.time)
        w = self.level(st.time) * self.strength
        self.glow.at, self.glow.size, self.glow.power = self.at, self.size * (0.6 + 0.5 * w), 1.2 * w
        self.lamp.location = self.at
        self.lamp.data.energy = 3500.0 * self.power * w
        if self.screen > 0 and w > 0.01:
            current = 0.0 if st.fade_obj.hide_render else st.fade_mat.node_tree.nodes["alpha"].outputs[0].default_value
            if self.screen * w > current:
                st.fade(self.screen * w, self.color)


class Shockwave(Effect):
    """Rázová vlna: silný prstenec s nepravidelným obrysem se rozběhne po zemi, za ním slabší druhý, a oba
    vyblednou. fire(at, radius, color, time=None, length, power, thickness = tloušťka jako podíl poloměru)."""

    def __init__(self, st, color="white", blend: str = "add", count: int = 6) -> None:
        super().__init__(st)
        self.trails = Trails(st, count * 2 * 49, blend, near=0.5, name="shockwave")
        self.color, self.waves, self.count = color, [], count

    def fire(self, at, radius: float = 3.0, color=None, time: float | None = None, length: float = 0.6,
             power: float = 0.7, thickness: float = 0.13) -> None:
        self.waves.append((_v(at), radius, color or self.color, self.st.time if time is None else time, length, power,
                           thickness))

    def tick(self, st) -> None:
        self.trails.clear()
        self.trails.visible = self.visible
        for i, (at, radius, color, t0, length, power, thick) in enumerate(self.waves[-self.count:]):
            x = (st.time - t0) / length
            if not 0 <= x < 1:
                continue
            grow = 1 - (1 - x) ** 3
            c = _col(color)
            r = 0.15 + radius * grow
            c[3] = power * (1 - x) ** 1.7 * min(1.0, x * 14) * self.strength
            center = (at.x, at.y, at.z + 0.04)
            self.trails.ring(center, r, max(0.05, radius * thick * (1 - 0.55 * x)), c, points=48, wobble=0.035, seed=i + t0)
            c[3] *= 0.45
            self.trails.ring(center, r * 0.8, max(0.03, radius * thick * 0.45 * (1 - 0.55 * x)), c, points=48, wobble=0.05,
                             seed=i + t0 + 3)


class Splash(Effect):
    """Šplouchnutí: z místa dopadu vyrazí sloupek vody, kolem něj korunka kapek, kapky vyletí do oblouku, dopadnou
    zpět a každá udělá vlastní malý kroužek; od středu se rozběhnou kruhy. Kruhy se kreslí jen na hladině.

    surface = vfx.Surface (hladina a její maska), nebo z = výška hladiny. fire(at, size) spustí šplouchnutí (size 1
    ≈ kámen velký jako pěst, sloupek ~0,7 m) a ohlásí zvuk "water"."""

    def __init__(self, st, z: float | None = None, surface=None, color="ice", seed: int = 0) -> None:
        super().__init__(st)
        self.surface = surface
        self.z = surface.level if surface is not None and surface.level is not None else (z or 0.0)
        tones = ["white", (0.72, 0.92, 1.0), (0.5, 0.82, 0.95)]            # bílá a azurová, žádný jiný nádech
        self.drops = Soft(st, 260, "drop", "mix", size=[(0, 1.0), (1, 0.8)], alpha=[(0, 0.95), (0.9, 0.95), (1, 0)],
                          colors=tones, gravity=-9.8, stretch=0.05, near=0.4, seed=seed, name="splash_drops")
        self.column = Soft(st, 3, "flame", "mix", manual=True, stretch=1.0, near=0.4, max_screen=0.5, name="splash_column")
        self.foam = Soft(st, 6, "puff", "mix", facing="ground", size=[(0, 0.5), (0.3, 1.0), (1, 1.5)],
                         alpha=[(0, 0.8), (0.4, 0.6), (1, 0)], colors=["white", color], max_screen=2.0, seed=seed + 1,
                         name="splash_foam")
        self.rings = Trails(st, 1400, "add", near=0.5, name="splash_rings")
        self.color = _col(color)
        self.events: list = []          # (místo, čas, velikost)
        self.small: list = []           # kroužky od dopadlých kapek (místo, čas)

    def _wet(self, x: float, y: float) -> float:
        return float(self.surface.wet(x, y)) if self.surface is not None else 1.0

    def fire(self, at, size: float = 1.0, t: float | None = None) -> None:
        at = _v(at)
        at.z = self.z
        t = self.st.time if t is None else t
        self.events.append((at, t, size))
        self.st.emit("water", at, min(1.0, 0.5 + 0.5 * size), t=t, **{"action": "splash", "size": "big" if size >= 0.8 else "small"})
        root = size ** 0.5
        rng = self.drops.rng()
        # korunka: kapky rovnoměrně po obvodu, letí šikmo ven a nahoru
        # kapky vyletí nejvýš ~0,5 m (3 m/s) a hned padají: kamínek nevystřelí vodu metry vysoko
        for count, ring, out_speed, up_speed, drop in ((16, 0.12, 1.3, 2.1, 0.03), (9, 0.05, 0.5, 2.8, 0.036)):
            a = np.linspace(0, TAU, count, endpoint=False) + rng.uniform(0, TAU) + rng.normal(size=count) * 0.12
            out = np.stack([np.cos(a), np.sin(a), np.zeros(count)], axis=1).astype(np.float32)
            idx = self.drops.emit(count, _np(at) + out * ring * size + np.array((0, 0, 0.03), np.float32), size=drop * size ** 0.3,
                                  life=1.6, variety=0.35)
            self.drops.vel[idx] = out * out_speed * root * rng.uniform(0.7, 1.15, (count, 1)).astype(np.float32) \
                + np.array((0, 0, up_speed * root), np.float32) * rng.uniform(0.75, 1.1, (count, 1)).astype(np.float32)
        self.drops.emit(int(14 * size + 6), _np(at) + np.array((0, 0, 0.05), np.float32), velocity=(0, 0, 1.5 * root),
                        speed=1.2 * root, spread=(1, 1, 0.6), size=0.02 * size ** 0.3, life=1.2, jitter=0.06 * size)
        if self._wet(at.x, at.y) > 0.3:
            self.foam.emit(1, (at.x, at.y, self.z + 0.02), size=0.3 * size, life=1.1, rot=0, variety=0.0)

    def tick(self, st) -> None:
        t = st.time
        for layer in (self.drops, self.column, self.foam, self.rings):
            layer.visible = self.visible
        # kapky, které dopadly zpět na hladinu: zmizí a udělají kroužek
        d = self.drops
        down = (d.age < d.life) & (d.pos[:, 2] < self.z) & (d.vel[:, 2] < 0)
        for i in np.nonzero(down)[0][:40]:
            if self._wet(d.pos[i, 0], d.pos[i, 1]) > 0.4 and d.base[i] > 0.024:
                self.small.append(((float(d.pos[i, 0]), float(d.pos[i, 1]), self.z + 0.015), t))
        d.age[down] = 1e9
        self.small = [s for s in self.small if t - s[1] < 0.8][-60:]
        # sloupek vody: vyrazí, na vrcholu se zúží a spadne
        pos, size, vel, col = [], [], [], []
        for at, t0, big in self.events[-3:]:
            x = (t - t0) / 0.42
            if 0 <= x < 1:
                high = 0.75 * big ** 0.5 * math.sin(min(1.0, x * 1.5) * math.pi * 0.5) * (1 - max(0.0, x - 0.55) / 0.45)
                wide = 0.085 * big ** 0.5 * (1.0 - 0.5 * x)
                half = max(wide, 0.5 * high)
                pos.append((at.x, at.y, self.z + half))
                size.append(wide)
                vel.append((0, 0, 2.0 * (half - wide) + 1e-3))
                col.append((*kit.mix("white", tuple(self.color[:3]), 0.25)[:3], 0.95))
        self.column.show(np.array(pos, np.float32).reshape(-1, 3), np.array(size, np.float32), np.array(col, np.float32).reshape(-1, 4))
        self.column.vel[:len(vel)] = np.array(vel, np.float32).reshape(-1, 3)
        self.column.phase[:] = t * 2.0
        # kruhy na hladině
        self.rings.clear()
        mask = self.surface.wet if self.surface is not None else None
        c = self.color.copy()
        white = _col("white")
        for at, t0, big in self.events[-3:]:
            for k in range(3):
                # kruh se rozbíhá, tenčí a slábne: do 1,2 s je pryč (žádné ostré kružnice přes hladinu)
                x = (t - t0 - 0.14 * k) / (1.15 + 0.12 * k)
                if not 0 < x < 1:
                    continue
                tone = (white if k == 0 else c).copy()
                tone[3] = (0.8 - 0.22 * k) * (1 - x) ** 2.0 * min(1.0, x * 14) * self.strength
                self.rings.ring((at.x, at.y, self.z + 0.02), (0.1 + (1.5 - 0.3 * k) * (1 - (1 - x) ** 2.2)) * big,
                                (0.085 - 0.07 * x) * big ** 0.5, tone, points=56, wobble=0.035, seed=k + t0, mask=mask)
        for (at, t0) in self.small:
            x = (t - t0) / 0.8
            c[3] = 0.6 * (1 - x) ** 1.5 * min(1.0, x * 12) * self.strength
            self.rings.ring(at, 0.02 + 0.2 * x, 0.02, c, points=18, wobble=0.05, seed=t0, mask=mask)


def _refine(points: np.ndarray, depth: int, rough: float, rng) -> np.ndarray:
    """Zjemní lomenou čáru: každý úsek se půlí s náhodným posunem (konce a původní body zůstávají na místě)."""
    pts = np.asarray(points, np.float32)
    for _ in range(depth):
        mids = (pts[:-1] + pts[1:]) * 0.5
        span = np.linalg.norm(pts[1:] - pts[:-1], axis=1, keepdims=True)
        mids += rng.normal(size=mids.shape).astype(np.float32) * span * rough
        out = np.empty((len(pts) * 2 - 1, 3), np.float32)
        out[0::2], out[1::2] = pts, mids
        pts = out
    return pts


#: Hrubost lomení kanálu blesku po úrovních půlení: velké oblouky mírné (blesk míří k cíli), drobné úseky ostré.
_CHANNEL_ROUGH = (0.05, 0.08, 0.11, 0.13, 0.17, 0.21, 0.23, 0.23)


def _channel(a, b, depth: int, rng, fine=None, fine_levels: int = 2, floor: float | None = None,
             start: int = 0) -> np.ndarray:
    """Kanál blesku z a do b: lomená čára z desítek krátkých úseků (2^depth), která končí přesně v b. Posuny jdou
    jen do stran (čára se nevrací), prvních úrovní se drží hrubý tvar, poslední fine_levels úrovní bere náhodu
    z fine – stejný blesk pak problikne podruhé stejnou cestou, jen s jinými drobnými zákruty. floor = výška, pod
    kterou kanál nesmí (země, hladina). start = od které úrovně hrubosti začít (větve jsou klikaté hned)."""
    pts = np.array([tuple(a), tuple(b)], np.float32)
    axis = pts[1] - pts[0]
    axis /= np.linalg.norm(axis) + 1e-6
    for level in range(depth):
        source = fine if fine is not None and level >= depth - fine_levels else rng
        mids = (pts[:-1] + pts[1:]) * 0.5
        span = np.linalg.norm(pts[1:] - pts[:-1], axis=1, keepdims=True)
        off = np.clip(source.normal(size=mids.shape), -1.6, 1.6).astype(np.float32)     # žádný vodorovný skok
        off -= axis * (off @ axis)[:, None]
        mids += off * span * _CHANNEL_ROUGH[min(level + start, len(_CHANNEL_ROUGH) - 1)]
        out = np.empty((len(pts) * 2 - 1, 3), np.float32)
        out[0::2], out[1::2] = pts, mids
        pts = out
    if floor is not None:
        pts[:-1, 2] = np.maximum(pts[:-1, 2], floor)
    return pts


class Lightning(Effect):
    """Blesk: silné bílé jádro se září (stejně silné blízko i daleko – šířka se počítá v pixelech), jemně lomený
    kanál z desítek krátkých úseků, krátké větve do stran, které nikdy nejdou pod zem ani před objektiv. Třikrát
    problikne stejnou cestou (podruhé a potřetí už jen s částí větví), poslední snímky dohasíná.
    V místě dopadu zdroj: jasná záře přesně tam, kde kanál končí, výboje plazící se po zemi a jiskry. Na zemi
    zůstane spálenina s doutnajícími body, ze které se ještě 2 s kouří; na vodě pára, kruh na hladině a odraz
    blesku ke kameře (žádná spálenina).
    Okolí se na ty tři záblesky rozsvítí a vrhne stíny (světlo u dopadu a vysoko nad ním).

    strike(a, b, time=None) – a odkud, b kam (dopad přesně v b). a=None: blesk přijde z nebe za místem dopadu
    (od kamery pryč), takže se v záběru nikdy nekříží s popředím. water=None pozná hladinu samo (True/False to
    určí). surface = vfx.Surface místa: větve se pak drží nad skutečným terénem (jinak nad výškou dopadu).
    Hlásí "impact" s element="lightning" (sound=False vypne)."""

    #: Průběh jasu po snímcích (úder, pohasnutí, druhý a třetí záblesk, doznění) a který tvar se kreslí.
    PATTERN = (1.0, 0.9, 0.18, 1.0, 0.75, 0.18, 0.7, 0.42, 0.24, 0.1)
    SHAPES = (0, 0, 0, 1, 1, 1, 2, 2, 2, 2)
    #: Kolik větví zůstane při druhém a třetím záblesku.
    KEEP = (1.0, 0.6, 0.3)

    def __init__(self, st, color="ice", seed: int = 0, sound: bool = True, surface=None) -> None:
        super().__init__(st)
        self.sound, self.surface = sound, surface
        self.trails = Trails(st, 2600, "add", near=0.4, name="lightning")
        self.ground = Trails(st, 420, "add", near=0.4, name="lightning_ground")
        self.lamp = _lamp(st, (0, 0, 0), color, 0.4, shadow=True)
        self.sky = _lamp(st, (0, 0, 0), kit.mix(color, "sky", 0.5)[:3], 4.0)
        self.glow = Glow(st, (0, 0, 0), "white", 0.0, 0.0)
        self.sparks = Sparks(st, colors=[(0, "white", 2.0), (0.5, "ice", 1.4), (1, "sky", 0.6)], gravity=-8.0, seed=seed)
        self.smoke = Soft(st, 60, "puff", "lit", size=[(0, 0.5), (0.4, 1.0), (1, 2.0)], alpha=[(0, 0), (0.1, 0.55), (0.6, 0.3), (1, 0)],
                          colors=[(0.0, SMOKE[1][1]), (1.0, SMOKE[2][1])], buoyancy=0.9, drag=1.2, turbulence=0.4,
                          seed=seed + 1, name="bolt_smoke")
        self.steam = Soft(st, 48, "smoke", "lit", size=[(0, 0.4), (0.5, 1.0), (1, 1.5)], alpha=[(0, 0), (0.12, 0.8), (0.5, 0.45), (1, 0)],
                          colors=[(0.0, (0.95, 0.97, 1.0)), (1.0, (0.8, 0.85, 0.9))], buoyancy=0.8, drag=1.8, turbulence=0.25,
                          seed=seed + 3, name="bolt_steam")
        self.scorch = Soft(st, 3, "puff", "mix", facing="ground", size=[(0, 0.6), (0.1, 1.0), (1, 1.0)],
                           alpha=[(0, 0), (0.05, 0.8), (0.6, 0.65), (1, 0)], colors=["black", "umber"], max_screen=4.0,
                           seed=seed + 2, name="bolt_scorch")
        # doutnající místo po úderu do země a odraz blesku na hladině
        self.cinders = Soft(st, 60, "glow", "add", size=1.0, alpha=[(0, 0), (0.04, 1), (0.5, 0.7), (1, 0)], colors=EMBERS,
                            seed=seed + 5, name="bolt_cinders")
        self.mirror = Trails(st, 120, "add", near=0.6, name="bolt_mirror")
        self.fumes: list = []                                   # (místo, čas, šířka): kde se ještě kouří
        self._acc = 0.0
        self.color, self.seed, self.strikes = color, seed, []
        st.storms.append(self)

    def level(self, t: float) -> float:
        """Jas záblesku v čase t (0 = nic): podle něj se rozsvítí bouřkové mraky (nature.SkyClouds)."""
        best = 0.0
        for item in self.strikes:
            k = int((t - item[2]) * 24 + 0.5)
            if 0 <= k < len(self.PATTERN):
                best = max(best, self.PATTERN[k])
        return best * self.strength if self.visible else 0.0

    def strike(self, a, b, time: float | None = None, width: float = 1.0, branches: int = 5, water: bool | None = None) -> None:
        b = _v(b)
        if water is None:
            if self.surface is not None:
                water = float(self.surface.wet(b.x, b.y)) > 0.5
            else:
                z, wet = ground_ray(self.st, b.x, b.y, b.z)
                water = bool(wet) and abs(z - b.z) < 0.6
        self.strikes.append([None if a is None else _v(a), b, self.st.time if time is None else time, width, branches,
                             False, bool(water)])

    def _source(self, st, b: Vector, base: int) -> Vector:
        """Odkud blesk přijde, když to scéna neurčí: z nebe za místem dopadu (dál od kamery) a kus stranou."""
        away = V((b.x, b.y, 0.0)) - V((st.cam.matrix_world.translation.x, st.cam.matrix_world.translation.y, 0.0))
        away = away.normalized() if away.length > 1e-3 else V((0.0, 1.0, 0.0))
        side = V((-away.y, away.x, 0.0))
        return b + V((0, 0, 26.0)) + away * (1.0 + 2.0 * rand(base, 61)) + side * (rand(base, 62) - 0.5) * 9.0

    def _floor(self, x: float, y: float, default: float) -> float:
        return float(self.surface.height(x, y)) if self.surface is not None else default

    def tick(self, st) -> None:
        self.trails.clear()
        self.ground.clear()
        self.mirror.clear()
        best, spot = 0.0, None
        # po úderu do země se z ohořelého místa ještě chvíli kouří
        for at, t0, wide in self.fumes:
            y = (st.time - t0) / 2.2
            if 0.0 < y < 1.0:
                n, self._acc = _rate(self._acc, 13.0 * (1.0 - y), st.dt)
                if n:
                    self.smoke.emit(n, at + V((0, 0, 0.08)), velocity=(0.1, 0.05, 0.7), speed=0.06, size=0.13 * wide, life=1.6,
                                    jitter=0.05 * wide, variety=0.3)
        white, halo, far = _col("white"), _col(self.color), _col("sky")
        cam = _np(st.cam.matrix_world.translation)
        for item in self.strikes:
            a, b, t0, width, branches, done, water = item
            x = st.time - t0
            if x < -0.5 / st.fps:
                continue
            base = self.seed * 31 + int(round(t0 * 100)) * 7
            if a is None:
                a = item[0] = self._source(st, b, base)
            if water and 0.0 <= x < 0.9:
                # kruh, který se po úderu rozběhne po hladině
                c = white.copy()
                c[3] = 0.7 * (1 - x / 0.9) ** 1.5 * min(1.0, x * 20) * self.strength
                mask = self.surface.wet if self.surface is not None else None
                self.ground.ring((b.x, b.y, b.z + 0.02), (0.15 + 1.6 * (1 - (1 - x / 0.9) ** 2.2)) * width,
                                 (0.09 - 0.06 * x / 0.9) * width, c, points=40, wobble=0.05, seed=base, mask=mask)
            k = int(x * 24 + 0.5)
            if k < 0 or k >= len(self.PATTERN):
                continue
            if not done:
                item[5] = True
                if self.sound:
                    st.emit("impact", b, 1.0, t=t0, element="lightning")
                self.sparks.burst(b + V((0, 0, 0.1)), 46, speed=4.5, up=2.2, size=0.02, life=0.8)
                if water:
                    self.steam.emit(24, b + V((0, 0, 0.2)), velocity=(0, 0, 0.8), speed=0.8, spread=(1, 1, 0.4),
                                    size=0.42 * width, life=1.1, jitter=(0.4 * width, 0.4 * width, 0.1), variety=0.4)
                else:
                    self.smoke.emit(6, b + V((0, 0, 0.25)), velocity=(0, 0, 0.9), speed=0.5, size=0.14 * width, life=1.0,
                                    jitter=0.12)
                    self.fumes.append((b, t0, width))
                    self.scorch.emit(1, (b.x, b.y, b.z + 0.02), size=0.85 * width, life=4.5, rot=0, variety=0.0,
                                     colors=[(0.0, (0.05, 0.035, 0.025)), (1.0, "umber")], power=0.75)
                    self.scorch.emit(1, (b.x, b.y, b.z + 0.026), size=0.5 * width, life=4.5, rot=130, variety=0.0,
                                     colors=["black", (0.03, 0.02, 0.015)], power=1.3)
                    crng = self.cinders.rng()
                    ca, cr = crng.uniform(0, TAU, 26), np.sqrt(crng.random(26)) * 0.5 * width
                    self.cinders.emit(26, np.stack([b.x + np.cos(ca) * cr, b.y + np.sin(ca) * cr, np.full(26, b.z + 0.04)], axis=1),
                                      size=0.022 * width, life=2.8, variety=0.6)
            shape = self.SHAPES[k]
            w = self.PATTERN[k] * self.strength
            pa, pb = _np(a), _np(b)
            axis = pb - pa
            span = float(np.linalg.norm(axis))
            axis /= span + 1e-6
            # úseky dlouhé kolem 15 pixelů: zblízka i zdálky je kanál jemně lomený, ne pár rovných tahů
            step = max(0.08, 15.0 * float(_pixels(st, pb[None, :], 1.0)[0]))
            depth = int(np.clip(math.ceil(math.log2(max(span, 1.0) / step)), 5, 8))
            pts = _channel(pa, pb, depth, np.random.default_rng(base), np.random.default_rng(base + 1 + shape), floor=b.z + 0.02)
            self._bolt(st, pts, width, w, white, halo, far)
            # větve: krátké, do stran v rovině obrazu (ne k objektivu), dolů jen mírně a nikdy pod zem
            view = (pa + pb) * 0.5 - cam
            view /= np.linalg.norm(view) + 1e-6
            side = np.cross(axis, view)
            side /= np.linalg.norm(side) + 1e-6
            for j in range(int(math.ceil(branches * self.KEEP[shape]))):
                brng = np.random.default_rng(base + 500 + j * 13)
                i = int(brng.integers(len(pts) // 4, len(pts) * 19 // 20))        # i nízko: v záběru bývá jen spodek blesku
                sign = 1.0 if (j + base) % 2 else -1.0
                direction = side * sign * (0.75 + 0.5 * brng.random()) + axis * (0.3 + 0.5 * brng.random()) \
                    + view * float(brng.normal()) * 0.12
                direction /= np.linalg.norm(direction) + 1e-6
                end = pts[i] + direction * span * (0.035 + 0.085 * brng.random())
                floor = self._floor(float(end[0]), float(end[1]), b.z) + 0.3
                end[2] = max(end[2], floor)
                twig = _channel(pts[i], end, 5, brng, floor=floor, start=2)
                self._bolt(st, twig, width * 0.5, w * 0.6, white, halo, far, taper=True)
                if brng.random() < 0.55:
                    m = int(brng.integers(8, len(twig) - 8))
                    end2 = twig[m] + (side * -sign * 0.8 + axis * 0.5) * span * (0.015 + 0.03 * brng.random())
                    end2[2] = max(end2[2], floor)
                    self._bolt(st, _channel(twig[m], end2, 4, brng, floor=floor, start=2), width * 0.35, w * 0.45, white, halo, far,
                               taper=True)
            if water:
                self._reflect(st, pb, w * width, cam)
            # výboje po zemi kolem místa dopadu
            rng = np.random.default_rng(base + 1 + shape)
            for _j in range(7):
                ang = rng.uniform(0, TAU)
                reach = (0.5 + 1.1 * rng.random()) * width
                end = (b.x + math.cos(ang) * reach, b.y + math.sin(ang) * reach, b.z + 0.04)
                arc = jagged((b.x, b.y, b.z + 0.04), end, 4, 0.16, rng)
                arc[:, 2] = b.z + 0.04
                c = np.tile(white, (len(arc), 1))
                c[:, 3] = 2.2 * w * np.linspace(1.0, 0.1, len(arc))
                self.ground.line(arc, np.linspace(0.05, 0.012, len(arc)) * width, c, flat=True)
                c = np.tile(halo, (len(arc), 1))
                c[:, 3] = 0.5 * w * np.linspace(1.0, 0.0, len(arc))
                self.ground.line(arc, np.linspace(0.22, 0.05, len(arc)) * width, c, flat=True)
            if w > best:
                best, spot = w, b
        if spot is not None:
            # záblesk okolí rozsvítí, ale noc nepromění v den (dřív 2600 a 16000 W)
            dim = 0.55 + 0.45 * st.day_level()
            self.lamp.location, self.lamp.data.energy = spot + V((0, 0, 1.0)), 1100.0 * best * dim
            self.sky.location, self.sky.data.energy = spot + V((0, 0, 12.0)), 2400.0 * best * dim
            self.glow.at, self.glow.size, self.glow.power = spot + V((0, 0, 0.1)), 0.45 + 0.25 * best, 1.4 * best
        else:
            self.lamp.data.energy = self.sky.data.energy = 0.0
            self.glow.power = 0.0

    def _reflect(self, st, at, power, cam) -> None:
        """Odraz blesku na hladině: pruh světla od místa dopadu ke kameře, rozbitý vlnkami na příčné šupiny."""
        to_cam = np.array((cam[0] - at[0], cam[1] - at[1], 0.0), np.float32)
        far = float(np.linalg.norm(to_cam))
        to_cam /= far + 1e-6
        side = np.array((-to_cam[1], to_cam[0], 0.0), np.float32)
        rng = np.random.default_rng(int(st.time * 12 + 1e-4) + self.seed)
        for j in range(16):
            f = (j + rng.random() * 0.6) / 16.0
            mid = at + to_cam * (0.25 + f * min(0.6 * far, 5.0)) + side * float(rng.normal()) * (0.05 + 0.16 * f)
            mid[2] = at[2] + 0.02
            half = side * (0.12 + 0.34 * f) * (0.6 + 0.8 * rng.random())
            pts = np.stack([mid - half, mid, mid + half])
            c = np.tile(_col("ice"), (3, 1))
            c[:, 3] = np.array((0.0, 1.0, 0.0)) * 1.5 * power * (1.0 - f) ** 1.2
            if self.surface is not None:
                c[:, 3] *= self.surface.wet(pts[:, 0], pts[:, 1])
            self.mirror.line(pts, 0.035 + 0.06 * f, c, flat=True)

    def _bolt(self, st, pts, width, power, core, halo, far, taper=False) -> None:
        n = len(pts)
        fade = np.linspace(1.0, 0.2, n) if taper else np.ones(n, np.float32)
        thin = (0.55 + 0.45 * power) * width
        for pixels, color, alpha in ((60.0, far, 0.1), (21.0, halo, 0.55), (7.0, core, 3.2)):
            c = np.tile(color, (n, 1))
            c[:, 3] = alpha * power * fade
            self.trails.line(pts, _pixels(st, pts, pixels) * thin * (0.5 + 0.5 * fade), c)


# ======================================================================================================
# Kusy geometrie: ledové střepy, kameny
# ======================================================================================================

def _paint_faces(mesh, names) -> None:
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    data = np.zeros((len(mesh.loops), 4), np.float32)
    for poly in mesh.polygons:
        data[poly.loop_start:poly.loop_start + poly.loop_total] = kit.col(names[poly.index % len(names)])
    layer.data.foreach_set("color", data.ravel())


def shard_mesh(name: str, length: float = 0.35, radius: float = 0.06, colors=("ice", "cyan", "white", "sky")):
    """Ledový střep: protáhlý šestiboký krystal se dvěma hroty, stěny střídají barvy (fasety)."""
    verts = [(0, 0, -length * 0.35)]
    for k in range(6):
        a = k / 6 * TAU
        verts.append((math.cos(a) * radius, math.sin(a) * radius, 0.0))
    verts.append((0, 0, length * 0.65))
    faces = [(0, 1 + (k + 1) % 6, 1 + k) for k in range(6)] + [(1 + k, 1 + (k + 1) % 6, 7) for k in range(6)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    _paint_faces(mesh, colors)
    return mesh


def rock_mesh(name: str, size: float = 0.25, seed: int = 0, colors=("ash", "dusk", "mist", "slate")):
    """Kámen: nepravidelný osmistěn z hranatých plošek (sedí k hranatému stylu hry)."""
    rng = np.random.default_rng(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=size)
    for v in bm.verts:
        v.co *= 0.75 + 0.5 * float(rng.random())
        v.co.z *= 0.75
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    _paint_faces(mesh, colors)
    return mesh


class Debris(Effect):
    """Kusy geometrie, které vyletí, točí se, těžce dopadnou, jednou dvakrát poskočí a zůstanou ležet na zemi
    (ne zapíchnuté do ní); nakonec se zmenší do ztracena.

    rest = jak vysoko nad zemí leží střed kusu (číslo, nebo seznam pro každý kus zvlášť), lie = protáhlé kusy
    (střepy) si po dopadu lehnou naplocho. gravity −14 dává těžký pád kamene."""

    def __init__(self, st, meshes, ground: float = 0.0, gravity: float = -14.0, bounce: float = 0.3, life: float = 2.6,
                 rest=0.05, lie: bool = False) -> None:
        super().__init__(st)
        self.pieces = []
        rests = list(rest) if isinstance(rest, (list, tuple)) else [rest] * len(meshes)
        for mesh, low in zip(meshes, rests):
            obj = st.add("debris", mesh, st.toon)
            obj.hide_render = True
            self.pieces.append({"obj": obj, "t0": None, "rest": low})
        self.ground, self.gravity, self.bounce, self.life, self.lie = ground, gravity, bounce, life, lie

    def launch(self, at, speed: float = 4.0, up: float = 3.0, seed: int = 0, spin: float = 500.0, t: float | None = None) -> None:
        rng = np.random.default_rng(seed)
        for i, piece in enumerate(self.pieces):
            a = i / len(self.pieces) * TAU + rng.normal() * 0.5
            heavy = 0.6 + 0.8 * rng.random()                    # každý kus letí jinak daleko a vysoko
            v = V((math.cos(a) * speed * heavy, math.sin(a) * speed * heavy, up * rng.uniform(0.45, 1.25)))
            piece.update(t0=self.st.time if t is None else t, pos=_v(at) + V(tuple(rng.normal(size=3) * 0.1)), vel=v,
                         rot=V(tuple(rng.uniform(0, TAU, 3))), spin=V(tuple(np.radians(rng.normal(size=3) * spin))),
                         life=self.life * rng.uniform(0.8, 1.1), still=False)

    def tick(self, st) -> None:
        dt = st.dt
        for piece in self.pieces:
            obj = piece["obj"]
            if piece["t0"] is None or st.time < piece["t0"]:
                obj.hide_render = True
                continue
            age = st.time - piece["t0"]
            if age > piece["life"]:
                obj.hide_render = True
                continue
            obj.hide_render = not self.visible
            floor = self.ground + piece["rest"]
            if not piece["still"]:
                piece["vel"].z += self.gravity * dt
                piece["pos"] += piece["vel"] * dt
                if piece["pos"].z < floor:
                    piece["pos"].z = floor
                    if piece["vel"].z < -1.6:
                        piece["vel"].z = -piece["vel"].z * self.bounce
                        piece["vel"].xy *= 0.5
                        piece["spin"] *= 0.45
                    else:
                        piece["still"] = True
                piece["rot"] += piece["spin"] * dt
            elif self.lie:
                # protáhlý kus si lehne naplocho (dlouhá osa vodorovně), ať netrčí ze země
                flat = round((piece["rot"].x - math.pi / 2) / math.pi) * math.pi + math.pi / 2
                k = min(1.0, 14.0 * dt)
                piece["rot"].x += (flat - piece["rot"].x) * k
                piece["rot"].y += (round(piece["rot"].y / math.pi) * math.pi - piece["rot"].y) * k
            shrink = clamp((piece["life"] - age) / 0.35)
            obj.location, obj.rotation_euler = piece["pos"], tuple(piece["rot"])
            obj.scale = (shrink,) * 3


# ======================================================================================================
# Dopad živlu
# ======================================================================================================

class Impact(Effect):
    """Dopad, výbuch nebo projev živlu na jednom místě. Vrcholí v čase time (nebo když scéna zavolá fire()) a ohlásí
    událost pro zvuk ("impact" s element=…, u větru "whoosh"). scale = velikost (1 ≈ dopad kouzla, poloměr ~1,5 m).

      fire      – kreslená ohnivá koule z chomáčů (bílá → žlutá → rudá), jazyky plamenů, jiskry, nad ní tmavý
                  kouř, který stoupá a rozplyne se, spálenina, rázová vlna
      ice       – ze země vyrazí krystaly, střepy se rozletí a zůstanou ležet, po zemi se rozběhne jinovatka
                  (větvený obrazec), mrazivá pára při zemi, třpyt
      lightning – blesk z nebe se třemi záblesky a větvemi, výboje po zemi, jiskry, spálenina
      wind      – vír: stuhy stoupají po spirále trychtýřem vzhůru, listí v něm krouží a pak odletí, prach u země
      earth     – pár velkých a hodně malých kamenů těžce vyletí a dopadne, hlína vystříkne, prach se vyvalí
                  v lalocích, praskliny se zlatou září
      poison    – louže se rozleje po zemi, na ní rostou a praskají bubliny, kapky vystříknou, zelený opar
      shadow    – černé úponky se rozlezou po zemi (hrot napřed, vlní se) a stáhnou zpět, pár se jich zvedne jako
                  pařáty, kolem nich se převaluje temný dým
      light     – sloup světla, paprsky jen vzhůru (každý vyšlehne a dohasne po svém, svazek se pomalu otáčí),
                  stoupající třpyt, kruhy světla po zemi
      arcane    – na zemi se nakreslí pečeť (kruhy, hvězda, runy), nad ní obíhají runy, jedna po druhé se rozsvítí
                  a nakonec se všechny rozpadnou na jiskry
    ground = výška země (výchozí at.z). windup = vteřiny před time, kdy se v místě stahuje světlo (dopad, který
    nepřinesla střela, se tak ohlásí předem; u Bolt je zbytečný)."""

    def __init__(self, st, element: str, at=None, time: float | None = None, scale: float = 1.0, ground=None,
                 seed: int = 0, sound: bool = True, windup: float = 0.0) -> None:
        super().__init__(st)
        if element not in ELEMENT_COLORS:
            raise ValueError(f"Neznámý živel {element}")
        self.element, self.scale, self.seed, self.sound, self.windup = element, scale, seed, sound, windup
        self.at = _v(at) if at is not None else V((0, 0, 0))
        self.time, self.t0 = time, None
        self.ground = ground
        s = scale
        g = self.at.z if ground is None else ground
        hot, body, rim = ELEMENT_COLORS[element]
        self.glow = Glow(st, self.at, body, 0.0, 0.0)
        self.lamp = _lamp(st, self.at, body, 0.3 * s)
        self.wave = Shockwave(st, body, "mix" if element in ("earth", "shadow") else "add")
        self.gather = Trails(st, 120, "add", near=0.5, name="impact_gather") if windup > 0 else None
        self.trails = None
        self.debris = None
        self._fume = 0.0
        e = element
        if e == "fire":
            self.ball = Soft(st, 90, "puff", "mix", size=[(0, 0.35), (0.25, 1.0), (1, 1.25)], alpha=[(0, 1), (0.72, 1), (1, 0)],
                             colors=[(0, "white"), (0.1, "yellow"), (0.28, "amber"), (0.5, "orange"), (0.72, "red"),
                                     (1.0, "umber")], drag=4.2, buoyancy=1.5, turbulence=1.2, spin=40, ground=g,
                             max_screen=0.5, seed=seed, name="fire_ball")
            self.hot = Soft(st, 80, "flame", "add", size=[(0, 0.5), (0.3, 1.0), (1, 0.6)], alpha=[(0, 0), (0.05, 1), (1, 0)],
                            colors=FIRE, drag=3.5, buoyancy=1.2, turbulence=1.5, stretch=0.12, ground=g, seed=seed + 1,
                            name="fire_hot")
            self.smoke = Soft(st, 80, "puff", "lit", size=[(0, 0.4), (0.35, 1.0), (1, 1.5)],
                              alpha=[(0, 0), (0.1, 0.9), (0.65, 0.75), (1, 0)],
                              colors=[(0, "umber"), (0.2, SMOKE[0][1]), (0.6, SMOKE[1][1]), (1.0, SMOKE[2][1])], buoyancy=1.5, drag=1.1,
                              turbulence=0.6, spin=25, ground=g, max_screen=0.4, seed=seed + 2, name="fire_smoke")
            self.sparks = Sparks(st, ground=g, seed=seed + 3)
            self.scorch = Soft(st, 2, "puff", "mix", facing="ground", size=[(0, 0.6), (0.1, 1.0), (1, 1.05)],
                               alpha=[(0, 0), (0.05, 0.65), (0.6, 0.5), (1, 0)], colors=["black", "umber"], seed=seed + 4,
                               max_screen=4.0, name="scorch")
            self.cinders = Soft(st, 24, "glow", "add", size=1.0, alpha=[(0, 0), (0.05, 1), (0.5, 0.7), (1, 0)], colors=EMBERS,
                                seed=seed + 6, name="scorch_cinders")
        elif e == "ice":
            dims = [(0.2 + 0.24 * rand(i, seed), 0.03 + 0.03 * rand(i, seed + 1)) for i in range(16)]
            self.debris = Debris(st, [shard_mesh(f"shard{seed}_{i}", length, radius) for i, (length, radius) in enumerate(dims)],
                                 ground=g, bounce=0.28, life=2.6, rest=[r * 0.9 for _l, r in dims], lie=True)
            self.crystals = []
            for i in range(7):
                length = (0.55 + 0.75 * rand(i, seed + 20)) * s * (1.25 if i == 0 else 1.0)
                obj = st.add("crystal", shard_mesh(f"crystal{seed}_{i}", length, length * 0.16), st.toon)
                obj.hide_render = True
                self.crystals.append((obj, length))
            self.mist = Soft(st, 90, "puff", "lit", size=[(0, 0.4), (0.4, 1.0), (1, 1.4)], alpha=[(0, 0), (0.1, 0.5), (0.5, 0.35), (1, 0)],
                             colors=["white", "ice", "mist"], drag=3.2, gravity=-0.35, spin=20, ground=g, seed=seed,
                             name="frost_mist")
            self.stars = Soft(st, 110, "star", "add", size=[(0, 0.2), (0.3, 1.0), (1, 0.3)], alpha=[(0, 0), (0.2, 1.6), (1, 0)],
                              colors=["white", "ice", "cyan"], drag=1.5, gravity=-0.3, spin=90, seed=seed + 1, name="frost_stars")
            self.trails = Trails(st, 700, "mix", near=0.5, name="frost_pattern")
        elif e == "lightning":
            self.bolt = Lightning(st, "ice", seed=seed, sound=False)       # zvuk hlásí Impact sám
        elif e == "wind":
            self.trails = Trails(st, 500, "mix", near=0.6, name="wind_swirl")
            self.leaves = Soft(st, 90, "leaf", "lit", size=1.0, alpha=[(0, 0), (0.05, 1), (0.8, 1), (1, 0)],
                               colors=["leaf", "lime", "gold", "amber", "moss"], drag=0.6, gravity=-1.6, turbulence=1.5,
                               flutter=2.2, spin=360, ground=g, seed=seed, name="wind_leaves")
            self.dust = Dust(st, "tan", ground=g, shape="smoke", seed=seed + 1)
        elif e == "earth":
            colors = [("ash", "dusk", "mist", "slate"), ("rust", "clay", "tan", "rust"), ("bark", "umber", "clay", "tan")]
            sizes = [(0.17 + 0.09 * rand(i, seed)) if i < 4 else (0.045 + 0.05 * rand(i, seed)) for i in range(15)]
            self.debris = Debris(st, [rock_mesh(f"rock{seed}_{i}", size * s, seed + i, colors[i % 3])
                                      for i, size in enumerate(sizes)], ground=g, bounce=0.3, life=3.2,
                                 rest=[size * s * 0.5 for size in sizes])
            self.dust = Dust(st, "tan", ground=g, seed=seed + 1)
            self.dirt = Soft(st, 120, "chunk", "lit", size=1.0, alpha=[(0, 1), (0.8, 1), (1, 0)], colors=["umber", "bark", "clay"],
                             gravity=-14.0, spin=500, ground=g, bounce=0.15, seed=seed + 2, name="dirt")
            self.trails = Trails(st, 300, "mix", near=0.6, name="cracks")
            self.glint = Trails(st, 300, "add", near=0.6, name="crack_glow")
        elif e == "poison":
            self.puddle = Soft(st, 4, "puff", "mix", facing="ground", size=[(0, 0.15), (0.14, 1.0), (1, 1.08)],
                               alpha=[(0, 0.9), (0.75, 0.85), (1, 0)], colors=["moss"], max_screen=4.0, seed=seed + 3,
                               name="poison_puddle")
            self.bubbles = Soft(st, 140, "bubble", "mix", size=[(0, 0.2), (0.85, 1.0), (0.93, 1.25), (1, 1.4)],
                                alpha=[(0, 0), (0.1, 1.0), (0.9, 1.0), (1, 0)], colors=["lime", "glow"], seed=seed,
                                name="bubbles")
            self.mist = Soft(st, 90, "puff", "mix", size=[(0, 0.4), (0.4, 1.0), (1, 1.5)], alpha=[(0, 0), (0.15, 0.5), (0.6, 0.35), (1, 0)],
                             colors=["lime", "leaf", "moss"], drag=2.0, buoyancy=0.25, turbulence=0.4, spin=20, ground=g,
                             seed=seed + 1, name="poison_mist")
            self.drops = Soft(st, 120, "drop", "mix", size=1.0, alpha=[(0, 1), (0.85, 1), (1, 0)],
                              colors=["leaf", "moss"], gravity=-9.8, stretch=0.045, ground=g, seed=seed + 2,
                              name="poison_drops")
        elif e == "shadow":
            self.trails = Trails(st, 900, "mix", near=0.5, name="tendrils")
            self.pool = Soft(st, 2, "puff", "mix", facing="ground", size=[(0, 0.2), (0.15, 1.0), (0.8, 1.0), (1, 0.3)],
                             alpha=[(0, 0.85), (0.8, 0.85), (1, 0)], colors=["black"], max_screen=4.0, seed=seed + 2,
                             name="shadow_pool")
            self.dark = Soft(st, 160, "smoke", "mix", size=[(0, 0.45), (0.35, 1.0), (1, 1.35)], alpha=[(0, 0), (0.1, 1.0), (0.5, 0.8), (1, 0)],
                             colors=[(0.0, "black"), (0.45, "night"), (1.0, "plum")], drag=1.6, buoyancy=0.8, turbulence=0.7,
                             spin=30, ground=g, seed=seed, name="shadow_smoke")
            self.sparks = Sparks(st, colors=[(0, "pink", 1.6), (0.5, "orchid", 1.2), (1, "violet", 0.5)], gravity=-1.0,
                                 seed=seed + 1)
        elif e == "light":
            self.trails = Trails(st, 700, "add", near=0.5, name="light_rays")
            self.stars = Soft(st, 140, "star", "add", size=[(0, 0.2), (0.3, 1.0), (1, 0.4)], alpha=[(0, 0), (0.15, 1.6), (1, 0)],
                              colors=["white", "cream", "yellow"], buoyancy=0.7, drag=1.2, spin=60, seed=seed, name="light_stars")
        elif e == "arcane":
            self.trails = Trails(st, 500, "add", near=0.5, name="sigil")
            self.runes = Soft(st, 6, "rune", "mix", manual=True, near=0.4, max_screen=0.3, name="runes")
            self.glyphs = Soft(st, 8, "rune", "add", facing="ground", manual=True, max_screen=1.0, name="sigil_runes")
            self.stars = Soft(st, 160, "star", "add", size=[(0, 0.2), (0.3, 1.0), (1, 0.3)], alpha=[(0, 0), (0.15, 1.5), (1, 0)],
                              colors=["white", "pink", "orchid"], buoyancy=0.4, drag=1.4, spin=80, seed=seed, name="arcane_stars")
            self._broken = False
        self.g = g

    # ---- spuštění -------------------------------------------------------------------------------------
    def fire(self, at=None, t: float | None = None) -> None:
        """Spustí efekt teď (nebo v čase t) na místě at."""
        if at is not None:
            self.at = _v(at)
            if self.ground is None:
                self.g = self.at.z
        self.t0 = self.st.time if t is None else t
        for item in vars(self).values():                 # částice a kusy se odrážejí od země v místě dopadu
            soft = getattr(item, "soft", item)
            if isinstance(soft, Soft) and soft.ground is not None:
                soft.ground = self.g
            if isinstance(item, (Debris, Dust)):
                item.ground = self.g
        self._shattered = False
        self._burst()

    def _burst(self) -> None:
        st, s, at, e, seed = self.st, self.scale, self.at, self.element, self.seed
        p = _np(at)
        g = self.g
        floor = V((at.x, at.y, g))
        up = np.array((0, 0, 1), np.float32)
        if self.sound:
            if e == "wind":
                st.emit("whoosh", at, s, t=self.t0, length=1.6)
            else:
                st.emit("impact", at, s, t=self.t0, element=e)
        if e == "fire":
            # plášť → střed → jádro (pozdější se kreslí přes dřívější): koule má tmavý okraj a žhavý střed
            for n, speed, size, life, tones in (
                    (16, 5.6, 0.36, 0.85, [(0, "orange"), (0.3, "red"), (0.7, "wine"), (1.0, "umber")]),
                    (14, 4.0, 0.31, 0.75, [(0, "yellow"), (0.22, "amber"), (0.5, "orange"), (1.0, "red")]),
                    (8, 2.2, 0.27, 0.6, [(0, "white"), (0.3, "yellow"), (0.7, "amber"), (1.0, "orange")])):
                self.ball.emit(n, p + up * 0.35 * s, velocity=(0, 0, 1.4 * s), speed=speed * s, spread=(1, 1, 0.8),
                               size=size * s, life=life, jitter=0.12 * s, colors=tones, variety=0.35)
            self.hot.emit(40, p + up * 0.3 * s, velocity=(0, 0, 1.2 * s), speed=4.5 * s, spread=(1, 1, 0.8),
                          size=0.2 * s, life=0.5, jitter=0.1 * s, power=0.5)
            self.sparks.burst(p + up * 0.3 * s, 60, speed=7.0 * s, up=2.5, size=0.02, life=1.3)
            # spálenina: světlejší okraj, tmavý střed a pár doutnajících bodů; do 2,8 s zmizí
            self.scorch.emit(1, (at.x, at.y, g + 0.02), size=0.85 * s, life=2.8, rot=0, variety=0.0,
                             colors=["umber", "bark"], power=0.8)
            self.scorch.emit(1, (at.x, at.y, g + 0.026), size=0.5 * s, life=2.5, rot=130, variety=0.0,
                             colors=["black", "umber"], power=1.3)
            rng = np.random.default_rng(seed + 9)
            a, r = rng.uniform(0, TAU, 20), np.sqrt(rng.random(20)) * 0.62 * s
            self.cinders.emit(20, np.stack([at.x + np.cos(a) * r, at.y + np.sin(a) * r, np.full(20, g + 0.04)], axis=1),
                              size=0.022 * s, life=2.4, variety=0.6)
            self.wave.fire(floor, 3.2 * s, "orange", time=self.t0, length=0.55, power=0.9)
        elif e == "ice":
            self.debris.launch(at + V((0, 0, 0.25 * s)), speed=3.6 * s, up=3.6 * s, seed=seed, t=self.t0)
            self.mist.emit_ring(30, (at.x, at.y, g + 0.12), 0.3 * s, speed=3.0 * s, up=0.15, size=0.19 * s, life=1.4,
                                variety=0.5)
            self.stars.emit(26, p + up * 0.7 * s, speed=1.8 * s, size=0.12 * s, life=1.1, jitter=0.3 * s)
            self.wave.fire(floor, 2.6 * s, "ice", time=self.t0, length=0.5)
            rng = np.random.default_rng(seed + 9)
            self._frost = []
            for i in range(8):
                a = i / 8 * TAU + rng.normal() * 0.2
                reach = (1.2 + 0.8 * rng.random()) * s
                end = (at.x + math.cos(a) * reach, at.y + math.sin(a) * reach, g + 0.03)
                main = jagged((at.x, at.y, g + 0.03), end, 3, 0.1, rng)
                main[:, 2] = g + 0.03
                self._frost.append((main, 0.0, 1.0))
                for k in (2, 4, 6):
                    side = a + (0.75 if (k + i) % 2 else -0.75) + rng.normal() * 0.15
                    tip = main[k] + np.array((math.cos(side), math.sin(side), 0), np.float32) * reach * (0.32 - 0.03 * k)
                    twig = jagged(main[k], tip, 2, 0.12, rng)
                    twig[:, 2] = g + 0.03
                    self._frost.append((twig, k / 8.0, 0.55))
            self._spots = [(i / 7 * TAU + rng.normal() * 0.3, (0.0 if i == 0 else 0.25 + 0.45 * rng.random()) * s,
                            math.radians(0.0 if i == 0 else 16 + 26 * rng.random()), rng.uniform(0, TAU)) for i in range(7)]
        elif e == "lightning":
            self.bolt.strike(at + V((-2.5 * s, 1.5 * s, 22.0)), floor, time=self.t0, width=s)
            self.wave.fire(floor, 2.4 * s, "white", time=self.t0, length=0.4)
        elif e == "wind":
            rng = self.leaves.rng()
            a = rng.uniform(0, TAU, 46)
            r = rng.uniform(0.3, 1.5, 46) * s
            spots = p + np.stack([np.cos(a) * r, np.sin(a) * r, rng.uniform(0.05, 0.5, 46)], axis=1).astype(np.float32)
            self.leaves.emit(46, spots, size=0.055, life=2.9, variety=0.4)
        elif e == "earth":
            self.debris.launch(at + V((0, 0, 0.15)), speed=2.8 * s, up=5.2 * s, seed=seed, t=self.t0)
            self.dust.burst(floor, 0.7 * s, 1.5 * s)
            self.dirt.emit(60, p + up * 0.1, velocity=(0, 0, 4.2 * s), speed=3.4 * s, spread=(1, 1, 0.7),
                           size=0.05 * s, life=1.3, jitter=0.2 * s, variety=0.7)
            self.wave.fire(floor, 2.8 * s, "tan", time=self.t0, length=0.6, power=0.5)
            rng = np.random.default_rng(seed + 9)
            self._cracks = []
            for i in range(8):
                a = i / 8 * TAU + rng.normal() * 0.3
                end = p + np.array((math.cos(a), math.sin(a), 0), np.float32) * (1.4 + rng.random()) * s
                pts = jagged((at.x, at.y, g + 0.03), (end[0], end[1], g + 0.03), 4, 0.2, rng)
                pts[:, 2] = g + 0.025
                self._cracks.append(pts)
        elif e == "poison":
            self.puddle.emit(1, (at.x, at.y, g + 0.02), size=1.25 * s, life=3.6, rot=0, colors=["moss"], variety=0.0)
            self.puddle.emit(1, (at.x, at.y, g + 0.03), size=0.95 * s, life=3.4, rot=40, colors=["leaf"], variety=0.0)
            self.mist.emit_ring(26, (at.x, at.y, g + 0.14), 0.3 * s, speed=1.7 * s, up=0.2, size=0.26 * s, life=2.4,
                                variety=0.5)
            self.drops.emit(75, p + up * 0.1, velocity=(0, 0, 3.9 * s), speed=3.0 * s, spread=(1, 1, 0.5), size=0.06 * s,
                            life=1.1, jitter=0.15 * s, variety=0.5)
            self.wave.fire(floor, 2.2 * s, "lime", time=self.t0, length=0.6, power=0.55)
        elif e == "shadow":
            self.pool.emit(1, (at.x, at.y, g + 0.02), size=1.15 * s, life=2.6, rot=0, variety=0.0)
            self.dark.emit(34, p + up * 0.3 * s, velocity=(0, 0, 0.5), speed=1.7 * s, spread=(1, 1, 0.5), size=0.5 * s, life=1.5,
                           jitter=0.25 * s, variety=0.4)
            self.sparks.burst(p + up * 0.4, 30, speed=2.5 * s, up=1.2, size=0.018, life=1.2)
            self.wave.fire(floor, 2.4 * s, "night", time=self.t0, length=0.55, power=0.7)
        elif e == "light":
            self.stars.emit(60, p + up * 0.6 * s, speed=2.2 * s, size=0.13 * s, life=2.0, jitter=0.4 * s)
            self.wave.fire(floor, 3.5 * s, "cream", time=self.t0, length=0.7, power=0.9)
            self.wave.fire(floor, 2.2 * s, "yellow", time=self.t0 + 0.22, length=0.7, power=0.6)
        elif e == "arcane":
            self.stars.emit(30, p + up * 0.8 * s, speed=1.6 * s, size=0.1 * s, life=1.6, jitter=0.5 * s)
            self.wave.fire(floor, 3.0 * s, "orchid", time=self.t0 + self.BREAK, length=0.6)
            self._broken = False

    # ---- průběh ---------------------------------------------------------------------------------------
    BREAK = 1.55            # arkána: kdy se runy rozpadnou (vteřiny po začátku)

    def tick(self, st) -> None:
        if self.gather is not None:
            self._windup(st)
        if self.time is not None and self.t0 is None and st.time >= self.time:
            self.fire(t=self.time)
        if self.t0 is None:
            if self.gather is None:
                self.glow.power, self.lamp.data.energy = 0.0, 0.0
            return
        x = st.time - self.t0
        s, at, e, g = self.scale, self.at, self.element, self.g
        hot, body, rim = ELEMENT_COLORS[e]
        if e == "poison":
            hot = body                                   # záblesk jedu je zelený, ne žlutobílý
        flash = 0.0 if x < 0 else math.exp(-x * 9.0) * min(1.0, x * 40 + 0.3)
        glow_at = at + V((0, 0, 0.5 * s))
        self.glow.at, self.glow.color = glow_at, hot if x < 0.08 else body
        self.glow.size = (0.5 + 0.8 * (1 - math.exp(-x * 8))) * s
        self.glow.power = {"wind": 0.0, "shadow": 0.0, "lightning": 0.0, "earth": 0.3}.get(e, 0.8) * flash * self.strength
        self.lamp.location = glow_at
        self.lamp.data.color = kit.col(body)[:3]
        light = {"shadow": 0.0, "poison": 0.5, "earth": 0.3, "wind": 0.0, "arcane": 0.1, "lightning": 0.0}.get(e, 1.0)
        self.lamp.data.energy = 1400.0 * light * s * s * flash * _flicker(st.time, self.seed, 0.6) * self.strength
        up = np.array((0, 0, 1), np.float32)
        if e == "fire":
            if 0.1 < x < 0.6:
                n = st.count(34)
                self.smoke.emit(n, (at.x, at.y, g + (0.6 + 0.7 * x) * s), velocity=(0, 0, 1.3), speed=0.7 * s,
                                spread=(1, 1, 0.5), size=0.3 * s, life=2.3, jitter=0.3 * s, variety=0.45)
            elif 0.6 <= x < 2.6:                       # z ohořelého místa stoupá slábnoucí pramen kouře
                n, self._fume = _rate(self._fume, 30.0 * (1.0 - 0.35 * (x - 0.6)), st.dt)
                if n:
                    self.smoke.emit(n, (at.x, at.y, g + 0.08), velocity=(0.12, 0.05, 0.5), speed=0.05 * s, size=0.15 * s,
                                    life=1.5, jitter=(0.08 * s, 0.08 * s, 0.05), variety=0.3)
        elif e == "ice":
            self._ice(x)
        elif e == "wind":
            self._swirl(x, st.dt)
        elif e == "earth":
            self._crack(x)
        elif e == "poison":
            if x < 2.6:
                n = st.count(30) if x > 0.15 else 0
                rng = np.random.default_rng(int(st.time * 1000) + self.seed)
                if n:
                    reach = np.sqrt(rng.random(n)) * 0.95 * s * min(1.0, 0.4 + x)
                    a = rng.uniform(0, TAU, n)
                    size = (0.035 + 0.09 * rng.random(n) ** 2) * s
                    spots = np.stack([at.x + np.cos(a) * reach, at.y + np.sin(a) * reach, g + 0.03 + size * 0.8], axis=1)
                    idx = self.bubbles.emit(n, spots.astype(np.float32), life=0.9, variety=0.5)
                    self.bubbles.base[idx] = size
        elif e == "shadow":
            self._tendrils(x)
            if 0.1 < x < 1.5:
                self.dark.emit(st.count(26), (at.x, at.y, g + 0.2 * s), velocity=(0, 0, 0.4), speed=0.3 * s,
                               size=0.4 * s, life=1.2, jitter=(0.6 * s, 0.6 * s, 0.08 * s), variety=0.4)
        elif e == "light":
            self._rays(x)
            if x < 0.9:
                self.stars.emit(st.count(40), (at.x, at.y, g + 0.4 * s), velocity=(0, 0, 1.6 * s), speed=0.7 * s,
                                size=0.09 * s, life=1.3, jitter=(0.5 * s, 0.5 * s, 0.2 * s))
        elif e == "arcane":
            self._runes(x)

    def _windup(self, st) -> None:
        """Před dopadem se v místě stahuje světlo: zmenšující se kruh a paprsky sbíhající se do středu."""
        tr = self.gather
        tr.clear()
        if self.time is None or self.t0 is not None:
            return
        w = (st.time - (self.time - self.windup)) / self.windup
        if not 0 < w < 1:
            self.glow.power, self.lamp.data.energy = 0.0, 0.0
            return
        s, at = self.scale, self.at
        hot, body, rim = ELEMENT_COLORS[self.element]
        c = _col(body)
        c[3] = 0.9 * w
        z = self.g + 0.04
        tr.ring((at.x, at.y, z), (0.15 + 1.5 * (1 - w) ** 1.5) * s, 0.05 * s, c, points=40, wobble=0.04, seed=self.seed)
        for k in range(10):
            a = k / 10 * TAU + rand(k, self.seed + 70)
            out = np.array((math.cos(a), math.sin(a), 0.15), np.float32)
            far, near = (1.9 - 1.5 * w) * s, (1.3 - 1.2 * w) * s
            pts = _np(at) + np.array((0, 0, 0.3 * s), np.float32) + np.outer(np.array((far, (far + near) / 2, near)), out)
            cc = np.tile(c, (3, 1))
            cc[:, 3] = np.array((0.0, 0.5, 1.2)) * w
            tr.line(pts, np.array((0.01, 0.03, 0.045)) * s, cc)
        self.glow.at, self.glow.color = at + V((0, 0, 0.3 * s)), body
        self.glow.size, self.glow.power = (0.5 - 0.25 * w) * s, 0.5 * w * w
        self.lamp.location, self.lamp.data.color = at + V((0, 0, 0.4 * s)), kit.col(body)[:3]
        self.lamp.data.energy = 50.0 * w * w * s * s

    def _ice(self, x: float) -> None:
        s, at, g = self.scale, self.at, self.g
        # krystaly: vyrazí ze země s překmitem, stojí a po 1,7 s se rozpadnou
        for i, (obj, length) in enumerate(self.crystals):
            a, r, tilt, turn = self._spots[i]
            y = (x - 0.025 * i) / 0.14
            grow = 0.0 if y <= 0 else (1.0 + 0.22 * math.sin(min(y, 2.0) * math.pi) * (y < 2.0) if y >= 1 else 1 - (1 - y) ** 3)
            gone = clamp((x - 1.7 - 0.05 * i) / 0.22)
            k = grow * (1 - gone)
            obj.hide_render = k <= 0.01 or not self.visible
            obj.location = (at.x + math.cos(a) * r, at.y + math.sin(a) * r, g + 0.22 * length * k)
            obj.rotation_euler = (0.0, tilt, a)
            obj.rotation_euler.rotate_axis("Z", turn)
            obj.scale = (0.7 + 0.3 * k, 0.7 + 0.3 * k, k)
            if gone > 0 and not getattr(self, "_shattered", False):
                self._shattered = True
                self.stars.emit(46, (at.x, at.y, g + 0.5 * s), speed=2.2 * s, size=0.11 * s, life=1.0, jitter=0.4 * s)
                self.mist.emit(12, (at.x, at.y, g + 0.3 * s), velocity=(0, 0, 0.4), speed=1.2 * s, size=0.2 * s, life=1.2,
                               jitter=0.3 * s)
        if x < 0.8:
            self.stars.emit(self.st.count(14), (at.x, at.y, g + 0.8 * s), speed=1.0 * s, size=0.09 * s,
                            life=1.0, jitter=0.7 * s)
        # jinovatka: větvený obrazec se rozběhne po zemi a do 3 s roztaje
        tr = self.trails
        tr.clear()
        if x > 3.0:
            return
        white, ice = _col("white"), _col("ice")
        melt = 1 - clamp((x - 1.9) / 1.1)
        for pts, start, power in getattr(self, "_frost", []):
            grow = clamp((x / 0.34 - start) / max(0.2, 1 - start))
            m = int(len(pts) * grow)
            if m < 2:
                continue
            w = np.linspace(0.075, 0.016, len(pts))[:m] * s * power
            c = np.tile(ice, (m, 1))
            c[:, 3] = 0.55 * melt
            tr.line(pts[:m], w * 2.2, c, flat=True)
            c = np.tile(white, (m, 1))
            c[:, 3] = 0.95 * melt
            tr.line(pts[:m] + np.array((0, 0, 0.004), np.float32), w, c, flat=True)

    def _swirl(self, x: float, dt: float) -> None:
        """Vír: stuhy stoupají po spirále trychtýřem (dole úzký, nahoře široký), osa se lehce vlní."""
        tr, at, s, g = self.trails, self.at, self.scale, self.g
        tr.clear()
        top = 2.3 * s
        if x < 2.1:
            live = clamp(x / 0.25) * (1 - clamp((x - 1.35) / 0.7))
            white, mint = _col("white"), _col("mint")
            for k in range(18):
                turn = 7.0 + 3.0 * rand(k, self.seed)
                rise = (0.9 + 1.0 * rand(k, self.seed + 1)) * s
                head = (rand(k, self.seed + 2) * top + rise * x) % top
                m = 18 + int(16 * rand(k, self.seed + 3))
                j = np.arange(m)
                z = np.clip(head - j * 0.022 * s, 0.0, None)
                a = k * 2.4 + turn * x - j * 0.14
                rad = (0.16 + 0.85 * (z / top) ** 1.1) * s * (0.9 + 0.2 * rand(k, self.seed + 4))
                cx = at.x + 0.14 * s * np.sin(x * 3.0 + z * 1.3)
                cy = at.y + 0.14 * s * np.cos(x * 2.6 + z * 1.1)
                pts = np.stack([cx + np.cos(a) * rad, cy + np.sin(a) * rad, g + 0.08 + z], axis=1)
                tail = 1 - j / (m - 1)
                edge = np.clip(z / (0.25 * s), 0, 1) * (1 - (z / top) ** 3)
                c = np.tile(white if k % 3 else mint, (m, 1))
                c[:, 3] = 0.75 * live * tail * np.sin(np.clip(j / 3, 0, 1) * math.pi / 2) * edge
                tr.line(pts, (0.03 + 0.08 * rand(k, self.seed + 5)) * s * (0.35 + 0.65 * tail), c)
        # prach u země: vír ho pořád nabírá a vytahuje do trychtýře, takže je vidět jeho tvar
        if 0.0 <= x < 1.3:
            n, self._stir = _rate(getattr(self, "_stir", 0.0), 75.0, dt)
            if n:
                a = self.dust.soft.rng().uniform(0, TAU, n)
                ring = np.stack([at.x + np.cos(a) * 0.45 * s, at.y + np.sin(a) * 0.45 * s, np.full(n, g + 0.08)], axis=1)
                self.dust.soft.emit(n, ring.astype(np.float32), size=0.28 * s, life=1.2, variety=0.4, power=0.55)
        # listí a prach: vír je vtáhne, krouží a stoupají s ním, po 1,4 s je pustí a lístky odletí
        for lv in (self.leaves, self.dust.soft):
            alive = lv.age < lv.life
            if x >= 1.4 or not alive.any():
                continue
            rel = lv.pos[alive] - _np(at)
            z = np.clip(rel[:, 2] / top, 0, 1)
            rel[:, 2] = 0
            dist = np.linalg.norm(rel, axis=1, keepdims=True) + 1e-4
            out = rel / dist
            around = np.stack([-out[:, 1], out[:, 0], np.zeros(len(out))], axis=1)
            want = around * (4.6 * s) + out * ((0.16 + 0.85 * z[:, None] ** 1.1) * s - dist) * 4.0 \
                + np.array((0, 0, 1.5 * s), np.float32)
            lv.vel[alive] += (want.astype(np.float32) - lv.vel[alive]) * min(1.0, 7.0 * dt)

    def _crack(self, x: float) -> None:
        self.trails.clear()
        self.glint.clear()
        grow = clamp(x / 0.25)
        heal = clamp((x - 1.2) / 1.6)
        dark, gold = _col("umber"), _col("gold")
        for pts in getattr(self, "_cracks", []):
            m = max(2, int(len(pts) * grow))
            w = np.linspace(0.08, 0.015, m) * self.scale
            c = np.tile(dark, (m, 1))
            c[:, 3] = 0.9 * (1 - heal)
            self.trails.line(pts[:m], w, c, flat=True)
            c = np.tile(gold, (m, 1))
            c[:, 3] = 1.6 * (1 - heal) * math.exp(-x * 1.5)
            self.glint.line(pts[:m] + np.array((0, 0, 0.004), np.float32), w * 0.45, c, flat=True)

    def _tendrils(self, x: float) -> None:
        """Úponky: hrot leze napřed a hledá cestu, tělo se za ním vlní; po 1,5 s se stáhnou zpět do louže stínu.
        Čtyři se zvednou ze země jako pařáty (hloubka). Černé s tenkým tmavým lemem."""
        tr, at, s, g = self.trails, self.at, self.scale, self.g
        tr.clear()
        if x > 2.7:
            return
        black, rim = _col("black"), _col("plum")
        for k in range(13):
            claw = k >= 9
            delay = 0.15 * rand(k, self.seed + 2) + (0.12 if claw else 0.0)
            grow = clamp((x - delay) / (0.5 if claw else 0.65))
            grow = 1 - (1 - grow) ** 3
            back = clamp((x - 1.5 - delay) / 0.9) ** 2
            frac = grow * (1 - back)
            if frac < 0.03:
                continue
            a0 = k / 9 * TAU + 0.6 * rand(k, self.seed) + (0.35 if claw else 0.0)
            m = 30
            u = np.linspace(0, frac, m)
            v = u / max(frac, 1e-3)                                  # 0 kořen, 1 hrot
            if claw:
                # pařát: vyroste ze země do oblouku a hrot se zahne dolů a ven
                high = (0.9 + 0.5 * rand(k, self.seed + 5)) * s
                out = 0.25 * s + u * (0.9 + 0.4 * rand(k, self.seed + 6)) * s
                sway = 0.12 * np.sin(u * 5.0 - x * 4.0 + k) * u
                a = a0 + sway
                z = g + 0.03 + high * np.sin(u * math.pi * 0.82) * (0.9 + 0.1 * math.sin(x * 5.0 + k))
                pts = np.stack([at.x + np.cos(a) * out, at.y + np.sin(a) * out, z], axis=1)
                width = (0.2 * (1 - v ** 1.3) + 0.012) * s
            else:
                length = (1.5 + 1.3 * rand(k, self.seed + 1)) * s
                r = 0.1 * s + u * length
                wig = 0.5 * np.sin(u * 9.0 - x * 3.5 + k * 1.7) * u + 0.25 * np.sin(u * 4.0 + x * 1.3 + k) * u
                a = a0 + wig * 0.35 / np.maximum(r / s, 0.35) + u ** 2 * 1.6 * (rand(k, self.seed + 3) - 0.5)
                pts = np.stack([at.x + np.cos(a) * r, at.y + np.sin(a) * r, np.full(m, g + 0.03)], axis=1)
                width = (0.3 * (1 - v ** 1.5) + 0.02) * s * (0.6 + 0.4 * grow)
            c = np.tile(rim, (m, 1))
            c[:, 3] = 0.6
            tr.line(pts, width * 1.3 + 0.02 * s, c, flat=not claw)
            c = np.tile(black, (m, 1))
            c[:, 3] = 0.97
            tr.line(pts + np.array((0, 0, 0.004), np.float32), width, c, flat=not claw)

    def _rays(self, x: float) -> None:
        """Sloup světla a paprsky vzhůru: každý vyšlehne ze středu, protáhne se do špičky, odpoutá se a dohasne."""
        tr, at, s, g = self.trails, self.at, self.scale, self.g
        tr.clear()
        if x > 2.0:
            return
        cream, white = _col("cream"), _col("white")
        center = np.array((at.x, at.y, g + 0.25 * s), np.float32)
        f = np.linspace(0, 1, 9)
        for k in range(18):
            y = (x - 0.34 * rand(k, self.seed + 3)) / (0.55 + 0.6 * rand(k, self.seed + 4))
            if not 0 < y < 1:
                continue
            az = k / 18 * TAU + 0.3 * rand(k, self.seed) + x * 0.5
            el = math.radians(34 + 48 * rand(k, self.seed + 1))
            d = np.array((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)), np.float32)
            length = (1.5 + 2.3 * rand(k, self.seed + 2)) * s
            r0 = 0.15 * s + length * 0.6 * y * y
            r1 = 0.15 * s + length * (1 - (1 - y) ** 2.5)
            pts = center + np.outer(r0 + (r1 - r0) * f, d)
            c = np.tile(cream, (9, 1))
            c[:, 3] = 1.5 * math.sin(math.pi * y) ** 0.7 * (1 - 0.6 * f * f) * np.clip(f * 6, 0, 1)
            tr.line(pts, (0.17 * (1 - f) ** 1.2 + 0.012) * s * (0.5 + 0.5 * rand(k, self.seed + 5)), c)
        if x < 0.9:
            fade = (1 - x / 0.9) ** 1.5 * min(1.0, x * 20)
            pts = np.array((at.x, at.y, g), np.float32) + np.outer(f * 4.4 * s, np.array((0, 0, 1), np.float32))
            for tone, wide, power in ((cream, 0.75, 0.7), (white, 0.3, 1.4)):
                c = np.tile(tone, (9, 1))
                c[:, 3] = power * fade * (1 - f ** 1.5)
                tr.line(pts, wide * s * (0.4 + 0.6 * (1 - x / 0.9)) * (1 - 0.4 * f), c)

    def _runes(self, x: float) -> None:
        """Pečeť na zemi se nakreslí tahem, runy nad ní obíhají, postupně se rozsvítí a v čase BREAK se rozpadnou."""
        at, s, g, tr = self.at, self.scale, self.g, self.trails
        tr.clear()
        end = self.BREAK
        if x > end + 0.6:
            self.runes.size[:] = 0
            self.glyphs.size[:] = 0
            return
        draw = clamp(x / 0.4)
        hold = 1 - clamp((x - end) / 0.3)
        gone = clamp((x - end) / 0.3)
        pink, orchid, white = _col("pink"), _col("orchid"), _col("white")
        big = 1.45 * s
        z = g + 0.035
        spin = x * 0.5

        def arc(radius, start, sweep, width, color, power):
            n = max(2, int(64 * abs(sweep) / TAU) + 2)
            a = start + np.linspace(0, sweep, n)
            pts = np.stack([at.x + np.cos(a) * radius, at.y + np.sin(a) * radius, np.full(n, z)], axis=1)
            c = np.tile(color, (n, 1))
            c[:, 3] = power * hold
            tr.line(pts, width, c, flat=True)

        arc(big, spin, TAU * draw, 0.05 * s, orchid, 1.3)
        arc(big * 0.72, -spin * 1.6, -TAU * draw, 0.03 * s, pink, 1.1)
        for k in range(6):                                           # šesticípá hvězda: tahy přibývají jeden po druhém
            show = clamp(draw * 7 - k)
            if show <= 0:
                continue
            a0, a1 = -spin * 1.6 + k / 6 * TAU, -spin * 1.6 + (k + 2) / 6 * TAU
            p0 = np.array((at.x + math.cos(a0) * big * 0.72, at.y + math.sin(a0) * big * 0.72, z), np.float32)
            p1 = np.array((at.x + math.cos(a1) * big * 0.72, at.y + math.sin(a1) * big * 0.72, z), np.float32)
            c = np.tile(pink, (2, 1))
            c[:, 3] = 0.9 * hold
            tr.line(np.stack([p0, p0 + (p1 - p0) * show]), 0.022 * s, c, flat=True)
        # runy pečeti mezi kruhy (leží na zemi, hlavou ven)
        n = self.glyphs.count
        a = spin + np.arange(n) / n * TAU
        pos = np.stack([at.x + np.cos(a) * big * 0.86, at.y + np.sin(a) * big * 0.86, np.full(n, z + 0.005)], axis=1)
        c = np.tile(pink, (n, 1))
        c[:, 3] = 1.5 * np.clip(draw * (n + 1) - np.arange(n), 0, 1) * (1 - gone * 0.5)
        self.glyphs.show(pos.astype(np.float32), np.full(n, 0.115 * s, np.float32), c)
        self.glyphs.rot[:n] = a - math.pi / 2
        self.glyphs.param[:n] = (np.arange(n) * 5 + self.seed) % 24
        self.glyphs.phase[:n] = 0.7 * gone + 0.3 * gone * gone
        # runy nad pečetí: obíhají, jedna po druhé se rozsvítí, pak se rozpadnou
        m = self.runes.count
        idx = np.arange(m)
        a = idx / m * TAU - x * 0.9
        lit = np.clip((x - 0.25 - 0.13 * idx) / 0.1, 0, 1)
        pop = np.clip(1 - np.abs((x - 0.3 - 0.13 * idx) / 0.12), 0, 1)
        high = g + (0.8 + 0.1 * np.sin(x * 2.0 + idx * 1.7)) * s + 0.25 * s * gone
        pos = np.stack([at.x + np.cos(a) * 1.0 * s, at.y + np.sin(a) * 1.0 * s, high], axis=1)
        c = np.tile(_col("violet"), (m, 1))
        c[lit > 0.5] = orchid * 0.6 + pink * 0.4
        c[:, 3] = (0.55 + 0.45 * lit) * clamp(x / 0.2)
        self.runes.show(pos.astype(np.float32), (0.29 * s * (1 + 0.3 * pop) * (1 + 0.35 * gone)).astype(np.float32), c)
        self.runes.param[:m] = (idx * 7 + 3 + self.seed) % 24
        self.runes.phase[:m] = 0.7 * (gone > 0) + 0.3 * gone
        self.runes.rot[:m] = 0.12 * np.sin(x * 1.5 + idx * 2.0)
        if gone > 0 and not self._broken:
            self._broken = True
            for p in pos:
                self.stars.emit(14, p, speed=2.4 * s, size=0.085 * s, life=0.9, jitter=0.1 * s)
        elif x < end and lit.max() > 0:
            self.stars.emit(self.st.count(14), (at.x, at.y, g + 0.5 * s), velocity=(0, 0, 0.8 * s), speed=0.5 * s,
                            size=0.07 * s, life=1.1, jitter=(0.8 * s, 0.8 * s, 0.3 * s))


# ======================================================================================================
# Nabíjení a střela
# ======================================================================================================

def _unit(n: np.ndarray, salt: float) -> np.ndarray:
    """Stálé náhodné směry (jednotkové vektory) pro čísla n."""
    z = _hash(n, salt) * 2 - 1
    a = _hash(n, salt + 5.0) * TAU
    r = np.sqrt(np.clip(1 - z * z, 0, 1))
    return np.stack([np.cos(a) * r, np.sin(a) * r, z], axis=1).astype(np.float32)


class Charge(Effect):
    """Kouzlo se nabíjí v dlani nebo na hrotu hole: ze všech stran se do bodu stahují světelné stopy a jiskry, roste
    a tepe jádro a jeho světlo na postavě. Každý snímek nastav at (např. actor.staff_top()) a amount 0..1.
    Když amount klesne zpět k nule, ohlásí se "cast" (vypuštění) s délkou nabíjení; sound=False to vypne."""

    def __init__(self, st, element: str = "arcane", seed: int = 0, sound: bool = True, size: float = 1.0) -> None:
        super().__init__(st)
        hot, body, rim = ELEMENT_COLORS[element]
        self.element, self.seed, self.sound, self.size = element, seed, sound, size
        self.at, self.amount = V((0, 0, 0)), 0.0
        self.tones = (_col(hot), _col(body), _col(rim if element != "shadow" else "orchid"))
        self.streaks = Trails(st, 16 * 4, "add", near=0.3, name="charge_streaks")
        self.soft = Soft(st, 200, "glow", "add", size=[(0, 0.4), (0.7, 1.0), (1, 0.3)], alpha=[(0, 0), (0.3, 1), (1, 0.6)],
                         colors=[rim, body, hot], drag=0.0, seed=seed, name="charge")
        self.glow = Glow(st, self.at, body, 0.0, 0.0)
        self.core = Glow(st, self.at, hot, 0.0, 0.0)
        self.lamp = _lamp(st, self.at, body, 0.1)
        self._acc, self._since, self._peak = 0.0, None, 0.0

    def tick(self, st) -> None:
        a = clamp(self.amount) * self.strength
        t = st.time
        # v celku (daleko od kamery) nabíjení roste, aby nezůstala jiskra velká pár pixelů
        k = self.size * max(1.0, min(2.6, float(_pixels(st, _np(self.at)[None, :], 1.0)[0]) / 0.0052))
        if a > 0.01 and self._since is None:
            self._since, self._peak = t, 0.0
        self._peak = max(self._peak, a)
        if a <= 0.01 and self._since is not None:
            if self.sound and self._peak > 0.3:
                st.emit("cast", self.at, 1.0, element=self.element, charge=round(t - self._since, 2))
            self._since = None
        at = _np(self.at)
        self.streaks.clear()
        if a > 0.01:
            hot, body, rim = self.tones
            for i in range(16):
                cyc = t * (2.3 + 1.4 * rand(i, self.seed)) + rand(i, self.seed + 1)
                n = math.floor(cyc)
                y = cyc - n
                d = _unit(np.array([n * 7.0 + i * 13.0]), 1.0 + self.seed)[0]
                d[2] = abs(d[2]) * 0.8 + 0.1 * (d[2] > 0)               # spíš shora a ze stran než ze země
                turn = y * 1.1 * (1 if i % 2 else -1)                   # stopa se cestou stáčí do spirály
                c0, s0 = math.cos(turn), math.sin(turn)
                d = np.array((d[0] * c0 - d[1] * s0, d[0] * s0 + d[1] * c0, d[2]), np.float32)
                near = ((0.55 + 0.3 * rand(i, self.seed + 2)) * (1 - y) ** 1.4 + 0.03) * k
                far = near + (0.16 * (1 - y) + 0.04) * k
                pts = at + np.outer(np.array((far, (far + near) * 0.5, near)), d)
                c = np.stack([rim, body, hot])
                c[:, 3] = np.array((0.0, 0.7, 1.5)) * a * math.sin(math.pi * y) ** 0.5
                self.streaks.line(pts, np.array((0.006, 0.026, 0.04)) * k, c)
        n, self._acc = _rate(self._acc, 40.0 * a, st.dt)
        if n:
            rng = self.soft.rng()
            d = rng.normal(size=(n, 3)).astype(np.float32)
            d /= np.linalg.norm(d, axis=1, keepdims=True)
            idx = self.soft.emit(n, at + d * 0.4 * k, size=0.016 * k, life=0.4, power=1.2)
            self.soft.vel[idx] = -d * k
        pulse = 1 + 0.14 * math.sin(t * 20) * a
        self.glow.at = self.core.at = self.at
        self.glow.size, self.glow.power = (0.14 + 0.34 * a) * pulse * k, 0.8 * a
        self.core.size, self.core.power = (0.045 + 0.1 * a) * pulse * k, 1.6 * a
        self.lamp.location = self.at
        # světlo na postavě; plochu kolem předem nebarví (ve dne slabší, s velikostí záře neroste)
        self.lamp.data.energy = 130.0 * a * a * pulse * self.size * (1.0 - 0.45 * st.day_level())


class Bolt(Effect):
    """Střela živlu od sesilatele k cíli – kouzlo má příčinu i dráhu: nabití u zdroje (Charge), let s ocasem
    a odletujícími částicemi, dopad (Impact). Hlásí zvuky "cast" (nabití a vypuštění), "whoosh" (let) a "impact".

        bolt = vfx.Bolt(st, "fire")                       # v build()
        bolt.cast(hero, target, 3.0)                      # hrdina v čase 3,0 začne kouzlit (gesto cast), střela
                                                          # vyletí z hrotu hole v polovině gesta a dopadne do target
        bolt.launch(source, target, time, charge=0.8)     # bez figurky: source = bod nebo funkce, která ho vrací

    element = živel (barvy, tvar střely a dopad), speed = rychlost letu (m/s), scale = velikost střely i dopadu,
    arc = prohnutí dráhy (podíl vzdálenosti; 0 = přímka), impact = False vypne dopad (střela jen doletí a zhasne).
    Jedna Bolt umí víc výstřelů po sobě (další až po dopadu předchozí). Čas dopadu: .hit_time (po launch)."""

    #: živel: (tvar odletujících částic, míchání, barvy, velikost, tíha, život)
    SHED = {
        "fire": ("puff", "mix", [(0, "yellow"), (0.3, "orange"), (0.7, "red"), (1.0, "umber")], 0.09, 0.6, 0.45),
        "ice": ("star", "add", ["white", "ice", "cyan"], 0.07, -0.6, 0.6),
        "lightning": ("glow", "add", ["white", "ice", "sky"], 0.03, -2.0, 0.3),
        "wind": ("leaf", "lit", ["leaf", "lime", "gold"], 0.045, -0.8, 0.8),
        "earth": ("chunk", "lit", ["umber", "bark", "tan"], 0.06, -6.0, 0.6),
        "poison": ("drop", "mix", ["lime", "leaf", "moss"], 0.035, -5.0, 0.55),
        "shadow": ("smoke", "mix", ["black", "plum"], 0.17, 0.3, 0.5),
        "light": ("star", "add", ["white", "cream", "yellow"], 0.07, 0.3, 0.6),
        "arcane": ("star", "add", ["white", "pink", "orchid"], 0.07, 0.0, 0.6),
    }

    def __init__(self, st, element: str, speed: float = 13.0, scale: float = 1.0, arc: float = 0.06, impact: bool = True,
                 ground=None, seed: int = 0) -> None:
        super().__init__(st)
        if element not in ELEMENT_COLORS:
            raise ValueError(f"Neznámý živel {element}")
        self.element, self.speed, self.scale, self.arc, self.seed = element, speed, scale, arc, seed
        hot, body, rim = ELEMENT_COLORS[element]
        self.charge = Charge(st, element, seed=seed, sound=False, size=scale)
        shape, blend, colors, size, gravity, life = self.SHED[element]
        self.shed_size, self.shed_life = size * scale, life
        self.shed = Soft(st, 160, shape, blend, size=[(0, 0.6), (0.3, 1.0), (1, 0.4)], alpha=[(0, 0), (0.1, 1), (0.7, 0.9), (1, 0)],
                         colors=colors, gravity=gravity, drag=1.5, turbulence=1.0, spin=200, stretch=0.03 if shape == "drop" else 0.0,
                         seed=seed + 1, name="bolt_shed")
        dark = element == "shadow"
        self.tail = Trails(st, 3 * st.frames24(24), "mix" if dark else "add", near=0.4, name="bolt_tail")
        self.tail_tones = (_col("black"), _col("plum")) if dark else (_col(hot), _col(body))
        self.head = Glow(st, (0, 0, 0), hot, 0.0, 0.0)
        self.halo = Glow(st, (0, 0, 0), body if not dark else "violet", 0.0, 0.0)
        self.lamp = _lamp(st, (0, 0, 0), body, 0.15)
        self.rock = None
        if element in ("earth", "ice"):
            mesh = rock_mesh(f"bolt_rock{seed}", 0.14 * scale, seed) if element == "earth" else shard_mesh(
                f"bolt_shard{seed}", 0.5 * scale, 0.07 * scale)
            self.rock = st.add("bolt_body", mesh, st.toon)
            self.rock.hide_render = True
        self.impact = Impact(st, element, scale=scale, ground=ground, seed=seed + 2) if impact else None
        self.shots: list = []
        self.hit_time = None
        self._path: list = []
        self._acc = 0.0

    def launch(self, source, target, time: float, charge: float = 0.8) -> float:
        """Naplánuje výstřel: od time − charge se u zdroje nabíjí, v čase time střela vyletí a doletí do target.
        source = bod, nebo funkce bez parametrů, která vrací bod (hrot hole, dlaň – sleduje se každý snímek).
        Vrací čas dopadu (ze vzdálenosti od zdroje v okamžiku plánování)."""
        src = source if callable(source) else (lambda at=_v(source): at)
        dist = (_v(target) - _v(src())).length
        self.shots.append({"src": src, "target": _v(target), "time": time, "charge": charge, "flight": max(0.12, dist / self.speed),
                           "state": 0, "from": None})
        self.hit_time = time + max(0.12, dist / self.speed)
        return self.hit_time

    def cast(self, actor, target, time: float, strength: float = 1.0) -> float:
        """Figurka (puppet.Actor) v čase time začne gesto cast; střela vyletí z hrotu její hole (nebo z dlaně)
        v polovině gesta a doletí do target. Vrací čas dopadu."""
        length = GESTURES["cast"][1]
        actor.do(time, "cast", _v(target), strength=strength)
        return self.launch(actor.staff_top, target, time + length * CAST_PEAK, charge=length * CAST_PEAK * 0.9)

    def tick(self, st) -> None:
        t, k = st.time, self.scale
        self.charge.amount = 0.0
        flying = None
        for shot in self.shots:
            start = shot["time"] - shot["charge"]
            if shot["state"] == 0 and t >= start:
                shot["state"] = 1
                st.emit("cast", shot["src"](), 1.0, t=shot["time"], element=self.element, charge=round(shot["charge"], 2))
            if shot["state"] == 1:
                if t < shot["time"]:
                    self.charge.at = shot["src"]()
                    w = (t - start) / max(shot["charge"], 1e-3)
                    self.charge.amount = w * w * (3 - 2 * w)
                    continue
                shot["state"], shot["from"] = 2, _v(shot["src"]())
                shot["flight"] = max(0.12, (shot["target"] - shot["from"]).length / self.speed)
                self.hit_time = shot["time"] + shot["flight"]
                st.emit("whoosh", shot["from"], 0.8, t=shot["time"], length=round(shot["flight"], 2))
                self._path = []
            if shot["state"] == 2:
                u = (t - shot["time"]) / shot["flight"]
                if u >= 1.0:
                    shot["state"] = 3
                    if self.impact is not None:
                        self.impact.fire(shot["target"], t=shot["time"] + shot["flight"])
                    continue
                flying = (shot, u)
        self.tail.clear()
        if flying is None:
            self.head.power = self.halo.power = 0.0
            self.lamp.data.energy = 0.0
            if self.rock is not None:
                self.rock.hide_render = True
            return
        shot, u = flying
        a, b = shot["from"], shot["target"]
        span = (b - a).length

        def where(x):
            return a.lerp(b, x) + V((0, 0, self.arc * span * 4 * x * (1 - x)))

        pos = where(u)
        ahead = (where(min(1.0, u + 0.02)) - pos).normalized()
        self._path.append(_np(pos))
        path = np.array(self._path[-st.frames24(22):], np.float32)
        n = len(path)
        wob = noise(t * 9.0, self.seed + 9)
        if n >= 2:
            f = np.linspace(0, 1, n)                                    # 0 konec ocasu, 1 hlava
            hot, body = self.tail_tones
            for tone, wide, power in ((body, 0.3, 0.55), (hot, 0.12, 1.3)):
                c = np.tile(tone, (n, 1))
                c[:, 3] = power * f ** 1.4 * (0.97 if self.element == "shadow" else 1.0)
                self.tail.line(path, wide * k * (0.15 + 0.85 * f ** 0.8) * (1 + 0.12 * wob), c)
            if self.element == "lightning" and n >= 4:
                rng = np.random.default_rng(int(t * 240) + self.seed)
                kink = _refine(path[::3] if n > 9 else path, 1, 0.35, rng)
                c = np.tile(_col("white"), (len(kink), 1))
                c[:, 3] = 2.0 * np.linspace(0.1, 1.0, len(kink))
                self.tail.line(kink, 0.035 * k, c)
        rate = 70.0 if self.element not in ("earth", "poison") else 45.0
        m, self._acc = _rate(self._acc, rate, st.dt)
        if m:
            self.shed.emit(m, _np(pos), velocity=tuple(-ahead * self.speed * 0.12), speed=0.9, size=self.shed_size,
                           life=self.shed_life, jitter=0.06 * k, variety=0.5)
        pulse = 1 + 0.15 * wob
        dark = self.element == "shadow"
        self.head.at = self.halo.at = pos
        self.head.size, self.head.power = 0.14 * k * pulse, 0.0 if dark else 1.6
        self.halo.size, self.halo.power = 0.5 * k * pulse, 0.5 if not dark else 0.35
        self.lamp.location = pos
        self.lamp.data.energy = 0.0 if dark else 80.0 * k * pulse * (1.0 - 0.9 * st.day_level())
        if self.rock is not None:
            self.rock.hide_render = not self.visible
            self.rock.location = pos
            if self.element == "ice":
                self.rock.rotation_euler = ahead.to_track_quat("Z", "Y").to_euler()
            else:
                self.rock.rotation_euler = (t * 9.0, t * 7.0, t * 5.0)


class Throw(Effect):
    """Hozený předmět (kámen, …) – příčina šplouchnutí nebo dopadu: leží na zemi, postava ho nese v ruce, pak letí
    obloukem do cíle, točí se a při dopadu zavolá on_land(místo, čas).

        stone = vfx.Throw(st, size=0.1)                   # v build(); mesh = vlastní síť místo kamene
        stone.lie(bod)                                    # kde leží, než ho někdo zvedne
        stone.launch(lambda: hero.hand_world("b"), target, time=5.0, hold=2.0,
                     on_land=lambda at, t: splash.fire(at, 1.0, t))

    source = bod nebo funkce bez parametrů (dlaň postavy), hold = kolik vteřin před hodem už je předmět v ruce,
    speed = rychlost letu (m/s), height = výška oblouku (výchozí podle vzdálenosti). Čas dopadu: .land_time."""

    def __init__(self, st, mesh=None, size: float = 0.1, seed: int = 0) -> None:
        super().__init__(st)
        greys = ((0.3, 0.29, 0.28), (0.2, 0.195, 0.19), (0.4, 0.39, 0.37), (0.25, 0.24, 0.235))
        self.obj = st.add("thrown", mesh or rock_mesh(f"thrown{seed}", size, seed, greys), st.toon)
        self.obj.hide_render = True
        self.rest, self.plan, self.land_time, self.seed = None, None, None, seed

    def lie(self, at) -> None:
        self.rest = _v(at)

    def launch(self, source, target, time: float, hold: float = 0.0, speed: float = 8.0, height: float | None = None,
               on_land=None) -> float:
        src = source if callable(source) else (lambda at=_v(source): at)
        self.plan = {"src": src, "target": _v(target), "time": time, "hold": hold, "speed": speed, "height": height,
                     "on_land": on_land, "from": None, "flight": None, "done": False}
        return time

    def tick(self, st) -> None:
        t, plan, obj = st.time, self.plan, self.obj
        if plan is None or t < plan["time"] - plan["hold"]:
            obj.hide_render = self.rest is None or not self.visible
            if self.rest is not None:
                obj.location = self.rest
            return
        if t < plan["time"]:
            obj.hide_render = not self.visible
            obj.location = plan["src"]()
            return
        if plan["from"] is None:
            plan["from"] = _v(plan["src"]())
            plan["flight"] = max(0.15, (plan["target"] - plan["from"]).length / plan["speed"])
            self.land_time = plan["time"] + plan["flight"]
            st.emit("whoosh", plan["from"], 0.4, t=plan["time"], length=round(plan["flight"], 2))
        u = (t - plan["time"]) / plan["flight"]
        if u >= 1.0:
            obj.hide_render = True
            if not plan["done"]:
                plan["done"] = True
                if plan["on_land"] is not None:
                    plan["on_land"](plan["target"], self.land_time)
            return
        a, b = plan["from"], plan["target"]
        high = plan["height"] if plan["height"] is not None else 0.16 * (b - a).length
        obj.hide_render = not self.visible
        obj.location = a.lerp(b, u) + V((0, 0, high * 4 * u * (1 - u)))
        obj.rotation_euler = (t * 11.0, t * 7.0 + self.seed, t * 5.0)

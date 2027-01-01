"""Efekty a kompars: částice z pixelů, záře, runy a herní sprity (bossové, vesničané).

Všechno jsou plošky natočené ke kameře. Částice žijí v numpy polích, takže jich mohou být tisíce
(boss složený z pixelů vlastního spritu, déšť jisker, sníh).
"""
from __future__ import annotations

import json
import math

import bpy
import numpy as np
from mathutils import Vector

from . import kit
from .timeline import rand

def _linear(rgb: np.ndarray) -> np.ndarray:
    """Pixely obrázku (Image.pixels vrací u 8bitových PNG hodnoty v sRGB) → lineární barvy pro vrcholy."""
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4).astype(np.float32)


_CORNERS = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], dtype=np.float32)


def colors(names) -> np.ndarray:
    """Jména z palety → pole barev pro částice."""
    return np.array([kit.col(n) for n in names], dtype=np.float32)


# ======================================================================================================
# Měkké částice
# ======================================================================================================

_QUAD_UV = np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32)
GRADIENT_STEPS = 24


def gradient(spec) -> np.ndarray:
    """Barevný přechod během života částice → pole GRADIENT_STEPS × 4 (lineární RGB a síla).

    spec: jméno z palety ("amber"), seznam jmen (rovnoměrně: ["white", "yellow", "orange", "red"]),
    nebo seznam (u, barva[, síla]) s u v 0..1. Barva je jméno palety nebo (r, g, b). Síla násobí průhlednost
    (u sčítaných částic jas), výchozí 1."""
    if isinstance(spec, np.ndarray) and spec.shape == (GRADIENT_STEPS, 4):
        return spec
    if isinstance(spec, str) or (isinstance(spec, tuple) and len(spec) in (3, 4) and isinstance(spec[0], (int, float))):
        spec = [spec]
    stops = []
    for i, item in enumerate(spec):
        if isinstance(item, (list, tuple)) and len(item) >= 2 and isinstance(item[0], (int, float)) and not (
                len(item) in (3, 4) and all(isinstance(v, (int, float)) for v in item)):
            u, color = item[0], item[1]
            power = item[2] if len(item) > 2 else 1.0
        else:
            u, color, power = (i / (len(spec) - 1) if len(spec) > 1 else 0.0), item, 1.0
        c = kit.col(color)
        stops.append((u, c[0], c[1], c[2], power))
    stops = np.array(sorted(stops), np.float32)
    grid = np.linspace(0.0, 1.0, GRADIENT_STEPS)
    out = np.empty((GRADIENT_STEPS, 4), np.float32)
    for k in range(4):
        out[:, k] = np.interp(grid, stops[:, 0], stops[:, k + 1])
    return out


def _curve(spec, default) -> np.ndarray:
    """Křivka během života: číslo, nebo [(u, hodnota), …] → body pro np.interp."""
    spec = default if spec is None else spec
    if isinstance(spec, (int, float)):
        spec = [(0.0, float(spec)), (1.0, float(spec))]
    return np.array(spec, np.float32)


def smoothstep(a: float, b: float, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _anchor(obj, points: np.ndarray, cam: np.ndarray, bias: float) -> np.ndarray:
    """Počátek objektu efektu do středu jeho částic: Blender řadí průhledné objekty podle počátku, takže kouř
    a záře různých efektů se kreslí ve správném pořadí. Sčítané vrstvy se posunou o kus ke kameře (kreslí se
    po prolínaných, záře se nepřekryje kouřem téhož efektu)."""
    center = points.mean(axis=0) if len(points) else np.zeros(3, np.float32)
    to_cam = cam - center
    center = center + to_cam / (np.linalg.norm(to_cam) + 1e-6) * min(bias, 0.5 * float(np.linalg.norm(to_cam)))
    obj.location = tuple(float(v) for v in center)
    return center.astype(np.float32)


class Soft:
    """Měkké částice: kulaté sprity s hladkým okrajem, které se během života vyvíjejí. Žádné čtverce.

    Každá částice má velikost, barvu, průhlednost a natočení podle křivek života (u = stáří / délka života 0..1):
      size   – násobek velikosti při vypuštění, např. [(0, 0.4), (0.3, 1.0), (1, 1.6)] (kouř roste)
      alpha  – průhlednost (u sčítaných jas), např. [(0, 0), (0.1, 1), (1, 0)]
      colors – barevný přechod během života (fx.gradient), např. ["white", "yellow", "orange", "red"]
    shape (kit.soft_material): soft, glow, smoke, puff, chunk, flame, ring, star, leaf, bubble, drop, rune, band;
    blend: add (světlo, oheň, jiskry), mix (prolnutý kouř bez stínování), lit (prolnutý a nasvícený scénou:
    sluncem, stínem a lampami z obou stran – kouř, prach, listí, mlha, sníh).
    Pohyb: gravity (m/s², záporná = padá), buoyancy (vztlak nahoru), drag (odpor), turbulence (víření, m/s²),
    wind (stálý vítr m/s), ground (výška země: částice se od ní odrazí – bounce – a u ní měkce zeslábnou, takže
    sprite nikdy neprotne zem tvrdou hranou). spin = rychlost otáčení (°/s, náhodný směr), stretch = protažení po
    směru pohybu (sekundy pohybu; jiskry, déšť), flutter = třepotání lístku (otáček za sekundu).
    facing: "camera" (natočené ke kameře) nebo "ground" (leží naplocho: rázové vlny, kruhy na vodě, spáleniště).
    U objektivu (blíž než near) a když by částice zabrala víc než max_screen šířky obrazu, plynule zmizí.
    Prolínané částice se každý snímek seřadí od nejvzdálenější, takže se kreslí správně přes sebe.
    Náhoda je stálá (seed): stejný film vyjde pokaždé stejně.

    emit() vypouští nové částice; manual=True vypne simulaci a scéna plní pole pos/size/color sama (show());
    pole phase pak nese „stáří“ 0..1 pro tvary, které se s ním mění (rune se rozpadá, chunk se odlupuje).
    """

    def __init__(self, stage: kit.Stage, count: int = 400, shape: str = "soft", blend: str = "add",
                 size=None, alpha=None, colors="white", gravity: float = 0.0, buoyancy: float = 0.0,
                 drag: float = 0.0, turbulence: float = 0.0, wind=(0.0, 0.0, 0.0), ground=None, bounce: float = 0.0,
                 spin: float = 0.0, stretch: float = 0.0, flutter: float = 0.0, facing: str = "camera",
                 near: float = 0.45, max_screen: float = 0.16, param: float = 0.15, seed: int = 0,
                 manual: bool = False, name: str = "soft") -> None:
        self.count, self.shape, self.blend, self.manual = count, shape, blend, manual
        f32 = np.float32
        self.pos = np.zeros((count, 3), f32)
        self.vel = np.zeros((count, 3), f32)
        self.age = np.full(count, 1e9, f32)
        self.life = np.ones(count, f32)
        self.base = np.zeros(count, f32)              # velikost při vypuštění (poloměr v metrech)
        self.power = np.ones(count, f32)              # násobek průhlednosti / jasu
        self.rot = np.zeros(count, f32)
        self.spin_rate = np.zeros(count, f32)
        self.seed_of = np.zeros(count, f32)
        self.grad = np.zeros(count, np.int32)
        self.shift = np.zeros(count, f32)             # posun v barevném přechodu (pestrost)
        self.param = np.full(count, param, f32)
        # manuální režim (Glow, scéna řídí sama)
        self.size = np.zeros(count, f32)
        self.color = np.ones((count, 4), f32)
        self.phase = np.zeros(count, f32)
        self.size_curve = _curve(size, [(0.0, 0.5), (0.25, 1.0), (1.0, 1.2)])
        self.alpha_curve = _curve(alpha, [(0.0, 0.0), (0.12, 1.0), (0.6, 0.7), (1.0, 0.0)])
        self.gradients = [gradient(colors)]
        self._grad_keys = {repr(colors): 0}
        self.gravity, self.buoyancy, self.drag, self.turbulence = gravity, buoyancy, drag, turbulence
        self.wind = np.array(wind, f32)
        self.ground, self.bounce, self.spin, self.stretch, self.flutter = ground, bounce, spin, stretch, flutter
        self.facing, self.near, self.max_screen = facing, near, max_screen
        self.seed, self._emits, self._next = seed, 0, 0
        self.visible, self.strength = True, 1.0
        self.stage = stage
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(0, 0, 0)] * (count * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(count)])
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.tile(_QUAD_UV, count))
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        mesh.color_attributes.new("Soft", "FLOAT_COLOR", "CORNER")
        self.mesh = mesh
        self.obj = stage.add(name, mesh, kit.soft_material(shape, blend), shadow=False)
        stage.tickers.append(self)

    # ---- vypouštění -----------------------------------------------------------------------------------
    def rng(self) -> np.random.Generator:
        self._emits += 1
        return np.random.default_rng((self.seed * 7919 + self._emits * 104729) & 0x7FFFFFFF)

    def _gradient_id(self, colors) -> int:
        if colors is None:
            return 0
        key = repr(colors)
        if key not in self._grad_keys:
            self._grad_keys[key] = len(self.gradients)
            self.gradients.append(gradient(colors))
        return self._grad_keys[key]

    def emit(self, n: int, at, velocity=(0.0, 0.0, 0.0), speed: float = 0.0, spread=1.0, size: float = 0.1,
             life: float = 1.0, jitter=0.0, colors=None, power: float = 1.0, variety: float = 0.3,
             rot=None, param=None) -> np.ndarray:
        """Vypustí n částic. at = bod nebo pole N×3 (pak se n bere z něj), velocity = společný směr (m/s),
        speed = rychlost do náhodných směrů, spread = jak moc v osách (číslo nebo (x, y, z); (1, 1, 0) = jen do
        stran), jitter = rozptyl místa vzniku (poloměr nebo (x, y, z)), colors = vlastní přechod pro tyto částice,
        power = jas / neprůhlednost, variety = náhodná odchylka velikosti, života a barvy (0..1).
        Vrací indexy nových částic (scéna je může dál upravit)."""
        at = np.asarray(at, np.float32)
        if at.ndim == 2:
            n = len(at)
        if n <= 0:
            return np.zeros(0, np.int64)
        rng = self.rng()
        index = (self._next + np.arange(n)) % self.count
        self._next = int((self._next + n) % self.count)
        direction = rng.normal(size=(n, 3)).astype(np.float32)
        direction /= np.linalg.norm(direction, axis=1, keepdims=True) + 1e-6
        spread = np.broadcast_to(np.asarray(spread, np.float32), (3,))
        jitter = np.broadcast_to(np.asarray(jitter, np.float32), (3,))
        offset = rng.normal(size=(n, 3)).astype(np.float32) * jitter
        self.pos[index] = (at if at.ndim == 2 else at[None, :]) + offset
        self.vel[index] = direction * spread * speed * rng.uniform(0.35, 1.0, (n, 1)).astype(np.float32) \
            + np.asarray(velocity, np.float32)
        self.age[index] = 0.0
        self.life[index] = life * (1 - variety * rng.random(n)).astype(np.float32)
        self.base[index] = size * (1 - variety * rng.random(n)).astype(np.float32)
        self.power[index] = power
        self.rot[index] = rng.uniform(0, math.tau, n) if rot is None else math.radians(rot)
        self.spin_rate[index] = np.radians(self.spin) * rng.uniform(-1, 1, n)
        self.seed_of[index] = rng.random(n)
        self.grad[index] = self._gradient_id(colors)
        self.shift[index] = (rng.random(n) - 0.5) * variety * 0.3
        self.param[index] = self.param[index] if param is None else param
        return index

    def emit_ring(self, n: int, center, radius: float, speed: float = 1.0, up: float = 0.0, **kw) -> np.ndarray:
        """Vypustí n částic po obvodu kruhu na zemi, letí ven od středu (prach od dopadu, rázová vlna)."""
        rng = self.rng()
        a = rng.uniform(0, math.tau, n)
        center = np.asarray(center, np.float32)
        out = np.stack([np.cos(a), np.sin(a), np.zeros(n)], axis=1).astype(np.float32)
        points = center + out * radius
        index = self.emit(n, points, **kw)
        self.vel[index] += out * speed * rng.uniform(0.6, 1.0, (n, 1)).astype(np.float32) + np.array((0, 0, up), np.float32)
        return index

    def clear(self) -> None:
        self.age[:] = 1e9

    def alive(self) -> int:
        return int(np.count_nonzero(self.age < self.life))

    def show(self, pos, size, color) -> None:
        """Manuální režim: polohy, poloměry a barvy (N×4, alfa = síla) pro tento snímek; zbytek se skryje."""
        n = min(len(pos), self.count)
        self.pos[:n], self.size[:n], self.color[:n] = pos[:n], size[:n], color[:n]
        self.size[n:] = 0.0

    # ---- simulace --------------------------------------------------------------------------------------
    def step(self, dt: float, t: float) -> None:
        alive = self.age < self.life
        if not alive.any():
            self.age += dt
            return
        vel, pos = self.vel, self.pos
        vel[alive, 2] += (self.gravity + self.buoyancy) * dt
        if self.turbulence:
            p, s = pos[alive], self.seed_of[alive, None] * 6.283
            swirl = np.stack([np.sin(p[:, 1] * 1.9 + t * 1.7 + s[:, 0]) + np.sin(p[:, 2] * 3.1 - t * 2.3),
                              np.sin(p[:, 2] * 2.3 + t * 1.3 + s[:, 0] * 1.3) + np.sin(p[:, 0] * 3.3 + t * 2.1),
                              np.sin(p[:, 0] * 2.1 + t * 1.9 + s[:, 0] * 0.7) * 0.6], axis=1)
            vel[alive] += swirl.astype(np.float32) * (self.turbulence * 0.5 * dt)
        if self.drag:
            vel[alive] *= max(0.0, 1 - self.drag * dt)
        pos[alive] += (vel[alive] + self.wind) * dt
        if self.ground is not None:
            low = alive & (pos[:, 2] < self.ground)
            if low.any():
                pos[low, 2] = self.ground
                vel[low, 2] = np.abs(vel[low, 2]) * self.bounce
                vel[low, :2] *= 0.6
        self.rot[alive] += self.spin_rate[alive] * dt
        self.age += dt

    def tick(self, stage: kit.Stage) -> None:
        if not self.manual:
            self.step(stage.dt, stage.time)
        self.draw(stage)

    def _look(self):
        """Velikost, barva a průhlednost podle stáří."""
        u = np.clip(self.age / np.maximum(self.life, 1e-4), 0.0, 1.0)
        alive = self.age < self.life
        size = np.where(alive, self.base * np.interp(u, self.size_curve[:, 0], self.size_curve[:, 1]), 0.0)
        g = np.clip(u + self.shift, 0.0, 1.0) * (GRADIENT_STEPS - 1)
        lo = np.floor(g).astype(np.int32)
        hi = np.minimum(lo + 1, GRADIENT_STEPS - 1)
        w = (g - lo)[:, None]
        table = np.stack(self.gradients)                                       # G×S×4
        color = table[self.grad, lo] * (1 - w) + table[self.grad, hi] * w
        color[:, 3] *= np.interp(u, self.alpha_curve[:, 0], self.alpha_curve[:, 1]) * self.power
        color[:, 3] = np.where(alive, color[:, 3], 0.0)
        return size.astype(np.float32), color.astype(np.float32), u.astype(np.float32)

    def draw(self, stage: kit.Stage) -> None:
        if self.manual:
            size, color, u = self.size.copy(), self.color.copy(), self.phase.copy()
        else:
            size, color, u = self._look()
        color[:, 3] *= self.strength
        hidden = not self.visible or self.strength <= 0.0
        self.obj.hide_render = hidden or not (color[:, 3] > 0.002).any()
        if self.obj.hide_render:
            return
        right, up, fwd = (np.array(tuple(v), np.float32) for v in stage.camera_axes())
        cam = np.array(tuple(stage.cam.matrix_world.translation), np.float32)
        pos = self.pos
        rel = pos - cam
        dist = np.linalg.norm(rel, axis=1) + 1e-6
        depth = rel @ fwd
        # u objektivu a když by byla přes půl obrazu, částice plynule zmizí – žádné obří skvrny přes obraz
        tan_half = math.tan(stage.cam.data.angle * 0.5)
        screen = size / (np.maximum(depth, 1e-3) * tan_half)
        fade = smoothstep(self.near, self.near * 3.0, dist) * np.clip((2 * self.max_screen - screen) / self.max_screen, 0, 1)
        color[:, 3] *= np.where(depth > 0.05, fade, 0.0)
        c, s = np.cos(self.rot)[:, None], np.sin(self.rot)[:, None]
        if self.facing == "ground":
            ax = np.stack([np.cos(self.rot), np.sin(self.rot), np.zeros(self.count)], axis=1).astype(np.float32)
            ay = np.stack([-np.sin(self.rot), np.cos(self.rot), np.zeros(self.count)], axis=1).astype(np.float32)
            ax, ay = ax * size[:, None], ay * size[:, None]
        else:
            ax = (right * c + up * s) * size[:, None]
            ay = (-right * s + up * c) * size[:, None]
            if self.stretch:
                flat = self.vel - (self.vel @ fwd)[:, None] * fwd
                speed = np.linalg.norm(flat, axis=1)
                moving = speed > 1e-3
                direction = flat / np.maximum(speed, 1e-6)[:, None]
                side = np.cross(fwd, direction)
                long = size + speed * self.stretch * 0.5
                ax = np.where(moving[:, None], direction * long[:, None], ax)
                ay = np.where(moving[:, None], side * size[:, None], ay)
            if self.flutter:
                turn = np.abs(np.cos(self.age * self.flutter * math.tau + self.seed_of * 6.283))
                ay = ay * (0.15 + 0.85 * turn)[:, None]
        corners = np.stack([pos - ax - ay, pos + ax - ay, pos + ax + ay, pos - ax + ay], axis=1)     # N×4×3
        cols = np.repeat(color[:, None, :], 4, axis=1)
        if self.ground is not None and self.facing == "camera":
            # sprite u země: rohy pod zemí zprůhlední, místo tvrdé hrany je měkký přechod
            above = (corners[:, :, 2] - self.ground) / (0.45 * size[:, None] + 1e-4)
            cols[:, :, 3] *= np.clip(above + 0.25, 0.0, 1.0)
        extra = np.zeros((self.count, 4, 4), np.float32)
        extra[:, :, 0] = self.seed_of[:, None]
        extra[:, :, 1] = u[:, None]
        extra[:, :, 2] = self.param[:, None]
        extra[:, :, 3] = np.mod(self.rot / math.tau, 1.0)[:, None]
        if self.blend != "add":
            order = np.argsort(-depth, kind="stable")
            corners, cols, extra = corners[order], cols[order], extra[order]
        anchor = _anchor(self.obj, pos[color[:, 3] > 0.002], cam, 0.6 if self.blend == "add" else 0.0)
        self.mesh.vertices.foreach_set("co", (corners - anchor).ravel())
        self.mesh.color_attributes["Color"].data.foreach_set("color", cols.ravel())
        self.mesh.color_attributes["Soft"].data.foreach_set("color", extra.ravel())
        self.mesh.update()

    def warm(self, seconds: float, emitter=None, fps: int = 24) -> None:
        """Předběhne simulaci, aby efekt na začátku filmu už běžel (oheň hoří, kouř stoupá)."""
        dt = 1.0 / fps
        for k in range(int(seconds * fps)):
            t = -seconds + k * dt
            if emitter is not None:
                emitter(t, dt)
            self.step(dt, t)


class Trails:
    """Měkké stuhy: blesky, paprsky, pruhy větru, stíny, tahy run. Spojitý pás bez švů, napříč měkký (tvar band).

    Každý snímek scéna smaže (clear) a nakreslí lomené čáry (line). Šířka a barva (alfa = síla) se zadávají
    v každém bodě, takže stuha může na koncích zeslábnout. flat=True = leží naplocho na zemi.
    U objektivu stuhy plynule mizí."""

    def __init__(self, stage: kit.Stage, count: int = 600, blend: str = "add", near: float = 0.5,
                 name: str = "trails") -> None:
        self.count, self.n, self.near, self.blend = count, 0, near, blend
        f32 = np.float32
        self.a, self.b = np.zeros((count, 3), f32), np.zeros((count, 3), f32)
        self.sa, self.sb = np.zeros((count, 3), f32), np.zeros((count, 3), f32)       # boční vektory (polovina šířky)
        self.ca, self.cb = np.zeros((count, 4), f32), np.zeros((count, 4), f32)
        self._lines: list = []
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(0, 0, 0)] * (count * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(count)])
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.tile(_QUAD_UV, count))
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        mesh.color_attributes.new("Soft", "FLOAT_COLOR", "CORNER")
        self.mesh = mesh
        self.obj = stage.add(name, mesh, kit.soft_material("band", blend), shadow=False)
        self.visible, self.strength = True, 1.0
        stage.tickers.append(self)

    def clear(self) -> None:
        self._lines = []

    def line(self, points, widths, colors, flat: bool = False) -> None:
        """Lomená čára: points N×3, widths N (nebo číslo), colors N×4 (nebo jedna barva (r, g, b, a))."""
        points = np.asarray(points, np.float32)
        if len(points) < 2:
            return
        widths = np.broadcast_to(np.asarray(widths, np.float32), (len(points),))
        colors = np.asarray(colors, np.float32)
        if colors.ndim == 1:
            colors = np.broadcast_to(colors, (len(points), 4))
        self._lines.append((points, widths, colors, flat))

    def ring(self, center, radius: float, width: float, color, points: int = 40, wobble: float = 0.0, seed: float = 0.0,
             mask=None) -> None:
        """Kruh naplocho na zemi nebo na hladině (rázová vlna, kroužek od kapky). wobble = nepravidelnost obrysu
        (podíl poloměru), mask(x, y) → 0..1 zeslabí části kruhu (kroužky jen tam, kde je voda: vfx.Surface.wet)."""
        a = np.linspace(0.0, math.tau, points + 1)
        r = radius * (1.0 + wobble * (np.sin(a * 3.0 + seed * 7.0) * 0.6 + np.sin(a * 5.0 - seed * 3.0) * 0.4))
        pts = np.stack([center[0] + np.cos(a) * r, center[1] + np.sin(a) * r, np.full(points + 1, center[2])], axis=1)
        cols = np.tile(np.asarray(color, np.float32), (points + 1, 1))
        if mask is not None:
            cols[:, 3] *= mask(pts[:, 0], pts[:, 1])
            if not (cols[:, 3] > 0.003).any():
                return
        self.line(pts, width, cols, flat=True)

    def tick(self, stage: kit.Stage) -> None:
        cam = np.array(tuple(stage.cam.matrix_world.translation), np.float32)
        verts = np.zeros((self.count, 4, 3), np.float32)
        cols = np.zeros((self.count, 4, 4), np.float32)
        n = 0
        for points, widths, colors, flat in self._lines:
            m = min(len(points) - 1, self.count - n)
            if m <= 0:
                break
            d = np.gradient(points, axis=0)
            if flat:
                side = np.cross(d, np.array((0, 0, 1), np.float32))
            else:
                side = np.cross(d, cam - points)
            side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-6
            half = side * widths[:, None] * 0.5
            c = colors.copy()
            dist = np.linalg.norm(points - cam, axis=1)
            c[:, 3] *= smoothstep(self.near, self.near * 3.0, dist) * self.strength
            a, b = points[:m], points[1:m + 1]
            ha, hb = half[:m], half[1:m + 1]
            verts[n:n + m] = np.stack([a - ha, b - hb, b + hb, a + ha], axis=1)
            cols[n:n + m] = np.stack([c[:m], c[1:m + 1], c[1:m + 1], c[:m]], axis=1)
            n += m
        self.obj.hide_render = n == 0 or not self.visible
        if self.obj.hide_render:
            return
        anchor = _anchor(self.obj, verts[:n].reshape(-1, 3), cam, 0.6 if self.blend == "add" else 0.0)
        self.mesh.vertices.foreach_set("co", (verts - anchor).ravel())
        self.mesh.color_attributes["Color"].data.foreach_set("color", cols.ravel())
        self.mesh.update()


def jagged(a, b, depth: int = 6, rough: float = 0.22, rng=None) -> np.ndarray:
    """Klikatá čára mezi a a b (půlení s náhodným posunem): blesk, prasklina, úponek."""
    rng = rng or np.random.default_rng(0)
    pts = np.array([a, b], np.float32)
    for _ in range(depth):
        mids = (pts[:-1] + pts[1:]) * 0.5
        span = np.linalg.norm(pts[1:] - pts[:-1], axis=1, keepdims=True)
        mids += rng.normal(size=mids.shape).astype(np.float32) * span * rough
        out = np.empty((len(pts) * 2 - 1, 3), np.float32)
        out[0::2], out[1::2] = pts, mids
        pts = out
    return pts


class Cloud:
    """Pevný počet čtverečků. Scéna plní pole pos (N×3), size (N), color (N×4), zbytek zařídí tick."""

    def __init__(self, stage: kit.Stage, count: int, additive: bool = False, name: str = "cloud") -> None:
        self.count = count
        self.pos = np.zeros((count, 3), dtype=np.float32)
        self.size = np.zeros(count, dtype=np.float32)
        self.color = np.ones((count, 4), dtype=np.float32)
        mesh = bpy.data.meshes.new(name)
        faces = [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(count)]
        mesh.from_pydata([(0, 0, 0)] * (count * 4), [], faces)
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh = mesh
        material = kit.flat_material("FilmFlatAdd", additive=True) if additive else kit.flat_material("FilmFlat")
        self.obj = stage.add(name, mesh, material, shadow=False)
        self.additive = additive
        stage.tickers.append(self)

    def paint(self, color) -> None:
        self.color[:] = kit.col(color)

    def tick(self, stage: kit.Stage) -> None:
        right, up, fwd = stage.camera_axes()
        cam = np.array(tuple(stage.cam.matrix_world.translation), np.float32)
        # u objektivu se čtverečky plynule zmenší do ztracena (dřív z nich byly obří čtverce přes obraz)
        dist = np.linalg.norm(self.pos - cam, axis=1)
        size = self.size * smoothstep(0.45, 1.3, dist)
        axes = np.array([tuple(right), tuple(up)], dtype=np.float32)            # 2×3
        spread = (_CORNERS @ axes)[None, :, :] * size[:, None, None]            # N×4×3
        corners, color = self.pos[:, None, :] + spread, self.color
        if not self.additive:
            # poloprůhledné čtverečky se nekreslí tečkami (zrnění), ale prolnutě a seřazené od nejvzdálenějšího
            soft = bool(((color[:, 3] > 0.01) & (color[:, 3] < 0.99) & (size > 0)).any())
            wanted = kit.flat_material("FilmFlatBlend", blended=True) if soft else kit.flat_material("FilmFlat")
            if self.obj.data.materials[0] is not wanted and self.obj.data.materials[0].name in ("FilmFlat", "FilmFlatBlend"):
                self.obj.data.materials[0] = wanted
            if soft:
                order = np.argsort(-((self.pos - cam) @ np.array(tuple(fwd), np.float32)), kind="stable")
                corners, color = corners[order], color[order]
        self.mesh.vertices.foreach_set("co", corners.ravel())
        self.mesh.color_attributes["Color"].data.foreach_set("color", np.repeat(color, 4, axis=0).ravel())
        self.mesh.update()


class Particles(Cloud):
    """Částice s pohybem: jiskry, prach, sníh, uhlíky. emit() přidá nové, o stárnutí se stará tick."""

    def __init__(self, stage: kit.Stage, count: int = 400, additive: bool = True, gravity: float = -1.5,
                 drag: float = 0.6, name: str = "particles") -> None:
        super().__init__(stage, count, additive, name)
        self.vel = np.zeros((count, 3), dtype=np.float32)
        self.age = np.full(count, 1e9, dtype=np.float32)
        self.life = np.ones(count, dtype=np.float32)
        self.base = np.zeros(count, dtype=np.float32)
        self.gravity, self.drag, self._next, self._seed = gravity, drag, 0, 0

    def emit(self, count: int, at, speed: float = 1.0, color="yellow", size: float = 0.03, life: float = 1.0,
             spread=(1, 1, 1), push=(0, 0, 0), jitter: float = 0.0) -> None:
        """Vypustí částice z bodu. spread = jak moc se rozlétnou v osách, push = společný směr."""
        rng = np.random.default_rng(1000 + self._seed)
        self._seed += 1
        index = (self._next + np.arange(count)) % self.count
        self._next = (self._next + count) % self.count
        direction = rng.normal(size=(count, 3)).astype(np.float32)
        direction /= np.linalg.norm(direction, axis=1, keepdims=True) + 1e-6
        self.pos[index] = np.array(at, dtype=np.float32) + rng.normal(size=(count, 3)).astype(np.float32) * jitter
        self.vel[index] = direction * np.array(spread, dtype=np.float32) * speed * rng.uniform(0.4, 1.0, (count, 1)) \
            + np.array(push, dtype=np.float32)
        self.age[index] = 0
        self.life[index] = life * rng.uniform(0.6, 1.0, count)
        self.base[index] = size * rng.uniform(0.6, 1.0, count)
        names = [color] if isinstance(color, str) else list(color)
        self.color[index] = colors(names)[rng.integers(0, len(names), count)]

    def tick(self, stage: kit.Stage) -> None:
        dt = stage.dt
        alive = self.age < self.life
        self.vel[alive, 2] += self.gravity * dt
        self.vel[alive] *= max(0.0, 1 - self.drag * dt)
        self.pos[alive] += self.vel[alive] * dt
        self.age += dt
        fade = np.clip(1 - self.age / self.life, 0, 1)
        self.size[:] = np.where(alive, self.base * np.sqrt(fade), 0)
        super().tick(stage)


def sprite_pixels(sheet: str, frame=(0, 0), frame_size=None) -> tuple[np.ndarray, np.ndarray]:
    """Pixely jednoho políčka herního spritu: posuny (N×2, od středu dole, y nahoru) a barvy (N×4).

    Základ pro efekt „postava se složí z kostek“. sheet je cesta pod game/assets/sprites bez přípony.
    """
    image = bpy.data.images.load(str(kit.SPRITES / f"{sheet}.png"), check_existing=True)
    width, height = image.size
    if frame_size is None:
        frame_size = json.loads((kit.SPRITES / f"{sheet}.json").read_text(encoding="utf-8"))["frame_size"]
    fw, fh = frame_size
    data = np.array(image.pixels[:], dtype=np.float32).reshape(height, width, 4)      # řádky odspodu
    top = height - (frame[1] + 1) * fh
    tile = data[top:top + fh, frame[0] * fw:(frame[0] + 1) * fw]
    ys, xs = np.nonzero(tile[:, :, 3] > 0.5)
    offsets = np.stack([xs - fw / 2 + 0.5, ys + 0.5], axis=1).astype(np.float32)
    found = tile[ys, xs].copy()
    found[:, :3] = _linear(found[:, :3])
    return offsets, found                        # barvy jsou lineární


def rune(index: int, seed: int = 7) -> list[tuple[int, int]]:
    """Vymyšlená runa 5×7 jako seznam bodů. Kód žádného jazyka, hodí se pro všechny cechy."""
    points = []
    for y in range(7):
        for x in range(3):
            if rand(index * 31 + y * 3 + x, seed) > 0.52 or (x == 2 and y in (0, 6) and rand(index, seed + 1) > 0.4):
                points.append((x, y))
                if x < 2:
                    points.append((4 - x, y))
    return points or [(2, 3)]


RUNES = 24          # počet glyfů v atlasu (tvar rune)


def rune_strokes(index: int, seed: int = 11) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Vymyšlená runa z tahů (úsečky v jednotkovém čtverci, y nahoru): svislý dřík a dvě až čtyři šikmé větve,
    jako vyryté písmo. Kód žádného jazyka; každé číslo dává jiný znak."""
    xs, ys = (0.0, 0.5, 1.0), (0.0, 0.25, 0.5, 0.75, 1.0)
    stem = (1, 0, 2, 1)[int(rand(index, seed) * 4) % 4]
    low = 0 if rand(index, seed + 1) > 0.3 else 1
    high = 4 if rand(index, seed + 2) > 0.3 else 3
    strokes = [((xs[stem], ys[low]), (xs[stem], ys[high]))]
    used = set()
    for k in range(2 + int(rand(index, seed + 3) * 2.99)):
        y0 = low + int(rand(index * 7 + k, seed + 4) * (high - low + 0.99))
        x1 = [i for i in range(3) if i != stem][int(rand(index * 5 + k, seed + 5) * 1.99)]
        step = (1, -1, 2, -2, 0)[int(rand(index * 3 + k, seed + 6) * 4.99)]
        y1 = min(4, max(0, y0 + step))
        if (y0, x1, y1) in used or (y1 == y0 and y0 in (low, high) and stem == 1 and k > 0):
            continue
        used.add((y0, x1, y1))
        strokes.append(((xs[stem], ys[y0]), (xs[x1], ys[y1])))
        if stem == 1 and rand(index * 11 + k, seed + 7) > 0.45:          # dřík uprostřed: větev zrcadlově i na druhou stranu
            strokes.append(((xs[stem], ys[y0]), (xs[2 - x1], ys[y1])))
        elif stem != 1 and rand(index * 13 + k, seed + 8) > 0.6:         # zalomení: větev se vrací k dříku
            y2 = min(4, max(0, y1 + (1 if step <= 0 else -1) * (2 if abs(step) == 2 else 1)))
            strokes.append(((xs[x1], ys[y1]), (xs[stem], ys[y2])))
    return strokes


def rune_atlas():
    """Obrázek se všemi runami vedle sebe pro tvar "rune" (kit.soft_material): červený kanál = ostrý znak z tahů
    rune_strokes (vyhlazené hrany), zelený = jeho záře. Vrací (obrázek, počet run)."""
    image = bpy.data.images.get("FilmRunes")
    if image is not None:
        return image, RUNES
    side = 64
    v, u = np.mgrid[0:side, 0:side].astype(np.float32)
    u, v = (u + 0.5) / side, (v + 0.5) / side
    crisp = np.zeros((side, RUNES * side), np.float32)
    halo = np.zeros_like(crisp)
    for i in range(RUNES):
        dist = np.full((side, side), 9.0, np.float32)
        for (x0, y0), (x1, y1) in rune_strokes(i):
            ax, ay = 0.5 + (x0 - 0.5) * 0.42, 0.17 + y0 * 0.66
            bx, by = 0.5 + (x1 - 0.5) * 0.42, 0.17 + y1 * 0.66
            dx, dy = bx - ax, by - ay
            w = np.clip(((u - ax) * dx + (v - ay) * dy) / max(dx * dx + dy * dy, 1e-6), 0.0, 1.0)
            dist = np.minimum(dist, np.hypot(u - ax - w * dx, v - ay - w * dy))
        crisp[:, i * side:(i + 1) * side] = np.clip((0.05 - dist) * side / 1.5 + 0.5, 0.0, 1.0)
        halo[:, i * side:(i + 1) * side] = np.exp(-(dist / 0.085) ** 2) * np.clip((0.5 - np.maximum(np.abs(u - 0.5), np.abs(v - 0.5))) * 12.0, 0, 1)
    pixels = np.zeros((side, RUNES * side, 4), np.float32)
    pixels[..., 0], pixels[..., 1], pixels[..., 3] = crisp, halo, 1.0
    image = bpy.data.images.new("FilmRunes", RUNES * side, side, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    return image, RUNES


class Glow:
    """Měkká záře (lucerna, kouzlo, slunce za obzorem). Přičítá se k obrazu.

    Kulatá skvrna s jasným jádrem a dlouhým měkkým okrajem; vlastnosti at, color, size (poloměr), power jde
    měnit každý snímek. U objektivu plynule zmizí (nezakryje obraz)."""

    def __init__(self, stage: kit.Stage, at=(0, 0, 0), color="amber", size: float = 1.0, power: float = 1.0) -> None:
        self.soft = Soft(stage, 1, shape="glow", blend="add", manual=True, near=0.3, max_screen=0.9, name="glow")
        self.obj, self.mesh = self.soft.obj, self.soft.mesh
        stage.tickers.remove(self.soft)
        self.at, self.color, self.size, self.power = Vector(at), color, size, power
        stage.tickers.append(self)

    def tick(self, stage: kit.Stage) -> None:
        r, g, b, _ = kit.col(self.color)
        self.soft.show(np.array([tuple(self.at)], np.float32), np.array([max(0.0, self.size) * 1.15], np.float32),
                       np.array([(r, g, b, max(0.0, self.power) * 1.3)], np.float32))
        self.soft.draw(stage)


class Sprite:
    """Herní sprite ve filmu (boss, nepřítel, vesničan). sheet = cesta pod game/assets/sprites bez přípony.

    U postav má list řádky po směrech (down, up, side), u bossů jen jeden směr.
    """

    def __init__(self, stage: kit.Stage, sheet: str, scale: float = 1.0) -> None:
        meta = json.loads((kit.SPRITES / f"{sheet}.json").read_text(encoding="utf-8"))
        self.meta, self.sheet = meta, sheet
        self.fw, self.fh = meta["frame_size"]
        self.mat = kit.cut_material(kit.SPRITES / f"{sheet}.png", f"FilmCut_{sheet}_{len(stage.cuts)}")
        stage.cuts.append(self.mat)
        self.pixel = kit.SPRITE_PIXEL
        w, h = self.fw * self.pixel, self.fh * self.pixel
        self.mesh = kit.quad_mesh("sprite", -w / 2, 0, w / 2, h)
        self.obj = stage.add(sheet.split("/")[-1], self.mesh, self.mat, shadow=False)
        self.mat.node_tree.nodes["anchor"].object = self.obj
        self.mat.node_tree.nodes["ground_shade"].inputs["From Max"].default_value = h * 0.5
        self.pos, self.scale, self.flip, self.visible = Vector((0, 0, 0)), scale, False, True
        self.alpha, self.flash, self.rot = 1.0, 0.0, 0.0
        self.anim, self.clock, self.direction = "idle", 0.0, meta["directions"][0]
        stage.tickers.append(self)

    def at(self, pos) -> "Sprite":
        self.pos = Vector(pos)
        return self

    def play(self, anim: str, clock: float, direction: str | None = None, flip: bool | None = None) -> "Sprite":
        """Která animace běží a jak dlouho (v sekundách). Smyčky se opakují, ostatní zůstanou na konci."""
        self.anim, self.clock = anim, clock
        if direction is not None:
            self.direction = direction
        if flip is not None:
            self.flip = flip
        return self

    def tick(self, stage: kit.Stage) -> None:
        self.obj.hide_render = not self.visible or self.alpha <= 0.01
        info = self.meta["animations"][self.anim]
        step = int(max(0.0, self.clock) * info["fps"])
        column = step % info["frames"] if info.get("loop", True) else min(step, info["frames"] - 1)
        row = info["row"] + self.meta["directions"].index(self.direction)
        width, height = self.mat["size"]
        u0, u1 = column * self.fw / width, (column + 1) * self.fw / width
        v1, v0 = 1 - row * self.fh / height, 1 - (row + 1) * self.fh / height
        if self.flip:
            u0, u1 = u1, u0
        layer = self.mesh.uv_layers[0].data
        for loop, pair in zip(layer, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
            loop.uv = pair
        to_cam = stage.cam.matrix_world.translation - self.pos
        self.obj.location = self.pos
        self.obj.rotation_euler = (0, math.radians(self.rot), math.atan2(to_cam.y, to_cam.x) + math.pi / 2)
        self.obj.scale = (self.scale, self.scale, self.scale)
        nodes = self.mat.node_tree.nodes
        nodes["fade"].inputs[1].default_value = self.alpha
        nodes["flash"].inputs["Factor"].default_value = self.flash
        kit.set_rim(self.mat, stage.rim, -1 if self.flip else 1)


class Relief:
    """Herní sprite jako 3D těleso z kostek – filmová podoba bossů a nepřátel.

    Každý pixel spritu je hranolek; čím hlouběji uvnitř obrysu, tím je těleso tlustší (čtyři vrstvy). Vzhled
    zůstává přesně herní, ale těleso má objem, vrhá stín, chytá světlo z boku a snese oblet kamery (hezké do
    zhruba 70° od čela; přímo z boku je vidět jen jeho tloušťka). Animace = políčka herního spritu.

    sheet = cesta pod game/assets/sprites bez přípony ("enemies/hydra"). Předek míří k -Y jako u figurek,
    `facing` ve stupních (0 = k +X, 90 = k +Y), `look_at(bod)` otočí těleso čelem k bodu.
    Vlastnosti na každý snímek: pos, facing, scale, lean (náklon ve stupních, kladný = záklon), roll, stretch (šířka, výška),
    flash 0..1, alpha 0..1, reveal 0..1 (kolik výšky odspodu je už vidět – boss „vyrůstá“ ze země), visible.
    """

    LAYERS = ((0, 2.0), (2, 4.5), (5, 7.5), (10, 11.0))        # od které hloubky v obrysu je jaká půltloušťka (pixely)

    def __init__(self, stage: kit.Stage, sheet: str, scale: float = 1.0, thickness: float = 1.0) -> None:
        self.meta = meta = json.loads((kit.SPRITES / f"{sheet}.json").read_text(encoding="utf-8"))
        self.sheet, self.thickness = sheet, thickness
        self.fw, self.fh = meta["frame_size"]
        image = bpy.data.images.load(str(kit.SPRITES / f"{sheet}.png"), check_existing=True)
        width, height = image.size
        self.data = np.array(image.pixels[:], dtype=np.float32).reshape(height, width, 4)       # řádky odspodu
        self.data[..., :3] = _linear(self.data[..., :3])
        self.pixel = kit.SPRITE_PIXEL
        self.mat = kit.solid_material(f"FilmRelief_{sheet.split('/')[-1]}_{len(stage.tickers)}")
        self.meshes: dict[tuple[int, int], bpy.types.Mesh] = {}
        self.obj = stage.add(sheet.split("/")[-1], self._mesh(0, 0), None)
        self.pos, self.scale, self.facing = Vector((0, 0, 0)), scale, -90.0
        self.lean, self.roll, self.stretch = 0.0, 0.0, (1.0, 1.0)
        self.alpha, self.flash, self.reveal, self.visible = 1.0, 0.0, 1.0, True
        self.anim, self.clock = "idle", 0.0
        self.height = self.fh * self.pixel
        stage.tickers.append(self)

    # --- ovládání ---------------------------------------------------------------------------------------

    def at(self, pos, facing: float | None = None) -> "Relief":
        self.pos = Vector(pos)
        if facing is not None:
            self.facing = facing
        return self

    def look_at(self, point) -> "Relief":
        delta = Vector(point) - self.pos
        if delta.length_squared > 1e-6:
            self.facing = math.degrees(math.atan2(delta.y, delta.x))
        return self

    def play(self, anim: str, clock: float) -> "Relief":
        """Která animace běží a jak dlouho (v sekundách). Smyčky se opakují, ostatní zůstanou na konci."""
        self.anim, self.clock = anim, clock
        return self

    def frame_of(self, anim: str, clock: float) -> tuple[int, int]:
        info = self.meta["animations"][anim]
        step = int(max(0.0, clock) * info["fps"])
        column = step % info["frames"] if info.get("loop", True) else min(step, info["frames"] - 1)
        return info["row"], column

    def points(self, anim: str = "idle", clock: float = 0.0, step: int = 1) -> tuple[np.ndarray, np.ndarray]:
        """Světové polohy (N×3) a barvy (N×4) pixelů tělesa v jeho současném postoji – cíle pro částice
        (boss se složí z kostek, rozpadne se na prach). step = každý kolikátý pixel."""
        row, column = self.frame_of(anim, clock)
        tile = self._tile(row, column)
        ys, xs = np.nonzero(tile[::step, ::step, 3] > 0.5)
        ys, xs = ys * step, xs * step
        local = np.zeros((len(xs), 3), dtype=np.float32)
        local[:, 0] = (xs - self.fw / 2 + 0.5) * self.pixel
        local[:, 2] = (ys + 0.5) * self.pixel
        matrix = np.array(self._matrix(), dtype=np.float32)
        world = local @ matrix[:3, :3].T + matrix[:3, 3]
        return world, tile[ys, xs].copy()

    def top(self) -> Vector:
        """Bod nad hlavou tělesa ve světě."""
        return self._matrix() @ Vector((0, 0, self.height))

    def center(self) -> Vector:
        return self._matrix() @ Vector((0, 0, self.height * 0.5))

    # --- stavba -----------------------------------------------------------------------------------------

    def _tile(self, row: int, column: int) -> np.ndarray:
        height = self.data.shape[0]
        top = height - (row + 1) * self.fh
        return self.data[top:top + self.fh, column * self.fw:(column + 1) * self.fw]

    def _mesh(self, row: int, column: int):
        key = (row, column)
        if key in self.meshes:
            return self.meshes[key]
        tile = self._tile(row, column)
        mask = tile[:, :, 3] > 0.5
        depth = np.zeros(mask.shape, dtype=np.int32)                  # kolik vrstev pixelů je k okraji obrysu
        current = mask.copy()
        for _ in range(self.LAYERS[-1][0] + 1):
            padded = np.pad(current, 1)
            current = current & padded[:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, :-2] & padded[1:-1, 2:]
            depth += current
        half = np.zeros(mask.shape, dtype=np.float32)
        for start, value in self.LAYERS:
            half[mask & (depth >= start)] = value * self.thickness
        px = self.pixel
        verts, shades = [], []

        def quads(xs, ys, corners, shade):
            """corners(xs, ys) → čtyři rohy (každý N×3) proti směru hodin při pohledu zvenku."""
            if len(xs) == 0:
                return
            verts.append(np.stack(corners, axis=1).reshape(-1, 3))
            colour = tile[ys, xs].copy()
            colour[:, :3] *= shade
            colour[:, 3] = 1.0
            shades.append(np.repeat(colour, 4, axis=0))

        ys, xs = np.nonzero(mask)
        x0, x1 = (xs - self.fw / 2) * px, (xs - self.fw / 2 + 1) * px
        z0, z1 = ys * px, (ys + 1) * px
        h = half[ys, xs] * px

        def column_of(a, b, c):
            return np.stack([a, b, c], axis=1).astype(np.float32)

        quads(xs, ys, (column_of(x0, -h, z0), column_of(x1, -h, z0), column_of(x1, -h, z1), column_of(x0, -h, z1)), 1.0)
        quads(xs, ys, (column_of(x1, h, z0), column_of(x0, h, z0), column_of(x0, h, z1), column_of(x1, h, z1)), 0.72)
        padded = np.pad(half, 1)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            other = padded[1 + dy:1 + dy + mask.shape[0], 1 + dx:1 + dx + mask.shape[1]]
            sy, sx = np.nonzero(mask & (half > other))
            if len(sx) == 0:
                continue
            a0, a1 = (sx - self.fw / 2) * px, (sx - self.fw / 2 + 1) * px
            b0, b1 = sy * px, (sy + 1) * px
            near, far = half[sy, sx] * px, other[sy, sx] * px
            for sign in (-1.0, 1.0):                                # schod vpředu a vzadu
                outer, inner = sign * near, sign * far
                if dx:
                    x = a1 if dx > 0 else a0
                    corners = [column_of(x, outer, b0), column_of(x, inner, b0), column_of(x, inner, b1), column_of(x, outer, b1)]
                    flip = (dx > 0) != (sign < 0)
                else:
                    z = b1 if dy > 0 else b0
                    corners = [column_of(a0, outer, z), column_of(a1, outer, z), column_of(a1, inner, z), column_of(a0, inner, z)]
                    flip = (dy > 0) != (sign < 0)
                if flip:
                    corners.reverse()
                quads(sx, sy, tuple(corners), 0.86 if dy <= 0 or dx else 1.06)
        mesh = bpy.data.meshes.new(f"relief_{row}_{column}")
        if verts:
            points = np.concatenate(verts)
            count = len(points) // 4
            mesh.vertices.add(len(points))
            mesh.vertices.foreach_set("co", points.ravel())
            mesh.loops.add(len(points))
            mesh.loops.foreach_set("vertex_index", np.arange(len(points), dtype=np.int32))
            mesh.polygons.add(count)
            mesh.polygons.foreach_set("loop_start", np.arange(count, dtype=np.int32) * 4)
            mesh.polygons.foreach_set("loop_total", np.full(count, 4, dtype=np.int32))
            mesh.update(calc_edges=True)
            layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
            layer.data.foreach_set("color", np.concatenate(shades).ravel())
        mesh.materials.append(self.mat)
        self.meshes[key] = mesh
        return mesh

    def _matrix(self):
        sx, sz = self.stretch
        turn = kit.Matrix.Rotation(math.radians(self.facing + 90.0), 4, "Z")
        lean = kit.Matrix.Rotation(math.radians(-self.lean), 4, "X")
        roll = kit.Matrix.Rotation(math.radians(self.roll), 4, "Y")
        size = kit.Matrix.Diagonal((self.scale * sx, self.scale * sx, self.scale * sz, 1.0))
        return kit.Matrix.Translation(self.pos) @ turn @ lean @ roll @ size

    def tick(self, stage: kit.Stage) -> None:
        self.obj.hide_render = not self.visible or self.alpha <= 0.01 or self.reveal <= 0.0
        mesh = self._mesh(*self.frame_of(self.anim, self.clock))
        if self.obj.data is not mesh:
            self.obj.data = mesh
        self.obj.matrix_world = self._matrix()
        nodes = self.mat.node_tree.nodes
        nodes["fade"].inputs[1].default_value = self.alpha
        nodes["flash"].inputs["Factor"].default_value = self.flash
        nodes["reveal"].inputs[1].default_value = 1000.0 if self.reveal >= 1.0 else self.reveal * self.height

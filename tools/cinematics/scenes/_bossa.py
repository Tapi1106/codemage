"""Společné nástroje filmů nástupů bossů (boss_*.py): kamera, otřesy, přechod do hry, plošky a díly bossů.

Není to film (jméno začíná podtržítkem). Dílnu (film/*) nemění, jen ji doplňuje tam, kde nástupy potřebují víc:
- `Quads` – tisíce libovolně natočených plošek (listy papíru, runy na zemi, kapky), každá vlastní barva;
- `tint_flash` – záblesk tělesa do barvy místo do bílé (přízrak vlka);
- `to_game` – plynulý dojezd kamery do pohledu hry (herní kamera nad hrdinou, ohnisko mezi hrdinou a bossem).
"""
from __future__ import annotations

import math

import bpy
import numpy as np

from film import fx, kit
from film.timeline import clamp, ease, lerp, noise, rand

V = kit.Vector

#: Vodorovný zorný úhel hry (Godot: svislých 40° při 16:9) – poslední záběr na něj dojede.
GAME_FOV = 70.0


def game_look(arena) -> V:
    """Kam se dívá kamera na konci filmu: z místa herní kamery tak, aby byl celý hrdina i boss (follow_camera.gd
    posouvá ohnisko od hrdiny k bossovi)."""
    return arena.player.lerp(arena.boss_spawn, 0.62) + V((0, 0, 0.3))


def to_game(st, arena, w: float, at, look, fov: float, lift: float = 1.5) -> None:
    """Kamera z (at, look, fov) plynule dojede k herní kameře; w = 0..1 (náběh už použitý).

    Dráha se lehce vyklene nahoru, aby kamera neprojela hrdinou ani zemí."""
    at, look = V(at), V(look)
    end_at, end_look = arena.game_camera, game_look(arena)
    pos = at.lerp(end_at, w) + V((0, 0, math.sin(w * math.pi) * lift))
    st.camera(pos, look.lerp(end_look, w), lerp(fov, GAME_FOV, w))


def jolts(t: float, hits, seed: int = 3) -> V:
    """Otřes kamery: hits = [(čas, síla v metrech, doznění v s)]. Vrací posun kamery."""
    amount = 0.0
    for start, strength, decay in hits:
        if t >= start:
            amount += strength * math.exp(-(t - start) / decay)
    if amount < 1e-4:
        return V((0, 0, 0))
    return V((noise(t * 27, seed), noise(t * 25, seed + 1), noise(t * 29, seed + 2) * 0.7)) * amount


def shot(st, at, look, fov: float, jolt=None, roll: float = 0.0) -> None:
    """Kamera s otřesem: posun kamery a menší posun cíle (obraz se zachvěje i natočí)."""
    jolt = jolt if jolt is not None else V((0, 0, 0))
    st.camera(V(at) + jolt, V(look) + jolt * 0.55, fov, roll)


def drift(t: float, seed: int, amount: float = 0.04) -> V:
    """Pomalé dýchání kamery z ruky."""
    return V((noise(t * 0.7, seed), noise(t * 0.6, seed + 5), noise(t * 0.8, seed + 9) * 0.6)) * amount


def chest_spot(relief, anim: str, clock: float, test) -> V:
    """Průměrná světová poloha pixelů tělesa, které splní test(barva, výška 0..1) – krystal v hrudi, oči."""
    points, colors = relief.points(anim, clock, 1)
    base, top = relief.pos.z, relief.top().z
    pick = np.array([bool(test(c, (p[2] - base) / (top - base))) for c, p in zip(colors, points)])
    if not pick.any():
        return relief.center()
    return V(tuple(points[pick].mean(axis=0)))


def tint_flash(relief, color) -> None:
    """Záblesk tělesa (flash) nebude do bílé, ale do barvy z palety."""
    relief.mat.node_tree.nodes["flash"].inputs["B"].default_value = kit.col(color)


class Quads:
    """Pevný počet volně natočených obdélníků (list papíru, runa na zemi, šupina). Scéna každý snímek plní
    center (N×3), u a v (N×3, poloviny hran jako vektory) a color (N×4); alfa u svítících = síla záře.

    material: "lit" (stínovaný jako svět, oboustranný), "add" (svítí, přičítá se), "flat" (nestínovaný)."""

    def __init__(self, stage, count: int, material: str = "lit", name: str = "quads") -> None:
        self.count, self.kind = count, material
        self.center = np.zeros((count, 3), dtype=np.float32)
        self.u = np.zeros((count, 3), dtype=np.float32)
        self.v = np.zeros((count, 3), dtype=np.float32)
        self.color = np.ones((count, 4), dtype=np.float32)
        sides = 2 if material == "lit" else 1
        self.sides = sides
        mesh = bpy.data.meshes.new(name)
        faces = []
        for i in range(count * sides):
            a = i * 4
            faces.append((a, a + 1, a + 2, a + 3) if i % sides == 0 else (a + 3, a + 2, a + 1, a))
        mesh.from_pydata([(0, 0, 0)] * (count * 4 * sides), [], faces)
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh = mesh
        if material == "lit":
            mat = stage.toon
        elif material == "add":
            mat = kit.flat_material("FilmFlatAdd", additive=True)
        else:
            mat = kit.flat_material("FilmFlat")
        self.obj = stage.add(name, mesh, mat, shadow=material == "lit")
        stage.tickers.append(self)

    def hide(self) -> None:
        self.u[:] = 0
        self.v[:] = 0

    def tick(self, stage) -> None:
        c, u, v = self.center, self.u, self.v
        corners = np.stack([c - u - v, c + u - v, c + u + v, c - u + v], axis=1)          # N×4×3
        if self.sides == 2:
            corners = np.repeat(corners[:, None], 2, axis=1).reshape(-1, 4, 3)
        self.mesh.vertices.foreach_set("co", corners.ravel())
        colors = np.repeat(self.color, 4 * self.sides, axis=0)
        self.mesh.color_attributes["Color"].data.foreach_set("color", colors.ravel())
        self.mesh.update()


def ground_runes(count: int, center, radius: float, seed: int, size: float = 0.05, line=None):
    """Body run na zemi: vrací seznam (střed runy, [body runy jako posuny]) – podklad pro Quads."""
    out = []
    for i in range(count):
        if line is not None:
            a, b = line
            w = (i + 0.5) / count
            spot = V(a).lerp(V(b), w) + V(((rand(i, seed) - 0.5) * 0.8, (rand(i, seed + 1) - 0.5) * 0.3, 0))
        else:
            ang = i / count * math.tau
            spot = V(center) + V((math.cos(ang) * radius, math.sin(ang) * radius, 0))
        pts = [((x - 2) * size, (3 - y) * size) for x, y in fx.rune(i + seed * 7)]
        out.append((spot, pts))
    return out


def arc(a, b, w: float, height: float) -> V:
    """Bod na oblouku z a do b (skok, let kamene)."""
    return V(a).lerp(V(b), w) + V((0, 0, 4 * height * w * (1 - w)))


def smooth(t: float, a: float, b: float) -> float:
    return ease((t - a) / (b - a), "inout") if b > a else float(t >= b)


def path(t: float, keys) -> V:
    """Plynulá dráha (Catmull-Rom) přes klíče [(čas, bod), …]: kamera neodstavuje v každém klíči.
    Na začátku a konci dráhy se rozjíždí a dobržďuje."""
    times = [k[0] for k in keys]
    points = [V(k[1]) for k in keys]
    if t <= times[0]:
        return points[0].copy()
    if t >= times[-1]:
        return points[-1].copy()
    i = max(j for j in range(len(times) - 1) if times[j] <= t)
    t0, t1 = times[i], times[i + 1]
    p0, p1 = points[i], points[i + 1]

    def tangent(j):
        if j == 0 or j == len(points) - 1:
            return V((0, 0, 0))
        return (points[j + 1] - points[j - 1]) / (times[j + 1] - times[j - 1])

    m0, m1 = tangent(i) * (t1 - t0), tangent(i + 1) * (t1 - t0)
    s = (t - t0) / (t1 - t0)
    h00, h10 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s
    h01, h11 = -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
    return p0 * h00 + m0 * h10 + p1 * h01 + m1 * h11


def crossed(st, t: float, moment: float) -> bool:
    """Právě v tomto snímku nastal okamžik (pro jednorázové vypuštění částic)."""
    return st.time < moment <= t or (moment <= 0 < t <= st.dt + 1e-6 and st.time == 0)


class Motes:
    """Prach ve vzduchu, který pomalu pluje ve světle (každý snímek spočítaný, bez stavu)."""

    def __init__(self, stage, count: int, center, size, color="cream", grain: float = 0.012, seed: int = 1,
                 additive: bool = False, rise: float = 0.05) -> None:
        self.cloud = fx.Cloud(stage, count, additive=additive, name="motes")
        rng = np.random.default_rng(seed)
        self.base = (np.array(center, dtype=np.float32)
                     + (rng.random((count, 3)).astype(np.float32) - 0.5) * np.array(size, dtype=np.float32))
        self.phase = rng.random((count, 3)).astype(np.float32) * 6.283
        self.speed = 0.25 + rng.random(count).astype(np.float32) * 0.5
        self.grain = grain * (0.5 + rng.random(count).astype(np.float32))
        self.cloud.size[:] = self.grain
        names = [color] if isinstance(color, str) else list(color)
        self.cloud.color[:] = fx.colors(names)[rng.integers(0, len(names), count)]
        self.rise, self.height = rise, float(size[2])
        self.low = float(center[2]) - self.height / 2

    def update(self, t: float, wind=(0.0, 0.0, 0.0), power: float = 1.0, camera=None, near: float = 1.5) -> None:
        """camera = poloha kamery: zrnka blíž než near se skryjí (u objektivu by byla jako velké čtverce)."""
        sway = np.sin(self.phase + t * self.speed[:, None] * np.array([1.0, 0.8, 1.3], dtype=np.float32)) * 0.25
        pos = self.base + sway + np.array(wind, dtype=np.float32) * t
        pos[:, 2] = self.low + (self.base[:, 2] - self.low + sway[:, 2] + self.rise * t * self.speed) % self.height
        self.cloud.pos[:] = pos
        self.cloud.color[:, 3] = power
        size = self.grain.copy()
        if camera is not None:
            dist = np.linalg.norm(pos - np.array(tuple(camera), dtype=np.float32), axis=1)
            size *= np.clip((dist - near) / near, 0.0, 1.0)
        self.cloud.size[:] = size


"""Společné pomůcky čtyř mezihher po porážce bossů (memory_guardian, omen_reflection, campfire_ada, life_returns).

Jen to, co dílna (film/*) neumí a co potřebují aspoň dvě mezihry: výška země ze skutečné mapy, oheň,
poletující prach a světlušky, kniha, hrnek a plynulé pohyby kamery.
"""
from __future__ import annotations

import math

import bpy
from mathutils import Vector

from film import fx, kit
from film.timeline import clamp, lerp, noise, rand

V = Vector


# ---- země ze skutečné mapy -------------------------------------------------------------------------

def ground_z(st: kit.Stage, place, x: float, y: float, water: bool = False, top: float | None = None) -> float:
    """Výška povrchu herní mapy v bodě (x, y): paprsek shora, počítají se jen objekty místa.

    water=False hladinu přeskočí (vrátí břeh nebo dno). Volat v build(), dokud ve scéně nejsou figurky.
    """
    deps = bpy.context.evaluated_depsgraph_get()
    mine = {obj.name for obj in place.objects}
    z = (place.player.z + 80.0) if top is None else top
    for _ in range(12):
        hit, loc, _normal, _index, obj, _matrix = st.scene.ray_cast(deps, V((x, y, z)), V((0, 0, -1)))
        if not hit:
            return place.player.z
        name = obj.name if obj else ""
        ok = name in mine or (obj and obj.parent and obj.parent.name in mine)
        if ok and (water or not name.startswith("FILMWATER")):
            return loc.z
        z = loc.z - 0.01
    return place.player.z


def on_ground(st, place, x, y, lift: float = 0.0) -> Vector:
    return V((x, y, ground_z(st, place, x, y) + lift))


#: Stromy a keře z mapy regionu (grid_world.gd: OBJECTS). Vývoz z Godotu je vynechá, protože je hra kreslí
#: dávkově shaderem far_tree a export_location.gd tyto sítě přeskakuje – film je proto sází sám na jejich políčka.
TREES = {"T": ("tree_%d", 3), "A": ("autumn_tree_%d", 3), "Y": ("conifer_%d", 3), "k": ("bush", 1)}


def plant(st, place, region: str, x0: int, z0: int, x1: int, z1: int, chars: str = "TAYk", sway: bool = True) -> list:
    """Vysází stromy a keře z mapy regionu na jejich políčka (sloupce x0..x1, řádky z0..z1), jako je staví hra:
    model podle druhu, náhodné natočení a velikost 0,72–0,92. Vrací postavené objekty (pro st.wind)."""
    rows = (kit.GAME / "data" / "maps" / f"{region}.txt").read_text(encoding="utf-8").split("\n")
    made = []
    for z in range(max(0, z0), min(len(rows), z1 + 1)):
        for x in range(max(0, x0), min(len(rows[z]), x1 + 1)):
            ch = rows[z][x]
            if ch not in chars or ch not in TREES:
                continue
            name, variants = TREES[ch]
            seed = int(rand(x * 7919 + z * 104729, 77) * 100000)
            px, py = x + 0.5 + place.offset.x, -(z + 0.5) + place.offset.y
            obj = st.model(name % (seed % variants) if variants > 1 else name, (px, py, ground_z(st, place, px, py)),
                           rot=seed % 360, scale=0.72 + (seed % 5) * 0.05)
            made.append(obj)
    if sway and made:
        st.wind(made, 0.8)
    return made


# ---- emise částic v čase ---------------------------------------------------------------------------

def per_frame(rate: float, t: float, dt: float) -> int:
    """Kolik částic vypustit v tomto snímku, aby jich za vteřinu vyšlo rate (stejně v každém běhu)."""
    return max(0, int(rate * t) - int(rate * max(0.0, t - dt)))


class Motes:
    """Prach ve světle, pyl nebo světlušky: pomalé částice v kvádru kolem středu, které se vznášejí."""

    def __init__(self, st, center, size=(8, 8, 3), count: int = 300, colors=("cream",), additive: bool = True,
                 particle: float = 0.02, rate: float = 40.0, life: float = 4.0, lift: float = 0.05, drift=(0.1, 0.0, 0.0),
                 seed: int = 1) -> None:
        self.p = fx.Particles(st, count, additive=additive, gravity=0.0, drag=0.2)
        self.center, self.size, self.colors = V(center), V(size), list(colors)
        self.particle, self.rate, self.life, self.lift, self.drift, self.seed = particle, rate, life, lift, V(drift), seed
        self.on = True
        self._n = 0

    def update(self, st, t: float) -> None:
        if not self.on:
            return
        for _ in range(per_frame(self.rate, t, st.dt)):
            self._n += 1
            k = self._n
            at = self.center + V(((rand(k, self.seed) - 0.5) * self.size.x, (rand(k, self.seed + 1) - 0.5) * self.size.y,
                                  (rand(k, self.seed + 2) - 0.5) * self.size.z))
            self.p.emit(1, at, speed=0.08, color=self.colors, size=self.particle, life=self.life,
                        push=tuple(self.drift + V((0, 0, self.lift))))


# ---- oheň ------------------------------------------------------------------------------------------

class Campfire:
    """Táborák: kruh kamenů, polena, plameny z částic, uhlíky, kouř, mihotavé světlo a záře.

    strength 1 = plný oheň, 0.15 = dohasínající žhavé uhlíky. update() volat každý snímek.
    """

    def __init__(self, st, at, scale: float = 1.0, seed: int = 3) -> None:
        self.at, self.scale, self.seed = V(at), scale, seed
        s = scale
        for i in range(9):
            a = i / 9 * math.tau + 0.3
            st.box((0.2 * s, 0.17 * s, 0.13 * s), self.at + V((math.cos(a) * 0.46 * s, math.sin(a) * 0.46 * s, 0)),
                   ("slate", "dusk", "ash")[i % 3], rot=math.degrees(a) + 20)
        for i, (rot, tilt) in enumerate(((10, 0), (70, 0), (130, 0), (40, 1))):
            log = st.box((0.62 * s, 0.1 * s, 0.1 * s), self.at + V((0, 0, 0.03 * s + 0.06 * s * tilt)),
                         ("bark", "umber", "bark", "clay")[i], rot=rot)
            log.rotation_euler.x = math.radians(8 * (i - 1.5))
        st.box((0.5 * s, 0.5 * s, 0.03 * s), self.at, "black")
        self.embers_bed = st.box((0.36 * s, 0.36 * s, 0.05 * s), self.at + V((0, 0, 0.02 * s)), "orange", lit=False)
        self.flame = fx.Particles(st, 500, additive=True, gravity=1.4, drag=1.5)
        self.sparks = fx.Particles(st, 160, additive=True, gravity=-0.6, drag=0.4)
        self.smoke = fx.Particles(st, 120, additive=False, gravity=0.35, drag=0.6)
        self.light = st.lamp(self.at + V((0, 0, 0.6 * s)), "amber", 260.0 * s, radius=0.35)
        self.glow = fx.Glow(st, self.at + V((0, 0, 0.35 * s)), "orange", 0.9 * s, 0.45)
        self.strength = 1.0

    def update(self, st, t: float) -> None:
        s, k = self.scale, self.strength
        flick = 0.82 + 0.12 * noise(t * 7.0, self.seed) + 0.08 * noise(t * 17.0, self.seed + 1)
        self.light.data.energy = 260.0 * s * (0.1 + 0.9 * k) * flick
        self.light.location = self.at + V((0.05 * noise(t * 3, 5), 0.05 * noise(t * 3, 6), (0.35 + 0.35 * k) * s))
        self.glow.power = 0.5 * k * flick + 0.08
        self.glow.size = (0.5 + 0.6 * k) * s
        n = per_frame(160 * k + 6, t, st.dt)
        if n:
            self.flame.emit(n, self.at + V((0, 0, 0.08 * s)), speed=0.35 * s, color=("yellow", "amber", "orange", "orange", "red"),
                            size=0.07 * s * (0.5 + 0.5 * k), life=0.55 * (0.4 + 0.6 * k), spread=(1, 1, 0.3), push=(0, 0, 0.5 * s * k),
                            jitter=0.11 * s)
        n = per_frame(10 * k + 1.5, t, st.dt)
        if n:
            self.sparks.emit(n, self.at + V((0, 0, 0.25 * s)), speed=0.5 * s, color=("yellow", "amber"), size=0.012 * s,
                             life=1.6, spread=(0.6, 0.6, 0.4), push=(0.05, 0, 1.2 * s * (0.4 + 0.6 * k)), jitter=0.08 * s)
        n = per_frame(5 * (0.3 + k), t, st.dt)
        if n:
            self.smoke.emit(n, self.at + V((0, 0, 0.7 * s * k + 0.15)), speed=0.08, color=("dusk", "slate"),
                            size=0.032 * s, life=1.8, spread=(0.4, 0.4, 0.2), push=(0.1, 0.03, 0.4), jitter=0.06 * s)


# ---- drobné rekvizity ------------------------------------------------------------------------------

def book(st, color="red", size: float = 1.0):
    """Malá knížka: desky, stránky a hřbet. Vrací kořenový objekt (počátek uprostřed dole)."""
    root = bpy.data.objects.new("book", None)
    st.scene.collection.objects.link(root)
    for dims, at, c in (((0.2, 0.15, 0.012), (0, 0, 0), color), ((0.19, 0.14, 0.03), (0.004, 0, 0.012), "cream"),
                        ((0.2, 0.15, 0.012), (0, 0, 0.042), color), ((0.014, 0.15, 0.054), (-0.1, 0, 0), "wine")):
        part = st.box(tuple(d * size for d in dims), tuple(a * size for a in at), c)
        part.parent = root
    return root


def mug(st, at, color="clay", rot: float = 0.0):
    """Hrnek s uchem."""
    root = bpy.data.objects.new("mug", None)
    st.scene.collection.objects.link(root)
    root.location = at
    root.rotation_euler.z = math.radians(rot)
    for dims, off, c in (((0.085, 0.085, 0.1), (0, 0, 0), color), ((0.065, 0.065, 0.004), (0, 0, 0.097), "umber"),
                         ((0.02, 0.018, 0.06), (0.052, 0, 0.022), color)):
        part = st.box(dims, off, c)
        part.parent = root
    return root


# ---- kamera ----------------------------------------------------------------------------------------

def orbit(center, radius: float, angle: float, height: float) -> Vector:
    """Bod na kružnici kolem středu (úhel ve stupních, 0 = +X)."""
    a = math.radians(angle)
    return V(center) + V((math.cos(a) * radius, math.sin(a) * radius, height))


def handheld(t: float, amount: float = 0.03, seed: int = 0) -> Vector:
    """Jemný třes ruční kamery."""
    return V((noise(t * 0.9, seed) * amount, noise(t * 0.8, seed + 1) * amount, noise(t * 1.1, seed + 2) * amount * 0.7))


def shot(t: float, start: float, end: float) -> float:
    """Poměr 0..1 uvnitř záběru."""
    return clamp((t - start) / (end - start))


def mixv(a, b, w: float) -> Vector:
    return V(lerp(tuple(a), tuple(b), w))

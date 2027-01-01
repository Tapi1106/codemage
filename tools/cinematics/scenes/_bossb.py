"""Společné pomůcky filmových nástupů bossů R6–R9 (aréna, pochodně, prach, otřesy, kotouče na zemi).

Arény posledních čtyř bossů mají stejný půdorys: hrdina vchází na `arena.player` (10.5, -12.5), boss stojí na
`arena.boss_spawn` (10.5, -5.5), za ním severní brána, po stranách sloupy a pochodně. Tento modul nepřestavuje nic
z místa, jen ho oživuje: plameny a jiskry pochodní, poletující prach, kotouče a prstence na zemi, třes kamery a
plynulý návrat do herní kamery.
"""
from __future__ import annotations

import math

import bpy
import numpy as np

from film import fx, kit
from film.timeline import clamp, ease, lerp, noise, rand
from film.world import Location

V = kit.Vector

class Arena:
    """Herní aréna s filmovým světlem: ztlumené slunce, tmavší stín, živé pochodně a prach."""

    def __init__(self, st: kit.Stage, name: str, sun_power: float = 0.75, ambient=0.6, embers: bool = True) -> None:
        self.st = st
        self.place = place = Location(st, name)
        info = place.info
        # stejné slunce jako ve hře (směr i barva), jen tlumenější a s hlubším stínem – nálada před soubojem
        sun = info["sun"]
        x, y, z = sun["from"]
        self.sun_az = math.degrees(math.atan2(y, x))
        self.sun_h = math.degrees(math.asin(max(-1.0, min(1.0, z))))
        self.sun_color = tuple(kit.linear(c * 255.0) for c in sun["color"])
        env = info["env"]
        amb = [kit.linear(c * 255.0) for c in env["ambient"]]
        top = max(amb) or 1.0
        self.ambient = tuple(c / top * (0.2 + env["ambient_energy"]) * ambient for c in amb)
        self.sun_power = sun_power * sun["energy"] / 0.95
        self.light(1.0)
        self.torches = []           # (lamp, základní energie, poloha plamene)
        self.crystals = []
        for lamp in place.lamps:
            color = lamp.data.color
            item = (lamp, lamp.data.energy, V(lamp.location))
            (self.torches if color[0] > 0.9 and color[2] < 0.5 else self.crystals).append(item)
        self.flames = [fx.Glow(st, pos + V((0, 0, 0.05)), "amber", 0.32, 0.9) for _, _, pos in self.torches]
        self.fire = fx.Particles(st, 900, additive=True, gravity=1.6, drag=1.8, name="fire") if embers else None
        self.level = [1.0] * len(self.torches)

    def light(self, power: float = 1.0, ambient: float = 1.0) -> None:
        """Slunce a stín scény; power a ambient násobí filmové nastavení (zhasínání, záblesk)."""
        self.st.sun(self.sun_az, self.sun_h, self.sun_color, self.sun_power * power,
                    tuple(c * ambient for c in self.ambient))

    @property
    def player(self) -> kit.Vector:
        return self.place.player.copy()

    @property
    def spawn(self) -> kit.Vector:
        return V((self.place.boss_spawn.x, self.place.boss_spawn.y, 0.0))

    @property
    def game_camera(self) -> kit.Vector:
        return self.place.game_camera.copy()

    def tick_torches(self, t: float, levels=None, color_override=None) -> None:
        """Plápolání pochodní. levels = síla každé pochodně 0..1 (zhasínání), jinak všechny plně."""
        if levels is not None:
            self.level = list(levels)
        for index, ((lamp, base, pos), glow) in enumerate(zip(self.torches, self.flames)):
            level = clamp(self.level[index], 0.0, 3.0)
            flicker = 0.82 + 0.18 * noise(t * 7.0 + index * 3.1, 40 + index) + 0.08 * noise(t * 19.0 + index, 60 + index)
            lamp.data.energy = base * level * flicker
            glow.power = 0.75 * min(level, 1.6) * flicker
            glow.size = 0.26 + 0.08 * flicker * min(level, 1.4)
            if color_override:
                glow.color = color_override
                lamp.data.color = kit.col(color_override)[:3]
            if self.fire is not None and level > 0.15:
                count = 2 if level > 0.5 else 1
                self.fire.emit(count, pos + V((0, 0, -0.06)), speed=0.25, color=["yellow", "amber", "orange", "amber"],
                               size=0.045 * min(level, 1.3), life=0.42, spread=(1, 1, 0.6), push=(0, 0, 0.55), jitter=0.035)
        for index, (lamp, base, _) in enumerate(self.crystals):
            lamp.data.energy = base * (0.85 + 0.15 * math.sin(t * 2.3 + index))


class Motes:
    """Poletující prach ve světle (stálý, vypočtený z času – žádné nahodilé blikání)."""

    def __init__(self, st: kit.Stage, center, size=(18, 13, 4), count: int = 260, color="mist", strength: float = 0.22,
                 seed: int = 3) -> None:
        self.cloud = fx.Cloud(st, count, additive=True, name="motes")
        rng = np.random.default_rng(seed)
        self.base = (rng.random((count, 3)).astype(np.float32) - 0.5) * np.array(size, dtype=np.float32)
        self.base[:, 2] += size[2] / 2
        self.base += np.array(tuple(center), dtype=np.float32)
        self.phase = rng.random((count, 3)).astype(np.float32) * 50
        self.sizes = rng.uniform(0.006, 0.015, count).astype(np.float32)
        self.color, self.strength = color, strength
        self.lift = 0.0          # vzestup celého prachu (kouzlo ho zvedne)

    def tick(self, t: float, strength: float | None = None, color=None) -> None:
        drift = np.stack([np.sin(t * 0.21 + self.phase[:, 0]) * 0.35, np.sin(t * 0.17 + self.phase[:, 1]) * 0.35,
                          np.sin(t * 0.13 + self.phase[:, 2]) * 0.25 + self.lift], axis=1)
        self.cloud.pos[:] = self.base + drift
        self.cloud.size[:] = self.sizes
        r, g, b, _ = kit.col(color or self.color)
        twinkle = 0.6 + 0.4 * np.sin(t * 1.3 + self.phase[:, 0] * 3)
        self.cloud.color[:] = np.stack([np.full_like(twinkle, r), np.full_like(twinkle, g), np.full_like(twinkle, b),
                                        twinkle * (self.strength if strength is None else strength)], axis=1)


class Disc:
    """Kotouč nebo prstenec ležící na zemi (stín pod bossem, rázová vlna, magický kruh)."""

    def __init__(self, st: kit.Stage, at, radius: float = 1.0, color="black", ring: bool = False, additive: bool = False,
                 steps: int = 48, name: str = "disc") -> None:
        self.ring, self.steps = ring, steps
        rings = (0.0, 0.72, 0.86, 1.0) if ring else (0.0, 0.55, 1.0)
        self.profile = (0.0, 0.0, 1.0, 0.0) if ring else (1.0, 0.75, 0.0)
        verts, faces = [], []
        for radius_k in rings:
            for i in range(steps):
                a = i / steps * math.tau
                verts.append((math.cos(a) * radius_k, math.sin(a) * radius_k, 0.0))
        for r_index in range(len(rings) - 1):
            for i in range(steps):
                a0, a1 = r_index * steps + i, r_index * steps + (i + 1) % steps
                faces.append((a0, a1, a1 + steps, a0 + steps))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        self.mesh = mesh
        material = kit.flat_material("FilmFlatAdd", additive=True) if additive else kit.flat_material(
            "FilmFlatBlend", blended=True)
        self.obj = st.add(name, mesh, material, shadow=False)
        self.at, self.radius, self.color, self.alpha, self.spin = V(at), radius, color, 1.0, 0.0
        self.squash = 1.0
        st.tickers.append(self)

    def tick(self, stage: kit.Stage) -> None:
        self.obj.hide_render = self.alpha <= 0.003 or self.radius <= 0.001
        self.obj.location = self.at + V((0, 0, 0.02))
        self.obj.rotation_euler = (0, 0, self.spin)
        self.obj.scale = (self.radius, self.radius * self.squash, 1)
        r, g, b, _ = kit.col(self.color)
        alphas = np.repeat(np.array(self.profile, dtype=np.float32), self.steps) * self.alpha
        data = np.zeros((len(alphas), 4), dtype=np.float32)
        data[:, :3] = (r, g, b)
        data[:, 3] = alphas
        self.mesh.color_attributes["Color"].data.foreach_set("color", data.ravel())
        self.mesh.update()


def relief(st: kit.Stage, sheet: str, scale: float, thickness: float = 1.0) -> fx.Relief:
    """Boss jako 3D těleso (barvy převádí do lineárního prostoru už dílna)."""
    return fx.Relief(st, sheet, scale, thickness)


def sprite_flat(st: kit.Stage, sheet: str, frame=(0, 0), color="black", alpha: float = 0.8, name: str = "silhouette"):
    """Plochá silueta z pixelů herního spritu, ležící na zemi (stín postavy). Vrací (objekt, materiál, délka).

    Počátek je u nohou, postava se táhne podél +Y; délka = výška siluety v metrech při měřítku 1.
    """
    offsets, _ = fx.sprite_pixels(sheet, frame)
    px = kit.SPRITE_PIXEL
    low = offsets[:, 1].min() - 0.5
    verts, faces = [], []
    for index, (x, y) in enumerate(offsets):
        x0, x1 = (x - 0.5) * px, (x + 0.5) * px
        y0, y1 = (y - 0.5 - low) * px, (y + 0.5 - low) * px
        base = index * 4
        verts += [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
        faces.append((base, base + 1, base + 2, base + 3))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mat = kit.flat_material("FilmFlat_" + name, fixed=(*kit.col(color)[:3], alpha))
    obj = st.add(name, mesh, mat, shadow=False)
    length = (offsets[:, 1].max() + 0.5 - low) * px
    return obj, mat, length


def set_alpha(mat, alpha: float) -> None:
    mat.node_tree.nodes["alpha"].outputs[0].default_value = clamp(alpha)


def shake(t: float, hits, seed: int = 0) -> tuple[kit.Vector, float]:
    """Třes kamery po dopadech: hits = [(čas, síla v metrech, doznění v s)]. Vrací (posun, natočení ve stupních)."""
    amount = 0.0
    for start, strength, length in hits:
        x = (t - start) / length
        if 0 <= x <= 1:
            amount += strength * (1 - x) ** 2
    if amount <= 1e-5:
        return V((0, 0, 0)), 0.0
    offset = V((noise(t * 21, seed + 1), noise(t * 23, seed + 2), noise(t * 19, seed + 3) * 0.7)) * amount
    return offset, noise(t * 17, seed + 4) * amount * 9


def handheld(t: float, amount: float = 0.02, seed: int = 9) -> kit.Vector:
    """Jemné dýchání kamery z ruky."""
    return V((noise(t * 0.7, seed), noise(t * 0.6, seed + 1), noise(t * 0.8, seed + 2) * 0.6)) * amount


#: Vodorovný zorný úhel filmu, který odpovídá svislým 40° herní kamery.
GAME_FOV = math.degrees(2 * math.atan(math.tan(math.radians(20)) * 1280 / 544))


def game_frame(arena: Arena, boss_top: float = 4.4) -> tuple[kit.Vector, float]:
    """Kam a jak široce se dívat z herní kamery na konci filmu, aby byl v obraze hrdina i celý boss.

    Hra má v souboji kameru stále nad hrdinou a zabírá i bosse; film končí ze stejného místa.
    """
    cam = arena.game_camera
    head, top = arena.player + V((0, 0, -0.1)), arena.spawn + V((0, 0, boss_top + 0.1))
    a = math.atan2(cam.z - head.z, (head - cam).xy.length)
    b = math.atan2(cam.z - top.z, (top - cam).xy.length)
    pitch = (a + b) / 2
    north = (arena.spawn - cam).xy.normalized()
    look = cam + V((north.x * math.cos(pitch), north.y * math.cos(pitch), -math.sin(pitch))) * 10
    # svislý zorný úhel 40° jako herní kamera (ve filmu 2,35:1 to dělá vodorovně 81°)
    return look, GAME_FOV


def to_game_camera(arena: Arena, w: float, at, look, fov: float, kind: str = "inout", boss_top: float = 4.4):
    """Plynulý dojezd do herní kamery: w = 0 vlastní záběr, w = 1 herní kamera nad hrdinou."""
    w = ease(w, kind)
    goal_look, goal_fov = game_frame(arena, boss_top)
    return lerp(tuple(at), tuple(arena.game_camera), w), lerp(tuple(look), tuple(goal_look), w), lerp(fov, goal_fov, w)


def camera(st: kit.Stage, at, look, fov: float = 40.0, roll: float = 0.0, t: float = 0.0, hits=(), hand: float = 0.0):
    """Kamera s třesem po dopadech a lehkým pohybem z ruky."""
    offset, twist = shake(t, hits)
    sway = handheld(t, hand) if hand else V((0, 0, 0))
    st.camera(V(tuple(at)) + offset + sway, V(tuple(look)) + offset * 0.6 + sway * 0.5, fov=fov, roll=roll + twist)


def boss_eyes(relief: fx.Relief, offsets_px=((-5, 99.5), (5, 99.5)), depth_px: float = 11.0) -> list[kit.Vector]:
    """Světové polohy očí bosse (pixely spritu od středu dole) těsně před čelem tělesa."""
    matrix = relief._matrix()
    px = relief.pixel
    return [matrix @ V((x * px, -(depth_px * relief.thickness + 1.0) * px, z * px)) for x, z in offsets_px]


class RuneRing:
    """Kruh vymyšlených run ležící na zemi (magický kruh). Žádné písmo žádného jazyka, jen glyfy a světlo."""

    def __init__(self, st: kit.Stage, at, radius: float = 2.0, count: int = 14, pixel: float = 0.06, color="orchid",
                 seed: int = 7, name: str = "runes") -> None:
        verts, faces, owner = [], [], []
        for index in range(count):
            angle = index / count * math.tau
            radial = V((math.cos(angle), math.sin(angle), 0))
            tangent = V((-math.sin(angle), math.cos(angle), 0))
            center = radial * radius
            for x, y in fx.rune(index + seed * 3, seed):
                base = center + tangent * ((x - 2) * pixel) + radial * ((y - 3) * pixel)
                corner = [base + tangent * (dx * pixel * 0.45) + radial * (dy * pixel * 0.45)
                          for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                start = len(verts)
                verts += [tuple(c) for c in corner]
                faces.append((start, start + 1, start + 2, start + 3))
                owner.append(index)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh, self.count = mesh, count
        self.owner = np.repeat(np.array(owner), 4)
        self.obj = st.add(name, mesh, kit.flat_material("FilmFlatAdd", additive=True), V(at) + V((0, 0, 0.025)), shadow=False)
        self.rings = [Disc(st, V(at), radius + 0.32, color, ring=True, additive=True, name=name + "_out"),
                      Disc(st, V(at), radius - 0.3, color, ring=True, additive=True, name=name + "_in")]
        self.color, self.power, self.spin, self.lit = color, 1.0, 0.0, 1.0
        st.tickers.append(self)

    def tick(self, stage: kit.Stage) -> None:
        visible = self.power > 0.003
        self.obj.hide_render = not visible
        self.obj.rotation_euler = (0, 0, self.spin)
        r, g, b, _ = kit.col(self.color)
        on = np.clip(self.lit * self.count - self.owner, 0, 1)            # runy se rozsvěcují postupně dokola
        data = np.zeros((len(self.owner), 4), dtype=np.float32)
        data[:, :3] = (r, g, b)
        data[:, 3] = on * self.power
        self.mesh.color_attributes["Color"].data.foreach_set("color", data.ravel())
        self.mesh.update()
        for index, ring in enumerate(self.rings):
            ring.color, ring.spin = self.color, -self.spin * (1 if index else -1)
            ring.alpha = 0.8 * self.power * min(1.0, self.lit * 1.5)

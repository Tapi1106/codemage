"""Pozadí míst: co je za okrajem vyvezeného světa. Pás skutečných stromů nebo balvanů hned za okrajem, za ním dva
malované prstence (les, skály, kopce – backdrop_art.py), každý bledší a blíž barvě obzoru.

Barvy se berou každý snímek z oblohy a mlhy záběru, takže pozadí samo sedí ke dni, soumraku i noci a k tomu, co si
nastaví scéna. Location ho staví sama (place.backdrop); druh určí podle toho, co na místě roste.
"""
from __future__ import annotations

import bpy
import numpy as np

from . import flora, kit
from .surface import Net

FOLDER = kit.WORK / "backdrop"
#: Prstence: (malba, vzdálenost za okrajem v metrech, výška v metrech, kolikrát se malba opakuje, podíl oparu).
RINGS = {
    "conifers": (("conifers", 24, 13, 3, .30), ("hills", 85, 27, 2, .62)),
    "woods": (("woods", 24, 11, 3, .30), ("hills", 85, 27, 2, .62)),
    "crags": (("crags", 34, 9, 4, .42), ("crags", 95, 19, 3, .70)),
    "hills": (("woods", 60, 13, 5, .45), ("hills", 130, 34, 2, .68)),
}
BELT = {"conifers": ("conifer_0", "conifer_1", "conifer_2"), "woods": ("tree_0", "tree_1", "tree_2", "conifer_1"), "crags": ("rock_big",), "hills": ()}
WIDE = 13.0                           # šířka pásu stromů za okrajem místa (m)


def _ring_material(name: str, haze: float):
    mat = kit._new_material("FilmBackdrop_" + name)
    net = Net(mat.node_tree)
    uv = net.node("ShaderNodeUVMap", uv_map="UVMap").outputs[0]
    image = bpy.data.images.load(str(FOLDER / f"{name}.png"), check_existing=True)
    image.colorspace_settings.name, image.alpha_mode = "Non-Color", "CHANNEL_PACKED"
    seen = net.image(image, uv, "Linear")
    part = net.node_link("ShaderNodeSeparateColor", seen["Color"])
    colors = {}
    for key in ("dark", "light", "air", "grade"):
        node = net.node("ShaderNodeRGB")
        node.name = key
        colors[key] = node.outputs[0]
    tone = net.mix(colors["dark"], colors["light"], part["Red"])
    far = net.math("ADD", haze, net.math("MULTIPLY", net.math("SUBTRACT", 1.0, part["Green"]), (1 - haze) * .5))
    # u země leží opar: hmota lesa z něj vystupuje
    low = net.step(net.split(uv)["Y"], 0.0, 0.5, 0.55, 0.0)
    far = net.math("MAXIMUM", far, net.math("ADD", net.math("MULTIPLY", far, .6), low), clamp=True)
    color = net.vec("MULTIPLY", net.mix(tone, colors["air"], far), colors["grade"])
    glow, clear, both = net.node("ShaderNodeEmission"), net.node("ShaderNodeBsdfTransparent"), net.node("ShaderNodeMixShader")
    net.links.new(color, glow.inputs["Color"])
    net.links.new(net.step(seen["Alpha"], .3, .7), both.inputs["Fac"])
    net.links.new(clear.outputs[0], both.inputs[1])
    net.links.new(glow.outputs[0], both.inputs[2])
    net.links.new(both.outputs[0], net.node("ShaderNodeOutputMaterial").inputs["Surface"])
    mat.surface_render_method = "DITHERED"
    return mat


def _ring(stage, name: str, center, radius: float, base: float, height: float, turns: int, haze: float, shift: float):
    n = 96
    a = np.linspace(0, 2 * np.pi, n + 1)
    x, y = center[0] + np.cos(a) * radius, center[1] + np.sin(a) * radius
    co = np.concatenate((np.stack((x, y, np.full(n + 1, base)), 1), np.stack((x, y, np.full(n + 1, base + height)), 1)))
    mesh = bpy.data.meshes.new("backdrop_" + name)
    mesh.from_pydata(co.tolist(), [], [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)])
    u = a / (2 * np.pi) * turns + shift
    uv = np.array([(u[i + dx], v) for i in range(n) for dx, v in ((0, .004), (1, .004), (1, .996), (0, .996))], np.float32)
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
    obj = stage.add("backdrop_" + name, mesh, _ring_material(name, haze), shadow=False)
    obj.hide_viewport = True                                  # paprsky scén pozadí nevidí
    return obj


class Backdrop:
    """Prstence pozadí kolem místa. visible = zapnout/vypnout, kind = "conifers", "woods", "crags", "hills"."""

    def __init__(self, stage, land, kind: str, floor: float, grown=(), seed: int = 21) -> None:
        """grown = modely stromů, které na místě rostou: stejné pokračují i za jeho okrajem."""
        self.stage, self.kind, self.visible, self._hidden, self._on = stage, kind, True, None, None
        j, i = np.nonzero(land.tiled)
        self.low = np.array((i.min(), j.min())) + land.origin
        self.high = np.array((i.max() + 1, j.max() + 1)) + land.origin
        self.center = (self.low + self.high) / 2
        reach = float(np.linalg.norm(self.high - self.low) / 2)
        self.rings = [_ring(stage, art, self.center, reach + away, floor - 1.5, tall * max(1.0, (reach + away) / (14 + away)), turns, haze, .37 * k)
                      for k, (art, away, tall, turns, haze) in enumerate(RINGS[kind])]
        self.belt = None
        self.species = tuple(sorted({m for m in grown if m in flora.FAR and m != "bush"}))[:5] or BELT[kind] if kind != "crags" else BELT[kind]
        models = [f"{name}-{'far' if name in flora.FAR else k}" for name in self.species for k in range(1 if name in flora.FAR else 3)]
        if models and flora.ready():
            self._plant(np.random.default_rng(seed), models, floor)
        stage.finishers.append(self)
        stage.tickers.append(self)

    def _plant(self, rng, models, floor) -> None:
        """Pás stromů (balvanů) hned za okrajem místa: u okraje řídký, dál hustý, aby nebylo vidět, kde svět končí."""
        rock = self.kind == "crags"
        step = 3.4 if rock else 1.9
        grid = np.stack(np.meshgrid(*(np.arange(0, s, step) for s in self.high - self.low + 2 * WIDE)), -1).reshape(-1, 2)
        p = grid + self.low - WIDE + rng.uniform(-.45, .45, grid.shape) * step
        out = np.linalg.norm(np.maximum(np.maximum(self.low - p, p - self.high), 0), axis=1)
        keep = (out > (1.6 if rock else 1.1)) & (out < WIDE) & (rng.random(len(p)) < np.clip(.3 + out / 9, 0, .92) * (.55 if self.kind == "woods" else 1))
        p, out = p[keep], out[keep]
        scale = rng.uniform(.8, 1.3, len(p)) * (1 + out / 40)
        if rock:
            scale *= rng.uniform(.8, 2.4, len(p)) * (1 + out / 14)
        self.co = np.column_stack((p, np.full(len(p), floor - (.35 if rock else .1)))).astype(np.float32)
        self.turn = np.stack((np.zeros(len(p)), np.zeros(len(p)), rng.uniform(0, 6.28, len(p))), 1)
        self.size, self.pick = scale[:, None] * np.ones(3), rng.integers(0, len(models), len(p))
        self.belt = flora._Layer(self.stage, "belt", models + [m.replace("-far", "-1-fine") for m in models if m.endswith("-far")], len(p), False, False)

    def _in_view(self) -> np.ndarray:
        """Stromy, které kamera nevidí, se nekreslí."""
        cam = self.stage.cam
        gap = self.co[:, :2] - np.array(tuple(cam.matrix_world.translation))[:2]
        right, _, forward = (np.array(tuple(a))[:2] for a in self.stage.camera_axes())
        ahead = gap @ forward
        return np.abs(gap @ right) < ahead * np.tan(cam.data.angle / 2) * 1.2 + 3

    def _clear_view(self) -> np.ndarray:
        """Kamera smí stát i za okrajem místa: stromy mezi ní a mýtinou (a těsně u ní) z obrazu zmizí na celý záběr."""
        cam = np.array(tuple(self.stage.cam.matrix_world.translation))[:2]
        forward = np.array(tuple(self.stage.camera_axes()[2]))[:2]
        gap = self.co[:, :2] - cam
        far = np.linalg.norm(gap, axis=1)
        block = far < 3.2
        if np.linalg.norm(np.clip(cam, self.low, self.high) - cam) > .8:
            back = np.linalg.norm(cam - self.center)
            block |= (np.linalg.norm(self.co[:, :2] - self.center, axis=1) < back + 4) & (gap @ forward > -1) & (far < back)
        return block

    def tick(self, stage) -> None:
        """Které stromy pásu záběr vynechá a které mají jemné listí. Běží i pro snímky, které se nekreslí: film se
        vykresluje po částech ve více procesech a na jejich švu se pozadí nesmí změnit."""
        if self.belt is None:
            return
        block = self._clear_view()
        fresh = self._hidden is None or stage.is_cut
        self._hidden = block if fresh else self._hidden | block
        if fresh:                                             # stromy blízko kamery mají jemné listí; mění se jen na střihu
            near = np.linalg.norm(self.co - np.array(tuple(stage.cam.matrix_world.translation)), axis=1) < 15
            self._look = self.pick + np.where(near & (self.kind != "crags"), len(self.species), 0)
            self._on = None

    def finish(self, stage) -> None:
        for obj in self.rings:
            obj.hide_render = not self.visible
        horizon, top = (np.array(c) for c in stage.sky_colors())
        fog = np.array(stage.look.nodes["fog_color"].outputs[0].default_value[:3])
        air = horizon * .8 + fog * .2
        dark = fog * .34 + top * .1
        if self.kind != "crags":
            dark = dark * (.72, 1.0, .74)
        light = dark * 2.1 + air * .12
        grade = stage.look.nodes["grade"].outputs[0].default_value[:3]
        for obj in self.rings:
            nodes = obj.data.materials[0].node_tree.nodes
            for key, color in (("dark", dark), ("light", light), ("air", air), ("grade", grade)):
                nodes[key].outputs[0].default_value = (*color, 1)
        if self.belt is None:
            return
        self.belt.obj.hide_render = not self.visible
        on = ~self._hidden & self._in_view()
        if self._on is None or (on != self._on).any():
            self._on = on
            self.belt.show(self.co[on], self.turn[on], self.size[on], self._look[on])


def choose(name: str, models: list[str], env: dict) -> str | None:
    """Jaké pozadí místo dostane: podle stromů na mapě a podle toho, zda je pod širým nebem. None = interiér."""
    if not env.get("sky") and not name.startswith("boss_"):
        return None
    conifers = sum(m.startswith("conifer") for m in models)
    leafy = sum(m.startswith(("tree", "autumn", "orchard", "bush")) for m in models)
    if conifers + leafy >= 5:
        return "conifers" if conifers > leafy else "woods"
    return "hills" if env.get("sky") else "crags"

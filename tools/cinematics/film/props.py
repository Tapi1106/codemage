"""Rekvizity ve filmu: knihy s ohebnými listy, svíčka, lucerna, dveře, brána, loďka, terče, praporek, papír, runy ze světla.

Tvary a textury vyrábí props_sculpt.py do build/cinematics/props/; tady dostanou pohyb. Každá věc je Thing: prázdný kořen
(root) a díly (part) na čepech. Vlastnosti (open, angle, strength, glow…) nastavuje scéna každý snímek, nebo naplánuje
přechod: věc.to("open", t, délka, hodnota). Do rukou se věci dávají přes film/touch.py: Prop(st, Book(st, "grimoire")).

    book = props.Book(st, "ada", at=(1, 2, 0.8)); prop = Prop(st, book)
    book.to("open", 4.0, 1.2, 1.0); book.to("page", 7.0, 1.0, 1.0)      # rozevře se; otočí list

Bez klíčových snímků: poloha se počítá znovu v každém snímku.
"""
from __future__ import annotations

import json
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import fx, kit, vfx
from .motion import smoother, smoothstep
from .timeline import clamp, lerp, noise
from .touch import Grip, Prop, Spot, basis, pinch, rigid

UP = Vector((0.0, 0.0, 1.0))
turned = lambda axis, degrees: Matrix.Rotation(math.radians(degrees), 4, axis)
moved = lambda v: Matrix.Translation(Vector(v))


# ============================================================================================================ základ
def material(stem, name: str, solid: float = 1.0, sheen: float = 0.0):
    """Malovaná textura × světlo scény + svítící znak z obrázku <jméno>_glow.png. Uzly: glow (Scale = síla znaku),
    warm (Scale = kolik věc svítí sama, třeba sklo lucerny), flash (Factor), fade (vstup 1). solid < 1 = průsvitné."""
    mat = kit._new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links

    def image(path, data=False):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(path), check_existing=True)
        node.image.alpha_mode = "STRAIGHT"
        node.interpolation, node.extension = "Closest", "EXTEND"
        return node
    tex = image(stem.with_suffix(".png"))
    color = kit._lit(mat, tex.outputs["Color"])
    warm, _ = kit._vec(nodes, links, "SCALE", tex.outputs["Color"], scale=0.0)
    warm.node.name = "warm"
    color, _ = kit._vec(nodes, links, "ADD", color, warm)
    mask = stem.with_name(stem.name + "_glow.png")
    if mask.exists():
        glow, _ = kit._vec(nodes, links, "SCALE", image(mask).outputs["Color"], scale=0.0)
        glow.node.name = "glow"
        color, _ = kit._vec(nodes, links, "ADD", color, glow)
    if sheen:                                                          # lesk hran krystalu a skla k okraji obrysu
        rim = nodes.new("ShaderNodeLayerWeight")
        rim.inputs["Blend"].default_value = 0.35
        edge = kit._math(nodes, links, "MULTIPLY", kit._math(nodes, links, "POWER", rim.outputs["Facing"], 2.0), sheen)
        bright, _ = kit._vec(nodes, links, "SCALE", tex.outputs["Color"], scale=edge)
        color, _ = kit._vec(nodes, links, "ADD", color, bright)
    flash = nodes.new("ShaderNodeMix")
    flash.name, flash.data_type = "flash", "RGBA"
    flash.inputs["Factor"].default_value = 0.0
    flash.inputs["B"].default_value = (1, 1, 1, 1)
    links.new(color, flash.inputs["A"])
    fade = nodes.new("ShaderNodeMath")
    fade.name, fade.operation = "fade", "MULTIPLY"
    fade.inputs[1].default_value = solid
    links.new(tex.outputs["Alpha"], fade.inputs[0])
    kit._finish(mat, flash.outputs["Result"], fade.outputs[0], blended=solid < 1.0)
    return mat


def dial(mat, node: str, value: float) -> None:
    """Nastaví sílu uzlu glow / warm / flash / fade."""
    found = mat.node_tree.nodes.get(node)
    if found is None:
        return
    if node == "flash":
        found.inputs["Factor"].default_value = value
    elif node == "fade":
        found.inputs[1].default_value = value
    else:
        found.inputs["Scale"].default_value = value


def _mesh(name: str, points, faces, uv, soft):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.asarray(points).tolist(), [], np.asarray(faces).tolist())
    mesh.polygons.foreach_set("use_smooth", np.broadcast_to(soft, (len(faces),)).astype(bool))
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    return mesh


class Thing:
    """Věc z dílny. at = kořen ve světě, yaw = otočení čela (0 = čelo k −y), scale = násobek velikosti."""

    count = 0

    def __init__(self, stage: kit.Stage, model: str, at=(0, 0, 0), yaw: float = 0.0, scale: float = 1.0, solid=None, sheen: float = 0.0) -> None:
        folder = kit.WORK / "props"
        Thing.count += 1
        self.stage, self.name, self.size = stage, model, scale
        self.meta = json.loads((folder / f"{model}.json").read_text(encoding="utf-8"))
        tag = f"FilmProp_{model}_{Thing.count}"
        self.root = bpy.data.objects.new(tag, None)
        stage.scene.collection.objects.link(self.root)
        self.root.scale = (scale,) * 3
        self.part, self.pivot, self.pose, self.extra = {}, {}, {}, []
        self.mats, self.shown, self.glow, self.level = [], True, 0.0, -1.0
        self._plan = []
        if self.meta["order"]:
            mat = material(folder / model, tag, sheen=sheen)
            self.mats.append(mat)
            with np.load(folder / f"{model}.npz") as archive:
                data = dict(archive)
            low, high = np.full(3, 9e9), np.full(3, -9e9)
            for name in self.meta["order"]:
                mesh = _mesh(f"{tag}_{name}", data[name + "_v"], data[name + "_f"], data[name + "_uv"], data[name + "_soft"])
                clear = (solid or {}).get(name)
                use = material(folder / model, f"{tag}_{name}", solid=clear) if clear else mat
                if clear:
                    self.mats.append(use)
                obj = self.part[name] = stage.add(f"{tag}_{name}", mesh, use, shadow=not clear)
                obj.parent = self.root
                self.pivot[name], self.pose[name] = Vector(self.meta["parts"][name]), Matrix.Identity(4)
                points = data[name + "_v"] + np.array(self.meta["parts"][name])
                low, high = np.minimum(low, points.min(0)), np.maximum(high, points.max(0))
            self._extent = (Vector((low + high) / 2) * scale, Vector((high - low) / 2) * scale)
        self.place(at, yaw)
        stage.tickers.append(self)

    # ---- umístění ---------------------------------------------------------------------------------
    def place(self, at=None, yaw: float | None = None) -> "Thing":
        self.at = Vector(at) if at is not None else self.at
        self.yaw = yaw if yaw is not None else getattr(self, "yaw", 0.0)
        self.root.matrix_world = moved(self.at) @ turned("Z", self.yaw) @ Matrix.Diagonal((*(self.size,) * 3, 1))
        self._pose_parts()
        return self

    def world(self, point=(0, 0, 0), part: str | None = None) -> Vector:
        """Bod věci (metry) ve světě; s part v souřadnicích dílu (počátek v čepu)."""
        return self.matrix(part) @ Vector(point)

    def matrix(self, part: str | None = None) -> Matrix:
        m = self.root.matrix_world
        return m @ moved(self.pivot[part]) @ self.pose[part] if part else m

    def base(self, part: str | None = None):
        """Funkce → matice dílu, pro touch.Spot(base=…) a actor.ride(…)."""
        return lambda: rigid(self.matrix(part))

    def extent(self):
        """(střed, polorozměry) v metrech, v soustavě předmětu."""
        return self._extent

    # ---- vzhled a čas -----------------------------------------------------------------------------
    def show(self, shown: bool) -> None:
        self.shown = shown
        for obj in [*self.part.values(), *self.extra]:
            obj.hide_render = not shown

    def to(self, name: str, t: float, length: float, value: float, ease=smoother) -> "Thing":
        """Naplánuje přechod vlastnosti: od času t během length vteřin na value. Vrací sebe (dá se řetězit)."""
        self._plan.append([name, t, max(1e-3, length), value, ease, None])
        self._plan.sort(key=lambda p: p[1])
        return self

    def _run(self, now: float) -> None:
        for step in list(self._plan):
            name, t, length, value, ease, start = step
            if now < t:
                continue
            if start is None:
                start = step[5] = getattr(self, name)
            setattr(self, name, lerp(start, value, ease(clamp((now - t) / length))))
            if now >= t + length:
                self._plan.remove(step)

    def _pose_parts(self) -> None:
        for name, obj in self.part.items():
            obj.matrix_basis = moved(self.pivot[name]) @ self.pose[name]

    def move(self, stage) -> None:
        """Vlastní pohyb věci v tomto snímku (přepisují potomci)."""

    def tick(self, stage) -> None:
        self._run(stage.time)
        self.move(stage)
        self._pose_parts()
        if self.glow != self.level:
            self.level = self.glow
            for mat in self.mats:
                dial(mat, "glow", max(0.0, self.glow) * 1.5)


# ============================================================================================================ kniha
class Book(Thing):
    """Kniha s tvrdými deskami a ohebnými listy: "grimoire" (hrdinův grimoár), "school" (dětská knížka), "ada" (Adina kniha).

    open 0..1 zavřená → rozevřená naplocho · page = kolik listů je otočených (necelá část = list ve vzduchu)
    span = kolik listů se otáčí zároveň (1 = prstem, 2.5 = vítr) · wind = listy se samy zvedají a třepou
    glow = svítící znak na deskách · runes = svítící znamení na stránkách (dvojstrana 1 je největší)
    V ruce má předmět soustavu: x od hřbetu k ořízce, y k hlavě knihy, z ven z přední desky (rozevřená: vzhůru ze stran).
    """

    NS, NY, NK, LEAVES = 22, 6, 4, 3

    def __init__(self, stage, kind: str = "grimoire", at=(0, 0, 0), yaw: float = 0.0, scale: float = 1.0) -> None:
        self.open, self.page, self.span, self.wind, self.runes, self.share = 0.0, 0.0, 1.0, 0.0, 0.0, 0.46
        super().__init__(stage, "book_" + kind, at, yaw, scale)
        q, art = self.meta["book"], self.meta["art"]
        self.b, self.h, self.T, self.c, self.lip = (q[k] for k in ("b", "h", "T", "c", "lip"))
        self.pages, self.strip = art["pages"], art["strip"]
        tag = self.root.name
        self.paper = material(kit.WORK / "props" / f"pages_{kind}", tag + "_pages")
        self.along = self.b * np.linspace(0, 1, self.NS + 1) ** 1.35
        self.across = np.linspace(-self.h / 2, self.h / 2, self.NY + 1)
        self._build(tag)
        self._drawn, self._heard = None, (0, self.open)
        self.place()

    # ---- soustava v ruce ----------------------------------------------------------------------------
    def frame(self) -> Matrix:
        """Model → soustava předmětu. Zadní deska zůstává při rozevírání vodorovně."""
        turn = turned("Y", 90 * (1 - self.open))
        return moved(-(turn @ Vector((self.T / 2, 0, 0))) * self.size) @ turn

    def place(self, at=None, yaw: float | None = None) -> "Book":
        """Volně ležící kniha: leží na zadní desce, hlava k yaw (0 = +y)."""
        if not hasattr(self, "b"):
            return super().place(at, yaw)
        self.at = Vector(at) if at is not None else self.at
        self.yaw = self.yaw if yaw is None else yaw
        self.root.matrix_world = moved(self.at + UP * self.c * self.size) @ turned("Z", self.yaw) @ self.frame() @ Matrix.Diagonal((*(self.size,) * 3, 1))
        return self

    def extent(self):
        w = smoothstep(0.0, 1.0, self.open)
        shut = Vector(((self.b + self.lip) / 2, 0, self.T / 2)), Vector(((self.b + self.lip + self.c) / 2, self.h / 2 + self.lip, self.T / 2 + self.c))
        flat = Vector((-self.T / 2, 0, self.T * 0.12)), Vector((self.b + self.lip + self.T / 2, self.h / 2 + self.lip, self.T * 0.22 + self.c))
        return shut[0].lerp(flat[0], w) * self.size, shut[1].lerp(flat[1], w) * self.size

    def _board(self, side: int) -> Matrix:
        """Deska (−1 přední/levá, 1 zadní/pravá) v soustavě předmětu, v metrech; místní +z od hřbetu k ořízce."""
        return self.frame() @ Matrix.Diagonal((*(self.size,) * 3, 1)) @ moved((side * self.T / 2, 0, 0)) @ turned("Y", side * 90 * self.open)

    def grip(self, prop, actor, which: str, name: str | None = None):
        s = 1 if which == "a" else -1
        if name == "leaf":                                             # list mezi palcem a prsty, za roh u ořízky
            point, normal, along = self.leaf_point(0.95, -0.34)
            head = Vector((0, 1, 0))
            return Grip(point - along * 0.012 - normal * 0.001, normal, -along * 0.55 + head * 0.85, anchor="tip", curl=(20, 26),
                        thumb=(point - along * 0.016 + normal * 0.001, normal), away=along * 0.7 - head * 0.5)
        if name == "sign":                                             # špičky prstů na znaku přední desky
            m = self._board(-1)
            point, out = m @ Vector((-self.c - 0.003, -0.02, self.b * 0.52)), -(m.to_3x3() @ Vector((1, 0, 0))).normalized()
            return Grip(point, -out, Vector((0.25 * s, 1, 0)), anchor="tip", curl=(14, 20), away=out)
        if self.open < 0.03 or name not in ("read", None):
            return None
        both = len(prop.crew.get(id(actor)) or ()) == 2
        if not both:                                                   # jedna ruka: hřbet leží v dlani
            return Grip(Vector((-self.T / 2, -self.h * 0.2, -self.c - 0.006)) * self.size, UP, Vector((-0.35 * s, 1, 0)), curl=(16, 20), away=-UP)
        side = 1 if prop.local(actor, which, (s, 0, 0)).x > 0 else -1
        m = self._board(side)
        spin = m.to_3x3()
        out, inside = (spin @ Vector((0, 0, 1))).normalized(), (spin @ Vector((-side, 0, 0))).normalized()
        edge = m @ Vector((side * (self.c + 0.001), -self.h * 0.27, self.b + self.lip))
        thick = (self.c + 0.002 + self.T * (self.share if side < 0 else 1 - self.share)) * self.size
        grip = pinch(edge, -out * 0.9 + Vector((0, 0.42, 0)), inside, thick, s, deep=0.03)
        return grip

    def leaf_point(self, far: float, high: float):
        """Místo na otáčeném listu v soustavě předmětu: (bod, normála líce, směr od hřbetu). far 0..1 k ořízce, high −0.5..0.5."""
        x, z, phi = self._leaf(self.page % 1.0, 0)
        i = min(self.NS, int(round((far ** (1 / 1.35)) * self.NS)))
        j = int(round((high + 0.5) * self.NY))
        m = self.frame() @ Matrix.Diagonal((*(self.size,) * 3, 1))
        point = m @ Vector((x[i, j], self.across[j], z[i, j]))
        a, r = phi[i, j], m.to_3x3()
        return point, (r @ Vector((-math.cos(a), 0, math.sin(a)))).normalized(), (r @ Vector((math.sin(a), 0, math.cos(a)))).normalized()

    # ---- listy -------------------------------------------------------------------------------------
    def _grid(self, n: int, m: int, start: int, flip: bool):
        i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij")
        a = start + i * (m + 1) + j
        quad = np.stack((a, a + 1, a + m + 2, a + m + 1), -1).reshape(-1, 4)
        return quad[:, ::-1] if flip else quad

    def _build(self, tag: str) -> None:
        """Síť: na každé straně blok (vršek, ořízka, hlava, pata), k tomu líc a rub otáčených listů."""
        S, Y, K = self.NS, self.NY, self.NK
        self.slots, faces, n = [], [], 0
        for side in (-1, 1):
            for kind, (p, q) in (("top", (S, Y)), ("fore", (K, Y)), ("head", (S, K)), ("tail", (S, K))):
                self.slots.append((kind, side, n, p, q))
                faces.append(self._grid(p, q, n, False))
                n += (p + 1) * (q + 1)
        for k in range(self.LEAVES):
            for side in (1, -1):                                       # 1 = líc (pravá strana), −1 = rub
                self.slots.append((f"leaf{k}", side, n, S, Y))
                faces.append(self._grid(S, Y, n, False))
                n += (S + 1) * (Y + 1)
        self.quads = np.concatenate(faces)
        self.points, self.texture = np.zeros((n, 3), np.float32), np.zeros((n, 2), np.float32)
        self.leaves = _mesh(tag + "_leaves", self.points, self.quads, np.zeros((len(self.quads) * 4, 2)), True)
        obj = self.stage.add(tag + "_leaves", self.leaves, self.paper)
        obj.parent = self.root
        self.extra.append(obj)

    def _curve(self, side: int, deep):
        """List v hloubce deep nad deskou: u hřbetu se ohne obloukem o poloměru deep, dál leží na desce (tloušťka bloku drží)."""
        alpha = math.radians(90 * self.open)
        deep = np.atleast_1d(np.asarray(deep, float))[:, None]
        bend = np.maximum(deep * alpha, 1e-5)
        phi = alpha * np.minimum(1.0, self.along[None] / bend)
        return side * (self.T / 2 - deep), side * phi

    def _walk(self, x0, phi):
        """Směr listu podél → body (x, z)."""
        mid = (phi[..., 1:, :] + phi[..., :-1, :]) / 2 if phi.ndim == 3 else (phi[:, 1:] + phi[:, :-1]) / 2
        ds = np.diff(self.along)
        if phi.ndim == 2:                                              # K × S
            zero = np.zeros((len(phi), 1))
            return x0 + np.concatenate((zero, np.cumsum(np.sin(mid) * ds, 1)), 1), np.concatenate((zero, np.cumsum(np.cos(mid) * ds, 1)), 1)
        raise ValueError

    def _leaf(self, amount: float, k: int):
        """Otáčený list: 0 leží vpravo, 1 vlevo. Okraj jde napřed (za prstem), u hřbetu se list ohýbá později. S × Y."""
        right, left = self._curve(1, self.T * (1 - self.share)), self._curve(-1, self.T * self.share)
        s, y = self.along[:, None] / self.b, self.across[None] / self.h
        lead = 0.62 * (1 - s) + 0.16 * (y + 0.5) * (1 - 0.6 * s)       # u hřbetu a u hlavy se opožďuje
        a = np.clip(amount * 1.78 - lead, 0.0, 1.0)
        a = a * a * (3 - 2 * a)
        phi = right[1].T * (1 - a) + left[1].T * a
        t, wind = self.stage.time, self.wind
        loose = np.sin(np.pi * np.clip(amount, 0, 1)) + 0.25 * wind * (amount > 0)
        phi = phi + loose * wind * s ** 1.5 * (0.35 * np.sin(t * 17 - 5 * s + 2.2 * y + k * 2) + 0.2 * np.sin(t * 27 + 6 * y - 7 * s + k))
        phi = np.clip(phi, -math.radians(90 * self.open), math.radians(90 * self.open)) if amount < 0.02 or amount > 0.98 else phi
        mid, ds = (phi[1:] + phi[:-1]) / 2, np.diff(self.along)[:, None]
        zero = np.zeros((1, phi.shape[1]))
        x = right[0][0, 0] * (1 - amount) + left[0][0, 0] * amount + np.concatenate((zero, np.cumsum(np.sin(mid) * ds, 0)))
        return x, np.concatenate((zero, np.cumsum(np.cos(mid) * ds, 0))), phi

    def _amounts(self):
        """Které listy jsou ve vzduchu: (kolik jich už leží vlevo, [otočení 0..1 dalších])."""
        page = max(0.0, self.page)
        if self.span <= 1.0:
            done = int(page + 1e-6)
            return done, [clamp(page - done)] + [0.0] * (self.LEAVES - 1)
        done = max(0, int(page - self.span + 1e-6))
        air = [clamp((page - done - i) / self.span) for i in range(self.LEAVES)]
        return done, air

    def _page_uv(self, page: int, s, y):
        k = page % self.pages
        u = s / self.b if k % 2 else 1 - s / self.b
        return np.stack(np.broadcast_arrays((k + 0.004 + 0.992 * u) / self.pages, self.strip + (1 - self.strip) * (y / self.h + 0.5)), -1)

    def _draw(self) -> None:
        done, air = self._amounts()
        if self.wind > 0.02 and self.span <= 1.0 and air[0] < 0.02:    # vítr nadzvedává okraj listu
            gust = 0.5 + 0.5 * noise(self.stage.time * 1.7, 3)
            air = [min(0.34, self.wind * 0.30 * gust * (0.8 + 0.2 * math.sin(self.stage.time * 9))), *air[1:]]
        flying = sum(a > 0.004 for a in air)
        landed = sum(a > 0.996 for a in air)
        key = (round(self.open, 5), done, tuple(round(a, 5) for a in air), self.wind > 0.02 and self.stage.time)
        if key == self._drawn:
            return
        self._drawn = key
        S, Y, K = self.NS, self.NY, self.NK
        blocks = {}
        for side in (-1, 1):
            thick = self.T * (self.share if side < 0 else 1 - self.share)
            deep = np.linspace(0.0004, thick, K + 1)
            x0, phi = self._curve(side, deep)
            blocks[side] = (*self._walk(x0, phi), deep)
        for kind, side, n, p, q in self.slots:
            at = slice(n, n + (p + 1) * (q + 1))
            if kind.startswith("leaf"):
                k = int(kind[4:])
                on = self.open > 0.02 and 0.004 < air[k] < 0.996
                if not on:
                    self.points[at] = (0, 0, 0.01)
                    continue
                x, z, phi = self._leaf(air[k], k)
                gap = side * 0.0005
                grid = np.stack((x - np.cos(phi) * gap, np.broadcast_to(self.across[None], x.shape), z + np.sin(phi) * gap + 0.0006), -1)
                page = 2 * (done + k) + (1 if side > 0 else 2)
                uv = self._page_uv(page, self.along[:, None], self.across[None])
            else:
                x, z, deep = blocks[side]
                if kind == "top":
                    grid = np.stack((np.broadcast_to(x[-1][:, None], (S + 1, Y + 1)), np.broadcast_to(self.across[None], (S + 1, Y + 1)),
                                     np.broadcast_to(z[-1][:, None], (S + 1, Y + 1))), -1)
                    page = 2 * (done + landed) if side < 0 else 2 * (done + flying) + 1
                    uv = self._page_uv(page, self.along[:, None], self.across[None])
                elif kind == "fore":
                    grid = np.stack((np.broadcast_to(x[:, -1:], (K + 1, Y + 1)), np.broadcast_to(self.across[None], (K + 1, Y + 1)), np.broadcast_to(z[:, -1:], (K + 1, Y + 1))), -1)
                    uv = np.stack(np.broadcast_arrays((self.across[None] / self.h + 0.5) * 0.6, np.linspace(0.02, 0.98, K + 1)[:, None] * self.strip), -1)
                else:
                    end = self.h / 2 if kind == "head" else -self.h / 2
                    grid = np.stack((x.T, np.full(x.T.shape, end), z.T), -1)
                    uv = np.stack(np.broadcast_arrays(self.along[:, None] / self.b * 0.4, np.linspace(0.02, 0.98, K + 1)[None] * self.strip), -1)
            self.points[at] = grid.reshape(-1, 3)
            self.texture[at] = uv.reshape(-1, 2)
        self.leaves.vertices.foreach_set("co", self.points.ravel())
        self.leaves.uv_layers[0].data.foreach_set("uv", self.texture[self.quads].ravel())
        self.leaves.update()

    def move(self, stage) -> None:
        a = 90 * clamp(self.open)
        self.pose["left"], self.pose["right"] = turned("Y", -a), turned("Y", a)
        if "clasp" in self.part:                                       # spona se odklopí dřív, než se deska hne
            free = 172 * smoothstep(0.0, 0.12, self.open)
            board = moved(self.pivot["right"]) @ self.pose["right"] @ moved(-self.pivot["right"])
            self.pose["clasp"] = moved(-self.pivot["clasp"]) @ board @ moved(self.pivot["clasp"]) @ turned("Y", free)
        self._draw()
        if stage.time > 0:                                             # šustění listu, otevření a zaklapnutí
            heard = int(self.page + 0.62)
            what = "page" if heard != self._heard[0] else "rustle" if self.open > 0.12 >= self._heard[1] else "book_close" if self.open < 0.06 <= self._heard[1] else None
            if what:
                stage.emit("paper", pos=tuple(self.world((0, 0, self.b / 2))), strength=0.8, action=what)
        self._heard = (int(self.page + 0.62), self.open)
        dial(self.paper, "glow", max(0.0, self.runes) * 1.6)


# ============================================================================================================ oheň v lucerně
class Flame:
    """Plamen svíčky na knotu: strength 0..1, wind = vektor. light(t) zažehne, snuff(t) sfoukne (knot dožhne a pustí kouř)."""

    def __init__(self, stage, at=(0, 0, 0), size: float = 1.0, power: float = 1.0, reach: float = 1.0, seed: int = 0) -> None:
        self.fire = vfx.Fire(stage, at, size, "candle", pit=False, seed=seed, power=power)
        self.fire.flame.near = self.fire.core.near = self.fire.licks.near = 0.05
        self.fire.glow.soft.near = 0.05
        self.fire.lamp.data.shadow_soft_size = 0.03
        self.fire.lamp.data.use_shadow = True
        self.stage, self.at, self.wind, self.strength, self.reach, self.shown = stage, Vector(at), Vector((0, 0, 0)), 0.0, reach, True
        self.ember, self._hot = 0.0, False
        self.smoke = fx.Soft(stage, 70, "puff", "lit", size=[(0, .5), (.3, 1.0), (1, 2.6)], alpha=[(0, 0), (.08, .5), (.5, .26), (1, 0)],
                             colors=[(0, "mist"), (1, "ash")], buoyancy=.16, drag=.9, turbulence=.22, near=.08, seed=seed + 40, name="candle_smoke")
        self._acc = 0.0

    def update(self, at, dt: float) -> None:
        """Volá věc, na které plamen hoří, jakmile zná polohu knotu."""
        self.at = Vector(at)
        s = clamp(self.strength)
        if s > 0.4:
            self._hot, self.ember = True, 0.0
        elif s < 0.1 and self._hot:
            self._hot, self.ember = False, 1.0
        if self.ember > 0:
            self.ember = max(0.0, self.ember - dt / 2.6)
            n, self._acc = vfx._rate(self._acc, 16 * self.ember, dt)
            if n:
                self.smoke.emit(n, tuple(self.at), velocity=(self.wind.x * .4, self.wind.y * .4, .16), speed=.012, size=.011, life=2.2, jitter=.001)
        self.fire.at, self.fire.strength, self.fire.visible = self.at - UP * 0.017 * self.fire.size, s, self.shown and s > 0.02
        self.fire.wind = np.array(tuple(self.wind), np.float32)
        self.fire.lamp.location = self.at + UP * 0.05


class Candle(Thing):
    """Svíčka na talířku. strength 0..1; light(t) a snuff(t) naplánují zažehnutí a sfouknutí i se zvukem."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0, lit: bool = False, power: float = 1.0, model: str = "candle", scale: float = 1.0, **kw) -> None:
        self.strength = 1.0 if lit else 0.0
        super().__init__(stage, model, at, yaw, scale, **kw)
        self.flame = Flame(stage, self.tip(), 0.8 * scale, power, seed=Thing.count)
        self.flame.strength = self.strength
        self._marks = []

    def tip(self) -> Vector:
        """Špička knotu ve světě: sem míří prst, jiskra i dech."""
        return self.world(self.meta["flame"])

    def light(self, t: float, length: float = 0.55) -> "Candle":
        self._marks.append((t, "ignite"))
        return self.to("strength", t, length, 1.0, lambda x: x * x * (3 - 2 * x) + 0.35 * math.sin(math.pi * x) * (1 - x))

    def snuff(self, t: float, length: float = 0.28) -> "Candle":
        self._marks.append((t + length * 0.6, "extinguish"))
        return self.to("strength", t, length, 0.0, lambda x: 1 - (1 - x) ** 2 * (0.75 + 0.25 * math.cos(x * 21)))

    def move(self, stage) -> None:
        for mark in [m for m in self._marks if stage.time >= m[0]]:
            self._marks.remove(mark)
            stage.emit("fire", pos=tuple(self.tip()), strength=0.3, action=mark[1])
        self.flame.strength, self.flame.shown = self.strength, self.shown
        self.glow = max(self.strength, self.flame.ember * 0.9)
        self.flame.update(self.tip(), stage.dt)


class Lantern(Candle):
    """Lucerna visící za kroužek (počátek = kroužek). hook = bod nebo funkce → bod, na kterém visí; houpe se sama.
    push(rychlost) do ní strčí, wind = stálý vítr. strength = plamen, sklo svítí s ním."""

    def __init__(self, stage, hook=(0, 0, 2), yaw: float = 0.0, lit: bool = True, power: float = 2.2, scale: float = 1.0) -> None:
        self.hook, self.sway, self.wind = hook, [[0.0, 0.0], [0.0, 0.0]], Vector((0, 0, 0))
        self._was, self._speed = None, Vector((0, 0, 0))
        super().__init__(stage, hook() if callable(hook) else hook, yaw, lit, power, "lantern", scale, solid={"glass": 0.42})

    def push(self, velocity) -> None:
        for k in (0, 1):
            self.sway[k][1] += velocity[k] * 4.0

    def move(self, stage) -> None:
        at, dt = Vector(self.hook() if callable(self.hook) else self.hook), stage.dt
        if self._was is None or stage.is_cut and (at - self._was).length > 0.4:
            self._was, self._speed = at.copy(), Vector((0, 0, 0))
        speed = (at - self._was) / dt
        pull = (speed - self._speed) / dt
        self._was, self._speed = at.copy(), speed
        steps = 3
        for _ in range(steps):                                         # kyvadlo dlouhé 0,2 m, tlumené závěsem
            for k in (0, 1):
                angle, rate = self.sway[k]
                gust = self.wind[k] * (1.0 + 0.6 * noise(stage.time * 1.3 + k * 9, 5))
                force = -9.8 / 0.2 * math.sin(angle) - clamp(pull[k], -25, 25) / 0.2 + gust * 5.0 - rate * 1.5
                self.sway[k][1] = rate + force * dt / steps
                self.sway[k][0] = clamp(angle + self.sway[k][1] * dt / steps, -1.1, 1.1)
        self.at = at
        x, y = self.sway[0][0], self.sway[1][0]
        hang = Vector((math.sin(x), math.sin(y), -math.cos(x) * math.cos(y))).normalized()
        self.root.matrix_world = moved(at) @ Vector((0, 0, -1)).rotation_difference(hang).to_matrix().to_4x4() @ turned("Z", self.yaw) \
            @ Matrix.Diagonal((*(self.size,) * 3, 1))
        super().move(stage)
        flick = vfx._flicker(stage.time, 5) * clamp(self.strength)
        for mat in self.mats[1:]:
            dial(mat, "warm", 0.9 * flick * (1.0 - 0.45 * stage.day_level()))
            dial(mat, "fade", lerp(0.30, 0.55, clamp(self.strength)))


# ============================================================================================================ látka a papír
class Cloth:
    """Lehká látka nebo papír z mřížky nx × ny na pružinách. pin = pole bool, které body drží; move(kotvy, vítr, dt)."""

    def __init__(self, stage, model: str, nx: int, ny: int, stiff: float = 1.0, weight: float = 1.0, drag: float = 2.0) -> None:
        folder = kit.WORK / "props"
        Thing.count += 1
        self.stage, self.meta = stage, json.loads((folder / f"{model}.json").read_text(encoding="utf-8"))
        self.name = model
        w, h = self.meta["size"]
        self.nx, self.ny, self.w, self.h, self.weight, self.drag = nx, ny, w, h, weight, drag
        tag = f"FilmProp_{model}_{Thing.count}"
        u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1), indexing="ij")
        self.rest = np.stack((u * w, (v - 0.5) * h, 0 * u), -1).astype(np.float64)
        self.pos, self.vel = self.rest.copy(), np.zeros_like(self.rest)
        i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
        a = i * (ny + 1) + j
        self.quads = np.stack((a, a + ny + 1, a + ny + 2, a + 1), -1).reshape(-1, 4)
        self.uv = np.stack((u, v), -1).reshape(-1, 2)
        self.mesh = _mesh(tag, self.rest.reshape(-1, 3), self.quads, self.uv[self.quads], True)
        self.mat = material(folder / model, tag)
        self.obj = stage.add(tag, self.mesh, self.mat)
        self.links = []
        ids = np.arange((nx + 1) * (ny + 1)).reshape(nx + 1, ny + 1)
        for one, two, k in ((ids[:-1], ids[1:], 1.0), (ids[:, :-1], ids[:, 1:], 1.0), (ids[:-1, :-1], ids[1:, 1:], .6), (ids[1:, :-1], ids[:-1, 1:], .6),
                            (ids[:-2], ids[2:], .25 * stiff), (ids[:, :-2], ids[:, 2:], .25 * stiff)):
            one, two = one.ravel(), two.ravel()
            flat = self.rest.reshape(-1, 3)
            self.links.append((one, two, np.linalg.norm(flat[one] - flat[two], axis=1), min(1.0, k)))

    def step(self, pinned, at, wind, dt: float, floor: float | None = None) -> None:
        """Jeden snímek: pinned = maska držených bodů, at = jejich polohy (celé pole N×3), wind = vektor rychlosti."""
        p, v = self.pos.reshape(-1, 3), self.vel.reshape(-1, 3)
        free = ~pinned
        t = self.stage.time
        steps = 4
        h = dt / steps
        for n in range(steps):
            grid = p.reshape(self.nx + 1, self.ny + 1, 3)
            du, dv = np.gradient(grid, axis=0), np.gradient(grid, axis=1)
            normal = np.cross(du, dv).reshape(-1, 3)
            normal /= np.linalg.norm(normal, axis=1, keepdims=True) + 1e-9
            swirl = np.stack((np.sin(p[:, 1] * 9 + t * 5.1), np.sin(p[:, 0] * 8 - t * 6.3 + p[:, 2] * 5), np.sin(p[:, 0] * 6 + t * 4.4)), 1)
            air = np.asarray(tuple(wind), float) * (1 + .3 * math.sin(t * 2.3)) + swirl * (.25 + .28 * np.linalg.norm(tuple(wind)))
            rel = air - v
            push = normal * (rel * normal).sum(1, keepdims=True) * self.drag * 3 + rel * .25 * self.drag
            v += (push + np.array((0, 0, -9.8 * self.weight))) * h
            old = p.copy()
            p += v * h
            for _ in range(5):
                p[pinned] = at[pinned]
                for one, two, rest, k in self.links:
                    d = p[two] - p[one]
                    length = np.linalg.norm(d, axis=1)
                    share = np.where(free[one] & free[two], .5, 1.0)
                    fix = d * ((length - rest) / (length + 1e-9) * k * share)[:, None] * .5
                    np.add.at(p, one, np.where(free[one, None], fix, 0) * .5)
                    np.add.at(p, two, np.where(free[two, None], -fix, 0) * .5)
            if floor is not None:
                p[:, 2] = np.maximum(p[:, 2], floor)
            v[:] = (p - old) / h * (1 - .4 * h)
        self.write()

    def write(self) -> None:
        self.mesh.vertices.foreach_set("co", self.pos.astype(np.float32).ravel())
        self.mesh.update()


class Flag(Cloth):
    """Praporek na žerdi. at = pata žerdi, wind = vektor (m/s)."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0, wind=(1.6, 0.5, 0.0), scale: float = 1.0) -> None:
        self.pole = Thing(stage, "flag_pole", at, yaw, scale)
        super().__init__(stage, "flag", 14, 8, .5, .35, 1.6)
        self.wind = Vector(wind)
        way = Vector((wind[0], wind[1], 0)).normalized() if Vector(wind).length > .1 else Vector((1, 0, 0))
        top = Vector(at) + UP * 1.66 * scale
        self.pos[:] = np.asarray(tuple(top)) + self.rest[..., :1] * np.asarray(tuple(way)) + self.rest[..., 1:2] * np.array((0, 0, 1.0))
        self.anchor = self.pos.reshape(-1, 3).copy()
        self.pinned = np.zeros(len(self.anchor), bool)
        self.pinned[:self.ny + 1:2] = True
        self._warm = False
        stage.tickers.append(self)

    def tick(self, stage) -> None:
        for _ in range(1 if self._warm else 40):
            self.step(self.pinned, self.anchor, self.wind, 1 / stage.fps)
        self._warm = True


class Sheet(Cloth):
    """List papíru s runami. hold(matice) = drží ho ruka za spodní okraj, lay(matice) = leží na stole, fall(vítr) = letí.
    runes = svítící kresba, pose/box/grip = dá se dát do ruky přes Prop(st, sheet)."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0) -> None:
        super().__init__(stage, "sheet", 8, 10, 1.6, .5, 2.6)
        self.root = bpy.data.objects.new(self.obj.name + "_root", None)
        stage.scene.collection.objects.link(self.root)
        self.root.matrix_world = moved(at) @ turned("Z", yaw)
        self.wind, self.runes, self.loose, self.shown, self.scale = Vector((0, 0, 0)), 0.0, 0.0, True, 1.0
        self.uv[:, 0] = self.uv[:, 0] * .5                             # líc je levá polovina obrázku
        self.mesh.uv_layers[0].data.foreach_set("uv", self.uv[self.quads].astype(np.float32).ravel())
        self.rest[..., 0] -= self.w / 2
        self.pinned = np.zeros((self.nx + 1, self.ny + 1), bool)
        self.pinned[2:-2, :2] = True
        self.pinned = self.pinned.ravel()
        self.flat = True
        self._first = True
        stage.tickers.append(self)

    def extent(self):
        return Vector((0, 0, 0)), Vector((self.w / 2, self.h / 2, 0.002))

    def show(self, shown: bool) -> None:
        self.shown = shown
        self.obj.hide_render = not shown

    def where(self, u: float, v: float) -> Vector:
        """Místo na papíře (0..1 zleva, 0..1 zdola) ve světě, i když se prohýbá."""
        i, j = round(u * self.nx), round(v * self.ny)
        return Vector(self.pos[i, j])

    def tick(self, stage) -> None:
        m = np.array(self.root.matrix_world)
        goal = self.rest.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        if self.flat or self._first:                                   # leží na desce, jen rohy se maličko zvedají
            curl = (np.abs(self.rest[..., 0] / self.w * 2) ** 4 * np.abs(self.rest[..., 1] / self.h * 2) ** 4).reshape(-1, 1)
            self.pos[:] = (goal + curl * .012 * m[:3, 2]).reshape(self.pos.shape)
            self.vel[:] = 0
            self._first = False
            self.write()
        else:
            self.step(self.pinned & (self.loose < .5), goal, self.wind, stage.dt)
        dial(self.mat, "glow", max(0.0, self.runes) * 1.7)


# ============================================================================================================ dveře a brána
class Door(Thing):
    """Dveře věže s ostěním. at = pata pantu, yaw = kam míří čelo (0 = −y); angle 0..110° se otevírá k divákovi před čelem.
    Vrznutí a ránu ohlásí podle skutečného pohybu. push_spot(), ring_spot() = kam sáhnout; s křídlem se ruka hýbe."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0, frame: bool = True, angle: float = 0.0, way: int = 1) -> None:
        self.angle, self.way, self._was, self._said = angle, way, angle, -9.0
        self.stones = Thing(stage, "door_frame", at, yaw) if frame else None
        super().__init__(stage, "door", at, yaw)
        self._ring = [0.0, 0.0]

    def push_spot(self, high: float = 1.12, far: float = 0.86, front: bool = True, tip=(0, 0, 1)) -> Spot:
        y = -1 if front else 1
        return Spot((self.pivot["leaf"].x + far, y * 0.036, high), (0, y, 0), tip, base=self.base("leaf"))

    def ring_spot(self) -> Spot:
        """Klepadlo: pěst kolem kruhu, za který se dveře otevírají k sobě."""
        c = self.pivot["ring"] - self.pivot["leaf"]
        return Spot((c.x, c.y - 0.034, c.z - 0.135), (0, -1, 0.25), (-0.35, 0, 1), base=self.base("leaf"), curl=(58, 74))

    def edge_spot(self, high: float = 1.1, front: bool = True) -> Spot:
        """Hrana křídla u kliky: dlaň na hraně, prsty za ni."""
        y = -1 if front else 1
        return Spot((1.10, 0.0, high), (1, 0, 0), (0, -y, 0.25), base=self.base("leaf"), curl=(24, 30))

    def move(self, stage) -> None:
        self.pose["leaf"] = turned("Z", -self.angle * self.way)
        speed = (self.angle - self._was) / stage.dt
        mid = self.world((0.55, 0, 1.0), "leaf")
        if stage.time > 0:
            if abs(speed) > 4 and stage.time - self._said > 2.2:
                self._said = stage.time
                stage.emit("door", pos=tuple(mid), strength=clamp(0.3 + abs(speed) / 120), action="open" if speed > 0 else "close")
            if self.angle < 0.4 <= self._was:                          # křídlo dosedne do ostění
                stage.emit("door", pos=tuple(mid), strength=clamp(0.35 + abs(speed) / 160), action="slam" if speed < -70 else "close")
                self._said = stage.time
                self._ring[1] += 5.0
        ring = self._ring                                              # klepadlo se pohupuje
        ring[1] += (-60 * ring[0] - 3.0 * ring[1] - (speed - getattr(self, "_v", speed)) * 0.05) * stage.dt
        ring[0] = clamp(ring[0] + ring[1] * stage.dt, 0.0, 0.7)
        if ring[0] <= 0 and ring[1] < 0:
            ring[1] *= -0.35
        self._v, self._was = speed, self.angle
        leaf = moved(self.pivot["leaf"]) @ self.pose["leaf"] @ moved(-self.pivot["leaf"])
        self.pose["ring"] = moved(-self.pivot["ring"]) @ leaf @ moved(self.pivot["ring"]) @ turned("X", -math.degrees(ring[0]))


class Gate(Thing):
    """Městská brána: left a right = úhel křídel (°, ven od čela), bar 0..1 = zdvih závory. Zvuk hlásí sama."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0) -> None:
        self.left = self.right = self.bar = 0.0
        self._was, self._said = 0.0, -9.0
        super().__init__(stage, "gate", at, yaw)

    def move(self, stage) -> None:
        self.pose["left"], self.pose["right"] = turned("Z", -self.left), turned("Z", self.right)
        lift = self.bar
        self.pose["bar"] = moved((0, -0.10 * smoothstep(.4, 1, lift), 0.24 * smoothstep(0, .6, lift))) @ turned("Y", 3 * math.sin(lift * 9) * (1 - lift))
        wide = max(self.left, self.right)
        speed = (wide - self._was) / stage.dt
        if stage.time > 0 and abs(speed) > 2 and stage.time - self._said > 3.0:
            self._said = stage.time
            stage.emit("door", pos=tuple(self.world((0, 0, 1.4))), strength=clamp(.45 + abs(speed) / 90), action="open" if speed > 0 else "close", size="gate")
        if stage.time > 0 and wide < .4 <= self._was:
            stage.emit("door", pos=tuple(self.world((0, 0, 1.4))), strength=.8, action="slam", size="gate")
        self._was = wide


class Shutter(Thing):
    """Okenice stánku na závěsu nahoře: angle 0 zavřená … 100° zvednutá."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0, angle: float = 0.0) -> None:
        self.angle = angle
        super().__init__(stage, "shutter", at, yaw)

    def move(self, stage) -> None:
        self.pose["leaf"] = turned("X", -self.angle)


# ============================================================================================================ cvičiště
class Wheel(Thing):
    """Kotouč na čepu ("wheel" nebo "wheel16" s dílky): turn = úhel (°), spin = rychlost (°/s), která se drží sama."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0, model: str = "wheel") -> None:
        self.turn = self.spin = 0.0
        super().__init__(stage, model, at, yaw)

    def move(self, stage) -> None:
        self.turn += self.spin * stage.dt
        self.pose["disc"] = turned("Y", self.turn)


class Target(Thing):
    """Terč ("target") nebo figurína ("dummy"). hit(směr, síla) = rána: kývne se a dozní na pružině."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0, model: str = "target") -> None:
        self.swing = [[0.0, 0.0], [0.0, 0.0]]
        super().__init__(stage, model, at, yaw)
        self.top = "disc" if "disc" in self.part else "body"

    def hit(self, way, strength: float = 1.0) -> None:
        local = (self.root.matrix_world.to_3x3().transposed() @ Vector(way)).normalized()
        self.swing[0][1] += local.y * -190 * strength
        self.swing[1][1] += local.x * 120 * strength

    def move(self, stage) -> None:
        for s in self.swing:
            for _ in range(2):
                s[1] += (-150 * s[0] - 5.5 * s[1]) * stage.dt / 2
                s[0] = clamp(s[0] + s[1] * stage.dt / 2, -24, 24)
        self.pose[self.top] = turned("X", self.swing[0][0]) @ turned("Y", self.swing[1][0])


# ============================================================================================================ loďka
class Boat(Thing):
    """Pramice převozníka na hladině (at.z = výška hladiny; příď +x při yaw 0). Sama se houpe; nudge(směr, síla) = někdo
    nastoupí nebo se odrazí bidlem. Postavy: actor.at(boat.deck(-1, 0)) a actor.ride(boat). roll/pitch přidá scéna."""

    def __init__(self, stage, at=(0, 0, 0), yaw: float = 0.0, waves: float = 1.0) -> None:
        self.waves, self.roll, self.pitch = waves, 0.0, 0.0
        self.tip, self.seed = [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]], Thing.count
        super().__init__(stage, "boat", at, yaw)
        self._float(stage.time)

    def deck(self, x: float = 0.0, y: float = 0.0) -> Vector:
        """Místo na podlaze (metry od středu, x k přídi, y k levoboku) ve světě."""
        return self.world((x, y, self.meta["floor"]))

    def nudge(self, roll: float = 0.0, pitch: float = 0.0, down: float = 0.0) -> None:
        """Strčí do lodi: rychlosti náklonu na bok a na příď (°/s) a poklesu (m/s)."""
        for k, v in enumerate((roll, pitch, -down)):
            self.tip[k][1] += v

    def place(self, at=None, yaw: float | None = None) -> "Boat":
        super().place(at, yaw)
        self._float(self.stage.time)
        return self

    def _float(self, t: float) -> None:
        w = self.waves
        roll = self.roll + self.tip[0][0] + w * (1.5 * math.sin(t * 1.35 + self.seed) + .7 * math.sin(t * 2.2 + 1))
        pitch = self.pitch + self.tip[1][0] + w * (.7 * math.sin(t * 1.05 + 2) + .35 * math.sin(t * 1.9))
        heave = self.tip[2][0] + w * .014 * math.sin(t * 1.2 + self.seed * .7)
        self.root.matrix_world = moved(self.at + UP * heave) @ turned("Z", self.yaw + w * .5 * math.sin(t * .5)) @ turned("Y", pitch) @ turned("X", roll)

    def update(self, t: float | None = None) -> None:
        """Přepočte polohu hned (když ji scéna potřebuje dřív, než přijde na řadu)."""
        self._float(self.stage.now if t is None else t)

    def move(self, stage) -> None:
        for k, (hard, damp) in enumerate(((9.0, 1.3), (12.0, 1.8), (16.0, 2.6))):
            s = self.tip[k]
            s[1] += (-hard * s[0] - damp * s[1]) * stage.dt
            s[0] += s[1] * stage.dt
        self._float(stage.time)


# ============================================================================================================ živé světlo
def _smooth_path(points, n: int):
    """Hladká křivka (Catmull–Rom) přes body, n vzorků."""
    p = np.asarray([tuple(v) for v in points], float)
    if len(p) == 2:
        return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    p = np.concatenate((2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]))
    u = np.linspace(0, len(p) - 3 - 1e-6, n)
    i = u.astype(int)
    t = (u - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


class RuneStroke:
    """Runa kreslená tahem do vzduchu, na papír nebo na látku.

    frame = matice nebo funkce → matice: x doprava, y nahoru, z k divákovi; size = výška znaku v metrech.
    amount 0..1 = kolik tahu je nakreslené, tip() = kde je právě pero (sem veď prst: actor.do(t, "reach", rune.spot())).
    soaked 0..1 = znak se vsakuje do podkladu: jádro zhasne, zůstane tmavnoucí stopa, záře se rozpije do stran.
    flare = rozzáření navíc, fade = celková síla. lamp = opravdové světlo na tvář a ruce."""

    def __init__(self, stage, frame, index=None, size: float = 0.3, color="ice", width: float = 0.011, lines=None, light: float = 1.0, seed: int = 0) -> None:
        self.stage, self._frame, self.size, self.color, self.width = stage, frame, size, color, width
        source = lines if lines is not None else [[(x, y) for x, y in stroke] for stroke in fx.rune_strokes(index or 0)]
        self.lines = []
        for line in source:
            line = np.asarray(line, float)
            flat = np.column_stack(((line[:, 0] - .5) * .62, line[:, 1] - .5, 0 * line[:, 0]))
            n = max(6, int(np.linalg.norm(np.diff(flat, axis=0), axis=1).sum() * 26))
            self.lines.append(_smooth_path(flat, n))
        self.lengths = [float(np.linalg.norm(np.diff(l, axis=0), axis=1).sum()) for l in self.lines]
        self.lift = 0.18                                               # délka přeskoku pera mezi tahy
        self.total = sum(self.lengths) + self.lift * (len(self.lines) - 1)
        self.amount, self.soaked, self.flare, self.fade, self.light = 0.0, 0.0, 0.0, 1.0, light
        self.under = fx.Trails(stage, 500, "add", .05, "rune_glow")
        self.core = fx.Trails(stage, 500, "add", .05, "rune_core")
        self.sparks = fx.Soft(stage, 160, "glow", "add", size=[(0, 1), (1, .3)], alpha=[(0, 1), (.5, .7), (1, 0)], colors=[(0, "white"), (.3, color), (1, color)],
                              gravity=-.12, drag=1.6, turbulence=.5, near=.06, seed=seed + 71, name="rune_sparks")
        self.pen = fx.Glow(stage, (0, 0, 0), color, .05, 0.0)
        self.pen.soft.near = .06
        for part in (self.under, self.core, self.pen):
            stage.tickers.remove(part)
        self.lamp = vfx._lamp(stage, (0, 0, 0), color, .06)
        self._acc, self._last = 0.0, 0.0
        stage.tickers.append(self)

    @property
    def frame(self) -> Matrix:
        return self._frame() if callable(self._frame) else self._frame

    @frame.setter
    def frame(self, value) -> None:
        self._frame = value

    def _pen(self):
        """(číslo tahu, podíl tahu, píše?)"""
        way = clamp(self.amount) * self.total
        for k, length in enumerate(self.lengths):
            if way <= length or k == len(self.lengths) - 1:
                return k, clamp(way / length), True
            way -= length
            if way < self.lift:
                return k, 1.0 + way / self.lift, False
            way -= self.lift
        return len(self.lengths) - 1, 1.0, True

    def tip(self) -> Vector:
        k, part, writes = self._pen()
        line = self.lines[k]
        if writes:
            at = line[0] * 0
            u = part * (len(line) - 1)
            i = min(int(u), len(line) - 2)
            at = line[i] + (line[i + 1] - line[i]) * (u - i)
        else:
            w = smoother(part - 1.0)
            at = line[-1] * (1 - w) + self.lines[k + 1][0] * w + np.array((0, 0, .05 * math.sin(math.pi * w)))
        return self.frame @ Vector(at * self.size)

    def spot(self, fingers=(-.25, .8, -.5), behind: bool = False) -> Spot:
        """Špičky prstů na peru: actor.do(t, "reach", rune.spot(), hand="b"). behind = kreslí do vzduchu mezi sebe a kameru
        (ruka je za znakem a nezakrývá ho)."""
        side = -1 if behind else 1
        return Spot((0, 0, 0.004 * side), (0, 0, side), fingers, tip=True, curl=(12, 16),
                    base=lambda: moved(self.tip()) @ rigid(self.frame).to_3x3().to_4x4())

    def tick(self, stage) -> None:
        r = np.array(kit.col(self.color)[:3])
        m = np.array(self.frame)
        k, part, writes = self._pen()
        drawing = 0.0 < self.amount < 1.0
        soak, shine = clamp(self.soaked), 1.0 + 1.6 * self.flare
        self.under.clear()
        self.core.clear()
        for i, line in enumerate(self.lines):
            show = 1.0 if i < k else (min(1.0, part) if i == k and self.amount > 0 else 0.0)
            if show <= 0:
                continue
            u = show * (len(line) - 1)
            n = int(u)
            pts = line[:n + 1]
            if n < len(line) - 1:
                pts = np.concatenate((pts, [line[n] + (line[n + 1] - line[n]) * (u - n)]))
            if len(pts) < 2:
                continue
            world = (pts * self.size) @ m[:3, :3].T + m[:3, 3]
            along = np.linspace(0, 1, len(pts))
            wave = 1 + .18 * np.sin(along * 14 - stage.time * 5 + i)
            thick = self.width * (.75 + .35 * np.sin(np.pi * np.clip(along, .04, .96))) * wave
            hot = np.exp(-(1 - along) * 6) * (i == k and drawing)
            power = self.fade * shine
            glow = np.column_stack((np.tile(r, (len(pts), 1)), power * (.34 + .4 * hot) * (1 - soak * .9)))
            self.under.line(world, thick * (5.0 + 5.0 * soak), glow)
            white = np.tile(r * .35 + .65, (len(pts), 1)) * (1 - .7 * soak)
            self.core.line(world, thick * (1 + .5 * hot), np.column_stack((white, power * (.95 + .5 * hot) * (1 - soak) ** 1.4)))
        tip = self.tip()
        self.pen.at, self.pen.power = tip, self.fade * (.9 if drawing and writes else .35 if drawing else 0.0)
        self.pen.size, self.pen.color = .035 + self.width * 2.4, self.color
        if drawing and writes and self.amount > self._last:
            n, self._acc = vfx._rate(self._acc, 34, stage.dt)
            if n:
                self.sparks.emit(n, tuple(tip), speed=.16, size=.0055, life=.8, jitter=.003)
        self._last = self.amount
        self.lamp.location = self.frame @ Vector((0, 0, .05 + .2 * self.size)) if not drawing else tip + (self.frame.to_3x3() @ Vector((0, 0, .05)))
        self.lamp.data.energy = 2.6 * self.light * self.fade * clamp(self.amount * 3) * shine * (1 - soak) * (self.size / .3)
        self.under.tick(stage)
        self.core.tick(stage)
        self.pen.tick(stage)


class Pour:
    """Světlo stékající po křivce (z dlaně na předmět): path = funkce → body, flow 0..1 = síla, head 0..1 = kam až doteklo.
    Konec dopadá na předmět a rozlévá se; lamp svítí na dlaně a tváře."""

    def __init__(self, stage, path, color="amber", width: float = 0.03, light: float = 1.0, seed: int = 0) -> None:
        self.stage, self.path, self.color, self.width, self.light = stage, path, color, width, light
        self.flow, self.head = 0.0, 1.0
        self.band = fx.Trails(stage, 260, "add", .06, "pour")
        stage.tickers.remove(self.band)
        self.drops = fx.Soft(stage, 340, "drop", "add", size=[(0, .5), (.2, 1), (1, .5)], alpha=[(0, 0), (.1, 1), (.75, .9), (1, 0)],
                             colors=[(0, "white"), (.35, color), (1, color)], gravity=-1.2, drag=.8, stretch=.05, near=.06, seed=seed + 91, name="pour_drops")
        self.glow = fx.Glow(stage, (0, 0, 0), color, .12, 0.0)
        self.glow.soft.near = .06
        self.lamp = vfx._lamp(stage, (0, 0, 0), color, .05)
        self._acc = 0.0
        stage.tickers.append(self)

    def tick(self, stage) -> None:
        self.band.clear()
        s, head = max(0.0, self.flow), clamp(self.head)
        line = _smooth_path(self.path(), 34)
        t = stage.time
        if s > .01 and head > .03:
            n = max(3, int(34 * head))
            pts, u = line[:n], np.linspace(0, 1, n)
            r = np.array(kit.col(self.color)[:3])
            for k in range(3):                                         # tři prameny, které se kolem sebe ovíjejí
                a = u * 7 - t * (4.5 + k) + k * 2.1
                sway = np.stack((np.cos(a), np.sin(a), 0 * a), 1) * (self.width * .55 * np.sin(np.pi * u) ** .7)[:, None]
                run = .55 + .45 * np.sin(u * 16 - t * 15 + k * 2)
                ends = np.minimum(1, np.minimum(u * 9, (1 - u) * 14 + .25))
                self.band.line(pts + sway, self.width * (1.7 - .4 * k) * (1.15 - .5 * u), np.column_stack((np.tile(r, (n, 1)), s * .42 * run * ends)))
                self.band.line(pts + sway, self.width * .34, np.column_stack((np.tile(r * .3 + .7, (n, 1)), s * .8 * run * ends)))
            count, self._acc = vfx._rate(self._acc, 46 * s, stage.dt)
            for _ in range(count):
                k = int(self.drops.rng().integers(0, n - 1))
                way = pts[min(n - 1, k + 1)] - pts[k]
                self.drops.emit(1, tuple(pts[k]), velocity=tuple(way / (np.linalg.norm(way) + 1e-6) * .5), speed=.10, size=.006, life=.6, jitter=self.width * .3)
        end = line[min(33, int(33 * head))]
        self.glow.at, self.glow.power, self.glow.size, self.glow.color = Vector(end), .5 * s, .06 + self.width * 2.2, self.color
        self.lamp.location = Vector(end) + UP * .07
        self.lamp.data.energy = 3.4 * self.light * s
        self.band.tick(stage)


__all__ = ["Boat", "Book", "Candle", "Cloth", "Door", "Flag", "Flame", "Gate", "Lantern", "Pour", "Prop", "RuneStroke", "Sheet", "Shutter", "Target", "Thing",
           "Wheel", "basis", "dial", "material"]

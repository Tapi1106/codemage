"""Zrcadlení: tůň, která odráží postavy, stromy i nebe, a okno v krystalu do jiného místa.

EEVEE rovinný odraz neumí, proto se těsně před hlavním snímkem vykreslí druhý, malý: z kamery převrácené přes rovinu,
která kouká kolmo na ni. Blízká ořezová rovina tak leží přesně na hladině (nic zpod vody se do odrazu nedostane) a obrázek
odpovídá výřezu roviny jedna ku jedné, takže ho materiál čte přímo podle polohy. Kreslí se jen kus roviny, který je vidět,
v malém rozlišení a s pár vzorky; když zrcadlo v záběru není, nestojí nic.

    pond = Mirror(st, at=(x, y, hladina), size=(6, 5), surface=objekt_vody)      # vodorovná hladina
    pond.only(přízrak)                      # je vidět jen v odrazu · pond.skip(věc) = v odrazu chybí
    pond.ring((x, y), síla)                 # kruhy na vodě, odraz rozbijí a zase se složí
    glass = Mirror(st, frame=matice_fasety, size=(.62, 1.12), kind="glass", through=matice_jinam)   # okno jinam
"""
from __future__ import annotations

import math
import os
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import kit
from .timeline import clamp

RINGS = 6


def parts(item) -> list:
    """Objekty Blenderu, ze kterých se věc skládá (objekt, Thing, Actor, tvor, reliéf, efekt)."""
    if isinstance(item, bpy.types.Object):
        return [item, *item.children_recursive]
    if isinstance(item, (list, tuple)):
        return [o for i in item for o in parts(i)]
    found = []
    for name, value in vars(item).items():                             # vlastní objekty věci a jejích dílů (jedna úroveň)
        if name in ("stage", "st", "actor", "creature", "cam"):
            continue
        for one in value if isinstance(value, (list, tuple)) else value.values() if isinstance(value, dict) else (value,):
            if isinstance(one, bpy.types.Object):
                found += [one, *one.children_recursive]
            elif isinstance(getattr(one, "obj", None), bpy.types.Object):
                found.append(one.obj)
                if isinstance(getattr(one, "line_obj", None), bpy.types.Object):      # černá obrysová linka hranatého bosse
                    found.append(one.line_obj)
            elif name == "sculpt" and one is not None:
                found += parts(one)
    return list(dict.fromkeys(o for o in found if o.type in ("MESH", "EMPTY")))


class Mirror:
    """Rovina, která odráží. frame = matice (x, y v rovině, z = ven k divákovi), nebo at + size pro vodorovnou hladinu.

    strength 0..1 = kolik odrazu proti barvě vody · calm = klid (0 = zrcadlo, 1 = čeřivá hladina) · tint = zabarvení odrazu
    pixels = delší strana malého snímku · every = kolikátý snímek se odraz obnovuje (1 = každý) · visible = kreslit ho
    """

    def __init__(self, stage: kit.Stage, at=(0, 0, 0), size=(4.0, 4.0), frame: Matrix | None = None, kind: str = "water", through: Matrix | None = None,
                 surface=None, deep="abyss", light="sky", strength: float = 0.82, calm: float = 0.35, pixels: int = 560, samples: int = 4, every: int = 1) -> None:
        self.stage, self.kind, self.size, self.through = stage, kind, Vector(size), through
        self.frame = frame if frame is not None else Matrix.Translation(Vector(at))
        self.strength, self.calm, self.pixels, self.samples, self.every = strength, calm, pixels, samples, every
        self.tint, self.visible, self.rings = (0.66, 0.80, 0.90) if kind == "water" else (0.86, 0.97, 1.06), True, []
        self._only, self._skip, self.spent, self.count, self._n = [], [], 0.0, 0, 0
        self.window = (0.0, 0.0, 1.0, 1.0)
        data = bpy.data.cameras.new("mirror")
        data.sensor_fit, data.sensor_width = "HORIZONTAL", 36.0
        self.cam = bpy.data.objects.new("mirror", data)
        stage.scene.collection.objects.link(self.cam)
        folder = kit.WORK / "mirror"
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder / f"{os.getpid()}_{len(getattr(stage, 'mirrors', []))}.png"
        self.image = bpy.data.images.new("mirror", 8, 8)
        self.mat = self._material(deep, light)
        if surface is not None:
            self.surfaces = parts(surface)
            for obj in self.surfaces:
                obj.data.materials.clear()
                obj.data.materials.append(self.mat)
        else:
            w, h = self.size / 2
            mesh = kit.bpy.data.meshes.new("mirror")
            mesh.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
            obj = stage.add("mirror_plane", mesh, self.mat, shadow=False)
            obj.matrix_world = self.frame
            self.surfaces = [obj]
        if not hasattr(stage, "mirrors"):
            stage.mirrors = []
            self._hook(stage)
        stage.mirrors.append(self)
        stage.tickers.append(self)

    # ---- ovládání ---------------------------------------------------------------------------------
    def only(self, *items) -> "Mirror":
        """Je vidět jen v odrazu."""
        self._only += items
        return self

    def skip(self, *items) -> "Mirror":
        """V odrazu chybí."""
        self._skip += items
        return self

    def ring(self, at, power: float = 1.0, t: float | None = None) -> None:
        """Kruhy od kapky nebo dotyku v bodě at (svět)."""
        self.rings.append((Vector((at[0], at[1], at[2] if len(at) > 2 else self.frame.translation.z)), power, self.stage.now if t is None else t))
        self.rings = self.rings[-RINGS:]

    # ---- materiál ---------------------------------------------------------------------------------
    def _material(self, deep, light):
        mat = kit._new_material("FilmMirror")
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        math_ = lambda op, a, b=None, clamp=False: kit._math(nodes, links, op, a, b, clamp)
        vec = lambda op, a, b=None, scale=None: kit._vec(nodes, links, op, a, b, scale)

        def value(name, default):
            node = nodes.new("ShaderNodeValue")
            node.name, node.outputs[0].default_value = name, default
            return node.outputs[0]

        def vector(name, default=(0, 0, 0)):
            node = nodes.new("ShaderNodeCombineXYZ")
            node.name = name
            for k in range(3):
                node.inputs[k].default_value = default[k]
            return node.outputs[0]
        position = nodes.new("ShaderNodeNewGeometry").outputs["Position"]
        local, _ = vec("SUBTRACT", position, vector("origin"))
        px, py = vec("DOT_PRODUCT", local, vector("axis_x", (1, 0, 0)))[1], vec("DOT_PRODUCT", local, vector("axis_y", (0, 1, 0)))[1]
        join = nodes.new("ShaderNodeCombineXYZ")
        links.new(px, join.inputs[0])
        links.new(py, join.inputs[1])
        flat = join.outputs[0]
        # klidné čeření: dva šumy protažené napříč pohledem, posouvají se proti sobě
        shift, crest = None, None
        for k, (scale, amount) in enumerate(((1.1, 1.0), (2.7, 0.4))):
            moved, _ = vec("ADD", flat, vector(f"drift{k}"))
            wide, _ = vec("MULTIPLY", moved, (scale * 0.55, scale * 1.5, 1.0))
            noise = nodes.new("ShaderNodeTexNoise")
            noise.inputs["Detail"].default_value = 1.0
            links.new(wide, noise.inputs["Vector"])
            swing, _ = vec("SUBTRACT", noise.outputs["Color"], (0.5, 0.5, 0.5))
            part, _ = vec("SCALE", swing, scale=math_("MULTIPLY", value("calm", 0.0) if k == 0 else nodes["calm"].outputs[0], amount))
            shift = part if shift is None else vec("ADD", shift, part)[0]
            crest = noise.outputs["Fac"] if crest is None else crest
        # kruhy: vlna na prstenci, který se rozbíhá; odraz posune po poloměru
        glint = None
        for k in range(RINGS):
            away, _ = vec("SUBTRACT", flat, vector(f"ring{k}"))
            far = vec("LENGTH", away)[1]
            out, _ = vec("NORMALIZE", away)
            behind = math_("SUBTRACT", far, value(f"radius{k}", 0.0))
            bell = math_("EXPONENT", math_("MULTIPLY", math_("MULTIPLY", behind, behind), value(f"thin{k}", -40.0)))
            wave = math_("MULTIPLY", math_("MULTIPLY", math_("SINE", math_("MULTIPLY", behind, value(f"pitch{k}", 30.0))), bell), value(f"power{k}", 0.0))
            shift = vec("ADD", shift, vec("SCALE", out, scale=wave)[0])[0]
            glint = wave if glint is None else math_("ADD", glint, wave)
        moved, _ = vec("ADD", flat, shift)
        spot, _ = vec("MULTIPLY", vec("SUBTRACT", moved, vector("corner"))[0], vector("span", (1, 1, 1)))
        tex = nodes.new("ShaderNodeTexImage")
        tex.image, tex.interpolation, tex.extension = self.image, "Linear", "EXTEND"
        tex.name = "picture"
        links.new(spot, tex.inputs["Vector"])
        tone, _ = vec("MULTIPLY", tex.outputs["Color"], vector("tint", (1, 1, 1)))
        # barva vody pod odrazem: tmavá, na hřebenech světlejší; kolmo shora je odrazu míň
        water = nodes.new("ShaderNodeMix")
        water.data_type = "RGBA"
        water.inputs["A"].default_value, water.inputs["B"].default_value = kit.col(deep), kit.mix(deep, light, 0.45)
        links.new(crest, water.inputs["Factor"])
        look = nodes.new("ShaderNodeLayerWeight")
        look.inputs["Blend"].default_value = 0.5
        part = math_("MULTIPLY", math_("ADD", 0.72, math_("MULTIPLY", look.outputs["Facing"], 0.34)), value("strength", 0.8), True) if self.kind == "water" \
            else value("strength", 0.8)
        both = nodes.new("ShaderNodeMix")
        both.data_type = "RGBA"
        links.new(part, both.inputs["Factor"])
        links.new(kit._lit(mat, water.outputs["Result"]), both.inputs["A"])
        links.new(tone, both.inputs["B"])
        # lesk: jen hřbety kruhů a ojedinělé jiskry na čeření
        shine = math_("MULTIPLY", math_("GREATER_THAN", glint, value("sharp", 0.02)), 0.5)
        if self.kind == "water":                                       # hřbet kruhu není souvislý prstenec, láme ho čeření
            shine = math_("MULTIPLY", shine, math_("GREATER_THAN", crest, 0.49))
            shine = math_("ADD", shine, math_("MULTIPLY", math_("GREATER_THAN", crest, 0.665), value("sparkle", 0.22)))
        else:                                                          # šikmé odlesky skla přes celou plochu
            slash = math_("FRACT", math_("ADD", math_("MULTIPLY", px, 1.15), math_("MULTIPLY", py, 0.62)))
            shine = math_("ADD", shine, math_("MULTIPLY", math_("GREATER_THAN", slash, 0.80), 0.20))
            shine = math_("ADD", shine, math_("MULTIPLY", math_("LESS_THAN", math_("ABSOLUTE", math_("SUBTRACT", slash, 0.70)), 0.025), 0.16))
        bright = nodes.new("ShaderNodeMix")
        bright.data_type = "RGBA"
        links.new(shine, bright.inputs["Factor"])
        links.new(both.outputs["Result"], bright.inputs["A"])
        bright.inputs["B"].default_value = kit.col(kit.mix(light, "white", 0.55))
        kit._finish(mat, bright.outputs["Result"])
        return mat

    def _put(self, name: str, value) -> None:
        node = self.mat.node_tree.nodes[name]
        if isinstance(value, (int, float)):
            node.outputs[0].default_value = value
        else:
            for k in range(3):
                node.inputs[k].default_value = value[k]

    # ---- snímek -------------------------------------------------------------------------------------
    def tick(self, stage) -> None:
        t = stage.time
        x, y = self.frame.col[0].xyz.normalized(), self.frame.col[1].xyz.normalized()
        self._put("origin", self.frame.translation)
        self._put("axis_x", x)
        self._put("axis_y", y)
        self._put("strength", self.strength)
        self._put("tint", self.tint)
        self._put("calm", 0.10 * self.calm if self.kind == "water" else 0.02 * self.calm)
        self._put("drift0", (t * 0.05, -t * 0.07, t * 0.10))
        self._put("drift1", (-t * 0.09, t * 0.05, t * 0.16))
        inverse = self.frame.inverted()
        for k in range(RINGS):
            age = t - self.rings[k][2] if k < len(self.rings) else -1.0
            if not 0.0 <= age < 3.6:
                self._put(f"power{k}", 0.0)
                continue
            at, power, _ = self.rings[k]
            self._put(f"ring{k}", inverse @ at)
            self._put(f"radius{k}", 0.03 + 0.52 * age - 0.035 * age * age)
            self._put(f"thin{k}", -1.0 / (0.055 + 0.075 * age) ** 2)
            self._put(f"pitch{k}", 62.0 / (1.0 + 0.7 * age))
            self._put(f"power{k}", 0.075 * power * math.exp(-age * 0.95) * clamp(age * 9))
        self._put("sharp", 0.030)

    def _look(self) -> bool:
        """Spočítá výřez roviny, který je v záběru. False = zrcadlo vidět není."""
        stage, cam = self.stage, self.stage.cam
        n = 28
        w, h = self.size
        u, v = np.meshgrid(np.linspace(-.5, .5, n + 1), np.linspace(-.5, .5, n + 1), indexing="ij")
        flat = np.stack((u * w, v * h, 0 * u, 0 * u + 1), -1).reshape(-1, 4)
        view = np.array(cam.matrix_world.inverted() @ self.frame)
        p = flat @ view.T
        depth = -p[:, 2]
        render = stage.scene.render
        tan = math.tan(cam.data.angle / 2)
        seen = (depth > 0.03) & (abs(p[:, 0]) < depth * tan * 1.12) & (abs(p[:, 1]) < depth * tan * render.resolution_y / render.resolution_x * 1.12)
        eye = self.frame.inverted() @ cam.matrix_world.translation
        if eye.z < 0.01:
            return False
        if not seen.any():
            aim = self.frame.inverted().to_3x3() @ (cam.matrix_world.to_3x3() @ Vector((0, 0, -1)))
            if aim.z > -1e-3:
                return False
            hit = eye + aim * (eye.z / -aim.z)                          # kamera těsně nad rovinou vidí méně než jedno políčko sítě
            if abs(hit.x) > w / 2 or abs(hit.y) > h / 2:
                return False
            seen = np.hypot(flat[:, 0] - hit.x, flat[:, 1] - hit.y) < max(w, h) / n * 2
        cell = np.array((w, h)) / n + 0.06
        lo = np.maximum(flat[seen, :2].min(0) - cell, (-w / 2, -h / 2)) - 0.05
        hi = np.minimum(flat[seen, :2].max(0) + cell, (w / 2, h / 2)) + 0.05
        self.window = (lo[0], lo[1], hi[0] - lo[0], hi[1] - lo[1])
        self._eye = eye
        return True

    def _aim(self) -> None:
        """Postaví kameru: v převráceném (nebo přeneseném) bodě, kolmo na rovinu, výřez = okno v rovině."""
        x0, y0, w, h = self.window
        eye, data = self._eye, self.cam.data
        place = self.through if self.through is not None else self.frame
        if self.through is None:                                        # zrcadlo: kouká zespodu ven, obraz má y obráceně
            spot = Matrix.Translation((eye.x, eye.y, -eye.z)) @ Matrix.Rotation(math.pi, 4, "X")
            middle = -(y0 + h / 2 - eye.y)
            self._put("corner", (x0, y0 + h, 0))
            self._put("span", (1 / w, -1 / h, 0))
        else:
            spot = Matrix.Translation(eye)
            middle = y0 + h / 2 - eye.y
            self._put("corner", (x0, y0, 0))
            self._put("span", (1 / w, 1 / h, 0))
        self.cam.matrix_world = kit.Matrix.LocRotScale(place.translation, place.to_quaternion(), None) @ spot
        far = eye.z
        data.lens = data.sensor_width * far / w
        data.shift_x = (x0 + w / 2 - eye.x) / w
        data.shift_y = middle / w                                       # posun se měří v šířkách obrazu
        data.clip_start, data.clip_end = max(0.004, far * 1.0005), self.stage.cam.data.clip_end

    def capture(self) -> None:
        stage = self.stage
        self._n += 1
        if not self.visible or not self._look():
            return
        if self._n % self.every and self.count:                         # obraz platí pro minulé okno, to se nemění
            return
        started = time.time()
        scene, render = stage.scene, stage.scene.render
        self._aim()
        w, h = self.window[2:]
        big = self.pixels * min(1.0, render.resolution_x / 1280)
        size = (max(16, round(big * min(1, w / h))), max(16, round(big * min(1, h / w))))
        keep = (scene.camera, render.resolution_x, render.resolution_y, render.filepath, scene.eevee.taa_render_samples, scene.view_settings.use_curve_mapping,
                render.image_settings.compression)
        grade = stage.look.nodes["grade"].outputs[0]
        color = tuple(grade.default_value)
        hidden = [(o, o.hide_render) for o in dict.fromkeys([*self.surfaces, stage.fade_obj, *(o for i in self._skip for o in parts(i))])]
        for obj, _ in hidden:
            obj.hide_render = True
        scene.camera, render.resolution_x, render.resolution_y, render.filepath = self.cam, *size, str(self.path)
        scene.eevee.taa_render_samples, scene.view_settings.use_curve_mapping, render.image_settings.compression = self.samples, False, 0
        grade.default_value = (1, 1, 1, 1)
        bpy.ops.render.render(write_still=True)
        scene.camera, render.resolution_x, render.resolution_y, render.filepath = keep[:4]
        scene.eevee.taa_render_samples, scene.view_settings.use_curve_mapping, render.image_settings.compression = keep[4:]
        grade.default_value = color
        for obj, was in hidden:
            obj.hide_render = was
        picture = self.mat.node_tree.nodes["picture"]
        if picture.image is self.image:
            picture.image = bpy.data.images.load(str(self.path), check_existing=False)
        else:
            picture.image.reload()
        self.count += 1
        self.spent += time.time() - started

    @staticmethod
    def _hook(stage) -> None:
        """Napojí se před hlavní vykreslení snímku (Stage.render zůstává, jak je)."""
        final = stage.render

        def render(path) -> None:
            stage._transparency()
            stage._idle_lights()
            stage._sync_light()
            ghosts = [o for m in stage.mirrors for i in m._only for o in parts(i)]
            state = [(o, o.hide_render) for o in dict.fromkeys(ghosts)]
            for mirror in stage.mirrors:
                own = {o.name for i in mirror._only for o in parts(i)}
                for obj, was in state:                                  # přízrak jednoho zrcadla nepatří do druhého
                    obj.hide_render = was or obj.name not in own
                mirror.capture()
            for obj, _ in state:
                obj.hide_render = True
            final(path)
            for obj, was in state:
                obj.hide_render = was
        stage.render = render


def report(stage) -> str:
    """Kolik času odrazy stály (pro zprávu o renderu)."""
    return ", ".join(f"{m.kind}: {m.count}× průměrně {m.spent / max(1, m.count) * 1000:.0f} ms" for m in getattr(stage, "mirrors", []))


__all__ = ["Mirror", "parts", "report"]

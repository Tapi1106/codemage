"""Filmová bytost: boss ze hry jako kloubové těleso, které se hýbe samo.

Kostra pohání souvislou váženou síť z creature_art.py.
Pohyb vzniká procedurálně: dech a přenášení váhy, hlavy sledují cíl každá po svém, nohy stojí ukotvené na zemi a
kráčejí, plášť a ocas dobíhají se setrvačností. Akce (řev, útok, zásah, pád) má každý boss vlastní – jsou to stopy
ovládacích hodnot v `rigs.py` (`acts`), tady je jen jejich přehrávač a společný základ pro rigy bez vlastních stop.

    boss = Creature(st, "two_headed_wolf", seed=3)          # rigy: film/rigs.py (RIGS)
    boss.at(arena.boss_spawn, facing=-90)                   # první snímek / střih = postaví, jinak tam dojde
    boss.watch(hero.head_world())                           # hlavy sledují cíl
    boss.carry(záře, "hand", 0)                             # záře v dlani bere hotovou pózu téhož snímku (obecně after)
    boss.do(2.0, "roar"); boss.do(4.5, "walk_to", boss.stand_off(cíl)); boss.do(8.0, "attack", cíl); boss.do(9.5, "hit")

Akce: arrive, roar, walk_to, turn_to, attack, stomp, hit, fall, dissolve, kneel, rise, idle.
Body pro efekty a kameru: top(), center(), head(i), mouth(i), eye(i), hand(i), tool(i), foot(i), joint(jméno), points(),
strike (kam míří útok), reach (dosah útoku v metrech), stand_off(cíl), shake a jolt() (otřes kamery po dopadech).
Události pro zvuk hlásí sama: step (došlap), roar (vrchol řevu), whoosh (švih), impact (dopad).
Každý snímek zapíše do záznamu `creatures/<tag>` polohu, natočení, klouby, ukotvení nohou a při útoku úderný bod.
"""
from __future__ import annotations

import copy
import json
import math
import os
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from . import fx, kit, rigs
from .timeline import clamp, ease, key, noise, rand

PX = kit.SPRITE_PIXEL
TAU = math.tau
UP = Vector((0.0, 0.0, 1.0))

#: Výchozí styl pohybu; rig přepíše, co má jinak (`style` v rigs.py). Délky jsou pixely spritu, úhly stupně.
#: heave = o kolik tělo při chůzi klesá mezi kroky, surge = kolísání rychlosti v kroku (podíl), dip = propružení
#: po došlapu, limp = kulhání (jedna noha kratší krok), tilt = největší náklon vznášejících se, glow = stálý
#: přídavek záře, whip_speed = nejrychlejší pohyb ruky či zbraně při úderu (podíl její délky za snímek při 24 sn./s; rychlejší
#: švih si akce sama protáhne, takže dráha je vždycky vidět), recoil = síla zpětného rázu po dopadu, anchor = jak pevně (0..1)
#: drží závity na místě, když se trup naklání, hang = o kolik stupňů visí paže dál od těla, roar a voice = velikost a druh hlasu (small/big/huge, beast/reptile/stone),
#: gap = jak daleko před cílem se útok zastaví (metry), wing_sweep = zalomení křídel dozadu.
STYLE = {"mass": 1.0, "step": 22, "lift": 8, "stride_time": 1.2, "duty": 0.64, "stance": 2.5, "crouch": 12,
         "roar": "big", "voice": "beast", "breath": 3.2, "turn": 90, "sway": 2.0, "hover": 0.0, "bob": 2.0, "speed": 1.5, "attack": "slam", "arrive": "stride",
         "energy": 1.0, "pant": 0.0, "twitch": 0.0, "heave": 2.6, "surge": 0.12, "dip": 1.0, "limp": 0.0, "tilt": 22.0,
         "glow": 0.0, "gap": 0.4, "wing_sweep": 0.0, "squashy": False, "idle": 1.0, "whip_speed": 0.42, "recoil": 1.0, "anchor": 0.0, "hang": 0.0}


# ============================================================================================================ stopy
def _shape(x: float, how: str) -> float:
    """Tvar jednoho úseku stopy. in = zrychluje do klíče (úder), out = vyrazí naplno a dobíhá (reakce, odraz)."""
    if how == "in2":
        return x * x
    if how == "out2":
        return 1.0 - (1.0 - x) * (1.0 - x)
    if how == "in4":
        return x ** 4
    if how == "elastic":                                             # dozvuk: přestřelí, zakmitá a usadí se
        return 1.0 - (1.0 - x) ** 2 * math.exp(-3.0 * x) * math.cos(x * math.pi * 3.5)
    return ease(x, how)


def _stride(s: float) -> float:
    """Výška tlapy v kroku: odlepí se plynule, před polovinou je nejvýš a dosedne s malou rázností."""
    if s < 0.42:
        x = s / 0.42
        return x * x * (3.0 - 2.0 * x)
    return 1.0 - ((s - 0.42) / 0.58) ** 1.9


def _flow(points: list, j: int) -> float:
    """Rychlost v klíči j pro plynulé úseky: mezi dvěma plynulými úseky se pohyb nezastaví (jen v obratu)."""
    if j <= 0 or j >= len(points) - 1 or len(points[j]) > 2 or len(points[j + 1]) > 2:
        return 0.0
    a = (points[j][1] - points[j - 1][1]) / max(1e-9, points[j][0] - points[j - 1][0])
    b = (points[j + 1][1] - points[j][1]) / max(1e-9, points[j + 1][0] - points[j][0])
    return 2 * a * b / (a + b) if a * b > 0 else 0.0


def track(t: float, points: list) -> float:
    """Stopa akce: klíče [(čas, hodnota[, tvar]), …]. Bez tvaru je úsek plynulý – křivka klíčem prochází a nezastaví
    se v něm, takže pohyb není „póza, výdrž, póza“. S tvarem patří tvar úseku, který v klíči končí:
    in / in2 / in4 (zrychluje do zásahu a tvrdě zastaví), out / out2 (okamžitá reakce, pak doznívá), back, elastic,
    bounce, linear, inout, sine, hold."""
    if t <= points[0][0]:
        return points[0][1]
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        if t <= b[0]:
            span = b[0] - a[0]
            if span <= 0:
                return b[1]
            x = (t - a[0]) / span
            if len(b) > 2:
                return a[1] + (b[1] - a[1]) * _shape(x, b[2])
            m0, m1 = _flow(points, i) * span, _flow(points, i + 1) * span
            x2, x3 = x * x, x * x * x
            return (2 * x3 - 3 * x2 + 1) * a[1] + (x3 - 2 * x2 + x) * m0 + (-2 * x3 + 3 * x2) * b[1] + (x3 - x2) * m1
    return points[-1][1]


# ============================================================================================================ díly
def _python() -> list[list[str]]:
    """Běžný Python s Pillow (ne ten v Blenderu) pro výrobu atlasu dílů."""
    found = []
    if os.environ.get("CINE_PYTHON"):
        found.append([os.environ["CINE_PYTHON"]])
    if shutil.which("py"):
        found += [["py", "-3.12"], ["py", "-3"]]
    for name in ("python3", "python"):
        path = shutil.which(name)
        if path and Path(path).resolve() != Path(sys.executable).resolve():
            found.append([path])
    return found


def _model(name: str) -> tuple[dict, object, dict]:
    """Stavba bosse z `creature_art.py`: stěny dílů s UV, atlas dlaždic a body povrchu s barvou. Chybí-li, nebo je
    starší než zdroj, vyrobí se (běžným Pythonem s Pillow)."""
    folder = kit.WORK / "creatures"
    png, meta, cloud = (folder / f"{name}{ext}" for ext in (".png", ".json", ".npz"))
    source = kit.ROOT / "tools" / "cinematics" / "creature_art.py"
    newest = max(p.stat().st_mtime for p in (Path(rigs.__file__), *source.parent.glob("creature_*.py")))
    if not (png.exists() and meta.exists() and cloud.exists()) or meta.stat().st_mtime < newest:
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
        env.update(PYTHONUTF8="1", CINE_WORK=str(kit.WORK))
        problems = []
        for python in _python():
            done = subprocess.run([*python, str(source), str(folder), name], env=env, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")
            if done.returncode == 0 and meta.exists():
                break
            problems.append((done.stdout + done.stderr)[-600:])
        else:
            raise RuntimeError("Stavbu bytosti se nepodařilo vyrobit. Spusť ručně: py -3.12 tools/cinematics/creature_art.py "
                               f"{folder}\n" + "\n".join(problems))
    data = json.loads(meta.read_text(encoding="utf-8"))
    image = bpy.data.images.load(str(png), check_existing=True)
    with np.load(cloud) as archive:
        return data, image, dict(archive)


def _textured(mat, image, cut=False):
    """Barvu materiálu bere z atlasu dlaždic (ostré pixely) místo z barev vrcholů. cut = atlas má vynechané pixely."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    tex = nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation = image, "Closest"
    for node in list(nodes):
        if node.bl_idname in ("ShaderNodeAttribute", "ShaderNodeVertexColor"):
            for socket in node.outputs:
                for link in list(socket.links):
                    links.new(tex.outputs["Color"], link.to_socket)
            nodes.remove(node)
    if cut:
        links.new(tex.outputs["Alpha"], nodes["fade"].inputs[0])
    return mat


def _glow_material(name: str, image=None):
    """Svítící díl (oči, jádro, krystal): barva pixelů × síla, bez stínování. Uzel „power“ řídí žhnutí."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    if image is not None:
        color = nodes.new("ShaderNodeTexImage")
        color.image, color.interpolation = image, "Closest"
    else:
        color = nodes.new("ShaderNodeAttribute")
        color.attribute_name = "Color"
    power = nodes.new("ShaderNodeVectorMath")
    power.name, power.operation = "power", "SCALE"
    power.inputs["Scale"].default_value = 1.0
    links.new(color.outputs["Color"], power.inputs[0])
    out_socket = power.outputs[0]
    look = bpy.data.node_groups.get("FilmLook")
    if look:
        group = nodes.new("ShaderNodeGroup")
        group.node_tree = look
        links.new(out_socket, group.inputs["Color"])
        out_socket = group.outputs["Color"]
    glow = nodes.new("ShaderNodeEmission")
    links.new(out_socket, glow.inputs["Color"])
    out = nodes.new("ShaderNodeOutputMaterial")
    links.new(glow.outputs[0], out.inputs["Surface"])
    return mat


def _line_material():
    """Černá obrysová linka: vnitřní strana o kousek většího dílu, zepředu průhledná."""
    mat = bpy.data.materials.get("FilmCreatureLine")
    if mat is None:
        mat = bpy.data.materials.new("FilmCreatureLine")
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        ink, out = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        ink.inputs["Color"].default_value = (.006, .005, .012, 1)
        links.new(ink.outputs[0], out.inputs["Surface"])
        mat.use_backface_culling = True
    return mat


class _Skin:
    """Vážená síť. Klouby zůstávají dostupné efektům i bez objektu na každém z nich."""

    def __init__(self, stage, creature, image, vertices, arrays):
        self.vertices, self.faces = vertices, arrays["faces"]
        bones, weights = arrays["bones"], arrays["weights"]
        self.solid = len(bones)                                        # za ním leží vrcholy obrysu
        if "hull" in arrays:
            bones, weights = np.tile(bones, (2, 1)), np.tile(weights, (2, 1))
        self.colors = np.ones((len(self.faces), 4), np.float32)
        self.colors[:, :3] = fx._linear(arrays["colors"] / 255.0)
        self.mesh = mesh = bpy.data.meshes.new(creature.tag)
        mesh.from_pydata(vertices[:self.solid].tolist(), [], self.faces.tolist())
        mesh.polygons.foreach_set("use_smooth", arrays["soft"])
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", arrays["uv"].ravel())
        self.obj = stage.add(creature.tag, mesh, creature.mat)
        self.line = None
        if "hull" in arrays:
            self.line = outline = bpy.data.meshes.new(f"{creature.tag}_line")
            outline.from_pydata(vertices[self.solid:].tolist(), [], self.faces[:, ::-1].tolist())
            self.line_obj = stage.add(f"{creature.tag}_line", outline, _line_material())
            self.line_obj.visible_shadow = False
            self.line_back = arrays["cube"] * creature.u
            stage.finishers.append(self)
        self.glow = _glow_material(f"{creature.tag}_eyes", image)
        mesh.materials.append(self.glow)
        parts = creature.parts
        emit = np.array([int(p.spec.get("glow", False)) for p in parts], np.int32)
        mesh.polygons.foreach_set("material_index", emit[bones[self.faces[:, 0], 0]])
        # Předpočítané souřadnice vůči kloubům, jen nenulové váhy.
        pivots = np.array([tuple(p.pivot) for p in parts], np.float32)
        #: Pár bodů povrchu každého dílu vůči jeho kloubu: podle nich si při rozsypání lehne na zem a nezaboří se.
        self.shapes = {i: vertices[own[::max(1, len(own) // 160)]] - pivots[i] for i in np.unique(bones[:, 0])
                       if len(own := np.flatnonzero(bones[:, 0] == i)) > 3}
        share = np.zeros(len(vertices), np.float32)                   # jak moc je vrchol látkou (řetězy, lem, plášť)
        for j in range(weights.shape[1]):
            share += weights[:, j] * np.isin(bones[:, j], creature.soft_parts())
        self.cloth = np.flatnonzero(share > .3)
        self.groups = []
        for j in range(weights.shape[1]):
            pick = np.flatnonzero(weights[:, j] > 0)
            ix = bones[pick, j]
            relative = np.ones((len(ix), 4), np.float32)
            relative[:, :3] = vertices[pick] - pivots[ix]
            self.groups.append((pick, ix, relative * weights[pick, j, None]))
        for i, part in enumerate(parts):
            mask = bones[:, 0] == i
            if mask.any():
                part.thick = float(np.ptp(vertices[mask, 1])) * .5 / creature.u

    def pose(self, matrices, rise, shown, ground, middle, lay):
        """middle = střed těla, lay = v jaké výšce nad zemí se látka začne pokládat."""
        self.obj.hide_render = not shown
        self.obj.location = rise
        matrices = np.array(matrices, np.float32)[:, :3]
        self.vertices.fill(0)
        for pick, ix, coords in self.groups:
            self.vertices[pick] += np.einsum("ijk,ik->ij", matrices[ix], coords)
        if len(self.cloth):
            self._settle(ground - rise.z, middle, lay)
        self.mesh.vertices.foreach_set("co", self.vertices[:self.solid].ravel())
        self.mesh.update()
        if self.line:
            self.line_obj.hide_render = not shown
            self.line_obj.location = rise

    def finish(self, stage):
        """Obrys se odsune od kamery o kousek dál, po paprsku pohledu: na obraze zůstane, kde je, ale na drobných schůdcích
        povrchu se schová. Zbyde linka kolem dílů a kolem celé postavy."""
        if self.line is None or self.line_obj.hide_render:
            return
        ray = self.vertices[self.solid:] - np.array(stage.cam.matrix_world.translation - self.line_obj.location, np.float32)
        ray *= 1 + self.line_back / np.maximum(np.linalg.norm(ray, axis=1, keepdims=True), .1)
        self.line.vertices.foreach_set("co", (ray + np.array(stage.cam.matrix_world.translation - self.line_obj.location, np.float32)).ravel())
        self.line.update()

    def thin(self, alpha):
        """Rozplynutí: obrys se stáhne do těla a zmizí dřív, než tělo zprůhlední (jinak by po něm zbyla černá silueta)."""
        if self.line is None:
            return
        k, body = clamp((alpha - 0.8) / 0.2), self.vertices[:self.solid]
        self.vertices[self.solid:] = body + (self.vertices[self.solid:] - body) * k
        self.line_obj.hide_render = self.line_obj.hide_render or k <= 0.0

    def _settle(self, ground, middle, lay):
        """Látka zemí neprojde: co by kleslo pod ni, položí se na povrch ve stejném pořadí vrstev a rozlije se od těla ven."""
        z = self.vertices[self.cloth, 2] - ground
        low = z < lay
        if not low.any():
            return
        pick, z = self.cloth[low], z[low]
        flat = .003 + (lay - .003) ** 2 / (2 * lay - .003 - z)
        away = self.vertices[pick, :2] - np.array(middle, np.float32)[:2]
        away /= np.maximum(np.linalg.norm(away, axis=1, keepdims=True), 1e-4)
        room = 12 * lay
        self.vertices[pick, :2] += away * (room * (1 - np.exp(-.6 * (flat - z) / room)))[:, None]
        self.vertices[pick, 2] = ground + flat

    def sunk(self, ground: float) -> list:
        """Kolik látky (podíl vrcholů) a jak hluboko (metry) je pod zemí."""
        if not len(self.cloth):
            return [0.0, 0.0]
        deep = ground - self.vertices[self.cloth, 2]
        return [round(float((deep > .01).mean()), 4), round(max(0.0, float(deep.max())), 3)]

    def points(self, step):
        return self.vertices[self.faces[::step]].mean(1), self.colors[::step].copy()


class _Pool:
    """Tůň pod hydrou: nepravidelná hladina s pěnou u těla a u břehu, po které se šíří kruhy."""
    RINGS = ((0.0, "sky"), (0.66, "ice"), (0.715, "sky"), (0.82, "cyan"), (0.835, "sky"), (0.93, "ocean"), (0.985, "cyan"), (1.0, "cyan"))

    def __init__(self, stage, tag: str, spec: dict, u: float) -> None:
        n = 64
        angle = np.arange(n) * TAU / n
        shore = 1 + 0.07 * np.sin(angle * 3 + 1.0) + 0.05 * np.sin(angle * 5 + 2.6) + 0.03 * np.sin(angle * 11)
        self.r = np.concatenate([np.full(n, r) for r, _ in self.RINGS])
        around = np.tile(angle, len(self.RINGS))
        reach = self.r * np.where(self.r > 0.65, np.tile(shore, len(self.RINGS)), 1.0)
        self.flat = np.stack((np.cos(around) * reach * spec["rx"] * u, np.sin(around) * reach * spec["ry"] * u, np.zeros(len(around))), axis=1)
        self.wobble, self.u = np.sin(around * 7 + self.r * 9), u
        quads, colors = [], []
        for k in range(len(self.RINGS) - 1):
            for i in range(n):
                j = (i + 1) % n
                quads.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j))
                broken = k in (1, 3) and math.sin(i * 0.9 + k) + math.sin(i * 2.3) < 0.1      # pěna a kruhy jsou přerušované
                colors.append(kit.col("sky" if broken else self.RINGS[k][1]))
        self.mesh = mesh = bpy.data.meshes.new(f"{tag}_pool")
        mesh.from_pydata(self.flat.tolist(), [], quads)
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        layer.data.foreach_set("color", np.repeat(np.array(colors, np.float32), 4, axis=0).ravel())
        self.obj = stage.add(f"{tag}_puddle", mesh, stage.toon, shadow=False)

    def pose(self, at: Vector, heading: float, t: float, stir: float, shown: bool) -> None:
        self.obj.hide_render = not shown
        if not shown:
            return
        self.obj.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(heading + math.pi / 2, 4, "Z")
        points = self.flat.copy()
        wave = np.sin(self.r * 21 - t * 4.2)
        points[:, :2] *= (1 + 0.018 * wave * (1 + stir) + 0.012 * self.wobble * math.sin(t * 1.7))[:, None]
        # Hladina stojí kousek nad zemí a u břehu klesne, takže se v ní závity těla opravdu noří.
        points[:, 2] = (3.4 * np.clip((1.0 - self.r) / 0.12, 0, 1) + (0.3 + 0.5 * stir) * wave * (self.r < 0.99)) * self.u
        self.mesh.vertices.foreach_set("co", points.astype(np.float32).ravel())
        self.mesh.update()


class Spring:
    """Pružina druhého řádu pro číslo nebo vektor: hodnota dobíhá za cílem, překmitne a usadí se."""

    def __init__(self, value, freq: float = 2.0, damp: float = 0.7) -> None:
        self.x = value.copy() if hasattr(value, "copy") else value
        self.v = self.x * 0.0
        self.w, self.z = TAU * freq, damp

    def step(self, target, dt: float):
        n = max(1, int(math.ceil(self.w * dt / 0.3)))
        h = dt / n
        for _ in range(n):
            self.v = self.v + (self.w * self.w * (target - self.x) - 2.0 * self.z * self.w * self.v) * h
            self.x = self.x + self.v * h
        return self.x

    def snap(self, value) -> None:
        self.x = value.copy() if hasattr(value, "copy") else value
        self.v = self.x * 0.0


class _Part:
    def __init__(self, name: str, spec: dict) -> None:
        self.name, self.spec = name, spec
        self.parent: int | None = None
        self.pivot = Vector((0, 0, 0))      # kloub v klidu, souřadnice tvora (metry)
        self.rest = Vector((0, 0, 0))       # kloub vůči kloubu rodiče
        self.bone = None                    # směr a délka dílu (ke špičce / dalšímu kloubu)
        self.kind = "fk"
        self.matrix = Matrix.Identity(4)
        self.rank = 0.0                     # pořadí při skládání / rozpadu (0 = u země a těla, 1 = konečky)
        self.thick = 4.0                    # půlka hloubky tělesa v pixelech spritu (doplní stavba)
        self.scatter = None
        self.rubble = None
        self.fixed = tuple(spec.get("pose", (0.0, 0.0, 0.0)))      # stálé pootočení dílu (pitch, roll, yaw)
        self.dropped = None                 # upuštěná zbraň: odkud a kam padá
        self.clear()

    def clear(self) -> None:
        self.pitch, self.roll, self.yaw = self.fixed
        self.spin = 0.0
        self.off = Vector((0, 0, 0))
        self.size = Vector((1, 1, 1))


# ============================================================================================================ akce
# Společný základ akcí. Každý boss má v rigs.py (`acts`) vlastní řev, zásah a pád podle své stavby; tady jsou útoky
# podle druhu úderu a jednoduché náhrady pro rigy, které vlastní stopy nemají. Časy jsou vteřiny (násobí se tempem
# tvora), hodnoty stop viz `_pose`. Úder: pomalý nápřah, zdržení na vrcholu (plynulý posun, ne výdrž), úsek do
# zásahu "in" (zrychluje a tvrdě zastaví), odraz "out", doznění plynule.
def _roar() -> dict:
    return {"len": 2.3, "tracks": {
        "crouch": [(0, 0), (.55, .4), (.7, .05, "in"), (.84, .16, "out"), (1.6, .1), (2.3, 0)],
        "lean": [(0, 0), (.55, -11), (.7, 14, "in"), (.84, 11, "out"), (1.25, 13), (1.6, 10), (2.3, 0)],
        "arch": [(0, 0), (.55, -7), (.7, 8, "in"), (1.6, 6), (2.3, 0)],
        "head_pitch": [(0, 0), (.55, -22), (.7, 9, "in"), (.84, 4, "out"), (1.2, 8), (1.6, 5), (2.3, 0)],
        "head_fwd": [(0, 0), (.55, -4), (.7, 8, "in"), (1.6, 6), (2.3, 0)],
        "jaw": [(0, 0), (.5, .15), (.7, 1, "in"), (1.55, .9), (1.9, 0)],
        "arm_raise": [(0, 0), (.55, 8), (.72, 44, "in"), (.86, 38, "out"), (1.6, 34), (2.3, 0)],
        "arm_swing": [(0, 0), (.55, 16), (.72, -32, "in"), (1.6, -24), (2.3, 0)],
        "elbow": [(0, 0), (.55, 24), (.72, 8, "in"), (1.6, 12), (2.3, 0)],
        "tremble": [(0, 0), (.66, 0), (.74, 1, "out"), (1.5, .8), (1.8, 0)],
        "glow": [(0, 0), (.55, .2), (.7, 1, "in"), (1.6, .8), (2.3, 0)],
        "scatter": [(0, 0), (.66, 0), (.78, 1, "out"), (1.6, .6), (2.3, 0)],
        "wing": [(0, 0), (.55, -8), (.72, 34, "in"), (1.6, 26), (2.3, 0)],
        "tail": [(0, 0), (.55, -12), (.72, 28, "in"), (1.6, 20), (2.3, 0)],
        "tool": [(0, 0), (.55, 6), (.72, -20, "in"), (1.6, -16), (2.3, 0)],
    }, "events": [(.7, "roar", "mouth", 1.0)]}


ATTACKS = {
    # těžký úder oběma pěstmi shora: pěsti dosednou na zem v úderném bodě (Strážce typů)
    "slam": {"len": 2.5, "effector": "hand", "aim": "ground", "range": 40, "spread": 15, "tracks": {
        "assist": [(0, 0), (.9, 0), (1.16, 1, "in2"), (1.7, 1), (2.3, 0)],
        "arm_swing": [(0, 0), (.3, -18), (.8, 158), (.9, 166, "linear"), (1.16, 92, "in2"), (1.26, 84, "out"), (1.7, 80), (2.5, 0)],
        "elbow_swing": [(0, 0), (.8, 40), (.9, 50, "linear"), (1.16, 6, "in2"), (1.7, 10), (2.5, 0)],
        "arm_raise": [(0, 0), (.8, 14), (1.16, 6, "in2"), (2.5, 0)],
        "reach": [(0, 0), (.9, 0), (1.16, 1, "in2"), (1.6, 1), (2.0, 0)],
        "lean": [(0, 0), (.3, 6), (.8, -13), (.9, -16, "linear"), (1.16, 30, "in2"), (1.26, 25, "out"), (1.7, 27), (2.5, 0)],
        "crouch": [(0, 0), (.3, .3), (.8, 0), (.9, -.06, "linear"), (1.16, 1.08, "in2"), (1.27, .9, "out"), (1.7, .95), (2.5, 0)],
        "head_pitch": [(0, 0), (.8, -18), (.9, -21, "linear"), (1.16, 15, "in2"), (1.34, 4, "out"), (2.5, 0)],
        "jaw": [(0, 0), (.8, .25), (1.16, 1, "in2"), (1.7, .45), (2.1, 0)],
        "glow": [(0, 0), (.9, .6), (1.16, 1, "in2"), (1.7, .4), (2.5, 0)],
        "scatter": [(0, 0), (1.14, 0), (1.2, 1, "out"), (2.5, 0)],
        "tremble": [(0, 0), (1.14, 0), (1.18, .8, "out"), (1.55, 0)],
    }, "events": [(1.04, "whoosh", "hand", .8), (1.16, "impact", "hand", 1.0)]},
    # dupnutí: vysoké koleno, krok k cíli a dopad celou vahou (Lavinový golem)
    "stomp": {"len": 2.4, "effector": "foot", "aim": "ground", "range": 42, "advance": 13, "tracks": {
        "stomp": [(0, 0), (.25, 0), (.82, 1), (.92, 1.07, "linear"), (1.14, 0, "in2")],
        "stomp_fwd": [(0, 0), (.25, 0), (.82, .3), (.92, .4, "linear"), (1.14, 1, "in2")],
        "surge": [(0, 0), (.92, 0), (1.14, 1, "in2")],
        "shift_l": [(0, 0), (.45, -6), (.92, -7.5), (1.14, 2, "in2"), (1.6, 0)],
        "roll": [(0, 0), (.5, -6), (.92, -8), (1.14, 5, "in2"), (1.3, 2, "out"), (2.4, 0)],
        "lean": [(0, 0), (.82, -12), (.92, -15, "linear"), (1.14, 17, "in2"), (1.27, 12, "out"), (1.7, 13), (2.4, 0)],
        "crouch": [(0, 0), (.3, .22), (.82, 0), (1.14, .8, "in2"), (1.27, .6, "out"), (1.7, .66), (2.4, 0)],
        "arm_raise": [(0, 0), (.82, 44), (.92, 49, "linear"), (1.14, 10, "in2"), (1.34, 17, "out"), (2.4, 0)],
        "arm_swing": [(0, 0), (.82, -24), (1.14, 27, "in2"), (1.34, 14, "out"), (2.4, 0)],
        "head_pitch": [(0, 0), (.82, -13), (1.14, 17, "in2"), (1.36, 5, "out"), (2.4, 0)],
        "jaw": [(0, 0), (.82, .4), (1.14, 1, "in2"), (1.6, .2), (1.9, 0)],
        "glow": [(0, 0), (.82, .5), (1.14, 1, "in2"), (2.4, 0)],
        "scatter": [(0, 0), (1.12, 0), (1.18, 1, "out"), (2.4, 0)],
        "tremble": [(0, 0), (1.12, 0), (1.16, 1, "out"), (1.6, 0)],
    }, "events": [(1.02, "whoosh", "foot", .7), (1.14, "impact", "foot", 1.3)]},
    # sek mečem přes rameno šikmo dolů, štít jde jako protiváha (Rytíř)
    "slash": {"len": 2.2, "effector": "tool", "range": 78, "advance": 9, "assist": (24, 10, 20), "tracks": {
        "assist": [(0, 0), (.74, 0), (1.03, 1, "in2"), (1.5, 1), (2.0, 0)],
        "surge": [(0, 0), (.3, 0), (.8, 1, "inout")],
        "arm_swing#1": [(0, 0), (.25, -15), (.66, 150), (.74, 158, "linear"), (1.03, 62, "in2"), (1.13, 42, "out"), (1.55, 36), (2.2, 0)],
        "arm_raise#1": [(0, 0), (.72, 30), (.74, 35, "linear"), (1.03, -12, "in2"), (1.13, -24, "out"), (1.55, -20), (2.2, 0)],
        "tool#1": [(0, 0), (.72, -20), (.74, -29, "linear"), (1.03, 132, "in2"), (1.13, 150, "out"), (1.55, 142), (2.2, 0)],
        "reach#1": [(0, 0), (.74, 0), (1.03, 1, "in2"), (1.3, 1), (1.8, 0)],
        "twist": [(0, 0), (.72, -24), (.74, -28, "linear"), (1.03, 24, "in2"), (1.14, 31, "out"), (1.55, 22), (2.2, 0)],
        "lean": [(0, 0), (.72, -9), (1.03, 22, "in2"), (1.15, 17, "out"), (2.2, 0)],
        "crouch": [(0, 0), (.3, .25), (.72, .05), (1.03, .6, "in2"), (1.15, .48, "out"), (2.2, 0)],
        "arm_swing#-1": [(0, 0), (.72, 48), (1.03, -20, "in2"), (1.55, -8), (2.2, 0)],
        "arm_raise#-1": [(0, 0), (.72, 16), (1.03, 34, "in2"), (2.2, 0)],
        "head_pitch": [(0, 0), (.72, -9), (1.03, 13, "in2"), (2.2, 0)],
        "glow": [(0, 0), (.72, .5), (1.03, 1, "in2"), (2.2, 0)],
    }, "events": [(.94, "whoosh", "tool", .9), (1.03, "impact", "tool", .9)]},
    # výpad a kousnutí: stažení vzad, skok tělem, hlavní hlava sklapne v úderném bodě (Vlk)
    "lunge": {"len": 2.0, "effector": "lead", "range": 78, "tracks": {
        "pitch": [(0, 0), (.5, -5), (.57, -6, "linear"), (.78, 6, "in2"), (.92, 5, "out"), (1.35, 4), (2.0, 0)],
        "crouch": [(0, 0), (.5, .8), (.57, .88, "linear"), (.78, .3, "in2"), (.92, .55, "out"), (1.35, .3), (2.0, 0)],
        "shift_f": [(0, 0), (.5, -9), (.57, -10.5, "linear"), (.78, 8, "in2"), (.86, 9, "out"), (1.25, 4), (2.0, 0)],
        "lean": [(0, 0), (.5, -6), (.78, 4, "in2"), (1.0, 3, "out"), (2.0, 0)],
        "arch": [(0, 0), (.5, 10), (.78, -9, "in2"), (.96, 3, "out"), (2.0, 0)],
        "stretch": [(0, 0), (.5, -.05), (.57, -.06, "linear"), (.78, .04, "in2"), (.92, -.03, "out"), (1.3, 0)],
        "reach": [(0, 0), (.49, 0), (.78, 1, "in2"), (.91, 1), (1.36, 0)],
        "lead_jaw": [(0, 0), (.45, .1), (.57, .35), (.71, .75, "in2"), (.75, .75), (.8, -.3, "in"), (1.02, -.3), (1.25, .1), (2.0, 0)],
        "jaw": [(0, 0), (.45, .05), (.57, .25), (.84, .3), (.9, 0, "in"), (1.3, .15), (2.0, 0)],
        "head_roll": [(0, 0), (.82, 0), (.9, 14, "out"), (1.0, -12), (1.1, 8), (1.22, -4), (1.4, 0)],
        "head_pitch": [(0, 0), (.5, 8), (.57, 10, "linear"), (.78, -3, "in2"), (.92, 7, "out"), (2.0, 0)],
        "tail": [(0, 0), (.5, -16), (.86, 22), (1.3, -6), (2.0, 0)],
        "glow": [(0, 0), (.6, .6), (.78, 1, "in2"), (2.0, 0)],
    }, "events": [(.72, "whoosh", "lead", .8), (.8, "impact", "lead", .8)]},
    # hadí výpad: krk se stáhne do esa, hlava vystřelí k cíli a zastaví se před ním, pak ji krk vrátí s překmitem (Hydra)
    "strike": {"len": 2.6, "effector": "lead", "range": 100, "stagger": .5, "tracks": {
        "coil": [(0, 0), (.3, .3), (.62, .85), (.84, .95, "linear"), (.94, .8, "in"), (1.2, 0, "linear"), (1.6, 0), (2.0, .22), (2.45, 0)],
        "reach": [(0, 0), (.84, 0), (.94, .08, "in"), (1.2, 1, "linear"), (1.34, 1), (1.48, .82, "out"), (2.1, 0)],
        "lead_jaw": [(0, 0), (.45, .15), (.86, .55), (1.04, 1), (1.18, 1), (1.23, 0, "in"), (1.45, .05), (1.7, .4), (2.6, 0)],
        "jaw@0": [(0, 0), (.9, .1), (1.2, .55, "out"), (1.7, .35), (2.6, 0)], "jaw@2": [(0, 0), (.9, .1), (1.2, .7, "out"), (1.7, .3), (2.6, 0)],
        "fan": [(0, 0), (.62, 9), (1.2, 12), (1.7, 5), (2.6, 0)],
        "head_fwd@0": [(0, 0), (.7, -7), (1.2, 5, "in"), (2.6, 0)], "head_fwd@2": [(0, 0), (.7, -7), (1.2, 5, "in"), (2.6, 0)],
        "squash": [(0, 0), (.62, .1), (.86, .13, "linear"), (1.2, -.08, "in"), (1.3, .05, "out"), (1.8, 0)],
        "shift_f": [(0, 0), (.62, -7), (.86, -8.5, "linear"), (1.2, 7, "in"), (1.36, 4, "out"), (2.6, 0)],
        "lean": [(0, 0), (.62, -7), (.86, -8, "linear"), (1.2, 9, "in"), (1.4, 5, "out"), (2.6, 0)],
        "head_pitch": [(0, 0), (.62, 6), (1.2, 4, "in"), (2.6, 0)],
        "head_roll": [(0, 0), (1.22, 0), (1.3, 9, "out"), (1.42, -7), (1.56, 4), (1.76, 0)],
        "tail": [(0, 0), (.7, -26), (1.2, 34, "in"), (1.7, -8), (2.6, 0)],
        "glow": [(0, 0), (.8, .7), (1.2, 1, "in"), (2.6, 0)],
    }, "events": [(1.0, "whoosh", "lead", .8), (1.2, "impact", "lead", .9)]},
    # sek drápem: nápřah vzhůru a vzad, švih paží po oblouku přes úderný bod, tělo zůstává vzpřímené (Stín)
    "swipe": {"len": 2.1, "effector": "hand", "arm": 1, "range": 26, "assist": (12, 8, 10), "tracks": {
        "assist": [(0, 0), (.6, 0), (.8, 1, "in2"), (1.0, 1), (1.5, 0)],
        "arm_raise#1": [(0, 0), (.5, 116), (.6, 126, "linear"), (.8, 44, "in2"), (.92, 10, "out"), (1.35, 14), (2.1, 0)],
        "arm_swing#1": [(0, 0), (.5, -34), (.6, -40, "linear"), (.8, 60, "in2"), (.92, 94, "out"), (1.35, 70), (2.1, 0)],
        "elbow#1": [(0, 0), (.5, 50), (.6, 57, "linear"), (.8, 6, "in2"), (1.35, 20), (2.1, 0)],
        "reach#1": [(0, 0), (.56, 0), (.8, 1, "in2"), (1.05, 0)],
        "arm_raise#-1": [(0, 0), (.5, 30), (.8, 62, "in2"), (1.35, 30), (2.1, 0)],
        "arm_swing#-1": [(0, 0), (.5, 20), (.8, -30, "in2"), (1.35, -12), (2.1, 0)],
        "twist": [(0, 0), (.5, -26), (.6, -30, "linear"), (.8, 22, "in2"), (.94, 34, "out"), (1.35, 20), (2.1, 0)],
        "shift_u": [(0, 0), (.5, 9), (.6, 10.5, "linear"), (.8, -5, "in2"), (1.12, -2, "out"), (2.1, 0)],
        "shift_f": [(0, 0), (.5, -7), (.6, -8, "linear"), (.8, 10, "in2"), (.92, 13, "out"), (1.45, 5), (2.1, 0)],
        "lean": [(0, 0), (.5, -10), (.8, 14, "in2"), (1.02, 9, "out"), (2.1, 0)],
        "head_pitch": [(0, 0), (.5, -12), (.8, 6, "in2"), (2.1, 0)],
        "jaw": [(0, 0), (.5, .5), (.8, 1, "in2"), (1.25, .4), (2.1, 0)],
        "flare": [(0, 0), (.5, .5), (.8, 1, "in2"), (1.45, .2), (2.1, 0)],
        "glow": [(0, 0), (.5, .6), (.8, 1, "in2"), (2.1, 0)],
    }, "events": [(.74, "whoosh", "hand", .7), (.8, "impact", "hand", .7)]},
    # skok na kořist: přikrčení, let s roztaženými křídly a pokrčenýma nohama, kusadla sklapnou při dopadu (Brouk)
    "pounce": {"len": 2.1, "effector": "mouth", "range": 16, "advance": "auto", "assist": (6, 6, 10), "tracks": {
        "assist": [(0, 0), (.8, 0), (.98, 1, "in"), (1.3, 1), (1.8, 0)],
        "crouch": [(0, 0), (.42, .9), (.58, 1.0, "linear"), (.66, 0, "out"), (.96, 0), (1.06, 1.1, "out"), (1.35, .6), (2.1, 0)],
        "air": [(0, 0), (.62, 1, "hold"), (.98, 0, "hold")],
        "air_pose": [(0, -1), (.62, -1), (.8, 0, "linear"), (.98, 1, "linear")],
        "shift_u": [(0, 0), (.62, 0), (.8, 22, "out2"), (.98, 0, "in2"), (2.1, 0)],
        "surge": [(0, 0), (.62, 0), (.98, 1, "linear")],
        "pitch": [(0, 0), (.42, -10), (.62, -16), (.8, 4), (.98, 24, "in"), (1.12, 14, "out"), (1.55, 5), (2.1, 0)],
        "wing": [(0, 0), (.42, -15), (.62, 50, "out"), (.98, 32), (1.08, -12, "out"), (1.55, 6), (2.1, 0)],
        "jaw": [(0, 0), (.42, .3), (.62, 1, "out"), (.95, 1), (.99, 0, "in"), (1.25, .4), (2.1, 0)],
        "head_pitch": [(0, 0), (.42, -12), (.98, 12, "in"), (2.1, 0)],
        "tremble": [(0, 0), (.3, .5), (.58, .8), (.62, 0)],
        "glow": [(0, 0), (.42, .6), (.98, 1, "in"), (2.1, 0)],
        "scatter": [(0, 0), (.96, 0), (1.02, 1, "out"), (2.1, 0)],
    }, "events": [(.64, "whoosh", "mouth", .7), (.99, "impact", "mouth", .8)]},
    # kouzlo holí: hůl vzhůru, zdržení, vržení vpřed špičkou na cíl; zasáhne kouzlo, ne hůl (Mág)
    "thrust": {"len": 2.3, "effector": "target", "range": 130, "tracks": {
        "arm_swing#1": [(0, 0), (.3, -10), (.78, 122), (.84, 130, "linear"), (1.08, 70, "in2"), (1.18, 84, "out"), (1.65, 78), (2.3, 0)],
        "elbow_swing#1": [(0, 0), (.78, 58), (.84, 66, "linear"), (1.08, 0, "in2"), (2.3, 0)],
        "tool#1": [(0, 0), (.78, -12), (.84, -16, "linear"), (1.08, 70, "in2"), (1.18, 60, "out"), (1.65, 60), (2.3, 0)],
        "aim": [(0, 0), (.84, 0), (1.08, 1, "in2"), (1.65, 1), (2.05, 0)],
        "arm_raise#-1": [(0, 0), (.78, 52), (1.08, 20, "in2"), (2.3, 0)],
        "arm_swing#-1": [(0, 0), (.78, 30), (1.08, -26, "in2"), (1.65, -10), (2.3, 0)],
        "elbow#-1": [(0, 0), (.78, 40), (1.08, 5, "in2"), (2.3, 0)],
        "lean": [(0, 0), (.78, -12), (.84, -14.5, "linear"), (1.08, 13, "in2"), (1.2, 9, "out"), (2.3, 0)],
        "shift_u": [(0, 0), (.78, 6), (1.08, -2, "in2"), (2.3, 0)],
        "shift_f": [(0, 0), (.78, -5), (1.08, 8, "in2"), (1.24, 5, "out"), (2.3, 0)],
        "head_pitch": [(0, 0), (.78, -10), (1.08, 8, "in2"), (2.3, 0)],
        "glow": [(0, 0), (.78, .7), (.84, 1), (1.08, 1.6, "in2"), (1.35, .5), (2.3, 0)],
        "scatter": [(0, 0), (.6, .3), (.84, .6), (1.1, 1, "out"), (2.3, 0)],
    }, "events": [(1.0, "whoosh", "tool", .7), (1.1, "impact", "target", .8)]},
}


def _hit() -> dict:
    """Zásah: reakce vyrazí naplno hned v prvním snímku ("out"), pak se tělo vrací a doznívá."""
    return {"len": 1.0, "tracks": {
        "lean": [(0, 0), (.09, -16, "out"), (.3, -11), (.6, 5), (1.0, 0)],
        "arch": [(0, 0), (.09, -8, "out"), (.5, 3), (1.0, 0)],
        "shift_f": [(0, 0), (.1, -5, "out"), (.4, -3), (1.0, 0)],
        "head_pitch": [(0, 0), (.08, -22, "out"), (.3, -10), (.55, 8), (1.0, 0)],
        "head_roll": [(0, 0), (.1, 9, "out"), (.5, -3), (1.0, 0)],
        "arm_raise": [(0, 0), (.12, 28, "out"), (.5, 10), (1.0, 0)],
        "arm_swing": [(0, 0), (.12, -18, "out"), (1.0, 0)],
        "jaw": [(0, 0), (.08, .6, "out"), (.5, .2), (1.0, 0)],
        "roll": [(0, 0), (.09, 6, "out"), (.5, -3), (1.0, 0)],
        "crouch": [(0, 0), (.1, .15, "out"), (.4, .3), (1.0, 0)],
        "scatter": [(0, 0), (.08, .7, "out"), (.9, 0)],
        "wing": [(0, 0), (.1, 25, "out"), (1.0, 0)],
        "tail": [(0, 0), (.1, -25, "out"), (1.0, 0)],
        "glow": [(0, 0), (.04, 1.0, "out"), (.14, -.6), (.6, 0)],
    }, "events": []}


def _fall(move: str, legs: int) -> dict:
    """Náhradní pád pro rig bez vlastního: vznášející se klesne, plaz zvadne, chodec padne na koleno a na zem."""
    if move == "hover":
        tracks = {"sink": [(0, 0), (.3, -.12, "out"), (1.3, 1, "in"), (1.42, .93, "out"), (1.6, .97)],
                  "lean": [(0, 0), (.25, -12, "out"), (1.3, 20, "in"), (1.6, 17)],
                  "arm_raise": [(0, 0), (.25, 40, "out"), (1.3, 8)], "head_pitch": [(0, 0), (.25, -18, "out"), (1.4, 30, "in"), (1.7, 26)],
                  "jaw": [(0, 0), (.25, .8, "out"), (1.5, .4)], "limp": [(0, 0), (.3, 0), (1.2, 1)]}
        events = [(1.3, "impact", "body", .7)]
    elif move == "slither":
        tracks = {"limp": [(0, 0), (.25, 0), (1.5, 1)], "droop": [(0, 0), (.3, 0), (1.25, 1, "in")],
                  "squash": [(0, 0), (.3, -.05), (1.2, .22, "in"), (1.35, .16, "out"), (1.6, .18)], "jaw": [(0, 0), (.3, .9), (1.4, .35)]}
        events = [(1.25, "impact", "lead", .7), (1.45, "impact", "body", .5)]
    elif legs == 2:
        tracks = {"kneel": [(0, 0), (.2, 0), (.75, 1, "in")], "pitch": [(0, 0), (.2, -8, "out"), (.75, 6), (1.2, 10), (1.75, 80, "in"), (1.85, 76, "out"), (2.0, 78)],
                  "floor": [(0, 0), (1.2, 0), (1.75, 1, "in")], "legs_free": [(0, 0), (1.2, 0), (1.6, 1)],
                  "head_pitch": [(0, 0), (.2, -18, "out"), (.9, 14), (1.8, 20)], "arm_swing": [(0, 0), (.2, -15, "out"), (1.2, 20), (1.75, 60, "in")],
                  "jaw": [(0, 0), (.2, .7, "out"), (1.5, .35)], "limp": [(0, 0), (.4, 0), (1.3, 1)]}
        events = [(.76, "impact", "body", .8), (1.76, "impact", "body", 1.0)]
    else:
        tracks = {"roll": [(0, 0), (.3, 5), (1.0, 82, "in"), (1.1, 76, "out"), (1.25, 80)], "floor": [(0, 0), (.3, 0), (1.0, 1, "in")],
                  "legs_free": [(0, 0), (.3, 0), (.8, 1)], "legs_fold": [(0, 0), (.8, .15), (1.4, .3)],
                  "head_pitch": [(0, 0), (.2, -16, "out"), (1.15, 20, "in")], "jaw": [(0, 0), (.2, .8, "out"), (1.4, .35)],
                  "tail": [(0, 0), (.3, 20), (1.2, -45)], "limp": [(0, 0), (.4, 0), (1.3, 1)]}
        events = [(1.02, "impact", "body", 1.0)]
    tracks.update({"glow": [(0, 0), (.9, -.4), (1.8, -.85)], "drop": [(0, 0), (.5, 0), (1.2, 1, "in")],
                   "calm": [(0, 0), (1.0, .6), (2.4, 1)]})
    return {"len": 2.5, "tracks": tracks, "events": events, "hold": True}


def _kneel() -> dict:
    return {"len": 1.6, "hold": True, "tracks": {
        "kneel": [(0, 0), (.25, 0), (1.05, 1, "in2")], "crouch": [(0, 0), (.3, .15), (1.05, 0)],
        "lean": [(0, 0), (1.05, 9), (1.18, 14, "out"), (1.6, 12)], "head_pitch": [(0, 0), (.5, -5), (1.1, 22, "in"), (1.6, 28)],
        "arm_swing": [(0, 0), (1.6, 16)], "elbow_swing": [(0, 0), (1.6, 12)], "calm": [(0, 0), (1.2, .7)],
        "glow": [(0, 0), (1.6, -.5)]}, "events": [(1.06, "impact", "body", .7)]}


def _arrive(style: str) -> dict:
    if style == "assemble":                                           # skládání z kusů (stopy po starém: key)
        return {"len": 3.0, "legacy": True, "tracks": {
            "assemble": [(0, 0), (2.2, 1, "linear")],
            "crouch": [(0, .9), (2.0, .9), (2.5, -.08, "inout"), (3.0, 0)],
            "lean": [(0, 16), (2.0, 16), (2.5, -5), (3.0, 0)],
            "head_pitch": [(0, 30), (2.1, 30), (2.6, -8), (3.0, 0)],
            "arm_swing": [(0, 12), (2.0, 12), (2.6, -6), (3.0, 0)],
            "glow": [(0, -1), (2.0, -1), (2.3, .9, "in"), (3.0, 0)],
            "calm": [(0, 1), (2.2, 1), (2.8, 0)],
        }, "events": [(.5, "impact", "foot", .4), (1.0, "impact", "body", .5), (1.5, "impact", "hand", .5),
                      (2.0, "impact", "head", .5)]}
    if style == "land":       # skok: let po parabole, přední nohy natažené k dopadu, zadní dosednou o tři snímky později
        return {"len": 2.5, "tracks": {
            "air_fore": [(0, 1), (1.0, 0, "hold")], "air_hind": [(0, 1), (1.12, 0, "hold")], "air_all": [(0, 1), (1.0, 0, "hold")],
            "air_pose": [(0, -1), (.3, -.7, "linear"), (.7, .2, "linear"), (1.0, 1, "linear")],
            "shift_u": [(0, 96), (.3, 126, "out2"), (1.0, 0, "in2"), (2.5, 0)],
            "shift_f": [(0, -150), (1.0, 0, "linear"), (1.14, 7, "out"), (1.7, 0)],
            "pitch": [(0, -16), (.3, -5), (.75, 9), (1.0, 15), (1.14, 1, "out"), (1.45, -4), (2.1, 0)],
            "arch": [(0, 12), (.5, 6), (1.0, -11, "in2"), (1.28, 5, "out"), (2.1, 0)],
            "stretch": [(0, .1), (.5, .06), (1.0, -.02), (1.14, -.1, "out"), (1.55, .02), (2.1, 0)],
            "crouch": [(0, 0), (1.0, .05), (1.18, 1.15, "out"), (1.5, .8), (2.3, 0)],
            "head_pitch": [(0, -12), (.8, 8), (1.0, 6), (1.16, 22, "out"), (1.55, -8), (2.5, 0)],
            "head_up": [(0, 0), (1.0, 0), (1.16, -4, "out"), (1.85, 0)],
            "jaw": [(0, .4), (1.0, .6), (1.22, .2), (1.95, 0)],
            "tail": [(0, 35), (1.0, 40), (1.22, -28, "out"), (2.1, 0)],
            "wing": [(0, 45), (1.0, 50), (1.22, -10, "out"), (2.1, 0)],
        }, "events": []}
    if style == "emerge":
        return {"len": 2.6, "legacy": True, "tracks": {
            "shift_u": [(0, -112), (1.3, 5, "out"), (1.8, 0)],
            "curl": [(0, 1), (.5, 1), (1.7, 0)],
            "jaw": [(0, 0), (1.0, 0), (1.5, .5), (2.2, 0)],
            "squash": [(0, .0), (1.3, -.06), (1.7, .05), (2.3, 0)],
            "calm": [(0, 1), (1.4, 1), (2.2, 0)],
        }, "events": [(.5, "impact", "body", .6)]}
    if style == "descend":
        return {"len": 2.6, "tracks": {
            "shift_u": [(0, 170), (1.5, -7, "out"), (1.95, 2), (2.6, 0)],
            "lean": [(0, 10), (1.2, 8), (1.6, -7), (2.6, 0)],
            "arm_raise": [(0, 55), (1.3, 40), (1.8, 12), (2.6, 0)],
            "elbow": [(0, 30), (1.5, 20), (2.6, 0)],
            "head_pitch": [(0, 22), (1.4, 14), (1.9, -6), (2.6, 0)],
            "flare": [(0, .9), (1.4, .7), (1.7, -.3, "out"), (2.6, 0)],
            "glow": [(0, .2), (1.5, .3), (1.8, 1), (2.6, 0)],
            "scatter": [(0, .8), (1.5, .5), (2.6, 0)],
        }, "events": [(1.5, "whoosh", "body", .6)]}
    return {"len": 1.4, "tracks": {"crouch": [(0, .35), (.5, .3), (1.05, -.05), (1.4, 0)], "lean": [(0, 8), (1.05, -3), (1.4, 0)],
                                   "head_pitch": [(0, 14), (1.05, -5), (1.4, 0)]}, "events": []}


class _Action:
    def __init__(self, name: str, data: dict, start: float, tempo: float, args=(), kw=None) -> None:
        self.name, self.start, self.tempo, self.data = name, start, tempo, data
        self.tracks, self.events = data.get("tracks", {}), list(data.get("events", []))
        self.length, self.hold = data.get("len", 1.0), data.get("hold", False)
        self.read = key if data.get("legacy") else track
        self.stagger = data.get("stagger", 1.0)           # násobí zpoždění hlav (řev po jedné, zásah skoro naráz)
        self.args, self.kw = args, kw or {}
        self.fired = 0
        self.surged = 0.0                                 # kolik z posunu těla (stopa surge) už je započteno
        self.fade: tuple[float, float] | None = None      # (od kdy, jak dlouho) slábne

    def tau(self, t: float, delay: float = 0.0) -> float:
        return (t - self.start - delay * self.stagger) / self.tempo

    def weight(self, t: float) -> float:
        if self.fade is None:
            return 1.0
        return 1.0 - ease((t - self.fade[0]) / self.fade[1], "inout")

    def done(self, t: float) -> bool:
        if self.fade is not None and t >= self.fade[0] + self.fade[1]:
            return True
        return not self.hold and self.tau(t, self.data.get("lag", 0.4)) > self.length


# ============================================================================================================ bytost
class Creature:
    """Kloubová filmová bytost postavená z dílů herního spritu. rig = jméno z `rigs.RIGS`.

    scale = velikost (výchozí = sprite_scale bosse ve hře), seed = drobná náhoda pohybu, tag = jméno v záznamu
    a v událostech, surface = povrch pod nohama pro zvuk kroků (stone, grass, water, snow…).
    Vlastnosti: visible, energy (0 = strnulý, 1 = živý), speed (násobek rychlosti chůze), flash (0..1),
    reach (dosah útoku v metrech), strike (úderný bod posledního útoku), shake (síla otřesu po dopadech).
    """

    def __init__(self, stage: kit.Stage, rig: str, scale: float | None = None, seed: int = 1, tag: str | None = None,
                 surface: str = "stone") -> None:
        spec = rigs.RIGS[rig]
        self.stage, self.rig, self.spec = stage, rig, spec
        self._glitchy = {f["part"] for f in spec.get("floaters", []) if f.get("kind") == "glitch"}
        self.style = S = {**STYLE, **spec.get("style", {})}
        self.acts = spec.get("acts", {})
        self.scale = scale or spec.get("scale", 1.0)
        self.u = PX * self.scale
        self.tag, self.seed, self.surface = tag or rig, seed, surface
        self.front = spec["view"] == "front"
        self.fwd_c = Vector((0, -1, 0)) if self.front else Vector((1, 0, 0))
        self.left_c = Vector((1, 0, 0)) if self.front else Vector((0, 1, 0))
        self.view = math.pi / 2 if self.front else 0.0
        self.tempo = 0.78 + 0.27 * S["mass"]
        self.move = spec.get("move", "walk")
        self.visible, self.energy, self.speed, self.flash = True, S["energy"], 1.0, 0.0
        self._build(stage)
        self._roles()
        # stav
        self.pos, self.heading = Vector((0, 0, 0)), -math.pi / 2
        self.ground = 0.0
        self.goal: Vector | None = None
        self.goal_facing: float | None = None
        self.goal_speed = 1.0
        self._teleport = True
        self.vel, self.omega, self.walk_speed = Vector((0, 0, 0)), 0.0, 0.0
        self.phase = 0.05
        self.target: Vector | None = None            # cíl útoku (kam scéna ukázala)
        self.strike: Vector | None = None            # úderný bod: těsně před cílem, tam úder končí
        self.watching: Vector | None = None
        self.gaze: dict[int, Vector | None] = {}          # vlastní cíl pohledu jednotlivých hlav
        self._queue: list = []
        self._seen: set = set()
        self._active: list[_Action] = []
        self._manual: dict = {}
        self._after: list = []                       # co se má nastavit až podle hotové pózy tohoto snímku (after, carry)
        self._pins: dict = {}                        # nohy opřené o zadané body (pin)
        self._dissolve: float | None = None
        self._hidden_until: float | None = None
        self._ticked = False
        self._knock = Vector((0, 0, 0))
        self._shakes: list = []
        self._walk_w, self._lift, self._time, self._ripple = 0.0, 0.0, 0.0, 0.0
        self._stepped = -9.0                                          # kdy naposled zazněl krok nebo rána
        self._no_steps = False
        self._attack: dict | None = None
        self._assist_was = 0.0
        self._assist = Vector((0, 0, 0))             # o kolik tělo při úderu dorovnává vzdálenost k údernému bodu
        self._reach_arms: set = set()
        self.bounce, self.nod = Spring(0.0, 2.0 / self.tempo, 0.5), Spring(0.0, 1.6 / self.tempo, 0.55)
        self.tilt = Spring(Vector((0, 0, 0)), 1.4, 0.6)                 # náklon vznášejících se podle zrychlení
        self.action = "idle"
        self._swing: dict = {}                       # kde byly konce paží a zbraní v minulém snímku (vůči tělu) a jak rychle šly
        self._drag = {-1: 0.0, 1: 0.0}               # opožděný kyv předloktí při chůzi
        self.puddle = True                           # vlastní tůň pod plazem; v opravdové vodě ji film vypne
        self._contact: float | None = None           # kdy naposledy dopadl útok
        self._ray: tuple | None = None               # (čas dopadu, síla, které paže) – zpětný ráz úderu
        self._matrix_root = Matrix.Identity(4)
        self._place_feet()
        stage.tickers.append(self)

    # ---------------------------------------------------------------------------------------------- stavba
    def _c(self, f: float = 0.0, l: float = 0.0, u: float = 0.0) -> Vector:
        """Vektor (vpřed, vlevo, nahoru) v souřadnicích tvora."""
        return self.fwd_c * f + self.left_c * l + UP * u

    def _point(self, xy, depth: float = 0.0) -> Vector:
        """Bod spritu (pixely) → souřadnice tvora v metrech."""
        ox, oy = self.spec["origin"]
        return Vector(((xy[0] - ox) * self.u, -depth * self.u, (oy - xy[1]) * self.u))

    def _build(self, stage: kit.Stage) -> None:
        spec, u = self.spec, self.u
        data, image, arrays = _model(spec.get("model", self.rig))
        self.mat = _textured(kit.solid_material(f"FilmCreature_{self.tag}_{len(stage.tickers)}"), image, data.get("cut", False))
        self.parts: list[_Part] = [_Part(s["name"], s) for s in spec["parts"]]
        self.index = {p.name: i for i, p in enumerate(self.parts)}
        self.box = data["box"]                                       # rozměry stavby v pixelech spritu (kontrola)
        depth_of = {}

        def local(points: np.ndarray, pivot, depth: float) -> np.ndarray:
            """Body modelu (x, y, d v pixelech spritu) → metry vůči kloubu dílu."""
            return np.stack([(points[..., 0] - pivot[0]) * u, -(points[..., 2] - depth) * u, (pivot[1] - points[..., 1]) * u], axis=-1)

        for i, part in enumerate(self.parts):
            s = part.spec
            record = data["parts"].get(part.name, {"depth": 0.0})
            depth = depth_of[i] = float(record["depth"])
            part.parent = self.index[s["parent"]] if s.get("parent") else None
            part.pivot = self._point(s["pivot"], depth)
            if s.get("tip"):
                part.bone = self._point(s["tip"], s.get("tip_deep", depth)) - part.pivot
        for i, part in enumerate(self.parts):
            part.rest = part.pivot - self.parts[part.parent].pivot if part.parent is not None else part.pivot.copy()
            mount = part.spec.get("mount")                           # zavěšení jinde, než kde je díl ve spritu (řetěz v ruce)
            if mount is not None and part.parent is not None:
                part.rest = self._point(mount, depth_of[part.parent] + part.spec.get("mount_depth", 1.5)) - self.parts[part.parent].pivot
        vertices = local(arrays["vertices"], spec["origin"], 0).astype(np.float32)
        if "hull" in arrays:                                         # hranatý boss: tentýž povrch podruhé, o linku větší
            vertices = np.concatenate((vertices, local(arrays["vertices"] + arrays["hull"], spec["origin"], 0).astype(np.float32)))
        self.skin = _Skin(stage, self, image, vertices, arrays)
        self.height = float(vertices[:, 2].max())
        depth = lambda i: 0 if self.parts[i].parent is None else 1 + depth(self.parts[i].parent)
        self.order = sorted(range(len(self.parts)), key=depth)
        self.disc = _Pool(stage, self.tag, spec["disc"], u) if spec.get("disc") else None

    def soft_parts(self) -> list:
        """Kosti látky a visících věcí: všechny řetězy, u vznášejících se i lem a trup pod pláštěm."""
        spec = self.spec
        if self.move == "slither":                                      # plaz se noří celý i s ocasem
            return []
        names = [n for ch in spec.get("chains", []) for n in ch["parts"]]
        if self.move == "hover":
            names += spec.get("coils", [])
        return [self.index[n] for n in names]

    def _roles(self) -> None:
        spec, ix, S = self.spec, self.index, self.style
        self.body = ix[spec["body"]]
        self.chest = ix[spec["chest"]] if spec.get("chest") else None
        self.spine = [ix[n] for n in spec.get("spine", ())]
        self.shoulders = [ix[n] for n in spec.get("shoulders", ())]
        self.wings = [ix[n] for n in spec.get("wings", ())]
        self.coils = [ix[n] for n in spec.get("coils", ())]
        self.heads, self.arms, self.legs, self.chains, self.floaters, self.held = [], [], [], [], [], []
        rng = np.random.default_rng(self.seed * 7919 + 13)
        for k, h in enumerate(spec.get("heads", [])):
            head = {"i": ix[h["head"]], "neck": [ix[n] for n in h.get("neck", [])], "mode": h.get("jaw_mode"),
                    "jaw": [ix[n] for n in ([h["jaw"]] if isinstance(h.get("jaw"), str) else h.get("jaw", []))],
                    "maw": ix.get(h.get("maw")), "throat": ix.get(h.get("throat")), "eyes": [ix[n] for n in h.get("eyes", [])],
                    "deg": h.get("jaw_deg", 30.0), "drop": h.get("jaw_px", 4.0), "delay": h.get("delay", 0.0),
                    "side": h.get("side", 0), "sway": h.get("sway", 0.0), "splay": h.get("splay", 0.0), "lead": h.get("lead", k == 0),
                    "follow": h.get("follow", 0.55), "slack": h.get("slack", (0.0, 0.0)), "back": h.get("back", (0.42, 0.68)),
                    "lie": h.get("lie", (0.62, 0.0) if not h.get("side") else (0.42, 0.82)),
                    "mouth": self._point(h.get("mouth", self.parts[ix[h["head"]]].spec["pivot"]), h.get("mouth_deep", 0.0)),
                    "look": Spring(Vector((0, 0, 0)), 1.5 / self.tempo + 0.3 * rng.random(), 0.72),
                    "goal": None, "blink": rng.random() * 3.0, "phase": rng.random() * TAU, "c": defaultdict(float),
                    "thrust": Vector((0, 0, 0))}
            for n in head["neck"] + ([head["i"]] if head["neck"] else []):
                self.parts[n].kind = "neck"
            self.heads.append(head)
        self._arm_root = {}
        for n, a in enumerate(spec.get("arms", [])):
            arm = {"side": a["side"], "parts": [ix[p] for p in a["parts"]], "tool": ix.get(a.get("tool")),
                   "upright": a.get("upright", 1.0 if a.get("tool") else 0.0), "n": n,
                   "grip": [(ix[name], *turn) for name, *turn in a.get("grip", ())], "open": a.get("open", 0.0)}
            if arm["tool"] is not None:
                self.parts[arm["tool"]].kind = "tool"
            self._arm_root[arm["parts"][0]] = arm
            self.arms.append(arm)
        for item in spec.get("held", []):
            self.held.append({"i": ix[item["part"]], "arms": item["arms"]})
            self.parts[ix[item["part"]]].kind = "held"
        flat = lambda v: Vector((v.x, 0.0, v.z))
        for leg_spec in spec.get("legs", []):
            chain = [ix[n] for n in leg_spec["parts"]]
            foot = ix[leg_spec["foot"]] if leg_spec.get("foot") else None
            joints = [self.parts[i].pivot for i in chain]
            ankle = self.parts[foot].pivot if foot is not None else self.parts[chain[-1]].pivot + self.parts[chain[-1]].bone
            joints.append(ankle)
            bones = [flat(b - a) for a, b in zip(joints, joints[1:])]
            reach = leg_spec.get("reach", (0.0, 0.0))
            origin = self.parts[self.parts[chain[0]].parent].pivot if self.parts[chain[0]].parent is not None else Vector((0, 0, 0))
            leg = {"parts": chain, "a": chain[0], "foot": foot, "side": leg_spec["side"], "phase": leg_spec["phase"],
                   "l1": bones[0].length, "l2": bones[1].length, "l3": bones[2].length if len(bones) > 2 else 0.0,
                   "bones": [b.normalized() for b in bones], "len": sum(b.length for b in bones),
                   "home": (ankle.dot(self.fwd_c) + reach[1] * self.u, ankle.dot(self.left_c) + reach[0] * self.u),
                   "ankle": max(0.0, ankle.z), "pole": leg_spec.get("pole", 1), "group": leg_spec.get("group", "all"), "claw": leg_spec.get("claw", False),
                   "flex": leg_spec.get("flex", (8.0, 75.0, 26.0)),
                   "hip_local": joints[0] - origin, "ankle_local": ankle - origin, "k": len(self.legs),
                   "pos": Vector((0, 0, 0)), "yaw": 0.0, "planted": True, "s": 0.0, "p0": Vector((0, 0, 0)), "dur": 0.3,
                   "yaw0": 0.0, "lift": 1.0, "toe": 0.0}
            for n in chain:
                self.parts[n].kind = "leg"
            if foot is not None:
                self.parts[foot].kind = "foot"
            self.legs.append(leg)
        self.quad = {leg["group"] for leg in self.legs} >= {"fore", "hind"}
        for ch in spec.get("chains", []):
            idx = [ix[n] for n in ch["parts"]]
            for n in idx:
                self.parts[n].kind = "chain"
            self.chains.append({**ch, "idx": idx, "state": [[None, Vector((0, 0, 0))] for _ in idx],
                                "phase": ch.get("phase", rng.random() * TAU)})
        center = self._point((self.spec["origin"][0], rigs.GROUND - self.height / self.u * 0.5))
        for k, f in enumerate(spec.get("floaters", [])):
            part = self.parts[ix[f["part"]]]
            part.kind = "float"
            rest = part.pivot.copy()
            rest.y = -f.get("depth", 0.0) * self.u
            self.floaters.append({**f, "i": ix[f["part"]], "rest": rest, "spring": Spring(rest, 1.1 + 0.3 * rng.random(), 0.5),
                                  "seed": int(rng.integers(1, 9999)), "out": (rest - center).normalized() if (rest - center).length > 1e-4 else UP.copy(),
                                  "fall": 0.0, "fall_v": 0.0, "n": k})
        # pořadí skládání a rozpadu: od země a těla ke konečkům
        top = max(1e-3, self.height)
        for part in self.parts:
            part.rank = clamp(0.55 * (part.pivot.z / top) + 0.45 * min(1.0, abs(part.pivot.x) / (top * 0.6)))
        self.stance = S["stance"] * self.u if self.legs else 0.0
        self.step_len = S["step"] * self.u
        self.floor_h = S.get("floor", self.parts[self.body].thick * 0.9) * self.u
        self._eye_rest = {}

    # ---------------------------------------------------------------------------------------------- ovládání
    def reset(self) -> None:
        self._manual, self._after = {}, []

    def at(self, pos, facing: float | None = None) -> "Creature":
        """Kde má bytost být. V prvním snímku a při střihu se tam postaví, jinak tam dojde (doletí, doplazí se)."""
        self.goal = Vector(pos)
        if facing is not None:
            self.goal_facing = math.radians(facing)
        return self

    def place(self, pos, facing: float | None = None) -> "Creature":
        """Postaví bytost na místo hned, bez chůze (jen při střihu nebo dokud není vidět)."""
        self.at(pos, facing)
        self._teleport = True
        return self

    def look_at(self, point) -> "Creature":
        """Otočí se celým tělem k bodu (kráčející přešlápnou)."""
        delta = Vector(point) - (self.goal if self.goal is not None else self.pos)
        if delta.xy.length > 1e-4:
            self.goal_facing = math.atan2(delta.y, delta.x)
        return self

    def watch(self, point, head: int | None = None) -> "Creature":
        """Hlavy sledují bod (se zpožděním, každá po svém). None = dívá se před sebe.

        head = jen tahle hlava: drží svůj cíl a sama od sebe se nerozhlíží. Volání bez head platí zase pro všechny."""
        target = Vector(point) if point is not None else None
        if head is None:
            self.watching = target
            self.gaze.clear()
        else:
            self.gaze[head] = target
        return self

    def set(self, **controls) -> "Creature":
        """Ruční přídavek k póze jen pro tento snímek (stejná jména jako stopy akcí: lean, crouch, jaw, glow…)."""
        for name, value in controls.items():
            self._manual[name] = self._manual.get(name, 0.0) + value
        return self

    def after(self, draw, *items) -> "Creature":
        """Zavolá draw() v tomto snímku až s hotovou pózou – co se čte z těla (záře v dlani, stopa zbraně, rekvizita), jinak
        zaostává o snímek. Volej každý snímek ve frame(). items = efekty, které draw() nastavuje: překreslí se až po bossovi."""
        self._after.append(draw)
        for item in items:
            self._follow(item)
        return self

    def until_impact(self, t: float) -> float:
        """Kolik vteřin zbývá v čase t do dopadu běžícího útoku; po dopadu záporné, bez útoku velké číslo. Podle toho časuj střelu i leknutí
        hrdiny: rychlý švih si akce sama protáhne (whip_speed), takže pevný čas by dopad o pár snímků minul."""
        for act in reversed(self._active):
            if act.name in ("attack", "stomp"):
                first = next((e[0] for e in act.events if e[1] == "impact"), None)
                if first is not None and act.tau(t) < first:
                    return act.start + first * act.tempo - t
        return self._contact - t if self._contact is not None else 1e3

    def carry(self, item, where: str = "hand", i: int = 0, offset=(0, 0, 0)) -> "Creature":
        """Drží záři (cokoli s vlastností at) nebo objekt Blenderu na místě těla: where = jméno metody (hand, tool, mouth,
        head, eye, foot) nebo kloubu z rigu, offset ve světě. Volej každý snímek; platí hotová póza téhož snímku."""
        def put() -> None:
            spot = (self.joint(where) if where in self.index and where != "head" else getattr(self, where)(i)) + Vector(offset)
            if hasattr(item, "at"):
                item.at = spot
            else:
                item.location = spot
        return self.after(put, item)

    def water_at(self, i: int = 0) -> Vector:
        """Bod na hladině (v rovině země) nad i-tou hlavou – sem patří kruhy, bubliny a šplouchnutí při vynoření."""
        spot = self.head(i)
        return Vector((spot.x, spot.y, self.ground))

    def _follow(self, item) -> None:
        """Efekt, který bere polohu z těla, se musí kreslit až po něm (pořadí stage.tickers)."""
        line = self.stage.tickers
        if item in line and line.index(item) < line.index(self):
            line.remove(item)
            line.append(item)

    def do(self, t: float, action: str, *args, **kw) -> "Creature":
        """Naplánuje akci na čas t (vteřiny filmu). Stejné volání znovu se ignoruje, takže smí být i ve frame().

        arrive(style=, at=, facing=) · roar · walk_to(bod, speed=, facing=) · turn_to(bod) · attack(cíl, style=, gap=)
        · stomp(leg=) · hit(source=, push=) · fall(side=±1) · kneel(leg=) · rise(time=) · dissolve(time=) · idle.
        Všem jde dát tempo= (násobek délky akce)."""
        key_ = (round(t, 4), action)
        if key_ not in self._seen:
            self._seen.add(key_)
            self._queue.append((t, action, args, kw))
            self._queue.sort(key=lambda item: item[0])
            if action == "arrive" and not self._ticked:
                self._hidden_until = t if self._hidden_until is None else min(self._hidden_until, t)
        return self

    # ---------------------------------------------------------------------------------------------- body pro scénu
    def pin(self, leg: int, point=None, normal=(0, 0, 1)) -> "Creature":
        """Opře nohu (pořadí v rigu) o bod světa: point = kde stojí na ploše, normal = kolmice té plochy. Bez bodu ji pustí
        zpátky do chůze. Volej každý snímek, když se opora hýbe; přechod na nové místo si vede scéna."""
        if point is None:
            self._pins.pop(leg, None)
        else:
            self._pins[leg] = (Vector(point), Vector(normal).normalized())
        return self

    def joint(self, name: str) -> Vector:
        return self.parts[self.index[name]].matrix.translation.copy()

    def top(self) -> Vector:
        """Bod nad hlavou."""
        return self._matrix_root @ Vector((0, 0, self.height)) + UP * (self.parts[self.body].matrix.translation.z
                                                                    - (self._matrix_root @ self.parts[self.body].pivot).z)

    def center(self) -> Vector:
        return self.parts[self.body].matrix.translation.lerp(self.top(), 0.25)

    def head(self, i: int = 0) -> Vector:
        return self.parts[self.heads[i]["i"]].matrix.translation.copy() if self.heads else self.top()

    def mouth(self, i: int = 0) -> Vector:
        if not self.heads:
            return self.center()
        h = self.heads[i]
        part = self.parts[h["i"]]
        return part.matrix @ (h["mouth"] - self._socket(h, part))

    @staticmethod
    def _socket(h: dict, head: _Part) -> Vector:
        """Odkud se měří poloha tlamy: kloub hlavy (u sochaných hlav i s hloubkou, jinak je tlama v rovině kloubu)."""
        return head.pivot if h["mouth"].y else Vector((head.pivot.x, 0.0, head.pivot.z))

    def eye(self, i: int = 0) -> Vector:
        h = self.heads[i]
        return self.parts[h["eyes"][0]].matrix.translation.copy() if h["eyes"] else self.head(i)

    def hand(self, i: int = 0) -> Vector:
        """Konec paže (pěst, dráp, ruka); u zbraně její špička přes tool(i)."""
        if not self.arms:
            return self.mouth()
        part = self.parts[self.arms[i]["parts"][-1]]
        return part.matrix @ (part.bone if part.bone is not None else Vector((0, 0, 0)))

    def tool(self, i: int = 0) -> Vector:
        arm = self.arms[i]
        if arm["tool"] is None:
            return self.hand(i)
        part = self.parts[arm["tool"]]
        return part.matrix @ (part.bone if part.bone is not None else Vector((0, 0, 0)))

    def foot(self, i: int = 0) -> Vector:
        if not self.legs:
            return Vector((self.pos.x, self.pos.y, self.ground))
        leg = self.legs[i]
        return Vector((leg["pos"].x, leg["pos"].y, leg["pos"].z - leg["ankle"]))

    def points(self, step: int = 2) -> tuple[np.ndarray, np.ndarray]:
        """Světové polohy (N×3) a barvy (N×4) pixelů bytosti v současné póze – cíle a zdroje pro částice."""
        return self.skin.points(step)

    @property
    def facing(self) -> float:
        return math.degrees(self.heading)

    def _attack_data(self, style: str | None = None) -> dict:
        if style is None and isinstance(self.acts.get("attack"), dict):
            return self.acts["attack"]
        return ATTACKS[style or self.style["attack"]]

    @property
    def reach(self) -> float:
        """Jak daleko od středu těla zasáhne útok (metry): tak daleko od úderného bodu má boss stát."""
        return self._attack_data().get("range", 40) * self.u

    def stand_off(self, target, gap: float | None = None) -> Vector:
        """Kde se má boss zastavit, aby jeho útok skončil těsně před cílem (gap = mezera mezi úderem a cílem)."""
        target = Vector(target)
        gap = self.style["gap"] if gap is None else gap
        here = self.goal if self.goal is not None else self.pos
        away = Vector((here.x - target.x, here.y - target.y, 0.0))
        away = away.normalized() if away.length > 1e-4 else -self._fwd()
        spot = Vector((target.x, target.y, 0.0)) + away * (self.reach + gap)
        spot.z = here.z if self.goal is not None else self.ground
        return spot

    @property
    def shake(self) -> float:
        """Síla otřesu po dopadech bosse (0 = klid): signál pro kameru a prach, sám doznívá."""
        return sum(s * math.exp(-(self._time - t0) / 0.2) for t0, s in self._shakes if self._time >= t0)

    def jolt(self, amount: float = 0.04) -> Vector:
        """Posun kamery pro tento snímek podle otřesu (přičti k poloze i cíli kamery)."""
        power = self.shake
        if power < 1e-3:
            return Vector((0, 0, 0))
        t = self._time
        return Vector((noise(t * 27, self.seed + 3), noise(t * 25, self.seed + 4), noise(t * 29, self.seed + 5) * 0.7)) * (power * amount)

    # ---------------------------------------------------------------------------------------------- pohyb po zemi
    def _fwd(self) -> Vector:
        return Vector((math.cos(self.heading), math.sin(self.heading), 0.0))

    def _left(self) -> Vector:
        return Vector((-math.sin(self.heading), math.cos(self.heading), 0.0))

    def _home(self, leg: dict, pos: Vector | None = None, heading: float | None = None) -> Vector:
        pos = self.pos if pos is None else pos
        heading = self.heading if heading is None else heading
        f, l = leg["home"]
        fwd = Vector((math.cos(heading), math.sin(heading), 0.0))
        left = Vector((-fwd.y, fwd.x, 0.0))
        return Vector((pos.x, pos.y, self.ground + leg["ankle"])) + fwd * f + left * l

    def _place_feet(self) -> None:
        for leg in self.legs:
            leg["pos"], leg["yaw"], leg["planted"], leg["s"] = self._home(leg), self.heading, True, 0.0
            for name in ("free", "free0", "air", "scripted", "knelt", "knelt_down", "kneel0", "claw0", "pinned"):
                leg.pop(name, None)
            leg["toe"] = 0.0

    def _snap(self) -> None:
        """Skok na nové místo (střih): všechno, co dobíhá, začne z klidu."""
        self._place_feet()
        self.vel, self.omega, self.walk_speed = Vector((0, 0, 0)), 0.0, 0.0
        self.bounce.snap(0.0)
        self.nod.snap(0.0)
        self.tilt.snap(Vector((0, 0, 0)))
        self._knock = Vector((0, 0, 0))
        self._walk_w = 0.0
        self._swing, self._ray, self._contact = {}, None, None
        for ch in self.chains:
            for state in ch["state"]:
                state[0] = None
        for f in self.floaters:
            f["snap"] = True
        for h in self.heads:
            h["goal"] = None

    def _travel(self, stage: kit.Stage, dt: float, air: bool) -> bool:
        """Posune tělo k cíli podle způsobu pohybu. Vrací, jestli se bytost přesouvá."""
        S = self.style
        if self.goal is None:
            self.goal = self.pos.copy()
        if self._teleport or (stage.is_cut and (self.goal - self.pos).xy.length > 0.05 and not self._walking_goal):
            self.pos = Vector((self.goal.x, self.goal.y, 0.0))
            self.ground = self.goal.z
            if self.goal_facing is not None:
                self.heading = self.goal_facing
            self._teleport = False
            self._snap()
            return False
        self.ground = self.goal.z
        if self._knock.length > 1e-3:                                  # zásah: tělo odhodí hned a cíl se posune s ním
            shift = self._knock * dt
            self.pos += shift
            self.goal = self.goal + shift
            self._knock *= math.exp(-9.0 * dt)
        to = Vector((self.goal.x - self.pos.x, self.goal.y - self.pos.y, 0.0))
        dist = to.length
        turn_rate = math.radians(S["turn"]) / self.tempo
        want = self.goal_facing
        if self.move == "walk":
            nominal = 2.0 * self.step_len / (S["stride_time"] * self.tempo) * self.speed * self.goal_speed
            short = dist < self.step_len * 1.3
            target_speed, direction = 0.0, self._fwd()
            if dist > 0.03 and not air and not self._no_steps:
                if short:
                    direction, target_speed = to / dist, nominal * 0.55
                else:
                    want = math.atan2(to.y, to.x)
                    err = abs(_wrap(want - self.heading))
                    target_speed = nominal * max(0.0, math.cos(min(err, math.pi / 2))) ** 2 * (err < 1.0)
                    target_speed *= 1.0 + S["surge"] * (1.0 - 2.0 * self._lift)      # v kroku zrychlí a zpomalí
                target_speed = min(target_speed, math.sqrt(2.0 * nominal * 1.2 * dist) + 0.02)
            accel = nominal * (1.5 if target_speed > self.walk_speed else 2.4)       # rozjezd pozvolný, dojezd kratší
            self.walk_speed += clamp(target_speed - self.walk_speed, -accel * dt, accel * dt)
            move = direction * self.walk_speed * dt
            if move.length > dist:
                move = to
            self.vel = move / dt
            self.pos += move
        else:
            limit = S["speed"] * self.speed * self.goal_speed
            wish = to * 1.8
            if wish.length > limit:
                wish = wish.normalized() * limit
            if self.move == "slither" and to.length > 0.08:
                self.phase += dt / (1.5 * self.tempo)
                surge = math.sin(math.pi * (self.phase % 1.0)) ** 2
                wish = wish * (0.25 + 1.3 * surge)
                if (self.phase % 1.0) < (self.phase - dt / (1.5 * self.tempo)) % 1.0:
                    stage.emit("step", pos=Vector((self.pos.x, self.pos.y, self.ground)), strength=0.5 * S["mass"], actor=self.tag,
                               heavy=False, surface=self.surface, slide=True)
            gain = min(1.0, (2.2 if self.move == "hover" else 3.0) * dt)
            before = self.vel.copy()
            self.vel += (wish - self.vel) * gain
            self.pos += self.vel * dt
            accel = (self.vel - before) / dt
            self.tilt.step(Vector((accel.dot(self._fwd()), accel.dot(self._left()), 0.0)), dt)
            if dist > 0.6 and want is None:
                want = math.atan2(to.y, to.x)
        if want is not None and not self._no_steps:
            err = _wrap(want - self.heading)
            wish_omega = clamp(err * 3.5, -turn_rate, turn_rate)
            self.omega += clamp(wish_omega - self.omega, -turn_rate * 4 * dt, turn_rate * 4 * dt)
            if air:
                self.omega = 0.0
            self.heading = _wrap(self.heading + self.omega * dt)
        else:
            self.omega = 0.0
        return self.vel.length > 0.03 or abs(self.omega) > math.radians(4)

    #: Nohy ve vzduchu podle fáze skoku (air_pose −1 odraz, 0 let, 1 dopad): (dosah vpřed v krocích, přitažení k tělu)
    AIR = {"fore": ((.2, .35), (.6, .12), (.15, 0.0)), "hind": ((-.8, .05), (-.4, .3), (.1, 0)),
           "all": ((0.0, .15), (0.0, .45), (.1, .05))}

    def _gait(self, stage: kit.Stage, dt: float, moving: bool, c: dict) -> None:
        """Nohy: ukotvené stojí na místě, krok začne podle taktu chůze a skončí došlapem s ohlasem. Skok, dupnutí,
        pokleknutí a bezvládné nohy (pád) mají vlastní vedení."""
        S = self.style
        duty, period = S["duty"], S["stride_time"] * self.tempo
        stride = 2.0 * self.step_len
        speed = self.vel.length
        tol = 0.16 * self.step_len
        free, kneel, stomp = c["legs_free"], c["kneel"], c["stomp"]
        need = moving
        for leg in self.legs:
            if not leg["planted"] or (self._home(leg) - leg["pos"]).xy.length > tol:
                need = True
        rate = max(speed / stride, (0.85 / period) if need else 0.0)
        if moving and not self._was_moving and all(leg["planted"] for leg in self.legs):
            self.phase = duty + min(leg["phase"] for leg in self.legs)      # rozejití: první noha vykročí hned
        self._was_moving = moving
        self.phase += rate * dt
        fwd = self._fwd()
        lead = speed * duty / (2.0 * max(rate, 0.3 / period))
        reach_far = self.step_len * 1.25
        hurry = self._knock.length > 0.08
        landed = set()
        for k, leg in enumerate(self.legs):
            home = self._home(leg)
            if free > 0.02:                                           # bezvládná noha: dál ji vede tělo (viz _solve_leg)
                if "free0" not in leg:
                    leg["free0"] = Vector(leg.get("end", leg["pos"]))
                leg["free"], leg["planted"] = free, False
                continue
            if leg.pop("free", None) is not None:
                leg.pop("free0", None)
                leg["pos"] = Vector((leg["pos"].x, leg["pos"].y, self.ground + leg["ankle"]))
                leg["planted"] = True
            pin = self._pins.get(k)
            if pin is not None:                                       # noha opřená o zadaný bod (stěna, šikmina): vede ji scéna
                spot = pin[0] + pin[1] * leg["ankle"]
                still = leg.get("pinned") is not None and (spot - leg["pos"]).length < 1e-4      # přehmatává, nebo už stojí
                leg["pos"], leg["planted"], leg["s"], leg["pinned"] = spot, still, 0.0, pin[1]
                continue
            if leg.pop("pinned", None) is not None:
                leg["planted"], leg["s"], leg["p0"], leg["yaw0"], leg["dur"], leg["lift"] = False, 0.0, leg["pos"].copy(), self.heading, 0.3, 0.8
            claw = clamp(c["claw"], 0.0, 1.2) if leg["claw"] else 0.0
            if claw > 0.01:                                           # přední nohy jako hrozící kosy: zdvihnou se před hlavu
                if "claw0" not in leg:
                    leg["claw0"] = leg["pos"] - self.pos
                low = c["claw_fwd"]                                   # 0 = rozepjaté nad hlavou, 1 = zaseknuté do země vpředu
                up = self.pos + self._fwd() * ((0.40 + 0.12 * low) * leg["len"]) + self._left() * (leg["home"][1] * (1.15 - 0.4 * low)) \
                    + UP * (self.ground + leg["ankle"] * low + (1.0 - low) * (1.12 * leg["len"] + 0.05 * noise(self._time * 2.1, self.seed + k) * leg["len"] + c["shift_u"] * self.u)) \
                    + self._fwd() * (c["shift_f"] * self.u)
                leg["pos"], leg["planted"], leg["s"] = (self.pos + leg["claw0"]).lerp(up, claw), False, 0.5
                continue
            if leg.pop("claw0", None) is not None:                    # došlap zpátky na zem
                leg["planted"], leg["s"], leg["p0"], leg["yaw0"], leg["dur"], leg["lift"] = False, 0.55, leg["pos"].copy(), self.heading, 0.3, 0.0
            if c["air"] > 0.5 or c["air_" + leg["group"]] > 0.5:      # ve vzduchu: nohy pokrčené, k dopadu se natahují
                if not leg.get("air"):
                    leg["leave"] = (self._time if c["air"] > 0.5 else -9.0, leg["pos"] - self.pos)      # příchod vzduchem nemá odkud
                leg["planted"], leg["air"] = False, True
                pose = clamp(c["air_pose"], -1.0, 1.0)
                a, b, d = self.AIR[leg["group"]]
                lo, hi, w = (a, b, pose + 1.0) if pose < 0 else (b, d, pose)
                reach, tuck = lo[0] + (hi[0] - lo[0]) * w, lo[1] + (hi[1] - lo[1]) * w
                pos = home + UP * (c["shift_u"] * self.u + tuck * leg["len"]) + fwd * (c["shift_f"] * self.u + reach * self.step_len)
                pos.z = max(pos.z, self.ground + leg["ankle"])
                w = (self._time - leg["leave"][0]) / S["leave"] if S.get("leave") else 1.0      # dlouhé nohy se od země odlepí plynule
                if w < 1.0:
                    pos = (self.pos + leg["leave"][1]).lerp(pos, ease(w, "inout"))
                leg["pos"], leg["yaw"], leg["s"] = pos, self.heading, 0.0
                continue
            if leg.pop("air", False):                                 # dopad ze skoku: rána za každou dvojici nohou
                leg["pos"], leg["planted"], leg["yaw"] = Vector((leg["pos"].x, leg["pos"].y, self.ground + leg["ankle"])), True, self.heading
                if len(self.legs) > 4 and self._time - self._stepped <= 0.1:
                    continue                                          # dopad už ohlásil úder akce
                if leg["group"] not in landed:
                    landed.add(leg["group"])
                    part = 0.6 if self.quad else 1.0
                    stage.emit("step", pos=Vector((leg["pos"].x, leg["pos"].y, self.ground)), strength=round(1.4 * S["mass"] * part, 3),
                               actor=self.tag, heavy=True, surface=self.surface, landing=True)
                    self.bounce.v -= 0.5 * self.u * 30 * part
                    self._shakes.append((self._time, 0.8 * S["mass"] * part))
                continue
            if (stomp > 0.001 or c["stomp_fwd"] > 0.001) and k == self._stomp_leg:   # dupnutí: vysoko a vpřed na úderný bod
                if not leg.get("scripted"):
                    spot = Vector((leg["pos"].x, leg["pos"].y, self.ground + leg["ankle"]))
                    leg["planted"], leg["p0"], leg["p1"], leg["scripted"] = False, spot, self._stomp_spot(leg, spot), True
                leg["pos"] = leg["p0"].lerp(leg["p1"], clamp(c["stomp_fwd"])) + UP * (stomp * S.get("stomp_lift", 20) * self.u)
                leg["s"] = 0.5 * min(1.0, stomp)
                continue
            if leg.pop("scripted", False):
                leg["pos"], leg["planted"], leg["s"] = leg["p1"].copy(), True, 0.0      # ránu ohlásí akce (impact)
                continue
            if kneel > 0.001 and len(self.legs) == 2:                 # pokleknutí: jedna noha vykročí, druhá sjede vzad na koleno
                if "kneel0" not in leg:
                    leg["kneel0"] = Vector(leg["pos"])
                if k == self._kneel_leg:                              # nejdřív dosedne přední chodidlo, pak zadní couvne po špičce
                    w = clamp((kneel - 0.32) / 0.38)
                    pos = leg["kneel0"] - fwd * (0.95 * leg["l2"] * ease(w, "inout")) + UP * (0.10 * leg["l1"] * math.sin(math.pi * w))
                    leg["toe"] = 62.0 * ease(clamp((kneel - 0.32) / 0.68), "inout")
                else:
                    w = clamp(kneel / 0.32)
                    pos = leg["kneel0"] + fwd * (0.45 * leg["l1"] * ease(w, "inout")) + UP * (0.22 * leg["l1"] * math.sin(math.pi * w))
                    if w >= 1.0 and not leg.get("knelt_down"):
                        leg["knelt_down"] = True
                        self._step_event(stage, leg, 0.5)
                leg["pos"], leg["planted"], leg["knelt"], leg["s"] = pos, not 0.0 < w < 1.0, True, 0.0
                continue
            if leg.pop("knelt", False):
                leg.pop("kneel0", None)
                leg.pop("knelt_down", None)
                leg["toe"], leg["planted"] = 0.0, True
            if leg["planted"]:
                if self._no_steps:
                    continue
                offset = (home - leg["pos"]).xy.length
                u = (self.phase - leg["phase"]) % 1.0                 # noha s vyšší fází vykročí později
                window = duty <= u < duty + 0.6 * (1.0 - duty)
                hip = self.parts[leg["a"]].matrix.translation               # z minulého snímku: stačí na odhad dosahu
                far = self._ticked and (hip - leg["pos"]).xy.length > 0.9 * leg["len"]
                if (window and (moving or offset > tol)) or offset > reach_far or far:
                    leg["planted"], leg["s"], leg["p0"], leg["yaw0"] = False, 0.0, leg["pos"].copy(), leg["yaw"]
                    leg["dur"] = clamp((1.0 - duty) / max(rate, 1e-3), 0.16, 0.6 * period)
                    if (offset > reach_far or far) and not window:
                        leg["dur"] = min(leg["dur"], 0.22 * self.tempo)
                    if hurry:                                             # po zásahu jen rychlý úkrok, žádné přešlapování
                        leg["dur"] = min(leg["dur"], 0.17)
                    leg["lift"] = clamp(0.45 + 0.55 * (offset + lead) / self.step_len, 0.4, 1.15)
                    if S["limp"] and k == 0:                              # kulhavá noha: pomalejší, nízký a kratší krok
                        leg["dur"] *= 1.0 + S["limp"]
                        leg["lift"] *= 1.0 - 0.6 * S["limp"]
                continue
            leg["s"] += dt / leg["dur"]
            s = min(1.0, leg["s"])
            remain = (1.0 - s) * leg["dur"]
            ahead = self._home(leg, self.pos + self.vel * remain, self.heading + self.omega * remain) \
                + fwd * (lead * (1.0 - (S["limp"] if k == 0 else 0.0)))
            w = ease(s, "sine")
            pos = leg["p0"].lerp(ahead, w)
            pos.z = self.ground + leg["ankle"] + S["lift"] * self.u * leg["lift"] * _stride(s)
            leg["pos"] = pos
            leg["yaw"] = leg["yaw0"] + _wrap(self.heading - leg["yaw0"]) * w
            if leg["s"] >= 1.0:
                leg["pos"] = Vector((ahead.x, ahead.y, self.ground + leg["ankle"]))
                leg["planted"], leg["s"], leg["yaw"] = True, 0.0, self.heading
                self._step_event(stage, leg, 0.55 + 0.45 * min(1.0, speed / max(1e-3, stride / period)))

    def _stomp_spot(self, leg: dict, spot: Vector) -> Vector:
        """Kam dupnutí dopadne: na úderný bod (o kus k vlastní straně), nejdál však, kam noha s krokem těla dosáhne."""
        fwd = self._fwd()
        if self._attack is None or self.strike is None or self._attack.get("effector") != "foot":
            return spot + fwd * (3.0 * self.u)
        aim = Vector((self.strike.x, self.strike.y, spot.z)) + self._left() * (leg["home"][1] * 0.5)
        to = aim - spot
        far = 1.5 * self.step_len + self._advance
        return spot + (to.normalized() * min(to.length, far) if to.length > 1e-4 else fwd * 0.0)

    def _step_event(self, stage: kit.Stage, leg: dict, strength: float) -> None:
        mass = self.style["mass"]
        spot = Vector((leg["pos"].x, leg["pos"].y, self.ground))
        if len(self.legs) <= 4 or self._time - self._stepped > 0.36:   # šest nohou drobí: slyšet je jedna rána za trojici
            self._stepped = self._time
            stage.emit("step", pos=spot, strength=round(strength * mass, 3), actor=self.tag, heavy=mass >= 0.7, surface=self.surface)
        kick = strength * (0.5 + 0.5 * mass) * self.u * self.style["dip"]
        self.bounce.v -= kick * 6.0 / max(1, len(self.legs) // 2)     # jen dozvuk; pokles mezi kroky vede _pose plynule
        if mass >= 1.0:
            self._shakes.append((self._time, 0.22 * strength * mass))

    # ---------------------------------------------------------------------------------------------- akce
    def _act(self, name: str, kw: dict) -> dict:
        """Stopy akce: vlastní z rigu (`acts`), jinak společný základ."""
        if name == "attack":
            return copy.deepcopy(self._attack_data(kw.get("style")))
        if name == "stomp":
            return copy.deepcopy(ATTACKS["stomp"])
        if name == "arrive":
            style = kw.get("style", self.style["arrive"])
            own = self.acts.get("arrive")
            return copy.deepcopy(own) if isinstance(own, dict) and "style" not in kw else _arrive(style)
        own = self.acts.get(name)
        if callable(own):                                               # akce s vlastními parametry (časy, hlava, strana…): funkce v rigs.py
            code = own.__code__
            return own(**{key_: kw.pop(key_) for key_ in code.co_varnames[:code.co_argcount] if key_ in kw})
        if isinstance(own, dict):
            return copy.deepcopy(own)
        if name == "roar":
            return _roar()
        if name == "hit":
            return _hit()
        if name == "fall":
            return _fall(self.move, len(self.legs))
        if name == "kneel":
            return _kneel()
        raise KeyError(f"Bytost {self.tag} nezná akci {name!r}.")

    def _start(self, stage: kit.Stage, t: float, name: str, args, kw) -> None:
        tempo = self.tempo * kw.pop("tempo", 1.0)
        S = self.style
        if name in ("walk_to", "move_to"):
            self.goal = Vector(args[0])
            self.goal_speed = kw.get("speed", 1.0)
            self._walking_goal = True
            if "facing" in kw:
                self.goal_facing = math.radians(kw["facing"])
            elif self.move == "walk":
                self.goal_facing = None
            return
        if name == "turn_to":
            self.look_at(args[0])
            return
        if name == "idle":
            for act in self._active:
                act.fade = act.fade or (t, 0.5)
            return
        if name == "rise":
            for act in self._active:
                if act.hold:
                    act.fade = (t, kw.get("time", 1.4) * self.tempo)
            self.action, self._no_steps = "rise", False
            return
        if name == "dissolve":
            self._dissolve = t
            self._dissolve_len = kw.get("time", 1.8)
            self.action = "dissolve"
            stage.emit("dissolve", pos=self.center(), strength=1.0, actor=self.tag)
            return
        data = self._act(name, kw)
        if data.get("real"):                                            # časy akce jsou skutečné vteřiny filmu, hmotnost je nenatahuje
            tempo = 1.0
        mirror = 1.0
        if name == "arrive":
            self._hidden_until = None
            self.visible = True
            if "at" in kw:
                self.place(kw["at"], kw.get("facing"))
            self._snap()                                                # objeví se rovnou v póze příchodu, nic nedobíhá
        elif name in ("attack", "stomp"):
            if args:
                self.target = Vector(args[0])
                self.look_at(self.target)
            self._attack = data
            self._aim(kw)
            if data.get("effector") == "foot" or "stomp" in data["tracks"]:
                if not self.legs:
                    raise KeyError(f"Bytost {self.tag} nemá nohy na dupnutí.")
                self._stomp_leg = kw.get("leg", len(self.legs) - 1)
                mirror = float(self.legs[self._stomp_leg]["side"]) or 1.0
        elif name == "hit":
            source = Vector(kw["source"]) if "source" in kw else None
            away = (self.pos - Vector((source.x, source.y, 0))).normalized() if source is not None else -self._fwd()
            self._knock = away * (kw.get("push", data.get("push", 0.035 if self.quad else 0.3)) * (1.3 - 0.4 * S["mass"]) * 9.0 * self.scale)
        elif name == "fall":
            mirror = float(kw.get("side", data.get("side", 1)))
            self._kneel_leg = kw.get("leg", data.get("leg", 0))
            self.goal = Vector((self.pos.x, self.pos.y, self.ground))       # kdo padá, nikam už nejde ani nepřešlapuje
            self._walking_goal, self._no_steps, self._knock = False, True, Vector((0, 0, 0))
        elif name == "kneel":
            self._kneel_leg = kw.get("leg", 0)
        if mirror != 1.0:                                               # akce na druhou stranu: převrátí se stranové stopy
            for track_name in ("roll", "shift_l", "twist", "yaw"):
                if track_name in data["tracks"]:
                    data["tracks"][track_name] = [(p[0], p[1] * mirror, *p[2:]) for p in data["tracks"][track_name]]
        for act in self._active:                                        # nová akce plynule přebírá tělo
            if not act.hold and act.fade is None and name != "hit":
                act.fade = (t, data.get("blend", 0.28))
            if act.hold and (data.get("hold") or name == "arrive"):
                act.fade = act.fade or (t, data.get("blend", 0.5))
        self._active.append(_Action(name, data, t, tempo, args, kw))
        self.action = name

    def _aim(self, kw: dict) -> None:
        """Úderný bod útoku: kousek před cílem (ať úder neprojde hrdinou), u úderů do země na zemi."""
        data = self._attack
        if self.target is None:
            self.target = self.pos + self._fwd() * (self.reach + self.style["gap"]) + UP * (self.ground + 1.2)
        away = Vector((self.pos.x - self.target.x, self.pos.y - self.target.y, 0.0))
        away = away.normalized() if away.length > 1e-4 else -self._fwd()
        gap = kw.get("gap", data.get("gap", self.style["gap"]))
        self.strike = self.target.copy() if data.get("effector") == "target" else self.target + away * gap
        self._assist, self._assist_was = Vector((0, 0, 0)), 0.0
        if data.get("offset"):                                          # úder jednou paží: bod leží před jejím ramenem, ne v ose těla
            self.strike += Vector((away.y, -away.x, 0.0)) * (data["offset"] * self.u)
        if data.get("aim") == "ground":
            self.strike.z = self.ground
        effector = data.get("effector", "hand")
        self._reach_arms = set()
        if effector == "hand":
            self._reach_arms = {data["arm"]} if "arm" in data else set(range(len(self.arms)))
        elif effector == "tool":
            self._reach_arms = {n for n, a in enumerate(self.arms) if a["tool"] is not None and self.parts[a["tool"]].bone is not None}
        advance = data.get("advance", 0.0)
        if advance == "auto":                                           # skok doletí tak daleko, aby úder vyšel na cíl
            flat = Vector((self.strike.x - self.pos.x, self.strike.y - self.pos.y, 0.0))
            advance = max(0.0, flat.length / self.u - data.get("range", 0.0))
        self._advance = advance * self.u

    def _events(self, stage: kit.Stage, t: float) -> None:
        for act in self._active:
            while act.fired < len(act.events) and act.tau(t) >= act.events[act.fired][0]:
                _, kind, where, strength = act.events[act.fired][:4]    # pátý prvek = údaje zvuku navíc (druh, délka, velikost)
                act.fired += 1
                spot = self._spot(where)
                info = {"actor": self.tag}
                if kind == "roar":
                    info["size"], info["creature"] = act.kw.get("size", self.style["roar"]), self.style["voice"]
                info.update(*act.events[act.fired - 1][4:])
                if kind == "impact" and act.name in ("attack", "stomp") and act.fired == 1 + next(k for k, e in enumerate(act.events) if e[1] == "impact"):
                    self._contact = t
                if kind == "impact" and act.name == "attack" and where.rstrip("0123456789") in ("hand", "tool", "lead", "mouth", "chain"):
                    hit = {int(where[-1])} if where[-1].isdigit() else set(self._reach_arms)       # hand1 = ráz jen do druhé ruky
                    self._ray = (t, strength * self.style["recoil"] * act.data.get("recoil", 1.0), hit)
                if kind == "impact":
                    info["heavy"], self._stepped = self.style["mass"] >= 0.7, self._time
                    info["surface"] = self.surface
                    where = where.rstrip("0123456789")
                    if where in ("hand", "foot", "body", "tool"):
                        spot.z = max(self.ground, min(spot.z, self.ground + 0.3)) if where != "tool" else spot.z
                    if where in ("hand", "body", "foot", "head", "tool"):
                        self._shakes.append((t, strength * (0.5 + 0.5 * self.style["mass"])))
                stage.emit(kind, pos=spot, strength=round(strength * (0.6 + 0.4 * self.style["mass"]), 3), **info)

    def _effector(self, where: str) -> Vector:
        """Čím útok zasahuje (bod ve světě)."""
        if where == "lead":
            return self.mouth(next((k for k, h in enumerate(self.heads) if h["lead"]), 0))
        if where == "mouth":
            return self.mouth(0)
        if where == "hand" and self.arms:
            hands = [self.hand(n) for n in (self._reach_arms or range(len(self.arms)))]
            return hands[0] if len(hands) == 1 else sum(hands, Vector((0, 0, 0))) / len(hands)
        if where == "tool" and self.arms:
            k = next((k for k, a in enumerate(self.arms) if a["tool"] is not None and self.parts[a["tool"]].bone is not None), 0)
            return self.tool(k)
        if where == "foot":
            return self.foot(self._stomp_leg)
        if where == "target" and self.strike is not None:
            return self.strike.copy()
        if where == "chain":
            held = [ch for ch in self.chains if ch.get("hand")]
            part = self.parts[next((ch for ch in held if ch["hand"] == (self._attack or {}).get("chain")), held[0])["idx"][-1]]
            return part.matrix @ part.bone
        if where == "book" and self.floaters:
            return self.parts[self.floaters[(self._attack or {}).get("throw", 0)]["i"]].matrix.translation.copy()
        return self.center()

    def _spot(self, where: str) -> Vector:
        if where == "head":
            return self.head(0)
        if where == "target" and self.target is not None:
            return self.target.copy()
        if where[:-1] in ("water_at", "head", "hand", "tool", "foot") and where[-1].isdigit():   # head1 = druhá hlava, water_at1 = hladina nad ní
            return getattr(self, where[:-1])(int(where[-1]))
        if where.startswith("seat"):                                    # kámen, který se zasouvá do výřezu
            return self.parts[self.floaters[int(where[-1])]["i"]].matrix.translation.copy()
        if where in ("mouth", "lead", "hand", "tool", "foot", "book", "chain"):
            return self._effector(where)
        return self.center()

    def _controls(self, t: float, delay: float = 0.0) -> defaultdict:
        c = defaultdict(float)
        for act in self._active:
            tau = act.tau(t, delay)
            if tau < 0:
                tau = 0.0 if act.name in ("arrive", "fall", "kneel") else -1.0
            if tau < 0:
                continue
            w = act.weight(t)
            for name, points in act.tracks.items():
                if name != "surge":
                    c[name] += act.read(tau, points) * w
        for name, value in self._manual.items():
            c[name] += value
        return c

    def _surge(self, t: float) -> None:
        """Posun těla během akce (krok k cíli, doskok): přičítá se k poloze natrvalo, cíl chůze jde s ním."""
        for act in self._active:
            points = act.tracks.get("surge")
            if points is None:
                continue
            now = act.read(max(0.0, act.tau(t)), points)
            step = self._fwd() * ((now - act.surged) * self._advance)
            act.surged = now
            self.pos += step
            if self.goal is not None:
                self.goal = self.goal + step

    # ---------------------------------------------------------------------------------------------- úder
    def _tips(self) -> dict[str, tuple[Vector, float]]:
        """Konce paží nebo zbraní a u dlouhých krků hlavy: (bod vůči středu postavy, délka končetiny)."""
        root, out = Vector((self.pos.x, self.pos.y, self.ground)), {}
        for n, arm in enumerate(self.arms):
            tool = self.parts[arm["tool"]] if arm["tool"] is not None and self.parts[arm["tool"]].bone is not None else None
            long = sum(self.parts[i].bone.length for i in arm["parts"] if self.parts[i].bone is not None) + (tool.bone.length if tool else 0.0)
            out[f"{'tool' if tool else 'hand'}{n}"] = ((self.tool(n) if tool else self.hand(n)) - root, long)
        for n, h in enumerate(self.heads):
            if len(h["neck"]) > 3:
                out[f"head{n}"] = (self.head(n) - root, sum(self.parts[i].bone.length for i in h["neck"]))
        return out

    def _pace(self, dt: float) -> None:
        """Hlídá rychlost švihu: kdyby ruka nebo zbraň v příštím snímku urazila víc než `whip_speed` své délky, hodiny akce se
        o kousek zdrží. Celá akce i s událostmi zpomalí společně, takže zvuk dál sedí na dopad."""
        acts = [a for a in self._active if a.fade is None and not a.hold and a.name not in ("hit", "arrive", "fall")]
        rate = 1.0
        for name, (now, long) in self._tips().items():
            was, speed = self._swing.get(name, (now, 0.0))
            step = (now - was).length / (24.0 * dt) / max(0.2, self._rate)      # kolik by urazila při plné rychlosti akce
            limit = self.style["whip_speed"] * long * (1.0 if self.action in ("attack", "stomp") else 1.15)
            ahead = step + max(0.0, step - speed)                      # zrychluje: příští krok bude ještě delší
            if ahead > limit:
                rate = min(rate, limit / ahead)
            self._swing[name] = (now, step)
        self._rate = clamp(rate, 0.3, 1.0) if acts else 1.0
        for act in acts:
            act.start += (1.0 - self._rate) * dt

    def _recoil(self, late: float = 0.0) -> float:
        """Zpětný ráz po dopadu: vyrazí v prvním snímku a rychle odezní; late = o kolik později dorazí (rameno, trup)."""
        if self._ray is None:
            return 0.0
        x = (self._time - self._ray[0] - late) / (0.13 * self.tempo)
        return self._ray[1] * x * math.exp(1.0 - x) * (1.0 if x < 3.2 else math.exp(3.2 - x)) if x > 0.0 else 0.0

    # ---------------------------------------------------------------------------------------------- výpočet pózy
    def _rot(self, part: _Part) -> Matrix:
        rz = Matrix.Rotation(math.radians(part.yaw), 3, "Z")
        if self.front:
            return rz @ Matrix.Rotation(math.radians(part.pitch), 3, "X") @ Matrix.Rotation(math.radians(part.roll + part.spin), 3, "Y")
        return rz @ Matrix.Rotation(math.radians(part.pitch + part.spin), 3, "Y") @ Matrix.Rotation(math.radians(-part.roll), 3, "X")

    def _local(self, i: int) -> Matrix:
        part = self.parts[i]
        rot = self._rot(part)
        if part.kind == "tool":                                         # zbraň drží směr, i když se paže točí
            arm = next(a for a in self.arms if a["tool"] == i)
            undo = Quaternion()
            for j in arm["parts"]:
                undo = undo @ self._rot(self.parts[j]).to_quaternion()
            rot = Quaternion().slerp(undo.inverted(), clamp(arm["upright"])).to_matrix() @ rot
        m = Matrix.Translation(part.rest + part.off) @ rot.to_4x4()
        if part.size != Vector((1, 1, 1)):
            m = m @ Matrix.Diagonal((*part.size, 1.0))
        return m

    def _path(self, i: int) -> Matrix:
        """Matice dílu jen z kloubů nad ním (pro paže a boky před hlavním průchodem)."""
        chain = []
        while i is not None:
            chain.append(i)
            i = self.parts[i].parent
        m = self._matrix_root.copy()
        for j in reversed(chain):
            m = m @ self._local(j)
        return m

    def _pose(self, t: float, dt: float, c: dict, moving: bool) -> None:
        """Rozdělí ovládací hodnoty (akce + klid + chůze) do kloubů.

        Stopy: tělo shift_f/l/u (px), crouch, lean (předklon, dělí se s hrudí), pitch/roll/twist/yaw (celé tělo),
        arch (hřbet), squash, stretch, floor (0..1 klesne na zem), sink, tremble, calm; nohy stomp, stomp_fwd, kneel,
        legs_free, legs_fold, legs_twitch, air, air_fore/hind/all, air_pose, surge; paže arm_raise, arm_swing, elbow,
        elbow_swing, elbow_open, wrist, palm, reach (dosáhne na úderný bod), shrug,
        brace (0..1 ruka se opře o zem; kam, řekne akce slovníkem brace={strana: (vpřed, do strany)}), on_knee (ruka na koleno přední nohy),
        grip (0 sevřená, 1 otevřená dlaň), whip (0..1 řetěz v ruce poslouchá paži) a lash (0 rozmach za hlavou, 1 šleh na úderný bod);
        zbraň tool, tool_roll, aim, tool_drop, held_drop; hlavy
        head_pitch/yaw/roll/fwd/up, jaw, lead_* (jen hlavní hlava), coil, curl, droop, dive (1 = hlava pod hladinou), smear, fan (rozestup hlav do stran); držená věc held_free,
        held_fwd, held_up; kniha grab, throw; ostatní glow, flash,
        claw (hrozící přední nohy 0..1), claw_fwd (sek vpřed), buzz (bzukot křídel), wing_fold (složená podél těla),
        scatter, flare, slump, wing, tail, limp, drop, throw, crumble, assemble a stopy z rigu (grown = díl vyroste,
        dock = létající kámen dosedne do výřezu). Přípona #1 / #-1 = jen paže té strany,
        @0 / @1… = jen ta hlava."""
        S, u, e = self.style, self.u, self.energy
        seed = self.seed
        calm = clamp(1.0 - c["calm"])
        e *= calm
        body = self.parts[self.body]
        phase = t * TAU / (S["breath"] * self.tempo) + seed
        breath = (math.sin(phase) + 0.28 * math.sin(2.0 * phase + 0.9)) * e      # nádech rychlejší než výdech
        tremble = c["tremble"]
        shake = Vector((noise(t * 21, seed + 1), noise(t * 23, seed + 2), noise(t * 19, seed + 3))) * tremble
        # --- tělo: dech, přenášení váhy, chůze, akce
        sway, idle = S["sway"], S["idle"]
        weight_l = (noise(t * 0.23, seed + 5) * 1.3 + math.sin(t * TAU / (7.0 * self.tempo) + seed * 1.7) * 0.8 * idle) * sway * e
        gait_l = gait_roll = 0.0
        lifts = {"fore": 0.0, "hind": 0.0, "all": 0.0}
        for leg in self.legs:
            if not leg["planted"] and not leg.get("air") and not leg.get("scripted") and not leg.get("free") and not leg.get("knelt"):
                lift = math.sin(math.pi * min(1.0, leg["s"]))
                side = 1.0 if leg["home"][1] >= 0 else -1.0
                gait_l -= side * sway * lift
                gait_roll += side * 2.2 * lift * (1.0 if len(self.legs) <= 2 else 0.45)
                lifts[leg["group"]] = max(lifts[leg["group"]], lift)
        if len(self.legs) > 2:
            gait_l *= 0.35
        self._lift = max(lifts.values())
        heave = S["heave"] * u * self._walk_w                        # mezi kroky tělo klesá, nad stojnou nohou je nejvýš
        tilt = 0.0
        if self.quad:                                                 # čtyřnožec: zvlášť plece a kyčle → hřbet se houpe
            dip_f, dip_h = heave * (1.0 - lifts["fore"]), heave * (1.0 - lifts["hind"])
            down, tilt = 0.5 * (dip_f + dip_h), (dip_f - dip_h) / u * 1.1
        else:
            down = heave * (1.0 - self._lift)
        self.bounce.step(-down, dt)
        self.nod.step(tilt, dt)
        stride = {-1: 0.0, 1: 0.0}                                      # jak daleko vpředu má která strana nohu
        if self.legs and self.arms:
            fwd = self._fwd()
            for leg in self.legs:
                stride[leg["side"]] += clamp((leg["pos"] - self._home(leg)).dot(fwd) / self.step_len, -1, 1)
        hips = (stride[-1] - stride[1]) * 3.5                            # pravá noha vpředu = boky doleva
        body.off = self._c(c["shift_f"] * u + shake.x * 0.9 * u, (c["shift_l"] + weight_l + gait_l) * u + shake.y * 0.9 * u,
                           (c["shift_u"] - c["crouch"] * S["crouch"] + breath * 0.7) * u - self.stance + self.bounce.x)
        k = 0.6 if self.chest is not None else 0.0
        jar = self._recoil(0.08)                                        # ráz úderu dojde do trupu jako poslední
        if jar:
            c["lean"] -= 7.0 * jar
            c["head_pitch"] += 9.0 * self._recoil(0.12)
            c["crouch"] += 0.12 * jar
        lean = c["lean"] * (1 - k) + (2.5 * self.walk_speed / max(0.3, self.step_len * 2) if moving else 0.0)
        if not self.quad:
            lean += self._walk_w * (2.0 * self._lift - 1.0) * -1.2      # v došlapu se trup lehce předkloní
        body.roll += c["roll"] + gait_roll + noise(t * 0.19, seed + 6) * 1.0 * e - weight_l * 0.5
        body.yaw += c["twist"] * (1 - k) + c["yaw"] + hips
        if self.move != "walk":
            hover = S["hover"] + S["bob"] * (math.sin(t * TAU / (2.6 * self.tempo) + seed) * 0.6 + noise(t * 0.5, seed + 8) * 0.4) * e
            sink = c["sink"] * (S["hover"] + self.style.get("sink", 16))
            body.off += UP * ((hover * (1.0 - clamp(c["floor"])) - sink) * u)
            tilt_v = self.tilt.x
            lean = clamp(lean + clamp(tilt_v.x * 3.0, -14, 14) + clamp(self.vel.dot(self._fwd()) * 5.0, -8, 10), -S["tilt"], S["tilt"])
            body.roll += clamp(-tilt_v.y * 3.0, -12, 12)
        body.pitch += lean + c["pitch"]
        if self.move != "walk" or S["squashy"]:
            squash = c["squash"] + (0.035 * breath if self.move == "slither" else 0.0)
            if self.move == "slither" and self.vel.length > 0.05:
                squash += 0.11 * math.cos(TAU * (self.phase % 1.0))
            body.size = Vector((1 + squash * 0.6, 1 + squash * 0.6, 1 - squash))
        if c["assist"] > 0.001:                                         # úder: tělo dorovná, co končetině k cíli chybí
            body.off += self._assist * clamp(c["assist"])
        else:
            self._assist = Vector((0, 0, 0))
        if c["floor"] > 0.001:                                          # pád: kloub těla klesne až k zemi
            body.off.z += (self.floor_h - body.pivot.z - body.off.z) * clamp(c["floor"], 0.0, 1.2)
        if self.chest is not None:
            chest = self.parts[self.chest]
            chest.pitch += c["lean"] * k + breath * 1.3
            chest.yaw += c["twist"] * k - hips * 1.7 + noise(t * 0.17, seed + 7) * 2.5 * e
            chest.size = Vector((1 + 0.02 * breath, 1 + 0.05 * breath, 1 + 0.02 * breath))
        if self.spine:                                                  # čtyřnožec: hřbet se prohýbá a houpe s kroky
            hind, fore = self.parts[self.spine[0]], self.parts[self.spine[1]]
            grow = c["stretch"]
            hind.pitch += -c["arch"] * 0.6 - breath * 0.6 + self.nod.x * 0.55
            fore.pitch += c["arch"] * 0.6 + breath * 0.8 + c["lean"] * 0.3 + self.nod.x * 0.55
            fore.size = Vector((1 + grow, 1 + 0.06 * breath, 1 + 0.025 * breath - 0.4 * grow))
            hind.size = Vector((1 + grow, 1, 1 - 0.4 * grow))
            fore.yaw += c["twist"] * 0.5
        for name, control in self.spec.get("grown", {}).items():         # díl, který v klidu není vidět a stopa ho rozevře
            size = c[control] if c[control] > 0.002 else 0.0
            self.parts[self.index[name]].size = Vector((size, 1.0 if size else 0.0, size))
            self.parts[self.index[name]].off = self._c(c[f"{control}_fwd"] * u, 0.0, c[f"{control}_up"] * u)
        for n, i in enumerate(self.shoulders):
            self.parts[i].off = UP * ((c["shrug"] + breath * 0.9) * u)
            self.parts[i].roll += (1 if n else -1) * (c["shrug"] * 1.5 - breath * 1.2)
        for side in stride:                                             # předloktí jde za ramenem: kyv paže dobíhá o kus později
            self._drag[side] += (stride[side] - self._drag[side]) * min(1.0, dt * 3.4 / self.tempo)
        # --- paže (odchylky od klidu: raise = upažení, swing = předpažení, elbow = loket)
        ahead = self._controls(t, -0.2 * self.tempo) if self._active else None      # co se stane za chvíli (prsty se otevřou předem)
        for n, arm in enumerate(self.arms):
            ca = self._controls(t, 0.035 * n) if self._active else c
            side = arm["side"]
            get = lambda name: ca[name] + ca[f"{name}#{side}"]
            sway_a = noise(t * 0.31, seed + 20 + n) * 2.5 * e
            upper = self.parts[arm["parts"][0]]
            upper.roll += -side * (get("arm_raise") + S["hang"] + breath * 2.2 + sway_a)
            upper.pitch += -get("arm_swing") + noise(t * 0.27, seed + 30 + n) * 2.0 * e + stride[side] * 11.0
            if len(arm["parts"]) > 1:
                fore = self.parts[arm["parts"][1]]
                fore.roll += -side * (get("elbow") + sway_a * 0.6)
                fore.pitch += -get("elbow_swing") - max(0.0, -self._drag[side]) * 9.0 + (self._drag[side] - stride[side]) * 9.0
                fore.yaw += side * get("elbow_open")                     # předloktí ven od těla (rozpřažení)
            if len(arm["parts"]) > 2:
                self.parts[arm["parts"][2]].roll += -side * get("elbow") * 0.3
                self.parts[arm["parts"][2]].pitch += -get("wrist")        # zápěstí: + dlaň vzhůru
                self.parts[arm["parts"][2]].yaw += side * get("palm")          # přetočení dlaně kolem předloktí (180 = dlaní nahoru)
            grip = get("grip") + arm["open"]
            if self._ray is not None and (n in self._ray[2]):            # ráz jde z ruky do lokte a ramene, sevření po něm povolí
                fore = self.parts[arm["parts"][min(1, len(arm["parts"]) - 1)]]
                fore.pitch -= 9.0 * self._recoil()
                upper.pitch -= 6.0 * self._recoil(0.04)
                self.parts[self.shoulders[n]].roll += side * 3.0 * self._recoil(0.05) if len(self.shoulders) > n else 0.0
                if arm["tool"] is None:
                    since = (t - self._ray[0]) / self.tempo
                    grip += 0.4 * clamp(since / 0.12) * clamp((1.3 - since) / 0.6)
            loosen = max(ahead["held_drop"], ahead["tool_drop"], ahead[f"tool_drop#{side}"]) if ahead is not None else 0.0
            if arm["tool"] is None and not any(n in item["arms"] for item in self.held):
                loosen = 0.0
            grip = max(grip, 0.9 * ease(clamp(loosen / 0.12), "inout"))    # prsty se rozevřou dřív, než věc začne padat
            for i, open_yaw, open_pitch in arm["grip"]:                  # prsty: 0 = sevřené jako v modelu, 1 = otevřená dlaň
                self.parts[i].yaw += side * open_yaw * grip
                self.parts[i].pitch += open_pitch * grip
            arm["reach"] = clamp(ca["reach"] * (n in self._reach_arms) + ca[f"reach#{side}"])
            arm["brace"], arm["on_knee"] = clamp(get("brace")), clamp(get("on_knee"))
            if arm["brace"] <= 0.001:
                arm.pop("brace_at", None)
            if arm["tool"] is not None:
                tool = self.parts[arm["tool"]]
                tool.pitch += get("tool")
                tool.roll += get("tool_roll") - side * noise(t * 0.4, seed + 40 + n) * 1.5 * e
                arm["drop"] = clamp(ca["tool_drop"] + ca[f"tool_drop#{side}"], 0.0, 1.2)
        # --- hlavy: každá sleduje cíl po svém a občas se podívá jinam
        look_fwd = self._matrix_root.to_3x3()
        busy = 1.0 if any(a.name in ("roar", "attack", "hit", "stomp") for a in self._active) else 0.0
        for n, h in enumerate(self.heads):
            ch = self._controls(t, h["delay"] * self.tempo) if self._active and h["delay"] else c
            get = lambda name: ch[name] + ch[f"{name}@{n}"]
            head = self.parts[h["i"]]
            lead = 1.0 if h["lead"] else 0.0
            want = Vector((0, 0, 0))
            target = self.gaze.get(n, self.watching)
            if target is not None and c["calm"] < 0.99:
                local = look_fwd.inverted() @ (target - head.matrix.translation)
                f, l, up = local.dot(self.fwd_c), local.dot(self.left_c), local.z
                want = Vector((clamp(math.degrees(math.atan2(l, max(f, 0.05))), -42, 42),
                               clamp(-math.degrees(math.atan2(up, max(math.hypot(f, l), 0.05))), -30, 32), 0)) * calm
            if len(self.heads) > 1 and n not in self.gaze:              # víc hlav: jedna hlídá cíl, druhá se rozhlíží
                mind = clamp((0.62 + 0.5 * noise(t * 0.19 + n * 13.7, seed + 53)) * 2.2 - 0.6)
                mind = max(mind, busy)
                own = Vector((noise(t * 0.13 + n * 5.1, seed + 54) * 34 + h["side"] * 10, noise(t * 0.17 + n * 3.3, seed + 55) * 10, 0))
                want = want * mind + own * ((1.0 - mind) * e * idle)
            look = h["look"].step(want, dt)
            glance = Vector((noise(t * 0.35 + n, seed + 50), noise(t * 0.29 + n, seed + 51), noise(t * 0.4 + n * 2.3, seed + 52))) * e
            head.yaw += look.x * 0.85 + glance.x * 5 + get("head_yaw") + shake.x * 3.5 + h["side"] * h["splay"]
            head.pitch += look.y * 0.85 + glance.y * 3.5 + get("head_pitch") + ch["lead_pitch"] * lead + shake.y * 4 - breath * 1.8
            if self.move != "walk":
                head.pitch -= 0.6 * body.pitch                           # kápě a lebka zůstávají vzpřímené, i když se tělo kloní
            head.roll += glance.z * 2.5 + get("head_roll") * (1 if n % 2 == 0 else -1) + shake.z * 2.5 + look.x * 0.12
            h["thrust"] = self._c((get("head_fwd") + ch["lead_fwd"] * lead) * u, (look.x * 0.06 + h["side"] * get("fan")) * u,
                                  (get("head_up") + ch["lead_up"] * lead) * u)
            h["c"] = {"reach": clamp(ch["reach"] * lead + ch[f"reach@{n}"]), "coil": clamp(ch["coil"] * lead + ch[f"coil@{n}"], 0.0, 1.3),
                      "curl": ch["curl"], "dive": ch["dive"] + ch[f"dive@{n}"], "droop": clamp(ch["droop"] * 1.3 - h["delay"]) if ch["droop"] > 0 else clamp(ch[f"droop@{n}"], 0.0, 1.1)}
            smear = ch["smear"] * lead
            if smear > 0.001:                                           # v nejrychlejších snímcích výpadu se hlava protáhne
                head.size = Vector((1 - 0.12 * smear, 1 + 0.55 * smear, 1 - 0.12 * smear)) if self.front else Vector((1 + 0.4 * smear, 1, 1 - 0.1 * smear))
            if not h["neck"]:
                head.off = h["thrust"]
            jaw = clamp(get("jaw") + ch["lead_jaw"] * lead + S["pant"] * (0.6 + 0.4 * math.sin(t * 7 + n)) * e
                        + abs(shake.x) * 0.08, 0, 1.15)
            h["open"] = jaw
            if h["mode"] == "hinge":
                lower = [self.parts[h["jaw"][0]]] + ([self.parts[h["maw"]]] if h["maw"] is not None else [])
                for part, share in zip(lower, (1.0, 0.55)):
                    if self.front:
                        part.pitch = jaw * h["deg"] * share
                    else:
                        part.spin = jaw * h["deg"] * share
            elif h["mode"] == "drop":
                part = self.parts[h["jaw"][0]]
                part.off = self._c(jaw * h["drop"] * 0.3 * u, 0, -jaw * h["drop"] * u)
                part.pitch = -jaw * 8
                if h["maw"] is not None:                                # rudý vnitřek vyplní mezeru mezi hlavou a čelistí
                    self.parts[h["maw"]].off = part.off * 0.5
            elif h["mode"] == "mandibles":
                twitch = S["twitch"] * noise(t * 3.1, seed + 60) * 5 * e
                for m, i in enumerate(h["jaw"]):
                    self.parts[i].spin = (1 if m == 0 else -1) * (jaw * h["deg"] + twitch + 4)
            if h["throat"] is not None:
                self.parts[h["throat"]].size = Vector((1, 1, clamp(jaw * 1.2, 0.05, 1)))
            # mrkání a žhnutí očí
            h["blink"] -= dt
            if h["blink"] < -0.14:
                h["blink"] = 2.2 + 3.5 * rand(int(t * 24) + n * 77, seed + 70)
            lid = 1.0 if h["blink"] > 0 or not S.get("blink", True) else 0.12
            for i in h["eyes"]:
                self.parts[i].size = Vector((1, 1, lid * clamp(1 + (c["glow"] + S["glow"]) * 0.25, 0.3, 1.3)))
        # --- závity těla: po obvodu běží vlna stahů, při plazení silná, v klidu jen znatelná
        if self.coils:
            slide = clamp(self.vel.length / 0.5)
            self._ripple += dt * (0.22 + 0.55 * slide) * calm
            for n, i in enumerate(self.coils):
                a = TAU * (self._ripple - n / len(self.coils))
                part = self.parts[i]
                out = Vector((part.pivot.x, part.pivot.y, 0.0)).normalized()
                swell = (0.7 + 2.6 * slide) * max(0.25, e) if self.move == "slither" else (1.5 + 2.0 * slide) * e
                part.off = (out * (math.sin(a) * swell + 9.0 * c["flare"]) + out.cross(UP) * (math.cos(a) * swell * 1.2)
                            + UP * (max(0.0, math.sin(a)) * 1.5 * slide)) * u
        # --- křídla
        for n, i in enumerate(self.wings):
            wing = self.parts[i]
            side = -1 if n % 2 == 0 else 1
            hind = 0.6 if n > 1 else 1.0                                # druhý pár jde za prvním a méně
            flutter = math.sin(t * 9 + n * 0.4 - 1.1 * (n > 1)) * 2.5 * e * (1.0 + 4.0 * tremble) + noise(t * 1.3, seed + 80 + n) * 3 * e
            flutter += c["buzz"] * 17.0 * math.sin(t * TAU * 9.4 - 1.6 * (n > 1))      # bzukot: křídla kmitají skoro každý snímek
            fold = clamp(c["wing_fold"])                                # složená křídla se zavřou za hřbetem jako motýlí
            wing.spin = -side * (c["wing"] * hind + flutter) * (1.0 - fold) + side * fold * (12.0 if n < 2 else -14.0)
            wing.pitch += -(c["wing"] * 0.5 * hind + flutter * 1.5 + 4) * (1.0 - fold)
            wing.yaw += side * (S["wing_sweep"] + (56.0 if n < 2 else 62.0) * fold)
        # --- doteky se zemí: pokleknutí, pěsti na zemi, boky nesmějí výš, než nohy dosáhnou
        self._matrix_root = self._root()
        loose = clamp(c["legs_free"] + c["floor"])
        if c["kneel"] > 0.001 and len(self.legs) == 2:
            leg = self.legs[self._kneel_leg]
            hip = self._path(leg["a"]).translation.z - self.ground
            body.off.z += (leg["ankle"] + leg["l2"] * 1.03 - hip) * clamp((c["kneel"] - 0.38) / 0.62) ** 1.5 * (1.0 - clamp(c["floor"]))
        if c["touch"] > 0.001 and self.arms:
            low = min((self._path(arm["parts"][-1]) @ (self.parts[arm["parts"][-1]].bone or Vector((0, 0, 0)))).z for arm in self.arms)
            body.off.z -= clamp((low - self.ground) * c["touch"], -0.4 * self.height, 0.5 * self.height)
        if self.legs and loose < 1.0:
            drop, rise, room = 0.0, 0.0, 1e3
            for leg in self.legs:
                if leg.get("knelt") or leg.get("free") or leg.get("air") or leg.get("pinned") is not None or "claw0" in leg:
                    continue
                hip = self._path(leg["a"]).translation
                flat = (hip - leg["pos"]).xy.length
                reach = leg["len"] * 0.955                              # vždy trochu pokrčená: koleno se nepřeklápí
                top_z = math.sqrt(max(1e-6, reach * reach - min(flat, reach * 0.98) ** 2))
                room = min(room, top_z - (hip.z - leg["pos"].z))
                drop = min(drop, room)
                low_z = leg["len"] * S.get("squat", 0.14)                               # ani pod zem
                if "squat" in S:                                        # kolos s krátkýma nohama: pánev nesedne níž, bez skoku
                    rise = max(rise, low_z - (hip.z - self.ground - leg["ankle"]))
                elif leg["planted"] and hip.z - leg["pos"].z < low_z:
                    drop = max(drop, low_z - (hip.z - leg["pos"].z)) if drop >= 0 else drop
            if "squat" in S:                                            # zvednutí nesmí odtrhnout nohu od země; když se natažená
                self._ceil = min(body.off.z + room, self._ceil + 0.45 * self.height * dt)      # noha odlepí, pánev stoupá plynule
                drop = min(rise, self._ceil - body.off.z)
            body.off.z += drop * (1.0 - loose)
        else:
            self._ceil = 1e3

    def _root(self) -> Matrix:
        return Matrix.Translation((self.pos.x, self.pos.y, self.ground)) @ Matrix.Rotation(self.heading + self.view, 4, "Z")

    def _solve(self, stage: kit.Stage, t: float, dt: float, c: dict) -> None:
        """Z póz kloubů spočítá světové matice všech dílů (přímé klouby, nohy, krky, řetězy, levitující díly)."""
        root = self._matrix_root
        done: set[int] = set()
        for i in self.order:
            if i in done:
                continue
            part = self.parts[i]
            if part.kind in ("fk", "tool"):
                parent = root if part.parent is None else self.parts[part.parent].matrix
                part.matrix = parent @ self._local(i)
                if self.style["anchor"] and i in self.coils:            # závity leží, kde leží: trup se naklání a táhne nad nimi
                    body = self.parts[self.body]
                    lying = root @ Matrix.Translation(body.rest + UP * body.off.z) @ self._local(i)
                    k = self.style["anchor"]
                    part.matrix = (Matrix.Translation(part.matrix.translation.lerp(lying.translation, k))
                                   @ part.matrix.to_quaternion().slerp(lying.to_quaternion(), k).to_matrix().to_4x4())
                arm = self._arm_root.get(i)
                if arm is not None:
                    self._solve_arm(arm)
                    done.update(arm["parts"])
                if part.kind == "tool":
                    self._solve_tool(i, c)
            elif part.kind == "leg":
                leg = next(l for l in self.legs if i in l["parts"])
                self._solve_leg(leg, c, t)
                done.update(leg["parts"])
                if leg["foot"] is not None:
                    done.add(leg["foot"])
            elif part.kind == "foot":
                continue                                               # spočítá se s nohou
            elif part.kind == "neck":
                h = next(h for h in self.heads if i in h["neck"] or i == h["i"])
                self._solve_neck(h, t, dt, c)
                done.update(h["neck"])
                done.add(h["i"])
            elif part.kind == "chain":
                ch = next(ch for ch in self.chains if i in ch["idx"])
                self._solve_chain(ch, t, dt, c)
                done.update(ch["idx"])
            elif part.kind == "held":
                item = next(x for x in self.held if x["i"] == i)
                rest_mid, now_mid = Vector((0, 0, 0)), Vector((0, 0, 0))
                for k in item["arms"]:
                    hand = self.parts[self.arms[k]["parts"][-1]]
                    rest_mid += (hand.pivot + (hand.bone or Vector((0, 0, 0)))) / len(item["arms"])
                    now_mid += (hand.matrix @ (hand.bone or Vector((0, 0, 0)))) / len(item["arms"])
                parent = self.parts[part.parent].matrix
                rot = parent.to_3x3()
                spot = now_mid + rot @ (part.pivot - rest_mid)
                spot = spot.lerp(parent @ (part.pivot - self.parts[part.parent].pivot), clamp(c["held_free"]))      # vznáší se sama před hrudí
                spot += self._matrix_root.to_3x3() @ self._c(c["held_fwd"] * self.u, 0.0, c["held_up"] * self.u)
                part.matrix = Matrix.Translation(spot) @ (rot @ self._rot(part)).to_4x4()
                self._drop(part, clamp(c["held_drop"], 0.0, 1.2), 1.0, flat=True)
            elif part.kind == "float":
                f = next(f for f in self.floaters if f["i"] == i)
                self._solve_floater(stage, f, t, dt, c)
            done.add(i)

    def _turn(self, indices, pivot: Vector, q: Quaternion) -> None:
        """Otočí díly kolem bodu ve světě."""
        m = Matrix.Translation(pivot) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pivot)
        for i in indices:
            self.parts[i].matrix = m @ self.parts[i].matrix

    def _solve_arm(self, arm: dict) -> None:
        """Paže: klouby podle stop; `reach` ji navíc dotáhne koncem (pěst, dráp, špička zbraně) na úderný bod."""
        idx = arm["parts"]
        for i in idx[1:]:
            self.parts[i].matrix = self.parts[self.parts[i].parent].matrix @ self._local(i)
        w = arm.get("reach", 0.0)
        if arm.get("brace", 0.0) > 0.001 or arm.get("on_knee", 0.0) > 0.001:
            self._support(arm)
            return
        if w <= 0.001 or self.strike is None:
            arm.pop("sense", None)
            self._rest_hand(idx)
            return
        data = self._attack or {}
        target = self.strike + self._left() * (arm["side"] * data.get("spread", 0.0) * self.u * (len(self._reach_arms) > 1))
        target += self._bounce() if self._ray is not None and arm["n"] in self._ray[2] else Vector((0, 0, 0))
        shoulder = self.parts[idx[0]].matrix.translation.copy()
        last = self.parts[idx[-1]]
        tip = last.matrix @ (last.bone if last.bone is not None else Vector((0, 0, 0)))
        tool = self.parts[arm["tool"]] if arm["tool"] is not None else None
        if tool is not None and tool.bone is not None and data.get("effector") == "tool":
            tip = (last.matrix @ self._local(arm["tool"])) @ tool.bone
        if len(idx) < 2 or tool is not None:                            # jeden kloub: natočí celou paži směrem k bodu
            q = (tip - shoulder).rotation_difference(target - shoulder)
            self._turn(idx, shoulder, Quaternion().slerp(q, w))
            return
        self._stretch_arm(idx, target, w, arm)
        self._rest_hand(idx)

    def _bounce(self) -> Vector:
        """O kolik se ruka, zbraň nebo tlama po dopadu odrazí: od země vzhůru, od cíle zpátky k útočníkovi."""
        if self.strike is None:
            return Vector((0, 0, 0))
        away = Vector((self.pos.x - self.strike.x, self.pos.y - self.strike.y, 0.0))
        away = away.normalized() if away.length > 1e-4 else -self._fwd()
        ground = (self._attack or {}).get("aim") == "ground"
        return (UP * 5.0 + away * 1.5 if ground else UP * 1.5 + away * 6.0) * (self.u * self._recoil())

    def _support(self, arm: dict) -> None:
        """Opora: ruka se položí na zem (brace – bod si při doteku zapamatuje a drží ho) nebo na koleno přední nohy (on_knee)."""
        idx, side = arm["parts"], arm["side"]
        if arm["on_knee"] > 0.001 and self.legs:
            leg = next((l for l in self.legs if l["k"] != self._kneel_leg), self.legs[0])
            knee = self.parts[leg["parts"][1]].matrix.translation
            self._stretch_arm(idx, knee + (self._fwd() * 3.0 + UP * 7.0) * self.u, arm["on_knee"])
        if arm["brace"] <= 0.001:
            return
        if "brace_at" not in arm:
            act = next((a for a in reversed(self._active) if a.data.get("brace")), None)
            f, l = act.data["brace"].get(side, (24.0, 26.0)) if act else (24.0, 26.0)      # vpřed a do strany od středu (px)
            spot = self.pos + self._fwd() * (f * self.u) + self._left() * (-side * l * self.u)
            arm["brace_at"] = Vector((spot.x, spot.y, self.ground + self.spec.get("knuckles", 3.0) * self.u))
        self._stretch_arm(idx, arm["brace_at"], arm["brace"])
        self._rest_hand(idx)

    def _rest_hand(self, idx: list) -> None:
        """Kamenná ruka neprojde zemí: když by klesla pod ni, loket se pokrčí a pěst zůstane ležet na povrchu."""
        high = self.spec.get("knuckles")
        if high is None:
            return
        for _ in range(3):                                              # dlaň je velká: rozhoduje nejnižší kloub ruky
            fist = self.parts[idx[-1]]
            tip = fist.matrix @ fist.bone
            low = min(tip.z, fist.matrix.translation.z) - self.ground - high * self.u
            if low >= -1e-3:
                return
            self._stretch_arm(idx, tip - UP * low, 1.0)

    def _stretch_arm(self, idx: list, target: Vector, w: float, swing: dict | None = None) -> None:
        """Dvoukloubová paže dotáhne konec ruky k cíli (w = jak moc). Při úderu (swing = paže) jde předloktí z nápřahu za hlavou
        stejným směrem jako rameno – kratší cesta zády by v půli švihu přeskočila na druhou stranu."""
        last = self.parts[idx[-1]]
        shoulder = self.parts[idx[0]].matrix.translation.copy()
        tip = last.matrix @ (last.bone if last.bone is not None else Vector((0, 0, 0)))
        elbow = self.parts[idx[1]].matrix.translation.copy()
        l1, l2 = (elbow - shoulder).length, (tip - elbow).length
        to = target - shoulder
        d = clamp(to.length, abs(l1 - l2) + 1e-4, (l1 + l2) * 0.995)
        direction = to.normalized() if to.length > 1e-6 else -UP
        pole = (elbow - shoulder) - direction * (elbow - shoulder).dot(direction)
        if pole.length < 1e-4:
            pole = -UP - direction * (-UP).dot(direction)
        a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
        bend = shoulder + direction * a + pole.normalized() * math.sqrt(max(0.0, l1 * l1 - a * a))
        q1 = Quaternion().slerp((elbow - shoulder).rotation_difference(bend - shoulder), w)
        self._turn(idx, shoulder, q1)
        elbow = self.parts[idx[1]].matrix.translation.copy()
        tip = last.matrix @ (last.bone if last.bone is not None else Vector((0, 0, 0)))
        turn = (tip - elbow).rotation_difference(shoulder + direction * d - elbow)
        axis, angle = turn.axis, turn.angle
        if swing is not None:                                           # rozhoduje první snímek švihu: ruka nad ramenem jde vrchem dopředu
            over = swing.setdefault("sense", UP.cross(self._fwd()) if angle > math.pi / 2 and tip.z > shoulder.z else None)
            if over is not None and angle > math.radians(75) and axis.dot(over) < 0.0:
                axis, angle = -axis, math.tau - angle
        q2 = Quaternion(axis, angle * w)
        self._turn(idx[1:], elbow, q2)

    def _solve_tool(self, i: int, c: dict) -> None:
        """Zbraň v ruce: `aim` ji namíří špičkou na cíl, `tool_drop` ji pustí – padne jako tyč přes spodní konec."""
        part = self.parts[i]
        arm = next(a for a in self.arms if a["tool"] == i)
        if c["aim"] > 0.001 and part.bone is not None and self.target is not None:
            at = part.matrix.translation.copy()
            q = (part.matrix.to_3x3() @ part.bone).rotation_difference(self.target - at)
            self._turn([i], at, Quaternion().slerp(q, clamp(c["aim"])))
        self._drop(part, arm.get("drop", 0.0), float(arm["side"]))

    def _drop(self, part: _Part, w: float, side: float, flat: bool = False) -> None:
        """Upuštěná věc: postaví se spodním koncem na zem pod rukou a překlopí se do strany (w nese i odraz ze stopy)."""
        if w <= 0.001:
            part.dropped = None
            return
        if part.dropped is None:
            butt = part.spec.get("butt", 4.0) * self.u
            base = part.matrix.translation.copy()
            base.z = self.ground + 0.02
            away = self._fwd() * (0.5 * self.scale) if flat else self._left() * (side * 0.25 * self.scale)
            part.dropped = (part.matrix.copy(), base + away, butt)
        start, base, butt = part.dropped
        root3 = self._matrix_root.to_3x3()
        axis = root3 @ (self.left_c if flat else self.fwd_c)
        angle = math.radians(88.0) * min(w, 1.2) * (-1.0 if flat else -side)
        pole = (Matrix.Translation(base) @ Matrix.Rotation(angle, 4, axis) @ root3.to_4x4()
                @ Matrix.Translation((0.0, 0.0, butt)))
        part.matrix = start.lerp(pole, ease(clamp(w / 0.3), "inout"))

    def _aim_part(self, origin: Vector, base: Matrix, bone: Vector, direction: Vector, limit: float | None = None) -> Matrix:
        """Natočí díl tak, aby jeho osa (bone, v klidových souřadnicích) mířila daným směrem; base = klidové natočení."""
        rest = (base @ bone).normalized()
        direction = direction.normalized()
        q = rest.rotation_difference(direction)
        if limit is not None and q.angle > limit:
            q = Quaternion(q.axis, limit)
        return Matrix.Translation(origin) @ (q.to_matrix() @ base).to_4x4()

    def _solve_leg(self, leg: dict, c: dict, t: float) -> None:
        parts = [self.parts[i] for i in leg["parts"]]
        thigh = parts[0]
        parent = self._matrix_root if thigh.parent is None else self.parts[thigh.parent].matrix
        hip = parent @ thigh.rest
        base = self._matrix_root.to_3x3()
        fwd, left = self._fwd(), self._left()
        ankle = leg["pos"]
        l1, l2, l3 = leg["l1"], leg["l2"], leg["l3"]
        free = leg.get("free", 0.0)
        if free > 0.0:                                                  # bezvládná noha visí na těle a skládá se k němu
            w = ease(clamp(free), "inout")
            fold = clamp(c["legs_fold"])
            hip_l, ank_l = leg["hip_local"], leg["ankle_local"]
            twitch = c["legs_twitch"] * noise(t * 8.0 + leg["k"] * 3.1, self.seed + 91) * 0.12 * leg["len"]
            if leg["pole"] == "up":                                     # hmyz: nohy se rozhodí do stran a pak zkroutí k břichu
                fold = clamp(fold * (1.0 + 0.35 * noise(leg["k"] * 5.7, self.seed + 92)))
                span = self.left_c * (1.0 if leg["home"][1] >= 0 else -1.0)
                row = clamp(leg["home"][0] / (18.0 * self.u), -1.0, 1.0)
                wild = Vector((noise(t * 5.0 + leg["k"] * 7.7, self.seed + 93), noise(t * 6.1 + leg["k"] * 4.3, self.seed + 94), 0.0)) * (c["legs_twitch"] * 0.14)
                flail = span * 0.52 - UP * 0.5 + self.fwd_c * (0.45 * row)
                curled = span * -0.1 - UP * 0.44 + self.fwd_c * (0.13 * row)
                goal = parent @ (hip_l + (flail.lerp(curled, fold) + wild) * leg["len"])
            else:
                curl = -ank_l.normalized() * (fold * 0.3 * leg["len"]) + self.fwd_c * twitch
                goal = parent @ (hip_l + (ank_l - hip_l) * (1.0 - 0.45 * fold) + curl)
            goal.z = max(goal.z, self.ground + 0.6 * leg["ankle"] + 0.02)
            ankle = leg["free0"].lerp(goal, w)
            leg["pos"] = ankle.copy()
            body3 = parent.to_3x3().normalized()
            base = base.to_quaternion().slerp(body3.to_quaternion(), w).to_matrix()
            fwd, left = (base @ self.fwd_c).normalized(), (base @ self.left_c).normalized()
        if l3 > 0.0:                                                    # třídílná noha: hlezno se láme vzad, koleno vpřed
            full = l1 + l2 + l3
            squeeze = clamp(1.0 - (hip - ankle).length / full, 0.0, 0.6)
            swing = math.sin(math.pi * min(1.0, leg["s"])) ** 2 if not leg["planted"] and not free else 0.0
            flex = math.radians(leg["flex"][0] + leg["flex"][1] * squeeze + leg["flex"][2] * swing) * leg["pole"]
            up3 = Quaternion(left, flex) @ (-(base @ leg["bones"][2]))
            to_hip = (hip - ankle).normalized() if (hip - ankle).length > 1e-6 else UP
            hock, limit = ankle + up3 * l3, (l1 + l2) * 0.94               # nikdy skoro natažená: u propnutí koleno lupá
            if (hip - hock).length > limit:                             # natažená noha: hlezno se plynule narovná ke kyčli
                lo, hi = 0.0, 1.0
                for _ in range(14):
                    mid = 0.5 * (lo + hi)
                    if (hip - (ankle + up3.lerp(to_hip, mid).normalized() * l3)).length > limit:
                        lo = mid
                    else:
                        hi = mid
                hock = ankle + up3.lerp(to_hip, hi).normalized() * l3
            goal, pole_sign = hock, -leg["pole"]
        else:
            goal, pole_sign = ankle, leg["pole"]
        to = goal - hip
        far = (l1 + l2) * 0.999
        if free > 0.0:                                                  # bezvládná noha se nenapne: v koleni zůstane ohyb aspoň 28°
            bent = math.sqrt(l1 * l1 + l2 * l2 + 2.0 * l1 * l2 * math.cos(math.radians(28.0)))
            far = min(far, max(bent, far + (bent - far) * ease(clamp(free * 4.0), "inout")))
        d = clamp(to.length, abs(l1 - l2) + 1e-4, far)
        direction = to.normalized() if to.length > 1e-6 else -UP
        if leg["pole"] == "up":
            span = left * (1.0 if leg["home"][1] >= 0 else -1.0)
            pole = UP * 1.0 + span * 0.7
            if "claw0" in leg:                                         # zdvižená kosa: koleno ven, ne přes hlavu
                w = clamp(c["claw"]) * (1.0 - clamp(c["claw_fwd"]))
                pole = pole.lerp(UP * 0.25 + span, w)
            if free > 0.0:
                pole = (base @ UP) * 0.8 + span * 0.9
        else:
            pole = fwd * pole_sign + (base @ UP) * 0.15
        pole = pole - direction * pole.dot(direction)
        pole = pole.normalized() if pole.length > 1e-5 else fwd
        a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
        h = math.sqrt(max(0.0, l1 * l1 - a * a))
        knee = hip + direction * a + pole * h
        if free > 0.0 and leg["pole"] == "up" and knee.z < self.ground + 0.08:   # ležící tělo: spodní nohy se skládají po zemi, ne pod ni
            along = base @ self.fwd_c * (1.0 if leg["home"][0] >= 0 else -1.0) + UP * 0.35
            along = (along - direction * along.dot(direction)).normalized()
            low, high = 0.0, 1.0
            for _ in range(12):                                         # nejmenší natočení, při kterém koleno nejde pod zem
                mid = 0.5 * (low + high)
                side_pole = pole.lerp(along, mid)
                side_pole = (side_pole - direction * side_pole.dot(direction)).normalized()
                knee = hip + direction * a + side_pole * h
                low, high = (low, mid) if knee.z >= self.ground + 0.08 else (mid, high)
        end = hip + direction * d
        parts[0].matrix = self._aim_part(hip, base, leg["bones"][0], knee - hip)
        parts[1].matrix = self._aim_part(knee, base, leg["bones"][1], end - knee)
        if l3 > 0.0:
            down = ankle - end
            down = down.normalized() * l3 if down.length > 1e-6 else -UP * l3
            parts[2].matrix = self._aim_part(end, base, leg["bones"][2], down)
            end = end + down
        leg["end"] = end                                               # kde chodidlo opravdu je (cíl může být z dosahu)
        if leg["foot"] is not None:
            foot = self.parts[leg["foot"]]
            swing = math.pi * min(1.0, leg["s"])
            toe = leg["toe"]
            if not leg["planted"] and not leg.get("knelt"):
                toe = -16 * math.sin(2*swing) * min(1.0, 4 * math.sin(swing)) if self.quad else -22 * math.sin(swing) * (1 if leg["s"] < .6 else -.4)
            rot = Matrix.Rotation(leg["yaw"] + self.view, 3, "Z") if free <= 0.0 else base
            if leg.get("pinned") is not None:                          # chodidlo se položí na plochu opory
                rot = UP.rotation_difference(leg["pinned"]).to_matrix() @ rot
                toe = 0.0
            foot.pitch, foot.roll, foot.yaw, foot.spin = toe + (35.0 * free if free > 0 else 0.0), 0.0, 0.0, 0.0
            foot.matrix = Matrix.Translation(end if (end - ankle).length > 1e-4 else ankle) @ (rot @ self._rot(foot)).to_4x4()

    def _solve_neck(self, h: dict, t: float, dt: float, c: dict) -> None:
        idx = h["neck"] + [h["i"]]
        first = self.parts[idx[0]]
        parent = self._matrix_root if first.parent is None else self.parts[first.parent].matrix
        base = parent.to_3x3().normalized()                             # bez zmáčknutí těla: krk by se zkosil
        joints = [parent @ first.rest]
        for i in idx[1:]:
            joints.append(joints[-1] + base @ self.parts[i].rest)
        head = self.parts[h["i"]]
        hc = h["c"]
        e = self.energy * clamp(1.0 - c["calm"])
        root3 = self._matrix_root.to_3x3()
        sway = h["sway"] * self.u * e
        wander = self._c(math.sin(t * TAU * 0.21 + h["phase"]) * sway * 0.5 + noise(t * 0.33, self.seed + 90 + h["i"]) * sway * 0.5,
                         math.sin(t * TAU * 0.27 + h["phase"] * 1.7) * sway, math.cos(t * TAU * 0.19 + h["phase"]) * sway * 0.45)
        lengths = [(joints[k + 1] - joints[k]).length for k in range(len(joints) - 1)]
        length = sum(lengths)
        slack = self._c(h["slack"][0] * self.u, 0.0, h["slack"][1] * self.u)     # klidový průvěs: krk stojí v esu, ne napnutý
        goal = joints[-1] + root3 @ (h["thrust"] + wander + slack)
        look = h["look"].x
        goal += root3 @ self._c(0.0, math.sin(math.radians(look.x)) * length * 0.22, -math.sin(math.radians(look.y)) * length * 0.12)
        hard = 0.0
        if hc["coil"] > 0.001:                                          # nápřah: hlava se stáhne vzad nad tělo
            back = joints[0] + root3 @ self._c(-0.2 * length, h["side"] * h["back"][0] * length, h["back"][1] * length)
            goal = goal.lerp(back, min(hc["coil"], 1.2))
            hard = max(hard, min(1.0, hc["coil"]) * 0.6)
        if hc["reach"] > 0.001 and self.strike is not None:
            # Koncový bod je špička tlamy. Kloub v týlu zůstává o délku čenichu zpátky.
            bite = root3 @ Matrix.Rotation(math.radians(9 if self.quad else 4), 3, self.left_c)
            snout = h["mouth"] - self._socket(h, head)
            contact = self.strike + (self._bounce() if self._ray is not None else Vector((0, 0, 0))) - bite @ snout
            to = contact - joints[0]
            if to.length > length * 1.08:
                contact = joints[0] + to.normalized() * (length * 1.08)
            goal = goal.lerp(contact, hc["reach"])
            if (self._attack or {}).get("arc"):                         # výpad vede obloukem (vpřed, do strany, vzhůru), ne přes sousední krky
                goal += root3 @ self._c(*(v * self.u * math.sin(math.pi * hc["reach"]) for v in self._attack["arc"]))
            hard = max(hard, hc["reach"])
        dive = hc["dive"]
        if dive > 0.001 or dive < -0.001:                               # zanoření: hlava klesá svisle pod hladinu tam, kde se vynoří
            deep = self.ground - (head.thick + 14.0) * self.u
            goal.z += (deep - goal.z) * dive
            hard = max(hard, clamp(dive * 3.0))
        if hc["curl"] > 0.001:                                          # stočená u těla (před vynořením)
            w = clamp(hc["curl"] * 1.35 - h["delay"] * 1.2)
            goal = goal.lerp(joints[0] + root3 @ self._c(0.12 * length, 0.0, 0.18 * length), w)
        if hc["droop"] > 0.001:                                         # bezvládná hlava padá na zem před tělo, každá jinam
            w = min(hc["droop"], 1.0)
            ground = joints[0] + root3 @ self._c(length * h["lie"][0], (h["side"] or -1) * length * h["lie"][1], 0.0)
            ground.z = self.ground + (head.thick + 2.0) * self.u
            goal = goal.lerp(ground, w) + UP * ((hc["droop"] - w) * -0.4 * length)
            hard = max(hard, w)
        if h["goal"] is None:
            h["goal"] = Spring(goal, (2.1 if len(idx) > 2 else 3.2) / self.tempo, 0.5)
        tip = h["goal"].step(goal, dt)
        if hard > 0.0:                                                  # úder a pád vedou stopy přesně, pružina jen dobíhá
            tip = tip.lerp(goal, clamp(hard))
            h["goal"].x = tip.copy()
        reach = tip - joints[0]
        if reach.length > length * 0.985:
            tip = joints[0] + reach.normalized() * length * 0.985
        tip.z = max(tip.z, self.ground + 3.0 * self.u) if dive <= 0.0 else tip.z
        if len(idx) > 3:                                                # dlouhý krk: hadí křivka od těla vzhůru k hlavě
            down = clamp(hc["droop"]) * 0.8                             # bezvládný krk se složí přes závity k zemi
            rise = (root3 @ self._c(h["lie"][0] * down, h["side"] * (0.3 + h["lie"][1] * down), (1.0 - 0.75 * down) * (1.0 - 1.4 * clamp(dive)))).normalized()
            face = (root3 @ self._c(1.0, math.sin(math.radians(look.x)) * 0.6, 0.15)).normalized()
            points = _serpent(joints[0], tip, rise, face, lengths)
        else:
            points = _fabrik(joints, tip)
        last = None
        for k, i in enumerate(idx[:-1]):
            part = self.parts[i]
            bone = self.parts[idx[k + 1]].rest
            part.matrix = self._aim_part(points[k], base @ self._rot(part), bone, points[k + 1] - points[k])
            last = (base @ bone).normalized().rotation_difference((points[k + 1] - points[k]).normalized())
        follow = Quaternion().slerp(last, h["follow"]).to_matrix() if last is not None else Matrix.Identity(3)
        rotation = follow @ base @ self._rot(head)
        if hc["reach"] > .001 and self.strike is not None:
            w = hc["reach"]
            rotation = rotation.to_quaternion().slerp(bite.to_quaternion(), w).to_matrix()
            # Jeden článek vlčího krku může při skusu mírně stlačit šíji.
            points[-1] = points[-1].lerp(contact, w)
        head.matrix = Matrix.Translation(points[-1]) @ rotation.to_4x4()
        if head.size != Vector((1, 1, 1)):
            head.matrix = head.matrix @ Matrix.Diagonal((*head.size, 1.0))

    def _solve_chain(self, ch: dict, t: float, dt: float, c: dict) -> None:
        e = self.energy * clamp(1.0 - c["calm"] * 0.7)
        w = TAU * ch["freq"] / (0.85 + 0.15 * self.tempo)
        limp = clamp(c["limp"])
        slump = clamp(c["slump"]) * ch.get("slump", 0.0)
        flare = c["flare"] * ch.get("flare", 0.0)
        whip = clamp(c["whip"] + c[f"whip#{ch['hand']}"]) if ch.get("hand") else 0.0
        crack = c["lash"] * 1.6                                         # 0 = rozmach za hlavou, 1 = na úderném bodě; konec jde za rukou
        w *= 1.0 + 24.0 * whip                                     # napnutý řetěz jde za rukou, volný se houpe
        steps = max(2, int(math.ceil(w * dt / 0.3)))
        for j, i in enumerate(ch["idx"]):
            part = self.parts[i]
            if part.bone is None:
                continue
            parent = self._matrix_root if part.parent is None else self.parts[part.parent].matrix
            anchor = parent @ (part.rest + part.off)
            wave = math.radians(ch["wave"]) * e
            part.spin = math.degrees(wave * math.sin(t * TAU * 0.55 * ch["freq"] - j * 0.9 + ch["phase"]))
            lash = c["tail"] * (ch["name"] == "tail")                   # švih ocasem: u čelních rigů po zemi do strany
            part.spin += 0.0 if self.front else lash
            if flare:                                                   # rozevlátí: konce se zvednou do stran od osy těla
                part.spin += flare * (1.0 if part.pivot.x >= 0 else -1.0) * (1.0 if j == 0 else 0.5)
            part.yaw = math.degrees(wave * 0.7 * math.sin(t * TAU * 0.41 * ch["freq"] - j * 0.7 + ch["phase"] * 1.3)) + (lash if self.front else 0.0)
            base = parent.to_3x3().normalized() @ self._rot(part)
            reel = 1.0 + ch.get("reel", 0.0) * whip * clamp(crack)            # řetěz při šlehu vyjede z pěsti
            length = part.bone.length * (1.0 - 0.5 * slump) * reel
            target = anchor + base @ part.bone
            if limp > 0:
                target = target.lerp(anchor - UP * length, limp * (0.9 if ch["gravity"] > 0 else 0.5))
            if whip:
                back = (UP * (1.1 - 0.35 * j) - self._fwd() * (0.5 + 0.3 * j)).normalized()
                hit = (self.strike - anchor).normalized() if self.strike is not None else self._fwd()
                k = clamp(crack - 0.15 * j)
                way = back.lerp(UP + self._fwd() * 0.8, min(1.0, 2 * k)).lerp(hit, max(0.0, 2 * k - 1))
                target = target.lerp(anchor + way.normalized() * length, whip)
            state = ch["state"][j]
            if state[0] is None:
                state[:] = [target.copy(), Vector((0, 0, 0))]
            p, v = state[:2]
            g = UP * (-9.8 * ch["gravity"] * (1 + 2 * limp) * (1 - whip))
            hstep = dt / steps
            for _ in range(steps):
                v += (w * w * (target - p) - 2 * ch["damp"] * w * v + g) * hstep
                p += v * hstep
            d = p - anchor
            if d.length < 1e-6:
                d = base @ part.bone
            p = anchor + d.normalized() * length
            floor = self.ground + ch.get("ground", 0.0) * self.u
            if ch.get("ground") and p.z < floor:                        # na zemi se článek položí celý: konec leží na povrchu a
                away = Vector((p.x - anchor.x, p.y - anchor.y, 0.0))    # délka jde do strany, jinak by střed článku zemí prošel
                if away.length < 0.2 * length:
                    middle = self.parts[self.body].matrix.translation
                    away = away * 2.0 + Vector((anchor.x - middle.x, anchor.y - middle.y, 0.0)).normalized() * 0.3 * length
                drop = clamp(floor - anchor.z, -length, length)
                away = (away.normalized() if away.length > 1e-6 else self._fwd()) * math.sqrt(max(0.0, length * length - drop * drop))
                p = Vector((anchor.x + away.x, anchor.y + away.y, max(floor, anchor.z + drop)))
                v = Vector((v.x * 0.6, v.y * 0.6, max(0.0, v.z)))       # země zastaví i rychlost, jinak by se pak překlopil
                d = p - anchor
            v -= d.normalized() * v.dot(d.normalized())
            state[0], state[1] = p, v
            part.matrix = self._aim_part(anchor, base, part.bone, p - anchor, math.radians(ch["limit"] + 110 * whip))
            if ch.get("turn"):                                          # cár se při pádu nepřeklopí během jediného snímku
                now = part.matrix.to_3x3().normalized() @ part.bone.normalized()
                was, most = state[2] if len(state) > 2 else now, math.radians(ch["turn"]) * dt * 24.0
                q = was.rotation_difference(now)
                if q.angle > most > 0.0:
                    now = Quaternion(q.axis, most) @ was
                    part.matrix = self._aim_part(anchor, base, part.bone, now)
                state[2:] = [now]
            if slump > 0.0:                                             # splasklá látka: články se zkrátí a rozšíří
                part.matrix = part.matrix @ Matrix.Diagonal((1 + 0.25 * slump, 1 + 0.5 * slump, 1 - 0.5 * slump, 1.0))
            elif reel > 1.0:
                part.matrix = part.matrix @ Matrix.Diagonal((1.0, 1.0, reel, 1.0))
            state[0] = part.matrix @ part.bone

    def _solve_floater(self, stage: kit.Stage, f: dict, t: float, dt: float, c: dict) -> None:
        part = self.parts[f["i"]]
        u, e = self.u, self.energy
        root = self._matrix_root
        body = self.parts[self.body]
        lift = body.matrix.translation.z - (root @ body.pivot).z
        seed = f["seed"]
        kind = f["kind"]
        scatter = c["scatter"]
        size = 1.0
        drop = clamp(c["drop"] * 1.5 - 0.16 * f["n"])                   # po porážce padají na zem jeden po druhém
        f["clock"] = clock = f.get("clock", t) + dt * (1.0 - clamp(drop * 3.0))        # co spadlo, už nekrouží
        if kind in ("orbit", "ring"):
            radius = (f.get("radius") or abs(f["rest"].x) / u) * u
            angle = f.get("angle", math.atan2(-f["rest"].y, f["rest"].x) if abs(f["rest"].y) > 1e-5 else (0 if f["rest"].x > 0 else math.pi))
            f["turn"] = f.get("turn", 0.0) + TAU * f.get("speed", 0.2) * dt * (0.3 + 0.7 * e) * (1.0 + 2.2 * max(0.0, scatter)) * (1.0 - clamp(drop * 3.0))
            angle += f["turn"] + noise(clock * 0.2, seed) * 0.3                # při řevu a kouzlu se kolo roztočí
            if f.get("dip"):                                             # před postavou proletí rychleji a níž, tvář zůstane volná
                angle += 0.5 * math.cos(angle)
            height = f.get("height", f["rest"].z / u) * u + math.sin(t * 1.3 + seed) * 2.0 * u
            if kind == "orbit":
                height += min(0.0, math.sin(angle)) * f.get("dip", 0.16) * self.height      # vpředu letí níž, ať nezakryje tvář
            radius *= 1 + 0.45 * scatter
            anchor = root @ Vector((math.cos(angle) * radius, math.sin(angle) * radius * (0.75 if kind == "orbit" else 1.0), height)) + UP * lift
        else:
            bob = Vector((noise(t * 0.4, seed), noise(t * 0.37, seed + 1), math.sin(t * 1.1 + seed) * 1.3)) * (f.get("amp", 2.2) * u * e)
            anchor = root @ (f["rest"] + f["out"] * (scatter * 9 * u)) + UP * lift + bob
        if kind == "glitch":                                            # trhavé pruhy: přeskakují a blikají
            tick_ = int(t * (7 + 9 * max(0.0, scatter)) + seed)
            wide = 1.0 + 1.6 * max(0.0, scatter)
            jump = self._c(0, (rand(tick_, seed) - 0.5) * 14 * u * wide, (rand(tick_, seed + 1) - 0.5) * 10 * u * wide)
            anchor = body.matrix @ (f["rest"] - body.pivot + jump)
            size = 1.0 if rand(tick_, seed + 2) > 0.35 - 0.3 * max(0.0, scatter) else 0.0
            size *= clamp(1.0 - c["calm"] * 1.2)
            f["spring"].snap(anchor)
        if f.pop("snap", False):
            f["spring"].snap(anchor)
        if drop > 0:
            f["fall_v"] += 9.8 * dt * drop
            f["fall"] = min(f["fall"] + f["fall_v"] * dt, max(0.0, f["spring"].x.z - self.ground - 2.5 * u))
        elif f["fall"] > 0:
            f["fall"], f["fall_v"] = max(0.0, f["fall"] - 2.5 * dt), 0.0
        pos = f["spring"].step(anchor, dt) - UP * f["fall"]
        if drop > 0:                                                    # tělo klesá pod výšku kruhu, spadlý kus zůstane ležet na zemi
            pos.z = max(pos.z, self.ground + 2.5 * u)
        mine = f["n"] == (self._attack or {}).get("throw", -1)
        throw = c["throw"] if mine else 0.0
        if mine and c["grab"] > 0.001 and self.arms:                    # vybraná kniha přiletí nad zdviženou ruku
            pos = pos.lerp(self.hand(len(self.arms) - 1) + UP * (13 * u), clamp(c["grab"]))
        if throw > 0.001 and self.strike is not None:                   # vržená kniha: z oběhu rovnou na úderný bod
            pos = pos.lerp(self.strike, clamp(throw))
        rot = root.to_3x3()
        for name, host, spot, *bow in f.get("dock", ()):                # kámen, který stopa `name` zasune na místo v jiném dílu
            w = clamp(c[name])                                          # bow = o kolik (vpřed, vzhůru) se dráha vyklene před tělo
            if w > 0.0:
                holder = self.parts[self.index[host]]
                seat = holder.matrix @ (self._point(spot[:2], spot[2]) - holder.pivot)
                pos = pos.lerp(seat, w)
                if bow:
                    pos += root.to_3x3() @ self._c(bow[0][0], 0.0, bow[0][1]) * (u * math.sin(math.pi * w))
                rot = rot.to_quaternion().slerp(holder.matrix.to_quaternion(), w).to_matrix()
                rot = rot @ Matrix.Rotation(math.radians(c[f"{name}_turn"] * w), 3, self.fwd_c)       # zkouší se do výřezu natočit
                e = min(e, 1.0 - w)
        if kind in ("orbit", "ring"):                                   # knihy a runy se natáčejí ke kameře
            to_cam = stage.cam.matrix_world.translation - pos
            if drop <= 0 or "yaw" not in f:
                f["yaw"] = math.atan2(to_cam.y, to_cam.x) + math.pi / 2
            rot = Matrix.Rotation(f["yaw"], 3, "Z")
            if f["fall"] > 0 and kind == "orbit":                       # spadlá kniha se složí naplocho
                rot = rot @ Matrix.Rotation(-math.radians(80) * ease(f["fall"] / max(f["fall"], f["spring"].x.z - self.ground - 2.5 * u), "in"), 3, "X")
        for n, name in enumerate(f.get("flaps", ())):                  # otevřená kniha: desky se zvolna rozevírají, za letu mávají
            beat = math.sin(t * (2.1 + 9.0 * min(1.0, throw + abs(scatter) * 0.5)) + seed)
            self.parts[self.index[name]].yaw = (1 if n else -1) * (7 + 9 * beat * (0.6 + 0.8 * min(1.0, throw + abs(scatter))) * e - 40 * clamp(f["fall"]))
        tumble = Matrix.Rotation(math.radians(noise(t * 0.5, seed + 3) * 9 * e + scatter * 20 * (rand(seed, 1) - 0.5) + throw * 300), 3, "Y")
        part.matrix = Matrix.Translation(pos) @ (rot @ tumble).to_4x4() @ Matrix.Diagonal((size, size, size, 1.0))

    # ---------------------------------------------------------------------------------------------- snímek
    _rate = 1.0                                      # jak rychle právě běží hodiny akce (viz _pace)
    _walking_goal = False
    _was_moving = False
    _stomp_leg = 0
    _kneel_leg = 0
    _advance = 0.0
    _ceil = 1e3
    _dissolve_len = 1.8

    def tick(self, stage: kit.Stage) -> None:
        t, dt = stage.time, stage.dt
        self._time = t
        while self._queue and self._queue[0][0] <= t + 1e-6:
            when, name, args, kw = self._queue.pop(0)
            self._start(stage, max(when, t - dt), name, args, dict(kw))
        self._active = [a for a in self._active if not a.done(t)]
        self._shakes = [s for s in self._shakes if t - s[0] < 1.5]
        if not self._active and self.action not in ("idle", "dissolve"):
            self.action = "idle"
        for part in self.parts:
            part.clear()
        c = self._controls(t)
        air = c["air"] > 0.5 or c["air_all"] > 0.5 or c["air_fore"] > 0.5
        self._surge(t)
        moving = self._travel(stage, dt, air)
        if moving and self.action == "idle":
            self.action = "walk" if self.move == "walk" else ("fly" if self.move == "hover" else "slither")
        elif not moving and self.action in ("walk", "fly", "slither"):
            self.action = "idle"
        if not moving and self.goal is not None and (self.goal - self.pos).xy.length < 0.05:
            self._walking_goal = False
        walking = moving and self.move == "walk" and self.walk_speed > 0.05
        self._walk_w += clamp((1.0 if walking else 0.0) - self._walk_w, -2.5 * dt, 3.5 * dt)
        if self.legs:
            self._gait(stage, dt, moving, c)
        self._pose(t, dt, c, moving)
        self._solve(stage, t, dt, c)
        self._pace(dt)
        self._events(stage, t)
        for draw in self._after:
            draw()
        self._finish(stage, t, c)
        self._ticked = True

    def _finish(self, stage: kit.Stage, t: float, c: dict) -> None:
        """Skládání a rozpad, viditelnost, materiály a záznam snímku."""
        shown = self.visible and (self._hidden_until is None or t >= self._hidden_until)
        assemble = None
        for act in self._active:
            if "assemble" in act.tracks:
                assemble = act.read(act.tau(t), act.tracks["assemble"])
        crumble = c["crumble"]
        gone = None
        if self._dissolve is not None:
            gone = (t - self._dissolve) / self._dissolve_len
            if gone >= 1.0:
                shown = False
        alpha, rise, ember = 1.0, Vector((0, 0, 0)), 1.0
        if gone is not None and gone > 0:                               # rozplynutí: celé tělo naráz zprůhlední, oči dohasnou poslední
            alpha = 1.0 - ease(clamp(gone / 0.8), "inout")
            rise = UP * (0.3 * self.scale * _shape(clamp(gone), "in2"))
            ember = 1.0 - ease(clamp((gone - 0.55) / 0.4), "in")
        glow = c["glow"] + self.style["glow"]
        loose = [p.matrix for p in self.parts]
        if assemble is not None and assemble < 1.0:
            loose = [self._assembled(p, n, m, assemble) for n, (p, m) in enumerate(zip(self.parts, loose))]
        if crumble > 0.0:
            loose = [self._tumbled(p, n, m, crumble) for n, (p, m) in enumerate(zip(self.parts, loose))]
        if ember < 1.0:                                                 # oči a krystaly se dohasínáním smrští do jiskry, ať nezbydou černé kusy
            loose = [m @ Matrix.Diagonal((ember, ember, ember, 1.0)) if p.spec.get("glow") else m for p, m in zip(self.parts, loose)]
        self.skin.pose(loose, rise, shown, self.ground, self.parts[self.body].matrix.translation, 1.2 * self.u)
        if alpha < 1.0:
            self.skin.thin(alpha)
        self.skin.glow.node_tree.nodes["power"].inputs["Scale"].default_value = (
            clamp(1.45 + 1.3 * glow, .06, 3.2) + self.flash * 2) * ember
        if self.disc is not None:
            self.disc.pose(Vector((self.pos.x, self.pos.y, self.ground + 0.012)), self.heading, t,      # voda se s trupem nenaklání
                           clamp(self.vel.length + self.shake + abs(c["shift_u"]) * 0.05), shown and alpha >= 0.5 and self.puddle)
        nodes = self.mat.node_tree.nodes
        nodes["flash"].inputs["Factor"].default_value = clamp(self.flash + c["flash"])
        nodes["fade"].inputs[1].default_value = alpha
        joints = {p.name: [round(v, 3) for v in p.matrix.translation] for p in self.parts if p.name not in self._glitchy}
        name_of = lambda leg: self.parts[leg["foot"]].name if leg["foot"] is not None else self.parts[leg["parts"][-1]].name + "_tip"
        adrift = (assemble is not None and assemble < 1.0) or crumble > 0.0
        planted = {name_of(leg): bool(leg["planted"]) and not adrift and not leg.get("free") for leg in self.legs}
        for leg in self.legs:
            if leg["foot"] is None:
                joints[name_of(leg)] = [round(v, 3) for v in leg.get("end", leg["pos"])]
        feet = {name_of(leg): [round(v, 4) for v in leg.get("end", leg["pos"])] for leg in self.legs}
        record = {"pos": [round(self.pos.x, 3), round(self.pos.y, 3), round(self.ground, 3)], "facing": round(self.facing, 2),
                  "visible": bool(shown), "action": self.action, "joints": joints, "planted": planted, "feet": feet,
                  "mouth": [round(v, 3) for v in self.mouth(0)] if self.heads else None,
                  "jaw": round(max((h.get("open", 0.0) for h in self.heads), default=0.0), 3), "shake": round(self.shake, 3)}
        if self.action in ("attack", "stomp") and self._attack is not None and self.strike is not None:
            tip = self._effector(self._attack.get("effector", "hand"))
            rising, self._assist_was = c["assist"] > self._assist_was + 1e-4, c["assist"]
            if c["assist"] > 0.001 and (rising or c["assist"] > 0.999):  # při návratu z úderu už tělo cíl nedohání
                w, lim = clamp(c["assist"]), self._attack.get("assist", (16, 10, 18))
                miss = self._matrix_root.to_3x3().inverted() @ (self.strike - tip)
                want = self._assist * w + miss
                f, l = clamp(want.dot(self.fwd_c), -lim[0] * self.u, lim[0] * self.u), clamp(want.dot(self.left_c), -lim[1] * self.u, lim[1] * self.u)
                self._assist = self._c(f, l, clamp(want.z, -lim[2] * self.u, 0.4 * lim[2] * self.u))
            record["strike"] = [round(v, 3) for v in self.strike]        # kam útok míří a kde je právě to, čím zasahuje
            record["effector"] = [round(v, 3) for v in tip]
            record["target"] = [round(v, 3) for v in self.target]
        record["check"] = self._evidence(stage)
        stage.note("creatures", self.tag, record)

    def _evidence(self, stage: kit.Stage) -> dict:
        """Údaje pro kontrolu bossů v check.py: konce paží a zbraní, čím se útočí, látka pod zemí a rozsvícené záře."""
        point = lambda v: [round(x, 3) for x in v]
        root, busy = Vector((self.pos.x, self.pos.y, self.ground)), []
        tips = {name: point(at + root) + [round(long, 3)] for name, (at, long) in self._tips().items() if not name.startswith("head")}
        effector = (self._attack or {}).get("effector", "hand")
        if self.action == "attack":
            busy = [f"head{n}" for n in range(len(self.heads))]
            if effector in ("hand", "tool", "target", "chain", "book"):
                pick = self._reach_arms or {n for n in range(len(self.arms)) if effector != "target" or self.arms[n]["tool"] is not None}
                busy += [name for name in tips if int(name[-1]) in pick]
        heads = {f"head{n}": point(self.head(n)) for n in range(len(self.heads))}
        glows = [point(g.at) for g in stage.tickers if isinstance(g, fx.Glow) and g.power > 0.05]
        return {"root": point(root), "tips": tips, "heads": heads, "busy": busy, "cloth": self.skin.sunk(self.ground), "glows": glows,
                "height": round(self.height, 3)}

    def _heap(self) -> None:
        """Kam který balvan sochaného těla dopadne: od největšího, každý poblíž místa, odkud padá, a jen tak daleko, aby
        nezapadl do už ležících. Na zem dosedne svým skutečným povrchem."""
        rng = np.random.default_rng(self.seed + 71)
        middle = self.parts[self.body].matrix.translation
        lying, placed = {}, []
        for n, shape in self.skin.shapes.items():
            turn = Matrix.Rotation(rng.uniform(0, TAU), 3, "Z") @ Matrix.Rotation(rng.uniform(-.9, .9), 3, "X") @ Matrix.Rotation(rng.uniform(-.9, .9), 3, "Y")
            points = shape @ np.array(turn @ self._matrix_root.to_3x3()).T
            lying[n] = (turn @ self._matrix_root.to_3x3(), points, float(np.ptp(points[:, :2], axis=0).mean()) * .5)
        for n in sorted(lying, key=lambda k: -lying[k][2]):
            part, (turn, points, r) = self.parts[n], lying[n]
            if part.spec.get("glow"):
                continue
            centre = np.array(part.matrix.translation)[:2] + points[:, :2].mean(0)
            way = centre - np.array(middle)[:2]
            way = way / max(np.linalg.norm(way), .01) if np.linalg.norm(way) > .05 else np.array((math.cos(n), math.sin(n)))
            spot, step = np.array(middle)[:2] + (centre - np.array(middle)[:2]) * .8, 0
            while any(np.linalg.norm(spot - other) < .74 * (r + size) for other, size in placed) and step < 90:
                step += 1
                angle = step * 2.4 * .5
                spot = np.array(middle)[:2] + way * (.06 * step * self.scale) + np.array((math.cos(angle), math.sin(angle))) * (.045 * step * self.scale)
            placed.append((spot, r))
            at = spot - points[:, :2].mean(0)
            part.rubble = (Vector((at[0], at[1], self.ground - float(points[:, 2].min()))), turn.to_quaternion())

    def _tumbled(self, part: _Part, n: int, final: Matrix, amount: float) -> Matrix:
        """Rozsypání sochaného těla: balvan se uvolní, volným pádem dopadne, dvakrát odskočí a dokutálí se."""
        if part.rubble is None and n in self.skin.shapes and not part.spec.get("glow"):
            self._heap()
        if part.spec.get("glow") and part.parent is not None:           # oči a jádro jdou s kamenem, ve kterém sedí
            host = self.parts[part.parent]
            m = self._tumbled(host, part.parent, host.matrix, amount) @ host.matrix.inverted() @ final
            size = max(.001, 1.0 - 2.5 * amount) if part.spec.get("brittle") else 1.0
            return m @ Matrix.Diagonal((size, size, size, 1.0))
        if part.rubble is None:
            return final
        spot, lying = part.rubble
        w = clamp((amount - (1.0 - part.rank) * 0.42) / 0.58)
        if w <= 0.0:
            return final
        start = final.translation
        drop = max(0.0, start.z - spot.z)
        if w < .5:
            z = start.z + (spot.z - start.z) * (w / .5) ** 2
        else:
            hop, high = ((w - .5) / .3, .13) if w < .8 else ((w - .8) / .2, .03)
            z = spot.z + drop * high * 4 * hop * (1 - hop)
        flat = 1 - (1 - w) ** 1.7
        rot = final.to_quaternion().slerp(lying, ease(clamp(w / .86), "sine"))
        return Matrix.Translation((start.x + (spot.x - start.x) * flat, start.y + (spot.y - start.y) * flat, z)) @ rot.to_matrix().to_4x4()

    def _assembled(self, part: _Part, n: int, final: Matrix, progress: float) -> Matrix:
        """Skládání z kusů: díl leží na zemi kolem místa bosse, zvedne se obloukem a s nárazem zapadne na své místo."""
        if part.scatter is None:
            ang = rand(n, self.seed + 5) * TAU
            radius = (0.55 + 0.75 * rand(n, self.seed + 6)) * self.height
            spot = Vector((self.pos.x + math.cos(ang) * radius, self.pos.y + math.sin(ang) * radius, self.ground + 0.25 * self.scale))
            lying = Matrix.Rotation(rand(n, self.seed + 7) * TAU, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
            part.scatter = (spot, lying.to_quaternion())
        spot, lying = part.scatter
        start = part.rank * 0.62
        w = clamp((progress - start) / 0.38)
        if w >= 1.0:
            return final
        a = 0.82 * ease(w / 0.8, "inout") if w < 0.8 else 0.82 + 0.18 * ((w - 0.8) / 0.2) ** 2     # poslední kus cesty doletí naráz
        pos = spot.lerp(final.translation, a) + UP * (math.sin(math.pi * a) * 0.5 * self.height * (0.4 + 0.6 * part.rank))
        rot = lying.slerp(final.to_quaternion(), ease(w, "out"))
        if part.spec.get("glow"):
            return Matrix.Translation(pos) @ rot.to_matrix().to_4x4() @ Matrix.Diagonal((a, a, a, 1.0))
        return Matrix.Translation(pos) @ rot.to_matrix().to_4x4()


def _wrap(angle: float) -> float:
    return (angle + math.pi) % TAU - math.pi


def _fabrik(joints: list[Vector], target: Vector, rounds: int = 8, lengths: list | None = None) -> list[Vector]:
    """Řetěz kloubů natáhne ke koncovému bodu, délky článků drží (FABRIK). Vychází z předaného tvaru."""
    points = [p.copy() for p in joints]
    lengths = lengths or [(points[k + 1] - points[k]).length for k in range(len(points) - 1)]
    base = points[0].copy()
    for _ in range(rounds):
        points[-1] = target.copy()
        for k in range(len(points) - 2, -1, -1):
            d = points[k] - points[k + 1]
            points[k] = points[k + 1] + (d.normalized() if d.length > 1e-7 else UP) * lengths[k]
        points[0] = base.copy()
        for k in range(len(points) - 1):
            d = points[k + 1] - points[k]
            points[k + 1] = points[k] + (d.normalized() if d.length > 1e-7 else UP) * lengths[k]
    return points


def _serpent(start: Vector, end: Vector, rise: Vector, face: Vector, lengths: list) -> list[Vector]:
    """Hadí krk: plynulá křivka z těla (směr rise) k hlavě (směr face), dlouhá přesně jako krk. Když je hlava blízko,
    krk se prohne do esa; když je daleko, napne se. Vrací polohy kloubů."""
    total = sum(lengths)
    span = (end - start).length
    if span >= total * 0.985:
        direction = (end - start).normalized()
        points, at = [start.copy()], start.copy()
        for piece in lengths:
            at = at + direction * piece
            points.append(at.copy())
        return points

    def curve(k: float, n: int = 14) -> list[Vector]:
        m0, m1 = rise * k, face * k
        out = []
        for i in range(n + 1):
            x = i / n
            x2, x3 = x * x, x * x * x
            out.append(start * (2 * x3 - 3 * x2 + 1) + m0 * (x3 - 2 * x2 + x) + end * (-2 * x3 + 3 * x2) + m1 * (x3 - x2))
        return out

    def measure(pts: list[Vector]) -> float:
        return sum((b - a).length for a, b in zip(pts, pts[1:]))

    low, high = 0.0, 4.0 * total
    for _ in range(11):                                              # větší zakřivení = delší křivka: půlením na délku krku
        mid = 0.5 * (low + high)
        if measure(curve(mid)) < total:
            low = mid
        else:
            high = mid
    pts = curve(0.5 * (low + high), 28)
    points, walked, k = [start.copy()], 0.0, 0
    marks, run = [], 0.0
    for piece in lengths:
        run += piece
        marks.append(run)
    for a, b in zip(pts, pts[1:]):
        step = (b - a).length
        while k < len(marks) and walked + step >= marks[k] - 1e-9 and step > 1e-9:
            points.append(a.lerp(b, clamp((marks[k] - walked) / step)))
            k += 1
        walked += step
    while len(points) < len(lengths) + 1:
        points.append(end.copy())
    return _fabrik(points, end, 3, lengths)

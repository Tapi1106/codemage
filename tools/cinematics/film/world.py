"""Skutečná herní místa ve filmu.

Filmy se odehrávají tam, kde se děj odehrává ve hře. Místo se vyveze přímo z Godotu
(tools/cinematics/export_location.gd, pouští build.py): celý 3D svět scény jako glTF a k němu popis –
kde stojí hráč a postavy, kde jsou světla, jaké je slunce, mlha a obloha. Location to postaví v Blenderu
se stejným rozmístěním i denní dobou. Scéna pak smí přidat filmové světlo a detaily, ale nesmí místo přestavět.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import flora as greenery
from . import backdrop, kit, look, surface


def maps_folder() -> Path:
    return Path(os.environ.get("CINE_MAPS", kit.WORK / "maps"))


def srgb(color) -> tuple[float, float, float]:
    """Barva z Godotu (sRGB 0..1) → lineární pro Blender."""
    return tuple(kit.linear(c * 255.0) for c in color[:3])


#: Denní světlo míst ze hry (Location.daylight): síla slunce v plném tónu a kolik světla zůstane ve stínu
#: (k tomu se přičte ambient_energy místa). Plné slunce ≈ 1,35× barva plochy, polostín ≈ 0,9×, stín ≈ 0,3×.
SUN_GAIN, SHADOW_LEVEL = 0.95, 0.04
#: Mlha pod otevřenou oblohou: kolik jí nejvýš je a odkud začíná (m). Blíž než FOG_START je vzduch čistý, takže
#: stíny v popředí a ve středním plánu zůstanou tmavé (mlha hned od kamery zvedala černou v celém obraze).
FOG_AMOUNT, FOG_START = 0.5, 24.0
#: Rozsah denního obrazu (Stage.contrast): 5. percentil jasu pod 20, 95. nad 180 (měřeno na záběrech z lesa a prologu).
DAY_BLACK, DAY_WHITE = 0.012, 0.8


def _vivid(color, saturation: float, gain: float) -> tuple[float, float, float]:
    """Sytější a světlejší barva (lineární RGB): obloha ze hry je ve filmu bez herního jasu šedá."""
    bright = 0.2126 * color[0] + 0.7152 * color[1] + 0.0722 * color[2]
    return tuple(min(1.0, max(0.0, bright + (c - bright) * saturation) * gain) for c in color)


class Location:
    """Herní scéna postavená v Blenderu. name = jméno scény z game/scenes/main (prologue, boss_r1, village…).

    Užitečné údaje (souřadnice už jsou filmové: Z nahoru):
      player       – kde hráč do scény vstupuje (tam stojí, když film začíná hned po příchodu)
      game_camera  – kde má kameru hra (pro plynulý přechod ze hry do filmu a zpět)
      npcs         – [{"sprite": "npc_ada", "at": Vector}] postavy na mapě
      nodes        – další místa: oltáře, portály, truhly, nepřátelé ({"kind", "at", …})
      boss_spawn   – kde stojí boss (jen arény)
      lights       – světla ze hry (lucerny, pochodně, krystaly)
    """

    def __init__(self, stage: kit.Stage, name: str, spot=None, radius=None, light: bool = True, lamps: bool = True,
                 max_lamps: int = 24, offset=(0.0, 0.0, 0.0), flora: bool = True, film: bool | None = None) -> None:
        """spot = (x, z) v mapě regionu a radius: stejné hodnoty jako v META["locations"] scény.

        offset posune celé místo (film s více místy je staví daleko od sebe, třeba 600 m); všechny údaje
        (player, npcs, nodes, lights…) už posun obsahují.
        flora = postavit stromy, keře a kameny z vývozu (place.flora; polohy v place.trees, place.bushes,
        place.rocks). Mapy vyvezené před opravou vývozu je nemají; scéna, která si stromy sází sama (plant()),
        dá flora=False.
        film = filmová podoba místa (povrchy, zeleň, drobnosti, pozadí); False = holé herní modely. Výchozí je
        stage.film (zapnuto; CINE_PLAIN=1 vypne vše kvůli srovnání).
        """
        self.film = film = stage.film if film is None else film
        self.offset = shift = Vector(offset)
        if spot:
            name = f"{name}@{int(spot[0])}_{int(spot[1])}"
        if radius:
            name += f"_r{int(radius)}"
        folder = maps_folder()
        path = folder / f"{name}.glb"
        if not path.exists():
            raise FileNotFoundError(f"Místo {name} není vyvezené. Spusť build.py, nebo nastav CINE_MAPS na složku s mapami.")
        self.stage, self.name = stage, name
        self.info = info = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(path))
        self.objects = list(set(bpy.data.objects) - before)
        for obj in self.objects:
            if obj.parent is None:
                obj.location = obj.location + shift
        waters = {record["name"]: record for record in info.get("water", [])}
        self.water_material = None
        for obj in self.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True                  # světla si film staví sám podle popisu
                continue
            if obj.type != "MESH":
                continue
            base = obj.name.split(".")[0]
            if base in waters or obj.name.startswith("FILMWATER"):
                obj.data.materials.clear()
                obj.data.materials.append(self._water(waters.get(base, {})))
                obj.visible_shadow = False
                continue
            if "Color" not in obj.data.color_attributes:
                source = obj.data.materials[0] if obj.data.materials else None
                node = source.node_tree.nodes.get("Principled BSDF") if source and source.node_tree else None
                kit.paint(obj.data, tuple(node.inputs["Base Color"].default_value) if node else "ash")
            obj.data.materials.clear()
            obj.data.materials.append(stage.toon)
        self.player = Vector(info["player"]) + shift
        self.player_start = Vector(info["player_start"]) + shift
        self.game_camera = Vector(info["camera"]["at"]) + shift
        self.boss_spawn = Vector(info["boss_spawn"]) + shift if info.get("boss_spawn") else None
        self.npcs = [{"sprite": n["sprite"], "at": Vector(n["at"]) + shift} for n in info.get("npcs", [])]
        self.nodes = [{**n, "at": Vector(n["at"]) + shift} for n in info.get("nodes", [])]
        self.portals = [Vector(p) + shift for p in info.get("portals", [])]
        self.lights = [{**item, "at": tuple(Vector(item["at"]) + shift)} for item in info.get("lights", [])]
        self.grass = next((o for o in self.objects if o.type == "MESH" and o.name.startswith("FILMGRASS")), None)
        if self.grass is not None:
            self.grass.visible_shadow = False
        anchors = [self.player, self.boss_spawn or self.player, *(n["at"] for n in self.npcs), *self.portals]
        self.flora = Flora(stage, info.get("flora", []) if flora else [], shift, anchors if film else None)
        self.trees, self.bushes, self.rocks = (self.flora.positions(kind) for kind in ("tree", "bush", "rock"))
        self.land = self.meadow = self.backdrop = None
        self.floor = self.player.z                          # výška většiny země (sem sedá přízemní opar)
        if film:
            trunks = np.array([tuple(at + Vector((dx, dy, 0.3))) for _, at in self.flora.items
                               for dx, dy in ((0, 0), (.12, 0), (-.12, 0), (0, .12), (0, -.12))], float).reshape(-1, 3)
            bpy.context.view_layer.update()
            for obj in self.objects:
                if obj.type == "MESH" and obj.name.startswith("FILMWORLD"):
                    self.land = surface.dress(stage, obj, shift, trunks) or self.land
            if self.land is not None:
                self.meadow = greenery.Meadow(stage, self.land, self.grass, self.trees)
                grown = [record["model"] for record in info.get("flora", [])]
                kind = backdrop.choose(name, grown, info.get("env", {}))
                self.floor = float(np.median(self.land.height[self.land.tiled]))
                if kind:
                    self.backdrop = backdrop.Backdrop(stage, self.land, kind, self.floor, grown)
                    stage.ground_mist(0.34, self.floor)
        self.lamps = []
        if light:
            self.daylight()
        if lamps:
            near = sorted(self.lights, key=lambda item: (Vector(item["at"]) - self.player).length)[:max_lamps]
            for item in near:
                lamp = stage.lamp(item["at"], srgb(item["color"]), 55.0 * item["energy"] * item["range"] / 4.0)
                self.lamps.append(lamp)

    def sway(self, strength: float = 1.0, near=None, radius: float = 45.0) -> None:
        """Rozkývá stromy a keře z vývozu ve větru. near = kolem kterého bodu (výchozí hráč), radius = jak daleko."""
        self.flora.sway(strength, self.player if near is None else near, radius)

    def npc(self, sprite: str) -> Vector:
        """Kde na mapě stojí postava s daným spritem (npc_ada, npc_elder…)."""
        for item in self.npcs:
            if item["sprite"] == sprite:
                return item["at"].copy()
        raise KeyError(f"Postava {sprite} na mapě {self.name} není.")

    def find(self, kind: str) -> list[Vector]:
        """Místa daného druhu (altar, Portal, Chest, Enemy, dummy…)."""
        return [n["at"].copy() for n in self.nodes if n.get("kind") == kind]

    def daylight(self, power: float = 1.0, haze: float = 1.0) -> None:
        """Nastaví slunce, stín, mlhu a oblohu podle hry: stejná denní doba jako při hraní, ale s filmovým rozsahem.

        Směr a barva slunce, barva stínu, mlhy a oblohy jsou ze hry. Síla slunce se bere tak, aby plochy natočené
        ke slunci dostaly plný tón, odvrácené polostín a zakryté stín (ne jeden šedý polostín přes celý obraz);
        obloha je sytější a světlejší než její herní barva a mlha začíná až za postavami a taje do barvy obzoru.
        power = síla slunce (pod 1 je víc ploch v polostínu: podvečer, zataženo), haze = násobek mlhy (0 = čistý vzduch).
        Arény a jeskyně bez oblohy (env.sky = False) si nechávají svou barevnou mlhu všude kolem."""
        info, stage = self.info, self.stage
        sun = info.get("sun")
        env = info.get("env", {})
        if self.film:
            tint = srgb(sun["color"]) if sun else (1.0, 0.95, 0.85)
            stage.actor_lights.use(look.of_place(srgb(env.get("fog", (0.6, 0.6, 0.7))), tint, bool(env.get("sky"))))
            stage.ground_mist(0.34 if self.backdrop else 0.0, self.floor)
        level = SHADOW_LEVEL + env.get("ambient_energy", 0.26)
        ambient = srgb(env.get("ambient", (0.46, 0.44, 0.52)))
        if self.film and env.get("sky"):
            level *= 1.3                                    # hustší koruny vrhají plný stín: bez světla z oblohy by pod nimi byla tma
        top = max(ambient) or 1.0
        ambient = tuple(c / top * level for c in ambient)
        if sun:
            x, y, z = sun["from"]
            color = srgb(sun["color"])
            bright = 0.2126 * color[0] + 0.7152 * color[1] + 0.0722 * color[2]
            tone = power * (0.9 + 0.25 * sun["energy"])         # jas slunce na ploše kolmé ke slunci (plný tón od 0,42)
            stage.sun(math.degrees(math.atan2(y, x)), math.degrees(math.asin(max(-1.0, min(1.0, z)))), color,
                      tone / (0.62 * max(bright, 0.05)), ambient, gain=SUN_GAIN)
        fog = srgb(env.get("fog", (0.6, 0.6, 0.7)))
        density = max(0.002, env.get("fog_density", 0.02))
        if env.get("sky"):
            high = _vivid(srgb(env.get("sky_top", env["fog"])), 1.75, 2.1)
            low = _vivid(srgb(env.get("sky_horizon", env["fog"])), 1.15, 2.1)
            low = tuple(a * 0.72 + b * 0.28 for a, b in zip(low, high))
            stage.sky(low, high)
            far = tuple(a * 0.35 * 1.6 + b * 0.65 for a, b in zip(fog, low))
            start, reach = (13.0, 2.0) if self.film else (FOG_START, 3.4)        # film má za místem pozadí: vzduch musí být vidět dřív
            stage.fog(min(1.0, FOG_AMOUNT * haze), start / max(1.0, haze), start + reach / density, far)
            stage.contrast((0.5 if self.film else 1.0) * DAY_BLACK * min(1.0, power), DAY_WHITE)
            stage.painted_clouds(0.7 if self.film else 0.0)
        elif self.film:
            # aréna bez oblohy: barva její mlhy se rozloží na světlý obzor a tmavší výšku, vzduch u země zůstane čistý
            horizon, high = look.shade(fog, 1.15, 2.1), look.shade(fog, 1.25, 0.42)
            stage.sky(horizon, high, look.mix(horizon, high, 0.62))
            stage.fog(min(1.0, 0.72 * haze), 6.0, 1.0 / density, look.shade(fog, 1.1, 1.5))
            stage.contrast(0.006, 0.84)
            stage.painted_clouds(0.45)
        else:
            stage.sky(fog, fog)
            stage.fog(min(1.0, 0.85 * haze), 2.0, 2.3 / density, fog)
            stage.contrast(0.006, 0.94)

    def _water(self, record: dict):
        if self.water_material is None:
            deep = srgb(record.get("shallows", (0.2, 0.53, 0.51)))
            light = srgb(record.get("ripple_tint", (0.6, 0.8, 0.78)))
            foam = srgb(record.get("foam_color", (0.88, 0.93, 0.92)))
            self.water_material = self.stage.water_material(deep, light, foam)
        return self.water_material


#: Výkyv koruny stromu v poryvu větru (stupně při síle 1). Pod 4° ho v záběru s pohybem kamery divák nepozná.
SWAY_DEGREES = 5.5


#: Dál než tolik metrů od hráče, bosse a postav stojí zjednodušené podoby stromů.
FLORA_NEAR = 12.0


#: Blíž než tolik metrů ke kameře mají stromy a keře jemné listí (průhledné karty – drahé, jen pro pár kusů).
FLORA_FINE = 8.0


def _flora_nodes(name: str, library, fine=None):
    """Geometry nodes: na každý bod síťky postaví model z knihovny, natočený a zvětšený podle atributů rot a scale.
    fine = knihovna s jemnou podobou modelu pro body, které mají zapnutý atribut fine (stromy u kamery)."""
    group = bpy.data.node_groups.new("FilmFlora_" + name, "GeometryNodeTree")
    group.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    group.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nodes, links = group.nodes, group.links
    source, out = nodes.new("NodeGroupInput"), nodes.new("NodeGroupOutput")

    def attribute(name: str, kind: str = "FLOAT_VECTOR"):
        read = nodes.new("GeometryNodeInputNamedAttribute")
        read.data_type = kind
        read.inputs["Name"].default_value = name
        return read.outputs["Attribute"]

    def stand(collection, chosen=None):
        model = nodes.new("GeometryNodeCollectionInfo")
        model.transform_space = "ORIGINAL"
        model.inputs["Collection"].default_value = collection
        place = nodes.new("GeometryNodeInstanceOnPoints")
        links.new(source.outputs[0], place.inputs["Points"])
        links.new(model.outputs[0], place.inputs["Instance"])
        links.new(attribute("rot"), place.inputs["Rotation"])
        links.new(attribute("scale"), place.inputs["Scale"])
        if chosen is not None:
            links.new(chosen, place.inputs["Selection"])
        return place.outputs[0]

    if fine is None:
        links.new(stand(library), out.inputs[0])
        return group
    near, rest, both = attribute("fine", "BOOLEAN"), nodes.new("FunctionNodeBooleanMath"), nodes.new("GeometryNodeJoinGeometry")
    rest.operation = "NOT"
    links.new(near, rest.inputs[0])
    links.new(stand(library, rest.outputs[0]), both.inputs[0])
    links.new(stand(fine, near), both.inputs[0])
    links.new(both.outputs[0], out.inputs[0])
    return group


class Flora:
    """Stromy, keře a kameny místa přesně podle hry: stejný model, poloha, natočení i měřítko (matice z vývozu).

    Každý druh modelu je jeden objekt s body a geometry nodes, které na body postaví instance modelu. Tisíce
    samostatných objektů by Blender zdržovaly při každé změně scény (desetiny vteřiny na snímek); takhle je
    les skoro zadarmo a kývání ve větru mění jen atribut natočení.
    """

    def __init__(self, stage: kit.Stage, records: list, offset: Vector, anchors=None) -> None:
        """anchors = místa děje: s nimi se do obrazu kreslí filmové varianty modelů, None = herní modely."""
        self.stage, self.objects, self._swaying = stage, {}, None
        groups: dict[str, list] = {}
        for record in records:
            groups.setdefault(record["model"], []).append(record["m"])
        self.items = []                                 # (druh, poloha) každé instance
        self._fine = {}                                 # které instance mají právě jemné listí
        self._data = {}
        for name, matrices in groups.items():
            try:
                holder = stage.model(name)
            except FileNotFoundError:
                continue
            library = stage._library[name]
            bpy.data.objects.remove(holder)
            kind = "rock" if name.startswith("rock") else ("bush" if name.startswith("bush") else "tree")
            loc, rot, scale = [], [], []
            for m in matrices:
                matrix = Matrix(((m[0], m[1], m[2], m[3]), (m[4], m[5], m[6], m[7]), (m[8], m[9], m[10], m[11]),
                                 (0.0, 0.0, 0.0, 1.0)))
                at, quat, size = matrix.decompose()
                loc.append(tuple(at + offset))
                rot.append(tuple(quat.to_euler()))
                scale.append(tuple(size))
                self.items.append((kind, at + offset))
            loc, rot, scale = (np.array(a, np.float32) for a in (loc, rot, scale))
            film = anchors is not None and name in greenery.VARIANTS and greenery.ready()
            groups = greenery.split(name, loc, anchors, FLORA_NEAR) if film else {name: np.arange(len(loc))}
            for key, pick in groups.items():
                mesh = bpy.data.meshes.new("flora_" + key)
                mesh.from_pydata(loc[pick].tolist(), [], [])
                mesh.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rot[pick].ravel())
                mesh.attributes.new("scale", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", scale[pick].ravel())
                obj = stage.add("flora_" + key, mesh)
                plain = obj.modifiers.new("flora", "NODES")
                plain.node_group = _flora_nodes(name, library)
                if film:                                      # paprsky scén vidí herní model, obraz filmový
                    plain.show_render = False
                    fine = obj.modifiers.new("film", "NODES")
                    close = greenery.library(stage, key + "-fine") if name in greenery.FAR and not key.endswith("-far") else None
                    if close:
                        mesh.attributes.new("fine", "BOOLEAN", "POINT")
                        self._fine[key] = np.zeros(len(pick), bool)
                    fine.node_group = _flora_nodes(key, greenery.library(stage, key), close)
                    fine.show_viewport = False
                self.objects[key] = obj
                self._data[key] = (kind, loc[pick], rot[pick])
        if self._fine:
            stage.finishers.append(self)

    def __len__(self) -> int:
        return len(self.items)

    def positions(self, kind: str) -> list[Vector]:
        """Polohy (paty) všech stromů ("tree"), keřů ("bush") nebo kamenů ("rock")."""
        return [at.copy() for k, at in self.items if k == kind]

    def sway(self, strength: float, near, radius: float, wind=(1.0, 0.35)) -> None:
        """Stromy (a slaběji keře) v okruhu radius kolem near se kývají ve větru (wind = směr x, y); poryv běží
        krajinou jako vlna."""
        center = np.array(tuple(near), np.float32)
        d = np.array((wind[0], wind[1]), np.float32)
        self.wind = d / (np.linalg.norm(d) + 1e-6)
        self._swaying = []
        for name, (kind, loc, rest) in self._data.items():
            if kind == "rock":
                continue
            close = np.linalg.norm(loc[:, :2] - center[:2], axis=1) <= radius
            if close.any():
                amount = strength * (0.6 if kind == "bush" else 1.0)
                index = np.nonzero(close)[0]
                self._swaying.append((self.objects[name], index, loc, rest, amount, _euler_matrices(rest[index])))
        if self not in self.stage.tickers:
            self.stage.tickers.append(self)

    def finish(self, stage: kit.Stage) -> None:
        """Stromy u kamery dostanou jemné listí (stejný strom, jen hladší obrys)."""
        at = np.array(tuple(stage.cam.matrix_world.translation), np.float32)
        for key, now in self._fine.items():
            near = np.linalg.norm(self._data[key][1] - at, axis=1) < FLORA_FINE
            if (near != now).any():
                self._fine[key] = near
                data = self.objects[key].data
                data.attributes["fine"].data.foreach_set("value", near)
                data.update()

    def tick(self, stage: kit.Stage) -> None:
        t = stage.time
        axis = np.array((-self.wind[1], self.wind[0], 0.0), np.float32)       # sklon po větru = otočení kolem této osy
        k = np.array(((0, -axis[2], axis[1]), (axis[2], 0, -axis[0]), (-axis[1], axis[0], 0)), np.float32)
        for obj, index, loc, rest, amount, base in self._swaying or ():
            p = loc[index]
            wave = (p[:, :2] @ self.wind) * 0.12 + (index % 17) * 0.21
            # poryv běží krajinou jako vlna (stejným směrem a rychlostí jako vlny v trávě), koruna se v něm ohne
            # po větru a chvěje se; mezi poryvy se strom skoro narovná
            gust = np.clip(np.sin(t * 1.25 - wave) * 0.75 + 0.35, 0.0, None) ** 1.3
            shiver = np.sin(t * 3.4 - wave * 1.7 + index) * 0.2 + np.sin(t * 6.1 + index * 2.1) * 0.08
            angle = np.radians(SWAY_DEGREES) * amount * (0.12 + gust + shiver * (0.4 + gust))
            s, c = np.sin(angle)[:, None, None], (1 - np.cos(angle))[:, None, None]
            turn = np.eye(3, dtype=np.float32)[None] + s * k[None] + c * (k @ k)[None]          # Rodrigues
            m = turn @ base
            rot = rest.copy()
            rot[index, 0] = np.arctan2(m[:, 2, 1], m[:, 2, 2])
            rot[index, 1] = np.arcsin(np.clip(-m[:, 2, 0], -1, 1))
            rot[index, 2] = np.arctan2(m[:, 1, 0], m[:, 0, 0])
            obj.data.attributes["rot"].data.foreach_set("vector", rot.ravel())
            obj.data.update()


def _euler_matrices(euler: np.ndarray) -> np.ndarray:
    """Eulerovy úhly XYZ (jako v Blenderu, R = Rz·Ry·Rx) → matice N×3×3."""
    cx, cy, cz = np.cos(euler).T
    sx, sy, sz = np.sin(euler).T
    m = np.empty((len(euler), 3, 3), np.float32)
    m[:, 0, 0], m[:, 0, 1], m[:, 0, 2] = cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz
    m[:, 1, 0], m[:, 1, 1], m[:, 1, 2] = cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz
    m[:, 2, 0], m[:, 2, 1], m[:, 2, 2] = -sy, sx * cy, cx * cy
    return m

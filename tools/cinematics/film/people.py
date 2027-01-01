"""Sochané tělo loutky: vymodelovaná postava (people_sculpt.py) oblečená na klouby a pohyb z film/puppet.py.

Loutka počítá pózu jako dřív a na konci snímku sem předá matice kloubů. Tady z nich vznikne plynulé tělo:
- povrch jde za vahami kostí; ramena, lokty a krk mají mezikost (půl natočení), takže se ohyb nezlomí ani neztenčí;
- hábit leží jako hladká látka na mřížce Actor._skirt, sklady se nad napnutým kolenem vyhladí;
- ruce mají prsty: volná visí uvolněně, gesto otevře dlaň, pěst sevře hůl podle jejího skutečného sklonu;
- manžety, cíp kapuce a špička klobouku dojíždějí;
- oči, obočí a ústa jsou tvary položené na výškovou mapu tváře a přecházejí plynule, ne výměnou obrázků.
"""
from __future__ import annotations

import json
import math

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Matrix, Quaternion, Vector

from . import kit
from .cloth import Drape
from .motion import smoothstep, wobble
from .timeline import clamp, lerp

#: Ústa: (půlšířka, prohnutí koutků, otevření, zuby).
MOUTHS = {"neutral": (2.5, .25, 0, 0), "smile": (3.7, 1.25, 0, 0), "frown": (3.1, -1.05, 0, 0), "open": (3.0, .45, 3.5, .7),
          "o": (1.75, 0, 3.1, 0), "grin": (4.2, 1.45, 2.5, 1)}
DOWN = Vector((0.0, 0.0, -1.0))
#: Od tohoto semínka výš je postava s více podobami obyvatel v pozadí (jiné barvy, vlasy a díly oblečení); níž podoba ze hry.
CROWD = 40


def available(name: str) -> bool:
    return (kit.WORK / "people" / f"{name}.json").exists()


def _turn(axis: str, degrees: float) -> Matrix:
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def _between(a: Matrix, b: Matrix, w: float = 0.5) -> Matrix:
    """Mezikost: stojí v kloubu b, natočená mezi a a b."""
    m = a.to_quaternion().slerp(b.to_quaternion(), w).to_matrix().to_4x4()
    m.translation = b.translation
    return m


def _load(stem, tag: str, image=None, hide=()):
    """Síť dílny. image = obrázek podoby, hide = vynechané skupiny dílů (čísla)."""
    with np.load(stem.with_suffix(".npz")) as archive:
        data = dict(archive)
    if hide:
        keep = ~np.isin(data["group"], hide)
        data.update({k: data[k][keep] for k in ("faces", "soft", "uv")})
    mesh = bpy.data.meshes.new(tag)
    mesh.from_pydata(data["vertices"].tolist(), [], data["faces"].tolist())
    mesh.polygons.foreach_set("use_smooth", data["soft"])
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", data["uv"].astype(np.float32).ravel())
    mesh.materials.append(kit.puppet_material(image or stem.with_suffix(".png"), tag))
    if "egg" in data:                                         # hranice stínu na tváři má být čistá křivka
        normals = np.empty((len(mesh.vertices), 3), np.float32)
        mesh.vertex_normals.foreach_get("vector", normals.ravel())
        quads = data["faces"].reshape(-1, 4)
        for start, stop in data["calm"]:                      # velké hmoty látky: průměr se sousedy, ať stín není po ploškách
            near = quads[(quads[:, 0] >= start) & (quads[:, 0] < stop)] - start
            part = normals[start:stop]
            for _ in range(7 if len(near) else 0):            # vynechaná skupina nemá stěny
                mean = part[near].sum(1)
                part = np.stack([np.bincount(near.ravel(), np.repeat(mean[:, k], 4), stop - start) for k in range(3)], 1)
                part /= np.maximum(np.linalg.norm(part, axis=1, keepdims=True), 1e-6)
            normals[start:stop] = part
        part = slice(int(data["egg_at"]), int(data["egg_at"]) + len(data["egg"]))
        normals[part] = normals[part] * 0.2 + data["egg"] * 0.8
        mesh.normals_split_custom_set_from_vertices(normals.tolist())
    return data, mesh


def _gem_material(image, name: str):
    """Krystal hole svítí sám (bez stínování). Uzly flash a fade má stejné jako kit.puppet_material, mizí tedy s postavou."""
    mat = kit._new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    tex = nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation = bpy.data.images.load(str(image), check_existing=True), "Closest"
    flash = nodes.new("ShaderNodeMix")
    flash.name, flash.data_type = "flash", "RGBA"
    flash.inputs["Factor"].default_value = 0.0
    flash.inputs["B"].default_value = (1, 1, 1, 1)
    links.new(tex.outputs["Color"], flash.inputs["A"])
    fade = nodes.new("ShaderNodeMath")
    fade.name, fade.operation = "fade", "MULTIPLY"
    fade.inputs[1].default_value = 1.0
    links.new(tex.outputs["Alpha"], fade.inputs[0])
    kit._finish(mat, flash.outputs["Result"], fade.outputs[0])
    return mat


class Body:
    def __init__(self, stage: kit.Stage, actor) -> None:
        folder = kit.WORK / "people"
        self.stage, self.actor = stage, actor
        self.meta = meta = json.loads((folder / f"{actor.name}.json").read_text(encoding="utf-8"))
        tag = f"FilmBody_{actor.tag}"
        looks = meta["looks"]
        k = 1 + (actor.seed - CROWD) % (len(looks) - 1) if len(looks) > 1 and actor.seed >= CROWD else 0
        self.look = look = looks[k]
        data, self.mesh = _load(folder / actor.name, tag, folder / f"{actor.name}~{k}.png" if k else None,
                                [i for i, g in enumerate(meta["groups"]) if g and g not in look.get("show", ())])
        meta["face"] = {**meta["face"], **look.get("face", {})}
        self.obj = stage.add(tag, self.mesh)
        self.mats = [self.mesh.materials[0]]
        self.objects = [self.obj]
        self.order = meta["order"]
        self.rest = {name: Vector(p) for name, p in meta["bones"].items()}
        pivots = np.array([meta["bones"][n] for n in self.order], np.float32)
        ids, weights, rest = data["bones"], data["weights"], data["vertices"].astype(np.float32)
        self.vertices = np.empty_like(rest)
        self.groups = []
        for j in range(weights.shape[1]):
            pick = np.flatnonzero((weights[:, j] > 0) & (ids[:, j] != self.order.index("skirt")))
            ix = ids[pick, j]
            local = np.ones((len(ix), 4), np.float32)
            local[:, :3] = rest[pick] - pivots[ix]
            self.groups.append((pick, ix, local * weights[pick, j, None]))
        self.drapes, start = [], 0
        for at, n in zip(data["cloth_at"], data["cloth_n"]):
            drape = Drape(*(data[k][start:start + n] for k in ("cloth_u", "cloth_s", "cloth_out")))
            drape.shape(data["cloth_net"])                    # klidová délka látky
            self.drapes.append((slice(int(at), int(at + n)), drape))
            start += n
        thighs = [self.order.index(f"thigh_{which}") for which in ("a", "b")]
        self.legged = bool(np.isin(ids[weights > 0], thighs).any())      # má nohavice, suknice na nich leží
        # Testovat skutečné polygony včetně nártu a zlatého lemu, až po deformaci a skladech.
        self.boot_meshes = []
        for name in ("boot_a", "boot_b", "skirt"):
            mask = (ids[:, 0] == self.order.index(name))
            if name == "skirt":
                outer = self.drapes[0][0]
                mask[:outer.start] = mask[outer.stop:] = False
            faces = data["faces"][mask[data["faces"]].all(axis=1)]
            pick, local = np.unique(faces.ravel(), return_inverse=True)
            self.boot_meshes.append((pick, local.reshape(-1, 4).tolist()))
        legs = [self.order.index(f"{part}_{which}") for part in ("knee", "shin") for which in ("a", "b") if f"{part}_{which}" in self.order]
        faces = data["faces"][np.isin(ids[:, 0], legs)[data["faces"]].all(axis=1)]
        pick, local = np.unique(faces.ravel(), return_inverse=True)
        self.leg_mesh = (pick, local.reshape(-1, 4).tolist()) if len(faces) and not self.legged else None
        self._clear_setup(rest)
        self.staff = None
        if meta["staff"]:
            rod, mesh = _load(folder / f"{actor.name}_staff", tag + "_staff")
            mesh.materials.append(_gem_material(folder / f"{actor.name}_staff.png", tag + "_gem"))
            self.mats += list(mesh.materials)
            mesh.polygons.foreach_set("material_index", rod["gem"].astype(np.int32))
            self.staff = stage.add(tag + "_staff", mesh)
        self.tool = None                                      # knížka nebo kladivo: předmět (Prop), který postava drží od začátku
        if meta["tool"]:
            _, mesh = _load(folder / f"{actor.name}_tool", tag + "_tool")
            turn = _turn("Z", -22.5)                          # ruka s předmětem je pootočená (viz _hand)
            mesh.transform(turn)
            self.tool_grip = turn @ Vector((-3.2, 0.0, -5.6)) * actor.dims.get("hand_k", 1.0)
            self.tool = stage.add(tag + "_tool", mesh)
            self.mats += list(mesh.materials)
            self.tool.scale = (actor.unit,) * 3
        self.face = _Face(stage, tag, meta, data["face"], self.mats[0], actor)
        self.objects.append(self.face.obj)
        self.state = {}
        self.jaw = 0.0

    def show(self, shown: bool) -> None:
        for obj in self.objects + ([self.staff] if self.staff else []):
            obj.hide_render = not shown

    def _wob(self, name: str, target: float, omega: float, zeta: float, dt: float, reset: bool) -> float:
        s = self.state.setdefault(name, [target, 0.0])
        if reset:
            s[0], s[1] = target, 0.0
        else:
            s[0], s[1] = wobble(s[0], s[1], target, omega, zeta, dt)
        return s[0]

    def pose(self, root: Matrix, spine: dict, arms: dict, legs: dict, grips: dict, staff: Matrix | None, net, dt: float, snap: bool) -> None:
        """Matice jsou v jednotkách loutky vůči root. grips: ruka → (otevření 0..1, drží hůl, drží předmět)."""
        M = dict(spine)
        chest, head = M["chest"], M["head"]
        M["neck"] = _between(chest, head)
        M["jaw"] = head @ Matrix.Translation((0, 0.15 * self.jaw, -0.36 * self.jaw))
        inverse = root.inverted()
        rod = (inverse.to_3x3() @ (staff.to_3x3() @ Vector((0, 0, 1)))).normalized() if staff is not None else None
        for which, s in (("a", 1), ("b", -1)):
            upper, fore, hand = arms[which]
            M[f"upper_{which}"], M[f"fore_{which}"] = upper, fore
            M[f"sh_{which}"], M[f"el_{which}"] = _between(chest, upper), _between(upper, fore)
            # Manžeta visí: okraj rukávu klesne kolmo k předloktí a dojíždí za rukou.
            turn = fore.to_3x3()
            sag = turn.transposed() @ DOWN
            sag = Vector((self._wob(f"cx_{which}", sag.x, 13, .4, dt, snap), self._wob(f"cy_{which}", sag.y, 13, .4, dt, snap), 0)) * 2.7
            M[f"cuff_{which}"] = fore @ Matrix.Translation(sag + (self.rest[f"cuff_{which}"] - self.rest[f"fore_{which}"]))
            M |= self._hand(which, s, fore, hand, rod, *grips[which], dt, snap)
        M |= {k: v for k, v in legs.items() if k in self.rest}
        for which in ("a", "b"):
            M[f"knee_{which}"] = _between(legs[f"thigh_{which}"], legs[f"shin_{which}"])
        if self.meta["tail"]:
            self._tail(M, root, head, dt, snap)
        M["skirt"] = Matrix.Identity(4)
        matrices = np.array([M[name] for name in self.order], np.float32)[:, :3]
        out = self.vertices
        out.fill(0)
        for pick, ix, local in self.groups:
            out[pick] += np.einsum("ijk,ik->ij", matrices[ix], local)
        thighs = [(np.array(M[f"thigh_{w}"].translation, "f"), np.array(M[f"knee_{w}"].translation, "f"), 5.0, 6.0) for w in ("a", "b")]
        for where, drape in self.drapes:
            points = drape.shape(net)
            out[where] = drape.over(points, thighs) if self.legged else points

        def surface(mesh):
            pick, faces = mesh
            return BVHTree.FromPolygons(out[pick].tolist(), faces)
        boots = [surface(m) for m in self.boot_meshes[:2]]
        self._clear(out, net, boots + ([surface(self.leg_mesh)] if self.leg_mesh else []), dt, snap)
        cloth = surface(self.boot_meshes[-1])
        self.boot_hits = [len(cloth.overlap(boot)) for boot in boots]
        self.mesh.vertices.foreach_set("co", out.ravel())
        self.mesh.update()
        self.obj.matrix_world = root
        self.face.obj.matrix_world = root @ head
        if self.staff:
            self.staff.hide_render = staff is None
            if staff is not None:
                self.staff.matrix_world = staff

    def _clear_setup(self, rest) -> None:
        """Sousedé vrcholů svrchní látky a nejbližší vrchol svrchní látky pro každou další vrstvu (podšívka, lem)."""
        where, drape = self.drapes[0]
        self.clear_axis, self.clear_down = (m.reshape(len(m), 5, 12).sum(2) for m in (drape.at, drape.ds))
        pick, faces = self.boot_meshes[-1]
        quads = pick[np.array(faces)] - where.start
        edges = np.concatenate([quads[:, [i, (i + 1) % 4]] for i in range(4)])
        edges = np.unique(np.sort(np.concatenate((edges, edges[:, ::-1])), axis=1), axis=0)
        # vrcholy na švu kresby jsou v síti dvakrát: bez spojení by se tam látka při odsunutí roztrhla
        _, first, same = np.unique(np.round(rest[where], 3), axis=0, return_index=True, return_inverse=True)
        self.clear_same = same.ravel()
        edges = self.clear_same[edges]
        edges = edges[edges[:, 0] != edges[:, 1]]
        self.clear_edges = np.concatenate((edges, edges[:, ::-1]))
        self.clear_count = np.maximum(np.bincount(self.clear_edges[:, 0], minlength=len(first)), 1)
        self.clear_first = first
        self.clear_last = np.zeros(len(first), np.float32)
        self.clear_maps = []
        for other, _ in self.drapes[1:]:
            d = ((rest[other][:, None] - rest[where][first][None]) ** 2).sum(2)
            self.clear_maps.append((other, d.argmin(1)))

    def _clear(self, out, net, boots: list, dt: float, snap: bool) -> None:
        """Bota nikdy neproráží látku: hotová plocha hábitu (i se sklady) přes ni přejde s malou mezerou a kolem plynule povolí."""
        far, gap = 30.0, 1.0
        where = self.drapes[0][0]
        cloth = out[where][self.clear_first]
        # Směr ven = od osy hábitu v rovině prstence. Normála by se v záhybu mohla otočit dovnitř.
        rings = np.asarray(net, np.float32).reshape(5, 12, 3).mean(1)
        axis = (self.clear_axis @ rings)[self.clear_first]
        along = (self.clear_down @ rings)[self.clear_first]
        along /= np.maximum(np.linalg.norm(along, axis=1, keepdims=True), 1e-6)
        normal = cloth - axis
        normal -= along * (normal * along).sum(1, keepdims=True)
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-6)
        need = np.zeros(len(cloth), np.float32)
        for boot, (pick, _) in zip(boots, [*self.boot_meshes[:2], self.leg_mesh]):
            low, high = out[pick].min(0) - 3.0, out[pick].max(0) + 3.0
            ends = cloth + normal * far
            close = np.flatnonzero((np.maximum(cloth, ends) > low).all(1) & (np.minimum(cloth, ends) < high).all(1))
            for i in close:
                hit = boot.ray_cast(Vector(ends[i]), Vector(-normal[i]), far + gap)
                if hit[0] is not None:
                    need[i] = max(need[i], far + gap - hit[3])
        # V sedu, dřepu a kleku leží látka na nohou a bota pod lemem vykukuje přirozeně: tam se nic neodtlačuje.
        p = self.actor.p
        allow = far * (1.0 - smoothstep(0.15, 0.5, max(p["crouch"] * 0.7, p["sit"], p["kneel"], p["lie"]))) + 1e-3
        need = np.minimum(need, allow)
        if not snap:                                          # ven hned, zpátky se zpožděním jako látka
            need = np.maximum(need, self.clear_last * math.exp(-dt / 0.05))
        self.clear_last = np.where(need < 0.05, 0.0, need)
        if not self.clear_last.any():
            return
        a, b = self.clear_edges.T
        wide = need.copy()
        np.maximum.at(wide, a, need[b])                       # o jeden vrchol dál, ať hranou neprojde ani ploška mezi vrcholy
        soft = wide.copy()
        for _ in range(8 + int(1.6 * need.max())):            # čím dál bota látku odtlačí, tím širší oblouk kolem ní
            soft = np.maximum(wide, 0.99 * np.bincount(a, soft[b], len(soft)) / self.clear_count)
        push = normal * soft[:, None]
        out[where] += push[self.clear_same]
        for (other, near) in self.clear_maps:
            out[other] += push[near]

    def _hand(self, which: str, s: int, fore: Matrix, hand: Matrix, rod, open_: float, holds: bool, item: bool, dt: float, snap: bool) -> dict:
        """Dlaň a prsty. Model ruky má dlaň k tělu a palec dopředu; loutka otevřenou dlaň míří dozadu, palcem k tělu."""
        lift = smoothstep(-0.92, -0.35, (fore.to_3x3() @ DOWN).normalized().z)      # 0 = paže visí
        free = self._wob(f"free_{which}", 0.0 if holds else 1.0, 16, 1.0, dt, snap)
        flat = self._wob(f"flat_{which}", open_, 16, 1.0, dt, snap)
        twist = -90 * s * (lerp(0.3, 1.0, lift) * flat + 0.25 * (1 - flat)) * free
        m = hand @ _turn("Z", twist)
        if rod is not None and free < 0.999:                  # hřbet se natočí tak, aby pěst seděla kolem tyče
            grip = hand @ Vector((0, 0, -4))
            swing = (m.to_3x3() @ Vector((0, -1, 0))).normalized().rotation_difference(rod)
            if swing.angle > 1.0:                             # dál se zápěstí neohne, hůl leží v dlani šikmo
                swing = Quaternion(swing.axis, 1.0)
            swing = Quaternion().slerp(swing, 1 - free)
            m = Matrix.Translation(grip) @ swing.to_matrix().to_4x4() @ Matrix.Translation(-grip) @ m \
                @ Matrix.Translation(Vector((3.2 * s, 0, 1.6)) * (1 - free))
        curl = lerp(1.0, lerp(0.30, 0.05, lift), flat) if not item else self.meta.get("tool") or 0.72
        curl = self._wob(f"curl_{which}", curl, 16, 1.0, dt, snap)
        fix = self.actor.fingers.get(which)                   # dlaň na předmětu (film/touch.py): natočení a prsty dané úchopem
        w = fix["w"] if fix else 0.0
        if fix:
            at = m.translation.copy()
            m = m.to_quaternion().slerp(fix["turn"], w).to_matrix().to_4x4()
            m.translation = hand.translation if w > 0.5 else at.lerp(hand.translation, w * 2)
        rest, tag = self.rest, f"_{which}"
        step = lambda a, b: Matrix.Translation(rest[b + tag] - rest[a + tag])
        out = {"hand" + tag: m}
        # Ruka se otevírá od ukazováku a zavírá od malíčku; otevřená dlaň má prsty rozevřené do vějíře.
        fan = self._wob(f"fan_{which}", flat * free * lerp(0.25, 1.0, lift), 12, 0.9, dt, snap)
        for i in range(4):
            bend = self._wob(f"curl{i}_{which}", curl + (0.05 * i - 0.04) * free * (1 - 0.6 * flat), 21 - 2.5 * i, 1.0, dt, snap)
            bend = max(0.02, bend)
            out[f"f1{i}{tag}"] = m @ step("hand", f"f1{i}") @ _turn("X", (i - 1.4) * 7.5 * fan) @ _turn("Y", s * 84 * bend)
            out[f"f2{i}{tag}"] = out[f"f1{i}{tag}"] @ step(f"f1{i}", f"f2{i}") @ _turn("Y", s * 98 * bend)
        out["t1" + tag] = m @ step("hand", "t1") @ _turn("Z", -s * 62 * curl) @ _turn("X", 14 * curl - 16 * fan)
        out["t2" + tag] = out["t1" + tag] @ step("t1", "t2") @ _turn("Z", -s * 34 * curl) @ _turn("Y", s * 30 * curl)
        if fix:
            out["f1" + tag] = m @ step("hand", "f1") @ _turn("Y", s * lerp(84 * curl, fix["f1"], w))
            out["f2" + tag] = out["f1" + tag] @ step("f1", "f2") @ _turn("Y", s * lerp(98 * curl, fix["f2"], w))
            root = m @ step("hand", "t1")
            base = m.to_quaternion()
            first = (base.inverted() @ out["t1" + tag].to_quaternion()).slerp(fix["t1"], w)
            second = (base.inverted() @ out["t2" + tag].to_quaternion()).slerp(fix["t2"], w)
            for name, turn, spot in (("t1", first, root.translation), ("t2", second, None)):
                spot = out["t1" + tag] @ step("t1", "t2") if spot is None else Matrix.Translation(spot)
                out[name + tag] = Matrix.Translation(spot.translation) @ (base @ turn).to_matrix().to_4x4()
        return out

    def _tail(self, M: dict, root: Matrix, head: Matrix, dt: float, snap: bool) -> None:
        """Cíp kapuce nebo špička klobouku: řetízek dvou kostí, který se za pohybem hlavy zpozdí."""
        world = root @ head @ (self.rest["tail1"] - self.rest["head"])
        last = self.state.get("tail_at")
        speed = (world - last) / dt if last is not None and not snap else Vector((0, 0, 0))
        self.state["tail_at"] = world.copy()
        local = (root @ head).to_3x3().normalized().inverted() @ speed
        pitch = self._wob("tail_p", clamp(local.y * 9 - local.z * 6, -24, 24), 10, 0.3, dt, snap)
        roll = self._wob("tail_r", clamp(-local.x * 10, -26, 26), 10, 0.3, dt, snap)
        bend = _turn("X", pitch * 0.5) @ _turn("Y", roll * 0.5) @ _turn("Z", -roll * 0.6)
        at = head @ Matrix.Translation(self.rest["tail1"] - self.rest["head"]) @ bend
        M["tail1"] = at
        for k in range(2, self.meta["tail"] + 1):
            at = at @ Matrix.Translation(self.rest[f"tail{k}"] - self.rest[f"tail{k - 1}"]) @ bend @ bend
            M[f"tail{k}"] = at


class _Face:
    """Oči, obočí a ústa. Každá část je mřížka bodů v rovině tváře (x, z); hloubku jí dá výšková mapa hlavy."""

    def __init__(self, stage, tag: str, meta: dict, high, mat, actor) -> None:
        look = meta["face"]
        self.look, self.dims = look, actor.dims
        self.high, self.x0, self.z0, self.step = high, look["x0"], look["z0"], look["step"]
        width, height = meta["atlas"]
        self.parts, faces, inks, self.count = {}, [], [], 0

        def part(name: str, rows: int, cols: int, ink) -> None:
            start = self.count
            self.parts[name] = (start, rows, cols)
            for r in range(rows - 1):
                for c in range(cols - 1):
                    i = start + r * cols + c
                    faces.append((i, i + 1, i + cols + 1, i + cols))
                    inks.append(meta["inks"][ink(r, c) if callable(ink) else ink])
            self.count += rows * cols
        dark, mid, light = look["iris"]
        for e in ("l", "r"):
            part("white_" + e, 6, 15, "white")
            part("iris_" + e, 5, 25, lambda r, c: dark if r in (0, 1) or r == 3 else (light if 12 <= c < 24 and 14 <= c < 22 else mid))
            part("glint_" + e, 3, 13, "white")
            part("spark_" + e, 3, 9, look.get("spark", "ash"))
            part("lash_" + e, 4, 17, look["lash"])
            part("crease_" + e, 2, 13, look.get("crease", "tan"))
            part("brow_" + e, 5, 25, look["brow"])
            for line, ink in (("fold", "clay"), ("bag", "tan"), ("crow", "rust"), ("crow2", "rust")):     # vrásky
                if line[:4] in look.get("lines", ()):
                    part(f"{line}_{e}", 3, 11, look.get("line_ink", ink))
        part("hollow", 6, 19, "wine")
        part("tongue", 3, 13, "salmon")
        part("teeth", 2, 15, "white")
        part("lip", 3, 19, "clay")
        part("under", 2, 13, look.get("crease", "tan"))
        for k in range(2):
            if "fore" in look.get("lines", ()):
                part(f"fore{k}", 3, 17, look.get("line_ink", "rust"))
        skin, dim = look.get("skin", "peach"), look.get("crease", "tan")
        hole = look.get("nostril", "clay")
        part("nose", 18, 17, lambda r, c: skin if r < 13 else (hole if r in (14, 15) and c in (4, 5, 10, 11) else dim))
        self.mesh = mesh = bpy.data.meshes.new(tag + "_face")
        mesh.from_pydata([(0, 0, 0)] * self.count, [], faces)
        mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
        uv = np.repeat([((k * 8 + 4) / width, 4 / height) for k in inks], 4, axis=0).astype(np.float32)
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel())
        mesh.materials.append(mat)
        self.obj = stage.add(tag + "_face", mesh, shadow=False)
        self.co = np.zeros((self.count, 3), np.float32)
        self.mouth = None
        self._nose(actor.face_k if hasattr(actor, "face_k") else actor.dims.get("face", 1.0))

    def _nose(self, fk: float) -> None:
        """Nos: hřbet od kořene ke špičce, chřípí a spodek s nosními dírkami. Stojí na tváři pevně, stín na ni nevrhá."""
        n = {"top": 12.6, "tip": 8.7, "w0": 0.9, "w1": 1.75, "h0": 0.35, "h1": 1.9, "wing": 0.25, "drop": 0.75, "round": 0.0, **self.look["nose"]}
        k = fk / 0.86
        t = np.linspace(-1, 1, 17)
        q = np.concatenate((np.linspace(0, 1, 12), np.ones(6)))[:, None]
        phi = np.concatenate((np.zeros(12), np.linspace(0.3, 1.0, 6)))[:, None] * math.pi / 2
        s = np.clip((q - 0.45) / 0.55, 0, 1)
        s = s * s * (3 - 2 * s)
        high = n["h0"] * np.clip(q / 0.25, 0, 1) + (n["h1"] - n["h0"]) * q ** (1.5 - 0.5 * n["round"]) + n["round"] * np.exp(-((q - 0.9) / 0.16) ** 2)
        wide = (n["w0"] * np.clip(0.55 + q, 0, 1) + (n["w1"] - n["w0"]) * s) * (1 - 0.12 * np.sin(phi))
        body = np.maximum(0.0, 1 - np.abs(t) ** 2.1) ** (0.85 - 0.25 * s)
        wing = n["wing"] * s * np.exp(-((np.abs(t) - 0.74) / 0.17) ** 2)
        z = n["top"] + (n["tip"] - n["top"]) * q - n["drop"] * np.sin(phi) - 0.25 * s * np.exp(-((np.abs(t) - 0.74) / 0.2) ** 2)
        self._lay("nose", self.dims["mouth"][0] + t * wide * k, z * k * self.look.get("nose_z", 1.0), (high * body + wing) * np.cos(phi) * k - 0.12)

    def _lay(self, name: str, x, z, out) -> None:
        """Položí část na tvář: x, z v jednotkách hlavy, out = kolik nad kůží."""
        start, rows, cols = self.parts[name]
        x, z, out = (np.broadcast_to(v, (rows, cols)) for v in (x, z, out))
        nx, nz = self.high.shape
        u, v = np.clip((x - self.x0) / self.step, 0, nx - 1.001), np.clip((z - self.z0) / self.step, 0, nz - 1.001)
        i, j = u.astype(int), v.astype(int)
        a, b, h = u - i, v - j, self.high
        d = (h[i, j] * (1 - a) + h[i + 1, j] * a) * (1 - b) + (h[i, j + 1] * (1 - a) + h[i + 1, j + 1] * a) * b
        self.co[start:start + rows * cols] = np.stack((x, -d - out, z), -1).reshape(-1, 3)

    def pose(self, fk: float, lid: float, style: str, gaze, brows, shape: str, jaw: float, squint: float, dt: float, snap: bool) -> float:
        """Poskládá výraz. lid = otevření víček (1 = běžně), style = eye, happy, sad. Vrací otevření úst (pro čelist)."""
        dims = self.dims
        (ex, ez), (bx, bz) = dims["eye"], dims["brow"]
        drop, eye = self.look.get("drop", 0.0) * fk, self.look.get("eye_size", 1.0)
        ez, bz = ez - drop, bz - drop
        lift, slant = brows
        happy = clamp(lid) if style == "happy" else 0.0
        sad = clamp(lid) if style == "sad" else 0.0
        opening = 0.0 if style == "happy" else clamp(lid, 0.0, 1.35)
        o, wide = min(1.0, opening), max(0.0, opening - 1.0)
        o *= lerp(self.look.get("lid", 0.92), 1.0, min(1.0, wide * 4)) * (1 - 0.16 * squint)
        W, H = 3.25 * fk * eye * self.look.get("eye_w", 1.0), 4.55 * fk * eye * self.look.get("eye_h", 1.0) * (1 + 0.45 * wide)
        for e, sign in (("l", -1), ("r", 1)):
            cx, cz = sign * ex, ez + 0.1 * fk
            tilt = self.look.get("tilt", 0.0) * fk * sign / W       # vnější koutek výš (+) nebo níž (−)

            def curves(t):
                """Horní a dolní víčko v místě t (−1..1 napříč okem)."""
                arch = np.maximum(0.0, 1 - np.abs(t) ** 2.5) ** 0.42
                shut = lerp(-1.25 - 0.75 * (1 - t * t), -1.7 + 3.0 * (1 - np.abs(t) ** 2.2), happy) * fk
                top = lerp(shut, H * arch, o)
                low = lerp(shut, -H * 0.93 * arch, smoothstep(0.0, 0.4, o))
                top = top - (sad * 1.5 * fk * (0.5 + 0.5 * t * sign) + clamp(slant * 0.22, 0, 1) * 1.5 * fk * (0.5 - 0.5 * t * sign)) * o * arch
                return np.maximum(top, low), low
            t = np.linspace(-1, 1, 15)
            top, low = curves(t)
            v = np.linspace(0, 1, 6)[:, None]
            self._lay("white_" + e, cx + t * W, cz + low + (top - low) * v + tilt * t * W, 0.06)
            gx, gz = gaze[0] * 1.0 * fk, gaze[1] * 1.05 * fk - 0.1 * fk
            rx, rz = W * 0.785 * (1 - 0.35 * wide), H * 0.79 / (1 + 0.45 * wide) * (1 - 0.3 * wide)
            rx, rz = min(rx, rz * 0.8), min(rz, rx * 1.45)

            def disc(name, x0, z0, ax, az, rings, n, out):
                a = np.linspace(0, math.tau, n)
                x = np.clip(x0 + np.outer(rings, np.cos(a)) * ax, -W * 0.97, W * 0.97)
                high, down = curves(x / W)
                z = np.clip(z0 + np.outer(rings, np.sin(a)) * az, down, high)
                self._lay(name, cx + x, cz + z + tilt * x, out)
            disc("iris_" + e, gx, gz, rx, rz, (0, 0.3, 0.56, 0.86, 1.0), 25, 0.14)
            disc("glint_" + e, gx - 0.85 * fk, gz + 1.35 * fk, 0.85 * fk, 1.1 * fk, (0, 0.6, 1.0), 13, 0.24)
            disc("spark_" + e, gx + 0.95 * fk, gz - 1.5 * fk, 0.42 * fk, 0.52 * fk, (0, 0.6, 1.0), 9, 0.22)
            t = np.linspace(-0.93, 1.12, 17) * sign           # u nosu končí na oku, vnější koutek má krátkou řasu
            top, _ = curves(np.clip(t, -0.965, 0.965))
            outer = np.maximum(0.0, t * sign - 0.9) * self.look.get("flick", 1.0) * fk * 2.0
            thick = (0.42 + 0.72 * np.maximum(0, 1 - np.abs(t) ** 2.4)) * fk * self.look.get("lash_k", 1.0)
            band = np.array((-0.25, 0.15, 0.65, 1.0))[:, None]
            self._lay("lash_" + e, cx + t * W, cz + top + outer + thick * band + tilt * t * W, np.array((0.1, 0.55, 0.55, 0.05))[:, None])
            t = np.linspace(-0.78, 0.78, 13)
            top, _ = curves(t)
            self._lay("crease_" + e, cx + t * W, cz + tilt * t * W + top + (1.75 - 0.5 * t * t + np.array((0, 0.32))[:, None] * (1 - t * t)) * fk, 0.08 * o)
            t = np.linspace(-1, 1, 25)                          # −1 u nosu, +1 u spánku
            angle = math.radians(-slant * 3.0 + self.look.get("brow_tilt", 0.0))
            arch = (0.75 * self.look.get("brow_arch", 1.0) * (1 - t * t) - 0.35 * np.maximum(t, 0)) * fk
            bar = t * 3.55 * fk * self.look.get("brow_len", 1.0)
            bush = self.look.get("bush", 0.0)                   # husté obočí: silný vnější konec a střapatý okraj
            thick = np.interp(t, (-1, -0.7, 0.2, 1), (0.45, 0.85, 0.75, 0.12 + 0.5 * bush)) * fk * self.look.get("brow_size", 1.0)
            thick = thick * (1 + 0.42 * bush * (np.abs(np.sin(t * 6.5 + 0.8 * np.sin(t * 5 + sign))) ** 0.6 - 0.6))      # trsy
            x = bar * math.cos(angle) + arch * math.sin(angle)
            z = arch * math.cos(angle) - bar * math.sin(angle) + (lift + 4.5 * wide) * 0.85 * fk
            self._lay("brow_" + e, cx + sign * (x + (bx - ex)), bz + self.look.get("brow_z", 0.0) + z + thick * np.array((-1, -0.6, 0, 0.6, 1))[:, None],
                      np.array((0.0, 0.55, 0.8, 0.55, 0.0))[:, None] * (1 + bush))
        goal = list(MOUTHS.get(shape, MOUTHS["neutral"]))
        if jaw > 0.02:                                          # řeč: slabiky otevírají ústa, šířku drží výraz
            goal[2] = max(goal[2] * (0.8 + 0.3 * jaw), 3.3 * jaw) if shape in ("open", "o", "grin") else 3.3 * jaw
            goal[0] *= 1 - 0.14 * jaw
            goal[3] = max(goal[3], 0.5)
        if self.mouth is None or snap:
            self.mouth = goal
        k = 1 - math.exp(-dt / 0.045)
        self.mouth = [a + (b - a) * k for a, b in zip(self.mouth, goal)]
        half, bow, gap, teeth = self.mouth
        half, bow, gap = half * fk * self.look.get("mouth_w", 1.0), bow * fk, gap * fk
        mx, mz = dims["mouth"][0], dims["mouth"][1] + (0.25 + self.look.get("mouth_up", 0.0)) * fk

        def lips(t):
            line = bow * (t * t - 0.45)
            arch = np.maximum(0.0, 1 - np.abs(t) ** 2.3) ** 0.55
            return line + gap * 0.36 * arch, line - gap * 0.64 * arch
        t = np.linspace(-1, 1, 19)
        up, down = lips(t)
        over = min(0.3, gap * 0.14)                             # brada se s čelistí hne: otevřená ústa leží o chlup výš
        self._lay("hollow", mx + t * half, mz + down + (up - down) * np.linspace(0, 1, 6)[:, None], 0.05 + over)
        lines = self.look.get("lines", ())                      # jemné vrásky, ke konci mizí do ztracena
        t = np.linspace(0, 1, 11)
        stroke = 0.17 * fk * self.look.get("line_k", 1.0) * np.sin(math.pi * t) * np.array((-1, 0, 1))[:, None]
        for e, sign in (("l", -1), ("r", 1)):
            if "fold" in lines:                                 # od nosu ke koutku úst
                x = 3.3 + 1.9 * t ** 0.8 + max(0.0, half / fk - 2.6) * 0.55
                self._lay("fold_" + e, mx + sign * x * fk, mz + (3.0 - 3.6 * t + bow * 0.25) * fk + stroke, 0.09)
            if "bag" in lines:                                  # váček pod okem
                t2 = np.linspace(-0.7, 0.8, 11)
                self._lay("bag_" + e, sign * ex + sign * t2 * W, ez - H * 1.12 + 0.9 * t2 * t2 * fk + stroke, 0.07)
            if "crow" in lines:                                 # vějířek u vnějšího koutku
                for name, rise in (("crow_", 0.55), ("crow2_", -0.45)):
                    self._lay(name + e, sign * (ex + W * 1.2 + 1.7 * fk * t), ez + (rise * (0.5 + 1.6 * t) - 0.2) * fk + stroke, 0.08)
        if "fore" in lines:                                     # čelo; zvednuté obočí vrásky přitlačí k sobě
            t2 = np.linspace(-1, 1, 17)
            press = np.sin(math.pi * np.linspace(0, 1, 17)) * np.array((-1, 0, 1))[:, None] * 0.17 * fk * (1 + 0.25 * max(0.0, lift))
            for k in range(2):
                self._lay(f"fore{k}", mx + t2 * (5.4 - 1.3 * k) * fk, bz + (3.1 + 1.7 * k + 0.3 * lift - 0.5 * t2 * t2) * fk + press, 0.08)
        t = np.linspace(-0.62, 0.62, 13)
        _, down = lips(t)
        self._lay("tongue", mx + t * half, mz + down + np.maximum(0, gap * 0.42 * (1 - (t / 0.62) ** 2)) * np.array((0.1, 0.6, 1.0))[:, None], 0.13 + over)
        t = np.linspace(-0.82, 0.82, 15)
        up, _ = lips(t)
        self._lay("teeth", mx + t * half, mz + up - np.array((0, 1.0))[:, None] * min(0.95 * fk, gap * 0.34) * teeth * (1 - (t / 0.86) ** 6), 0.2 + over)
        t = np.linspace(-1.04, 1.04, 19)
        up, _ = lips(np.clip(t, -1, 1))
        thick = (0.34 - 0.18 * t * t) * fk
        self._lay("lip", mx + t * half, mz + up + thick * np.array((-0.8, 0.2, 1.0))[:, None], np.array((0.1, 0.32, 0.03))[:, None] + over)
        t = np.linspace(-0.45, 0.45, 13)
        _, down = lips(t)
        self._lay("under", mx + t * half, mz + down - (1.15 + np.array((0, 0.34))[:, None] * (1 - (t / 0.45) ** 2)) * fk, 0.05)
        self.mesh.vertices.foreach_set("co", self.co.ravel())
        self.mesh.update()
        return gap * self.look.get("jaw", 1.0)

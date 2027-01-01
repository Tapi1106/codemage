"""Vize při odemčení živlu Stín: měsíční noc, učňův dlouhý stín ožije, zvedne se a poslechne ho. Tajemné, ne strašidelné.

Místo: prolog, udusaný dvorek mezi Adiným domkem a Oltářem Sebe. Nízký měsíc visí na východě učni za zády, takže stín leží dlouhý
před ním na světlé zemi směrem k domku. Pravidlo filmu: stín je pořád týž učeň (stejná postava), jen jednou neposlechne, pak se
postaví, ukloní se a nakonec s ním dělá totéž co on – ve velkém.

   0,0–4,6   MĚSÍC A STÍN: učeň od pasu nahoru proti velkému měsíci, oči zavřené, zvedne dlaň do měsíčního světla. Kamera plynule
             obloukem k severu (k věži) a nahoru; měsíc odejde z obrazu a odhalí se, jak dlouhý stín leží přes dvorek.
   4,6–7,8   NEPOSLUŠNÝ STÍN: přes pravé rameno. Učeň ruku spustí a otevře oči – stín ji nechá nahoře a zamává.
   7,8–9,6   TVÁŘ: detail, oči dokořán, přeběhne po něm fialový odlesk.
   9,6–13,8  STÍN VSTÁVÁ: z učňovy levé strany zezadu, celý ležící stín v obraze. Odlepí se od země jako list papíru, naplní se,
             otevře oči a ukloní se. Učeň mu úklonu vrátí.
  13,8–18,4  ZATMĚNÍ (vrchol): od země proti měsíci; stín za učněm vyroste do obra, oba zvednou ruku a zakryjí měsíc, kolem
             zůstane fialová koróna a po dvorku se k obrovi stáhnou stíny z celé louky.
  18,4–22,0  KLID: měsíc je zpátky, stín leží u nohou. Učeň spustí ruku, zamává, kamera odjede a zvedne se: stín mu odpoví. Tma.

Jak to drží pohromadě: stín hraje druhá loutka hrdiny (Double). Dokud leží, kamera ji nevidí a na zemi se místo ní kreslí její
silueta: průmět kvádrů těla po měsíčním paprsku (stejně v plném renderu i v rychlém náhledu bez stínů). Vstávání je jediná matice:
svislá osa loutky se otočí ze směru stínu na zemi do výšky, takže se průmět spojitě změní v postavu. Tělo stínu je ploché, skoro
černé, světlo scény nepřijímá; jen hrany odvrácené od kamery mají slabý fialový lem a oči svítí. Hrdina sám skutečný stín nevrhá.

Co není ověřeno: celý film v pohybu (náhled dělá hlavní agent); stilly a lint prošly, viz commity.
"""
import math
import os

import bpy
import numpy as np

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location
from scenes._element import Dots, Ribbons, palette

V = kit.Vector
TAU = math.tau

META = {
    "id": "element_shadow", "duration": 22.0, "order": 508,
    "title": {"cs": "Stín", "en": "Shadow"},
    "trigger": "element:shadow",
    "locations": ["prologue"],
    "captions": [(18.6, 21.6, "I stín umí poslouchat.", "Even a shadow can obey.")],
    "sound": {"music": {"file": "abyss.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.4}},
}

#: Začátky záběrů.
MOONRISE, REBEL, FACE, RISE, ECLIPSE, CALM, END = 0.0, 4.6, 7.8, 9.6, 13.8, 18.4, 22.0
AZIMUTH, HEIGHT = 8.0, 21.0            # měsíc: odkud svítí
HERE = V((16.0, -10.1, 0.0))           # kde učeň stojí
UP = V((0.0, 0.0, 1.0))


def direction(azimuth: float, height: float = 0.0) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


AWAY = -direction(AZIMUTH)             # kam padá stín (a kam se učeň dívá)
LEFT = V((-AWAY.y, AWAY.x, 0.0))       # učňova levá ruka (drží hůl), jih


def spot(ahead: float, left: float = 0.0, up: float = 0.0) -> kit.Vector:
    """Bod vůči učni: vpřed po stínu, vlevo, nahoru."""
    return HERE + AWAY * ahead + LEFT * left + UP * up


# ---- stín ---------------------------------------------------------------------------------------------

def shade_material():
    """Tělo stínu: plochá, skoro černá fialová bez světla scény (stín světlo nepřijímá, jinak by v měsíci zesvětlal na lila),
    jen hrany odvrácené od kamery svítí (uzel glow = jak silně)."""
    mat = kit._new_material("ShadowSelf")
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    base = nodes.new("ShaderNodeRGB")
    base.outputs[0].default_value = (0.040, 0.030, 0.095, 1.0)
    lit = base.outputs[0]
    facing = nodes.new("ShaderNodeLayerWeight")
    facing.inputs["Blend"].default_value = 0.35
    glow = nodes.new("ShaderNodeValue")
    glow.name = "glow"
    glow.outputs[0].default_value = 0.0
    edge, _ = kit._vec(nodes, links, "SCALE", (0.30, 0.13, 0.60), scale=kit._math(
        nodes, links, "MULTIPLY", kit._math(nodes, links, "POWER", facing.outputs["Facing"], 5.0), glow.outputs[0]))
    total, _ = kit._vec(nodes, links, "ADD", lit, edge)
    kit._finish(mat, total)
    return mat


def shine_material(name: str, color):
    """Svítí sám a mlha na něj nesahá (oči, měsíc)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    shine, out = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
    if color is None:
        tint = nodes.new("ShaderNodeAttribute")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
    else:
        shine.inputs["Color"].default_value = (*color, 1.0)
    links.new(shine.outputs[0], out.inputs["Surface"])
    return mat


class Quads:
    """Čtyřúhelníky s barvou ve vrcholech, každý snímek nakreslené znovu (silueta stínu na zemi)."""

    def __init__(self, st, count: int, name: str) -> None:
        self.count, self.batch = count, []
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(0, 0, 0)] * (count * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(count)])
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh, self.obj = mesh, st.add(name, mesh, kit.flat_material("FilmFlatSolid"), shadow=False)

    def quads(self, points, colors) -> None:
        if len(points):
            self.batch.append((np.asarray(points, np.float32).reshape(-1, 4, 3), np.asarray(colors, np.float32).reshape(-1, 4, 4)))

    def flush(self) -> None:
        self.obj.hide_render = not self.batch
        if self.batch:
            points, colors = (np.concatenate([b[k] for b in self.batch])[:self.count] for k in (0, 1))
            co, tint = np.zeros((self.count, 4, 3), np.float32), np.zeros((self.count, 4, 4), np.float32)
            co[:len(points)], tint[:len(points)] = points, colors
            self.mesh.vertices.foreach_set("co", co.ravel())
            self.mesh.color_attributes["Color"].data.foreach_set("color", tint.ravel())
            self.mesh.update()
        self.batch = []


class Double:
    """Učňův stín: táž loutka, jen z ní je buď neviditelný předmět vrhající stín, nebo tmavá postava.

    rise   0 = průmět na zemi, 1 = stojí; foot = kde má nohy, size = zvětšení, face = +1 dívá se jako učeň, -1 proti němu,
    solid  False = kamera ho nevidí a místo něj leží na zemi jeho silueta: průmět kvádrů těla po měsíčním paprsku, kreslený
    jako tmavé plošky (stejně v plném renderu i v rychlém náhledu bez stínů, takže se stín při vstávání plynule změní v postavu).
    """

    def __init__(self, st, seed: int) -> None:
        self.actor = Actor(st, "hero", seed=seed)
        self.foot, self.rise, self.size, self.face, self.solid, self.eyes, self.glow = HERE.copy(), 0.0, 1.0, 1.0, False, 0.0, 0.0
        self.stretch = 1 / math.tan(math.radians(HEIGHT))
        self.mat = shade_material()
        tops = [*self.actor._parts.values(), self.actor.skirt, self.actor.staff]
        self.root = bpy.data.objects.new("stin", None)
        st.scene.collection.objects.link(self.root)
        self.tops = tops
        for obj in tops:
            obj.parent = self.root
        self.body = [o for o in self.actor._all if o not in self.actor.face.values()]
        for obj in self.body:
            obj.data.materials[0] = self.mat
        self.eye = kit.quad_mesh("oko_stinu", -3.0, -4.2, 3.0, 4.2)
        self.eye.materials.append(shine_material("ShadowEye", (0.92, 0.72, 1.0)))
        self.cast, self.ray, self._faces = Quads(st, 360, "silueta_stinu"), np.array(tuple(direction(AZIMUTH, HEIGHT)), np.float32), {}
        st.tickers.append(self)

    def world(self, obj):
        """Světová matice dílu i bez přepočtu scény: vršky nastavuje loutka přímo, díly na nich (klobouk, palec, hůl) sedí pevně."""
        if obj.parent is None or obj.parent is self.root:
            return obj.matrix_world
        return self.world(obj.parent) @ obj.matrix_parent_inverse @ obj.matrix_basis

    def faces(self, mesh) -> np.ndarray:
        """Indexy vrcholů po čtveřicích (trojúhelník opakuje vrchol, mnohoúhelník se rozpadne na vějíř)."""
        found = self._faces.get(mesh.name)
        if found is None or len(found) == 0 and len(mesh.polygons):
            loops = np.zeros(len(mesh.loops), np.int32)
            mesh.loops.foreach_get("vertex_index", loops)
            rows = []
            for poly in mesh.polygons:
                idx = list(loops[poly.loop_start:poly.loop_start + poly.loop_total])
                if len(idx) <= 4:
                    rows.append((idx + idx[-1:] * 4)[:4])
                else:
                    rows.extend((idx[0], idx[i], idx[i + 1], idx[i + 1]) for i in range(1, len(idx) - 1))
            found = self._faces[mesh.name] = np.array(rows, np.int32).reshape(-1, 4)
        return found

    def silhouette(self) -> None:
        """Stín na zemi: každá stěna těla promítnutá po paprsku měsíce na rovinu u nohou."""
        floor, ray = self.foot.z + 0.012, self.ray
        tint = np.empty((0, 4, 4), np.float32)
        for obj in self.body:
            if obj.hide_render or obj.type != "MESH" or not len(obj.data.polygons):
                continue
            faces = self.faces(obj.data)
            co = np.zeros(len(obj.data.vertices) * 3, np.float32)
            obj.data.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3) @ np.array(self.world(obj).to_3x3().transposed(), np.float32) + np.array(tuple(self.world(obj).translation), np.float32)
            co -= ray * ((co[:, 2:] - floor) / ray[2])
            co[:, 2] = floor
            tint = np.empty((len(faces), 4, 4), np.float32)
            tint[:] = (0.040, 0.046, 0.105, 1.0)
            self.cast.quads(co[faces], tint)

    def matrix(self):
        """Loutka stojí na HERE. Svislá osa se sklápí do stínu, hloubka těla leží pořád ve směru stínu."""
        angle = math.radians(max(0.7, 90.0 * self.rise))
        length = 1.0 + (self.stretch - 1.0) * (1 - ease(clamp(self.rise)))
        tall = (AWAY * math.cos(angle) + UP * math.sin(angle)) * length
        m = kit.Matrix.Identity(3)
        for row in range(3):                              # M = S·Sᵀ + face·A·Aᵀ + tall·Uᵀ
            for col in range(3):
                m[row][col] = self.size * (LEFT[row] * LEFT[col] + self.face * AWAY[row] * AWAY[col] + tall[row] * UP[col])
        m = m.to_4x4()
        return kit.Matrix.Translation(self.foot + UP * 0.03 * (1 - self.rise)) @ m @ kit.Matrix.Translation(-HERE)

    def reset(self) -> None:
        for obj in self.tops:
            obj.matrix_parent_inverse = kit.Matrix.Identity(4)

    def tick(self, st) -> None:
        self.mat.node_tree.nodes["glow"].outputs[0].default_value = self.glow
        self.actor.shadow.hide_render = True
        for obj in self.body:
            obj.visible_camera, obj.visible_shadow = self.solid, False
        if self.solid:
            m = self.matrix()
            for obj in self.tops:
                obj.matrix_parent_inverse = m
        else:
            self.silhouette()
        self.cast.flush()
        self.actor.face["mouth"].hide_render = True
        for tag in "lr":
            self.actor.face[f"brow_{tag}"].hide_render = True
            obj = self.actor.face[f"eye_{tag}"]
            obj.hide_render = not self.solid or self.eyes < 0.03
            obj.data = self.eye
            obj.scale = (1.0, 1.0, max(0.02, self.eyes) * min(1.0, max(0.1, self.actor._lid)))


# ---- nebe ---------------------------------------------------------------------------------------------

class Sky:
    """Hranatý měsíc, tmavý kotouč, který ho zakryje, a koróna kolem zatmění. Všechno jede s kamerou v dálce."""

    FAR = 430.0
    CRATERS = [(-0.38, 0.30, 0.25), (0.28, 0.44, 0.15), (0.10, -0.10, 0.20), (-0.50, -0.30, 0.15), (0.50, -0.02, 0.11), (0.30, -0.52, 0.22),
               (-0.10, -0.62, 0.10)]
    RAYS = 40

    def __init__(self, st) -> None:
        self.way, self.radius = direction(AZIMUTH, HEIGHT), 6.0
        self.cover, self.corona = (3.0, 0.0), 0.0        # kde je kotouč (v poloměrech měsíce od jeho středu) a síla koróny
        verts, faces, colors = [], [], []

        def disc(x, y, r, n, tone, z, turn=0.0) -> None:
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts.extend((x + r * math.cos(turn + k * TAU / n), y + r * math.sin(turn + k * TAU / n), z) for k in range(n))
            colors.append(tone)
        disc(0, 0, 1.0, 24, (0.60, 0.64, 0.78), 0.0)
        disc(0.05, 0.05, 0.90, 20, (0.74, 0.79, 0.92), 0.002)
        for k, (x, y, r) in enumerate(self.CRATERS):
            disc(x, y, r, 7 + k % 3, (0.46, 0.50, 0.66), 0.004, k * 0.7)
            disc(x + 0.12 * r, y - 0.12 * r, r * 0.72, 7 + k % 3, (0.56, 0.61, 0.77), 0.006, k * 0.7)
        mesh = bpy.data.meshes.new("mesic")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, [(*c, 1.0) for c in colors])
        self.moon = st.add("mesic", mesh, shine_material("ShadowMoon", None), shadow=False)
        mesh = bpy.data.meshes.new("kotouc")
        mesh.from_pydata([(math.cos(k * TAU / 24), math.sin(k * TAU / 24), 0.0) for k in range(24)], [], [tuple(range(24))])
        self.disc = st.add("kotouc", mesh, shine_material("ShadowDisc", (0.010, 0.006, 0.026)), shadow=False)
        self.fire = Ribbons(st, 400, additive=True, name="korona")
        st.tickers.remove(self.fire)
        self.halo = fx.Glow(st, color="violet", size=60.0, power=0.0)
        st.tickers.remove(self.halo)
        self.stars = kit._Stars(st, count=260)
        self.stars.strength = 0.75
        st.tickers += [self, self.stars]

    def tick(self, st) -> None:
        cam = st.cam.matrix_world.translation
        size = self.FAR * math.tan(math.radians(self.radius))
        face = (-self.way).to_track_quat("Z", "Y").to_matrix()
        across, up = face @ V((1, 0, 0)), face @ V((0, 1, 0))
        turn = face.to_4x4()
        at = cam + self.way * self.FAR
        self.moon.matrix_world = kit.Matrix.Translation(at) @ turn @ kit.Matrix.Scale(size, 4)
        x, y = self.cover
        self.disc.hide_render = math.hypot(x, y) > 2.4
        near = at - self.way * 6.0 + (across * x + up * y) * size
        self.disc.matrix_world = kit.Matrix.Translation(near) @ turn @ kit.Matrix.Scale(size * 1.015, 4)
        # koróna: úzký jasný prstenec a hranaté paprsky různé délky
        self.fire.clear()
        k = self.corona
        if k > 0.01:
            hub = at - self.way * 3.0
            tone, tip = np.array(kit.col("orchid"), np.float32), np.array(kit.col("violet"), np.float32)
            tone[3], tip[3] = 1.5 * k, 0.0
            for i in range(self.RAYS):
                a = (i + 0.35 * rand(i, 3)) / self.RAYS * TAU + st.time * 0.05
                way = across * math.cos(a) + up * math.sin(a)
                reach = 0.30 + 0.75 * rand(i, 8) ** 2 + 0.16 * noise(st.time * 0.9 + i, 5)
                self.fire.seg(hub + way * size * 0.99, hub + way * size * (1.02 + reach * k), size * 0.17, size * 0.03, tone, tip)
            rim = np.array([tuple(hub + (across * math.cos(j / 48 * TAU) + up * math.sin(j / 48 * TAU)) * size * 1.03) for j in range(49)])
            white = np.array(kit.mix("pink", "white", 0.6), np.float32)
            white[3] = 1.8 * k
            self.fire.line(rim, np.full(49, size * 0.075), np.tile(white, (49, 1)))
        self.halo.at, self.halo.size, self.halo.power = at - self.way * 10.0, size * (3.4 if k > 0.01 else 2.4), 0.10 + 0.42 * k
        self.halo.color = kit.mix("sky", "violet", min(1.0, k * 1.5))[:3]
        self.fire.tick(st)
        self.halo.tick(st)


def paint_faces(mesh, colors) -> None:
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for poly, color in zip(mesh.polygons, colors):
        for loop in poly.loop_indices:
            layer.data[loop].color = color


# ---- stavba -------------------------------------------------------------------------------------------

def plant(st) -> None:
    """Les a kopce za okrajem mapy, ať za loukou není prázdná pláň: tytéž herní stromy, jen v několika řadách."""
    n = 0
    for gap, step, size in ((3.2, 2.2, 1.1), (6.2, 2.7, 1.35), (10.0, 3.2, 1.6)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        rim = [(x0, y1, 1, 0, x1 - x0), (x1, y1, 0, -1, y1 - y0), (x1, y0, -1, 0, x1 - x0), (x0, y0, 0, 1, y1 - y0)]
        for x, y, dx, dy, length in rim:
            for k in range(int(length / step)):
                n += 1
                d = (k + 0.7 * rand(n, 3)) * step
                name = f"conifer_{n % 3}" if rand(n, 9) < 0.7 else f"tree_{n % 3}"
                st.model(name, (x + dx * d + 1.3 * (rand(n, 4) - 0.5), y + dy * d + 1.3 * (rand(n, 5) - 0.5), 0.0), 360 * rand(n, 6),
                         size * (0.8 + 0.4 * rand(n, 7)))
    for name, azimuth, far, size in (("far_hills_0", 5, 130, 1.3), ("far_mountain_0", 40, 175, 1.2), ("far_hills_1", 75, 135, 1.5),
                                     ("far_mountain_1", 130, 170, 1.3), ("far_hills_0", 175, 130, 1.4), ("far_mountain_2", 215, 170, 1.2),
                                     ("far_hills_1", 260, 135, 1.5), ("far_mountain_0", 320, 180, 1.1)):
        st.model(name, V((13.0, -10.5, -0.6)) + direction(azimuth) * far, azimuth + 90, size)


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    plant(st)
    st.heaven = Sky(st)
    st.life = nature.alive(st, place, "night", center=HERE, birds=False, clouds=False, leaves=False, fog=False, radius=22.0, wind=0.7)
    st.mist = vfx.GroundFog(st, (14.0, -10.0, 0.0), (34, 30, 0.8), 40, color=(0.30, 0.36, 0.62), density=0.22, size=0.45, wind=(-0.2, 0.08, 0.0), seed=4)

    st.hero = hero = Actor(st, "hero", seed=7).at(HERE, facing=180 + AZIMUTH)
    for obj in hero._all:                                  # stín za něj vrhá jeho dvojník
        obj.visible_shadow = False
    hero.do(0, "expression", eyes="closed", brows=(0.2, 0.0))
    hero.do(1.7, "pose", arm_b=(74, 26, 34, 0), hand_b="open", lean=-2, blend=1.1)                    # natáhne ruku před sebe do strany
    hero.do(5.2, "pose", nod=-0.35, lean=3, blend=0.7)                                               # ruku spustí…
    hero.do(5.5, "expression", eyes="open", brows=(0.4, 0.0))                                        # …otevře oči a dívá se na stín
    hero.do(FACE + 0.35, "expression", eyes="open", brows=(0.6, -0.2))
    hero.do(FACE + 0.8, "expression", eyes="wide", brows=(1.4, -0.5), mouth="o")
    hero.do(FACE + 0.7, "pose", lean=-5, shrug=0.35, blend=0.35)
    hero.do(RISE + 0.9, "pose", lean=-7, crouch=0.10, shrug=0.5, blend=0.6)
    hero.do(RISE + 2.5, "expression", eyes="open", brows=(0.6, 0.0), mouth="smile")
    hero.do(RISE + 2.5, "pose", lean=0, blend=0.6)
    hero.do(RISE + 2.7, "bow", length=1.6, strength=0.45)
    hero.do(ECLIPSE - 0.05, "expression", eyes="open", brows=(-0.5, 1.4), mouth="neutral")
    hero.do(ECLIPSE + 0.5, "pose", arm_b=(150, 14, 30, 0), hand_b="open", lean=-4, nod=0.3, blend=0.9)
    hero.do(CALM, "expression", eyes="open", brows=(0.6, 0.0), mouth="smile")
    hero.do(CALM, "pose", nod=-0.3, lean=2, blend=0.9)                                               # ruka pomalu klesne, pohled na stín
    hero.do(CALM + 1.0, "wave", length=1.7)
    hero.do(CALM + 2.4, "expression", eyes="happy", brows=(1.0, 0.0), mouth="smile")

    st.double = double = Double(st, seed=7)
    other = double.actor.at(HERE, facing=180 + AZIMUTH)
    other.do(1.7, "pose", arm_b=(74, 26, 34, 0), hand_b="open", lean=-2, blend=1.1)
    other.do(5.9, "pose", arm_b=(112, 40, 52, 0), hand_b="open", tilt=-5, blend=0.35)                  # ruka zůstane nahoře…
    other.do(6.2, "wave", length=1.7, strength=1.3)                                                  # …a zamává
    other.do(RISE - 0.4, "pose", blend=0.3, lean=0)
    other.do(RISE + 2.15, "bow", length=1.6)
    other.do(ECLIPSE + 0.6, "pose", arm_b=(158, 8, 26, 0), hand_b="open", lean=-3, blend=1.0)
    other.do(CALM + 0.2, "pose", nod=-0.2, blend=0.9)
    other.do(CALM + 1.3, "wave", length=1.7)

    # ---- kouzlo: stíny přilétnou po zemi, za nimi jiskry a vlna světla při úplném zatmění
    st.creep = Ribbons(st, 900, additive=False, name="plazive_stiny")
    st.creep_edge = Ribbons(st, 900, additive=True, name="lem_stinu")
    st.sparks = Dots(st, 420, additive=True, name="jiskry")
    st.wave = vfx.Shockwave(st, "orchid")
    st.violet = st.lamp(spot(1.4, -1.2, 1.6), "violet", 0.0, radius=0.6)
    st.grains = np.random.default_rng(5).random((420, 5)).astype(np.float32)


# ---- děj ----------------------------------------------------------------------------------------------

def shot_of(t: float) -> float:
    return max(s for s in (MOONRISE, REBEL, FACE, RISE, ECLIPSE, CALM) if s <= t + 1e-6)


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    light(st, t)
    magic(st, t)
    shoot(st, t)
    st.fade(max(1 - ramp(t, 0.0, 0.8, "sine"), ramp(t, END - 0.75, END - 0.1, "sine")))


#: Zatmění: kotouč vyjede od dvojníkovy ruky, v TOTAL měsíc úplně zakryje.
TOTAL = ECLIPSE + 2.55


def eclipse(t: float) -> float:
    return ramp(t, ECLIPSE + 1.05, TOTAL, "sine") if t < CALM else 0.0


def act(st, t: float) -> None:
    hero, double, shot = st.hero, st.double, shot_of(t)
    if shot in (REBEL, CALM):
        hero.watch(spot(4.4, -0.3, 0.0))
    elif shot == FACE:
        hero.watch(spot(3.0, 0.0, 0.1))
    elif shot == RISE:
        hero.watch(spot(2.5, 0.0, key(t, [(RISE, 0.1), (RISE + 1.9, 1.5)])))
    double.solid = shot in (RISE, ECLIPSE)
    double.foot, double.size, double.face, double.rise = HERE.copy(), 1.0, 1.0, 0.0
    double.eyes, double.glow = 0.0, 0.0
    if shot == RISE:
        lift = key(t, [(RISE, 0.0), (RISE + 0.5, 0.0), (RISE + 0.95, 0.10), (RISE + 1.25, 0.08), (RISE + 2.05, 1.06), (RISE + 2.35, 1.0)])
        double.rise = min(1.0, lift)
        double.foot = spot(2.5 * ramp(t, RISE + 0.35, RISE + 1.9))
        double.face = -1.0
        double.eyes = key(t, [(RISE + 1.9, 0.0), (RISE + 2.15, 1.0, "out")])
        double.glow = 0.55 * ramp(t, RISE + 0.4, RISE + 1.8)
    elif shot == ECLIPSE:
        grow = ramp(t, ECLIPSE, ECLIPSE + 1.5)
        double.rise = 1.0
        double.size = 1.0 + 1.55 * grow
        double.foot = spot(-1.6 - 1.2 * grow, -0.9)
        double.eyes, double.glow = 1.0, 0.55 + 0.5 * eclipse(t)


def light(st, t: float) -> None:
    """Měsíční noc: studené světlo zezadu, čitelný modrý stín; při zatmění měsíc zhasne a obraz převezme fialová."""
    dark = eclipse(t)
    shot = shot_of(t)
    mix = lambda a, b: tuple(x + (y - x) * dark for x, y in zip(a, b))
    st.sun(AZIMUTH, HEIGHT, (0.70, 0.82, 1.0), 2.0, mix((0.060, 0.080, 0.175), (0.085, 0.060, 0.190)), 0.55 - 0.45 * dark)
    st.rimlight(AZIMUTH, 24, "orchid", 0.55 * dark)
    st.sky(mix((0.115, 0.150, 0.290), (0.170, 0.085, 0.330)), mix((0.012, 0.022, 0.070), (0.018, 0.010, 0.060)),
           mix((0.040, 0.065, 0.155), (0.060, 0.032, 0.160)))
    st.fog(0.75, 9.0, 70.0, mix((0.070, 0.095, 0.190), (0.100, 0.055, 0.210)))
    st.grade((0.96, 0.98, 1.04))
    key_light, rim, fill = {FACE: (1.7, 1.6, 1.6), RISE: (0.9, 1.5, 1.0), ECLIPSE: (1.3, 1.6, 1.4), CALM: (1.6, 1.4, 1.4)}.get(shot, (0.9, 1.5, 1.0))
    st.hero_light(mood="moonlit", key=key_light, rim=rim, fill=fill)
    st.contrast(0.004, 0.80)
    st.painted_clouds(0.30)
    st.violet.location = spot(1.5, -1.0, 1.3)
    st.violet.data.energy = {FACE: 26.0 * ramp(t, FACE + 0.6, FACE + 1.5), RISE: 14.0 * ramp(t, RISE + 0.4, RISE + 1.8), ECLIPSE: 14.0 + 34.0 * dark}.get(shot, 0.0)


def magic(st, t: float) -> None:
    heaven, shot = st.heaven, shot_of(t)
    dark = eclipse(t)
    far = 3.0 * (1 - dark)
    heaven.cover = (-far * 0.82, -far * 0.57) if shot == ECLIPSE else (3.0, 0.0)
    heaven.corona = ramp(t, TOTAL - 0.25, TOTAL + 0.5) if shot == ECLIPSE else 0.0
    if shot == ECLIPSE and not getattr(st, "rang", False) and t >= TOTAL:
        st.rang = True
        for delay, radius in ((0.0, 13.0), (0.28, 9.0)):
            st.wave.fire(spot(-0.6), radius, "orchid", t + delay, length=1.5, power=0.8, thickness=0.07)
    # --- stíny z celé louky se po zemi seběhnou k obrovi
    st.creep.clear()
    st.creep_edge.clear()
    if shot == ECLIPSE:
        body, edge = palette(["black", "night"]), palette(["violet", "orchid"])
        hub = st.double.foot
        for i in range(18):
            a = (i + 0.4 * rand(i, 2)) / 18 * TAU
            far = 7.0 + 5.0 * rand(i, 4)
            head = ramp(t, ECLIPSE + 0.1 + 0.6 * rand(i, 6), ECLIPSE + 1.5 + 0.7 * rand(i, 6))
            tail = ramp(t, ECLIPSE + 0.8 + 0.6 * rand(i, 6), ECLIPSE + 2.4 + 0.7 * rand(i, 6))
            s = np.linspace(head, tail, 16)
            r = 0.35 + far * (1 - s)
            ang = a + 1.1 * s + 0.16 * np.sin(s * 9 + i + t * 2.0)
            pts = np.stack([hub.x + np.cos(ang) * r, hub.y + np.sin(ang) * r, np.full(16, 0.035 + 0.001 * i)], axis=1)
            width = (0.16 + 0.34 * rand(i, 7)) * np.sin(np.linspace(0.35, math.pi, 16)) * clamp((head - tail) * 6)
            tone = np.tile(body[i % 2], (16, 1))
            st.creep.line(pts, width, tone, flat=True)
            rim = np.tile(edge[i % 2], (16, 1))
            rim[:, 3] = 0.5 * np.linspace(1, 0, 16)
            st.creep_edge.line(pts - (0, 0, 0.008), width * 1.35, rim, flat=True)
    # --- jiskry: v zatmění stoupají kolem obra k měsíci, při vstávání stínu se odlepují od země
    g = st.grains
    if shot == ECLIPSE:
        hub, power = st.double.foot, ramp(t, ECLIPSE + 0.6, ECLIPSE + 1.6)
        phase = (g[:, 0] + (t - ECLIPSE) * (0.16 + 0.14 * g[:, 1])) % 1.0
        ang, r = g[:, 2] * TAU + 2.2 * phase + 0.5 * t, 0.9 + 3.4 * g[:, 3] * (1 - 0.45 * phase)
        at = np.stack([hub.x + np.cos(ang) * r, hub.y + np.sin(ang) * r, 0.1 + 7.0 * phase], axis=1)
        level = np.sin(np.pi * phase) * power
    elif shot == RISE:
        hub = st.double.foot
        phase = (g[:, 0] + (t - RISE) * (0.22 + 0.2 * g[:, 1])) % 1.0
        ang, r = g[:, 2] * TAU + 0.8 * phase, 0.25 + 0.8 * g[:, 3]
        at = np.stack([hub.x + np.cos(ang) * r, hub.y + np.sin(ang) * r, 0.05 + 2.2 * phase], axis=1)
        level = np.sin(np.pi * phase) * ramp(t, RISE + 0.5, RISE + 1.4) * (g[:, 4] < 0.35)
    else:
        st.sparks.hide()
        return
    tone = palette(["orchid", "violet", "pink"])[(g[:, 4] * 30).astype(int) % 3]
    tone[:, 3] = 1.5 * level
    st.sparks.show(at.astype(np.float32), (0.014 + 0.016 * g[:, 1]) * (level > 0.02), tone)


# ---- kamera -------------------------------------------------------------------------------------------

def shoot(st, t: float) -> None:
    hero, shot = st.hero, shot_of(t)
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    heaven = st.heaven
    heaven.way, heaven.radius = direction(AZIMUTH, HEIGHT), 6.0
    st.life.fireflies.visible = shot in (MOONRISE, REBEL, CALM)
    st.focus(None)
    if shot == MOONRISE:
        # od země proti měsíci (učeň od pasu nahoru, měsíc nad ním) obloukem k severu nahoru: měsíc odejde z obrazu a odhalí se,
        # jak dlouhý stín leží přes dvorek; dům je na západě (kamera nezačíná dál než 6,2 m před učněm), věž na severu (konec
        # oblouku zůstává 1,3 m od její západní zdi); závěr filmu pak jde z opačné, jihozápadní strany
        w = ramp(t, 0.5, REBEL - 0.1, "sine")
        at = V(path(w, [(0.0, tuple(spot(6.2, -1.2, 0.55))), (0.5, tuple(spot(6.0, -2.6, 2.0))), (1.0, tuple(spot(4.6, -5.5, 3.4)))]))
        look = V(path(w, [(0.0, tuple(spot(0.0, 0.2, 2.0))), (0.5, tuple(spot(0.7, 0.3, 1.5))), (1.0, tuple(spot(1.9, 0.1, 0.7)))]))
        st.camera(at + breath * 0.02, look, 64 - 6 * w)
    elif shot == REBEL:
        # přes pravé rameno: v popředí učňova ruka, která klesá, vpředu na zemi stín, kterému zůstane nahoře
        w = ease((t - REBEL) / (FACE - REBEL), "sine")
        at = spot(-2.9 + 0.4 * w, -1.3, 2.6)
        st.camera(at + breath * 0.02, spot(2.6 + 0.2 * w, -0.3, 0.45), 56)
    elif shot == FACE:
        w = ease((t - FACE) / (RISE - FACE), "sine")
        at = spot(2.3 - 0.35 * w, -1.05, 0.95)
        st.camera(at + breath * 0.012, spot(0.0, 0.05, 1.30), 40 - 3 * w)
        st.focus((hero.head_world() - at).length, 2.2)
    elif shot == RISE:
        # z učňovy levé strany zezadu: celý ležící stín i učeň v obraze, pohled se zvedá se vstávajícím stínem
        w = ease((t - RISE) / (ECLIPSE - RISE), "sine")
        at = spot(-2.2 - 0.3 * w, 3.0 - 0.4 * w, 1.9 + 0.1 * w)
        look = spot(1.5 + 0.1 * w, 0.05, key(t, [(RISE, 0.55), (RISE + 0.6, 0.55), (RISE + 2.3, 1.0)]))
        st.camera(at + breath * 0.02, look, 60)
    elif shot == ECLIPSE:
        w = ease((t - ECLIPSE) / (CALM - ECLIPSE), "sine")
        # od země proti měsíci, dál od učně, ať se do obrazu vejde i obrova ruka nad měsícem; vlevo zůstává kus od domku
        at = spot(7.8 + 0.8 * w, 1.3 - 0.7 * w, 0.38)
        heaven.way, heaven.radius = direction(AZIMUTH - 1.0, 23.5), 7.5
        st.camera(at + breath * 0.02, at + direction(AZIMUTH + 1.5, 13.0 + 1.0 * w) * 10, 70)
    else:
        # zepředu zleva: učeň zamává, kamera odjede a zvedne se, až je vidět celý stín, jak mu mává zpátky
        w = ramp(t, CALM + 0.2, CALM + 2.1, "sine")
        at = spot(6.5 + 1.8 * w, 4.0 + 2.3 * w, 2.4 + 1.1 * w)
        st.camera(at + breath * 0.02, spot(1.5 + 1.5 * w, 0.3, 1.0 - 0.1 * w), 50 + 4 * w)

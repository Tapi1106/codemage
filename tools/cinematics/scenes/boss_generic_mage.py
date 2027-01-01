"""Nástup Generického Mága – vrchol Věže Šablon, aréna boss_r8. Kejklíř s jedním trikem na všechny tvary.

Hráč má pochopit, že jeden postup funguje pro různé tvary: Mág třikrát stejně otočí holí a krychle, jehlan i koule udělají totéž –
z jednoho jsou dva. Učeň pohyb zopakuje a poslechne ho i prstenec, tvar, na který Mág nesáhl. To Mága přestane bavit a zařve;
proto je řev až po hře, i když ostatní bossové řvou dřív. Slunce zapadá na severozápadě za Mágem, levandulový opar houstne.
Klobouk ze začátku napoví totéž v malém: z jednoho klobouku lezou pořád stejné krychle.

   0,0–6,4   SCHODIŠTĚ: ze šachty točitých schodů vyleze nejdřív hůl, pak učeň; nahoře se o ni opře a funí.
   6,4–9,4   ZA KLOBOUKEM: v popředí stojí na podstavci velký klobouk špičkou dolů. Učeň si ho všimne a jde k němu.
   9,4–14,2  NAKOUKNE dovnitř, rozhlédne se, sáhne tam po loket a vytáhne malou krychli.
  14,2–18,2  ZBLÍZKA: krychle zůstane viset, z klobouku vyleze druhá úplně stejná. Kouká z jedné na druhou.
  18,2–20,0  KLOBOUK se otřese, vyskočí z podstavce, převrátí se a frnkne pryč i s druhou krychlí.
  20,0–23,0  PŘES KRYSTALY: učeň jde za ním, mezi sloupy se míhají barevné tvary a klobouk mezi nimi zmizí.
  23,0–26,2  UČEŇ ZBLÍZKA: před nosem mu propluje krychle, která zbyla; sleduje ji očima, pak hlavou.
  26,2–30,8  PŘES RAMENO: krychle, koule a jehlan se složí na sebe – stojí tam postava v klobouku? Rozestoupí se, v dlažbě
             se otevře zářivý otvor a vyjede z něj Mág, kloboukem napřed.
  30,8–34,6  MÁG CELÝ, z podhledu: vypluje mezi tvary, rozevře náruč a pokloní se; kamera se k němu přiblíží.
  34,6–39,2  TŘI TRIKY: tentýž čtvrtobrat holí, pokaždé jiný tvar, pokaždé z jednoho dva.
  39,2–42,8  UČEŇ to zkusí na prstenec. Poslechne. Radost.
  42,8–48,4  ŘEV: hůl vzhůru, tvary narostou a roztočí se kolem Mága, slunce i obloha potemní do fialova.
  48,4–50,0  UČEŇ v tom světle ucouvne a chytí hůl oběma rukama.
  50,0–52,0  PŘES UČNĚ: Mág se napřáhne a všechny tvary vyrazí. Tma přijde dřív než dopad.
"""
import math

import bmesh
import bpy
import numpy as np

from film import fx, kit, rigs, vfx
from film.creature import Creature, _line_material
from film.puppet import Actor
from film.timeline import clamp, ease, key, lerp, noise, path, ramp
from film.world import Location
from scenes.boss_two_headed_wolf import direction, once, paint_faces

V = kit.Vector
UP = V((0, 0, 1))

META = {
    "id": "boss_generic_mage", "duration": 52.0, "order": 107,
    "title": {"cs": "Generický Mág", "en": "The Generic Mage"},
    "trigger": "boss:generic_mage",
    "locations": ["boss_r8"],
    "captions": [
        (1.2, 5.6, "Na vrcholu Věže Šablon sídlí Generický Mág.", "At the top of the Tower of Templates lives the Generic Mage."),
        (35.0, 38.9, "Jeden pohyb hole. A poslechne ho každý tvar.", "One move of the staff. And every shape obeys it."),
        (39.6, 42.8, "Stejný pohyb zvládneš i ty.", "You can make the same move, too."),
    ],
    "sound": {"music": {"file": "boss_generic_mage.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.0}},
}

#: Začátky záběrů.
CLIMB, SPOTTED, PEEK, TWINS, HOP, CHASE = 0.0, 6.4, 9.4, 14.2, 18.2, 20.0
NOSE, STACK, REVEAL, TRICKS, TRY, ROAR, FLINCH, CHARGE = 23.0, 26.2, 30.8, 34.6, 39.2, 42.8, 48.4, 50.0
GRAB = (11.9, 14.95)                  # učeň sahá do klobouku pro první a pro druhou krychli
LEAP = HOP + 0.62                     # klobouk vyskočí
PART = 29.15                          # složená postava se rozestoupí
TURNS = (35.35, 36.55, 37.75)         # Mágovy tři čtvrtobraty; tvar odpoví o SPLIT později
MINE = 40.75                          # učňův čtvrtobrat
SPLIT = 0.30
VOICE = 44.15                         # otevře se tlama
STRIKE = 51.35                        # Mág vypustí tvary
DARK = 51.75
WELL = V((8.0, -14.0, 0.0))           # osa točitého schodiště
HAT = V((7.5, -11.2, 0.72))           # střed otvoru klobouku na podstavci
SPOT, PLAYER = V((10.5, -5.5, 0.0)), V((10.5, -12.5, 0.0))
HATCH = V((10.5, -2.9, 0.0))           # tudy se Mág vynoří z dlažby
SUN = (118.0, 13.0, 6.5)              # slunce: azimut, výška, poloměr ve stupních


# ---------------------------------------------------------------------------------------------------------------- tvary
def _convex(points):
    """Stěny konvexního tělesa z bodů: rovné plochy zůstanou jedním mnohoúhelníkem."""
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts, edges=bm.edges)
    bm.verts.index_update()
    verts, faces = [v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return verts, faces


def cube():
    return _convex([(x, y, z) for x in (-.43, .43) for y in (-.43, .43) for z in (-.43, .43)])


def pyramid():
    return _convex([(x, y, -.42) for x in (-.52, .52) for y in (-.52, .52)] + [(0, 0, .58)])


def ball():
    return _convex([(.54 * math.cos(b) * math.cos(a * math.tau / 10), .54 * math.cos(b) * math.sin(a * math.tau / 10), .54 * math.sin(b))
                    for b in (-1.18, -.72, -.24, .24, .72, 1.18) for a in range(10)])


def ring():
    """Hranatý prstenec, dírou k ose Y."""
    n, verts, faces = 10, [], []
    for k in range(n):
        a = k * math.tau / n
        for r, y in ((.56, -.13), (.56, .13), (.32, .13), (.32, -.13)):
            verts.append(V((r * math.cos(a), y, r * math.sin(a))))
    for k in range(n):
        p, q = 4 * k, 4 * ((k + 1) % n)
        faces += [[p + i, p + (i + 1) % 4, q + (i + 1) % 4, q + i] for i in range(4)]
    return verts, faces


class Solid:
    """Svítící těleso s černou linkou. Stěny mají tři tóny podle natočení – jako namalované, na světle scény nezávislé."""

    def __init__(self, st, name: str, shape, color: str) -> None:
        verts, faces = shape()
        self.mesh = mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        paint_faces(mesh, [(1, 1, 1, 1)] * len(mesh.polygons))
        self.normals = np.array([tuple(p.normal) for p in mesh.polygons])
        self.loops = np.repeat(np.arange(len(mesh.polygons)), [p.loop_total for p in mesh.polygons])
        self.obj = st.add(name, mesh, kit.flat_material("FilmFlatSolid"))
        hull = bpy.data.meshes.new(name + "_linka")
        hull.from_pydata([v.co + v.normal * 0.034 for v in mesh.vertices], [], [list(p.vertices)[::-1] for p in mesh.polygons])
        self.line = st.add(name + "_linka", hull, _line_material(), shadow=False)
        self.color = np.array(kit.col(color)[:3])
        self.glow = fx.Glow(st, (0, 0, 0), color, 0.0, 0.0)

    def show(self, at, size: float = 1.0, turn=None, flash: float = 0.0, dim: float = 1.0) -> None:
        seen = at is not None and size > 0.01
        self.obj.hide_render = self.line.hide_render = not seen
        self.glow.power = 0.0
        if not seen:
            return
        self.obj.matrix_world = self.line.matrix_world = kit.Matrix.Translation(at) @ turn @ kit.Matrix.Scale(size, 4)
        tone = self.normals @ np.array(turn.to_3x3()).T @ np.array((0.40, -0.60, 0.70))
        level = np.select([tone > 0.70, tone > 0.30, tone > -0.15], [1.25, 1.0, 0.78], 0.46)[:, None]
        rgb = (self.color * level + np.where(level > 1.0, 0.13, 0.0)) * dim + np.where(level < 0.5, 1.0, 0.0) * np.array((0.02, 0.0, 0.05))
        rgb = rgb * (1 - 0.75 * flash) + 0.75 * flash * np.array((1.3, 1.2, 1.0))
        data = np.ones((len(self.loops), 4), np.float32)
        data[:, :3] = rgb[self.loops]
        self.mesh.color_attributes["Color"].data.foreach_set("color", data.ravel())
        self.mesh.update()
        self.glow.at, self.glow.size, self.glow.power = V(at), 1.5 * size * (1 + 0.3 * flash), (0.14 + 0.26 * flash) * dim


class Shape:
    """Tvar, který se umí rozdvojit: při twin = 0 je jeden, pak se z něj vysune druhý stejný."""

    def __init__(self, st, name: str, shape, color: str) -> None:
        self.solids = [Solid(st, f"{name}_{i}", shape, color) for i in (0, 1)]
        self.lamp = st.lamp((0, 0, 0), color, 0.0, 0.4)
        self.at, self.size = V((0, 0, 1)), 1.0

    def hide(self) -> None:
        for solid in self.solids:
            solid.show(None)
        self.lamp.data.energy = 0.0

    def show(self, at, size=1.0, yaw=0.0, roll=0.0, pitch=0.0, twin=0.0, flash=0.0, dim=1.0, power=26.0) -> None:
        m, r = kit.Matrix, math.radians
        turn = m.Rotation(r(roll), 4, "Y") @ m.Rotation(r(yaw), 4, "Z") @ m.Rotation(r(pitch), 4, "X")
        self.at, self.size = V(at), size
        for sign, solid in zip((1, -1), self.solids):
            seen = sign > 0 or twin > 0.001
            solid.show(self.at + UP * (sign * 0.62 * size * twin) if seen else None, size * (1 - 0.20 * twin), turn, flash, dim)
        self.lamp.location = self.at + V((0, -0.3, 0.2)) * size
        self.lamp.data.energy = power * size * size * (1 + 1.2 * flash) * dim


class Maw:
    """Otevřená tlama: tmavý kvádr s jazykem mezi hlavou a vousem. Zavřenou ji celou kryje knír, s čelistí roste dolů."""

    #: díl: (šířka, y nahoře, y dole, hloubka vzadu a vpředu) v pixelech spritu, barva
    PARTS = ((17.0, 39.5, 43.0, 6.0, 14.4, (0.006, 0.0, 0.006)), (11.0, 41.2, 42.8, 7.0, 15.0, (0.85, 0.13, 0.20)))

    DROP = 14.0

    def __init__(self, st, mage) -> None:
        self.mage, self.head = mage, mage.parts[mage.index["head"]]
        mage.heads[0].update(mode="drop", drop=self.DROP)          # čelist sjede dolů; při sklopení by vous zajel do hrudi
        self.objs = []
        for n, (*_, color) in enumerate(self.PARTS):
            verts, faces = _convex([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
            mesh = bpy.data.meshes.new(f"tlama_{n}")
            mesh.from_pydata(verts, [], faces)
            paint_faces(mesh, [(*color, 1.0)] * len(mesh.polygons))
            self.objs.append(st.add(f"tlama_{n}", mesh, kit.flat_material("FilmFlatSolid"), shadow=False))

    def draw(self) -> None:
        u, jaw = self.mage.u, self.mage.heads[0].get("open", 0.0)
        for obj, (wide, top, low, back, front, _) in zip(self.objs, self.PARTS):
            obj.hide_render = not self.mage.visible or jaw < 0.06
            low, front = low + self.DROP * jaw, front + 0.24 * self.DROP * jaw          # čelist jde i kousek dopředu
            top = low - 4.2 if top > 41 else top              # jazyk leží na čelisti
            middle = V((0, -((back + front) / 2 - 2.0) * u, (41.0 - (top + low) / 2) * u))
            size = V((wide, front - back, low - top)) * u
            obj.matrix_world = self.head.matrix @ kit.Matrix.Translation(middle) @ kit.Matrix.Diagonal((*size, 1.0))


class LowSun:
    """Velké hranaté slunce těsně nad hradbou; vždycky týmž směrem, jede s kamerou."""

    FAR = 430.0

    def __init__(self, st, azimuth, height, radius) -> None:
        self.way, self.radius = direction(azimuth, height), radius
        verts, faces, tones = [], [], []
        for r, z, tone in ((1.0, 0.0, (1.0, 0.40, 0.26)), (0.88, 0.002, (1.0, 0.56, 0.32)), (0.70, 0.004, (1.0, 0.74, 0.46))):
            faces.append(tuple(range(len(verts), len(verts) + 20)))
            verts += [(r * math.cos(k * math.tau / 20), r * math.sin(k * math.tau / 20), z) for k in range(20)]
            tones.append((*tone, 1.0))
        mesh = bpy.data.meshes.new("slunce")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, tones)
        mat = bpy.data.materials.new("FilmLowSun")            # svítí samo a mlha na ně nesahá
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        color, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        self.mix = nodes.new("ShaderNodeVectorMath")
        self.mix.operation = "MULTIPLY"
        color.attribute_name = "Color"
        links.new(color.outputs["Color"], self.mix.inputs[0])
        links.new(self.mix.outputs[0], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        self.obj = st.add("slunce", mesh, mat, shadow=False)
        st.tickers.append(self)

    def tint(self, color) -> None:
        self.mix.inputs[1].default_value = color

    def tick(self, st) -> None:
        size = self.FAR * math.tan(math.radians(self.radius))
        at = st.cam.matrix_world.translation + self.way * self.FAR
        self.obj.matrix_world = kit.Matrix.Translation(at) @ (-self.way).to_track_quat("Z", "Y").to_matrix().to_4x4() @ kit.Matrix.Scale(size, 4)


class Hat:
    """Velký kouzelnický klobouk z hranatých pater. Uvnitř je dutý, takže se do něj dá sáhnout; místní osa z míří do špičky."""

    #: patra od dna dutiny přes krempu ke špičce: (půlka šířky, výška, posun do strany)
    TIERS = ((.20, .42, 0), (.26, .17, 0), (.29, 0, 0), (.46, 0, 0), (.46, .07, 0), (.31, .07, 0), (.30, .17, 0), (.22, .42, .01), (.13, .62, .05), (.03, .76, .16))
    COLORS = ("night", "night", "violet", "plum", "violet", "gold", "violet", "violet", "orchid")

    def __init__(self, st) -> None:
        verts, faces, colors = [], [], []
        for half, z, off in self.TIERS:
            verts += [V((x * half + off, y * half, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for n, color in enumerate(self.COLORS):
            faces += [[4 * n + i, 4 * n + (i + 1) % 4, 4 * n + 4 + (i + 1) % 4, 4 * n + 4 + i] for i in range(4)]
            colors += [color] * 4
        faces += [[3, 2, 1, 0], [4 * len(self.TIERS) - k for k in (4, 3, 2, 1)]]
        colors += ["night", "orchid"]
        mesh = bpy.data.meshes.new("klobouk")
        mesh.from_pydata(verts, [], faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        paint_faces(mesh, [(*kit.col(c)[:3], 1.0) for c in colors])
        self.obj = st.add("klobouk", mesh, st.toon)
        hull = bpy.data.meshes.new("klobouk_linka")
        hull.from_pydata([v.co + v.normal * 0.022 for v in mesh.vertices], [], [list(p.vertices)[::-1] for p in mesh.polygons])
        self.line = st.add("klobouk_linka", hull, _line_material(), shadow=False)
        self.at = HAT.copy()

    def show(self, at, flip: float = 180.0, yaw: float = 0.0, tilt: float = 0.0, squash: float = 1.0) -> None:
        """at = střed otvoru; flip 180 = stojí špičkou dolů, 0 = jako na hlavě."""
        self.obj.hide_render = self.line.hide_render = at is None
        if at is None:
            return
        m, r = kit.Matrix, math.radians
        self.at = V(at)
        self.obj.matrix_world = self.line.matrix_world = (m.Translation(at) @ m.Rotation(r(yaw), 4, "Z") @ m.Rotation(r(tilt), 4, "Y")
                                                          @ m.Rotation(r(flip), 4, "X") @ m.Diagonal((2 - squash, 2 - squash, squash, 1.0)))


class Hole:
    """Kouzelný otvor v dlažbě: tma se zářivým lemem. Vyjede z něj Mág, jako by ho někdo vytáhl z klobouku."""

    def __init__(self, st) -> None:
        verts, faces, tones = [], [], []
        for r, z, tone in ((1.0, .010, (1.5, .55, 1.6)), (.90, .014, (.62, .16, .95)), (.80, .018, (.10, .02, .20)), (.62, .022, (.012, .004, .03))):
            faces.append(tuple(range(len(verts), len(verts) + 12)))
            verts += [(r * math.cos(k * math.tau / 12), r * math.sin(k * math.tau / 12), z) for k in range(12)]
            tones.append((*tone, 1.0))
        mesh = bpy.data.meshes.new("otvor")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, tones)
        self.obj = st.add("otvor", mesh, kit.flat_material("FilmFlatSolid"), shadow=False)
        self.lamp = st.lamp((HATCH.x, HATCH.y - 1.3, 0.35), "orchid", 0.0, 0.4)

    def show(self, open_: float, turn: float) -> None:
        self.obj.hide_render = open_ < 0.01
        self.lamp.data.energy = 90.0 * open_
        self.obj.matrix_world = kit.Matrix.Translation(HATCH) @ kit.Matrix.Rotation(turn, 4, "Z") @ kit.Matrix.Diagonal((1.55 * open_, 1.55 * open_, 1, 1))


def staircase(st) -> None:
    """Šachta točitého schodiště: čtyři dlaždice podlahy zmizí a pod nimi vede schodiště z věže."""
    world = bpy.data.objects["FILMWORLD"]
    bm = bmesh.new()
    bm.from_mesh(world.data)
    inside = [f for f in bm.faces if all(abs(v.co.z) < 0.01 for v in f.verts)
              and all(abs(v.co.x - WELL.x) < 1.01 and abs(v.co.y - WELL.y) < 1.01 for v in f.verts)]
    bmesh.ops.delete(bm, geom=inside, context="FACES")
    bm.to_mesh(world.data)
    bm.free()
    x, y = WELL.x, WELL.y
    for size, at in (((2.3, .15, 3), (x, y - 1.075, -3)), ((2.3, .15, 3), (x, y + 1.075, -3)), ((.15, 2.3, 3), (x - 1.075, y, -3)), ((.15, 2.3, 3), (x + 1.075, y, -3))):
        st.box(size, (at[0], at[1], at[2] - 0.004), "dusk")
    st.box((2.2, 2.2, .1), (x, y, -3.0), "night")
    st.box((.24, .24, 3.0), (x, y, -3.0), "ash")
    st.box((.66, 1.0, .17), (x + .67, y + .5, -.172), "mist")      # podesta mezi posledním schodem a dlažbou arény
    for size, at in (((2.44, .22, .13), (x, y - 1.11, 0)), ((.22, 2.0, .13), (x - 1.11, y, 0)), ((.22, .9, .13), (x + 1.11, y - .55, 0))):      # obruba; k aréně je volno
        st.box(size, at, "ash")
    for n in range(14):
        a, b, top = math.radians(-20 * n - 20), math.radians(-20 * n), -STEP * n
        rim = [(r * math.cos(w), r * math.sin(w)) for r, w in ((.1, a), (.99, a), (.99, b), (.1, b))]
        verts = [(x + px, y + py, z) for z in (top - .17, top - (.004 if n == 0 else 0)) for px, py in rim]
        mesh = bpy.data.meshes.new(f"schod_{n}")
        mesh.from_pydata(verts, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        kit.paint(mesh, "mist" if n % 2 else "ash")
        st.add(f"schod_{n}", mesh, st.toon)
    st.well = st.lamp((x + .2, y + .3, -1.3), "orchid", 30.0, 0.3)
    for size, z, color in (((.86, .86, .08), 0, "mist"), ((.6, .6, .1), .08, "ash"), ((.74, .74, .07), .18, "mist")):
        st.box(size, (HAT.x, HAT.y, z), color)


#: Výška schodu; učeň vychází po oblouku, poslední schod je v úrovni podlahy.
STEP = 0.155


class Climber(Actor):
    """Učeň, který na schodech našlapuje na schody: tělo stoupá plynule, ale každé chodidlo stojí ve výšce svého schodu."""

    def _feet_step(self, stage, here, *args) -> None:
        super()._feet_step(stage, here, *args)
        level = self.__dict__.setdefault("level", {})
        for side, foot in self.feet.items():
            if here.z > -0.004:                               # nahoře už jen dorovná poslední rozdíl
                want, rate = here.z, 0.05
            else:
                turn = math.degrees(math.atan2(foot.pos.y - WELL.y, foot.pos.x - WELL.x))
                steps = [-STEP * max(0, math.floor(-(turn - 360 * k) / 20)) for k in (0, 1)]
                want, rate = min(steps, key=lambda z: abs(z - here.z)), 0.07
            old = level.get(side, want)
            level[side] = old if foot.planted and here.z <= -0.004 else old + clamp(want - old, -rate, rate)
            shift = kit.Matrix.Translation((0, 0, clamp(level[side] - here.z, -0.12, 0.17) / self.unit))
            foot.matrix = shift @ foot.matrix
            foot.ankle = shift @ foot.ankle


def upstairs() -> list:
    turns = [math.radians(a) for a in range(-180, 1, 20)]
    return [WELL + V((.62 * math.cos(a), .62 * math.sin(a), STEP * math.degrees(a) / 20)) for a in turns] + [V((8.62, -13.3, 0)), V((8.6, -12.75, 0))]


# ----------------------------------------------------------------------------------------------------------- Mágovy akce
#: Úklona kejklíře: rozevře náruč, hůl nakloní ven, hluboký úklon a zase vzhůru.
FLOURISH = rigs.act(3.2, {
    "arm_raise#-1": [(0, 0), (.7, 46), (1.2, 52), (1.75, 20), (2.4, 24), (3.2, 0)], "arm_swing#-1": [(0, 0), (.7, 20), (1.75, 46), (2.4, 20), (3.2, 0)],
    "elbow_open#-1": [(0, 0), (.7, 46), (1.2, 50), (1.75, -20), (2.4, 10), (3.2, 0)], "grip#-1": [(0, 0), (.7, .45), (2.4, .4), (3.2, 0)],
    "arm_raise#1": [(0, 0), (.7, 30), (1.75, 34), (2.5, 10), (3.2, 0)], "arm_swing#1": [(0, 0), (.7, 18), (2.4, 10), (3.2, 0)],
    "tool_roll": [(0, 0), (.7, 20), (1.75, 30), (2.6, 0), (3.2, 0)],
    "lean": [(0, 0), (.7, -8), (1.75, 24), (2.05, 25), (2.8, -3), (3.2, 0)], "head_pitch": [(0, 0), (.7, -6), (1.75, 14), (2.05, 14), (2.7, -4), (3.2, 0)],
    "head_roll": [(0, 0), (1.0, 0), (2.7, 8), (3.2, 5)], "shift_u": [(0, 0), (.7, 4), (1.75, -4), (2.6, 2), (3.2, 0)],
    "flare": [(0, 0), (.7, .3), (1.75, .5), (3.2, 0)], "glow": [(0, 0), (.7, .8), (2.5, .5), (3.2, .2)], "scatter": [(0, 0), (.8, .5), (3.2, 0)],
})


def tricks() -> dict:
    """Třikrát tentýž čtvrtobrat holí: ruka vpředu drží, otočí se jen hůl; druhá dlaň tvar pokaždé pobídne."""
    lead = 0.55
    beats = [lead + turn - TURNS[0] for turn in TURNS]
    end = beats[-1] + 1.6
    roll, palm, nod, up, glow, twist = ([(0, 0)] for _ in range(6))
    for n, b in enumerate(beats):
        roll += [(b - .22, -9), (b + .16, 92), (b + .36, 88), (b + .74, 0)]
        palm += [(b - .22, 6), (b + .22, 46), (b + .74, 10)]
        nod += [(b - .2, -5), (b + .2, 7), (b + .7, -2)]
        up += [(b - .22, -2), (b + .16, 3), (b + .74, 0)]
        glow += [(b - .2, .1), (b + .2, 1.3), (b + .74, .2)]
        twist += [(b - .2, -5 + 9 * (n - 1)), (b + .3, 4 + 9 * (n - 1))]

    def hold(value) -> list:
        return [(0, 0), (lead - .15, value), (end - .6, value), (end, 0)]
    return rigs.act(end, {
        "arm_swing#1": hold(46), "elbow_swing#1": hold(-36), "arm_raise#1": hold(16), "tool_roll": roll + [(end, 0)],
        "arm_swing#-1": hold(24), "elbow_open#-1": hold(40), "grip#-1": hold(.42), "arm_raise#-1": palm + [(end, 0)],
        "head_pitch": nod + [(end, 0)], "head_roll": [(0, 5), (lead, -6), (end - .6, 7), (end, 0)],
        "shift_u": up + [(end, 0)], "glow": glow + [(end, 0)], "twist": twist + [(end, 0)]})


#: Řev: úsměv zmizí (hlava dolů), nádech do dřepu, pak hůl a dlaň do nebe. Hlas nastoupí ve VOICE_IN; hlava jde ve dvou vlnách,
#: ale zůstane k učni – vzhůru obrácenou tvář by zespodu zakryl vous.
VOICE_IN = 1.35
ROARING = rigs.act(6.4, {
    "shift_u": [(0, 0), (.5, 0), (1.05, -9), (1.2, -10, "linear"), (1.45, 12, "in2"), (1.7, 8, "out"), (2.7, 11), (3.5, 7), (4.4, 11), (5.4, 4), (6.4, 0)],
    "lean": [(0, 0), (.5, 6), (1.05, 15), (1.2, 16, "linear"), (1.45, -11, "in2"), (1.7, -6, "out"), (2.6, -11), (3.4, -5), (4.3, -11), (5.4, -2), (6.4, 0)],
    "twist": [(0, 0), (1.1, 12), (1.45, -8, "in2"), (2.9, 5), (4.4, -6), (6.0, 0)],
    "arm_swing#1": [(0, 0), (1.05, -16), (1.2, -18, "linear"), (1.45, 96, "in2"), (1.65, 84, "out"), (2.7, 92), (3.5, 82), (4.4, 90), (5.9, 0)],
    "arm_raise#1": [(0, 0), (1.1, 4), (1.45, 48, "in2"), (4.4, 44), (5.9, 0)], "elbow_swing#1": [(0, 0), (1.05, 20), (1.45, 14, "in2"), (4.4, 12), (5.9, 0)],
    "tool#1": [(0, 0), (1.1, 10), (1.45, -8, "in2"), (4.4, -6), (5.9, 0)], "tool_roll": [(0, 0), (1.1, -4), (1.45, 26, "in2"), (1.7, 18, "out"), (2.8, 24), (4.4, 18), (5.9, 0)],
    "arm_raise#-1": [(0, 0), (1.05, -10), (1.2, -12, "linear"), (1.45, 84, "in2"), (1.7, 72, "out"), (2.7, 84), (3.5, 70), (4.4, 82), (5.9, 0)],
    "arm_swing#-1": [(0, 0), (1.05, 28), (1.45, 16, "in2"), (4.4, 14), (5.9, 0)], "elbow_open#-1": [(0, 0), (1.05, -12), (1.45, 40, "in2"), (4.4, 34), (5.9, 0)],
    "grip#-1": [(0, 0), (1.05, -.55), (1.2, -.6, "linear"), (1.5, .5, "in2"), (4.4, .42), (5.6, 0)],
    "head_pitch": [(0, 0), (.45, 12), (1.05, 24), (1.2, 25, "linear"), (1.45, -6, "in2"), (1.75, 2, "out"), (2.6, -5), (3.4, 4), (4.3, -5), (5.4, 3), (6.4, 4)],
    "head_roll": [(0, 0), (1.45, 0), (2.4, 5), (3.5, -5), (4.6, 4), (5.8, 0)],
    "jaw": [(0, 0), (1.1, .05), (1.42, 1.1, "in2"), (2.3, .85), (2.9, 1.1), (3.6, .8), (4.3, 1.0), (5.2, .35), (5.7, 0)],
    "flare": [(0, 0), (1.1, -.35), (1.45, 1.1, "in2"), (2.1, .7), (2.8, 1.0), (3.6, .65), (4.4, .9), (5.6, .2), (6.4, 0)],
    "scatter": [(0, 0), (1.1, -.5), (1.45, 1, "in2"), (4.4, .9), (6.0, .2)],
    "glow": [(0, 0), (.45, .1), (1.1, -.2), (1.45, 1.8, "in2"), (2.0, 1.1), (2.8, 1.7), (3.6, 1.1), (4.4, 1.5), (6.0, .5)],
    "tremble": [(0, 0), (1.42, 0), (1.5, .7, "out"), (4.6, .35), (5.2, 0)],
}, [(VOICE_IN, "roar", "tool", 1.0)])


# ---------------------------------------------------------------------------------------------------------------- scéna
def dress(st) -> None:
    """Za hradbami: tytéž herní krystaly, jen vzrostlejší, a v dálce hory. V aréně samé se nic nemění."""
    for i, (x, y, size, name) in enumerate([
            (1.6, 2.4, 5.0, "crystal_0"), (5.0, 3.6, 3.6, "crystal_1"), (16.6, 3.2, 4.4, "crystal_2"), (20.2, 1.6, 5.4, "crystal_0"),
            (-3.0, -3.0, 4.6, "crystal_1"), (-4.0, -9.0, 5.4, "crystal_2"), (-2.4, -14.5, 4.2, "crystal_0"),
            (24.0, -4.0, 4.8, "crystal_1"), (25.0, -10.0, 5.2, "crystal_0"), (23.0, -15.0, 4.0, "crystal_2"),
            (14.5, -16.6, 3.1, "crystal_1"), (15.4, -16.3, 2.8, "crystal_0"), (8.0, -17.6, 2.0, "crystal_2")]):
        st.model(name, (x, y, -0.6), i * 67.0, size)
    for name, azimuth, far, size in (("far_mountain_0", 70, 150, 1.6), ("far_mountain_1", 105, 170, 1.9), ("far_mountain_2", 140, 150, 1.7),
                                     ("far_mountain_0", 180, 160, 1.7), ("far_mountain_1", 225, 150, 1.6), ("far_mountain_2", 270, 160, 1.7),
                                     ("far_mountain_0", 315, 160, 1.7), ("far_mountain_1", 25, 160, 1.7)):
        st.model(name, V((10.5, -8.0, -6.0)) + direction(azimuth, 0) * far, azimuth + 90, size)


def build(st: kit.Stage) -> None:
    st.place = Location(st, "boss_r8")
    st.low_sun = LowSun(st, *SUN)
    staircase(st)
    st.hat = Hat(st)
    st.twin = Shape(st, "krychle_dva", cube, "cyan")
    dress(st)
    st.shapes = [Shape(st, "krychle", cube, "cyan"), Shape(st, "jehlan", pyramid, "amber"), Shape(st, "koule", ball, "pink"),
                 Shape(st, "prstenec", ring, "lime")]
    st.motes = vfx.Motes(st, (10.5, -8.0, 0.2), (18, 13, 4), 90, "magic", seed=4)
    st.mist = vfx.GroundFog(st, (10.5, -8.0, 0.0), (22, 15, 0.8), 40, color=(0.62, 0.48, 0.74), density=0.22, size=0.6, wind=(0.12, 0.05, 0.0), seed=5)
    st.sparks = vfx.Sparks(st, [(0.0, "white", 1.5), (0.4, "yellow", 1.2), (1.0, "orchid", 0.5)], gravity=-2.0, ground=0.0, seed=2)
    st.wave = vfx.Shockwave(st, "orchid")

    # ---- učeň: po schodech, ke klobouku a pak na své místo
    start = math.radians(-200)
    st.hero = hero = Climber(st, "hero", seed=9).at(WELL + V((.62 * math.cos(start), .62 * math.sin(start), -10 * STEP)), -110)
    hero.do(0, "pose", lean=10, crouch=0.12, blend=0.5)                 # delší prolnutí, ať se předklon nahoře neutne
    hero.do(0, "expression", eyes="half", mouth="open", brows=(0.3, -0.5))
    hero.do(0.05, "walk_to", upstairs(), speed=0.74, then=70)
    hero.do(4.55, "pose", lean=21, crouch=0.20, nod=-0.35, blend=0.5)                # uf
    hero.do(7.25, "expression", eyes="wide", brows=(0.7, 0.0), mouth="o")            # co to tam je?
    hero.do(7.25, "pose", lean=6, blend=0.45)
    hero.do(8.0, "expression", eyes="open", brows=(0.4, 0.0), mouth="smile")
    hero.do(8.05, "walk_to", V((7.5, -11.80, 0)), speed=0.95, then=90)
    hero.do(8.05, "pose", lean=3, blend=0.4)
    hero.do(10.35, "pose", lean=25, nod=-0.35, heels=0.35, blend=0.5)                # nakoukne
    hero.do(10.6, "expression", eyes="wide", brows=(0.6, -0.1), mouth="neutral")
    hero.do(11.25, "pose", lean=4, blend=0.4)                                         # nikdo se nedívá?
    hero.do(GRAB[0], "pose", lean=22, tilt=5, nod=0.25, blend=0.4)
    hero.do(GRAB[0] + 0.3, "expression", eyes="half", brows=(-0.2, 0.2), mouth="neutral")
    hero.do(GRAB[0] + 1.35, "pose", lean=1, blend=0.45)
    hero.do(GRAB[0] + 1.6, "expression", eyes="wide", brows=(0.8, 0.0), mouth="smile")
    hero.do(GRAB[1], "pose", lean=20, tilt=4, nod=0.15, blend=0.4)
    hero.do(GRAB[1] + 1.05, "pose", lean=0, blend=0.4)
    hero.do(GRAB[1] + 1.25, "expression", eyes="wide", brows=(0.9, -0.3), mouth="o")
    hero.do(GRAB[1] + 2.35, "expression", eyes="open", brows=(-0.1, -0.5), mouth="frown")      # vždyť jsou úplně stejné
    hero.do(GRAB[1] + 2.35, "pose", head=9, lean=2, blend=0.5)
    hero.do(HOP + 0.2, "expression", eyes="wide", brows=(0.6, -0.4), mouth="neutral")
    hero.do(LEAP + 0.05, "gasp")
    hero.do(LEAP + 0.05, "step", (-0.30, 0.0))
    hero.do(LEAP, "pose", lean=-8, blend=0.25)
    hero.do(LEAP, "expression", eyes="wide", brows=(1.0, -0.4), mouth="o")
    hero.do(CHASE - 0.1, "walk_to", PLAYER, speed=1.3, then=90)
    hero.do(CHASE - 0.1, "pose", lean=6, crouch=0.04, blend=0.4)
    hero.do(CHASE, "expression", eyes="open", brows=(0.3, 0.0), mouth="neutral")
    hero.do(NOSE + 0.6, "expression", eyes="wide", brows=(0.5, -0.3))
    hero.do(NOSE + 1.5, "pose", head=11, lean=5, blend=0.5)
    hero.do(STACK, "pose", lean=2, blend=0.6)
    hero.do(PART + 0.2, "gasp")
    hero.do(REVEAL, "pose", lean=-3, blend=0.5)
    hero.do(TRY - 0.4, "expression", eyes="open", brows=(0.4, 0.2), mouth="neutral")
    hero.do(TRY - 0.4, "pose", lean=4, crouch=0.05, blend=0.4)
    hero.do(MINE + 0.42, "expression", eyes="wide", brows=(0.9, -0.2), mouth="o")
    hero.do(MINE + 0.95, "expression", eyes="happy", brows=(0.6, 0.0), mouth="grin")
    hero.do(VOICE, "expression", eyes="wide", brows=(0.8, -0.6), mouth="o")            # úsměv ho přejde hned, jak Mág zařve
    hero.do(FLINCH + 0.05, "gasp")
    hero.do(FLINCH + 0.75, "pose", lean=6, crouch=0.24, blend=0.45)
    hero.do(FLINCH + 0.95, "expression", eyes="open", brows=(-0.5, 0.8), mouth="frown")

    # ---- Mág: čeká za složenými tvary, vypluje průhledem na místo, kde ho najde hra
    st.mage = mage = Creature(st, "generic_mage", seed=7, surface="stone").at(HATCH, facing=-90)
    mage.acts = {**mage.acts, "flourish": FLOURISH, "tricks": tricks(), "roar": ROARING}
    st.maw = Maw(st, mage)
    st.hole = Hole(st)
    own = 1.0 / mage.tempo                                     # akce psané ve vteřinách filmu
    mage.do(PART + 1.95, "walk_to", SPOT, speed=1.15)
    mage.do(REVEAL + 0.75, "flourish", tempo=own)
    mage.do(TURNS[0] - 0.55, "tricks", tempo=own)
    mage.do(VOICE - VOICE_IN, "roar", tempo=own)
    mage.do(STRIKE - 1.27, "attack", PLAYER + V((0, 0, 1.0)), tempo=own)


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    geometry(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(1.0 if t >= DARK else 1 - ramp(t, 0.0, 0.9, "sine"))


def act(st, t: float) -> None:
    hero, mage = st.hero, st.mage
    # --- učeň
    box = st.shapes[0]
    front = V((0, 0.65, 0))                                   # krychle má po stranách: hlavou míří kousek před ně, ať je pořád vidět tvář
    puff = ramp(t, 3.6, 4.8) * (1 - ramp(t, 6.9, 7.7))         # funí celým hrudníkem
    if puff > 0:
        beat = math.sin((t - 4.4) * math.tau / 0.86)
        hero.add(lean=2.6 * beat * puff, bob=0.9 * beat * puff, shrug=(0.30 + 0.30 * beat) * puff)
    if 4.7 < t < 7.5:                                         # opře se o hůl oběma rukama
        hold = hero.hand_world("a")
        hero.set(reach_b=hold + (hero.staff_top() - hold).normalized() * 0.15, hand_b="fist")
    fish(st, t)
    hat_moves(st, t)
    if t < 7.2:
        hero.watch((WELL + V((1.2, 2.4, 0.7))).lerp(V((8.3, -11.4, 0.3)), ramp(t, 4.3, 5.3)))
    elif t < 11.2:
        hero.watch(HAT + V((0, 0, -0.15)))
    elif t < GRAB[0]:
        hero.watch(V((9.0, -9.9, 1.35)) if t < 11.55 else V((6.2, -10.0, 1.3)))
    elif t < GRAB[0] + 1.2:
        hero.watch(HAT + V((1.2, 0.9, 0.55)))                  # šátrá po hmatu a kouká jinam
    elif t < GRAB[1] - 0.1:
        hero.watch(box.at + front)
    elif t < GRAB[1] + 1.0:
        hero.watch(HAT + V((0.1, 0, 0)))
    elif t < HOP + 0.15:
        look = t - GRAB[1]
        hero.watch((st.twin.at if look < 1.7 or 2.2 < look < 2.8 else box.at) + front)
    elif t < NOSE - 0.6:
        hero.watch(st.hat.at)
    elif t < NOSE + 0.5:
        hero.watch(V((11.5, -9.4, 1.6)))
    elif t < STACK - 0.2:
        hero.watch(box.at)
    elif t < REVEAL:
        hero.watch(V((10.5, -5.0, 1.9)))
    elif TRY - 0.9 < t < MINE + 1.35:
        hero.watch(RING)
    else:
        hero.watch(mage.head())
    # týž čtvrtobrat holí jako Mág
    turn = key(t, [(MINE - 0.75, 0), (MINE - 0.32, -10), (MINE + 0.20, 84), (MINE + 0.44, 80), (MINE + 0.95, 0)])
    lift = key(t, [(MINE - 0.85, 0), (MINE - 0.3, 1), (MINE + 0.5, 1), (MINE + 1.05, 0)])
    if lift > 0.01:
        hero.set(arm_a=lerp((4.0, 70.0, 16.0, 0.0), (58.0, 44.0, 24.0, 0.0), lift), staff_tilt=turn, staff_plant=False, lean=3 * lift)
    if t > FLINCH + 0.45:                                     # druhá ruka chytí hůl těsně nad první
        hold = hero.hand_world("a")
        hero.set(reach_a=hero.chest_world() + V((-0.18, 0.37, -0.12)))
        hero.set(reach_b=hold + (hero.staff_top() - hold).normalized() * 0.17, hand_b="fist")

    # --- Mág
    mage.after(st.maw.draw)
    # tvary se rozestoupí, v dlažbě se otevře zářivý otvor a Mág z něj vyjede kloboukem napřed; pak chvíli stojí celý
    mage.visible = t >= PART + 0.2
    if t < PART + 1.5:
        mage.goal.z = -4.7 * (1 - ramp(t, PART + 0.15, PART + 1.35))
    st.hole.show(ramp(t, PART - 0.1, PART + 0.4, "back") * (1 - ramp(t, PART + 1.35, PART + 1.65)), 0.5 * t)
    if once(st, "vyskok", t, PART):
        st.sparks.burst((10.5, -4.4, 1.6), 60, 3.4, 0.9, 0.02, 0.8)
    if once(st, "vynoreni", t, PART + 0.3):
        st.wave.fire((HATCH.x, HATCH.y, 0.04), 3.6, power=0.6, length=0.9)
    for n, at in enumerate((VOICE, VOICE + 1.45)):            # obě vlny řevu se rozběhnou i po dlažbě
        if once(st, f"vlna_{n}", t, at):
            st.wave.fire((SPOT.x, SPOT.y, 0.04), 7.5, power=0.7, length=1.5)
    if t < REVEAL + 1.4:
        mage.watch(hero.chest_world())
    elif TRICKS <= t < TURNS[-1] + 0.75:
        mage.watch(st.shapes[min(range(3), key=lambda n: abs(t - TURNS[n] - 0.05))].at)
    elif VOICE - 0.3 < t < FLINCH:
        mage.watch(None)
    else:
        mage.watch(hero.head_world())


#: Kde visí prstenec, se kterým si čtvrtobrat zkusí učeň.
RING = V((11.65, -11.95, 1.30))
#: Kde první krychle zůstane viset, když ji učeň pustí.
HANG = V((7.10, -11.42, 1.30))


def fish(st, t: float) -> None:
    """Pravá ruka: do klobouku po loket, zašátrat, ven s krychlí a podržet ji před očima. Podruhé úplně stejně."""
    hero = st.hero
    for n, start in enumerate(GRAB):
        u = t - start
        if not 0.0 <= u < (2.95 if n == 0 else 4.0):
            continue
        over, deep = HAT + V((.18, -.17, .17)), HAT + V((.03, -.10, -.20))
        show = V((8.02, -11.60, 1.00))                         # vedle tváře, ať ji krychle nezakryje
        away = HANG + V((.10, -.05, -.10)) if n == 0 else show
        dig = V((.05 * math.sin(u * 11), .03 * math.cos(u * 9), .03 * math.sin(u * 7))) * ramp(u, .55, .7) * (1 - ramp(u, 1.0, 1.15))
        at = V(path(u, [(when, tuple(spot)) for when, spot in [(0, over + V((.10, -.10, .02))), (.28, over), (.60, deep), (1.12, deep), (1.38, over + V((.10, 0, .05))), (1.62, V((8.02, -11.50, .72))), (1.95, show),
                        (2.35, show), (2.85, away), (4.0, away)]]))
        hero.set(reach_b=at + dig, hand_b="open" if u < .5 or (n == 0 and u > 2.7) or t > LEAP else "fist")


def hat_moves(st, t: float) -> None:
    """Klobouk: stojí špičkou dolů → otřese se → přikrčí se a vyskočí → převrátí se → frnkne mezi sloupy a zmizí."""
    if t < HOP + 0.15:
        nudge = sum(ramp(t, g + .55, g + .7) * (1 - ramp(t, g + 1.2, g + 1.4)) for g in GRAB)          # ruka uvnitř s ním hýbe
        st.hat.show(HAT, yaw=8 + 2.0 * nudge * math.sin(t * 12), tilt=2.5 * nudge * math.sin(t * 9))
    elif t < LEAP:
        w = ramp(t, HOP + 0.15, HOP + 0.3) * (1 - ramp(t, LEAP - 0.14, LEAP - 0.04))
        st.hat.show(HAT + V((0, 0, 0.02 * w * abs(math.sin(t * 30)))), yaw=8 + 7 * w * math.sin(t * 24), tilt=6 * w * math.sin(t * 28),
                    squash=1 - 0.24 * ramp(t, LEAP - 0.2, LEAP - 0.02))
    elif t < NOSE - 0.7:
        at = V(path(t, [(when, tuple(spot)) for when, spot in [(LEAP, HAT), (LEAP + .36, HAT + V((0, .05, 1.10))), (LEAP + .74, HAT + V((.1, .12, 1.04))), (CHASE, V((9.0, -8.6, 2.45))),
                        (CHASE + 1.0, V((11.6, -5.4, 2.9))), (NOSE - .7, V((10.5, -3.2, 2.2)))]]))
        gone = ramp(t, NOSE - 0.95, NOSE - 0.7)
        st.hat.show(at if gone < 0.98 else None, flip=180 * (1 - ramp(t, LEAP + 0.05, LEAP + 0.5)), yaw=8 + 200 * max(0.0, t - LEAP) * 0.9,
                    tilt=14 * math.sin(t * 7), squash=1.0 + 0.12 * math.sin((t - LEAP) * 11) * ramp(t, LEAP, LEAP + .1))
        st.hat.obj.matrix_world = st.hat.line.matrix_world = st.hat.obj.matrix_world @ kit.Matrix.Scale(1 - 0.9 * gone, 4)
    else:
        st.hat.show(None)
    if once(st, "vyskok_klobouku", t, LEAP):
        st.sparks.burst(tuple(HAT), 30, 2.4, 0.6, 0.014, 0.7)
    if once(st, "klobouk_pryc", t, NOSE - 0.8):
        st.sparks.burst((10.5, -3.2, 2.2), 40, 2.6, 0.8, 0.02, 0.8)


def held(st, t: float) -> kit.Vector:
    return st.hero.hand_world("b") + V((0.0, 0.05, 0.11))


#: Kde visí tvary, když si s nimi Mág hraje: před ním v oblouku.
SHELF = [V((8.5, -7.45, 1.42)), V((10.1, -7.95, 1.42)), V((11.75, -7.75, 1.42))]


def geometry(st, t: float) -> None:
    box, cone, orb, hoop = st.shapes
    for shape in st.shapes:
        shape.hide()
    st.twin.hide()
    if t < NOSE:
        # dvě stejné krychle z klobouku: první se zastaví ve vzduchu, druhá zůstane v ruce, než ji klobouk zavolá za sebou
        for n, (shape, start) in enumerate(((box, GRAB[0]), (st.twin, GRAB[1]))):
            u = t - start
            if u < 0.95:
                continue
            at, spin = held(st, t), 0.0
            if n == 0:
                free = ramp(u, 2.55, 2.95)
                at, spin = at.lerp(HANG + UP * 0.03 * math.sin(t * 2.4), free), 30 * max(0.0, u - 2.7)
                drift = ramp(t, CHASE - 0.1, CHASE + 0.8)
                at = at.lerp(st.hero.pos + V((-0.55, 0.35, 1.55 + 0.05 * math.sin(t * 2.4))), drift)
            elif t > LEAP + 0.12:
                w = ramp(t, LEAP + 0.12, LEAP + 0.75)
                at, spin = V((8.02, -11.58, 1.12)).lerp(st.hat.at + V((-0.5, -0.35, -0.25)), w), 260 * (t - LEAP)
                if t > NOSE - 0.8:
                    continue
            shape.show(at, 0.21, yaw=30 + spin, roll=0.4 * spin if n else 0.0, power=34)
        # v dálce za sloupy se mihnou a zase schovají další tvary
        if t > HOP:
            for k, (shape, a, b) in enumerate(((orb, (17.6, -4.0, 1.3), (14.4, -4.6, 2.1)), (cone, (12.4, -3.0, 0.7), (8.6, -3.4, 2.2)))):
                w = ramp(t, HOP + 0.8 + 0.4 * k, NOSE + 0.2, "sine")
                shape.show(V(a).lerp(V(b), w) + UP * 0.12 * math.sin(t * 1.7 + k), 0.72, yaw=40 * t + 60 * k, roll=12 * math.sin(t + k))
    elif t < STACK:
        # krychlička před nosem: připluje, zastaví se, kývne a uhne
        at = V(path(t, [(NOSE + 0.2, (12.3, -11.9, 1.75)), (NOSE + 1.3, (11.40, -11.95, 1.38)), (NOSE + 2.3, (11.28, -11.90, 1.42)), (STACK, (11.75, -11.3, 1.95))]))
        box.show(at, 0.24, yaw=30 + 75 * (t - NOSE), roll=14 * math.sin(2.2 * t), pitch=10, power=60)
    elif t < TRICKS:
        # krychle – koule – jehlan se sjedou na sebe a stojí jako postava v klobouku; pak uvolní průhled
        part = ramp(t, PART, PART + 0.8, "out")
        rows = [(box, V((-3.2, 0.5, 1.2)), 0.78, V((-3.0, 0.2, 1.05)), 1.25), (orb, V((3.4, 0.2, 2.3)), 1.92, V((3.1, 0.2, 1.55)), 1.12),
                (cone, V((-0.8, 0.4, 5.6)), 2.86, V((-3.3, 0.9, 3.35)), 1.20)]
        for k, (shape, far, stand, out, size) in enumerate(rows):
            join = ramp(t, STACK + 0.25 + 0.4 * k, STACK + 1.7 + 0.4 * k)
            at = far.lerp(V((0, 0, stand)), join).lerp(out, part) + V((10.5, -5.1, 0.05 * math.sin(t * 2.0 + k * 1.4)))
            shape.show(at, size, yaw=(1 - join) * 150 + 45 * part + 9 * math.sin(t * 0.9 + k), roll=(1 - join) * 40 * (1 - 2 * (k % 2)),
                       dim=0.62 + 0.38 * part)
    elif t < TRY:
        for k, shape in enumerate((box, cone, orb)):
            obey(st, shape, t, TURNS[k] + SPLIT, SHELF[k], 0.78, k)
    elif t < ROAR:
        obey(st, hoop, t, MINE + SPLIT, RING, 0.34, 3)
        for k, shape in enumerate((box, cone, orb)):
            shape.show(SHELF[k] + V((0, 0.4, 0.05 * math.sin(t * 1.8 + k))), 0.78, yaw=30 * t, twin=1.0)
    elif t < FLINCH:
        # narostou a roztočí se: vpředu letí vysoko nad kamerou, vzadu klesnou za Mágova ramena
        grow = ramp(t, VOICE - 0.15, VOICE + 0.9)
        spin = 24 * (t - ROAR) + 84 * max(0.0, t - VOICE + 0.2) * grow
        for k, shape in enumerate(st.shapes):
            a = math.radians(60 + 90 * k - spin)
            ahead, radius = math.cos(a - math.radians(-62)), 2.1 + 1.0 * grow          # ahead: 1 = u kamery, -1 = za Mágem
            at = SPOT + V((math.cos(a) * radius, math.sin(a) * radius, 2.0 + 0.6 * grow + (2.0 + 0.5 * grow) * ahead ** 3))
            shape.show(at, 0.7 + 0.85 * grow, yaw=70 * t + 40 * k, roll=50 * t * grow + 20 * k, power=16, dim=0.85)
    elif t >= CHARGE:
        # vějíř nad Mágem; při napřažení se stáhne, pak všechno vyrazí na učně
        back, fly = ramp(t, CHARGE + 0.2, STRIKE - 0.12), clamp((t - STRIKE) / 0.46) ** 1.6
        for k, shape in enumerate((box, cone, hoop, orb)):
            a = math.radians(163 - 48 * k)
            at = SPOT + V((math.cos(a) * 2.9, 0.2 + 0.7 * back, 2.2 + 1.6 * math.sin(a)))
            shape.show(at.lerp(PLAYER + V((-0.9 + 0.6 * k, 1.0, 1.4)), fly), 1.0 - 0.15 * back, yaw=80 * t + 30 * k, roll=60 * back + 400 * fly,
                       twin=1 - 0.8 * fly)


def obey(st, shape, t: float, when: float, at, size: float, n: int) -> None:
    """Jeden postup pro každý tvar: čtvrtobrat, záblesk a z jednoho jsou dva."""
    roll = 90 * ramp(t, when - 0.16, when + 0.32, "back")
    twin = ramp(t, when + 0.10, when + 0.62, "back")
    flash = ramp(t, when - 0.05, when + 0.12) * (1 - ramp(t, when + 0.14, when + 0.6))
    shape.show(V(at) + UP * 0.05 * math.sin(t * 1.8 + n * 1.3), size * (1 + 0.12 * flash), yaw=18 + 16 * math.sin(t * 0.7 + n), roll=roll,
               twin=twin, flash=flash, power=40)
    if once(st, f"dva_{n}", t, when + 0.1):
        st.sparks.burst(tuple(at), 26, 2.2, 0.6, 0.016, 0.7)


# ----------------------------------------------------------------------------------------------------------- světlo a kamera
#: Světlo záběru: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, světla
#: postav (klíč, obrys, výplň), kotouč slunce (azimut, výška, poloměr) a jeho zabarvení.
LATE = dict(sun=(SUN[0], 17, (1.0, 0.66, 0.44), 1.45, 1.0), shade=(0.17, 0.13, 0.25), rim=(118, 24, "peach", 0.55),
            sky=((0.62, 0.30, 0.34), (0.24, 0.15, 0.36), (0.055, 0.05, 0.17)), fog=(0.62, 9.0, 90.0, (0.36, 0.22, 0.36)),
            grade=(1.0, 0.98, 1.0), figure=(1.0, 1.4, 0.9), disc=SUN, tint=(1.0, 1.0, 1.0))
EVENING = dict(sun=(SUN[0], 14, (1.0, 0.56, 0.46), 1.25, 0.85), shade=(0.13, 0.10, 0.23), rim=(118, 20, "pink", 0.6),
               sky=((0.50, 0.20, 0.33), (0.17, 0.10, 0.31), (0.035, 0.03, 0.13)), fog=(0.66, 8.0, 80.0, (0.27, 0.15, 0.31)),
               grade=(1.0, 0.97, 1.02), figure=(1.0, 1.5, 0.9), disc=(116.0, 13.0, 9.0), tint=(1.0, 0.86, 0.86))
VIOLET = dict(sun=(SUN[0], 14, (0.72, 0.42, 1.0), 1.0, 0.55), shade=(0.085, 0.05, 0.19), rim=(118, 20, "orchid", 0.8),
              sky=((0.20, 0.07, 0.31), (0.075, 0.035, 0.18), (0.018, 0.012, 0.07)), fog=(0.72, 8.0, 60.0, (0.12, 0.05, 0.21)),
              grade=(0.95, 0.90, 1.08), figure=(0.8, 1.8, 0.9), disc=(116.0, 13.0, 9.0), tint=(0.80, 0.30, 0.74))
LOOK = {**dict.fromkeys((CLIMB, SPOTTED, PEEK, TWINS, HOP, CHASE, NOSE), {**LATE, "figure": (0.72, 1.3, 0.8)}), STACK: {**LATE, "disc": (99.5, 13.0, 9.0)}, REVEAL: {**LATE, "disc": (128.0, 14.0, 6.5)}, TRICKS: EVENING,
        TRY: EVENING, ROAR: {**EVENING, "disc": (120.0, 21.0, 10.5)}, FLINCH: VIOLET, CHARGE: {**EVENING, "disc": (99.0, 13.0, 8.5)}}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def darker(look: dict, w: float) -> dict:
    """Posune náladu záběru směrem do fialova; kotouč a směr protisvětla zůstanou."""
    return {k: v if k in ("rim", "disc") else lerp(v, VIOLET[k], w) for k, v in look.items()}


def light(st, t: float) -> None:
    look = LOOK[shot_of(t)]
    if ROAR <= t < FLINCH:                                    # barvy se zatáhnou s řevem a ke konci kousek povolí
        look = darker(look, 0.92 * ramp(t, VOICE - 0.5, VOICE + 0.7, "sine") - 0.25 * ramp(t, FLINCH - 1.2, FLINCH, "sine"))
    elif t >= CHARGE:
        look = darker(look, 0.55)
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    *way, st.low_sun.radius = look["disc"]
    st.low_sun.way = direction(*way)
    st.low_sun.tint(look["tint"])
    st.contrast(0.004, 0.86)
    st.painted_clouds(0.45)


def shoot(st, t: float) -> None:
    hero, mage = st.hero, st.mage
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    st.focus(None)
    st.well.data.energy = 45.0 if t < SPOTTED else 0.0
    if shot == CLIMB:
        # do šachty shora; jak učeň stoupá, kamera klesá a couvá, až se potkají očima
        w = ramp(t, 0.6, 5.0, "sine")
        at = V((10.45, -12.75, 2.40)).lerp(V((9.80, -10.75, 1.12)), w)
        st.camera(at + breath * 0.015, V((8.15, -13.9, -0.1)).lerp(hero.pos + V((0.02, 0.05, 1.08 - 0.06 * w)), ramp(t, 0.2, 2.2, "sine")), 56 - 9 * w)
    elif shot == SPOTTED:
        w = ease((t - SPOTTED) / (PEEK - SPOTTED), "sine")
        at = V((5.05, -10.35, 0.64)).lerp(V((5.30, -10.05, 0.72)), w)
        st.camera(at + breath * 0.012, V((8.05, -12.05, 0.80)).lerp(V((7.85, -11.9, 0.84)), w), 50)
        st.focus(key(t, [(SPOTTED + 0.5, 4.2), (SPOTTED + 1.3, 2.6), (SPOTTED + 1.9, 2.6), (PEEK, 3.1)]), 2.4)
    elif shot == PEEK:
        w = ease((t - PEEK) / (TWINS - PEEK), "sine")
        at = V((9.65, -9.65, 1.38)).lerp(V((9.20, -9.70, 1.30)), w)
        st.camera(at + breath * 0.015, V((7.62, -11.55, 1.00)), 51 - 3 * w)
    elif shot == TWINS:
        w = ease((t - TWINS) / (HOP - TWINS), "sine")
        at = V((8.45, -9.65, 1.30)).lerp(V((8.10, -9.70, 1.28)), w)
        st.camera(at + breath * 0.01, V((7.58, -11.7, 1.15)), 45 - 3 * w)
        st.focus((hero.head_world() - at).length - 0.1, 3.5)
    elif shot == HOP:
        up = key(t, [(LEAP - 0.05, 0.0), (LEAP + 0.45, 1.0), (CHASE, 1.0)])
        at = V((9.85, -8.95, 0.60))
        st.camera(at + breath * 0.015, V((7.5, -11.45, 1.0 + 0.62 * up)), 52 + 8 * up)
    elif shot == CHASE:
        w = ease((t - CHASE + 0.3) / (NOSE - CHASE + 0.6), "sine")
        at = V((13.4, -18.9, 2.40)).lerp(V((12.4, -17.0, 1.75)), w)
        st.camera(at + breath * 0.02, V((9.6, -9.0, 1.9)).lerp(V((10.0, -9.0, 1.75)), w), 58)
    elif shot == NOSE:
        w = ease((t - NOSE) / (STACK - NOSE), "sine")
        at = V((12.0, -10.25, 1.18)).lerp(V((11.8, -10.4, 1.24)), w)
        st.camera(at + breath * 0.015, hero.pos + V((0.30, 0.25, 1.27)), 46 - 3 * w)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == STACK:
        w = ease((t - STACK) / (REVEAL - STACK), "sine")
        at = V((11.75, -14.75, 1.42)).lerp(V((11.70, -14.45, 1.30)), w)
        st.camera(at + breath * 0.015, V((10.75, -5.1, 2.05)).lerp(V((10.45, -5.1, 2.05)), w), 56 - 1 * w)
        st.focus(key(t, [(STACK + 0.3, 2.6), (STACK + 1.4, 9.3)]), 2.0)
    elif shot == REVEAL:
        # nejdřív Mág celý od bot po klobouk, teprve k úkloně se kamera přiblíží
        w = key(t, [(REVEAL, 0.0), (REVEAL + 1.6, 0.04), (TRICKS, 1.0)], "sine")
        at = V((15.0, -11.5, 0.55)).lerp(V((13.9, -10.4, 0.85)), w)
        st.camera(at + breath * 0.015, V((10.6, mage.pos.y, 2.25 + 0.2 * w)), 70 - 10 * w)
    elif shot == TRICKS:
        w = ease((t - TRICKS) / (TRY - TRICKS), "sine")
        at = V((12.6, -13.3, 1.25)).lerp(V((11.3, -13.0, 1.20)), w)
        st.camera(at + breath * 0.015, V((10.15, -6.0, 2.12)), 63 - 2 * w)
    elif shot == TRY:
        w = ease((t - TRY) / (ROAR - TRY), "sine")
        at = V((12.55, -9.75, 1.12)).lerp(V((12.25, -9.95, 1.20)), w)
        st.camera(at + breath * 0.012, V((10.95, -12.0, 1.27)), 50 - 2 * w)
        st.focus(2.9, 3.2)
    elif shot == ROAR:
        w = ease((t - ROAR) / (FLINCH - ROAR), "sine")
        a, far = math.radians(-66 + 9 * w), 7.6 - 0.9 * w
        at = SPOT + V((math.cos(a) * far, math.sin(a) * far, 0.45))
        st.camera(at + breath * 0.02 + mage.jolt(0.02), SPOT + V((0, 0, 2.35 + 0.45 * ramp(t, VOICE - 0.3, VOICE + 1.0))), 61)
    elif shot == FLINCH:
        w = ease((t - FLINCH) / (CHARGE - FLINCH), "sine")
        at = V((12.0, -10.2, 0.85)).lerp(V((11.75, -10.45, 0.92)), w)
        st.camera(at + breath * 0.012, V((10.45, -12.6, 1.18)), 44)
        st.focus((hero.head_world() - at).length, 2.2)
    else:
        w = ease((t - CHARGE) / (DARK - CHARGE), "sine")
        at = V((12.0, -15.4, 1.20)).lerp(V((11.7, -14.4, 1.02)), w)
        st.camera(at + breath * 0.012, V((10.7, -6.0, 2.0)), 60)

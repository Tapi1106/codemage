"""Nástup Strážce Typů – hradby nad Vesnicí Proměnných, aréna boss_r1. Film o soše, která sochou není, a o štítu ze tří tvarů.

Hráč má pochopit, čím je Strážce zvláštní: jeho štít je z dílů různých tvarů a každý zapadne jen do svého výřezu; složený štít
zásahy tlumí. Tvary (čtverec, trojúhelník, kruh) vidí učeň poprvé na „soše“, při řevu se rozletí a nakonec se složí zpátky.
Čtverec má tvar i barvu drahokamu na učňově holi – toho si všimne až v posledním klidném záběru.
Pozdní odpoledne: obrovské nízké slunce v rezavém oparu, dlouhé stíny cimbuří, prapory. Kamera drží východní stranu osy.
Do arény hráč vstupuje portálem z vesnice a objeví se na jižním okraji nádvoří (místo P): film ukáže právě ten portál.

   0,0–6,4   PORTÁL: na místě hráče se rozzáří fialový portál, učeň z něj vystoupí, portál za ním pohasne a učeň se rozhlédne.
   6,4–13,6  SPÍCÍ SOCHA: pomalá jízda do boku podél jižních sloupů; mezi rozostřenými sloupy a praporem stojí proti slunci
             nehybný Strážce se zhasnutýma očima.
  13,6–18,0  K SOŠE: učeň dojde až k ní, zastaví se a zvedne hlavu; kamera se zvedá s jeho pohledem, socha je třikrát širší než on.
  18,0–23,0  ŤUKÁNÍ: nakloní se a drahokamem hole třikrát poklepe na kámen pod čtvercovým výřezem, uskočí a ztuhne… nic.
  23,0–24,6  TVÁŘ: pohled učně vzhůru na dvě spící hlavy proti slunci.
  24,6–29,15 POKRČENÍ: otočí se do kamery, pokrčí rameny, zavrtí hlavou a odchází; Strážce zůstává za ním.
  29,15–33,2 ZA ZÁDY: učeň jde ke kameře; ostrost přejde dozadu, kde se rozsvítí spáry, tvary na štítu a dvoje oči.
  33,2–36,8  OD ZEMĚ NAHORU: štít se odlepí od dlažby, noha dupne, z ramen se sype prach, dvě hlavy se skloní dolů.
  36,8–43,2  ŘEV: srazí pěsti před hrudí, štít se rozletí a obě hlavy zařvou proti slunci; po dlažbě běží prach.
  43,2–45,4  UČEŇ: vlna prachu a hlasu se do něj opře, drží se hole.
  45,4–48,6  TVARY: trojúhelník zkusí čtvercový výřez a odskočí; každý díl zapadne až do svého.
  48,6–50,8  JISKRA: učeň vyšle malé kouzlo a složený štít ho spolkne.
  50,8–53,2  STEJNÝ TVAR: učeň pohlédne na drahokam na holi, pak na čtverec ve štítu.
  53,2–56,0  NÁPŘAH: Strážce dojde až k učni a zvedne pěsti nad hlavy. Tma přijde dřív než dopad – úder dokončí hra.
Od záběru ZA ZÁDY je všechno jako ve verzi z 30. 12., jen o 20 s později.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils.geometry import tessellate_polygon

from film import fx, kit, rigs, vfx
from film.creature import Creature, _line_material
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand
from film.world import Location
from scenes.boss_two_headed_wolf import direction, paint_faces

V, M = kit.Vector, kit.Matrix

META = {
    "id": "boss_type_guardian", "duration": 56.0, "order": 100,
    "title": {"cs": "Strážce Typů", "en": "The Type Guardian"},
    "trigger": "boss:type_guardian",
    "locations": ["boss_r1"],
    "captions": [
        (7.6, 11.8, "Pevnost na severu prý hlídá Strážce Typů.", "They say the Type Guardian watches over the northern fortress."),
        (45.6, 49.3, "Každý tvar zapadne jen na své místo.", "Each shape fits only its own place."),
        (49.6, 52.8, "Složený štít tlumí zásahy.", "The finished shield softens every hit."),
    ],
    "sound": {"music": {"file": "boss_type_guardian.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.0}},
}

#: Začátky záběrů.
GATE, SLEEP, APPROACH, TAP, FACE, SHRUG = 0.0, 6.4, 13.6, 18.0, 23.0, 24.6
BEHIND, RISE, ROAR, GUST, SHAPES, SPARK, GEM, SAME, SMASH = 29.15, 33.2, 36.8, 43.2, 45.4, 48.6, 50.8, 52.0, 53.2
CLASH = ROAR + 1.15                   # pěsti o sebe
VOICE = CLASH + 0.25                  # otevřou se tlamy a začne hlas
CAST = 49.55                          # jiskra opustí hůl
SWALLOW = 49.95                       # a zmizí ve štítu
DARK = 55.62                          # tma, pár snímků před dopadem pěstí
STAND = V((10.5, -5.5, 0.0))          # kde socha stojí (= místo bosse ve hře)
NEAR = V((10.5, -7.3, 0.0))           # kam po řevu dojde
P = V((10.5, -12.5, 0.0))             # místo hráče (sem ho přenese portál z vesnice)
OUT = V((10.5, -11.95, 0.0))          # kde se po příchodu rozhlíží
KNOCK = V((10.0, -8.0, 0.0))          # odkud ťuká holí
TAP_AT = V((9.63, -6.77, 0.98))       # kámen štítu pod čtvercovým výřezem (střed drahokamu při dotyku)
TAPS = (TAP + 1.62, TAP + 2.08, TAP + 2.54)   # dotyky drahokamu s kamenem
STAFF_PITCH = (52.0, 69.0)            # náklon hole při ťukání (od svislice dopředu): nápřah a dotyk; ruka zůstane, hůl se sklopí


# ---------------------------------------------------------------------------------------------------------------- slunce
class Sun:
    """Velké hranaté slunce v oparu: kotouč ze tří tónů přetažený pruhy mraků, daleko za hradbami a pořád stejným směrem."""

    FAR = 430.0

    def __init__(self, st) -> None:
        self.way, self.radius = direction(150, 14), 8.0
        verts, faces, colors = [], [], []

        def disc(r, n, tone, z) -> None:
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts.extend((r * math.cos(k * math.tau / n), r * math.sin(k * math.tau / n), z) for k in range(n))
            colors.append((*tone, 1.0))
        disc(1.0, 24, (0.86, 0.33, 0.10), 0.0)
        disc(0.90, 22, (0.95, 0.46, 0.15), 0.002)
        disc(0.72, 20, (1.0, 0.60, 0.24), 0.004)
        for y, left, right, high in ((-0.34, -1.25, 0.55, 0.075), (-0.56, -0.5, 1.2, 0.10), (-0.80, -1.1, 0.9, 0.12), (0.12, 0.35, 1.3, 0.05)):
            faces.append(tuple(range(len(verts), len(verts) + 6)))
            verts.extend([(left, y, 0.006), (left + 0.12, y - high, 0.006), (right - 0.2, y - high, 0.006), (right, y - 0.3 * high, 0.006),
                          (right - 0.15, y + high * 0.6, 0.006), (left + 0.3, y + high * 0.6, 0.006)])
            colors.append((0.56, 0.21, 0.12, 1.0))
        mesh = bpy.data.meshes.new("slunce")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, colors)
        self.obj = st.add("slunce", mesh, shine_material("FilmLowSun", None)[0], shadow=False)
        self.glow = fx.Glow(st, color=(1.0, 0.42, 0.16), size=1.0, power=0.0)
        st.tickers.insert(st.tickers.index(self.glow), self)

    def tick(self, st) -> None:
        size = self.FAR * math.tan(math.radians(self.radius))
        at = st.cam.matrix_world.translation + self.way * self.FAR
        face = (-self.way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.obj.matrix_world = M.Translation(at) @ face @ M.Scale(size, 4)
        self.glow.at, self.glow.size = at - self.way * 5, size * 2.6


def shine_material(name: str, color):
    """Svítící plocha: barva z vrcholů (color=None) nebo jedna barva; vrací materiál a uzel, kterým jde řídit síla."""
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
        shine.inputs["Color"].default_value = (*color[:3], 1.0)
    links.new(shine.outputs[0], out.inputs["Surface"])
    return mat, shine


# ---------------------------------------------------------------------------------------------------------------- portál
class Portal:
    """Portál do arény: svislý oválný kotouč fialového světla na místě, kde se hráč ve hře objeví (přechod z vesnice).

    open = 0..1 otevření (kotouč roste z bodu a zase se do něj stáhne), pulse rozsvěcuje okraj a záři okolo."""

    TONE, RIM = (0.30, 0.17, 0.60), (0.80, 0.64, 1.0)

    def __init__(self, st, at) -> None:
        self.at = V(at) + V((0, 0, 1.08))
        n, verts, faces, colors = 28, [], [], []
        verts.append((0.0, 0.0, 0.0))
        for k in range(n):
            a = k * math.tau / n
            verts.append((0.66 * math.cos(a), 0.0, 0.98 * math.sin(a)))
        for k in range(n):
            faces.append((0, 1 + k, 1 + (k + 1) % n))
            colors.append((*self.TONE, 1.0))
        base = len(verts)
        for k in range(n):
            a = k * math.tau / n
            verts.append((0.66 * math.cos(a), 0.0, 0.98 * math.sin(a)))
            verts.append((0.78 * math.cos(a), 0.0, 1.12 * math.sin(a)))
        for k in range(n):
            i, j = base + 2 * k, base + 2 * ((k + 1) % n)
            faces.append((i, i + 1, j + 1, j))
            colors.append((*self.RIM, 1.0))
        mesh = bpy.data.meshes.new("portal")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, colors)
        mat, self.shine = shine_material("FilmPortal", None)
        self.obj = st.add("portal", mesh, mat, shadow=False)
        self.glow = fx.Glow(st, color=self.RIM, size=1.3, power=0.0)
        self.lamp = st.lamp(self.at + V((0, 0.6, 0.3)), self.RIM, 0.0, 0.5)
        self.motes = fx.Soft(st, 160, "soft", "add", size=[(0, 0.6), (0.5, 1.0), (1, 0.3)], alpha=[(0, 0), (0.15, 0.9), (1, 0)],
                             colors=[self.RIM, (0.6, 0.45, 1.0)], buoyancy=0.5, drag=0.6, turbulence=0.35, near=0.5, seed=21, name="portal_jiskry")
        self.open, self.pulse = 0.0, 0.0

    def tick(self, st, t: float, open: float, pulse: float) -> None:
        self.open, self.pulse = open, pulse
        size = max(0.001, open) * (1.0 + 0.012 * math.sin(t * 9.0))
        self.obj.matrix_world = M.Translation(self.at) @ M.Scale(size, 4)
        self.obj.hide_render = open < 0.005
        self.shine.inputs["Strength"].default_value = 0.8 + 0.7 * pulse
        self.glow.at, self.glow.size, self.glow.power = self.at, 0.6 + 1.0 * open, 0.10 * open + 0.22 * pulse
        self.lamp.data.energy = 90.0 * open + 150.0 * pulse
        if open > 0.3:
            for k in range(st.count(22.0 * open + 60.0 * pulse)):
                a = rand(int(t * 240) + 7 * k, 32) * math.tau
                spot = self.at + V((0.7 * open * math.cos(a), 0.12 * (rand(int(t * 240) + k, 33) - 0.5), 1.02 * open * math.sin(a)))
                self.motes.emit(1, spot, velocity=(0, 0, 0.25), speed=0.35, size=0.045, life=1.1, variety=0.5)


# ---------------------------------------------------------------------------------------------------------------- prapory
class Banner:
    """Prapor ze hry (model banner_N), jehož látka visí z ráhna a ve větru se vyklání a vlní. lean = o kolik stupňů ji vítr zvedne."""

    TOP = 2.44

    def __init__(self, st, name: str, at, turn: float, size: float, seed: int) -> None:
        self.st, self.seed = st, seed
        holder = st.model(name, at, turn, size)
        model = next(o for o in holder.instance_collection.objects if o.type == "MESH")
        mesh = model.data.copy()
        st.add(f"prapor_{seed}", mesh, None).matrix_world = M.Translation(at) @ M.Rotation(math.radians(turn), 4, "Z") @ M.Scale(size, 4) @ model.matrix_world
        bpy.data.objects.remove(holder)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        for _ in range(2):
            long = [e for e in bm.edges if e.calc_length() > 0.16 and all(v.co.x > 0.05 for v in e.verts)]
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()
        self.mesh = mesh
        self.co = np.array([v.co[:] for v in mesh.vertices], np.float32)
        self.pick = np.array([self.cloth(v.co) for v in mesh.vertices])
        self.gust = 0.0
        st.tickers.append(self)

    @classmethod
    def cloth(cls, co) -> bool:
        return co.x > 0.05 and co.z < cls.TOP

    def tick(self, st) -> None:
        t = st.time
        lean = 20 + 13 * noise(t * 0.55, self.seed) + 6 * noise(t * 1.5, self.seed + 1)
        lean += (74 - lean) * self.gust
        co = self.co.copy()
        x, y, z = (co[self.pick, k] for k in range(3))
        drop = self.TOP - z
        speed = 4.2 + 9.0 * self.gust
        wave = np.radians(lean + (7 + 7 * self.gust) * np.sin(t * speed - drop * 6.5 + x * 3.0 + self.seed) * np.minimum(1, drop * 2.5))
        co[self.pick, 1] = y * np.cos(wave) + drop * np.sin(wave)
        co[self.pick, 2] = self.TOP - drop * np.cos(wave) + y * np.sin(wave)
        self.mesh.vertices.foreach_set("co", co.ravel())
        self.mesh.update()


# ---------------------------------------------------------------------------------------------------------------- štít
def polygon(n: int, r: float, turn: float = 0.0, at=(0.0, 0.0)) -> list:
    return [(at[0] + r * math.cos(turn + k * math.tau / n), at[1] + r * math.sin(turn + k * math.tau / n)) for k in range(n)]


def slab(name: str, outer: list, hole: list | None, front: float, back: float, face, side) -> "bpy.types.Mesh":
    """Kamenná deska v rovině XZ (předek k -Y), případně s výřezem. outer a hole jsou obrysy proti směru hodin zepředu."""
    rings = [outer] + ([hole] if hole else [])
    flat = [p for ring in rings for p in ring]
    n = len(flat)
    verts = [(x, -front, z) for x, z in flat] + [(x, back, z) for x, z in flat]
    faces, colors = [], []
    for a, b, c in tessellate_polygon([[V((x, z, 0)) for x, z in ring] for ring in rings]):
        p, q, r = (V((*flat[i], 0)) for i in (a, b, c))
        if (q - p).cross(r - p).z < 0:
            b, c = c, b
        faces += [(a, b, c), (a + n, c + n, b + n)]
        colors += [face, side]
    start = 0
    for k, ring in enumerate(rings):
        m = len(ring)
        for i in range(m):
            a, b = start + i, start + (i + 1) % m
            faces.append((a, a + n, b + n, b) if k == 0 else (b, b + n, a + n, a))
            colors.append(side)
        start += m
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    paint_faces(mesh, [kit.col(c) if isinstance(c, str) else (*c[:3], 1.0) for c in colors])
    return mesh


class Slab:
    """Kus štítu: kamenné desky s černou linkou, případně svítící výplň."""

    def __init__(self, st, name: str, meshes: list, line: float = 0.022) -> None:
        self.objs = []
        for i, mesh in enumerate(meshes):
            self.objs.append(st.add(f"{name}_{i}", mesh, st.toon))
            hull = mesh.copy()
            hull.materials.clear()
            normal = [V((0, 0, 0)) for _ in hull.vertices]
            for poly in hull.polygons:
                for v in poly.vertices:
                    if all((poly.normal - n).length > 0.05 for n in ([normal[v].normalized()] if normal[v].length else [])):
                        normal[v] += poly.normal
            hull.vertices.foreach_set("co", np.array([v.co + normal[v.index].normalized() * line * 1.5 for v in hull.vertices], np.float32).ravel())
            hull.flip_normals()
            self.objs.append(st.add(f"{name}_{i}_linka", hull, _line_material(), shadow=False))
        self.shine = None

    def light(self, st, name: str, mesh, color) -> "Slab":
        mat, self.shine = shine_material(name, color)
        self.objs.append(st.add(name, mesh, mat, shadow=False))
        return self

    def pose(self, matrix, shown: bool) -> None:
        for obj in self.objs:
            obj.matrix_world = matrix
            obj.hide_render = not shown


#: Barva drahokamu na učňově holi; stejnou má čtverec ve štítu.
GEM_TONE = (0.13, 0.62, 0.66)
#: Tvary: jméno → (obrys o poloměru 1, střed výřezu ve štítu, barva).
SHAPE = {
    "square": (polygon(4, 1.32, math.pi / 4), (-0.47, 0.46), GEM_TONE),
    "triangle": (polygon(3, 1.42, math.pi / 2), (0.47, 0.39), "amber"),
    "round": (polygon(10, 1.10, 0.0), (0.0, -0.44), "orchid"),
}
SIZE = 0.238
PLATES = {
    "square": [(-0.93, 0.03), (-0.022, -0.025), (-0.022, 0.97), (-0.70, 0.93), (-0.93, 0.74)],
    "triangle": [(0.022, -0.025), (0.93, 0.03), (0.93, 0.74), (0.70, 0.93), (0.022, 0.97)],
    "round": [(-0.65, -0.90), (0.65, -0.90), (0.92, -0.045), (0.0, -0.09), (-0.92, -0.045)],
}


class TypeShield:
    """Strážcův štít: tři kamenné desky, v každé výřez jiného tvaru, a tři svítící díly. Polohu řídí place(), otevření open, díly slots."""

    def __init__(self, st) -> None:
        self.st = st
        self.plates, self.pieces, self.color = {}, {}, {}
        for k, (name, (shape, at, color)) in enumerate(SHAPE.items()):
            hole = [(at[0] + x * SIZE, at[1] + z * SIZE) for x, z in shape]
            rim = [(at[0] + x * SIZE * 1.30, at[1] + z * SIZE * 1.30) for x, z in shape]
            self.plates[name] = Slab(st, f"stit_{name}", [slab(f"deska_{name}", PLATES[name], hole, 0.07, 0.07, ("ash", "mist", "ash")[k], "dusk"),
                                                          slab(f"ram_{name}", rim, hole, 0.13, 0.0, "slate", "night")], 0.016)
            core = [(x * SIZE * 0.93, z * SIZE * 0.93) for x, z in shape]
            glow = [(x * SIZE * 0.66, z * SIZE * 0.66) for x, z in shape]
            self.pieces[name] = Slab(st, f"dil_{name}", [slab(f"dil_{name}", core, None, 0.11, 0.09, "slate", "night")], 0.014).light(
                st, f"svit_{name}", slab(f"svit_{name}", glow, None, 0.125, 0.10, color, color), kit.col(color))
            self.color[name] = kit.col(color)
        self.root, self.shown = M.Identity(4), True
        self.open, self.power = {}, {name: 0.0 for name in SHAPE}
        self.loose = {}                                                # díl → (matice ve světě, váha): kde je, když není ve výřezu
        self.halo = {name: fx.Glow(st, color=SHAPE[name][2], size=0.75, power=0.0) for name in SHAPE}

    def seat(self, name: str) -> "kit.Matrix":
        x, z = SHAPE[name][1]
        return self.root @ self.open.get(name, M.Identity(4)) @ M.Translation((x, 0, z))

    def draw(self) -> None:
        for name in SHAPE:
            self.plates[name].pose(self.root @ self.open.get(name, M.Identity(4)), self.shown)
            seat = self.seat(name)
            free, w = self.loose.get(name, (seat, 0.0))
            at = blend(seat, free, w)
            piece, power = self.pieces[name], self.power[name]
            piece.pose(at, self.shown)
            piece.shine.inputs["Strength"].default_value = 0.05 + 1.15 * power
            halo = self.halo[name]
            halo.at, halo.power = at @ V((0, -0.16, 0)), 0.30 * max(0.0, power - 0.25) if self.shown else 0.0


def blend(a, b, w: float):
    """Matice mezi a (0) a b (1)."""
    if w <= 0.0 or w >= 1.0:
        return b if w >= 1.0 else a
    return M.Translation(a.translation.lerp(b.translation, w)) @ a.to_quaternion().slerp(b.to_quaternion(), w).to_matrix().to_4x4()


def turned(x=0.0, y=0.0, z=0.0, pitch=0.0, roll=0.0, yaw=0.0):
    r = math.radians
    return M.Translation((x, y, z)) @ M.Rotation(r(yaw), 4, "Z") @ M.Rotation(r(roll), 4, "Y") @ M.Rotation(r(pitch), 4, "X")


# ---------------------------------------------------------------------------------------------------------------- akce Strážce
#: Probuzení: pod sochou to nejdřív zapracuje, pak se narovná, dupne a skloní k učni obě hlavy. Navazuje na pózu sochy (statue()).
WAKE = rigs.act(3.6, {
    "crouch": [(0, .30), (.5, .34), (1.3, .08), (1.9, -.02), (2.25, .36, "in"), (2.6, .05, "out"), (3.6, 0)],
    "lean": [(0, 7), (.5, 9), (1.4, -5), (1.9, -9), (2.25, 9, "in"), (2.5, 2, "out"), (3.6, 1)],
    "head_pitch": [(0, 16), (.8, 16), (1.5, -4), (1.95, -10), (2.3, 6, "in"), (3.1, 10), (3.6, 10)],
    "head_yaw@0": [(0, 0), (1.0, 0), (1.45, -16), (2.1, 0)], "head_yaw@1": [(0, 0), (1.25, 0), (1.75, 16), (2.3, 0)],
    "arm_swing": [(0, 4), (.6, 8), (1.9, -16), (2.25, 14, "in"), (2.5, 9, "out"), (3.6, 4)],
    "arm_raise": [(0, 0), (.6, 0), (1.9, 22), (2.25, 9, "in"), (3.6, 6)],
    "elbow_swing": [(0, 6), (1.9, 26), (2.25, 20, "in"), (3.6, 12)],
    "shrug": [(0, -3), (.7, -3), (1.3, 4), (1.9, 5), (2.25, -2, "in"), (3.6, 0)],
    "stomp": [(0, 0), (1.35, 0), (1.85, .75), (1.98, .8, "linear"), (2.25, 0, "in2")],
    "shift_l": [(0, 0), (1.2, 0), (1.8, -5), (2.25, 1, "in2"), (2.8, 0)],
    "roll": [(0, 0), (.45, 1.2), (.75, -1.4), (1.2, 0), (1.8, -5), (2.25, 3, "in2"), (2.5, 1, "out"), (3.6, 0)],
    "scatter": [(0, 0), (1.7, .3), (2.2, .1), (2.3, .8, "out"), (3.6, 0)],
    "tremble": [(0, 0), (.25, .5), (1.1, .45), (1.4, 0), (2.25, 0), (2.31, .7, "out"), (2.8, 0)],
}, [(2.25, "impact", "foot", 1.0)], real=True, stagger=0.0, blend=0.001)

#: Řev: rozpřáhne se, srazí pěsti před hrudí, paže se rozletí s deskami štítu do stran a obě hlavy řvou, dokud nahrávka drží sílu.
_C, _V = CLASH - ROAR, VOICE - ROAR
BELLOW = rigs.act(9.0, {
    "crouch": [(0, 0), (.75, .30), (_C, .55, "in2"), (_C + .2, .35, "out"), (_V + .5, .50), (_V + 2.2, .40), (_V + 4.4, .5), (_V + 5.4, .2), (9, 0)],
    "lean": [(0, 0), (.75, -13), (_C, 13, "in2"), (_C + .16, 5, "out"), (_V + .3, 9), (_V + 1.0, 0), (_V + 1.7, 8), (_V + 2.5, 0), (_V + 3.3, 9), (_V + 4.6, 5),
             (_V + 5.5, 2), (9, 0)],
    "twist": [(0, 0), (_V, 0), (_V + .55, -11), (_V + 1.4, 12), (_V + 2.3, -13), (_V + 3.2, 12), (_V + 4.2, -9), (_V + 5.2, 0)],
    "roll": [(0, 0), (_V, 0), (_V + .55, 5), (_V + 1.4, -5), (_V + 2.3, 5), (_V + 3.2, -5), (_V + 4.2, 3), (_V + 5.2, 0)],
    "arm_raise": [(0, 0), (.75, 44), (_C, 8, "in2"), (_C + .1, 9), (_V + .35, 70), (_V + 1.0, 52), (_V + 1.7, 72), (_V + 2.5, 54), (_V + 3.3, 72), (_V + 4.4, 58), (_V + 5.6, 14), (9, 0)],
    "arm_swing": [(0, 0), (.75, 16), (_C, 42, "in2"), (_C + .1, 40), (_V + .4, 2), (_V + 1.2, 12), (_V + 1.9, 0), (_V + 2.7, 12), (_V + 3.4, 0), (_V + 5.6, 4), (9, 0)],
    "elbow_swing": [(0, 0), (.75, 54), (_C, 82, "in2"), (_C + .1, 78), (_V + .4, 40), (_V + 1.0, 56), (_V + 1.7, 40), (_V + 2.5, 58), (_V + 3.3, 40), (_V + 4.4, 48), (_V + 5.6, 20), (9, 0)],
    "elbow_open": [(0, 0), (.75, 26), (_C, -54, "in2"), (_C + .1, -48), (_V + .4, 10), (_V + 4.4, 10), (_V + 5.6, 0)],
    "grip": [(0, 0), (.75, .3), (_C - .05, -.2), (_V, -.1), (_V + .5, .85), (_V + 4.4, .8), (_V + 5.4, .1)],
    "shrug": [(0, 0), (.75, 4), (_C, -2, "in2"), (_V + .4, 5), (_V + 4.4, 4), (_V + 5.6, 0)],
    "head_pitch@0": [(0, 0), (.75, -8), (_C, 14, "in"), (_V, 2), (_V + .35, -17, "out"), (_V + 2.4, -11), (_V + 3.4, -17), (_V + 4.6, -12), (_V + 5.6, 6), (9, 0)],
    "head_pitch@1": [(0, 0), (.75, -8), (_C, 14, "in"), (_V + .1, 4), (_V + .5, -14, "out"), (_V + 1.9, -18), (_V + 3.2, -11), (_V + 4.7, -15), (_V + 5.7, 6), (9, 0)],
    "head_yaw@0": [(0, 0), (_V, 0), (_V + .5, -10), (_V + 2.6, -4), (_V + 4.4, -12), (_V + 5.6, 0)],
    "head_yaw@1": [(0, 0), (_V, 0), (_V + .6, 10), (_V + 2.4, 14), (_V + 4.4, 6), (_V + 5.6, 0)],
    "head_up": [(0, 0), (_C, -2, "in"), (_V, -1), (_V + .35, 8, "out"), (_V + 4.4, 7), (_V + 5.6, 0)],                # hlavy se vysunou z límce, ať jsou vidět tlamy
    "head_fwd": [(0, 0), (_V, 0), (_V + .35, 7, "out"), (_V + 1.0, 4), (_V + 1.7, 8), (_V + 2.5, 4), (_V + 3.3, 8), (_V + 4.4, 5), (_V + 5.6, 0)],
    "head_roll": [(0, 0), (_V, 0), (_V + .8, 5), (_V + 2.2, -4), (_V + 3.7, 5), (_V + 5.2, 0)],
    "jaw@0": [(0, 0), (.75, .15), (_C, 0), (_V - .04, .1), (_V + .28, 1.0, "out"), (_V + 1.6, .92), (_V + 2.6, 1.1), (_V + 4.4, 1.0), (_V + 5.1, .6), (_V + 5.5, .15),
              (_V + 6.1, .5), (_V + 7.0, .4), (9, 0)],
    "jaw@1": [(0, 0), (_C, 0), (_V + .06, .1), (_V + .42, 1.05, "out"), (_V + 1.8, 1.1), (_V + 3.0, .95), (_V + 4.5, 1.05), (_V + 5.2, .5), (_V + 5.6, .1),
              (_V + 6.2, .45), (_V + 7.0, .3), (9, 0)],
    "glow": [(0, 0), (.75, -.3), (_C, 1.2, "in"), (_C + .3, .4), (_V + .5, 1.1), (_V + 4.6, 1.0), (_V + 5.8, .2), (9, 0)],
    "scatter": [(0, 0), (.75, -.4), (_C + .06, 1.3, "out"), (_V + 1.0, .9), (_V + 4.5, 1.0), (_V + 6.0, 0)],
    "tremble": [(0, 0), (_C - .02, 0), (_C + .03, .8, "out"), (_C + .2, .1), (_V + .3, .55), (_V + 1.4, .4), (_V + 3.2, .5), (_V + 4.4, .4), (_V + 5.3, 0)],
}, [(_C, "impact", "body", 1.0), (_V, "roar", "mouth", 1.0, {"length": 7.2})], real=True, stagger=0.0)

#: Drží rozevřený štít: předloktí po stranách, prsty povolené, při každém zaklapnutí se zhoupne.
HOLD = rigs.act(12.0, {
    "crouch": [(0, .2), (12, .2)], "lean": [(0, 3), (12, 3)],
    "arm_raise": [(0, 20), (12, 20)], "arm_swing": [(0, 34), (12, 34)], "elbow_swing": [(0, 46), (12, 46)], "elbow_open": [(0, 4), (12, 4)],
    "grip": [(0, .55), (12, .55)],
}, real=True, stagger=0.0, blend=0.01)


# ---------------------------------------------------------------------------------------------------------------- stavba
BANNERS = [("banner_1", (5.5, -4.5), 0.0, 1.0), ("banner_2", (15.5, -4.5), 0.0, 1.0),          # tyhle dva stojí na nádvoří i ve hře
           ("banner_2", (15.0, -11.0), 172.0, 1.45), ("banner_1", (1.75, -6.4), -80.0, 1.75), ("banner_0", (1.75, -11.9), -80.0, 1.75),
           ("banner_0", (7.9, -1.75), 0.0, 1.75), ("banner_2", (13.1, -1.75), 0.0, 1.75)]


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r1", max_lamps=8)
    world = next(o for o in place.objects if o.type == "MESH" and o.name.startswith("FILMWORLD"))
    lower(world, [(5.5, -4.5), (15.5, -4.5)])
    st.banners = [Banner(st, name, (*at, 0.0), turn, size, 11 + 7 * i) for i, (name, at, turn, size) in enumerate(BANNERS)]
    for name, azimuth, far, size in (("far_hills_0", 100, 130, 1.5), ("far_hills_1", 140, 140, 1.8), ("far_hills_0", 178, 130, 1.6), ("far_hills_1", 215, 135, 1.7),
                                     ("far_hills_0", 252, 130, 1.5), ("far_hills_1", 60, 140, 1.6), ("far_hills_0", 300, 130, 1.5)):
        st.model(name, V((10.5, -8.0, -1.0)) + direction(azimuth, 0) * far, azimuth + 90, size)
    st.low_sun = Sun(st)
    st.fires = [vfx.Fire(st, (x, y, 1.56), 0.42, "torch", seed=i, smoke=False, power=0.6) for i, (x, y) in enumerate(((7.5, -3.5), (13.5, -3.5), (2.5, -8.5), (18.5, -8.5)))]
    st.air = vfx.Motes(st, (10.5, -8.0, 1.8), (18, 14, 3.6), 220, "dust", seed=5)

    # ---- učeň: vystoupí z portálu, rozhlédne se, dojde k soše, ťukne na ni holí, pokrčí rameny a odejde na své místo
    st.portal = Portal(st, P)
    st.hero = hero = Actor(st, "hero", seed=5).at(P + V((0, -0.35, 0)), 90)
    hero.do(0, "pose", lean=4, crouch=0.05, open=1.6, blend=0.01)
    hero.do(1.55, "walk_to", OUT, speed=0.72, then=90)
    hero.do(1.5, "expression", eyes="wide", brows=(0.5, -0.3))
    hero.do(3.2, "expression", eyes="open", brows=(0.3, -0.1))
    hero.do(4.4, "shift_weight")
    hero.do(SLEEP + 0.4, "pose", lean=6, crouch=0.06, open=1.6, blend=0.5)
    hero.do(APPROACH - 0.2, "walk_to", KNOCK, speed=0.98, then=90)
    hero.do(APPROACH + 3.9, "expression", eyes="wide", brows=(0.6, -0.3), mouth="o")
    hero.do(TAP + 0.55, "expression", eyes="open", brows=(0.2, 0.3))
    hero.do(TAP + 0.6, "pose", lean=13, crouch=0.1, open=1.6, blend=0.6)                # nakloní se k soše
    hero.do(TAP + 2.66, "pose", lean=-4, crouch=0.1, shrug=0.5, open=1.6, blend=0.16)   # ucukne
    hero.do(TAP + 2.7, "expression", eyes="wide", brows=(0.8, -0.5), mouth="o")
    hero.do(TAP + 2.98, "step", (-0.28, 0.0))
    hero.do(TAP + 3.5, "pose", lean=1, shrug=0.2, crouch=0.04, open=1.6, blend=0.7)     # ztuhne a čeká
    hero.do(FACE + 0.3, "expression", eyes="open", brows=(0.3, -0.2), mouth="neutral")
    hero.do(SHRUG + 0.15, "turn_to", -82)
    hero.do(SHRUG + 0.9, "shrug")
    hero.do(SHRUG + 2.45, "shake", strength=0.6)
    hero.do(28.05, "walk_to", [V((9.7, -9.4, 0)), V((9.55, -11.75, 0))], speed=1.04, then=-80)
    hero.do(32.0, "expression", eyes="wide", brows=(0.6, -0.5))
    hero.do(32.2, "pose", lean=-2, shrug=0.5, crouch=0.08, blend=0.3)
    hero.do(RISE + 0.7, "walk_to", P, speed=0.8, then=STAND)              # mimo obraz dojde na místo hráče
    hero.do(GUST - 0.5, "expression", eyes="half", brows=(-0.6, 0.5), mouth="frown")
    hero.do(GUST - 0.5, "pose", lean=17, crouch=0.28, shrug=0.6, stride=10, blend=0.3)
    hero.do(GUST + 0.55, "pose", lean=25, crouch=0.36, shrug=0.8, stride=12, blend=0.35)
    hero.do(GUST + 1.55, "pose", lean=6, crouch=0.14, stride=6, blend=0.5)
    hero.do(GUST + 1.7, "expression", eyes="wide", brows=(0.2, 0.2), mouth="o")
    hero.do(SPARK - 0.4, "expression", eyes="open", brows=(-0.5, 0.8), mouth="frown")
    hero.do(CAST - 0.65, "cast", lambda: st.shield.root @ V((0, 0, 0.1)), form="quick")
    hero.do(SWALLOW + 0.15, "expression", eyes="wide", brows=(0.6, -0.4), mouth="o")
    hero.do(GEM + 0.75, "expression", eyes="wide", brows=(0.9, 0.0), mouth="smile")
    hero.do(SMASH - 0.2, "expression", eyes="open", brows=(-0.6, 0.9), mouth="frown")
    hero.do(SMASH - 0.2, "pose", lean=7, crouch=0.24, stride=9, blend=0.4)

    # ---- Strážce a jeho štít
    st.boss = boss = Creature(st, "type_guardian", seed=7).at(STAND, facing=-90)
    boss.acts = {**boss.acts, "wake": WAKE, "bellow": BELLOW, "hold": HOLD}
    boss._stomp_leg = 1
    boss.do(RISE, "wake")
    boss.do(ROAR, "bellow")
    boss.do(SHAPES, "hold")
    st.shield = TypeShield(st)

    # ---- prach a světlo řevu
    st.dust = vfx.Dust(st, "tan", ground=0.02, count=900, seed=3)
    st.fall = fx.Soft(st, 420, "chunk", "lit", size=[(0, 1), (1, 0.8)], alpha=[(0, 1), (0.85, 1), (1, 0)], colors=["cream", "tan"], gravity=-7.5, spin=260,
                      ground=0.02, bounce=0.25, near=0.6, seed=8, name="drobky")
    st.veil = fx.Soft(st, 420, "puff", "lit", size=[(0, 0.4), (0.4, 1.0), (1, 1.5)], alpha=[(0, 0), (0.1, 0.55), (0.6, 0.35), (1, 0)],
                      colors=["tan", "peach"], gravity=-0.9, drag=0.8, turbulence=0.4, spin=30, near=0.8, max_screen=0.2, seed=9, name="zavoj")
    st.wave = fx.Soft(st, 1500, "puff", "lit", size=[(0, 0.45), (0.3, 1.0), (1, 1.6)], alpha=[(0, 0), (0.1, 0.62), (0.55, 0.42), (1, 0)],
                      colors=["tan", "peach", "cream"], drag=0.75, turbulence=0.5, spin=40, ground=0.05, near=0.8, max_screen=0.22, seed=10, name="vlna")
    st.streaks = fx.Soft(st, 260, "drop", "lit", size=1.0, alpha=[(0, 0), (0.15, 0.8), (0.8, 0.8), (1, 0)], colors=["cream", "tan"], stretch=0.035, near=0.7,
                         seed=12, name="smitko")
    st.ring = vfx.Shockwave(st, "peach")
    st.spark = fx.Glow(st, color=GEM_TONE, size=0.42, power=0.0)
    st.tail = fx.Trails(st, 60, "add", name="ocas")
    st.ripple = fx.Trails(st, 260, "add", name="vlnky")
    st.shine = st.lamp((0, 0, -5), "ice", 0.0, 0.4)


def lower(world, spots) -> None:
    """Schová pod zem látku i tyč dvou praporů, které jsou slité s hradbami; na jejich místě stojí tytéž, ale pohyblivé."""
    co = np.zeros(len(world.data.vertices) * 3, np.float32)
    world.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    to = np.array(world.matrix_world, np.float32)
    at = co @ to[:3, :3].T + to[:3, 3]
    for x, y in spots:
        hit = (np.abs(at[:, 0] - x - 0.25) < 0.5) & (np.abs(at[:, 1] - y) < 0.3) & (at[:, 2] > 0.05)
        co[hit] = 0.0
        co[hit] = (np.array((x, y, -3.0), np.float32) - to[:3, 3]) @ np.linalg.inv(to[:3, :3]).T
    world.data.vertices.foreach_set("co", co.ravel())
    world.data.update()


def frame(st: kit.Stage, t: float) -> None:
    gate(st, t)
    act(st, t)
    st.boss.after(lambda: guard(st, t))
    dust(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(1.0 if t >= DARK else 1 - ramp(t, 0.0, 0.9, "sine"))


def once(st, name: str, t: float, when: float) -> bool:
    """Jednou, ve snímku, kdy film dojde do času when."""
    done = st.__dict__.setdefault("done", set())
    if t >= when - 1e-6 and name not in done:
        done.add(name)
        return True
    return False


def act(st, t: float) -> None:
    hero, boss = st.hero, st.boss
    face = boss.head(0).lerp(boss.head(1), 0.5) + V((0, -0.3, 0.3))
    # --- učeň: z portálu → rozhlédne se → socha → kámen pod výřezem → tvář → kamera → cesta → co to za mnou bylo → oči → drahokam
    if t < 1.85 or FACE <= t < SHRUG:
        hero.set(alpha=0.0)                                             # v portálu ještě není vidět; TVÁŘ je jeho pohled
    if t < 6.3:                                                         # rozhlédne se: k východnímu sloupu, kousek doleva, k soše
        hero.watch(V((key(t, [(2.9, 10.6), (3.6, 17.5, "sine"), (4.2, 17.5), (5.0, 8.3, "sine"), (5.5, 8.3), (6.3, 10.5, "sine")]),
                      key(t, [(2.9, -7.0), (3.6, -9.0, "sine"), (4.2, -9.0), (5.0, -10.6, "sine"), (5.5, -10.6), (6.3, -6.2, "sine")]),
                      key(t, [(2.9, 1.6), (3.6, 1.9), (5.0, 1.8), (6.3, 2.5)]))))
    elif t < APPROACH + 3.5:
        hero.watch(V((10.5, -6.2, key(t, [(5.1, 2.5), (APPROACH, 1.6), (APPROACH + 3.4, 1.1)]))))
    elif t < TAP + 0.6:
        hero.watch(face)                                                # zvedne hlavu k tvářím
    elif t < TAP + 3.1:
        hero.watch(TAP_AT)
    elif t < TAP + 4.3:
        hero.watch(st.shield.root @ V((0, -0.3, 0.3)))                  # stalo se něco?
    elif t < SHRUG + 0.2:
        hero.watch(face)
    elif t < SHRUG + 0.9:
        hero.watch(None)                                                # při otočce hlava jde s tělem
    elif t < SHRUG + 3.0:
        hero.watch(V((10.45, -12.0, 1.3)))                              # do kamery
    elif t < 32.1:
        hero.watch(V((10.2, -17.5, 1.2)))
    elif t < 33.5:
        hero.watch(V((10.6, -15.0, 1.3)))
    elif GEM <= t < GEM + 0.75:
        hero.watch(hero.staff_top())
    elif GEM + 0.75 <= t < SMASH:
        hero.watch(st.shield.seat("square").translation)
    else:
        hero.watch(face)
    knock(st, hero, t)
    grip = ramp(t, GUST - 0.4, GUST + 0.1) * (1 - ramp(t, SHAPES + 0.3, SHAPES + 0.9))
    if grip > 0.01:                                                   # druhá ruka chytí hůl těsně nad první
        hold = hero.hand_world("a")
        hero.set(reach_b=hold + (hero.staff_top() - hold).normalized() * 0.17, hand_b="fist")

    # --- Strážce: do probuzení je z kamene (nedýchá, nedívá se, má zavřené oči)
    stone = 1.0 - ramp(t, RISE - 0.1, RISE + 0.9)
    boss.energy = 1.0 - stone
    if t < RISE:
        boss.set(calm=1.0, crouch=0.30, lean=7, head_pitch=16, arm_swing=4, elbow_swing=6, shrug=-3)
    dawn = key(t, [(30.55, -1.12), (31.0, -0.55), (31.25, -0.85), (32.0, 0.15), (RISE + 0.6, 0.3), (RISE + 2.6, 0.2)])
    boss.set(glow=dawn if t < ROAR else 0.2)
    for head, wake in zip(boss.heads, (32.05, 32.5)):
        if t < wake:
            head["blink"] = -0.01
        elif t < SHAPES:
            head["blink"] = max(head["blink"], 0.5)
    boss.watch(None if t < RISE + 1.6 or ROAR <= t < SHAPES else hero.head_world())
    if once(st, "blíž", t, SHAPES):
        boss.place(NEAR, -90)
    if once(st, "k učni", t, SMASH):
        boss.place(NEAR + V((0, -0.3, 0)), -90)
        boss.do(t + 0.06, "walk_to", boss.stand_off(P + V((0, 0.1, 0))), speed=1.5)
        boss.do(SMASH + 1.12, "attack", P + V((0, 0.1, 0)))


def knock(st, hero, t: float) -> None:
    """Ťukání holí: učeň zvedne hůl, nakloní ji drahokamem ke kameni a třikrát na něj poklepe; hrot se dotkne, neprojde."""
    lift = ramp(t, TAP + 0.6, TAP + 1.3, "sine") * (1 - ramp(t, TAP + 2.62, TAP + 3.0, "sine"))
    if lift < 0.01:
        if TAP + 2.5 <= t < SHRUG + 0.2:
            hero.set(staff_plant=False)                                 # po ťuknutí hůl nechá v ruce, opře ji až při odchodu
        return
    push = 0.0
    for hit in TAPS:                                                  # nápřah, dotyk, odskok
        push = max(push, key(t, [(hit - 0.30, 0.0), (hit - 0.10, 0.45), (hit, 1.0, "in"), (hit + 0.06, 1.0, "linear"), (hit + 0.30, 0.0, "out")]))
    back, touch = STAFF_PITCH
    # Ruka zůstane v poloze, v níž drží opřenou hůl (paže dostane tutéž pózu napevno, jinak loutka nesenou hůl drží skoro
    # svisle), a hůl se jen sklápí v dlani: drahokam opíše oblouk dolů na kámen a zpátky.
    hero.set(staff_plant=False, staff_rot=lift * (back + (touch - back) * push), arm_a=(4.0, 70.0, 16.0, 0.0), hand_a="fist")


def gate(st, t: float) -> None:
    """Portál: rozzáří se, propustí učně a za ním se stáhne do bodu."""
    open = key(t, [(0.25, 0.0), (0.75, 1.08, "out"), (1.0, 0.98), (1.3, 1.0), (2.9, 1.0), (3.55, 0.0, "in")])
    pulse = key(t, [(0.25, 0.0), (0.7, 1.0, "out"), (1.2, 0.25), (1.85, 0.55), (2.25, 0.2), (2.9, 0.15), (3.3, 0.8, "out"), (3.6, 0.0)])
    st.portal.tick(st, t, max(0.0, open), max(0.0, pulse))


# ---------------------------------------------------------------------------------------------------------------- štít v čase
#: Kde díl letí při řevu: úhel nad Strážcem (stupně), poloměr.
ORBIT = {"square": (148, 1.75), "triangle": (32, 1.75), "round": (90, 1.72)}
TRY = 46.15                           # trojúhelník narazí na čtvercový výřez
CLICK = {"triangle": 47.25, "round": 47.7, "square": 48.15}
APART = {"square": turned(-1.55, 0.15, -0.62, yaw=-34, roll=-18), "triangle": turned(1.55, 0.15, -0.62, yaw=34, roll=18), "round": turned(0.0, -0.40, -0.32, pitch=-46)}


def guard(st, t: float) -> None:
    """Poloha štítu podle hotové pózy Strážce v tomto snímku."""
    boss, shield = st.boss, st.shield
    face = M.Rotation(boss.heading + math.pi / 2, 4, "Z")
    planted = M.Translation(boss.pos + V((0, -1.12, 0.91))) @ M.Rotation(math.radians(-4), 4, "X")
    chest = boss.joint("torso")
    sway = V((0.02 * noise(t * 0.8, 61), 0.03 * noise(t * 0.7, 62), 0.045 * math.sin(t * 1.7)))
    hover = M.Translation(V((boss.pos.x, boss.pos.y, max(chest.z - 0.88, 0.95))) + face @ V((0, -1.30, 0.28)) + sway) @ face @ M.Rotation(math.radians(4), 4, "X")
    up = key(t, [(RISE + 0.35, 0.0), (RISE + 0.75, 0.10), (RISE + 1.9, 1.0)])
    shield.root = blend(planted, hover, up)

    # rozevření desek
    out = key(t, [(ROAR + 0.25, 0.0), (CLASH - 0.1, 0.62), (CLASH, 0.70, "linear"), (CLASH + 0.35, 1.25, "out"), (CLASH + 1.0, 1.1), (GUST, 1.1)])
    if SHAPES <= t < SMASH:
        out = key(t, [(SHAPES + 0.1, 0.30), (SHAPES + 0.55, 0.0, "in")]) + 0.03 * clamp(1 - abs(t - SHAPES - 0.62) / 0.07)
    elif t >= SMASH:
        out = key(t, [(SMASH + 1.0, 0.0), (SMASH + 1.75, 1.3)])
    for name, far in APART.items():
        drift = turned(0.03 * noise(t * 0.9, 71), 0.0, 0.05 * noise(t * 0.8, 72 + len(name)), roll=3 * noise(t * 0.7, 75 + len(name)))
        wide = far.copy()
        wide.translation = wide.translation * max(0.0, out)
        shield.open[name] = blend(M.Identity(4), wide @ drift, clamp(out)) if out > 0.0 else M.Identity(4)
        if out > 1.0:
            shield.open[name] = wide @ drift

    # svítící díly: ve výřezu, na oběžné dráze při řevu, zpátky každý do svého
    centre = V((boss.pos.x, boss.pos.y, 2.25)) + face @ V((0, -0.35, 0))
    for name, (angle, radius) in ORBIT.items():
        if ROAR <= t < SHAPES:
            fly = key(t, [(ROAR + 0.55, 0.0), (CLASH, 0.12), (CLASH + 0.55, 1.0, "out")])
            a = math.radians(angle + 14 * math.sin((t - CLASH) * 0.8))
            spot = centre + face @ V((math.cos(a) * radius, 0, math.sin(a) * radius + 0.05 * math.sin(t * 2.1 + angle)))
            shield.loose[name] = (M.Translation(spot) @ face @ M.Rotation(math.radians(10 * math.sin(t * 1.4 + angle)), 4, "Y"), fly)
        elif SHAPES <= t < SMASH:
            shield.loose[name] = home(shield, name, t, face)
        elif t >= SMASH + 1.0:
            fly = key(t, [(SMASH + 1.0, 0.0), (SMASH + 1.7, 1.0)])
            a = math.radians(angle)
            shield.loose[name] = (M.Translation(centre + face @ V((math.cos(a) * radius, 0.3, math.sin(a) * radius))) @ face, fly)
        else:
            shield.loose.pop(name, None)
    # rozsvěcení: tvar po tvaru, při zaklapnutí a spolknutí jiskry se rozjasní
    for k, name in enumerate(("round", "triangle", "square")):
        power = 0.75 * ramp(t, 31.2 + 0.28 * k, 31.7 + 0.28 * k)
        power += 0.25 * ramp(t, CLASH, CLASH + 0.2)
        flash = max(0.0, 1 - max(0.0, t - CLICK[name]) / 0.45) if t >= CLICK[name] else 0.0
        gulp = max(0.0, 1 - abs(t - SWALLOW - 0.10 * k - 0.1) / 0.35)
        power += 0.7 * flash + 0.6 * gulp
        if name == "square":
            power += 0.45 * ramp(t, SAME + 0.2, SAME + 0.7) * (1 - ramp(t, SMASH, SMASH + 0.3))
        shield.power[name] = power
    shield.draw()
    spark(st, t)


def home(shield, name: str, t: float, face):
    """Cesta dílu do výřezu. Trojúhelník nejdřív narazí na čtvercový výřez, natočí se, odskočí a teprve pak najde svůj."""
    seat = shield.seat(name)
    ahead = M.Translation(face @ V((0, -0.42, 0)))
    side = {"square": -1.0, "triangle": 0.45, "round": 0.85}[name]
    wait = M.Translation(shield.root.translation + face @ V((side * 1.25, -0.42, {"square": 0.95, "triangle": -0.1, "round": -0.62}[name] + 0.05 * math.sin(t * 2.4 + side)))) @ face
    click = CLICK[name]
    before = ahead @ seat
    if name == "triangle" and t < TRY + 0.75:
        wrong = shield.seat("square")
        gate = M.Translation(face @ V((0, -0.23, 0))) @ wrong
        spin = 0.0
        if t > TRY:
            spin = key(t, [(TRY, 0), (TRY + 0.16, 30, "out"), (TRY + 0.34, -26), (TRY + 0.48, 0)])
        near = blend(wait, M.Translation(face @ V((0, -0.42, 0))) @ wrong, ramp(t, SHAPES + 0.1, TRY - 0.12))
        push = key(t, [(TRY - 0.16, 0), (TRY, 1.0, "in"), (TRY + 0.08, 0.72, "out"), (TRY + 0.30, 1.0, "in"), (TRY + 0.40, 0.7, "out"), (TRY + 0.75, -0.35, "out")])
        at = blend(near, gate, clamp(push))
        if push < 0:
            at = M.Translation(face @ V((0, 0.42 * push, 0))) @ near
        return at @ M.Rotation(math.radians(spin), 4, "Y"), 1.0
    start = wait
    begin = click - 0.85
    if name == "triangle":
        start, begin = M.Translation(face @ V((0, -0.42 * 1.35, 0))) @ shield.seat("square"), TRY + 0.75
    glide = blend(start, before, ramp(t, begin, click - 0.14))
    push = key(t, [(click - 0.17, 0.0), (click, 1.0, "in")])
    return blend(glide, seat, push), 1.0


def spark(st, t: float) -> None:
    """Učňova jiskra: z drahokamu do štítu; štít ji spolkne a po deskách se rozběhne slabý kruh."""
    shield, trail, rings = st.shield, st.tail, st.ripple
    trail.clear()
    rings.clear()
    goal = shield.root @ V((0.0, -0.16, 0.12))
    if CAST <= t < SWALLOW:
        w = (t - CAST) / (SWALLOW - CAST)
        start = getattr(st, "muzzle", None) or st.hero.staff_top().copy()
        st.muzzle = start
        arc = lambda k: start.lerp(goal, k) + V((0, 0, 0.22 * math.sin(math.pi * k)))
        st.spark.at, st.spark.power, st.spark.size = arc(w), 1.5, 0.34
        back = [arc(max(0.0, w - 0.06 * k)) for k in range(7)]
        r, g, b = GEM_TONE
        trail.line([tuple(p) for p in back], [0.12 * (1 - k / 6) + 0.01 for k in range(7)], [(r, g, b, 1.1 * (1 - k / 6)) for k in range(7)])
    else:
        st.spark.power = 0.0
    x = t - SWALLOW
    if 0 <= x < 0.9:
        face = shield.root.to_3x3()
        r, g, b, _ = kit.col("ice")
        for lag in (0.0, 0.2):
            y = clamp((x - lag) / 0.65)
            if 0 < y < 1:
                radius = 0.08 + 0.95 * ease(y, "out")
                points = [goal + face @ V((math.cos(a) * radius, 0, math.sin(a) * radius)) for a in np.linspace(0, math.tau, 11)]
                rings.line([tuple(p) for p in points], 0.05 + 0.13 * y, (r, g, b, 0.55 * (1 - y)))


# ---------------------------------------------------------------------------------------------------------------- prach
def dust(st, t: float) -> None:
    boss = st.boss
    drawn = 1.0 / st.fps
    shoulders = [boss.joint("sh_l"), boss.joint("sh_r")] if t > 0.2 else []
    # z ramen a hlav se sype prach: nejdřív pramínek, při probuzení naplno
    rate = key(t, [(31.9, 0), (32.3, 16), (RISE, 22), (RISE + 0.4, 110), (RISE + 2.4, 100), (RISE + 3.2, 40), (RISE + 3.6, 0)])
    st.pour = getattr(st, "pour", 0.0) + rate * drawn
    n, st.pour = int(st.pour), st.pour - int(st.pour)
    for k in range(n):
        side = k % 2
        s = shoulders[side] + V(((0.55 * rand(int(t * 480) + k, 5) + 0.05) * (1 if side else -1), -0.95, 0.42))
        st.fall.emit(1, s, velocity=(0, -0.25, 0.1), speed=0.25, size=0.05, life=1.4, variety=0.6)
        st.veil.emit(1, s, velocity=(0, -0.15, -0.9), speed=0.12, size=0.20, life=1.5, variety=0.5)
    if once(st, "odlepení", t, RISE + 0.45):
        for x in (-0.6, 0.0, 0.6):
            st.dust.burst(boss.pos + V((x, -1.15, 0.03)), 0.2, 0.45)
    if once(st, "dupnutí", t, RISE + 2.25):
        st.dust.burst(boss.foot(1), 0.45, 0.95)
    if once(st, "náraz", t, CLASH):
        st.ring.fire(boss.pos + V((0, -0.9, 0.05)), 6.5)
        middle = (boss.hand(0) + boss.hand(1)) / 2
        st.veil.emit(26, middle, speed=2.2, size=0.16, life=0.9)
        st.fall.emit(36, middle, speed=2.6, size=0.04, life=1.6)
        for ring in range(3):
            st.wave.emit_ring(70, boss.pos + V((0, -0.3, 0.12)), 0.9 + 0.2 * ring, speed=6.2 - 1.2 * ring, up=0.35, size=0.34, life=2.1, variety=0.4)
    # hlas žene prach po dlažbě pryč od Strážce, vlna za vlnou
    blow = ramp(t, VOICE, VOICE + 0.4) * (1 - ramp(t, SHAPES - 1.0, SHAPES - 0.3))
    if blow > 0.02:
        beat = 0.55 + 0.45 * math.sin((t - VOICE) * 4.2)
        st.wave.emit_ring(int(1 + 7 * blow * beat), boss.pos + V((0, -0.4, 0.10)), 1.3, speed=5.4, up=0.22, size=0.30, life=2.0, variety=0.5, power=0.8)
    if GUST - 0.2 <= t < SHAPES:
        way = (P - STAND).normalized()
        k = blow
        spots = np.array([(P.x + 5.0 * (rand(int(t * 24) * 9 + i, 21) - 0.5), P.y + 3.2 + 1.5 * rand(int(t * 24) * 9 + i, 22), 0.1 + 2.1 * rand(int(t * 24) * 9 + i, 23))
                          for i in range(int(9 * k))], np.float32).reshape(-1, 3)
        if len(spots):
            st.streaks.emit(len(spots), spots, velocity=tuple(way * 8.5), speed=0.8, size=0.018, life=0.7)
            st.wave.emit(len(spots[:3]), spots[:3] * (1, 1, 0.45), velocity=tuple(way * 6.0), speed=0.6, size=0.32, life=1.0, power=0.75)
    gust = key(t, [(CLASH, 0.0), (CLASH + 0.5, 0.9), (VOICE + 4.6, 1.0), (GUST + 1.6, 0.7), (SHAPES + 1.2, 0.0)])
    for i, banner in enumerate(st.banners):
        banner.gust = gust * (0.82 + 0.18 * noise(t * 2.3, 90 + i))
    if t > SMASH and boss.shake > 0.05 and once(st, f"krok{int(t * 3)}", t, t):
        st.dust.burst(boss.foot(0 if boss.legs[0]["planted"] else 1), 0.3, 0.5)


# ---------------------------------------------------------------------------------------------------------------- světlo
#: Světlo záběru jako u vlka: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění a disk
#: slunce (azimut, výška, poloměr ve stupních). Přední záběry mají slunce víc z jihozápadu, ať není tvář ve stínu.
RUST = dict(sun=(158, 17, (1.0, 0.62, 0.34), 1.7, 1.0), shade=(0.17, 0.115, 0.15), rim=(150, 22, "peach", 0.6),
            sky=((0.62, 0.25, 0.10), (0.36, 0.16, 0.13), (0.10, 0.075, 0.15)), fog=(0.62, 9.0, 75.0, (0.34, 0.16, 0.10)), grade=(1.0, 0.98, 0.98),
            disc=(150, 13, 8.0), figure=(1.0, 1.4, 1.0))
FRONT = {**RUST, "sun": (200, 20, (1.0, 0.66, 0.40), 1.7, 1.0), "rim": (40, 25, "peach", 0.45)}
LOOK = {GATE: {**RUST, "sun": (150, 19, (1.0, 0.64, 0.36), 1.6, 1.0), "figure": (1.1, 1.4, 1.1)},
        SLEEP: {**RUST, "disc": (121, 9, 9.5), "sun": (121, 12, (1.0, 0.60, 0.32), 1.7, 1.0), "rim": (121, 22, "peach", 0.9)},
        APPROACH: {**RUST, "disc": (160, 12, 9.0)}, TAP: {**RUST, "sun": (55, 22, (1.0, 0.66, 0.40), 1.7, 1.0), "rim": (200, 25, "peach", 0.5)},
        FACE: {**RUST, "disc": (100, 22, 9.0), "sun": (75, 26, (1.0, 0.62, 0.34), 1.8, 1.0), "rim": (110, 30, "peach", 1.0)},
        SHRUG: FRONT, BEHIND: {**RUST, "sun": (172, 19, (1.0, 0.62, 0.34), 1.6, 0.9)}, RISE: {**RUST, "disc": (124, 19, 10.0)},
        ROAR: {**RUST, "disc": (119, 19.5, 11.5), "sun": (135, 19, (1.0, 0.60, 0.32), 1.8, 1.05), "figure": (1.2, 1.8, 1.4)}, GUST: FRONT, SHAPES: FRONT,
        SPARK: {**RUST, "disc": (105, 12, 8.0)}, GEM: FRONT, SAME: FRONT, SMASH: {**RUST, "disc": (140, 15, 9.0)}}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    st.shine.data.energy = 0.0
    if CAST <= t < SWALLOW:
        st.shine.location, st.shine.data.energy = st.spark.at + V((0, -0.2, 0.2)), 18.0
    elif SWALLOW <= t < SWALLOW + 0.6:
        st.shine.data.energy = 40.0 * (1 - (t - SWALLOW) / 0.6) ** 2
    if getattr(st, "lit", None) == shot:
        return
    st.lit, look = shot, LOOK[shot]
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
    st.low_sun.glow.power = 0.32
    st.contrast(0.006, 0.86)
    st.painted_clouds(0.55)


# ---------------------------------------------------------------------------------------------------------------- kamera
def shoot(st, t: float) -> None:
    hero, boss, shield = st.hero, st.boss, st.shield
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    st.focus(None)
    if shot == GATE:
        w = ease(t / (SLEEP - GATE), "sine")
        at = V((14.6, -8.4, 1.8)).lerp(V((13.2, -9.4, 1.5)), w)                          # pomalu plyne k učni
        look = V((10.5, -12.45, 1.0)).lerp(V((10.5, -12.05, 1.15)), w)
        st.camera(at + breath * 0.012, look, 58 - 8 * w)
        st.focus((hero.head_world() - at).length if t > 1.9 else (st.portal.at - at).length, 2.0)
    elif shot == SLEEP:
        w = (t - SLEEP) / (APPROACH - SLEEP)
        at = V((19.3, -14.75, 1.3)).lerp(V((14.3, -15.0, 1.25)), ease(w, "sine"))        # jízda do boku podél jižních sloupů
        st.camera(at + breath * 0.01, STAND + V((0.0, 0.1, 1.8)), 46)
        st.focus((STAND + V((0, 0, 1.9)) - at).length, 1.4)
    elif shot == APPROACH:
        w = ease((t - APPROACH) / (TAP - APPROACH), "sine")
        up = ease(ramp(t, APPROACH + 1.0, TAP - 0.1), "sine")                            # pohled přejde od učně k soše
        at = V((14.3, -9.9, 0.7)).lerp(V((14.0, -7.7, 1.0)), w)                           # jde mu naproti, ať je vidět tvář
        look = (hero.head_world() + V((0.0, 0.3, 0.1))).lerp(V((10.25, -6.9, 1.6)), up)
        st.camera(at + breath * 0.012, look, 56 + 8 * up)
    elif shot == TAP:
        w = ease((t - TAP) / (FACE - TAP), "sine")
        at = V((12.6, -7.2, 1.1)).lerp(V((12.45, -7.3, 1.12)), w)                         # zepředu od severovýchodu
        st.camera(at + breath * 0.01, V((10.1, -7.6, 1.15)), 56)
        st.focus((hero.head_world() - at).length, 2.2)
    elif shot == FACE:
        w = ease((t - FACE) / (SHRUG - FACE), "sine")
        at = V((10.0, -8.1, 1.3)) + V((0.0, 0.12, 0.03)) * w                              # pohled učně vzhůru (učeň je skrytý)
        st.camera(at + breath * 0.008, STAND + V((0.0, -0.1, 2.75)), 56)
    elif shot == SHRUG:
        w = ease((t - SHRUG) / (BEHIND - SHRUG), "sine")
        at = V((10.5, -12.0, 1.1)).lerp(V((10.35, -11.8, 1.05)), w)                       # před učněm na ose, Strážce přímo za ním
        st.camera(at + breath * 0.01, V((10.15, -8.1, 1.45)).lerp(V((10.1, -8.0, 1.55)), w), 52)
        st.focus((hero.head_world() - at).length, 2.2)
    elif shot == BEHIND:
        w = ramp(t, BEHIND, RISE, "sine")
        at = V((10.35, -15.2, 1.12)).lerp(V((10.15, -14.75, 1.25)), w)
        st.camera(at + breath * 0.012, V((9.95, -9.6, 1.45)), 47 - 3 * w)
        near = (hero.head_world() - at).length
        st.focus(key(t, [(BEHIND, near), (30.9, near), (31.6, 8.3)]) if t < 31.6 else 8.3, 1.6)
    elif shot == RISE:
        up = ramp(t, RISE + 0.9, ROAR - 0.3)                          # jeřáb: od dlažby do výšky očí učně, ať štít nezakryje tváře
        at = V((12.7, -9.7, 0.26)).lerp(V((13.3, -11.3, 1.25)), up)
        look = V((10.6, -6.4, key(t, [(RISE, 0.30), (RISE + 0.7, 0.38), (RISE + 2.9, 1.95), (ROAR, 2.0)], "sine")))
        st.camera(at + breath * 0.012 + boss.jolt(0.035), look, 60)
    elif shot == ROAR:
        w = ease((t - ROAR) / (GUST - ROAR), "sine")
        a = math.radians(-57 - 13 * w)
        close = ramp(t, VOICE + 0.35, GUST - 0.5)                      # nejdřív celá postava a dlažba s prachem, pak blíž ke tlamám
        far = 7.7 - 2.5 * close
        at = STAND + V((math.cos(a) * far, math.sin(a) * far, 0.42))
        roar = ramp(t, VOICE, VOICE + 0.25) * (1 - 0.6 * ramp(t, VOICE + 3.5, GUST))
        at += V((noise(t * 7, 31), noise(t * 6.5, 32), noise(t * 8, 33))) * 0.045 * roar
        st.camera(at + breath * 0.02 + boss.jolt(0.04), STAND + V((0.0, 0, 1.80 + 0.76 * close)), 58 - 4 * close)
    elif shot == GUST:
        w = (t - GUST) / (SHAPES - GUST)
        at = V((12.45, -10.75, 0.85)).lerp(V((12.25, -10.95, 0.92)), ease(w, "sine"))
        st.camera(at + breath * 0.03, V((10.4, -12.4, 1.20)), 52)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == SHAPES:
        w = ease((t - SHAPES) / (SPARK - SHAPES), "sine")
        at = V((13.2, -14.1, 1.35)).lerp(V((12.9, -13.6, 1.4)), w)
        st.camera(at + breath * 0.012, V((10.68, -8.6, 1.56)), 57)
    elif shot == SPARK:
        w = ease((t - SPARK) / (GEM - SPARK), "sine")
        at = V((12.9, -15.3, 1.45)).lerp(V((12.8, -15.1, 1.45)), w)
        st.camera(at + breath * 0.012, V((10.75, -9.6, 1.45)), 52)
    elif shot == GEM:
        w = ease((t - GEM) / (SAME - GEM), "sine")
        at = V((11.40, -9.95, 1.02)).lerp(V((11.22, -10.2, 1.08)), w)      # z podhledu, ať je za tváří nebe, ne pole
        st.camera(at + breath * 0.01, V((10.35, -12.45, 1.40)), 50)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == SAME:
        gem = hero.staff_top()
        w = ease((t - SAME) / (SMASH - SAME), "sine")
        goal = shield.seat("square").translation
        at = gem + (gem - goal).normalized() * 1.15 + V((0.30, 0, 0.02)) + V((-0.06, 0, 0)) * w
        st.camera(at + breath * 0.006, gem.lerp(goal, 0.6) + V((0.12, 0, 0)), 34)
        st.focus(key(t, [(SAME + 0.25, (gem - at).length), (SAME + 0.7, (goal - at).length)]), 1.6)
    else:
        w = ease((t - SMASH) / (DARK - SMASH), "sine")
        at = V((14.6, -14.0, 0.50)).lerp(V((13.6, -13.9, 0.36)), w)
        look = V((11.0, -10.3, 1.75)).lerp(V((10.75, -11.0, 2.0)), w)
        st.camera(at + breath * 0.012 + boss.jolt(0.03), look, 62 + 6 * w)                 # záběr se rozevírá, ať zvednuté pěsti zůstanou v obraze

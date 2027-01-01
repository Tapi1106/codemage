"""Nástup posledního bosse – srdce Jádra, aréna boss_r9. Největší a nejpodivnější z filmů o bossech, ale ne hororový.

Hráč má pochopit, že tady stejný pokus nevede ke stejnému výsledku – a že jediná věc, které se dá věřit, je svisle opřená hůl.
Nad severní hradbou visí zatmělé slunce Jádra: černý kotouč s bílou hranou v temně rudé mlze. Je to hlavní světlo filmu (učni svítí
do tváře, tvora kreslí zezadu) a zároveň ukazatel, jak moc pravidla platí: čím hůř, tím víc se jeho pásy rozjíždějí do stran.

   0,0–13,0  PŘÍCHOD, jeden nestříhaný záběr: klidný průlet prázdnou arénou k bráně, vpravo nad hradbou visí zatmění. Učeň vyjde
             z portálu, ten se za ním zavře. Rozhlédne se, chvíli kotouč pozoruje – a jakmile se otočí, kotouč sebou cukne.
             Učeň se ohlédne: nic. Asi se mu to zdálo.
  13,0–15,7  U TRUHLY, od země: hůl zavadí o kamínek, ten spadne, odskočí a leží. Tak to má být.
  15,7–20,8  PODRUHÉ: učeň shodí druhý sám. V půli pádu se zastaví – a začne stoupat k zatmění. Učeň ho sleduje očima.
  20,8–31,7  ZJEVENÍ, jeden záběr zpoza učně: kotouč je díra. Rozsvítí se v ní oči, přes bílý okraj se přehmátnou nohy, okraj se pod
             nimi láme do pásů. Tvor se vysouká ven, přeskočí hradbu a dopadne před učně.
  31,7–42,0  ŘEV: prach se rozestoupí, tvor se zvedne do plné výšky, rozevře křídla a dlaždice se vznesou; každá spadne jinak.
  42,0–44,4  UČEŇ ZEPŘEDU: přikrčí se, chytí hůl oběma rukama a opře ji o zem.
  44,4–49,0  ZA HOLÍ: brána, sloupy, hradba i zem pod tvorem se vychylují, každá jinak. Svislá zůstala jen hůl.
  49,0–51,9  KAMÍNEK: svět je zase rovný a tichý. Druhý kamínek konečně dopadne – a v tom tvor vyrazí. Tma přijde před dopadem,
             skok dokončí hra.
"""
import math

import bmesh
import bpy
import numpy as np

from film import kit, rigs, vfx
from film.creature import Creature, _line_material
from film.puppet import HOLD, Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location
from scenes.boss_two_headed_wolf import direction, once

V, M = kit.Vector, kit.Matrix

META = {
    "id": "boss_undefined_behavior", "duration": 51.9, "order": 108,
    "title": {"cs": "Undefined Behavior", "en": "Undefined Behavior"},
    "trigger": "boss:undefined_behavior",
    "locations": ["boss_r9"],
    "captions": [
        (1.2, 5.6, "V srdci Jádra přestávají platit pravidla.", "In the heart of the Core, the rules stop working."),
        (17.9, 20.8, "Stejný pokus, jiný výsledek.", "Same try, different result."),
        (44.8, 48.6, "Jen hůl stojí rovně. Podle ní poznáš, co se vychýlilo.", "Only the staff stands straight. It shows you what has shifted."),
    ],
    "sound": {"music": {"file": "boss_undefined_behavior.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 0.8}},
}

#: Začátky záběrů.
GATE, KNOCK, AGAIN, SKY, ROAR = 0.0, 13.0, 15.7, 20.8, 31.7
#: Příchod: učeň vykročí, portál se zavře, dojde a rozhlíží se, dívá se na zatmění, otočí se od něj, kotouč cukne, ohlédnutí, jde dál.
OUT, SHUT, HALT, GAZE, LEAVE, TWITCH, DOUBT, GO = 2.4, 4.7, 7.1, 8.1, 10.0, 10.75, 11.1, 12.15
HIT = KNOCK + 1.1                              # hůl zavadí o první kamínek
PUSH = AGAIN + 1.4                             # učeň strčí do druhého
#: Zjevení: rozsvítí se první oko, první noha sáhne přes okraj, tělo se začne soukat ven, odraz, dopad, vztyčí se.
EYES, GRIP, HAUL, LEAP, TOUCH, STAND = SKY + 1.2, SKY + 3.4, SKY + 4.7, SKY + 8.35, SKY + 9.4, ROAR + 0.5
VOICE = ROAR + 4.65                            # otevřou se kusadla a zazní hlas
BRACE = VOICE + 5.65
STAFF, DROP = BRACE + 2.4, BRACE + 7.0
LAND = DROP + 1.5                              # druhý kamínek dopadne
DARK = LAND + 0.7
HINGE, EDGE = -7.0, -3.0               # pruh dlažby pod tvorem: řádky mezi těmito y
STRIP = (8, 13)                        # …a sloupce
THICK = 0.36
SPOT = V((10.5, -5.5, 0.0))            # boss_spawn
P = V((10.5, -12.5, 0.0))              # hráč
HOLE, WIDE = V((10.5, 2.2, 7.45)), 2.8 # ve zjevení je kotouč skutečná díra za hradbou: střed a poloměr v metrech
EYE = V((10.0, -13.65, 0.62))          # odkud se na ni díváme
FACE = (EYE - HOLE).normalized()       # kam je díra otočená
SUNWARD = direction(64, 19.0)          # kde visí zatmění při příchodu
REST = V((10.5, -5.27, 1.61))          # hruď tvora, když stojí na SPOT
INSIDE = V((10.5, -1.22, 0.0))         # v bráně za portálem, odkud učeň vychází
VEIL = -1.93                           # y portálu, těsně před mříží brány


def turn(pivot, axis: str, degrees: float):
    """Otočení kolem bodu."""
    return M.Translation(V(pivot)) @ M.Rotation(math.radians(degrees), 4, axis) @ M.Translation(-V(pivot))


# ------------------------------------------------------------------------------------------------------------------- obloha
def glow_material(name: str, additive: bool):
    """Barva z vrcholů, která svítí sama a mlha na ni nesahá; additive ji k obloze přičte."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
    tint.attribute_name = "Color"
    links.new(tint.outputs["Color"], shine.inputs["Color"])
    last = shine.outputs[0]
    if additive:
        clear, both = nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeAddShader")
        links.new(last, both.inputs[0])
        links.new(clear.outputs[0], both.inputs[1])
        last = both.outputs[0]
        mat.surface_render_method = "BLENDED"
    links.new(last, out.inputs["Surface"])
    return mat


class Eclipse:
    """Zatmělé slunce Jádra: černý kotouč s bílou hranou, složený z vodorovných pásů. shift = jak moc se pásy rozjedou do stran.
    Jede s kamerou (je nekonečně daleko), kolem něj je rudá záře."""

    FAR = 420.0
    CUTS = (-1.2, -0.56, -0.24, 0.20, 0.64, 1.2)
    SLIDE = (-0.85, -0.25, 0.75, 0.2, -0.5)     # posun se mění pozvolna: rozříznutý kotouč, ne ozubené kolo
    RIM = 1.055

    def __init__(self, st) -> None:
        self.way, self.radius, self.shift = direction(90, 20), 12.0, 0.0
        self.hole, self.kick = False, [0.0] * len(self.SLIDE)      # hole = visí v HOLE, kick = kam nohy tvora odstrčily který pás
        solid, soft = glow_material("UbSun", False), glow_material("UbHalo", True)
        rings, steps = 26, 48
        verts, faces, colors = [], [], []
        for i in range(rings + 1):
            r = 0.9 + 3.6 * (i / rings) ** 1.6
            glow = 0.30 * max(0.0, 1.0 - i / rings) ** 2.2 + 0.34 * math.exp(-(r - 1.0) / 0.16) * (i < rings)
            near = 0.10 * math.exp(-(r - 1.0) / 0.12) * (i < rings)
            for k in range(steps):
                a = k * math.tau / steps
                verts.append((r * math.cos(a), r * math.sin(a), -0.02))
                colors.append((0.62 * glow, 0.10 * glow + near, 0.13 * glow + near, 1.0))
        for i in range(rings):
            for k in range(steps):
                a, b = i * steps + k, i * steps + (k + 1) % steps
                faces.append((a, b, b + steps, a + steps))
        mesh = bpy.data.meshes.new("zare")
        mesh.from_pydata(verts, [], faces)
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(colors, np.float32).ravel())
        self.halo = st.add("zare", mesh, soft, shadow=False)
        self.slabs = []
        for low, high in zip(self.CUTS, self.CUTS[1:]):
            verts, faces, colors = [], [], []
            for radius, z, tone in ((self.RIM, 0.0, (1.0, 0.93, 0.90, 1.0)), (1.0, 0.004, (0.012, 0.003, 0.008, 1.0))):
                a, b = max(low, -radius), min(high, radius)
                start = len(verts)
                for i in range(15):
                    y = a + (b - a) * i / 14
                    x = math.sqrt(max(0.0, radius * radius - y * y))
                    verts += [(-x, y, z), (x, y, z)]
                for i in range(14):
                    q = start + 2 * i
                    faces.append((q, q + 1, q + 3, q + 2))
                    colors.append(tone)
            mesh = bpy.data.meshes.new("pas")
            mesh.from_pydata(verts, [], faces)
            layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
            layer.data.foreach_set("color", np.repeat(np.array(colors, np.float32), 4, axis=0).ravel())
            self.slabs.append(st.add("pas", mesh, solid, shadow=False))
        self.stars = kit._Stars(st, count=110)
        self.stars.strength = 0.35
        st.tickers += [self, self.stars]

    def tick(self, st) -> None:
        if self.hole:
            base = M.Translation(HOLE) @ FACE.to_track_quat("Z", "Y").to_matrix().to_4x4() @ M.Scale(WIDE, 4)
        else:
            face = (-self.way).to_track_quat("Z", "Y").to_matrix().to_4x4()
            base = M.Translation(st.cam.matrix_world.translation + self.way * self.FAR) @ face @ M.Scale(self.FAR * math.tan(math.radians(self.radius)), 4)
        self.halo.matrix_world = base
        for obj, slide, kick in zip(self.slabs, self.SLIDE, self.kick):
            obj.matrix_world = base @ M.Translation((slide * self.shift + kick, 0, 0))


# ------------------------------------------------------------------------------------------------------------------- aréna
class Pieces:
    """Kusy arény, které se hnou: herní mapa je jedna síť, její trojúhelníky se roztřídí do políček 1×1 m a skupina políček dostane
    vlastní matici. Bez matice (nebo s jednotkovou) je aréna přesně herní. Dlaždice nemají ve hře tloušťku – dá jim ji slab()."""

    COLS, ROWS = 21, 16

    def __init__(self, st, place) -> None:
        self.st = st
        obj = max((o for o in place.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
        self.mesh = mesh = obj.data
        co = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", co)
        matrix = np.array(obj.matrix_world, np.float32)
        self.base = co.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3]
        self.back = np.linalg.inv(matrix)
        loops = np.empty(len(mesh.loops), np.int32)
        mesh.loops.foreach_get("vertex_index", loops)
        totals = np.empty(len(mesh.polygons), np.int32)
        mesh.polygons.foreach_get("loop_total", totals)
        owner = np.repeat(np.arange(len(totals)), totals)
        middle = np.stack([np.bincount(owner, self.base[loops, a], len(totals)) / totals for a in range(3)], axis=1)
        col, row = np.floor(middle[:, 0]).astype(int), np.floor(-middle[:, 1]).astype(int)
        inside = (col >= 0) & (col < self.COLS) & (row >= 0) & (row < self.ROWS) & (middle[:, 2] > -0.3)
        cell = np.where(inside, row * self.COLS + col, -1)
        self.cell = np.full(len(self.base), -1)
        self.cell[loops] = cell[owner]
        self.groups, self.matrix, self.solid, self._moved = {}, {}, {}, True

    def group(self, name: str, cells) -> None:
        self.groups[name] = np.flatnonzero(np.isin(self.cell, [r * self.COLS + c for c, r in cells]))
        self.matrix[name] = M.Identity(4)

    def slab(self, name: str, x0, x1, y0, y1, thick: float, edge: float = 0.0) -> None:
        """Spodek a boky zvednutého kusu, případně svítící bílá hrana kolem dokola."""
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        items = [self.st.box((x1 - x0 - 0.01, y1 - y0 - 0.01, thick), (cx, cy, -thick - 0.012), "dusk")]
        if edge:
            for size, at in (((x1 - x0, edge, 0.03), (cx, y0 + edge / 2)), ((x1 - x0, edge, 0.03), (cx, y1 - edge / 2)),
                             ((edge, y1 - y0, 0.03), (x0 + edge / 2, cy)), ((edge, y1 - y0, 0.03), (x1 - edge / 2, cy))):
                items.append(self.st.box(size, (*at, -0.02), "white", lit=False))
        self.solid[name] = [(obj, M.Translation(obj.location)) for obj in items]
        for obj in items:
            obj.hide_render = True

    def attach(self, name: str, obj) -> None:
        home = M.Translation(obj.location) @ obj.rotation_euler.to_matrix().to_4x4() @ M.Diagonal((*obj.scale, 1))
        self.solid[name].append((obj, home))

    def apply(self) -> None:
        still = M.Identity(4)
        active = [n for n, m in self.matrix.items() if m != still]
        if active or self._moved:
            co = self.base.copy()
            for name in active:
                m = np.array(self.matrix[name], np.float32)
                pick = self.groups[name]
                co[pick] = co[pick] @ m[:3, :3].T + m[:3, 3]
            co = co @ self.back[:3, :3].T + self.back[:3, 3]
            self.mesh.vertices.foreach_set("co", co.astype(np.float32).ravel())
            self.mesh.update()
        self._moved = bool(active)
        for name, items in self.solid.items():
            for obj, home in items:
                if obj.type == "MESH":
                    obj.hide_render = name not in active
                obj.matrix_world = self.matrix[name] @ home


#: Dlaždice, které při řevu vzlétnou: (sloupec, řádek). Učeň, truhla, kamera a tvor mají pod sebou pevno.
FLYING = [(6, 6), (7, 8), (5, 8), (6, 10), (14, 6), (14, 8), (15, 8), (4, 7), (16, 7), (7, 5), (14, 4), (5, 10), (8, 10), (6, 4), (16, 9), (4, 9), (3, 6),
          (17, 6), (8, 8), (13, 7)]


def tile_matrix(n: int, t: float):
    """Dráha jedné vzneslé dlaždice. Každá vyletí jindy, jinak vysoko, jinak se otáčí – a každá spadne po svém: některá rovnou dolů,
    jiná se zastaví v půli, další nejdřív uhne nahoru a poslední sedne pomalu jako list."""
    c, r = FLYING[n]
    x, y = c + 0.5, -(r + 0.5)
    up = VOICE + 0.12 + 0.05 * math.hypot(x - SPOT.x, y - SPOT.y) + 0.5 * rand(n, 1)
    down = VOICE + 3.0 + 1.9 * rand(n, 2)
    if t < up:                                                    # při dopadu tvora nadskočí, čím blíž, tím dřív a výš
        far = math.hypot(x - SPOT.x, y - SPOT.y)
        s = (t - TOUCH - 0.03 * far) / (0.42 + 0.14 * rand(n, 6))
        if not 0 < s < 1:
            return M.Identity(4)
        lean = math.radians((9 + 8 * rand(n, 7)) * math.sin(math.pi * s))
        return (M.Translation((x, y, (1.5 / far) * 1.3 * s * (1 - s) + 0.5 * math.sin(lean))) @ M.Rotation(lean, 4, V((SPOT.y - y, x - SPOT.x, 0)))
                @ M.Translation((-x, -y, 0)))
    if t > down + 1.6:
        return M.Identity(4)
    high = 0.7 + 1.5 * rand(n, 3)
    lift = high * ramp(t, up, up + 1.1, "out") + 0.10 * math.sin(2.1 * (t - up) + n) * ramp(t, up + 0.6, up + 1.4)
    kind, s = n % 4, t - down
    if s > 0:
        if kind == 0:
            lift *= 1 - clamp(s / 0.42) ** 2
        elif kind == 1:                                           # zastaví se v půli pádu, pak teprve dopadne
            lift *= key(s, [(0, 1.0), (0.3, 0.45, "out"), (0.95, 0.45), (1.25, 0.0, "in")])
        elif kind == 2:                                           # uhne nahoru
            lift *= key(s, [(0, 1.0), (0.5, 1.45, "sine"), (1.0, 0.0, "in")])
        else:
            lift *= 1 - ramp(s, 0, 1.5, "sine")
    level, spin = clamp(lift / 0.5), t - up
    m = M.Translation((x, y, max(0.0, lift)))
    m = m @ M.Rotation(math.radians(level * 26 * math.sin(spin * (0.7 + 0.5 * rand(n, 4)) + n)), 4, "X")
    m = m @ M.Rotation(math.radians(level * 24 * math.sin(spin * (0.6 + 0.6 * rand(n, 5)) + 2 * n)), 4, "Y")
    return m @ M.Translation((-x, -y, 0))


class Gateway:
    """Portál v bráně: neprůhledná plocha z velkých pixelů, která líně víří. Kdo je za ní, není vidět, takže se jím dá projít.
    open 0..1 = jak je roztažený, wave 0..1 = rozvlnění při průchodu."""

    COLS, ROWS = 14, 24
    TONES = np.array([(0.020, 0.004, 0.045), (0.060, 0.012, 0.125), (0.165, 0.035, 0.290), (0.42, 0.13, 0.62), (0.80, 0.52, 0.95)], np.float32)

    def __init__(self, st) -> None:
        self.open = self.wave = 0.0
        c, r = np.meshgrid(np.arange(self.COLS), np.arange(self.ROWS))
        self.x, self.z = (c.ravel() + 0.5) / self.COLS - 0.5, (r.ravel() + 0.5) / self.ROWS - 0.5
        verts, faces = [], []
        for i, k in zip(c.ravel(), r.ravel()):
            faces.append(tuple(range(len(verts), len(verts) + 4)))
            verts += [((i + a) / self.COLS - 0.5, 0.0, (k + b) / self.ROWS) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        mesh = bpy.data.meshes.new("portal")
        mesh.from_pydata(verts, [], faces)
        self.layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.obj = st.add("portal", mesh, glow_material("UbGate", False), shadow=False)
        self.lamp = st.lamp((10.5, VEIL - 0.8, 1.2), "violet", 0.0, 0.5)
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.obj.hide_render = self.open < 0.01
        self.lamp.data.energy = self.open * (26 + 30 * self.wave)
        if self.open < 0.01:
            return
        self.obj.matrix_world = M.Translation((10.5, VEIL, 0.0)) @ M.Diagonal((1.42 * self.open, 1, 2.42, 1))
        x, z, t = self.x * 1.42, self.z * 2.42, st.time
        far = np.hypot(x, z * 0.62)
        swirl = np.sin(9.0 * far - 1.9 * t + 2.0 * np.arctan2(z * 0.62, x)) * 0.5 + 0.5
        light = 0.62 * swirl * (0.35 + 0.65 * np.clip(far / 0.7, 0, 1)) + 0.35 * np.clip((far - 0.45) / 0.35, 0, 1) + 0.22 * self.wave
        tone = self.TONES[np.clip((light * 4).astype(int), 0, 4)]
        self.layer.data.foreach_set("color", np.repeat(np.hstack([tone, np.ones((len(tone), 1), np.float32)]), 4, axis=0).ravel())
        self.obj.data.update()


class Pebble:
    """Kamínek i s černou linkou jako postavy; dráhu a otočení mu každý snímek dá scéna."""

    def __init__(self, st, radius: float, seed: int) -> None:
        self.obj = st.add("kaminek", self.mesh(radius, seed, 1.0, "white"), st.toon)
        shell = self.mesh(radius, seed, 1.0 + 0.011 / radius, "black")
        shell.flip_normals()
        self.line = st.add("linka", shell, _line_material(), shadow=False)
        self.at = V((0, 0, 0))

    @staticmethod
    def mesh(radius: float, seed: int, grow: float, color):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=radius * grow)
        for i, vert in enumerate(bm.verts):
            vert.co *= 0.82 + 0.36 * rand(i, seed)
            vert.co.z *= 0.8
        mesh = bpy.data.meshes.new("kaminek")
        bm.to_mesh(mesh)
        bm.free()
        kit.paint(mesh, color)
        return mesh

    def put(self, at, spin=(0.0, 0.0, 0.0)) -> None:
        self.at = V(at)
        m = M.Translation(self.at) @ M.Rotation(spin[2], 4, "Z") @ M.Rotation(spin[1], 4, "Y") @ M.Rotation(spin[0], 4, "X")
        self.obj.matrix_world = self.line.matrix_world = m


# ------------------------------------------------------------------------------------------------------------------- tvor
class Beast(Creature):
    """Tvor, který umí vylézt z díry: co je z těla ještě za rovinou kotouče, stáhne se k jeho středu (kotouč ho zakryje), jen oči
    prosvítají ven. eyelid(i) = jak moc je otevřené i-té oko."""

    hole = False
    _eyes = None

    @staticmethod
    def eyelid(i: int) -> float:
        return 1.0

    def _iris(self) -> list:
        """Vrcholy jednotlivých očí (oči jsou v modelu jeden díl) a vrcholy jejich obrysu."""
        skin, part = self.skin, self.index["eyes"]
        pick, bone, _ = skin.groups[0]
        mine = set(pick[(bone == part) & (pick < skin.solid)].tolist())
        home = {v: v for v in mine}

        def root(v):
            while home[v] != v:
                v = home[v]
            return v
        spots = {}
        for v in mine:                                            # rohy téže kostky leží na sobě, i když nemají společnou plochu
            spots.setdefault(tuple(np.round(self._still[v], 4)), []).append(v)
        for group in [*spots.values(), *(f for f in skin.faces.tolist() if f[0] in mine)]:
            for v in group[1:]:
                home[root(v)] = root(group[0])
        eyes = {}
        for v in mine:
            eyes.setdefault(root(v), []).append(v)
        return [np.array(e) for e in sorted(eyes.values(), key=len, reverse=True)]

    def _finish(self, stage, t, c) -> None:
        super()._finish(stage, t, c)
        self.skin.obj.visible_shadow = not self.hole
        if not self.hole:
            return
        skin = self.skin
        co, mid, out = skin.vertices, np.array(HOLE, np.float32), np.array(FACE, np.float32)
        if self._eyes is None:
            self._still = co.copy()
            self._eyes = self._iris()
        lens = np.array(stage.cam.matrix_world.translation, np.float32)
        deep = (co - mid) @ out
        for i, eye in enumerate(self._eyes):
            if deep[eye].max() < 0.05:                            # celé oko je uvnitř: ukáže se na kotouči, kde by bylo vidět skrz
                ray = co[eye] - lens
                flat = lens + ray * (((mid + 0.05 * out - lens) @ out) / (ray @ out))[:, None]
                low = flat.mean(0)
                flat[:, 2] = low[2] + (flat[:, 2] - low[2]) * self.eyelid(i)
                co[eye], deep[eye] = flat, 0.05
        back = deep < 0.0
        flat = co[back] - mid - deep[back, None] * out
        far = np.linalg.norm(flat, axis=1)
        co[back] += flat * (np.minimum(1.0, 0.86 * WIDE / np.maximum(far, 1e-4)) - 1.0)[:, None]
        skin.mesh.vertices.foreach_set("co", co[:skin.solid].ravel())
        skin.mesh.update()


#: Řev: nádech k zemi, pak se vzepře, zdvihne přední nohy a rozevře křídla. Kusadla drží čas hlasu ze sound/voices.py
#: (naplno 0,2–5,4 s po otevření) a zavírají se trhaně jako on.
GASP = 0.95
SCREAM = {**rigs.act(8.0, {
    "crouch": [(0, 0), (.7, .85), (.85, .9, "linear"), (1.1, -.45, "in2"), (1.3, -.2, "out"), (5.6, -.25), (6.8, 0)],
    "pitch": [(0, 0), (.7, 9), (.85, 11, "linear"), (1.1, -13, "in2"), (1.3, -5, "out"), (2.4, -8), (3.6, -4), (4.8, -7), (5.8, -4), (6.8, 0)],
    "shift_f": [(0, 0), (.8, -7), (1.1, 3, "in2"), (5.6, 0), (8, 0)],
    "claw": [(0, 0), (.8, 0), (1.35, 1, "inout"), (5.6, 1), (6.2, 0, "in")],
    "claw_fwd": [(0, 0), (1.15, 0), (1.6, .2), (2.2, -.05), (3.0, .22), (3.9, -.02), (4.8, .2), (5.5, .1), (5.95, 1, "in2"), (6.3, 1)],
    "wing": [(0, 0), (.7, -14), (.85, -16, "linear"), (1.15, 22, "in2"), (1.35, 4, "out"), (2.6, 14), (3.8, 0), (5.0, 12), (6.8, 0)],
    "buzz": [(0, 0), (1.05, 0), (1.25, .8, "out"), (5.0, .6), (5.8, 0)],
    "jaw": [(0, 0), (.8, .1), (1.1, 1.15, "in2"), (1.7, .85), (2.1, 1.15), (2.7, .8), (3.1, 1.15), (3.7, .85), (4.2, 1.1), (4.8, .75), (5.2, .95), (5.7, .45),
            (6.3, 0)],
    "head_pitch": [(0, 0), (.7, 15), (1.1, -6, "in2"), (2.6, 3), (4.2, -4), (5.6, 2), (6.8, 0)],
    "head_roll": [(0, 0), (1.3, 0), (2.4, 7), (3.6, -7), (4.8, 5), (6.0, 0)],
    "head_fwd": [(0, 0), (.8, -3), (1.1, 5, "in2"), (5.4, 4), (6.6, 0)],
    "tremble": [(0, 0), (.5, .2), (1.0, .4), (1.2, .7, "out"), (4.8, .45), (5.8, 0)],
    "scatter": [(0, 0), (1.05, 0), (1.25, 1.4, "out"), (5.0, 1), (6.4, 0)],
    "glow": [(0, 0), (.85, -.3), (1.2, .7, "in2"), (5.0, .5), (6.4, 0)],
}), "real": True}


OFF = 0.82                              # kdy se při útoku odrazí


def pounce(attack: dict, slower: float = 2.4) -> dict:
    """Herní výpad s delším letem: na sedm metrů potřebuje skok čas, jinak tvor obrazem jen problikne."""
    def warp(at: float) -> float:
        return at if at <= OFF else OFF + (at - OFF) * slower
    tracks = {name: [(warp(k[0]), *k[1:]) for k in keys] for name, keys in attack["tracks"].items()}
    tracks["claw"] = [(0, 0), (OFF, 0), (OFF + 0.75, 1, "sine"), (warp(1.5), 1), (warp(1.85), 0, "in")]      # přední nohy se zvedají celý let
    return {**attack, "len": warp(attack["len"]), "events": [(warp(e[0]), *e[1:]) for e in attack["events"]], "tracks": tracks}


# ------------------------------------------------------------------------------------------------------------------- stavba
def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r9", flora=False)
    st.pieces = pieces = Pieces(st, place)
    st.sun_disc = Eclipse(st)
    # pod dlažbou: tmavý blok s jámou, na jejím dně rudě svítí Jádro
    x0, x1 = STRIP
    for size, at in (((x0 - 1.0, 13.0, 1.2), ((x0 + 1.0) / 2, -7.5)), ((20.0 - x1, 13.0, 1.2), ((x1 + 20.0) / 2, -7.5)),
                     ((x1 - x0, 7.0, 1.2), (10.5, HINGE - 3.5)), ((x1 - x0, 2.0, 1.2), (10.5, EDGE + 1.0))):
        st.box(size, (*at, -1.24), "plum")
    st.box((x1 - x0, EDGE - HINGE, 0.05), (10.5, (HINGE + EDGE) / 2, -1.24), "wine", lit=False)
    for n in range(34):                                             # za hradbou: tmavé pilíře Jádra, ať obzor není prázdný
        far, side = 26 + 70 * rand(n, 61), -1 if n % 2 else 1
        high = 0.13 * far * (0.5 + 0.9 * rand(n, 62)) + 1
        st.box((2 + 0.05 * far, 2 + 0.05 * far, high), (10.5 + side * far * (0.10 + 1.0 * rand(n, 63)), far, -1.0), "night", rot=40 * rand(n, 64))
    pieces.group("strip", [(c, r) for c in range(*STRIP) for r in range(3, 7)])
    pieces.slab("strip", x0, x1, HINGE, EDGE, THICK, edge=0.045)
    for k in range(x0 + 1, x1):                                    # spáry zvednuté dlažby rudě svítí
        pieces.attach("strip", st.box((0.035, EDGE - HINGE - 0.1, 0.012), (k, (HINGE + EDGE) / 2, 0.0), "red", lit=False))
    for k in range(int(HINGE) + 1, int(EDGE)):
        pieces.attach("strip", st.box((x1 - x0 - 0.1, 0.035, 0.012), (10.5, k, 0.0), "red", lit=False))
    pieces.attach("strip", st.model("rock", (8.5, -4.5, 0.0), 44, 0.77))
    st.model("rock", (12.5, -12.5, 0.0), 144, 0.77)
    for n, (c, r) in enumerate(FLYING):
        pieces.group(f"t{n}", [(c, r)])
        pieces.slab(f"t{n}", c, c + 1, -r - 1, -r, 0.16, edge=0.03)
    pieces.group("gate", [(c, r) for c in range(8, 13) for r in range(3)])
    pieces.group("wall_w", [(c, r) for c in range(4, 8) for r in range(3)])
    pieces.group("wall_e", [(c, r) for c in range(13, 17) for r in range(3)])
    for name, c, r in (("nw", 4, 5), ("ne", 16, 5), ("sw", 4, 11), ("se", 16, 11)):
        pieces.group(name, [(c, r)])
    pieces.group("flag_w", [(5, 4), (6, 4)])
    pieces.group("flag_e", [(15, 4), (16, 4)])

    st.fires = [vfx.Fire(st, V(item["at"]) + V((0, 0, -0.26)), 0.8, "torch", light=False, smoke=False, seed=i)
                for i, item in enumerate(place.lights) if item["color"][0] > 0.9]
    st.mist = vfx.GroundFog(st, (10.5, -8.0, 0.0), (24, 18, 1.0), 44, color=(0.34, 0.07, 0.10), density=0.26, size=0.5, wind=(-0.22, 0.05, 0.0), seed=4)
    st.sparks = vfx.Motes(st, (10.5, -8.0, 2.4), (20, 15, 5), 90, "dust", seed=8)
    st.dust = vfx.Dust(st, "dusk", ground=0.0, seed=3)

    # ---- učeň
    st.gateway = Gateway(st)
    st.hole_lamps = [st.lamp(HOLE + FACE * 3.2 + V((side * 3.4, 0, up)), "pink", 0.0, 0.6) for side, up in ((-1, -1.2), (1, 1.6))]
    st.hero = hero = Actor(st, "hero", seed=5).at(INSIDE, -90)
    hero.surface = "stone"
    arrive(hero)
    hero.do(KNOCK, "place", V((15.75, -12.0, 0)), 182)
    hero.do(KNOCK, "walk_to", V((14.5, -12.08, 0)), speed=0.95)
    hero.do(HIT + 0.15, "expression", eyes="open", brows=(0.5, -0.2))
    hero.do(AGAIN, "place", V((12.5, -11.8, 0)), -20)
    hero.do(AGAIN, "walk_to", V((13.25, -12.05, 0)), speed=1.1, then=14)
    hero.do(PUSH + 0.7, "expression", eyes="wide", brows=(0.8, -0.5), mouth="o")
    hero.do(PUSH + 0.8, "pose", lean=-5, blend=0.6)
    hero.do(PUSH + 1.9, "expression", eyes="wide", brows=(0.4, -0.35))
    hero.do(SKY, "place", V((11.2, -10.3, 0)), 98)
    hero.do(SKY, "pose", lean=-3, blend=0.05)
    hero.do(GRIP + 0.7, "pose", lean=-6, crouch=0.08, blend=0.4)
    hero.do(GRIP + 1.0, "walk_to", V((11.2, -10.6, 0)), speed=0.55, face="keep")
    hero.do(LEAP + 0.2, "pose", lean=-3, crouch=0.22, blend=0.3)
    hero.do(TOUCH + 0.04, "pose", lean=-10, crouch=0.32, shrug=0.7, blend=0.16)
    hero.do(TOUCH + 0.06, "walk_to", V((11.15, -11.35, 0)), speed=1.7, face="keep")
    hero.do(ROAR, "place", P, 95)
    hero.do(ROAR + 0.2, "pose", lean=-8, crouch=0.2, shrug=0.7, blend=0.4)
    hero.do(BRACE - 0.4, "expression", eyes="wide", brows=(0.5, -0.4), mouth="frown")
    hero.do(BRACE + 0.7, "pose", lean=3, crouch=0.12, blend=0.5)
    hero.do(BRACE + 1.25, "expression", eyes="open", brows=(-0.5, 0.7), mouth="frown")
    hero.do(BRACE + 1.4, "pose", lean=6, crouch=0.20, blend=0.9)                 # zapře se
    hero.do(STAFF + 3.2, "pose", lean=5, crouch=0.13, shove=(1.5, 0), blend=0.9)
    hero.do(DROP - 0.2, "pose", lean=7, crouch=0.24, blend=0.5)

    st.first, st.second = Pebble(st, 0.10, 3), Pebble(st, 0.10, 5)

    # ---- tvor
    st.beast = beast = Beast(st, "undefined_behavior", seed=22, surface="stone").at(SPOT, facing=-90)
    beast.acts, beast.sweep = {**beast.acts, "scream": SCREAM, "attack": pounce(beast.acts["attack"])}, beast.style["wing_sweep"]
    beast.eyelid = lambda i: st.lids(i)
    beast.do(VOICE - GASP - 0.1, "scream")
    beast.do(LAND + 0.04 - OFF * beast.tempo, "attack", P + V((0, 0, 1.0)))


def arrive(hero) -> None:
    """Učeň vyjde z portálu, rozhlédne se, dívá se na zatmění a pak jde dál k truhle."""
    hero.do(0, "place", INSIDE, -90)
    hero.do(OUT, "walk_to", [V((10.5, -3.4, 0)), V((10.35, -5.2, 0)), V((10.2, -6.9, 0))], speed=1.22)
    hero.do(GAZE, "turn_to", 64)
    hero.do(GAZE + 0.5, "pose", lean=-4, blend=0.7)
    hero.do(GAZE + 0.3, "expression", eyes="wide", brows=(0.5, -0.2))
    hero.do(LEAVE, "turn_to", -40)
    hero.do(LEAVE, "pose", lean=0, blend=0.6)
    hero.do(LEAVE + 0.2, "expression", eyes="open", brows=(0.1, 0.0))
    hero.do(DOUBT, "turn_to", 10)                                            # něco se pohnulo?
    hero.do(DOUBT + 0.1, "expression", eyes="open", brows=(0.8, 0.3))
    hero.do(GO, "walk_to", V((13.4, -8.6, 0)), speed=1.2)
    hero.do(KNOCK - 0.05, "pose", blend=0.04)
    hero.do(KNOCK - 0.05, "expression")


def rules(t: float) -> float:
    """Jak moc jsou pásy zatmění rozjeté."""
    if t < KNOCK:                                                 # cuknutí za učňovými zády
        return 0.22 * ramp(t, TWITCH, TWITCH + 0.07) * (1 - ramp(t, TWITCH + 0.16, TWITCH + 0.42))
    return spline(t, [(KNOCK, 0), (PUSH + 0.3, 0), (PUSH + 1.2, 0.05), (GRIP, 0.03), (TOUCH, 0.14), (VOICE - 0.2, 0.12), (VOICE + 0.8, 0.36),
                      (VOICE + 4.5, 0.26), (STAFF, 0.24), (DROP - 0.4, 0.26), (DROP, 0.0)])


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(1.0 if t >= DARK else 1 - ramp(t, 0.0, 0.9, "sine"))


def strip(t: float):
    """Pruh dlažby pod tvorem: za holí se líně naklání."""
    if not STAFF - 0.6 < t < DROP:
        return M.Identity(4)
    w = ramp(t, STAFF - 0.6, STAFF + 0.6)
    return M.Translation((0, 0, 0.35 * w)) @ turn((10.5, -5.0, 0), "Y", 7.5 * math.sin((t - STAFF) * 1.25) * w)


#: Jak nohy sahají přes okraj: (noha v rigu, úhel na kotouči, zpoždění po GRIP). Rig: 0–2 levé, 3–5 pravé, vždy odpředu.
GRABS = ((0, 200, 0.0), (3, -12, 0.75), (1, 165, 1.3), (5, 46, 1.75), (2, 130, 2.15), (4, 14, 2.5))
SWEEP = 0.7                              # jak dlouho noha sahá


def rim(angle: float, out: float = 1.0, front: float = 0.0):
    """Bod díry: úhel na kotouči, vzdálenost od středu v poloměrech, metry před rovinou."""
    a, frame = math.radians(angle), FACE.to_track_quat("Z", "Y")
    return HOLE + frame @ V((math.cos(a) * WIDE * out, math.sin(a) * WIDE * out, front))


def eyelid(t: float, i: int) -> float:
    """Oči v díře se rozsvěcejí jedno po druhém, pak společně mrknou."""
    start = EYES + (0.0 if i == 0 else 0.45 + 0.2 * ((i * 5) % 7))
    return ramp(t, start, start + 0.22, "out") * (1 - 0.94 * math.exp(-((t - EYES - 1.95) / 0.07) ** 2))


def body_at(t: float):
    """Kde je hruď tvora: uvnitř díry, na třikrát ven, přikrčení na okraji a let přes hradbu na SPOT."""
    if t >= LEAP:
        start, fly = body_at(LEAP - 1e-4), TOUCH - LEAP
        push = lambda s: s - 0.05 * (1 - math.exp(-s / 0.05))     # odraz není skok rychlosti z nuly
        w, g = push(min(t - LEAP, fly)) / push(fly), 14.0
        at = start.lerp(REST, w)
        at.z += 0.5 * g * fly * fly * w * (1 - w)
        return at
    front = key(t, [(HAUL, -1.6), (HAUL + 0.8, -0.95, "inout"), (HAUL + 1.1, -1.03), (HAUL + 1.85, 0.0, "inout"), (HAUL + 2.15, -0.08), (HAUL + 2.9, 0.95, "inout"),
                    (LEAP - 0.5, 0.95), (LEAP - 0.08, 0.30, "inout")])
    side = key(t, [(HAUL, 0.0), (HAUL + 0.8, 0.16, "inout"), (HAUL + 1.85, -0.16, "inout"), (HAUL + 2.9, 0.0, "inout")])
    up = key(t, [(HAUL, -0.55), (HAUL + 2.9, -0.25, "inout"), (LEAP - 0.08, -0.5, "inout")])
    frame = FACE.to_track_quat("Z", "Y")
    return HOLE + frame @ V((side, up, front))


def emerge(st, t: float) -> None:
    """Tvor leze z díry: tělo vede body_at, nohy se opírají o okraj a pásy kotouče pod nimi uhýbají. Po dopadu stojí u učně."""
    beast, disc = st.beast, st.sun_disc
    disc.kick = [0.0] * len(disc.SLIDE)
    at, u = body_at(t), beast.u
    beast.hole = t < LEAP + 0.6
    for k, angle, late in GRABS:
        leg, s = beast.legs[k], (t - GRIP - late) / SWEEP
        home = beast._home(leg, SPOT, math.radians(-90)) - V((0, 0, leg["ankle"]))
        out = (rim(angle) - HOLE).normalized()
        kick = 0.0
        if s > 1:                                                 # okraj pod nohou povolí a pás ujede ven
            tau, row = (s - 1) * SWEEP, math.sin(math.radians(angle))
            band = next(i for i, high in enumerate(disc.CUTS[1:]) if row < high)
            kick = math.copysign(0.09 + 0.04 * rand(k, 9), math.cos(math.radians(angle))) * (1 - math.exp(-7 * tau) * (math.cos(14 * tau) + 0.5 * math.sin(14 * tau)))
            disc.kick[band] += kick
        w = ease(clamp(s), "sine") ** 1.3
        a, b, c = rim(angle, 0.5, -0.5), rim(angle, 1.0, 0.9), rim(angle, 1.0, 0.0) + V((kick * WIDE, 0, 0))
        foot = a.lerp(b, w).lerp(b.lerp(c, w), w)
        normal = (FACE * 0.85 + out * 0.5).normalized()
        ahead = 0.0 if k in (2, 5) else 1 - ramp(t, LEAP, LEAP + 0.4)
        leg["pole"] = ahead if t < LEAP + 0.42 else "up"          # v díře se koleno láme dopředu z kotouče (zadní nohy nahoru), na zemi nahoru
        free = ease(clamp((t - LEAP - 0.09 - 0.012 * k) / 0.36), "inout")
        if free > 0:                                              # ve vzduchu jdou nohy s tělem a k zemi se natáhnou
            near = clamp((t - LEAP - 0.35) / (TOUCH - LEAP - 0.35))
            span, reach = 0.62 + 0.38 * near, -0.95 - 0.66 * near * near
            air = V((at.x + (home.x - REST.x) * span, at.y + (home.y - REST.y) * span, max(0.0, at.z + reach)))
            foot, normal = foot.lerp(air if t < TOUCH else home, free), normal.lerp(V((0, 0, 1)), free)
        beast.pin(k, foot, normal)
    shift = at - REST
    beast.set(shift_f=-shift.y / u, shift_l=shift.x / u, shift_u=shift.z / u,
              pitch=key(t, [(HAUL, 6), (HAUL + 0.8, 16), (HAUL + 1.1, 9), (HAUL + 1.85, 20), (HAUL + 2.9, 14), (LEAP - 0.08, 24), (LEAP + 0.2, -16, "out"),
                            (TOUCH - 0.25, -10), (TOUCH + 0.08, 13, "in"), (TOUCH + 0.6, 7)]),
              roll=key(t, [(HAUL, 0), (HAUL + 0.7, 9), (HAUL + 1.7, -9), (HAUL + 2.8, 0)]),
              crouch=key(t, [(TOUCH, 0), (TOUCH + 0.11, 1.15, "out"), (TOUCH + 0.8, 0.9)]),
              wing_fold=1 - ramp(t, LEAP - 0.35, LEAP + 0.1), wing=key(t, [(LEAP - 0.1, 0), (LEAP + 0.2, 30, "out"), (TOUCH, 22), (TOUCH + 0.25, -10, "out"), (TOUCH + 1, 0)]),
              buzz=ramp(t, LEAP, LEAP + 0.15) * (1 - ramp(t, TOUCH - 0.1, TOUCH)), calm=0.7 * (1 - ramp(t, HAUL + 1.5, LEAP)),
              jaw=key(t, [(HAUL + 2.0, 0), (HAUL + 2.9, 0.35), (LEAP, 0.1), (LEAP + 0.3, 0.8), (TOUCH + 0.05, 0.05, "in"), (TOUCH + 0.7, 0.3)]), glow=0.8)
    if once(st, "dopad tvora", t, TOUCH):
        beast._shakes.append((t, 2.4))
        for i in range(16):
            a = math.tau * (i + 0.5 * rand(i, 71)) / 16
            far = 1.2 + 1.1 * rand(i, 72)
            st.dust.burst((SPOT.x + far * math.cos(a), SPOT.y + far * math.sin(a), 0.05), 0.42, 0.9)


def act(st, t: float) -> None:
    hero, beast, pieces = st.hero, st.beast, st.pieces
    st.sun_disc.shift = rules(t)
    # --- kameny a dlažba
    first(st, t)
    second(st, t)
    pieces.matrix["strip"] = floor = strip(t)
    for n in range(len(FLYING)):
        pieces.matrix[f"t{n}"] = tile_matrix(n, t)
    away = ramp(t, STAFF - 0.2, STAFF + 1.4) if t < DROP else 0.0
    for k, (name, pivot, size, pace) in enumerate((
            ("gate", (10.5, -2.0, 0), 7, 0.9), ("wall_w", (6.0, -2.0, 0), -11, 0.7), ("wall_e", (15.0, -2.0, 0), 13, 0.8), ("nw", (4.5, -5.5, 0), 15, 1.0),
            ("ne", (16.5, -5.5, 0), -14, 1.15), ("sw", (4.5, -11.5, 0), 10, 0.9), ("se", (16.5, -11.5, 0), 12, 0.8), ("flag_w", (5.5, -4.5, 0), -21, 1.2),
            ("flag_e", (15.5, -4.5, 0), 22, 1.05))):
        swing = away * size * (0.72 + 0.28 * math.sin((t - STAFF) * pace + k))
        pieces.matrix[name] = turn(pivot, "Y", swing) if away else M.Identity(4)
    pieces.apply()

    # --- tvor: v díře, přes hradbu, na zemi
    hero.visible = t > OUT - 0.25                                # dokud portál není otevřený, za mříží nikdo není
    beast.visible = t >= SKY + 0.3
    for lamp in st.hole_lamps:                                    # tvora na černém kotouči vykreslí růžové světlo zepředu
        lamp.data.energy = (420 + 900 * (1 - ramp(t, HAUL + 0.4, HAUL + 1.6))) * ramp(t, GRIP - 0.3, GRIP + 0.2) * (1 - ramp(t, LEAP, TOUCH)) * (t < ROAR)
    st.sun_disc.hole = SKY <= t < ROAR
    st.lids = lambda i: eyelid(t, i)
    if SKY <= t < ROAR:
        emerge(st, t)
        beast.watch(hero.head_world() if t > HAUL else None)
    else:
        if once(st, "stoji", t, ROAR):
            for k in range(6):
                beast.pin(k)
                beast.legs[k]["pole"] = "up"
            beast.hole, st.sun_disc.kick = False, [0.0] * 5
            beast.place(SPOT, -90)
            for i in range(14):                                   # prach z dopadu ještě visí kolem něj
                a = math.tau * (i + 0.6 * rand(i, 73)) / 14
                st.dust.burst((SPOT.x + 1.9 * math.cos(a), SPOT.y + 1.7 * math.sin(a), 0.15), 0.42, 0.5)
        if t < VOICE:                                             # z podřepu do plné výšky
            tall = key(t, [(STAND, 0), (STAND + 1.3, 1.1, "inout"), (STAND + 1.8, 1.0)])
            beast.set(crouch=1.2 * (1 - tall) - 0.2 * tall * (1 - ramp(t, VOICE - 1.4, VOICE - 0.9)), pitch=11 * (1 - tall), head_pitch=12 * (1 - tall), wing=14 * math.sin(math.pi * clamp((t - STAND - 0.5) / 1.3)), jaw=0.2 * tall)
        beast.watch(None if VOICE - 0.6 < t < VOICE + 5.6 else hero.head_world() if t < VOICE else hero.chest_world())
    if t > BRACE + 0.5:
        low = key(t, [(BRACE + 0.5, 0), (STAFF, 0.35), (LAND - 0.8, 0.45), (LAND - 0.4, 0.0)])
        beast.set(crouch=low, jaw=0.18 + 0.18 * max(0.0, math.sin(t * 2.3)), head_roll=8 * math.sin(t * 0.9) * (t < DROP))
    spread = ramp(t, VOICE + 0.02, VOICE + 0.22, "out") * (1 - ramp(t, VOICE + 5.2, VOICE + 6.4, "sine"))
    beast.style["wing_sweep"] = beast.sweep - 38.0 * spread       # rozevřená křídla se vytočí dopředu, jinak je kryjí zvednuté nohy
    if once(st, "hlas", t, VOICE):
        st.emit("roar", actor=beast.tag, pos=beast.mouth(0))

    # --- učeň: kam se dívá a co dělají ruce
    if t < KNOCK:
        at_gate(st, t)
    elif t < HIT + 0.1:
        hero.watch(V((9.0, -11.5, 1.0)))
    elif t < PUSH - 0.8:
        hero.watch(st.first.at)
    elif t < EYES + 0.15:
        hero.watch(st.second.at)
    elif t < HAUL:
        hero.watch(HOLE)
    elif STAFF + 1.0 < t < STAFF + 3.0:                           # od hole ke sloupu a zpátky na tvora
        hero.watch(hero.staff_top() if t < STAFF + 1.9 else V((15.5, -5.0, 1.8)))
    elif t < DROP or t > LAND - 0.1:
        hero.watch(beast.head(0))
    else:
        hero.watch(st.second.at)
    aside = 1 - ramp(t, HALT, HALT + 0.6) + ramp(t, AGAIN - 0.1, AGAIN + 0.4) * (1 - ramp(t, PUSH, PUSH + 0.6))
    if aside > 0.01:                                              # při chůzi nese hůl dál od těla, ať mu nejde přes tvář
        hero.set(arm_a=(HOLD[0], HOLD[1], HOLD[2] + 14 * aside))
    push = ramp(t, PUSH - 0.75, PUSH + 0.05) * (1 - ramp(t, PUSH + 0.3, PUSH + 1.1))
    if push > 0.001:
        rest = hero.chest_world() + V((0.12, -0.22, -0.30))
        finger = V((14.12, -12.60, 0.80)) + V((-0.10, 0.03, 0.0)) * ramp(t, PUSH - 0.12, PUSH + 0.15)
        hero.set(reach_b=rest.lerp(finger, push), hand_b="open")
    cover = ramp(t, TOUCH - 0.12, TOUCH + 0.2, "sine") * (t < ROAR)
    if cover > 0.001:                                             # předloktí před obličej, proti prachu
        hero.set(reach_b=hero.chest_world().lerp(hero.head_world() + V((0.16, 0.30, 0.14)), cover), hand_b="open", head=10 * cover)
    grip = ramp(t, BRACE + 0.2, BRACE + 0.8)
    if grip > 0.01:
        hold = hero.hand_world("a")
        hero.set(arm_a=(6 + 46 * grip, 8 - 3 * grip, 5 - 8 * grip))      # póza paže, ne bod: hůl tak stojí svisle pod dlaní a na zemi
        hero.set(reach_b=hold + (hero.staff_top() - hold).normalized() * 0.17, hand_b="fist")


def at_gate(st, t: float) -> None:
    """Portál a pohled učně při příchodu; portál se při průchodu rozvlní."""
    hero, gate = st.hero, st.gateway
    gate.open = ramp(t, OUT - 1.3, OUT - 0.3, "sine") * (1 - ramp(t, SHUT, SHUT + 0.8, "sine"))
    gate.wave = math.exp(-((t - OUT - 0.8) / 0.45) ** 2)
    sky = hero.pos + 30 * SUNWARD
    if t < HALT - 0.4:
        hero.watch(None)
    elif t < GAZE:
        hero.watch(V((5.5, -10.0, 1.4)) if t < HALT + 0.35 else V((15.5, -10.0, 1.2)))
    elif t < LEAVE:
        hero.watch(sky)
    elif t < DOUBT:
        hero.watch(V((14.0, -10.5, 1.0)))
    elif t < GO:
        hero.watch(sky)
    else:
        hero.watch(V((15.5, -11.5, 0.8)))


def first(st, t: float) -> None:
    """První kamínek padá, jak má: dvakrát odskočí a leží."""
    r = 0.08
    home = V((14.42, -12.63, 0.74 + r))
    s = t - HIT
    if s < 0:
        st.first.put(home, (0.2, 0.1, 0.4))
        return
    spots = [(0.0, home), (0.10, home + V((-0.10, 0.12, 0.01))), (0.46, V((13.98, -12.20, r))), (0.72, V((13.72, -11.98, r))), (0.90, V((13.62, -11.88, r)))]
    at = spots[-1][1]
    for i, ((a, p), (b, q)) in enumerate(zip(spots, spots[1:])):
        if a <= s < b:
            w = (s - a) / (b - a)
            at = p.lerp(q, w)
            if i == 1:
                at.z = p.z + (q.z - p.z) * w * w
            else:
                at.z += 4 * (0.0, 0.0, 0.17, 0.05)[i] * w * (1 - w)
    roll = min(s, 0.95)
    st.first.put(at, (0.2 - 7.0 * roll, 0.1 - 5.0 * roll, 0.4))
    for i in (2, 3):
        if once(st, f"tuk{i}", s, spots[i][0]):
            st.dust.puff(spots[i][1] - V((0, 0, r)), 0.35)


def second(st, t: float) -> None:
    """Druhý kamínek: spadne do půlky, zastaví se, začne stoupat k zatmění a visí až do konce filmu; dopadne až v LAND."""
    r = 0.08
    home = V((14.08, -12.62, 0.72 + r))
    s = t - PUSH
    if s < 0:
        st.second.put(home, (0.1, 0.0, 1.0))
        return
    if t < DROP:
        x = spline(t, [(PUSH, home.x), (PUSH + 0.2, 13.90), (PUSH + 0.6, 13.80), (PUSH + 1.5, 13.80), (SKY, 13.70)])
        y = key(t, [(PUSH + 1.5, -12.62), (SKY, -12.40, "sine")])
        z = key(t, [(PUSH, home.z), (PUSH + 0.18, home.z + 0.01, "linear"), (PUSH + 0.42, 0.52, "in"), (PUSH + 0.62, 0.44, "out"), (PUSH + 1.35, 0.46),
                    (SKY + 0.4, 2.1, "sine")])
        if SKY <= t < ROAR:                                       # za učněm stoupá proti kotouči, dopad ho srazí níž
            w = ramp(t, SKY - 1.0, EYES + 0.5, "sine")
            x, y = 11.17 + 0.6 * ramp(t, EYES, GRIP + 0.8, "sine"), -9.6 + 0.6 * w
            z = 1.5 + 1.0 * w - 1.0 * ramp(t, TOUCH, TOUCH + 0.5, "out")
        elif ROAR <= t < BRACE:                                   # při řevu visí stranou, ať nekryje tvora
            x, y, z = 8.5, -10.6, 1.2
        elif t >= BRACE:                                          # pak se vznáší učni u ramene, ne u objektivu
            x, y, z = 11.45, -12.75, 1.32
        a = min(s, 0.5) * 6 + 0.55 * max(0.0, s - 0.5)
        st.second.put((x, y, z + 0.03 * math.sin(t * 1.3) * ramp(t, PUSH + 0.5, PUSH + 1.2)), (0.1 - a, 0.6 * a, 1.0 + 0.4 * a))
        return
    x, y, top = 12.1, -10.75, 0.62
    fall, after = clamp((t - LAND + 0.30) / 0.30), t - LAND
    z = top + 0.02 * math.sin(t * 2) * (1 - fall) + (r - top) * fall * fall
    if after > 0:
        z = r + 0.07 * max(0.0, math.sin(math.pi * clamp(after / 0.2)))
    st.second.put((x, y, z), (0.4 * t, 0.3 * t - 2 * fall, 0.2 * t))
    if once(st, "dopad", t, LAND):
        st.dust.puff((x, y, 0.02), 0.6)


# ------------------------------------------------------------------------------------------------------------------- světlo
WHITE = (1.0, 0.93, 0.90)
#: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha, mlha, zatmění (výška, poloměr), světla postav (klíč, obrys, výplň)
CORE = dict(sun=(90, 27, WHITE, 1.35, 0.72), shade=(0.17, 0.075, 0.105), rim=(215, 20, (1.0, 0.35, 0.30), 0.30),
            sky=((0.150, 0.016, 0.030), (0.055, 0.008, 0.022), (0.012, 0.004, 0.012)), fog=(0.62, 9.0, 46.0, (0.095, 0.014, 0.026)),
            disc=(20.0, 12.0), figure=(1.0, 1.5, 1.0))
LOOK = {
    GATE: {**CORE, "sun": (322, 36, WHITE, 1.2, 0.72), "rim": (80, 24, (1.0, 0.62, 0.62), 0.55), "disc": (19.0, 7.0), "way": 64, "figure": (1.2, 1.7, 1.1)},
    KNOCK: {**CORE, "figure": (1.3, 1.4, 1.2)},
    AGAIN: {**CORE, "sun": (62, 32, WHITE, 1.35, 0.72), "figure": (1.3, 1.3, 1.2)},
    SKY: {**CORE, "figure": (1.4, 1.9, 1.3)},
    ROAR: {**CORE, "disc": (25.0, 14.0), "way": 101, "figure": (1.5, 2.0, 1.3)},
    BRACE: {**CORE, "figure": (1.3, 1.4, 1.2)},
    STAFF: {**CORE, "disc": (22.0, 11.0), "figure": (1.0, 1.7, 1.0)},
    DROP: {**CORE, "disc": (19.0, 11.0), "figure": (1.0, 1.6, 1.0)},
}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    look = LOOK[shot_of(t)]
    near = sorted(st.place.lights, key=lambda item: (V(item["at"]) - st.place.player).length)
    for i, (lamp, item) in enumerate(zip(st.place.lamps, near)):
        flicker = 1.0 + (0.10 * noise(t * 5, 40 + i) if item["color"][0] > 0.9 else 0.0)
        lamp.data.energy = 0.6 * 55.0 * item["energy"] * item["range"] / 4.0 * flicker
    if getattr(st, "lit", None) == shot_of(t):
        return
    st.lit = shot_of(t)
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    height, st.sun_disc.radius = look["disc"]
    st.sun_disc.way = direction(look.get("way", 90), height)
    st.contrast(0.004, 0.86)
    st.painted_clouds(0.5)


# ------------------------------------------------------------------------------------------------------------------- kamera
def shoot(st, t: float) -> None:
    hero, beast = st.hero, st.beast
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    st.focus(None)
    if shot == GATE:
        at = V(spline(t, [(0.0, (12.4, -13.3, 3.0)), (2.4, (11.9, -10.9, 1.35)), (4.4, (11.3, -9.6, 0.92)), (HALT, (11.0, -10.3, 0.72)), (KNOCK, (10.9, -10.4, 0.66))]))
        turned = math.radians(spline(t, [(0.0, 84), (2.4, 86), (4.4, 87), (HALT, 84), (GO, 82), (KNOCK, 76)]))
        st.camera(at + breath * 0.012, at + V((math.cos(turned), math.sin(turned), spline(t, [(0.0, 0.13), (4.4, 0.148), (HALT, 0.152), (KNOCK, 0.15)]))), 80)
    elif shot == KNOCK:
        w = ease((t - KNOCK) / (AGAIN - KNOCK), "sine")
        at = V((11.9, -9.7, 0.50)).lerp(V((11.8, -9.75, 0.45)), w)
        st.camera(at + breath * 0.008, V((14.0, -12.3, 0.74)).lerp(V((13.95, -12.1, 0.68)), w), 60 + 2 * w)
        st.focus((st.first.at - at).length, 2.6)
    elif shot == AGAIN:
        w = ease((t - AGAIN) / (SKY - AGAIN), "sine")
        at = V((15.75, -11.45, 0.66)).lerp(V((15.6, -11.35, 0.80)), w)
        look = V((13.45, -12.3, key(t, [(PUSH + 1.35, 0.86), (SKY + 0.2, 1.35, "sine")])))
        st.camera(at + breath * 0.012, look, 66 - 2 * w)
        st.focus((st.second.at - at).length, 2.8)
    elif shot == SKY:                                             # z místa: horizont vodorovně, díra i místo dopadu v jednom obraze
        w = ease((t - SKY) / (LEAP - SKY), "sine")
        shake = beast.jolt(0.035)
        at = EYE + V((0.0, 0.35 * w, 0.0)) + breath * 0.012 + shake
        wide = ramp(t, LEAP - 0.35, LEAP + 0.65, "sine")                     # s odrazem se obraz otevře, ať je vidět i dopad
        down = ramp(t, LEAP + 0.4, TOUCH + 0.25, "sine")                      # a teprve s pádem se skloní, hlava tvora zůstane v obraze
        st.camera(at, at + V((0.085 - 0.045 * wide, 1.0, 0.365 - 0.20 * down)), 66 - 5 * w + 23 * wide)
    elif shot == ROAR:
        w = ease((t - ROAR) / (BRACE - ROAR), "sine")
        a = math.radians(-60 - 19 * w)
        far = 7.7 - 0.7 * ramp(t, STAND, VOICE + 4)
        at = SPOT + V((math.cos(a) * far, math.sin(a) * far, 0.42))
        shake = beast.jolt(0.03)
        st.camera(at + breath * 0.02 + shake, SPOT + V((0, 0, 2.25)) + shake, 78)
    elif shot == BRACE:
        w = ease((t - BRACE) / (STAFF - BRACE), "sine")
        at = V((12.4, -9.8, 0.52)).lerp(V((12.1, -10.1, 0.58)), w)
        st.camera(at + breath * 0.015, V((10.75, -12.5, 1.04)), 54)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == STAFF:
        w = ease((t - STAFF) / (DROP - STAFF), "sine")
        at = V((9.05, -13.75, 1.05)).lerp(V((9.2, -13.8, 1.08)), w)
        st.camera(at + breath * 0.008, at + V((0.27, 1.0, 0.10)), 82, roll=2.0)      # hůl je svislá i v obraze, perspektiva by ji naklonila
    else:
        w = ease((t - DROP) / (LAND - DROP), "sine")
        at = V((11.6, -12.85, 0.24)).lerp(V((11.55, -12.72, 0.22)), w)
        st.camera(at + breath * 0.006, at + V((-0.12, 1.0, 0.175)), 74)
        st.focus(key(t, [(LAND + 0.02, (st.second.at - at).length), (LAND + 0.14, 5.2)]), 2.8)

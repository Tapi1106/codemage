"""Živel Led – vize na louce u řeky v prologu (Location "prologue"). Chladné ráno, nízké slunce, kamera se drží při zemi.

Učeň sám na louce dýchne do studeného vzduchu, poklekne a položí dlaň do trávy. Od dlaně se rozběhne jinovatka, zamrzne řeka
a ze země vyrostou hranaté krystaly; nakonec se za ním otevře ledová koruna. Pointa je v posledním záběru: list, který padá
nad jeho dlaň, v mrazu zpomalí. Proto titulek „Led zpomalí cíl.“ Ostatní živly mají víry a výboje, led jen rovné hrany.

   0,0–4,4   RÁNO: kamera pluje nízko nad loukou k učni zepředu zprava (hůl má v levé ruce na odvrácené straně). Zavřené oči,
             z úst jde pára, otevře oči, zvedne pravou dlaň před hruď a dívá se do ní. Na konci záběru začne klekat.
   4,4–7,2   DLAŇ V TRÁVĚ: polocelek nízko od země zepředu zprava, tvář i ruka v obraze. Doklekne, dlaň dosedne do trávy (TOUCH)
             a stébla kolem prstů zbělají; kamera pomalu najíždí k ruce.
   7,2–11,0  JINOVATKA: u dlaně těsně nad zemí, pak za bílou hranou podél řeky; voda pod ní po krách zamrzá až k mostu. Učeň zůstane za kamerou.
  11,0–13,4  KRYSTALY: jízda při zemi mezi dvěma řadami krystalů, které jeden po druhém vyrážejí z trávy; učeň v dálce za nimi vstává.
  13,4–17,2  KORUNA: podhled zblízka zepředu, proti slunci. Učeň zvedne ruku a za ním se od krajů ke středu otevře vějíř obřích
             krystalů; kamera couvá a zvedá pohled, hrany rostou nad rám.
  17,2–21,6  LIST: klid, sníh. Ruka už klesá do klidu před střihem; dlaň drží stranou od tváře. List padá, nad dlaní se obalí ledem
             a skoro se zastaví. Úsměv, bílá.

Jinovatka je ve stínování světa: st.toon dostane před světlem uzly, které podle vzdálenosti od dlaně (frost_radius) přebarví zem,
trávu i stromy do hranatých bílých políček. Jehličky, kry a krystaly jsou geometrie, která roste, když k ní hrana dojde.
Brázda krystalů končí 2,4 m před učněm, aby v koruně nestála kameře v cestě. Částice se přidávají přes st.count (120 sn./s).
"""
import math

import bpy
import numpy as np

from film import fx, kit, vfx
from film.puppet import Actor
from film.timeline import clamp, key, noise, path, ramp, rand
from film.world import Location

V = kit.Vector
TAU = math.tau

META = {
    "id": "element_ice", "duration": 21.6, "order": 502,
    "title": {"cs": "Led", "en": "Ice"},
    "trigger": "element:ice",
    "locations": ["prologue"],
    "captions": [(18.0, 21.1, "Led zpomalí cíl.", "Ice slows the target.")],
    "sound": {"music": {"file": "mountains.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.4}},
}
END = META["duration"]

#: Začátky záběrů.
DAWN, PALM, RUN, SPIKES, CROWN, LEAF = 0.0, 4.4, 7.2, 11.0, 13.4, 17.2
TOUCH = 5.7                           # dlaň dosedne do trávy
FACE = 205.0                          # učeň kouzlí k mostu
SPOT = V((19.0, -12.6, 0.0))
BURST = 14.3                          # první krystal koruny


def way(azimuth: float, height: float = 0.0) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


HAND = SPOT + way(FACE) * 0.50 + way(FACE - 90) * 0.24         # kam dlaň dosedne
PALM_UP = SPOT + way(FACE) * 0.26 + way(FACE - 90) * 0.42 + V((0, 0, 1.00))     # kde ji drží pod listem: vedle tváře, ne před ní
CHEST = SPOT + way(FACE) * 0.36 + way(FACE - 90) * 0.24 + V((0, 0, 0.80))       # dlaň před hrudí (pod bradou), do které se ráno dívá


def front(t: float) -> float:
    """Jak daleko od dlaně už jinovatka doběhla (m)."""
    return key(t, [(TOUCH, 0.0), (6.4, 0.42, "out"), (RUN, 0.95, "sine"), (8.0, 2.4, "in"), (10.4, 8.0, "linear"), (SPIKES, 10.0, "linear"),
                   (CROWN, 17.0, "linear"), (LEAF, 70.0, "in")])


# ---- jinovatka ve stínování ---------------------------------------------------------------------------

class Frost:
    """Vloží do st.toon jinovatku: hranatá políčka zbělají, když k nim od dlaně dojde hrana. Platí pro zem, trávu i stromy."""

    CELL = 0.11

    def __init__(self, st) -> None:
        mat = st.toon
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        source = next(n for n in nodes if n.type == "ATTRIBUTE" and n.attribute_name == "Color").outputs["Color"]
        goals = [link.to_socket for link in source.links]

        def number(op, a, b=0.0, limit=False):
            node = nodes.new("ShaderNodeMath")
            node.operation, node.use_clamp = op, limit
            for i, x in enumerate((a, b)):
                if isinstance(x, (int, float)):
                    node.inputs[i].default_value = x
                else:
                    links.new(x, node.inputs[i])
            return node.outputs[0]

        def mixed(w, a, b):
            node = nodes.new("ShaderNodeMix")
            node.data_type, node.clamp_result = "RGBA", False
            links.new(w, node.inputs["Factor"])
            for name, x in (("A", a), ("B", b)):
                if isinstance(x, tuple):
                    node.inputs[name].default_value = (*x[:3], 1.0)
                else:
                    links.new(x, node.inputs[name])
            return node.outputs["Result"]

        def vector(op, a, b=None):
            node = nodes.new("ShaderNodeVectorMath")
            node.operation = op
            links.new(a, node.inputs[0])
            if b is not None:
                node.inputs[1].default_value = b
            return node.outputs["Value" if op == "LENGTH" else "Vector"]

        geo = nodes.new("ShaderNodeNewGeometry")
        snap = vector("SNAP", geo.outputs["Position"], (self.CELL,) * 3)
        cell = nodes.new("ShaderNodeTexWhiteNoise")
        cell.noise_dimensions = "3D"
        links.new(snap, cell.inputs["Vector"])
        tongue = nodes.new("ShaderNodeTexNoise")                   # hrana běží v jazycích, ne v kruhu
        tongue.inputs["Scale"].default_value, tongue.inputs["Detail"].default_value = 1.1, 1.0
        links.new(snap, tongue.inputs["Vector"])
        # do korun stromů leze pomaleji než po zemi
        far = vector("LENGTH", vector("MULTIPLY", vector("SUBTRACT", snap, tuple(HAND)), (1.0, 1.0, 0.7)))
        self.radius = nodes.new("ShaderNodeValue")
        self.radius.name = "frost_radius"
        reach = self.radius.outputs[0]
        rough = number("MINIMUM", number("MULTIPLY", reach, 0.5), 1.0)       # u dlaně jemná hrana, venku metrové jazyky
        shift = number("ADD", number("MULTIPLY", number("SUBTRACT", tongue.outputs["Fac"], 0.5), 3.4),
                       number("MULTIPLY", number("SUBTRACT", cell.outputs["Value"], 0.5), 0.55))
        depth = number("SUBTRACT", reach, number("ADD", far, number("MULTIPLY", shift, rough)))
        inside = number("DIVIDE", depth, 0.30, limit=True)
        split = nodes.new("ShaderNodeSeparateXYZ")
        links.new(geo.outputs["Normal"], split.inputs[0])
        up = number("ADD", number("MULTIPLY", split.outputs["Z"], 0.30), 0.62, limit=True)        # shora je namrzlá víc
        spots = number("ADD", number("MULTIPLY", cell.outputs["Value"], 0.26), 0.74)
        amount = number("MULTIPLY", inside, number("MULTIPLY", up, spots))
        body = mixed(amount, source, mixed(cell.outputs["Value"], (0.50, 0.68, 0.86), (0.86, 0.93, 1.0)))
        edge = number("SUBTRACT", 1.0, number("ABSOLUTE", number("DIVIDE", number("SUBTRACT", depth, 0.10), 0.16)), limit=True)
        alive = number("GREATER_THAN", reach, 0.02)
        final = mixed(number("MULTIPLY", number("MULTIPLY", edge, alive), 0.85), body, (0.80, 1.25, 1.55))       # hrana svítí
        for goal in goals:
            links.new(final, goal)


# ---- led z geometrie ----------------------------------------------------------------------------------

def ice_material(name: str = "FilmIce", glow: float = 0.30):
    """Led: herní světlo z vrcholových barev a k tomu trocha vlastního jasu, aby krystal i proti slunci svítil zevnitř."""
    mat = kit._new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    color = nodes.new("ShaderNodeAttribute")
    color.attribute_name = "Color"
    lit = kit._lit(mat, color.outputs["Color"])
    rim = nodes.new("ShaderNodeLayerWeight")
    rim.inputs["Blend"].default_value = 0.35
    k = nodes.new("ShaderNodeMath")
    k.operation, k.inputs[1].default_value, k.inputs[2].default_value = "MULTIPLY_ADD", 0.35, glow
    links.new(rim.outputs["Facing"], k.inputs[0])
    own, _ = kit._vec(nodes, links, "SCALE", color.outputs["Color"], scale=k.outputs[0])
    kit._finish(mat, kit._vec(nodes, links, "ADD", lit, own)[0])
    return mat


DEEP = np.array((0.05, 0.24, 0.55), np.float32)
PALE = np.array((0.62, 0.88, 1.0), np.float32)


def crystal_mesh(name: str, radius: float, height: float, seed: int, sides: int = 6):
    """Hranatý krystal: nepravidelný hranol se seříznutou špičkou mimo osu; dole sytě modrý, nahoře skoro bílý, fasety se střídají."""
    def r(k):
        return rand(seed * 31 + k, 5)
    turn = r(0) * TAU
    ring = [(math.cos(turn + k / sides * TAU) * (0.86 + 0.28 * r(k + 1)), math.sin(turn + k / sides * TAU) * (0.86 + 0.28 * r(k + 9)))
            for k in range(sides)]
    verts = [(x * radius * 0.80, y * radius * 0.80, 0.0) for x, y in ring]
    verts += [(x * radius, y * radius, height * (0.62 + 0.16 * r(k + 30))) for k, (x, y) in enumerate(ring)]
    verts += [(0.35 * (r(20) - 0.5) * radius, 0.35 * (r(21) - 0.5) * radius, height)]
    faces = [(k, (k + 1) % sides, sides + (k + 1) % sides, sides + k) for k in range(sides)]
    faces += [(sides + k, sides + (k + 1) % sides, 2 * sides) for k in range(sides)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for poly in mesh.polygons:
        k = poly.index
        shade = (1.12, 0.72, 0.95, 0.60, 1.02, 0.80)[k % 6] * (1.0 if k < sides else 1.22)
        for loop in poly.loop_indices:
            w = (mesh.vertices[mesh.loops[loop].vertex_index].co.z / height) ** 1.1
            layer.data[loop].color = (*((DEEP * (1 - w) + PALE * w) * shade), 1.0)
    return mesh


class Crystals:
    """Velké krystaly: každý vyrazí ze země s malým překmitem v čase born a už stojí."""

    def __init__(self, st) -> None:
        self.items = []
        self.mat = ice_material()
        self.done = set()
        st.tickers.append(self)
        self.stars = fx.Soft(st, 260, "star", "add", size=[(0, 0.2), (0.3, 1.0), (1, 0.3)], alpha=[(0, 0), (0.2, 1.5), (1, 0)],
                             colors=["white", "ice", "cyan"], drag=1.6, gravity=-0.25, spin=60, seed=5, name="ice_stars")
        self.mist = fx.Soft(st, 160, "puff", "lit", size=[(0, 0.4), (0.4, 1.0), (1, 1.5)], alpha=[(0, 0), (0.12, 0.55), (0.5, 0.35), (1, 0)],
                            colors=["white", "ice", "mist"], drag=2.6, gravity=-0.2, spin=14, ground=0.0, seed=6, name="ice_mist")

    def grow(self, st, at, height: float, radius: float, born: float, lean: float = 0.0, toward: float = 0.0, rise: float = 0.30) -> None:
        n = len(self.items)
        obj = st.add("krystal", crystal_mesh(f"krystal{n}", radius, height, n), self.mat)
        tilt = kit.Matrix.Rotation(math.radians(lean), 4, way(toward + 90))
        self.items.append((obj, V(at), tilt, height, radius, born, rise))

    def cluster(self, st, at, height: float, radius: float, born: float, lean: float, toward: float, rise: float = 0.30, sides: int = 4) -> None:
        """Hlavní krystal a kolem paty pár menších, které se rozklánějí do stran."""
        self.grow(st, at, height, radius, born, lean, toward, rise)
        n = len(self.items)
        for k in range(sides):
            a = toward + (k + 0.5) / sides * 360 + 40 * (rand(n + k, 61) - 0.5)
            small = height * (0.24 + 0.26 * rand(n + k, 62))
            self.grow(st, V(at) + way(a) * radius * 1.15, small, radius * (0.36 + 0.22 * rand(n + k, 63)), born + 0.10 + 0.05 * k,
                      24 + 16 * rand(n + k, 64), a, 0.2)

    def tick(self, st) -> None:
        t = st.time
        for k, (obj, at, tilt, height, radius, born, rise) in enumerate(self.items):
            x = (t - born) / rise
            obj.hide_render = x <= 0
            if x <= 0:
                continue
            up = 1 - (1 - min(x, 1.0)) ** 3 + 0.05 * math.sin(clamp(x - 0.7, 0, 1.6) / 1.6 * math.pi)
            wide = 0.55 + 0.45 * min(1.0, up)
            obj.matrix_world = kit.Matrix.Translation(at + V((0, 0, -0.06))) @ tilt @ kit.Matrix.Diagonal((wide, wide, max(up, 0.01), 1.0))
            if k in self.done:
                continue
            self.done.add(k)
            if height > 0.5:
                top = at + tilt.to_3x3() @ V((0, 0, height * 0.8))
                self.stars.emit(3 + int(height * 2), tuple(top), speed=0.7, size=0.05 + 0.02 * height, life=1.3, jitter=0.12 * height)
                self.mist.emit(2 + int(height), (at.x, at.y, 0.12), velocity=(0, 0, 0.25), speed=0.5 + 0.2 * height, size=0.12 + 0.06 * height,
                               life=1.5, jitter=radius)


class Needles:
    """Jehličky jinovatky v trávě: stovky jehlánků v jedné síti, každý vyroste, když k němu dojde bílá hrana."""

    def __init__(self, st, spots, sizes, seed: int = 0) -> None:
        n = len(spots)
        rng = np.random.default_rng(seed)
        a, lean = rng.uniform(0, TAU, n), rng.uniform(0.1, 0.55, n)
        self.base, self.size = np.array(spots, np.float32), np.array(sizes, np.float32)
        away = np.linalg.norm(self.base[:, :2] - np.array(tuple(HAND.xy), np.float32), axis=1)
        self.far = away + rng.uniform(0.15, 0.7, n) * np.clip(away, 0.2, 1.0)
        tip = np.stack([np.cos(a) * lean, np.sin(a) * lean, np.ones(n)], axis=1)
        corners = [np.stack([np.cos(a + k * TAU / 4), np.sin(a + k * TAU / 4), np.zeros(n)], axis=1) * 0.17 for k in range(4)]
        self.shape = np.stack([*corners, tip], axis=1).astype(np.float32)                    # n × 5 × 3
        mesh = bpy.data.meshes.new("jehlicky")
        mesh.from_pydata([(0, 0, 0)] * (n * 5), [], [(i * 5 + k, i * 5 + (k + 1) % 4, i * 5 + 4) for i in range(n) for k in range(4)])
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        tones = np.array([(0.80, 0.93, 1.0, 1), (0.42, 0.66, 0.90, 1), (0.95, 0.98, 1.0, 1), (0.55, 0.78, 0.97, 1)], np.float32)
        layer.data.foreach_set("color", np.repeat(np.tile(tones, (n, 1)), 3, axis=0).ravel())
        self.mesh, self.grown = mesh, -1.0
        self.obj = st.add("jehlicky", mesh, ice_material("FilmIceSmall", 0.2), shadow=False)
        st.tickers.append(self)

    def tick(self, st) -> None:
        reach = front(st.time)
        self.obj.hide_render = reach <= 0
        if reach == self.grown:
            return
        self.grown = reach
        x = np.clip((reach - self.far) / 0.45, 0.0, 1.0)
        up = (1 - (1 - x) ** 3) * self.size
        self.mesh.vertices.foreach_set("co", (self.base[:, None, :] + self.shape * up[:, None, None]).ravel())
        self.mesh.update()


class Floes:
    """Řeka zamrzá po krách: nepravidelné desky těsně nad hladinou, každá se od středu rozroste, když k ní dojde mráz."""

    STEP = 0.52

    def __init__(self, st, cells) -> None:
        def corner(i, j):                                     # sousední kry sdílejí rohy, zamrzlá řeka nemá díry
            return ((i + 0.62 * (rand(i * 97 + j, 71) - 0.5)) * self.STEP, (j + 0.62 * (rand(i * 97 + j, 72) - 0.5)) * self.STEP)
        points, colors = [], []
        for i, j, z in cells:
            points.append([(*corner(i + a, j + b), z) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
            w = rand(i * 13 + j * 7, 73)
            colors.append((0.42 + 0.42 * w, 0.66 + 0.26 * w, 0.86 + 0.12 * w, 1.0))
        n = len(points)
        self.points = np.array(points, np.float32)
        self.mid = self.points.mean(axis=1)
        self.far = np.linalg.norm(self.mid[:, :2] - np.array(tuple(HAND.xy), np.float32), axis=1) + np.array([0.9 * rand(k, 74) for k in range(n)])
        mesh = bpy.data.meshes.new("kry")
        mesh.from_pydata([(0, 0, 0)] * (n * 4), [], [tuple(range(k * 4, k * 4 + 4)) for k in range(n)])
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        layer.data.foreach_set("color", np.repeat(np.array(colors, np.float32), 4, axis=0).ravel())
        self.mesh = mesh
        self.obj = st.add("kry", mesh, ice_material("FilmIceFloe", 0.12), shadow=False)
        st.tickers.append(self)

    def tick(self, st) -> None:
        x = np.clip((front(st.time) - self.far) / 0.8, 0.0, 1.0)
        size = (1 - (1 - x) ** 2) * 0.985
        self.obj.hide_render = not bool((x > 0).any())
        self.mesh.vertices.foreach_set("co", (self.mid[:, None, :] + (self.points - self.mid[:, None, :]) * size[:, None, None]).ravel())
        self.mesh.update()


class DriftingLeaf:
    """Poslední list: padá normálně, nad dlaní se obalí jinovatkou a skoro se zastaví."""

    def __init__(self, st, palm) -> None:
        self.palm = V(palm)
        half = [(0.0, -0.50, 0.0), (0.17, -0.34, 0.03), (0.30, -0.10, 0.07), (0.26, 0.14, 0.08), (0.13, 0.36, 0.05), (0.0, 0.56, 0.07)]
        verts, faces, tones = [], [], []
        for side in (1, -1):
            for i in range(len(half) - 1):
                (x0, y0, z0), (x1, y1, z1) = half[i], half[i + 1]
                faces.append(tuple(range(len(verts), len(verts) + 4)))
                verts += [(0, y0, z0 * 0.2), (0, y1, z1 * 0.2), (x1 * side, y1, z1), (x0 * side, y0, z0)]
                tones += [kit.col("amber" if (i + (side > 0)) % 2 else "gold")] * 4
        mesh = bpy.data.meshes.new("list")
        mesh.from_pydata([V(v) * 0.21 for v in verts], [], faces)
        self.layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.tones, self.mesh = np.array(tones, np.float32), mesh
        self.obj = st.add("list", mesh, ice_material("FilmLeaf", 0.18))
        self.at = V(palm)
        st.tickers.append(self)

    def tick(self, st) -> None:
        t = st.time
        self.obj.hide_render = t < LEAF
        if t < LEAF:
            return
        up = key(t, [(LEAF, 1.15), (18.35, 0.42, "linear"), (19.0, 0.265, "out"), (END, 0.20, "linear")])
        slow = ramp(t, 18.2, 19.0)
        after = max(0.0, t - 18.3)                            # i kolébání listu zpomalí: jeho vlastní čas skoro stojí
        clock = min(t, 18.3) - LEAF + 0.75 * (1 - math.exp(-after / 0.75)) + 0.06 * after
        sway = math.sin(clock * 4.6)
        self.at = self.palm + V((0.10 * sway * (1 - 0.6 * slow), 0.07 * math.cos(clock * 3.1) * (1 - 0.7 * slow), up))
        m = kit.Matrix
        turn = m.Rotation(clock * 2.6, 4, "Z") @ m.Rotation(0.75 * sway + 0.3, 4, "Y") @ m.Rotation(0.35 * math.cos(clock * 3.1), 4, "X")
        self.obj.matrix_world = m.Translation(self.at) @ turn
        cold = np.array((0.40, 0.70, 1.0, 1.0), np.float32)
        self.layer.data.foreach_set("color", (self.tones * (1 - 0.66 * slow) + cold * 0.66 * slow).ravel())
        self.mesh.update()


# ---- stavba -------------------------------------------------------------------------------------------

def plant(st) -> None:
    """Les za hranou mapy a hory v dálce z herních modelů; louka, řeka a stavby zůstávají, jak jsou."""
    n = 0
    for gap, step, size in ((1.6, 2.4, 1.0), (4.6, 2.8, 1.35), (8.6, 3.3, 1.7), (13.0, 3.8, 1.9)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        w, h = x1 - x0, y1 - y0
        for k in range(int(2 * (w + h) / step)):
            n += 1
            d = (k + 0.7 * rand(n, 3)) * step
            if d < w:
                x, y = x0 + d, y1
            elif d < w + h:
                x, y = x1, y1 - (d - w)
            elif d < 2 * w + h:
                x, y = x1 - (d - w - h), y0
            else:
                x, y = x0, y0 + (d - 2 * w - h)
            if abs(y + 15.5) < 1.6:                           # tudy teče řeka
                continue
            kind = "tree" if rand(n, 8) < 0.22 else "conifer"
            st.model(f"{kind}_{n % 3}", (x + 1.4 * (rand(n, 4) - 0.5), y + 1.4 * (rand(n, 5) - 0.5), 0.0), 360 * rand(n, 6),
                     size * (0.85 + 0.35 * rand(n, 7)))
    for k, (name, far, size) in enumerate((("far_mountain_0", 165, 1.2), ("far_hills_0", 115, 1.2), ("far_mountain_1", 170, 1.3),
                                           ("far_hills_1", 120, 1.2), ("far_mountain_2", 165, 1.2), ("far_hills_0", 115, 1.2),
                                           ("far_mountain_0", 175, 1.2), ("far_hills_1", 120, 1.2))):
        st.model(name, V((13.0, -10.5, -1.0)) + way(k * 45 + 20) * far, k * 45 + 110, size)


def freeze(st) -> None:
    """Kry na řece, jehličky v trávě a krystaly. Výšku země a vodu měří paprskem dřív, než přibude les."""
    graph = bpy.context.evaluated_depsgraph_get()

    def floor(x, y):
        return vfx.ground_ray(st, x, y, 0.0, graph)

    s, cells = Floes.STEP, []
    for i in range(int(-6 / s), int(34 / s)):
        for j in range(int(-18 / s), int(-13 / s)):
            z, wet = floor((i + 0.5) * s, (j + 0.5) * s)
            if wet:
                cells.append((i, j, z + 0.025))
    if cells:
        st.floes = Floes(st, cells)

    # jehličky: hustě u dlaně a podél dráhy kamery, jinde řídce
    rng = np.random.default_rng(12)
    spots, sizes = [], []
    route = [(HAND.x, HAND.y), (17.4, -13.8), (15.6, -14.3), (14.0, -14.2)]
    while len(spots) < 2600:
        n = len(spots)
        if n < 500:
            a, r = rng.uniform(0, TAU), 0.10 + 1.7 * rng.random() ** 0.7
            x, y, size = HAND.x + math.cos(a) * r, HAND.y + math.sin(a) * r, rng.uniform(0.03, 0.09)
        elif n < 1900:
            k, w = rng.integers(0, 3), rng.random()
            x = route[k][0] * (1 - w) + route[k + 1][0] * w + rng.normal() * 0.9
            y = route[k][1] * (1 - w) + route[k + 1][1] * w + rng.normal() * 0.8
            size = rng.uniform(0.05, 0.17)
        else:
            x, y, size = rng.uniform(12.0, 24.0), rng.uniform(-15.0, -10.2), rng.uniform(0.05, 0.16)
        if (V((x, y)) - SPOT.xy).length < 0.42:               # nerostou skrz učně
            continue
        z, wet = floor(x, y)
        if not wet:
            spots.append((x, y, z - 0.01))
            sizes.append(size)
    st.needles = Needles(st, spots, sizes, 3)

    st.ice = ice = Crystals(st)
    # brázda před učněm: dvě řady, mezi kterými projíždí kamera; končí 2,4 m před učněm, kde pak stojí kamera koruny
    for k in range(13):
        w = k / 12
        for side in (1, -1):
            r = rand(k * 2 + (side > 0), 81)
            at = V((13.0 + 3.6 * w, -13.0 + side * (0.62 + 0.28 * r) + 0.4 * w, 0))
            if not floor(at.x, at.y)[1]:
                ice.cluster(st, at, 0.55 + 0.75 * r, 0.10 + 0.05 * r, 11.1 + 1.3 * w + 0.12 * (side > 0) + 0.06 * r, 10 + 14 * r, 90 * side, 0.22, 3)
    # koruna: vějíř za učněm, od krajů ke středu, prostřední nejvyšší a poslední
    for ring, (radius, tall, count, late) in enumerate(((2.15, 2.3, 8, 0.0), (3.1, 4.6, 7, 0.18))):
        for k in range(count):
            u = (k / (count - 1)) * 2 - 1                     # -1 … 1 napříč vějířem
            a = FACE + 180 + u * (84 if ring == 0 else 66)
            mid = 1 - abs(u)
            ice.cluster(st, SPOT + way(a) * radius, tall * (0.52 + 0.48 * mid ** 0.8), 0.17 + 0.09 * ring + 0.08 * mid,
                        BURST + late + 0.95 * mid, 20 - 5 * ring + 8 * abs(u), a, 0.34, 3)
    ice.cluster(st, SPOT + way(FACE + 180) * 3.7, 6.4, 0.46, BURST + 1.45, 5, FACE + 180, 0.42, 5)


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    bpy.context.view_layer.update()
    freeze(st)
    Frost(st)
    st.frost = st.toon.node_tree.nodes["frost_radius"].outputs[0]
    plant(st)

    # --- vzduch
    place.sway(0.35, SPOT, 22.0)
    st.haze = vfx.GroundFog(st, (17.0, -14.0, 0.0), (30, 22, 0.9), 46, color=(0.74, 0.82, 0.92), density=0.22, size=0.6, wind=(-0.12, 0.04, 0.0), seed=4)
    st.snow = vfx.Snow(st, None, (16, 16, 7), 1500, 0.017, 0.55, (0.10, -0.05, 0.0), (0.8, 2.6), 3)
    st.breath = fx.Soft(st, 90, "puff", "lit", size=[(0, 0.35), (0.4, 1.0), (1, 1.6)], alpha=[(0, 0), (0.12, 0.55), (0.5, 0.3), (1, 0)],
                        colors=["white", "white", "ice"], drag=1.8, buoyancy=0.10, turbulence=0.15, spin=12, seed=8, name="breath")
    st.glint = fx.Soft(st, 200, "star", "add", size=[(0, 0.2), (0.3, 1.0), (1, 0.3)], alpha=[(0, 0), (0.25, 1.3), (1, 0)], colors=["white", "ice", "cyan"],
                       gravity=0.0, spin=50, seed=9, name="glint")
    st.chill = st.lamp(HAND + V((0, 0, 0.25)), "ice", 0.0, radius=0.15)
    st.leaf = DriftingLeaf(st, PALM_UP)

    # --- učeň
    st.hero = hero = Actor(st, "hero", seed=5).at(SPOT, FACE)
    hero.do(0.0, "expression", eyes="closed", brows=(0.2, -0.2))
    hero.do(0.0, "pose", nod=-0.15, lean=-2, blend=0.01)
    hero.do(2.3, "expression", eyes="open", brows=(0.4, 0.0))
    hero.do(2.2, "pose", nod=0.0, lean=3, length=2.0, blend=0.5)
    hero.do(PALM - 0.5, "kneel", length=1.2)                   # klek začne ještě v celku, střih jde s pohybem
    hero.do(PALM - 0.5, "expression", eyes="open", brows=(-0.3, 0.5))
    hero.do(PALM + 0.1, "pose", lean=17, blend=0.9, length=6.4)
    hero.do(TOUCH + 0.5, "expression", eyes="wide", brows=(0.6, -0.2), mouth="smile")
    hero.do(SPIKES + 0.2, "stand", length=1.3)
    hero.do(SPIKES + 0.2, "expression", eyes="open", brows=(-0.4, 0.7), mouth="neutral")
    hero.do(CROWN + 0.15, "pose", crouch=0.22, lean=9, shrug=0.4, blend=0.35, length=1.0)
    hero.do(BURST - 0.1, "pose", lean=-6, nod=0.25, blend=0.35, length=2.7)
    hero.do(BURST + 0.1, "expression", eyes="wide", brows=(0.8, -0.1), mouth="grin")
    hero.do(LEAF, "expression", eyes="open", brows=(0.4, 0.0), mouth="neutral")
    hero.do(18.7, "expression", eyes="wide", brows=(0.8, -0.2), mouth="smile")
    hero.do(20.1, "expression", eyes="happy", brows=(0.6, 0.0), mouth="smile")


# ---- děj ----------------------------------------------------------------------------------------------

def frame(st: kit.Stage, t: float) -> None:
    st.frost.default_value = front(t)
    act(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(max(1 - ramp(t, 0.0, 0.8, "sine"), ramp(t, END - 0.5, END - 0.04, "in")), "white")


def act(st, t: float) -> None:
    hero = st.hero
    # --- pohled
    if t < 2.3:
        hero.watch(None)
    elif t < PALM - 0.4:
        hero.watch(CHEST)
    elif t < 6.7:
        hero.watch(HAND)
    elif t < SPIKES + 0.8:
        hero.watch(HAND + way(FACE) * 3)
    elif t < BURST:
        hero.watch(SPOT + way(FACE - 10) * 5 + V((0, 0, 0.8)))
    elif t < LEAF - 0.4:
        hero.watch(SPOT + way(FACE - 12) * 4 + V((0, 0, 3.2)))
    elif t < LEAF + 0.3:
        hero.watch(PALM_UP + V((0, 0, 1.0)))                   # pohled už hledá místo, kam list dopadne
    else:
        hero.watch(st.leaf.at)
    # --- ruce
    if 2.2 < t < SPIKES + 0.35:
        rise = ramp(t, 2.2, 3.1, "sine")                      # dlaň se zvedne před hruď
        down = ramp(t, PALM - 0.7, TOUCH, "sine")             # a dřív, než začne klek, klesá do trávy (nikdy před tváří)
        goal = CHEST + V((0, 0, -0.5 * (1 - rise)))
        hero.set(reach_b=goal.lerp(HAND + V((0, 0, 0.03)), down), wrist_b=(0, 55 * (1 - down)), hand_b="open")
    elif CROWN + 0.2 < t < LEAF + 0.4:
        up = key(t, [(CROWN + 0.2, 0.55), (BURST - 0.25, 0.45), (BURST + 0.55, 1.72, "back"), (LEAF - 0.8, 1.66), (LEAF + 0.3, 0.95, "sine")])
        out = key(t, [(CROWN + 0.2, 0.25), (BURST + 0.55, 0.52), (LEAF - 0.8, 0.52), (LEAF + 0.3, 0.50)])
        fwd = key(t, [(LEAF - 0.8, 0.30), (LEAF + 0.3, 0.26)])
        hero.set(reach_b=SPOT + way(FACE) * fwd + way(FACE - 90) * out + V((0, 0, up)), wrist_b=(0, 70 * ramp(t, LEAF - 0.6, LEAF + 0.2)),
                 hand_b="open")
    elif t >= LEAF + 0.4:
        hero.set(reach_b=PALM_UP, wrist_b=(0, 70), hand_b="open")
    # --- dech: dva výdechy ráno
    for start in (0.7, 2.75):
        if start <= t < start + 0.42:
            ahead = way(hero.yaw)
            st.breath.emit(st.count(48), tuple(hero.head_world() + ahead * 0.30 + V((0, 0, -0.10))), velocity=tuple(ahead * 0.55 + V((0, 0, 0.05))),
                           speed=0.08, size=0.05, life=1.3, jitter=0.02)
    # --- jiskření na bílé hraně
    if TOUCH < t < SPIKES:
        for k in range(st.count(48)):
            n = int(t * 48) - k
            at = HAND + way(FACE + 100 * (rand(n, 91) - 0.5)) * front(t) * (0.9 + 0.2 * rand(n, 92))
            st.glint.emit(1, (at.x, at.y, 0.12), speed=0.1, size=0.035 + 0.05 * ramp(t, RUN, RUN + 0.5), life=0.7, jitter=0.05)
    if 18.25 < t < 19.1:
        st.glint.emit(st.count(36), tuple(st.leaf.at), speed=0.25, size=0.03, life=0.6, jitter=0.06)
    st.chill.data.energy = 9 * key(t, [(TOUCH - 0.1, 0), (TOUCH + 0.25, 1, "out"), (RUN, 0.5), (RUN + 0.8, 0)])
    st.snow.strength = 0.0 if t < CROWN else 0.45 * ramp(t, CROWN + 1.8, LEAF + 0.8)


#: Světlo záběru jako u vlka: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění.
MORNING = dict(sun=(-22, 13, (1.0, 0.84, 0.66), 1.5, 0.92), shade=(0.16, 0.23, 0.38), rim=(150, 25, "ice", 0.4),
               sky=((0.86, 0.70, 0.58), (0.44, 0.60, 0.76), (0.13, 0.30, 0.56)), fog=(0.62, 9.0, 80.0, (0.60, 0.68, 0.76)),
               grade=(0.97, 1.0, 1.04), figure=(1.2, 1.0, 1.2))
AGAINST = dict(sun=(32, 15, (1.0, 0.86, 0.70), 1.55, 0.95), shade=(0.17, 0.25, 0.42), rim=(28, 20, "cream", 0.55),
               sky=((0.92, 0.74, 0.60), (0.42, 0.60, 0.78), (0.10, 0.27, 0.55)), fog=(0.62, 9.0, 80.0, (0.62, 0.70, 0.78)),
               grade=(0.95, 1.0, 1.05), figure=(1.5, 1.6, 1.5))
LOOK = {DAWN: MORNING, PALM: AGAINST, RUN: MORNING, SPIKES: AGAINST, CROWN: AGAINST, LEAF: AGAINST}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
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
    st.contrast(0.008, 0.90)
    st.painted_clouds(0.55)
    sky = st.scene.world.node_tree.nodes                      # záře nízkého slunce na obloze
    for i, x in enumerate(way(azimuth, height)):
        sky["sun_way"].inputs[i].default_value = x
    sky["sun_glow"].outputs[0].default_value = (1.0, 0.80, 0.55, 1.0)
    sky["glow_power"].outputs[0].default_value = 0.55


def shoot(st, t: float) -> None:
    hero = st.hero
    drift = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6)) * 0.012
    shot = shot_of(t)
    st.focus(None)
    if shot == DAWN:
        # nízko nad loukou zepředu zprava: hůl v levé ruce zůstává na odvrácené straně, tvář je proti kameře
        w = ramp(t, 0.0, PALM + 0.4, "sine")
        at = SPOT + way(FACE - 40 + 8 * w) * (6.4 - 2.2 * w) + V((0, 0, 0.55 + 0.25 * w))
        st.camera(at + drift, SPOT + V((0, 0, 1.28 - 0.10 * w)), 50 - 6 * w)
        st.focus((SPOT + V((0, 0, 1.2)) - at).length, 2.8)
    elif shot == PALM:
        # polocelek nízko od země z pravého boku, tvář i dlaň v obraze; pomalý nájezd k ruce
        w = ramp(t, PALM, RUN + 0.3, "sine")
        at = HAND + way(FACE - 78 + 8 * w) * (3.4 - 0.5 * w) + V((0, 0, 0.50 - 0.06 * w))
        st.camera(at + drift, HAND + way(FACE + 180) * 0.30 + V((0, 0, 0.66 - 0.16 * w)), 60 - 4 * w)
        st.focus((HAND + V((0, 0, 0.3)) - at).length, 3.0)
    elif shot == RUN:
        # u dlaně těsně nad zemí (ruka na pravém okraji), pak za bílou hranou podél řeky k mostu
        at = V(path(t, [(RUN - 0.2, (18.9, -14.1, 0.45)), (RUN + 0.5, (18.75, -14.15, 0.42)), (8.6, (17.4, -14.2, 0.36)), (9.8, (15.9, -14.15, 0.36)), (SPIKES + 0.2, (14.9, -13.9, 0.62))]))
        look = V(path(t, [(RUN - 0.2, (17.9, -13.1, 0.05)), (RUN + 0.5, (17.6, -13.25, 0.05)), (8.6, (14.6, -14.6, 0.10)), (9.8, (12.6, -15.3, 0.45)),
                          (SPIKES + 0.2, (11.4, -16.4, 0.95))]))
        st.camera(at + drift, look, 62, 2.0 * math.sin((t - RUN) * 0.8))
    elif shot == SPIKES:
        w = ramp(t, SPIKES - 0.3, CROWN + 0.4, "sine")
        at = V((12.5, -13.1, 0.30)).lerp(V((14.6, -12.8, 0.36)), w)
        st.camera(at + drift, V((18.8, -12.75, 0.72 + 0.22 * w)), 62)
    elif shot == CROWN:
        # zblízka zepředu, podhled proti slunci: učeň od pasu nahoru dole, koruna roste nad něj; kamera couvá a zvedá pohled
        w = ramp(t, CROWN - 0.3, LEAF + 0.5, "sine")
        rise = ramp(t, BURST - 0.1, BURST + 1.7, "sine")
        at = SPOT + way(FACE + 18 - 10 * w) * (2.5 + 0.7 * rise) + V((0, 0, 0.60 - 0.25 * rise))
        st.camera(at + drift, SPOT + way(FACE + 180) * (0.2 + 0.4 * rise) + V((0, 0, 1.10 + 0.95 * rise)), 54 + 10 * rise)
    else:
        # zepředu mírně zprava: dlaň s listem je stranou od tváře, hůl vzadu vlevo
        w = ramp(t, LEAF, END + 0.5, "sine")
        at = SPOT + way(FACE - 18 + 8 * w) * (2.45 - 0.30 * w) + V((0, 0, 0.80))
        st.camera(at + drift, SPOT + way(FACE - 70) * 0.24 + V((0, 0, 1.16)), 46)
        st.focus((hero.head_world() - at).length, 2.6)

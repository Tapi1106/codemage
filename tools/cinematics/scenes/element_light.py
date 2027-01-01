"""Vize při odemčení živlu Světlo – louka u Oltáře Sebe v prologu. Šero před svítáním, které kouzlo promění ve východ slunce.

Světlo ve hře při zásahu vrací trochu zdraví, proto se tu nerodí jako výbuch, ale jako malá kapka, která uzdraví povadlý
květ. Od květu se zlatá vlna rozběhne loukou, kudy projde, tam vykvetou květy ze světla, a na konci kraje vytáhne slunce.
Kamera během filmu pořád stoupá: od trávy ke květu, od květu k obzoru a s učněm nad celý kraj. Žádná bílá, žádné záblesky.

   0,0–4,6   ŠERO: nízko nad trávou za učněm, kamera se pomalu sune vpravo a výš. Došel na louku, zastaví se a klekne
             k povadlému květu u nohou (květ je vidět vpravo od něj). Hvězdy, na východě jen pruh světla.
   4,6–8,8   DLAŇ: polodetail ze tří čtvrtin zprava ve výšce očí klečícího, pomalý nájezd. Zavře oči a v dlani nad květem
             se mu zrodí kapka světla; rozsvítí mu tvář, otevře oči.
   8,8–12,2  KVĚT: od východu nízko přes květ, učňova tvář za ním. Kapka dopadne, stonek se narovná a květ se otevře;
             učeň žasne, vstává a kamera stoupá s ním, zlatá vlna proběhne pod kamerou a za učněm rozkvétá louka.
  12,2–18,2  VÝCHOD: zpoza učně, kamera couvá a stoupá nad louku, učeň zůstává dole v obraze. Zvedá hůl a s ní za lesem
             vychází velké slunce, paprsky se rozvírají, vlna doběhne k obzoru. Když je slunce venku, hůl pomalu skloní.
  18,2–22,0  RÁNO: ze tří čtvrtin zepředu ve zlatém slunci, zdravý květ vpravo dole. Podívá se na květ, pak k slunci,
             usměje se; kamera se zvolna přibližuje a stoupá. Titulek.

Finální filmy běží na 120 sn./s: částice přes st.count(), nic „každý snímek".
"""
import math

import bpy
import numpy as np

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location
from scenes._krajina import _corner_colors, _mesh
from scenes._logo import Clouds, _boxes

V = kit.Vector

META = {
    "id": "element_light", "duration": 22.0, "order": 507,
    "title": {"cs": "Světlo", "en": "Light"},
    "trigger": "element:light",
    "locations": ["prologue"],
    "captions": [(18.3, 22.0, "Světlo tě při zásahu trochu vyléčí.", "A hit with Light restores some health.")],
    "sound": {"music": {"file": "forest.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.4}},
}

#: Začátky záběrů.
GLOOM, PALM, FLOWER, SUNRISE, MORNING = 0.0, 4.6, 8.8, 12.2, 18.2
BORN = 6.1                             # v dlani se rozsvítí kapka
DROP = 9.3                             # kapka se pustí dlaně
TOUCH = 9.75                           # dopadne na květ
WAVE = 10.5                            # od květu se rozběhne vlna
AZ = 14.0                              # východ: kam se učeň dívá a kde vyjde slunce
SPOT = V((18.0, -12.2, 0.0))           # kde učeň stojí a klečí
BLOOM = V((18.78, -12.25, 0.0))        # povadlý květ


def direction(azimuth: float, height: float = 0.0) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


def shine_material(name: str, additive: bool = False):
    """Svítí barvou z vrcholů a mlha na něj nesahá (slunce a jeho paprsky daleko za krajinou). Alfa = síla sčítaného světla."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
    tint.attribute_name = "Color"
    links.new(tint.outputs["Color"], shine.inputs["Color"])
    if not additive:
        links.new(shine.outputs[0], out.inputs["Surface"])
        return mat
    clear, both = nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeAddShader")
    links.new(tint.outputs["Alpha"], shine.inputs["Strength"])
    links.new(clear.outputs[0], both.inputs[0])
    links.new(shine.outputs[0], both.inputs[1])
    links.new(both.outputs[0], out.inputs["Surface"])
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    return mat


class Sun:
    """Velké hranaté slunce daleko za lesem (jede s kamerou) a vějíř rovných paprsků, které se kolem něj pomalu rozvírají."""

    FAR = 430.0
    RAYS = 18

    def __init__(self, st) -> None:
        self.height, self.radius, self.open, self.warm = -20.0, 8.0, 0.0, 0.0
        verts, faces, colors = [], [], []
        for r, n, tone, z in ((1.0, 20, (0.98, 0.42, 0.10), 0.0), (0.90, 20, (1.0, 0.56, 0.16), 0.002), (0.72, 16, (1.0, 0.68, 0.27), 0.004)):
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts += [(r * math.cos(k * math.tau / n), r * math.sin(k * math.tau / n), z) for k in range(n)]
            colors += [(*tone, 1.0)] * n
        mesh = bpy.data.meshes.new("slunce")
        mesh.from_pydata(verts, [], faces)
        _corner_colors(mesh, np.array(colors, np.float32))
        self.disc = st.add("slunce", mesh, shine_material("FilmSun"), shadow=False)
        rays = _mesh("paprsky", np.zeros((self.RAYS * 4, 3), np.float32), np.arange(self.RAYS * 4).reshape(-1, 4))
        _corner_colors(rays, np.zeros((self.RAYS * 4, 4), np.float32))
        self.rays = st.add("paprsky", rays, shine_material("FilmSunRays", True), shadow=False)
        st.tickers.append(self)

    def tick(self, st) -> None:
        up = self.height > -self.radius - 6
        self.disc.hide_render, self.rays.hide_render = not up, self.open <= 0.01
        way = direction(AZ, self.height)
        size = self.FAR * math.tan(math.radians(self.radius))
        face = (-way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        eye = st.cam.matrix_world.translation
        self.disc.matrix_world = kit.Matrix.Translation(eye + way * self.FAR) @ face @ kit.Matrix.Scale(size, 4)
        self.rays.matrix_world = kit.Matrix.Translation(eye + way * (self.FAR + 4)) @ face @ kit.Matrix.Scale(size, 4)
        if self.rays.hide_render:
            return
        n, t = self.RAYS, st.time
        k = np.arange(n)
        own = np.array([rand(i, 5) for i in range(n)], np.float32)
        angle = (k + 0.35 * (own - 0.5)) * math.tau / n + t * 0.035
        grown = np.clip(self.open * 1.7 - 0.7 * np.array([rand(i, 9) for i in range(n)]), 0, 1)
        grown = grown * grown * (3 - 2 * grown)
        half = (0.055 + 0.05 * own) * (0.4 + 0.6 * grown)
        reach = 1.2 + (4.0 + 3.0 * own) * grown
        points = np.zeros((n, 4, 3), np.float32)
        for j, (r, side) in enumerate(((1.0, -0.5), (reach, -1), (reach, 1), (1.0, 0.5))):
            points[:, j, 0], points[:, j, 1] = np.cos(angle + side * half) * r, np.sin(angle + side * half) * r
        color = np.zeros((n, 4, 4), np.float32)
        color[..., :3] = (1.0, 0.60, 0.22)
        color[:, 0, 3] = color[:, 3, 3] = 0.30 * grown * (0.8 + 0.2 * np.sin(t * 0.8 + own * 9))
        self.rays.data.vertices.foreach_set("co", points.ravel())
        self.rays.data.color_attributes["Color"].data.foreach_set("color", color.ravel())
        self.rays.data.update()


class Wilted:
    """Povadlý květ z kvádrů: life 0 = visí hlavou k zemi, šedý a zavřený, 1 = stojí rovně, zlatý a otevřený."""

    JOINTS, LINK = 6, 0.10

    def __init__(self, st, at, yaw: float) -> None:
        self.at, self.yaw, self.life, self.glow = V(at), math.radians(yaw), 0.0, 0.0
        self.parts = {}
        kinds = [(f"stonek{i}", (0.046, 0.046, self.LINK * 1.12), (0, 0, self.LINK / 2)) for i in range(self.JOINTS)]
        kinds += [("list0", (0.22, 0.085, 0.02), (0.115, 0, 0)), ("list1", (0.18, 0.07, 0.02), (0.095, 0, 0)), ("stred", (0.14, 0.14, 0.09), (0, 0, 0.04))]
        kinds += [(f"platek{i}", (0.19, 0.13, 0.03), (0.13, 0, 0)) for i in range(6)]
        for name, size, middle in kinds:
            verts, faces = _boxes(np.array([middle], np.float32), np.array([size], np.float32))
            mesh = _mesh(name, verts, faces)
            _corner_colors(mesh, np.ones((24, 4), np.float32))
            self.parts[name] = st.add(name, mesh, st.toon)
        self.head = self.at.copy()
        st.tickers.append(self)

    def _put(self, name: str, matrix, dead, live) -> None:
        obj, w = self.parts[name], clamp(self.life)
        obj.matrix_world = matrix
        tone = np.array(kit.mix(dead, live, w), np.float32)
        tone[:3] *= 1 + self.glow
        obj.data.color_attributes["Color"].data.foreach_set("color", np.tile(tone, 24))
        obj.data.update()

    def tick(self, st) -> None:
        m, r, w = kit.Matrix, math.radians, self.life
        sway = 2.2 * noise(st.time * 0.9, 21) + 1.2 * noise(st.time * 2.1, 22)
        joint = m.Translation(self.at) @ m.Rotation(self.yaw, 4, "Z") @ m.Rotation(r(8 * (1 - w)), 4, "Y")
        bend = 27 * (1 - w) + 1.5 * w
        for i in range(self.JOINTS):
            self._put(f"stonek{i}", joint, "bark", "leaf")
            if i in (1, 2):
                leaf = joint @ m.Rotation(r(200 * i), 4, "Z") @ m.Rotation(r(55 * (1 - w) - 32 * w), 4, "Y")
                self._put(f"list{i - 1}", leaf, "umber", "lime")
            joint = joint @ m.Translation((0, 0, self.LINK)) @ m.Rotation(r(bend * (0.6 + 0.16 * i) + sway * 0.4), 4, "Y")
        self._put("stred", joint, "umber", "amber")
        self.head = (joint @ m.Translation((0, 0, 0.065))).translation
        for i in range(6):
            fold = 76 * (1 - w) - 14 * w + 6 * math.sin(i * 2.4)
            petal = joint @ m.Rotation(i * math.tau / 6, 4, "Z") @ m.Translation((0.04, 0, 0.045)) @ m.Rotation(r(-fold), 4, "Y")
            self._put(f"platek{i}", petal, "clay", "yellow" if i % 2 else "gold")


class Blooms:
    """Květy ze světla: kudy projde vlna, tam vyrostou. Kreslí je jedna síť kvádrů (stonek, střed, čtyři plátky)."""

    PETALS = ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))

    def __init__(self, st, spots) -> None:
        self.spots = np.array([tuple(s) for s in spots], np.float32)
        n = len(self.spots)
        self.far = np.linalg.norm(self.spots[:, :2] - np.array((BLOOM.x, BLOOM.y)), axis=1)
        self.big = np.array([0.8 + 0.7 * rand(i, 3) for i in range(n)], np.float32)
        self.tall = np.array([0.13 + 0.14 * rand(i, 4) for i in range(n)], np.float32)
        tones = [[kit.col(c)[:3] for c in pair] for pair in (("cream", "gold"), ("yellow", "amber"), ("peach", "yellow"))]
        colors = np.ones((n, 6, 4), np.float32)
        for i in range(n):
            petal, core = tones[int(rand(i, 6) * 3) % 3]
            colors[i, 0, :3], colors[i, 1, :3] = kit.col("leaf")[:3], core
            colors[i, 2:, :3] = petal
        self.colors = colors
        verts, faces = _boxes(*self._shape(np.zeros(n, np.float32), 0.0))
        self.mesh = _mesh("kvety", verts, faces)
        _corner_colors(self.mesh, np.repeat(colors.reshape(-1, 4), 24, axis=0))
        self.obj = st.add("kvety", self.mesh, st.toon, shadow=False)
        self.front = 0.0
        st.tickers.append(self)

    def _shape(self, grown, t: float):
        n = len(self.spots)
        points, sizes = np.zeros((n, 6, 3), np.float32), np.zeros((n, 6, 3), np.float32)
        s, h = grown * self.big, self.tall * grown * self.big
        lean = 0.02 * np.sin(t * 1.6 + self.spots[:, 0] * 1.3 + self.spots[:, 1])
        points[:, 0] = self.spots + np.stack([lean * 0.5, lean * 0, h / 2], axis=1)
        sizes[:, 0] = np.stack([0.018 * s, 0.018 * s, h], axis=1)
        for j, (x, y, _) in enumerate(self.PETALS):
            points[:, 1 + j] = self.spots + np.stack([lean + x * 0.043 * s, y * 0.043 * s, h + (0.012 if j == 0 else 0.0) * s], axis=1)
            sizes[:, 1 + j] = np.array((0.046, 0.046, 0.046) if j == 0 else (0.05, 0.05, 0.022), np.float32) * s[:, None]
        return points.reshape(-1, 3), sizes.reshape(-1, 3)

    def tick(self, st) -> None:
        x = np.clip((self.front - self.far) / 1.5, 0, 1)
        self.obj.hide_render = not bool((x > 0).any())
        if self.obj.hide_render:
            return
        grown = np.where(x > 0, 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2, 0).astype(np.float32)      # maličko přeroste a usadí se
        verts, _ = _boxes(*self._shape(np.clip(grown, 0, None), st.time))
        self.mesh.vertices.foreach_set("co", verts.ravel())
        self.mesh.update()


def meadow_spots(place) -> list:
    """Místa pro květy: jen tráva z mapy, ne cesta, voda, dlažba ani těsně u učně."""
    rows = (kit.GAME / "data" / "maps" / "prologue.txt").read_text(encoding="utf-8").splitlines()
    out = []
    for i in range(900):
        x, y = 13.0 + 12.3 * rand(i, 41), -19.0 + 16.5 * rand(i, 42)
        if rows[int(-y)][int(x)] not in ".,":
            continue
        at = V((x, y, 0.0))
        if (at - SPOT).length < 0.62 or (at - BLOOM).length < 0.3 or rand(i, 43) > 1.15 - (at - BLOOM).length / 13:
            continue
        out.append(at)
    return out


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    for name, azimuth, far, size in (("far_hills_0", 2, 120, 1.2), ("far_hills_1", 52, 130, 1.5), ("far_mountain_0", 96, 165, 1.3), ("far_hills_0", 140, 125, 1.4),
                                     ("far_mountain_1", 180, 170, 1.2), ("far_hills_1", 232, 130, 1.5), ("far_hills_0", 285, 120, 1.4), ("far_hills_1", 330, 125, 1.4)):
        st.model(name, V((13, -10, -1.0)) + direction(azimuth) * far, azimuth + 90, size)
    plant(st)
    place.flora.sway(0.7, SPOT, 40.0)
    st.grass = nature.GrassWind(st, place.grass, strength=0.7) if place.grass is not None else None
    st.water = nature.alive(st, place, "dusk", center=SPOT, clouds=False, grass=False, leaves=False, birds=False, motes=False, lamps=False)
    st.lamp_base = [lamp.data.energy for lamp in place.lamps]

    st.sunball = Sun(st)
    st.stars = kit._Stars(st, count=260)
    # mraky blíž než konec mlhy, jinak z nich zbude jen její šedá
    st.clouds = Clouds(st, [(60, 38, 19, 16), (75, 5, 25, 20), (62, -24, 17, 14), (93, 25, 32, 19), (38, 58, 27, 15), (87, -43, 29, 21)], drift=(0.0, 0.4), seed=3)
    st.flower = Wilted(st, BLOOM, AZ - 60)
    st.blooms = Blooms(st, meadow_spots(place))
    st.seed_glow = fx.Glow(st, BLOOM, "amber", 0.2, 0.0)
    st.seed_core = fx.Glow(st, BLOOM, "cream", 0.06, 0.0)
    st.seed_lamp = st.lamp(BLOOM, "amber", 0.0, radius=0.12)
    st.gem_glow = fx.Glow(st, BLOOM, "amber", 0.3, 0.0)
    st.gem_lamp = st.lamp(BLOOM, "amber", 0.0, radius=0.3)
    st.ring = fx.Trails(st, 260, "add", near=0.6, name="vlna")
    st.motes = fx.Soft(st, 700, "glow", "add", size=[(0, 0.3), (0.3, 1.0), (1, 0.5)], alpha=[(0, 0), (0.2, 1), (0.7, 0.8), (1, 0)],
                       colors=["yellow", "amber", "gold"], turbulence=0.5, drag=0.6, buoyancy=0.25, near=1.0, seed=4, name="jiskry")

    st.hero = hero = Actor(st, "hero", seed=11).at(SPOT - direction(AZ + 8) * 2.1, AZ + 8)
    hero.do(0, "walk_to", SPOT, speed=0.85, then=AZ)
    hero.do(3.3, "kneel")
    hero.do(3.2, "pose", nod=-0.3, blend=0.5)
    hero.do(PALM, "pose", lean=6, blend=0.3)
    hero.do(PALM + 0.35, "expression", eyes="closed", brows=(0.2, -0.3), mouth="neutral")
    hero.do(BORN + 0.55, "expression", eyes="wide", brows=(0.8, -0.4), mouth="o")
    hero.do(BORN + 1.5, "expression", eyes="open", brows=(0.5, -0.3), mouth="smile")
    hero.do(TOUCH + 0.45, "expression", eyes="wide", brows=(0.9, -0.1), mouth="o")
    hero.do(TOUCH + 1.4, "expression", eyes="happy", brows=(0.6, 0.0), mouth="smile")
    hero.do(WAVE + 0.2, "stand")
    hero.do(SUNRISE, "expression", eyes="wide", brows=(0.8, -0.2), mouth="smile")
    hero.do(MORNING, "expression", eyes="open", brows=(0.5, -0.2), mouth="smile")
    hero.do(MORNING + 1.7, "expression", eyes="happy", brows=(0.6, 0), mouth="smile")


def plant(st) -> None:
    """Les za okrajem mapy (hra ho kreslí dávkou, ve vývozu chybí): tytéž herní stromy v několika řadách."""
    n = 0
    for gap, step, size in ((2.5, 2.4, 1.0), (5.5, 2.8, 1.25), (9.5, 3.2, 1.5), (15.0, 3.8, 1.7)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        around = 2 * ((x1 - x0) + (y1 - y0))
        for k in range(int(around / step)):
            n += 1
            d = (k + 0.7 * rand(n, 3)) * step
            if d < x1 - x0:
                x, y = x0 + d, y1
            elif d < x1 - x0 + y1 - y0:
                x, y = x1, y1 - (d - (x1 - x0))
            elif d < 2 * (x1 - x0) + y1 - y0:
                x, y = x1 - (d - (x1 - x0) - (y1 - y0)), y0
            else:
                x, y = x0, y0 + (d - 2 * (x1 - x0) - (y1 - y0))
            name = f"conifer_{n % 3}" if rand(n, 8) < 0.7 else f"tree_{n % 3}"
            st.model(name, (x + 1.4 * (rand(n, 4) - 0.5), y + 1.4 * (rand(n, 5) - 0.5), 0.0), 360 * rand(n, 6), size * (0.8 + 0.4 * rand(n, 7)))


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(max(1 - ramp(t, 0.0, 1.0, "sine"), ramp(t, META["duration"] - 0.7, META["duration"] - 0.05, "sine")))


def shot_of(t: float) -> float:
    return max(start for start in (GLOOM, PALM, FLOWER, SUNRISE, MORNING) if start <= t + 1e-6)


def act(st, t: float) -> None:
    hero, flower = st.hero, st.flower
    # --- květ se napřímí s malým přestřelením
    flower.life = key(t, [(TOUCH + 0.05, 0.0), (TOUCH + 0.75, 0.62), (TOUCH + 1.5, 1.06, "sine"), (TOUCH + 2.1, 1.0, "sine")])
    flower.glow = 0.9 * key(t, [(TOUCH, 0), (TOUCH + 0.4, 1, "out"), (SUNRISE, 0.55), (MORNING, 0.15)])

    # --- dlaň nad květem a v ní kapka světla
    back = ramp(t, TOUCH + 0.25, WAVE + 0.7, "sine")                                        # po dopadu dlaň ustoupí k tělu a klesne
    over = BLOOM + V((-0.12 - 0.46 * back, -0.03 - 0.12 * back, 0.0)) + V((0, 0, key(t, [(PALM - 0.6, 0.50), (BORN, 0.57), (DROP - 0.4, 0.57), (DROP, 0.53),
                                                                                           (TOUCH + 0.25, 0.53), (WAVE - 0.1, 0.72, "sine"), (WAVE + 0.7, 0.50, "sine")])))
    if PALM - 0.7 < t < WAVE + 0.7:
        hero.set(reach_b=over, hand_b="open", wrist_b=(0.0, 70.0 * (1 - ramp(t, DROP - 0.5, DROP))))
    size = key(t, [(BORN, 0.0), (BORN + 1.1, 1.0, "out"), (DROP, 1.0)]) * (1 - ramp(t, TOUCH, TOUCH + 0.25))
    seed = over + V((0, 0, 0.13))
    if t > DROP:
        w = clamp((t - DROP) / (TOUCH - DROP))
        seed = (over + V((0, 0, 0.06))).lerp(flower.head, w * w)
    beat = 1 + 0.08 * math.sin(t * 5.0)
    st.seed_glow.at = st.seed_core.at = st.seed_lamp.location = seed
    st.seed_glow.size, st.seed_glow.power = 0.30 * size * beat, 0.55 * size
    st.seed_core.size, st.seed_core.power = 0.075 * size * beat, 1.3 * size
    lit = max(size, 0.9 * key(t, [(TOUCH, 0), (TOUCH + 0.4, 1, "out"), (SUNRISE, 0.6), (SUNRISE + 2.5, 0)]))
    st.seed_lamp.data.energy = 26.0 * lit * beat
    if t > TOUCH:
        st.seed_lamp.location = flower.head + V((0, 0, 0.12))
    if BORN - 0.9 < t < BORN + 1.8:                            # drobná světla se do dlaně slétají z trávy
        for k in range(st.count(48)):
            a = 6.283 * rand(int(t * 1000) + k, 13)
            at = seed + V((math.cos(a), math.sin(a), 0.15 * k)) * 0.55
            i = st.motes.emit(1, tuple(at), size=0.014, life=0.7, variety=0.1)
            st.motes.vel[i] = np.array(tuple((seed - at) * 1.7), np.float32)

    # --- vlna po louce
    front = key(t, [(WAVE, 0.0), (SUNRISE, 7.0, "in"), (SUNRISE + 2.6, 24.0, "out")]) if t > WAVE else 0.0
    st.blooms.front = front
    st.ring.clear()
    if front > 0.05:
        fade = ramp(t, WAVE, WAVE + 0.3) * (1 - ramp(t, SUNRISE + 1.0, SUNRISE + 2.4))
        gold, amber = kit.col("yellow")[:3], kit.col("amber")[:3]
        for back, wide, tone, power in ((0.0, 0.16, gold, 0.9), (0.35, 0.9, amber, 0.28), (1.0, 0.10, amber, 0.35)):
            if front > back:
                st.ring.ring((BLOOM.x, BLOOM.y, 0.05), front - back, wide * (0.6 + front * 0.1), (*tone, power * fade), points=72, wobble=0.02, seed=back)
        if fade > 0.1:
            burst = st.count(170)
            if burst:
                st.motes.emit_ring(burst, (BLOOM.x, BLOOM.y, 0.12), front, speed=0.3, up=0.7, size=0.026, life=1.7)
    if t > SUNRISE + 0.6:                                      # z celé louky pomalu stoupají zlaté jiskry
        for k in range(st.count(72)):
            n = int(t * 1000) + k
            at = V((13.5 + 11 * rand(n, 51), -14.5 + 9 * rand(n, 52), 0.25))
            st.motes.emit(1, tuple(at), velocity=(0, 0, 0.45), size=0.028, life=2.8)

    # --- hůl vzhůru: slunce jde s ní; když je venku, hůl pomalu skloní (ještě před střihem)
    lift = ramp(t, SUNRISE + 0.2, SUNRISE + 2.6, "sine") * (1 - ramp(t, SUNRISE + 4.3, MORNING - 0.05, "sine"))
    if 0.01 < lift:
        a = direction(AZ)
        side = V((-a.y, a.x, 0))
        hero.set(reach_a=SPOT + a * (0.23 + 0.12 * lift) + side * (0.385 + 0.035 * lift) + V((0, 0, 0.65 + 0.95 * lift)), staff_plant=False, staff_tilt=-4 * lift,
                 lean=-5 * lift, heels=0.5 * lift, arm_b=(26 * lift, 16 * lift, 40 * lift), hand_b="open")
    gem = hero.staff_top()
    power = max(lift, 0.35 * ramp(t, MORNING, MORNING + 0.1))
    st.gem_glow.at = st.gem_lamp.location = gem
    st.gem_glow.size, st.gem_glow.power = (0.28 + 0.25 * lift) * beat, 0.6 * power
    st.gem_lamp.data.energy = 22.0 * power

    # --- kam se dívá
    if t < 2.3:
        hero.watch(SPOT + direction(AZ) * 7 + V((0, 0, 1.5)))
    elif t < TOUCH + 0.4:
        hero.watch(flower.head if t < BORN + 0.3 else seed)
    elif t < SUNRISE + 0.4:
        hero.watch(BLOOM + direction(AZ) * max(1.0, front) + V((0, 0, 0.3)))
    elif t < MORNING:
        hero.watch(SPOT + direction(AZ, 6 + 6 * lift) * 30)
    else:
        hero.watch(flower.head if MORNING + 0.3 < t < MORNING + 1.9 else SPOT + direction(AZ - 14, 12) * 20)


#: Nálady: obloha (obzor, střed, vrchol), slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, mlha, ladění, světla postavy.
NIGHT = dict(sky=((0.105, 0.115, 0.20), (0.035, 0.052, 0.125), (0.010, 0.020, 0.064)), sun=(150, 40, (0.60, 0.74, 1.0), 0.65, 0.36), shade=(0.050, 0.068, 0.140),
             rim=(AZ, 16, (0.60, 0.66, 0.95), 0.35), fog=(0.70, 9.0, 150.0, (0.062, 0.076, 0.145)), grade=(0.88, 0.94, 1.05), figure=(0.7, 1.3, 0.8), clouds=0.25,
             cloud=(0.13, 0.15, 0.26))
EDGE = dict(sky=((0.62, 0.27, 0.16), (0.17, 0.115, 0.19), (0.026, 0.040, 0.105)), sun=(150, 40, (0.72, 0.74, 1.0), 0.9, 0.36), shade=(0.080, 0.080, 0.140),
            rim=(AZ, 12, (1.0, 0.62, 0.34), 0.6), fog=(0.66, 9.0, 150.0, (0.23, 0.125, 0.14)), grade=(0.98, 0.98, 1.01), figure=(0.7, 1.5, 0.8), clouds=0.4,
            cloud=(0.60, 0.42, 0.46))
GLOW = dict(sky=((0.86, 0.42, 0.17), (0.40, 0.235, 0.25), (0.070, 0.115, 0.235)), sun=(AZ, 9, (1.0, 0.66, 0.34), 1.5, 1.0), shade=(0.135, 0.115, 0.165),
            rim=(AZ, 10, (1.0, 0.70, 0.36), 0.9), fog=(0.58, 12.0, 160.0, (0.56, 0.30, 0.17)), grade=(1.03, 1.0, 0.96), figure=(0.9, 1.5, 0.9), clouds=0.6,
            cloud=(1.0, 0.72, 0.50))
#: Ranní protizáběr: slunce je za kamerou, obloha na západě ještě modrá a dole růžová.
DAY = dict(sky=((0.70, 0.42, 0.32), (0.32, 0.30, 0.40), (0.095, 0.165, 0.33)), sun=(AZ - 14, 20, (1.0, 0.74, 0.44), 1.7, 1.05), shade=(0.160, 0.150, 0.215),
           rim=(150, 24, (1.0, 0.78, 0.50), 0.35), fog=(0.48, 12.0, 160.0, (0.47, 0.32, 0.28)), grade=(1.03, 1.0, 0.97), figure=(1.0, 1.1, 1.0), clouds=0.55,
           cloud=(1.0, 0.90, 0.82))


def tint_clouds(clouds, tone) -> None:
    """Hranaté mraky mají jen bílé vrcholy a svítí na ně měsíc i slunce šedě; barva nálady (noc modrá, úsvit růžová) je tady."""
    if clouds.obj.hide_render:
        return
    colors = clouds.mesh.color_attributes["Color"].data
    if getattr(clouds, "_tone", None) != tone:
        clouds._tone = tone
        colors.foreach_set("color", np.tile(np.array((*tone, 1.0), np.float32), len(colors)))
        clouds.mesh.update()


def blend(a, b, w: float):
    if isinstance(a, (tuple, list)):
        return tuple(blend(x, y, w) for x, y in zip(a, b))
    return a + (b - a) * w


def light(st, t: float) -> None:
    shot = shot_of(t)
    if shot in (GLOOM, PALM):
        look = NIGHT
    elif shot == FLOWER:
        w = ramp(t, WAVE - 0.2, SUNRISE + 0.4, "sine")
        look = {k: blend(NIGHT[k], EDGE[k], w) for k in NIGHT}
    elif shot == SUNRISE:
        w = ramp(t, SUNRISE + 0.4, MORNING - 0.9, "sine")
        look = {k: blend(EDGE[k], GLOW[k], w) for k in EDGE}
        rise = ramp(t, SUNRISE + 1.2, SUNRISE + 4.0, "sine")      # klíčové světlo přejde z měsíce na slunce, jak kotouč vyjde
        far = 1 - ramp(t, SUNRISE + 0.4, SUNRISE + 1.6, "sine")
        look["sun"] = (150, 40, (0.72, 0.74, 1.0), 0.9, 0.36 * far) if far > 0 else (AZ, 5 + 6 * rise, (1.0, 0.64 + 0.04 * rise, 0.34), 1.5, 1.05 * rise)
    else:
        look = DAY
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.painted_clouds(look["clouds"])
    st.contrast(0.004, 0.86)
    dawn = ramp(t, SUNRISE + 0.6, MORNING - 1.0, "sine")
    st.sunball.height = key(t, [(SUNRISE, -8.0), (MORNING - 0.8, 6.5, "sine")]) if SUNRISE <= t < MORNING else -40.0
    st.sunball.open = ramp(t, SUNRISE + 1.6, MORNING - 0.4, "sine") if t < MORNING else 0.0
    st.stars.strength = 0.75 * (1 - ramp(t, WAVE, SUNRISE + 1.5)) if t < MORNING else 0.0
    st.clouds.update(t)
    tint_clouds(st.clouds, look["cloud"])
    for lamp, base in zip(st.place.lamps, st.lamp_base):
        lamp.data.energy = base * (0.9 - 0.75 * dawn)


def shoot(st, t: float) -> None:
    hero, flower = st.hero, st.flower
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot, a = shot_of(t), direction(AZ)
    left = V((-a.y, a.x, 0))
    st.focus(None)
    if shot == GLOOM:
        # Nízko za učněm, zvolna vpravo a výš: po kleknutí má květ vpravo vedle sebe a kamera se dívá na něj dolů.
        w = ramp(t, GLOOM, PALM + 0.6, "sine")
        at = V((12.9, -14.6, 0.40)).lerp(V((15.1, -14.4, 0.70)), w)
        st.camera(at + breath * 0.02, V((18.5, -12.1, 1.30)).lerp(V((18.4, -12.2, 0.95)), w), 56)
    elif shot == PALM:
        # Ze tří čtvrtin zprava ve výšce očí klečícího: dlaň s kapkou vlevo dole, tvář vpravo nahoře, předloktí mimo tvář.
        w = ramp(t, PALM, FLOWER, "sine")
        at = SPOT + direction(AZ - 52) * (2.0 - 0.15 * w) + V((0, 0, 0.86 - 0.06 * w))
        look = SPOT + a * 0.35 + V((0, 0, 0.76 + 0.02 * w))
        st.camera(at + breath * 0.01, look, 50)
        st.focus((hero.head_world() - at).length, 3.2)
    elif shot == FLOWER:
        # Od východu nízko přes květ, tvář za ním; jak učeň vstává, kamera stoupá s ním a vlna proběhne pod ní.
        w = ramp(t, WAVE + 0.1, SUNRISE + 0.5, "sine")
        way = direction(AZ + 25)
        at = BLOOM + way * (2.1 + 0.3 * w) + V((0, 0, 0.45 + 0.85 * w))
        low = BLOOM + V((0, 0, 0.30))
        high = hero.head_world() + V((0, 0, -0.22))
        look = low.lerp(high, 0.65 + 0.35 * w)
        st.camera(at + breath * 0.008, look, 60 - 8 * w)
        st.focus(key(t, [(TOUCH + 1.0, (flower.head - at).length), (WAVE + 1.0, (hero.head_world() - at).length)]), 2.8)
    elif shot == SUNRISE:
        # Zpoza učně: couvá a stoupá, učeň zůstává dole v obraze, hůl i slunce se vejdou nahoru.
        w = ramp(t, SUNRISE - 0.3, MORNING + 0.3, "sine")
        at = V(path(w, [(0.0, tuple(SPOT - a * 3.8 - left * 1.0 + V((0, 0, 0.60)))), (0.5, tuple(SPOT - a * 5.0 - left * 0.5 + V((0, 0, 1.35)))),
                        (1.0, tuple(SPOT - a * 7.0 + left * 0.2 + V((0, 0, 2.30))))]))
        st.camera(at + breath * 0.02, at + direction(AZ, key(w, [(0, 6.5), (0.5, 3.0, "sine"), (1.0, -3.0, "sine")])) * 10, 58 + 8 * w)
    else:
        # Ze tří čtvrtin zepředu zprava, slunce vlevo za kamerou; zdravý květ vpravo dole, pomalý nájezd a stoupání.
        w = ramp(t, MORNING, META["duration"] + 0.4, "sine")
        at = SPOT + direction(AZ - 40 - 6 * w) * (3.4 - 0.7 * w) + V((0, 0, 0.92 + 0.45 * w))
        st.camera(at + breath * 0.012, SPOT + a * 0.15 + V((0, 0, 0.95 + 0.18 * w)), 50)
        st.focus((hero.head_world() - at).length, 3.2)

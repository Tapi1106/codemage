"""Vize při odemčení živlu Jed – vlhká louka u řeky v prologu, zelený soumrak, svítící houby, bubliny a plazivá mlha.

Jed tu není nic k pití ani nemoc: je to trpělivé kouzlo, které se plíží při zemi a sčítá se. Jedna kapka probudí louku, tři bubliny
(tři dávky jako ve hře) se slijí do jedné obří a ta se rozprskne v zářivý déšť. Kamera se celý film plíží u země mezi stébly, jen na
vrcholu se zvedne nad stromy.

Učeň stojí na jižním břehu řeky (SPOT), dívá se k západu; za ním je most, za řekou Adina věž s lucernami.
Mapa prologu má na y ≈ -20,4 vlastní řadu stromů a keřů, kamera proto jezdí uličkou y ≈ -19,3 … -19,9 (velké houby jsou po jejích
stranách) a z výšky se dívá zevnitř louky, ne přes koruny.

   0,0–4,6   PLÍŽENÍ: kamera se plazí mezi stébly k učni; ten se zavřenýma očima drží dlaň nad mlhou.
   4,6–7,6   KAPKA: polodetail dlaně a tváře zepředu zprava. Vlákna mlhy se stočí do svítivé kapky, učeň otevře oči a nechá ji sklouznout.
   7,6–11,4  LOUKA SE PROBOUZÍ: nízký celek od dopadu; kamera couvá před vlnou uličkou a po stranách vyrůstají svítící houby a bubliny.
  11,4–15,8  TŘI DÁVKY: polocelek zepředu; z louky vyplavou tři bubliny, obkrouží učně a nad jeho zdviženou dlaní se slijí v obří kouli.
  15,8–18,6  DÉŠŤ: jeřáb z výšky nad loukou; koule praskne, zelená vlna přeběhne louku i řeku a houby se rozsvítí až k věži.
  18,6–21,8  KLID: poslední bublinka přiletí zleva shora a dosedne nad dlaň u boku, učeň se usměje a kamera couvne. Bílý záblesk.

Ověřeno (31. 12.): stilly všech záběrů, --dry a check.py lint bez chyb; rychlý náhled celého filmu dělá hlavní agent.
"""
import math

import bmesh
import bpy
import numpy as np

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location

V = kit.Vector
TAU = math.tau

META = {
    "id": "element_poison", "duration": 21.8, "order": 505,
    "title": {"cs": "Jed", "en": "Poison"},
    "trigger": "element:poison",
    "locations": ["prologue"],
    "captions": [(12.0, 15.6, "Jed se sčítá až do tří dávek.", "Poison stacks up to three times.")],
    "sound": {"music": {"file": "swamp.ogg", "gain": 0.5, "fade_in": 1.0, "fade_out": 1.4}},
}

END = META["duration"]
#: Začátky záběrů.
CREEP, DROP, WAKE, THREE, RAIN, CALM = 0.0, 4.6, 7.6, 11.4, 15.8, 18.6
SHOTS = (CREEP, DROP, WAKE, THREE, RAIN, CALM)
SPOT, FACE = V((10.9, -18.5, 0.0)), 194.0
SLIP = 7.05                           # kapka sklouzne z prstů
HIT = 7.85                            # a dopadne do trávy
MERGE = (13.1, 13.95, 14.8)           # první bublina dosedne nad dlaň, druhá a třetí se do ní slijí
BURST = 16.55
LAST = 20.0                           # poslední bublinka dosedne nad dlaň


def P(forward: float, left: float, up: float = 0.0) -> kit.Vector:
    """Bod v učňově soustavě: dopředu, doleva, nahoru."""
    a = math.radians(FACE)
    return SPOT + V((math.cos(a) * forward - math.sin(a) * left, math.sin(a) * forward + math.cos(a) * left, up))


IMPACT = P(0.62, -0.42)
ORB = P(0.25, -0.25, 2.5)             # kde se bubliny slijí


# ---- stavba --------------------------------------------------------------------------------------------

def paint_faces(mesh, colors) -> None:
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for poly, color in zip(mesh.polygons, colors):
        for loop in poly.loop_indices:
            layer.data[loop].color = kit.col(color)


def blocks(name: str, parts) -> bpy.types.Mesh:
    """Síť z komolých kvádrů: parts = [(šířka dole, šířka nahoře, z dole, z nahoře, barva boků, barva vršku, posun x, y)]."""
    verts, faces, colors = [], [], []
    for low, high, z0, z1, side, top, x, y in parts:
        n = len(verts)
        for w, z in ((low, z0), (high, z1)):
            verts += [(x - w / 2, y - w / 2, z), (x + w / 2, y - w / 2, z), (x + w / 2, y + w / 2, z), (x - w / 2, y + w / 2, z)]
        faces += [(n, n + 3, n + 2, n + 1), (n + 4, n + 5, n + 6, n + 7)]
        faces += [(n + k, n + (k + 1) % 4, n + 4 + (k + 1) % 4, n + 4 + k) for k in range(4)]
        colors += [side, top, side, side, side, side]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    paint_faces(mesh, colors)
    return mesh


class Mushrooms:
    """Hranaté houby, které na louce vyrostou, když k nim doběhne vlna. Klobouk je nasvícený scénou, lupeny a tečky svítí samy."""

    CAPS = (("violet", "orchid"), ("teal", "mint"), ("plum", "violet"))

    def __init__(self, st, spots) -> None:
        """spots = [(bod, výška, čas zrození)]"""
        glow = kit.flat_material("FilmFlatSolid")
        self.kinds = []
        for k, (side, top) in enumerate(self.CAPS):
            wide = (0.78, 0.66, 0.88)[k]
            body = blocks(f"houba{k}", [
                (0.20, 0.16, 0.0, 0.62, "mist", "mist", 0, 0),
                (wide, wide * 0.86, 0.60, 0.80, side, side, 0, 0),
                (wide * 0.86, wide * 0.46, 0.80, 1.0, side, top, 0, 0)])
            w = wide * 0.5
            shine = blocks(f"svit{k}", [
                (wide * 0.80, wide * 0.92, 0.555, 0.60, "lime", "lime", 0, 0),
                (0.13, 0.11, 0.985, 1.015, "glow", "glow", 0.05, -0.04),
                (0.14, 0.14, 0.66, 0.76, "glow", "glow", w * 0.90, 0.09), (0.12, 0.12, 0.65, 0.75, "glow", "glow", -w * 0.90, -0.10),
                (0.12, 0.12, 0.66, 0.76, "glow", "glow", -0.12, w * 0.90), (0.14, 0.14, 0.65, 0.75, "glow", "glow", 0.10, -w * 0.90)])
            self.kinds.append((body, shine))
        self.items = []
        for i, (at, size, born) in enumerate(spots):
            body, shine = self.kinds[i % 3]
            objs = []
            for mesh, mat in ((body, st.toon), (shine, glow)):
                obj = bpy.data.objects.new("houba", mesh)
                if not mesh.materials:
                    mesh.materials.append(mat)
                st.scene.collection.objects.link(obj)
                obj.visible_shadow = mat is st.toon
                objs.append(obj)
            self.items.append((objs, V(at), size, born, 360 * rand(i, 2), rand(i, 5)))
        st.tickers.append(self)

    def grown(self, t: float, born: float) -> float:
        return ease(clamp((t - born) / 0.7), "back") if t > born else 0.0

    def tick(self, st) -> None:
        t = st.time
        for objs, at, size, born, yaw, r in self.items:
            g = self.grown(t, born)
            for obj in objs:
                obj.hide_render = g <= 0.01
            if g <= 0.01:
                continue
            breath = 1 + 0.025 * math.sin(t * 2.1 + r * 9)
            lean = math.radians(5 * math.sin(t * 0.9 + r * 7) + 10 * (r - 0.5))
            turn = kit.Matrix.Rotation(lean, 4, "X") @ kit.Matrix.Rotation(math.radians(yaw), 4, "Z")
            wide = size * (0.55 + 0.45 * g) * (2 - breath)
            world = kit.Matrix.Translation(at) @ turn @ kit.Matrix.Diagonal((wide, wide, size * g * breath, 1.0))
            for obj in objs:
                obj.matrix_world = world

    def cap(self, i: int) -> kit.Vector:
        _, at, size, *_ = self.items[i]
        return at + V((0, 0, size * 1.05))


def bubble_material():
    """Průhledná bublina z plošek: uprostřed skoro nic, k okraji barva a světlý lem."""
    mat = kit._new_material("Bublina")
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    facing = nodes.new("ShaderNodeLayerWeight")
    facing.inputs["Blend"].default_value = 0.42
    tone = nodes.new("ShaderNodeValToRGB")
    tone.color_ramp.elements[0].color = kit.col("leaf")
    tone.color_ramp.elements[0].position = 0.15
    tone.color_ramp.elements[1].color = kit.col("glow")
    tone.color_ramp.elements[1].position = 0.85
    tone.color_ramp.elements.new(0.5).color = kit.col("lime")
    alpha = nodes.new("ShaderNodeMapRange")
    alpha.inputs["From Min"].default_value, alpha.inputs["From Max"].default_value = 0.05, 0.85
    alpha.inputs["To Min"].default_value, alpha.inputs["To Max"].default_value = 0.16, 0.92
    links.new(facing.outputs["Facing"], tone.inputs[0])
    links.new(facing.outputs["Facing"], alpha.inputs["Value"])
    kit._finish(mat, tone.outputs["Color"], alpha.outputs["Result"], blended=True)
    return mat


class Bubble:
    """Velká hranatá bublina se svítícím jádrem (jádro = jedna dávka)."""

    def __init__(self, st, name: str, detail: int = 2) -> None:
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1.0)
        bm.to_mesh(mesh)
        bm.free()
        self.obj = st.add(name, mesh, bpy.data.materials.get("Bublina") or bubble_material(), shadow=False)
        glint = blocks(name + "_lesk", [(1.0, 1.0, 0.0, 0.12, "white", "white", 0, 0)])
        self.glint = st.add(name + "_lesk", glint, kit.flat_material("FilmFlatSolid"), shadow=False)
        self.show(st, None, 0.0)

    def show(self, st, at, radius: float, wobble: float = 0.0, t: float = 0.0) -> None:
        self.obj.hide_render = self.glint.hide_render = at is None or radius < 0.005
        if self.obj.hide_render:
            return
        s = 1 + wobble * math.sin(t * 9.5)
        self.obj.matrix_world = (kit.Matrix.Translation(at) @ kit.Matrix.Rotation(t * 0.5, 4, "Z")
                                 @ kit.Matrix.Diagonal((radius / math.sqrt(s), radius / math.sqrt(s), radius * s, 1.0)))
        # odlesk vlevo nahoře na straně ke kameře
        right, up, fwd = st.camera_axes()
        spot = (right * -0.42 + up * 0.5 - fwd * 0.74).normalized()
        face = spot.to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.glint.matrix_world = (kit.Matrix.Translation(V(at) + spot * radius * 0.99) @ face
                                   @ kit.Matrix.Diagonal((radius * 0.22, radius * 0.15, radius * 0.05, 1.0)))


def woods(st) -> None:
    """Les za okrajem mapy a kopce v dálce, ať kamera nekouká do prázdna."""
    n = 0
    for gap, step, size in ((1.4, 2.2, 1.15), (3.8, 2.6, 1.45), (7.0, 3.0, 1.8), (11.0, 3.6, 2.1)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        for ax, ay, bx, by in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
            for k in range(int(math.hypot(bx - ax, by - ay) / step)):
                n += 1
                w = (k + 0.6 * rand(n, 3)) * step / math.hypot(bx - ax, by - ay)
                x, y = ax + (bx - ax) * w + rand(n, 4) - 0.5, ay + (by - ay) * w + rand(n, 5) - 0.5
                if -16.6 < y < -14.4:                                     # koryto řeky
                    continue
                if y < -21.0 and 3.0 < x < 11.5 and gap > 1.5:            # odtud se dívá kamera z výšky
                    continue
                kind = "tree" if rand(n, 8) < 0.25 else "conifer"
                st.model(f"{kind}_{n % 3}", (x, y, 0.0), 360 * rand(n, 6), size * (0.8 + 0.4 * rand(n, 7)))
    for name, azimuth, far, size in (("far_hills_0", 20, 125, 1.4), ("far_hills_1", 70, 140, 1.6), ("far_hills_0", 130, 130, 1.4),
                                     ("far_hills_1", 190, 135, 1.5), ("far_hills_0", 250, 125, 1.4), ("far_hills_1", 315, 140, 1.6)):
        a = math.radians(azimuth)
        st.model(name, (13.0 + far * math.cos(a), -10.0 + far * math.sin(a), -1.0), azimuth + 90, size)


def meadow_spots() -> list:
    """Kde a kdy houby vyrostou: první u dopadu, pak vlnou po louce, po dešti i na druhém břehu."""
    # velké houby kolem učně a podél cesty kamery: (x, y, výška)
    # mapa prologu má na y ≈ -20,4 vlastní řadu stromů a keřů; ulička kamery vede po y ≈ -19,3 … -19,9
    big = [(10.05, -17.35, 0.62), (10.3, -20.1, 0.80), (11.9, -17.3, 0.95), (12.2, -19.5, 0.85), (7.5, -18.0, 0.70), (6.9, -20.3, 0.55),
           (5.7, -17.8, 0.85), (5.2, -20.25, 0.62), (9.0, -16.7, 0.55), (11.0, -16.75, 0.70), (3.7, -18.1, 0.7)]
    spots = [((x, y, 0.0), size) for x, y, size in big]
    taken = [(x, y, 0.28 + 0.25 * size) for x, y, size in big]
    for i in range(900):
        far = i >= 420
        x = 1.6 + 22.5 * rand(i, 11) if far else 2.2 + 10.6 * rand(i, 11)
        y = -14.4 + 11.5 * rand(i, 12) if far else -20.0 + 3.6 * rand(i, 12)
        size = 0.14 + 0.24 * rand(i, 13) ** 2 + (0.16 * rand(i, 14) if far else 0.0)
        if 12.3 < x < 14.8 or any(math.hypot(x - bx, y - by) < 0.55 for bx, by in ((8.5, -17.5), (4.5, -17.5))):
            continue
        if far and (9.5 < x < 17.8 and y > -13.2 or x > 17.5 and y > -11.0 or 2.8 < x < 9.2 and y > -11.0):   # cesty, záhon, dům a oltář
            continue
        if math.hypot(x - SPOT.x, y - SPOT.y) < 0.75 or -19.95 < y < -19.2 and x < 10.2:            # učeň a ulička kamery
            continue
        if any(math.hypot(x - a, y - b) < r + size * 0.6 for a, b, r in taken):
            continue
        taken.append((x, y, 0.1 + size * 0.7))
        spots.append(((x, y, 0.0), size))
        if len(spots) > 150:
            break
    out = []
    for i, ((x, y, z), size) in enumerate(spots):
        away = math.hypot(x - IMPACT.x, y - IMPACT.y)
        born = HIT + 0.15 + away / 2.3 + 0.25 * rand(i, 17) if y < -15.6 else BURST + 0.15 + away / 9.0 + 0.3 * rand(i, 17)
        out.append(((x, y, z), size, born))
    return out


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    woods(st)
    place.sway(0.45, near=SPOT, radius=26.0)
    nature.mow(place.grass, IMPACT, 0.16, 0.25)
    st.grass = nature.GrassWind(st, place.grass, direction=(0.9, 0.3), strength=0.55, gust=5.0)
    st.lamp_base = [lamp.data.energy for lamp in place.lamps]

    st.hero = hero = Actor(st, "hero", seed=9).at(SPOT, FACE)
    hero.do(0.0, "expression", eyes="closed", mouth="neutral")
    hero.do(5.7, "expression", eyes="open", brows=(0.6, -0.3), mouth="neutral")
    hero.do(HIT + 0.1, "expression", eyes="wide", brows=(0.8, -0.3), mouth="o")
    hero.do(THREE, "expression", eyes="open", brows=(0.4, 0.6), mouth="smile")
    hero.do(BURST, "expression", eyes="wide", brows=(1.0, 0.0), mouth="grin")
    hero.do(CALM, "expression", eyes="open", brows=(0.5, 0.0), mouth="neutral")
    hero.do(LAST + 0.1, "expression", eyes="half", brows=(0.4, 0.6), mouth="smile")

    st.shrooms = Mushrooms(st, meadow_spots())
    st.fog_low = vfx.GroundFog(st, (8.5, -17.0, 0.0), (26, 13, 0.8), 70, color=(0.30, 0.48, 0.34), density=0.34, size=0.42,
                               length=3.6, wind=(0.42, 0.10, 0.0), seed=5)
    st.swirl = fx.Soft(st, 90, "smoke", "lit", manual=True, near=0.8, max_screen=0.9, seed=8, name="vir")
    st.wave = fx.Soft(st, 90, "puff", "add", manual=True, near=1.2, max_screen=0.5, seed=12, name="vlna")
    st.threads = fx.Trails(st, 260, "add", near=0.25, name="vlakna")
    st.rings = vfx.Shockwave(st, "lime")
    st.bubbles = fx.Soft(st, 420, "bubble", "mix", size=[(0, 0.2), (0.15, 0.8), (0.9, 1.0), (0.96, 1.25), (1, 1.35)],
                         alpha=[(0, 0), (0.08, 0.85), (0.93, 0.85), (1, 0)], colors=["lime", "glow"], buoyancy=0.10, drag=0.8,
                         turbulence=0.5, near=0.5, seed=21, name="bublinky")
    st.spores = fx.Soft(st, 700, "glow", "add", size=[(0, 0.3), (0.2, 1.0), (1, 0.5)], alpha=[(0, 0), (0.1, 1.0), (0.7, 0.8), (1, 0)],
                        colors=["glow", "lime", "lime"], drag=1.0, turbulence=0.8, near=0.6, seed=22, name="vytrusy")
    st.drops = fx.Soft(st, 700, "drop", "mix", size=1.0, alpha=[(0, 1), (0.9, 1), (1, 0)], colors=["glow", "lime", "lime"], gravity=-3.6,
                       drag=0.35, stretch=0.05, ground=0.02, near=0.6, seed=23, name="kapky")
    st.orb = Bubble(st, "koule", 2)
    st.trio = [Bubble(st, f"davka{i}", 2) for i in range(3)]
    st.cores = [fx.Glow(st, color="glow", size=0.3, power=0.0) for _ in range(3)]
    st.bead = Bubble(st, "kapka", 1)
    st.bead_glow = fx.Glow(st, color="lime", size=0.2, power=0.0)
    st.halo = fx.Glow(st, color="lime", size=2.0, power=0.0)
    st.bead_lamp = st.lamp(SPOT, "lime", 0.0, radius=0.25)
    st.orb_lamp = st.lamp(ORB, "lime", 0.0, radius=0.8)
    st.glow_lamps = []                                                    # houby svítí na okolí: jen ty velké
    for i in range(11):
        _, at, size, born, *_ = st.shrooms.items[i]
        lamp = st.lamp(at + V((0, 0, 0.45 * size)), "lime", 0.0, radius=0.3)
        lamp.data.use_shadow = False
        st.glow_lamps.append((lamp, born, size))
    st.orb_lamp.data.use_shadow = st.bead_lamp.data.use_shadow = False


# ---- děj -----------------------------------------------------------------------------------------------

def beat(st, period: float, offset: float = 0.0) -> bool:
    """Pravda jednou za period s (s posunem offset), ať film běží na kolika chce snímcích."""
    now = st.now + offset
    return int(now / period + 1e-4) != int((now - 1.0 / st.fps) / period + 1e-4)


def once(st, name: str, t: float, when: float) -> bool:
    """Jednou, ve snímku, kdy film dojde do času when."""
    done = st.__dict__.setdefault("done", set())
    if t >= when and name not in done:
        done.add(name)
        return True
    return False


def frame(st: kit.Stage, t: float) -> None:
    light(st, t)
    act(st, t)
    magic(st, t)
    shoot(st, t)
    st.fade(max(1 - ramp(t, 0.0, 0.6, "out"), ramp(t, END - 0.5, END - 0.04, "in")), "white")


def palm_goal(t: float) -> kit.Vector:
    """Kam učeň natahuje pravou dlaň."""
    return P(*spline(t, [(0.0, (0.42, -0.36, 0.62)), (2.0, (0.45, -0.38, 0.60)), (4.4, (0.43, -0.36, 0.66)), (5.6, (0.44, -0.32, 0.86)),
                         (6.8, (0.44, -0.32, 0.90)), (SLIP + 0.1, (0.48, -0.36, 0.82)), (8.4, (0.46, -0.40, 0.74)), (10.8, (0.40, -0.44, 0.80)),
                         (12.4, (0.34, -0.42, 1.30)), (13.2, (0.26, -0.36, 1.62)), (15.9, (0.26, -0.36, 1.64)), (BURST - 0.1, (0.24, -0.40, 1.52)),
                         (BURST + 0.45, (0.20, -0.66, 1.15)), (18.0, (0.30, -0.58, 0.95)), (19.3, (0.57, -0.62, 0.78)), (END, (0.57, -0.62, 0.82))]))


def act(st, t: float) -> None:
    hero = st.hero
    hero.set(reach_b=tuple(palm_goal(t)), hand_b="open")
    up = key(t, [(4.7, 0), (5.6, 1), (SLIP - 0.35, 1), (SLIP + 0.05, 0.25), (8.2, 0), (18.9, 0), (19.7, 1)])      # dlaň vzhůru
    hero.set(wrist_b=(0.0, 80.0 * up))
    if t < DROP + 0.9:
        hero.set(nod=-0.25, lean=5 + 1.2 * math.sin(t * 1.6))
    elif t < SLIP + 0.1:
        hero.watch(st.bead_at if t > 5.7 else palm_goal(t))
        hero.set(lean=5)
    elif t < 9.0:
        hero.watch(IMPACT + V((0, 0, 0.1)))
        hero.set(lean=7)
    elif t < THREE:
        w = ramp(t, 9.0, 11.2, "sine")
        hero.watch(IMPACT.lerp(V((5.0, -18.6, 0.5)), w))
        hero.set(lean=4)
    elif t < BURST:
        goal = V((8.0, -18.0, 0.8)).lerp(ORB, ramp(t, THREE + 0.2, MERGE[0], "sine"))
        hero.watch(goal)
        hero.set(lean=-4 * ramp(t, 12.0, 13.4), stride=5.0 * (t > THREE + 0.4))
        if t > BURST - 0.6:
            hero.set(crouch=0.16 * ramp(t, BURST - 0.6, BURST - 0.1))
    elif t < CALM:
        hero.watch(ORB.lerp(V((5.5, -15.5, 2.2)), ramp(t, BURST + 0.4, 18.0, "sine")))
        hero.set(lean=-5)
    else:
        hero.watch(last_bubble(t) if t > CALM + 0.2 else V((8.5, -18.5, 2.0)))
        hero.set(lean=3, head=4 * ramp(t, LAST, LAST + 0.8))


def last_bubble(t: float) -> kit.Vector:
    rest = P(0.58, -0.63, 1.03)
    return V(path(clamp((t - CALM) / (LAST - CALM)), [(0.0, tuple(P(0.95, 0.95, 2.0))), (0.45, tuple(P(0.78, 0.32, 1.58))), (1.0, tuple(rest))])) + V(
        (0, 0, 0.02 * math.sin(t * 2.6)))


def dose(i: int, t: float):
    """Bublina jedné dávky: (poloha, poloměr). Vyplave z louky, obkrouží učně a dosedne nad jeho dlaň."""
    start = MERGE[i] - 2.35 - 0.12 * i
    if not start < t < MERGE[i]:
        return None, 0.0
    w = (t - start) / (MERGE[i] - start)
    turn = math.radians((FACE + 62, FACE - 78, FACE + 8)[i] + (235, -215, 330)[i] * ease(w, "sine"))
    far = 2.05 * (1 - ease(clamp((w - 0.55) / 0.45), "in")) + 0.02
    rise = 0.15 + (ORB.z - 0.15) * ease(w, "sine")
    middle = V((SPOT.x, SPOT.y, 0.0)).lerp(V((ORB.x, ORB.y, 0.0)), w)
    return middle + V((math.cos(turn) * far, math.sin(turn) * far, rise)), 0.44 * ease(clamp(w / 0.35), "out")


def orb_size(t: float) -> float:
    size = key(t, [(MERGE[0], 0.44), (MERGE[1], 0.46), (MERGE[1] + 0.3, 0.70, "back"), (MERGE[2], 0.72), (MERGE[2] + 0.35, 0.95, "back"),
                   (BURST - 0.5, 0.95), (BURST - 0.12, 0.86), (BURST, 1.15, "in")])
    return size if MERGE[0] <= t < BURST else 0.0


def magic(st, t: float) -> None:
    hero = st.hero
    palm = hero.hand_world("b")

    # --- kapka v dlani: vznikne z mlhy, pak sklouzne přes prsty a dopadne; na konci místo ní bublinka
    size = key(t, [(5.0, 0.0), (6.4, 0.072, "sine"), (SLIP, 0.075)])
    above = palm + V((0, 0, 0.115 + 0.012 * math.sin(t * 3.4)))
    tip = P(0.60, -0.42, 0.74)
    if t < SLIP - 0.25:
        st.bead_at = above
    elif t < SLIP:
        st.bead_at = above.lerp(tip, ease((t - SLIP + 0.25) / 0.25, "in"))
    else:
        w = (t - SLIP) / (HIT - SLIP)
        st.bead_at = tip.lerp(V((IMPACT.x, IMPACT.y, 0.05)), clamp(0.35 * w + 0.65 * w * w))
    if t >= CALM:
        st.bead_at, size = last_bubble(t), 0.125 * ramp(t, CALM, CALM + 0.3)
    elif t >= HIT:
        size = 0.0
    st.bead.show(st, st.bead_at if size > 0.004 else None, size, 0.09 if t < SLIP else 0.05, t)
    glow = clamp(size / 0.07)
    st.bead_glow.at, st.bead_glow.size, st.bead_glow.power = st.bead_at, 0.10 + 2.2 * size, (0.55 if t < HIT else 0.28) * glow
    st.bead_lamp.location = st.bead_at + V((0, 0, 0.10))
    st.bead_lamp.data.energy = 7.0 * glow

    # --- vlákna mlhy, která se po spirále stočí do dlaně
    st.threads.clear()
    pull = ramp(t, 3.0, 5.0) * (1 - ramp(t, 6.3, 6.9))
    if pull > 0.01:
        s = np.linspace(0.0, 1.0, 34)
        lime = np.array(kit.col("lime"), np.float32)
        for k in range(4):
            a = s * 5.2 + t * 2.1 + k * TAU / 4
            wide = 0.75 * (1 - s) ** 1.6 + 0.012
            pts = np.stack([palm.x + np.cos(a) * wide, palm.y + np.sin(a) * wide, 0.06 + (st.bead_at.z - 0.06) * s ** 1.5], axis=1)
            colors = np.tile(lime, (len(s), 1))
            colors[:, 3] = 0.75 * pull * np.sin(np.clip(s * 1.05, 0, 1) * math.pi) ** 0.6 * (0.6 + 0.4 * np.sin(s * 9 - t * 6 + k))
            st.threads.line(pts, 0.035 * (1 - 0.6 * s) + 0.006, colors)

    # --- dopad
    if once(st, "dopad", t, HIT):
        st.rings.fire(IMPACT, 3.4, time=HIT, length=1.5, power=0.8, thickness=0.07)
        st.rings.fire(IMPACT, 6.5, time=HIT + 0.35, length=2.6, power=0.5, thickness=0.05)
        st.drops.emit(46, IMPACT + V((0, 0, 0.06)), velocity=(0, 0, 1.5), speed=1.1, spread=(1, 1, 0.5), size=0.024, life=0.95)
        st.spores.emit(40, IMPACT + V((0, 0, 0.08)), velocity=(0, 0, 0.5), speed=0.9, size=0.03, life=2.2)

    # --- z klobouků stoupají bublinky a výtrusy
    if HIT < t < END:
        for i, (objs, at, tall, born, yaw, r) in enumerate(st.shrooms.items):
            if t < born or at.y > -15.0:
                continue
            fresh = t < born + 0.05
            if fresh:
                st.spores.emit(5, at + V((0, 0, tall)), velocity=(0, 0, 0.35), speed=0.35, size=0.022, life=1.8)
            if beat(st, 26 / 24 if i < 11 else 62 / 24, i * 7 / 24):              # bublinka jednou za 26 (62) snímků při 24 sn./s
                st.bubbles.emit(1, at + V((0, 0, tall * 1.02)), velocity=(0.10, 0.03, 0.30), size=0.055 if i < 11 else 0.034,
                                life=3.0, jitter=0.05 * tall, variety=0.45)

    # --- tři dávky → obří koule
    lights = []
    for i, bubble in enumerate(st.trio):
        at, radius = dose(i, t)
        bubble.show(st, at, radius, 0.05, t + i)
        if at is not None:
            lights.append((at, radius))
            if beat(st, 3 / 24, i / 24):
                st.spores.emit(1, at - V((0, 0, radius)), velocity=(0, 0, -0.1), speed=0.1, size=0.028, life=1.3, jitter=0.12)
    big = orb_size(t)
    kick = max([math.exp(-3.2 * (t - m)) for m in MERGE if t >= m], default=0.0)
    strain = ramp(t, BURST - 0.7, BURST)
    st.orb.show(st, ORB, big, 0.03 + 0.12 * kick + 0.03 * strain, t)
    held = sum(t >= m for m in MERGE) if t < BURST else 0
    for i, core in enumerate(st.cores):                                   # kolik jader, tolik dávek
        if i < held:
            a = t * (1.5 + 2.2 * strain) + i * TAU / 3
            far = big * (0.40 if held > 1 else 0.0)
            core.at = ORB + V((math.cos(a) * far, math.sin(a) * far, 0.35 * far * math.sin(a * 1.3)))
            core.size, core.power = 0.34 + 0.08 * held, 0.75
        elif i < 3 and dose(i, t)[0] is not None:
            core.at, core.size, core.power = dose(i, t)[0], 0.32, 0.6
        else:
            core.power = 0.0
    st.halo.at, st.halo.size = ORB, 1.2 + 2.0 * big
    flash = key(t, [(BURST - 0.05, 0.0), (BURST + 0.05, 0.85), (BURST + 0.7, 0.0, "out")])
    st.halo.power = 0.20 * clamp(big) + 0.10 * kick * (big > 0) + flash
    st.orb_lamp.data.energy = 34 * clamp(big) + 130 * key(t, [(BURST, 0.0), (BURST + 0.06, 1.0), (BURST + 1.6, 0.10, "out"), (18.6, 0.05), (END, 0.03)])
    for lamp, born, tall in st.glow_lamps:
        lamp.data.energy = 9.0 * tall * ramp(t, born, born + 0.8) * (1 + 0.10 * math.sin(t * 1.9 + born * 5))
    if once(st, "prasknuti", t, BURST):
        rng = np.random.default_rng(3)
        way = rng.normal(size=(330, 3))
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        shell = np.array(tuple(ORB)) + way * 1.0
        index = st.drops.emit(0, shell, size=0.050, life=3.2, variety=0.35)
        st.drops.vel[index] = way * rng.uniform(1.0, 3.9, (330, 1)) + np.array((0, 0, 1.5))
        index = st.spores.emit(0, np.repeat(shell[:120], 2, axis=0), size=0.085, life=5.0, variety=0.4)
        st.spores.vel[index] = np.repeat(way[:120], 2, axis=0) * rng.uniform(0.8, 4.6, (240, 1)) + np.array((0, 0, 0.5))
        st.rings.fire(SPOT, 9.0, time=BURST + 0.1, length=1.9, power=0.9, thickness=0.05)
        st.rings.fire(SPOT, 16.0, time=BURST + 0.35, length=2.6, power=0.5, thickness=0.04)
    if t > BURST + 0.5:                                                    # jemné doznívání deště
        st.spores.emit(st.count(12), SPOT + V((-0.6, 0.1, 2.6)), velocity=(0, 0, -0.32), speed=0.1, size=0.03, life=4.0, jitter=(2.0, 1.2, 0.3))

    # --- mlha se na vrcholu roztočí kolem učně a po prasknutí ji vlna odfoukne
    n = st.swirl.count
    r1, r2, r3 = ((np.arange(n) * k) % 1.0 for k in (0.6180, 0.7549, 0.5698))
    spin = ramp(t, THREE - 0.5, 13.0) * (1 - ramp(t, BURST, BURST + 0.7))
    a = r1 * TAU + t * (0.9 - 0.35 * r2)
    far = 1.15 + 2.3 * r2 + 9.0 * ramp(t, BURST, BURST + 1.4, "out")
    pos = np.stack([SPOT.x + np.cos(a) * far, SPOT.y + np.sin(a) * far, 0.18 + 0.42 * r3 * (1.3 - 0.3 * r2)], axis=1)
    color = np.tile(np.array((0.30, 0.52, 0.26, 0.30 * spin), np.float32), (n, 1))
    st.swirl.show(pos.astype(np.float32), 0.40 + 0.35 * r3, color)
    st.swirl.rot[:] = r3 * TAU + t * 0.25
    st.swirl.phase[:] = (r2 * 5 + t * 0.12) % 8

    w = clamp((t - BURST) / 2.0)                                          # svítivé čelo vlny
    a = r1 * TAU
    far = 0.8 + 13.0 * ease(w, "out") * (0.93 + 0.14 * r2)
    pos = np.stack([SPOT.x + np.cos(a) * far, SPOT.y + np.sin(a) * far, 0.12 + 0.22 * r3], axis=1)
    color = np.tile(np.array((*kit.col("lime")[:3], 0.16 * math.sin(math.pi * w) if 0 < w < 1 else 0.0), np.float32), (n, 1))
    st.wave.show(pos.astype(np.float32), 0.25 + 0.45 * r3, color)


# ---- světlo a kamera -----------------------------------------------------------------------------------

DUSK = dict(sun=(214, 13, (0.80, 1.0, 0.50), 1.25, 0.62), shade=(0.045, 0.10, 0.085), rim=(28, 24, "mint", 0.45),
            sky=((0.30, 0.42, 0.13), (0.055, 0.16, 0.11), (0.010, 0.040, 0.050)), fog=(0.88, 4.5, 46.0, (0.085, 0.17, 0.10)),
            grade=(0.96, 1.02, 0.94), figure=(0.9, 1.2, 0.8))
DEEP = {**DUSK, "sun": (214, 12, (0.72, 0.98, 0.52), 1.15, 0.42), "shade": (0.030, 0.074, 0.070),
        "sky": ((0.20, 0.31, 0.10), (0.035, 0.11, 0.085), (0.006, 0.026, 0.036)), "fog": (0.90, 4.5, 42.0, (0.055, 0.12, 0.075)),
        "figure": (0.7, 1.3, 0.7)}
LOOK = {CREEP: DUSK, DROP: DUSK, WAKE: DEEP, THREE: DEEP, RAIN: {**DEEP, "fog": (0.85, 14.0, 75.0, (0.060, 0.13, 0.085))}, CALM: DEEP}


def shot_of(t: float) -> float:
    return max(start for start in SHOTS if start <= t + 1e-6)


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
    st.contrast(0.004, 0.86)
    st.painted_clouds(0.5)
    for lamp, base in zip(st.place.lamps, st.lamp_base):
        lamp.data.energy = base * 0.8


def shoot(st, t: float) -> None:
    hero = st.hero
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    st.focus(None)
    head = SPOT + V((0, 0, 1.15))
    if shot == CREEP:
        # u země mezi stébly, trochu klikatě, jako by se plížila sama mlha
        w = ease(t / (DROP - CREEP), "sine")
        at = V(spline(w, [(0.0, (4.6, -19.4, 0.22)), (0.35, (5.4, -19.45, 0.24)), (0.7, (6.6, -19.6, 0.30)), (1.0, (7.7, -19.5, 0.42))]))
        st.camera(at + breath * 0.02, V((10.9, -18.3, 0.72 + 0.22 * w)), 52 - 6 * w, roll=1.5 * math.sin(t * 0.9))
        st.focus((head - at).length, 2.0)
    elif shot == DROP:
        w = ease((t - DROP) / (WAKE - DROP), "sine")
        at = P(2.05 - 0.15 * w, -1.35 + 0.25 * w, 0.86 + 0.03 * w)
        st.camera(at + breath * 0.008, P(0.28, -0.22, 1.00), 52)
        st.focus(key(t, [(5.0, (palm_goal(t) - at).length), (5.8, (head - at).length), (6.3, (head - at).length), (6.9, (st.bead_at - at).length)]), 2.4)
    elif shot == WAKE:
        # od dopadu couvá před vlnou uličkou mezi houbami; učeň je celý v obraze, ať mu okraj neřeže hlavu
        w = ease((t - WAKE) / (THREE - WAKE), "sine")
        at = V(spline(w, [(0.0, (8.0, -19.9, 0.45)), (0.25, (7.4, -19.85, 0.48)), (0.65, (5.9, -19.7, 0.62)), (1.0, (4.4, -19.5, 0.82))]))
        look = V((IMPACT.x, IMPACT.y, 0.90)).lerp(V((9.9, -18.4, 0.95)), w)
        st.camera(at + breath * 0.012, look, 54 + 6 * w)
        st.focus(key(t, [(8.4, (IMPACT - at).length), (10.6, (SPOT - at).length)]), 2.8)
    elif shot == THREE:
        w = ease((t - THREE) / (RAIN - THREE), "sine")
        at = V((6.6, -19.65, 0.95)).lerp(V((5.0, -19.5, 1.5)), w)
        st.camera(at + breath * 0.02, V((10.6, -18.4, key(t, [(THREE, 1.30), (13.6, 2.10, "sine"), (RAIN, 2.20)]))), 58 + 6 * w)
    elif shot == RAIN:
        w = ease((t - RAIN) / (CALM - RAIN), "sine")
        at = V((3.2, -18.2, 5.0)).lerp(V((2.4, -18.5, 6.0)), w)
        st.camera(at + breath * 0.03, V((10.6, -17.8, 1.7)).lerp(V((11.2, -16.4, 1.2)), w), 54)
    else:
        w = ease((t - CALM) / (END - CALM), "sine")
        at = P(2.2, -0.70, 1.30).lerp(P(3.1, -0.90, 1.00), w)
        st.camera(at + breath * 0.010, P(0.18, -0.18, 1.06).lerp(P(0.14, -0.14, 0.96), w), 50)
        st.focus((head - at).length, 1.8)

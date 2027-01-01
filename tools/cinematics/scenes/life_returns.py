"""Život se vrací – mezihra po porážce Hydry (východní brána, kamenný most a řeka u Města Funkcí, region city).

Zavřená brána, prázdný most a uvázaná loďka. Přes most doběhne posel s novinou, že Hydra je pryč – brána se otevře, dovnitř
padne ranní slunce a s dětmi vyběhne ven celé město. První a poslední záběr mají stejný pohled: nejdřív prázdno, pak život.
Slunce vychází na severovýchodě: před svítáním modro a růžovo, s poslem se objeví kotouč, od brány dál je zlaté ráno.

   0,0– 6,8  PRÁZDNO: z výšky nad předmostím dolů k řece. Zavřená brána, prázdný most, mlha, na břehu sedí převozník.
   6,8–11,6  PŘEVOZNÍK: hledí do vody, vzdychne; pak zvedne hlavu, protože na mostě něco zaslechl.
  11,6–16,2  POSEL: z mostu proti vycházejícímu slunci. Přeběhne celý most k nám a mává; proběhne kolem kamery.
  16,2–21,2  NOVINA: u brány popadá dech a pak ji vykřikne oběma strážným (stojí proti sobě).
  21,2–25,0  STRÁŽNÍ: překvapení, pohled jeden na druhého, úsměv. Za nimi uprostřed brána; mříž vyjede do klenby.
  25,0–27,6  VRATA ZEVNITŘ: za zády tří dětí, křídla se začnou rozevírat a mezi nimi se objeví světlo.
  27,6–33,2  TVÁŘE: z průchodu, křídla se rozevírají v popředí a pouštějí k dětem pruh ranního světla; podívají se na sebe,
             zazáří a vyrazí.
  33,2–37,8  VEN: kamera couvá po cestě před dětmi, za nimi vycházejí lidé z města.
  37,8–41,2  OKENICE: od pultu podél stánku; trhovkyně zvedá okenici, za ní most, na který doběhly děti.
  41,2–44,4  TRH: obchodník přinese bednu a složí ji, oba zvednou oči k dupotu z mostu.
  44,4–49,0  BIDLO: převozník se odráží ode dna, loďka vyjíždí po proudu k mostu (bidlo na odvrácené straně).
  49,0–51,8  DĚTI NA MOSTĚ: přes ramena dětí u parapetu dolů na loďku, děti mávají.
  51,8–55,0  POZDRAV: protizáběr z výšky parapetu na převozníka: pustí bidlo, zakloní hlavu a mává zpátky.
  55,0–63,0  ŽIVOT: pohled z prvního záběru, teď plný lidí, loďka pluje k mostu, kamera stoupá do nadhledu.

Geometrie z mapy (sonda): průchod brány je 1 m široký (y −197…−196) u x 134–135, volný od dlažby po tyče mříže, které visí
pod klenbou (z 74,0–74,9) na vnější straně – `open_gate` je vyjme do vlastního objektu a film je zvedne; parapet mostu je 0,75 m vysoký na
side 2,1–2,3 m od osy, voda od side 2,4; u (140, −196,5) stojí lucerna, proto se cíle pohledu na cestě nepočítají z `on()`.
Světlo za branou: nízké slunce průchodem fyzicky nedosáhne a EEVEE nestíní překážkami za kamerou, proto pruh světla dělá
reflektor za vraty (`sunbeam`), který stíní křídla v popředí, a venek za vraty svítí plochou `morning_glow` (viz DARK).
Lint (--dry): zbývá jen „klouzání“ nohou běžců na svahu mostu (noha stojí v xy, výšku bere z těla) a hlavy davu u okrajů.
Chybí: rychlý náhled celého filmu (vyrábí hlavní agent) a jeho prohlídka v pohybu.
"""
from __future__ import annotations

import math
from functools import lru_cache
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand
from film.touch import Spot, basis, hold, wrap
from film.world import Location
from scenes import _lide
from scenes._logo import Clouds

V = kit.Vector
M = kit.Matrix

META = {
    "id": "life_returns", "duration": 63.0, "order": 230,
    "title": {"cs": "Život se vrací", "en": "Life Returns"},
    "trigger": "boss_defeated:hydra",
    "locations": [("city", 152, 192, 60)],
    "captions": [
        (1.0, 6.6, "Kvůli Hydře se cestě k Bažině Polí každý vyhýbal.",
         "Because of the Hydra, everyone kept away from the road to the Swamp of Arrays."),
        (19.0, 22.2, "Posel: Hydra je pryč!", "Messenger: The Hydra is gone!"),
        (22.6, 25.9, "Strážný: Tak otevřeme bránu!", "Guard: Then let us open the gate!"),
        (56.4, 61.4, "Cesta k Bažině Polí je zase volná.", "The road to the Swamp of Arrays is open again."),
    ],
    "sound": {"music": {"file": "village.ogg", "gain": 0.4, "fade_in": 1.5, "fade_out": 1.6}},
}

#: Začátky záběrů.
EMPTY, WAIT, RUN, NEWS, GUARDS, DOORS, FACES, OUT, FLAP, MARKET, PUNT, WAVE, HELLO, LIFE = SHOTS = (
    0.0, 6.8, 11.6, 16.2, 21.2, 25.0, 27.6, 33.2, 37.8, 41.2, 44.4, 49.0, 51.8, 55.0)
END = META["duration"]
GRILLE = GUARDS + 1.7                                             # mříž začne vyjíždět do klenby
PUSH = 26.7                                                       # vrata se pohnou
GLOW = 29.2                                                       # slunce dojelo dětem do tváří: podívají se na sebe a zazáří
BRIDGE_E, BRIDGE_W = V((156.34, -194.93)), V((144.66, -198.07))   # osa kamenného mostu z mapy
WATER = 70.94
DOOR_X, DOOR_Z = 134.1, 72.0                                      # kde v průchodu brány visí křídla
STALL_N, STALL_S = (157.6, -193.45), (158.4, -198.95)
FLAP_UP = 38.7                                                    # okenice se začne zvedat
STAGE = None


# ---- země ----------------------------------------------------------------------------------------------------
def ground(x: float, y: float) -> float:
    """Výška země z mapy; paprsek začíná pod klenbou brány, aby průchod nebyl střecha věže."""
    return _ground(round(x, 2), round(y, 2))


@lru_cache(maxsize=None)
def _ground(x: float, y: float) -> float:
    z = 74.7
    for _ in range(8):
        hit, at, _n, _i, obj, _m = STAGE.scene.ray_cast(STAGE.graph, V((x, y, z)), V((0, 0, -1)))
        if not hit:
            break
        if obj.name.startswith("FILMWORLD"):
            return at.z
        z = at.z - 0.01
    return 71.3


def on(x: float, y: float, up: float = 0.0) -> V:
    return V((x, y, ground(x, y) + up))


def deck(along: float, side: float = 0.0, up: float = 0.0) -> V:
    """Bod na mostě: along 0 = východní konec, 1 = západní; side = metry od osy k severu."""
    way = (BRIDGE_E - BRIDGE_W).normalized()
    at = BRIDGE_E.lerp(BRIDGE_W, along) + V((-way.y, way.x)) * side
    return on(at.x, at.y, up)


def road_z(x: float) -> float:
    """Výška cesty od brány k mostu bez lucerny u (140, −196,5): přímka mezi změřenými konci."""
    return 71.89 - 0.057 * clamp(x - 134.0, 0.0, 10.5)


def road(*points, step: float = 0.7) -> list:
    """Trasa po zemi: mezi body doplní mezikroky, aby postava kopírovala hřbet mostu."""
    out = []
    for a, b in zip(points, points[1:]):
        a, b = V(a[:2]), V(b[:2])
        n = max(1, round((b - a).length / step))
        out += [a.lerp(b, k / n) for k in range(n)]
    out.append(V(points[-1][:2]))
    return [on(p.x, p.y) for p in out[1:]]


# ---- věci ----------------------------------------------------------------------------------------------------
def open_gate(place):
    """Průchozí brána: tyče mříže zavěšené pod klenbou vyjme ze sítě místa do vlastního objektu (postup z boss_archivist.py),
    aby mohly vyjet nahoru; otvor pod nimi je ve hře volný, žádná výplň se nemaže."""
    world = next(o for o in place.objects if o.type == "MESH" and o.name.startswith("FILMWORLD"))
    grille = world.copy()
    grille.data = world.data.copy()
    grille.name = "mriz"
    for collection in world.users_collection:
        collection.objects.link(grille)
    m, mesh = np.array(world.matrix_world), world.data
    co = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    bars = np.all((co > (134.86, -196.97, 73.9)) & (co < (135.04, -196.03, 75.0)), axis=1)
    for obj, keep_bars in ((world, False), (grille, True)):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        doomed = [f for f in bm.faces if all(bars[v.index] for v in f.verts) != keep_bars]
        bmesh.ops.delete(bm, geom=doomed, context="FACES")
        bm.to_mesh(obj.data)
        bm.free()
    return grille, grille.matrix_world.copy()


def sunbeam(st):
    """Ranní slunce průchodem: skutečné slunce (12° nad obzorem) dovnitř nedosáhne – na východě ho clonily kopce a maska
    stínu navíc chytá jasnou oblohu, takže by osvítilo celou ulici. Pruh světla přes děti dělá úzký reflektor těsně za
    vraty: průchod a otevírající se křídla ho ořezávají, s otevíráním se rozšiřuje."""
    data = bpy.data.lights.new("sunbeam", "SPOT")
    data.color, data.energy, data.spot_size, data.spot_blend = (1.0, 0.74, 0.46), 0.0, math.radians(20), 0.3
    data.shadow_soft_size, data.specular_factor = 0.06, 0.0             # lesklá složka patří masce stínu slunce
    obj = bpy.data.objects.new("sunbeam", data)
    obj.location = (139.0, -196.5, 73.45)                                # těsně před kandelábrem (x 139,5), ať nestíní
    obj.rotation_euler = (V((130.5, -196.6, 72.75)) - V(obj.location)).to_track_quat("-Z", "Y").to_euler()
    st.scene.collection.objects.link(obj)
    return obj


def morning_glow(st):
    """Jas rána za vraty: svítící plocha kus za bránou, kterou je otevřeným průchodem vidět (jako „vecer“ u Archiváře).
    Nestíní, aby reflektoru nepřekážela; svítí jen v záběrech zevnitř."""
    w, h = 1.8, 2.5
    mesh = bpy.data.meshes.new("rano")
    mesh.from_pydata([(0, -w / 2, 0), (0, w / 2, 0), (0, w / 2, h), (0, -w / 2, h)], [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("FilmRano")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    shine, out = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
    shine.inputs["Color"].default_value, shine.inputs["Strength"].default_value = (1.0, 0.80, 0.52, 1.0), 1.6
    links.new(shine.outputs[0], out.inputs["Surface"])
    return st.add("rano", mesh, mat, (137.9, -196.5, 71.9), shadow=False)


def group(st, name: str):
    root = bpy.data.objects.new(name, None)
    st.scene.collection.objects.link(root)
    return root


class Wing:
    """Dřevěné křídlo na čepu: prkna a dva kované pásy. Místní +x míří od pantu, angle = natočení dovnitř města."""

    def __init__(self, st, hinge, width: float, height: float, sign: float, planks: int = 3) -> None:
        self.hinge, self.sign, self.angle = V(hinge), sign, 0.0
        self.root = group(st, "kridlo")
        w = width / planks
        for k in range(planks):
            st.box((w * 0.95, 0.06, height), ((k + 0.5) * w, 0, 0), ("umber", "bark", "umber")[k % 3]).parent = self.root
        for z in (0.16, 0.78):
            st.box((width * 0.96, 0.09, 0.10), (width / 2, 0, height * z), "slate").parent = self.root

    def pose(self) -> M:
        base = 90.0 if self.sign > 0 else 270.0
        return M.Translation(self.hinge) @ M.Rotation(math.radians(base + self.sign * self.angle), 4, "Z")

    def spot(self, far: float, high: float) -> Spot:
        """Dlaň na venkovní (východní) straně křídla."""
        side = -self.sign
        return Spot((far, side * 0.045, high), (0, side, 0), (0, 0, 1), base=self.pose)


class Flap:
    """Okenice stánku zavěšená nahoře: angle 0 = zavřená, 90 = vodorovně pod stříškou."""

    def __init__(self, st, hinge, width: float, height: float) -> None:
        self.hinge, self.angle, self.width = V(hinge), 0.0, width
        self.root = group(st, "okenice")
        for k in range(6):
            st.box((width / 6 * 0.96, 0.04, height), ((k - 2.5) * width / 6, 0, -height), ("clay", "bark")[k % 2]).parent = self.root
        for z in (0.2, 0.75):
            st.box((width, 0.07, 0.07), (0, 0, -height * z), "umber").parent = self.root

    def pose(self) -> M:
        return M.Translation(self.hinge) @ M.Rotation(math.radians(-self.angle), 4, "X")


class Ferry:
    """Loďka ze hry s převozníkem: stojí u západního břehu nad mostem, odrazí se a pluje po proudu k oblouku mostu.

    Místní osy: +y příď, +x pravobok; loďka je otočená přídí na jih, převozník stojí na zádi (sever) a bidlo drží na levoboku
    (světový východ), aby je kamera od jihozápadu neměla před jeho tváří. Bidlo je při odrazu zapřené o jedno místo na dně."""

    PERIOD, STROKE = 3.0, 0.56                                    # perioda odrazu a jaký díl z ní se tlačí
    LENGTH, HOLD = 3.1, 1.8                                       # délka bidla a kde (od spodku) ho drží ruce
    START = PUNT - 0.35
    LET_GO = WAVE - 0.45                                          # pustí bidlo a nechá loď plout
    STOP = LET_GO - START

    def __init__(self, st) -> None:
        self.boat = st.model("boat_row_0", (0, 0, WATER))
        self.pole = group(st, "bidlo")
        st.box((0.045, 0.045, self.LENGTH), (0, 0, -self.HOLD), "tan").parent = self.pole
        self.grips = []
        self.update(0.0)

    def way(self, t: float) -> float:
        """Kolik metrů už loďka ujela: při odrazech zrychluje a zpomaluje, po puštění bidla dojíždí."""
        u, w = max(0.0, t - self.START), math.tau / self.PERIOD
        push = min(u, self.STOP)
        d = ramp(u, 0, 1.2) * (0.46 * push - 0.16 / w * (math.cos(w * push - 0.5) - math.cos(0.5)))
        if u > self.STOP:
            d += 1.5 * (1 - math.exp(-(u - self.STOP) / 3.2))
        return d

    def at(self, t: float) -> V:
        d = self.way(t)
        return V((146.7 + 2.2 * ramp(d, 0.0, 6.0), -188.6 - d, WATER))

    def matrix(self, t: float | None = None) -> M:
        t = self.t if t is None else t
        at, d, r = self.at(t), self.way(t), math.radians
        at.z += 0.018 * math.sin(t * 1.4)
        turn = 180.0 + 6.0 * ramp(d, 0.2, 1.8) * (1 - ramp(d, 2.2, 4.8))
        roll = 1.4 * math.sin(t * 1.25) + 1.2 * ramp(t, self.START, self.START + 1.5) * math.sin(t * 2.1)
        return (M.Translation(at) @ M.Rotation(r(turn), 4, "Z") @ M.Rotation(r(roll), 4, "Y")
                @ M.Rotation(r(0.7 * math.sin(t + 1)), 4, "X"))

    def seat(self, x: float, y: float, z: float = 0.17) -> V:
        return self.matrix() @ V((x, y, z))

    def _stroke(self, count: int, time: float, fwd):
        """Odraz číslo count: pata bidla na dně a směr bidla vzhůru, když jsou ruce u převozníka v čase time."""
        foot = self.matrix(self.START + count * self.PERIOD) @ V((-0.80, -1.24, 0))
        foot.z = WATER - 0.62
        gap = self.matrix(time) @ V((-0.44, -1.02, 0)) - foot
        back = clamp(gap.dot(fwd) / self.HOLD, -0.2, 0.75)
        side = clamp((gap - fwd * gap.dot(fwd)).x / self.HOLD, -0.3, 0.3)
        flat = fwd * back + V((side, 0, 0))
        return foot, V((flat.x, flat.y, math.sqrt(max(0.05, 1 - flat.x ** 2 - flat.y ** 2))))

    def _pole(self, t: float) -> M:
        m = self.matrix(t)
        fwd = (m.to_3x3() @ V((0, 1, 0))).normalized()
        if t >= self.LET_GO:                                      # bidlo odloží podél boku (0,7 s), loď pluje sama
            foot, top = m @ V((-0.40, 0.30, 0.12)), m @ V((-0.42, -1.40, 0.95))
            w = ramp(t, self.LET_GO, self.LET_GO + 0.7, "inout")
            if w < 1.0:
                last = self._pole(self.LET_GO - 1e-3)
                f0, t0 = m @ (self.matrix(self.LET_GO - 1e-3).inverted() @ (last @ V((0, 0, -self.HOLD)))), m @ (self.matrix(self.LET_GO - 1e-3).inverted() @ last.translation)
                foot, top = f0.lerp(foot, w), t0.lerp(top, w)
            return basis(fwd, (top - foot).normalized(), top)
        u = max(0.0, t - self.START) / self.PERIOD
        n, p = math.floor(u), u - math.floor(u)
        if p < self.STROKE:
            foot, axis = self._stroke(n, t, fwd)
        else:                                                     # vytáhne je a přenese dopředu
            w = ease((p - self.STROKE) / (1 - self.STROKE), "inout")
            end, again = self.START + (n + self.STROKE) * self.PERIOD, self.START + (n + 1) * self.PERIOD
            (f0, a0), (f1, a1) = self._stroke(n, end, fwd), self._stroke(n + 1, again, fwd)
            f0, f1 = m @ (self.matrix(end).inverted() @ f0), m @ (self.matrix(again).inverted() @ f1)
            foot, axis = f0.lerp(f1, w), a0.lerp(a1, w).normalized()
            foot.z += 0.42 * math.sin(math.pi * w)
        return basis(fwd, axis, foot + axis * self.HOLD)

    def update(self, t: float) -> None:
        self.t = t
        self.held = self._pole(t)
        self.boat.matrix_world, self.pole.matrix_world = self.matrix(t), self.held

    def board(self, man, now: float) -> None:
        """Převozník stojí na zádi a oběma rukama drží bidlo."""
        man.at(self.seat(0.0, -1.42), -90)
        man.ride(self.matrix)
        rail = Spot((0, 0, 0), (0, 0, 1), base=lambda: self.held)
        self.grips = [hold(man, which, rail, wrap((0, 0, z), (0, 0, 1 if which == "b" else -1), (0, 1, 0), .024), now)
                      for which, z in (("b", .10), ("a", -.16))]


class Cargo(_lide.Load):
    """Bedna v náručí, kterou nosič v čase down položí před sebe na zem."""

    def __init__(self, st, actor, spot, down: float, scale: float = 0.5) -> None:
        super().__init__(st, actor, "crate", scale, 0.0)
        self.spot, self.down = V(spot), down

    def tick(self, stage) -> None:
        super().tick(stage)
        w = ramp(stage.time, self.down + 0.15, self.down + 0.75)
        if w > 0 and not self.obj.hide_render:
            m = self.obj.matrix_world.copy()
            m.translation = m.translation.lerp(self.spot, w)
            self.obj.matrix_world = m


class SunDisc:
    """Ranní slunce: hranatý kotouč daleko za krajinou, vždycky tímtéž směrem, a kolem něj měkká záře."""

    FAR = 420.0
    RINGS = ((1.0, 20, (1.0, 0.66, 0.26), 0.0), (0.86, 18, (1.0, 0.80, 0.42), 0.003), (0.62, 14, (1.0, 0.90, 0.62), 0.006))

    def __init__(self, st, azimuth: float, height: float, radius: float) -> None:
        a, h = math.radians(azimuth), math.radians(height)
        self.way = V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
        self.radius, self.visible = radius, False
        verts, faces = [], []
        for r, n, _tone, z in self.RINGS:
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts += [(r * math.cos(k * math.tau / n), r * math.sin(k * math.tau / n), z) for k in range(n)]
        mesh = bpy.data.meshes.new("slunce")
        mesh.from_pydata(verts, [], faces)
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        for poly, ring in zip(mesh.polygons, self.RINGS):
            for loop in poly.loop_indices:
                layer.data[loop].color = (*ring[2], 1.0)
        mat = bpy.data.materials.new("FilmSun")                   # svítí samo, mlha na něj nesahá
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        self.obj = st.add("slunce", mesh, mat, shadow=False)
        self.halo = fx.Glow(st, (0, 0, 0), "peach", 1.0, 0.0)
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.obj.hide_render = not self.visible
        eye = st.cam.matrix_world.translation
        size = self.FAR * math.tan(math.radians(self.radius))
        face = (-self.way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.obj.matrix_world = M.Translation(eye + self.way * self.FAR) @ face @ M.Scale(size, 4)
        self.halo.at = eye + self.way * (self.FAR - 6)
        self.halo.size, self.halo.power = size * 3.4, 0.34 if self.visible else 0.0


# ---- stavba ---------------------------------------------------------------------------------------------------
def build(st: kit.Stage) -> None:
    global STAGE
    STAGE = st
    st.place = place = Location(st, "city", (152, 192), 60, max_lamps=6)
    st.graph = bpy.context.evaluated_depsgraph_get()
    _ground.cache_clear()
    _lide.kraj = SimpleNamespace(spot=lambda x, y, up=0.0: on(x, y, up))      # výjevy lidí stojí na zemi tohoto místa
    st.life = nature.alive(st, place, "day", center=V((150.0, -194.0, 71.6)), radius=34.0, clouds=False, leaves=False,
                           water=False, motes=False, seed=3)
    st.disc = SunDisc(st, 40, 13.5, 4.2)
    sky = []
    for i in range(26):
        a, far = math.tau * (i + 0.6 * rand(i, 3)) / 26, 170 + 90 * rand(i, 4)
        sky.append((150 + far * math.cos(a), -196 + far * math.sin(a), 96 + 34 * rand(i, 5), 26 + 22 * rand(i, 6)))
    st.clouds = Clouds(st, sky, drift=(0.5, 0.2), seed=4)
    st.mist = vfx.GroundFog(st, (149.0, -193.0, WATER), (16, 46, 1.0), 60, color=(0.60, 0.60, 0.74), density=0.34, size=0.5,
                            wind=(-0.10, 0.22, 0.0), ground=WATER, seed=4)
    st.spans = {}
    st.grille, st.grille_home = open_gate(place)
    st.beam, st.glow = sunbeam(st), morning_glow(st)
    things(st)
    main_cast(st)
    crowd(st)


def things(st) -> None:
    st.wings = [Wing(st, (DOOR_X, -196.985, DOOR_Z), 0.482, 2.8, 1.0), Wing(st, (DOOR_X, -196.015, DOOR_Z), 0.482, 2.8, -1.0)]
    st.model("market_stall_0", on(*STALL_N), 0)
    st.model("market_stall_1", on(*STALL_S), 180)
    st.flap = Flap(st, on(*STALL_N) + V((0, -0.60, 1.74)), 1.56, 0.84)
    st.model("crate", on(159.9, -198.5), 14, 0.62)
    st.model("crate", on(144.55, -188.3), 8, 0.56)
    st.ferry = Ferry(st)


def main_cast(st) -> None:
    ferryman(st)
    heralds(st)
    children(st)
    market(st)


def ferryman(st) -> None:
    """Sedí na bedně u uvázané loďky, od záběru s bidlem stojí na zádi."""
    st.sailor = a = Actor(st, "town_sailor", seed=4)
    box = on(144.55, -188.3)
    a.do(0, "place", box + V((0.36, -0.10, 0)), -28)
    a.do(0.02, "sit", seat=box + V((0.06, -0.02, 0.43)), length=0.1)
    a.do(0, "pose", staff=None, lean=15, nod=-0.35, blend=0.05)
    a.do(0, "expression", eyes="half", mouth="frown", brows=(0.1, -0.5))
    a.do(0, "watch", V((147.2, -190.6, 70.9)))
    a.do(WAIT + 1.0, "shrug", length=1.9)                                                     # nadechne se a vzdychne
    a.do(WAIT + 3.1, "watch", V((156.0, -195.2, 73.2)))                                       # co to slyším?
    a.do(WAIT + 3.2, "gasp", length=1.3)                                                      # (pose po sit škube hlavou, proto jen gesto)
    a.do(WAIT + 3.1, "expression", eyes="wide", mouth="o", brows=(0.8, -0.2))
    a.do(PUNT - 1.0, "expression", eyes="open", mouth="smile", brows=(0.3, 0.0))
    st.spans[a] = ((EMPTY, RUN), (PUNT - 0.45, END))                                         # nalodění proběhne mimo obraz


def heralds(st) -> None:
    """Posel a dva strážní: a otevírá, b drží kopí."""
    st.messenger = m = Actor(st, "npc_messenger", seed=12)
    st.guard_a, st.guard_b = a, b = Actor(st, "npc_guard", seed=31), Actor(st, "npc_guard", seed=36)
    m.do(0, "place", on(157.6, -194.7), 195)
    m.do(0, "pose", staff=None)
    m.do(RUN - 1.7, "run_to", road((157.6, -194.7), deck(0.0, -0.3), deck(1.0, 0.35), (143.4, -198.2), (140.6, -197.6),
                                   (138.75, -197.15)), speed=2.6, then=166)
    m.do(RUN - 0.5, "expression", eyes="open", mouth="open", brows=(0.6, -0.3))
    m.do(RUN + 1.4, "wave", length=1.8)
    m.do(RUN + 3.3, "wave", length=1.8)
    m.do(NEWS + 1.3, "watch", b)
    m.do(NEWS + 1.4, "pose", staff=None, lean=30, nod=-0.2, crouch=0.22, arm_a=(38, 34, 8), arm_b=(38, 34, 8), blend=0.4)   # popadá dech
    m.do(NEWS + 2.4, "pose", staff=None, lean=0, blend=0.4)
    m.do(NEWS + 2.4, "expression", eyes="wide", mouth="grin", brows=(0.9, 0.0))
    m.do(NEWS + 2.6, "cheer")
    m.do(NEWS + 2.9, "talk", length=2.6, strength=1.3)
    m.do(GUARDS + 0.2, "watch", a)
    m.do(DOORS + 5, "turn_to", 60)
    m.do(OUT + 0.4, "watch", V((142.0, -197.6, 72.4)))
    m.do(OUT + 0.6, "laugh", length=2.6)
    m.do(LIFE - 1, "place", on(139.0, -199.0), 120)
    m.do(LIFE - 0.9, "watch", b)
    m.do(LIFE + 0.4, "talk", length=2.8)
    m.do(LIFE + 4.0, "laugh")
    st.spans[m] = ((RUN - 0.6, FACES), (OUT, FLAP), (LIFE, END))                             # skrytá loutka nehraje: rozběh začne mimo obraz

    a.do(0, "place", on(136.9, -195.15), 0)
    a.do(0, "pose", staff=None)
    b.do(0, "place", on(136.5, -197.75), 4)
    for g in (a, b):
        g.do(0, "expression", eyes="half", mouth="neutral")
        g.do(NEWS - 1.5, "expression", eyes="open", brows=(0.4, 0.0))
        g.do(NEWS - 1.5, "watch", m)
        g.do(NEWS - 0.6, "turn_to", m)
        g.do(NEWS + 3.3, "expression", eyes="wide", mouth="o", brows=(0.9, -0.3))
    b.do(NEWS + 3.4, "gasp", length=1.5)
    a.do(GUARDS + 0.55, "watch", b)
    b.do(GUARDS + 0.8, "watch", a)
    a.do(GUARDS + 0.9, "expression", eyes="open", mouth="smile", brows=(0.5, 0.0))
    b.do(GUARDS + 1.3, "expression", eyes="happy", mouth="grin", brows=(0.4, 0.0))
    a.do(GUARDS + 1.3, "talk", length=1.7, strength=1.2)
    b.do(GUARDS + 2.6, "nod", length=0.9)
    a.do(GUARDS + 3.0, "watch", V((134.3, -196.5, 73.4)))
    a.do(GUARDS + 3.0, "walk_to", road((136.9, -195.15), (136.0, -196.2), (134.80, -196.5)), speed=1.15, then=180)
    # Zatlačí a hned ustoupí stranou ven z průchodu (křídla dojedou setrvačností): v záběru od vrat by jinak stál před
    # kamerou a jeho stín by ležel v pruhu světla.
    for hand, wing in zip("ab", st.wings):
        a.do(PUSH - 0.75, "reach", wing.spot(0.27, 0.92), hand=hand, length=1.2, attack=0.5, release=0.35)
    a.do(PUSH - 0.35, "pose", staff=None, lean=17, crouch=0.14, blend=0.4)
    a.do(PUSH + 0.3, "pose", staff=None, lean=0, blend=0.5)
    a.do(PUSH + 0.3, "watch", None)                                                           # hlava jde s tělem, žádný skok na konci chůze
    a.do(PUSH + 0.35, "walk_to", road((134.80, -196.5), (135.5, -197.25), (135.95, -197.8)), speed=1.3, then=160, prepare=False)
    a.do(GLOW + 0.6, "cheer", length=1.6)
    a.do(OUT - 0.02, "place", on(136.75, -195.3), -40)                                        # přemístění schované do střihu
    m.do(OUT - 0.02, "place", on(138.3, -195.1), -35)                                         # vedle strážného, ne u kamery
    b.do(DOORS + 1, "turn_to", 20)
    b.do(OUT + 0.1, "watch", V((140.0, -197.4, 72.6)))
    b.do(OUT + 0.9, "laugh", length=2.6)
    a.do(LIFE - 0.5, "watch", V((141.0, -197.0, 72.6)))
    a.do(LIFE + 1.4, "nod")
    b.do(LIFE - 0.9, "place", on(138.0, -197.95), -50)
    b.do(LIFE - 0.8, "watch", m)
    b.do(LIFE + 0.6, "listen", m, length=2.6)
    b.do(LIFE + 3.4, "talk", length=2.2)
    st.spans[a] = ((EMPTY, FLAP), (LIFE, END))
    st.spans[b] = ((EMPTY, DOORS), (OUT, FLAP), (LIFE, END))


def children(st) -> None:
    """Čekají za vraty, vyběhnou, přeběhnou most, mávají přes zábradlí a doběhnou ke stánku."""
    st.kids = [Actor(st, "child", seed=41, scale=0.92), Actor(st, "town_maid", seed=22, scale=0.70), Actor(st, "town_woman", seed=47, scale=0.66)]
    homes = ((130.9, -196.25), (130.55, -197.45), (131.55, -196.8))                     # z průchodu nesmí stát v zákrytu
    rails = (0.40, 0.475, 0.55)                                   # kde u severního parapetu stojí (podíl délky mostu)
    RAIL = 1.8                                                    # metry od osy: ruce na parapetu (2,1 m)
    for i, kid in enumerate(st.kids):
        go = OUT - 1.02 + (0.36, 0.72, 0.0)[i]
        lane = (0.35, -0.45, 0.0)[i]
        kid.do(0, "place", on(*homes[i]), (4, 8, -3)[i])
        kid.do(0, "pose", staff=None)
        kid.do(0, "expression", eyes="open", mouth="frown", brows=(0.3, -0.5))
        kid.do(DOORS + 0.2 + 0.1 * i, "watch", V((134.1, -196.5, 73.0)))
        kid.do(PUSH + 0.3 + 0.18 * i, "expression", eyes="wide", mouth="o", brows=(0.9, -0.2))
        kid.do(PUSH + 0.9 + 0.2 * i, "step", (-0.22, 0.0))                                   # o krok couvne před světlem
        kid.do(GLOW - 0.7 + 0.2 * i, "watch", st.kids[(i + 1) % 3])                           # podívají se na sebe
        kid.do(GLOW + 0.25 * i, "expression", eyes="happy", mouth="grin", brows=(0.8, 0.0))      # a zazáří
        kid.do(GLOW + 0.1 + 0.25 * i, ("laugh", "cheer", "laugh")[i], length=1.4)
        kid.do(GLOW + 1.7 + 0.1 * i, "watch", V((136.0, -196.5, 73.0)))                           # ven!
        kid.do(go, "run_to", road(homes[i], (133.1, -196.5), (135.9, -196.5), (138.6, -197.35 + 0.5 * lane), (144.4, -198.0 + lane),
                                  deck(0.75, lane), deck(rails[i] + 0.06, lane)), speed=(2.45, 2.4, 2.55)[i])   # kdo vyběhl dřív, je rychlejší: nepředbíhají se
        kid.do(OUT + 0.4, "expression", eyes="happy", mouth="grin")
        kid.do(MARKET + 0.3 + 0.3 * i, "walk_to", road(deck(rails[i] + 0.06, lane), deck(rails[i], RAIL)), speed=1.3, then=112)   # k parapetu
        kid.do(MARKET + 1.2 + 0.2 * i, "watch", V((146.8, -189.2, 72.3)))                                              # loďka pod nimi
        kid.do(PUNT + 1.0, "watch", st.sailor)
        kid.do(WAVE + (0.15, 0.75, 0.4)[i], "wave", length=2.3)
        kid.do(WAVE + (3.0, 3.3, 2.7)[i], ("wave", "cheer", "wave")[i], length=(2.2, 1.7, 2.5)[i])
        # ke stánku vybíhá první to nejblíž trhu, každé jinou stopou a na jiné místo: neběží v sobě ani kolem stojícího
        kid.do(LIFE + (0.2, 1.0, 2.6)[i], "run_to", road(deck(rails[i], RAIL), deck(0.02, (-0.35, 0.3, -0.6)[i]), ((157.0, -194.95), (156.25, -194.75), (157.7, -195.45))[i]),
               speed=2.3, then=(120, 70, 130)[i])
        st.spans[kid] = ((DOORS, END),)
    st.kids[2].do(LIFE + 0.1, "wave", length=2.4)


def market(st) -> None:
    st.vendor = v = Actor(st, "town_woman", seed=12)
    v.do(0, "place", on(156.5, -194.8), 10)
    v.do(0, "pose", staff=None)
    v.do(FLAP + 1.5, "expression", eyes="happy", mouth="smile")
    v.do(FLAP + 2.3, "watch", V((151.0, -195.4, 73.2)))
    v.do(MARKET + 0.3, "watch", V((150.3, -194.0, 73.3)))
    v.do(MARKET - 0.02, "place", on(156.5, -194.8), 200)                                      # otočka k mostu schovaná do střihu (turn_to škubal hlavou)
    v.do(MARKET + 1.6, "wave", length=1.9)
    v.do(LIFE - 1, "place", on(156.5, -194.2), -20)
    v.do(LIFE + 3.2, "talk", length=2.5)
    st.spans[v] = ((FLAP, PUNT), (LIFE, END))
    st.merchant = k = Actor(st, "npc_merchant", seed=6)
    down = MARKET + 0.95
    k.do(0, "place", on(159.6, -196.6), 200)
    k.do(0, "pose", staff=None, **_lide.CARRY)
    k.do(MARKET - 0.9, "walk_to", road((159.6, -196.6), (157.95, -197.25)), speed=0.95, then=220)
    k.do(down, "pose", staff=None, arm_a=(48, 30, 4), arm_b=(48, 30, 4), lean=30, crouch=0.75, blend=0.35)
    k.do(down + 0.95, "pose", staff=None, lean=-4, blend=0.4)
    k.do(down + 0.9, "watch", V((150.3, -194.0, 73.3)))
    k.do(down + 1.0, "expression", eyes="happy", mouth="smile")
    k.do(down + 1.0, "turn_to", 170)
    k.do(LIFE - 1, "place", on(158.0, -197.6), 110)
    k.do(LIFE + 0.8, "talk", length=2.4)
    st.cargo = Cargo(st, k, on(157.35, -197.75), down)
    st.spans[k] = ((MARKET, PUNT), (LIFE, END))


def crowd(st) -> None:
    """Lidé z města: čekají za vraty, vyjdou za dětmi a v posledním záběru chodí přes most oběma směry."""
    c = st.crowd = _lide.Crowd(st)

    def walker(name, start, end, seed, route, speed, go=0.5, carry=None):
        first, then = V(route[0][:2]), V(route[1][:2]) - V(route[0][:2])
        one = c.add(name, start, end, tuple(first), math.degrees(math.atan2(then.y, then.x)), seed=seed)
        if carry:
            one.carry(*carry)
        return one.walk(start - go, road(*route), speed)
    crate, barrel = ("crate", 0.42), ("barrel", 0.44)
    # uvnitř za vraty (vidět zepředu, když světlo dopadne na děti)
    c.add("town_porter", DOORS, OUT, (132.1, -198.75), 10, seed=31).carry(*crate)
    c.add("npc_baker", DOORS, OUT, (132.0, -195.4), -15, seed=33).do(PUSH + 1.2, "gasp").do(GLOW + 0.4, "cheer")
    # ven za dětmi
    out = ((131.2, -196.6), (133.1, -196.5), (135.9, -196.5), (138.8, -197.4), (144.4, -198.2))
    walker("npc_baker", OUT, FLAP, 33, ((130.3, -196.15), *out[1:]), 1.45, 0.1)          # stranou od dráhy dětí
    walker("town_porter", OUT, FLAP, 31, ((129.6, -196.8), *out), 1.3, 0.2, crate)
    # na trhu a na mostě
    walker("town_porter", FLAP, MARKET, 31, (deck(0.98, -0.9), deck(0.4, -0.9)), 1.1, 0.5, crate)
    walker("npc_baker", MARKET, PUNT, 33, ((160.8, -195.6), (158.4, -196.0), (157.2, -195.6)), 0.95, 0.4)
    walker("town_farmer", PUNT, HELLO, 41, (deck(0.1, -0.6), deck(0.95, -0.6)), 0.95, 0.6, barrel)
    # závěr: provoz oběma směry
    a, b = LIFE, END + 1
    walker("town_porter", a, b, 31, (deck(0.82, -0.9), deck(-0.02, -0.7), (160.6, -196.4)), 1.05, 0.6, crate)
    walker("town_farmer", a, b, 41, ((160.9, -195.7), deck(0.0, 0.4), deck(0.85, 0.6)), 1.05, 0.8, barrel)
    walker("town_old", a, b, 52, ((136.3, -195.9), (138.8, -197.2), (144.2, -198.0), deck(0.75, -0.2)), 0.9, 0.4)   # mimo cestu muže z brány
    walker("town_man", a, b, 36, ((133.2, -196.5), (136.0, -196.5), (139.0, -197.3), (143.0, -197.6)), 1.0, -1.4)
    c.talk(a - 0.5, b, ("town_noble", (141.6, -194.9)), ("town_lady", (142.5, -194.3)))
    c.add("npc_baker", a, b, (159.1, -194.6), 120, seed=33).do(a + 1.8, "nod").do(a + 3.6, "laugh")


# ---- děj po snímcích --------------------------------------------------------------------------------------------
def once(st, name: str, t: float, when: float) -> bool:
    """Jednou, ve snímku, kdy film dojde do času when."""
    done = st.__dict__.setdefault("done", set())
    if t >= when and name not in done:
        done.add(name)
        return True
    return False


def shot_of(t: float) -> float:
    return max(s for s in SHOTS if s <= t + 1e-6)


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(max(1 - ramp(t, 0.0, 1.3, "sine"), ramp(t, END - 1.3, END - 0.1, "sine")))


def act(st, t: float) -> None:
    for actor, spans in st.spans.items():
        actor.visible = any(a <= t + 1e-6 < b for a, b in spans)
    st.crowd.update(t)
    st.cargo.show(st.merchant.visible)
    st.clouds.update(t)
    st.ferry.update(t)
    man = st.sailor
    if once(st, "nalodit", t, PUNT - 0.5):
        man.do(t, "stand", length=0.1)
        man.do(t, "pose", staff=None, blend=0.05)
        st.ferry.board(man, t)
    if PUNT - 0.4 <= t < Ferry.LET_GO:
        u = ((t - Ferry.START) / Ferry.PERIOD) % 1.0
        drive = math.sin(math.pi * clamp(u / Ferry.STROKE)) if u < Ferry.STROKE else 0.0
        man.set(lean=5 + 13 * drive, crouch=0.10 + 0.16 * drive)
        man.watch(st.ferry.seat(-0.3, 5.0, 0.7))
    elif t >= Ferry.LET_GO:
        man.watch(st.kids[1])
        man.set(mouth="grin" if t > HELLO else "smile", eyes="happy" if t > HELLO + 0.4 else "open")
    if once(st, "pustit", t, Ferry.LET_GO):
        for grip in st.ferry.grips:
            grip.let_go(t, 0.7)
        man.do(HELLO + 0.15, "wave", length=2.7)
        man.do(LIFE + 1.0, "wave", length=2.4)
    # mříž, vrata a okenice
    inside = DOORS - 0.02 <= t < OUT                                  # záběry zevnitř: reflektor a záře za vraty (ne dřív: plocha by stála před strážnými)
    st.beam.data.energy, st.glow.hide_render = 2400.0 if inside else 0.0, not inside
    lift = key(t, [(GRILLE, 0.0), (GRILLE + 0.3, 0.08, "in"), (GRILLE + 1.9, 1.5, "inout"), (GRILLE + 2.2, 1.6, "out")])
    st.grille.matrix_world = M.Translation((0, 0, lift)) @ st.grille_home
    swing = key(t, [(PUSH, 0.0), (PUSH + 0.5, 7.0, "in"), (PUSH + 2.5, 84.0, "inout"), (PUSH + 2.9, 88.0, "out")])
    for wing in st.wings:
        wing.angle = swing
        wing.root.matrix_world = wing.pose()
    st.flap.angle = key(t, [(FLAP_UP, 0.0), (FLAP_UP + 0.35, 7.0), (FLAP_UP + 1.35, 64.0, "inout"), (FLAP_UP + 1.75, 90.0, "out")])
    st.flap.root.matrix_world = st.flap.pose()
    if FLAP - 0.1 <= t < FLAP_UP + 1.45:
        edge = st.flap.pose() @ V((-st.flap.width / 2 - 0.03, 0.0, -0.50))
        st.vendor.set(reach_b=tuple(edge + V((0, 0.05, 0))), reach_a=tuple(edge + V((0, -0.05, -0.04))), hand_a="open", hand_b="open",
                      heels=0.8 * ramp(st.flap.angle, 20, 60))
        st.vendor.watch(edge)


# ---- světlo ------------------------------------------------------------------------------------------------------
#: Slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha (množství, od, do, barva),
#: ladění, světla postav (klíč, obrys, výplň), kontrast a hustota mlhy nad řekou.
BLUE = dict(sun=(48, 12, (0.86, 0.62, 0.66), 0.95, 0.42), shade=(0.15, 0.17, 0.30), rim=(48, 16, "salmon", 0.30),
            sky=((0.66, 0.36, 0.34), (0.27, 0.25, 0.42), (0.07, 0.11, 0.26)), fog=(0.62, 12.0, 150.0, (0.36, 0.30, 0.42)),
            grade=(0.95, 0.97, 1.05), figure=(0.9, 1.2, 1.1), contrast=(0.006, 0.80), mist=1.0)
SUNRISE = dict(sun=(40, 13.5, (1.0, 0.66, 0.38), 1.55, 1.0), shade=(0.20, 0.18, 0.30), rim=(40, 18, "peach", 0.8),
               sky=((0.98, 0.52, 0.26), (0.62, 0.42, 0.46), (0.16, 0.24, 0.48)), fog=(0.55, 14.0, 170.0, (0.74, 0.46, 0.36)),
               grade=(1.02, 0.98, 0.96), figure=(1.5, 1.5, 1.3), contrast=(0.008, 0.86), mist=0.8)
GOLD = dict(sun=(38, 19, (1.0, 0.76, 0.48), 1.7, 1.08), shade=(0.22, 0.20, 0.31), rim=(60, 22, "peach", 0.45),
            sky=((0.95, 0.66, 0.42), (0.55, 0.58, 0.66), (0.17, 0.34, 0.62)), fog=(0.45, 18.0, 190.0, (0.80, 0.60, 0.46)),
            grade=(1.02, 1.0, 0.96), figure=(1.2, 1.2, 1.1), contrast=(0.010, 0.86), mist=0.35)
#: Uvnitř za branou: ulice ještě ve stínu hradby, světlo sem nosí jen reflektor za vraty (sunbeam), záře za bránou
#: (morning_glow) a světla postav. Nízké slunce (12°) průchodem fyzicky nedosáhne (na východě ho clonily kopce), od
#: dětí ho stíní hradba. Pozor: EEVEE stín slunce nepočítá pro překážky za kamerou – v záběru od vrat k dětem (FACES)
#: by svítilo skrz hradbu, proto je tam slunce otočené za děti pod obzor: žádná viditelná plocha k němu nemíří.
DARK = dict(sun=(0.0, 12, (1.0, 0.78, 0.48), 2.6, 1.35), shade=(0.075, 0.075, 0.135), rim=(5, 20, "peach", 0.12),
            sky=((0.30, 0.26, 0.34), (0.20, 0.20, 0.32), (0.07, 0.11, 0.26)), fog=(0.45, 14.0, 120.0, (0.36, 0.30, 0.42)),
            grade=(1.0, 0.98, 1.0), figure=(0.8, 1.3, 0.8), contrast=(0.004, 0.84), mist=0.0)
MORNING = dict(sun=(36, 27, (1.0, 0.84, 0.60), 1.7, 1.08), shade=(0.24, 0.23, 0.33), rim=(60, 24, "cream", 0.35),
               sky=((0.90, 0.74, 0.55), (0.46, 0.60, 0.74), (0.15, 0.36, 0.68)), fog=(0.40, 26.0, 230.0, (0.78, 0.68, 0.58)),
               grade=(1.01, 1.0, 0.97), figure=(1.1, 1.0, 1.0), contrast=(0.012, 0.88), mist=0.15)
LOOK = {EMPTY: BLUE, WAIT: {**BLUE, "figure": (1.5, 1.6, 1.3)}, RUN: SUNRISE, NEWS: {**SUNRISE, "figure": (1.3, 1.2, 1.4)}, GUARDS: GOLD,
        DOORS: DARK, FACES: {**DARK, "sun": (180.0, -10, (1.0, 0.78, 0.48), 2.6, 1.0), "shade": (0.09, 0.09, 0.15), "figure": (0.3, 0.7, 0.3)},
        OUT: GOLD, FLAP: {**GOLD, "figure": (1.6, 1.2, 1.4)},
        MARKET: GOLD, PUNT: MORNING, WAVE: MORNING, HELLO: MORNING, LIFE: MORNING}


def light(st, t: float) -> None:
    shot = shot_of(t)
    if getattr(st, "lit", None) == shot:
        return
    st.lit, look = shot, LOOK[shot]
    st.mist.strength, st.disc.visible = look["mist"], shot == RUN
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(*look["contrast"])
    st.painted_clouds(0.3)


# ---- kamera ------------------------------------------------------------------------------------------------------
def dolly(st, t: float, a: float, b: float, at0, at1, look0, look1, fov0: float, fov1: float, hand: float = 0.012) -> V:
    """Jízda z bodu do bodu s rozjezdem a dojezdem; vrací polohu kamery."""
    w = ramp(t, a, b, "sine")
    at = V(at0).lerp(V(at1), w) + V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6)) * hand
    st.camera(at, V(look0).lerp(V(look1), w), fov0 + (fov1 - fov0) * w)
    return at


def shoot(st, t: float) -> None:
    shot, kids = shot_of(t), st.kids
    shake = V((0, 0, 0.012 * noise(t, 4)))
    st.focus(None)
    if shot == EMPTY:
        dolly(st, t, -1.5, WAIT + 0.6, (166.5, -207.0, 80.0), (158.6, -201.6, 74.3), (146.0, -192.6, 71.6), (145.6, -191.4, 71.9), 52, 48, 0.03)
    elif shot == WAIT:
        at = dolly(st, t, WAIT, RUN, (147.0, -190.9, 71.78), (146.45, -190.25, 71.95), (144.7, -188.25, 72.22), (144.75, -188.2, 72.3), 42, 38)
        st.focus((st.sailor.head_world() - at).length, 2.0)
    elif shot == RUN:
        look = V((156.0, -193.0, 73.55)).lerp(st.messenger.pos + V((0, 0, 1.25)), ramp(t, RUN + 1.2, RUN + 4.0) * 0.8)
        at = dolly(st, t, RUN, NEWS, deck(0.93, -1.3, 1.0), deck(0.97, -1.4, 1.15), look, look, 58, 54)
        st.focus(max(2.0, (st.messenger.head_world() - at).length), 4.0)
    elif shot == NEWS:
        at = dolly(st, t, NEWS, GUARDS, (139.3, -201.9, 72.9), (139.4, -201.2, 72.95), (137.7, -197.2, 72.85), (137.6, -197.2, 72.95), 54, 50)
        st.focus((st.messenger.head_world() - at).length, 3.2)
    elif shot == GUARDS:
        dolly(st, t, GUARDS, DOORS, (140.0, -194.6, 72.85), (139.6, -194.75, 72.95), (136.6, -196.5, 72.95), (136.45, -196.5, 73.05), 58, 54)
        st.focus(3.6, 3.2)
    elif shot == DOORS:
        dolly(st, t, DOORS, FACES + 0.4, (125.0, -197.1, 73.9), (125.6, -197.0, 73.85), (134.0, -196.5, 72.6), (134.0, -196.5, 72.6), 40, 39)
    elif shot == FACES:
        # Kamera stojí v průchodu za křídly vrat: ta se rozevírají v popředí a odhalují děti – a jen tak stíní pruh
        # reflektoru (EEVEE nestíní překážkami za kamerou).
        at = dolly(st, t, FACES, OUT + 0.3, (135.5, -196.3, 72.85), (135.15, -196.3, 72.85), (131.0, -197.05, 72.8), (131.0, -197.05, 72.8), 37, 35)
        st.focus((kids[1].head_world() - at).length, 8.0)
    elif shot == OUT:
        w = ease((t - OUT) / (FLAP - OUT), "sine")
        x = 139.4 + 6.4 * w
        at = V((x, -198.55 - 0.35 * w, road_z(x) + 0.72 + 0.25 * w))
        kx = clamp(kids[2].pos.x, 134.6, x - 2.2)
        lead = V((kx, -196.9 - 0.3 * w, road_z(kx) + 1.05))
        st.camera(at + shake, lead + V((-0.6, 0.1, 0)), 56)
        st.focus((kids[0].head_world() - at).length, 4.0)
    elif shot == FLAP:
        head = st.vendor.head_world()
        at = dolly(st, t, FLAP, MARKET, (160.6, -196.4, 72.5), (160.2, -196.3, 72.5), head + V((-0.2, 0.2, -0.15)), head + V((-0.2, 0.2, -0.15)), 48, 45)
        st.focus((head - at).length, 3.0)
    elif shot == MARKET:
        dolly(st, t, MARKET, PUNT, (153.3, -199.7, 73.1), (153.8, -199.5, 73.0), (157.6, -196.2, 72.3), (157.5, -196.2, 72.25), 54, 50)
    elif shot == PUNT:
        b, w = st.ferry.at(t), ramp(t, PUNT, WAVE, "sine")
        at = b + V((-2.4 + 0.3 * w, -0.9 - 0.4 * w, 0.95 + 0.1 * w))
        st.camera(at + shake, b + V((0.1, 1.4, 1.05)), 46)
        st.focus((st.sailor.head_world() - at).length, 3.2)
    elif shot == WAVE:
        man, w = st.sailor.head_world(), ramp(t, WAVE, HELLO, "sine")
        at = deck(0.33 + 0.03 * w, -1.2 + 0.2 * w, 2.2 - 0.1 * w)                                # šikmo za dětmi, nad jejich hlavami
        st.camera(at + shake, man + V((0, 0, -0.15)), 44 - 3 * w)
        st.focus((man - at).length, 4.0)
    elif shot == HELLO:
        man = st.sailor.head_world()
        w = ramp(t, HELLO, LIFE, "sine")
        at = man + V((1.0 - 0.2 * w, -3.3 + 0.4 * w, 1.9 - 0.2 * w)) + V((noise(t * 0.7, 3), noise(t * 0.6, 8), 0.6 * noise(t * 0.8, 12))) * 0.012
        st.camera(at, man + V((0, 0, -0.05)), 36)
        st.focus((man - at).length, 3.5)
    else:
        w = ramp(t, LIFE - 0.4, END + 0.6, "sine")
        at = V(path(w, [(0.0, (159.4, -202.2, 74.6)), (0.5, (164.6, -206.6, 79.0)), (1.0, (171.5, -212.5, 87.5))]))
        st.camera(at, V((147.4, -194.0, 71.9)).lerp(V((147.0, -192.0, 71.0)), w), 52 + 2 * w)

"""Vize při odemčení živlu Země – louka mezi Oltářem Sebe a řekou v prologu, teplé pozdní odpoledne.

Hráč má cítit váhu: nic se tu nehýbe rychle a všechno někde dosedne. Učeň zemi nerozkáže, položí na ni dlaň a ona odpoví.
Země nejdřív kolem něj vytlačí osm stojících kamenů (menhiry vyjedou ze země jako ze stolice), pak se z louky utrhne osm
drnů s kamennou deskou pod nimi, vznesou se a jeden po druhém dosednou na kameny jako překlady: kruh kamenných bran, a na
každé bráně dál roste tráva. Poslední překlad učeň stáhne dolů sevřenou pěstí. Nízké slunce stojí za ním nad západními kopci.
Kamera je skoro pořád u země a jen pomalu jede, žádné třesení obrazu, hůl i pravá ruka nikdy přes tvář (kamery z jeho pravé
strany a zepředu, ruka vedená nízko a stranou).

   0,0–4,2   PŘÍCHOD: nízký celek proti slunci; učeň dojde od oltáře, opře hůl, poklekne a natáhne dlaň k zemi.
   4,2–5,9   DLAŇ: detail u země z jeho pravé strany. Kamínky kolem prstů se roztřesou a začnou se nadzvedávat.
   5,9–7,2   TVÁŘ: detail zavřených očí ze stejné strany, pomalý nájezd; oči se otevřou, úžas.
   7,2–10,8  MENHIRY: nízký celek z pravé strany; kolem učně vyjíždějí ze země stojící kameny (nejdřív ty před ním, pak dál
             dozadu), hlína se sype; učeň vstává a dlaní je vede vzhůru.
  10,8–15,2  DRNY: celek zvýš z pravé strany přes kruh; drny s deskou se utrhnou z louky, zvednou se nad kameny, plují ke svým
             branám a dosedají jeden po druhém. Učeň je vede dlaní v úrovni hrudi, hlavou sleduje tu, která právě sedá.
  15,2–18,2  KORUNA: zpoza řeky skrz přední bránu, věž za učněm; sousední překlady dosednou, poslední visí nad branou, učeň
             sevře pěst a stáhne ho dolů; prach, runy na kamenech se rozsvítí od přední brány dokola.
  18,2–22,0  KLID: učeň drží nad dlaní jediný kamínek, úsměv. Kamera couvá přední branou ven a stoupá, až je v obraze celý
             kruh bran, řeka pod ním a věž. Titulek „Země".

Hotovo: záběry, choreografie kamenů, stilly každého záběru, lint --dry bez chyb a varování. Nekontrolováno v pohybu celého filmu
(náhled a pásy dělá hlavní agent).
"""
import math

import bpy
import numpy as np

from film import creature, fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import key, noise, path, ramp, rand
from film.world import Location
from scenes._logo import Clouds

V, M = kit.Vector, kit.Matrix

META = {
    "id": "element_earth", "duration": 22.0, "order": 504,
    "title": {"cs": "Země", "en": "Earth"},
    "trigger": "element:earth",
    "locations": ["prologue"],
    "captions": [(18.7, 21.4, "Země cíl odhodí dozadu.", "Earth knocks the target back.")],
    "sound": {"music": {"file": "village.ogg", "gain": 0.5, "fade_in": 1.0, "fade_out": 1.2}},
}

#: Začátky záběrů.
COME, PALM, EYES, RISE, SODS, CROWN, CALM = 0.0, 4.2, 5.9, 7.2, 10.8, 15.2, 18.2
END = META["duration"]
C = V((19.6, -12.6, 0.0))             # kde učeň klečí a kolem čeho kruh stojí
FACE = -56.0                          # kam se dívá: Adina věž má přímo za zády, řeku před sebou
SUN = (150.0, 22.0)                   # azimut a výška slunce: za jeho zády nad západními kopci
RING, GATES = 2.3, 8                  # poloměr kruhu a počet bran
PILLAR = (0.50, 0.62)                 # půdorys menhiru (k středu, napříč)
TOP = 2.05                            # výška menhiru
LINTEL, TURF = 0.36, 0.11             # výška překladu a drnu na něm
TOUCH = 3.9                           # dlaň dosedne do trávy
STEP = 360 / GATES


def around(angle: float, radius: float, z: float = 0.0) -> kit.Vector:
    a = math.radians(angle)
    return C + V((math.cos(a) * radius, math.sin(a) * radius, z))


def front(x: float, y: float, z: float) -> kit.Vector:
    """Bod v učňově soustavě: x před ním, y vlevo, z nahoru."""
    a = math.radians(FACE)
    return C + V((math.cos(a) * x - math.sin(a) * y, math.sin(a) * x + math.cos(a) * y, z))


def gate(k: int) -> float:
    """Úhel k-té brány (0 = přímo před učněm, poslední se zavírá)."""
    return FACE + STEP * k


def pillar(k: int) -> float:
    """Úhel k-tého menhiru: stojí mezi branami k a k+1, takže brána k ho má vpravo (po směru hodin od učně)."""
    return FACE + STEP * (k + 0.5)


#: Kam učeň položí dlaň (v kleku před sebe a vpravo).
HAND = front(0.36, -0.27, 0.0)

#: Odkud se utrhnou drny: pro brány 1, 2, 4 a 6 z louky za kruhem, pro ostatní (sever je dlažba oltáře, západ náměstí,
#: jih řeka) zevnitř kruhu. Pořadí podle čísla brány.
SOD_SITES = {0: around(FACE, 1.6), 1: around(-20, 3.3), 2: around(34, 3.6), 3: around(110, 1.6), 4: around(124, 3.6),
             5: around(169, 1.4), 6: around(222, 3.5), 7: around(305, 1.5)}


def solid(name: str, verts, faces, colors):
    """Síť s barvou po stěnách."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for poly, color in zip(mesh.polygons, colors):
        for loop in poly.loop_indices:
            layer.data[loop].color = (*color[:3], 1.0)
    return mesh


HEX = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def prism(plan, low: float, high: float, taper: float = 1.0):
    """Kvádr nad čtyřúhelníkem plan (proti směru hodin); taper < 1 horní stěnu zúží."""
    return [V((x, y, low)) for x, y in plan] + [V((x * taper, y * taper, high)) for x, y in plan]


def swell(verts, by: float):
    """Obal o kousek větší na všechny strany, pro černou linku."""
    mid = sum(verts, V((0, 0, 0))) / len(verts)
    return [v + V([math.copysign(by, c) for c in (v - mid)]) for v in verts]


STONE = [("umber", "mist", 0.62), ("bark", "mist", 0.70), ("umber", "cream", 0.38), ("moss", "mist", 0.72), ("bark", "cream", 0.42), ("umber", "mist", 0.48)]


def shades(n: int, level: float = 1.0):
    """Šest odstínů jednoho kamene: teplá šeď, vršek světlejší, spodek tmavší."""
    a, b, w = STONE[n % len(STONE)]
    base = np.array(kit.mix(a, b, w)[:3]) * level * (0.88 + 0.22 * rand(n, 9))
    return [tuple(base * k) for k in (0.6, 1.15, 1.0, 0.9, 1.0, 0.92)]


class Stone:
    """Jeden kámen z louky. Menhir (fly=False) vyjede ze země přímo na svém místě, přesáhne o kousek a dosedne.
    Překlad (fly=True) se utrhne i s drnem jinde, vznese se, doplouvá nad svou bránu a spustí se na ni. Od dosednutí stojí."""

    def __init__(self, st, n: int, site, slot, turn: float, born: float, land: float, parts, half: float,
                 fly: bool = False, leave: float = 0.0, over: float = 0.0, hover: float = 1.0) -> None:
        self.n, self.slot, self.born, self.land, self.half, self.fly = n, V(slot), born, land, half, fly
        self.site, self.leave, self.over, self.hover = V((site.x, site.y, 0.0)), leave, over, hover
        self.lofty = self.slot.z + 0.8
        self.objs = []
        for i, (verts, colors) in enumerate(parts):
            self.objs.append(st.add(f"kamen{n}_{i}", solid(f"kamen{n}_{i}", verts, HEX, colors), st.toon))
            line = st.add(f"kamen{n}_{i}_linka", solid(f"kamen{n}_{i}_linka", swell(verts, 0.016), [f[::-1] for f in HEX], [(0, 0, 0)] * 6),
                          creature._line_material(), shadow=False)
            line.visible_shadow = False
            self.objs.append(line)
        self.home = M.Rotation(math.radians(turn), 4, "Z").to_quaternion()
        r = [rand(n, 40 + k) for k in range(5)]
        if fly:
            lying = turn + 90 * round((r[0] - 0.5) * 2) + 50 * (r[1] - 0.5)
            self.lying = (M.Rotation(math.radians(lying), 4, "Z") @ M.Rotation(math.radians(14 * (r[2] - 0.5)), 4, "X")).to_quaternion()
            self.loose = (M.Rotation(math.radians(lying + 60 * (r[3] - 0.5)), 4, "Z") @ M.Rotation(math.radians(26 * (r[2] - 0.5)), 4, "X")
                          @ M.Rotation(math.radians(26 * (r[4] - 0.5)), 4, "Y")).to_quaternion()
        else:                                                              # menhir leží v zemi skoro svisle, jen nakřivo
            lying = turn + 14 * (r[1] - 0.5)
            self.lying = (M.Rotation(math.radians(lying), 4, "Z") @ M.Rotation(math.radians(9 * (r[2] - 0.5)), 4, "X")
                          @ M.Rotation(math.radians(9 * (r[4] - 0.5)), 4, "Y")).to_quaternion()
            self.loose = (M.Rotation(math.radians(lying), 4, "Z") @ M.Rotation(math.radians(5 * (r[2] - 0.5)), 4, "X")
                          @ M.Rotation(math.radians(-6 * (r[4] - 0.5)), 4, "Y")).to_quaternion()

    def where(self, t: float):
        """Střed kamene a natočení v čase t."""
        born, land, buried = self.born, self.land, -self.half - 0.05
        if t <= born:
            shiver = 0.012 * ramp(t, born - 0.8, born) * math.sin(t * 38 + self.n)
            return self.site + V((shiver, 0, buried)), self.lying
        if t >= land:
            return self.slot.copy(), self.home
        if not self.fly:                                                   # tlačí ho země: pomalu ven, přesah, dosednutí
            z = key(t, [(born, buried), (born + 0.45, buried + 0.10, "in"), (land - 0.55, self.slot.z + 0.14, "out"), (land, self.slot.z, "in")])
            z += 0.010 * math.sin(t * 31 + self.n) * ramp(t, born, born + 0.3) * (1 - ramp(t, land - 0.9, land - 0.55))
            turn = self.lying.slerp(self.loose, ramp(t, born, born + 0.9)).slerp(self.home, ramp(t, born + 0.8, land - 0.4, "sine"))
            return V((self.site.x, self.site.y, z)), turn
        up, leave, over, drop = born + 1.5, self.leave, self.over, land - 0.7
        w = ramp(t, leave, over, "sine")
        at = self.site.lerp(self.slot, w)
        z = key(t, [(born, buried), (born + 0.6, buried + 0.5 * self.half, "in"), (up, self.hover, "out"), (leave, self.hover),
                    ((leave + over) / 2, max(self.hover, self.lofty) + 0.25, "sine"), (over, self.lofty, "sine"), (drop, self.lofty), (land, self.slot.z, "in")])
        z += 0.05 * math.sin(t * 1.6 + self.n) * ramp(t, up, up + 0.6) * (1 - ramp(t, over, drop))
        turn = self.lying.slerp(self.loose, ramp(t, born + 0.2, up)).slerp(self.home, ramp(t, leave, over, "sine"))
        return V((at.x, at.y, z)), turn

    def show(self, t: float) -> None:
        at, turn = self.where(t)
        matrix = M.Translation(at) @ turn.to_matrix().to_4x4()
        for obj in self.objs:
            obj.matrix_world = matrix
            obj.hide_render = t < self.born - 0.8


def quarry(st) -> tuple[dict, dict]:
    """Menhiry a překlady i s rozvrhem. Menhiry vyjedou nejdřív před učněm a pak dál dozadu; překlady sedají odzadu
    dopředu, přední brána se zavírá poslední (v záběru KORUNA)."""
    pillars, slabs = {}, {}
    for i, k in enumerate((0, 7, 1, 6, 2, 5, 3, 4)):
        angle = pillar(k)
        slot = around(angle, RING, TOP / 2)
        j = [0.04 * (rand(k, 60 + q) - 0.5) for q in range(8)]
        wx, wy = PILLAR
        plan = [(-wx / 2 + j[0], -wy / 2 + j[1]), (wx / 2 + j[2], -wy / 2 + j[3]), (wx / 2 + j[4], wy / 2 + j[5]), (-wx / 2 + j[6], wy / 2 + j[7])]
        born = 7.45 + 0.2 * i
        pillars[k] = Stone(st, k, slot, slot, angle, born, born + 2.1, [(prism(plan, -TOP / 2, TOP / 2, 0.86), shades(k))], TOP / 2)
    grass = [tuple(np.array(kit.col(c)[:3]) * w) for c, w in (("bark", 1), ("leaf", 0.95), ("moss", 0.9), ("moss", 0.8), ("moss", 0.9), ("moss", 0.8))]
    half = math.radians(STEP / 2 - 0.5)
    inner, outer, mid = RING - 0.33, RING + 0.33, RING * math.cos(math.radians(STEP / 2))
    plan = [(r * math.cos(s * half) - mid, r * math.sin(s * half)) for r, s in ((inner, -1), (outer, -1), (outer, 1), (inner, 1))]
    lip = [(x * 1.05, y) for x, y in plan]
    for i, k in enumerate((4, 3, 5, 2, 6, 1, 7, 0)):
        angle = gate(k)
        slot = around(angle, mid, TOP + LINTEL / 2)
        site = SOD_SITES[k]
        parts = [(prism(plan, -LINTEL / 2, LINTEL / 2), shades(8 + k, 0.95)), (prism(lip, LINTEL / 2, LINTEL / 2 + TURF), grass)]
        born, leave = 10.3 + 0.2 * i, 12.0 + 0.3 * i
        land = leave + 1.2 + 0.95 if k else 17.0
        slabs[k] = Stone(st, 8 + k, site, slot, angle, born, land, parts, LINTEL / 2 + TURF, fly=True, leave=leave, over=leave + 1.2,
                         hover=1.8 if (site - C).xy.length < 2.0 else 1.0 + 0.3 * rand(k, 3))
    return pillars, slabs


class Runes:
    """Znaky na menhirech: když kruh drží, rozsvítí se zevnitř zlatě, od přední brány dokola. Kreslené pixely, žádné písmo."""

    def __init__(self, st) -> None:
        self.items = []
        for k in range(GATES):
            angle = pillar(k)
            for side in (-1, 1):                                          # dovnitř a ven
                cells = fx.rune(k)
                xs, ys = [c[0] for c in cells], [c[1] for c in cells]
                px = 0.052
                verts, faces = [], []
                for x, y in cells:
                    u, v = (x - (min(xs) + max(xs)) / 2) * px, ((min(ys) + max(ys)) / 2 - y) * px
                    faces.append(tuple(range(len(verts), len(verts) + 4)))
                    h = px * 0.5
                    verts += [V((0, (u + a) * side, v + b)) for a, b in ((-h, -h), (h, -h), (h, h), (-h, h))]
                mesh = solid(f"runa{k}{side}", verts, faces, [(0, 0, 0)] * len(faces))
                obj = st.add(f"runa{k}{side}", mesh, kit.flat_material("FilmFlat"), shadow=False)
                radial = PILLAR[0] / 2 * (1 - 0.14 * 0.58) + 0.03                       # stěna menhiru v 58 % výšky (zúžený)
                obj.matrix_world = M.Translation(around(angle, RING + side * radial, TOP * 0.58)) @ M.Rotation(math.radians(angle), 4, "Z")
                self.items.append((obj, 17.3 + 0.14 * min(k + 1, GATES - 1 - k)))

    def show(self, t: float) -> None:
        gold, dim = np.array(kit.col("yellow")[:3]), np.array(kit.col("rust")[:3]) * 0.4
        for obj, when in self.items:
            w = ramp(t, when, when + 0.9, "sine")
            obj.hide_render = w <= 0
            if w > 0:
                color = dim + (gold * 1.25 - dim) * w
                data = obj.data.color_attributes["Color"].data
                data.foreach_set("color", np.tile(np.array((*color, 1.0), np.float32), len(data)))
                obj.data.update()


class Pebbles:
    """Kamínky kolem dlaně: chvějí se, nadzvednou se a visí. Jeden z nich učeň na konci drží nad dlaní."""

    def __init__(self, st) -> None:
        self.items = []
        for i in range(15):
            a, r = 360 * rand(i, 21), 0.15 + 0.30 * rand(i, 22)
            size = 0.014 + 0.018 * rand(i, 23)
            at = HAND + V((math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, 0))
            self.items.append((self.make(st, i, size), V((at.x, at.y, size * 0.6)), size))
        self.pet = self.make(st, 30, 0.085)

    def make(self, st, i: int, size: float):
        j = [size * (0.75 + 0.5 * rand(i, 70 + q)) for q in range(3)]
        verts = prism([(-j[0], -j[1]), (j[0], -j[1]), (j[0], j[1]), (-j[0], j[1])], -j[2] * 0.8, j[2] * 0.8)
        return [st.add(f"kaminek{i}", solid(f"kaminek{i}", verts, HEX, shades(i, 1.1)), st.toon),
                st.add(f"kaminek{i}_linka", solid(f"kaminek{i}_linka", swell(verts, 0.004 + size * 0.07), [f[::-1] for f in HEX], [(0, 0, 0)] * 6),
                       creature._line_material(), shadow=False)]

    def show(self, st, t: float) -> None:
        for i, (pair, rest, size) in enumerate(self.items):
            start = 4.75 + 0.9 * rand(i, 24)
            shake = ramp(t, start - 0.4, start + 0.2) * (1 - ramp(t, start + 0.7, start + 1.4))
            hop = abs(math.sin(t * (17 + 6 * rand(i, 25)) + i)) * 0.014 * shake
            up = ramp(t, start + 0.7, start + 2.6, "sine") * (0.10 + 0.24 * rand(i, 26))
            m = M.Translation(rest + V((0, 0, hop + up + 0.008 * math.sin(t * 2 + i) * ramp(t, start + 1, start + 2)))) @ M.Rotation(
                math.radians(360 * rand(i, 27) + 40 * up * 6), 4, "Z") @ M.Rotation(up * 3.0 * (rand(i, 28) - 0.5) * 2, 4, "X")
            for obj in pair:
                obj.matrix_world, obj.hide_render = m, not PALM <= t < SODS
        hand = st.hero.hand_world("b")
        m = M.Translation(hand + V((0, 0, 0.21 + 0.02 * math.sin(t * 2.1)))) @ M.Rotation(t * 0.9, 4, "Z") @ M.Rotation(0.35, 4, "X")
        for obj in self.pet:
            obj.matrix_world, obj.hide_render = m, t < CALM


class Sun:
    """Nízký sluneční kotouč: plochý mnohoúhelník daleko za krajinou, jede s kamerou."""

    FAR = 420.0

    def __init__(self, st) -> None:
        a, h = math.radians(SUN[0]), math.radians(SUN[1] - 6)
        self.way = V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
        verts, faces, colors = [], [], []
        for r, z, tone in ((1.0, 0.0, (1.0, 0.72, 0.36)), (0.86, 0.004, (1.0, 0.86, 0.56))):
            faces.append(tuple(range(len(verts), len(verts) + 20)))
            verts += [(r * math.cos(k * math.tau / 20), r * math.sin(k * math.tau / 20), z) for k in range(20)]
            colors.append(tone)
        mat = bpy.data.materials.new("FilmSunDisc")
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        self.obj = st.add("slunce", solid("slunce", verts, faces, colors), mat, shadow=False)
        self.obj.visible_shadow = False
        st.tickers.append(self)

    def tick(self, st) -> None:
        face = (-self.way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.obj.matrix_world = M.Translation(st.cam.matrix_world.translation + self.way * self.FAR) @ face @ M.Scale(
            self.FAR * math.tan(math.radians(4.6)), 4)


def hole(st, stone: Stone):
    """Hnědá stopa v louce po kameni; objeví se, když se drn utrhne nebo menhir prorazí drn."""
    n, rim = stone.n, 9
    pts = [V((math.cos(k * math.tau / rim) * (0.42 + 0.12 * rand(n * 11 + k, 5)), math.sin(k * math.tau / rim) * (0.40 + 0.12 * rand(n * 11 + k, 6)), 0))
           for k in range(rim)]
    obj = st.add(f"jama{n}", solid(f"jama{n}", pts, [tuple(range(rim))], [kit.mix("umber", "bark", 0.5)]), st.toon, shadow=False)
    obj.visible_shadow = False
    return obj


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    for name, azimuth, far, size in (("far_mountain_0", 118, 150, 1.0), ("far_hills_0", 70, 120, 1.3), ("far_hills_1", 160, 125, 1.4), ("far_mountain_1", 35, 165, 1.0),
                                     ("far_hills_0", 205, 130, 1.3), ("far_hills_1", 250, 125, 1.4), ("far_hills_0", 300, 125, 1.4), ("far_mountain_2", 335, 160, 1.0)):
        st.model(name, around(azimuth, far, -1.0), azimuth + 90, size)
    st.sunny = Sun(st)
    sky = [(around(az, far).x, around(az, far).y, high, big) for az, far, high, big in
           ((95, 260, 92, 52), (128, 300, 120, 70), (155, 240, 78, 46), (185, 280, 128, 60), (228, 270, 96, 56), (262, 300, 120, 66), (20, 280, 100, 62),
            (55, 250, 84, 48), (300, 280, 104, 58), (340, 260, 90, 50), (110, 200, 150, 44), (240, 170, 170, 40), (40, 160, 175, 44), (150, 150, 185, 38))]
    st.clouds = Clouds(st, sky, drift=(1.3, 0.5), seed=8)
    for at, radius in [(HAND, 0.7), (front(1.4, -1.0, 0), 0.7), (C, 0.5)] + [(site, 0.6) for site in SOD_SITES.values()]:
        nature.mow(place.grass, V((at.x, at.y, 0)), radius)
    st.life = nature.alive(st, place, "day", center=C, radius=26.0, clouds=False, leaves=False, wind=0.8)
    st.pillars, st.slabs = quarry(st)
    st.stones = list(st.pillars.values()) + list(st.slabs.values())
    st.runes, st.pebbles = Runes(st), Pebbles(st)
    st.dust = vfx.Dust(st, "clay", ground=0.0, count=900, seed=5)
    st.soil = fx.Soft(st, 900, "chunk", "lit", size=[(0, 1), (1, 0.9)], alpha=[(0, 1), (0.8, 1), (1, 0)], colors=["bark", "umber", "clay"],
                      gravity=-7.5, drag=0.3, ground=0.0, bounce=0.2, spin=240, near=0.9, max_screen=0.05, seed=9, name="hlina")
    st.holes = [hole(st, s) for s in st.stones]

    st.hero = hero = Actor(st, "hero", seed=5).at(C + V((-2.3, 0.55, 0.0)), -14)
    hero.do(0.0, "walk_to", C, speed=1.15, then=FACE)
    hero.do(0.9, "expression", eyes="half", brows=(0.1, 0.0))
    hero.do(2.35, "kneel")
    hero.do(3.2, "expression", eyes="closed", brows=(0.2, 0.2))
    hero.do(6.0, "expression", eyes="wide", brows=(0.8, -0.3), mouth="o")
    hero.do(8.0, "stand", length=1.9)
    hero.do(9.4, "expression", eyes="open", brows=(0.4, 0.4), mouth="neutral")
    hero.do(CROWN, "expression", eyes="open", brows=(-0.2, 1.3), mouth="neutral")
    hero.do(17.4, "expression", eyes="wide", brows=(0.6, 0.0), mouth="open")
    hero.do(19.0, "expression", eyes="open", brows=(0.5, 0.0), mouth="smile")
    hero.do(19.7, "nod")                                                   # hrdě přikývne kamínku nad dlaní


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    earth(st, t)
    light(st, t)
    shoot(st, t)
    white = max(1 - ramp(t, 0.0, 0.9, "sine"), ramp(t, END - 0.75, END - 0.05, "sine"))
    st.fade(white, "white")


def settling(st, t: float):
    """Překlad, který právě letí nebo sedá (ten, co dosedne nejdřív); jinak None."""
    flying = [s for s in st.slabs.values() if s.leave - 0.3 <= t < s.land]
    return min(flying, key=lambda s: s.land) if flying else None


def act(st, t: float) -> None:
    hero = st.hero
    slab = settling(st, t)
    if t < 2.2:
        hero.watch(front(2.2, -0.6, 0.6))
    elif t < 6.3:
        hero.watch(HAND)
    elif t < RISE + 0.9:
        hero.watch(front(1.6, -0.9, 0.35))
    elif t < 9.3:
        hero.watch(st.pillars[7].where(t)[0] + V((0, 0, 0.5)))
    elif t < SODS + 0.4:
        hero.watch(st.pillars[0].where(t)[0] + V((0, 0, 0.6)))
    elif t < CROWN and slab is not None:
        hero.watch(slab.where(t)[0])
    elif t < CROWN:
        hero.watch(around(FACE + 30, 3.0, 2.4))
    elif t < 17.35:
        hero.watch(st.slabs[0].where(t)[0] - V((0, 0, 0.1)))
    elif t < 18.6:
        hero.watch(around(pillar(0), RING, TOP * 0.6))
    elif t < 20.8:
        hero.watch(hero.hand_world("b") + V((0, 0, 0.2)))
    else:
        hero.watch(front(4.0, 0.0, 1.0))
    # pravá ruka: k zemi → s menhiry vzhůru → vede drny v úrovni hrudi → pěst a dolů → dlaň s kamínkem; vždy nízko a stranou
    if 3.0 < t < 8.3:
        press = ramp(t, 3.0, TOUCH)
        hero.set(reach_b=tuple(HAND + V((0, 0, 0.42 - 0.355 * press))), hand_b="open", lean=30 * press, nod=-0.15 * press,
                 staff_tilt=8 * ramp(t, 2.6, 3.4))
    elif 8.3 <= t < SODS:
        w = ramp(t, 8.3, 10.3, "sine")
        hero.set(reach_b=tuple(HAND.lerp(front(0.42, -0.52, 0.92), w)), hand_b="open", wrist_b=(0.0, 70.0 * w), staff_tilt=8 * (1 - w))
    elif SODS <= t < CROWN:
        s = t - SODS
        hero.set(reach_b=tuple(front(0.40 + 0.05 * math.sin(s * 1.3), -0.52 - 0.08 * math.cos(s * 1.1), 0.95 + 0.07 * math.sin(s * 0.9))), hand_b="open",
                 wrist_b=(0.0, 70.0), twist=-6 + 6 * math.sin(s * 1.1), staff_rest=0.5)
    elif CROWN <= t < 18.0:
        lift = ramp(t, CROWN, CROWN + 0.8, "sine")                       # dlaň stoupá k překladu, sevře se a stáhne ho dolů
        grab = ramp(t, 16.3, 16.95, "in")
        hero.set(reach_b=tuple(front(0.28 + 0.06 * grab, -0.58, 0.95 + 0.42 * lift - 0.62 * grab)), hand_b="fist" if t > 16.15 else "open",
                 wrist_b=(0.0, 70.0 * (1 - grab)), lean=-4 * lift + 14 * grab, crouch=0.18 * grab * (1 - ramp(t, 17.3, 17.9)), staff_rest=0.5)
    elif t >= 18.0:
        w = ramp(t, 18.0, 18.6, "sine")
        hero.set(reach_b=tuple(front(0.36, -0.42, 0.33 + 0.55 * w)), hand_b="open", wrist_b=(0.0, 90.0 * w), staff_rest=0.5)


def earth(st, t: float) -> None:
    """Kameny a co se kolem nich děje: hlína se sype, prach se vyvalí při proražení a dosednutí."""
    done = st.__dict__.setdefault("done", set())
    for stone, scar in zip(st.stones, st.holes):
        stone.show(t)
        w = ramp(t, stone.born, stone.born + 0.5)
        scar.hide_render = w <= 0
        scar.matrix_world = M.Translation(stone.site + V((0, 0, 0.018 + 0.0004 * stone.n))) @ M.Scale(max(w, 0.01), 4)
        at, _ = stone.where(t)
        if stone.fly:
            if stone.born < t < stone.born + 1.0:
                st.soil.emit(st.count(72), (stone.site.x, stone.site.y, 0.06), velocity=(0, 0, 1.3), speed=0.9, size=0.045, life=1.1, jitter=(0.32, 0.32, 0.03), variety=0.6)
            if stone.born + 0.5 < t < stone.born + 2.4 and st.pulse(2):
                st.soil.emit(1, tuple(at - V((0, 0, stone.half))), speed=0.15, size=0.035, life=1.2, jitter=(0.25, 0.2, 0.02), variety=0.6)
        elif stone.born < t < stone.land - 0.6:
            st.soil.emit(st.count(48), (stone.site.x, stone.site.y, 0.05), velocity=(0, 0, 1.1), speed=0.7, size=0.04, life=1.0, jitter=(0.34, 0.34, 0.03), variety=0.6)
        for name, when, power in (("ven", stone.born + 0.05, 0.35), ("dosed", stone.land, 0.42)):
            if t >= when and (name, stone.n) not in done:
                done.add((name, stone.n))
                if name == "ven":
                    st.dust.burst((stone.site.x, stone.site.y, 0.03), 0.35, power)
                else:
                    low = stone.slot.z - stone.half
                    for q in range(5):
                        a = q * math.tau / 5 + stone.n
                        st.dust.puff((stone.slot.x + 0.33 * math.cos(a), stone.slot.y + 0.33 * math.sin(a), max(0.04, low)), power, (math.cos(a), math.sin(a), 0.05))
    st.runes.show(t)
    st.pebbles.show(st, t)
    st.clouds.update(t + 10)


#: Světlo záběru: (síla slunce, stín, protisvětlo, obloha obzor/střed/vrchol, mlha, světla postavy klíč/obrys/výplň).
WARM = dict(power=1.55, shade=(0.20, 0.17, 0.24), rim=(SUN[0] + 40, 26, "peach", 0.3), sky=((0.92, 0.66, 0.38), (0.50, 0.58, 0.62), (0.13, 0.32, 0.58)),
            fog=(0.55, 16.0, 150.0, (0.80, 0.62, 0.44)), figure=(1.3, 1.0, 1.3))
AGAINST = {**WARM, "shade": (0.27, 0.21, 0.25), "sky": ((1.0, 0.68, 0.34), (0.62, 0.56, 0.48), (0.18, 0.34, 0.54)), "rim": (SUN[0], 30, "yellow", 0.45),
           "figure": (1.7, 1.3, 1.6)}
LOOK = {COME: AGAINST, PALM: {**WARM, "figure": (1.2, 1.0, 1.4)}, EYES: {**WARM, "figure": (1.2, 1.0, 1.4)}, RISE: {**WARM, "figure": (1.5, 1.2, 1.5)}, SODS: WARM,
        CROWN: {**AGAINST, "shade": (0.26, 0.21, 0.27)}, CALM: WARM}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    if getattr(st, "lit", None) == shot:
        return
    st.lit, look = shot, LOOK[shot]
    st.sun(*SUN, (1.0, 0.80, 0.54), look["power"], look["shade"], 1.05)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade((1.03, 1.0, 0.95))
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(0.010, 0.86)
    st.painted_clouds(0.15)


def shoot(st, t: float) -> None:
    hero = st.hero
    breath = V((noise(t * 0.6, 3), noise(t * 0.5, 8), noise(t * 0.7, 12) * 0.6)) * 0.012
    shot = shot_of(t)
    st.focus(None)
    if shot == COME:                                                       # proti slunci, učeň jde k nám a pokleká
        w = ramp(t, COME, PALM + 0.4, "sine")
        at = around(FACE + 36, 5.3, 0.55).lerp(around(FACE + 30, 4.4, 0.5), w)
        look = (C + V((0, 0, 0.95))).lerp(C + V((0, 0, 0.72)), ramp(t, 1.4, 3.9, "sine"))
        st.camera(at + breath, look, 54 - 6 * w)
    elif shot == PALM:                                                     # u země z jeho pravé strany, pomalu blíž k dlani
        slow = ramp(t, PALM, EYES, "sine")
        at = front(1.45 - 0.10 * slow, -0.95, 0.30 - 0.02 * slow)
        look = HAND + V((0, 0, 0.10))
        st.camera(at + breath * 0.5, look, 38)
        st.focus((look - at).length, 2.8)
    elif shot == EYES:                                                     # tvář ze stejné strany, nájezd, oči se otevřou
        slow = ramp(t, EYES, RISE, "sine")
        at = front(2.2 - 0.25 * slow, -1.25 - 0.05 * slow, 0.72)
        look = hero.head_world() + V((0, 0, -0.08))
        st.camera(at + breath * 0.5, look, 40)
        st.focus((look - at).length, 2.8)
    elif shot == RISE:                                                     # nadhled zprava, menhiry vyjíždějí ze země k nám
        w = ramp(t, RISE, SODS + 0.3, "sine")
        at = around(FACE - 45, 4.0, 3.3).lerp(around(FACE - 41, 3.6, 3.0), w)             # mezi menhiry 6 a 7, nad jejich vrškem
        st.camera(at + breath, (C + V((0, 0, 0.45))).lerp(C + V((0, 0, 0.95)), w), 54)
    elif shot == SODS:                                                     # zvýš přes kruh, drny plují nad kameny
        w = ramp(t, SODS - 0.3, CROWN + 0.3, "sine")
        at = around(FACE - 46 + 8 * w, 6.3 - 0.3 * w, 1.35)
        st.camera(at + breath, C + V((0, 0, 1.45)), 66)
    elif shot == CROWN:                                                    # zpoza řeky skrz přední bránu, věž za učněm
        w = ramp(t, CROWN - 0.4, CALM + 0.3, "sine")
        at = around(FACE + 4 - 7 * w, 7.0 - 0.6 * w, 0.4 + 0.1 * w)
        st.camera(at + breath, C + V((0, 0, 2.1 - 0.25 * w)), 66)
    else:                                                                  # od kamínku nad dlaní branou ven a vzhůru nad kruh
        w = ramp(t, CALM + 0.7, END - 0.1, "sine")
        at = V(path(w, [(0.0, tuple(front(2.3, -0.1, 1.05))), (0.4, tuple(front(3.6, -0.2, 1.5))), (1.0, tuple(front(7.2, 0.4, 2.4)))]))
        look = front(0.2, -0.25, 1.15).lerp(C + V((0, 0, 1.35)), w)
        st.camera(at + breath, look, 50 + 10 * w)

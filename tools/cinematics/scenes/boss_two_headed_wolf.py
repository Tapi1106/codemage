"""Nástup Dvouhlavého Vlka – Les Podmínek, aréna boss_r2. Vzorový film bosse: les, stín, vytí na měsíc, lest a skok.

Hráč má pochopit, že vlk rozhoduje dvakrát: zelená hlava jde po listu, jantarová po učni – a leknout se, když se obě shodnou.
Slunce právě zapadlo na jihozápadě, proti němu vychází na severovýchodě velký měsíc. Během filmu teplé světlo hasne a přebírá
je měsíc: čím blíž je vlk, tím je záběr studenější. Vítr fouká k severozápadu, od učně k lesu.

Do arény se hráč dostane po lesní cestě (brána „Cesta“ v Lese Podmínek) a objeví se na jejím jižním konci, v mezeře mezi
kmeny – přesně tudy učeň přichází. Úvod (0–18,6 s) je příchod se zajíčkem; od listu pod botou dál je film schválený a jen
posunutý o SHIFT = 12,4 s (původní průlet lesem 0–6,2 s nahradil příchod).

   0,0–4,9   CESTA: učeň jde po pěšině mezi kmeny k mýtině, kamera ho sleduje z boku a kmeny se míhají před objektivem.
   4,9–10,0  KEŘ: za ním zašustí keř. Učeň ztuhne, otočí se a pomalu k němu namíří hůl… a z keře vyskočí zajíček.
  10,0–14,6  ZAJÍČEK: úleva, učeň svěsí ramena a dřepne si k němu. Zajíček najednou zvedne uši, podívá se za učně – a uteče.
  14,6–18,6  SÁM: učeň zůstane dřepět, pomalu se narovná, otočí se k mýtině a jde dál.
  18,6–22,4  UČEŇ ZEPŘEDU proti západu: jde opatrně, rozhlíží se, pod patou mu zašustí list.
  22,4–26,8  ZA BOTOU: list, pak se ostrost přesune do hloubky – v mezeře mezi kmeny se otevře jeden pár očí a po něm druhý.
  26,8–31,0  PŘED VLKEM U ZEMĚ: tlapy, hrudník, a teprve nahoře dvě hlavy na jednom těle.
  31,0–37,0  VYTÍ: podhled proti měsíci, pomalý oblet. Začne jantarová hlava, asi za vteřinu se přidá zelená.
  37,0–40,0  UČEŇ: strne, přikrčí se a chytí hůl oběma rukama.
  40,0–44,8  S LISTEM: pata ho pustí, vítr ho nese stranou a hlavy se rozejdou.
  44,8–48,0  DVĚ HLAVY ZBLÍZKA: list dosedne, zelená hlava se vrátí k učni a obě odkryjí zuby.
  48,0–51,8  PŘES CESTU: vlk se připlíží, sníží hrudník a odrazí se. Tma přijde dřív než dopad – skok dokončí hra.
"""
import math

import bpy
import numpy as np

from film import kit, nature, rigs, vfx
from film.creature import Creature
from film.puppet import Actor, T, rot, wrap
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location

V = kit.Vector

META = {
    "id": "boss_two_headed_wolf", "duration": 52.0, "order": 101,
    "title": {"cs": "Dvouhlavý Vlk", "en": "The Two-Headed Wolf"},
    "trigger": "boss:two_headed_wolf",
    "locations": ["boss_r2"],
    "captions": [
        (1.2, 5.6, "Na mýtině za brodem prý řádí Dvouhlavý Vlk.", "They say a Two-Headed Wolf prowls the clearing beyond the ford."),
        (40.8, 44.4, "Každá hlava má jinou podmínku.", "Each head has its own condition."),
        (45.0, 47.8, "Jedna hlídá list. Druhá tebe.", "One watches the leaf. The other watches you."),
    ],
    "sound": {"music": {"file": "boss_two_headed_wolf.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.0}},
}

#: O kolik se posunul schválený film: nový úvod (18,6 s) nahradil původní průlet lesem (6,2 s).
SHIFT = 12.4
#: Začátky záběrů úvodu (skutečný čas) a schváleného filmu (původní čas + SHIFT).
ROAD, BUSH, RELIEF, ALONE = 0.0, 4.9, 10.0, 14.6
WALK, BOOT, PAWS, HOWL, FREEZE, LEAF, FACES, LEAP_AT = (SHIFT + x for x in (6.2, 10.0, 14.4, 18.6, 24.6, 27.6, 32.4, 35.6))
RUSTLE = 5.55                         # keř se zatřese
HOP = 8.7                             # zajíček vyskočí z keře
ALERT = 12.5                          # zajíček zvedne uši
BOLT = 13.9                           # a uteče
CATCH = SHIFT + 9.35                  # pata došlápne na list
FREE = SHIFT + 28.35                  # pata list pustí
LAND = SHIFT + 33.0                   # list dosedne do trávy
VOICE = SHIFT + 19.75                 # otevře se první tlama
DARK = SHIFT + 39.02                  # tma, pár snímků po odrazu zadních nohou
STOP = V((8.3, -19.9, 0.0))           # kde učeň ztuhne a dřepne si (dvojník); hrdina odsud ve WALK pokračuje jako dřív
BUSH_AT = V((7.3, -22.6, 0.0))        # keř u cesty kousek za ním
SIT = V((7.5, -21.3, 0.0))            # kde zajíček sedí: mezi keřem a učněm
WIND = (-0.8, 0.6)                    # od učně k lesu: po něm letí list a ohýbá se tráva
SPOT = V((9.0, -6.3, 0.0))            # kde vlk vyje
MOON = (34.0, 21.0, 6.6)              # měsíc: azimut, výška a poloměr ve stupních; záběry si ho posouvají (LOOK)


def direction(azimuth: float, height: float) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


class Learner(Actor):
    """Hrdina, který umí pohnout jen špičkou nebo patou: toe_heel[strana] = (sklon, vytočení, zdvih) navíc k postoji nohy."""

    toe_heel = {1: (0.0, 0.0, 0.0), -1: (0.0, 0.0, 0.0)}

    def _feet_step(self, *args) -> None:
        super()._feet_step(*args)
        for side, (pitch, yaw, up) in self.toe_heel.items():
            foot = self.feet[side]
            if not foot.planted or (abs(pitch) < 0.01 and abs(yaw) < 0.01):
                continue
            pitch += foot.pitch
            pivot = -7.5 if pitch >= 0 else 7.5            # pata nahoru se klopí přes špičku a naopak
            lx, ly, lift = foot.local
            foot.matrix = (T(lx, ly + pivot, lift + up) @ rot(yaw=wrap(foot.yaw - self.yaw) + yaw) @ rot(pitch=pitch)
                           @ T(0, -pivot, 0))
            foot.ankle = foot.matrix @ V((0.0, 2.5, self.dims["ankle"]))


class Leaf:
    """Suchý list. Přikutálí se po větru, uvízne pod patou levé boty, po uvolnění odletí a dosedne do trávy."""

    #: Kde list uvízne: větší půlka mu kouká zpod lemu dozadu a vlevo.
    REST = V((10.337, -12.805, 0.075))
    ROLL = 0.75                       # jak dlouho se k botě kutálí

    def __init__(self, st) -> None:
        self.at = self.REST.copy()
        half = [(0.0, -0.50, 0.0), (0.17, -0.34, 0.03), (0.30, -0.10, 0.07), (0.26, 0.14, 0.08), (0.13, 0.36, 0.05), (0.0, 0.56, 0.07)]
        verts, faces, colors = [], [], []
        for side in (1, -1):
            rim = [(x * side, y, z) for x, y, z in half]
            rib = [(0.0, y, z * 0.25) for _, y, z in half]
            for i in range(len(half) - 1):
                faces.append(tuple(range(len(verts), len(verts) + 4)))
                verts += [rib[i], rib[i + 1], rim[i + 1], rim[i]]
                colors.append("amber" if (i + (side > 0)) % 2 else "gold")
        faces.append(tuple(range(len(verts), len(verts) + 4)))
        verts += [(-0.018, -0.78, 0.05), (0.018, -0.78, 0.05), (0.022, -0.48, 0.0), (-0.022, -0.48, 0.0)]
        colors.append("bark")
        mesh = bpy.data.meshes.new("list")
        mesh.from_pydata([V(v) * 0.25 for v in verts], [], faces)
        paint_faces(mesh, [tuple(1.35 * c for c in kit.col(name)[:3]) + (1.0,) for name in colors])   # svítivější než tráva: hlídá ho zelená hlava
        self.obj = st.add("list", mesh, st.toon)
        st.tickers.append(self)

    def flight(self, t: float) -> kit.Vector:
        a = self.REST
        o = SHIFT
        return V(path(t, [(FREE, (a.x, a.y, a.z)), (o + 28.75, (9.85, -12.35, 0.40)), (o + 29.5, (9.2, -11.5, 1.03)), (o + 30.3, (8.2, -10.9, 1.45)),
                          (o + 31.2, (7.5, -10.0, 1.75)), (o + 32.2, (7.1, -9.2, 1.0)), (LAND, (6.9, -8.7, 0.09))]))

    def tick(self, st) -> None:
        t, start = st.time, CATCH - self.ROLL
        self.obj.hide_render = t < start
        if t < CATCH:                                         # poryv ho přihodí a převalí po zemi
            w = clamp((t - start) / self.ROLL)
            self.at = V(path(w, [(0.0, (11.6, -13.9, 0.30)), (0.35, (11.0, -13.45, 0.14)), (0.7, (10.55, -12.98, 0.19)), (1.0, self.REST)]))
            turn = kit_rot(62 - 150 * (1 - w), 360 * w, 40 * math.sin(w * 7) * (1 - w))
        elif t < FREE:                                        # vězí pod patou: volný konec se třepe po poryvech
            gust = 0.35 + 0.65 * max(0.0, noise(t * 1.7, 31))
            self.at = self.REST.copy()
            turn = kit_rot(62 + 7 * noise(t * 6, 5) * gust, (10 + 13 * math.sin(t * 27)) * gust, 7 * math.sin(t * 19) * gust)
        else:
            self.at = self.flight(min(t, LAND))
            w = clamp((t - FREE) / (LAND - FREE))
            air = ramp(t, FREE, FREE + 0.4) * (1 - ramp(t, LAND - 0.5, LAND))
            turn = kit_rot(62 + 210 * w, 50 * math.sin((t - FREE) * 5.2) * air + 8, 38 * math.sin((t - FREE) * 3.7 + 0.6) * air + 6)
            sway = math.sin((t - FREE) * 5.2) * 0.10 * air
            self.at += V((0.6 * sway, 0.8 * sway, abs(sway) * 0.6))
            if t >= LAND:                                     # v trávě už jím vítr jen cukne
                turn = kit_rot(272, 8 + 5 * noise(t * 3, 8), 6)
        self.obj.matrix_world = kit.Matrix.Translation(self.at) @ turn


class Moon:
    """Velký hranatý měsíc: mnohoúhelník s plochými krátery daleko za mýtinou, vždycky tímtéž směrem (jede s kamerou), a záře kolem."""

    FAR = 430.0
    CRATERS = [(-0.38, 0.30, 0.25), (0.28, 0.44, 0.15), (0.10, -0.10, 0.20), (-0.50, -0.30, 0.15), (0.50, -0.02, 0.11), (0.30, -0.52, 0.22),
               (-0.10, -0.62, 0.10), (-0.05, 0.68, 0.10)]

    def __init__(self, st, azimuth: float, height: float, radius: float) -> None:
        self.way, self.radius, self.glow = direction(azimuth, height), radius, 1.0
        verts, faces, colors = [], [], []

        def disc(x, y, r, n, tone, z, turn=0.0) -> None:
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts.extend((x + r * math.cos(turn + k * math.tau / n), y + r * math.sin(turn + k * math.tau / n), z) for k in range(n))
            colors.append(tone)
        disc(0, 0, 1.0, 24, (0.70, 0.64, 0.48), 0.0)
        disc(0.05, 0.05, 0.90, 20, (0.80, 0.75, 0.58), 0.002)
        for k, (x, y, r) in enumerate(self.CRATERS):
            disc(x, y, r, 7 + k % 3, (0.52, 0.49, 0.41), 0.004, k * 0.7)
            disc(x + 0.12 * r, y - 0.12 * r, r * 0.72, 7 + k % 3, (0.62, 0.58, 0.47), 0.006, k * 0.7)
        mesh = bpy.data.meshes.new("mesic")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, [(*c, 1.0) for c in colors])
        mat = bpy.data.materials.new("FilmMoon")              # svítí sám a mlha na něj nesahá
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        self.shine = shine
        self.obj = st.add("mesic", mesh, mat, shadow=False)
        self.halo = kit._Stars(st, count=150)                 # pár prvních hvězd; její vlastní měsíc je vypnutý
        self.halo.strength = 0.5
        st.tickers += [self, self.halo]

    def tick(self, st) -> None:
        size = self.FAR * math.tan(math.radians(self.radius))
        face = (-self.way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        at = st.cam.matrix_world.translation + self.way * self.FAR
        self.obj.matrix_world = kit.Matrix.Translation(at) @ face @ kit.Matrix.Scale(size, 4)


def paint_faces(mesh, colors) -> None:
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for poly, color in zip(mesh.polygons, colors):
        for loop in poly.loop_indices:
            layer.data[loop].color = color


def kit_rot(yaw: float, roll: float, pitch: float):
    m = kit.Matrix
    r = math.radians
    return m.Rotation(r(yaw), 4, "Z") @ m.Rotation(r(roll), 4, "Y") @ m.Rotation(r(pitch), 4, "X")


def blocks(name: str, parts) -> object:
    """Síť z kvádrů: parts = [(střed, rozměry, barva[, {stěna: barva}])]; stěny front (+y), back, left (+x), right, top, bottom."""
    verts, faces, colors = [], [], []
    sides = {"front": ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), "back": ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)),
             "left": ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), "right": ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)),
             "top": ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), "bottom": ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1))}
    for center, size, color, *faced in parts:
        faced = faced[0] if faced else {}
        for side, corners in sides.items():
            faces.append(tuple(range(len(verts), len(verts) + 4)))
            verts += [tuple(c + 0.5 * s * k for c, s, k in zip(center, size, corner)) for corner in corners]
            colors.append((*faced.get(side, color), 1.0))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    paint_faces(mesh, colors)
    return mesh


class Hare:
    """Zajíček: hranaté tělo, hlava a dvě dlouhé uši. Sedí v keři, vyskočí před učně, sedí a větří, pak zvedne uši,
    podívá se za učně (k mýtině, odkud přijde vlk) a třemi skoky zmizí mezi kmeny."""

    FUR, BELLY, PINK, DARK = kit.mix(kit.col("tan"), kit.col("bark"), 0.45)[:3], kit.col("cream")[:3], kit.mix(kit.col("tan"), kit.col("pink"), 0.4)[:3], kit.col("night")[:3]
    #: Dráha: (čas, bod) – mezi body skáče; mezi stejnými body sedí.
    HOPS = [(HOP, (7.0, -22.35)), (HOP + 0.38, (7.3, -21.8)), (HOP + 0.58, (7.3, -21.8)), (HOP + 0.96, (SIT.x, SIT.y)),
            (BOLT, (SIT.x, SIT.y)), (BOLT + 0.32, (6.6, -21.0)), (BOLT + 0.62, (5.6, -20.9)), (BOLT + 0.92, (4.6, -21.0)),
            (BOLT + 1.22, (3.6, -21.3))]
    GONE = BOLT + 1.22

    def __init__(self, st) -> None:
        fur, belly, pink, dark = self.FUR, self.BELLY, self.PINK, self.DARK
        self.body = st.add("zajic", blocks("zajic", [
            ((0.0, 0.0, 0.15), (0.20, 0.34, 0.20), fur, {"bottom": belly, "front": belly}),
            ((0.085, -0.07, 0.06), (0.07, 0.16, 0.12), fur), ((-0.085, -0.07, 0.06), (0.07, 0.16, 0.12), fur),
            ((0.06, 0.13, 0.03), (0.05, 0.08, 0.06), fur), ((-0.06, 0.13, 0.03), (0.05, 0.08, 0.06), fur),
            ((0.0, -0.19, 0.17), (0.07, 0.07, 0.07), belly)]), st.toon)
        self.head = st.add("zajic_hlava", blocks("zajic_hlava", [
            ((0.0, 0.07, 0.03), (0.16, 0.17, 0.15), fur, {"bottom": belly}),
            ((0.0, 0.16, 0.0), (0.035, 0.03, 0.03), pink),
            ((0.082, 0.09, 0.045), (0.012, 0.035, 0.035), dark), ((-0.082, 0.09, 0.045), (0.012, 0.035, 0.035), dark)]), st.toon)
        self.ears = [st.add(f"zajic_ucho{i}", blocks(f"zajic_ucho{i}", [((0.0, 0.0, 0.10), (0.05, 0.028, 0.20), fur, {"front": pink})]),
                             st.toon) for i in range(2)]
        st.tickers.append(self)

    def at(self, t: float) -> tuple[kit.Vector, float, float]:
        """Poloha, směr (stupně) a fáze skoku 0..1 (0 = sedí)."""
        hops = self.HOPS
        if t <= hops[0][0]:
            return V((*hops[0][1], 0.0)), 15.0, 0.0
        for (t0, a), (t1, b) in zip(hops, hops[1:]):
            if t <= t1:
                a, b = V((*a, 0.0)), V((*b, 0.0))
                if a == b:
                    return a, self._facing(t, a), 0.0
                w = clamp((t - t0) / (t1 - t0))
                high = 0.22 if t < BOLT else 0.30
                heading = math.degrees(math.atan2(b.y - a.y, b.x - a.x))
                if t0 == BOLT:                                        # prudce se otočí a teprve pak skočí
                    heading = key(t, [(BOLT, self._facing(BOLT, a)), (BOLT + 0.14, heading, "out")])
                return a.lerp(b, w) + V((0, 0, high * 4 * w * (1 - w))), heading, w
        b = V((*hops[-1][1], 0.0))
        return b, 211.0, 0.0

    def _facing(self, t: float, here) -> float:
        toward = STOP - here
        face = math.degrees(math.atan2(toward.y, toward.x))               # sedí čelem k učni
        if t < HOP + 0.58:
            return 62.0
        if t < BOLT:
            return key(t, [(HOP + 0.96, 62.0), (HOP + 1.5, face, "inout")])
        return face

    def head_world(self) -> kit.Vector:
        return self.head.matrix_world.translation + V((0, 0, 0.05))

    def tick(self, st) -> None:
        t = st.time
        shown = HOP <= t < self.GONE
        for obj in (self.body, self.head, *self.ears):
            obj.hide_render = not shown
        if not shown:
            return
        pos, heading, air = self.at(t)
        sitting = 1.0 - air
        # sedí a větří: dech, cukání nosem, uši se natáčejí; po ALERT ztuhne a sedí vzpřímeně
        alert = ramp(t, ALERT, ALERT + 0.3, "sine") * (1 - ramp(t, BOLT, BOLT + 0.25))
        calm = sitting * (1 - alert)
        breath = 0.012 * math.sin(t * 2 * math.pi * 1.7) * calm
        twitch = max(0.0, noise(t * 4.5, 41)) * calm
        pitch = 26 * math.sin(air * 2 * math.pi) + 22 * alert                     # ve skoku nos nahoru, při dopadu dolů
        lift = 0.05 * alert + breath
        body_m = kit.Matrix.Translation(pos + V((0, 0, lift))) @ kit_rot(heading - 90, 0, pitch)
        self.body.matrix_world = body_m
        # hlava: při sezení se dívá na učně s drobným rozhlížením, po ALERT se otočí za něj k mýtině
        look_past = key(t, [(ALERT + 0.3, 0), (ALERT + 0.7, 50, "inout"), (BOLT, 50), (BOLT + 0.2, 0)])
        yaw = 8 * noise(t * 1.3, 17) * calm + look_past
        nose = 4 * twitch * abs(math.sin(t * 2 * math.pi * 6)) - 5 * alert
        self.head.matrix_world = body_m @ kit.Matrix.Translation((0, 0.17, 0.25)) @ kit_rot(yaw, 0, nose)
        # uši: v klidu mírně dozadu a každé jinak, ve skoku přitisknuté, po ALERT rovně vzhůru
        up = key(t, [(ALERT, 0), (ALERT + 0.18, 1, "back")]) * (1 - ramp(t, BOLT, BOLT + 0.3))
        for i, ear in enumerate(self.ears):
            side = 1 if i == 0 else -1
            back = 22 + 12 * i + 10 * noise(t * 0.9, 50 + i) * calm
            back = back * (1 - up) + 2 * up + 55 * air
            spread = (10 + 6 * noise(t * 1.1, 60 + i) * calm) * (1 - up) + 4 * up
            self.ears[i].matrix_world = (self.head.matrix_world @ kit.Matrix.Translation((0.045 * side, 0.03, 0.08))
                                         @ kit_rot(0, spread * side, back))


#: Vytí: nádech s hlavami u země, pak se hrudník vzepře a hlavy jdou jedna po druhé vzhůru. Přední nohy stojí, ocas visí. Časy jsou
#: od začátku akce; první tlama se otevře ve VOICE_IN a druhá o vteřinu později – přesně jako hlas v sound/voices.py.
VOICE_IN = 1.45
HOWLING = rigs.act(10.4, {
    "crouch": [(0, 0), (.75, .5), (1.6, .12), (2.6, .2), (8.6, .22), (10.2, 0)],
    "shift_f": [(0, 0), (.75, -5), (1.6, 3), (8.6, 2), (10.2, 0)],
    "pitch": [(0, 0), (.75, 3), (1.65, -8), (2.7, -11), (7.6, -10), (9.6, 0)],
    "arch": [(0, 0), (.75, 8), (1.6, -6), (2.7, -9), (7.8, -8), (9.6, 0)],
    "tail": [(0, 0), (.75, -8), (1.8, -26), (8.0, -24), (10.0, 0)],
    "head_pitch@0": [(0, 0), (.8, 20), (1.5, -36, "inout"), (2.3, -48), (3.6, -38), (4.9, -52), (6.3, -42), (7.4, -48), (8.7, -38), (10.0, 0)],
    "head_up@0": [(0, 0), (.8, -7), (1.5, 16, "inout"), (2.4, 21), (3.6, 16), (4.9, 23), (6.3, 17), (8.4, 18), (10.0, 0)],
    "head_fwd@0": [(0, 0), (.8, 5), (1.5, -5, "inout"), (8.4, -6), (10.0, 0)],
    "head_yaw@0": [(0, 0), (1.5, 24), (3.0, 34), (4.9, 22), (6.5, 36), (8.5, 26), (10.0, 0)],
    "head_pitch@1": [(0, 0), (1.0, 10), (1.75, 20), (2.45, -28, "inout"), (3.3, -40), (4.4, -28), (5.7, -43), (7.0, -32), (8.0, -22), (9.4, 0)],
    "head_up@1": [(0, 0), (1.75, -6), (2.45, 0, "inout"), (3.4, 3), (4.4, -3), (5.7, 5), (7.4, 0), (9.2, 0)],
    "head_fwd@1": [(0, 0), (1.75, 5), (2.45, 8, "inout"), (7.4, 8), (9.2, 0)],
    "head_yaw@1": [(0, 0), (2.45, -34), (3.6, -42), (5.7, -28), (7.0, -42), (7.8, -30), (9.2, 0)],
    "jaw@0": [(0, 0), (.8, .1), (1.35, .1), (1.75, .75, "out"), (3.0, .9), (6.8, .85), (8.3, .4), (9.1, 0)],
    "jaw@1": [(0, 0), (1.75, .1), (2.3, .1), (2.7, .75, "out"), (4.0, .85), (6.6, .75), (7.6, .3), (8.2, 0)],
    "tremble": [(0, 0), (1.5, 0), (2.4, .16), (7.0, .2), (8.6, 0)],
    "glow": [(0, 0), (1.5, .3), (2.5, .8), (8.0, .6), (10.0, 0)],
}, stagger=0.0)

#: Skok: hrudník k zemi, váha vzad na zadní běhy, vytočené napětí hřbetu, pak odraz – přední jdou ze země první.
LEAP = rigs.act(3.6, {
    "crouch": [(0, 0), (.55, .35), (1.35, 1.0), (1.95, 1.12), (2.22, .1, "in2"), (3.6, 0)],
    "shift_f": [(0, 0), (.55, -2), (1.35, -11), (1.95, -14), (2.22, 8, "in2"), (2.7, 74, "linear"), (3.6, 110, "linear")],
    "shift_u": [(0, 0), (2.08, 0), (2.7, 27, "out"), (3.6, 32)],
    "pitch": [(0, 0), (1.35, 5), (1.95, 6), (2.24, -9, "in2"), (2.7, -11)],
    "arch": [(0, 0), (1.35, 9), (1.95, 13), (2.3, -10, "in2"), (3.6, -8)],
    "stretch": [(0, 0), (1.35, -.04), (1.95, -.07), (2.3, .09, "in2"), (3.6, .06)],
    "head_pitch": [(0, 0), (1.35, 6), (1.95, 9), (2.3, -9, "in2"), (3.6, -6)],
    "head_fwd": [(0, 0), (1.35, 3), (1.95, -2), (2.3, 7, "in2"), (3.6, 7)],
    "tail": [(0, 0), (1.35, -12), (2.15, -16), (2.6, 34), (3.6, 30)],
    "jaw": [(0, 0), (1.95, .12), (2.3, .7, "in2"), (3.6, .7)],
    "glow": [(0, 0), (1.95, .5), (2.3, 1), (3.6, 1)],
    # než vystřelí, zavrtí zadkem a přešlápne váhou – napnuté zvíře, ne socha
    "roll": [(0, 0), (1.2, 0), (1.42, 3.0), (1.64, -3.2), (1.85, 2.2), (2.05, 0), (3.6, 0)],
    "shift_l": [(0, 0), (1.2, 0), (1.42, 2.2), (1.64, -2.4), (1.85, 1.6), (2.05, 0), (3.6, 0)],
    "tremble": [(0, 0), (1.2, 0), (1.9, .35), (2.1, 0)],
    "air_fore": [(0, 0), (2.10, 1, "hold")], "air_hind": [(0, 0), (2.2, 1, "hold")],
    "air_pose": [(0, -1), (2.1, -1), (2.62, 0, "linear")],
}, [(2.1, "whoosh", "body", .9)])


def plant(st) -> None:
    """Les za hranou arény: tytéž herní stromy, jen vzrostlejší a v několika řadách. V aréně samé se nemění nic."""
    # kmeny, kolem kterých kamera na začátku propluje: (x, y, měřítko, model)
    for i, (x, y, size, name) in enumerate([
            (6.7, -24.9, 2.4, "tree_1"), (10.0, -21.6, 2.4, "tree_0"), (4.2, -15.6, 2.3, "tree_0"), (1.4, -21.5, 2.4, "tree_1"),
            (1.0, -18.0, 2.2, "conifer_2"), (17.4, -21.4, 2.2, "conifer_0"), (16.6, -27.6, 2.4, "conifer_1"),
            (5.4, -28.6, 2.3, "tree_0"), (12.6, -26.1, 1.3, "tree_1"), (12.8, -23.5, 1.25, "tree_0"), (12.5, -20.9, 1.3, "tree_1")]):   # poslední tři: tenké kmeny před objektivem
        st.model(name, (x, y, 0.0), i * 77.0, size)
    n = 0
    for gap, step, size in ((2.2, 2.3, 1.35), (4.8, 2.7, 1.7), (8.0, 3.1, 2.0), (12.0, 3.6, 2.2)):
        x0, x1, y0, y1 = -gap, 21.0 + gap, -16.0 - gap, gap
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
            x, y = x + 1.4 * (rand(n, 4) - 0.5), y + 1.4 * (rand(n, 5) - 0.5)
            if y < -16.0 and 1.0 < x < 16.5:     # tudy jede kamera a přichází učeň
                continue
            if x < 1.0 and abs(y + 6.6) < 2.0:                # mezera, ze které vyjde vlk
                continue
            st.model(f"conifer_{n % 3}", (x, y, 0.0), 360 * rand(n, 6), size * (0.85 + 0.35 * rand(n, 7)))
    for name, azimuth, far, size in (("far_hills_0", 20, 125, 1.5), ("far_hills_1", 75, 140, 1.7), ("far_hills_0", 135, 130, 1.5),
                                     ("far_hills_1", 190, 135, 1.6), ("far_hills_0", 245, 125, 1.5), ("far_hills_1", 310, 140, 1.7)):
        st.model(name, V((10.5, -8.0, -1.0)) + direction(azimuth, 0) * far, azimuth + 90, size)


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r2")
    player = place.player
    plant(st)
    st.moon = Moon(st, *MOON)
    st.life = nature.alive(st, place, "dusk", clouds=False, grass=False, leaves=False, birds=False, radius=22.0)
    place.flora.sway(1.0, player, 33.0, wind=WIND)
    mow(place.grass, [(11.4, -13.3, 0.7), (10.7, -12.95, 0.5), (9.9, -13.0, 0.5), (9.2, -13.2, 0.5), (9.75, -13.4, 0.5)])
    st.grass = nature.GrassWind(st, place.grass, direction=WIND, strength=1.15)
    st.litter = vfx.Leaves(st, extent=(16, 16, 7), count=22, colors=("leaf", "moss"), wind=(-0.65, 0.5, 0.0), seed=6)   # rezavý je jen ten jeden
    st.mist = vfx.GroundFog(st, (7.0, -8.0, 0.0), (30, 26, 1.0), 60, color=(0.46, 0.54, 0.62), density=0.30, size=0.55,
                            wind=(-0.24, 0.18, 0.0), seed=4)

    st.rays = vfx.GodRays(st, (2.5, -7.5, 0.0), toward=direction(208, 32), spread=11.0, count=7, color="peach", power=0.34, width=0.7, seed=3)

    # ---- učeň: opatrně lesem na své místo, tam mu pod patou uvízne list
    # (do WALK je skrytý; úvod hraje dvojník, aby kroky a list pod patou zůstaly přesně jako ve schváleném filmu)
    st.hero = hero = Learner(st, "hero", seed=5).at((8.3, -20.0, 0), 95)
    hero.do(SHIFT, "walk_to", [V((7.9, -15.6, 0)), V((9.0, -13.9, 0)), player], speed=0.9, then=90)
    hero.do(SHIFT, "pose", lean=5, crouch=0.07, blend=0.01)
    hero.do(SHIFT + 6.4, "expression", eyes="open", brows=(0.3, -0.45))
    hero.do(SHIFT + 9.6, "pose", lean=5, nod=-0.1, blend=0.35)                   # co to mám pod botou?
    hero.do(SHIFT + 11.7, "expression", eyes="wide", brows=(0.5, -0.4))
    hero.do(SHIFT + 11.7, "pose", lean=-3, blend=0.35)                            # zkoprněl
    hero.do(FREEZE + 0.35, "gasp")
    hero.do(FREEZE + 0.3, "expression", eyes="wide", brows=(0.8, -0.6), mouth="o")
    hero.do(FREEZE + 0.9, "pose", lean=-7, crouch=0.16, shrug=0.6, blend=0.45)
    hero.do(FREEZE + 2.0, "expression", eyes="wide", brows=(0.3, -0.3), mouth="frown")
    hero.do(LEAF, "pose", shove=(-4.0, 0), tilt=-3, lean=2, crouch=0.06, blend=0.6)
    hero.do(FACES + 1.0, "pose", lean=8, crouch=0.30, shove=(0, 3.0), blend=0.6)
    hero.do(FACES + 1.0, "expression", eyes="open", brows=(-0.5, 0.7), mouth="frown")
    st.leaf = Leaf(st)
    arrive(st)

    # ---- vlk
    st.wolf = wolf = Creature(st, "two_headed_wolf", seed=7, surface="grass").at((-3.4, -6.65, 0), facing=0)
    wolf.style = {**wolf.style, "idle": 0.35, "turn": 80, "stride_time": 1.35}
    wolf.acts = {**wolf.acts, "leap_off": LEAP, "howl": HOWLING}
    # tlapy při odrazu opouštějí zem tam, kde stály (společné hodnoty je rovnou přitáhnou k tělu a noha by přeskočila)
    wolf.AIR = {"fore": ((.35, 0.0), (.95, .22), (.95, .22)), "hind": ((.15, -1.5), (-1.6, 0.0), (-1.6, 0.0)), "all": wolf.AIR["all"]}
    wolf.step_len *= 1.35                                                       # plíží se: dlouhé, řídké kroky
    wolf.do(SHIFT + 12.6, "walk_to", V((1.2, -6.65, 0)), speed=1.05)
    wolf.do(VOICE - VOICE_IN * wolf.tempo, "howl")
    wolf.do(LEAP_AT - 0.5, "walk_to", V((9.4, -7.5, 0)), speed=0.7)
    wolf.do(LEAP_AT + 0.75, "leap_off")
    st.dust = vfx.Dust(st, "moss", ground=0.0, seed=3)


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(1.0 if t >= DARK else 1 - ramp(t, 0.0, 0.9, "sine"))


def once(st, name: str, t: float, when: float) -> bool:
    """Jednou, ve snímku, kdy film dojde do času when."""
    done = st.__dict__.setdefault("done", set())
    if t >= when and name not in done:
        done.add(name)
        return True
    return False


def act(st, t: float) -> None:
    hero, wolf, leaf = st.hero, st.wolf, st.leaf
    prologue(st, t)
    hero.visible = t >= WALK
    # --- učeň: rozhlíží se → list pod patou → oči v lese → vytí → list pustit → oči jen na vlkovi
    body = wolf.center() + V((0, 0, 0.9))
    if t < SHIFT + 7.6:
        hero.watch(V((14.0, -5.0, 1.6)) if SHIFT + 2.4 < t < SHIFT + 4.6 else V((9.5, -6.0, 1.3)))
    elif t < SHIFT + 8.9:
        hero.watch(V((2.0, -9.0, 1.4)))
    elif t < SHIFT + 11.6 or LEAF - 0.1 <= t < FREE + 0.35:
        hero.watch(V((9.95, -12.1, 0.1)))                     # přes levé rameno k botě; na list samotný by si vykroutil krk
    else:
        hero.watch(body)
    free = key(t, [(FREE - 0.4, 0), (FREE - 0.05, 26, "out"), (FREE + 0.3, 24), (FREE + 0.75, 0)])
    swing = key(t, [(FREE - 0.2, 0), (FREE + 0.1, -30, "out"), (FREE + 0.35, -28), (FREE + 0.75, 0)])
    hero.toe_heel = {1: (free, swing, 0.05 * free), -1: (0.0, 0.0, 0.0)}
    grip = ramp(t, FREEZE + 0.75, FREEZE + 1.35) * (1 - ramp(t, LEAF + 1.6, LEAF + 2.2))
    if grip > 0.01:                                           # druhá ruka chytí hůl těsně nad první
        hold = hero.hand_world("a")
        hero.set(reach_a=hero.chest_world() + V((-0.18, 0.37, -0.12)))
        hero.set(reach_b=hold + (hero.staff_top() - hold).normalized() * 0.17, hand_b="fist")

    # --- vlk: do 10. vteřiny ho ve tmě nikdo nevidí; mezi záběry ujde kus cesty
    wolf.visible = t >= BOOT
    if once(st, "z lesa", t, PAWS):
        wolf.place((4.5, -6.6, 0), 0)
        wolf.do(t + 0.06, "walk_to", V((9.4, -6.5, 0)), speed=1.0)            # až v dalším snímku: place() staví rovnou do cíle chůze
    if once(st, "na misto", t, HOWL):
        wolf.place(SPOT, -122)
    if once(st, "k listu", t, LEAF):
        wolf.place(SPOT, -100)
    low = spline(t, [(BOOT, 0.7), (PAWS, 0.6), (HOWL - 0.3, 0.45), (HOWL, 0.0), (LEAF, 0.05), (FACES, 0.2), (LEAP_AT, 0.35), (LEAP_AT + 0.8, 0.0)])
    wolf.set(crouch=low, glow=2.2 if t < PAWS else 0.35 + 0.35 * ramp(t, FACES + 1.2, FACES + 1.6), head_up=-7 * low, head_fwd=6 * low, tail=-10 * low)
    # zuby odkryje jen hlava, která hlídá učně; druhá se přidá, až se lest prozradí
    teeth = key(t, [(LEAF + 2.6, 0), (LEAF + 3.4, 0.28), (FACES + 1.4, 0.3), (FACES + 1.8, 0.55, "out"), (LEAP_AT + 0.6, 0.3)])
    late = key(t, [(FACES + 1.8, 0), (FACES + 2.1, 0.5, "out"), (LEAP_AT + 0.6, 0.25)])
    wolf.set(**{"jaw@0": teeth, "head_pitch@0": 6 * teeth, "head_fwd@0": 8 * teeth, "jaw@1": late, "head_pitch@1": 5 * late})
    apart = ramp(t, FACES + 1.4, LEAP_AT + 0.6)               # při plížení se zboku nesmí krýt: jantarová výš, zelená níž
    wolf.set(**{"head_up@0": 7 * apart, "head_fwd@0": 11 * apart, "head_up@1": -4 * apart, "head_fwd@1": -4 * apart})
    # první se otevřou jantarové oči, po nich zelené; mrknutí nesmí padnout do odhalení, vytí ani skoku
    for head, wake in zip(wolf.heads, (SHIFT + 11.75, SHIFT + 12.4)):
        if t < wake:
            head["blink"] = -0.01
        elif not LEAF + 1.0 < t < FACES:
            head["blink"] = max(head["blink"], 0.5)
    man = hero.chest_world()
    ahead = wolf.pos + wolf._fwd() * 6 + V((0, 0, 0.8))
    if t < PAWS:
        wolf.watch(man, 0).watch(man, 1)
    elif t < HOWL:
        wolf.watch(ahead + V((0, 1.6, 0.6)), 0).watch(ahead + V((0, -3.2, -0.2)), 1)      # každá větří jinam
    elif t < FREEZE + 2.2:
        wolf.watch(None, 0).watch(None, 1)
    elif t < FACES + 1.45:
        wolf.watch(man, 0).watch(leaf.at if t > FREE else man, 1)
    else:
        wolf.watch(man, 0).watch(man, 1)
    if once(st, "vyti", t, VOICE):
        st.emit("howl", actor=wolf.tag, pos=wolf.mouth(0))
    if t < LEAP_AT + 2.95:
        st.stood = [wolf.foot(i) for i in (0, 1)]
    if once(st, "odraz", t, LEAP_AT + 2.98):                  # drny od zadních tlap, tam kde ještě před chvílí stály
        for at in st.stood:
            st.dust.burst((at.x, at.y, 0.03), 0.22, 0.4)


def arrive(st) -> None:
    """Úvod: dvojník učně přichází po cestě, keř, zajíček. Hrdina sám je do WALK skrytý a stojí tam, kde dřív začínal."""
    st.bush = st.model("bush", BUSH_AT, 35.0, 1.15)
    st.hare = Hare(st)
    st.twin = twin = Learner(st, "hero", seed=5).at((8.5, -25.3, 0), 92)
    twin.do(0, "walk_to", [STOP], speed=0.9)
    twin.do(0, "pose", lean=5, crouch=0.07, blend=0.01)
    twin.do(RUSTLE + 0.15, "expression", eyes="wide", brows=(0.6, -0.5))         # co to bylo?
    twin.do(RUSTLE + 0.85, "turn_to", BUSH_AT)
    twin.do(RUSTLE + 1.0, "expression", eyes="wide", brows=(0.7, -0.5), mouth="o")
    twin.do(RUSTLE + 1.75, "pose", lean=-4, crouch=0.14, shrug=0.45, staff_rot=74, arm_a=(72, 12, 14), stride=4, blend=1.3)   # pomalu míří holí
    twin.do(HOP + 0.15, "expression", eyes="wide", brows=(0.9, -0.1), mouth="o")
    twin.do(HOP + 1.35, "expression", eyes="happy", brows=(0.3, 0.2), mouth="smile")          # úleva
    twin.do(HOP + 1.35, "pose", lean=4, crouch=0.05, shrug=0.0, staff_tilt=12, blend=0.7)     # hůl zpátky k zemi, ramena dolů
    twin.do(RELIEF + 0.35, "turn_to", SIT)
    twin.do(RELIEF + 0.9, "crouch", amount=1.0, length=0.9)
    twin.do(RELIEF + 0.9, "pose", lean=12, staff_tilt=16, blend=0.9)
    twin.do(ALERT + 0.5, "expression", eyes="open", brows=(0.4, 0.0), mouth="smile")           # co je?
    twin.do(ALERT + 0.55, "pose", lean=8, head=6, staff_tilt=16, blend=0.6)
    twin.do(BOLT + 0.1, "expression", eyes="wide", brows=(0.5, -0.3), mouth="o")
    twin.do(BOLT + 0.1, "pose", lean=4, head=0, staff_tilt=14, blend=0.4)
    twin.do(ALONE + 0.9, "stand", length=1.5)                                                   # pomalu se narovná
    twin.do(ALONE + 1.0, "pose", lean=2, blend=1.2)
    twin.do(ALONE + 1.9, "turn_to", 95.0)
    twin.do(ALONE + 2.3, "expression", eyes="open", brows=(0.5, -0.4), mouth="neutral")
    twin.do(ALONE + 3.2, "walk_to", [V((8.3, -16.6, 0))], speed=0.85)
    twin.do(ALONE + 3.2, "pose", lean=5, crouch=0.07, blend=0.5)


def prologue(st, t: float) -> None:
    """Po snímcích: pohled dvojníka, třesení keře, konec dvojníka ve WALK."""
    twin, hare = st.twin, st.hare
    twin.visible = t < WALK
    if t < RUSTLE + 0.2:
        twin.watch(V((9.6, -11.0, 1.4)) if not 2.0 < t < 3.6 else V((3.0, -16.0, 1.6)))
    elif t < HOP + 0.2:
        twin.watch(BUSH_AT + V((0.0, 0.0, 0.45)))
    elif t < ALONE + 0.8:
        twin.watch(hare.head_world() if t < BOLT + 1.1 else V((3.0, -21.4, 0.3)))
    else:
        twin.watch(V((9.0, -9.5, 1.3)))
    # keř: zatřese se, když se v něm zajíček pohne, a podruhé, když z něj vyskočí
    shake = sum(math.exp(-((t - t0) / 0.28) ** 2) for t0 in (RUSTLE + 0.25, HOP + 0.05)) * (1 - ramp(t, HOP + 0.3, HOP + 0.6))
    wobble = 0.09 * math.sin(t * 2 * math.pi * 6.5) * shake
    st.bush.rotation_euler = (wobble * 0.6, wobble, math.radians(35.0) + wobble * 0.5)
    st.bush.scale = (1.15 * (1 + 0.5 * abs(wobble)), 1.15 * (1 - 0.3 * abs(wobble)), 1.15 * (1 - 0.4 * abs(wobble)))


def shoot_arrival(st, t: float, shot: float, breath) -> None:
    twin, hare = st.twin, st.hare
    if shot == ROAD:
        # z boku, kmeny se míhají před objektivem; kamera jede s učněm, jen o kousek pomaleji
        w = (t - ROAD) / (BUSH - ROAD)
        at = V((14.3, -25.4, 0.95)).lerp(V((14.0, -19.8, 0.88)), w)                 # o kousek rychlejší než učeň: z boku do tříčtvrtě
        look = twin.pos + V((0.0, 0.3, 0.80))
        st.camera(at + breath * 0.02, look, 40)
        st.focus((twin.chest_world() - at).length, 2.0)
    elif shot == BUSH:
        # od keře: učeň se otočí a míří holí skoro do objektivu, nad lesem za ním visí měsíc
        w = ease((t - BUSH) / (RELIEF - BUSH), "sine")
        at = V((3.4, -23.0, 0.85)).lerp(V((3.7, -22.9, 0.80)), w)
        look = V((7.7, -21.25, key(t, [(HOP, 1.05), (HOP + 0.9, 0.72, "sine")])))     # když vyskočí zajíček, kamera se k němu skloní
        st.camera(at + breath * 0.02, look, 46)
        st.focus((twin.head_world() - at).length, 3.5)
    elif shot == RELIEF:
        # z úrovně zajíčka: učeň si k němu dřepne, zajíček se pak dívá za něj do hloubky
        w = ease((t - RELIEF) / (ALONE - RELIEF), "sine")
        at = V((5.6, -23.0, 0.55)).lerp(V((5.8, -22.8, 0.56)), w)
        look = V((7.75, -20.85, key(t, [(RELIEF, 0.85), (RELIEF + 0.9, 0.85), (RELIEF + 1.9, 0.50, "sine")])))
        st.camera(at + breath * 0.015, look, 48)
        near = ramp(t, ALERT + 0.2, ALERT + 0.7, "sine")                              # ostrost přejde z tváře na zajíčka
        st.focus((twin.head_world() - at).length * (1 - near) + (hare.head_world() - at).length * near, 2.8)
    else:
        # od mýtiny, nízko: učeň zůstal dřepět zády k ní, narovná se a vykročí ke kameře
        w = ease((t - ALONE) / (WALK - ALONE), "sine")
        at = V((7.3, -15.0, 0.95)).lerp(V((7.5, -15.2, 0.90)), w)                   # v mezeře mezi kmeny, kudy vede cesta
        look = STOP + V((0, 0, key(t, [(ALONE, 0.90), (ALONE + 0.9, 0.90), (ALONE + 2.4, 1.25, "sine")])))
        st.camera(at + breath * 0.015, look, 38)
        st.focus((twin.head_world() - at).length, 2.4)


#: Světlo záběru: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo (azimut, výška, barva, síla), obloha (obzor, střed,
#: vrchol), mlha (množství, od, do, barva), ladění. Západ je teplý (jihozápad), východ patří měsíci.
SUNSET = dict(sun=(208, 12, (1.0, 0.60, 0.36), 1.5, 1.0), shade=(0.13, 0.14, 0.22), rim=(34, 22, "ice", 0.5),
              sky=((0.40, 0.20, 0.17), (0.13, 0.11, 0.19), (0.025, 0.04, 0.10)), fog=(0.75, 7.0, 55.0, (0.17, 0.12, 0.16)),
              grade=(1.0, 0.98, 1.0), moon=(35, 13.0, 6.6), figure=(0.8, 1.5, 0.8))
DUSK = dict(sun=(208, 12, (1.0, 0.62, 0.42), 1.2, 0.45), shade=(0.045, 0.062, 0.11), rim=(208, 25, "peach", 0.25),
            sky=((0.19, 0.13, 0.15), (0.055, 0.065, 0.12), (0.015, 0.03, 0.075)), fog=(0.92, 6.0, 24.0, (0.040, 0.048, 0.078)), figure=(0.25, 0.35, 0.3),
            grade=(0.97, 0.99, 1.0))
MOONRISE = dict(sun=(*MOON[:2], (0.66, 0.80, 1.0), 1.35, 0.62), shade=(0.06, 0.085, 0.17), rim=(208, 14, "peach", 0.35),
                sky=((0.15, 0.17, 0.26), (0.05, 0.08, 0.16), (0.012, 0.024, 0.07)), fog=(0.8, 8.0, 52.0, (0.07, 0.10, 0.17)),
                grade=(0.94, 0.98, 1.03), figure=(0.6, 1.5, 0.8))
LOOK = {ROAD: SUNSET, BUSH: {**SUNSET, "moon": (16.0, 16.0, 7.5)}, RELIEF: SUNSET, ALONE: SUNSET,
        WALK: SUNSET, BOOT: DUSK, PAWS: SUNSET, FREEZE: MOONRISE, FACES: MOONRISE,
        HOWL: {**MOONRISE, "moon": (34.0, 24.0, 9.5)},                 # obří: obě hlavy se vejdou do kotouče
        LEAF: {**MOONRISE, "sun": (285, 34, (0.66, 0.80, 1.0), 1.3, 0.6), "rim": (34, 22, "ice", 0.6)},     # měsíc by svítil jen na druhou stranu listu
        LEAP_AT: {**MOONRISE, "moon": (22.0, 23.0, 10.0)}}             # skok přeletí přes měsíc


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
    st.hero_light(**dict(zip(("key", "rim", "fill"), look.get("figure", (1.0, 1.0, 1.0)))))
    *way, st.moon.radius = look.get("moon", MOON)
    st.moon.way = direction(*way)
    st.contrast(0.004, 0.86)
    st.painted_clouds(0.35)


def shoot(st, t: float) -> None:
    hero, wolf, leaf = st.hero, st.wolf, st.leaf
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    st.life.fireflies.visible = shot in (ROAD, BUSH, RELIEF, ALONE, WALK)   # jinde by se pletly se zelenýma očima
    st.litter.visible = shot not in (HOWL, LEAP_AT)           # proti měsíci by z listí byly jen tmavé tečky
    st.rays.visible = shot in (BOOT, PAWS)
    st.focus(None)
    if shot < WALK:
        shoot_arrival(st, t, shot, breath)
    elif shot == WALK:
        w = ramp(t, WALK, BOOT - 0.3, "sine")
        at = V((11.9, -9.7, 0.55)).lerp(V((12.1, -10.1, 0.70)), w)
        look = hero.pos.lerp(V((10.45, -12.5, 0)), 0.2 + 0.6 * w)
        st.camera(at + breath * 0.02, look + V((0, 0, 1.28)), 42 - 5 * w)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == BOOT:
        # od boty s listem do hloubky: kamera se zvedne za hrdinovým pohledem a odhalí, kdo se dívá
        w = ramp(t, SHIFT + 11.0, SHIFT + 12.1)
        slow = ease((t - BOOT) / (PAWS - BOOT), "sine")
        at = V((11.15, -13.40, 0.32)).lerp(V((11.75, -13.95, 0.58)), w) + V((-0.12, 0.08, 0.0)) * slow + breath * 0.008
        low, far = V((10.42, -12.75, 0.16)) - at, V((-1.2, -6.65, 1.75)) - at
        st.camera(at, at + low.normalized().lerp(far.normalized(), w), key(t, [(BOOT, 46), (SHIFT + 11.2, 46), (PAWS, 33)], "sine"))
        st.focus(key(t, [(SHIFT + 11.0, (leaf.at - at).length), (SHIFT + 11.9, 14.5, "inout")]), 2.4)
    elif shot == PAWS:
        # couvá před vlkem: tlapy v trávě → hrudník → dvě hlavy
        w = (t - PAWS) / (HOWL - PAWS)
        front = max(wolf.pos.x, 4.5)                          # v prvním snímku ještě stojí v lese
        at = V((front + 4.3 + 1.6 * w, -8.0 - 1.1 * w, 0.42 + 0.25 * w))
        look = V((front + 0.6, -6.6, key(t, [(PAWS, 0.35), (PAWS + 1.0, 0.4), (PAWS + 2.9, 2.0), (HOWL, 2.05)], "sine")))
        st.camera(at + breath * 0.02, look, 56)
    elif shot == HOWL:
        w = ease((t - HOWL) / (FREEZE - HOWL), "sine")
        a = math.radians(MOON[0] + 180 + 8 - 8 * w)
        far = 7.8 - 1.5 * w
        at = SPOT + V((math.cos(a) * far, math.sin(a) * far, 0.40))
        st.camera(at + breath * 0.02, SPOT + V((-0.1, -0.2, 2.70 + 0.25 * w)), 58 - 2 * w)
    elif shot == FREEZE:
        w = (t - FREEZE) / (LEAF - FREEZE)
        at = V((12.0, -10.2, 0.80)).lerp(V((11.65, -10.6, 0.86)), ease(w, "sine"))
        st.camera(at + breath * 0.02, V((10.42, -12.5, 1.17)), 44)
        st.focus((hero.head_world() - at).length, 2.0)
    elif shot == LEAF:
        # u paty → za listem vlevo → list ukáže na vlka a kamera dojede tam, kde se obě hlavy rozejdou
        o = SHIFT
        at = V(spline(t, [(o + 27.6, (9.35, -13.75, 0.44)), (o + 28.5, (9.32, -13.72, 0.42)), (o + 29.4, (9.05, -13.6, 0.48)),
                          (o + 30.5, (9.2, -13.1, 0.70)), (o + 32.4, (9.4, -12.5, 0.80))], True))
        low = leaf.flight(max(t, FREE)) + V((0.0, 0.0, 0.10))
        look = low.lerp(V((8.35, -7.0, 2.2)), ramp(t, o + 29.1, o + 30.7, "sine"))
        st.camera(at + breath * 0.012, look, key(t, [(o + 27.6, 34), (o + 28.4, 34), (o + 29.8, 62), (o + 32.4, 60)]))
    elif shot == FACES:
        w = (t - FACES) / (LEAP_AT - FACES)
        at = V((8.0, -12.6, 1.30)).lerp(V((8.2, -12.0, 1.35)), ease(w, "sine"))
        st.camera(at + breath * 0.015, V((8.85 + 0.3 * w, -7.4, 2.20 - 0.20 * w)), 57 - 2 * w)
    else:
        off = ramp(t, LEAP_AT + 2.55, LEAP_AT + 3.2, "sine")
        at = V((3.9, -11.0, 0.42)).lerp(V((4.4, -10.7, 0.36)), ramp(t, LEAP_AT, LEAP_AT + 2.6, "sine"))
        look = V((9.6, -7.5, 1.9)).lerp(V((9.8, -7.7, 1.52)), ramp(t, LEAP_AT, LEAP_AT + 1.6)) + V((0.5, -0.9, 1.45)) * off
        st.camera(at + breath * 0.012, look, 56 + 4 * off, roll=-3 * off)


def mow(grass, spots) -> None:
    """Vyhrábne stébla, která by kývala těsně před objektivem nebo zakrývala boty: spots = [(x, y, poloměr)]."""
    mesh = grass.data
    co = np.zeros(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    loops = np.zeros(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    tri = loops[:len(loops) // 3 * 3].reshape(-1, 3)
    offset = np.array(grass.matrix_world.translation, np.float32)
    middle = co[tri].mean(axis=1) + offset
    for x, y, radius in spots:
        cut = tri[np.hypot(middle[:, 0] - x, middle[:, 1] - y) < radius]
        co[cut.ravel()] = np.repeat(co[cut[:, 0]], 3, axis=0) - (0, 0, 0.3)
    mesh.vertices.foreach_set("co", co.ravel())
    mesh.update()

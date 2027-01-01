"""Nástup Rytíře Dědičnosti – Citadela Tříd, aréna boss_r7. Prázdná brnění v průchodu, stín na dlažbě, předkové ze světla a sek, který skončí jinak.

Hráč má pochopit, co je dědictví: rytíř dostal pohyb od svých předků a začíná ho stejně jako oni – ale smí ho přepsat a dokončit
po svém. Slunce stojí nízko přesně za branou, takže rytířův stín leží přes celé nádvoří a dosáhne na učně dřív než on sám.
Kamera zůstává v aréně na východní straně osy učeň–brána, slunce je vždycky za rytířem.

    0,0–5,0   PRŮCHOD: učeň projde branou a jde mezi dvěma řadami prázdných brnění, kamera jede podél přileb.
    5,0–8,2   NAKŘIVO: jedno brnění má přilbu na stranu. Učeň se zastaví a nakloní hlavu stejně jako ono.
   8,2–12,0  PŘILBA: opatrně ji srovná, pustí a zkontroluje, jestli drží.
  12,0–21,2  V ŘADĚ: postaví se mezi brnění a napodobí je s holí místo meče; pak spokojeně odejde a srovnaná přilba se otočí za ním.
  21,2–25,9  PŘÍCHOD: kamera přepluje nízkou zeď, učeň jde nádvořím; na koruně brány proti slunci klečí rohatá socha.
  25,9–29,6  UČEŇ ZEPŘEDU: stojí ve zlatém světle, a pak sklopí oči: něco se pohnulo na dlažbě před ním.
  29,6–33,3  STÍN: od bot po dlažbě vzhůru ke bráně – socha vstává.
  33,3–36,7  PROBUZENÍ: dupnutí, kamera odjede od nohou, až je rytíř vidět celý, a teprve pak se mu za hledím rozsvítí oči.
  36,7–40,3  PŘEDKOVÉ: po obou stranách se postaví světelné obrysy, všechny ve stejném postoji.
  40,3–46,3  ŘEV: meč vzhůru, předkové ho zvednou s ním a jejich světlo vklouzne do jeho zbroje.
  46,3–48,3  UČEŇ: vítr mu opře do hábitu, přikrčí se a chytí hůl oběma rukama.
  48,3–52,5  STEJNÝ SEK: všechny meče se zvednou i padají naráz a učeň kryje shora – rytířův meč se ale v půli zastaví…
  52,5–54,9  JINÝ KONEC: …a přijde ze strany. Učeň přesune hůl v poslední chvíli.
  54,9–57,5  SKOK: rytíř se odrazí z brány k učni a zakryje slunce. Tma přijde dřív než dopad – ten patří hře.
"""
import math
import os

import bpy
import numpy as np

from film import fx, kit, nature, rigs, vfx
from film.creature import Creature, _line_material
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, pulse, ramp
from film.touch import Spot
from film.world import Location
from scenes.boss_two_headed_wolf import Moon, direction, paint_faces

V = kit.Vector

META = {
    "id": "boss_inheritance_knight", "duration": 57.5, "order": 106,
    "title": {"cs": "Rytíř Dědičnosti", "en": "The Knight of Inheritance"},
    "trigger": "boss:inheritance_knight",
    "locations": ["boss_r7"],
    "captions": [
        (1.4, 5.8, "Bránu Citadely prý hlídá Rytíř Dědičnosti.", "They say the Knight of Inheritance guards the Citadel gate."),
        (37.0, 40.2, "Kouzla zdědil po svých předcích.", "He inherited his spells from his ancestors."),
        (48.5, 52.1, "Začíná stejně jako oni…", "He begins just as they did…"),
        (52.5, 55.6, "…ale konec si umí změnit.", "…but he can change the ending."),
    ],
    "sound": {"music": {"file": "boss_inheritance_knight.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.0}},
}

#: Začátky záběrů.
PASSAGE, ASKEW, HELMET, RANK = 0.0, 5.0, 8.2, 12.0
S = 19.7                              # o tolik začíná děj v aréně později; příchod do ní se ustřihne o 1,5 s
COURT, FACE, SHADOW, RISEN, KIN = S + 1.5, S + 6.2, S + 9.9, S + 13.6, S + 17.0
ROAR, FLINCH, STROKE, TURN, LEAP_AT = S + 20.6, S + 26.6, S + 28.6, S + 32.8, S + 35.2
CROWN = 3.82                          # výška podstavce na koruně brány
SPOT = V((10.5, -1.5, CROWN))         # kde rytíř klečí, vstane a odkud skočí
ROAR_IN = S + 20.15                   # řev začíná těsně před střihem, ať je hned v pohybu
SWING = S + 28.75                     # začátek společného seku
OFF = LEAP_AT + 1.15                  # odraz
DARK = S + 37.45
GOLD, PALE = (1.0, 0.50, 0.12), (1.0, 0.66, 0.24)
DEEP, AMBER = (0.16, 0.05, 0.08), (0.66, 0.25, 0.03)
#: Kde stojí předkové (posun od rytíře, měřítko, kdy se rozsvítí). Krajní jsou starší: o kus dál a větší.
KINDRED = ((V((-3.5, 0.55, -0.80)), 1.0, S + 17.35), (V((3.5, 0.55, -0.80)), 1.0, S + 17.95),
           (V((-7.2, 1.6, -0.80)), 1.12, S + 18.6), (V((7.2, 1.6, -0.80)), 1.12, S + 19.1))


# ------------------------------------------------------------------------------------------------------------ pohyb rytíře
def retime(tracks: dict, stops: list, skip=()) -> dict:
    """Stopy akce s jiným časováním: stops = [(původní čas, nový čas)], mezi nimi lineárně."""
    old, new = zip(*stops)
    return {name: [(float(np.interp(p[0], old, new)), *p[1:]) for p in points] for name, points in tracks.items() if name not in skip}


OWN = rigs.ACTS["inheritance_knight"]
#: Od začátku filmu (akce běží už vteřinu před ním) klečí jako socha, po osmi vteřinách zvedne hlavu a pomalu vstane; ve čtrnácté se zavře za štít.
WAKE = rigs.act(18.0, {**retime(OWN["arrive"]["tracks"], [(0, 0), (.7, 8.9), (1.4, 9.6), (1.8, 10.9), (2.3, 13.1), (2.62, 15.15), (2.85, 15.5), (3.1, 15.8), (3.8, 17.6)]),
                       "calm": [(0, 1), (9.0, .9), (13.0, .3), (17.0, 0)],
                       "glow": [(0, -1.1), (15.9, -1.1), (16.15, 1.5, "out"), (16.9, .4), (18.0, 0)]}, real=True)
#: Řev podle hlasu: rána mečem do štítu, nádech a přes čtyři vteřiny otevřené hledí; tělo se do něj opírá a chvěje.
SHOUT = rigs.act(7.4, {
    **retime(OWN["roar"]["tracks"], [(0, 0), (.45, .5), (.75, .85), (.86, 1.0), (1.05, 1.35), (1.4, 1.85), (1.9, 3.2), (2.2, 5.6), (3.0, 7.4)]),
    "arm_swing#1": [(0, 0), (.5, 22), (.85, 34, "in2"), (1.0, 28, "out"), (1.35, 30), (1.85, 132, "out2"), (3.2, 126), (5.6, 130), (7.4, 0)],
    "elbow_swing#1": [(0, 0), (.5, 30), (.85, 26, "in2"), (1.35, 26), (1.85, 4, "out2"), (5.6, 6), (7.4, 0)],
    "wrist#1": [(0, 0), (.5, -20), (.85, -20), (1.85, -112, "out2"), (5.6, -108), (7.4, 0)],
    "arm_raise#1": [(0, 0), (.5, 34), (.85, 2, "in2"), (1.0, 10, "out"), (1.35, 8), (1.85, 12, "out2"), (5.6, 10), (7.4, 0)],
    "jaw": [(0, 0), (1.35, 0), (1.75, 1.2, "out"), (2.6, 1.0), (3.6, 1.2), (4.8, 1.05), (5.8, .8), (6.4, 0)],
    "head_yaw": [(0, 0), (1.6, 0), (2.6, 9), (3.8, -10), (5.0, 4), (6.2, 0)],
    "lean": [(0, 0), (.5, -4), (.85, 9, "in2"), (1.35, 8), (1.85, -13, "out2"), (3.4, -9), (4.6, -13), (5.6, -9), (7.4, 0)],
    "tremble": [(0, 0), (.84, 0), (.88, .5, "out"), (1.2, 0), (1.7, 0), (1.85, .7, "out"), (5.2, .45), (6.2, 0)],
}, [(.85, "impact", "hand", .4), (1.72, "roar", "head", 1.0)], real=True)
#: Společný sek: nápřah nad hlavu, výdrž a pád. Rytíř ho v půli zabrzdí, přenese váhu a dokončí obloukem ze strany…
BEATS = [(0, 0), (.3, .5), (.85, 1.25), (1.0, 1.75), (1.24, 2.1), (1.34, 2.25), (1.62, 3.15), (1.9, 3.55), (2.1, 3.8), (2.4, 4.3), (3.2, 5.8)]
CHANGED = rigs.act(5.8, {
    **retime(OWN["attack"]["tracks"], BEATS, ("assist", "reach#1")),
    "arm_swing#1": [(0, 0), (.5, -14), (1.25, 140), (1.75, 144, "linear"), (2.1, 44, "in2"), (2.25, 51, "out"), (3.1, 48), (3.55, 62, "in2"), (4.0, 50), (5.8, 0)],
    "arm_raise#1": [(0, 0), (1.25, 8), (2.1, 2, "in2"), (3.15, 48), (3.55, 6, "in2"), (3.8, -20, "out"), (4.3, -16), (5.8, 0)],
    "elbow_swing#1": [(0, 0), (1.25, 4), (1.75, 6, "linear"), (2.1, 4, "in2"), (3.1, 24), (3.55, -4, "in2"), (5.8, 0)],
    "wrist#1": [(0, 0), (1.25, -104), (1.75, -98, "linear"), (2.1, -64, "in2"), (2.25, -54, "out"), (3.1, -44), (3.55, -84, "in2"), (4.0, -78), (5.8, 0)],
}, [(3.5, "whoosh", "tool", 1.0)], real=True)
#: …předkové ho dokončí tak, jak ho znali: rovnou dolů.
INHERITED = rigs.act(5.8, {
    **{name: [p for p in points if p[0] <= 1.76] + [(5.8, 0)] for name, points in CHANGED["tracks"].items()},
    "arm_swing#1": [(0, 0), (.5, -14), (1.25, 140), (1.75, 144, "linear"), (2.2, 16, "in2"), (2.45, 24, "out"), (4.6, 20), (5.8, 0)],
    "elbow_swing#1": [(0, 0), (1.25, 4), (1.75, 6, "linear"), (2.2, -6, "in2"), (4.6, 0), (5.8, 0)],
    "wrist#1": [(0, 0), (1.25, -104), (1.75, -98, "linear"), (2.2, -84, "in2"), (4.6, -78), (5.8, 0)],
    "lean": [(0, 0), (.5, 6), (1.25, -11), (1.75, -13, "linear"), (2.2, 17, "in2"), (2.5, 12, "out"), (4.6, 11), (5.8, 0)],
    "crouch": [(0, 0), (.5, .35), (1.25, -.05), (2.2, .6, "in2"), (4.6, .5), (5.8, 0)],
}, real=True)
#: Skok: hluboký dřep, meč dozadu, odraz oběma nohama. Kudy letí, určuje leap_path().
LEAP = rigs.act(3.4, {
    "crouch": [(0, 0), (.5, .7), (1.0, 1.15), (1.2, -.05, "in2"), (3.4, 0)],
    "lean": [(0, 0), (.5, 10), (1.0, 18), (1.25, 4, "in2"), (1.8, 14), (3.4, 20)],
    "arm_swing#1": [(0, 0), (.9, -34), (1.25, 40, "in2"), (1.75, 138), (3.4, 140)],
    "arm_raise#1": [(0, 0), (.9, 26), (1.75, 8), (3.4, 8)],
    "elbow_swing#1": [(0, 0), (.9, 10), (1.75, 4), (3.4, 4)],
    "wrist#1": [(0, 0), (.9, 10), (1.75, -84), (3.4, -78)],
    "arm_swing#-1": [(0, 0), (.9, -20), (1.35, 30, "in2"), (3.4, 22)],
    "arm_raise#-1": [(0, 0), (.9, 18), (1.5, 46), (3.4, 42)],
    "head_pitch": [(0, 0), (1.0, -10), (1.5, 6), (3.4, 14)],
    "jaw": [(0, 0), (1.0, .1), (1.35, .8, "in2"), (3.4, .8)],
    "glow": [(0, 0), (1.0, .5), (1.4, 1.2), (3.4, 1.2)],
    "tremble": [(0, 0), (.6, 0), (1.0, .3), (1.15, 0)],
    "air": [(0, 0), (1.15, 1, "hold")], "air_pose": [(0, -1), (1.15, -1), (1.7, 0, "linear"), (2.4, .4, "linear")],
}, [(1.15, "whoosh", "body", .9)], real=True)


def leap_path(t: float) -> kit.Vector:
    """Oblouk z brány k učni; dopad by přišel až po tmě."""
    s = max(0.0, t - OFF)
    return SPOT + V((0.0, -5.8 * s, 2.7 * s - 0.5 * 5.2 * s * s))


# --------------------------------------------------------------------------------------------------------------- kresba světlem
class Sun(Moon):
    """Nízké slunce: velký teplý kotouč přesně za branou."""
    CRATERS = []

    def __init__(self, st, azimuth: float, height: float, radius: float) -> None:
        super().__init__(st, azimuth, height, radius)
        self.halo.strength = 0.0                              # hvězdy k němu nepatří
        layer = self.obj.data.color_attributes["Color"]
        for poly, color in zip(self.obj.data.polygons, ((0.95, 0.30, 0.08, 1.0), (1.0, 0.50, 0.17, 1.0))):
            for loop in poly.loop_indices:
                layer.data[loop].color = color


class Quads:
    """Svítící čtyřúhelníky s barvou ve vrcholech; každý snímek se nakreslí znovu."""

    def __init__(self, st, count: int, name: str, solid: bool = False) -> None:
        self.count, self.batch = count, []
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(0, 0, 0)] * (count * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(count)])
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh, self.obj = mesh, st.add(name, mesh, kit.flat_material("FilmFlatSolid") if solid else kit.flat_material("FilmFlatAdd", additive=True), shadow=False)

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


class Contour:
    """Postava ze světla: jasné hrany kvádrů a pod nimi (body = True) teplé tělo, které zakryje hrany za sebou. Bere hotovou
    pózu tvora, takže ji jde postavit i vedle něj (předkové) nebo rozžehnout hrany přímo na jeho zbroji."""
    INNER = 0.30                                              # síla hran uvnitř obrysu

    def __init__(self, st, body: Creature, copies: int, name: str, filled: bool = False) -> None:
        skin = body.skin
        self.body, self.faces, self.solid = body, np.asarray(skin.faces), skin.solid
        rest = np.round(skin.vertices[:self.solid] * 2000).astype(np.int64)
        _, weld = np.unique(rest, axis=0, return_inverse=True)
        weld, normal, sides = weld.ravel(), self._normals(skin.vertices), {}
        for f, face in enumerate(self.faces):
            for a, b in zip(face, np.roll(face, -1)):
                sides.setdefault(tuple(sorted((int(weld[a]), int(weld[b])))), []).append((f, a, b))
        edges = [(s[0][1], s[0][2], s[0][0], s[1][0]) for s in sides.values()
                 if len(s) == 2 and s[0][1] != s[0][2] and normal[s[0][0]] @ normal[s[1][0]] < 0.8]
        self.a, self.b, self.f, self.g = np.array(edges, np.int64).T
        self.draw = Quads(st, copies * len(edges), name)
        self.flesh = Quads(st, copies * len(self.faces) * 2, name + "_telo", solid=True) if filled else None
        self.copies = []                                      # (posun, měřítko, síla, odkud a kam svítí nad patou, šířka linky)
        st.tickers.append(self)

    def _normals(self, vertices) -> np.ndarray:
        p = vertices[self.faces]
        n = np.cross(p[:, 2] - p[:, 0], p[:, 3 if p.shape[1] > 3 else 1] - p[:, 1 if p.shape[1] > 3 else 0])
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

    def tick(self, st) -> None:
        if st.drawn(st.time):
            cam = np.array(tuple(st.cam.matrix_world.translation), np.float32)
            root = np.array((self.body.pos.x, self.body.pos.y, self.body.ground), np.float32)
            for copy in self.copies:
                self._copy(cam, root, *copy)
        self.draw.flush()
        if self.flesh:
            self.flesh.flush()

    def _copy(self, cam, root, shift, scale, power, low, high, width) -> None:
        if power < 0.01:
            return
        points = root + np.array(tuple(shift), np.float32) + (self.body.skin.vertices[:self.solid] - root) * scale
        height = (points[:, 2] - root[2] - shift[2]) / scale
        shine = np.clip((height - low) / 0.5, 0, 1) * np.clip((high - height) / 0.5, 0, 1)
        normal = self._normals(points)
        front = np.einsum("ij,ij->i", normal, cam - points[self.faces[:, 0]]) > 0
        if self.flesh:                                        # tělo: vínový stín, jantarové plochy ke světlu
            f = self.faces[front]
            lit = np.clip(0.5 + 0.5 * normal[front] @ np.array((0.45, -0.35, 0.82), np.float32), 0, 1) ** 1.6
            tint = np.zeros((len(f), 4, 4), np.float32)
            tint[:, :, :3] = ((1 - lit)[:, None] * np.array(DEEP) + lit[:, None] * np.array(AMBER))[:, None] * (0.6 + 0.4 * power)
            tint[:, :, 3] = shine[f] * clamp(power * 1.6)
            self.flesh.quads(points[f], tint)
        shine = shine * power
        points = points + (cam - points) * 0.004              # o vlásek před tělem a jeho černou linkou
        seen = front[self.f] | front[self.g]
        rim = front[self.f] ^ front[self.g]
        a, b, strong = self.a[seen], self.b[seen], np.where(rim[seen], 1.0, self.INNER)
        pa, pb = points[a], points[b]
        side = np.cross(pb - pa, cam - pa)
        side *= 0.5 * width / np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
        tint = np.zeros((len(a), 4, 4), np.float32)
        tint[:, :, :3] = PALE
        tint[:, :2, 3], tint[:, 2:, 3] = (shine[a] * strong)[:, None], (shine[b] * strong)[:, None]
        self.draw.quads(np.stack([pa - side, pa + side, pb + side, pb - side], 1), tint)


class Cast:
    """Rychlý náhled (build.py --fast) stíny nekreslí: v záběru se stínem ho nahradí tmavá silueta rytíře promítnutá na dlažbu."""

    def __init__(self, st, body: Creature, floor: float) -> None:
        self.body, self.floor, self.faces = body, floor + 0.012, np.asarray(body.skin.faces)
        self.draw = Quads(st, len(self.faces), "nahradni_stin", solid=True)
        st.tickers.append(self)

    def tick(self, st) -> None:
        if st.drawn(st.time) and shot_of(st.time) == SHADOW:
            ray = np.array(tuple(direction(*LOOK[SHADOW]["sun"][:2])), np.float32)
            points = np.array(self.body.skin.vertices, np.float32)
            points -= ray * ((points[:, 2:] - self.floor) / ray[2])
            tint = np.empty((len(self.faces), 4, 4), np.float32)
            tint[:] = (0.10, 0.065, 0.13, 1.0)
            self.draw.quads(points[self.faces], tint)
        self.draw.flush()


class Arc:
    """Zlatá stopa čepele: pás, který po ní zůstane viset ve vzduchu a pomalu vybledne. Stejně ji kreslí i předkové."""
    LIFE = 1.15

    def __init__(self, st, body: Creature, copies: int, name: str) -> None:
        self.body, self.trace, self.copies, self.on = body, [], [], False
        self.draw = Quads(st, copies * 160, name)
        st.tickers.append(self)

    def tick(self, st) -> None:
        grip, tip = self.body.joint("sword"), self.body.tool(1)
        if self.on:
            self.trace.append((st.time, grip.lerp(tip, 0.42), tip))
        self.trace = [p for p in self.trace if st.time - p[0] < self.LIFE]
        if len(self.trace) > 3 and st.drawn(st.time):
            times = np.array([p[0] for p in self.trace])
            fine = np.linspace(times[0], times[-1], min(160, 5 * len(times)))
            rows = [self._smooth(fine, times, np.array([tuple(p[k]) for p in self.trace])) for k in (1, 2)]
            speed = np.linalg.norm(np.gradient(rows[1], fine, axis=0), axis=1)
            glow = np.clip((speed - 4.0) / 9.0, 0, 1) * np.clip(1 - (st.time - fine) / self.LIFE, 0, 1) ** 1.4
            root = np.array((self.body.pos.x, self.body.pos.y, self.body.ground))
            for shift, scale, power in self.copies:
                if power < 0.01:
                    continue
                low, high = (root + np.array(tuple(shift)) + (row - root) * scale for row in rows)
                tint = np.zeros((len(fine) - 1, 4, 4), np.float32)
                tint[:, :, :3] = GOLD
                tint[:, (1, 2), :3] = PALE
                tint[:, 1, 3], tint[:, 2, 3] = glow[:-1] * power, glow[1:] * power
                tint[:, 0, 3], tint[:, 3, 3] = tint[:, 1, 3] * 0.12, tint[:, 2, 3] * 0.12
                self.draw.quads(np.stack([low[:-1], high[:-1], high[1:], low[1:]], 1), tint)
        self.draw.flush()

    @staticmethod
    def _smooth(fine, times, points) -> np.ndarray:
        """Křivka přes polohy v jednotlivých snímcích (Catmull–Rom), ať rychlý oblouk není lomený."""
        i = np.clip(np.searchsorted(times, fine, "right") - 1, 0, len(times) - 2)
        x = ((fine - times[i]) / (times[i + 1] - times[i]))[:, None]
        p = [points[np.clip(i + k, 0, len(times) - 1)] for k in (-1, 0, 1, 2)]
        return 0.5 * (2 * p[1] + (p[2] - p[0]) * x + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * x ** 2 + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * x ** 3)


class Wave:
    """Srpek světla, který sek vyšle k učni: letí po oblouku, u jeho hole se rozbije. roll = 0 svislý (shora), 90 vodorovný (z boku)."""

    def __init__(self, st, start, goal, t0: float, t1: float, roll: float, size: float, bulge=(0, 0, 0)) -> None:
        self.a, self.b, self.t0, self.t1, self.roll, self.size, self.bulge = V(start), V(goal), t0, t1, math.radians(roll), size, V(bulge)
        self.lines = fx.Trails(st, 90, "add", near=0.6, name="srpek")
        st.tickers.insert(st.tickers.index(self.lines), self)

    def spot(self, w: float) -> kit.Vector:
        return self.a.lerp(self.b, w) + self.bulge * (4 * w * (1 - w))

    def tick(self, st) -> None:
        self.lines.clear()
        w = (st.time - self.t0) / (self.t1 - self.t0)
        if not 0 <= w <= 1:
            return
        at, way = self.spot(w), (self.spot(min(1, w + .02)) - self.spot(w - .02)).normalized()
        flat = way.cross(V((0, 0, 1))).normalized()
        up = flat.cross(way)
        across = up * math.cos(self.roll) + flat * math.sin(self.roll)
        size, power = self.size * (0.55 + 0.45 * ease(min(1, w * 2.5), "out")), min(1.0, w * 8)
        angles = np.linspace(-1.25, 1.25, 29)
        points = np.array([tuple(at + across * (math.sin(a) * size) + way * ((math.cos(a) - 1) * size * 0.9)) for a in angles])
        thin = np.cos(angles / 1.25 * math.pi / 2) ** 0.7
        for width, color, alpha in ((0.62, GOLD, 0.35), (0.26, GOLD, 0.9), (0.09, (1.0, 0.93, 0.75), 1.0)):
            self.lines.line(points, width * size * thin + 0.005, (*color, alpha * power))


class Cloth:
    """Prapor ze hry (červené sukno se zlatým znakem rodiče a potomka) jako mřížka, kterou vlní vítr. Drží za horní okraj, nebo za žerď."""
    ART = ("ooooooooo", "orrrrrrro", "orrrrrrro", "orgggggro", "orgrrrgro", "orgggggro", "orrrgrrro", "orrrgrrro", "orrrgrrro",
           "orgggggro", "orgrrrgro", "orgggggro", "orrrrrrro", "orrrrrrro", "orrrrrrro", "orrrrrrro", "owrrrrrwo", "oowrrrwoo", ".oowrwoo.", "..ooooo..")
    INK = {"o": "gold", "r": "red", "g": "amber", "w": "wine"}

    def __init__(self, st, top, cell: float = 0.135, seed: int = 0) -> None:
        self.top, self.cell, self.seed, self.gale = V(top), cell, seed, 0.0
        self.cols, self.rows = len(self.ART[0]), len(self.ART)
        faces, colors = [], []
        for r, line in enumerate(self.ART):
            for c, ink in enumerate(line):
                if ink != ".":
                    k = r * (self.cols + 1) + c
                    faces.append((k, k + self.cols + 1, k + self.cols + 2, k + 1))
                    colors.append(kit.col(self.INK[ink]))
        self.mesh = bpy.data.meshes.new("prapor")
        self.mesh.from_pydata([(0, 0, 0)] * ((self.cols + 1) * (self.rows + 1)), [], faces)
        paint_faces(self.mesh, colors)
        self.obj = st.add("prapor", self.mesh, st.toon)
        st.box((self.cols * cell + 0.3, 0.09, 0.09), self.top + V((0, 0, -0.02)), "umber")
        self.r, self.c = np.meshgrid(np.arange(self.rows + 1), np.arange(self.cols + 1), indexing="ij")
        st.tickers.append(self)

    def tick(self, st) -> None:
        t, down = st.time, self.r / self.rows
        push = 0.10 + 0.05 * noise(t * 0.6, self.seed) + 0.42 * self.gale
        wave = np.sin(down * 6.5 - t * (2.6 + 2.0 * self.gale) + self.c * 0.35 + self.seed) * (0.055 + 0.07 * self.gale)
        y = self.top.y - 0.06 - down ** 1.4 * push * 1.6 - down * np.abs(wave) * 1.3 - 0.02 * np.sin(self.c * 1.4 + self.seed + t) * down
        x = self.top.x + (self.c - self.cols / 2) * self.cell + down * (0.05 * math.sin(t * 1.1 + self.seed) + 0.12 * self.gale * math.sin(t * 5 + self.seed))
        z = self.top.z - self.r * self.cell * (1 - 0.16 * self.gale * down)
        self.mesh.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel())
        self.mesh.update()


class Pennant:
    """Dlouhý praporec na žerdi nad hradbou, vlaje po větru."""

    def __init__(self, st, foot, tall: float = 3.1, long: float = 2.7, seed: int = 0) -> None:
        self.foot, self.tall, self.long, self.seed, self.gale = V(foot), tall, long, seed, 0.0
        st.box((0.10, 0.10, tall), self.foot, "umber")
        st.box((0.20, 0.20, 0.16), self.foot + V((0, 0, tall)), "gold")
        self.n = 16
        faces = [(k * 3 + j, k * 3 + j + 1, k * 3 + j + 4, k * 3 + j + 3) for k in range(self.n) for j in (0, 1)]
        self.mesh = bpy.data.meshes.new("praporec")
        self.mesh.from_pydata([(0, 0, 0)] * ((self.n + 1) * 3), [], faces)
        paint_faces(self.mesh, [kit.col("red" if i % 2 else "wine") for i in range(len(faces))])
        self.obj = st.add("praporec", self.mesh, st.toon)
        st.tickers.append(self)

    def tick(self, st) -> None:
        s = np.linspace(0, 1, self.n + 1)
        t, wild = st.time, 0.16 + 0.12 * self.gale
        sway = np.sin(s * 7.5 - t * (4.2 + 2.5 * self.gale) + self.seed) * wild * s ** 0.7
        sag = -0.55 * (1 - 0.8 * self.gale) * s ** 1.6 + np.sin(s * 5 - t * 3.6 + self.seed * 2) * 0.10 * s
        x, y = self.foot.x + s * self.long * 0.93, self.foot.y - s * self.long * 0.25 + sway
        z = self.foot.z + self.tall - 0.32 + sag
        half = 0.30 * (1 - 0.82 * s)
        co = np.stack([np.stack([x, y, z + half * k], -1) for k in (1, 0, -1)], 1)
        self.mesh.vertices.foreach_set("co", co.astype(np.float32).ravel())
        self.mesh.update()


# ------------------------------------------------------------------------------------------------------------- průchod s brněními
AISLE, CROOKED, GAP = 610.5, -30.4, 1.1                       # osa průchodu (stojí stranou od arény), brnění s nakřivenou přilbou, místo pro učně vedle něj
GATE = -37.1                          # brána, kterou učeň do průchodu vejde
FIXED = HELMET + 1.0                                          # kdy učeň začne přilbu rovnat


class Boxes:
    """Kvádry s černou linkou v jedné síti: (střed, rozměry, barva[, natočení])."""

    def __init__(self, st, name: str, parts: list) -> None:
        corners = [V((x, y, z)) for z in (-.5, .5) for y in (-.5, .5) for x in (-.5, .5)]
        sides = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        self.objs = []
        for grow, material in ((0.0, st.toon), (0.024, _line_material())):
            points, faces, colors = [], [], []
            for at, size, color, *turn in parts:
                turn, n = turn[0] if turn else kit.Matrix.Identity(3), len(points)
                points += [V(at) + turn @ V([c * (d + grow) for c, d in zip(corner, size)]) for corner in corners]
                faces += [tuple(n + i for i in (side[::-1] if grow else side)) for side in sides]
                colors += [kit.col(color)] * 6
            mesh = bpy.data.meshes.new(name)
            mesh.from_pydata(points, [], faces)
            paint_faces(mesh, colors)
            self.objs.append(st.add(name + ("_linka" if grow else ""), mesh, material, shadow=not grow))

    def pose(self, matrix) -> None:
        for obj in self.objs:
            obj.matrix_world = matrix


def limb(a, b, width: float, color: str) -> tuple:
    a, b = V(a), V(b)
    return (a + b) / 2, (width, width, (b - a).length + width * 0.6), color, (b - a).to_track_quat("Z", "Y").to_matrix()


#: Prázdné brnění, čelem k +X: vztyčený meč v pravici, levá pěst v bok. Je to obyčejná výzdoba velikosti člověka, ne rytíř.
SUIT = [((0, 0, .06), (.72, .80, .12), "slate"), *(((.04, y, .19), (.30, .17, .14), "dusk") for y in (-.13, .13)),
        *(((0, y, .43), (.17, .15, .36), "ash") for y in (-.13, .13)), *(((.09, y, .44), (.05, .13, .10), "gold") for y in (-.13, .13)),
        ((0, 0, .68), (.31, .46, .16), "dusk"), ((.16, 0, .60), (.03, .15, .30), "wine"), ((0, 0, .78), (.33, .48, .07), "gold"),
        ((0, 0, .98), (.34, .47, .36), "ash"), ((.175, 0, 1.0), (.03, .16, .16), "gold"), ((0, 0, 1.17), (.20, .24, .06), "night"),
        *(((0, y, 1.10), (.30, .20, .17), "dusk") for y in (-.32, .32)),
        limb((0, -.36, 1.05), (.03, -.40, .84), .13, "ash"), limb((.03, -.40, .84), (.32, -.33, .90), .12, "ash"), ((.36, -.33, .90), (.15, .15, .15), "dusk"),
        limb((0, .36, 1.05), (-.05, .56, .86), .13, "ash"), limb((-.05, .56, .86), (.05, .31, .74), .12, "ash"), ((.06, .29, .74), (.15, .14, .15), "dusk"),
        ((.36, -.33, .76), (.06, .06, .14), "umber"), ((.36, -.33, 1.01), (.08, .30, .06), "gold"), ((.36, -.33, 1.38), (.03, .085, .70), "mist")]
#: Přilba bez rohů; počátek je na krku, aby se kolem něj dala naklonit a otočit.
HELM = [((0, 0, .17), (.35, .35, .33), "ash"), ((0, 0, .35), (.27, .27, .05), "ash"), ((.172, 0, .19), (.02, .27, .05), "black"), ((.18, 0, .09), (.03, .05, .15), "gold"),
        ((0, 0, .02), (.38, .38, .05), "gold"), ((-.03, 0, .43), (.32, .06, .14), "red")]
NECK = 1.21


class Hall:
    """Otevřený průchod mezi hradbami, kterým se z Citadely přichází k aréně: dvě řady prázdných brnění. Ve hře vede do arény
    portál z kraje Citadely; průchod proto stojí stranou a s arénou se v obraze nepotká."""

    def __init__(self, st, floor: float) -> None:
        self.floor, self.objs = floor, []
        before = set(bpy.data.objects)
        cells = [(i, j) for i in range(10) for j in range(28)]
        mesh = bpy.data.meshes.new("dlazba")
        mesh.from_pydata([(AISLE - 5 + i + a, -45 + j + b, floor) for i, j in cells for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], [],
                         [tuple(range(4 * k, 4 * k + 4)) for k in range(len(cells))])
        tones = [kit.mix(kit.col("dusk"), kit.col("ash"), 0.25 + 0.30 * ((i + j) % 2) + 0.12 * math.sin(i * 12.9 + j * 78.2)) for i, j in cells]
        paint_faces(mesh, [kit.mix(kit.col("wine"), kit.col("slate"), 0.45) if i in (4, 5) else tone for (i, j), tone in zip(cells, tones)])   # běhoun k aréně
        st.add("dlazba", mesh, st.toon)
        for k in range(22):
            st.model("castle_wall", (AISLE - 4.3, -44 + k, floor), 90)
        st.model("gate_open", (AISLE, GATE, floor), 0)
        for x in (-3, -2, 2, 3):
            st.model("castle_wall", (AISLE + x * 1.02, GATE, floor), 0)
        self.rank = [(AISLE + side * 2.0, CROOKED + 2.2 * k) for side in (-1, 1) for k in range(-2, 3)]
        for x, y in self.rank:
            body, helm = Boxes(st, "brneni", SUIT), Boxes(st, "prilba", HELM)
            stand = kit.Matrix.Translation((x, y, floor)) @ kit.Matrix.Rotation(0 if x < AISLE else math.pi, 4, "Z")
            body.pose(stand)
            helm.pose(stand @ kit.Matrix.Translation((0, 0, NECK)))
            if (x, y) == (AISLE - 2.0, CROOKED):
                self.stand, self.helm = stand, helm
        for k in range(-3, 2):                                # prapory citadely na zdi
            y = CROOKED + GAP + 4.4 * k
            Boxes(st, "prapor", [((.04, 0, 1.78), (.05, .86, 1.5), "wine"), ((.05, 0, 2.52), (.08, 1.0, .08), "umber"), ((.05, 0, 1.06), (.05, .86, .07), "gold"),
                                 *(((.06, 0, z), (.04, .40, .06), "gold") for z in (2.05, 1.60)), ((.06, 0, 1.82), (.04, .06, .45), "gold")]) \
                .pose(kit.Matrix.Translation((AISLE - 3.70, y, floor)))
        self.objs = [o for o in bpy.data.objects if o not in before and o.users_scene]
        self.pose = self.stand
        st.tickers.insert(0, self)

    def show(self, on: bool) -> None:
        for obj in self.objs:
            obj.hide_render = not on

    def tick(self, st) -> None:
        self.turn(st.time)

    def turn(self, t: float) -> None:
        """Přilba: visí na stranu, učeň ji srovná (s malým přetažením) – a když odejde, otočí se za ním."""
        lean = key(t, [(FIXED, -21), (FIXED + 0.75, 5, "inout"), (FIXED + 1.15, 0, "inout")])
        look = key(t, [(FIXED, 9), (FIXED + 0.8, 0, "inout"), (RANK + 7.2, 0), (RANK + 7.5, 20, "inout"), (RANK + 7.8, 20), (RANK + 8.4, 58, "inout")])
        self.pose = self.stand @ kit.Matrix.Translation((0, 0, NECK)) @ kit.Matrix.Rotation(math.radians(look), 4, "Z") \
            @ kit.Matrix.Rotation(math.radians(lean), 4, "X")
        self.helm.pose(self.pose)


def rehearse(st, hero, z: float) -> None:
    """Učeň v průchodu: přijde, všimne si přilby, srovná ji, postaví se do řady a odejde."""
    hero.at((AISLE, GATE - 0.8, z), 90)                                            # celý prochází branou, od prvního snímku je vidět
    front = V((AISLE - 0.64, CROOKED - 0.05, z))
    hero.do(0, "walk_to", [V((AISLE - 0.20, -32.6, z)), front], speed=1.2, then=180)
    hero.do(0, "pose", lean=1, blend=0.01)
    hero.do(ASKEW + 1.55, "pose", head=17, lean=5, blend=0.35)                    # nakloní hlavu stejně jako přilba
    hero.do(ASKEW + 1.4, "expression", eyes="open", brows=(0.5, 0.2), mouth="o")
    hero.do(ASKEW + 2.6, "pose", lean=2, blend=0.3)
    hero.do(ASKEW + 2.65, "walk_to", V((AISLE - 1.33, CROOKED - 0.03, z)), speed=0.8, then=180)
    grip = Spot((0.02, 0.178, 0.17), (0, 1, 0), (0.45, 0, 0.9), base=lambda: st.hall.pose)
    hero.do(HELMET + 0.35, "reach", grip, hand="b", attack=0.6, length=2.15, release=0.4)
    hero.do(HELMET + 0.2, "expression", eyes="open", brows=(-0.2, 0.4), mouth="neutral")
    hero.do(HELMET + 2.6, "step", (-0.30, 0.0))
    hero.do(HELMET + 2.7, "pose", lean=-5, blend=0.35)
    hero.do(HELMET + 2.75, "expression", eyes="happy", brows=(0.4, 0), mouth="smile")
    hero.do(HELMET + 2.95, "nod")
    # do řady: couvne vedle brnění, koukne na souseda a postaví se jako on
    hero.do(RANK - 1e-4, "place", (AISLE - 1.05, CROOKED + GAP - 0.25, z), 60)
    hero.do(RANK + 0.05, "walk_to", V((AISLE - 1.74, CROOKED + GAP, z)), speed=0.8, face="keep", then=0)
    hero.do(RANK + 0.05, "expression", eyes="open", brows=(0.3, 0), mouth="smile")
    hero.do(RANK + 0.05, "pose", lean=0, blend=0.2)
    hero.do(RANK + 1.25, "pose", lean=3, nod=-0.1, staff="b", blend=0.3)          # soused má meč v druhé ruce: přehmátne
    hero.do(RANK + 2.65, "pose", lean=1, arm_a=(6, 40, 64, 20), staff="b", blend=0.3)   # loket nejdřív do strany, ať předloktí nejde tělem
    hero.do(RANK + 2.95, "pose", lean=-7, nod=0.22, arm_a=(4, 100, 52, 88), hand_a="fist", staff="b", blend=0.4)
    hero.do(RANK + 2.8, "expression", eyes="half", brows=(-0.7, 0.9), mouth="frown")
    hero.do(RANK + 4.85, "expression", eyes="happy", brows=(0.5, 0), mouth="grin")
    hero.do(RANK + 5.0, "pose", lean=2, staff="b", blend=0.4)
    hero.do(RANK + 5.2, "walk_to", [V((AISLE - 0.80, CROOKED + GAP + 0.75, z)), V((AISLE - 0.30, CROOKED + 6.5, z))], speed=1.15)
    hero.do(RANK + 7.1, "pose", blend=0.2)                                         # mimo obraz si hůl vrátí do levé ruky


def arrive(st, t: float) -> None:
    """Kam se učeň v průchodu dívá a jak drží hůl, když napodobuje brnění."""
    hero, helm = st.hero, st.hall.pose @ V((0, 0, 0.2))
    neighbour = V((AISLE - 2.0, CROOKED, NECK + 0.25))
    if t < ASKEW - 0.4:                                       # prohlíží si řady, které míjí
        hero.watch(V((AISLE + 2.0, hero.pos.y + 2.2, 1.5)) if 1.9 < t < 3.5 else V((AISLE - 0.6, hero.pos.y + 4.0, 1.5)))
    elif t < RANK:
        hero.watch(helm)
    elif t < RANK + 2.7:
        hero.watch(neighbour if t > RANK + 0.9 else V((AISLE + 1.50, CROOKED + GAP, 1.3)))
    elif t < RANK + 3.85:
        hero.watch(V((AISLE + 3.50, CROOKED + GAP, 1.75)))
    elif t < RANK + 4.35:
        hero.watch(neighbour)                                 # jen očkem: dělá to dobře?
    elif t < RANK + 4.9:
        hero.watch(V((AISLE + 3.50, CROOKED + GAP, 1.75)))
    else:
        hero.watch(V((AISLE - 0.30, CROOKED + 9.0, 1.3)))
    if RANK + 2.85 < t < RANK + 7.1:                          # drží ji svisle před ramenem jako meč; při odchodu ji nakloní před sebe
        lift, away = ramp(t, RANK + 2.85, RANK + 3.35), ramp(t, RANK + 5.0, RANK + 5.6)
        root = hero.body_point(0, 0, 60)
        fore, side = (hero.body_point(0, -10, 60) - root).normalized(), (hero.body_point(-10, 0, 60) - root).normalized()
        hero.set(reach_b=hero.chest_world() + fore * (0.18 + 0.14 * lift) + side * 0.37 + V((0, 0, -0.24 + 0.06 * lift)), staff_plant=False,
                 staff_rot=20 * away)


# -------------------------------------------------------------------------------------------------------------------- stavba
def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r7")
    player = place.player
    for lamp in place.lamps:                                  # louče proti slunci jen doutnají, ať je hradba ve fialovém stínu
        lamp.data.energy *= 0.15
    st.sun_disc = Sun(st, 90, 12, 5.0)
    st.box((3.0, 1.2, CROWN - 3.40), (10.5, -1.5, 3.40), "dusk")                  # koruna brány dostala rovný podstavec pro sochu
    st.banners = [Cloth(st, (x, -2.10, 2.92), seed=k * 2 + 1) for k, x in enumerate((6.4, 14.6))]
    st.pennants = [Pennant(st, (x, y, 2.95), seed=k * 3) for k, (x, y) in enumerate(((1.0, -2.6), (20.5, -2.6), (20.5, -9.0), (0.5, -9.0)))]
    for name, azimuth, far, size in (("far_mountain_0", 128, 210, 1.5), ("far_mountain_2", 52, 215, 1.6), ("far_hills_0", 100, 150, 1.4),
                                     ("far_hills_1", 70, 140, 1.5), ("far_hills_0", 160, 140, 1.6), ("far_hills_1", 210, 135, 1.6),
                                     ("far_mountain_1", 245, 210, 1.6), ("far_hills_0", 275, 130, 1.5), ("far_hills_1", 320, 135, 1.6), ("far_hills_0", 10, 135, 1.6)):
        st.model(name, V((10.5, -8.0, -1.0)) + direction(azimuth, 0) * far, azimuth + 90, size)
    st.life = nature.alive(st, place, "day", clouds=False, birds=False, leaves=False, motes=False, wind=0.8)
    st.motes = vfx.Motes(st, (10.5, -9.0, 1.6), (17, 12, 3.2), 150, "dust", seed=4)

    st.hall = Hall(st, player.z)

    # ---- učeň: průchodem s brněními a pak po dlažbě od západu na své místo
    st.hero = hero = Actor(st, "hero", seed=5)
    rehearse(st, hero, player.z)
    hero.do(S - 0.1, "place", (5.6, -14.1, player.z), 15)
    hero.do(S, "walk_to", [V((8.0, -13.7, player.z)), player], speed=0.95, then=90)
    hero.do(S - 0.1, "expression", eyes="open", brows=(0, 0), mouth="neutral")
    hero.do(S, "pose", lean=4, crouch=0.05, blend=0.01)
    hero.do(S + 8.7, "expression", eyes="wide", brows=(0.5, -0.4))
    hero.do(S + 9.2, "pose", lean=-3, nod=0.1, blend=0.5)
    hero.do(RISEN, "expression", eyes="wide", brows=(0.5, -0.5), mouth="o")
    hero.do(FLINCH + 0.15, "expression", eyes="wide", brows=(0.6, -0.6), mouth="o")
    hero.do(FLINCH - 0.4, "pose", lean=-8, crouch=0.18, shrug=0.6, shove=(0, 2.0), blend=0.35)
    hero.do(FLINCH + 1.1, "expression", eyes="open", brows=(-0.4, 0.6), mouth="frown")
    hero.do(STROKE, "pose", lean=2, crouch=0.12, blend=0.4)
    hero.do(TURN + 0.1, "expression", eyes="wide", brows=(0.6, -0.2), mouth="o")
    hero.do(TURN + 1.05, "step", (-0.10, 0.30), prepare=False)                    # rána ho odsune o půl kroku
    hero.do(TURN + 1.2, "expression", eyes="open", brows=(-0.6, 0.8), mouth="frown")
    hero.do(LEAP_AT, "pose", lean=6, crouch=0.30, blend=0.5)

    # ---- rytíř a jeho neviditelný předobraz: předkové jsou obrysy předobrazu, který dělá totéž co on – až na konec seku
    st.knight = knight = Creature(st, "inheritance_knight", seed=7).at(SPOT, facing=-90)
    st.elder = elder = Creature(st, "inheritance_knight", seed=7, tag="predobraz").at(SPOT, facing=-90)
    elder.visible = False
    for body, end in ((knight, CHANGED), (elder, INHERITED)):
        body.style = {**body.style, "idle": 0.4, "whip_speed": 0.75}
        acts = {"wake": WAKE, "roar": SHOUT, "stroke": end, "leap_off": LEAP}
        body.acts = {**body.acts, **(acts if body is knight else {name: {**a, "events": []} for name, a in acts.items()})}   # předobraz je němý
        body.do(S - 1.0, "wake")
        body.do(ROAR_IN, "roar")
        body.do(SWING, "stroke")
    knight.do(LEAP_AT, "leap_off")
    st.kin = Contour(st, elder, len(KINDRED), "predkove", filled=True)
    st.armour = Contour(st, knight, 1, "zar_zbroje")
    if os.environ.get("CINE_FAST") == "1":
        st.cast = Cast(st, knight, player.z)
    st.kin_arc, st.own_arc = Arc(st, elder, len(KINDRED), "stopy_predku"), Arc(st, knight, 1, "stopa_mece")
    st.gift = fx.Soft(st, 700, "glow", "add", size=[(0, 0.4), (0.3, 1), (1, 0.3)], colors=["white", "yellow", "gold"], drag=0.0, stretch=0.05, name="dar")
    st.breath = fx.Soft(st, 500, "soft", "mix", size=[(0, 0.4), (1, 2.2)], alpha=[(0, 0), (0.2, 0.17), (0.6, 0.10), (1, 0)], colors=["cream", "tan"], drag=0.6,
                        turbulence=1.2, seed=6, name="rev")
    head = player + V((0.05, 0.42, 1.95))
    hit = SWING + 2.95
    st.waves = [Wave(st, SPOT + V((dx, -1.2, 1.2)), head + V((dx * 0.04, 0, 0)), hit - 0.72 + lag, hit + lag, 0, 1.25, (dx * 0.25, 0, 1.6))
                for dx, lag in ((-3.4, 0.0), (3.4, 0.09))]
    side = player + V((0.62, 0.34, 1.0))
    st.waves.append(Wave(st, SPOT + V((3.6, -2.0, 0.6)), side, TURN + 0.25, TURN + 1.05, 90, 1.35, (3.4, 0, -0.4)))
    st.blows = [(hit, head, 0.8), (TURN + 1.05, side, 1.4)]
    st.sparks = vfx.Sparks(st, ground=0.05, seed=3)
    st.flash = vfx.Flash(st, head, "gold", power=0.10, size=0.5, length=0.5)
    st.dust = vfx.Dust(st, "mist", ground=0.0, seed=3)
    st.high_dust = vfx.Dust(st, "mist", ground=CROWN, seed=8)


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    spirits(st, t)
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
    hero, knight, elder = st.hero, st.knight, st.elder
    chest = hero.chest_world()
    helm = knight.head() + V((0, 0, -0.3))
    # --- učeň: rozhlíží se po hradbách → do slunce → stín u bot → rytíř → meč shora → meč z boku
    if t < S:
        arrive(st, t)
    elif t < S + 5.2:
        hero.watch(V((14.5, -2.0, 2.6)) if S + 2.2 < t < S + 4.0 else V((10.5, -2.0, 3.0)))
    elif t < S + 8.5:
        hero.watch(V((10.5, -2.0, 4.6)))
    elif t < S + 10.6:
        hero.watch(V((10.6, -11.3, 0.1)))                     # odkud se to tu vzalo?
    elif KIN + 1.2 < t < KIN + 2.4:
        hero.watch(SPOT + KINDRED[1][0] + V((0, 0, 3)))
    else:
        hero.watch(helm)
    # kryt: nejdřív jen pevný úchop, pak hůl napříč nad hlavu a nakonec k pravému boku; druhá ruka drží tyč tam, kde opravdu je
    if t > FLINCH + 0.5:
        over, aside = ramp(t, SWING + 0.45, SWING + 1.45), ramp(t, TURN + 0.05, TURN + 0.85)
        ready = ramp(t, LEAP_AT + 0.2, LEAP_AT + 0.9)
        jolt, push = pulse(t, st.blows[0][0], 0.45, 0.12) * (1 - aside), pulse(t, st.blows[1][0], 0.7, 0.1)
        place = V((-0.16, 0.36, -0.10)).lerp(V((-0.36, 0.38, 0.64 - 0.10 * jolt)), over)
        place = place.lerp(V((0.36 - 0.08 * push, 0.42, -0.14)), aside).lerp(V((-0.10, 0.38, 0.02)), ready)
        hold = hero.hand_world("a")
        shaft = (hero.staff_top() - hold).normalized()
        if once(st, "uchop", t, FLINCH + 0.5):
            st.free = hero.hand_world("b") - chest
        close = ramp(t, FLINCH + 0.5, FLINCH + 1.05)
        hero.set(reach_a=chest + place, reach_b=(chest + st.free).lerp(hold + shaft * (0.17 + 0.41 * over * (1 - aside) + 0.11 * aside), close), hand_b="fist")
        if t >= STROKE - 1.2 / st.fps:                         # přechod do nesené hole se schová do střihu
            hero.set(arm_a=(90 * over, 10 * over, 30 * over), staff_plant=False, staff_rot=16 * over * (1 - aside),
                     staff_tilt=-125 * over * (1 - aside) + 26 * aside * (1 - ready) - 18 * ready,
                     crouch=0.12 * jolt + 0.10 * push, tilt=5 * push)
    for k, (when, at, force) in enumerate(st.blows):
        if once(st, f"rana{k}", t, when):
            st.sparks.burst(at, int(46 * force), 3.2 * force, 1.4, 0.02, 0.8)
            st.flash.fire(at)
            if k:
                st.dust.burst((hero.pos.x + 0.2, hero.pos.y, 0.05), 0.2, 0.35)

    # --- rytíř
    man = chest if t > S + 12.5 else None
    knight.watch(man)
    elder.watch(man)
    if t >= OFF:
        at = leap_path(t)
        knight.pos = V((at.x, at.y, 0.0))
        knight.goal = at.copy()
    if once(st, "stit", t, S + 14.5):
        st.high_dust.burst((10.5, -2.0, CROWN + 0.03), 0.5, 0.45)
    if once(st, "odraz", t, OFF + 0.02):
        st.high_dust.burst((10.5, -1.7, CROWN + 0.03), 0.6, 0.9)
    # řev rozvíří prach na dlažbě a opře se do praporů
    voice = ROAR_IN + 1.72
    gale = ramp(t, voice, voice + 0.5) * (1 - ramp(t, voice + 4.2, voice + 6.4))
    for flag in st.banners + st.pennants:
        flag.gale = gale
    if voice < t < voice + 4.2 and st.drawn(t) and st.pulse():
        mouth, blow = knight.eye() + V((0, -0.45, -0.05)), V((0.10, -0.90, -0.05))
        for k in range(4):                                    # řev je vidět: chomáče dechu z hledí ven
            fan = V((noise(t * 41 + k * 3, 51 + k), 0.3 * noise(t * 37 + k, 61 + k), noise(t * 43 + k * 5, 71 + k)))
            st.breath.emit(1, mouth + fan * 0.3, velocity=(blow + fan * 0.9) * 5.0, size=0.62, life=0.9, variety=0.5, power=1.0)
            st.high_dust.soft.emit(1, SPOT + V((1.6 * fan.x, -0.5, 0.06)), velocity=(3.0 * fan.x, -2.6, 0.5), speed=0.5, size=0.16, life=1.1, variety=0.5)
        for k in range(2):
            x = 10.5 + 8.0 * noise(t * 9.1 + k * 7, 3 + k)
            st.dust.soft.emit(1, (x, -4.0 - 3.0 * abs(noise(t * 7.7, 8 + k)), 0.10), velocity=(0.25 * (x - 10.5), -4.2, 0.35), speed=0.5, size=0.20,
                              life=1.5, variety=0.5)


def spirits(st, t: float) -> None:
    """Předkové: rozsvítí se od nohou vzhůru, při řevu se jejich světlo přelije do rytíře, k seku se vrátí a pak zhasnou."""
    voice = ROAR_IN + 1.72
    st.kin.copies, st.kin_arc.copies = [], []
    for k, (shift, size, born) in enumerate(KINDRED):
        rise = ramp(t, born, born + 0.9, "out")
        leave = ramp(t, voice + 1.1 + 0.4 * k, voice + 2.7 + 0.4 * k)                    # světlo z nich odteče od nohou k mečům
        back = ramp(t, SWING - 0.1 + 0.08 * k, SWING + 0.7 + 0.08 * k) * (1 - ramp(t, TURN + 0.2, TURN + 1.4))
        if t < SWING - 0.1:
            low, high, power = -0.6 + 6.4 * leave, -0.5 + 7.0 * rise, 0.85 + 0.25 * pulse(t, born, 1.4, 0.4)
        else:
            low, high, power = -0.6, 6.5, 0.9 * back
        st.kin.copies.append((shift, size, power, low, high, 0.05))
        st.kin_arc.copies.append((shift, size, back))
        if 0.02 < leave < 0.98 and t < SWING and st.drawn(t) and st.pulse():
            source = SPOT + shift + V((0, 0, clamp(low + 0.4, 0.2, 5.0) * size))
            heart = st.knight.center()
            for _ in range(5):
                a = V((noise(t * 31 + _ * 5, 11 + k), noise(t * 29 + _ * 3, 21 + k), noise(t * 33 + _, 31 + k)))
                at = source + a * 0.8
                st.gift.emit(1, at, velocity=(heart - at) / 0.85 + a * 0.4, size=0.12, life=0.95, variety=0.1, power=1.0)
    glow = ramp(t, voice + 1.9, voice + 4.2) * (1 - 0.72 * ramp(t, FLINCH, STROKE + 0.3))
    glow = max(glow, 0.95 * ramp(t, SWING + 2.3, SWING + 3.0) * (1 - 0.7 * ramp(t, TURN + 1.0, TURN + 2.0)))
    st.armour.copies = [(V((0, 0, 0)), 1.0, glow, -9.0, 9.0, 0.045)]
    st.own_arc.copies = [(V((0, 0, 0)), 1.0, 1.0)]
    st.kin_arc.on = st.own_arc.on = SWING + 1.6 < t < TURN + 1.0


# ------------------------------------------------------------------------------------------------------------ světlo a kamera
#: Světlo záběru: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, kotouč slunce
#: (azimut, výška, poloměr) a světla postav (klíč, obrys, výplň). Slunce je pořád za branou; výška se mění podle délky stínu.
DUSKY = dict(sun=(90, 30, (1.0, 0.66, 0.36), 1.6, 1.08), shade=(0.125, 0.105, 0.21), rim=(75, 25, "gold", 0.45),
             sky=((0.86, 0.44, 0.20), (0.36, 0.22, 0.29), (0.10, 0.10, 0.20)), fog=(0.62, 14.0, 130.0, (0.52, 0.29, 0.21)),
             grade=(1.02, 0.99, 0.98), disc=(90, 12, 5.0), figure=(1.0, 1.5, 1.0), knight=0.8)
LATE = {**DUSKY, "shade": (0.11, 0.09, 0.19), "sky": ((0.66, 0.29, 0.15), (0.24, 0.14, 0.23), (0.06, 0.06, 0.15)),
        "fog": (0.66, 14.0, 120.0, (0.34, 0.18, 0.17))}
HALL = {**DUSKY, "sun": (42, 32, (1.0, 0.64, 0.36), 1.3, 1.0), "shade": (0.135, 0.115, 0.225), "figure": (0.75, 1.4, 1.0), "knight": 0.1}
LOOK = {PASSAGE: HALL, ASKEW: HALL, HELMET: HALL, RANK: HALL, COURT: {**DUSKY, "disc": (96.5, 10.5, 6.6), "knight": 0.1, "shade": (0.075, 0.062, 0.14)}, FACE: DUSKY, SHADOW: {**DUSKY, "sun": (90, 41, (1.0, 0.66, 0.36), 1.9, 1.2), "disc": (97, 19, 5.5)},
        RISEN: {**DUSKY, "disc": (118, 35, 9.5)}, KIN: {**LATE, "disc": (91, 25, 9.5)}, ROAR: {**LATE, "disc": (100, 35, 11.5)},
        FLINCH: LATE, STROKE: {**LATE, "disc": (92, 19, 7.0)}, TURN: LATE, LEAP_AT: {**LATE, "disc": (98, 39, 10.5)}}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    if getattr(st, "lit", None) == shot:
        return
    st.lit, look = shot, LOOK[shot]
    st.hall.show(shot < COURT)
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.knight.mat.node_tree.nodes["hero"].outputs[0].default_value = look["knight"]
    *way, st.sun_disc.radius = look["disc"]
    st.sun_disc.way = direction(*way)
    st.contrast(0.006, 0.86)
    st.painted_clouds(0.55)


def shoot(st, t: float) -> None:
    hero, knight = st.hero, st.knight
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot, shake = shot_of(t), knight.jolt(0.05)
    st.focus(None)
    if shot == PASSAGE:                                       # učeň projde branou proti kameře, ta přeletí nad přilby a jede podél nich
        w, y = ramp(t, 1.3, 3.3, "inout"), hero.pos.y + 3.0 - 0.6 * ease((t - PASSAGE) / (ASKEW - PASSAGE), "sine")
        at = V((AISLE + 0.75, -31.7 + 0.25 * t, 1.75)).lerp(V((AISLE + 4.7, y, 2.25)), w) + V((0, 0, 0.5 * math.sin(math.pi * w)))
        st.camera(at + breath * 0.02, V((AISLE + 0.15, GATE + 0.9, 1.0)).lerp(V((AISLE - 0.6, y - 2.75, 1.06)), w), 44 - 4 * w)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == ASKEW:
        w = ease((t - ASKEW) / (HELMET - ASKEW), "sine")
        at = V((AISLE - 0.65, CROOKED + 2.6, 1.42)).lerp(V((AISLE - 0.95, CROOKED + 2.25, 1.4)), w)
        st.camera(at + breath * 0.015, V((AISLE - 1.28, CROOKED, 1.17)), 50 - 3 * w)
    elif shot == HELMET:
        w = ease((t - HELMET) / (RANK - HELMET), "sine")
        at = V((AISLE - 1.72, CROOKED + 1.52, 1.46)).lerp(V((AISLE - 1.60, CROOKED + 1.46, 1.44)), w)
        st.camera(at + breath * 0.01, V((AISLE - 1.60, CROOKED, 1.32)), 60)
    elif shot == RANK:                                        # čelem k řadě; když učeň odejde, kamera se přisune k přilbě
        w = ramp(t, RANK + 5.4, COURT + 0.6, "sine")
        at = V((AISLE + 2.1, CROOKED + 1.35, 1.10)).lerp(V((AISLE + 0.5, CROOKED + 0.95, 1.28)), w)
        st.camera(at + breath * 0.015, V((AISLE - 1.9, CROOKED + 1.0, 1.05)).lerp(V((AISLE - 1.9, CROOKED + 0.25, 1.22)), w), 50 - 8 * w)
    elif shot == COURT:
        w = ease((t - S) / (FACE - S), "sine")
        at = V((16.2, -25.2, 2.9)).lerp(V((13.0, -22.6, 2.3)), w)
        look = V((9.3, -8.0, 2.65)).lerp(V((10.3, -8.0, 2.85)), w)
        st.camera(at + breath * 0.02, look, 60)
    elif shot == FACE:
        w = ease((t - FACE) / (SHADOW - FACE), "sine")
        at = V((12.3, -9.7, 1.0)).lerp(V((12.0, -10.2, 1.05)), w)
        st.camera(at + breath * 0.02, hero.pos.lerp(V((10.5, -12.5, 0)), 0.35 + 0.5 * w) + V((0.1, 0, 1.12)), 46 - 3 * w)
        st.focus((hero.head_world() - at).length, 2.8)
    elif shot == SHADOW:
        w = ramp(t, SHADOW + 0.7, SHADOW + 3.1, "sine")
        at = V((12.4, -15.3, 2.9)).lerp(V((12.1, -15.9, 1.7)), w)
        low, far = V((10.7, -9.7, 0.0)) - at, V((10.2, -1.5, 6.0)) - at
        st.camera(at + breath * 0.015, at + low.normalized().lerp(far.normalized(), w), 52 - 8 * w)
        st.focus(key(t, [(SHADOW + 0.7, low.length), (SHADOW + 2.4, far.length, "inout")]), 2.8)
    elif shot == RISEN:
        w = ramp(t, RISEN + 0.25, RISEN + 1.3, "inout")       # od nohou odjede, až je rytíř vidět celý; teprve pak se mu rozsvítí oči
        near = ease((t - RISEN - 1.2) / (KIN - RISEN - 1.2), "sine")
        at = V((13.9, -7.6, 0.8)).lerp(V((14.9, -9.9, 0.7)), w).lerp(V((14.6, -9.5, 0.7)), near)
        st.camera(at + breath * 0.015 + shake, V((10.45, -1.5, 4.3 + 1.5 * w)) + shake, 44 + 17 * w)
    elif shot == KIN:
        w = ease((t - KIN) / (ROAR - KIN), "sine")
        at = V((11.9, -12.6, 1.0)).lerp(V((11.3, -11.8, 1.0)), w)
        st.camera(at + breath * 0.015, V((10.5, -1.5, 5.4)), 75)
    elif shot == ROAR:
        w = ease((t - ROAR) / (FLINCH - ROAR), "sine")
        a = math.radians(-62 - 22 * w)
        at = V((10.5 + math.cos(a) * 10.6, -1.5 + math.sin(a) * (10.6 - 1.2 * w), 1.0 - 0.2 * w))
        st.camera(at + breath * 0.02 + shake, V((10.5, -1.6, 6.3 + 0.3 * w)) + shake, 62 - 4 * w)
    elif shot == FLINCH:
        w = (t - FLINCH) / (STROKE - FLINCH)
        at = V((11.95, -10.2, 0.72)).lerp(V((11.7, -10.55, 0.8)), ease(w, "sine"))
        st.camera(at + breath * 0.02, V((10.45, -12.5, 1.15)), 46)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == STROKE:
        w = ease((t - STROKE) / (TURN - STROKE), "sine")
        at = V((12.0, -15.6, 1.0)).lerp(V((12.3, -15.2, 0.95)), w)
        st.camera(at + breath * 0.015, V((10.2, -2.0, 4.95)), 66 - 2 * w)
    elif shot == TURN:
        w = ease((t - TURN) / (LEAP_AT - TURN), "sine")
        at = V((11.05, -9.55, 1.1)).lerp(V((10.85, -9.85, 1.0)), w)
        st.camera(at + breath * 0.02, V((10.62, -12.45, key(t, [(TURN, 1.42), (TURN + 0.3, 1.42), (TURN + 1.1, 1.24)], "sine"))), 56 - 6 * w)
    else:
        w = ramp(t, LEAP_AT, DARK, "sine")
        at = V((12.0, -15.6, 0.62)).lerp(V((11.6, -14.9, 0.5)), w)
        fly = leap_path(t) + V((0, 0, 2.3))
        look = V((10.35, -1.5, 5.3)).lerp(V((10.4, fly.y, fly.z)), 0.80 * ramp(t, OFF - 0.05, OFF + 0.9, "sine"))
        st.camera(at + breath * 0.012, look, 76)

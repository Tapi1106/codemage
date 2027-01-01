"""Nástup Lavinového Golema – Smyčkové hory, aréna boss_r3. Film o opakování: třikrát sníh na hlavu, tři rány ve stejném rytmu, řev
s lavinou a čtvrtá rána, která nepřijde.

Modrý horský večer, na štítech dohasíná poslední růžová, padá sníh. Aréna leží na vrcholu, učeň se do ní vyšplhá přes skalní okraj.
Sníh z větve mu dvakrát spadne na hlavu a on se dvakrát stejně oklepe; potřetí už ví a uhne. Totéž se pak stane s golemem: tři rány,
tři kamínky na skalce vedle učně. Zasněžená hromada na svahu je po každé ráně o kus blíž. Po řevu se vše opakuje s kroky golema: tři
stejné záběry po sobě, stejná noha, stejná rána, jen golem je pokaždé blíž. Rytmus ran je v obou kolech stejný: jedna za BEAT vteřin.

   0,0–6,4   PŘES OKRAJ: nad skalami jen růžové nebe. Ruka, hůl, kapuce a oči; učeň se vytáhne nahoru a seskočí na trávu.
   6,4–10,2  NA VRCHOLU: vydýchá se a vykročí. Přes jeho rameno brána, svah se zasněženou hromadou a štíty.
  10,2–14,4  PRVNÍ HROUDA: celek i se zasněženou větví. Učeň se pod ní zastaví, sníh mu spadne na hlavu, kamera přijede k němu. Oklepe se.
  14,4–17,0  DRUHÁ HROUDA: totéž zblízka, oklepe se úplně stejně.
  17,0–22,0  TŘETÍ HROUDA: znovu celek a nájezd; učeň uhne a je na sebe pyšný. Pak první rána: spadne kamínek a na učně všechen zbylý sníh.
  22,0–24,2  SVAH: druhá rána utrhne sníh kolem brány a hromada se sveze až za skály.
  24,2–26,2  UČEŇ: s čepicí sněhu na hlavě. Pokrčí kolena, třetí ránu ustojí; poslední kamínek spadne.
  26,2–30,4  ZE SNĚHU: hromada v pasece praskne a to, co vypadalo jako skála, vstane.
  30,4–34,2  ŘEV ZBLÍZKA: pěst, druhá pěst, záklon – za hlavou se rozhoří růžový štít.
  34,2–37,2  LAVINA: celek přes učně. Za řvoucím golemem jede ze svahu sníh a zahalí ho, zůstanou jen oči.
  37,2–39,6  UČEŇ: vlna sněhu přes něj přejde, pak v ní uvidí dvě světla.
  39,6–46,2  TŘIKRÁT TOTÉŽ: tři shodné záběry, v každém jedna rána. Učeň se do rytmu přikrčí.
  46,2–48,6  TICHO: učeň se přikrčí i počtvrté, ale rána nepřijde. Otevře oči a zvedne hlavu.
  48,6–51,0  PĚSTI: golem je zvedl nad hlavu. Tma přijde dřív než dopad – úder patří hře.
"""
import math

import bpy
import numpy as np

from film import fx, kit, nature, rigs, vfx
from film.creature import Creature
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location
from scenes.boss_two_headed_wolf import direction, kit_rot, once, paint_faces

V = kit.Vector

META = {
    "id": "boss_avalanche_golem", "duration": 51.0, "order": 102,
    "title": {"cs": "Lavinový Golem", "en": "The Avalanche Golem"},
    "trigger": "boss:avalanche_golem",
    "locations": ["boss_r3"],
    "captions": [
        (1.4, 5.8, "Golem čeká na vrcholu nad průsmykem.", "The Golem waits on the summit above the pass."),
        (40.0, 43.8, "Golem opakuje pořád totéž.", "The Golem repeats the same thing again and again."),
        (44.4, 48.4, "Počítej kola a hlídej, kdy to skončí.", "Count the rounds and watch for when it ends."),
    ],
    "sound": {"music": {"file": "boss_avalanche_golem.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.0}},
}

#: Začátky záběrů.
CLIMB, ABOVE, DROP1, DROP2, DROP3 = 0.0, 6.4, 10.2, 14.4, 17.0
SLOPE, BRACE, RISE, ROAR, WIDE, WAVE = 22.0, 24.15, 26.2, 30.4, 34.2, 37.2
BEAT = 2.2
LOOP = (39.6, 39.6 + BEAT, 39.6 + 2 * BEAT)               # tři shodné záběry
FACE, FISTS = 46.2, 48.6
KNOCKS = (20.4, 20.4 + BEAT, 20.4 + 2 * BEAT)              # tři rány, při kterých golema ještě nikdo nevidí
STEPS = tuple(at + 1.35 for at in LOOP)                    # tři rány, při kterých už ho vidí: vždycky ve stejné chvíli záběru
FOURTH = STEPS[2] + BEAT                                  # tady by měla přijít čtvrtá
DARK = 50.75
SPOT = V((13.7, -4.2, 0.0))                               # kde golem vstane a řve: vpravo od brány, za ním žlab
MARKS = (V((11.9, -4.6, 0)), V((11.75, -6.0, 0)), V((11.6, -7.1, 0)))      # kde stojí ve třech shodných záběrech
SLIDE, BURIED = 33.2, 36.3                                # lavina se utrhne, lavina ho zahalí
SLIP = (KNOCKS[1] + 0.12, KNOCKS[1] + 1.2)               # druhá rána: hromada sjede po svahu
CRACK = RISE + 0.80                                       # hromada praskne: první z ní vyrazí rameno
#: Kde leží zasněžená hromada: před první ránou, po první, po druhé a po třetí.
HEAP = ((16.0, 21.0), (15.6, 12.0), (14.6, 2.6), (SPOT.x, SPOT.y))


LEDGE = V((7.34, -15.5, 0.0))                              # kudy se učeň do arény vyšplhá
PLOPS = (12.1, 15.0, 18.2)                                # hroudy z větve: dvě na hlavu, třetí vedle
SHAKES = (PLOPS[0] + 0.85, PLOPS[1] + 0.85)               # oklepání: pokaždé stejně dlouho po dopadu
ASIDE = V((10.45, -13.32, 0.0))                           # kam uhne před třetí hroudou


def slope(x: float, y: float) -> float:
    """Výška zasněženého svahu kolem paseky: na severu stráň se žlabem, kterým sjede lavina, jinde jen nízký val."""
    if y < -16.2:                                                         # na jihu sráz, po kterém učeň přišel
        return -2.5 + 0.55 * (y + 16.2)
    out = max(-1.0 - x, x - 22.0, y - 0.6, -17.0 - y)
    if out < 0:
        return -0.6
    north = clamp((y + 6.0) / 14.0)
    side = min(1.0, abs(x - 15.5) / 14.0)
    rise = (0.05 + 0.27 * north) * out * (0.8 + 0.5 * side)
    rough = (noise(x * 0.31 + 7, 3) + noise(y * 0.33 - x * 0.12, 9)) * min(1.0, out / 5.0) * (0.35 + 0.04 * out)
    top = 7.6 + 1.8 * noise(x * 0.11, 14)
    return max(-0.3, min(rise + rough * (0.4 + 0.6 * side), top))


def snow_tone(x: float, y: float):
    """Sníh ve večerním stínu; na hřebeni na něm leží poslední růžová."""
    glow = clamp((slope(x, y) - 4.8) / 3.0)
    n = noise(x * 0.4, 21) + noise(y * 0.37 + x * 0.2, 5)
    cold = [c * (0.62 + 0.06 * n) for c in kit.mix("mist", "sky", 0.42)[:3]]
    warm = kit.mix("peach", "salmon", 0.6)[:3]
    return tuple(a + (b * 0.85 - a) * 0.6 * glow for a, b in zip(cold, warm)) + (1.0,)


def lump(name: str, size: float, seed: int, colors, flat: float = 0.8):
    mesh = vfx.rock_mesh(name, size, seed, colors)
    for v in mesh.vertices:
        v.co.z *= flat / 0.75
    return mesh


SNOW = ("white", "mist", "ice", "white")


class Heap:
    """Zasněžená hromada, ve které golem spí. Mezi ranami se nehne; na konci praskne a kusy se skutálí na zem."""

    def __init__(self, st) -> None:
        self.at, self.bump, self.grow, self.broken = V((*HEAP[0], 0)), 0.0, 1.0, None
        self.pieces = []
        rng = np.random.default_rng(5)
        spots = [(0, 0.1, 1.55, 1.25)] + [(1.25 * math.cos(a), 0.85 * math.sin(a), 0.75 + 0.25 * (k % 2), 1.05 + 0.12 * (k % 3))
                                         for k, a in enumerate(np.linspace(0, math.tau, 8)[:-1])]
        spots += [(-0.95, 0.0, 1.75, 0.8), (1.0, 0.1, 1.7, 0.85), (0.1, -0.75, 1.5, 0.8)]
        for k, (x, y, z, size) in enumerate(spots):
            obj = st.add("hromada", lump("hromada", size, 40 + k, SNOW if k % 3 else ("ash", "mist", "white", "dusk")), st.toon)
            out = V((x, y, 0)) if abs(x) + abs(y) > 0.2 else V((0.3, 1, 0))
            self.pieces.append(dict(obj=obj, home=V((x, y, z)), size=size, yaw=float(rng.uniform(0, 360)),
                                    push=V((math.copysign(float(rng.uniform(2.0, 3.6)), x if abs(x) > 0.2 else 1 - 2 * (k % 2)), 0.9 * out.normalized().y, 0)), up=float(rng.uniform(0.6, 2.4)),
                                    wait=float(rng.uniform(0.0, 0.35)) + (0.75 if z < 1.2 else 0.0), spin=float(rng.uniform(-160, 160))))
        st.tickers.append(self)

    def tick(self, st) -> None:
        for p in self.pieces:
            home = p["home"] * self.grow
            at, turn = self.at + home * (1.0 + self.bump), kit_rot(p["yaw"], 0, 0)
            if self.broken is not None:
                x = max(0.0, st.time - self.broken - p["wait"])
                rest = 0.10 + 0.16 * p["size"]                           # dopadne a zůstane ležet napůl v závěji
                fall = home.z + p["up"] * x - 4.9 * x * x
                land = (p["up"] + math.sqrt(p["up"] ** 2 + 19.6 * max(0.0, home.z - rest))) / 9.8
                roll = min(x, land) + 0.45 * (1 - math.exp(-max(0.0, x - land) * 3.0))
                at = self.at + V((home.x, home.y, max(rest, fall) if x < land else rest)) + p["push"] * roll
                turn = kit_rot(p["yaw"], p["spin"] * roll, p["spin"] * 0.6 * roll)
            p["obj"].hide_render = st.time >= WAVE                             # lavina je zavalila
            size = self.grow * (1.0 if self.broken is None else 1.0 - 0.6 * ramp(st.time, self.broken + 0.2, self.broken + 1.6))
            p["obj"].matrix_world = kit.Matrix.Translation(at) @ turn @ kit.Matrix.Scale(size, 4)


def rock_top(st, x: float, y: float) -> float:
    """Výška kamene v bodě x, y (paprsek shora; stébla trávy přeskočí)."""
    graph, start = bpy.context.evaluated_depsgraph_get(), V((x, y, 2.0))
    for _ in range(12):
        hit, at, normal, _i, _o, _m = st.scene.ray_cast(graph, start, V((0, 0, -1)))
        if hit and abs(normal.z) > 0.3 and at.z > 0.15:
            return at.z
        if not hit:
            break
        start = at - V((0, 0, 0.01))
    return 0.35


class Pebbles:
    """Tři kamínky na skalce vedle učně: každá rána shodí jeden."""

    def __init__(self, st, base) -> None:
        self.items, self.base = [], base
        for k, (x, y, size, tone) in enumerate(((0.13, -0.20, 0.10, "mist"), (0.0, 0.03, 0.12, "white"), (-0.10, 0.25, 0.11, "mist"))):
            top = rock_top(st, base.x + x, base.y + y)
            obj = st.add("kaminek", lump("kaminek", size, 70 + k, (tone, "dusk", tone, "mist"), 0.9), st.toon)
            self.items.append((obj, V((base.x + x, base.y + y, top + size * 0.72)), size, KNOCKS[k], V(((0.45, -0.85, 0), (0.85, 0.3, 0), (0.15, 0.9, 0))[k])))
        st.tickers.append(self)

    def tick(self, st) -> None:
        t = st.time
        for obj, home, size, when, way in self.items:
            hop = sum(abs(math.sin((t - k) * 22)) * math.exp(-(t - k) * 9) for k in KNOCKS if 0 <= t - k < 0.6) * 0.03
            x = max(0.0, t - when - 0.22)                                 # nejdřív nadskočí, pak se překlopí přes hranu
            edge = ramp(x, 0.0, 0.5, "in")
            y = max(0.0, x - 0.42)
            z = max(size * 0.7, home.z - 4.9 * y * y)
            far = 0.42 * edge + min(y, 0.42) * 0.9 + 0.35 * (1 - math.exp(-max(0.0, y - 0.42) * 4))
            bounce = 0.10 * abs(math.sin(min(math.pi, max(0.0, y - 0.42) * 9)))
            at = V((home.x, home.y, z + (hop if x == 0 else bounce))) + way * far
            obj.matrix_world = kit.Matrix.Translation(at) @ kit_rot(k_yaw(home), 520 * far, 300 * far)


def k_yaw(at) -> float:
    return (at.x * 997) % 360


class Peaks:
    """Štíty nad pasekou: hranaté hory daleko za svahem (jedou s kamerou jako měsíc ve filmu vlka). Večer mají růžovou půlku, později
    zůstane růžová jen na špičkách a pak zhasne. Nejvyšší štít si každý záběr postaví tam, kde ho potřebuje."""

    FAR = 400.0
    #: azimut, výška vrcholu a poloviční šířka ve stupních; první je hlavní štít
    ROW = ((88, 21, 21), (62, 12, 15), (112, 13.5, 16), (42, 9, 14), (134, 10, 15), (20, 8, 13), (156, 8, 14), (178, 9.5, 14), (200, 7, 12),
           (222, 9, 14), (246, 7, 13), (270, 9.5, 15), (296, 7.5, 13), (322, 9, 14), (350, 7, 13))
    TONES = {"evening": ((0.27, 0.20, 0.36), (0.17, 0.17, 0.36), (0.98, 0.50, 0.44), 0.30), "dusk": ((0.15, 0.15, 0.30), (0.10, 0.125, 0.29), (0.86, 0.42, 0.44), 0.52),
             "night": ((0.12, 0.13, 0.28), (0.055, 0.075, 0.19), (0.52, 0.32, 0.46), 0.70)}

    def __init__(self, st) -> None:
        self.tone, self.main, self.items, self.veil = "evening", self.ROW[0], [], 0.0
        mat = bpy.data.materials.new("FilmPeaks")                         # svítí samy, mlha na ně nesahá
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
        clear, both = nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeMixShader")      # závoj sněhu: hory se v něm plynule ztratí
        links.new(shine.outputs[0], both.inputs[1])
        links.new(clear.outputs[0], both.inputs[2])
        links.new(both.outputs[0], out.inputs["Surface"])
        mat.surface_render_method, mat.use_transparency_overlap = "BLENDED", False
        self.mix = both.inputs[0]
        for k in range(len(self.ROW)):
            for tone in self.TONES:
                self.items.append((k, tone, st.add("stit", self.mountain(k, self.TONES[tone]), mat, shadow=False)))
        st.tickers.append(self)

    @staticmethod
    def mountain(seed: int, tone):
        """Hora o výšce 1 a poloměru 1: hřebeny ze sedmi hran, stěny ke slunci (vlevo) chytají růžovou."""
        haze, shade, pink, line = tone
        rings, n = ((0.0, 1.0), (0.30, 0.68), (0.56, 0.41), (0.78, 0.19), (1.0, 0.0)), 9
        verts = []
        for r, (z, wide) in enumerate(rings):
            for k in range(n):
                a = (k + 0.35 * (r % 2) + 0.5 * (rand(k * 7 + r, seed) - 0.5)) * math.tau / n
                reach = wide * (0.78 + 0.44 * rand(k + 11 * r, seed + 5)) if 0 < r < 4 else wide
                verts.append((reach * math.cos(a), reach * math.sin(a), z + (0.07 * (rand(k + 3 * r, seed + 9) - 0.5) if 0 < r < 4 else 0.0)))
        faces, colors = [], []
        for r in range(len(rings) - 1):
            for k in range(n):
                a, b, c, d = r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k
                for tri in ((a, b, c), (a, c, d)) if r < len(rings) - 2 else ((a, b, d),):
                    p, q, w = (V(verts[i]) for i in tri)
                    normal, high = (q - p).cross(w - p).normalized(), (p.z + q.z + w.z) / 3
                    sun = clamp(0.15 - 1.15 * normal.x - 0.35 * normal.y)
                    lit = clamp((high - line) / 0.16) * (0.12 + 0.88 * sun)
                    base = [h + (s - h) * clamp(high * 1.6) for h, s in zip(haze, shade)]
                    snow = (0.80 + 0.40 * sun) * (1.0 + 0.5 * clamp((high - 0.35) / 0.3) * (0.5 + 0.5 * rand(k + r, seed + 2)))
                    faces.append(tri)
                    colors.append((*(b * snow + (p_ - b * snow) * lit for b, p_ in zip(base, pink)), 1.0))
        mesh = bpy.data.meshes.new("stit")
        mesh.from_pydata(verts, [], faces)
        paint_faces(mesh, colors)
        return mesh

    def tick(self, st) -> None:
        eye = st.cam.matrix_world.translation
        self.mix.default_value = self.veil
        for k, tone, obj in self.items:
            azimuth, high, wide = self.main if k == 0 else self.ROW[k]
            obj.hide_render = tone != self.tone or self.veil >= 1.0
            far = self.FAR * (1.0 if k else 0.97)
            low = far * math.tan(math.radians(3))
            size = kit.Matrix.Diagonal((far * math.tan(math.radians(wide)),) * 2 + (far * math.tan(math.radians(high)) + low, 1.0))
            obj.matrix_world = kit.Matrix.Translation(eye + direction(azimuth, 0) * far - V((0, 0, low))) @ kit_rot(azimuth - 90, 0, 0) @ size


def limb(st, a, b, thick: float, thin: float, color: str = "bark"):
    """Rovný kus větve nebo kmene mezi dvěma body."""
    long = (b - a).length
    mesh = bpy.data.meshes.new("vetev")
    mesh.from_pydata([(x * w, y * w, z) for z, w in ((0, thick / 2), (long, thin / 2)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [],
                     [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    kit.paint(mesh, color)
    obj = st.add("vetev", mesh, st.toon)
    obj.matrix_world = kit.Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
    return obj


class SnowyBough:
    """Starý strom za okrajem arény. Jedna větev sahá až nad učňovo místo a leží na ní sníh: tři hroudy spadnou jedna po druhé,
    při první golemově ráně sjede i všechno ostatní a učně zasype."""

    FALL = 0.52                                                          # jak dlouho hrouda padá

    def __init__(self, st, hero) -> None:
        self.hero, self.buried = hero, KNOCKS[0] + 0.12
        root, knee, tip = V((9.4, -16.45, -2.6)), V((9.6, -16.2, 3.1)), V((10.62, -12.1, 3.75))
        limb(st, root, knee, 0.42, 0.30)
        limb(st, knee, V((9.2, -16.5, 5.2)), 0.28, 0.12)
        limb(st, knee, tip, 0.24, 0.08)
        for w, way in ((0.35, (-1.1, 0.5, 0.45)), (0.55, (0.95, 0.55, 0.35)), (0.78, (-0.6, 0.6, 0.3))):
            limb(st, knee.lerp(tip, w), knee.lerp(tip, w) + V(way), 0.10, 0.05)
        spot = V((10.5, -12.5, 0.0))
        self.clods = []
        for k, land in enumerate((None, None, spot + V((0.02, 0.10, 0.13)))):
            obj = st.add("hrouda", lump("hrouda", 0.27, 200, ("white", "white", "mist", "white"), 0.55), st.toon)
            self.clods.append((obj, V((spot.x + 0.04, spot.y + 0.10, 3.95)), PLOPS[k], land))
        self.rest = []
        for k in range(20):                                              # zbytek sněhu na větvi; po sesypání leží kolem učně
            w = 0.25 + 0.72 * rand(k, 51)
            home = knee.lerp(tip, w) + V((0.25 * (rand(k, 52) - 0.5), 0, 0.16))
            a, far = math.tau * k / 20 + rand(k, 53), 0.30 + 0.62 * rand(k, 54)
            land = ASIDE + V((far * math.cos(a), far * math.sin(a), 0.16 + 0.42 * max(0.0, 0.85 - far)))
            obj = st.add("snih", lump("snih", 0.20 + 0.16 * rand(k, 55), 210 + k, SNOW, 0.75), st.toon)
            self.rest.append((obj, home, land, 0.20 * rand(k, 56), rand(k, 57)))
        self.cap = st.add("cepice", lump("cepice", 0.27, 200, ("white", "white", "mist", "white"), 0.6), st.toon)
        st.tickers.append(self)

    def crown(self):
        """Vršek kapuce."""
        return self.hero.head_world() + V((0, 0, 0.245))

    def tick(self, st) -> None:
        t, powder = st.time, st.powder
        yaw = self.hero.yaw
        for k, (obj, home, when, land) in enumerate(self.clods):
            start = when - self.FALL
            obj.hide_render = t >= WAVE or (k == 2 and t < PLOPS[1] + 1.5)      # na větvi leží vždycky jen ta, která spadne příště
            if k == 1 and t < PLOPS[0] + 1.0:
                obj.hide_render = True
            end = land or self.crown()
            if t < start:
                sag = 0.05 * ramp(t, start - 0.5, start, "in")
                at, turn = home - V((0, 0, sag)), kit_rot(0, 0, 0)
            elif t < when:
                x = (t - start) / self.FALL
                at, turn = V((end.x, end.y, home.z + (end.z - home.z) * x * x)), kit_rot(0, 0, 0)
            elif land:
                at, turn = land, kit_rot(0, 0, 0)
            else:                                                         # sedí na kapuci, při oklepání sklouzne dozadu k ruce s holí
                off = max(0.0, t - SHAKES[k] - 0.28)
                at, turn = self.crown(), kit_rot(yaw, 0, 0)
                if off > 0:
                    if not hasattr(self, f"left{k}"):
                        setattr(self, f"left{k}", at.copy())
                    a = getattr(self, f"left{k}")
                    at = V((a.x - 0.75 * min(off, 0.55), a.y - 0.45 * min(off, 0.55), max(0.10, a.z + 0.5 * off - 4.9 * off * off)))
                    turn = kit_rot(yaw, -260 * min(off, 0.55), 0)
            press = 1.0 - 0.35 * math.exp(-max(0.0, t - when) * 9) * (t >= when)
            obj.matrix_world = kit.Matrix.Translation(at) @ turn @ kit.Matrix.Diagonal((2 - press, 2 - press, press, 1.0))
            if once(st, f"hrouda{k}", t, when):
                powder.emit_ring(12, at, 0.16, speed=1.2, up=0.5, size=0.13, life=0.7)
            if not land and once(st, f"oklepal{k}", t, SHAKES[k] + 0.30):
                powder.emit_ring(16, at, 0.2, speed=1.5, up=0.6, size=0.14, life=0.8)
        for k, (obj, home, land, wait, r) in enumerate(self.rest):
            start = self.buried + wait
            fall = math.sqrt(max(0.1, home.z - land.z) / 7.0)
            x = clamp((t - start) / fall)
            obj.hide_render = t >= WAVE
            at = V((home.x + (land.x - home.x) * x, home.y + (land.y - home.y) * x, home.z + (land.z - home.z) * x * x))
            obj.matrix_world = kit.Matrix.Translation(at) @ kit_rot(360 * r, 90 * x * r, 0)
        if self.buried < t < self.buried + 0.5:                          # clona prašanu z celé větve
            n = st.count(216)
            r = powder.rng().random((n, 3))
            powder.emit(n, np.stack([9.9 + 1.1 * r[:, 0], -13.9 + 2.0 * r[:, 1], 2.6 + 1.2 * r[:, 2]], axis=1), velocity=(0, 0, -2.6), speed=0.4, size=0.32, life=0.95)
        if once(st, "zasypan", t, self.buried + 0.62):
            powder.emit_ring(26, ASIDE + V((0, 0, 0.35)), 0.5, speed=1.7, up=0.6, size=0.30, life=1.0)
        # čepice sněhu, která mu po zasypání zůstane na hlavě; shodí ji až třetí rána
        self.cap.hide_render = not self.buried + 0.8 <= t < WAVE
        off = max(0.0, t - KNOCKS[2] - 0.12)
        at = self.crown()
        if off > 0:
            if not hasattr(self, "cap_left"):
                self.cap_left = at.copy()
            a = self.cap_left
            at = V((a.x + 0.8 * min(off, 0.6), a.y + 0.5 * min(off, 0.6), max(0.10, a.z + 0.4 * off - 4.9 * off * off)))
        self.cap.matrix_world = kit.Matrix.Translation(at) @ kit_rot(yaw, 300 * min(off, 0.6), 0)


class Slab:
    """Sněhová převis nad branou, který se po druhé ráně utrhne: kusy se zlomí a spadnou před skály."""

    def __init__(self, st, when: float) -> None:
        self.when, self.pieces, self.falling = when, [], []
        for k in range(9):
            x = 5.6 + 1.25 * k
            if abs(x - 10.5) < 2.0:                                        # na bráně sníh drží
                continue
            y = -1.75 + 0.25 * rand(k, 4)
            top, _ = vfx.ground_ray(st, x, y, 1.0)
            obj = st.add("previs", lump("previs", 0.62 + 0.2 * rand(k, 5), 90 + k, SNOW, 0.42), st.toon)
            self.pieces.append((obj, V((x, y, max(0.7, top) + 0.1)), 0.05 + 0.4 * rand(k, 6), rand(k, 7)))
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.falling = []                                                 # odkud se právě sype poprašek
        for obj, home, wait, r in self.pieces:
            x = max(0.0, st.time - self.when - wait)
            slide = 0.7 * min(x, 0.8) ** 2 / 0.64 + 1.2 * max(0.0, min(x, 1.15) - 0.8)
            z = max(0.05, home.z - 4.0 * max(0.0, x - 0.3) ** 2)
            if 0.02 < x < 1.0:
                self.falling.append((home.x + (r - 0.5) * slide, home.y - slide, z))
            obj.matrix_world = kit.Matrix.Translation(V((home.x + (r - 0.5) * slide, home.y - slide, z))) @ kit_rot(r * 360, 0, -35 * min(1.0, x * 1.4))


#: Řev: pěst, druhá pěst, nádech u země, vzepření a dvě vlny. Hlas (sound/voices.py) nastoupí ve VOICE_IN.
VOICE_IN = 2.0
ROARING = rigs.act(7.0, {
    "arm_swing#-1": [(0, 0), (.55, 122), (.65, 126, "linear"), (.9, 50, "in2"), (1.02, 58, "out"), (1.5, 50), (2.0, -20), (3.4, -10), (4.6, -22), (5.8, -12), (7.0, 0)],
    "arm_swing#1": [(0, 0), (.35, -10), (.9, 126), (1.0, 131, "linear"), (1.26, 50, "in2"), (1.38, 57, "out"), (1.6, 50), (2.05, -20), (3.4, -10), (4.6, -22), (5.8, -12), (7.0, 0)],
    "elbow_swing#-1": [(0, 0), (.6, 50), (.9, 0, "in2"), (1.6, 10), (2.05, 34), (5.8, 28), (7.0, 0)],
    "elbow_swing#1": [(0, 0), (.95, 50), (1.26, 0, "in2"), (1.7, 8), (2.05, 34), (5.8, 28), (7.0, 0)],
    "arm_raise": [(0, 0), (.9, 14), (1.6, 14), (2.05, 58, "out2"), (3.3, 48), (4.5, 62), (5.8, 46), (7.0, 0)],
    "elbow": [(0, 0), (1.6, 0), (2.05, 26, "out2"), (5.8, 24), (7.0, 0)],
    "grip": [(0, 0), (1.6, 0), (2.1, 1, "out2"), (5.8, .9), (6.6, 0)],
    "roll": [(0, 0), (.55, -7), (.9, 8, "in2"), (1.26, -8, "in2"), (2.0, 0), (2.8, 4), (3.9, -4), (5.0, 3), (6.2, 0)],
    "twist": [(0, 0), (.6, -14), (.9, 8, "in2"), (1.26, -9, "in2"), (2.0, 0), (3.2, 6), (4.6, -6), (6.0, 0)],
    "lean": [(0, 0), (.55, -6), (.9, 24, "in2"), (1.05, 19, "out"), (1.26, 30, "in2"), (1.65, 30), (2.05, -13, "out2"), (3.3, -4), (4.5, -14), (5.6, -9), (7.0, 0)],
    "crouch": [(0, 0), (.5, .1), (.9, .9, "in2"), (1.05, .6, "out"), (1.26, 1.1, "in2"), (1.65, 1.15), (2.05, -.1, "out2"), (3.3, .15), (4.5, -.1), (7.0, 0)],
    "head_pitch": [(0, 0), (.6, -8), (.9, 8, "in2"), (1.6, 18), (2.05, -3, "out2"), (3.3, 5), (4.5, -6), (5.6, 0), (7.0, 0)],
    "head_roll": [(0, 0), (2.0, 0), (2.5, 7), (3.2, -7), (4.0, 5), (4.8, -5), (5.8, 0)],
    "jaw": [(0, 0), (1.6, .05), (2.0, 1.15, "in"), (2.6, .95), (3.4, .7), (4.4, 1.15), (5.4, .9), (6.3, 0)],
    "scatter": [(0, 0), (.88, 0), (.94, .8, "out"), (1.24, .3), (1.32, 1, "out"), (2.0, 1.2), (5.6, .8), (7.0, 0)],
    "glow": [(0, 0), (.9, .6, "in2"), (1.6, -.2), (2.0, 1.4, "in"), (5.6, 1.2), (7.0, .6)],
    "tremble": [(0, 0), (.88, 0), (.93, .8, "out"), (1.2, .1), (1.3, 1, "out"), (1.7, .2), (2.1, .9), (5.0, .6), (6.0, 0)],
}, [(.9, "impact", "hand", 1.0), (1.26, "impact", "hand", 1.2), (VOICE_IN, "roar", "mouth", 1.0, {"length": 5.2})], real=True)


def plant(st) -> None:
    """Okolí paseky: zasněžený svah a štíty. V aréně samé se nemění nic."""
    st.land = st.ground(150.0, 72, color=snow_tone, height=slope, center=(11.0, 12.0))
    for k in range(26):                                                    # skály vyčnívající ze svahu
        x, y = -14 + 52 * rand(k, 1), 6 + 36 * rand(k, 2)
        if abs(x - 15.5) < 4.5:                                          # žlab, kudy přijde hromada a potom lavina
            continue
        st.model("rock_big", (x, y, slope(x, y) + 0.1), 360 * rand(k, 3), 1.2 + 2.4 * rand(k, 4))
    st.peaks = Peaks(st)
    st.drifts = []                                                        # závěje, které po lavině zůstanou v pasece
    for k in range(22):
        x, y = 4.2 + 13.4 * rand(k, 31), -2.6 - 9.0 * rand(k, 32) ** 1.4
        if 9.4 < x < 14.0 and y < -3.4 or abs(x - 10.5) < 1.6:
            continue
        obj = st.add("zavej", lump("zavej", 0.5 + 0.75 * rand(k, 33), 160 + k, SNOW, 0.34), st.toon)
        obj.matrix_world = kit.Matrix.Translation(V((x, y, 0.05))) @ kit_rot(360 * rand(k, 34), 0, 0)
        st.drifts.append(obj)


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r3")
    player = place.player
    plant(st)
    bpy.context.view_layer.update()
    st.heap = Heap(st)
    st.pebbles = Pebbles(st, V((12.5, -12.5, 0.4)))
    st.slab = Slab(st, KNOCKS[1])
    st.snow = vfx.Snow(st, extent=(22, 22, 9), count=2600, size=0.02, fall=0.8, wind=(0.35, -0.25, 0.0), seed=3)

    st.crest = crest = rock_top(st, LEDGE.x, LEDGE.y)
    st.hero = hero = Actor(st, "hero", seed=5).at(LEDGE + V((0, -0.72, crest - 2.4)), 90)
    # na okraji: jen oči, rozhlédne se, nahoru a dolů na trávu; pak se vydýchá
    hero.do(2.9, "expression", eyes="wide", brows=(0.6, -0.2))
    hero.do(4.05, "expression", eyes="closed", brows=(-0.7, 0.7), mouth="frown", length=0.7)
    hero.do(5.36, "pose", lean=20, crouch=0.34, shrug=0.2, blend=0.3)
    hero.do(5.4, "expression", eyes="half", brows=(0.3, -0.5), mouth="open")
    hero.do(7.15, "pose", lean=3, crouch=0.05, blend=0.6)
    hero.do(7.2, "expression", eyes="open", brows=(0.3, 0.0), mouth="neutral")
    hero.do(7.6, "walk_to", [V((8.6, -13.7, 0)), player], speed=1.05, then=62)
    # první a druhá hrouda: pokaždé totéž
    for plop, shake in zip(PLOPS, SHAKES):
        hero.do(plop - 0.01, "pose", crouch=0.22, shrug=0.7, lean=5, blend=0.10)
        hero.do(plop, "expression", eyes="closed", brows=(-0.6, 0.0), mouth="frown", length=0.32)
        hero.do(plop + 0.35, "expression", eyes="half", brows=(-0.4, 0.5), mouth="frown")
        hero.do(plop + 0.35, "pose", crouch=0.05, shrug=0.0, lean=0, blend=0.35)
        hero.do(shake - 0.12, "pose", crouch=0.18, shrug=0.4, lean=9, blend=0.15)
        hero.do(shake, "expression", eyes="closed", brows=(-0.5, 0.2), mouth="frown", length=0.75)
        hero.do(shake + 0.8, "pose", crouch=0.0, shrug=0.0, lean=0, blend=0.3)
        hero.do(shake + 0.85, "expression", eyes="open", brows=(0.1, 0.2), mouth="neutral")
    # třetí: podívá se nahoru, uhne, a je na sebe pyšný
    hero.do(PLOPS[2] - 1.18, "expression", eyes="wide", brows=(0.6, 0.0), mouth="neutral")
    hero.do(PLOPS[2] - 0.98, "walk_to", ASIDE, speed=1.5, face="keep")
    hero.do(PLOPS[2] + 0.6, "expression", eyes="happy", brows=(0.6, 0.0), mouth="grin")
    hero.do(PLOPS[2] + 0.6, "pose", lean=-7, nod=0.22, blend=0.45)
    # první rána a všechen zbylý sníh
    hero.do(KNOCKS[0] + 0.05, "expression", eyes="wide", brows=(0.8, -0.5), mouth="o")
    hero.do(KNOCKS[0] + 0.05, "pose", lean=4, crouch=0.30, shrug=0.8, blend=0.18)
    hero.do(KNOCKS[0] + 0.75, "pose", lean=2, crouch=0.45, shrug=0.6, blend=0.2)
    hero.do(KNOCKS[0] + 1.05, "expression", eyes="half", brows=(-0.5, 0.4), mouth="frown")
    hero.do(SLOPE + 0.1, "walk_to", player, speed=1.0, face="keep", then=90)
    hero.do(KNOCKS[1] + 0.1, "pose", lean=-9, crouch=0.24, shrug=0.6, blend=0.18)
    hero.do(KNOCKS[1] + 0.9, "expression", eyes="open", brows=(-0.2, 0.3), mouth="neutral")
    hero.do(BRACE + 0.1, "pose", lean=7, crouch=0.30, shrug=0.0, blend=0.45)      # už ví, co přijde
    hero.do(KNOCKS[2] - 0.02, "pose", lean=8, crouch=0.40, blend=0.20)
    hero.do(KNOCKS[2] + 0.4, "pose", lean=5, crouch=0.16, blend=0.5)
    hero.do(KNOCKS[2] + 0.5, "expression", eyes="open", brows=(-0.5, 0.6), mouth="neutral")
    hero.do(ROAR + 2.0, "pose", lean=-8, crouch=0.2, shrug=0.6, blend=0.3)
    hero.do(WAVE - 0.3, "expression", eyes="closed", brows=(-0.6, 0.5), mouth="frown")
    hero.do(WAVE - 0.3, "pose", lean=14, crouch=0.34, shrug=0.8, blend=0.3)
    hero.do(WAVE + 1.25, "expression", eyes="wide", brows=(0.6, -0.5), mouth="o")
    hero.do(WAVE + 1.2, "pose", lean=2, crouch=0.18, shrug=0.2, blend=0.6)
    for step in (*STEPS, FOURTH):                                               # pokaždé totéž; počtvrté se přikrčí nadarmo
        hero.do(step - 0.4, "pose", lean=6, crouch=0.28, blend=0.3)
        if step != FOURTH:
            hero.do(step - 0.02, "pose", lean=7, crouch=0.40, blend=0.20)
            hero.do(step + 0.5, "pose", lean=4, crouch=0.14, blend=0.45)
    hero.do(STEPS[0], "expression", eyes="open", brows=(-0.4, 0.6), mouth="frown")
    hero.do(FOURTH - 0.45, "expression", eyes="closed", brows=(-0.7, 0.6), mouth="frown")
    hero.do(FOURTH - 0.1, "pose", lean=9, crouch=0.40, shrug=0.7, blend=0.3)
    hero.do(FOURTH + 0.55, "expression", eyes="open", brows=(0.2, 0.0), mouth="neutral")
    hero.do(FOURTH + 0.65, "pose", lean=0, crouch=0.14, shrug=0.0, blend=0.55)
    hero.do(FOURTH + 1.05, "expression", eyes="wide", brows=(0.8, -0.5), mouth="o")

    st.golem = golem = Creature(st, "avalanche_golem", seed=4, surface="snow").at(SPOT, facing=-90)
    golem.acts = {**golem.acts, "roar": ROARING}
    golem.do(RISE - 0.1, "arrive", at=SPOT, facing=-90)
    golem.do(ROAR, "roar")
    ahead = player + V((0, 1.0, 0))
    for step in STEPS:                                                          # pokaždé stejná noha
        golem.do(step - 1.14 * golem.tempo, "stomp", ahead, leg=1)
    golem.do(FISTS + 0.72, "attack", player)

    st.bough = SnowyBough(st, hero)
    Hoist(st, hero)
    st.powder = fx.Soft(st, 3000, "puff", "lit", size=[(0, 0.4), (0.25, 1.0), (1, 1.5)], alpha=[(0, 0), (0.08, 0.9), (0.55, 0.75), (1, 0)],
                        colors=[(0, tuple(0.8 * c for c in kit.mix("white", "ice", 0.4)[:3])), (1.0, tuple(0.7 * c for c in kit.mix("mist", "ice", 0.4)[:3]))],
                        gravity=-0.7, drag=0.9, turbulence=0.8, spin=40, near=0.9, max_screen=0.42, seed=8, name="prasan")
    st.blocks = []
    for k in range(26):
        obj = st.add("kra", lump("kra", 0.45 + 0.7 * rand(k, 1), 120 + k, SNOW), st.toon)
        obj.hide_render = True
        st.blocks.append((obj, 5.0 + 18.0 * rand(k, 2), 4.0 * rand(k, 3), rand(k, 4)))
    st.eyes = [fx.Glow(st, (0, 0, -9), "ice", 0.4, 0.0) for _ in range(2)]


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    snow(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(1.0 if t >= DARK else 1 - ramp(t, 0.0, 0.9, "sine"))


def heap_at(k: int) -> kit.Vector:
    x, y = HEAP[k]
    return V((x, y, max(0.0, slope(x, y)) - 0.25 if y > 0 else 0.0))


def act(st, t: float) -> None:
    hero, golem, heap = st.hero, st.golem, st.heap
    # --- hromada: po každé ráně o kus blíž (přesune se schovaná v prachu nebo mimo záběr)
    heap.at = heap_at(0 if t < DROP1 else 1 if t < BRACE else 3)
    if SLOPE <= t < BRACE:                                                 # druhá rána ji utrhne a hromada se sveze až ke skalám
        x, y = (a + (b - a) * ease(ramp(t, *SLIP, "linear"), "inout") for a, b in zip(HEAP[1], HEAP[2]))
        heap.at = V((x, y, max(0.0, slope(x, y)) - 0.25))
    heap.grow = 1.5 if t >= BRACE else 1.0                                 # zblízka: musí v ní být schovaný celý golem
    # než praskne, vzedme se
    heap.bump = 0.07 * math.sin(math.pi * ramp(t, RISE + 0.2, RISE + 0.7, "linear")) if RISE < t < CRACK else 0.0
    if once(st, "praskla", t, CRACK):
        heap.broken = t
    for obj in st.drifts:
        obj.hide_render = t < WAVE
    # --- učeň
    face = golem.head() if t > RISE + 1 else V((heap.at.x, heap.at.y, heap.at.z + 1.6))
    if t < 7.4:
        climb(st, hero, t)
        hero.watch(V((LEDGE.x + 1.6 * math.sin(max(0.0, t - 3.0) * 3.2), -12.0, 0.9)) if t < 5.35 else hero.pos + V((0.1, 0.9, 0.2)) if t < 6.9 else V((13.0, 4.0, 4.0)))
    elif t < DROP1 + 1.4:
        hero.watch(V((14.0, 6.0, 4.0)))
    elif t < PLOPS[2] - 1.18:
        hero.watch(V((14.6, -9.6, 1.0)))
    elif t < PLOPS[2] - 0.1:
        hero.watch(V((10.9, -12.0, 3.4)))                                  # už ví: nahoru k větvi
    elif t < PLOPS[2] + 0.55:
        hero.watch(V((10.55, -12.4, 0.15)))                                # vedle!
    elif t < KNOCKS[0] + 0.1:
        hero.watch(V((14.6, -10.6, 1.5)))
    elif t < KNOCKS[0] + 0.5:
        hero.watch(V((10.6, -12.2, 3.2)))
    elif FOURTH - 0.5 < t < FOURTH + 0.55:
        hero.watch(V((11.4, -8.5, 0.9)))
    else:
        hero.watch(face)
    for shake in SHAKES:                                                  # oklepe se jako pes: hlava napřed, ramena za ní
        x = t - shake
        if 0 < x < 0.8:
            swing = math.sin(x * 21) * math.sin(math.pi * x / 0.8)
            hero.add(turn=0.42 * swing, twist=-9 * swing, head=7 * swing)
    if WAVE <= t < WAVE + 2.1:                                            # do sněhu se opře: hůl drží oběma rukama
        grip = 1 - ramp(t, WAVE + 1.5, WAVE + 2.1)
        near = hero.chest_world() + V((-0.18, 0.37, -0.12))
        hold, up = (hero.hand_world("a"), hero.staff_top()) if t > WAVE + 0.1 else (near, near + V((0.1, 0.1, 1.0)))
        hero.set(reach_a=near, reach_b=hold + (up - hold).normalized() * 0.17, hand_b="fist", nod=-0.4 * grip)
    # --- golem: ve třech shodných záběrech stojí pokaždé o kus blíž
    golem.visible = t >= CRACK
    for k, (cut, mark) in enumerate(zip((*LOOP, FISTS), (*MARKS, MARKS[1]))):
        if once(st, f"stoji{k}", t, cut):
            to = hero.pos - mark
            golem._active.clear()                                          # každé kolo začíná ze stejného postoje
            golem.place(mark, math.degrees(math.atan2(to.y, to.x)))
    golem.watch(hero.head_world() if t > LOOP[0] or RISE + 3.4 < t < ROAR else None)
    lit = ramp(t, BURIED - 0.5, BURIED + 0.3) * (1 - ramp(t, LOOP[1], LOOP[2]))
    golem.set(glow=0.4 + 1.6 * lit)
    calm = ramp(t, FACE, FACE + 0.8) * (1 - ramp(t, FISTS + 0.5, FISTS + 1.1))      # čtvrtá nepřijde: jen stojí a dívá se
    golem.set(lean=4 * calm, head_pitch=4 * calm)
    # --- oči v lavině
    power = ramp(t, BURIED - 0.4, BURIED + 0.2) * (1 - ramp(t, LOOP[0] + 0.4, LOOP[1]))
    side = golem._left() * (8.0 * golem.u)

    def eyes() -> None:
        for glow, s in zip(st.eyes, (1, -1)):
            glow.at, glow.power, glow.size = golem.eye() + side * s, 1.1 * power, 0.30
    golem.after(eyes, *st.eyes)


class Hoist:
    """Než učeň hůl zvedne přes okraj, visí mu v ruce níž, než by ji loutka sama držela (hrot jí jinak končí u chodidel)."""

    def __init__(self, st, hero) -> None:
        self.staff = hero.staff
        st.tickers.append(self)

    def tick(self, st) -> None:
        deep = 0.75 * (1 - ramp(st.time, 1.75, 2.3))
        if deep > 0:
            self.staff.matrix_world = kit.Matrix.Translation((0, 0, -deep)) @ self.staff.matrix_world


def climb(st, hero, t: float) -> None:
    """Přes skalní okraj: ruka nahmatá hranu, hůl se překlopí nahoru, vykouknou oči, pak se vytáhne a seskočí."""
    top = st.crest
    if t < 5.45:
        y = key(t, [(0, -15.92), (3.9, -15.92), (4.5, -15.62, "inout"), (4.72, -15.55), (5.32, -14.62, "linear")])
        z = key(t, [(0, top - 1.54), (2.35, top - 1.52), (2.95, top - 1.02), (3.75, top - 1.02), (3.95, top - 1.10), (4.5, top - 0.02, "inout"),
                    (4.72, top - 0.02), (4.90, top + 0.10, "out"), (5.32, 0.0, "in")])
        hero.at(V((LEDGE.x, y, z)), 90)
    low = ramp(t, 4.0, 4.4) * (1 - ramp(t, 4.75, 4.95)) + 1.0 * ramp(t, 5.26, 5.38) * (1 - ramp(t, 5.42, 5.85))
    hero.add(crouch=0.75 * low, lean=16 * low)
    if t < 4.45:                                                          # volná ruka: vynoří se, plácne na skálu a drží se jí
        down = ramp(t, 1.40, 1.55, "in")
        feel = 0.06 * math.sin(max(0.0, t - 0.8) * 9) * (1 - down)
        up = V((LEDGE.x + 0.20 + feel, -15.78, key(t, [(0.70, top - 0.14), (1.0, top + 0.10, "out"), (1.40, top + 0.13)])))
        hold = V((LEDGE.x + 0.21 + 0.05 * ramp(t, 2.3, 2.6), -15.60 + 0.10 * ramp(t, 2.3, 2.6), top + 0.05))
        hero.set(reach_b=up.lerp(hold, down), hand_b="open", wrist_b=(75.0 * down, 0.0))
        hero.add(shrug=0.9 * (1 - ramp(t, 2.4, 2.9)))
    if t < 4.0:                                                           # druhou rukou zvedne hůl; do té doby visí schovaná
        lift = ramp(t, 1.75, 2.3)
        hero.set(reach_a=V((LEDGE.x - 0.31, hero.pos.y + 0.10 * lift, hero.pos.z + 0.42 + 0.72 * lift)))
    if t < 5.4:
        hero.set(staff_plant=False)
    if 5.6 < t < 7.2:                                                     # funí: ramena a záda se zvedají
        breath = math.sin((t - 5.6) * 6.6)
        hero.add(lean=-3.5 * breath, shrug=0.25 + 0.25 * breath)


def snow(st, t: float) -> None:
    """Sníh, který se hýbe: poprašek od ran, stržený převis, puklá hromada, lavina."""
    powder, golem = st.powder, st.golem
    for x, y, z in st.slab.falling if st.pulse() else ():               # za každým kusem převisu se sype sníh
        r = powder.rng().random((2, 3)) - 0.5
        powder.emit(2, np.array([[x, y - 0.1, z]]) + r * (0.9, 0.4, 0.4), velocity=(0, -0.7, 0.2), speed=0.5, size=0.36, life=1.1)
    if once(st, "seskok", t, 5.32):
        powder.emit_ring(12, V((LEDGE.x, -14.6, 0.08)), 0.2, speed=1.3, up=0.3, size=0.16, life=0.7)
    for k, when in enumerate(KNOCKS):
        if once(st, f"dopad{k}", t, when):
            c = heap_at(k + 1 if k else 1)
            powder.emit_ring(34, c + V((0, 0, 0.5)), 1.7, speed=2.2, up=1.3, size=0.7, life=1.7)
    if SLIP[0] < t < SLIP[1]:                                              # za sjíždějící hromadou se zvedá sníh
        n = st.count(168)
        r = powder.rng().random((n, 3)) - 0.5
        powder.emit(n, np.array([[*(st.heap.at + V((0, 0.4, 0.5)))]]) + r * (3.0, 1.4, 0.6), velocity=(0, -1.2, 0.7), speed=0.7, size=0.6, life=1.0)
    if once(st, "praskla-prach", t, CRACK - 0.08):
        powder.emit_ring(46, SPOT + V((0, -0.6, 1.2)), 1.7, speed=2.4, up=1.6, size=0.75, life=1.0)
    if once(st, "rozpad2", t, RISE - 0.1 + 1.75 * golem.tempo) or once(st, "rozpad3", t, RISE - 0.1 + 2.75 * golem.tempo):
        powder.emit_ring(34, SPOT + V((0, 0.2, 0.5)), 1.5, speed=2.6, up=0.8, size=0.45, life=1.3)
    for k, when in enumerate((ROAR + 0.9, ROAR + 1.26)):
        if once(st, f"pest{k}", t, when):
            fist = min((golem.hand(0), golem.hand(1)), key=lambda at: at.z)           # ta, která právě dopadla
            powder.emit_ring(26, V((fist.x, fist.y, 0.15)), 0.5, speed=3.0, up=0.9, size=0.4, life=1.2)
    for k, when in enumerate(STEPS):
        if once(st, f"krok{k}", t, when):
            foot = golem.foot(1)
            powder.emit_ring(34, V((foot.x, foot.y, 0.12)), 0.45, speed=3.4, up=0.9, size=0.42, life=1.3)
    # --- lavina: čelo jede žlabem dolů, přejde přes skály a valí se pasekou k učni
    front = key(t, [(SLIDE, 27.0), (BURIED - 0.35, 0.0, "in"), (WAVE + 0.3, -13.0, "linear"), (WAVE + 0.8, -17.0, "linear")])
    if SLIDE < t < WAVE + 0.8:
        n = st.count(1440 if front < 14 else 960)
        r = powder.rng().random((n, 4))
        wide = 9.0 if front > 0 else 10.0
        x, y = 14.0 + (r[:, 0] - 0.5) * 2 * wide, front + 5.0 * r[:, 1] ** 2
        z = np.array([max(0.0, slope(a, b)) for a, b in zip(x, y)]) + 0.2 + (1.5 + 1.8 * (front < 8)) * r[:, 2]
        # v pasece teče kolem golema a nezakryje mu oči
        keep = ~((np.abs(x - SPOT.x) < 1.2) & (y < SPOT.y + 0.6) & (y > SPOT.y - 5.0) & (z > 1.0))
        speed = -9.0 if front > 0 else -7.0
        powder.emit(int(keep.sum()), np.stack([x, y, z], axis=1)[keep], velocity=(0, speed * 0.75, 1.2), speed=1.6, size=1.15, life=2.3)
    for obj, x, late, r in st.blocks:
        y = front - 0.6 + late
        obj.hide_render = not (SLIDE + 0.1 < t < BURIED + 0.35) or y < 1.0
        z = max(0.0, slope(x, y)) + 0.45 + 0.9 * abs(math.sin(y * 0.55 + r * 9))
        obj.matrix_world = kit.Matrix.Translation(V((x + 0.6 * math.sin(y * 0.3 + r * 5), y, z))) @ kit_rot(r * 360, 0, y * 70)


#: Světlo záběru (jako u vlka): slunce, stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, světla postavy, štíty
#: (barva a hlavní štít: azimut, výška, poloviční šířka).
EVENING = dict(sun=(209, 13, (1.0, 0.60, 0.50), 1.3, 0.55), shade=(0.12, 0.155, 0.29), rim=(60, 22, "ice", 0.45),
               sky=((0.60, 0.27, 0.29), (0.15, 0.15, 0.31), (0.03, 0.055, 0.15)), fog=(0.6, 16.0, 190.0, (0.17, 0.17, 0.32)),
               grade=(1.0, 0.98, 1.02), figure=(1.0, 1.3, 0.9), peaks=("evening", 84, 16, 21))
BLUE = dict(sun=(222, 24, (0.62, 0.76, 1.0), 1.2, 0.60), shade=(0.085, 0.125, 0.25), rim=(70, 20, "peach", 0.55),
            sky=((0.36, 0.19, 0.29), (0.085, 0.105, 0.25), (0.018, 0.034, 0.105)), fog=(0.7, 10.0, 120.0, (0.11, 0.14, 0.28)),
            grade=(0.95, 0.99, 1.04), figure=(1.0, 1.5, 0.9), peaks=("dusk", 88, 21, 22))
NIGHT = {**BLUE, "sky": ((0.21, 0.15, 0.27), (0.06, 0.085, 0.21), (0.014, 0.027, 0.085)), "peaks": ("night", 88, 21, 22)}
WHITEOUT = dict(sun=(222, 30, (0.70, 0.82, 1.0), 1.2, 0.6), shade=(0.12, 0.165, 0.29), rim=(70, 25, "ice", 0.6),
                sky=((0.20, 0.25, 0.38), (0.14, 0.18, 0.31), (0.06, 0.09, 0.19)), fog=(0.96, 3.0, 9.0, (0.20, 0.25, 0.38)),
                grade=(0.96, 0.99, 1.03), figure=(1.1, 1.5, 1.0), peaks=("night", 88, 21, 22))
#: Od chvíle, kdy golem vstane, stojí za ním pořád tatáž hora stejně velká: větší hora v jednom záběru vypadala, že se k němu blíží.
LOOK = {CLIMB: {**EVENING, "peaks": ("evening", 84, 16, 21)}, ABOVE: EVENING, DROP1: EVENING, DROP2: EVENING, DROP3: EVENING, SLOPE: EVENING, BRACE: EVENING, RISE: BLUE, ROAR: BLUE, WIDE: BLUE,
        WAVE: WHITEOUT, LOOP[0]: WHITEOUT, LOOP[1]: NIGHT, LOOP[2]: NIGHT, FACE: NIGHT, FISTS: NIGHT}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def blend(a, b, w: float):
    if isinstance(a, str):
        return a if w < 0.5 else b
    if isinstance(a, (tuple, list)):
        return tuple(blend(x, y, w) for x, y in zip(a, b))
    return a + (b - a) * w


def light(st, t: float) -> None:
    shot = shot_of(t)
    look, to, w, veil = LOOK[shot], None, 0.0, float(shot == WAVE)
    if shot == WIDE:                                                       # lavina zahalí celý obraz
        to, w = WHITEOUT, ramp(t, BURIED - 0.4, BURIED + 0.6, "sine")
        veil = clamp(2 * w)
    elif LOOP[0] <= t < LOOP[2]:                                          # sníh si sedá, golem z něj vystupuje
        look, to, w = WHITEOUT, NIGHT, ramp(t, LOOP[0] - 0.6, LOOP[2], "sine")
        veil = clamp(2 - 2 * w)
    if to:
        look = {k: blend(look[k], to[k], w) for k in look if k not in ("rim", "peaks")} | {
            "rim": to["rim"] if w > 0.5 else look["rim"], "peaks": to["peaks"] if w > 0.5 else look["peaks"]}
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(0.004, 0.86)
    st.painted_clouds(0.4)
    st.peaks.tone, *st.peaks.main = look["peaks"]
    st.peaks.veil = veil


def knock(st, t: float) -> kit.Vector:
    """Otřes kamery: rány zpod sněhu, kroky a pěsti golema."""
    power = sum(math.exp(-(t - k) / 0.22) for k in KNOCKS if 0 <= t - k < 1.5)
    shake = V((noise(t * 26, 3), noise(t * 24, 4), noise(t * 28, 5))) * (0.035 * power)
    return shake + st.golem.jolt(0.035)


def shoot(st, t: float) -> None:
    hero, golem = st.hero, st.golem
    air = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    hit = knock(st, t)
    shot = shot_of(t)
    st.focus(None)
    if any(once(st, f"strih{cut}", t, cut) for cut in LOOP):               # shodné záběry si film sám jako střih nepozná
        st.cut()
    if shot == CLIMB:
        # ve výšce okraje; když učeň vyleze, kamera ustoupí a pak se s ním skloní na trávu
        at = V((8.70, -12.1, 0.76)).lerp(V((9.05, -10.95, 0.72)), ramp(t, 2.9, 5.1, "sine"))
        high = key(t, [(0, 1.02), (2.9, 1.06), (4.45, 1.46, "sine"), (4.95, 1.60, "sine"), (5.55, 0.66, "sine")])
        look = V((7.5, LEDGE.y, high)).lerp(V((7.5, -14.8, high)), ramp(t, 4.7, 5.5, "sine"))
        st.camera(at + air * 0.01, look, 50)
    elif shot == ABOVE:
        # přes učňovo rameno; kamera se zvedne a ukáže, kam se vyšplhal
        w = ease((t - ABOVE) / (DROP1 - ABOVE), "sine")
        at = V((5.3, -18.3, 1.35)).lerp(V((5.8, -17.7, 1.85)), w)
        st.camera(at + air * 0.02, V((8.9, -8.0, 2.0)).lerp(V((9.4, -8.0, 2.15)), w), 58)
    elif shot in (DROP1, DROP3):
        # pokaždé stejně: v celku je vidět učeň i zasněžená větev nad ním, s dopadem hroudy kamera přijede k němu. Vlevo kamínky.
        plop = PLOPS[0] if shot == DROP1 else PLOPS[2]
        w = ramp(t, plop - 0.65, plop + 0.75, "inout")
        at = V((17.9, -8.1, 0.70)).lerp(V((13.65, -10.9, 0.86)), w)
        st.camera(at + air * 0.006 + hit * 0.3, V((10.6, -12.9, 2.0)).lerp(V((10.75, -12.75, 0.86)), w) + hit * 0.3, 62 - 3 * w)
        st.focus((hero.head_world() - at).length, 11.0 - 6.5 * w)
    elif shot == DROP2:
        w = ramp(t, DROP2, DROP3, "sine")
        at = V((12.35, -10.75, 1.02)).lerp(V((12.2, -10.9, 1.04)), w)
        st.camera(at + air * 0.008, V((10.62, -12.5, 1.34)), 42)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == SLOPE:
        w = ramp(t, SLOPE, BRACE, "sine")
        at = V((10.4, -11.4, 0.85)).lerp(V((10.7, -10.8, 0.90)), w)
        st.camera(at + air * 0.01 + hit, V((12.9, 0.0, 2.75)) + hit, 58)
    elif shot == BRACE:
        w = ramp(t, BRACE, RISE, "sine")
        at = V((12.75, -9.1, 0.78)).lerp(V((12.55, -9.45, 0.82)), w)
        st.camera(at + air * 0.012 + hit * 0.7, V((11.35, -12.5, 0.98)) + hit * 0.7, 50)
        st.focus((hero.head_world() - at).length, 4.0)
    elif shot == RISE:
        w = ramp(t, RISE, ROAR, "sine")
        at = V((13.5, -14.6, 0.75)).lerp(V((12.9, -11.7, 0.45)), w)
        st.camera(at + air * 0.012 + hit, SPOT + V((-0.3, 0, key(t, [(RISE + 0.4, 1.55), (ROAR - 0.6, 2.2)], "sine"))) + hit, 52)
    elif shot == ROAR:
        w = ease((t - ROAR) / (WIDE - ROAR), "sine")
        a = math.radians(-82 - 9 * w)
        far = 8.0 - 0.9 * w
        at = SPOT + V((math.cos(a) * far, math.sin(a) * far, 0.40))
        st.camera(at + air * 0.015 + hit, SPOT + V((0, 0, 2.25 + 0.2 * w)) + hit, 56)
    elif shot == WIDE:
        # přes učně: malý učeň, velký golem a za ním celý svah v pohybu
        w = ease((t - WIDE) / (WAVE - WIDE), "sine")
        at = V((11.9, -17.3, 1.75)).lerp(V((11.95, -16.7, 1.65)), w)
        st.camera(at + air * 0.02 + hit, V((12.6, -3.0, 2.75)) + hit, 58)
    elif shot == WAVE:
        w = ramp(t, WAVE, LOOP[0], "sine")
        at = V((12.6, -10.3, 0.95)).lerp(V((12.35, -10.6, 1.0)), w)
        st.camera(at + air * 0.015, V((10.65, -12.35, 1.15)), 46)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot in LOOP:
        # třikrát tentýž záběr; dovnitř jede pokaždé stejně
        w = (t - shot) / BEAT
        at = V((12.45, -15.0, 1.15)).lerp(V((12.38, -14.85, 1.13)), w)
        st.camera(at + hit, V((10.25, -7.0, 1.95)) + hit, 58)
    elif shot == FACE:
        w = ramp(t, FACE, FISTS, "sine")
        at = V((11.75, -10.35, 0.98)).lerp(V((11.6, -10.65, 0.92)), w)
        st.camera(at + air * 0.012, V((10.6, -12.4, 1.23)), 40)
        st.focus((hero.head_world() - at).length, 2.2)
    else:
        w = ramp(t, FISTS, META["duration"], "sine")
        at = V((11.95, -15.1, 0.66)).lerp(V((11.85, -14.85, 0.62)), w)
        st.camera(at + air * 0.012 + hit, V((9.75, -6.4, 2.1 + 0.75 * ramp(t, FISTS + 0.5, FISTS + 1.6))) + hit, 62)

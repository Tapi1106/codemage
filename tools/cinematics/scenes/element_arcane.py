"""Živel Arkána – hvězdná noc na louce u Oltáře Sebe (skutečná mapa prologue). Vize při odemčení živlu.

Arkána je čistá magie bez živlu. Učeň napíše do vzduchu jednu runu, nebe ji zopakuje souhvězdím a hvězdy k němu sestoupí
jako runy. Složí se z nich hvězdný orloj: kruhy tikají, krouží po nich hranaté planety a procházejí věží, stromy i zemí,
aniž co poškodí (ve hře arkána prochází štíty). Barva: fialová a růžová v indigové noci, jediné teplé body jsou lucerny.

   0,0–4,0   TVÁŘ: polodetail zepředu, zavřené oči, dech. Nad dlaní se rozsvítí první runa a učeň otevře oči.
   4,0–7,4   NEBE: nízko za ramenem, učeň dole, nebe nahoře. Runa vyletí z dlaně vzhůru, hvězdy se spojí do stejného znaku a začnou padat.
   7,4–10,8  LOUKA: velký celek od jihozápadu, pohled sjede za padajícími hvězdami k malé postavě; na zemi se rozsvítí ciferník a první kruhy.
  10,8–14,4  UVNITŘ ORLOJE: oblet zprava dopředu mezi kruhy, poslední runy zapadají na místo, učeň se rozhlíží a natáhne ruku.
  14,4–18,8  VRCHOL: učeň zvedne hůl, orloj se otevře přes celou louku a kamera couvá a stoupá do velkého celku; nebe se točí s ním.
             Od 17,6 s se kruhy skládají do drahokamu hole ještě ve velkém celku (zblízka by prolétly kamerou).
  18,8–22,0  KLID: poslední jiskra zapadne do drahokamu, hůl klesne, nad dlaní zůstane první runa. Učeň ji sevře a usměje se.

Stav (31. 12.): stilly všech záběrů prošly, `--dry` + lint bez nálezů. Chybí prohlídka rychlého náhledu v pohybu (dělá hlavní agent).
"""
import math

import bpy
import numpy as np

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, noise, path, ramp, rand
from film.world import Location

V = kit.Vector
TAU = math.tau

META = {
    "id": "element_arcane", "duration": 22.0, "order": 500,
    "title": {"cs": "Arkána", "en": "Arcane"},
    "trigger": "element:arcane",
    "locations": ["prologue"],
    "captions": [(14.7, 19.3, "Arkána je čistá magie. Prochází štíty.", "Arcane is pure magic. It passes through shields.")],
    "sound": {"music": {"file": "village.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.6}},
}

#: Začátky záběrů.
FACE_AT, SKY, MEADOW, INSIDE, PEAK, CALM, END = 0.0, 4.0, 7.4, 10.8, 14.4, 18.8, 22.0
SPOT = V((19.3, -12.0, 0.0))          # kde učeň stojí: volná louka mezi oltářem a řekou
FACE = -58.0                          # kam se dívá: k jihovýchodu, Adinu věž má přesně za zády
SIGN = 5                              # první runa (z dlaně i v souhvězdí)
LIT = 1.7                             # rozsvítí se nad dlaní
SENT = 4.7                            # vyletí z dlaně
ANSWER = 5.3                          # hvězdy odpoví
OPEN = 14.9                           # orloj se začne otevírat
WIDE = 17.0                           # je otevřený přes celou louku
FOLD = 17.6                           # orloj se začne skládat (složí se ještě ve velkém celku)
FLIGHT = 1.5                          # jak dlouho hvězda padá
BACK = -84.0                          # velký celek: kamera couvá tímto směrem (azimut od učně); mezi keři, mimo stromy mapy


def P(x: float, y: float, z: float) -> kit.Vector:
    """Bod v učňově soustavě: x před ním, y vlevo od něj, z nahoru."""
    a = math.radians(FACE)
    return SPOT + V((math.cos(a) * x - math.sin(a) * y, math.sin(a) * x + math.cos(a) * y, z))


def direction(azimuth: float, height: float) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


def around(radius: float, angle: float, height: float) -> kit.Vector:
    """Bod na kružnici kolem učně; 0° = před ním, 90° = po jeho levici."""
    return SPOT + direction(FACE + angle, 0) * radius + V((0, 0, height))


def course(t: float, points: list) -> kit.Vector:
    """Plynulá dráha body ve světě: [(čas, bod), …]."""
    return V(path(t, [(when, tuple(at)) for when, at in points]))


def arr(v) -> np.ndarray:
    return np.array(tuple(v), np.float32)


def tint(name: str, power: float) -> tuple:
    return (*kit.col(name)[:3], power)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


# ---- svítící tělesa --------------------------------------------------------------------------------------

def light_material():
    """Plné svítící světlo beze stínu a mlhy. Kreslí se do hloubky, takže runy drží ostrost i zákryt."""
    mat = bpy.data.materials.get("FilmArcane")
    if mat is None:
        mat = bpy.data.materials.new("FilmArcane")
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        color, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        color.attribute_name = "Color"
        links.new(color.outputs["Color"], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
    return mat


class Shine:
    """Síť ze svítících ploch: každý snímek dostane vrcholy a barvy rohů."""

    def __init__(self, st, name: str, count: int, faces) -> None:
        self.mesh = bpy.data.meshes.new(name)
        self.mesh.from_pydata([(0, 0, 0)] * count, [], faces)
        self.mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.obj = st.add(name, self.mesh, light_material(), shadow=False)
        self.loops = np.array([v for f in faces for v in f], np.int64)

    def draw(self, co: np.ndarray, colors: np.ndarray) -> None:
        self.obj.hide_render = False
        self.mesh.vertices.foreach_set("co", co.astype(np.float32).ravel())
        rgba = np.ones((len(self.loops), 4), np.float32)
        rgba[:, :3] = colors
        self.mesh.color_attributes["Color"].data.foreach_set("color", rgba.ravel())
        self.mesh.update()

    def hide(self) -> None:
        self.obj.hide_render = True


BOX = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))
#: Jas stěn kvádru: lícní stěny naplno, boky tmavší, aby runa působila jako hranaté těleso.
TONES = (1.0, 1.0, 0.42, 0.42, 0.42, 0.42)


class Runes(Shine):
    """Runy z hranatých tahů. show() dostane pro každou runu polohu, tři osy, velikost a barvu."""

    def __init__(self, st, name: str, signs, bold: float = 0.075) -> None:
        local, owner, faces, tones = [], [], [], []
        for k, sign in enumerate(signs):
            for (x0, y0), (x1, y1) in fx.rune_strokes(sign):
                a, b = np.array(((x0 - .5) * .62, y0 - .5)), np.array(((x1 - .5) * .62, y1 - .5))
                way = (b - a) / max(1e-6, float(np.hypot(*(b - a))))
                side = np.array((-way[1], way[0])) * bold
                a, b = a - way * bold, b + way * bold
                base = len(local)
                for w in (-.07, .07):
                    local += [(*(a - side), w), (*(a + side), w), (*(b - side), w), (*(b + side), w)]
                owner += [k] * 8
                faces += [tuple(base + i for i in f) for f in BOX]
                tones += [tone for tone in TONES for _ in range(4)]
        super().__init__(st, name, len(local), faces)
        self.local, self.owner, self.tones = np.array(local, np.float32), np.array(owner), np.array(tones, np.float32)[:, None]
        self.loop_owner = self.owner[self.loops]

    def show(self, at, along, up, out, size, color) -> None:
        o, p = self.owner, self.local
        self.draw(at[o] + (p[:, 0:1] * along[o] + p[:, 1:2] * up[o] + p[:, 2:3] * out[o]) * size[o][:, None], color[self.loop_owner] * self.tones)


class Hoop(Shine):
    """Dvě tenké obruče, mezi kterými runy stojí; drawn 0..1 = kolik z obvodu už je nakresleno."""

    N = 112

    def __init__(self, st, name: str) -> None:
        faces = []
        for rail in range(2):
            for i in range(self.N):
                a = (rail * (self.N + 1) + i) * 4
                faces += [(a + j, a + (j + 1) % 4, a + 4 + (j + 1) % 4, a + 4 + j) for j in range(4)]
        super().__init__(st, name, 2 * 4 * (self.N + 1), faces)

    def show(self, hub, axes, radius: float, half: float, flat: bool, drawn: float, thick: float, color, start: float) -> None:
        a = np.minimum(np.linspace(0, TAU, self.N + 1), TAU * drawn) + start
        ex, ey, ez = axes
        out = np.cos(a)[:, None] * ex + np.sin(a)[:, None] * ey
        rows = []
        for side in (-1, 1):
            r, z = (radius + side * half, 0.0) if flat else (radius, side * half)
            for dr, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                rows.append(hub + out * (r + dr * thick) + ez * (z + dz * thick))
        co = np.stack(rows, axis=1).reshape(self.N + 1, 2, 4, 3).transpose(1, 0, 2, 3).reshape(-1, 3)
        self.draw(co, np.broadcast_to(np.asarray(color, np.float32), (len(self.loops), 3)))


# ---- orloj -----------------------------------------------------------------------------------------------

def tick_tock(t: float, beat: float) -> float:
    """Chod orloje: každý úder skočí o dílek, trochu přeběhne a usadí se. Vrací čas, ve kterém ručička opravdu je."""
    n = math.floor(t / beat)
    return (n + ease(clamp((t / beat - n) / 0.55), "back")) * beat


class Ring:
    """Jeden kruh orloje. small = poloměr kolem učně, big = poloměr ve velkém celku, arrive = kdy dosednou první a poslední runa."""

    def __init__(self, st, index: int, *, small: float, big: float, count: int, band: float, tilt: float, turn: float, speed: float,
                 arrive: tuple, tones: tuple, flat: bool = False, drift: float = 0.0) -> None:
        self.small, self.big, self.count, self.band, self.tilt, self.turn = small, big, count, band, tilt, turn
        self.speed, self.flat, self.drift, self.index = speed, flat, drift, index
        self.runes = Runes(st, f"runy{index}", [index * 7 + k * 5 + 1 for k in range(count)])
        self.hoop = Hoop(st, f"obruc{index}")
        self.tones = fx.colors(list(tones))[:, :3]
        self.white = fx.colors(["white"])[0, :3]
        order = np.array([rand(k, 50 + index) for k in range(count)])
        self.land = arrive[0] + (arrive[1] - arrive[0]) * (np.arange(count) + 0.6 * order) / count      # po obvodu jedna za druhou
        self.sky = np.array([(-6.5 + 5 * rand(k, 61 + index), 5.0 + 5 * rand(k, 62 + index), 13 + 6 * rand(k, 63 + index)) for k in range(count)],
                            np.float32)

    def axes(self, t: float):
        turn, tilt = math.radians(self.turn + self.drift * t), math.radians(self.tilt)
        m = kit.Matrix.Rotation(turn, 3, "Z") @ kit.Matrix.Rotation(tilt, 3, "X")
        return tuple(arr(m.col[i]) for i in range(3))

    def angle(self, t: float) -> float:
        """Uvnitř orloj tiká, ve velkém celku kruhy plynou."""
        flow = ramp(t, OPEN, OPEN + 1.2)
        return math.radians(self.speed) * (tick_tock(t, 0.9) * (1 - flow) + (t + 0.2) * flow)

    def radius(self, st) -> float:
        return (self.small + (self.big - self.small) * st.wide) * st.fold

    def point(self, st, t: float, phase: float) -> np.ndarray:
        ex, ey, _ = self.axes(t)
        a = self.angle(t) + phase
        return st.hub + (math.cos(a) * ex + math.sin(a) * ey) * self.radius(st)

    def draw(self, st, t: float) -> None:
        if t < self.land[0] - FLIGHT or st.fold < 0.02:
            self.runes.hide()
            self.hoop.hide()
            return
        ex, ey, ez = self.axes(t)
        hub = arr(SPOT + V((0, 0, 0.07))) if self.flat else st.hub
        a = self.angle(t) + np.arange(self.count) / self.count * TAU
        out = np.cos(a)[:, None] * ex + np.sin(a)[:, None] * ey
        along = -np.sin(a)[:, None] * ex + np.cos(a)[:, None] * ey
        level = np.tile(ez, (self.count, 1))
        radius = self.radius(st)
        k = radius / self.small
        size = self.band * k
        slot = hub + out * radius
        u = np.clip((t - self.land + FLIGHT) / FLIGHT, 0, 1)                      # 0 = ještě hvězda, 1 = na místě
        at = slot + self.sky * (1 - smooth(u))[:, None]
        since = t - self.land
        grow = np.clip((since + 0.18) / 0.35, 0, 1)
        grow = grow * (1 + 0.5 * np.sin(grow * math.pi))                          # rozevře se a dosedne
        flash = np.exp(-np.maximum(since, 0) * 3.2) * (since > -0.2)
        wave = 0.5 + 0.5 * np.cos(np.arange(self.count) / self.count * TAU * 2 - t * 2.4 + self.index)
        color = self.tones[np.arange(self.count) % len(self.tones)] * (0.95 + 0.55 * wave[:, None])
        color = color * (1 - 0.8 * flash[:, None]) + self.white * 1.2 * flash[:, None]
        faces = (along, out, level) if self.flat else (along, level, out)
        self.runes.show(at, *faces, size * grow, color)
        full = float(self.land[-1]) + 0.3
        drawn = ramp(t, float(self.land[0]), full, "sine")
        if drawn > 0.002:
            closed = 0.6 * math.exp(-(t - full) * 2.5) if t > full else 0.0       # kruh se uzavřel: krátce se rozsvítí celý
            self.hoop.show(hub, (ex, ey, ez), radius, size * 0.86, self.flat, drawn, 0.011 * k ** 0.8 * (1 + st.wide), self.tones[0] * (0.75 + closed),
                           self.angle(t))
        else:
            self.hoop.hide()
        for i in np.nonzero((u > 0) & (u < 1))[0]:                                # padající hvězda s ocasem
            tail = np.clip(u[i] - np.array((0.0, 0.04, 0.09, 0.15, 0.22)), 0, 1)
            seen = min(1.0, u[i] * 5) * min(1.0, (1 - u[i]) * 8 + 0.15)
            st.streaks.line(slot[i] + self.sky[i] * (1 - smooth(tail))[:, None], np.array((0.075, 0.06, 0.045, 0.03, 0.0)) * (1 + 0.6 * k ** 0.5),
                            [(*(self.tones[1] * f + self.white * (1 - f)), 1.5 * seen * g) for f, g in ((0, 1), (.3, .8), (.6, .5), (.9, .25), (1, 0))])
            st.falling.append((at[i], 0.12 * k ** 0.5 * seen, (*self.white, 1.5 * seen)))


class Planet(Shine):
    """Hranatá planeta: osmistěn s vlastním odstínem každé stěny, obíhá po svém kruhu."""

    FACES = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]

    def __init__(self, st, index: int, ring: Ring, phase: float, size: float, tones: tuple) -> None:
        super().__init__(st, f"planeta{index}", 6, self.FACES)
        self.ring, self.phase, self.size, self.index = ring, phase, size, index
        light = np.array((1.25, 0.8, 0.55, 0.95, 0.6, 0.42, 0.34, 0.5))
        self.tone = np.repeat(fx.colors(list(tones))[np.arange(8) % len(tones), :3] * light[:, None], 3, axis=0)
        self.shape = np.array(((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.25), (0, 0, -1.25)), np.float32)

    def show(self, st, t: float) -> None:
        full = float(self.ring.land[-1])
        size = self.size * ramp(t, full - 0.3, full + 0.5, "back") * (0.35 * st.wide * self.ring.big / self.ring.small + 1) * st.fold
        if size < 0.004:
            self.hide()
            return
        at = self.ring.point(st, t, self.phase)
        a = t * 0.9 + self.index
        c, s = math.cos(a), math.sin(a)
        p = self.shape
        turned = np.stack([c * p[:, 0] - s * p[:, 1], s * p[:, 0] + c * p[:, 1], p[:, 2]], axis=1)
        self.draw(at + turned * size, self.tone * 1.25)
        st.halos.append((at, size * 3.4, (*self.tone[0], 0.30)))


# ---- nebe ------------------------------------------------------------------------------------------------

class Heaven(kit._Stars):
    """Hvězdné nebe s mléčnou dráhou, které se otáčí kolem pólu. Pól leží nad orlojem, takže se nebe točí s ním."""

    def __init__(self, st, pole: kit.Vector, count: int = 1700, clouds: int = 90) -> None:
        super().__init__(st, count=count + clouds)
        rng = np.random.default_rng(23)
        n = self.count
        order = np.arange(n)
        self.pole = np.array(tuple(pole.normalized()))
        axis = np.array(tuple(direction(FACE + 78, 28)))         # mléčná dráha je pás kolem kružnice s touto osou
        e1 = np.cross(axis, (0, 0, 1.0))
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(axis, e1)
        a = rng.uniform(0, TAU, n)
        band = np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2 + rng.normal(0, 0.12, n)[:, None] * axis
        glow = (order >= count) & (order < count + clouds)
        base = np.where(((order < count * 0.5) | glow)[:, None], band, rng.normal(size=(n, 3)))
        self.base = base / np.linalg.norm(base, axis=1, keepdims=True)
        self.size[:count] = 600 * rng.uniform(0.0010, 0.0026, count) * np.where(rng.random(count) < 0.07, 2.0, 1.0)
        self.size[count:count + clouds] = 600 * rng.uniform(0.07, 0.16, clouds)
        self.size[-2:] = 0.01                                    # měsíc dnes nesvítí
        self.tints = fx.colors(["white", "ice", "pink", "white", "cream", "mist"])[rng.integers(0, 6, n), :3]
        self.tints[glow] = fx.colors(["violet", "orchid", "denim"])[rng.integers(0, 3, int(glow.sum())), :3]
        self.level = np.where(glow, 0.045, 1.0) * self.tone
        self.angle = 0.0

    def turned(self, angle: float, dirs: np.ndarray) -> np.ndarray:
        k, c, s = self.pole, math.cos(angle), math.sin(angle)
        return dirs * c + np.cross(k, dirs) * s + np.outer(dirs @ k, k) * (1 - c)

    def tick(self, st) -> None:
        dirs = self.turned(self.angle, self.base)
        right, up, _ = st.camera_axes()
        centers = arr(st.cam.matrix_world.translation) + dirs * self.radius
        ax, ay = arr(right)[None] * self.size[:, None], arr(up)[None] * self.size[:, None]
        corners = np.stack([centers - ax - ay, centers + ax - ay, centers + ax + ay, centers - ax + ay], axis=1)
        self.mesh.vertices.foreach_set("co", corners.astype(np.float32).ravel())
        colors = np.empty((self.count, 4), np.float32)
        colors[:, :3] = self.tints
        colors[:, 3] = self.level * smooth(dirs[:, 2] / 0.12) * self.strength * 1.7 * (0.8 + 0.2 * np.sin(st.time * 1.6 + self.phase))
        self.mesh.color_attributes["Color"].data.foreach_set("color", np.repeat(colors, 4, axis=0).ravel())
        self.mesh.update()


def unfogged(item, shape: str):
    """Vzdálené světlo (souhvězdí, stopy hvězd): stejný tvar, jen na něj nesahá mlha."""
    item.obj.data.materials[0] = kit.soft_material(shape, "add", fog=False)
    return item


# ---- stavba ----------------------------------------------------------------------------------------------

def plant(st) -> None:
    """Les za okrajem mapy z herních stromů a hory v dálce. V mapě samé se nic nemění; cesta kamery zůstává volná."""
    lane = direction(BACK, 0)
    n = 0
    for gap, step, size in ((1.6, 2.2, 1.0), (4.0, 2.6, 1.15), (7.0, 3.0, 1.3), (11.0, 3.6, 1.5)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        for k in range(int(2 * ((x1 - x0) + (y1 - y0)) / step)):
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
            off = V((x, y, 0)) - SPOT
            if off.dot(lane) > 0 and abs(off.x * lane.y - off.y * lane.x) < 3.2:
                continue
            kind = f"conifer_{n % 3}" if rand(n, 8) < 0.7 else f"tree_{n % 3}"
            st.model(kind, (x, y, 0.0), 360 * rand(n, 6), size * (0.85 + 0.35 * rand(n, 7)))
    for name, azimuth, far, size in (("far_hills_0", 20, 125, 1.5), ("far_hills_1", 75, 140, 1.7), ("far_mountain_0", 118, 150, 1.0),
                                     ("far_hills_0", 150, 130, 1.5), ("far_hills_1", 200, 135, 1.6), ("far_hills_0", 250, 125, 1.5),
                                     ("far_mountain_1", 292, 160, 1.0), ("far_hills_1", 325, 140, 1.7)):
        st.model(name, V((13.0, -10.0, -1.0)) + direction(azimuth, 0) * far, azimuth + 90, size)


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    plant(st)
    st.night(150, 40, 1.0, stars=False, moon=False)
    st.heaven = Heaven(st, direction(BACK + 180, 27))
    st.tickers.append(st.heaven)
    place.sway(0.5, SPOT, 30.0)
    if place.grass is not None:
        nature.mow(place.grass, SPOT, 2.1, 0.5)
        st.grass = nature.GrassWind(st, place.grass, strength=0.7)
    st.flicker = nature.LampFlicker(st, place.lamps, 0.4, halo=0.6)
    st.motes = vfx.Motes(st, (SPOT.x, SPOT.y, 1.2), (12, 12, 2.4), 70, "magic", seed=4)

    # ---- světla a záře kouzla
    st.palm_lamp = st.lamp(SPOT, "orchid", 0.0, radius=0.3)
    st.hub_lamp = st.lamp(SPOT, "orchid", 0.0, radius=1.2)
    st.sky_lamp = st.lamp(SPOT + V((0, 0, 9)), "violet", 0.0, radius=3.0)
    st.streaks = fx.Trails(st, 1400, name="padajici")
    st.arcs = unfogged(fx.Trails(st, 2600, name="stopy_hvezd"), "band")
    st.figure = unfogged(fx.Trails(st, 60, name="souhvezdi"), "band")
    st.figure_stars = unfogged(fx.Soft(st, 24, shape="glow", blend="add", manual=True, max_screen=0.9, name="souhvezdi_hvezdy"), "glow")
    st.glows = fx.Soft(st, 260, shape="glow", blend="add", manual=True, max_screen=0.9, name="zare")
    st.gem = fx.Glow(st, color="pink", size=0.3, power=0.0)

    # ---- orloj: ciferník na zemi, čtyři kruhy kolem učně a jeden obří, který přiletí až do velkého celku
    st.sign = Runes(st, "prvni_runa", [SIGN], bold=0.085)
    st.rings = r = [
        Ring(st, 0, small=1.55, big=2.6, count=16, band=0.30, tilt=0, turn=0, speed=9, arrive=(8.1, 9.5), tones=("orchid", "pink"), flat=True),
        Ring(st, 1, small=1.30, big=2.4, count=14, band=0.26, tilt=14, turn=20, speed=-20, arrive=(8.8, 10.3), tones=("pink", "white"), drift=5),
        Ring(st, 2, small=2.00, big=4.6, count=18, band=0.32, tilt=34, turn=150, speed=15, arrive=(9.4, 11.4), tones=("orchid", "pink"), drift=-4),
        Ring(st, 3, small=2.75, big=6.4, count=22, band=0.38, tilt=66, turn=65, speed=-11, arrive=(10.2, 12.8), tones=("violet", "orchid"), drift=3),
        Ring(st, 4, small=3.60, big=9.6, count=26, band=0.42, tilt=20, turn=250, speed=8, arrive=(11.4, 13.6), tones=("orchid", "pink"), drift=2),
        Ring(st, 5, small=4.60, big=14.0, count=30, band=0.44, tilt=13, turn=100, speed=-6, arrive=(15.5, 17.0), tones=("violet", "pink"), drift=-2),
    ]
    st.planets = [
        Planet(st, 0, r[1], 0.6, 0.075, ("white", "cream", "peach")),
        Planet(st, 1, r[2], 2.4, 0.13, ("pink", "orchid")),
        Planet(st, 2, r[3], 4.2, 0.17, ("cyan", "sky", "denim")),
        Planet(st, 3, r[4], 1.2, 0.23, ("orchid", "violet", "pink")),
        Planet(st, 4, r[4], 4.0, 0.15, ("mint", "teal")),
        Planet(st, 5, r[5], 5.4, 0.30, ("yellow", "gold", "peach")),
    ]

    # ---- učeň
    st.hero = hero = Actor(st, "hero", seed=5).at(SPOT, FACE)
    hero.do(0.0, "expression", eyes="closed", brows=(0.1, 0.0))
    hero.do(0.0, "pose", lean=3, nod=-0.25, blend=0.01)
    hero.do(LIT + 0.75, "expression", eyes="open", brows=(0.5, -0.3), mouth="neutral")
    hero.do(LIT + 0.75, "pose", lean=1, blend=0.6)
    hero.do(3.2, "expression", eyes="open", brows=(0.6, -0.3), mouth="smile")
    hero.do(SENT - 0.5, "pose", lean=6, crouch=0.10, blend=0.35)                  # nápřah a vypuštění runy vzhůru
    hero.do(SENT - 0.05, "pose", lean=-8, heels=0.4, blend=0.3)
    hero.do(SENT + 1.2, "pose", lean=-6, blend=0.6)
    hero.do(MEADOW, "pose", lean=-5, blend=0.5)
    hero.do(INSIDE, "expression", eyes="wide", brows=(0.8, -0.3), mouth="o")
    hero.do(INSIDE, "pose", lean=-2, blend=0.5)
    hero.do(INSIDE + 1.7, "expression", eyes="open", brows=(0.5, -0.2), mouth="smile")
    hero.do(PEAK - 0.25, "pose", lean=5, crouch=0.22, blend=0.4)                  # nadechne se a vztyčí hůl
    hero.do(PEAK + 0.35, "pose", lean=-7, heels=0.5, blend=0.6)                    # paži s holí vede act() po snímcích
    hero.do(PEAK + 0.3, "expression", eyes="open", brows=(-0.2, 0.4), mouth="grin")
    hero.do(CALM, "expression", eyes="open", brows=(0.3, 0.0), mouth="neutral")
    hero.do(FOLD + 1.3, "pose", lean=2, blend=1.0)                                # hůl sestoupí zpátky na zem
    hero.do(20.5, "expression", eyes="open", brows=(0.4, -0.1), mouth="smile")


# ---- film ------------------------------------------------------------------------------------------------

def frame(st: kit.Stage, t: float) -> None:
    shoot(st, t)
    light(st, t)
    act(st, t)
    orloj(st, t)
    heaven(st, t)
    st.fade(1 - ramp(t, 0.0, 0.9, "sine") if t < 2 else ramp(t, END - 0.75, END - 0.08, "sine"), "night" if t < 2 else "pink")


def shot_of(t: float) -> float:
    return max(start for start in (FACE_AT, SKY, MEADOW, INSIDE, PEAK, CALM) if start <= t + 1e-6)


def light(st, t: float) -> None:
    """Noc: chladné hvězdné světlo od severozápadu, fialový obzor. Jak orloj sílí, okolí se zalévá jeho barvou."""
    power = ramp(t, 8.0, 12.0) * (1 - ramp(t, FOLD + 0.3, FOLD + 1.8))
    st.sun(150, 42, (0.60, 0.66, 1.0), 1.25, kit.mix((0.050, 0.055, 0.125), (0.085, 0.055, 0.16), power)[:3], gain=0.42)
    st.rimlight(128, 24, "orchid", 0.45 + 0.35 * power)
    st.sky((0.150, 0.062, 0.215), (0.008, 0.010, 0.040), (0.040, 0.026, 0.110))
    st.fog(0.62, 14.0, 120.0, (0.085, 0.045, 0.150))
    st.grade((0.96, 0.92, 1.06))
    st.contrast(0.004, 0.80)
    st.painted_clouds(0.0)
    st.hero_light(mood="arcane", key=1.0, rim=1.2, fill=0.9)


REST = P(0.14, -0.34, 0.46)                                                   # volná dlaň spuštěná u boku


def palm_at(t: float) -> kit.Vector:
    """Kde má učeň volnou dlaň: jedna plynulá dráha přes celý film, aby ruka nikdy neškubla (ani po střihu)."""
    at = course(t, [(0.5, REST), (0.7, P(0.30, -0.44, 0.72)), (1.7, P(0.40, -0.50, 0.88)), (SENT - 0.45, P(0.40, -0.50, 0.86)),
                    (SENT - 0.1, P(0.34, -0.46, 0.76)), (SENT + 0.35, P(0.36, -0.42, 1.62)), (MEADOW, P(0.64, -0.30, 1.38)),
                    (MEADOW + 0.45, P(0.70, -0.25, 1.15)), (MEADOW + 1.2, REST), (INSIDE + 0.3, REST),    # dolů obloukem vpřed, ne přes tvář (INSIDE + 1.0, P(0.50, -0.46, 1.00)), (PEAK - 0.5, P(0.50, -0.46, 1.00)),
                    (PEAK + 0.1, REST), (CALM, REST), (CALM + 0.7, P(0.40, -0.48, 0.88)), (END, P(0.40, -0.48, 0.88))])
    if INSIDE + 1.0 < t < PEAK - 0.5:
        at = at + V((0, 0, 0.05 * math.sin(t * 1.3)))
    return at


def act(st, t: float) -> None:
    hero = st.hero
    if t > 0.5:
        hero.set(reach_b=tuple(palm_at(t)), hand_b="fist" if t > 21.05 else "open", wrist_b=(0.0, 60.0))
    lift = smooth((t - PEAK - 0.15) / 0.85) * (1 - smooth((t - FOLD - 1.3) / 1.1))       # hůl vzhůru a zpátky na zem
    if lift > 0.002:
        hero.set(arm_a=(20 + 138 * lift, 16 - 2 * lift, 14 + 4 * lift), staff_rot=-6 * lift, staff_plant=False)
    if t < LIT + 0.6:
        hero.watch(None)
    elif t < SENT + 0.1:
        hero.watch(P(0.40, -0.49, 1.08))
    elif t < MEADOW:                                          # pohled letí s runou vzhůru k souhvězdí
        w = clamp((t - SENT) / 1.05)
        hero.watch(palm_at(t) + V((0, 0, 0.25)) + direction(FACE - 9, 27) * min(8.0, 60 * w ** 2.4))
    elif t < INSIDE:
        hero.watch(P(3.5, 0.6, 3.2))
    elif t < PEAK:                                            # sleduje planetu, která kolem něj obíhá
        hero.watch(course(t, [(INSIDE, P(2.0, 1.6, 2.2)), (INSIDE + 1.4, P(2.2, 0.6, 1.7)), (INSIDE + 2.4, P(2.0, -0.7, 1.3)), (PEAK, P(2.2, -0.2, 1.6))]))
    elif t < CALM:
        hero.watch(P(2.4, 0.3, 4.2))
    else:                                                 # pohled sjede z hole k runě v dlani a pak vpřed
        hero.watch(course(t, [(19.6, P(1.0, 0.55, 1.75)), (20.3, P(0.40, -0.49, 1.08)), (21.1, P(0.40, -0.49, 1.08)), (21.8, P(3.0, 0.4, 1.25))]))


def first_sign(st, t: float) -> None:
    """První runa: nad dlaní, pak letí k nebi; v klidu se vrátí a učeň ji sevře v dlani."""
    at, size, born = P(0.40, -0.49, 1.12 + 0.018 * math.sin(t * 2.2)), 0.25 * ramp(t, LIT, LIT + 0.5, "back"), LIT
    if SENT - 0.45 <= t < CALM:
        w = clamp((t - SENT) / 1.05)
        at = palm_at(min(t, MEADOW)) + V((0, 0, 0.25)) + direction(FACE - 9, 27) * (60 * w ** 2.4)
        size = 0.25 * (1 + 3 * w) if w < 1 else 0.0
    elif t >= CALM:
        born = 19.9
        size = 0.25 * ramp(t, 19.9, 20.4, "back") * (1 - ramp(t, 20.95, 21.2, "in"))
        at = at - V((0, 0, 0.16 * ramp(t, 20.85, 21.2)))
    if size > 0.004:
        side, up, ahead = (arr(a) for a in st.camera_axes())
        turn = 0.35 * math.sin(t * 1.1)
        side = side * math.cos(turn) + ahead * math.sin(turn)
        tone = np.array([tint("pink", 1)[:3]]) * (1.25 + 1.2 * math.exp(-max(0.0, t - born) * 2.5))
        st.sign.show(arr(at)[None], side[None], up[None], np.cross(side, up)[None], np.array([size]), tone)
        st.halos.append((arr(at), 1.45 * size, tint("orchid", 0.55)))
    else:
        st.sign.hide()
    st.palm_lamp.location = at + direction(FACE, 0) * 0.10 + V((0, 0, 0.05))
    st.palm_lamp.data.energy = 9.0 * min(1.5, size / 0.25) if t < SENT + 0.6 or t > CALM else 0.0


def orloj(st, t: float) -> None:
    hero = st.hero
    st.streaks.clear()
    st.falling, st.halos = [], []
    st.wide = 0.0 if t >= CALM else ease(clamp((t - OPEN) / (WIDE - OPEN)))
    st.fold = 1.0 - ramp(t, FOLD, FOLD + 1.5, "in")
    # střed orloje: hruď učně, ve velkém celku hvězda vysoko nad holí, nakonec drahokam hole
    hub = SPOT + V((0, 0, 1.15 + 5.6 * st.wide))
    if t >= CALM:
        hub = hub.lerp(hero.staff_top(), ramp(t, FOLD, FOLD + 1.3))
    st.hub = arr(hub)
    for item in st.rings:
        item.draw(st, t)
    for item in st.planets:
        item.show(st, t)
    first_sign(st, t)
    alive = ramp(t, 9.0, 12.0) * (1 - ramp(t, FOLD + 1.2, FOLD + 2.0))
    if st.wide > 0.01:                                        # hvězda uprostřed a paprsek z hole k ní
        on = min(1.0, st.wide * 4)
        st.halos.append((st.hub, 0.3 + 2.2 * st.wide, tint("pink", 0.9 * on)))
        st.halos.append((st.hub, 0.12 + 0.7 * st.wide, tint("white", 1.6 * on)))
        st.streaks.line(np.linspace(arr(hero.staff_top()), st.hub, 6), np.array((0.05, 0.10, 0.13, 0.13, 0.12, 0.10)) * (1 + st.wide), tint("pink", 0.55 * on))
    items = (st.halos + st.falling)[:st.glows.count]
    if items:
        st.glows.show(*(np.array([item[i] for item in items], np.float32) for i in range(3)))
    else:
        st.glows.size[:] = 0.0
    st.hub_lamp.location = hub + direction(FACE, 0) * 0.9 * (1 - st.wide) + V((0, 0, 0.55))
    st.hub_lamp.data.energy = alive * (45 + 900 * st.wide)
    st.sky_lamp.data.energy = 260 * ramp(t, MEADOW, 9.5) if t < INSIDE else 0.0
    caught = math.exp(-abs(t - FOLD - 1.35) * 2.2) if t > CALM else 0.0
    st.gem.at = hero.staff_top()
    st.gem.size = 0.16 + 0.5 * caught + 0.10 * alive
    st.gem.power = 0.12 + 0.75 * caught + 0.35 * alive + 0.35 * ramp(t, FOLD + 1.2, FOLD + 1.4)


def spin(t: float) -> float:
    """Nebe se skoro nehýbe, dokud se orloj neotevře; pak se točí s ním."""
    return -0.004 * t - (0.62 * ease(clamp((t - OPEN) / (CALM + 0.6 - OPEN)), "sine") if t < CALM else 0.0)


def heaven(st, t: float) -> None:
    sky, cam = st.heaven, arr(st.cam.matrix_world.translation)
    sky.angle = spin(t)
    # --- oblouky, které za sebou nechávají hvězdy točícího se nebe
    st.arcs.clear()
    strong = ramp(t, OPEN + 0.4, OPEN + 2.0) if t < CALM else 0.0
    if strong > 0:
        trail = [sky.turned(spin(t - ago), sky.base[:270]) for ago in np.linspace(0, 1.15, 9)]
        for k in range(270):
            pts = np.array([step[k] for step in trail])
            if pts[0, 2] > 0.05:
                fade = np.linspace(1, 0, 9) ** 1.4 * strong * float(smooth(pts[0, 2] / 0.2)) * (0.35 + 0.5 * rand(k, 90))
                st.arcs.line(cam + pts * 560, 1.3, np.concatenate([np.tile(sky.tints[k], (9, 1)), fade[:, None]], axis=1))
    # --- souhvězdí: stejná runa jako v dlani
    st.figure.clear()
    lit = ramp(t, ANSWER, ANSWER + 0.5) * (1 - ramp(t, 7.0, 7.4))
    if not SKY <= t < MEADOW or lit <= 0:
        st.figure_stars.size[:] = 0.0
        return
    mid = direction(FACE - 9, 27)
    side = mid.cross(V((0, 0, 1))).normalized()
    up = side.cross(mid)

    def spot(x: float, y: float) -> np.ndarray:
        return cam + arr((mid + side * (x - .5) * 0.223 + up * (y - .5) * 0.36).normalized() * 480)
    stars: dict = {}
    strokes = fx.rune_strokes(SIGN)
    for i, (a, b) in enumerate(strokes):
        begin = ANSWER + 0.35 + 0.9 * i / len(strokes)
        w = ramp(t, begin, begin + 0.45)
        stars.setdefault(a, begin - 0.2)
        stars.setdefault(b, begin + 0.35)
        if w > 0:
            p, q = spot(*a), spot(*b)
            st.figure.line(np.stack([p, p + (q - p) * w * 0.5, p + (q - p) * w]), 3.4, tint("pink", 0.9 * lit))
    level = [ramp(t, when, when + 0.25) * lit for when in stars.values()]
    burst = [1 + 1.1 * math.exp(-max(0.0, t - when) * 4) for when in stars.values()]
    st.figure_stars.show(np.array([spot(*s) for s in stars], np.float32), np.array([11 * b * v for b, v in zip(burst, level)], np.float32),
                         np.array([(1.0, 0.92, 1.0, 1.8 * v) for v in level], np.float32))


def shoot(st, t: float) -> None:
    shot, roll = shot_of(t), 0.0
    if shot == FACE_AT:
        w = ease(t / SKY, "sine")
        at, look, fov = P(2.60, -0.15, 0.98).lerp(P(2.25, -0.05, 1.05), w), P(0.0, -0.16, 1.17), 44 - 2 * w
    elif shot == SKY:
        w = ease((t - SKY) / (MEADOW - SKY), "sine")
        at = P(-2.40, -0.70, 0.40).lerp(P(-2.15, -0.62, 0.58), w)
        look, fov = at + direction(FACE + 3, 24.0 + 0.6 * w) * 10, 60
    elif shot == MEADOW:
        w = ease((t - MEADOW) / (INSIDE - MEADOW), "sine")
        at = V((14.6, -17.9, 1.25)).lerp(V((15.5, -18.5, 1.40)), w)
        look = course(t, [(MEADOW, SPOT + V((0, 0, 2.6))), (MEADOW + 2.1, SPOT + V((0, 0, 1.5))), (INSIDE, SPOT + V((0, 0, 1.35)))])
        fov = 58
    elif shot == INSIDE:
        w = ease((t - INSIDE) / (PEAK - INSIDE), "sine")
        # mírný nadhled: kruhy 2 a 3 mají vodorovné body ve výšce hrudi, kamera jde nad nimi (odstup od run aspoň 0,7 m)
        at, look, fov = around(3.3 - 0.3 * w, BACK - FACE - 15 - 78 * (1 - w), 2.1 - 0.2 * w), SPOT + V((0, 0, 1.18)), 58
    elif shot == PEAK:
        w = ease((t - PEAK) / (CALM - PEAK + 0.35), "sine")
        at = SPOT + direction(BACK, 0) * (5.2 + 23.5 * w) + V((0, 0, 0.9 + 10.0 * w ** 0.5))     # kruh 5 přilétá až po odjezdu
        look, fov = SPOT + V((0, 0, 1.45 + 4.9 * w)), 56 + 6 * w
    else:
        w = ease((t - CALM) / (END - CALM), "sine")
        at, look, fov = P(2.50, 0.38, 1.05).lerp(P(2.12, 0.08, 1.10), w), P(0.0, -0.02, 1.20), 46 - 3 * w
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6)) * 0.012
    st.camera(at + breath, look, fov, roll)
    st.motes.visible = shot in (MEADOW, INSIDE, PEAK)
    st.focus((st.hero.head_world() - at).length if shot in (FACE_AT, CALM) else None, 2.4)

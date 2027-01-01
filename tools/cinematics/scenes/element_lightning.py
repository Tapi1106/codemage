"""Vize při odemčení živlu Blesk: louka pod Adinou věží, nad ní se zvedne bouře a jediný obrovský hranatý blesk sjede do hole.

Hráč má pocítit napětí před úderem a pochopit povahu živlu: blesk přeskakuje na blízké cíle (hra: další dva zásahy do 4 m, pokaždé slabší).
Barvy: břidlicově modrá bouře, zlatý pruh u obzoru, jantarový blesk s bílým jádrem. Hrají i lidé citliví na světlo, proto blesk ani obraz
NIKDY neproblikává: tvar blesku se nemění, celý film má jedno měkké rozsvícení (náběh 0,3 s, dozvuk 2 s) a kouzlo mizí tím, že se vpije.

   0,0–4,4   BOUŘE SE STAHUJE: jeřáb od řeky dolů na louku, učeň dojde na místo a vzhlédne, hranaté mraky se zavírají nad věží.
   4,4–7,6   SOUSTŘEDĚNÍ: polodetail, obě ruce na holi, zavřené oči, drahokam se rozžíhá, z trávy stoupají jiskry.
   7,6–10,6  KRAJINA SE PROBUDÍ: lucerna na věži zezlátne, světelná nit z ní vyběhne vzhůru a kamera za ní do víru mraků nad věží.
  10,6–14,4  ÚDER: podhled zpod břehu, hůl stranou k nebi (tvář zůstává volná), chvíle ticha – a blesk. Drží, pak se shora celý vpije do hole.
  14,4–15,65 VÝPAD: střih do polodetailu z boku, učeň bodne holí k oltáři a první výboj opustí drahokam.
  15,65–17,8 PŘESKOK: široký záběr od severu, učeň zepředu v hloubce; výboj skáče z oltáře na lucernu a runový kámen směrem ke kameře,
            pokaždé slabší. Kamera lehce švenkuje za posledním skokem.
  17,8–21,6  KLID: mraky se protrhnou, zlaté světlo na tváři, v drahokamu zůstala jiskra; kamera se zvedne do nadhledu jako ve hře.

Hotovo podle --dry, lintu a stillů; náhled celého filmu dělá hlavní agent. Nezávislé na počtu snímků (žádné „každý snímek").
"""
import math

import bpy
import numpy as np

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location

from scenes._logo import _boxes

V = kit.Vector
TAU = math.tau

META = {
    "id": "element_lightning", "duration": 21.6, "order": 503,
    "title": {"cs": "Blesk", "en": "Lightning"},
    "trigger": "element:lightning",
    "locations": ["prologue"],
    "captions": [(14.6, 17.8, "Blesk přeskočí na blízké cíle.", "Lightning jumps to nearby targets.")],
    "sound": {"music": {"file": "mountains.ogg", "gain": 0.5, "fade_in": 1.0, "fade_out": 1.2}},
}

#: Začátky záběrů.
GATHER, FOCUS, WAKE, STRIKE, CHAIN, JUMP, CALM = 0.0, 4.4, 7.6, 10.6, 14.4, 15.65, 17.8
END = META["duration"]
SPOT = V((20.2, -12.0, 0.0))          # kde učeň stojí: louka jižně od oltáře
EYE = V((8.5, 7.0, 21.0))             # střed víru mraků za věží, odkud blesk sjede
HIT = 12.05                           # blesk vyrazí z mraků
FULL = HIT + 0.30                     # dosáhne hole a svítí naplno
DRINK = (13.25, 13.95)                # hůl ho shora celý vpije
FLING = CHAIN + 0.85                  # výboj opustí hůl (bodnutí začne 0,2 s po střihu, ať hůl po střihu nepřeskakuje)
JUMPS = (FLING, FLING + 0.6, FLING + 1.2)   # kdy vyrazí na oltář, lucernu a runový kámen (hra: každý další slabší na 0,7)
FAR = V((-0.93, -0.36, 0.0))          # kde u obzoru svítí poslední zlatý pruh (jihozápad)
WIND = (0.55, 0.83)
FACING, TO_ALTAR = -70, 70            # kam je učeň otočený při úderu (k jihu, ke kameře) a po střihu při přeskoku (k oltáři)
AMBER, HONEY, CORE = (1.0, 0.46, 0.05), (1.0, 0.74, 0.20), (1.0, 0.97, 0.84)


def direction(azimuth: float, height: float) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


def rgba(color, alpha: float = 1.0) -> np.ndarray:
    return np.array((*kit.col(color)[:3], alpha), np.float32)


def shining(name: str):
    """Svítí přímo barvou z vrcholů: mlha země na mraky nesahá, dálku si Storm barví sám."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    tint, glow, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
    tint.attribute_name = "Color"
    links.new(tint.outputs["Color"], glow.inputs["Color"])
    links.new(glow.outputs[0], out.inputs["Surface"])
    return mat


class Storm:
    """Hranatá bouřka: kupy z plochých kvádrů krouží kolem oka nad věží. Barvu si počítá sama (nahoře světlá, vespod tmavá, ze strany
    zapadajícího slunce zlatá) a zevnitř ji měkce prosvítí žhavá místa hot = [(bod, poloměr, síla)].

    close 0..1 = jak moc je nebe zavřené (mraky se sunou zdálky k oku a rostou), part 0..1 = jak se nakonec protrhnou."""

    def __init__(self, st) -> None:
        self.close, self.part, self.gold, self.hot, self.air = 0.0, 0.0, 1.0, [], (0.2, 0.2, 0.25)
        at, sizes, owner, lift = [], [], [], []
        self.radius, self.angle, self.height = [], [], []
        k = 0
        # prstence: těsné hrdlo kolem oka, široký strop a nízká hradba u obzoru
        for count, near, far, low, high, big in ((9, 6.0, 9.0, 0.0, 2.0, 7.0), (13, 13.0, 19.0, -1.0, 3.0, 11.0), (17, 25.0, 36.0, 0.0, 6.0, 15.0),
                                                 (22, 46.0, 66.0, 0.0, 10.0, 21.0), (26, 90.0, 125.0, -8.0, 10.0, 34.0)):
            for i in range(count):
                self.radius.append(near + (far - near) * rand(k, 11))
                self.angle.append(TAU * (i + 0.55 * rand(k, 12)) / count)
                self.height.append(low + (high - low) * rand(k, 13))
                size = big * (0.8 + 0.45 * rand(k, 14))
                at.append((0.0, 0.0, 0.0))
                sizes.append((size, size * 0.66, size * 0.26))
                owner.append(k)
                for j in range(3 + int(2 * rand(k, 15))):
                    a, b, c = rand(k * 9 + j, 16), rand(k * 9 + j, 17), rand(k * 9 + j, 18)
                    wide = size * (0.34 + 0.30 * c)
                    under = j % 3 == 2                        # každý třetí kus visí vespod: zdola je vidět hrbolatý strop
                    at.append(((a - 0.5) * size * 0.95, (b - 0.5) * size * 0.6, size * (-0.15 if under else 0.10 + 0.16 * c)))
                    sizes.append((wide, wide * 0.8, size * (0.12 if under else 0.18 + 0.12 * a)))
                    owner.append(k)
                k += 1
        self.at, self.sizes, self.owner = np.array(at, np.float32), np.array(sizes, np.float32), np.array(owner)
        self.radius, self.angle, self.height = (np.array(x, np.float32) for x in (self.radius, self.angle, self.height))
        self.speed = 0.085 * (10.0 / (self.radius + 8.0)) ** 0.7                      # u oka krouží rychleji
        self.late = np.array([rand(i, 19) for i in range(k)], np.float32)
        verts, faces = _boxes(self.at, self.sizes)
        self.cube = verts.reshape(-1, 8, 3)
        mesh = bpy.data.meshes.new("bourka")
        mesh.from_pydata(verts.tolist(), [], faces.tolist())
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh, self.faces = mesh, faces
        self.tone = np.array([0.86 + 0.28 * rand(i, 20) for i in range(len(at))], np.float32)
        self.obj = st.add("bourka", mesh, shining("FilmStorm"), shadow=False)
        self.haze = np.clip((self.radius - 30.0) / 130.0, 0.0, 0.6)      # dálka: mrak se rozpouští do barvy obzoru
        self.side = np.array([(0, 0, -1), (0, 0, 1), (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0)], np.float32)
        st.tickers.append(self)

    def tick(self, st) -> None:
        t = st.time
        come = np.clip(self.close * 1.6 - 0.6 * self.late, 0.0, 1.0)
        come = come * come * (3 - 2 * come)
        away = self.part * (0.35 + 0.65 * self.late)
        radius = self.radius * (1.0 + 0.9 * (1 - come) + 1.3 * away)
        turn = self.angle + self.speed * t
        size = (0.35 + 0.65 * come) * (1.0 - 0.45 * away)
        c, s = np.cos(turn), np.sin(turn)
        mid = np.stack([EYE.x + c * radius, EYE.y + s * radius, EYE.z + self.height + 5.0 * away], axis=1)
        # kupa je natočená podél víru
        o = self.owner
        local = self.cube * size[o, None, None]
        cs, sn = -s[o], c[o]
        x = local[:, :, 0] * cs[:, None] - local[:, :, 1] * sn[:, None]
        y = local[:, :, 0] * sn[:, None] + local[:, :, 1] * cs[:, None]
        verts = np.stack([x, y, local[:, :, 2]], axis=-1) + mid[o][:, None, :]
        self.mesh.vertices.foreach_set("co", verts.astype(np.float32).ravel())
        # barva stěn: světlo shora, zlaté slunce ze strany, žhavá místa zevnitř
        normal = np.tile(self.side, (len(o), 1))
        nx = normal[:, 0] * np.repeat(cs, 6) - normal[:, 1] * np.repeat(sn, 6)
        ny = normal[:, 0] * np.repeat(sn, 6) + normal[:, 1] * np.repeat(cs, 6)
        up = normal[:, 2]
        base = np.where(up[:, None] > 0.5, (0.150, 0.172, 0.250), np.where(up[:, None] < -0.5, (0.026, 0.031, 0.060), (0.060, 0.071, 0.120)))
        base = base * np.repeat(self.tone, 6)[:, None] * (1 + 0.16 * nx[:, None])
        sunny = np.clip(nx * FAR.x + ny * FAR.y, 0, 1) + 0.10 * (up < -0.5)
        base = base + sunny[:, None] * np.array((0.50, 0.23, 0.085)) * self.gold
        far = np.repeat(self.haze[o], 6)[:, None]
        base = base * (1 - far) + np.array(self.air) * far
        corner = np.repeat(base[:, None, :], 4, axis=1)
        points = verts.reshape(-1, 3)[self.faces]
        for at, reach, power in self.hot:
            if power > 0.003:
                d2 = ((points - np.array(tuple(at), np.float32)) ** 2).sum(axis=2) / (reach * reach)
                corner = corner + (power * np.exp(-d2))[:, :, None] * np.array((1.0, 0.62, 0.20))
        out = np.ones((len(self.faces), 4, 4), np.float32)
        out[:, :, :3] = corner
        self.mesh.color_attributes["Color"].data.foreach_set("color", out.ravel())
        self.mesh.update()


class Zigzag:
    """Hranatý blesk: lomený pás s ostrými rohy, tři vrstvy (jantarový okraj, medová, bílé jádro) a měkká záře. Tvar dostane jednou
    a už ho nemění; roste a mizí jen posunem konců (od–do po délce), takže nikdy neproblikne."""

    LAYERS = ((1.0, AMBER, 1.25, 0.0), (0.66, HONEY, 1.7, 0.05), (0.34, CORE, 2.4, 0.10))

    def __init__(self, st, count: int = 400) -> None:
        self.count, self.items = count, []
        mesh = bpy.data.meshes.new("blesk")
        mesh.from_pydata([(0, 0, 0)] * (count * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(count)])
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh = mesh
        self.obj = st.add("blesk", mesh, shining("FilmStorm"), shadow=False)
        st.tickers.append(self)                               # záře až po něm: kreslí se ve svém tick()
        self.halo = fx.Soft(st, 900, "soft", "add", manual=True, near=0.8, max_screen=2.0, name="blesk_zare")

    def clear(self) -> None:
        self.items = []

    def line(self, points, widths, lo: float = 0.0, hi: float = 1.0, power: float = 1.0) -> None:
        """Lomená čára; ukáže se jen úsek lo..hi její délky. widths = šířka v každém bodě."""
        if hi - lo < 1e-3 or power <= 0.01:
            return
        p = np.array([tuple(q) for q in points], np.float32)
        w = np.broadcast_to(np.asarray(widths, np.float32), (len(p),))
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        run /= run[-1]
        inner = [(p[i], w[i]) for i in range(len(p)) if lo < run[i] < hi]
        ends = [(np.array([np.interp(x, run, p[:, a]) for a in range(3)], np.float32), float(np.interp(x, run, w))) for x in (lo, hi)]
        row = [ends[0], *inner, ends[1]]
        self.items.append((np.array([q for q, _ in row], np.float32), np.array([x for _, x in row], np.float32), power))

    def tick(self, st) -> None:
        eye = np.array(tuple(st.cam.matrix_world.translation), np.float32)
        verts, cols = np.zeros((self.count, 4, 3), np.float32), np.zeros((self.count, 4, 4), np.float32)
        n = 0
        spots, reach, light = [], [], []
        for p, w, power in self.items:
            to = eye - p
            far = np.linalg.norm(to, axis=1, keepdims=True)
            to = to / (far + 1e-6)
            d = np.diff(p, axis=0)
            d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
            side = np.cross(d, (to[:-1] + to[1:]) * 0.5)
            side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-6
            miter = np.concatenate([side[:1], side[:-1] + side[1:], side[-1:]])     # roh na pokos, ať je lom ostrý
            miter /= np.linalg.norm(miter, axis=1, keepdims=True) + 1e-6
            near = np.concatenate([side[:1], side[1:], side[-1:]])
            miter = miter / np.clip((miter * near).sum(axis=1, keepdims=True), 0.42, 1.0)
            for wide, color, shine, ahead in self.LAYERS:
                half = miter * (w * wide * 0.5 * (0.35 + 0.65 * power))[:, None]
                q = p + to * np.minimum(ahead * (0.3 + w[:, None]), far * 0.2)
                m = min(len(p) - 1, self.count - n)
                verts[n:n + m] = np.stack([q[:-1] - half[:-1], q[:-1] + half[:-1], q[1:] + half[1:], q[1:] - half[1:]], axis=1)[:m]
                cols[n:n + m] = (*[shine * (0.45 + 0.55 * power) * c for c in color], 1.0)
                n += m
            for i in range(len(p) - 1):                       # záře: řada měkkých kotoučů, na lomech nedělá špice
                for x in np.arange(0.0, 1.0, max(0.02, 1.1 * (w[i] + w[i + 1] + 0.05) / (np.linalg.norm(p[i + 1] - p[i]) + 1e-3))):
                    spots.append(p[i] + (p[i + 1] - p[i]) * x)
                    reach.append((w[i] + (w[i + 1] - w[i]) * x) * 4.2 + 0.05)
                    light.append(0.26 * power)
        k = min(len(spots), 900)
        glow = np.tile(np.array((*AMBER, 1.0), np.float32), (k, 1))
        glow[:, 3] = light[:k]
        self.halo.show(np.array(spots[:k], np.float32).reshape(-1, 3), np.array(reach[:k], np.float32), glow)
        self.mesh.vertices.foreach_set("co", verts.ravel())
        self.mesh.color_attributes["Color"].data.foreach_set("color", cols.ravel())
        self.mesh.update()


def zigzag(a, b, kinks, across) -> list:
    """Lomená čára z a do b: kinks = [(podíl délky, vychýlení v metrech)] ve směru across."""
    a, b = V(a), V(b)
    return [a] + [a.lerp(b, f) + V(across) * off for f, off in kinks] + [b]


class Static:
    """Statická elektřina: čtvercové jiskry se odlepují od trávy kolem učně a stoupají, čím dál rychleji. amount 0..1."""

    def __init__(self, st, center, radius: float, count: int = 150) -> None:
        self.amount, self.center, self.clock = 0.0, V(center), 0.0
        self.a = np.array([TAU * rand(i, 31) for i in range(count)], np.float32)
        self.r = np.array([0.5 + radius * math.sqrt(rand(i, 32)) for i in range(count)], np.float32)
        self.phase = np.array([rand(i, 33) for i in range(count)], np.float32)
        self.top = np.array([1.2 + 2.6 * rand(i, 34) for i in range(count)], np.float32)
        self.big = np.array([0.010 + 0.014 * rand(i, 35) ** 2 for i in range(count)], np.float32)
        self.dots = fx.Cloud(st, count, additive=False, name="staticke_jiskry")
        self.dots.color[:] = rgba(HONEY) * np.array((1.5, 1.5, 1.5, 1.0), np.float32)

    def update(self, dt: float, eye) -> None:
        self.clock += dt * (0.10 + 0.22 * self.amount)
        u = (self.phase + self.clock) % 1.0
        a = self.a + 0.5 * u
        self.dots.pos[:] = np.stack([self.center.x + np.cos(a) * self.r, self.center.y + np.sin(a) * self.r, self.center.z + u ** 1.4 * self.top], axis=1)
        shown = np.clip(self.amount * 1.5 - 0.5 * self.phase, 0.0, 1.0)
        self.dots.size[:] = self.big * shown * np.minimum(1.0, u * 8) * np.minimum(1.0, (1 - u) * 3)
        self.dots.size[:] *= np.clip(np.linalg.norm(self.dots.pos - np.array(tuple(eye), np.float32), axis=1) - 1.4, 0.0, 1.0)     # ne před objektivem


def around(st) -> None:
    """Za okrajem mapy: řidší les a kopce, ať kamera nekouká do prázdné pláně. V mapě samé se nemění nic."""
    n = 0
    for gap, step, size in ((1.8, 2.6, 0.95), (4.6, 3.0, 1.15), (8.5, 3.6, 1.4), (14.0, 4.4, 1.7)):
        x0, x1, y0, y1 = -gap, 26.0 + gap, -21.0 - gap, gap
        w, h = x1 - x0, y1 - y0
        for k in range(int(2 * (w + h) / step)):
            n += 1
            d = (k + 0.7 * rand(n, 3)) * step
            x, y = ((x0 + d, y1) if d < w else (x1, y1 - (d - w)) if d < w + h else (x1 - (d - w - h), y0) if d < 2 * w + h
                    else (x0, y0 + (d - 2 * w - h)))
            x, y = x + 1.6 * (rand(n, 4) - 0.5), y + 1.6 * (rand(n, 5) - 0.5)
            if y < -20.0 and x > 17.0:                        # tudy sjíždí první kamera
                continue
            name = f"conifer_{n % 3}" if rand(n, 8) < 0.7 else f"tree_{n % 3}"
            st.model(name, (x, y, 0.0), 360 * rand(n, 6), size * (0.85 + 0.35 * rand(n, 7)))
    for name, azimuth, far, size in (("far_hills_0", 15, 120, 1.4), ("far_mountain_1", 62, 165, 1.1), ("far_hills_1", 105, 125, 1.5),
                                     ("far_mountain_0", 140, 160, 1.2), ("far_hills_0", 176, 130, 1.3), ("far_hills_1", 235, 125, 1.4),
                                     ("far_mountain_2", 285, 160, 1.1), ("far_hills_0", 330, 125, 1.4)):
        st.model(name, V((13.0, -10.0, -1.0)) + direction(azimuth, 0) * far, azimuth + 90, size)


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    around(st)
    st.altar = place.find("altar")[0]
    st.targets = [st.altar + V((0.02, 0.3, 1.55)), V((18.95, -5.5, 1.92)), V((19.5, -3.5, 1.35))]     # krystal, lucerna, runový kámen
    st.lamp_base = [lamp.data.energy for lamp in place.lamps]
    st.life = nature.alive(st, place, "day", center=SPOT, birds=False, leaves=False, motes=False, clouds=False, grass=False)
    place.flora.sway(1.5, SPOT, 34.0, wind=WIND)
    st.grass = nature.GrassWind(st, place.grass, direction=WIND, strength=1.3) if place.grass is not None else None
    st.storm = Storm(st)
    st.bolt = Zigzag(st)
    st.static = Static(st, SPOT, 5.0)
    st.gem = fx.Glow(st, SPOT, HONEY, 0.2, 0.0)
    st.gem_lamp = st.lamp(SPOT, HONEY, 0.0, radius=0.25)
    st.bolt_lamp = st.lamp(SPOT + V((0, 0, 7)), (1.0, 0.80, 0.50), 0.0, radius=1.5)
    st.marks = [fx.Glow(st, at, HONEY, 0.3, 0.0) for at in st.targets]
    st.mark_lamps = [st.lamp(at + V((0, 0, 0.3)), HONEY, 0.0, radius=0.3) for at in st.targets]
    st.sparks = vfx.Sparks(st, colors=[(0, "white", 2.0), (0.4, "yellow", 1.5), (1, "orange", 0.7)], gravity=-6.0, seed=4)
    st.rays = vfx.GodRays(st, (18.5, -11.0, 0.0), toward=direction(205, 30), spread=10.0, count=6, color="peach", power=0.4, width=0.9, seed=3)

    st.hero = hero = Actor(st, "hero", seed=8).at((17.6, -10.7, 0), -30)
    hero.do(0.0, "walk_to", SPOT, speed=0.95, then=FACING)
    hero.do(FOCUS + 0.5, "expression", eyes="closed", brows=(0.2, 0.3), length=2.0)
    hero.do(FOCUS + 0.4, "pose", lean=4, nod=-0.3, shrug=0.25, blend=0.7)
    hero.do(FOCUS + 1.5, "pose", lean=6, nod=-0.6, shrug=0.4, blend=1.1)        # pomalý nádech, ať v soustředění nezamrzne
    hero.do(FOCUS + 2.5, "pose", lean=-2, nod=0.1, blend=0.4)
    hero.do(FOCUS + 2.5, "expression", eyes="open", brows=(-0.3, 1.2))
    hero.do(STRIKE, "pose", lean=-5, blend=0.5)
    hero.do(HIT, "pose", lean=-9, crouch=0.22, blend=0.18)
    hero.do(HIT, "expression", eyes="wide", brows=(0.6, 0.6), mouth="open")
    hero.do(DRINK[0], "pose", lean=2, crouch=0.08, blend=0.5)
    hero.do(DRINK[0], "expression", eyes="open", brows=(0.2, 1.0), mouth="smile")
    hero.do(CHAIN, "place", SPOT, TO_ALTAR)
    hero.do(CHAIN, "pose", blend=0.01)
    hero.do(FLING - 0.65, "cast", st.targets[0], form="quick", length=1.3)
    hero.do(FLING + 0.8, "expression", eyes="wide", brows=(1.2, 0), mouth="smile")
    hero.do(CALM, "place", SPOT, -68)
    hero.do(CALM, "expression", eyes="open", brows=(0.4, 0), mouth="smile")
    hero.do(CALM + 1.5, "expression", eyes="happy", brows=(0.8, 0), mouth="smile", length=1.2)


def frame(st: kit.Stage, t: float) -> None:
    act(st, t)
    magic(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(max(1 - ramp(t, 0.0, 1.0, "sine"), ramp(t, END - 0.9, END, "sine")), "mist" if t < 2 else "cream")


def act(st, t: float) -> None:
    hero = st.hero
    if t < 3.1:
        hero.watch(None)                                      # jde a kouká před sebe; vzhlédne až na místě
    elif t < FOCUS + 0.3:
        hero.watch(V((19.0, -24.0, 9.0)))
    elif t < FOCUS + 2.4:
        hero.watch(None)
    elif t < WAKE:
        hero.watch(V((22.5, -20.0, 6.0)))                     # otevře oči k nebi vedle kamery
    elif t < CHAIN:
        hero.watch(V((20.6, -14.0, 4.6)))
    elif t < CALM:
        hero.watch(st.targets[0] if t < JUMPS[1] else st.targets[1] if t < JUMPS[2] else st.targets[2])
    elif t < CALM + 1.4:
        hero.watch(hero.staff_top())
    else:
        hero.watch(V((24.0, -20.0, 3.4)))
    # obě ruce na holi, když sbírá sílu
    grip = ramp(t, FOCUS + 0.1, FOCUS + 0.9) * (1 - ramp(t, WAKE - 0.05, WAKE + 0.3))
    if grip > 0.01:
        hold = hero.hand_world("a")
        hero.set(reach_b=hold + (hero.staff_top() - hold).normalized() * 0.17, hand_b="fist")
    # hůl k nebi: paže s holí jde nahoru a do strany (na stranu ruky a), ne přes obličej
    a = math.radians(FACING if t < CHAIN else TO_ALTAR)       # hero.yaw se dotáčí až po snímku, přes střih by o snímek zaostal
    side, fwd = V((-math.sin(a), math.cos(a), 0.0)), V((math.cos(a), math.sin(a), 0.0))
    if STRIKE <= t < CHAIN:
        up = key(t, [(STRIKE + 0.15, 0.0), (STRIKE + 1.05, 1.0), (HIT, 1.0), (HIT + 0.12, 0.86, "out"), (HIT + 0.7, 1.0), (DRINK[1] + 0.05, 1.0), (CHAIN, 0.88)])
        chest = hero.chest_world()
        rest = chest + side * 0.30 + fwd * 0.10 + V((0, 0, -0.22))
        high = chest + side * 0.44 + fwd * 0.08 + V((0, 0, 0.64))
        hero.set(reach_a=rest.lerp(high, up), staff_plant=False, staff_tilt=4 * up)
    elif CHAIN <= t < FLING - 0.65:
        # po střihu stojí už natočený k oltáři: ruka s holí hned u boku (skok patří ke střihu), bodnutí ji pak převezme
        hero.set(reach_a=hero.hips_world() + side * 0.32 + fwd * 0.10 + V((0, 0, 0.06)), staff_plant=False, staff_rot=25, staff_tilt=22,
                 snap=t < CHAIN + 0.999 * st.dt)                  # hůl nakloněná ven a dopředu, ať z profilu nekříží hlavu


def swell(t: float) -> float:
    """Jediné rozsvícení filmu: měkký náběh a dlouhý dozvuk (0..1)."""
    return ramp(t, HIT, FULL + 0.1, "sine") * (1 - 0.35 * ramp(t, FULL + 0.2, DRINK[0], "sine")) * (1 - ramp(t, DRINK[0], CHAIN + 0.5, "sine"))


def magic(st, t: float) -> None:
    hero, bolt = st.hero, st.bolt
    top = hero.staff_top()
    bolt.clear()
    st.sparks_done = getattr(st, "sparks_done", set())
    # --- drahokam: nabíjí se, po úderu žhne, na konci v něm zůstane klidné světlo
    charge = key(t, [(FOCUS + 0.6, 0.0), (WAKE, 0.45), (STRIKE, 0.5), (HIT, 0.75), (FULL, 1.6), (DRINK[1], 1.5), (FLING, 1.3), (CALM - 0.4, 0.45), (END, 0.40)])
    st.gem.at, st.gem.size, st.gem.power = top, 0.16 + 0.34 * charge, 0.55 * charge
    st.gem_lamp.location, st.gem_lamp.data.energy = top + V((0.0, -0.12, 0.05)), 34.0 * charge
    st.static.amount = key(t, [(FOCUS + 0.4, 0.0), (WAKE, 0.7), (HIT, 1.0), (DRINK[1], 0.6), (CALM, 0.25), (END, 0.0)])
    st.static.update(st.dt, st.cam.matrix_world.translation)

    # --- krajina: z lucerny vyběhne nit do víru
    thread = ramp(t, WAKE + 0.45, WAKE + 2.0, "in")
    if WAKE <= t < STRIKE and thread > 0:
        a = st.targets[1]
        kinks = [(0.05, 0.10), (0.09, -0.16), (0.17, 0.35), (0.25, -0.45), (0.40, 0.70), (0.52, -0.75), (0.70, 0.9), (0.84, -0.5)]
        bolt.line(zigzag(a, EYE, kinks, V((0.76, 0.65, 0))), np.linspace(0.018, 0.11, 10), 0.0, thread, 0.5)

    # --- velký blesk
    if HIT <= t < CHAIN:
        across = V((0.62, 0.42, 0.66))
        kinks = [(0.20, 3.1), (0.27, -1.2), (0.46, 2.3), (0.54, -1.5), (0.72, 1.25), (0.78, -0.75), (0.905, 0.42), (0.94, -0.16)]
        points = zigzag(EYE, top, kinks, across)
        widths = [1.25, 1.10, 1.0, 0.86, 0.76, 0.58, 0.48, 0.30, 0.24, 0.10]
        grow = ramp(t, HIT, FULL, "in")
        drink = ramp(t, *DRINK, "in")
        bolt.line(points, widths, drink, grow, 1.0 - 0.25 * ramp(t, FULL + 0.2, DRINK[0]))
        # větve jen na velkém blesku, každá na tři ostré lomy; vtáhnou se dřív, než hůl vypije kmen
        for i, (root, way, long) in enumerate(((1, 1.0, 5.6), (2, -1.0, 5.0), (3, 1.0, 4.4), (4, -1.0, 4.6), (5, 1.0, 2.6), (6, -1.0, 2.2))):
            a = points[root]
            b = a + across * way * long + (V((0, 0, -0.35 * long)) if way > 0 else V((0.15 * long, -0.1 * long, 0)))
            twig = zigzag(a, b, [(0.38, 0.16 * long), (0.48, -0.13 * long), (0.76, 0.10 * long)], V((0, 0, 1)))
            when = HIT + 0.10 + 0.035 * i
            shown = ramp(t, when, when + 0.28, "out") * (1 - ramp(t, FULL + 0.35 + 0.05 * i, FULL + 0.95 + 0.05 * i, "in"))
            wide = widths[root] * 0.55
            bolt.line(twig, [wide, wide * 0.8, wide * 0.66, wide * 0.36, 0.0], 0.0, shown, 0.85)
    burst(st, "uder", t, FULL, top, 40, 3.2)

    # --- přeskok: hůl → oltář → lucerna → runový kámen, každý zásah slabší
    stops = [top, *st.targets]
    for i, when in enumerate(JUMPS):
        weak = 0.7 ** i
        goal = stops[i + 1]
        a, b = stops[i], goal
        across = (b - a).cross(V((0, 0, 1))).normalized() * 0.35 + V((0, 0, 1))
        long = (b - a).length
        kinks = [[(0.20, 0.10), (0.29, -0.01), (0.58, 0.13), (0.66, 0.02), (0.88, 0.06)], [(0.14, 0.05), (0.40, 0.16), (0.47, 0.05), (0.75, 0.10), (0.82, 0.0)],
                 [(0.30, 0.17), (0.40, 0.03), (0.62, 0.09), (0.74, -0.03), (0.90, 0.04)]][i]
        kinks = [(f, off * long) for f, off in kinks]
        hit = when + 0.22
        go = ramp(t, when, hit, "in")
        leave = ramp(t, JUMPS[2] + 0.55 + 0.1 * i, JUMPS[2] + 1.0 + 0.1 * i, "inout")
        wide = 0.075 * weak
        if t >= when and t < CALM:
            bolt.line(zigzag(a, b, kinks, across), [wide * 0.7, wide, wide, wide, wide, wide * 0.9, wide * 0.6], leave, go, 0.55 + 0.45 * weak)
        burst(st, f"skok{i}", t, hit, goal, int(26 * weak), 2.4 * weak)
        glow = ramp(t, when + 0.1, hit + 0.15, "sine") * (1 - 0.8 * ramp(t, JUMPS[2] + 0.8, CALM + 0.6, "sine")) * weak
        if i == 1:                                            # lucerna se probudí už ve třetím záběru
            glow = max(glow, 0.55 * ramp(t, WAKE + 0.1, WAKE + 0.8, "sine") * (1 - ramp(t, STRIKE, STRIKE + 0.5)))
        st.marks[i].size, st.marks[i].power = 0.35 + 0.45 * glow, 0.8 * glow
        st.mark_lamps[i].data.energy = 60.0 * glow
    bright = swell(t)
    st.bolt_lamp.location = top + V((0.3, 0.2, 4.5))
    st.bolt_lamp.data.energy = 900.0 * bright


def burst(st, name: str, t: float, when: float, at, count: int, speed: float) -> None:
    if t >= when and name not in st.sparks_done:
        st.sparks_done.add(name)
        st.sparks.burst(at, count, speed=speed, up=1.2, size=0.022, life=0.9)


#: Světlo záběru: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, postava.
GOLD = (1.0, 0.70, 0.38)
STEEL = (0.74, 0.83, 1.0)
OPEN = dict(sun=(201, 17, GOLD, 1.5, 1.0), shade=(0.17, 0.19, 0.29), rim=(200, 20, "peach", 0.5), sky=((0.80, 0.50, 0.26), (0.26, 0.28, 0.40), (0.09, 0.12, 0.22)),
            fog=(0.55, 22.0, 210.0, (0.42, 0.33, 0.32)), grade=(1.0, 0.99, 1.0), figure=(1.0, 1.2, 1.0))
DARK = dict(sun=(300, 48, STEEL, 1.0, 0.50), shade=(0.115, 0.135, 0.21), rim=(200, 18, "peach", 0.6), sky=((0.56, 0.35, 0.20), (0.13, 0.15, 0.24), (0.05, 0.065, 0.12)),
            fog=(0.6, 16.0, 190.0, (0.20, 0.19, 0.25)), grade=(0.97, 0.99, 1.03), figure=(1.1, 1.5, 1.2))
AFTER = dict(sun=(208, 24, GOLD, 1.7, 1.12), shade=(0.20, 0.21, 0.30), rim=(150, 26, "cream", 0.6), sky=((1.0, 0.66, 0.36), (0.44, 0.48, 0.60), (0.16, 0.27, 0.48)),
             fog=(0.45, 24.0, 210.0, (0.62, 0.48, 0.38)), grade=(1.02, 1.0, 0.97), figure=(1.0, 1.2, 1.0))


def blend(a, b, w: float):
    if isinstance(a, tuple):
        return tuple(blend(x, y, w) for x, y in zip(a, b))
    return b if isinstance(a, str) else a + (b - a) * w


def light(st, t: float) -> None:
    storm = ramp(t, 0.6, 4.2, "sine")
    if t < FOCUS:
        look = {k: blend(OPEN[k], DARK[k], 0.75 * storm) for k in OPEN}
    elif t < CALM:
        look = DARK
    else:
        look = {k: blend(DARK[k], AFTER[k], 0.6 + 0.4 * ramp(t, CALM, CALM + 1.8, "sine")) for k in DARK}
    bright = swell(t)
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, blend(look["shade"], (0.34, 0.30, 0.30), 0.55 * bright), gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, blend(top, (0.30, 0.24, 0.22), 0.4 * bright), blend(middle, (0.46, 0.36, 0.28), 0.4 * bright))
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(0.006, 0.84)
    st.painted_clouds(0.8 if t < CALM else 0.5)
    for lamp, base in zip(st.place.lamps, st.lamp_base):
        lamp.data.energy = base * 0.8
    # --- mraky: zavřou se, v hrdle pomalu putuje světlo (perioda přes 2 s), po kouzlu se protrhnou
    storm = st.storm
    storm.air = horizon
    storm.close = key(t, [(0.0, 0.25), (FOCUS, 0.85, "sine"), (WAKE, 1.0)])
    storm.part = ramp(t, CALM - 0.2, END, "sine") * 0.85 + (0.25 if t >= CALM else 0.0)
    storm.gold = 1.0 - 0.45 * ramp(t, 0.5, FOCUS, "sine") if t < CALM else 1.0
    brew = key(t, [(1.5, 0.0), (FOCUS, 0.12), (WAKE + 1.0, 0.22), (WAKE + 2.4, 0.55), (HIT, 0.65), (FULL, 1.15), (DRINK[0], 0.8), (CHAIN + 0.4, 0.15), (CALM, 0.0)])
    a = t * 0.7
    storm.hot = [(EYE + V((0, 0, 0.5)), 9.0, brew), (EYE + V((13 * math.cos(a), 13 * math.sin(a), 1.0)), 7.0, 0.45 * brew),
                 (EYE + V((24 * math.cos(2.4 - a * 0.6), 24 * math.sin(2.4 - a * 0.6), 1.0)), 9.0, 0.30 * brew)]


SHOTS = (GATHER, FOCUS, WAKE, STRIKE, CHAIN, JUMP, CALM)


def shoot(st, t: float) -> None:
    hero = st.hero
    shot = max(s for s in SHOTS if s <= t + 1e-6)
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    st.rays.visible = shot == CALM
    st.focus(None)
    if shot == GATHER:
        w = ramp(t, 0.0, FOCUS + 0.4, "sine")
        at = V((24.4, -19.3, 6.4)).lerp(V((23.2, -17.0, 2.3)), w)
        look = V((18.4, -9.4, 2.9)).lerp(V((18.9, -8.8, 2.1)), w)            # dojezd má učně i oltář celé v obraze
        st.camera(at + breath * 0.03, look, 66 + 4 * w)
    elif shot == FOCUS:
        w = ramp(t, FOCUS, WAKE, "sine")                      # od jihu zespodu: za hlavou oltář a nebe, hůl s drahokamem vedle hlavy, ne za ní
        at = SPOT + V((-0.85, -3.20, 1.00)).lerp(V((-0.66, -2.95, 1.04)), w)
        st.camera(at + breath * 0.012, SPOT + V((0.05, 0.0, 1.30)).lerp(V((0.03, 0.0, 1.34)), w), 58 - 3 * w)   # i ruce na holi a drahokam
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == WAKE:
        tilt = ramp(t, WAKE + 0.7, STRIKE + 0.1, "sine")
        at = V((20.9, -7.0, 1.35)).lerp(V((20.7, -7.1, 1.0)), tilt)
        look = (V((18.2, -5.35, 2.0)) - at).normalized().lerp((EYE + V((-1.0, -1.0, -3.0)) - at).normalized(), tilt)
        st.camera(at + breath * 0.015, at + look * 10, 56 + 18 * tilt)
    elif shot == STRIKE:
        w = ramp(t, STRIKE, HIT, "sine")
        push = ramp(t, HIT, HIT + 0.6, "out")
        at = V((20.0, -16.6, 0.60)).lerp(V((19.6, -16.7, 0.42)), w) + V((0.02, -0.25, 0.0)) * push
        st.camera(at + breath * 0.015, at + direction(97, 12 + 5 * w) * 10, 76 + 8 * w)
    elif shot == CHAIN:
        w = ramp(t, CHAIN, JUMP, "sine")
        at = V((23.0, -10.2, 1.25)).lerp(V((22.9, -10.4, 1.22)), w)           # z boku zblízka: výpad a první výboj doprava
        look = V((20.5, -10.9, 1.40)).lerp(V((20.6, -10.7, 1.38)), w)
        st.camera(at + breath * 0.02, look, 58)
    elif shot == JUMP:
        w = ramp(t, JUMP, JUMPS[2] + 0.5, "sine")             # od severu přes cíle: oltář, lucerna a runový kámen jdou ke kameře
        at = V((24.3, -3.2, 2.6)).lerp(V((24.6, -3.0, 2.8)), w)
        look = V((19.4, -9.5, 1.3)).lerp(V((18.1, -7.6, 1.2)), w)
        st.camera(at + breath * 0.02, look, 64 + 12 * w)
    else:
        w = ramp(t, CALM + 1.4, END, "sine")
        near = SPOT + V((0.75, -2.75, 1.65)).lerp(V((0.70, -2.60, 1.62)), ramp(t, CALM, CALM + 1.6, "sine"))   # z jihu: hůl vedle hlavy, ne za ní
        at = near.lerp(V((23.4, -15.2, 5.0)), w)                             # zvedne se do nadhledu jako ve hře, učeň zůstane celý
        look = (SPOT + V((0.05, 0.0, 1.40))).lerp(V((19.9, -9.6, 0.6)), w)
        st.camera(at + breath * 0.015, look, 54 + 12 * w)
        if w < 0.5:
            st.focus((hero.head_world() - at).length, 2.4 + 12 * w)

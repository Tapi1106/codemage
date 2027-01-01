"""Oheň – vize při odemčení živlu: večerní louka u Adiny věže v prologu, žhavé jiskry a ohnivý vír.

Pointa: oheň hoří dál, i když ruka kouzlo pustí. Učeň sám na louce najde v dlani jiskru, rozfouká ji, pošle oheň do trávy
kolem sebe, vyzvedne ho v ohnivý vír – a když vír stáhne do hole, plamínky v trávě kolem něj hoří dál.
Během filmu zapadne slunce: čím tmavší je nebe, tím víc svítí oheň. Učeň stojí na louce jižně od oltáře čelem k západu.

   0,0–4,4   VEČER: z bílé; nízko trávou zezadu k učni, před ním obří slunce sedá za kopce. Mezi stébly stoupají první jiskry.
   4,4–8,4   JISKRA: zepředu, dlaň a tvář. Jiskry se slétnou do dlaně, učeň se zavřenýma očima foukne – plamínek ožije a on otevře oči.
   8,4–11,8  OHEŇ BĚŽÍ LOUKOU: kamera u země; učeň máchne dlaní, plamen seskočí do trávy, oběhne ho a proletí před objektivem.
  11,8–17,5  OHNIVÝ VÍR: učeň vyrazí hůl k nebi, kruh vyroste ve vír přes celý obraz. Kamera ho obíhá zleva přes jihozápad před tvář, z podhledu nahoru.
  17,5–21,4  KLID: vír se už stahuje do hlavice hole, jiskry padají jako hvězdy. Učeň vydechne, usměje se, kamera couvá a stoupá: kruh hoří dál. Bílá.

Stav: pohyb prošel lintem (--dry) a stilly, náhled celého filmu dělá hlavní agent; stíny a doladění světla až po schválení pohybu.

Oheň je hranatý jako svět: ploché jazyky ve čtyřech barvách (třída Blaze), ne rozmazané částice; měkká je jen záře a jiskry.
Volný prostor kolem učně: na východě (3,5 m) strom a za ním řada stromů na x≈25,5, na jihu řada keřů na y≈−17,5, na západě jen kámen (16,5; −13,5);
kamery se drží uvnitř. Částice se přidávají přes st.count/st.pulse, film poběží i při 120 sn./s.
"""
import math

import bpy
import numpy as np

from film import fx, kit, nature, vfx
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location

V = kit.Vector
TAU = math.tau

META = {
    "id": "element_fire", "duration": 21.4, "order": 501,
    "title": {"cs": "Oheň", "en": "Fire"},
    "trigger": "element:fire",
    "locations": ["prologue"],
    "captions": [(17.9, 21.0, "Oheň hoří dál, i když kouzlo dozní.", "Fire burns on, even after the spell is over.")],
    "sound": {"music": {"file": "workshop.ogg", "gain": 0.5, "fade_in": 1.0, "fade_out": 1.4}},
}

#: Začátky záběrů.
EVENING, SPARK, RUN, VORTEX, CALM = 0.0, 4.4, 8.4, 11.8, 17.5
H = V((20.0, -12.3, 0.0))             # kde učeň stojí
FACE = 200.0                          # dívá se k západu
BLOW = 6.2                            # foukne do jiskry
DROP, LIT = 8.95, 9.3                 # plamen opustí dlaň, dopadne do trávy
ROUND = 11.35                         # oheň doběhl kolem dokola
BURST = 12.45                         # hůl vyletí vzhůru a kruh se vzepne
GATHER, DONE = 17.15, 18.35           # vír se stahuje do hole
RING = 1.75                           # poloměr ohnivého kruhu
START = 170.0                         # kde plamen dopadne (azimut od učně): před ním, kousek vpravo
LOW_LAMPS = (20, 140, 260)            # azimuty světel kruhu

#: Vrstvy plamene od vnější: barva (lineární RGB), šířka, výška, posun ke kameře (m).
LAYERS = (((0.80, 0.075, 0.018), 1.0, 1.0, 0.0), ((1.10, 0.24, 0.025), 0.76, 0.80, 0.012),
          ((1.35, 0.58, 0.07), 0.50, 0.56, 0.024), ((1.50, 1.12, 0.42), 0.26, 0.32, 0.036))


def direction(azimuth: float, height: float = 0.0) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


def around(azimuth: float, radius: float, z: float) -> kit.Vector:
    return H + direction(azimuth) * radius + V((0, 0, z))


def local(ahead: float, left: float, up: float) -> kit.Vector:
    """Bod v učňově soustavě (dopředu, doleva, nahoru)."""
    return H + direction(FACE) * ahead + direction(FACE + 90) * left + V((0, 0, up))


def paint(mesh, colors) -> None:
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for poly, color in zip(mesh.polygons, colors):
        for loop in poly.loop_indices:
            layer.data[loop].color = (*color, 1.0)


class Sun:
    """Obří hranaté slunce daleko za kopci; jede s kamerou, takže stojí pořád ve stejném směru, a mlha na něj nesahá."""

    FAR = 430.0

    def __init__(self, st) -> None:
        self.azimuth, self.height, self.radius = 200.0, 6.0, 6.0
        verts, faces, colors = [], [], []
        for r, n, tone, z in ((1.0, 22, (1.15, 0.36, 0.10), 0.0), (0.88, 20, (1.35, 0.60, 0.20), 0.002), (0.66, 16, (1.55, 0.92, 0.42), 0.004)):
            faces.append(tuple(range(len(verts), len(verts) + n)))
            verts += [(r * math.cos(k * TAU / n), r * math.sin(k * TAU / n), z) for k in range(n)]
            colors.append(tone)
        mesh = bpy.data.meshes.new("slunce")
        mesh.from_pydata(verts, [], faces)
        paint(mesh, colors)
        mat = bpy.data.materials.new("FilmSunDisc")
        mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        nodes.clear()
        tint, shine, out = nodes.new("ShaderNodeAttribute"), nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
        tint.attribute_name = "Color"
        links.new(tint.outputs["Color"], shine.inputs["Color"])
        links.new(shine.outputs[0], out.inputs["Surface"])
        self.obj, self.visible = st.add("slunce", mesh, mat, shadow=False), True
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.obj.hide_render = not self.visible
        way = direction(self.azimuth, self.height)
        face = (-way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        size = self.FAR * math.tan(math.radians(self.radius))
        self.obj.matrix_world = kit.Matrix.Translation(st.cam.matrix_world.translation + way * self.FAR) @ face @ kit.Matrix.Scale(size, 4)


class Blaze:
    """Hranaté kreslené plameny v jedné síti: jazyky (tongues) a pásy víru (ribbon). Každý snímek se kreslí celé znovu."""

    ROWS = np.array((0.0, 0.16, 0.42, 0.72, 1.0), np.float32)       # výšky pater jazyka
    WIDE = np.array((0.50, 1.0, 0.84, 0.46, 0.0), np.float32)       # šířka v patrech

    def __init__(self, st, quads: int = 14000) -> None:
        self.st, self.count = st, quads
        mesh = bpy.data.meshes.new("plameny")
        mesh.from_pydata([(0, 0, 0)] * (quads * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(quads)])
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh = mesh
        self.obj = st.add("plameny", mesh, kit.flat_material("FilmFlat"), shadow=False)
        self.parts: list = []

    def _add(self, quads: np.ndarray, color) -> None:
        self.parts.append((quads.reshape(-1, 4, 3), np.array((*color, 1.0), np.float32)))

    def _view(self, points: np.ndarray) -> np.ndarray:
        """Jednotkové směry od bodů ke kameře."""
        view = np.array(tuple(self.st.cam.matrix_world.translation), np.float32) - points
        return view / (np.linalg.norm(view, axis=1, keepdims=True) + 1e-6)

    def tongues(self, base, high, wide, phase, t: float, lean=(0.0, 0.0, 0.0)) -> None:
        """Jazyky s kořeny base (N×3), výškami high a šířkami wide; phase odliší mihotání, lean = kam se klopí špičky."""
        base, high, wide, phase = (np.asarray(a, np.float32) for a in (base, high, wide, phase))
        lit = high > 0.012
        if not lit.any():
            return
        lean = np.broadcast_to(np.asarray(lean, np.float32), (len(lit), 3))[lit]
        base, high, wide, phase = base[lit], high[lit], wide[lit], phase[lit]
        view = self._view(base)
        side = np.stack([-view[:, 1], view[:, 0], np.zeros(len(view), np.float32)], axis=1)
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-6
        flick = 0.80 + 0.13 * np.sin(t * 13.0 + phase * 5.0) + 0.10 * np.sin(t * 21.0 + phase * 11.0)
        for color, kw, kh, shift in LAYERS:
            rows = np.broadcast_to(self.ROWS[None, :] * kh, (len(high), 5))
            sway = 0.55 * wide[:, None] * rows * np.sin(phase[:, None] * 3.0 + t * 9.0 - rows * 4.2)
            mid = (base[:, None, :] + (rows * (high * flick)[:, None])[:, :, None] * np.array((0, 0, 1), np.float32)
                   + side[:, None, :] * sway[:, :, None] + lean[:, None, :] * (rows ** 1.6 * high[:, None])[:, :, None]
                   + view[:, None, :] * (shift * np.minimum(1.0, high * 2.5))[:, None, None])
            half = side[:, None, :] * (0.5 * wide[:, None] * kw * self.WIDE[None, :])[:, :, None]
            left, right = mid - half, mid + half
            self._add(np.stack([left[:, :-1], right[:, :-1], right[:, 1:], left[:, 1:]], axis=2), color)

    def ribbon(self, foot, up) -> None:
        """Pás ohně: foot = spodní hrana (M×3), up = vektor od ní ke špičce v každém sloupci (M×3)."""
        view = self._view(foot)
        for i, (color, _, _, _) in enumerate(LAYERS):
            low, tall = (0.0, 0.07, 0.15, 0.22)[i], (1.0, 0.74, 0.48, 0.28)[i]
            a = foot + up * low + view * (0.03 * i)
            b = foot + up * tall + view * (0.03 * i)
            self._add(np.stack([a[:-1], a[1:], b[1:], b[:-1]], axis=1), color)

    def flush(self) -> None:
        co = np.zeros((self.count, 4, 3), np.float32)
        cols = np.ones((self.count, 4, 4), np.float32)
        n = 0
        for quads, color in self.parts:
            m = min(len(quads), self.count - n)
            co[n:n + m], cols[n:n + m] = quads[:m], color
            n += m
        self.obj.hide_render = n == 0
        self.parts = []
        self.mesh.vertices.foreach_set("co", co.ravel())
        self.mesh.color_attributes["Color"].data.foreach_set("color", cols.ravel())
        self.mesh.update()


class Magic:
    """Celé kouzlo. Běží až po učni, takže plamen v dlani a na holi sedí na ruce i v rychlém pohybu."""

    STRANDS = 3
    COLUMNS = 150

    def __init__(self, st) -> None:
        self.blaze = Blaze(st)
        rng = np.random.default_rng(8)
        # plamínky kruhu: rozhozené kolem kružnice, po dvou velikostech
        n = 150
        self.angle = np.sort((np.arange(n) + rng.uniform(-0.4, 0.4, n)) / n)              # 0..1 po směru běhu ohně
        a = np.radians(START) + self.angle * TAU
        r = RING + rng.normal(0, 0.07, n)
        self.spots = np.stack([H.x + np.cos(a) * r, H.y + np.sin(a) * r, np.full(n, 0.01)], axis=1).astype(np.float32)
        self.tall = np.where(np.arange(n) % 3 == 0, 1.0, 0.55) * rng.uniform(0.75, 1.15, n)
        self.phase = rng.uniform(0, TAU, n)
        # jiskry ve víru: výška, úhel, vzdálenost od pláště, rychlost
        self.dots = rng.random((420, 4)).astype(np.float32)
        self.swirl = fx.Soft(st, 420, "glow", "add", manual=True, stretch=0.035, near=0.8, max_screen=0.05, name="vir_jiskry")
        self.air = fx.Soft(st, 700, "glow", "add", size=[(0, 0.4), (0.1, 1.0), (1, 0.4)], alpha=[(0, 0), (0.1, 1), (0.7, 0.8), (1, 0)],
                           colors=vfx.EMBERS, buoyancy=0.22, drag=0.8, turbulence=1.5, stretch=0.05, near=0.5, max_screen=0.03, ground=0.0,
                           seed=4, name="uhliky")
        self.fall = fx.Soft(st, 700, "glow", "add", size=[(0, 1.0), (1, 0.4)], alpha=[(0, 0), (0.05, 1), (0.7, 0.75), (1, 0)],
                            colors=vfx.EMBERS, gravity=-0.75, drag=0.9, turbulence=1.4, stretch=0.05, near=0.5, max_screen=0.03, ground=0.02,
                            bounce=0.1, seed=6, name="jiskry_padaji")
        self.glow = fx.Glow(st, H, "amber", 1.0, 0.0)
        self.small = fx.Glow(st, H, "amber", 0.2, 0.0)
        self.lamp = st.lamp(H, (1.0, 0.42, 0.12), 0.0, radius=0.35)
        self.low = [st.lamp(around(a, RING, 0.45), (1.0, 0.40, 0.10), 0.0, radius=0.3) for a in LOW_LAMPS]
        for lamp in (self.lamp, *self.low):
            lamp.data.use_shadow = False
        self.shock = vfx.Shockwave(st, "amber")
        self.leap = None
        self.done: set = set()
        st.tickers.append(self)

    # ---- tvary -------------------------------------------------------------------------------------
    @staticmethod
    def head(t: float) -> float:
        """Kam oheň v trávě doběhl (podíl kruhu)."""
        return ease((t - LIT) / (ROUND - LIT), "sine") * 1.02 if t > LIT else -1.0

    @staticmethod
    def shape(z: np.ndarray, t: float):
        """Plášť víru ve výšce z: osa se vlní, dole je široký, nad učněm se zúží a nahoře se rozevře."""
        radius = 1.28 + 0.47 * np.exp(-z * 1.5) + 0.085 * np.clip(z - 1.2, 0, None) ** 1.45
        cx = H.x + 0.07 * z ** 1.1 * np.sin(z * 0.75 - t * 2.0)
        cy = H.y + 0.07 * z ** 1.1 * np.cos(z * 0.62 - t * 1.7)
        return radius, cx, cy

    def draw_vortex(self, t: float, gem) -> float:
        """Vír: tři šroubovice ohnivých pásů. Vyroste z kruhu a na konci se odspodu stočí do hlavice hole."""
        rise = key(t, [(BURST - 0.25, 0.0), (BURST + 0.75, 5.0, "out"), (VORTEX + 3.2, 6.4), (GATHER, 6.0)])
        gone = clamp((t - GATHER) / (DONE - GATHER))
        if rise < 0.05 or gone >= 1:
            return 0.0
        u = np.linspace(0, 1, self.COLUMNS, dtype=np.float32)
        spin = 3.6 * (t - BURST) + 2.1 * max(0.0, t - GATHER)
        for s in range(self.STRANDS * 2):
            main = s < self.STRANDS                                 # tři hlavní pásy a mezi nimi tři tenké
            z = rise * u ** 1.12
            radius, cx, cy = self.shape(z, t)
            radius = radius * (1.0 if main else 1.10)
            ang = math.radians(START) + s * TAU / self.STRANDS + (0 if main else 1.1) + spin * (1.0 if main else 1.25) + 1.45 * TAU * u
            foot = np.stack([cx + np.cos(ang) * radius, cy + np.sin(ang) * radius, z + 0.02], axis=1)
            back = np.stack([np.sin(ang), -np.cos(ang), np.zeros_like(ang)], axis=1)        # proti směru otáčení
            run = u * (15 if main else 11) + t * (2.2 if main else 3.1) + s * 0.37
            jag = 0.34 + 0.66 * (1 - run % 1.0) ** 1.35 * (0.75 + 0.25 * np.sin(np.floor(run) * 2.4 + s))
            env = np.clip(u / 0.05, 0.25, 1) * np.clip((1 - u) / 0.16, 0, 1) ** 0.8
            width = (0.50 + 0.10 * z if main else 0.15 + 0.045 * z) * env * min(1.0, rise / 2.0)
            up = (np.array((0, 0, 1.0)) + back * 0.75) * (width * jag)[:, None]
            if gone > 0:
                # spodek jde první: pás se ovine kolem hole a zmizí v její hlavici
                w = np.clip(gone * 1.7 - 0.7 * u, 0, 1)
                w = w * w * (3 - 2 * w)
                tight = np.stack([gem.x + np.cos(ang + 5 * w) * 0.9 * (1 - w), gem.y + np.sin(ang + 5 * w) * 0.9 * (1 - w),
                                  gem.z + (z - gem.z) * (1 - w) * 0.8], axis=1)
                foot = foot * (1 - w)[:, None] + tight * w[:, None]
                up = up * (1 - w)[:, None]
            self.blaze.ribbon(foot.astype(np.float32), up.astype(np.float32))
        return min(1.0, rise / 4.0) * (1 - gone)

    def draw_sparks(self, t: float, power: float) -> None:
        d = self.dots
        self.swirl.visible = power > 0.01
        if power <= 0.01:
            return
        z = 6.8 * ((d[:, 0] + t * (0.10 + 0.16 * d[:, 3])) % 1.0)
        radius, cx, cy = self.shape(z, t)
        radius = radius * (0.92 + 0.75 * d[:, 2] ** 2)
        speed = 2.4 + 2.0 * d[:, 3]
        ang = d[:, 1] * TAU + speed * t
        pos = np.stack([cx + np.cos(ang) * radius, cy + np.sin(ang) * radius, z + 0.05], axis=1).astype(np.float32)
        tone = np.where((d[:, 3] > 0.5)[:, None], np.array((1.0, 0.62, 0.16)), np.array((1.0, 0.30, 0.05)))
        glow = 1.7 * power * np.clip(z / 0.5, 0, 1) * np.clip((6.8 - z) / 1.5, 0, 1) * (0.8 + 0.2 * np.sin(t * 9 + d[:, 1] * 40))
        self.swirl.show(pos, 0.016 + 0.022 * d[:, 2], np.concatenate([tone, glow[:, None]], axis=1).astype(np.float32))
        self.swirl.vel[:] = np.stack([-np.sin(ang) * radius * speed, np.cos(ang) * radius * speed, np.full(len(ang), 1.2)], axis=1)

    # ---- děj ---------------------------------------------------------------------------------------
    def tick(self, st) -> None:
        t, hero, blaze, s = st.time, st.hero, self.blaze, int(st.time * 1000)      # s = semínko náhody pro tento snímek
        palm = hero.hand_world("b") + V((0, 0, 0.07)) + direction(FACE) * 0.03
        gem = hero.staff_top()
        side = st.camera_axes()[0]
        flick = 1 + 0.16 * noise(t * 9, 3) + 0.10 * noise(t * 19, 4)

        # jiskry z trávy: nejdřív pár, při víru hodně, na konci zase řidnou
        rate = key(t, [(0.0, 14), (3.5, 26), (RUN, 24), (BURST, 60), (GATHER, 36), (20.0, 12)], "linear")      # jisker za vteřinu
        for k in range(st.count(rate)):
            a, r = 360 * rand(s + k * 7, 1), 1.0 + 5.5 * rand(s + k * 7, 2)
            self.air.emit(1, around(a, r, 0.12), velocity=(0.10, 0.05, 0.35), speed=0.25, size=0.017, life=3.6, variety=0.6)

        # --- jiskra a plamínek v dlani
        seedling = key(t, [(SPARK - 0.6, 0.0), (SPARK + 0.5, 0.30), (BLOW - 0.15, 0.36), (BLOW + 0.12, 0.10, "out"), (BLOW + 0.7, 1.05, "back"),
                           (7.4, 1.0), (DROP - 0.3, 1.25), (DROP, 0.7), (DROP + 0.08, 0.0)])
        if SPARK - 0.4 < t < BLOW:                                      # jiskry se slétají do dlaně
            for k in range(st.count(24)):
                off = direction(360 * rand(s + k * 3, 5), 60 * rand(s + k * 3, 6)) * (0.35 + 0.25 * rand(s + k * 3, 7))
                self.air.emit(1, palm + off, velocity=tuple(-off * 1.9), size=0.010, life=0.62, variety=0.1)
        if seedling > 0.01:
            k = np.array((1.0, 0.62, 0.55, 0.4), np.float32)
            base = np.array([tuple(palm + side * dx) for dx in (0.0, -0.035, 0.038, 0.008)], np.float32)
            blown = ramp(t, BLOW - 0.1, BLOW + 0.1) * (1 - ramp(t, BLOW + 0.25, BLOW + 0.7))
            blaze.tongues(base, 0.27 * seedling * k, 0.125 * seedling ** 0.7 * (0.55 + 0.45 * k), np.array((0.3, 2.1, 4.0, 5.2)), t,
                          lean=tuple(direction(FACE) * 0.9 * blown))
            if t > BLOW:
                self.air.emit(st.count(12), palm + V((0, 0, 0.12)), velocity=(0, 0, 0.55), speed=0.25, size=0.009, life=1.1, variety=0.6)
        if BLOW + 0.05 < t <= BLOW + 0.25:
            self.air.emit(st.count(220), palm, velocity=tuple(direction(FACE, 25) * 0.9), speed=0.7, size=0.011, life=0.9, variety=0.7)

        # --- skok plamene do trávy a běh dokola
        ring = np.zeros(len(self.angle), np.float32)
        lead, runner = self.head(t), None
        if DROP <= t < LIT:
            w = (t - DROP) / (LIT - DROP)
            self.leap = self.leap or palm.copy()
            b = around(START, RING, 0.04)
            steps = [clamp(w - 0.06 * i) for i in range(6)]
            at = [self.leap.lerp(b, x) + V((0, 0, 0.45 * math.sin(math.pi * x))) for x in steps]
            blaze.tongues([tuple(p) for p in at], 0.34 - 0.045 * np.arange(6), 0.17 - 0.02 * np.arange(6), np.arange(6) * 1.3, t)
            self.air.emit(st.count(70), at[2], speed=0.5, size=0.013, life=0.9, variety=0.6)
            runner = at[0]
        if lead > 0:
            passed = (lead - self.angle) * 4.2                          # zhruba kolik vteřin je tomu, co tudy oheň proběhl
            grown = np.clip(passed / 0.12, 0, 1)
            surge = np.exp(-np.clip(passed, 0, None) * 1.6)
            swell = key(t, [(ROUND, 1.0), (BURST - 0.45, 0.75), (BURST - 0.1, 0.55), (BURST + 0.25, 3.1, "out"), (BURST + 1.3, 1.7), (GATHER, 1.5),
                            (DONE, 0.95), (21.4, 0.85)])
            calm = 1 - ramp(t, ROUND, ROUND + 0.6)
            ring = (self.tall * (0.30 + 0.42 * surge * calm) * grown * swell).astype(np.float32)
            tangent = np.stack([self.spots[:, 1] - H.y, -(self.spots[:, 0] - H.x), np.zeros(len(ring))], axis=1) / RING
            whirl = key(t, [(ROUND, 0.0), (BURST, 0.2), (BURST + 0.8, 0.9), (GATHER, 0.8), (DONE, 0.1)])
            blaze.tongues(self.spots, ring, 0.085 + 0.30 * np.minimum(ring, 0.8), self.phase, t, lean=tangent * (0.9 * surge * calm + whirl)[:, None])
            if lead < 1.0:
                a = START + 360 * lead
                runner = around(a, RING, 0.22)
                self.air.emit(st.count(120), runner, velocity=tuple(-direction(a + 90) * 0.4 + V((0, 0, 1.1))), speed=0.9, size=0.016, life=1.2, variety=0.7)

        # --- vír
        power = self.draw_vortex(t, gem)
        self.draw_sparks(t, power)
        if self.once("vzplanuti", t, BURST):
            self.shock.fire(H, 5.5, (1.0, 0.45, 0.12), length=0.9, power=0.8)
            for a in range(0, 360, 12):
                self.air.emit(4, around(a, RING, 0.3), velocity=tuple(direction(a, 55) * 2.6), speed=1.0, size=0.022, life=1.6, variety=0.7)
        if GATHER < t < DONE + 0.2:                                     # co hůl nepobere, padá kolem jako hvězdy
            self.fall.emit(st.count(220), around(360 * rand(s, 11), 2.2 * rand(s, 12), 2.2 + 2.6 * rand(s, 13)), speed=1.0,
                           spread=(1, 1, 0.4), size=0.020, life=4.2, jitter=(1.1, 1.1, 0.7), variety=0.6)

        # --- hlavice hole: přijme vír a nechá si malý plamen
        crown = key(t, [(GATHER + 0.1, 0.0), (DONE - 0.1, 1.9), (DONE + 0.5, 0.9), (21.4, 1.0)])
        if crown > 0.02:
            k = np.array((1.0, 0.6, 0.62), np.float32)
            base = np.array([tuple(gem + V((0, 0, 0.02)) + side * dx) for dx in (0.0, -0.05, 0.05)], np.float32)
            blaze.tongues(base, 0.30 * crown * k, 0.17 * crown ** 0.6 * (0.5 + 0.5 * k), np.array((1.0, 3.0, 5.0)), t)
            self.air.emit(st.count(6), gem + V((0, 0, 0.25)), velocity=(0, 0, 0.5), speed=0.3, size=0.011, life=1.4, variety=0.6)
        blaze.flush()

        # --- světlo a záře
        burning = min(1.6, float(ring.mean()) / 0.25)
        for i, lamp in enumerate(self.low):
            part = clamp((lead - ((LOW_LAMPS[i] - START) % 360) / 360) * 6 + 0.5) if lead > 0 else 0.0
            lamp.data.energy = 26.0 * part * burning * (1 + 0.2 * noise(t * 8, 20 + i))
        center, size, shine, energy, tiny = palm, 0.0, 0.0, 9.0 * seedling * flick, seedling
        if runner is not None:
            center, energy, size, shine = runner, 40.0 * flick, 0.55, 0.22
        if power > 0:
            center, energy = H + V((0, 0, 2.3)), 480.0 * power * flick
            size, shine = 3.4 * power ** 0.5, 0.16 * power * flick
        if t > GATHER:
            center = center.lerp(gem, ramp(t, GATHER, DONE)) if power > 0 else gem
            energy, tiny = max(energy, 24.0 * crown * flick), crown
        self.lamp.location, self.lamp.data.energy = center, energy
        self.glow.at, self.glow.size, self.glow.power = center, size, shine
        self.small.at = (gem if t > GATHER else palm) + V((0, 0, 0.08))
        self.small.size, self.small.power = 0.30 * min(1.6, tiny) ** 0.5, 0.42 * min(1.3, tiny) * flick

    def once(self, name: str, t: float, when: float) -> bool:
        if t >= when and name not in self.done:
            self.done.add(name)
            return True
        return False


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "prologue")
    st.life = nature.alive(st, place, "dusk", center=H, clouds=False, birds=False, leaves=False, motes=False, radius=26.0)
    st.sun_disc = Sun(st)
    st.stars = kit._Stars(st, count=260)
    st.tickers.append(st.stars)
    st.hero = hero = Actor(st, "hero", seed=5).at(H, FACE)
    hero.do(0, "expression", eyes="closed")
    hero.do(1.2, "pose", lean=-4, nod=0.15, shrug=0.35, blend=1.1)                 # nádech do večera
    hero.do(2.9, "pose", lean=3, nod=-0.25, blend=0.9)                              # soustředí se do dlaně
    # foukne: nadechne se, předkloní, pak se diví
    hero.do(BLOW - 1.0, "pose", lean=-3, nod=-0.12, shrug=0.5, blend=0.6)
    hero.do(BLOW - 0.3, "pose", lean=11, nod=-0.30, blend=0.28)
    hero.do(BLOW - 0.25, "expression", eyes="closed", mouth="o", brows=(0.3, 0.4))
    hero.do(BLOW + 0.35, "pose", lean=1, nod=-0.15, blend=0.45)
    hero.do(BLOW + 0.45, "expression", eyes="wide", mouth="o", brows=(1.6, -0.4))
    hero.do(BLOW + 1.25, "expression", eyes="open", mouth="smile", brows=(1.0, 0.0))
    # hod plamene do trávy
    hero.do(RUN, "expression", eyes="open", mouth="neutral", brows=(-0.4, 1.4))
    hero.do(RUN + 0.05, "pose", twist=-20, lean=-5, crouch=0.08, blend=0.35)
    hero.do(DROP - 0.12, "pose", twist=16, lean=13, crouch=0.26, blend=0.22)
    hero.do(LIT + 0.7, "pose", lean=3, crouch=0.08, blend=0.7)
    hero.do(LIT + 0.7, "expression", eyes="wide", mouth="smile", brows=(1.2, 0.0))
    # vír: nápřah do dřepu, výron vzhůru, opře se proti tahu
    hero.do(VORTEX, "expression", eyes="open", mouth="neutral", brows=(-0.6, 1.8))
    hero.do(VORTEX, "pose", crouch=0.42, lean=13, blend=0.45)
    hero.do(BURST - 0.15, "pose", crouch=0.0, lean=-9, heels=0.8, blend=0.22)
    hero.do(BURST + 0.6, "pose", crouch=0.10, lean=-6, stride=9, blend=0.5)
    hero.do(BURST + 0.1, "expression", eyes="wide", mouth="open", brows=(1.4, 0.4))
    hero.do(BURST + 2.0, "expression", eyes="open", mouth="grin", brows=(0.8, 0.8))
    # klid
    hero.do(GATHER, "pose", crouch=0.16, lean=5, blend=0.6)
    hero.do(DONE, "pose", lean=-3, shrug=0.4, blend=0.4)
    hero.do(DONE + 0.5, "pose", lean=2, blend=0.8)
    hero.do(GATHER, "expression", eyes="open", mouth="o", brows=(0.8, 0.0))
    hero.do(DONE + 0.45, "expression", eyes="happy", mouth="smile", brows=(1.0, 0.0))
    st.magic = Magic(st)


def frame(st: kit.Stage, t: float) -> None:
    light(st, t)
    shoot(st, t)
    act(st, t)
    st.fade(max(1 - ramp(t, 0.0, 0.7, "sine"), ramp(t, META["duration"] - 0.55, META["duration"] - 0.05, "sine")), "white")


def act(st, t: float) -> None:
    hero = st.hero
    # --- volná ruka: dlaň s jiskrou před hrudí → hod → rozpažení proti víru → k holi → dolů
    if 1.7 < t < 11.5:
        hold = path(t, [(1.7, (0.24, -0.34, 0.62)), (3.3, (0.40, -0.14, 0.80)), (BLOW, (0.42, -0.10, 0.80)), (7.6, (0.43, -0.12, 0.79)), (RUN, (0.44, -0.16, 0.76)),
                        (RUN + 0.35, (0.02, -0.46, 0.66)), (DROP, (0.52, -0.24, 0.90)), (DROP + 0.22, (0.50, -0.12, 0.72)), (LIT + 0.8, (0.34, -0.32, 0.66)),
                        (11.5, (0.26, -0.36, 0.62))])
        hero.set(reach_b=tuple(local(*hold)), hand_b="open", wrist_b=(0.0, 70.0 * ramp(t, 2.0, 3.2) * (1 - ramp(t, RUN, RUN + 0.4))))
    elif BURST - 0.2 < t < DONE + 0.7:
        hold = path(t, [(BURST - 0.2, (0.25, -0.30, 0.70)), (BURST + 0.35, (0.14, -0.70, 1.02)), (GATHER, (0.18, -0.68, 0.98)), (GATHER + 0.6, (0.42, -0.14, 1.12)),
                        (DONE, (0.36, -0.02, 0.98)), (DONE + 0.7, (0.24, -0.32, 0.62))])
        tremble = 0.012 * ramp(t, BURST, BURST + 0.4) * (1 - ramp(t, GATHER, GATHER + 0.3))
        hold = [c + tremble * noise(t * 13, 60 + i) for i, c in enumerate(hold)]
        hero.set(reach_b=tuple(local(*hold)), hand_b="open")
    # --- ruka s holí: k zemi a vzhůru k nebi, pak zase dolů
    if VORTEX < t < DONE + 0.35:
        hold = path(t, [(VORTEX, (-0.15, 0.45, 0.78)), (BURST - 0.12, (-0.08, 0.44, 0.62)), (BURST + 0.22, (-0.22, 0.50, 1.52)), (GATHER, (-0.18, 0.48, 1.48)),
                        (DONE - 0.2, (0.24, 0.42, 0.95)), (DONE + 0.35, (0.20, 0.42, 0.80))])
        hero.set(reach_a=tuple(local(*hold)), staff_plant=False if BURST - 0.3 < t < DONE else None)
    # --- pohled
    if t < 2.9:
        hero.watch(local(6, 0, 1.6))
    elif t < RUN + 0.3:
        hero.watch(local(0.42, -0.10, 0.88))
    elif t < LIT + 0.25:
        hero.watch(around(START, RING, 0.2))
    elif t < VORTEX:
        hero.watch(local(1.6, key(t, [(LIT + 0.3, 0.8), (10.4, 1.3), (10.9, -1.0), (ROUND, -0.6)]), 0.4))
    elif t < BURST - 0.1:
        hero.watch(local(1.7, 0, 0.5))
    elif t < GATHER:
        hero.watch(local(2.2, 0.3 * noise(t * 0.8, 9), 3.4))
    elif t < DONE + 0.3:
        hero.watch(local(0.35, 0.40, 1.85))
    else:
        hero.watch(local(1.8, key(t, [(DONE + 0.3, 0.4), (20.2, -0.5)], "sine"), key(t, [(DONE + 0.3, 1.2), (19.4, 0.35)], "sine")))


#: Světlo záběrů: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, světla postav.
SUNSET = dict(sun=(200, 11, (1.0, 0.56, 0.28), 1.6, 1.05), shade=(0.15, 0.12, 0.20), rim=(200, 18, (1.0, 0.62, 0.30), 0.6),
              sky=((0.86, 0.30, 0.10), (0.42, 0.14, 0.16), (0.09, 0.06, 0.17)), fog=(0.62, 9.0, 80.0, (0.52, 0.20, 0.12)), grade=(1.03, 0.98, 0.95),
              figure=(0.8, 1.5, 0.8), clouds=0.7, stars=0.0)
EMBER = dict(sun=(222, 9, (1.0, 0.50, 0.27), 1.35, 0.72), shade=(0.085, 0.070, 0.135), rim=(200, 18, (1.0, 0.5, 0.22), 0.4),
             sky=((0.36, 0.12, 0.13), (0.13, 0.065, 0.15), (0.035, 0.030, 0.095)), fog=(0.7, 8.0, 60.0, (0.17, 0.075, 0.11)), grade=(1.02, 0.98, 0.98),
             figure=(1.0, 1.2, 0.9), clouds=0.45, stars=0.15)
DUSK = dict(sun=(215, 14, (0.95, 0.46, 0.34), 1.1, 0.42), shade=(0.055, 0.052, 0.115), rim=(200, 18, (1.0, 0.45, 0.2), 0.4),
            sky=((0.27, 0.075, 0.075), (0.085, 0.042, 0.105), (0.018, 0.019, 0.065)), fog=(0.72, 9.0, 60.0, (0.105, 0.048, 0.080)), grade=(1.0, 0.98, 1.0),
            figure=(0.9, 1.3, 0.8), clouds=0.4, stars=0.4)
NIGHT = dict(sun=(230, 32, (0.62, 0.62, 0.95), 1.0, 0.34), shade=(0.042, 0.048, 0.110), rim=(30, 20, (1.0, 0.5, 0.22), 0.3),
             sky=((0.15, 0.060, 0.090), (0.050, 0.038, 0.095), (0.012, 0.017, 0.058)), fog=(0.72, 9.0, 60.0, (0.062, 0.042, 0.080)), grade=(1.0, 0.99, 1.0),
             figure=(1.0, 1.2, 0.9), clouds=0.3, stars=0.8)
LOOK = {EVENING: SUNSET, SPARK: EMBER, RUN: DUSK, VORTEX: DUSK, CALM: NIGHT}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    st.sun_disc.visible = shot == EVENING
    st.sun_disc.height = 5.4 - 1.5 * ramp(t, 0, SPARK, "linear")                     # opravdu zapadá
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
    st.hero_light(mood="ember", **dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(0.004, 0.88)
    st.painted_clouds(look["clouds"])
    st.stars.strength = look["stars"]


def shoot(st, t: float) -> None:
    hero = st.hero
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    st.focus(None)
    if shot == EVENING:
        # nízko trávou zezadu: učeň vlevo od slunce, pomalý nájezd a mírné zdvižení
        w = ease(t / SPARK, "sine")
        at = V(path(w, [(0.0, (23.9, -9.8, 0.42)), (0.5, (23.6, -10.1, 0.55)), (1.0, (23.2, -10.4, 0.70))]))
        az = math.degrees(math.atan2(H.y - at.y, H.x - at.x))                 # učeň kousek vlevo od osy, slunce vpravo od něj
        st.camera(at + breath * 0.015, at + direction(az - 6, 6.5 + 1.5 * w) * 10, 60 - 4 * w)
    elif shot == SPARK:
        w = ease((t - SPARK) / (RUN - SPARK), "sine")
        at = around(FACE - 34 + 20 * w, 2.4 - 0.25 * w, 1.06 + 0.04 * w)
        st.camera(at + breath * 0.010, local(0.18, -0.06, 1.14), 50 - 3 * w)
        near = (local(0.42, -0.10, 0.86) - at).length
        st.focus(near + 0.3 * ramp(t, BLOW + 0.1, BLOW + 0.8), 2.8)
    elif shot == RUN:
        # u země před učněm: oheň vyběhne vlevo dozadu, objede ho a proletí těsně před objektivem
        w = ease((t - RUN) / (VORTEX - RUN), "sine")
        at = around(FACE - 58 + 26 * w, 4.1 - 0.7 * w, 0.42 + 0.10 * w)
        st.camera(at + breath * 0.012, H + V((0, 0, 0.92)), 56)
    elif shot == VORTEX:
        x = (t - VORTEX) / (CALM - VORTEX)
        w = 0.35 * x + 0.65 * ease(x, "sine")
        a = 265 - 130 * w                                                 # zleva přes čelo doprava: jih → západ → severozápad (keře na jihu a strom na východě zůstanou za kamerou)
        far = key(t, [(VORTEX, 4.4), (BURST + 0.9, 5.4), (15.2, 6.2), (CALM, 6.4)], "sine")
        up = key(t, [(VORTEX, 0.45), (BURST + 0.9, 0.8), (14.6, 1.5), (CALM, 2.1)], "sine")       # na západě stoupne nad kámen
        aim = key(t, [(VORTEX, 1.1), (BURST + 0.8, 2.25), (15.0, 2.1), (CALM, 1.55)], "sine")
        jolt = 0.05 * math.exp(-3.0 * max(0.0, t - BURST)) * (t >= BURST)
        shake = V((noise(t * 15, 71), noise(t * 15, 72), noise(t * 15, 73))) * jolt
        st.camera(around(a, far, up) + breath * 0.03 + shake, H + V((0, 0, aim)) + shake, 66)
    else:
        # klid: nejdřív u učně, pak kamera couvne a stoupá, až je vidět celý hořící kruh
        w = ramp(t, DONE + 0.35, 21.6, "sine")
        at = around(FACE + 24, 3.7, 1.3).lerp(around(FACE + 48, 6.0, 3.3), w)                 # dál od víru, aby pásy nezaplnily objektiv
        at += (H + V((0, 0, 1.2)) - at) * 0.08 * ramp(t, CALM, DONE + 0.35, "sine") * (1 - w)
        st.camera(at + breath * 0.012, H + V((0, 0, 1.24 - 0.55 * w)), 44 + 8 * w)
        if w < 0.5:
            st.focus((hero.head_world() - at).length, 3.2)

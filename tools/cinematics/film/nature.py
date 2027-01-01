"""Živé prostředí: ptáci, světlušky, listí, kouř z komínů, mihotání luceren, tráva a koruny ve větru, mraky a jejich
stíny, život na hladině a prach ve světle. Prázdný a mrtvý svět je to první, čeho si divák všimne.

Nejkratší cesta – jeden řádek po postavení místa (a pro noc po st.night()):

    place = Location(st, "forest", (103, 26), 50)
    life = nature.alive(st, place, "day")                     # "day", "dusk" nebo "night"

alive() zapne vše, co se k denní době a místu hodí, kolem center (výchozí hráč) v okruhu radius. Jednotlivé části
jdou vypnout (birds=False, …) nebo postavit samostatně (Birds, GrassWind, CloudShadows, SkyClouds, WaterLife,
LampFlicker). Vrácený objekt má každou část jako atribut (life.birds, life.leaves …) pro ladění ve scéně.

Co je vidět jen tehdy, když na to kamera míří: mraky (SkyClouds) potřebují v záběru oblohu, stíny mraků
(CloudShadows) otevřenou osluněnou plochu, ptáci oblohu nad obzorem. Zkontroluj to na snímku.
"""
from __future__ import annotations

import math

import bpy
import numpy as np
from mathutils import Vector

from . import kit, vfx
from .fx import Glow, Soft
from .timeline import noise

TAU = math.tau


def _np(x) -> np.ndarray:
    return np.array(tuple(x), np.float32)


def ground_height(st, x: float, y: float, default: float = 0.0) -> float:
    """Výška terénu místa (FILMWORLD, hladina FILMWATER) pod bodem x, y – stromy, keře a postavy se přeskočí."""
    return vfx.ground_ray(st, x, y, default)[0]


# ======================================================================================================
# Ptáci
# ======================================================================================================

class Birds:
    """Hejno ptáků daleko na obloze: tmavé siluety s tělem a dvoudílnými křídly. Mávají (špička křídla se za
    loktem opožďuje), střídají mávání s plachtěním, v zatáčce se naklánějí a hejno má hloubku – každý pták letí
    jinak daleko, jinak vysoko a je jinak velký.

    center = nad čím hejno krouží, height = výška nad center, radius = poloměr kroužení (ptáci mají být daleko:
    aspoň 30 m), count = počet (5–9: malé hejno se čte líp než mrak teček), size = rozpětí křídel (m), speed =
    rychlost letu (m/s), color z palety. min_pixels = nejmenší rozpětí na obraze: vzdálený pták se zvětší tak, aby
    byla vidět silueta i mávnutí křídel (pod ~10 px je z ptáka tečka)."""

    def __init__(self, st, center, height: float = 17.0, radius: float = 38.0, count: int = 7, size: float = 1.4,
                 speed: float = 7.0, color="night", min_pixels: float = 24.0, seed: int = 0) -> None:
        self.center, self.height, self.radius, self.count = _np(center), height, radius, count
        self.size, self.speed, self.seed, self.min_pixels = size, speed, seed, min_pixels
        self.visible = True
        rng = np.random.default_rng(seed + 401)
        # rozestup v hejnu: podél dráhy (m), do strany (m), výška (m)
        # volný klín: první pták vede, ostatní letí střídavě vlevo a vpravo za ním, každý trochu mimo řadu
        rank = (np.arange(count) + 1) // 2
        wing_side = np.where(np.arange(count) % 2, 1.0, -1.0)
        self.along = (rank * 2.5 + rng.normal(size=count) * 0.45).astype(np.float32)
        self.aside = (rank * wing_side * 2.2 + rng.normal(size=count) * 0.4).astype(np.float32)
        self.lift = (rng.normal(size=count) * 0.45 - rank * 0.12).astype(np.float32)
        self.scale = rng.uniform(0.82, 1.12, count).astype(np.float32)
        self.phase = rng.uniform(0, TAU, count).astype(np.float32)
        self.beat = rng.uniform(4.6, 6.4, count).astype(np.float32)            # máchnutí: rad/s
        # pták = 12 vrcholů: zobák, ocas, boky těla, kořen křídla vpředu a vzadu, a na každé straně loket (náběžná
        # a odtoková hrana) a špička
        faces = []
        for i in range(count):
            b = i * 12
            faces += [(b, b + 2, b + 1, b + 3), (b + 4, b + 6, b + 7, b + 5), (b + 6, b + 8, b + 7),
                      (b + 4, b + 5, b + 10, b + 9), (b + 9, b + 10, b + 11)]
        mesh = bpy.data.meshes.new("birds")
        mesh.from_pydata([(0, 0, 0)] * (count * 12), [], faces)
        kit.paint(mesh, color)
        self.mesh = mesh
        self.obj = st.add("birds", mesh, st.toon, shadow=False)
        st.tickers.append(self)

    def tick(self, st) -> None:
        self.obj.hide_render = not self.visible
        if not self.visible:
            return
        t, n = st.time, self.count
        radius = self.radius + self.aside
        a = t * self.speed / self.radius + self.seed * 1.3 - self.along / self.radius
        out = np.stack([np.cos(a), np.sin(a) * 0.75, np.zeros(n)], axis=1).astype(np.float32)        # od středu ven
        p = self.center + out * radius[:, None]
        p[:, 2] += self.height + self.lift + 0.5 * np.sin(t * 0.9 + self.phase) + 1.5 * math.sin(t * 0.25)
        head = np.stack([-np.sin(a), np.cos(a) * 0.75, np.zeros(n)], axis=1).astype(np.float32)
        head /= np.linalg.norm(head, axis=1, keepdims=True)
        up = np.array((0, 0, 1), np.float32)
        side = np.cross(up, head)                                    # doleva od směru letu (do středu zatáčky)
        bank = 0.32 + 0.12 * np.sin(t * 0.7 + self.phase)            # náklon do zatáčky
        left = side * np.cos(bank)[:, None] + up * np.sin(bank)[:, None]
        roof = up * np.cos(bank)[:, None] - side * np.sin(bank)[:, None]
        # mávání: většinu času mává, chvílemi plachtí s křídly mírně nad vodorovnou
        cycle = (t * 0.33 + self.phase / TAU) % 1.0
        glide = np.clip((cycle - 0.68) / 0.06, 0, 1) * np.clip((0.97 - cycle) / 0.06, 0, 1)
        beat = t * self.beat + self.phase
        inner = (np.sin(beat) * 0.75) * (1 - glide) + 0.16 * glide
        outer = inner + (np.sin(beat - 1.0) * 0.6) * (1 - glide) + 0.08 * glide
        s = self.size * 0.5 * self.scale
        cam = _np(st.cam.matrix_world.translation)
        depth = np.maximum((p - cam) @ _np(st.camera_axes()[2]), 1.0)
        pixel = depth * 2.0 * math.tan(st.cam.data.angle * 0.5) / st.scene.render.resolution_x
        s = np.maximum(s, 0.5 * self.min_pixels * pixel * self.scale)[:, None]
        verts = np.zeros((n, 12, 3), np.float32)
        verts[:, 0] = p + head * s * 0.5                              # zobák
        verts[:, 1] = p - head * s * 0.62                             # ocas
        verts[:, 2] = p + left * s * 0.12 - roof * s * 0.05
        verts[:, 3] = p - left * s * 0.12 - roof * s * 0.05
        root_a, root_b = p + head * s * 0.27, p - head * s * 0.27
        verts[:, 4], verts[:, 5] = root_a, root_b                    # kořen křídel na těle (společný oběma)
        for sign, base in ((1.0, 6), (-1.0, 9)):
            wing = left * sign
            elbow = p + (wing * np.cos(inner)[:, None] + roof * np.sin(inner)[:, None]) * s * 0.5
            tip = elbow + (wing * np.cos(outer)[:, None] + roof * np.sin(outer)[:, None]) * s * 0.55 - head * s * 0.22
            verts[:, base], verts[:, base + 1], verts[:, base + 2] = elbow + head * s * 0.24, elbow - head * s * 0.2, tip
        self.mesh.vertices.foreach_set("co", verts.ravel())
        self.mesh.update()


# ======================================================================================================
# Tráva ve větru
# ======================================================================================================

def mow(grass, at, radius: float, edge: float = 0.4) -> None:
    """Vyseká trávu z mapy (place.grass) v kruhu kolem at: stébla uvnitř zmizí, na okraji (edge m) jsou nižší.
    Volej před GrassWind / alive(). Tráva nemá růst skrz ohniště, louži ani místo, kde se má číst efekt na zemi."""
    if grass is None:
        return
    mesh = grass.data
    co = np.zeros(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    loops = np.zeros(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", loops)
    if len(loops) % 3:
        return
    tri = loops.reshape(-1, 3)
    world = np.array(grass.matrix_world, np.float32)
    center = (np.linalg.inv(world) @ np.array((at[0], at[1], at[2] if len(at) > 2 else 0.0, 1.0), np.float32))[:3]
    mid = co[tri].mean(axis=1)
    dist = np.linalg.norm(mid[:, :2] - center[:2], axis=1)
    keep = np.clip((dist - radius) / max(edge, 1e-3), 0.0, 1.0)             # 0 = pryč, 1 = celé stéblo
    low = co[tri, 2].min(axis=1)
    for k in range(3):
        index = tri[:, k]
        co[index, 2] = low + (co[index, 2] - low) * keep
    mesh.vertices.foreach_set("co", co.ravel())
    mesh.update()


class GrassWind:
    """Tráva z mapy (place.grass) se vlní ve větru: přes louku běží vlny poryvů, stébla se ohýbají po větru.

    direction = odkud kam fouká (x, y), strength = síla (1 = mírný vítr), gust = délka vlny poryvu v metrech."""

    def __init__(self, st, grass, direction=(1.0, 0.35), strength: float = 1.0, gust: float = 9.0) -> None:
        self.obj, self.strength, self.gust = grass, strength, gust
        d = np.array((direction[0], direction[1]), np.float32)
        self.dir = d / (np.linalg.norm(d) + 1e-6)
        meadow = next((m for m in st.finishers if getattr(m, "old", None) is grass), None)
        if meadow is not None:                              # filmová louka: vlní se trsy, stébla ze hry se nekreslí
            meadow.wind = self
            return
        mesh = grass.data
        n = len(mesh.vertices)
        co = np.zeros(n * 3, np.float32)
        mesh.vertices.foreach_get("co", co)
        self.rest = co.reshape(-1, 3)
        # stéblo = trojúhelník; čím výš nad nejnižším bodem stébla, tím víc se vrchol ohne
        loops = np.zeros(len(mesh.loops), np.int32)
        mesh.loops.foreach_get("vertex_index", loops)
        tri = loops[:len(loops) // 3 * 3].reshape(-1, 3)
        base = self.rest[tri, 2].min(axis=1)
        height = np.zeros(n, np.float32)
        height[tri.ravel()] = (self.rest[tri, 2] - base[:, None]).ravel()
        self.bend = np.clip(height, 0, None)
        self.moving = np.nonzero(self.bend > 1e-3)[0]
        self.phase = (self.rest[self.moving, :2] @ self.dir) / gust * TAU
        self.cross = self.rest[self.moving, :2] @ np.array((-self.dir[1], self.dir[0]), np.float32)
        self.co = self.rest.copy()
        if len(loops) % 3 or len(self.moving) == 0:
            return                                          # není to tráva ze stébel: nechat být
        st.tickers.append(self)

    def tick(self, st) -> None:
        t = st.time
        ph = self.phase - t * 2.2
        wave = 0.55 + 0.45 * np.sin(ph) + 0.25 * np.sin(ph * 2.3 + self.cross * 0.7 + t * 0.9)
        flutter = 0.12 * np.sin(t * 9.0 + self.cross * 13.0 + self.phase * 3.0)
        h = self.bend[self.moving]
        push = (wave + flutter) * h * 0.55 * self.strength
        co = self.co
        co[self.moving, 0] = self.rest[self.moving, 0] + self.dir[0] * push
        co[self.moving, 1] = self.rest[self.moving, 1] + self.dir[1] * push
        co[self.moving, 2] = self.rest[self.moving, 2] - 0.5 * push * push / (h + 1e-3)     # ohnuté stéblo je nižší
        self.obj.data.vertices.foreach_set("co", co.ravel())
        self.obj.data.update()


# ======================================================================================================
# Mraky a jejich stíny
# ======================================================================================================

class CloudShadows:
    """Stíny mraků, které táhnou přes krajinu: velké měkké skvrny, ve kterých slunce zeslábne (stín zůstane, plný
    tón zešedne), přejedou louku i stromy, postavy i kouř. Počítají se přímo ve stínování (kit.Stage.cloud_shadow),
    vykreslení nezdržují.

    amount = o kolik slunce ve stínu mraku zeslábne (0,8 = zřetelně), size = velikost skvrn v metrech, coverage 0..1
    = kolik krajiny je ve stínu, speed (m/s) a direction = kam mraky táhnou. Aby byl přejezd v záběru vidět,
    potřebuje aspoň 4–6 m/s a otevřenou osluněnou plochu."""

    def __init__(self, st, center=None, size: float = 18.0, coverage: float = 0.42, speed: float = 5.0,
                 direction=(1.0, 0.4), amount: float = 0.8, seed: int = 0) -> None:
        d = np.array((direction[0], direction[1]), np.float32)
        self.velocity = d / (np.linalg.norm(d) + 1e-6) * speed
        self.size, self.coverage, self.amount, self.seed = size, coverage, amount, seed
        self.visible, self.strength = True, 1.0
        st.tickers.append(self)

    def tick(self, st) -> None:
        shift = self.velocity * st.time + np.array((self.seed * 37.0, self.seed * 53.0), np.float32)
        st.cloud_shadow(self.amount * self.strength if self.visible else 0.0, (float(shift[0]), float(shift[1])),
                        self.size, self.coverage)


class SkyClouds:
    """Mraky na obloze: kreslené kupy z chomáčů daleko na kopuli kolem kamery, ploché dole a nadýchané nahoře,
    nahoře světlé a dole ve stínu, pomalu plují. Bez mlhy (jsou „v nekonečnu“). count = počet mraků rozmístěných
    rovnoměrně kolem dokola (v každém směru pohledu jich pár je), height = výška nad obzorem ve stupních.
    gloom (vlastnost, 0..1) je změní v těžkou bouřkovou oblačnost, kterou blesky (vfx.Lightning) na okamžik prosvítí."""

    def __init__(self, st, count: int = 26, colors=("white", "cream"), shade="mist", height=(7.0, 36.0),
                 opacity: float = 0.96, speed: float = 0.02, seed: int = 0) -> None:
        rng = np.random.default_rng(seed + 77)
        self.count, self.opacity, self.speed = count, opacity, speed
        self.az = ((np.arange(count) + rng.uniform(-0.35, 0.35, count)) / count * TAU).astype(np.float32)
        self.el = np.radians(rng.uniform(height[0], height[1], count)).astype(np.float32)
        self.layout = []
        for _ in range(count):
            # souvislá řada chomáčů s rozestupem menším než jejich velikost (mrak se nerozpadne na kousky), nad ní vršek
            k = int(rng.integers(8, 12))
            x = np.linspace(-1.0, 1.0, k) + rng.uniform(-0.05, 0.05, k)
            z = np.zeros(k)
            r = (0.3 + 0.24 * (1.0 - np.abs(x))) * rng.uniform(0.85, 1.12, k)
            m = int(rng.integers(4, 8))
            peak = rng.uniform(-0.35, 0.35)
            x2 = peak + rng.normal(size=m) * 0.3
            x = np.concatenate([x, x2])
            z = np.concatenate([z, rng.uniform(0.2, 0.55, m) * (1.0 - np.minimum(np.abs(x2 - peak), 0.8))])
            r = np.concatenate([r, rng.uniform(0.3, 0.46, m)])
            self.layout.append(np.stack([x * 1.3, z + r * 0.55, r], axis=1).astype(np.float32))
        self.scale = rng.uniform(0.7, 1.7, count).astype(np.float32) * np.where(rng.random(count) < 0.4, 0.5, 1.0)
        self.pace = rng.uniform(0.6, 1.4, count).astype(np.float32)             # každý mrak pluje trochu jinak rychle
        table = np.array([kit.col(c) for c in colors], np.float32)
        self.top = table[rng.integers(0, len(table), count)]
        self.bottom = np.array(kit.col(shade), np.float32)
        total = int(sum(len(item) for item in self.layout))
        self.seeds = rng.random(total).astype(np.float32)
        st.tickers.append(self)
        self.soft = Soft(st, total, "puff", "mix", manual=True, near=1.0, max_screen=3.0, name="sky_clouds")
        self.soft.obj.data.materials[0] = kit.soft_material("puff", "mix", fog=False)
        self.visible, self.strength = True, 1.0
        self.gloom = 0.0                    # 0 = bílé mraky za hezkého dne, 1 = nízká tmavá bouřková oblačnost

    def tick(self, st) -> None:
        cam = _np(st.cam.matrix_world.translation)
        gloom = float(np.clip(self.gloom, 0.0, 1.0))
        flash = max((bolt.level(st.time) for bolt in st.storms), default=0.0)
        dark_top, dark_low = np.array((0.2, 0.215, 0.27), np.float32), np.array((0.085, 0.09, 0.125), np.float32)
        r = 520.0
        pos, size, col = [], [], []
        a = self.az + st.time * self.speed * self.pace
        horizon = np.array(tuple(st.scene.world.node_tree.nodes["sky"].color_ramp.elements[0].color), np.float32)
        for i in range(self.count):
            el = float(self.el[i]) * (1.0 - 0.4 * gloom)                     # bouřková oblačnost visí níž nad obzorem
            c = cam + r * np.array((math.cos(a[i]) * math.cos(el), math.sin(a[i]) * math.cos(el), math.sin(el)), np.float32)
            tangent = np.array((-math.sin(a[i]), math.cos(a[i]), 0), np.float32)
            k = self.scale[i] * 30.0 * (1.0 + 0.9 * gloom)
            for x, z, rad in self.layout[i]:
                pos.append(c + tangent * x * k * 1.7 + np.array((0, 0, z * k), np.float32))
                size.append(rad * k * 1.25)
                light = float(np.clip(0.3 + z * 1.6, 0, 1))
                cc = (self.top[i] * light + self.bottom * (1 - light)) * 0.86 + horizon * 0.14    # do barvy oblohy
                if gloom > 0:
                    storm = dark_top * light + dark_low * (1 - light) + np.array((0.3, 0.34, 0.45), np.float32) * (0.75 * flash * light)
                    cc = cc[:3] * (1 - gloom) + storm * gloom
                col.append((cc[0], cc[1], cc[2], self.opacity * self.strength))
        self.soft.visible = self.visible
        # spodní chomáče dřív (vzadu), horní přes ně: nadýchaný vršek kryje plochý spodek
        order = np.argsort([p[2] for p in pos])
        self.soft.show(np.array(pos, np.float32)[order], np.array(size, np.float32)[order],
                       np.array(col, np.float32)[order])
        self.soft.seed_of[:len(order)] = self.seeds[order]


# ======================================================================================================
# Voda
# ======================================================================================================

class WaterLife:
    """Život na hladině: kroužky od kapek a ryb a třpyt slunce na vlnkách – jen tam, kde opravdu je voda.

    water = objekt hladiny (FILMWATER…), center/radius omezí, kde se to děje (blízko kamery). surface = vfx.Surface
    místa: body hladiny a maska se vezmou z ní (kroužky skončí u břehu). Bez ní se hladina odhadne ze sítě vody."""

    def __init__(self, st, water, center=None, radius: float = 30.0, rings: int = 12, glints: int = 90,
                 glint_color="white", surface=None, seed: int = 0) -> None:
        st.tickers.append(self)                     # před svými částicemi: ty se pak kreslí už s novou polohou
        self.surface = surface
        if surface is not None and surface.level is not None:
            cent = surface.water_points(1)
        else:
            mesh = water.data
            co = np.zeros(len(mesh.vertices) * 3, np.float32)
            mesh.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            mw = np.array(water.matrix_world, np.float32)
            co = co @ mw[:3, :3].T + mw[:3, 3]
            loops = np.zeros(len(mesh.loops), np.int32)
            mesh.loops.foreach_get("vertex_index", loops)
            sizes = np.zeros(len(mesh.polygons), np.int32)
            mesh.polygons.foreach_get("loop_total", sizes)
            starts = np.zeros(len(mesh.polygons), np.int32)
            mesh.polygons.foreach_get("loop_start", starts)
            cent = np.array([co[loops[s:s + k]].mean(axis=0) for s, k in zip(starts, sizes)], np.float32) \
                if len(starts) < 60000 else co
            # jen body, kde je hladina opravdu nahoře (síť vody sahá i pod břeh)
            cent = np.array([c for c in cent[:4000] if vfx.ground_ray(st, float(c[0]), float(c[1]), c[2])[1]], np.float32).reshape(-1, 3)
        if center is not None and len(cent):
            c = _np(center)
            cent = cent[np.linalg.norm(cent[:, :2] - c[:2], axis=1) < radius]
        self.spots = cent
        self.ripples = None
        self.glint = None
        self.glint_power, self.visible = 0.9, True
        if not len(cent):
            return
        rng = np.random.default_rng(seed + 55)
        self.z = float(np.median(cent[:, 2]))
        self.ripples = vfx.Ripples(st, surface, spots=cent, count=rings, rate=0.3, size=0.7, seed=seed) if rings else None
        if glints:
            self.glint = Soft(st, glints, "star", "add", manual=True, near=0.8, name="water_glints")
            self.gpos = cent[rng.integers(0, len(cent), glints)] + np.concatenate(
                [rng.uniform(-0.15, 0.15, (glints, 2)), np.full((glints, 1), 0.03)], axis=1).astype(np.float32)
            self.gphase = rng.uniform(0, TAU, glints).astype(np.float32)
            self.gcolor = np.array(kit.col(glint_color), np.float32)

    def tick(self, st) -> None:
        if self.ripples is not None:
            self.ripples.visible = self.visible
        if self.glint is None:
            return
        # třpyt: krátká bliknutí, každý bod v jiném rytmu
        s = np.sin(st.time * (2.0 + (self.gphase % 1.0) * 3.0) + self.gphase * 7.0)
        level = np.clip(s * 3.0 - 2.2, 0, 1) ** 2 * self.glint_power
        color = np.tile(self.gcolor, (len(self.gpos), 1))
        color[:, 3] = level
        self.glint.visible = self.visible
        self.glint.show(self.gpos, 0.09 + 0.05 * np.sin(self.gphase * 3), color)
        self.glint.rot[:] = 0.3


# ======================================================================================================
# Lucerny a pochodně
# ======================================================================================================

class LampFlicker:
    """Světla ze hry (place.lamps) jemně mihotají jako plamen a v noci kolem nich svítí měkká záře (halo).

    amount = síla mihotání (0 = klidné, 1 = pochodeň ve větru), halo = velikost záře v metrech (0 = bez). Záře má malé
    jasné jádro ve skle lucerny a slabý široký okraj, takže nevypadá jako kotouč."""

    def __init__(self, st, lamps, amount: float = 0.6, halo: float = 0.0, halo_power: float = 0.35, seed: int = 0) -> None:
        st.tickers.append(self)
        self.items = [(lamp, lamp.data.energy, i) for i, lamp in enumerate(lamps)]
        self.amount, self.seed = amount, seed
        # záře je teplá (jantarová), i když má lampa ve hře žlutozelený nádech
        def warm(lamp):
            r, g, b = tuple(lamp.data.color)
            tone = kit.mix((r, g, b), kit.mix("amber", "orange", 0.55)[:3], 0.8)[:3] if r > b else (r, g, b)
            return tone                                                     # krystaly a runy (modré, fialové) si barvu nechají

        self.halos = [Glow(st, lamp.location.copy(), warm(lamp), halo, 0.0) for lamp in lamps]
        self.cores = [Glow(st, lamp.location.copy(), kit.mix(warm(lamp), "cream", 0.35)[:3], halo, 0.0) for lamp in lamps]
        self.halo, self.halo_power = halo, halo_power

    def tick(self, st) -> None:
        t = st.time
        for lamp, energy, i in self.items:
            f = 1.0 + self.amount * (0.18 * noise(t * 6.0 + i * 1.7, self.seed + i) + 0.1 * noise(t * 15.0, self.seed + i + 50))
            lamp.data.energy = energy * f
            glow = self.halos[i]
            on = self.halo > 0
            glow.at, glow.size = lamp.location.copy(), self.halo * (0.95 + 0.05 * f)
            glow.power = 0.45 * self.halo_power * f if on else 0.0
            core = self.cores[i]
            core.at, core.size = glow.at, self.halo * 0.3 * (0.9 + 0.1 * f)
            core.power = 2.2 * self.halo_power * f if on else 0.0


# ======================================================================================================
# Vše najednou
# ======================================================================================================

class Life:
    """Co alive() postavilo; každá část je atribut (nebo None)."""
    birds = grass = leaves = motes = fireflies = clouds = cloud_shadows = water = lamps = smoke = rays = fog = None
    surface = None


def alive(st, place, time: str = "day", center=None, radius: float = 30.0, wind: float = 1.0, birds: bool = True,
          leaves: bool | None = None, motes: bool = True, clouds: bool = True, grass: bool = True, water: bool = True,
          lamps: bool = True, chimneys=(), rays=None, fog: bool | None = None, surface=None, seed: int = 0) -> Life:
    """Rozhýbe místo podle denní doby. time: "day", "dusk" nebo "night" (pro noc zavolej předtím st.night()).

    center = kolem čeho (výchozí hráč), radius = jak daleko, wind = síla větru (stromy, tráva, listí, kouř).
    leaves = padající listí (výchozí: když jsou kolem stromy), chimneys = body komínů pro kouř, rays = snopy světla
    (bod na zemi; výchozí žádné), fog = mlha při zemi (výchozí jen v noci), surface = vfx.Surface místa (kroužky jen
    na hladině, mlha po terénu; když chybí a je tu voda, změří se kolem ní sama)."""
    life = Life()
    c = Vector(center) if center is not None else place.player.copy()
    night, dusk = time == "night", time == "dusk"
    near_trees = [at for at in place.trees if (at - c).xy.length < radius]
    place.sway(wind if not night else 0.6 * wind, near=c, radius=radius * 1.5)
    if grass and place.grass is not None:
        life.grass = GrassWind(st, place.grass, strength=wind * (0.6 if night else 1.0))
    if birds and not night:
        life.birds = Birds(st, c, height=15.0 if dusk else 18.0, radius=max(34.0, radius * 1.2), count=5 if dusk else 7,
                           seed=seed)
    if (leaves if leaves is not None else len(near_trees) > 3) and not night:
        life.leaves = vfx.Leaves(st, center=None, extent=(18, 18, 8), count=70 if not dusk else 45,
                                 wind=(0.8 * wind, 0.3 * wind, 0.0), seed=seed)
    if motes:
        # pyl a prach jen v pásu u země (proti obloze vypadá jako šum), světlušky do výšky pasu až hlavy
        low = (c.x, c.y, c.z + 0.9)
        if night:
            life.fireflies = vfx.Motes(st, (c.x, c.y, c.z + 1.1), (radius * 0.6, radius * 0.6, 1.8), 60, "fireflies",
                                       lights=2, seed=seed)
        else:
            life.motes = vfx.Motes(st, low, (radius * 0.5, radius * 0.5, 1.5), 110, "pollen" if not dusk else "dust",
                                   seed=seed)
            if dusk:
                life.fireflies = vfx.Motes(st, low, (radius * 0.5, radius * 0.5, 1.6), 25, "fireflies", seed=seed + 1)
    if clouds and not night:
        life.cloud_shadows = CloudShadows(st, coverage=0.42 if not dusk else 0.3, speed=5.0 * wind, seed=seed)
        life.clouds = SkyClouds(st, colors=("white", "cream") if not dusk else ("peach", "pink", "cream"),
                                shade="mist" if not dusk else "orchid", seed=seed)
    pond = next((o for o in place.objects if o.type == "MESH" and vfx._is_water(o)), None) if water else None
    if pond is not None:
        if surface is None:
            box = [pond.matrix_world @ Vector(corner) for corner in pond.bound_box]
            mid = sum(box, Vector()) / 8.0
            if (mid - c).xy.length < radius + 20.0:
                surface = vfx.Surface(st, (mid.x, mid.y, c.z), min(14.0, max(4.0, max((b - mid).xy.length for b in box))), 0.4)
        life.surface = surface
        life.water = WaterLife(st, pond, c, radius + 20.0, glints=0 if night else 90,
                               glint_color="ice" if night else "white", surface=surface, seed=seed)
    if lamps and place.lamps:
        life.lamps = LampFlicker(st, place.lamps, 0.6, halo=0.9 if night else 0.0)
    if chimneys:
        life.smoke = vfx.Smoke(st, list(chimneys), rate=10.0, size=0.3, wind=(0.7 * wind, 0.25 * wind, 0.0), seed=seed)
    if rays is not None:
        life.rays = vfx.GodRays(st, rays, seed=seed)
    if fog if fog is not None else night:
        life.fog = vfx.GroundFog(st, (c.x, c.y, c.z), (radius * 1.2, radius * 1.2, 0.7), 46, wind=(0.3 * wind, 0.1 * wind, 0.0),
                                 surface=surface if pond is None else None, seed=seed)
    return life

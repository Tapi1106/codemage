"""Nástup Archiváře – Město Funkcí, nádvoří Velké knihovny (aréna boss_r4). Z papíru a knih se složí správce, který vkládá kouzlo do kouzla.

Hráč má pochopit, že Archivářova síla je ve skládání: malý znak vloží do většího a oba do největšího. Tentýž trojitý znak drží učeň
na začátku na jediném listu, aniž ví, co znamená. Slunce zapadá na severozápadě za střechami; zlatá se během filmu změní v rudou,
za řevu stojí za Archivářem obří kotouč a po něm zbude jen modrofialové šero, ve kterém svítí už jen jeho znaky.

   0,0–6,2   BRÁNA: mříž se vytáhne nahoru, učeň přijde hlubokou chodbou z města, projde pod ní a mříž za ním spadne.
   6,2–9,8   PO ŠPIČKÁCH podél sloupců knih vyšších než on; za nimi nízké slunce.
   9,8–13,2  KNIHA: jedna trochu vyčnívá. Vytáhne ji – a sloupec se nakloní.
  13,2–16,2  SHORA: sloupec se kymácí, učeň ho obejme.
  16,2–21,2  VRÁTIT NA MÍSTO: ticho, opatrně zasune knihu zpátky, vydechne. Z vršku se snese jediný list.
  21,2–25,4  ZA LISTEM přes nádvoří; cestou se zvedají další stránky.
  25,4–29,2  UČEŇ ZEPŘEDU: list se k němu snese, natáhne ruku a chytí ho.
  29,2–32,6  PŘES RAMENO: na listu tři znaky v sobě. Všechno ve vzduchu ztuhne, ostrost sklouzne do dvora, knihy se zvednou ze země.
  32,6–38,4  VÍR za zády učně: stránky a knihy se stočí do vysokého víru, setmí se, uvnitř se rozsvítí dvě oči. Ticho. Vír se rozlétne
             a uprostřed se narovná celý Archivář.
  38,4–40,8  NÁJEZD zdola na tvář se svítícíma očima.
  40,8–47,6  ŘEV proti slunci: nádech, paže od sebe, všechny knihy se naráz otevřou a stránky letí do kamery.
  47,6–50,0  UČEŇ v papírové vichřici: kryje se, pak sevře hůl.
  50,0–54,2  KOUZLO V KOUZLU: trojúhelník do čtverce, oba do kruhu. Teprve celek rozsvítí dvůr.
  54,2–56,6  PŘES RAMENO: Archivář se napřáhne a pošle pečeť po učni. Tma přijde dřív než dopad – pokračuje hra.
"""
import math

import bmesh
import bpy
import numpy as np

from film import kit, rigs, vfx
from film.creature import Creature, _line_material
from film.puppet import Actor
from film.timeline import clamp, key, noise, ramp, spline
from film.world import Location
from scenes.boss_two_headed_wolf import Moon, direction, once

V = kit.Vector
TAU = math.tau

META = {
    "id": "boss_archivist", "duration": 56.6, "order": 103,
    "title": {"cs": "Archivář", "en": "The Archivist"},
    "trigger": "boss:archivist",
    "locations": ["boss_r4"],
    "captions": [
        (1.2, 5.2, "Ve Velké knihovně sídlí Archivář.", "The Archivist dwells in the Great Library."),
        (50.1, 53.1, "Malé kouzlo vloží do většího…", "He puts a small spell inside a bigger one…"),
        (53.2, 56.2, "…a to do ještě většího.", "…and that one inside an even bigger one."),
    ],
    "sound": {"music": {"file": "boss_archivist.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.0}},
}

#: Začátky záběrů příchodu a okamžiky gagu s knihou.
GATE, STACKS, PULL, ABOVE, BACK, COME = 0.0, 6.2, 9.8, 13.2, 16.2, 21.2
DROP = 5.0                            # mříž spadne
GRAB, OUT = 11.0, 12.0                # prsty na hřbetu, kniha venku
HUG = 14.0                            # paže kolem sloupce
RETURN, SEATED = 18.0, 18.95           # kniha jede zpátky, dosedne
SLIP = 19.55                          # list sklouzne z vršku sloupce
#: Začátky záběrů od chvíle, kdy se začne projevovat boss.
FACE, SHEET, WHIRL, REVEAL, ROAR, GALE, SEAL, LAST = 25.4, 29.2, 32.6, 38.4, 40.8, 47.6, 50.0, 54.2
CATCH = FACE + 2.5                    # list dosedne do dlaně
HUSH = SHEET + 1.6                    # všechno ve vzduchu ztuhne
TORN = SHEET + 3.05                   # vír vytrhne list z prstů
EYES = WHIRL + 3.1                    # ve víru se rozsvítí oči
BURST = EYES + .95                    # vír se rozlétne
VOICE_IN = 1.55                       # nádech od začátku řevu do nástupu hlasu
VOICE = ROAR + 0.25 + VOICE_IN
FIRST, SECOND, THIRD = SEAL + 0.45, SEAL + 1.1, SEAL + 2.45          # kdy se znaky rozsvítí
CLICK, LOCK = SEAL + 2.05, SEAL + 3.4                                # malý zapadne do středního, oba do velkého
SHOVE = LAST + 1.0                    # pečeť vyrazí
DARK = LAST + 1.9
B = V((10.5, -5.5, 0.0))              # místo Archiváře ve hře
HOLD = V((11.22, -12.06, 1.02))        # dlaň s listem
PILE = V((5.6, -8.0, 0.0))            # sloupec, ze kterého učeň vytáhne knihu
SEAT = B + V((0.05, -2.05, 1.50))     # kde se znaky skládají


# ------------------------------------------------------------------------------------------------------ papír
class Papers:
    """Všechny listy filmu v jedné síti: plují, ztuhnou, stočí se do víru, slepí se do postavy, odlétnou a za řevu tryskají z knih."""

    COUNT, HALF = 430, (0.165, 0.225)
    XS = np.array([-1, -.87, -.62, .62, .87, 1], np.float32)
    YS = np.array([-1, -.9, -.6, -.48, -.2, -.08, .2, .32, .6, .72, .9, 1], np.float32)

    def __init__(self, st) -> None:
        n = self.COUNT
        rng = self.rng = np.random.default_rng(11)
        self.r = rng.random((n, 8))
        self.pos = np.stack((rng.uniform(2, 19, n), rng.uniform(-14.6, -2, n), rng.uniform(.5, 5.6, n)), 1)
        self.lying = self.r[:, 0] < .3                            # tyhle zatím leží na dlažbě
        self.pos[self.lying, 2] = .02 + .02 * self.r[self.lying, 1]
        self.riser = ~self.lying & (self.r[:, 3] < .42)           # tyhle se zvednou, až se učeň vydá za listem
        self.home, self.wake = self.pos[:, 2].copy(), COME + .2 + 3.0 * self.r[:, 2]
        self.pos[self.riser, 2] = .02 + .02 * self.r[self.riser, 1]
        self.vel = np.zeros((n, 3))
        self.normal, self.up = np.tile((0., 0., 1.), (n, 1)), np.tile((0., 1., 0.), (n, 1))
        self.size = np.ones(n)
        self.start = HUSH + 1.15 + 1.5 * self.r[:, 2]             # kdy list nabere vír
        self.next, self.shot = np.zeros(n), GATE
        self.cones, self.near = [], (0.9, 1.7)
        self._mesh(st)
        st.tickers.append(self)

    def _mesh(self, st) -> None:
        nx, ny, n = len(self.XS), len(self.YS), self.COUNT
        quads, tones = [], []
        for side in (0, 1):
            for j in range(ny - 1):
                for i in range(nx - 1):
                    a = side * nx * ny + j * nx + i
                    quad = (a, a + 1, a + nx + 1, a + nx)
                    quads.append(quad if side == 0 else quad[::-1])
                    edge = i in (0, nx - 2) or j in (0, ny - 2)
                    tones.append(0 if edge else 2 if i == 2 and j in (2, 4, 6, 8) else 1)
        quads, tones = np.array(quads), np.array(tones)
        per = 2 * nx * ny
        faces = (quads[None] + (np.arange(n) * per)[:, None, None]).reshape(-1, 4)
        mesh = bpy.data.meshes.new("listy")
        mesh.vertices.add(n * per)
        mesh.loops.add(len(faces) * 4)
        mesh.polygons.add(len(faces))
        mesh.polygons.foreach_set("loop_start", (np.arange(len(faces)) * 4).astype(np.int32))
        mesh.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
        mesh.update(calc_edges=True)
        paper = np.array([kit.col(c) for c in ("cream", "white", "peach", "cream")], np.float32)
        ink = np.array([kit.col("night"), kit.col("night"), kit.col("rust")], np.float32)
        colors = np.where((tones == 1)[None, :, None], paper[np.arange(n) % 4][:, None], ink[tones][None])
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        layer.data.foreach_set("color", np.repeat(colors.reshape(-1, 4), 4, axis=0).astype(np.float32).ravel())
        self.mesh, self.obj = mesh, st.add("listy", mesh, st.toon)
        gx, gy = np.meshgrid(self.XS * self.HALF[0], self.YS * self.HALF[1])
        self.gx, self.gy = gx.ravel()[None, :, None], gy.ravel()[None, :, None]
        self.bend = ((gx / self.HALF[0]) ** 2 - .35).ravel()[None, :, None] * self.HALF[0]

    def reseed(self) -> None:
        """Po střihu rozestaví listy do nového záběru."""
        n, r = self.COUNT, self.rng.random((self.COUNT, 3))
        if self.shot == GALE:
            self.pos = np.stack((8.2 + 6 * r[:, 0], -16.5 + 9 * r[:, 1], .15 + 3.0 * r[:, 2]), 1)
            self.vel = np.tile((0., -6., 0.), (n, 1))
            self.size[:] = 1
        elif self.shot == SEAL:
            a, far = TAU * r[:, 0], 3.1 + 3.4 * r[:, 1]
            self.pos = np.stack((B.x + far * np.cos(a), np.minimum(B.y + far * np.sin(a), -1.4), .4 + 4.6 * r[:, 2]), 1)
            self.lying = self.r[:, 0] < .35
            self.pos[self.lying, :2] = np.stack((2 + 17 * r[:, 0], -2 - 12 * r[:, 1]), 1)[self.lying]
            self.pos[self.lying, 2] = .02 + .02 * self.r[self.lying, 1]
            self.vel[:] = 0

    def orbit(self, t: float, low: float, high: float, speed: float, tight: float = 1.0, pull: float = 1.8):
        """Rychlost, která list vede po kruhu kolem Archiváře."""
        r, rel = self.r, self.pos - np.array(B)
        far = np.maximum(np.hypot(rel[:, 0], rel[:, 1]), .05)
        out = np.stack((rel[:, 0] / far, rel[:, 1] / far, np.zeros(len(far))), 1)
        along = np.stack((-out[:, 1], out[:, 0], np.zeros(len(far))), 1)
        want = (low + (high - low) * r[:, 4]) * tight
        vel = along * (speed * (.7 + .6 * r[:, 5]))[:, None] + out * ((want - far) * pull)[:, None]
        vel[:, 2] = (.4 + 4.4 * r[:, 6] - self.pos[:, 2]) * 1.5 + .5 * np.sin(t * (1 + r[:, 1]) + 9 * r[:, 2])
        return vel

    def launch(self, pick, st, speed: float) -> None:
        """Vystřelí listy z otevřených knih (a zpod roucha) kolem kamery."""
        k = int(pick.sum())
        if not k:
            return
        books = np.array([tuple(b.at) for b in st.books] + [tuple(st.boss.center())] * 3)
        at = books[self.rng.integers(0, len(books), k)] + self.rng.normal(size=(k, 3)) * .16
        cam = np.array(tuple(st.cam.matrix_world.translation))
        a, far = TAU * self.rng.random(k), 1.0 + 3.2 * self.rng.random(k)
        right, up, _ = (np.array(tuple(x)) for x in st.camera_axes())
        way = cam + right * (np.cos(a) * far * 1.5)[:, None] + up * (np.abs(np.sin(a)) * far - .2)[:, None] - at
        way /= np.linalg.norm(way, axis=1, keepdims=True)
        self.pos[pick], self.vel[pick], self.size[pick] = at, way * (speed * (.75 + .5 * self.rng.random(k)))[:, None], .25

    def move(self, st, t: float, dt: float) -> None:
        n, r = self.COUNT, self.r
        shot = shot_of(t)
        if shot != self.shot:
            self.shot = shot
            self.reseed()
        spin = t * (.5 + 1.1 * r[:, 1]) + TAU * r[:, 2]           # každý se převaluje po svém
        normal = np.stack((np.cos(spin), np.sin(spin * .8 + 5 * r[:, 3]), .5 * np.sin(spin * 1.3) + .2), 1)
        up, turn = np.stack((np.sin(spin * .6), np.zeros(n), np.cos(spin * .6)), 1), np.full(n, 3.0)
        sway = np.stack((np.sin(t * 1.1 + 9 * r[:, 1]), np.cos(t * .9 + 9 * r[:, 2]), np.sin(t * 1.4 + 9 * r[:, 3])), 1)
        want, gain = np.zeros((n, 3)), np.full(n, 2.5)
        rest = (self.lying & ((t < self.start) | (t >= SEAL))) | (self.riser & (t < self.wake))
        if t < BURST:
            want = np.array((-.32, .12, 0)) + sway * (.22, .18, .16)                     # volně plují
            want[self.riser, 2] += np.clip((self.home - self.pos[:, 2]) * 1.4, 0, 1.9)[self.riser]
            still, go = (t > HUSH) & (t < self.start), t >= self.start
            want[still], gain[still], turn[still] = 0, 9, .15
            whirl = self.orbit(t, 1.7, 2.6, 2.0 + 4.5 * ramp(t, HUSH + 1, WHIRL + 2.0), (1.5 - .5 * ramp(t, WHIRL - .4, WHIRL + 1.4)) * (.68 + .17 * self.pos[:, 2]), 1.8 + 4 * ramp(t, WHIRL - .4, WHIRL + 1.4))
            want[go], gain[go] = whirl[go], 3.0 + 6 * ramp(t, WHIRL - .4, WHIRL + 1.4)
        elif t < VOICE:
            if once(st, "rozlet", t, BURST):                      # vír se roztrhne na všechny strany
                out = self.pos - np.array((B.x, B.y, 1.2))
                self.vel = out / np.linalg.norm(out, axis=1, keepdims=True) * (8 + 6 * r[:, 1])[:, None]
            deep = ramp(t, ROAR + .5, VOICE - .1)                 # při nádechu si je přitáhne
            want, gain[:] = self.orbit(t, 3.2, 5.2, 1.5 + 3.5 * deep, 1 - .35 * deep), .35 + 1.05 * ramp(t, BURST + .4, REVEAL) + 2 * deep
        elif VOICE <= t < GALE:
            if once(st, "vybuch", t, VOICE):                      # část vyrazí hned, ostatní rozrazí hlas a knihy je pak chrlí postupně
                self.next = np.where(r[:, 7] < .4, VOICE, VOICE + .3 + 3.9 * r[:, 6])
                out = self.pos - np.array((B.x, B.y, 1.5))
                self.vel = out / np.linalg.norm(out, axis=1, keepdims=True) * (5 + 4 * r[:, 1])[:, None]
            due = (self.next <= t) & (self.next > 0)
            again = self.next + 1.7 + .5 * r[:, 1]
            self.launch(due, st, 10.5)
            self.next = np.where(due, np.where(again < VOICE + 4.3, again, 0), self.next)
            want, gain[:] = self.vel * .97 + sway * .8 + np.array((0, 0, .1)), 2.0
            self.size = np.minimum(1, self.size + dt * 5)
        elif GALE <= t < SEAL:
            want = np.array((.3, -7.0 + 4.6 * ramp(t, GALE + .8, SEAL), .15)) + sway * (1.2, .8, .9)
            self.pos[:, 1] = np.where(self.pos[:, 1] < -16.5, self.pos[:, 1] + 9.3, self.pos[:, 1])
        elif t >= SEAL:
            push = 5.0 * ramp(t, LOCK, LOCK + .08) * (1 - ramp(t, LOCK + .1, LOCK + .6))
            want, gain[:] = self.orbit(t, 3.4 + push, 6.4 + push, 1.0 + 2.0 * ramp(t, LOCK, LOCK + .6)), 1.8 + push
        free = ~rest
        self.vel[free] += ((want - self.vel) * np.minimum(1, gain * dt)[:, None])[free]
        self.pos[free] += self.vel[free] * dt
        if t < HUSH:
            self.pos[:, 0] = np.where(self.pos[:, 0] < 1.5, 19.5, self.pos[:, 0])
        if not VOICE <= t < SEAL:                                 # zdi dvora
            self.pos[:, 0] = np.clip(self.pos[:, 0], 1.3, 19.7)
            self.pos[:, 1] = np.minimum(self.pos[:, 1], -1.3)
        self.pos[:, 2] = np.maximum(self.pos[:, 2], .02)
        normal[rest], turn[rest] = (0, 0, 1), 9
        up[rest] = np.stack((np.cos(9 * r[:, 1]), np.sin(9 * r[:, 1]), np.zeros(n)), 1)[rest]
        w = np.minimum(1, turn * dt)[:, None]
        self.normal += (normal - self.normal) * w
        self.up += (up - self.up) * w

    def script(self, i: int, at, normal, up) -> None:
        """List vedený scénou (ten, který učeň chytí)."""
        self.pos[i], self.normal[i], self.up[i], self.vel[i] = tuple(at), tuple(normal), tuple(up), 0

    def tick(self, st) -> None:
        cam = np.array(tuple(st.cam.matrix_world.translation))
        ray = self.pos - cam
        far = np.maximum(np.linalg.norm(ray, axis=1), 1e-3)
        shown = np.clip((far - self.near[0]) / (self.near[1] - self.near[0]), 0, 1)
        for point, radius in self.cones:                          # mezi kamerou a tváří nesmí být papír
            goal = np.array(tuple(point)) - cam
            deep = np.linalg.norm(goal)
            off = np.degrees(np.arccos(np.clip(ray @ goal / far / deep, -1, 1)))
            shown = np.where(far < deep, shown * np.clip((off - radius) / (radius * .45), 0, 1), shown)
        if st.time < WHIRL:                                       # na začátku jich pluje méně, ať je vidět dvůr a slunce
            shown = np.where(self.lying | self.riser, shown, 0)
        if st.time < TORN:
            shown[0] = 1
        nn = self.normal / np.maximum(np.linalg.norm(self.normal, axis=1, keepdims=True), 1e-6)
        v = self.up - nn * (self.up * nn).sum(1, keepdims=True)
        v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
        u = np.cross(v, nn)
        size = (shown * self.size)[:, None, None]
        curl = (.32 * np.sin(st.time * (2 + 2 * self.r[:, 1]) + 9 * self.r[:, 2]) * (self.pos[:, 2] > .1) + .12)
        if st.time < TORN:
            curl[0] *= .3
        flat = u[:, None] * self.gx + v[:, None] * self.gy + nn[:, None] * self.bend * curl[:, None, None]
        base = self.pos[:, None] + flat * size
        thick = nn[:, None] * (.0035 * size)
        self.mesh.vertices.foreach_set("co", np.stack((base + thick, base - thick), 1).astype(np.float32).ravel())
        self.mesh.update()


class Storm(Papers):
    """Hustý vír stránek, ze kterého Archivář vystoupí: od WHIRL se stáčí a roste do výšky, v BURST se rozlétne na všechny strany."""

    COUNT = 760

    def __init__(self, st) -> None:
        super().__init__(st)
        r = self.r
        self.lying[:] = self.riser[:] = False
        self.join = WHIRL - 1.2 + 2.0 * r[:, 7]                   # kdy se list přidá
        self.angle, self.size[:] = TAU * r[:, 0], 0
        self.high = r[:, 2] ** .85

    def move(self, st, t: float, dt: float) -> None:
        if not WHIRL - .2 <= t < REVEAL:
            self.size[:] = 0
            return
        r, n = self.r, self.COUNT
        tumble = t * (1 + 2 * r[:, 1]) + TAU * r[:, 3]
        if t < BURST:
            into = np.clip((t - self.join) / 1.5, 0, 1)
            into = into * into * (3 - 2 * into)
            self.angle += (1.6 + 3.2 * ramp(t, WHIRL, EYES - .4)) * (.75 + .5 * r[:, 4]) * dt
            tall = 1.5 + 3.7 * ramp(t, WHIRL, EYES - .5)          # vír se zvedá vysoko nad učně
            z = .12 + self.high * tall * into + .10 * np.sin(t * 2 + 9 * r[:, 5])
            far = (1.22 + .40 * z) * (.92 + .28 * r[:, 6]) + 3.4 * (1 - into)
            out = np.stack((np.cos(self.angle), np.sin(self.angle), np.zeros(n)), 1)
            at = np.array((B.x, B.y, 0.)) + out * far[:, None]
            at[:, 1], at[:, 2] = np.minimum(at[:, 1], -2.4), z
            self.vel, self.pos, self.size = (at - self.pos) / dt, at, 1.18 * into
            self.normal = out + .38 * np.stack((np.sin(tumble), np.cos(tumble * .8), np.sin(tumble * 1.3)), 1)
            self.up = np.stack((.35 * np.sin(tumble * .6), .35 * np.cos(tumble * .5), np.ones(n)), 1)
            return
        if once(st, "roztrzeni", t, BURST):
            out = self.pos - np.array((B.x, B.y, 1.0))
            out /= np.linalg.norm(out, axis=1, keepdims=True)
            self.vel = .25 * self.vel + out * (8.5 + 7 * r[:, 1])[:, None] + np.array((0, 0, 1.0))
        self.vel *= math.exp(-1.15 * dt)
        self.vel[:, 2] -= 4.0 * dt
        self.pos += self.vel * dt
        ground = self.pos[:, 2] < .03
        self.pos[ground, 2], self.vel[ground] = .03, 0
        self.normal += (np.stack((np.cos(3 * tumble), np.sin(2.4 * tumble), np.sin(2 * tumble)), 1) - self.normal) * min(1, 5 * dt)
        self.normal[ground], self.up[ground] = (0, 0, 1), (.3, 1, 0)

    def tick(self, st) -> None:
        self.obj.hide_render = not self.size.any()
        if not self.obj.hide_render:
            super().tick(st)


# ------------------------------------------------------------------------------------------------------ knihy
def blocks(name: str, boxes, grow: float = 0.0):
    """Síť z kvádrů [(od, do, barva)]; grow > 0 = obrysová linka (větší a obrácená)."""
    verts, faces, colors = [], [], []
    for low, high, color in boxes:
        lo, hi = [a - grow for a in low], [b + grow for b in high]
        k = len(verts)
        verts += [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
        for face in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
            faces.append(tuple(k + i for i in (face if grow == 0 else face[::-1])))
            colors.append(kit.col(color))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    layer.data.foreach_set("color", np.repeat(np.array(colors, np.float32), 4, axis=0).ravel())
    return mesh


class Tome:
    """Velká kniha z týchž kvádrů, jaké krouží kolem Archiváře. open 0..1; zavřená má hřbet dole a ořízku nahoru (+z)."""

    def __init__(self, st, color: str, edge: str, size: float = 1.0) -> None:
        self.open, self.at, self.turn, self.size, self.halves = 0.0, V((0, 0, 0)), kit.Matrix.Identity(3), size, []
        for s in (-1, 1):
            def box(x0, x1, y0, y1, z0, z1, c):
                return (min(x0 * s, x1 * s), y0, z0), (max(x0 * s, x1 * s), y1, z1), c
            cover, pages = box(0, .44, -.33, .33, -.05, 0, color), box(.01, .40, -.29, .29, 0, .055, "white")
            shape = [cover, pages, box(.12, .32, -.1, .1, -.056, -.05, "gold"), box(0, .05, -.33, .33, -.06, -.05, edge)]
            shape += [box(.07, .33, y - .012, y + .012, .055, .058, "ash") for y in (-.18, -.09, 0, .09, .18)]
            obj = st.add("kniha", blocks("kniha", shape), st.toon)
            line = st.add("kniha_linka", blocks("kniha_linka", [cover, pages], .016), _line_material(), shadow=False)
            self.halves.append((s, obj, line))
        st.tickers.append(self)

    def tick(self, st) -> None:
        base = kit.Matrix.Translation(self.at) @ self.turn.to_4x4() @ kit.Matrix.Scale(self.size, 4)
        for s, obj, line in self.halves:
            obj.matrix_world = line.matrix_world = base @ kit.Matrix.Rotation(math.radians(-s * 88 * (1 - self.open)), 4, "Y")


def facing(way, up=(0, 0, 1), roll: float = 0.0):
    """Natočení, jehož +z míří směrem way a +y co nejvíc nahoru."""
    z = V(way).normalized()
    x = V(up).cross(z).normalized()
    return kit.Matrix((x, z.cross(x), z)).transposed() @ kit.Matrix.Rotation(math.radians(roll), 3, "Z")


def volume(st, w: float, d: float, h: float, color: str, edge: str):
    """Ležící kniha (střed dole, hřbet k +x) a její linka."""
    x, y = w / 2, d / 2
    shape = [((-x, -y, 0), (x, y, .026), color), ((-x, -y, h - .026), (x, y, h), color), ((x - .03, -y, .02), (x, y, h - .02), color),
             ((-x + .03, -y + .025, .026), (x - .03, y - .025, h - .026), "peach"), ((x - .01, -y * .55, h * .3), (x + .004, y * .55, h * .7), edge), ((-.05, -.07, h - .01), (.05, .07, h + .003), edge)]
    return (st.add("svazek", blocks("svazek", shape), st.toon),
            st.add("svazek_linka", blocks("svazek_linka", [((-x, -y, 0), (x, y, h), color)], .011), _line_material(), shadow=False))


SHADES = [("red", "gold"), ("denim", "ash"), ("leaf", "gold"), ("violet", "peach"), ("wine", "gold"), ("navy", "ash"), ("moss", "cream"), ("rust", "gold")]


def pile(st, x: float, y: float, height: float, seed: int, width: float = .62) -> None:
    """Nehybný sloupec knih."""
    rng, z, n = np.random.default_rng(seed), 0.0, int(seed)
    while z < height:
        h, n = rng.uniform(.13, .21), n + int(rng.integers(1, 4))
        at = kit.Matrix.Translation((x + rng.uniform(-.03, .03), y + rng.uniform(-.03, .03), z))
        for obj in volume(st, width * rng.uniform(.85, 1.05), .5 * rng.uniform(.88, 1.08), h, *SHADES[n % len(SHADES)]):
            obj.matrix_world = at @ kit.Matrix.Rotation(rng.uniform(-.22, .22), 4, "Z")
        z += h + .004


class Pile:
    """Sloupec, který se zakymácí. V jedné vrstvě leží dvě úzké knihy vedle sebe; když učeň přední vytáhne, zbytek nad ní se převáží k němu."""

    GAP = 5                                                       # kolikátá vrstva je ta se dvěma knihami

    def __init__(self, st) -> None:
        rng, z, self.layers = np.random.default_rng(5), 0.0, []
        for i in range(16):
            h = .15 if i == self.GAP else rng.uniform(.14, .2)
            if i == self.GAP:
                self.low, self.top = z, z + h
                self.layers.append((volume(st, .27, .47, h, "navy", "ash"), V((-.145, 0, z)), 0.0, None))
                self.book = volume(st, .28, .46, h - .008, "red", "gold")
            else:
                spin, up = rng.uniform(-.10, .10), None if i < self.GAP else (i - self.GAP) / 10
                shift = V((rng.uniform(-.02, .02), rng.uniform(-.02, .02), z))
                self.layers.append((volume(st, .57, .5 * rng.uniform(.92, 1.04), h, *SHADES[(i * 3 + 1) % 8]), shift, spin, up))
            z += h + .004
        self.height, self.lean, self.side, self.held = z, 0.0, 0.0, kit.Matrix.Identity(4)
        st.tickers.append(self)

    def tilt(self, up: float):
        """Matice vrstvy nad mezerou; up 0..1 = jak vysoko (nahoře se ohne víc)."""
        k, pivot = .8 + .5 * up, PILE + V((0, 0, self.top))
        turn = kit.Matrix.Rotation(math.radians(self.lean * k), 4, "Y") @ kit.Matrix.Rotation(math.radians(self.side * k), 4, "X")
        return kit.Matrix.Translation(pivot) @ turn @ kit.Matrix.Translation(-pivot)

    def carried(self, x: float, y: float, z: float):
        """Bod na sloupci (posun od jeho osy, výška), který se kývá s ním."""
        return self.tilt(clamp((z - self.top) / (self.height - self.top))) @ (PILE + V((x, y, z)))

    def rest(self, out: float, up: float = 0.0, side: float = 0.0):
        return kit.Matrix.Translation(PILE + V((.145 + out, side, self.low + .004 + up)))

    def tick(self, st) -> None:
        for objs, shift, spin, up in self.layers:
            m = kit.Matrix.Translation(PILE + shift) @ kit.Matrix.Rotation(spin, 4, "Z")
            for obj in objs:
                obj.matrix_world = m if up is None else self.tilt(up) @ m
        for obj in self.book:
            obj.matrix_world = self.held


def open_gate(place):
    """Průchozí brána: vyjme padací mříž do vlastního objektu a odstraní zeď, která ve hře stojí hned za otvorem."""
    world = next(o for o in place.objects if o.type == "MESH" and o.name.startswith("FILMWORLD"))
    grille = world.copy()
    grille.data = world.data.copy()
    for collection in world.users_collection:
        collection.objects.link(grille)
    m, mesh = np.array(world.matrix_world), world.data
    co = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]

    def within(low, high):
        return np.all((co > low) & (co < high), axis=1)
    bars = within((9.85, -1.85, .3), (11.15, -1.74, 2.45)) & ((abs(co[:, 1] + 1.83) < .006) | (abs(co[:, 1] + 1.76) < .006))
    wall = within((8.98, -2.07, -.01), (12.03, .11, 3.1)) | (within((8.98, -2.11, -.01), (12.03, -.88, .24)))
    for obj, grid in ((world, False), (grille, True)):
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        doomed = []
        for f in bm.faces:
            ids = [v.index for v in f.verts]
            keep = grid if bars[ids].all() else not grid and not (wall[ids].all() and co[ids, 2].max() > .005)
            if not keep:
                doomed.append(f)
        bmesh.ops.delete(bm, geom=doomed, context="FACES")
        bm.to_mesh(obj.data)
        bm.free()
    return grille


class Grille:
    """Padací mříž: zvednutá zajede do překladu, spadlá dosedne až na dlažbu."""

    TOP = 3.3                                                     # výš už je jen v překladu, tam není vidět

    def __init__(self, obj) -> None:
        self.obj, self.m = obj, np.array(obj.matrix_world)
        co = np.empty(len(obj.data.vertices) * 3)
        obj.data.vertices.foreach_get("co", co)
        self.co = co.reshape(-1, 3) @ self.m[:3, :3].T + self.m[:3, 3]
        self.co[self.co[:, 2] < .4, 2] -= .34                     # ve hře visí nad zemí, tady má tyče až dolů
        self.back = np.linalg.inv(self.m)

    def lift(self, up: float) -> None:
        co = self.co.copy()
        co[:, 2] = np.minimum(co[:, 2] + up, self.TOP)
        self.obj.data.vertices.foreach_set("co", (co @ self.back[:3, :3].T + self.back[:3, 3]).astype(np.float32).ravel())
        self.obj.data.update()


def passage(st) -> None:
    """Chodba za branou: tmavé kamenné stěny s klenebními pásy, na konci večerní město."""
    band = (.17, .14, .20)
    end, stone, dark, floor = 4.4, (.060, .050, .085), (.030, .025, .050), (.115, .098, .15)
    boxes = [((9.2, -.92, -.05), (9.8, end, 2.7), stone), ((11.2, -.92, -.05), (11.8, end, 2.7), stone), ((9.2, -.92, 2.42), (11.8, end, 2.8), dark),
             ((9.2, -.02, -.06), (11.8, end + 5, .004), floor)]
    for y in (.2, 1.6, 3.0, end - .16):                           # pásy, podle kterých je poznat hloubka
        boxes += [((9.8, y, 0), (9.9, y + .22, 2.42), band), ((11.1, y, 0), (11.2, y + .22, 2.42), band), ((9.8, y, 2.28), (11.2, y + .22, 2.42), band)]
    boxes += [((9.8, y, .004), (11.2, y + .03, .008), dark) for y in np.arange(-.9, end + 5, .7)]
    st.add("chodba", blocks("chodba", boxes), st.toon)
    st.outside = []                                               # co je chodbou vidět: jas večerního nebe a stín domu; jen v prvním záběru
    for (x, y, z), (w, h), color in (((10.5, 6.2, 0), (9, 1.0), (.95, .50, .20)), ((10.5, 6.3, 0), (9, 1.9), (.80, .37, .17)), ((10.5, 6.4, 0), (9, 5), (.55, .24, .18)),
                                     ((12.1, 6.1, 0), (1.9, 1.35), (.24, .12, .13))):
        mesh = bpy.data.meshes.new("vecer")
        mesh.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)])
        mat = bpy.data.materials.new("Vecer")
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
        glow, out = mat.node_tree.nodes.new("ShaderNodeEmission"), mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(glow.outputs[0], out.inputs["Surface"])
        glow.inputs["Color"].default_value = (*color, 1)
        st.outside.append(st.add("vecer", mesh, mat, (x, y, z), shadow=False))


#: Kde knihy leží, než je vír zvedne: (x, y, natočení), a jejich barvy.
LAIN = [(8.9, -8.6, 20), (12.6, -9.9, 130), (13.3, -6.9, 75), (7.2, -10.6, 160), (9.2, -4.2, 40), (14.6, -11.3, 10), (13.6, -4.4, 100),
        (11.7, -3.6, 170), (11.9, -8.1, 60)]
BOUND = [("red", "wine"), ("denim", "navy"), ("leaf", "moss"), ("violet", "plum"), ("red", "wine"), ("leaf", "moss"), ("violet", "plum"),
         ("denim", "navy"), ("red", "wine")]


def shelve(st, t: float) -> None:
    """Knihy: leží na dlažbě → zvednou se a obletí dvůr → stojí ve vějíři za Archivářem; na řev se naráz otevřou."""
    yaw = math.radians(st.boss.facing if t >= WHIRL else -90)
    front, side = V((math.cos(yaw), math.sin(yaw), 0)), V((-math.sin(yaw), math.cos(yaw), 0))
    for i, book in enumerate(st.books):
        x, y, turn = LAIN[i]
        rise = HUSH + .75 + .1 * i
        w = ramp(t, BURST, BURST + .95 + .03 * i, "out")
        phi = math.radians(-9 + 198 * i / (len(LAIN) - 1)) + .05 * math.sin(t * .7 + i)
        spread = 1.22 if t < ROAR else 1 + .10 * ramp(t, VOICE, VOICE + .2, "out") * (1 - ramp(t, VOICE + 5, VOICE + 6.5))
        fan = (V((st.boss.pos.x, st.boss.pos.y, 0)) - front * .55 + side * (math.cos(phi) * 2.75 * spread)
               + V((0, 0, 2.15 + math.sin(phi) * 2.45 * spread + .06 * math.sin(t * 1.5 + 1.7 * i))))
        lift = V((x, y, .06 + 1.1 * ramp(t, rise, rise + 1.0, "out") + .04 * math.sin(t * 2 + i) * ramp(t, rise, rise + 1)))
        # do víru: krouží stále rychleji kolem středu, v BURST se rozletí do vějíře
        g, s = ramp(t, rise + .3, WHIRL + 1.9), max(0.0, min(t, BURST) - rise - .3)
        a = math.atan2(y - B.y, x - B.x) + .62 * s * s
        far = math.hypot(x - B.x, y - B.y) * (1 - g) + (2.15 + .12 * (i % 3) + .12 * i) * g
        spot = V((B.x + math.cos(a) * far, min(B.y + math.sin(a) * far, -2.6), lift.z + ((.5 + .33 * i if i < 5 else 2.35 + .5 * i) - lift.z) * g))      # ve výšce očí žádná neletí
        away = spot - V((B.x, B.y, spot.z))
        book.at = spot.lerp(fan, w) + away.normalized() * (1.5 * math.sin(math.pi * w)) if w < 1 else fan
        snap = key(t, [(VOICE - .04, 0), (VOICE + .13, 1.1, "out"), (VOICE + .4, .94), (VOICE + 5.6, .94), (VOICE + 6.8, .55)])
        book.open = clamp(snap + .06 * math.sin(t * 13 + i) * clamp(snap) * (t < GALE), 0, 1.12)
        way = math.radians(turn)
        lie = facing((math.cos(way), math.sin(way), 0), (-math.sin(way), math.cos(way), 0))
        shut = facing(front + side * (.9 if math.cos(phi) > 0 else -.9), roll=10 * math.sin(i * 2.1 + t * .6))
        wide = facing(front + V((0, 0, -.12)) - side * .25 * math.cos(phi), roll=-22 * math.cos(phi) + 4 * math.sin(t + i))
        q = lie.to_quaternion().slerp(shut.to_quaternion(), ramp(t, rise, rise + 1.6))
        if w < 1:
            q = kit.Matrix.Rotation((a - math.atan2(y - B.y, x - B.x)) * (1 - w), 3, "Z").to_quaternion() @ q
        book.turn = q.slerp(wide.to_quaternion(), clamp(snap)).to_matrix()


# ------------------------------------------------------------------------------------------------------ znaky
class Sign:
    """Svítící znak: pevný hranatý rámeček (n-úhelník) s tmavou linkou. at, turn, size, color a power se nastavují každý snímek."""

    def __init__(self, st, corners: int, radius: float, width: float, color: str, turn: float = 0.0, ticks: int = 0) -> None:
        self.at, self.turn, self.size, self.power, self.color = V((0, 0, 0)), kit.Matrix.Identity(3), 0.0, 1.0, color
        self.objs = []
        for kind, grow, back in (("svit", 0.0, 0.0), ("linka", width * .34, -.02)):
            verts, faces = [], []
            half, bis = width / 2 + grow, 1 / math.cos(math.pi / corners)
            for k in range(corners):
                a = turn + k * TAU / corners
                verts += [(far * math.cos(a), far * math.sin(a), back) for far in (radius - half * bis, radius + half * bis)]
            for k in range(corners):
                i, j = 2 * k, 2 * ((k + 1) % corners)
                faces.append((i, i + 1, j + 1, j))
            for k in range(ticks):
                a, n = turn + (k + .5) * TAU / ticks, len(verts)
                c, s = math.cos(a), math.sin(a)
                verts += [(far * c - s * wide * half, far * s + c * wide * half, back) for far, wide in
                          ((radius + width * .4, -1), (radius + width * 2.4 + grow, -1), (radius + width * 2.4 + grow, 1), (radius + width * .4, 1))]
                faces.append((n, n + 1, n + 2, n + 3))
            mesh = bpy.data.meshes.new(kind)
            mesh.from_pydata(verts, [], faces)
            mat = bpy.data.materials.new("Znak_" + kind)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            nodes.clear()
            glow, out = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeOutputMaterial")
            mat.node_tree.links.new(glow.outputs[0], out.inputs["Surface"])
            glow.inputs["Color"].default_value = (.01, .007, .02, 1)
            self.objs.append((st.add(kind, mesh, mat, shadow=False), glow))
        st.tickers.append(self)

    def tick(self, st) -> None:
        m = kit.Matrix.Translation(self.at) @ self.turn.to_4x4() @ kit.Matrix.Scale(max(self.size, 1e-4), 4)
        for obj, _ in self.objs:
            obj.matrix_world, obj.hide_render = m, self.size <= 1e-3
        r, g, b = (kit.col(self.color) if isinstance(self.color, str) else self.color)[:3]
        self.objs[0][1].inputs["Color"].default_value = (r * self.power, g * self.power, b * self.power, 1)


def trio(st, k: float = 1.0) -> list:
    return [Sign(st, 3, .24 * k, .062 * k, "yellow", math.pi / 2), Sign(st, 4, .50 * k, .070 * k, "cyan", math.pi / 4),
            Sign(st, 12, .80 * k, .082 * k, "pink", math.pi / 12, ticks=4)]


# ------------------------------------------------------------------------------------------------------ pohyby Archiváře
#: Řev: schoulí se kolem svitku, pak paže od sebe a dvě vlny hlasu; svitek mezitím visí ve vzduchu.
ROARING = rigs.act(7.4, {
    "shift_u": [(0, 0), (1.2, -9), (1.55, 14, "in2"), (1.8, 10, "out"), (2.6, 13), (3.7, 5), (4.2, 15), (5.4, 11), (7.4, 0)],
    "shift_f": [(0, 0), (1.2, -6), (1.55, 8, "in2"), (2.6, 5), (3.7, 1), (4.2, 8), (5.6, 4), (7.4, 0)],
    "lean": [(0, 0), (1.2, 17), (1.55, -12, "in2"), (1.8, -8, "out"), (2.6, -11), (3.7, -3), (4.2, -13), (5.5, -8), (7.4, 0)],
    "held_free": [(0, 0), (1.1, .7), (1.5, 1), (5.9, 1), (7.0, 0)],
    "held_up": [(0, 0), (1.2, -3), (1.55, 3, "in2"), (4.2, 5), (5.8, 3), (7.0, 0)],
    "held_fwd": [(0, 0), (1.2, -2), (1.55, 9, "in2"), (4.2, 11), (5.8, 7), (7.0, 0)],
    "arm_raise": [(0, 0), (1.2, -8), (1.55, 78, "in2"), (1.75, 64, "out"), (2.6, 72), (3.7, 56), (4.2, 82), (5.4, 66), (7.0, 0)],
    "arm_swing": [(0, 0), (1.2, 16), (1.55, 6, "in2"), (2.6, 12), (4.2, 4), (5.4, 10), (7.0, 0)],
    "elbow": [(0, 0), (1.2, 24), (1.55, -14, "in2"), (5.4, -8), (7.0, 0)],
    "elbow_open": [(0, 0), (1.2, -10), (1.55, 88, "in2"), (2.6, 78), (3.7, 66), (4.2, 90), (5.4, 74), (7.0, 0)],
    "head_pitch": [(0, 0), (1.2, 26), (1.55, -18, "in2"), (1.8, -12, "out"), (2.6, -17), (3.7, -5), (4.2, -20), (5.4, -12), (7.4, 0)],
    "head_yaw": [(0, 0), (1.8, 0), (2.8, 7), (3.7, -3), (4.8, -8), (6.0, 0)],
    "flare": [(0, 0), (1.2, -.4), (1.55, 1.2, "in2"), (2.6, .85), (3.7, .5), (4.2, 1.2), (5.4, .8), (7.4, 0)],
    "scatter": [(0, 0), (1.2, -.4), (1.55, .7, "in2"), (3.7, .5), (4.2, .8), (5.6, .5), (7.4, 0)],
    "glow": [(0, 0), (1.2, -.6), (1.55, 2.0, "in2"), (3.7, 1.1), (4.2, 2.2), (5.6, 1.2), (7.4, 0)],
    "tremble": [(0, 0), (1.5, 0), (1.65, .8, "out"), (3.6, .35), (4.2, .8), (5.4, .4), (6.0, 0)],
}, [(VOICE_IN, "roar", "head", 1.0)])

#: Vztyčení: ve víru se choulí, a jak se stránky rozlétnou, narovná se do plné výšky a rozpřáhne ruce.
HUNCH = 1.6                           # jak dlouho před roztržením víru akce začíná
RISING = rigs.act(HUNCH + 2.3, {name: [(0, 0), (.4, keys[0][1])] + [(HUNCH + at, *rest) for at, *rest in keys] for name, keys in {
    "squash": [(0, .30), (.62, -.05, "inout"), (1.1, 0)], "shift_u": [(0, 0), (.62, 8, "inout"), (1.4, 4), (2.3, 0)],
    "lean": [(0, 12), (.62, -9, "inout"), (1.3, -5), (2.3, 0)], "head_pitch": [(0, 14), (.62, -10, "inout"), (1.2, 2), (2.3, 0)],
    "arm_raise": [(0, -6), (.5, 50, "inout"), (1.2, 40), (2.3, 0)], "elbow_open": [(0, 0), (.5, 58, "inout"), (1.2, 44), (2.3, 0)],
    "held_free": [(0, .5), (.35, 1), (1.4, 1), (2.2, 0)], "held_up": [(0, 0), (.6, 3), (2.2, 0)],
    "flare": [(0, -.4), (.4, 1.3, "inout"), (1.3, .5), (2.3, 0)], "scatter": [(0, 0), (.4, .6), (2.3, 0)],
    "glow": [(0, 0), (.3, 1.3, "out"), (1.2, .5), (2.3, 0)],
}.items()}, stagger=0.0)

#: Skládání: jednou rukou nabídne malý znak, zasune ho do středního, oba vloží do velkého a rozevře dlaně kolem hotové pečeti.
LEAD = .8                             # o kolik dřív, ještě za zády kamery, svitek pustí a ruce se připraví
NESTING = rigs.act(4.6 + LEAD, {name: [(0, 0)] + [(at + LEAD, *rest) for at, *rest in keys] for name, keys in {
    "held_free": [(0, 1), (4.6, 1)], "held_up": [(0, -8), (4.6, -10)], "held_fwd": [(0, -6), (4.6, -6)],
    "arm_raise#1": [(0, 6), (.5, 40), (1.5, 44), (2.0, 14, "in2"), (2.6, 18), (3.35, 12, "in2"), (3.8, 52, "out"), (4.6, 46)],
    "arm_swing#1": [(0, 10), (.5, 34), (1.5, 30), (2.0, 62, "in2"), (2.6, 48), (3.35, 66, "in2"), (3.8, 40, "out"), (4.6, 44)],
    "elbow_open#1": [(0, 0), (.5, 40), (1.5, 44), (2.0, 4, "in2"), (2.6, 14), (3.35, 0, "in2"), (3.8, 46, "out"), (4.6, 40)],
    "arm_raise#-1": [(0, 4), (.9, 16), (2.0, 14), (2.6, 34), (3.35, 12, "in2"), (3.8, 52, "out"), (4.6, 46)],
    "arm_swing#-1": [(0, 8), (.9, 42), (2.0, 50), (2.6, 36), (3.35, 66, "in2"), (3.8, 40, "out"), (4.6, 44)],
    "elbow_open#-1": [(0, 0), (.9, 12), (2.0, 10), (2.6, 34), (3.35, 0, "in2"), (3.8, 46, "out"), (4.6, 40)],
    "lean": [(0, 0), (1.5, -3), (2.0, 5, "in2"), (2.6, -2), (3.35, 8, "in2"), (3.8, -8, "out"), (4.6, -6)],
    "head_pitch": [(0, 0), (.8, 8), (2.0, 11), (3.3, 9), (3.8, -8), (4.6, -4)],
    "head_roll": [(0, 0), (.6, 5), (1.6, 6), (2.6, -5), (3.4, 0)],
    "shift_u": [(0, 0), (1.5, 2), (2.0, -2, "in2"), (3.0, 2), (3.35, -3, "in2"), (3.8, 9, "out"), (4.6, 8)],
    "glow": [(0, 0), (2.0, .2), (2.1, 1.0, "out"), (2.7, .3), (3.4, .4), (3.5, 1.8, "out"), (4.6, 1.0)],
    "flare": [(0, 0), (3.35, 0), (3.7, .9, "out"), (4.6, .5)],
}.items()}, stagger=0.0)

#: Výpad: stáhne pečeť k hrudi, zakloní se a vrazí ji oběma dlaněmi před sebe.
HURLING = rigs.act(2.4, {
    "held_free": [(0, 1), (2.4, 1)], "held_up": [(0, -10), (2.4, -12)], "held_fwd": [(0, -6), (2.4, -8)],
    "arm_raise": [(0, 46), (.75, 58), (1.0, 60, "linear"), (1.22, 14, "in2"), (2.4, 10)],
    "arm_swing": [(0, 44), (.75, 18), (1.0, 14, "linear"), (1.22, 86, "in2"), (2.4, 84)],
    "elbow_open": [(0, 40), (.75, 58), (1.22, 4, "in2"), (2.4, 0)],
    "elbow": [(0, 0), (.75, 26), (1.22, -10, "in2"), (2.4, -10)],
    "lean": [(0, -6), (.8, -15), (1.0, -16, "linear"), (1.28, 17, "inout"), (2.4, 16)],
    "shift_f": [(0, 0), (.8, -14), (1.0, -15, "linear"), (1.34, 22, "inout"), (2.4, 32)],
    "shift_u": [(0, 8), (.8, 13), (1.34, 3, "inout"), (2.4, 2)],
    "head_pitch": [(0, -4), (.8, -12), (1.22, 12, "in2"), (2.4, 8)],
    "flare": [(0, .5), (.8, .8), (1.22, 1.3, "in2"), (2.4, 1)],
    "glow": [(0, 1), (.9, 1.6), (1.22, 2.6, "in2"), (2.4, 2.4)],
}, stagger=0.0, hold=True)


# ------------------------------------------------------------------------------------------------------ stavba
#: Město za hradbami: tytéž domy a věže, jaké stojí ve Městě Funkcí: (model, azimut, vzdálenost, měřítko, natočení).
TOWN = [("cathedral_slate", 101, 27, 1.25, 180), ("tower_slate", 122, 25, 1.0, 0), ("tower_slate", 84, 24, .9, 0), ("khouse_slate_0", 113, 22, 1.2, 10),
        ("khouse_slate_3", 131, 24, 1.25, 40), ("khouse_slate_1", 141, 27, 1.3, 60), ("tower_white", 152, 34, .95, 0), ("khouse_slate_4", 160, 24, 1.2, 80),
        ("khouse_slate_2", 171, 26, 1.3, 95), ("tower_slate", 181, 29, .9, 0), ("khouse_slate_5", 192, 25, 1.2, 110), ("khouse_slate_0", 206, 26, 1.3, 130),
        ("tower_slate", 219, 31, .95, 0), ("khouse_slate_2", 232, 26, 1.25, 150), ("khouse_slate_4", 245, 28, 1.3, 170), ("town_hall_slate", 262, 32, 1.1, 0),
        ("khouse_slate_1", 279, 27, 1.3, 190), ("tower_slate", 290, 30, .95, 0), ("khouse_slate_3", 302, 26, 1.25, 210), ("khouse_slate_5", 316, 27, 1.3, 230),
        ("tower_white", 328, 33, .9, 0), ("khouse_slate_0", 340, 25, 1.25, 250), ("khouse_slate_2", 354, 26, 1.3, 270), ("tower_slate", 7, 28, .95, 0),
        ("khouse_slate_4", 20, 25, 1.25, 290), ("khouse_slate_1", 34, 26, 1.3, 310), ("khouse_slate_3", 48, 25, 1.2, 330), ("tower_slate", 58, 30, .95, 0),
        ("khouse_slate_5", 69, 24, 1.25, 350),
        ("far_hills_0", 30, 150, 1.6, 120), ("far_hills_1", 95, 160, 1.8, 185), ("far_hills_0", 150, 150, 1.6, 240), ("far_hills_1", 210, 155, 1.7, 300),
        ("far_hills_0", 275, 150, 1.6, 5), ("far_hills_1", 335, 155, 1.8, 65)]


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r4")
    player = place.player
    for name, azimuth, far, size, turn in TOWN:
        st.model(name, V((10.5, -8.0, 0.0)) + direction(azimuth, 0) * far, turn, size)
    st.disc = Moon(st, 145, 9, 6)
    layer = st.disc.obj.data.color_attributes["Color"].data                       # z měsíce kotouč slunce: bez kráterů, teplý
    for poly in st.disc.obj.data.polygons:
        for loop in poly.loop_indices:
            layer[loop].color = (1.0, .32, .09, 1) if poly.index == 0 else (1.0, .46, .16, 1)
    st.torches = [vfx.Fire(st, V(item["at"]) + V((0, 0, .02)), 1.25, "torch", light=False, smoke=False, seed=i)
                  for i, item in enumerate(place.lights) if item["color"][0] > .9]
    st.motes = vfx.Motes(st, (10.5, -9.5, 2.0), (12, 10, 4.0), kind="dust")
    st.lamp_seal = st.lamp(SEAT + V((0, -.4, 0)), "gold", 0.0, .4)
    st.lamp_books = st.lamp(B + V((0, 1.2, 3.0)), "amber", 0.0, .8)

    st.grille = Grille(open_gate(place))
    passage(st)
    st.pile = Pile(st)
    for k, (x, y, height, width) in enumerate(((5.35, -9.5, 3.1, .66), (5.95, -10.75, 2.0, .6), (4.7, -6.95, .6, .62), (3.75, -9.9, 3.5, .7),
                                               (6.1, -12.2, 2.7, .62), (5.3, -3.2, 2.9, .64), (3.5, -11.9, 2.9, .64))):
        pile(st, x, y, height, 20 + 7 * k, width)

    # ---- učeň: příchod
    st.hero = hero = Actor(st, "hero", seed=5).at((10.5, 2.3, 0), -90)
    hero.do(0, "expression", eyes="open", brows=(0.3, 0))
    hero.do(0, "walk_to", V((10.5, -3.25, 0)), speed=1.55)                          # z města chodbou pod zvednutou mříží
    hero.do(3.3, "expression", eyes="wide", brows=(0.7, 0), mouth="o")              # kolik knih!
    hero.do(3.9, "pose", lean=-5, blend=.5)
    hero.do(DROP + .04, "pose", crouch=.45, lean=12, shrug=1.0, blend=.2)           # rána za zády
    hero.do(DROP + .03, "expression", eyes="closed", brows=(-.5, -.6), mouth="frown")
    hero.do(DROP + .5, "pose", crouch=.14, lean=3, shrug=.6, blend=.35)
    hero.do(DROP + .45, "turn_to", -25)                                              # ohlédne se po mříži
    hero.do(DROP + .5, "expression", eyes="half", brows=(.3, -.5), mouth="neutral")
    hero.do(STACKS, "place", V((7.55, -4.7, 0)), -100)
    hero.do(STACKS, "pose", heels=.85, crouch=.16, lean=7, blend=.01)               # po špičkách
    hero.do(STACKS, "expression", eyes="wide", brows=(0.7, 0), mouth="o")
    hero.do(STACKS + .06, "walk_to", [V((7.2, -6.8, 0)), PILE + V((1.10, .2, 0))], speed=1.0)
    # ---- kniha ze sloupce
    hero.do(PULL, "place", PILE + V((.94, 0, 0)), 180)
    hero.do(PULL, "expression", eyes="open", brows=(0.5, 0.1), mouth="neutral")
    hero.do(PULL, "pose", lean=6, open=1.7, blend=.01)
    hero.do(PULL + .45, "pose", open=1.7, lean=9, tilt=-5, head=9, blend=.4)
    hero.do(GRAB + .1, "pose", open=1.7, lean=2, crouch=.1, blend=.5)
    hero.do(OUT, "expression", eyes="happy", brows=(0.5, 0), mouth="smile")
    hero.do(OUT, "pose", open=1.7, lean=0, blend=.4)
    hero.do(OUT + .75, "expression", eyes="wide", brows=(0.9, -0.7), mouth="o")
    hero.do(ABOVE + .45, "walk_to", PILE + V((.68, 0, 0)), speed=1.0, face="keep")
    hero.do(ABOVE + .5, "pose", lean=9, crouch=.12, shrug=.5, blend=.25)
    hero.do(HUG + .15, "expression", eyes="closed", brows=(-.4, -.8), mouth="frown")
    hero.do(BACK + .85, "expression", eyes="half", brows=(.2, -.8), mouth="frown")  # jedním okem zkusí, jestli to drží
    hero.do(BACK + 1.25, "expression", eyes="open", brows=(.6, -.7), mouth="neutral")
    hero.do(BACK + 1.45, "walk_to", PILE + V((.92, 0, 0)), speed=.6, face="keep")
    hero.do(BACK + 1.45, "pose", open=1.7, lean=8, crouch=.08, blend=.4)
    hero.do(SEATED + .15, "pose", open=1.7, lean=-3, shrug=.55, blend=.35)                    # nadechne se…
    hero.do(SEATED + .55, "pose", open=1.7, lean=6, crouch=.12, shrug=0, blend=.45)           # …a vydechne
    hero.do(SEATED + .35, "walk_to", PILE + V((1.10, .02, 0)), speed=.6, face="keep")
    hero.do(SEATED + .5, "expression", eyes="closed", brows=(.3, -.3), mouth="smile")
    hero.do(SLIP + .5, "pose", open=1.7, lean=0, blend=.4)
    hero.do(SLIP + .45, "expression", eyes="wide", brows=(.7, 0), mouth="neutral")
    # ---- za listem na své místo
    hero.do(COME, "place", V((8.1, -10.2, 0)), -44)
    hero.do(COME, "pose", lean=4, crouch=0.05, blend=0.01)
    hero.do(COME, "expression", eyes="open", brows=(0.5, 0), mouth="neutral")
    hero.do(COME + .06, "walk_to", player, speed=1.18, then=90)
    hero.do(FACE + .2, "expression", eyes="open", brows=(0.4, -0.3))
    hero.do(CATCH + .3, "expression", eyes="open", brows=(0.1, 0.3), mouth="neutral")
    hero.do(TORN + .02, "gasp")
    hero.do(TORN, "expression", eyes="wide", brows=(0.8, -0.6), mouth="o")
    hero.do(WHIRL + .9, "pose", lean=-8, crouch=0.18, shrug=0.4, blend=0.5)
    hero.do(BURST + .03, "pose", lean=-15, crouch=.32, shrug=.7, blend=.16)              # rozlet víru ho odhodí dozadu
    hero.do(BURST + .7, "pose", lean=-9, crouch=.2, shrug=.4, blend=.6)
    hero.do(GALE - .4, "pose", lean=13, crouch=0.30, tilt=-3, blend=0.3)
    hero.do(GALE - .4, "expression", eyes="half", brows=(-0.3, 0.6), mouth="frown")
    hero.do(GALE + 1.35, "pose", lean=6, crouch=0.24, blend=0.5)
    hero.do(GALE + 1.35, "expression", eyes="open", brows=(-0.5, 0.8), mouth="frown")
    hero.do(LAST, "pose", lean=7, crouch=0.26, blend=0.3)
    hero.do(LAST + .55, "pose", lean=-5, crouch=0.42, blend=0.35)

    st.lone_staff = []                                            # než sáhne po knize, opře hůl o vedlejší sloupec
    low, size = hero.dims["staff"][0] * hero.unit, hero.unit
    foot, top = V((5.42, -8.62, .01)), V((5.28, -9.16, 1.55))
    lean = (top - foot).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    for part in list(hero.staff.children):
        twin = part.copy()
        twin.parent = None
        st.scene.collection.objects.link(twin)
        twin.matrix_world = kit.Matrix.Translation(foot - (top - foot).normalized() * low) @ lean @ kit.Matrix.Scale(size, 4) @ part.matrix_local
        st.lone_staff.append(twin)

    # ---- Archivář
    st.boss = boss = Creature(st, "archivist", seed=3).at(B, -90)
    boss.acts = {**boss.acts, "rising": RISING, "roar": ROARING, "nesting": NESTING, "hurling": HURLING}
    boss.do(BURST - HUNCH, "rising", tempo=1.0 / boss.tempo)
    boss.do(ROAR + .25, "roar", tempo=1.0 / boss.tempo)
    boss.do(SEAL + .02 - LEAD, "nesting", tempo=1.0 / boss.tempo)
    boss.do(LAST, "hurling", tempo=1.0 / boss.tempo)

    st.books = [Tome(st, *BOUND[i], size=1.05) for i in range(len(LAIN))]
    st.signs, st.drawing = trio(st, .92), trio(st, .15)
    st.papers, st.storm = Papers(st), Storm(st)


# ------------------------------------------------------------------------------------------------------ děj
def frame(st: kit.Stage, t: float) -> None:
    if t < COME:
        arrive(st, t)
    act(st, t)
    light(st, t)
    shoot(st, t)
    shelve(st, t)
    st.papers.move(st, t, 1 / st.fps)
    st.storm.move(st, t, 1 / st.fps)
    note(st, t)
    signs(st, t)
    st.fade(1.0 if t >= DARK else 1 - ramp(t, 0.0, 0.9, "sine"))


def arrive(st, t: float) -> None:
    """Příchod: mříž, sloupce knih a jedna kniha, kterou neměl brát."""
    hero, tower = st.hero, st.pile
    for obj in st.outside:
        obj.hide_render = t >= STACKS
    st.grille.lift(key(t, [(.1, .15), (.45, .62, "out"), (.6, .62), (.95, 1.22, "out"), (1.1, 1.22), (1.6, 2.12, "out"), (DROP - .3, 2.12), (DROP, 0, "in"),
                           (DROP + .08, .07, "out"), (DROP + .17, 0, "in")]))
    # --- sloupec: převáží se, učeň ho zastaví, po vrácení knihy zase stojí rovně
    tower.lean = key(t, [(OUT + .35, 0), (ABOVE, 3.0, "in"), (HUG + .08, 12.5, "in"), (HUG + .6, -.8, "inout"), (HUG + 1.1, 5.0, "inout"),
                         (HUG + 1.55, .8, "inout"), (HUG + 2.0, 2.2, "inout"), (RETURN + .15, 2.2), (SEATED, 0, "inout")])
    tower.side = key(t, [(OUT + .35, 0), (ABOVE, -.8, "inout"), (HUG, 2.6, "inout"), (HUG + .6, -2.6, "inout"), (HUG + 1.1, 1.4, "inout"),
                         (HUG + 1.6, -.5, "inout"), (HUG + 2.1, 0, "inout")])
    # --- kniha: vyčnívá → venku před ním → plochou deskou na sloupci pod dlaní → zpátky, tentokrát až na doraz
    out = key(t, [(GRAB, .07), (OUT, .42, "inout"), (HUG, .42), (RETURN + .3, .40), (SEATED, 0, "inout")])
    near = tower.rest(out, -.19 * ramp(t, OUT - .25, OUT + .15) * (1 - ramp(t, RETURN - .02, RETURN + .32)))      # venku ji drží níž, u pasu
    flat = kit.Matrix.Translation(tower.carried(.06, .275, 1.14)) @ kit.Matrix.Rotation(-math.pi / 2, 4, "X")
    w = ramp(t, HUG - .45, HUG) * (1 - ramp(t, BACK + 1.3, RETURN - .02))
    spot = near.translation.lerp(flat.translation, w) + V((.10, .16, .0)) * math.sin(math.pi * w)
    turn = near.to_quaternion().slerp(flat.to_quaternion(), w)
    tower.held = kit.Matrix.Translation(spot) @ turn.to_matrix().to_4x4()
    # --- ruce
    if STACKS <= t < PULL:
        hero.set(staff="b")                                       # na straně sloupců, ať nekříží tvář
    if PULL <= t < COME:
        hero.set(staff=None)
        spine = tower.held @ V((.165, .03, .07))                  # na hřbetu knihy
        cover = tower.held @ V((0, 0, .17))                       # na deskách, když ji tiskne ke sloupci
        hold = ramp(t, PULL + .65, GRAB - .02) * (1 - ramp(t, SEATED + .08, SEATED + .5))
        if hold > .01:
            low = hero.chest_world() + V((-.1, .28, -.35))
            hero.set(reach_b=low.lerp(spine.lerp(cover, w), hold), hand_b="open" if w > .4 or t < GRAB - .02 or t > RETURN + .3 else "fist")
        brace = ramp(t, HUG - .4, HUG) * (1 - ramp(t, SEATED + .1, SEATED + .55))
        if brace > .01:
            low = hero.chest_world() + V((-.1, -.28, -.35))
            step = ramp(t, BACK + 1.4, BACK + 1.95)               # nejdřív ho objímá, pak jen přidržuje dlaní zepředu
            hero.set(reach_a=low.lerp(tower.carried(.04, -.30, 1.10).lerp(tower.carried(.31, -.14, 1.16), step), brace), hand_a="open")


def act(st, t: float) -> None:
    hero, boss = st.hero, st.boss
    # --- učeň: listy ve vzduchu → jeden list → dvůr → Archivář
    head = PILE + V((.3, 0, 1.05))
    if t < STACKS:                                                # chodbou přímo vpřed, pak vlevo, vpravo a zpátky na mříž
        hero.watch(V((10.3, -9.0, 1.3)) if t < 3.5 else V((8.0, -7.0, 2.1)) if t < 4.3 else V((12.6, -7.4, 2.0)) if t < DROP + .4 else V((10.9, -1.8, 1.2)))
    elif t < COME:
        looks = ((STACKS + 1.0, (5.4, -9.4, 3.0)), (STACKS + 2.1, (5.5, -7.6, 2.9)), (PULL + .5, head), (OUT - .1, head),
                 (OUT + .7, tuple(st.pile.held.translation)), (ABOVE + .5, (5.9, -8.0, 2.7)), (HUG + .3, (5.6, -8.0, 2.5)), (BACK + .95, (5.7, -7.6, 1.2)),
                 (BACK + 1.7, (5.75, -7.9, 2.6)), (SEATED + .1, tuple(st.pile.held.translation)), (SLIP + .45, (5.8, -7.9, 1.5)))
        hero.watch(next((V(at) for end, at in looks if t < end), V(tuple(st.papers.pos[0]))))
    elif t < HUSH + .35:
        hero.watch(V(tuple(st.papers.pos[0])))
    elif t < WHIRL + 1.0:
        hero.watch(B + V((0, 0, 1.3)))
    else:
        hero.watch(boss.pos + V((0, 0, 2.9)))
    reach = ramp(t, CATCH - 1.15, CATCH - .1) * (1 - ramp(t, TORN + .35, TORN + 1.1))
    if reach > .01:
        after = V((0, .16, .06)) * ramp(t, TORN, TORN + .25)     # sáhne za ním
        low = hero.chest_world() + V((.32, .18, -.3))
        hero.set(reach_b=low.lerp(HOLD + after + sway(t), reach), hand_b="open" if t < CATCH - .02 or t > TORN else "fist")
    shield = ramp(t, GALE - .35, GALE - .05) * (1 - ramp(t, GALE + 1.3, GALE + 1.9))
    if shield > .01:                                              # předloktím si kryje bradu, oči koukají přes něj
        hero.set(arm_b=(18 + 56 * shield, 20 + 88 * shield, 4 + 8 * shield, 48 * shield), hand_b="fist")
    guard = ramp(t, GALE + 1.6, GALE + 2.2) if t < SEAL else ramp(t, LAST - .5, LAST)
    if guard > .01:
        hero.set(staff_rot=16 * guard, staff_plant=False)

    # --- Archivář: dokud vír nezhoustne, není uvnitř nikdo
    for part in st.lone_staff:
        part.hide_render = not PULL <= t < COME
    boss.visible = t >= EYES - .75
    if once(st, "cele", t, ROAR):
        boss.place(B, -62)
    if once(st, "k ucni", t, SEAL):
        boss.place(B, -90)
    for f, angle in zip(boss.floaters, (172, 38, 142, 8)):        # jeho čtyři knihy se drží po stranách, nikdy před tváří ani rukama
        f["angle"], f["turn"] = math.radians(angle + 14 * math.sin(t * .5 + angle)), 0.0
    wake = ramp(t, EYES, EYES + .25, "out")
    boss.set(glow=-2.4 * (1 - wake) + 1.3 * wake * (1 - ramp(t, EYES + .3, EYES + .9)))
    boss.watch(None if ROAR <= t < GALE else hero.head_world())
    storm = (ramp(t, VOICE, VOICE + .15) * (1 - ramp(t, VOICE + 4.4, VOICE + 6))
             + .5 * ramp(t, LOCK, LOCK + .1) * (1 - ramp(t, LOCK + .3, LOCK + 1)))
    for fire in st.torches:                                       # plameny se od něj odkloní
        away = V(fire.at) - B
        away.z = 0
        fire.wind = np.array(tuple(away.normalized() * (2.6 * storm)))
        fire.strength = 1 - .35 * storm


def sway(t: float):
    """Dech v ruce, která drží list."""
    return V((.022 * noise(t * .8, 21), .012 * noise(t * .7, 22), .026 * noise(t * .9, 23) + .035 * ramp(t, SHEET + .2, SHEET + 1.3)))


def note(st, t: float) -> None:
    """List, který učeň chytí: vede kameru nádvořím, dosedne mu do dlaně a vír mu ho vytrhne."""
    papers = st.papers
    if t < SLIP:                                                  # leží nahoře na sloupci a kymácí se s ním
        tower = st.pile
        papers.script(0, tower.carried(.02, .02, tower.height + .02), (tower.tilt(1).to_3x3() @ V((0, 0, 1))), (.35, .94, 0))
    elif t < COME:                                                # sklouzne přes hranu a snáší se mu před nos
        s, w = t - SLIP, ramp(t, SLIP, SLIP + .35)
        at = V(spline(s, [(0, tuple(PILE + V((.02, .02, st.pile.height + .02)))), (.3, tuple(PILE + V((.32, .10, st.pile.height + .03)))),
                          (.8, tuple(PILE + V((.62, .22, 1.95)))), (1.65, tuple(PILE + V((.55, .15, 1.30))))], True))
        at += V((.03, .09, 0)) * math.sin(s * 5) * w
        papers.script(0, at, V((0, 0, 1)).lerp(V((-.75, .5 + .3 * math.sin(s * 5), .45)), w), V((.35, .94, 0)).lerp(V((.1, .2, 1)), w))
    elif t < TORN:
        w = clamp((t - COME) / (CATCH - COME))
        at = V(spline(min(t, CATCH), [(COME, (8.5, -10.3, 2.15)), (COME + 1.4, (9.6, -12.2, 2.5)), (COME + 2.9, (10.6, -12.0, 2.55)),
                                      (FACE, (10.5, -11.0, 2.35)), (FACE + 1.2, (11.45, -11.35, 1.85)), (CATCH, tuple(HOLD + V((0, .05, .19))))], True))
        at += sway(t) * ramp(t, CATCH - .3, CATCH)
        swing = (1 - w ** 3) * math.sin(t * 2.6)
        at += V((.10, .05, .04)) * swing
        held = (st.hero.head_world() + V((.6, -.25, .35)) - at).normalized()
        loose = V((.5 * math.sin(t * 1.7), -.8, .75 + .4 * swing)).normalized()
        settle = ramp(t, CATCH - .7, CATCH + .15)
        shake = .05 * math.sin(t * 24) * ramp(t, HUSH + .6, TORN)
        papers.script(0, at, loose.lerp(held, settle), V((.35 * swing * (1 - settle) + shake, .15, 1)))
    elif once(st, "vytrzen", t, TORN):
        papers.vel[0] = (-.8, 7.5, 1.4)
        papers.start[0] = TORN


def beat(t: float, when: float, fade: float = .22) -> float:
    return math.exp(-(t - when) / fade) if t >= when else 0.0


def signs(st, t: float) -> None:
    # malá kresba na učňově listu: inkoust, který se postupně rozsvítí
    pos, nn, up = (V(tuple(x[0])) for x in (st.papers.pos, st.papers.normal, st.papers.up))
    fade = 1 - ramp(t, TORN + .1, TORN + .5)
    for k, sign in enumerate(st.drawing):
        sign.at, sign.turn = pos + nn.normalized() * (.012 + .002 * k), facing(nn, up)
        sign.size = 1.0 if t < TORN + .5 else 0.0
        lit = fade * ramp(t, SHEET + .4 + .35 * k, SHEET + .9 + .35 * k)
        sign.color = tuple(a + (b * 1.5 - a) * lit for a, b in zip(kit.col("wine")[:3], kit.col(("yellow", "amber", "orange")[k])[:3]))
    # velké znaky: malý v dlani, střední a velký před Archivářem
    small, middle, large = st.signs

    def show(when: float) -> float:
        return key(t, [(when, 0), (when + .22, 1.18, "out"), (when + .42, 1.0)]) if t >= when else 0.0

    def rot(degrees: float):
        return kit.Matrix.Rotation(math.radians(degrees), 3, "Z")
    to_cam = st.cam.matrix_world.translation - SEAT
    look = facing(V((0, -1, 0)).lerp(V((to_cam.x, to_cam.y, 0)).normalized(), .55 if t < LAST else .1) + V((0, 0, .06)))
    way, pair = ramp(t, CLICK - .5, CLICK, "in"), ramp(t, LOCK - .5, LOCK, "in")
    big = B + V((.05, -2.45, 1.58))
    core = (SEAT + V((.75, .15, -.02))).lerp(big, pair) + V((0, 0, .04 * math.sin(t * 2.2)))      # střední visí stranou, dokud se nezasune
    after = 0.0
    if t >= LAST:                                                 # stáhne pečeť k hrudi a pošle ji po učni
        after = clamp((t - SHOVE) / (DARK - SHOVE))
        back = ramp(t, LAST, LAST + .8) * (1 - ramp(t, SHOVE, SHOVE + .12))
        core = core.lerp(B + V((0, -1.75, 2.0)), back).lerp(V((10.6, -11.2, 1.45)), after ** 1.6)
    small.at = (st.boss.hand(1) + V((.05, -.55, .10))).lerp(core, way) + V((0, 0, .22 * math.sin(math.pi * way))) + V(look.col[2]) * .03
    middle.at, large.at = core, big if t < LOCK else core
    spin = 26 * (t - LOCK) if t > LOCK else 0
    small.turn = look @ rot(80 * (1 - way) * math.sin(t * 1.3) - 120 * way * (1 - way) - spin)
    middle.turn = look @ rot(9 * math.sin(t * 1.1) * (1 - way) + 90 * pair + spin)
    large.turn = look @ rot(-60 * (1 - show(THIRD)) - spin * .6)
    gold, join = ramp(t, LOCK, LOCK + .25), ramp(t, CLICK, CLICK + .2)
    grown = 1 + .16 * beat(t, LOCK) + .55 * after
    white, yellow = np.array((1.0, .66, .22)), np.array(kit.col("yellow")[:3])
    for sign, when, name, kick in ((small, FIRST, "yellow", .25), (middle, SECOND, "cyan", .14), (large, THIRD, "pink", 0)):
        sign.size = show(when) * grown * (1 + kick * beat(t, CLICK))
        base = np.array(kit.col(name)[:3])
        if sign is middle:                                        # po zasunutí převezme barvu malého
            base = base + (yellow - base) * join
        sign.color = tuple(base * (1 - gold) + white * gold)
        sign.power = .9 + .35 * gold + .9 * beat(t, LOCK) + (.8 * beat(t, CLICK) if kick else 0) + .5 * after
    st.lamp_seal.location = core + V((0, -.45 if t < SHOVE else .25, 0))
    if t < STACKS:                                                # večerní světlo na konci chodby
        st.lamp_seal.location, st.lamp_seal.data.energy = V((10.5, 3.0, 1.9)), 34
        return
    if t < TORN:                                                  # rozsvícená kresba na listu
        st.lamp_seal.location = pos + nn.normalized() * .3
        st.lamp_seal.data.energy = .8 * ramp(t, SHEET + .4, SHEET + 1.6)
        return
    st.lamp_seal.data.energy = (14 * show(FIRST) + 14 * show(SECOND) + 60 * beat(t, CLICK) + 90 * gold + 260 * beat(t, LOCK) + 260 * after)
    front = math.radians(st.boss.facing)
    st.lamp_books.location = st.boss.pos + V((math.cos(front) * 1.8, math.sin(front) * 1.8, 3.4))
    if t < ROAR:                                                  # rozlet víru ho zepředu osvítí
        st.lamp_books.data.energy = 150 * ramp(t, BURST, BURST + .15) * (1 - .6 * ramp(t, BURST + .2, BURST + 1.1))
        return
    st.lamp_books.data.energy = 120 * ramp(t, VOICE, VOICE + .1) * (1 - .6 * ramp(t, VOICE + .3, VOICE + 1.2)) * (1 - ramp(t, VOICE + 4.6, VOICE + 6))


# ------------------------------------------------------------------------------------------------------ světlo a kamera
#: Světlo záběru jako u vlka: slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha, mlha, ladění, kotouč, světla postav, hvězdy.
GOLD = dict(sun=(145, 24, (1.0, .72, .42), 1.5, 1.0), shade=(.20, .15, .20), rim=(145, 30, (1.0, .74, .42), .5),
            sky=((.86, .44, .17), (.62, .27, .19), (.20, .13, .24)), fog=(.72, 14.0, 95.0, (.62, .33, .17)), grade=(1.0, .98, .95),
            disc=(143, 12.5, 6.0), figure=(.9, 1.3, .9), stars=0.0)
SHELF = {**GOLD, "sun": (145, 24, (1.0, .72, .42), 1.5, .74), "figure": (.55, 1.2, .6)}             # slunce v zádech kamery: tlumeněji
RUST = dict(sun=(145, 20, (1.0, .56, .34), 1.35, .9), shade=(.14, .10, .19), rim=(145, 28, (1.0, .60, .38), .6),
            sky=((.74, .26, .13), (.36, .13, .20), (.09, .06, .18)), fog=(.75, 12.0, 80.0, (.42, .17, .15)), grade=(1.0, .96, .98),
            disc=(143, 11.5, 6.0), figure=(.85, 1.4, .8), stars=.1)
FIRE = dict(sun=(131, 22, (1.0, .50, .34), 1.3, .8), shade=(.115, .085, .19), rim=(131, 24, (1.0, .58, .36), .9),
            sky=((.66, .19, .14), (.25, .085, .21), (.045, .035, .14)), fog=(.75, 11.0, 70.0, (.26, .10, .16)), grade=(1.0, .96, 1.0),
            disc=(128, 20.5, 11.0), figure=(.8, 1.6, .8), stars=.2)
EMBER = dict(sun=(131, 20, (.95, .50, .46), 1.2, .68), shade=(.095, .085, .20), rim=(131, 24, (1.0, .52, .42), .8),
             sky=((.42, .13, .17), (.14, .065, .21), (.03, .03, .12)), fog=(.75, 10.0, 65.0, (.17, .085, .17)), grade=(.98, .96, 1.02),
             disc=(128, 18.5, 11.0), figure=(.75, 1.6, .8), stars=.4)
DUSK = dict(sun=(145, 34, (.62, .66, 1.0), 1.2, .56), shade=(.085, .085, .20), rim=(120, 24, (.72, .56, 1.0), .7),
            sky=((.24, .13, .30), (.085, .07, .22), (.02, .025, .10)), fog=(.78, 9.0, 60.0, (.105, .080, .20)), grade=(.96, .97, 1.04),
            disc=(145, -30, 5.0), figure=(.9, 1.5, .9), stars=.7)
GLOOM = dict(sun=(145, 20, (.86, .46, .46), 1.1, .30), shade=(.062, .05, .125), rim=(145, 28, (1.0, .50, .42), .5),
             sky=((.36, .11, .14), (.13, .055, .16), (.03, .025, .10)), fog=(.75, 12.0, 80.0, (.16, .07, .13)), grade=(.60, .55, .72),
             disc=(143, 11.5, 6.0), figure=(.6, 1.4, .6), stars=.3)
LOOK = {GATE: (GOLD, GOLD), STACKS: (GOLD, GOLD), PULL: (SHELF, SHELF), ABOVE: (SHELF, SHELF), BACK: (SHELF, SHELF), COME: (GOLD, GOLD),
        FACE: (GOLD, GOLD), SHEET: (GOLD, RUST), WHIRL: (RUST, GLOOM), REVEAL: (RUST, RUST), ROAR: (FIRE, EMBER), GALE: (EMBER, DUSK),
        SEAL: (DUSK, DUSK), LAST: (DUSK, DUSK)}
SHOTS = sorted(LOOK)


def shot_of(t: float) -> float:
    return max(start for start in SHOTS if start <= t + 1e-6)


def blend(a, b, w: float):
    return tuple(blend(x, y, w) for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * w


def light(st, t: float) -> None:
    shot = shot_of(t)
    first, last = LOOK[shot]
    end = next((s for s in SHOTS if s > shot), DARK)
    w = 0.0 if first is last else ramp(t, shot + .3 * (end - shot), end - .1, "sine")
    if shot == WHIRL:                                             # setmí se kolem víru; když se rozletí, světlo se vrátí
        w = ramp(t, WHIRL + .2, EYES - .5, "sine") * (1 - .8 * ramp(t, BURST, BURST + .5))
    if getattr(st, "lit", None) == (shot, w):
        return
    st.lit = shot, w
    look = {name: blend(first[name], last[name], w) for name in first}
    azimuth, height, color, power, gain = look["sun"]
    st.sun(azimuth, height, color, power, look["shade"], gain)
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    *way, st.disc.radius = look["disc"]
    st.disc.way, st.disc.halo.strength = direction(*way), look["stars"]
    st.contrast(0.004, 0.86)
    st.painted_clouds(0.45)


def shoot(st, t: float) -> None:
    hero, boss, papers = st.hero, st.boss, st.papers
    breath = V((noise(t * .7, 3), noise(t * .6, 8), noise(t * .8, 12) * .6))
    shot = shot_of(t)
    st.focus(None)
    papers.near, papers.cones = (.9, 1.7), []
    head, face = hero.head_world(), boss.head() + V((0, 0, .35))
    if shot == GATE:
        # proti ústí chodby: učeň přichází z hloubky ke kameře a ta před ním zvolna ustupuje
        w = ramp(t, .4, 4.2, "sine")
        at = V((10.02, -7.45, .92)).lerp(V((9.8, -8.75, 1.05)), w)
        bump = V((0, 0, .03 * math.sin(38 * (t - DROP)) * math.exp(-9 * (t - DROP)))) if t > DROP else V((0, 0, 0))
        st.camera(at + breath * .012 + bump, V((10.5, -2.0, 1.16)).lerp(V((10.45, -3.0, .93)), w), 55 - 7 * w)
    elif shot == STACKS:
        # jízda podél sloupců proti slunci, učeň vedle nich maličký
        w = ramp(t, STACKS, PULL, "sine")
        at = V((8.0, -9.0, .85)).lerp(V((7.75, -10.2, .90)), w)
        st.camera(at + breath * .02, V((6.2, -5.4, 1.5)).lerp(V((6.35, -7.9, 1.38)), w), 58)
    elif shot == PULL:
        w = ramp(t, PULL, ABOVE, "sine")
        at = V((5.05, -4.7, 1.12)).lerp(V((5.15, -5.0, 1.02)), w)
        st.camera(at + breath * .012, V((6.0, -8.0, 1.22)).lerp(V((6.05, -8.0, 1.32)), w), 52)
    elif shot == ABOVE:
        # přes vršek sloupce dolů na učně
        w = ramp(t, ABOVE, BACK, "sine")
        at = V((5.35, -6.0, 4.0)).lerp(V((5.7, -5.95, 3.75)), w)
        st.camera(at + breath * .015, V((6.05, -8.0, 1.42)).lerp(V((6.1, -8.0, 1.30)), w), 60)
    elif shot == BACK:
        w = ramp(t, BACK, COME, "sine")
        at = V((5.2, -5.2, 1.40)).lerp(V((5.42, -5.45, 1.32)), w)
        st.camera(at + breath * .012, V((6.05, -8.0, 1.16)).lerp(V((6.2, -7.95, 1.26)), w), 44 - 2 * w)
        st.focus((head - at).length, 3.2)
    elif shot == COME:
        # shora za listem do dvora: slunce nad hradbou, stránky se zvedají ze země
        w = ramp(t, COME, FACE, "sine")
        at = V((14.3, -16.6, 3.0)).lerp(V((13.3, -15.9, 1.15)), w)
        st.camera(at + breath * .02, V((8.4, -10.4, 1.9)).lerp(V((9.3, -11.4, 1.84)), w), 62 - 2 * w)
        papers.cones = [(head, 7)]
    elif shot == FACE:
        w = ramp(t, FACE, SHEET, "sine")
        at = V((12.35, -9.55, .95)).lerp(V((11.75, -10.0, 1.10)), w)
        st.camera(at + breath * .015, V((10.78, -12.4, 1.28)), 44 - 3 * w)
        st.focus((head - at).length, 2.4)
        papers.cones = [(head, 9)]
    elif shot == SHEET:
        # přes rameno na list, pak ostrost sklouzne do dvora
        w, slow = ramp(t, HUSH + .25, HUSH + 1.0), ramp(t, SHEET, WHIRL, "sine")
        at = V((12.02, -13.35, 1.58)).lerp(V((11.84, -13.12, 1.52)), slow)
        near, far = HOLD + V((0, .05, .25)) - at, V((10.6, -6.0, 1.3)) - at
        st.camera(at + breath * .008, at + near.normalized().lerp(far.normalized(), .8 * w), 42 + 6 * w)
        st.focus(key(t, [(HUSH + .2, near.length), (HUSH + .95, 7.0, "inout")]), 2.0)
        papers.cones = [(V(tuple(papers.pos[0])), 9)]
    elif shot == WHIRL:
        # jediný záběr přes učně: vír roste, oči, rozlet, Archivář od země po špičku kápě
        w = ramp(t, WHIRL, REVEAL, "sine")
        at = V((13.2, -17.9, 1.50)).lerp(V((12.75, -17.2, 1.38)), w)
        hit = V((noise(t * 17, 31), 0, noise(t * 19, 32))) * (.09 * math.exp(-4 * (t - BURST)) if t >= BURST else 0)
        st.camera(at + breath * .02 + hit, V((10.75, -7.0, 2.02)), 57 - 2 * w)
        papers.cones = [(head, 5)]
        papers.near = (.9 + 3.2 * ramp(t, BURST + .1, BURST + .5), 1.7 + 4.3 * ramp(t, BURST + .1, BURST + .5))      # do kamery letí, ale nezakryjí ho
        if t > EYES - .5:                                         # před kápí se vír rozestoupí, pak po rozletu uvolní celou postavu
            slit, clear = ramp(t, EYES - .45, EYES - .05), ramp(t, BURST + .16, BURST + .6)
            papers.cones += [(face, .01 + 2.9 * slit + 1.9 * clear)] + [(B + V((0, 0, z)), .01 + 6.0 * clear) for z in (.8, 2.0, 3.0)]
    elif shot == REVEAL:
        # jediný pomalý nájezd zdola na tvář
        w = ramp(t, REVEAL, ROAR + .3, "sine")
        at = V((11.75, -10.9, .75)).lerp(V((11.3, -9.2, 1.15)), w)
        st.camera(at + breath * .012, (B + V((0, 0, 2.95))).lerp(face, w), 58 - 13 * w)
        papers.near, papers.cones = (1.5, 2.6), [(face, 13), (B + V((0, 0, 2.2)), 15), (B + V((0, 0, 1.2)), 12)]
    elif shot == ROAR:
        # proti slunci, zespodu; pomalý oblet, který kotouč drží za kápí
        w = ramp(t, ROAR, GALE, "sine")
        a, far = math.radians(-56 + 8 * w), 8.5 - 1.0 * w
        at, hit = B + V((math.cos(a) * far, math.sin(a) * far, .42)), boss.jolt(.05)
        st.camera(at + breath * .02 + hit, B + V((0, 0, 2.85)) + hit * .5, 60 - 2 * w)
        papers.near, papers.cones = (.55, 1.0), [(face, 8), (B + V((0, 0, 2.0)), 6), (boss.hand(0), 5), (boss.hand(1), 5)]
    elif shot == GALE:
        w = ramp(t, GALE, SEAL, "sine")
        at = V((11.95, -9.95, .78)).lerp(V((11.40, -10.60, .94)), w)
        st.camera(at + breath * .03 * (1.5 - w), V((10.5, -12.45, 1.22)), 43)
        st.focus((head - at).length, 2.4)
        papers.near, papers.cones = (.5, 1.0), [(head, 11)]
    elif shot == SEAL:
        w = ramp(t, SEAL, LAST, "sine")
        at = V((13.4, -12.4, 1.1)).lerp(V((12.4, -12.5, 1.0)), w)
        st.camera(at + breath * .015, V((10.65, -6.8, 2.05)), 57 - 1.5 * w)
        papers.near, papers.cones = (1.7, 2.7), [(face, 10), (SEAT + V((.1, 0, 0)), 14), (boss.hand(0), 5), (boss.hand(1), 5)]
    else:
        w = ramp(t, LAST, SHOVE + .3, "sine")
        at = V((12.1, -16.1, 1.05)).lerp(V((11.7, -15.1, .90)), w)
        st.camera(at + breath * .015 + boss.jolt(.03), V((10.75, -7.4, 1.95)), 50)
        papers.cones = [(face, 7), (SEAT, 7), (head, 9)]
    st.storm.near, st.storm.cones = papers.near, papers.cones

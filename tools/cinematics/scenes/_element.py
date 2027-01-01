"""Společný modul devíti filmů k odemčení magických živlů (element_<id>.py).

MÍSTO A POJETÍ
Hráč živel odemyká ve stromu dovedností kdekoli ve světě, proto je film VIZE: začíná a končí bílým zábleskem
a hrdina v ní stojí u Oltáře Sebe před Adinou věží v prologu – tam, kde poprvé dostal magii. Místo je skutečná
herní mapa `Location(st, "prologue")` (game/data/maps/prologue.txt): oltář `!` na dlážděném náměstíčku
(20.5, -8.5), věž `Q` (13.5, -3.5) severozápadně, runový kámen `N` a lucerna na sloupu severně od oltáře,
řeka s mostem na jihu. Hrdina stojí 1,9 m západně od oltáře natočený k jihovýchodu (FACE): oltář má vlevo
před sebou, lucernu a runový kámen vlevo, Adinu věž přímo za zády, vpravo před ním je volné místo pro kameru.
Pozice kamer se zadávají v hrdinově soustavě (P, D, ringh: +x před ním, +y vlevo, z nahoru).
Vývoz z Godotu v prologu vynechává stromy a keře z okraje mapy (T, Y, k), proto je modul sází sám na stejná
políčka stejnými modely, variantou, natočením a měřítkem jako hra (grid_world.gd → _batch). Za okraj mapy přidává
řídký les a v dálce kopce a hory (far_hills, far_mountain), aby se kamera nedívala do prázdné pláně.
Denní dobu a počasí si každá vize ladí podle živlu (jde o vizi, ne o herní okamžik).

SPOLEČNÁ STAVBA (každý film, 5,5–6 s)
  záblesk  0,0–0,45 s   bílá se rozplyne (vstup do vize)
  nádech   do ~1,9 s    hrdina se soustředí, zavřené oči, dech; první znamení živlu
  zrod     ~1,9–3,8 s   živel se zrodí a projeví svou povahu, hrdina žasne
  ovládnutí ~3,8–konec  hrdina živel zkrotí a ovládne, radost; titulek se jménem živlu
  záblesk  posledních 0,4 s   bílá (návrat do hry)
Tři záběry, každý film ale s vlastním pohybem kamery, světlem, choreografií hrdiny a chováním živlu.

SCÉNÁŘE ZÁBĚRŮ (čas – kamera – děj – světlo)
OHEŇ (6,0 s) – soumrak, rudé slunce nízko nad obzorem, teplé ladění.
  0,0–1,9  blízký záběr zboku zpředu, pomalý nájezd: v dlani se rozdmýchá plamínek, za ním tvář se zavřenýma
           očima; kamera se pak zvedne k tváři, hrdina otevře oči.
  1,9–3,6  podhled zepředu zleva, věž za hrdinou: plamen se vzepne jako had do výšky tří metrů vedle tváře,
           hrdina ucukne a pak ho vede vztyčenou dlaní; jiskry, oranžové světlo na tváři.
  3,6–6,0  oblet z pravé strany dopředu: hrdina máchne dlaní, plamen se stočí v ohnivý kruh kolem něj, pak ho
           stáhne do ohnivé koule nad hlavou a zazubí se; oltář v popředí, déšť jisker.
LED (6,0 s) – mrazivé ráno, studené modré světlo, padá sníh.
  0,0–1,8  pohled svrchu, kamera se otáčí a klesá: od hrdinových nohou se po dlažbě rozlézá jinovatka,
           z úst mu jde pára.
  1,8–3,9  jízda nízko nad zemí obloukem dopředu: kolem hrdiny ve spirále vyrůstají ledové krystaly a projíždějí
           popředím; hrdina se otočí ke kameře a s úžasem je sleduje.
  3,9–6,0  makro vločky u dlaně, pak jeřáb nahoru a dozadu: nad dlaní se skládá šesticípá vločka, kamera odhalí
           zahradu krystalů kolem oltáře; hrdina se rozzáří.
VÍTR (6,0 s) – jasné odpoledne, svěží zelená, stromy se ohýbají.
  0,0–1,5  dlouhé ohnisko z boku: listí se zvedá ze země, hrdina se zavřenýma očima nastavuje tvář větru.
  1,5–6,0  jediný stoupající oblet o 300°: listí a světlé pruhy větru krouží ve víru, hrdina se otáčí s kamerou,
           rozpaží a směje se; u lucerny kamera přeletí blíž a výš, skončí vysoko nad vírem a oltářem.
STÍN (6,0 s) – soumrak přechází v noc, fialová, lucerny.
  0,0–1,9  polodetail ze tří čtvrtin, pomalý nájezd; tvář hřeje lucerna, oči zavřené.
  1,9–3,9  vysoký celek zezadu přes oltář: po dlažbě se k hrdinovi plazí stíny, světlo luceren a krystalu se
           v proudech jisker stahuje do černé koule v jeho dlani, lucerny zhasínají, nebe tmavne.
  3,9–6,0  podhled zepředu zprava s nájezdem: hrdina drží černou kouli s fialovým lemem vedle tváře, stín ho
           obtáčí kolem nohou, oči mu růžově blýsknou; sevře pěst, koule zmizí a lucerny se znovu rozsvítí.
BLESK (5,5 s) – bouře, tmavé nebe, déšť, záblesky.
  0,0–1,3  široký podhled zpředu zprava: nad věží se tmí, vzdálený blesk, hrdina zvedne hůl k nebi.
  1,3–2,5  detail drahokamu hole: jiskření, pak do hole udeří rozvětvený blesk (bílý záblesk, třes).
  2,5–5,5  záběr přes oltář s krystalem v popředí, kamera z ruky klesá: blesk přeskakuje z hole na krystal
           oltáře, lucernu a runový kámen (řetězí se jako ve hře), volná dlaň jiskří, hrdina se zubí;
           nakonec hůl skloní a výboje doznějí.
JED (6,0 s) – nazelenalé šero, přízemní výpary.
  0,0–1,9  makro dlaně shora: v dlani bublá a roste zelená kapka.
  1,9–3,9  nízký záběr na dlažbu: kapky padají a tříští se, rozlévá se bublající louže a stoupá z ní pára;
           ostrost se přesune na hrdinu nahoře.
  3,9–6,0  nájezd zepředu zprava: hrdina zvedne dlaň a jed z louže se ve stočené stužce vytáhne zpátky do koule
           nad dlaní; mazaný úsměv.
ZEMĚ (6,0 s) – prašné teplé odpoledne.
  0,0–1,6  kamera na zemi u hrdinových bot: hrdina se napřáhne a udeří holí do země, kamera se otřese, prach,
           zlatě žhnoucí praskliny.
  1,6–3,6  jeřáb vzhůru: z prasklin v dlažbě se zvedají kamenné kvádry.
  3,6–6,0  podhled s obletem zprava dopředu: kameny krouží nad hrdinovou hlavou, on máchne dlaní dolů a kameny
           dopadnou kolem něj do kruhu jako menhiry; prach, hrdina hrdě přikývne.
SVĚTLO (6,0 s) – noc před svítáním až východ slunce.
  0,0–1,9  zezadu přes rameno proti tmavému lesu: v dlani roste světýlko.
  1,9–3,9  kamera se zvedá a obtáčí hrdinu: světlo vystoupá nad hlavu a rozlije se kruhovou vlnou po kraji,
           kudy projde, tam svítá.
  3,9–6,0  podhled zepředu, věž a ranní nebe za hrdinou: z koule nad dlaní se rozbíhají paprsky, stoupají
           jiskry, hrdina se šťastně usmívá.
ARKÁNA (6,0 s) – fialový soumrak, barva čisté magie.
  0,0–1,8  jízda za krystalem oltáře (rozostřené popředí), krystal pulzuje, hrdina se na něj dívá a otevře oči.
  1,8–4,0  shora zepředu: hrdina prstem kreslí do vzduchu před hrudí runu za runou, vzniká oblouk glyfů.
  4,0–6,0  stoupající spirála: na dlažbě se rozzáří magický kruh, runy se roztočí, vystoupají a slijí se do
           drahokamu hole; kamera odhalí celý kruh u oltáře.
"""
from __future__ import annotations

import math

import bmesh
import bpy
import numpy as np

from film import fx, kit, puppet
from film.puppet import Actor
from film.timeline import clamp, ease, key, lerp, noise, pulse, ramp
from film.world import Location

V = kit.Vector
TAU = math.tau
#: Kam se hrdina dívá (stupně, 0 = k +X): k jihovýchodu, oltář má vlevo před sebou, Adinu věž přímo za zády.
FACE = -35.0

#: Jména živlů podle hry (game/data/skills/skill_tree.json).
NAMES = {
    "arcane": ("Arkána", "Arcane"), "fire": ("Oheň", "Fire"), "ice": ("Led", "Ice"),
    "lightning": ("Blesk", "Lightning"), "earth": ("Země", "Earth"), "poison": ("Jed", "Poison"),
    "wind": ("Vítr", "Wind"), "light": ("Světlo", "Light"), "shadow": ("Stín", "Shadow"),
}


# ---- obecné pomůcky ------------------------------------------------------------------------------

def smooth(x):
    """Plynulý náběh 0 → 1 (číslo i pole numpy)."""
    x = np.clip(x, 0.0, 1.0) if isinstance(x, np.ndarray) else clamp(x)
    return x * x * (3 - 2 * x)


def ring(center, radius: float, angle_deg: float, height: float) -> kit.Vector:
    """Bod na kružnici kolem center (úhel 0 = +X, 90 = +Y) ve výšce height nad center.z."""
    a = math.radians(angle_deg)
    return V((center.x + math.cos(a) * radius, center.y + math.sin(a) * radius, center.z + height))


#: Hrdinova soustava: počátek u jeho nohou, x dopředu, y doleva (nastaví Film.build_all).
_HERO = {"at": V((0, 0, 0)), "face": 0.0}


def P(local, y: float | None = None, z: float | None = None) -> kit.Vector:
    """Bod zadaný v hrdinově soustavě (x dopředu, y doleva, z nahoru) → svět."""
    x, y, z = (local if y is None else (local, y, z))
    a = math.radians(_HERO["face"])
    c, s = math.cos(a), math.sin(a)
    h = _HERO["at"]
    return V((h.x + c * x - s * y, h.y + s * x + c * y, h.z + z))


def D(x: float, y: float, z: float = 0.0) -> kit.Vector:
    """Směr zadaný v hrdinově soustavě → směr ve světě."""
    return P(x, y, z) - _HERO["at"]


def ringh(st, radius: float, angle_deg: float, height: float) -> kit.Vector:
    """Bod na kružnici kolem hrdiny; úhel v jeho soustavě (0 = před ním, 90 = vlevo)."""
    return ring(st.H, radius, angle_deg + _HERO["face"], height)


def ground_z(st, x: float, y: float) -> float:
    """Výška herního terénu pod bodem (paprsek shora)."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = st.scene.ray_cast(depsgraph, V((x, y, 30.0)), V((0, 0, -1)))
    return loc.z if hit else 0.0


def palette(names) -> np.ndarray:
    return fx.colors(names)


def grad(stops: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Barvy podél přechodu stops (K×4) pro h v 0..1 (N) → N×4."""
    k = len(stops) - 1
    x = np.clip(h, 0, 1) * k
    i = np.minimum(x.astype(int), k - 1)
    f = (x - i)[:, None]
    return stops[i] * (1 - f) + stops[i + 1] * f


class Dots(fx.Cloud):
    """Mrak čtverečků, který každý snímek celý naplní scéna (polohy, velikosti, barvy)."""

    def show(self, pos, size, color) -> None:
        n = min(len(pos), self.count)
        self.pos[:n], self.size[:n], self.color[:n] = pos[:n], size[:n], color[:n]
        self.size[n:] = 0.0

    def hide(self) -> None:
        self.size[:] = 0.0

    def near_fade(self, cam, near: float = 0.35, far: float = 0.9) -> None:
        """Čtverečky těsně u kamery zmizí, aby nezakryly obraz."""
        dist = np.linalg.norm(self.pos - np.array(tuple(cam), np.float32), axis=1)
        self.size *= np.clip((dist - near) / (far - near), 0.0, 1.0)


class Ribbons:
    """Stužky z úseček: blesky, paprsky, pruhy větru, stíny, praskliny, tahy run.

    Každá úsečka je čtyřúhelník mezi body a, b se šířkami a barvami (alfa = síla u sčítaných). Natáčí se ke
    kameře, nebo leží naplocho na zemi (flat). Scéna každý snímek vymaže (clear) a nakreslí znovu.
    """

    def __init__(self, st, count: int, additive: bool = True, name: str = "ribbons") -> None:
        self.count, self.n = count, 0
        f32 = np.float32
        self.a, self.b = np.zeros((count, 3), f32), np.zeros((count, 3), f32)
        self.wa, self.wb = np.zeros(count, f32), np.zeros(count, f32)
        self.ca, self.cb = np.ones((count, 4), f32), np.ones((count, 4), f32)
        self.flat = np.zeros(count, bool)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([(0, 0, 0)] * (count * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(count)])
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        self.mesh = mesh
        material = kit.flat_material("FilmFlatAdd", additive=True) if additive else kit.flat_material("FilmFlat")
        self.obj = st.add(name, mesh, material, shadow=False)
        st.tickers.append(self)

    def clear(self) -> None:
        self.n = 0

    def seg(self, a, b, wa, wb, ca, cb, flat: bool = False) -> None:
        if self.n >= self.count:
            return
        i = self.n
        self.a[i], self.b[i], self.wa[i], self.wb[i] = a, b, wa, wb
        self.ca[i], self.cb[i], self.flat[i] = ca, cb, flat
        self.n += 1

    def line(self, points, widths, colors, flat: bool = False) -> None:
        """Lomená čára: points N×3, widths N, colors N×4."""
        points = np.asarray(points, np.float32)
        m = min(len(points) - 1, self.count - self.n)
        if m <= 0:
            return
        s = slice(self.n, self.n + m)
        self.a[s], self.b[s] = points[:m], points[1:m + 1]
        self.wa[s], self.wb[s] = widths[:m], widths[1:m + 1]
        self.ca[s], self.cb[s] = colors[:m], colors[1:m + 1]
        self.flat[s] = flat
        self.n += m

    def tick(self, st) -> None:
        n = self.n
        verts = np.zeros((self.count, 4, 3), np.float32)
        cols = np.zeros((self.count, 4, 4), np.float32)
        if n:
            cam = np.array(tuple(st.cam.matrix_world.translation), np.float32)
            a, b = self.a[:n], self.b[:n]
            d = b - a
            view = cam - (a + b) * 0.5
            side = np.cross(d, view)
            flat_side = np.cross(d, np.array((0, 0, 1), np.float32))
            side = np.where(self.flat[:n, None], flat_side, side)
            side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-6
            ha, hb = (side * self.wa[:n, None] * 0.5), (side * self.wb[:n, None] * 0.5)
            verts[:n, 0], verts[:n, 1], verts[:n, 2], verts[:n, 3] = a - ha, a + ha, b + hb, b - hb
            cols[:n, 0], cols[:n, 1] = self.ca[:n], self.ca[:n]
            cols[:n, 2], cols[:n, 3] = self.cb[:n], self.cb[:n]
        self.mesh.vertices.foreach_set("co", verts.ravel())
        self.mesh.color_attributes["Color"].data.foreach_set("color", cols.ravel())
        self.mesh.update()


def jagged(a, b, depth: int, rough: float, rng) -> np.ndarray:
    """Klikatá čára mezi a a b (půlení s posunem): blesk, prasklina."""
    pts = np.array([a, b], np.float32)
    for level in range(depth):
        mids = (pts[:-1] + pts[1:]) * 0.5
        span = np.linalg.norm(pts[1:] - pts[:-1], axis=1, keepdims=True)
        mids += rng.normal(size=mids.shape).astype(np.float32) * span * rough
        out = np.empty((len(pts) * 2 - 1, 3), np.float32)
        out[0::2], out[1::2] = pts, mids
        pts = out
    return pts


def _paint_faces(mesh, colors) -> None:
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    data = np.zeros((len(mesh.loops), 4), np.float32)
    for poly in mesh.polygons:
        c = kit.col(colors[poly.index % len(colors)])
        data[poly.loop_start:poly.loop_start + poly.loop_total] = c
    layer.data.foreach_set("color", data.ravel())


def crystal_mesh(name: str, sides: int = 6, radius: float = 0.12, height: float = 1.0, tip: float = 0.3,
                 colors=("ice", "cyan", "white", "sky")):
    """Ledový krystal: šestiboký hranol se špičkou, stěny střídají barvy (fasety). Stojí na z = 0."""
    verts = []
    for k in range(sides):
        a = k / sides * TAU
        verts.append((math.cos(a) * radius, math.sin(a) * radius, 0.0))
    for k in range(sides):
        a = k / sides * TAU
        verts.append((math.cos(a) * radius * 0.92, math.sin(a) * radius * 0.92, height * (1 - tip)))
    verts.append((0.0, 0.0, height))
    faces = [(k, (k + 1) % sides, sides + (k + 1) % sides, sides + k) for k in range(sides)]
    faces += [(sides + k, sides + (k + 1) % sides, 2 * sides) for k in range(sides)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    _paint_faces(mesh, colors)
    return mesh


def block_mesh(name: str, size, colors):
    """Kvádr se středem uprostřed (kámen, který se může točit kolem sebe)."""
    sx, sy, sz = (s / 2 for s in size)
    verts = [(x, y, z) for z in (-sz, sz) for y in (-sy, sy) for x in (-sx, sx)]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    _paint_faces(mesh, colors)
    return mesh


def sphere_mesh(name: str, colors, u: int = 10, v: int = 6):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0)
    bm.to_mesh(mesh)
    bm.free()
    _paint_faces(mesh, colors)
    return mesh


def disc_mesh(name: str, rings: int, segments: int, colors, wobble: float = 0.0, seed: int = 0, alpha=None):
    """Plochá kruhová skvrna na zem (jinovatka, louže, světelná vlna) o poloměru 1, barvy po ploškách.

    alpha = (vnitřní, vnější) alfa po kružnicích pro sčítané světelné prstence; jinak plné barvy.
    """
    rng = np.random.default_rng(seed)
    wob = 1 + wobble * (rng.random(segments) - 0.5) * 2
    verts = [(0.0, 0.0, 0.0)]
    for r in range(1, rings + 1):
        rr = r / rings
        for s in range(segments):
            a = s / segments * TAU
            w = 1 + (wob[s] - 1) * rr
            verts.append((math.cos(a) * rr * w, math.sin(a) * rr * w, 0.0))
    faces = []
    for s in range(segments):
        faces.append((0, 1 + s, 1 + (s + 1) % segments))
    for r in range(1, rings):
        base0, base1 = 1 + (r - 1) * segments, 1 + r * segments
        for s in range(segments):
            faces.append((base0 + s, base1 + s, base1 + (s + 1) % segments, base0 + (s + 1) % segments))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    data = np.zeros((len(mesh.loops), 4), np.float32)
    cols = palette(colors)
    for poly in mesh.polygons:
        data[poly.loop_start:poly.loop_start + poly.loop_total] = cols[rng.integers(0, len(cols))]
        if alpha is not None:
            for li in range(poly.loop_start, poly.loop_start + poly.loop_total):
                vi = mesh.loops[li].vertex_index
                rr = 0.0 if vi == 0 else ((vi - 1) // segments + 1) / rings
                data[li, 3] = alpha(rr)
    layer.data.foreach_set("color", data.ravel())
    return mesh


# ---- místo -------------------------------------------------------------------------------------------

def _map_rows() -> list[str]:
    text = (kit.GAME / "data" / "maps" / "prologue.txt").read_text(encoding="utf-8")
    return [row for row in text.splitlines() if row]


ROADSIDE = set("=cspPB")


def dress(st) -> list:
    """Doplní stromy a keře z okraje mapy (vývoz je vynechává), les za okrajem a hory v dálce."""
    rows = _map_rows()
    height, width = len(rows), len(rows[0])
    at = lambda x, z: rows[z][x] if 0 <= z < height and 0 <= x < len(rows[z]) else ""
    swaying = []
    for z, row in enumerate(rows):
        for x, ch in enumerate(row):
            kind = {"T": "tree", "Y": "conifer", "k": "bush"}.get(ch)
            if not kind:
                continue
            if kind != "bush" and any(at(x + dx, z + dz) in ROADSIDE for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
                continue
            seed = x * 31 + z * 17
            scale = 0.72 + (seed % 5) * 0.05
            ox = oz = 0.0
            if x in (0, width - 1) or z in (0, height - 1):
                variation = ((x * 29 + z * 17) % 13) / 12.0
                if kind != "bush":
                    scale *= lerp(0.84, 1.32, variation)
                ox, oz = (variation - 0.5) * 0.26, (0.5 - variation) * 0.26
            name = kind if kind == "bush" else f"{kind}_{seed % 3}"
            obj = st.model(name, (x + 0.5 + ox, -(z + 0.5 + oz), 0.0), rot=seed % 360, scale=scale)
            if kind != "bush":
                swaying.append(obj)
    # les za okrajem mapy: hustý u okraje, dál řidne
    rng = np.random.default_rng(11)
    for z in range(-9, height + 9):
        for x in range(-9, width + 9):
            if 0 <= x < width and 0 <= z < height:
                continue
            gap = max(-x - 1, x - width, -z - 1, z - height, 0)
            if rng.random() > 0.75 - gap * 0.07:
                continue
            kind = "conifer" if rng.random() < 0.55 else "tree"
            obj = st.model(f"{kind}_{rng.integers(0, 3)}", (x + 0.5 + rng.normal() * 0.3, -(z + 0.5 + rng.normal() * 0.3), 0.0),
                           rot=float(rng.integers(0, 360)), scale=float(0.8 + rng.random() * 0.55))
            if gap < 3:
                swaying.append(obj)
    # kopce a hory v dálce kolem dokola
    center = V((13.0, -10.5, 0.0))
    for i, (name, dist) in enumerate((("far_mountain_0", 150), ("far_hills_0", 105), ("far_mountain_1", 165),
                                      ("far_hills_1", 110), ("far_mountain_2", 150), ("far_hills_0", 100),
                                      ("far_mountain_0", 170), ("far_hills_1", 115))):
        angle = i * 45 + 20
        pos = ring(center, dist, angle, 0.0)
        st.model(name, (pos.x, pos.y, -0.5), rot=angle + 90 + 90, scale=1.0)
    return swaying


# ---- film ---------------------------------------------------------------------------------------------

class Film:
    """Kostra jednoho filmu. Potomci doplní look(), build() a frame()."""

    duration = 6.0
    seed = 3

    def build_all(self, st) -> None:
        st.place = Location(st, "prologue")
        bpy.context.view_layer.update()
        st.altar = st.place.find("altar")[0]
        hx, hy = st.altar.x - 1.9, st.altar.y
        st.H = V((hx, hy, ground_z(st, hx, hy)))
        st.face = FACE
        _HERO["at"], _HERO["face"] = st.H.copy(), FACE
        st.P = P
        st.altar.z = ground_z(st, st.altar.x, st.altar.y - 0.9)
        st.tower = V((13.5, -3.5, 0.0))
        st.post = V((18.95, -5.5, 1.85))          # lucerna na sloupu u oltáře
        st.stone = V((19.5, -3.5, 1.2))           # runový kámen
        st.crystal = st.altar + V((0.02, 0.3, 1.6))   # střed krystalu na oltáři (vrchol 1,8 m, změřeno paprskem)
        st.lamp_base = [lamp.data.energy for lamp in st.place.lamps]
        st.trees = dress(st)
        st.wind(st.trees, 1.0)
        st.windy = st.tickers[-1]
        st.hero = Actor(st, "hero", seed=self.seed)
        self.build(st)

    def frame_all(self, st, t: float) -> None:
        st.hero.at(st.H, facing=st.face)
        st.focus(None)
        self.frame(st, t)
        eye = st.cam.matrix_world.translation
        for item in st.tickers:
            if isinstance(item, Dots):
                item.near_fade(eye)
        flash = max(key(t, [(0.0, 1.0), (0.45, 0.0, "out")]), key(t, [(self.duration - 0.4, 0.0), (self.duration, 1.0, "in")]))
        st.fade(flash, "white")

    def lamps(self, st, level: float) -> None:
        for lamp, base in zip(st.place.lamps, st.lamp_base):
            lamp.data.energy = base * level

    def build(self, st) -> None:
        raise NotImplementedError

    def frame(self, st, t: float) -> None:
        raise NotImplementedError


def cam(st, at, look, fov: float, shake: float = 0.0, t: float = 0.0, roll: float = 0.0) -> None:
    if shake:
        look = V(look) + V((noise(t * 9, 41), noise(t * 9, 42), noise(t * 9, 43))) * shake
        at = V(at) + V((noise(t * 7, 44), noise(t * 7, 45), noise(t * 7, 46))) * shake * 0.4
    st.camera(at, look, fov, roll)


def focus_on(st, at, target, fstop: float = 1.8) -> None:
    st.focus((V(target) - V(at)).length, fstop)


# ======================================================================================================
# OHEŇ
# ======================================================================================================

class Fire(Film):
    duration = 6.0
    seed = 3

    def build(self, st) -> None:
        st.sun(222, 9, "amber", 0.95, (0.26, 0.17, 0.27))
        st.rimlight(40, 12, "orange", 0.35)
        st.sky("amber", "violet", "salmon")
        st.fog(0.7, 4.0, 120.0, "salmon")
        st.grade((1.0, 0.9, 0.82))
        self.n, self.nc = 1000, 300
        st.flame = Dots(st, self.n, additive=False, name="flame")
        st.core = Dots(st, self.nc, additive=True, name="core")
        st.embers = fx.Particles(st, 900, additive=True, gravity=0.8, drag=0.7, name="embers")
        st.fglow = fx.Glow(st, color="amber", size=0.4, power=0.0)
        st.flamp = st.lamp(st.H, "orange", 0.0, radius=0.3)
        rng = np.random.default_rng(5)
        self.r = rng.random((self.n, 4)).astype(np.float32)
        self.dirs = rng.normal(size=(self.n, 3)).astype(np.float32)
        self.dirs /= np.linalg.norm(self.dirs, axis=1, keepdims=True)
        self.body = palette(["yellow", "amber", "orange", "red", "wine"])
        self.hot = palette(["white", "yellow", "amber"])

    def palm(self, st, t):
        return st.P(V((key(t, [(0, 0.3), (1.9, 0.32), (2.4, 0.42)]), key(t, [(0, -0.55), (1.9, -0.56), (2.4, -0.6)]),
                         key(t, [(0, 0.84), (1.9, 0.87), (2.4, 1.22), (3.6, 1.3)]))))

    def flame(self, st, t, palm):
        """Body plamene: kořen v dlani → vzepnutý had → ohnivý kruh → koule nad dlaní."""
        H, n, r = st.H, self.n, self.r
        u = (r[:, 0] + t * (1.5 + r[:, 1])) % 1.0
        grow = key(t, [(0.3, 0.0), (1.8, 0.15, "out"), (1.95, 0.16), (2.45, 2.7, "back"), (3.6, 2.4)])
        k = clamp(grow / 2.7)
        base = np.array(tuple(palm), np.float32) + np.array((0, 0, 0.02), np.float32)
        pos = np.empty((n, 3), np.float32)
        rear = (0.45 + 0.45 * math.sin(t * 2.3 - 0.8)) * k
        pos[:, 2] = base[2] + grow * u
        fwd_off = rear * u ** 2 + 0.22 * k * u * np.sin(u * 3.0 + t * 4.5)
        left_off = -0.25 * k * u ** 1.5 + 0.16 * k * u * np.cos(u * 2.3 + t * 3.7)
        f, l = D(1, 0), D(0, 1)
        pos[:, 0] = base[0] + fwd_off * f.x + left_off * l.x
        pos[:, 1] = base[1] + fwd_off * f.y + left_off * l.y
        width = (0.035 + 0.17 * k) * (1 - u) ** 0.55 + 0.01
        pos += self.dirs * width[:, None] * r[:, 2:3]
        heat = u * (0.65 + 0.35 * r[:, 2])
        size = (0.011 + 0.03 * k) * (1 - u) ** 0.5 + 0.005
        w_ring = ramp(t, 3.4, 3.75)
        if w_ring > 0:
            head = math.radians(key(t, [(3.4, -60.0), (5.2, 470.0, "inout")]) + st.face)
            length = TAU * 0.85 * smooth((t - 3.4) / 0.6)
            ang = head - length * r[:, 0]
            v = (r[:, 1] + t * 2.2) % 1.0
            radius = 1.3 + 0.08 * np.sin(ang * 3 + t * 5)
            ring_pos = np.empty((n, 3), np.float32)
            ring_pos[:, 0] = H.x + np.cos(ang) * radius + self.dirs[:, 0] * 0.07
            ring_pos[:, 1] = H.y + np.sin(ang) * radius + self.dirs[:, 1] * 0.07
            ring_pos[:, 2] = H.z + 0.3 + v * 0.6 * (1 - 0.5 * r[:, 2]) + 0.1 * np.sin(ang * 2 + t * 3)
            pos = pos * (1 - w_ring) + ring_pos * w_ring
            heat = heat * (1 - w_ring) + (v * 0.85 + r[:, 3] * 0.15) * w_ring
            size = size * (1 - w_ring) + (0.04 * (1 - v) ** 0.6 + 0.007) * w_ring
        w_ball = ramp(t, 4.9, 5.4)
        if w_ball > 0:
            center = np.array(tuple(P(V((0.25, -0.28, 1.72)))), np.float32)
            spin = t * 4.0 + r[:, 0] * TAU
            rad = 0.17 * np.sqrt(r[:, 2]) * (1 + 0.12 * math.sin(t * 9))
            v = (r[:, 1] + t * 2.5) % 1.0
            ball = np.stack([np.cos(spin) * rad, np.sin(spin) * rad, (r[:, 3] - 0.5) * 0.26 + v * 0.2], axis=1) + center
            pos = pos * (1 - w_ball) + ball * w_ball
            heat = heat * (1 - w_ball) + (np.sqrt(r[:, 2]) * 0.55 + v * 0.4) * w_ball
            size = size * (1 - w_ball) + (0.03 * (1 - v * 0.7) + 0.008) * w_ball
        return pos, heat, size, u, grow, w_ring

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        palm = self.palm(st, t)
        # --- hrdina
        hand = palm.copy()
        if t >= 3.6:
            ang = key(t, [(3.6, -10.0), (4.1, -75.0), (4.6, 35.0), (4.9, -20.0)])
            up = smooth((t - 4.85) / 0.4)
            sweep = ring(P(0, 0, 0.82), 0.5, ang + st.face, 0.0)
            hand = sweep.lerp(P(V((0.2, -0.3, 1.45))), up)
            hero.set(twist=0.5 * ang * (1 - up))
        hero.set(reach_b=tuple(hand), hand_b="open")
        if t < 1.5:
            hero.set(eyes="closed", nod=-0.45, head=4, mouth="neutral", lean=4)
        elif t < 1.9:
            hero.set(eyes="half", nod=-0.4, lean=3)
        if 1.9 <= t < 3.6:
            hero.set(**puppet.gasp(t - 1.95, 0.9))
            if t > 2.6:
                hero.set(eyes="wide", mouth="smile", brows=(2, 0))
            hero.watch(palm + V((0.3, -0.1, 1.2)))
        if t >= 3.6:
            hero.set(mouth="grin" if t > 4.9 else "smile", eyes="happy" if t > 5.2 else "open", brows=(1.5, 0))
            hero.watch(P(V((0.25, -0.28, 1.8))) if t > 4.9 else hand + D(0.6, 0, 0))
        # --- plamen
        pos, heat, size, u, grow, w_ring = self.flame(st, t, palm)
        alive = ramp(t, 0.35, 0.9)
        color = grad(self.body, heat)
        color[:, 3] = 1.0
        st.flame.show(pos, size * alive, color)
        nc = self.nc
        core_c = grad(self.hot, heat[:nc] * 1.4)
        core_c[:, 3] = 1.2 * np.clip(1 - heat[:nc] * 1.3, 0, 1) * alive
        st.core.show(pos[:nc], size[:nc] * 0.8 * alive, core_c)
        middle = V(tuple(pos[: n // 3].mean(axis=0))) if (n := self.n) else palm
        k = clamp(grow / 2.7)
        power = (25 + 300 * max(k, w_ring)) * alive * (1 + 0.25 * noise(t * 11, 7))
        st.flamp.location, st.flamp.data.energy = middle, power
        st.fglow.at, st.fglow.size = middle, 0.3 + 1.2 * max(k * 0.7, w_ring)
        st.fglow.power = (0.15 + 0.25 * max(k, w_ring)) * alive
        if alive > 0.2:
            tips = pos[u > 0.8] if w_ring < 0.5 else pos[::40]
            if len(tips):
                f = int(t * 24)
                for j in range(2):
                    st.embers.emit(2 if t < 1.9 else 9, tuple(tips[(f * 7 + j * 13) % len(tips)]), speed=0.8,
                                   color=["yellow", "amber", "orange"], size=0.016 if t < 1.9 else 0.022, life=1.3,
                                   push=(0, 0, 0.5), jitter=0.04)
        # --- kamera
        if t < 1.9:
            k = smooth(t / 1.9)
            at = palm + D(1.0, -0.6, 0.14).lerp(D(0.78, -0.46, 0.12), k)
            tilt = smooth((t - 1.2) / 0.7)
            look = palm.lerp(P(0.26, 0, 1.15), 0.3 + 0.3 * tilt)       # plamen v dlani i tvář za ním
            cam(st, at, look, 44)
            focus_on(st, at, palm.lerp(P(0.26, 0, 1.15), tilt), 2.0)
        elif t < 3.6:
            k = smooth((t - 1.9) / 1.7)
            at = P(V((3.6, -1.2, 0.4)).lerp(V((4.1, -1.5, 0.6)), k))     # sloup ohně vedle tváře, věž za hrdinou
            look = P(V((0.3, -0.3, 1.35)).lerp(V((0.4, -0.45, 1.85)), smooth((t - 2.0) / 0.9)))
            cam(st, at, look, 70, shake=0.03 * pulse(t, 2.0, 0.8), t=t)
            focus_on(st, at, P(V((0.35, -0.2, 1.4))), 2.8)
        else:
            ang = key(t, [(3.6, -48.0), (d, 4.0, "inout")])
            at = ringh(st, key(t, [(3.6, 4.4), (d, 3.9)]), ang, key(t, [(3.6, 1.15), (d, 1.45)]))
            cam(st, at, P(0.15, -0.1, key(t, [(3.6, 1.2), (4.8, 1.25), (5.5, 1.5)])), 50)
            focus_on(st, at, P(V((0, 0, 1.2))), 2.4)


# ======================================================================================================
# LED
# ======================================================================================================

class Ice(Film):
    duration = 6.0
    seed = 4

    def build(self, st) -> None:
        st.sun(140, 22, "ice", 0.95, (0.27, 0.36, 0.52))
        st.rimlight(320, 18, "white", 0.4)
        st.sky("ice", "sky", "cyan")
        st.fog(0.65, 4.0, 110.0, "mist")
        st.grade((0.86, 0.95, 1.06))
        H = st.H
        rng = np.random.default_rng(8)
        st.frost = st.add("frost", disc_mesh("frost", 5, 40, ["ice", "cyan", "sky", "ice", "mist", "cyan"], 0.35, 3),
                          st.toon, at=P(V((0, 0, 0.018))), shadow=False)
        st.frost.scale = (0.001,) * 3
        self.crystals = []
        gold = math.radians(137.5)
        for i in range(30):
            radius = 0.95 + 1.95 * math.sqrt(i / 30)
            angle = i * gold + 0.6
            x, y = H.x + math.cos(angle) * radius, H.y + math.sin(angle) * radius
            if abs(x - st.altar.x) < 1.05 and abs(y - st.altar.y) < 0.85:
                continue
            height = 0.45 + 1.4 * rng.random() * (0.5 + 0.5 * radius / 3.4)
            mesh = crystal_mesh(f"crystal{i}", 6, 0.07 + 0.06 * rng.random() + 0.03 * height, height, 0.3,
                                ("ice", "cyan", "white", "sky", "ice", "mist"))
            obj = st.add("crystal", mesh, st.toon, at=(x, y, H.z - 0.02))
            tilt_dir = math.atan2(y - H.y, x - H.x)
            tilt = math.radians(12 + 22 * rng.random())
            self.crystals.append((obj, 1.75 + 0.06 * len(self.crystals) * (0.8 + 0.4 * rng.random()), tilt_dir, tilt,
                                  float(rng.random())))
        # tři velké krystaly za hrdinou
        for j, (dx, dy, h) in enumerate(((-1.3, 0.9, 2.3), (-1.6, -0.5, 1.8), (-0.9, 1.7, 1.5))):
            mesh = crystal_mesh(f"big{j}", 6, 0.2, h, 0.28, ("ice", "sky", "white", "cyan"))
            obj = st.add("crystal", mesh, st.toon, at=P(V((dx, dy, -0.02))))
            self.crystals.append((obj, 3.0 + 0.2 * j, math.atan2(dy, dx), math.radians(10), 0.5))
        st.ice_lamp = st.lamp(P(V((0, 0, 0.6))), "cyan", 0.0, radius=1.0)
        # vločka: šest ramen z malých krystalů
        st.flake = []
        for k in range(6):
            arm = crystal_mesh(f"flake{k}", 4, 0.022, 0.2, 0.35, ("white", "ice", "cyan"))
            obj = st.add("flake", arm, kit.flat_material("FilmFlatSolid"), shadow=False)
            st.flake.append(obj)
            for side in (-1, 1):
                twig = st.add("twig", crystal_mesh(f"twig{k}{side}", 4, 0.012, 0.07, 0.4, ("white", "ice")),
                              kit.flat_material("FilmFlatSolid"), shadow=False)
                twig.parent = obj
                twig.location = (0, 0, 0.12)
                twig.rotation_euler = (0, math.radians(50 * side), 0)
        st.fglow = fx.Glow(st, color="cyan", size=0.3, power=0.0)
        st.snow = Dots(st, 700, additive=False, name="snow")
        st.breath = fx.Particles(st, 200, additive=False, gravity=0.15, drag=1.6, name="breath")
        st.sparkle = Dots(st, 120, additive=True, name="sparkle")
        self.snow0 = rng.random((700, 3)).astype(np.float32)
        self.spark0 = rng.random((120, 3)).astype(np.float32)

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        # --- jinovatka a krystaly
        frost = key(t, [(0.3, 0.001), (2.2, 2.7, "out"), (d, 3.0)])
        st.frost.scale = (frost, frost, 1)
        st.frost.rotation_euler = (0, 0, 0.3)
        nearest, best = None, 9.0
        for obj, born, direction, tilt, wob in self.crystals:
            g = clamp((t - born) / 0.45)
            s = ease(g, "back") if g > 0 else 0.0
            obj.hide_render = s <= 0.002
            obj.scale = (max(0.2, s) * (0.9 + 0.1 * wob), max(0.2, s) * (0.9 + 0.1 * wob), max(0.001, s))
            obj.rotation_euler = (math.cos(direction + math.pi / 2) * -tilt, math.sin(direction + math.pi / 2) * -tilt, wob * 3)
            if 0 < g < 1 and abs(t - born) < best:
                nearest, best = obj, abs(t - born)
        st.ice_lamp.data.energy = 40 + 110 * ramp(t, 1.8, 3.5)
        # --- vločka nad dlaní
        palm = P(V((0.38, -0.66, key(t, [(0, 0.7), (3.9, 0.74), (4.6, 0.92)]))))
        flake_at = palm + D(0.04, -0.1, 0.25 + 0.03 * math.sin(t * 3))
        grow = ease(clamp((t - 4.0) / 0.9), "back")
        spin = t * 1.4
        for k, arm in enumerate(st.flake):
            arm.hide_render = grow <= 0.01
            arm.location = flake_at
            arm.rotation_euler = (0, k * TAU / 6 + spin, math.radians(80))
            arm.scale = (grow * 1.2,) * 3
        st.fglow.at, st.fglow.size, st.fglow.power = flake_at, 0.25 + 0.3 * grow, 0.35 * grow
        # --- hrdina
        if t < 1.8:
            hero.set(eyes="closed", nod=-0.5, lean=6, crouch=0.08, arm_b=(28, 12, 30), hand_b="open",
                     brows=(0, -1))
        elif t < 3.9:
            hero.set(eyes="wide", mouth="o", brows=(3, -1), arm_b=(22, 25, 28), hand_b="open", lean=-3)
            hero.watch(P(2.0, -1.1 + 1.5 * smooth((t - 1.8) / 2.0) + 0.2 * math.sin(t * 3), 0.9 + 0.3 * smooth((t - 1.8) / 2.0)))
            hero.set(twist=10 * math.sin(t * 2))
        else:
            hero.set(reach_b=tuple(palm), hand_b="open", lean=-2)
            hero.watch(flake_at)
            hero.set(mouth="smile" if t > 4.8 else "o", eyes="happy" if t > 5.3 else "wide", brows=(2.5, 0))
        if t < 1.8:
            k = int(t * 24)
            if k in (6, 7, 8, 28, 29, 30):
                mouth = P(V((0.27, 0, 1.1)))
                st.breath.emit(6, tuple(mouth), speed=0.15, color=["white", "mist"], size=0.035, life=1.2,
                               push=(0.35, 0, 0.05), jitter=0.02)
        # --- sníh (padá kolem kamery i v dálce)
        s0 = self.snow0
        pos = np.empty((700, 3), np.float32)
        pos[:, 0] = H.x - 7 + s0[:, 0] * 14 + 0.2 * np.sin(t + s0[:, 1] * 9)
        pos[:, 1] = H.y - 7 + s0[:, 1] * 14
        pos[:, 2] = H.z + (s0[:, 2] * 6 - t * 0.55) % 6
        snow_c = palette(["white", "ice", "mist"])[(s0[:, 0] * 3).astype(int) % 3]
        snow_c[:, 3] = 0.9
        st.snow.show(pos, np.full(700, 0.016, np.float32) * ramp(t, 0.2, 1.0), snow_c)
        sp = self.spark0
        sp_pos = np.empty((120, 3), np.float32)
        a = sp[:, 0] * TAU
        rr = 0.6 + sp[:, 1] * 3.0
        sp_pos[:, 0], sp_pos[:, 1] = H.x + np.cos(a) * rr, H.y + np.sin(a) * rr
        sp_pos[:, 2] = H.z + 0.1 + sp[:, 2] * 1.6
        twinkle = np.clip(np.sin(t * 6 + sp[:, 2] * 40), 0, 1) ** 4 * ramp(t, 2.0, 3.0)
        sp_c = palette(["white"]).repeat(120, axis=0)
        sp_c[:, 3] = 2.0 * twinkle
        st.sparkle.show(sp_pos, 0.025 * twinkle, sp_c)
        # --- kamera
        if t < 1.8:
            k = smooth(t / 1.8)
            at = P(V((1.9, -1.6, 6.6)).lerp(V((1.35, -1.1, 4.3)), k))
            cam(st, at, P(0.25, -0.05, 0.35), 54, roll=-25 + 40 * k)
        elif t < 3.9:
            k = (t - 1.8) / 2.1
            at = ringh(st, 4.25, -62 + 50 * smooth(k), 0.34 + 0.08 * k)
            cam(st, at, P(0.15, 0, 0.92 + 0.1 * k), 44)
            focus_on(st, at, P(0, 0, 1.0), 2.0)
        else:
            k = smooth((t - 3.9) / 2.1)
            at = (palm + D(0.7, -0.12, 0.08)).lerp(P(4.6, -2.7, 3.9), k)
            look = flake_at.lerp(P(-0.5, 0.1, 0.8), smooth((t - 4.5) / 1.5))
            cam(st, at, look, key(t, [(3.9, 36.0), (d, 50.0)]))
            focus_on(st, at, look, 2.0 + 4 * k)


# ======================================================================================================
# VÍTR
# ======================================================================================================

class Wind(Film):
    duration = 6.0
    seed = 6

    def build(self, st) -> None:
        st.sun(215, 46, "cream", 1.08, (0.4, 0.44, 0.52))
        st.rimlight(30, 22, "white", 0.3)
        st.sky("mist", "sky", "ice")
        st.fog(0.55, 6.0, 130.0, "mist")
        st.grade((0.98, 1.03, 1.0))
        self.n = 520
        rng = np.random.default_rng(12)
        self.r = rng.random((self.n, 6)).astype(np.float32)
        st.leaves = Dots(st, self.n, additive=False, name="leaves")
        st.streaks = Ribbons(st, 400, additive=True, name="streaks")
        st.dust = fx.Particles(st, 500, additive=False, gravity=-0.3, drag=1.2, name="dust")
        self.leaf_colors = palette(["leaf", "lime", "moss", "gold", "amber", "leaf", "glow"])

    def vortex(self, st, t, r, phase_shift=0.0):
        """Poloha listů: na zemi → zvednuté poryvem → kroužící vír → rozprsk."""
        H = st.H
        n = len(r)
        r0 = 0.6 + r[:, 0] * 5.0
        a0 = r[:, 1] * TAU
        lift_t = 0.35 + r0 * 0.16 + r[:, 2] * 0.4      # nejbližší listy se zvednou už v prvním záběru
        lift = np.clip((t - lift_t) / 1.1, 0, 1)
        lift = lift * lift * (3 - 2 * lift)
        spin = np.clip(t - lift_t, 0, None)
        speed = 2.2 + r[:, 3] * 1.5
        ang = a0 + spin * speed * (0.6 + 0.4 * lift) + phase_shift
        radius = r0 * (1 - lift) + (0.75 + r[:, 4] * 1.5 + 0.25 * np.sin(t * 2 + r[:, 5] * 9)) * lift
        height = 0.02 + lift * (0.2 + r[:, 5] * 2.8 + 0.3 * np.sin(spin * 3 + r[:, 0] * 7))
        burst = smooth((t - 5.05) / 0.7)
        radius = radius + burst * (2.0 + r[:, 2] * 5.0)
        height = height + burst * r[:, 3] * 1.5
        pos = np.empty((n, 3), np.float32)
        pos[:, 0] = H.x + np.cos(ang) * radius
        pos[:, 1] = H.y + np.sin(ang) * radius
        pos[:, 2] = H.z + height
        return pos, lift

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        gust = key(t, [(0.0, 1.5), (1.2, 4.0), (3.0, 7.0), (5.2, 9.0), (d, 4.0)])
        st.windy.strength = gust
        # --- hrdina
        if t < 1.5:
            hero.set(eyes="closed", nod=0.35, head=-5, arm_a=(14, 10, 16), arm_b=(18, 8, 22), hand_b="open",
                     mouth="neutral")
        else:
            up = smooth((t - 1.5) / 0.8)
            wave = math.sin(t * 3.0)
            turn = (self.orbit(t) + 40.0) * smooth((t - 1.5) / 0.9)
            facing = math.radians(st.face + turn)
            st.hero.at(H, facing=st.face + turn)

            def hp(x, y, z):
                c, s_ = math.cos(facing), math.sin(facing)
                return (H.x + c * x - s_ * y, H.y + s_ * x + c * y, H.z + z)
            hero.set(reach_b=hp(0.1 + 0.05 * wave, -0.35 - 0.3 * up, 0.75 + 0.6 * up + 0.08 * wave), hand_b="open",
                     reach_a=hp(0.15, 0.3 + 0.22 * up, 0.8 + 0.35 * up - 0.06 * wave), staff_tilt=12 * up,
                     eyes="open" if t < 2.3 else "happy", mouth="smile", nod=0.25 * up, lean=-4 * up)
            if t > 5.05:
                hero.set(**puppet.laugh(t - 5.05, 1.2))
                hero.set(reach_b=hp(0.1, -0.68, 1.4), reach_a=hp(0.1, 0.55, 1.25))
        # --- listí
        pos, lift = self.vortex(st, t, self.r)
        flutter = 0.02 + 0.009 * np.sin(t * 17 + self.r[:, 0] * 40)
        colors = self.leaf_colors[(self.r[:, 5] * len(self.leaf_colors)).astype(int) % len(self.leaf_colors)].copy()
        st.leaves.show(pos, flutter, colors)
        # --- pruhy větru: světlé stužky po šroubovici
        st.streaks.clear()
        strength = ramp(t, 1.3, 2.4) * (1 - 0.6 * smooth((t - 5.2) / 0.8))
        if strength > 0:
            white = palette(["white"])[0]
            for k in range(12):
                head = t * (2.6 + 0.25 * (k % 4)) + k * TAU / 12 * 2.3
                rad = 1.0 + 0.55 * (k % 5) * 0.5 + 0.2 * math.sin(t + k)
                zc = 0.3 + (k * 0.37) % 2.6
                pts, w, c = [], [], []
                for j in range(14):
                    a = head - j * 0.09
                    pts.append((H.x + math.cos(a) * rad, H.y + math.sin(a) * rad, H.z + zc + 0.18 * math.sin(a * 1.5) + j * 0.012))
                    fade = (1 - j / 13) * strength
                    w.append(0.012 + 0.025 * fade)
                    c.append((*white[:3], 0.55 * fade * math.sin(min(1.0, j / 3) * math.pi / 2 + 0.2)))
                st.streaks.line(np.array(pts), np.array(w), np.array(c, np.float32))
        if 0.4 < t < 5.6:
            k = int(t * 24)
            a = (k * 2.399) % TAU
            st.dust.emit(5, tuple(H + V((math.cos(a) * 2.5, math.sin(a) * 2.5, 0.05))), speed=0.6,
                         color=["tan", "peach", "mist"], size=0.03, life=1.0,
                         push=(-math.sin(a) * 1.5, math.cos(a) * 1.5, 0.4))
        # --- kamera
        if t < 1.5:
            k = smooth(t / 1.5)
            at = P(V((1.5, -6.45, 0.42)).lerp(V((1.25, -6.1, 0.5)), k))
            cam(st, at, P(0.1, 0, 0.9), 28)
            focus_on(st, at, P(0, 0, 1.0), 1.6)
        else:
            ang = self.orbit(t)
            radius = key(t, [(3.2, 4.3), (3.7, 2.4), (4.1, 2.4), (4.6, 4.3)])  # sloup lucerny zůstane za kamerou
            height = key(t, [(1.5, 0.6), (3.0, 1.5), (3.6, 3.0), (4.4, 3.5), (5.3, 4.3), (d, 5.0)])  # nad lucernou
            at = ringh(st, radius, ang, height)
            cam(st, at, P(0, 0, key(t, [(1.5, 1.0), (d, 0.6)])), key(t, [(1.5, 46.0), (d, 60.0)]))
            focus_on(st, at, P(0, 0, 1.0), 2.6)

    def orbit(self, t: float) -> float:
        """Úhel kamery kolem hrdiny (v jeho soustavě) při obletu."""
        return -78.0 - 300.0 * ease((t - 1.5) / (self.duration - 1.5), "inout")


# ======================================================================================================
# STÍN
# ======================================================================================================

class Shadow(Film):
    duration = 6.0
    seed = 7

    def build(self, st) -> None:
        st.rimlight(10, 15, "orchid", 0.16)
        H = st.H
        rng = np.random.default_rng(21)
        self.tendrils = []
        for i in range(14):
            a = i / 14 * TAU + rng.normal() * 0.2
            dist = 5.5 + rng.random() * 3.5
            self.tendrils.append((a, dist, 1.9 + rng.random() * 0.7, rng.random() * TAU, 0.5 + rng.random() * 0.5))
        st.dark = Ribbons(st, 900, additive=False, name="tendrils")
        st.motes = Dots(st, 600, additive=True, name="motes")
        st.cloak = Dots(st, 700, additive=False, name="cloak")
        st.orb = st.add("orb", sphere_mesh("orb", ["black", "night", "black", "plum"]), kit.flat_material("FilmFlatSolid"),
                        shadow=False)
        st.orb_rim = Dots(st, 90, additive=True, name="orbrim")
        st.eyes = Dots(st, 2, additive=True, name="eyes")
        st.oglow = fx.Glow(st, color="violet", size=0.5, power=0.0)
        st.warm = st.lamp(P(V((0.9, 0.9, 1.6))), "amber", 25.0, radius=0.4)
        st.fill = st.lamp(P(V((1.4, -1.5, 1.5))), "orchid", 0.0, radius=0.6)
        self.mote_r = rng.random((600, 4)).astype(np.float32)
        self.cloak_r = rng.random((700, 4)).astype(np.float32)
        self.sources = [V(l.location) for l in st.place.lamps] + [st.crystal]

    def light(self, st, t):
        night = smooth((t - 1.9) / 2.0)
        st.sun(222, 4 - 6 * night, "salmon", 0.45 * (1 - night) + 0.05, kit.mix("dusk", "night", night)[:3])
        st.sky(kit.mix("salmon", "plum", night)[:3], kit.mix("navy", "black", night)[:3],
               kit.mix("violet", "night", night)[:3])
        st.fog(0.75, 3.0, 90.0 - 40 * night, kit.mix("dusk", "plum", night)[:3])
        st.grade(kit.mix((1.0, 0.95, 1.0), (0.85, 0.8, 1.0), night)[:3])
        return night

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        night = self.light(st, t)
        relight = smooth((t - 5.1) / 0.5)
        swallow = smooth((t - 2.2) / 1.5)
        level = (1 - swallow) + relight * 1.1
        self.lamps(st, level)
        st.warm.data.energy = 25.0 * (1 - swallow) + 30 * relight
        palm = P(V((0.22, -0.66, key(t, [(0, 0.8), (2.0, 0.84), (3.0, 0.88)]))))
        orb_at = palm + V((0, 0, 0.17))
        # --- plazící se stíny
        st.dark.clear()
        black = palette(["black", "night", "plum"])
        crawl = []
        for i, (a, dist, arrive, ph, wid) in enumerate(self.tendrils):
            g = smooth((t - 1.8) / (arrive - 1.8 + 1e-3))
            if g <= 0:
                continue
            rise = smooth((t - 3.3) / 1.0)
            seg = 22
            pts = np.empty((seg, 3), np.float32)
            ws = np.empty(seg, np.float32)
            cs = np.empty((seg, 4), np.float32)
            for j in range(seg):
                s = j / (seg - 1)                         # 0 u hrdiny (špička), 1 na začátku
                reach = dist * (1 - g)                    # kam už špička dolezla
                rr = reach + s * (dist - reach) * 0.7
                wig = 0.35 * math.sin(s * 7 + ph + t * 2.5) * (0.4 + s)
                ang = a + wig / max(0.8, rr)
                px, py = H.x + math.cos(ang) * rr, H.y + math.sin(ang) * rr
                pz = H.z + 0.02
                if rise > 0:                              # stíny se stočí těsně kolem hrdinových nohou
                    spin = a + t * 2.2 + s * 2.5
                    cr = 0.55 + 0.6 * s
                    px = px * (1 - rise) + (H.x + math.cos(spin) * cr) * rise
                    py = py * (1 - rise) + (H.y + math.sin(spin) * cr) * rise
                pts[j] = (px, py, pz)
                ws[j] = (0.05 + 0.22 * s) * wid * (1 - 0.8 * relight) * (1 - 0.4 * rise)
                cs[j] = black[j % 3]
                cs[j, 3] = 0.92 * (1 - relight)
            st.dark.line(pts, ws, cs, flat=True)
            crawl.append(pts[0])
        # --- jiskry světla stahované do dlaně
        mr = self.mote_r
        src_index = (mr[:, 0] * len(self.sources)).astype(int)
        src = np.array([tuple(self.sources[i]) for i in src_index], np.float32)
        phase = np.clip((t - 2.2 - mr[:, 1] * 1.3) / 0.9, 0, 1)
        target = np.array(tuple(orb_at), np.float32)
        mid = (src + target) * 0.5 + np.stack([np.zeros(600), np.zeros(600), 0.8 + mr[:, 2]], axis=1)
        p = phase[:, None]
        pos = (1 - p) ** 2 * src + 2 * (1 - p) * p * mid + p ** 2 * target
        pos += (np.stack([np.sin(t * 5 + mr[:, 3] * 9), np.cos(t * 4 + mr[:, 2] * 7), np.zeros(600)], axis=1) * 0.05)
        vis = ((phase > 0) & (phase < 1)).astype(np.float32)
        mc = palette(["amber", "yellow", "orchid", "pink"])[(mr[:, 3] * 4).astype(int) % 4]
        mc[:, 3] = 1.6 * vis
        st.motes.show(pos, 0.03 * vis * (1 - 0.6 * phase), mc)
        # --- černá koule
        grow = smooth((t - 2.4) / 1.4) * (1 - 0.75 * smooth((t - 5.05) / 0.3))
        pulse_ = 1 + 0.08 * math.sin(t * 7)
        st.orb.hide_render = grow < 0.01
        st.orb.location = orb_at
        st.orb.scale = (0.13 * grow * pulse_,) * 3
        st.orb.rotation_euler = (0, 0, t * 2)
        rim_a = np.linspace(0, TAU, 90, endpoint=False) + t * 3
        _, up, fwd = st.camera_axes()
        right = st.camera_axes()[0]
        rr = 0.13 * grow * pulse_ * 1.15
        rim = np.array(tuple(orb_at), np.float32) + np.outer(np.cos(rim_a), tuple(right)) * rr + np.outer(np.sin(rim_a), tuple(up)) * rr
        rim -= np.array(tuple(fwd), np.float32) * 0.0
        rc = palette(["orchid", "violet", "pink"])[np.arange(90) % 3]
        rc[:, 3] = 1.4 * grow
        st.orb_rim.show(rim, np.full(90, 0.012 * (grow > 0.05)), rc)
        st.oglow.at, st.oglow.size, st.oglow.power = orb_at, 0.6 * grow, 0.25 * grow
        st.fill.data.energy = 45.0 * max(smooth((t - 2.4) / 1.4), 0.0)
        # --- plášť ze stínu
        cr = self.cloak_r
        wrap = smooth((t - 3.6) / 0.8) * (1 - smooth((t - 5.1) / 0.6))
        ang = cr[:, 0] * TAU + t * (1.5 + cr[:, 1])
        hh = cr[:, 2] ** 1.6 * 0.9
        rad = 0.5 + 0.35 * (1 - cr[:, 2]) + 0.08 * np.sin(t * 3 + cr[:, 3] * 9)
        cpos = np.stack([H.x + np.cos(ang) * rad, H.y + np.sin(ang) * rad, H.z + 0.05 + hh], axis=1)
        cc = black[(cr[:, 3] * 3).astype(int) % 3].copy()
        cc[:, 3] = 0.85
        st.cloak.show(cpos, (0.01 + 0.014 * (1 - cr[:, 2])) * wrap, cc)
        # --- hrdina
        if t < 1.9:
            hero.set(eyes="closed", nod=-0.15, head=6, mouth="neutral", arm_b=(10, 15, 12))
        else:
            hero.set(reach_b=tuple(palm), hand_b="open" if t < 5.05 else "fist")
            hero.watch(orb_at)
            hero.set(brows=(0, 2.5), eyes="half" if t > 3.9 else "open", lean=2)
            if t > 4.4:
                hero.set(mouth="smile")
            if t > 5.05:
                hero.set(**puppet.nod(t - 5.1, 0.8))
        glint = pulse(t, 4.2, 1.2, 0.3)
        head = hero.head_world()
        eye_pos = np.array([tuple(head + D(0.255, s, -0.03)) for s in (0.108, -0.108)], np.float32)
        ec = palette(["pink", "pink"])
        ec[:, 3] = 2.5 * glint
        st.eyes.show(eye_pos, np.full(2, 0.018 * (glint > 0.02)), ec)
        # --- kamera
        if t < 1.9:
            k = smooth(t / 1.9)
            hc = P(0.26, 0, 1.15)
            at = hc + D(3.3, -2.0, 0.1).lerp(D(2.7, -1.65, 0.05), k)
            cam(st, at, hc + D(0, 0, -0.14), 40)
            focus_on(st, at, hc, 1.6)
        elif t < 3.9:
            k = smooth((t - 1.9) / 2.0)
            at = P(V((-4.6, 3.0, 3.6)).lerp(V((-4.9, 1.6, 3.3)), k))
            cam(st, at, P(1.0, -0.6, 0.2), 54)
        else:
            k = smooth((t - 3.9) / 2.1)
            at = P(V((2.65, -2.15, 0.6)).lerp(V((2.2, -1.8, 0.75)), k))
            cam(st, at, P(0.12, -0.32, 1.0), 46)
            focus_on(st, at, P(0.2, -0.2, 1.1), 2.0)


# ======================================================================================================
# BLESK
# ======================================================================================================

class Lightning(Film):
    duration = 5.5
    seed = 8

    def build(self, st) -> None:
        st.rimlight(30, 25, "ice", 0.45)
        st.bolts = Ribbons(st, 1400, additive=True, name="bolts")
        st.rain = Ribbons(st, 600, additive=False, name="rain")
        st.sparks = fx.Particles(st, 600, additive=True, gravity=-3.0, drag=0.5, name="sparks")
        st.strike_lamp = st.lamp(st.P(V((0, 0, 2.5))), "ice", 0.0, radius=0.5)
        st.sky_lamp = st.lamp(st.P(V((-6, 3, 14))), "ice", 0.0, radius=3.0)
        st.gglow = fx.Glow(st, color="yellow", size=0.3, power=0.0)
        rng = np.random.default_rng(31)
        self.rain0 = rng.random((600, 3)).astype(np.float32)
        self.core = palette(["white"])[0]
        self.halo = palette(["yellow"])[0]
        self.blue = palette(["ice"])[0]

    def bolt(self, st, a, b, seed: int, width: float, power: float, depth: int = 6, branches: int = 3) -> None:
        rng = np.random.default_rng(seed)
        pts = jagged(a, b, depth, 0.22, rng)
        self._draw(st, pts, width, power)
        for k in range(branches):
            i = int(rng.integers(len(pts) // 5, len(pts) * 4 // 5))
            start = pts[i]
            direction = (np.array(b, np.float32) - np.array(a, np.float32))
            length = np.linalg.norm(direction) * (0.15 + 0.2 * rng.random())
            off = rng.normal(size=3).astype(np.float32)
            off[2] = -abs(off[2]) * 0.5 if direction[2] < 0 else off[2]
            end = start + (direction / (np.linalg.norm(direction) + 1e-6) * 0.6 + off * 0.5) * length
            sub = jagged(start, end, depth - 2, 0.3, rng)
            self._draw(st, sub, width * 0.55, power * 0.7)

    def _draw(self, st, pts, width, power) -> None:
        n = len(pts)
        fade = np.linspace(1.0, 0.75, n)
        halo = np.tile(self.halo, (n, 1))
        halo[:, 3] = 0.45 * power * fade
        st.bolts.line(pts, np.full(n, width * 4.0), halo)
        core = np.tile(self.core, (n, 1))
        core[:, 3] = 2.5 * power * fade
        st.bolts.line(pts, np.full(n, width), core)

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        strike = 1.62
        flash = max(pulse(t, strike - 0.02, 0.45, 0.08), 0.6 * pulse(t, 0.55, 0.25, 0.2), 0.5 * pulse(t, 3.3, 0.2, 0.2))
        st.sun(222, 30, "ice", 0.28 + 1.3 * flash, kit.mix((0.13, 0.15, 0.25), (0.5, 0.52, 0.65), flash)[:3])
        st.sky(kit.mix("slate", "mist", flash)[:3], kit.mix("black", "slate", flash)[:3], kit.mix("night", "ash", flash)[:3])
        st.fog(0.85, 2.0, 55.0, kit.mix("slate", "mist", flash)[:3])
        st.grade(kit.mix((0.72, 0.78, 0.95), (1.05, 1.05, 1.1), flash)[:3])
        self.lamps(st, 1.0)
        st.sky_lamp.data.energy = 6000 * flash
        # --- hrdina
        raise_ = smooth((t - 0.85) / 0.55) * (1 - smooth((t - 4.4) / 0.5))
        hero.set(arm_a=(20 + 150 * raise_, 20 - 10 * raise_, 12 + 6 * raise_), staff_rot=-8 * raise_,
                 brows=(0, 3), mouth="frown" if t < 1.5 else "neutral")
        hero.watch(P(V((0.4, 0.2, 6.0))) if t < 2.4 else P(V((0.8, 1.6, 1.5))))
        recoil = pulse(t, strike, 0.6, 0.1)
        if recoil > 0:
            hero.set(flash=0.85 * recoil, crouch=0.25 * recoil, eyes="wide", mouth="open", lean=-6 * recoil)
        # řetěz jako ve hře: hůl → krystal oltáře → lucerna → runový kámen; volná dlaň jiskří
        chain = [st.crystal, st.post + V((0, 0, 0.05)), st.stone + V((0, 0, 0.25))]
        links = [ramp(t, 2.55, 2.7, "linear"), ramp(t, 3.05, 3.2, "linear"), ramp(t, 3.55, 3.7, "linear")]
        if 2.4 < t < 4.6:
            st.hero.at(H, facing=st.face + 22 * smooth((t - 2.3) / 0.4))
            side = smooth((t - 2.3) / 0.4) * raise_         # hůl odkloněná do strany, ať paže nezakrývá tvář
            hero.set(reach_b=tuple(P(0.3, -0.62, 1.05)), hand_b="open", mouth="grin", eyes="open",
                     arm_a=(170 - 40 * side, 10 + 5 * side, 18 + 52 * side), staff_tilt=-20 * side)
            hero.watch(chain[0] if t < 3.0 else (chain[1] if t < 3.6 else chain[2]))
        if t >= 4.4:
            hero.set(**puppet.cast(t - 4.4, 1.1))
            if t > 5.0:
                hero.set(mouth="smile", eyes="happy")
        # --- blesky
        st.bolts.clear()
        top = hero.staff_top()
        frame_no = int(t * 24)
        if 0.5 < t < 0.75:                                    # vzdálený blesk za věží
            self.bolt(st, st.tower + V((-9, 14, 30)), st.tower + V((-7, 15, 0)), 900 + frame_no // 2, 0.35, 1.0, 6, 4)
        if strike <= t < strike + 0.5:
            self.bolt(st, top + V((-4.0, 3.0, 26.0)), top, 1000 + frame_no // 2, 0.12, 1.0 - 0.6 * (t - strike), 7, 5)
        if 3.25 < t < 3.45:
            self.bolt(st, st.tower + V((12, 22, 30)), st.tower + V((14, 21, 0)), 1200 + frame_no, 0.3, 0.8, 6, 3)
        if 0.9 < t < strike:                                  # jiskření na drahokamu
            for k in range(3):
                rng = np.random.default_rng(frame_no * 7 + k)
                end = np.array(tuple(top), np.float32) + rng.normal(size=3).astype(np.float32) * 0.18
                self._draw(st, jagged(tuple(top), end, 3, 0.35, rng), 0.008, 0.8 * ramp(t, 0.9, 1.4))
        if strike + 0.25 < t < 4.75:
            power = 1.0 if t < 4.5 else (4.75 - t) / 0.25
            hand = hero.hand_world("b")
            self.bolt(st, tuple(hand), tuple(hand + V((0.05, -0.12, 0.22))), 4000 + frame_no, 0.01, 0.6 * power, 2, 0)
            start = top
            last = None
            for j, (goal, grown) in enumerate(zip(chain, links)):
                if grown <= 0:
                    break
                end = start.lerp(goal, grown)
                self.bolt(st, tuple(start), tuple(end), 2000 + j * 500 + frame_no, 0.03 - 0.005 * j, power, 5, 2)
                if grown >= 1 and frame_no % 2 == 0:
                    st.sparks.emit(8, tuple(goal), speed=2.0, color=["white", "yellow", "ice"], size=0.02, life=0.5)
                start, last = goal, end
            if last is not None:
                st.strike_lamp.location = last
            st.strike_lamp.data.energy = 220 * power * (0.7 + 0.3 * noise(t * 20, 3))
        elif strike <= t <= strike + 0.25:
            st.strike_lamp.location = top
            st.strike_lamp.data.energy = 900 * (1 - (t - strike) / 0.25)
        else:
            st.strike_lamp.data.energy = 60 * ramp(t, 0.9, 1.5) * (0.6 + 0.4 * noise(t * 25, 2)) if t < strike else 0.0
        if strike <= t < strike + 0.08:
            st.sparks.emit(60, tuple(top), speed=3.0, color=["white", "yellow", "ice"], size=0.025, life=0.7)
        st.gglow.at = top
        st.gglow.size = 0.25 + 0.9 * pulse(t, strike, 0.6, 0.05) + 0.15 * ramp(t, 0.9, 1.5)
        st.gglow.power = 0.3 * ramp(t, 0.9, 1.4) + 0.8 * pulse(t, strike, 0.6, 0.05)
        # --- déšť
        st.rain.clear()
        r0 = self.rain0
        x = H.x - 6 + r0[:, 0] * 12
        y = H.y - 6 + r0[:, 1] * 12
        z = H.z + (r0[:, 2] * 7 - t * 9.0) % 7
        a = np.stack([x, y, z], axis=1)
        b = a + np.array((0.04, 0.02, -0.28), np.float32)
        rc = np.tile(palette(["mist"])[0], (600, 1))
        rc[:, 3] = 0.55
        st.rain.a[:600], st.rain.b[:600] = a, b
        st.rain.wa[:600] = st.rain.wb[:600] = 0.008
        st.rain.ca[:600] = st.rain.cb[:600] = rc
        st.rain.flat[:600] = False
        st.rain.n = 600
        # --- kamera
        if t < 1.3:
            k = smooth(t / 1.3)
            at = P(V((4.9, -4.5, 0.45)).lerp(V((4.3, -3.9, 0.55)), k))
            cam(st, at, P(-0.6, 0.3, 2.3), 56)
            focus_on(st, at, P(0, 0, 1.3), 3.5)
        elif t < 2.5:
            k = smooth((t - 1.3) / 1.2)
            gem = P(0.12, 0.3, 2.12)
            at = gem + D(0.8, -0.95, -1.0).lerp(D(0.95, -1.2, -1.1), k)
            cam(st, at, gem + D(-0.05, 0.05, 0.5), 44, shake=0.12 * pulse(t, strike, 0.6, 0.05), t=t)
            focus_on(st, at, gem, 2.2)
        else:
            k = smooth((t - 2.5) / 3.0)
            at = ringh(st, 4.7 - 0.5 * k, 72 - 10 * k, 1.9 - 0.4 * k)
            cam(st, at, P(-0.3, 0.6, 1.25), 58, shake=0.04 + 0.08 * pulse(t, 3.3, 0.3, 0.2), t=t)
            focus_on(st, at, P(0, 0, 1.1), 3.0)


# ======================================================================================================
# JED
# ======================================================================================================

class Poison(Film):
    duration = 6.0
    seed = 9

    def build(self, st) -> None:
        st.sun(222, 16, "glow", 0.6, (0.17, 0.27, 0.2))
        st.rimlight(30, 20, "lime", 0.4)
        st.sky("moss", "forest", "leaf")
        st.fog(0.7, 3.0, 70.0, "moss")
        st.grade((0.94, 1.02, 0.9))
        H = st.H
        self.pool_at = P(V((0.3, -0.6, 0.0)))
        st.pool = st.add("pool", disc_mesh("pool", 4, 28, ["leaf", "lime", "moss", "leaf", "glow"], 0.45, 5),
                         st.toon, at=self.pool_at + V((0, 0, 0.02)), shadow=False)
        st.orb = st.add("orb", sphere_mesh("porb", ["lime", "leaf", "glow", "lime"]), kit.flat_material("FilmFlatSolid"),
                        shadow=False)
        st.drops = Dots(st, 400, additive=False, name="drops")
        st.bubbles = Dots(st, 260, additive=True, name="bubbles")
        st.mist = Dots(st, 380, additive=False, name="mist")
        st.stream = Ribbons(st, 300, additive=False, name="stream")
        st.glint = Ribbons(st, 300, additive=True, name="glint")
        st.plamp = st.lamp(H, "lime", 0.0, radius=0.4)
        st.pglow = fx.Glow(st, color="lime", size=0.3, power=0.0)
        rng = np.random.default_rng(41)
        self.b0 = rng.random((260, 4)).astype(np.float32)
        self.m0 = rng.random((380, 4)).astype(np.float32)
        self.drip_times = [1.95, 2.2, 2.38, 2.6, 2.78, 2.95, 3.15, 3.32, 3.5]

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        palm = P(V((0.26, -0.6, key(t, [(0, 0.84), (3.9, 0.86), (4.8, 1.12)]))))
        orb_at = palm + V((0.02, 0, key(t, [(0, 0.05), (3.9, 0.06), (4.8, 0.2)])))
        swell = key(t, [(0.3, 0.0), (1.8, 0.075, "out"), (3.6, 0.05), (4.4, 0.04), (5.4, 0.12, "out"), (d, 0.11)])
        wob = 1 + 0.12 * math.sin(t * 11) * (swell > 0)
        st.orb.hide_render = swell < 0.005
        st.orb.location = orb_at
        st.orb.scale = (swell * wob, swell / wob, swell * (1 + 0.1 * math.sin(t * 7)))
        st.orb.rotation_euler = (0, 0, t * 1.5)
        # --- louže
        fill = smooth((t - 2.05) / 1.6)
        drain = smooth((t - 4.0) / 1.4)
        pr = 0.02 + 0.95 * fill * (1 - 0.92 * drain)
        st.pool.scale = (pr, pr * 0.85, 1)
        st.pool.hide_render = pr < 0.03
        st.pool.rotation_euler = (0, 0, 0.2 + 0.05 * math.sin(t))
        # --- kapky
        drops_pos, drops_size, drops_col = [], [], []
        green = palette(["lime", "leaf", "glow"])
        ground = self.pool_at.z + 0.03
        for i, born in enumerate(self.drip_times):
            age = t - born
            if age < 0:
                continue
            start = orb_at + V((0.01 * math.sin(i), 0.01 * math.cos(i), -swell))
            fall = 0.5 * 9.0 * age * age
            if start.z - fall > ground:
                p = start - V((0, 0, fall))
                for k in range(3):
                    drops_pos.append(tuple(p + V((0, 0, 0.025 * k))))
                    drops_size.append(0.022 - 0.006 * k)
                    drops_col.append(green[0])
            else:
                hit = math.sqrt(2 * (start.z - ground) / 9.0)
                since = age - hit
                if since < 0.35:
                    for k in range(10):
                        a = k / 10 * TAU + i
                        sp = since * 1.4
                        drops_pos.append((start.x + math.cos(a) * sp, start.y + math.sin(a) * sp,
                                          ground + 3.2 * since - 12 * since * since))
                        drops_size.append(0.014 * (1 - since / 0.35))
                        drops_col.append(green[k % 3])
        if drops_pos:
            dc = np.array(drops_col, np.float32)
            dc[:, 3] = 1.0
            st.drops.show(np.array(drops_pos, np.float32), np.array(drops_size, np.float32), dc)
        else:
            st.drops.hide()
        # --- bubliny na louži i v kouli
        b0 = self.b0
        life = (b0[:, 0] + t * (0.9 + b0[:, 1])) % 1.0
        on_pool = b0[:, 3] < 0.7
        a = b0[:, 2] * TAU
        rad = np.sqrt(b0[:, 1]) * pr * 0.85
        bx = np.where(on_pool, self.pool_at.x + np.cos(a) * rad, orb_at.x + np.cos(a) * swell * 0.8)
        by = np.where(on_pool, self.pool_at.y + np.sin(a) * rad, orb_at.y + np.sin(a) * swell * 0.8)
        bz = np.where(on_pool, ground + 0.01 + life * 0.05, orb_at.z + (life - 0.5) * swell * 1.6)
        bsize = np.where(on_pool, 0.022 * np.sin(life * math.pi) * (pr > 0.1), 0.018 * np.sin(life * math.pi) * (swell > 0.01))
        bc = palette(["glow", "lime", "white"])[(b0[:, 3] * 3).astype(int) % 3]
        bc[:, 3] = np.where(life > 0.92, 1.4, 0.6) * np.where(on_pool, clamp((pr - 0.1) / 0.5), 1.0)
        st.bubbles.show(np.stack([bx, by, bz], axis=1), bsize, bc)
        # --- přízemní mlha
        m0 = self.m0
        spread = 0.3 + 1.0 * smooth((t - 2.3) / 2.5)
        ma = m0[:, 0] * TAU + t * 0.15 * (m0[:, 1] - 0.5)
        mr = 0.2 + m0[:, 1] * spread
        mpos = np.stack([self.pool_at.x + np.cos(ma) * mr, self.pool_at.y + np.sin(ma) * mr,
                         ground + 0.03 + m0[:, 2] * 0.12 + 0.03 * np.sin(t + m0[:, 3] * 9)], axis=1)
        mcol = palette(["moss", "leaf", "lime"])[(m0[:, 3] * 3).astype(int) % 3]
        mcol[:, 3] = 0.25
        mist_on = ramp(t, 2.2, 3.0)
        st.mist.show(mpos, (0.012 + 0.022 * m0[:, 2]) * mist_on, mcol)
        # --- stužka jedu z louže zpět do koule
        st.stream.clear()
        st.glint.clear()
        flow = smooth((t - 3.95) / 0.5) * (1 - smooth((t - 5.6) / 0.4))
        if flow > 0:
            for strand in range(3):
                seg = 40
                s = np.linspace(0, 1, seg)
                head = np.clip((t - 3.95 - strand * 0.12) / 0.8, 0, 1)
                s = s * head
                ang = s * TAU * 2.0 + t * 4 + strand * TAU / 3
                rad = 0.18 * (1 - s) + 0.03
                base = np.array(tuple(self.pool_at), np.float32)
                top = np.array(tuple(orb_at), np.float32)
                center = base[None, :] * (1 - s[:, None]) + top[None, :] * s[:, None]
                center[:, 2] = base[2] + 0.03 + (top[2] - base[2]) * (s ** 0.8)
                pts = center + np.stack([np.cos(ang) * rad, np.sin(ang) * rad, np.zeros(seg)], axis=1)
                w = (0.045 * (1 - 0.6 * s) + 0.01) * flow
                c = green[(np.arange(seg) // 3) % 3].copy()
                c[:, 3] = 0.95
                st.stream.line(pts, w, c)
                g = np.tile(palette(["glow"])[0], (seg, 1))
                g[:, 3] = 0.9 * flow
                st.glint.line(pts + np.array((0, 0, 0.012), np.float32), w * 0.3, g)
        light = clamp(swell * 8 + fill * 0.6)
        st.plamp.location = orb_at.lerp(self.pool_at + V((0, 0, 0.55)), fill * (1 - drain))
        st.plamp.data.energy = 25 + 70 * light
        st.pglow.at, st.pglow.size, st.pglow.power = orb_at, 0.2 + swell * 3, 0.3 * clamp(swell * 10)
        # --- hrdina
        hero.set(reach_b=tuple(palm), hand_b="open")
        if t < 1.9:
            hero.watch(orb_at)
            hero.set(brows=(1.5, -1), mouth="neutral", lean=6, eyes="half" if t < 0.9 else "open")
        elif t < 3.9:
            hero.watch(self.pool_at)
            hero.set(mouth="o", brows=(2.5, -1), lean=8, head=-5)
        else:
            hero.watch(orb_at if t < 5.0 else P(V((2.0, -1.4, 1.2))))
            hero.set(mouth="smile" if t > 4.8 else "neutral", eyes="half" if t > 5.2 else "open", brows=(0.5, 1.5),
                     head=6 if t > 5.0 else 0)
        # --- kamera
        if t < 1.9:
            k = smooth(t / 1.9)
            at = orb_at + D(0.38, -0.36, 0.5).lerp(D(0.18, -0.48, 0.42), k)
            cam(st, at, orb_at + D(0, 0, -0.02), 44)
            focus_on(st, at, orb_at, 1.2)
        elif t < 3.9:
            k = smooth((t - 1.9) / 2.0)
            at = self.pool_at + D(1.55, -1.25, 0.42).lerp(D(1.75, -1.45, 0.5), k)
            look = (self.pool_at + V((0, 0, 0.15))).lerp(P(0.2, -0.15, 1.12), smooth((t - 3.1) / 0.8))
            cam(st, at, look, 48)
            target = self.pool_at if t < 3.1 else self.pool_at.lerp(P(0.2, 0, 1.15), smooth((t - 3.1) / 0.6))
            focus_on(st, at, target, 1.4)
        else:
            k = smooth((t - 3.9) / 2.1)
            at = P(V((2.9, -3.3, 1.2)).lerp(V((1.95, -2.25, 1.15)), k))
            cam(st, at, P(0.3, -0.2, 0.98), 42)
            focus_on(st, at, P(0.3, -0.2, 1.0), 2.2)


# ======================================================================================================
# ZEMĚ
# ======================================================================================================

class Earth(Film):
    duration = 6.0
    seed = 10

    def build(self, st) -> None:
        st.sun(222, 36, "peach", 1.1, (0.36, 0.3, 0.32))
        st.rimlight(40, 20, "cream", 0.3)
        st.sky("tan", "sky", "peach")
        st.fog(0.7, 4.0, 110.0, "tan")
        st.grade((1.04, 0.98, 0.9))
        H = st.H
        rng = np.random.default_rng(51)
        self.impact = P(V((0.32, 0.3, 0.0)))
        # praskliny
        st.cracks = Ribbons(st, 500, additive=False, name="cracks")
        st.crack_glow = Ribbons(st, 500, additive=True, name="crackglow")
        self.crack_paths = []
        for i in range(9):
            a = i / 9 * TAU + rng.normal() * 0.25
            end = self.impact + V((math.cos(a), math.sin(a), 0)) * (2.4 + rng.random() * 1.4)
            pts = jagged(tuple(self.impact), tuple(end), 4, 0.18, rng)
            pts[:, 2] = H.z + 0.022
            self.crack_paths.append(pts)
        # kameny
        self.stones = []
        colors = [("ash", "dusk", "mist", "ash"), ("rust", "clay", "tan", "rust"), ("dusk", "slate", "ash", "dusk"),
                  ("bark", "umber", "clay", "bark"), ("tan", "rust", "peach", "tan")]
        for i in range(12):
            size = (0.18 + rng.random() * 0.2, 0.16 + rng.random() * 0.2, 0.28 + rng.random() * 0.34)
            obj = st.add("stone", block_mesh(f"stone{i}", size, colors[i % len(colors)]), st.toon)
            a = i / 12 * TAU + 0.3
            self.stones.append(dict(obj=obj, a=a, r0=1.75 + (i % 3) * 0.5, born=1.65 + 0.11 * i + rng.random() * 0.1,
                                    h=0.7 + rng.random() * 1.6, spin=rng.normal(size=3), size=size))
        st.dust = fx.Particles(st, 900, additive=False, gravity=-1.2, drag=2.0, name="dust")
        st.pebbles = fx.Particles(st, 300, additive=False, gravity=-9.0, drag=0.2, name="pebbles")
        st.elamp = st.lamp(self.impact + V((0, 0, 0.3)), "gold", 0.0, radius=0.5)

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        stomp = 1.02
        slam = 5.0
        frame_no = int(t * 24)
        # --- hrdina
        if t < stomp:
            up = smooth((t - 0.2) / 0.7)
            hero.set(arm_a=(20 + 95 * up, 30 + 30 * up, 10), staff_rot=-25 * up, crouch=0.15 * up, lean=-6 * up,
                     eyes="closed" if t < 0.5 else "open", brows=(0, 3 * up), mouth="frown" if t > 0.6 else "neutral")
        elif t < 1.6:
            k = 1 - smooth((t - stomp) / 0.5)
            hero.set(arm_a=(30 + 10 * k, 25, 10), staff_rot=18 * k, crouch=0.35 * k, lean=14 * k, brows=(0, 3),
                     mouth="open" if k > 0.6 else "neutral")
        elif t < 3.6:
            lift = smooth((t - 1.7) / 1.4)
            hero.set(arm_b=(15 + 105 * lift, 25, 20 + 20 * lift), hand_b="open", eyes="wide", mouth="o",
                     brows=(2.5, 0), nod=0.3 * lift)
        elif t < slam:
            hero.set(reach_b=tuple(P(0.15, -0.65, 1.7 + 0.08 * math.sin(t * 3))), hand_b="open", arm_a=(40, 30, 25), mouth="smile",
                     brows=(1, 1), twist=20 * math.sin((t - 3.6) * 2.2))
            hero.watch(P(V((2.0, -0.5 + 0.8 * math.sin((t - 3.6) * 2.2), 1.9 + 0.2 * math.sin(t * 3)))))
        else:
            k = smooth((t - slam) / 0.15)
            back = smooth((t - slam - 0.4) / 0.6)
            hero.set(arm_b=(150 - 130 * k + 10 * back, 25, 75 - 55 * k), hand_b="fist" if back < 0.5 else "open",
                     crouch=0.25 * k * (1 - back), lean=10 * k * (1 - back), mouth="grin" if back < 0.5 else "smile",
                     brows=(1, 2 * (1 - back)), eyes="happy" if t > 5.6 else "open")
            if t > 5.45:
                hero.set(**puppet.nod(t - 5.45, 0.6))
        # --- praskliny
        st.cracks.clear()
        st.crack_glow.clear()
        grow = smooth((t - stomp) / 0.7)
        heal = smooth((t - 5.2) / 0.8)
        dark = palette(["umber", "bark", "night"])
        gold = palette(["gold"])[0]
        for pts in self.crack_paths:
            m = max(2, int(len(pts) * grow))
            if grow <= 0:
                break
            p = pts[:m]
            w = np.linspace(0.07, 0.015, m) * (1 - 0.7 * heal)
            c = dark[np.arange(m) % 3].copy()
            c[:, 3] = 1.0
            st.cracks.line(p, w, c, flat=True)
            g = np.tile(gold, (m, 1))
            g[:, 3] = 0.9 * (1 - heal) * pulse(t, stomp, 2.5, 0.1) + 0.25 * (1 - heal)
            st.crack_glow.line(p + np.array((0, 0, 0.003), np.float32), w * 0.35, g, flat=True)
        st.elamp.data.energy = 160 * pulse(t, stomp, 1.5, 0.05) + 60 * pulse(t, slam + 0.15, 0.8, 0.1)
        # --- kameny
        ground = H.z
        for i, s in enumerate(self.stones):
            obj = s["obj"]
            rise = (t - s["born"]) / 0.7
            if rise <= 0:
                obj.hide_render = True
                continue
            obj.hide_render = False
            up = ease(clamp(rise), "back")
            orbit = smooth((t - 3.5) / 0.6)
            ang = s["a"] + orbit * (t - 3.5) * 1.7
            radius = s["r0"] + orbit * 0.3
            lofty = 1.75 + (s["h"] - 0.7) * 0.5                 # při kroužení nad hlavou, ať nezakrývají hrdinu
            height = -0.6 + (s["h"] + (lofty - s["h"]) * orbit + 0.6) * up + 0.1 * math.sin(t * 2 + i)
            pos = V((H.x + math.cos(ang) * radius, H.y + math.sin(ang) * radius, ground + height))
            rot = V(tuple(s["spin"])) * (t - s["born"]) * 0.8
            if t >= slam:
                land = clamp((t - slam - 0.02 * i) / 0.22)
                a_end = i / 12 * TAU + 0.15
                rest = V((H.x + math.cos(a_end) * 2.15, H.y + math.sin(a_end) * 2.15, ground + s["size"][2] * 0.5 - 0.05))
                if land > 0:
                    w = land * land
                    pos = pos.lerp(rest, w)
                    rot = rot.lerp(V((0, 0, a_end)), smooth(land))
                if 0.95 < land and frame_no % 1 == 0 and t - slam - 0.02 * i < 0.3:
                    st.dust.emit(8, tuple(rest + V((0, 0, 0.05))), speed=1.4, color=["tan", "peach", "ash"], size=0.07,
                                 life=1.2, spread=(1, 1, 0.3), push=(0, 0, 0.3))
            obj.location = pos
            obj.rotation_euler = tuple(rot)
            if 0 < rise < 0.4 and frame_no % 2 == 0:
                st.dust.emit(6, (pos.x, pos.y, ground + 0.05), speed=1.0, color=["tan", "peach", "rust"], size=0.06,
                             life=1.0, spread=(1, 1, 0.4), push=(0, 0, 0.4))
                st.pebbles.emit(3, (pos.x, pos.y, ground + 0.1), speed=2.0, color=["rust", "ash", "clay"], size=0.025,
                                life=0.8, spread=(0.6, 0.6, 1), push=(0, 0, 2.0))
        if stomp <= t < stomp + 0.1:
            for k in range(16):
                a = k / 16 * TAU
                st.dust.emit(6, tuple(self.impact + V((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.05))), speed=0.4,
                             color=["tan", "peach", "ash"], size=0.09, life=1.4, spread=(0.3, 0.3, 0.2),
                             push=(math.cos(a) * 2.8, math.sin(a) * 2.8, 0.2))
        # --- kamera
        shake = 0.09 * pulse(t, stomp, 0.6, 0.05) + 0.05 * pulse(t, slam + 0.15, 0.6, 0.05) + 0.015 * pulse(t, 1.6, 2.2, 0.3)
        if t < 1.6:
            k = smooth(t / 1.6)
            at = P(1.7, -1.55, 0.1)
            look = P(0.2, 0.2, 0.28 + 0.25 * k)
            cam(st, at, look, 52, shake=shake, t=t)
            focus_on(st, at, P(0, 0, 0.3), 1.8)
        elif t < 3.6:
            k = smooth((t - 1.6) / 2.0)
            at = P(V((2.4, -2.5, 0.25)).lerp(V((3.1, -3.4, 2.4)), k))
            cam(st, at, P(0.1, 0, 0.9 + 0.2 * k), 46, shake=shake, t=t)
            focus_on(st, at, P(0, 0, 1.0), 2.6)
        else:
            k = smooth((t - 3.6) / 2.4)
            at = ringh(st, 5.2 - 0.9 * k, -62 + 52 * k, 0.7 + 0.3 * k)
            cam(st, at, P(0.2, 0.1, 1.35), 54, shake=shake, t=t)


# ======================================================================================================
# SVĚTLO
# ======================================================================================================

class Light(Film):
    duration = 6.0
    seed = 11

    def build(self, st) -> None:
        H = st.H
        st.rimlight(180, 20, "peach", 0.0)
        st.orb = st.add("lorb", sphere_mesh("lorb", ["white", "cream", "white", "yellow"]), kit.flat_material("FilmFlatSolid"),
                        shadow=False)
        st.lglow = fx.Glow(st, color="cream", size=0.3, power=0.0)
        st.halo = fx.Glow(st, color="yellow", size=1.0, power=0.0)
        st.sunglow = fx.Glow(st, color="peach", size=12.0, power=0.0)
        st.llamp = st.lamp(H, "cream", 0.0, radius=0.6)
        wave_alpha = lambda rr: max(0.0, 1 - abs(rr - 0.85) / 0.15) ** 1.5
        st.wave = st.add("wave", disc_mesh("wave", 20, 64, ["cream", "yellow", "white"], 0.0, 1, alpha=wave_alpha),
                         kit.flat_material("FilmFlatAdd", additive=True), at=P(V((0, 0, 0.05))), shadow=False)
        st.rays = Ribbons(st, 200, additive=True, name="rays")
        st.motes = Dots(st, 500, additive=True, name="lmotes")
        rng = np.random.default_rng(61)
        self.m0 = rng.random((500, 4)).astype(np.float32)
        self.ray0 = rng.random((24, 3)).astype(np.float32)

    def light(self, st, t):
        dawn = smooth((t - 2.5) / 1.8)
        st.sun(st.face + 10, -4 + 16 * dawn, kit.mix("salmon", "cream", dawn)[:3], 0.03 + 1.1 * dawn,
               kit.mix((0.06, 0.07, 0.17), (0.42, 0.38, 0.48), dawn)[:3])
        st.sky(kit.mix("navy", "peach", dawn)[:3], kit.mix("black", "sky", dawn)[:3], kit.mix("night", "salmon", dawn)[:3])
        st.fog(0.75, 3.0, 110.0, kit.mix("night", "peach", dawn)[:3])
        st.grade(kit.mix((0.72, 0.78, 1.0), (1.06, 1.0, 0.92), dawn)[:3])
        st.rimlight(8, 10, "peach", 0.6 * dawn)
        self.lamps(st, 1.3 * (1 - dawn) + 0.1)
        return dawn

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        dawn = self.light(st, t)
        st.sunglow.at = P(V((140, 6, -2 + 22 * dawn)))
        st.sunglow.size, st.sunglow.power = 18 + 8 * dawn, 0.25 + 0.5 * dawn
        palm = P(V((key(t, [(3.6, 0.35), (4.4, 0.25)]), key(t, [(3.6, -0.45), (4.4, -0.62)]),
                     key(t, [(0, 0.82), (1.9, 0.88), (2.4, 1.1), (3.6, 1.15), (4.4, 1.25)]))))
        rise = smooth((t - 2.0) / 0.8)
        orb_at = palm + D(0.03, 0, 0.08) + D(0.08, -0.05, 0.85) * rise
        size = key(t, [(0.2, 0.0), (1.9, 0.05, "out"), (2.5, 0.12, "back"), (d, 0.13)])
        st.orb.hide_render = size < 0.003
        st.orb.location, st.orb.scale = orb_at, (size * (1 + 0.06 * math.sin(t * 8)),) * 3
        st.lglow.at, st.lglow.size, st.lglow.power = orb_at, 0.15 + size * 6, 0.5 * clamp(size * 15)
        st.halo.at, st.halo.size, st.halo.power = orb_at, 1.2 + 1.5 * rise, 0.18 * rise * (1 - 0.5 * dawn)
        st.llamp.location, st.llamp.data.energy = orb_at, 20 + 400 * clamp(size * 8)
        # --- vlna světla po kraji
        wave_t = (t - 2.45) / 1.6
        st.wave.hide_render = not (0 < wave_t < 1)
        if 0 < wave_t < 1:
            radius = 0.5 + 45 * ease(wave_t, "out") ** 1.2
            st.wave.scale = (radius, radius, 1)
            st.wave.location = P(V((0, 0, 0.05)))
            nodes = st.wave.active_material.node_tree.nodes
        # --- paprsky z koule
        st.rays.clear()
        rays = smooth((t - 3.7) / 0.6)
        if rays > 0:
            cream = palette(["cream"])[0]
            for k in range(24):
                r0 = self.ray0[k]
                a = k / 24 * TAU + t * 0.25
                elev = (r0[0] - 0.4) * 1.2
                direction = V((math.cos(a) * math.cos(elev), math.sin(a) * math.cos(elev), math.sin(elev)))
                length = (0.8 + 1.8 * r0[1]) * rays * (0.85 + 0.15 * math.sin(t * 3 + k))
                b = orb_at + direction * length
                c0 = (*cream[:3], 0.9 * rays)
                c1 = (*cream[:3], 0.0)
                st.rays.seg(tuple(orb_at), tuple(b), 0.02, 0.09 + 0.05 * r0[2], c0, c1)
        # --- jiskry stoupají z trávy
        m0 = self.m0
        on = smooth((t - 2.6 - m0[:, 3] * 1.2) / 0.6)
        a = m0[:, 0] * TAU
        rr = 0.5 + m0[:, 1] * 5.0
        z = H.z + 0.1 + ((m0[:, 2] * 2.5 + t * (0.25 + m0[:, 3] * 0.2)) % 2.5)
        pos = np.stack([H.x + np.cos(a) * rr + 0.1 * np.sin(t + m0[:, 2] * 9), H.y + np.sin(a) * rr, z], axis=1)
        mc = palette(["cream", "yellow", "white", "peach"])[(m0[:, 3] * 4).astype(int) % 4]
        tw = 0.6 + 0.4 * np.sin(t * 5 + m0[:, 1] * 30)
        mc[:, 3] = 1.3 * on * tw
        st.motes.show(pos, 0.018 * on, mc)
        # --- hrdina
        if t < 2.0:
            hero.set(reach_b=tuple(palm), hand_b="open", eyes="closed" if t < 1.2 else "open", nod=-0.3, lean=5,
                     mouth="neutral")
            if t >= 1.2:
                hero.watch(orb_at)
        elif t < 3.9:
            hero.set(reach_b=tuple(palm + V((0, 0, 0.15 * rise))), hand_b="open", mouth="o", eyes="wide", brows=(3, -1))
            hero.watch(orb_at)
        else:
            hero.set(reach_b=tuple(palm + V((0, 0, 0.15))), hand_b="open", mouth="smile", brows=(2, -0.5),
                     eyes="happy" if t > 4.5 else "open", nod=0.35)
            hero.watch(orb_at if t < 4.5 else P(V((2.5, -0.8, 2.0))))
        # --- kamera
        if t < 1.9:
            k = smooth(t / 1.9)
            at = P(V((-2.4, -1.35, 1.0)).lerp(V((-1.85, -1.05, 1.05)), k))
            cam(st, at, P(1.2, -0.45, 1.0), 46)
            focus_on(st, at, P(0.35, -0.45, 0.9), 2.0)
        elif t < 3.9:
            k = smooth((t - 1.9) / 2.0)
            ang = key(t, [(1.9, -150.0), (3.9, -72.0, "inout")])
            at = ringh(st, 3.0 + 2.6 * k, ang, 1.1 + 2.8 * k)
            look = orb_at.lerp(P(2.5, -1.5, 0.3), smooth((t - 2.5) / 1.0) * 0.7)
            cam(st, at, look, 56)
        else:
            k = smooth((t - 3.9) / 2.1)
            at = P(V((2.9, -1.75, 0.95)).lerp(V((2.5, -1.45, 1.05)), k))
            cam(st, at, P(0.15, -0.3, 1.5 + 0.1 * k), 66)
            focus_on(st, at, P(0.2, 0, 1.2), 2.2)


# ======================================================================================================
# ARKÁNA
# ======================================================================================================

class Arcane(Film):
    duration = 6.0
    seed = 12

    def build(self, st) -> None:
        st.sun(222, 14, "peach", 0.75, (0.27, 0.22, 0.4))
        st.rimlight(30, 20, "orchid", 0.45)
        st.sky("salmon", "navy", "violet")
        st.fog(0.6, 4.0, 110.0, "dusk")
        st.grade((1.0, 0.95, 1.04))
        st.runes = Dots(st, 2200, additive=True, name="runes")
        st.circle = Ribbons(st, 900, additive=True, name="circle")
        st.trail = Ribbons(st, 80, additive=True, name="trail")
        st.sparks = fx.Particles(st, 600, additive=True, gravity=0.2, drag=1.2, name="asparks")
        st.cglow = fx.Glow(st, color="orchid", size=0.5, power=0.0)
        st.sglow = fx.Glow(st, color="pink", size=0.3, power=0.0)
        st.alamp = st.lamp(st.crystal, "orchid", 0.0, radius=0.3)
        st.hlamp = st.lamp(st.P(V((0.6, 0, 1.0))), "orchid", 0.0, radius=0.6)
        self.glyphs = [fx.rune(i + 3) for i in range(8)]
        self.count = 8

    def rune_slot(self, st, i, t):
        """Kde visí runa i (kruh kolem hrdiny, pak spirála vzhůru do hole)."""
        H = st.H
        spread = smooth((t - 3.9) / 0.7)
        base = math.radians(lerp(40 - i * 16.4, 40 - i * 45, spread) + st.face)   # zleva doprava, ke kameře
        spin = smooth((t - 4.0) / 0.6) * (t - 4.0) * 2.2
        rise = smooth((t - 4.4) / 1.0)
        merge = smooth((t - 5.15) / 0.35)
        ang = base + spin
        radius = 1.25 * (1 - 0.65 * rise)
        center = H + V((math.cos(ang) * radius, math.sin(ang) * radius, 0.95 + rise * (0.65 + i * 0.08)))
        top = st.hero.staff_top()
        return center.lerp(top, merge), ang, merge

    def frame(self, st, t: float) -> None:
        H, hero, d = st.H, st.hero, self.duration
        crystal = st.crystal
        cp = 0.5 + 0.5 * math.sin(t * 5.0)
        st.cglow.at, st.cglow.size = crystal, 0.35 + 0.25 * cp + 0.3 * ramp(t, 0.6, 1.6)
        st.cglow.power = 0.2 + 0.25 * cp * (1 - 0.5 * ramp(t, 4.0, 5.0))
        st.alamp.data.energy = 30 + 60 * cp
        # --- runy: každá se nakreslí bod po bodu, když k ní dojde prst
        draw0, step = 1.9, 0.26
        pts_all, size_all, col_all = [], [], []
        violet = palette(["orchid", "pink", "white", "violet"])
        _, up, fwd = st.camera_axes()
        right = st.camera_axes()[0]
        finger = None
        for i, glyph in enumerate(self.glyphs):
            start = draw0 + i * step
            progress = clamp((t - start) / step)
            if progress <= 0:
                continue
            center, ang, merge = self.rune_slot(st, i, t)
            tangent = V((-math.sin(ang), math.cos(ang), 0))
            shown = max(1, int(len(glyph) * progress)) if progress < 1 else len(glyph)
            order = sorted(glyph, key=lambda p: (p[1], p[0]))
            cell = 0.045 * (1 - 0.7 * merge)
            for j, (gx, gy) in enumerate(order[:shown]):
                p = center + tangent * ((gx - 2) * cell) + V((0, 0, (3 - gy) * cell))
                pts_all.append(tuple(p))
                fresh = 1.0 if j >= shown - 2 and progress < 1 else 0.0
                size_all.append(cell * 0.45 * (1 + 0.6 * fresh))
                col_all.append(violet[2] if fresh else violet[(i + j) % 2])
            if 0 < progress < 1:
                gx, gy = order[min(shown, len(order) - 1)]
                finger = center + tangent * ((gx - 2) * cell) + V((0, 0, (3 - gy) * cell))
                if st.pulse(2):
                    st.sparks.emit(3, tuple(finger), speed=0.3, color=["pink", "white", "orchid"], size=0.015, life=0.6)
            if 5.15 < t < 5.4 and st.pulse(2):
                st.sparks.emit(6, tuple(center), speed=0.8, color=["pink", "white", "orchid"], size=0.02, life=0.7)
        if pts_all:
            c = np.array(col_all, np.float32)
            c[:, 3] = 1.7
            st.runes.show(np.array(pts_all, np.float32), np.array(size_all, np.float32), c)
        else:
            st.runes.hide()
        # --- kruh na dlažbě
        st.circle.clear()
        glow = smooth((t - 3.6) / 0.9) * (1 - 0.6 * smooth((t - 5.4) / 0.5))
        if glow > 0:
            orchid = palette(["orchid"])[0]
            pink = palette(["pink"])[0]
            for radius, n, width, color, speed in ((1.75, 64, 0.06, orchid, 0.3), (1.45, 56, 0.03, pink, -0.45),
                                                    (0.6, 32, 0.025, pink, 0.6)):
                drawn = smooth((t - 3.6 - radius * 0.15) / 0.7)
                m = max(2, int(n * drawn))
                ang = np.linspace(0, TAU * drawn, m) + t * speed
                pts = np.stack([H.x + np.cos(ang) * radius, H.y + np.sin(ang) * radius, np.full(m, H.z + 0.03)], axis=1)
                c = np.tile(color, (m, 1))
                c[:, 3] = 1.3 * glow
                st.circle.line(pts, np.full(m, width), c, flat=True)
            for k in range(8):                              # glyfy mezi kružnicemi
                a = k / 8 * TAU + t * 0.3
                glyph = self.glyphs[(k + 2) % 8]
                center = V((H.x + math.cos(a) * 1.6, H.y + math.sin(a) * 1.6, H.z + 0.032))
                radial, tangent = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
                cell = 0.028
                for gx, gy in glyph[:: 2]:
                    p = center + tangent * ((gx - 2) * cell) + radial * ((gy - 3) * cell)
                    c0 = (*pink[:3], 1.2 * glow)
                    st.circle.seg(tuple(p - tangent * cell * 0.45), tuple(p + tangent * cell * 0.45), cell, cell, c0, c0, flat=True)
        st.hlamp.data.energy = 120 * glow + 60 * ramp(t, 1.9, 2.5) + 300 * pulse(t, 5.2, 0.6, 0.15)
        st.sglow.at = hero.staff_top()
        st.sglow.size = 0.2 + 1.2 * pulse(t, 5.2, 0.7, 0.2)
        st.sglow.power = 0.15 + 0.7 * pulse(t, 5.2, 0.7, 0.2)
        if 5.2 < t < 5.3:
            st.sparks.emit(40, tuple(hero.staff_top()), speed=2.0, color=["pink", "white", "orchid"], size=0.025, life=1.0)
        # --- stopa prstu
        st.trail.clear()
        # --- hrdina
        if t < 1.9:
            hero.set(eyes="closed" if t < 1.1 else "open", nod=-0.2, mouth="neutral", arm_b=(15, 20, 15))
            hero.watch(crystal)
        elif t < 4.0:
            if finger is None:
                center, _, _ = self.rune_slot(st, min(7, int((t - draw0) / step)), t)
                finger = center
            hero.set(reach_b=tuple(H.lerp(finger, 0.75) + V((0, 0, 0.05))), hand_b="point", brows=(1.5, 1), mouth="neutral")
            hero.watch(finger)
            side = (finger - H).normalized().dot(D(0, 1))
            hero.set(twist=clamp(side * -25, -30, 30))
        else:
            lift = smooth((t - 4.6) / 0.5)
            hero.set(arm_a=(20 + 140 * lift, 20, 10), staff_rot=-6 * lift, arm_b=(30 + 60 * lift, 30, 40),
                     hand_b="open", mouth="smile" if t < 5.2 else "grin", eyes="happy" if t > 5.3 else "open",
                     brows=(2, 0))
            hero.watch(hero.staff_top() if t > 4.7 else P(V((1.0, -0.4, 1.4))))
        # --- kamera
        if t < 1.8:
            k = smooth(t / 1.8)
            head = P(0, 0, 1.15)                                         # krystal oltáře klouže popředím
            away = (crystal - head).normalized()
            side = away.cross(V((0, 0, 1))).normalized()
            at = crystal + away * 1.25 + side * lerp(-0.14, -0.45, k) + V((0, 0, 0.12))
            cam(st, at, head.lerp(crystal, 0.3), 42)
            focus_on(st, at, head, 1.4)
        elif t < 4.0:
            k = smooth((t - 1.8) / 2.2)
            at = P(V((2.6, -1.0, 1.6)).lerp(V((2.2, -1.9, 1.5)), k))     # shora, runy pod tváří
            cam(st, at, P(0.3, 0, 1.0), 50)
            focus_on(st, at, P(0, 0, 1.1), 1.6)
        else:
            k = smooth((t - 4.0) / 2.0)
            at = ringh(st, 3.4 + 2.4 * k, -15 - 35 * k, 1.4 + 4.4 * k)
            cam(st, at, P(0.2, 0, 0.8 - 0.3 * k), 50 + 6 * k)


FILMS = {"fire": Fire, "ice": Ice, "wind": Wind, "shadow": Shadow, "lightning": Lightning, "poison": Poison,
         "earth": Earth, "light": Light, "arcane": Arcane}


def film(element: str):
    """Vrátí (build, frame) pro tenký soubor element_<id>.py."""
    maker = FILMS[element]()
    return maker.build_all, maker.frame_all

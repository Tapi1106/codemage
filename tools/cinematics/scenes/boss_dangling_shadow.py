"""Nástup Stínu Dangling – Propast Ukazatelů, aréna boss_r6. Svítící nit, stín, který se utrhl učni, a prázdná dlaň.

Hráč má pochopit, že odkaz a jeho cíl jsou dvě různé věci: Stín cíl rozdrtí, nit ale zůstane a dál poctivě míří – do prázdna.
Celý film vede jeden a tentýž stín (Cast): nejdřív patří učni, pak se mu na zdi utrhne, sjede přes hranu na podlahu, cestou se
z obrysu učně mění v obrys bosse, slije se u brány do tůně a z ní Stín vyroste. Na konci se vlije zpátky do dlažby a běží k učni.

PŘÍCHOD (hodiny filmu):
   0,0–5,2   PŘÍCHOD: přes hořící pochodeň je vidět, jak učeň vystoupí z dohasínajícího portálu a jde podél niti k jejímu světlu.
   5,2–10,2  STÍN NA ZDI: jeho veliký stín. Učeň zvedne ruku, stín taky. Zamává, stín taky.
  10,2–24,9  JEDEN ZÁBĚR BEZ STŘIHU: učeň chce stín nachytat, ten se opozdí – a když učeň ztuhne, ještě domává. 14,95 se utrhne:
             stojí na zdi sám a učeň pod nohama žádný nemá. 17,1 sjíždí po zdi, láme se přes hranu, 18,6 se na zemi otočí hlavou
             napřed a plazí se před couvající kamerou arénou pod nit. Pochodně kolem něj hasnou, 22,4 otevře oči a odteče k bráně.
DĚJ (hodiny děje běží o LATER vteřin pozadu):
  13,5–18,0  OD ZEMĚ NAHORU: stín doteče k bráně, slije se do tůně a vyroste z ní kápě, lebka a celý plášť.
  18,0–21,5  ŘEV: stáhne se do sebe, rozevře se a zařve. Podhled proti záři Propasti, pomalý oblet, pochodně uhýbají.
  21,5–24,6  ŘEV OD ZEMĚ ZA UČNĚM: jak je proti němu veliký; nápor k nám tlačí nit, plameny i prach.
  24,6–27,2  UČEŇ v náporu větru: přikrčí se za hůl, tvář mu osvítí studené světlo.
  27,2–31,8  PĚST: sevře světlo na konci niti a zase ji otevře. Je prázdná, ruka klesne a nit dál míří do prázdna.
  31,8–35,8  SHORA: Stín se vleje do dlažby, podél niti se rozběhne k učni a zhasne poslední pochodeň. Tma přijde dřív než dotyk –
             hra naváže stínem u brány, ze kterého boss vyroste.
"""
import math

import bpy
import numpy as np
from mathutils import Quaternion

from film import fx, kit, rigs, vfx
from film.creature import Creature
from film.puppet import Actor
from film.timeline import clamp, ease, key, noise, path, ramp, rand, spline
from film.world import Location
from scenes._bossb import Disc

V = kit.Vector

META = {
    "id": "boss_dangling_shadow", "duration": 47.1, "order": 105,
    "title": {"cs": "Stín Dangling", "en": "The Dangling Shadow"},
    "trigger": "boss:dangling_shadow",
    "locations": ["boss_r6"],
    "captions": [
        (1.0, 5.2, "V Propasti Ukazatelů svítí nit. Prý vede k cíli.", "A thread glows in the Abyss of Pointers. They say it leads to a goal."),
        (40.85, 43.55, "Nit zůstala. Její cíl zmizel.", "The thread is still here. Its goal is gone."),
        (43.65, 46.4, "Než po niti půjdeš, zjisti, kam vede.", "Before you follow a thread, find out where it leads."),
    ],
    "sound": {"music": {"file": "boss_dangling_shadow.ogg", "gain": 0.5, "fade_in": 1.2, "fade_out": 1.0}},
}

#: Příchod: začátky záběrů a co se v nich děje. Od TRICK do STORY je to jediný záběr bez střihu.
ARRIVE, WALL, TRICK, STORY = 0.0, 5.2, 10.2, 24.9
PRANK, FREEZE = 11.75, 13.3                      # rychlé zamávání, učeň ztuhne
LAG, SWING_ARM = 0.40, (12.375, 12.54)           # o kolik se stín opozdí; krajní polohy ruky, mezi kterými pak domává sám
LOOSE, SLIDE, SWING, LURK = 14.95, 17.1, 18.6, 22.4      # stín se utrhne, sjíždí po zdi, na zemi se otočí hlavou napřed, pod nití otevře oči
LATER = 11.35                                    # o kolik jsou hodiny děje pozadu za filmem
SPOT = V((17.0, -13.8, 0.0))                     # kde si učeň hraje se stínem: u pochodně před jižní zdí
LOW_SUN = (45.0, 28.0)                           # odkud při tom svítí (azimut, výška)

#: Děj: začátky záběrů na hodinách děje (běží o LATER vteřin pozadu za filmem).
RISE, ROAR, BEHIND, WIND, FIST, RUSH = STORY - LATER, 18.0, 21.5, 24.6, 27.2, 31.8
GROW = 14.2                           # z tůně začne růst tělo
VOICE_IN = 1.15                       # za jak dlouho po začátku řevu se otevře tlama
GRAB, OPEN, LOWER = 28.35, 29.35, 31.0      # pěst sevře světlo, obrácená k nám se otevře a pak klesne
DIVE = RUSH + 0.85                    # Stín se vleje do dlažby
DARK = 35.1                           # stín dosáhne k botám
GATE = V((10.5, -5.5, 0.0))           # kde boss stojí (stejně jako ve hře)
GOAL = V((11.32, -6.36, 2.95))        # světlo na konci niti: vedle jeho lebky, na dosah levé ruky
#: Pochodně z mapy v pořadí, jak kolem nich stín projde a ony zhasnou, a kdy (hodiny děje).
TORCHES = [((18.5, -13.5), 19.6 - LATER), ((18.5, -8.5), 20.7 - LATER), ((2.5, -13.5), 21.5 - LATER), ((2.5, -8.5), 22.3 - LATER), ((7.5, -3.5), 33.7), ((13.5, -3.5), 34.5)]


def direction(azimuth: float, height: float = 0.0) -> kit.Vector:
    a, h = math.radians(azimuth), math.radians(height)
    return V((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))


# ---------------------------------------------------------------------------------------------------- pohyby Stínu
#: Vynoření: roste z dlažby schoulený, bradou na prsou (výšku vede act()), nahoře se napřímí a rozhrne plášť.
EMERGE = rigs.act(3.8, {
    "twist": [(0, 26), (1.6, 8), (2.4, -5), (3.4, 0)],
    "lean": [(0, 9), (1.7, 8), (2.4, -7), (3.2, 0)],
    "arm_raise": [(0, -10), (1.7, -8), (2.45, 40), (3.1, 12), (3.8, 0)], "arm_swing": [(0, 10), (1.7, 8), (2.45, -10), (3.3, 0)],
    "elbow_open": [(0, -14), (1.7, -10), (2.45, 24), (3.4, 0)],
    "head_pitch": [(0, 32), (1.6, 28), (2.4, -10), (3.2, 0)], "head_roll": [(0, 7), (1.8, 5), (2.6, -4), (3.6, 0)],
    "jaw": [(0, 0), (2.0, 0), (2.5, .35), (3.2, 0)],
    "flare": [(0, .2), (1.6, .5), (2.4, 1.0), (3.2, .1), (3.8, 0)],
    "glow": [(0, -.9), (1.5, -.6), (2.3, 1.0), (3.6, .2)],
}, stagger=0, real=True)

#: Řev, který kameře vydrží: nádech a schoulení, výbuch paží do V, tři nápory a teprve potom ruce klesnou.
SCREAM = rigs.act(7.3, {
    "shift_u": [(0, 0), (.80, -11), (.95, -12, "linear"), (1.25, 16, "in2"), (1.5, 11, "out"), (2.4, 14), (3.6, 11), (4.8, 13), (5.6, 11), (6.2, 6), (7.3, 0)],
    "shift_f": [(0, 0), (.9, -6), (1.25, 7, "in2"), (2.6, 3), (5.6, 5), (7.3, 0)],
    "lean": [(0, 0), (.80, 12), (.95, 13, "linear"), (1.25, -7, "in2"), (2.6, -2), (3.8, -6), (4.8, -2), (5.7, -5), (7.2, 0)],
    "twist": [(0, 0), (1.2, 0), (2.6, 9), (4.0, -8), (5.4, 5), (7.2, 0)],
    "arm_raise": [(0, 0), (.80, -16), (.95, -18, "linear"), (1.25, 98, "in2"), (1.5, 85, "out"), (2.4, 95), (3.4, 84), (4.4, 94), (5.2, 84), (5.7, 88), (7.1, 0)],
    "arm_swing": [(0, 0), (.80, 34), (.95, 36, "linear"), (1.25, 20, "in2"), (5.6, 14), (7.0, 0)],
    "elbow": [(0, 0), (.80, 26), (1.25, -14, "in2"), (5.6, -8), (7.0, 0)],
    "elbow_open": [(0, 0), (.80, -10), (1.25, 44, "in2"), (3.0, 34), (4.4, 42), (5.6, 36), (7.0, 0)],
    "elbow_swing": [(0, 0), (.80, 30), (1.25, -8, "in2"), (5.6, -4), (7.0, 0)],
    "grip": [(0, 0), (.9, -.05), (1.3, 1, "in2"), (5.6, .95), (6.4, 0)],
    "head_pitch": [(0, 0), (.80, 26), (.95, 28, "linear"), (1.25, -13, "in2"), (1.5, -5, "out"), (2.4, 1), (3.4, -7), (4.4, 2), (5.4, -5), (6.2, 3), (7.1, 0)],
    "head_yaw": [(0, 0), (1.3, 0), (2.4, 10), (3.8, -12), (5.4, 4), (6.4, 0)],
    "head_fwd": [(0, 0), (.9, -4), (1.25, 7, "in2"), (5.6, 5), (7.0, 0)],
    "jaw": [(0, 0), (.8, .08), (1.0, .1), (1.25, 1.15, "in2"), (2.4, 1.0), (3.2, 1.12), (4.3, .98), (5.2, 1.08), (5.9, .9), (6.4, .25), (6.9, 0)],
    "flare": [(0, 0), (.9, -.5), (1.25, 1.5, "in2"), (1.8, 1.0), (2.6, 1.4), (3.6, 1.0), (4.5, 1.3), (5.6, 1.0), (6.3, .5), (7.3, 0)],
    "glow": [(0, 0), (.9, -.6), (1.25, 1.6, "in2"), (5.6, 1.1), (7.3, 0)],
    "tremble": [(0, 0), (1.22, 0), (1.35, .8, "out"), (5.4, .5), (6.2, 0)],
}, [(1.15, "roar", "mouth", 1.0)], stagger=0, real=True)

#: Rozlití: vytáhne se do výšky, rozpřáhne se nad učněm a celý se vrhne do dlažby (hloubku vede act()).
SPILL = rigs.act(3.0, {
    "shift_u": [(0, 0), (.60, 14), (.78, 15, "linear"), (1.2, 0, "in2")],
    "lean": [(0, 0), (.60, -13), (.78, -14, "linear"), (1.25, 26, "in2")],
    "arm_raise": [(0, 0), (.60, 80), (.78, 86, "linear"), (1.25, 40, "in2")], "arm_swing": [(0, 0), (.60, 10), (.78, 8), (1.25, 60, "in2")],
    "elbow_open": [(0, 0), (.60, 30), (1.25, 10)], "grip": [(0, 0), (.5, 1), (3.0, 1)],
    "head_pitch": [(0, 0), (.60, -16), (.78, -17, "linear"), (1.25, 18, "in2")],
    "jaw": [(0, 0), (.6, .4), (1.2, .9)], "flare": [(0, 0), (.65, 1.0), (1.25, 1.5)], "glow": [(0, 0), (.7, 1.4), (3.0, 1.4)],
}, stagger=0, real=True, hold=True)


def stage_box(st, size, color: str):
    """Kvádr se středem v počátku, kterému scéna každý snímek nastavuje celou matici."""
    x, y, z = (v / 2 for v in size)
    mesh = bpy.data.meshes.new("hltan")
    mesh.from_pydata([(i, j, k) for i in (-x, x) for j in (-y, y) for k in (-z, z)], [],
                     [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    kit.paint(mesh, color)
    return st.add("hltan", mesh, st.toon, shadow=False)


class Shade(Creature):
    """Stín, který umí vzít věc do ruky: grab[paže] = (bod ve světě, váha 0..1); show[paže] = (kam loket, kam dlaň, přetočení, váha)
    natáhne ruku a obrátí dlaň k divákovi. palm = kde dlaň právě je."""

    def __init__(self, *args, **kw) -> None:
        super().__init__(*args, **kw)
        self.grab, self.show = {}, {}
        self.palm, self.hover = GOAL.copy(), 0.0              # hover = jak daleko před dlaní visí konec niti (px)
        fingers, claw, (thumb, yaw, pitch) = self.arms[1]["grip"]      # ruka se otevírá dokořán (grip skoro 2), palec přitom nesmí do dlaně
        self.arms[1]["grip"] = [fingers, claw, (thumb, yaw * 0.5, pitch * 0.25)]
        self.acts = {**self.acts, "emerge": EMERGE, "roar": SCREAM, "spill": SPILL}

        # hltan: tma za rozevřenou čelistí; bez ní by v tlamě byl vidět límec kápě
        self.maw = stage_box(self.stage, (13.0 * self.u, 1.4 * self.u, 1.0), "night")

    def _finish(self, stage, t: float, c: dict) -> None:
        """Čelist se při řevu vysune před límec kápě – jinak by ji zakryl a řev by z podhledu neměl tlamu."""
        gape = clamp(c["jaw"] - 0.2)
        hood, jaw = (self.parts[self.index[name]] for name in ("hood", "jaw"))
        turn = hood.matrix.to_quaternion()
        drop = 11.0 * gape
        if gape > 0.0:
            rest = hood.matrix @ (jaw.pivot - hood.pivot)
            tilt = turn @ kit.Matrix.Rotation(math.radians(16.0 * gape), 4, "X").to_quaternion()
            jaw.matrix = kit.Matrix.Translation(rest + turn @ self._c(7.5 * gape, 0.0, -drop) * self.u) @ tilt.to_matrix().to_4x4()
        self.maw.hide_render = gape < 0.05 or not self.visible
        middle = hood.matrix @ (self._point((64.0, 37.5 + drop / 2), 19.6) - hood.pivot)
        self.maw.matrix_world = kit.Matrix.Translation(middle) @ turn.to_matrix().to_4x4() @ kit.Matrix.Diagonal((1, 1, max(0.01, (drop + 3) * self.u), 1))
        super()._finish(stage, t, c)

    def _solve_arm(self, arm: dict) -> None:
        super()._solve_arm(arm)
        point, w = self.grab.get(arm["n"], (None, 0.0))
        if w > 0.001:
            self._stretch_arm(arm["parts"], point, w)
        if arm["n"] not in self.show:
            return
        out, ahead, roll, w = self.show[arm["n"]]
        idx = arm["parts"]
        fore = self.parts[idx[-1]]
        if w > 0.001:                                              # rameno → loket → dlaň: prsty (jejich kloub je venku) míří vzhůru
            shoulder = self.parts[idx[0]].matrix.translation.copy()
            q = (fore.matrix.translation - shoulder).rotation_difference(out)
            self._turn(idx, shoulder, Quaternion().slerp(q, w))
            elbow = fore.matrix.translation.copy()
            q = (fore.matrix @ fore.bone - elbow).rotation_difference(ahead)
            self._turn(idx[1:], elbow, Quaternion().slerp(q, w))
            axis = (fore.matrix @ fore.bone - elbow).normalized()
            self._turn(idx[1:], elbow, Quaternion(axis, math.radians(roll * w)))
        axis = (fore.matrix @ fore.bone - fore.matrix.translation).normalized()
        self.palm = fore.matrix @ fore.bone + axis * (self.hover * self.u)


# ---------------------------------------------------------------------------------------------------- kulisy
class Torch(vfx.Fire):
    """Pochodeň, kterou jde odfouknout: push = vodorovný vektor, o který se ohne špička plamene (násobek výšky)."""

    push = V((0.0, 0.0, 0.0))

    def tick(self, st) -> None:
        super().tick(st)
        push = np.array(tuple(self.push), np.float32)
        strong = min(1.0, float(np.linalg.norm(push)))
        if strong < 1e-3:
            return
        side = push * np.array((1, 1, 0), np.float32)
        for soft in (self.flame, self.core):
            up = np.clip(soft.pos[:, 2:3] - self.at.z, 0.0, None)
            rise = soft.vel[:, 2:3].copy()
            soft.pos += side * up
            soft.vel += side * rise
            soft.pos[:, 2:3] -= up * 0.28 * strong                 # ohnutý plamen je nižší, neprotáhne se
            soft.vel[:, 2:3] -= rise * 0.30 * strong


class Silhouette:
    """Stín, který se na konci rozběhne po dlažbě k učni: pás s očima a pažemi.

    root = odkud vede, way = směr (stupně), length = délka, width = násobek šířky, claws = jak daleko před kápi sahají ruce."""

    N = 44
    #: polovina šířky (m) podél stínu 0..1: plášť, ramena a kápě
    ROBE = [(0, .30), (.05, .62), (.12, .98), (.30, .90), (.50, .72), (.58, .70), (.64, .62), (.655, .50), (.70, .56), (.84, .50), (.93, .28), (1, .03)]
    ARM = [(0.58, 0.55), (0.62, 0.92), (0.72, 1.15), (0.84, 1.20), (0.95, 1.10), (1.06, 0.98), (1.15, 0.88), (1.22, 0.82)]

    def __init__(self, st) -> None:
        n = self.N
        faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]
        base = 2 * n
        for _ in range(2):                                    # každá paže: sedm článků a tři drápy
            faces += [(base + 2 * i, base + 2 * i + 1, base + 2 * i + 3, base + 2 * i + 2) for i in range(7)]
            faces += [(base + 16 + 3 * k, base + 17 + 3 * k, base + 18 + 3 * k) for k in range(3)]
            base += 25
        self.mesh = bpy.data.meshes.new("stin_na_zemi")
        self.mesh.from_pydata([(0, 0, 0)] * base, [], faces)
        self.mat = kit.flat_material("FilmFlat_stin", blended=True, fixed=(0.012, 0.008, 0.018, 0.7))
        self.obj = st.add("stin_na_zemi", self.mesh, self.mat, shadow=False)
        glow = kit.flat_material("FilmFlat_oko", fixed=(*kit.col("cyan")[:3], 1.0))
        self.eyes = [st.add("oko_na_zemi", kit.quad_mesh("oko_na_zemi", -0.5, -0.5, 0.5, 0.5), glow, shadow=False) for _ in (0, 1)]
        self.root, self.way, self.length, self.width = V((0, 0, 0)), 29.0, 8.0, 1.0
        self.claws = self.look = self.sway = 0.0
        self.alpha = 0.8
        st.tickers.append(self)

    def point(self, along: float, side: float, z: float = 0.014) -> kit.Vector:
        """Bod stínu: along 0..1 podél, side v metrech do strany; ohyb (sway) roste ke kápi."""
        a = direction(self.way)
        left = V((-a.y, a.x, 0.0))
        at = self.root + a * (along * self.length) + left * (side * self.width + self.sway * along * along)
        return V((at.x, at.y, z))

    def tick(self, st) -> None:
        shown = self.alpha > 0.01 and self.length > 0.05
        self.obj.hide_render = not shown
        for eye in self.eyes:
            eye.hide_render = not shown or self.look < 0.03
        if not shown:
            return
        self.mat.node_tree.nodes["alpha"].outputs[0].default_value = self.alpha
        verts = []
        for i in range(self.N):
            s = i / (self.N - 1)
            half = float(np.interp(s, *zip(*self.ROBE))) + 0.10 * max(0.0, 1 - s / 0.2) * math.sin(i * 2.1 + st.time * 3.0)         # cáry lemu
            verts += [self.point(s, half), self.point(s, -half)]
        reach = self.claws
        for side in (1, -1):
            for k, (s, x) in enumerate(self.ARM):
                s, x, half = 0.56 + (s - 0.56) * reach, (0.4 + (x - 0.4) * reach) * side, (0.17 - 0.012 * k) * reach
                verts += [self.point(s, x + half, 0.015), self.point(s, x - half, 0.015)]
            for k in (-1, 0, 1):
                s, x = 0.56 + 0.66 * reach, 0.82 * reach * side + 0.13 * k * reach
                verts += [self.point(s, x + 0.05 * reach, 0.015), self.point(s, x - 0.05 * reach, 0.015),
                          self.point(s + 0.09 * reach, x + 0.10 * k * reach, 0.015)]
        self.mesh.vertices.foreach_set("co", np.array([tuple(v) for v in verts], np.float32).ravel())
        self.mesh.update()
        m = kit.Matrix
        flat = m.Rotation(math.radians(self.way - 90), 4, "Z") @ m.Rotation(math.radians(-90), 4, "X")
        size = m.Diagonal((0.17 * self.width, 1.0, 0.34 * self.look * self.length / 8.0, 1.0))
        for eye, side in zip(self.eyes, (1, -1)):
            eye.matrix_world = m.Translation(self.point(0.79, 0.18 * side, 0.024)) @ flat @ size


def stamp(points: np.ndarray, faces: list, low, step: float, shape: tuple) -> np.ndarray:
    """Vyplněný průmět sítě do roviny: points = souřadnice (a, b) vrcholů, výsledek[b, a] = 1 uvnitř, okraj trochu měkký."""
    grid = np.zeros(shape, np.float32)
    points = (points - np.asarray(low, np.float32)) / step
    for face in faces:
        q = points[list(face)]
        after = np.roll(q, -1, axis=0)
        area = float((q[:, 0] * after[:, 1] - after[:, 0] * q[:, 1]).sum())
        x0, y0 = np.maximum(np.floor(q.min(0)), 0).astype(int)
        x1, y1 = np.minimum(np.ceil(q.max(0)), (shape[1] - 1, shape[0] - 1)).astype(int)
        if abs(area) < 0.2 or x1 < x0 or y1 < y0:
            continue
        x, y = np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)[:, None]
        inside = np.ones((len(y), len(x)), bool)
        for a, b in zip(q, after):
            inside &= ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) * area >= -0.3 * abs(area)
        grid[y0:y1 + 1, x0:x1 + 1][inside] = 1.0
    for axis in (0, 1):
        grid = (np.roll(grid, 1, axis) + 2 * grid + np.roll(grid, -1, axis)) / 4
    return grid


def sample(grid: np.ndarray, low, step: float, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Hodnota mřížky v bodech (a, b), mezi buňkami plynule; mimo mřížku nula."""
    x, y = (a - low[0]) / step, (b - low[1]) / step
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    ok = (x0 >= 0) & (y0 >= 0) & (x0 < grid.shape[1] - 1) & (y0 < grid.shape[0] - 1)
    x0, y0, fx_, fy_ = np.where(ok, x0, 0), np.where(ok, y0, 0), x - x0, y - y0
    out = (grid[y0, x0] * (1 - fx_) + grid[y0, x0 + 1] * fx_) * (1 - fy_) + (grid[y0 + 1, x0] * (1 - fx_) + grid[y0 + 1, x0 + 1] * fx_) * fy_
    return np.where(ok, out, 0.0).astype(np.float32)


class Cast:
    """Učňův stín od příchodu až po tůň, ze které vyroste Stín: pořád jeden a tentýž předmět, jedna barva. Skutečný stín učeň nemá.

    Kreslí se na podlahu a zeď rozloženou do roviny: body za hranou zdi (Y pod wall) se zvednou po zdi, takže se stín přes hranu
    láme sám. Dokud je free = None, je to poctivý průmět učňovy pózy (at = čas, ze kterého se bere; sway = viz níže). Potom ho vede
    slovník free: foot = kde má paty, way = kam od nich míří hlava (stupně), wide a long = zvětšení, lean = prohnutí (m), skew = zbytek
    šikmého průmětu na podlaze, morph = 0 obrys učně … 1 obrys bosse, melt = rozlití do kapky, wave = vlnění okraje (m), look = oči."""

    NU, NV, HALF, LONG = 151, 171, 2.1, 4.2
    TURN, SCALE = 65.0, 1.6           # pootočení, aby byl stín zrcadlem toho, co vidí kamera (mávající ruka vedle hlavy, ne za ní)
    COLOR, ALPHA = (0.012, 0.008, 0.018), 0.96      # stejná barva jako závěrečný stín (Silhouette)

    def __init__(self, st, actor, boss) -> None:
        self.actor, self.at, self.sway, self.free, self.shown = actor, None, None, None, True      # sway = (čas a, čas b, k): póza a + k · (b − a)
        self.parts = [o for o in actor._all if o.visible_shadow]
        self.faces, self.past, self.wall, base = [], {}, None, 0
        for o in self.parts:
            o.visible_shadow = False
            self.faces += [tuple(v + base for v in f.vertices) for f in o.data.polygons]
            base += len(o.data.vertices)
        u, v = np.meshgrid(np.linspace(-self.HALF, self.HALF, self.NU), np.linspace(0, self.LONG, self.NV))
        self.u, self.v = u.ravel().astype(np.float32), v.ravel().astype(np.float32)
        n = self.NU
        self.mesh = bpy.data.meshes.new("ucnuv_stin")
        self.mesh.from_pydata([(0, 0, 0)] * len(self.u), [], [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i)
                                                              for j in range(self.NV - 1) for i in range(n - 1)])
        self.mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
        self.obj = st.add("ucnuv_stin", self.mesh, kit.flat_material("FilmFlatBlend", blended=True), shadow=False)
        glow = kit.flat_material("FilmFlat_oko", fixed=(*kit.col("cyan")[:3], 1.0))
        self.eyes = [st.add("oko_stinu", kit.quad_mesh("oko_stinu", -0.5, -0.5, 0.5, 0.5), glow, shadow=False) for _ in (0, 1)]
        # druhý obrys: Stín Dangling zepředu, v klidu
        size = 3.1 / boss.height
        front = boss.skin.vertices[:boss.skin.solid, ::2] * size
        self.outline = self.distance(sample(stamp(front, boss.skin.faces.tolist(), (-self.HALF, 0), 0.0125, (345, 337)), (-self.HALF, 0), 0.0125, self.u, self.v))
        eyes = boss.parts[boss.heads[0]["eyes"][0]].pivot * size      # obě oči jsou jeden díl
        self.sockets = [(eyes.x + side * 0.17, eyes.z) for side in (1, -1)]
        self.first = None                                      # obrys učně ve chvíli, kdy se stín utrhl
        st.tickers.append(self)

    def distance(self, cover: np.ndarray) -> np.ndarray:
        """Vzdálenost od obrysu (m), uvnitř záporná: dva obrysy se tak dají plynule prolínat."""
        inside = (cover > 0.5).reshape(self.NV, self.NU)
        edge = np.zeros_like(inside)
        edge[:, 1:] |= inside[:, 1:] != inside[:, :-1]
        edge[1:] |= inside[1:] != inside[:-1]
        at = np.flatnonzero(edge.ravel())
        far = np.full(len(self.u), 1e9, np.float32)
        for part in np.array_split(at, max(1, len(at) // 64)):
            far = np.minimum(far, ((self.u[:, None] - self.u[part]) ** 2 + (self.v[:, None] - self.v[part]) ** 2).min(1))
        return np.where(inside.ravel(), -1, 1) * np.sqrt(far)

    # ---- dokud patří učni
    def pose(self, when: float, n: int) -> np.ndarray:
        """Zaznamenaná póza ve (zlomkovém) snímku when; n = poslední zaznamenaný."""
        a = max(min(self.past), min(n, math.floor(when + 1e-4)))
        w = clamp(when - a)
        return self.past[a] * (1 - w) + self.past[min(n, a + 1)] * w

    def record(self, st) -> None:
        bpy.context.view_layer.update()
        out = []
        for o in self.parts:
            co = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", co)
            m = np.array(o.matrix_world, np.float32)
            out.append(co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
        self.past[round(st.time * st.fps)] = np.concatenate(out) - np.array(tuple(self.actor.pos), np.float32)

    def cover(self, st) -> np.ndarray:
        """Kde na podlaze a na zdi leží učňův průmět (0..1 ve vrcholech sítě)."""
        n = round(st.time * st.fps)
        if self.sway:
            first, last, k = self.sway
            body = self.pose(first * st.fps, n)
            body = body + (self.pose(last * st.fps, n) - body) * k
        else:
            body = self.pose(min(st.time if self.at is None else self.at, st.time) * st.fps, n)
        c, s = math.cos(math.radians(self.TURN)), math.sin(math.radians(self.TURN))
        body = body @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)), np.float32) * self.SCALE
        way = -np.array(tuple(direction(LOW_SUN[0])), np.float32)
        lens = np.array(((-way[1], way[0], 0), (*(way[:2] * math.tan(math.radians(LOW_SUN[1]))), 1)), np.float32).T      # pohled po směru světla
        shape = stamp(body @ lens, self.faces, (-2.4, -0.1), 0.0125, (290, 385))
        ground = self.unfold(self.v, self.u) - np.array(tuple(self.actor.pos), np.float32)
        a, b = (ground @ lens).T
        return sample(shape, (-2.4, -0.1), 0.0125, a, b)

    # ---- plocha
    def grip(self) -> dict:
        """Jak leží stín, který patří učni: paty u jeho bot, na podlaze šikmo od světla, na zdi svisle."""
        way, pos = direction(LOW_SUN[0]), self.actor.pos
        return dict(foot=(pos.x - (pos.y - self.wall) * way.x / way.y, pos.y), skew=1.0)

    def unfold(self, along, side) -> np.ndarray:
        """Body stínu (along od pat k hlavě, side do strany, v metrech obrysu) na podlaze a na zdi."""
        f = {"way": -90.0, "wide": 1.0, "long": 1.0, "lean": 0.0, "skew": 0.0, **(self.free or self.grip())}
        ahead, sun = direction(f["way"]), direction(LOW_SUN[0])
        d, n = along * f["long"], side * f["wide"] + f["lean"] * (along / 3.0) ** 2
        x, y = f["foot"][0] + ahead.x * d - ahead.y * n, f["foot"][1] + ahead.y * d + ahead.x * n
        x = x + f["skew"] * np.maximum(y - self.wall, 0.0) * sun.x / sun.y
        return np.stack([x, np.maximum(y, self.wall), 0.016 + np.maximum(self.wall - y, 0.0)], axis=-1).astype(np.float32)

    def point(self, part: float) -> kit.Vector:
        """Místo na stínu: 0 = paty, 1 = temeno."""
        return V(self.unfold(np.array([3.1 * part]), np.array([0.0]))[0])

    def tick(self, st) -> None:
        self.obj.hide_render = not self.shown
        for eye in self.eyes:
            eye.hide_render = not self.shown or not self.free or self.free.get("look", 0.0) < 0.03
        if not self.shown:
            return
        if self.wall is None:                                  # líc jižní zdi: nejvíc vystouplý kámen
            graph = bpy.context.evaluated_depsgraph_get()
            hits = [st.scene.ray_cast(graph, V((x, SPOT.y - 0.6, z)), V((0, -1, 0))) for x in np.arange(14.0, 17.5, 0.23) for z in (0.7, 1.4, 2.1)]
            self.wall = max(h[1].y for h in hits if h[0]) + 0.02
            crown = st.scene.ray_cast(graph, V((15.5, self.wall - 0.25, 9.0)), V((0, 0, -1)))
            self.top = crown[1].z if crown[0] else 9.0         # nad korunou zdi už stín nemá na co dopadnout
        f = self.free
        if f is None:
            self.record(st)
            if not st.drawn(st.time):
                return
            alpha = np.clip((self.cover(st) - 0.5) * 2.0 + 0.5, 0, 1)
        else:
            if self.first is None:                             # utrhl se: obrys, jaký měl naposledy (grip drží, dokud free neplatí)
                self.free = None
                self.first, self.free = self.distance(self.cover(st)), f
                self.past.clear()
            if not st.drawn(st.time):
                return
            far = self.first + (self.outline - self.first) * f["morph"]
            drop = (np.sqrt((self.u / 0.95) ** 2 + ((self.v - 1.45) / 1.45) ** 2) - 1) * 0.95
            far = far + (drop - far) * f["melt"]
            far = far + f["wave"] * (np.sin(self.v * 7.0 - st.time * 6.0 + self.u * 2.0) + 0.6 * np.sin(self.u * 9.0 + st.time * 5.0 - self.v * 4.0))
            alpha = np.clip(0.5 - far * 0.5 * (f["wide"] + f["long"]) / 0.035, 0, 1)
        ground = self.unfold(self.v, self.u)
        alpha = alpha * (ground[:, 2] < self.top - 0.03)
        self.mesh.vertices.foreach_set("co", ground.ravel())
        data = np.empty((len(alpha), 4), np.float32)
        data[:, :3], data[:, 3] = self.COLOR, alpha * self.ALPHA
        self.mesh.color_attributes["Color"].data.foreach_set("color", data.ravel())
        self.mesh.update()
        if f and f.get("look", 0.0) >= 0.03:
            m = kit.Matrix
            flat = m.Rotation(math.radians(f["way"] - 90), 4, "Z") @ m.Rotation(math.radians(-90), 4, "X")
            size = m.Diagonal((0.18 * f["wide"], 1.0, 0.24 * f["look"] * f["long"], 1.0))
            for eye, (side, along) in zip(self.eyes, self.sockets):
                eye.matrix_world = m.Translation(V(self.unfold(np.array([along]), np.array([side]))[0]) + V((0, 0, 0.012))) @ flat @ size


class Thread:
    """Svítící nit od sloupu kolem učně ke světlu. Běží po ní drobné záblesky; na utrženém konci odpadávají jako jiskry."""

    TIED = V((4.92, -11.82, 1.25))
    BENDS = [(7.2, -11.95, 0.98), (9.6, -11.75, 0.92), (10.75, -10.8, 1.02), (11.15, -8.9, 1.65)]      # mezi uzlem a cílem
    PEARLS, PACE = 9, 0.11            # kolik záblesků po niti běží a jak rychle (délek niti za vteřinu)

    def __init__(self, st) -> None:
        self.lines = fx.Trails(st, 420, name="nit")
        self.end = self.tip = GOAL.copy()
        self.blow, self.loose, self.power = 0.0, 0.0, 1.0
        self.sparks = fx.Soft(st, 160, "glow", "add", size=[(0, 1), (1, .4)], alpha=[(0, 1), (.6, .7), (1, 0)], colors=["cream", "gold", "amber"],
                              gravity=-1.6, drag=0.8, ground=0.02, seed=4, name="nit_jiskry")
        self.pearls = fx.Soft(st, self.PEARLS, "glow", "add", manual=True, near=0.4, name="nit_perly")
        self.knot = [(4.5 + 0.47 * math.cos(a), -11.5 + 0.47 * math.sin(a), 1.23 + 0.012 * a) for a in np.linspace(0, 3 * math.tau, 40)]

    def curve(self, t: float) -> np.ndarray:
        points = [self.TIED, *(V(p) for p in self.BENDS), self.end]
        keys = [(i / (len(points) - 1), tuple(p)) for i, p in enumerate(points)]
        out = []
        for i in range(91):
            s = i / 90
            free = math.sin(math.pi * s) ** 0.7 if 0 < i < 90 else 0.0
            p = V(path(s, keys))
            p += V((noise(s * 3 - t * 0.5, 71), noise(s * 3 - t * 0.45, 72), 0.6 * noise(s * 4 - t * 0.6, 73))) * 0.07 * free
            p += V((0.10 * noise(s * 6 - t * 5, 74), -0.55, 0.22 * noise(s * 7 - t * 6, 75))) * self.blow * free      # nápor řevu ji vydme k učni
            if self.loose:                                     # konec už nic nedrží: vlaje, ale pořád ukazuje tamtéž
                far = clamp((s - 0.72) / 0.28)
                p += V((0.16 * math.sin(t * 1.9 + s * 5), 0.05 * math.sin(t * 1.3), 0.13 * math.sin(t * 2.3 + s * 7))) * self.loose * far * far
            out.append(tuple(p))
        return np.array(out, np.float32)

    def draw(self, t: float, dt: float) -> None:
        self.lines.clear()
        line = self.curve(t)
        self.tip = V(line[-1])
        gold, cream = kit.col("gold")[:3], kit.col("cream")[:3]
        along = np.linspace(0, 1, len(line))
        flow = 0.75 + 0.25 * np.sin(along * 40 - t * 5.0)
        halo = np.concatenate([np.tile(gold, (len(line), 1)), (0.34 * flow * self.power)[:, None]], axis=1)
        self.lines.line(line, 0.15, halo)
        self.lines.line(line, 0.030, (*cream, 1.5 * self.power))
        self.lines.line(self.knot, 0.12, (*gold, 0.3 * self.power))
        self.lines.line(self.knot, 0.030, (*cream, 1.3 * self.power))
        s = (np.arange(self.PEARLS) / self.PEARLS + t * self.PACE) % 1.0                # záblesky putují k cíli
        spots = np.stack([np.interp(s, along, line[:, k]) for k in range(3)], axis=1).astype(np.float32)
        glow = np.zeros((self.PEARLS, 4), np.float32)
        glow[:, :3], glow[:, 3] = cream, 0.9 * self.power * np.clip(s * 12, 0, 1)
        self.pearls.show(spots, np.full(self.PEARLS, 0.075, np.float32), glow)
        if self.loose > 0.3 and (s < self.PACE * dt).any():    # doběhl na konec a nemá kam: odkápne
            self.sparks.emit(9, tuple(self.tip), velocity=(0, 0, 0.3), speed=0.35, size=0.030, life=1.3, variety=0.5)


def lantern_mesh():
    """Cíl niti: hranatý světelný osmistěn."""
    r, h = 0.13, 0.19
    verts = [(r, 0, 0), (0, r, 0), (-r, 0, 0), (0, -r, 0), (0, 0, h), (0, 0, -h)]
    mesh = bpy.data.meshes.new("cil")
    mesh.from_pydata(verts, [], [(a, b, c) if c == 4 else (b, a, c) for c in (4, 5) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))])
    return mesh


def build(st: kit.Stage) -> None:
    st.place = place = Location(st, "boss_r6")
    # hloubka Propasti za hranou zdí: tmavé skalní štíty v oparu
    for i, (azimuth, far, name, size) in enumerate([
            (62, 105, "far_mountain_0", 1.25), (92, 130, "far_mountain_1", 1.7), (120, 108, "far_mountain_2", 1.2), (150, 120, "far_mountain_0", 1.4),
            (182, 110, "far_mountain_1", 1.2), (212, 125, "far_mountain_2", 1.4), (30, 125, "far_mountain_1", 1.4), (2, 115, "far_mountain_2", 1.3),
            (250, 120, "far_mountain_0", 1.3), (300, 120, "far_mountain_1", 1.3)]):
        st.model(name, V((10.5, -8.0, -9.0)) + direction(azimuth) * far, azimuth + 90 + 13 * i, size)
    st.stars = kit._Stars(st, count=170)
    st.stars.strength = 0.45
    st.tickers.append(st.stars)

    # ---- pochodně: lampy jsou z mapy, plamen dostaly navíc
    warm = [lamp for lamp in place.lamps if lamp.data.color[0] > 0.9 and lamp.data.color[2] < 0.5]
    st.crystals = [(lamp, lamp.data.energy) for lamp in place.lamps if lamp not in warm]
    st.torches = []
    for i, ((x, y), out) in enumerate(TORCHES):
        lamp = min(warm, key=lambda one: (one.location.xy - V((x, y))).length)
        fire = Torch(st, (x, y, 1.56), 1.35, "torch", light=False, embers=True, smoke=False, seed=11 + i)
        st.torches.append((fire, lamp, lamp.data.energy, out))
    st.puffs = fx.Soft(st, 60, "puff", "lit", size=[(0, .4), (.3, 1), (1, 2.6)], alpha=[(0, 0), (.08, .6), (.5, .35), (1, 0)], colors=["mist", "ash", "dusk"],
                       buoyancy=0.3, drag=0.6, turbulence=0.15, spin=10, near=0.8, seed=5, name="dym")

    st.fog_low = vfx.GroundFog(st, (10.5, -7.5, 0.0), (20, 15, 0.8), 34, color=(0.40, 0.32, 0.62), density=0.16, size=0.34, wind=(0.16, 0.05, 0.0), seed=4)
    st.motes = vfx.Motes(st, (10.5, -8.5, 0.0), (18, 13, 4.0), 130, "dust", seed=8)
    st.dust = vfx.Dust(st, "dusk", ground=0.0, seed=3)
    st.gust = fx.Trails(st, 260, name="napor")
    st.pool = Disc(st, GATE, 0.0, "black", name="tun")
    st.shadow = Silhouette(st)
    st.thread = Thread(st)

    # ---- světlo, ke kterému nit vede
    st.goal = st.add("cil", lantern_mesh(), kit.flat_material("FilmFlat_cil", fixed=(1.0, 0.86, 0.52, 1.0)), shadow=False)
    st.goal_glow = fx.Glow(st, GOAL, "gold", 0.6, 0.8)
    st.goal_lamp = st.lamp(GOAL, "gold", 0.0, 0.2)

    # ---- učeň: podél niti od západní zdi na své místo
    player = place.player
    st.hero = hero = Actor(st, "hero", seed=5).at((10.7, -12.55, 0), -12)

    def then(t: float, *args, **kw) -> None:                  # rozvrh děje na jeho hodinách
        hero.do(t + LATER, *args, **kw)

    then(GROW + 0.9, "expression", eyes="wide", brows=(0.7, -0.6), mouth="o")
    then(GROW + 1.1, "pose", lean=-5, crouch=0.08, blend=0.4)
    then(ROAR, "pose", lean=-4, crouch=0.12, shrug=0.4, blend=0.5)
    then(ROAR + VOICE_IN, "pose", lean=13, crouch=0.30, shrug=0.7, shove=(0, 4.0), blend=0.25)
    then(WIND + 0.1, "expression", eyes="half", brows=(-0.4, -0.3), mouth="frown")
    then(WIND + 1.5, "expression", eyes="wide", brows=(0.7, -0.5), mouth="o")
    then(WIND + 1.6, "pose", lean=2, crouch=0.12, shrug=0.2, blend=0.6)
    then(FIST, "pose", lean=2, crouch=0.06, blend=0.4)
    then(DIVE + 0.2, "expression", eyes="wide", brows=(0.6, -0.5), mouth="o")
    then(DIVE + 0.35, "pose", lean=-6, crouch=0.20, blend=0.35)
    then(DIVE + 1.2, "expression", eyes="open", brows=(-0.5, 0.7), mouth="frown")
    then(DIVE + 1.1, "pose", lean=9, crouch=0.34, shove=(0, 3.0), blend=0.4)
    st.staff_glow = fx.Glow(st, player, "cyan", 0.0, 0.0)
    st.staff_lamp = st.lamp(player, "cyan", 0.0, 0.15)

    # ---- Stín
    st.boss = boss = Shade(st, "dangling_shadow", seed=6, surface="stone").at(GATE + V((0, 0, -6.0)), facing=-90)
    st.cast = Cast(st, hero, boss)
    enter(st, hero)
    boss.do(LATER + GROW + 0.25, "emerge")
    boss.do(LATER + ROAR, "roar")
    boss.do(LATER + RUSH + 0.02, "spill")


def frame(st: kit.Stage, t: float) -> None:
    wander(st, t)
    if t < STORY - 1e-6:
        arrival(st, t)
        st.fade(1 - ramp(t, 0.0, 0.9, "sine"))
        return
    st.portal.power = st.portal_lamp.data.energy = 0.0
    t -= LATER
    act(st, t)
    light(st, t)
    shoot(st, t)
    st.fade(1.0 if t >= DARK else ramp(t, DARK - 0.22, DARK, "linear"))


# ---------------------------------------------------------------------------------------------------- příchod
def enter(st, hero) -> None:
    """Učňův rozvrh při příchodu a věci, které jsou jen v něm."""
    st.portal = fx.Glow(st, (10.35, -12.5, 0.95), "orchid", 1.3, 0.0)
    st.portal_lamp = st.lamp((10.2, -12.5, 1.1), "orchid", 0.0, 0.3)
    shade = 212.0                                               # kterým směrem má učeň svůj stín
    hero.do(0, "pose", lean=5, crouch=0.06, blend=0.01)
    hero.do(0.55, "walk_to", [V((13.6, -12.9, 0)), SPOT], speed=1.32)
    hero.do(6.15, "turn_to", shade)
    hero.do(5.6, "pose", lean=0, blend=0.6)
    hero.do(6.4, "expression", eyes="wide", brows=(0.6, 0.0))
    hero.do(6.95, "pose", arm_b=(66, 84, 50, -58), hand_b="open", tilt=-3, lean=2, blend=0.55)
    hero.do(7.6, "expression", eyes="open", brows=(0.4, 0.0), mouth="smile")
    hero.do(8.25, "wave", length=1.75, hand="b")
    hero.do(8.7, "pose", blend=0.3)
    # nachytat ho: nenápadně k odchodu, úkosem mrkne a mávne
    hero.do(10.3, "turn_to", 150)
    hero.do(10.35, "expression", eyes="open", brows=(0.2, 0.2), mouth="neutral")
    hero.do(PRANK - 0.42, "turn_to", shade - 8)
    hero.do(PRANK - 0.3, "expression", eyes="open", brows=(-0.2, 0.5), mouth="grin")
    hero.do(PRANK - 0.28, "wave", length=FREEZE - PRANK + 0.28, hand="b", strength=1.15)
    hero.do(FREEZE - 0.1, "expression", eyes="wide", brows=(0.9, -0.5), mouth="o")
    hero.do(FREEZE - 0.05, "pose", lean=-4, shrug=0.45, crouch=0.05, alive=0.1, blend=0.22)
    # stín se utrhl: koukne na zeď, pod nohy, couvne – a pak jde za ním
    hero.do(LOOSE + 0.75, "pose", lean=7, tilt=6, head=-8, alive=0.6, blend=0.4)
    hero.do(LOOSE + 0.8, "expression", eyes="wide", brows=(0.2, 0.5), mouth="neutral")
    hero.do(SLIDE - 0.25, "pose", lean=-6, shrug=0.4, blend=0.3)
    hero.do(SLIDE - 0.2, "step", (-0.42, 0.0))
    hero.do(SLIDE - 0.1, "expression", eyes="wide", brows=(0.9, -0.5), mouth="o")
    hero.do(SWING, "turn_to", 165)
    hero.do(SWING + 0.7, "pose", lean=5, blend=0.5)
    hero.do(SWING + 0.95, "walk_to", [V((14.6, -12.9, 0)), V((12.4, -13.2, 0)), st.place.player], speed=1.45, then=88)
    hero.do(LURK, "expression", eyes="wide", brows=(0.8, -0.6), mouth="o")


def arrival(st, t: float) -> None:
    """Příchod, učeň a jeho stín až do chvíle, kdy stín odteče k bráně (hodiny filmu)."""
    hero, cast = st.hero, st.cast
    st.boss.visible = False
    st.shadow.alpha = st.pool.alpha = 0.0
    play_goal(st, t - LATER, 0.0)
    play_air(st, t - LATER, 0.0)
    dip = math.exp(-((t - LOOSE) / 0.16) ** 2)                # pochodeň se jednou přikrčí: něco je jinak
    dusk = ramp(t, WALL - 0.01, WALL) * (1 - ramp(t, SLIDE, SWING + 1.0))      # ať je stín na zdi opravdu tmavý
    for _, lamp, _, _ in st.torches:
        lamp.data.energy *= 1 - 0.75 * dusk
    fire, lamp, _, _ = st.torches[0]
    fire.strength *= 1 - 0.8 * dip
    lamp.data.energy *= (0.5 + 0.7 * dusk) * (1 - 0.85 * dip)
    fade = key(t, [(0.0, 1.0), (1.2, 0.9), (2.7, 0.0, "in")])
    st.portal.size, st.portal.power = 0.5 + 0.9 * fade, 1.1 * fade
    st.portal_lamp.data.energy = 190.0 * fade

    # ---- stín, dokud patří učni: poslušný, opožděný, samostatný
    low, high = SWING_ARM
    cast.at, cast.sway = t - LAG * ramp(t, PRANK - 0.35, PRANK), None
    alone = t - high - LAG
    if alone > 0:                                             # učeň ruku spouští, stín plynule mává dál – a čím dál víc
        cast.sway = (low, high, 0.5 + (0.5 + 1.0 * ramp(alone, 0.0, 0.6)) * math.cos(alone * 8.0))

    # ---- pohled
    wall = V((15.8, -15.0, 1.45))
    if t < 5.0:
        hero.watch(V((18.5, -13.5, 1.6)) if t % 3.2 > 1.5 else V((hero.pos.x + 2.0, -10.6, 1.8)))
    elif 6.05 <= t < 6.85:                                    # hlavu vede otáčející se tělo
        hero.watch(None)
    elif t < 6.05 or 10.6 < t < PRANK - 0.55:
        hero.watch(V((14.5, -9.0, 1.4)) if t > 7 else V((18.5, -13.5, 1.5)))
    elif t < LOOSE + 0.75:
        hero.watch(wall)
    elif t < LOOSE + 1.4:                                     # pod nohama nic není
        hero.watch(hero.pos + V((-0.35, -0.55, 0.0)))
    else:
        hero.watch(cast.point(0.7))
    st.staff_glow.at = st.staff_lamp.location = hero.staff_top()
    st.staff_glow.size, st.staff_glow.power, st.staff_lamp.data.energy = 0.32, 0.18, 1.0

    # ---- světlo a kamera
    shot = max(start for start in (ARRIVE, WALL, TRICK) if start <= t + 1e-6)
    look = LOOK_IN[shot]
    azimuth, height, color, power, gain = look["sun"]
    lost = sum(ramp(t, out + LATER - 0.05, out + LATER + 0.3) for *_, out in st.torches[:4]) / 4      # s každou pochodní ubude tepla
    st.sun(azimuth, height, color, power, look["shade"], gain * (1 - 0.8 * dip) * (1 - 0.5 * lost) * (0.97 + 0.03 * noise(t * 4, 77)))
    dress(st, look, ("příchod", shot))
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6)) * 0.018
    head = hero.head_world()
    if shot == ARRIVE:                                        # přes pochodeň, kamera couvá stranou
        w = ease(t / WALL, "sine")
        at = V((19.6, -12.95, 1.62)).lerp(V((19.45, -13.0, 1.55)), w)
        st.camera(at + breath, V((12.0, -13.6, 1.35)).lerp(V((16.5, -13.55, 1.30)), w), 56)
        st.focus((head - at).length, 2.0)
    elif shot == WALL:                                        # učeň, pochodeň a veliký stín
        w = ease((t - WALL) / (TRICK - WALL), "sine")
        at = V((11.8, -11.5, 1.45)).lerp(V((12.3, -11.8, 1.30)), w)
        st.camera(at + breath, V((16.3, -14.4, 1.08)), 62 - 2 * w)
        st.focus(None)
    else:                                                     # stín nad učněm; pak před ním kamera jedním tahem couvá napříč arénou
        at = V(path(t, [(TRICK, (12.8, -12.35, 1.0)), (LOOSE, (13.0, -12.4, 1.05)), (LOOSE + 1.3, (11.9, -11.2, 1.55)), (SLIDE + 0.5, (10.9, -10.3, 2.2)),
                        (SWING + 0.3, (9.2, -8.9, 3.2)), (SWING + 2.0, (6.4, -6.8, 4.0)), (LURK, (4.4, -5.3, 4.35)), (STORY, (4.2, -5.4, 4.2))]))
        aim = V(path(t, [(TRICK, (15.86, -14.76, 1.18)), (LOOSE, (15.80, -14.80, 1.18)), (LOOSE + 1.3, (15.4, -14.9, 1.66)), (SLIDE + 0.5, (14.9, -14.6, 1.1)),
                         (SWING + 0.3, (14.0, -12.9, 0.5)), (SWING + 2.0, (12.2, -11.0, 0.7)), (LURK, (10.6, -9.6, 0.7)), (LURK + 0.9, (10.6, -9.5, 0.7)), (STORY, (10.9, -8.0, 0.7))]))
        st.camera(at + breath, aim, 68)
        st.focus(None)


def wander(st, t: float) -> None:
    """Co stín dělá, když už učni nepatří (hodiny filmu): utrhne se, vytáhne po zdi, sjede přes hranu, otočí se a odplazí se pod niti k bráně."""
    cast, wall = st.cast, st.cast.wall
    cast.shown = t < STORY + 1.75
    if t < LOOSE or wall is None:
        return
    if st.__dict__.get("torn") is None:
        st.torn = cast.grip()["foot"]
    x, y = st.torn
    foot = path(t, [(LOOSE, (x, y)), (LOOSE + 0.35, (x, y + 0.04)), (LOOSE + 1.0, (x - 0.1, wall)), (SLIDE - 0.1, (x - 0.6, wall - 0.18)),
                    (SLIDE + 0.8, (x - 0.9, wall + 1.3)), (SWING, (x - 1.2, wall + 3.0)), (SWING + 1.2, (13.9, -11.5)), (LURK - 0.4, (12.8, -10.6)),
                    (LURK + 1.2, (12.7, -10.5)), (STORY, (11.3, -8.9)), (STORY + 1.0, (10.5, -6.6)), (STORY + 1.8, (10.5, -6.2))])
    cast.free = dict(
        foot=foot, skew=1 - ramp(t, LOOSE + 0.3, LOOSE + 1.0),
        way=spline(t, [(SLIDE + 1.0, -90), (SWING + 0.7, -150), (SWING + 1.6, -207), (LURK, -214), (LURK + 1.1, -214), (STORY, -254), (STORY + 0.9, -270)]),
        long=spline(t, [(LOOSE + 0.35, 1.0), (LOOSE + 1.1, 0.84), (SLIDE - 0.1, 0.87), (SLIDE + 0.8, 0.80), (SWING + 0.3, 0.95), (LURK, 1.5), (LURK + 1.1, 1.5), (STORY + 0.2, 1.3), (STORY + 1.5, 0.42)]),
        wide=spline(t, [(LOOSE + 0.35, 1.0), (SLIDE - 0.1, 0.95), (SLIDE + 0.8, 1.2), (SWING + 0.3, 1.05), (LURK, 1.5), (LURK + 1.1, 1.5), (STORY + 0.2, 1.4), (STORY + 1.5, 1.05)]),
        lean=spline(t, [(LOOSE + 0.9, 0.0), (LOOSE + 1.35, 0.25), (SLIDE - 0.2, -0.18), (SLIDE + 0.9, 0.1), (SWING + 0.8, -0.6), (SWING + 1.7, 0.4), (LURK - 0.6, -0.25), (LURK, 0.0), (LURK + 1.1, 0.0), (STORY - 0.4, -0.5), (STORY + 0.6, 0.0)]),
        morph=spline(t, [(LOOSE + 0.25, 0.0), (LOOSE + 1.0, 0.12), (SLIDE, 0.18), (SWING, 0.35), (SWING + 1.7, 0.72), (LURK - 0.2, 1.0)]),
        melt=spline(t, [(SLIDE, 0.0), (SLIDE + 0.8, 0.26), (SWING + 0.5, 0.0), (STORY + 0.3, 0.0), (STORY + 1.5, 1.0)]),
        wave=spline(t, [(LOOSE + 0.3, 0.0), (LOOSE + 0.8, 0.018), (SLIDE + 0.8, 0.035), (LURK, 0.014)]),
        look=key(t, [(LURK, 0), (LURK + 0.14, 1, "out"), (LURK + 0.75, 1), (LURK + 0.82, 0.05), (LURK + 0.92, 1), (STORY + 0.9, 1), (STORY + 1.15, 0)]))


def once(st, name: str, t: float, when: float) -> bool:
    """Jednou, ve snímku, kdy film dojde do času when."""
    done = st.__dict__.setdefault("done", set())
    if t >= when and name not in done:
        done.add(name)
        return True
    return False


def act(st, t: float) -> None:
    howl = key(t, [(ROAR + VOICE_IN - 0.05, 0), (ROAR + VOICE_IN + 0.35, 1, "out"), (ROAR + 5.2, 0.85), (WIND + 1.7, 0.0, "inout")])
    play_shade(st, t)
    play_goal(st, t, howl)
    play_air(st, t, howl)
    play_learner(st, t)


def goal_at(t: float) -> kit.Vector:
    """Kde je světlo: při řevu ho nápor odtlačí i s nití k učni, pak se vrátí."""
    push = key(t, [(ROAR + 0.5, 0), (ROAR + VOICE_IN + 0.5, 1, "out"), (ROAR + 5.2, 0.85), (WIND + 2.2, 0)])
    return GOAL + V((0.35 * push, -1.75 * push, -1.15 * push + 0.03 * math.sin(t * 1.7)))


def play_shade(st, t: float) -> None:
    boss, shadow, learner = st.boss, st.shadow, st.hero.head_world()
    # ---- tělo: z dlažby a zase do ní
    up = key(t, [(GROW + 0.25, -4.9), (GROW + 2.35, 0.0, "inout"), (DIVE, 0.0), (DIVE + 0.80, -5.8, "in")])
    boss.at(GATE + V((0, 0, up)), facing=-90)
    boss.visible = GROW + 0.32 <= t < DIVE + 0.77
    grab = key(t, [(FIST + 0.15, 0), (GRAB - 0.12, 1, "inout"), (LOWER, 1), (RUSH - 0.1, 0, "inout")])
    palm = -0.30 + 0.16 * ramp(t, GRAB - 0.12, GRAB + 0.12)     # dlaň podepře světlo zespodu a pak ho sevře
    shown = key(t, [(GRAB + 0.12, 0), (OPEN - 0.02, 1, "inout"), (LOWER, 1), (RUSH - 0.1, 0, "inout")])
    boss.show = {1: (V((0.80, -0.45, 0.16)), V((0.10, -1.0, 0.28)), 80.0, shown)}
    boss.hover = 1.0 + 9.0 * ramp(t, OPEN + 0.1, OPEN + 0.7)
    boss.grab = {1: (GOAL + V((0, 0.06, palm)), grab)}
    fist = key(t, [(FIST + 0.1, 0), (FIST + 0.6, 0.95), (GRAB - 0.1, 0.9), (GRAB + 0.1, 0.0, "out"), (OPEN, -0.05), (OPEN + 0.8, 1.95, "inout"),
                   (LOWER, 1.95), (RUSH - 0.1, 0.3)])
    boss.set(**{"grip#1": fist, "arm_raise#1": -34 * grab, "elbow_swing#1": 40 * grab, "head_pitch": 7 * grab, "head_roll": -7 * ramp(t, OPEN + 0.9, OPEN + 1.5) * grab, "lean": 5 * grab, "twist": 4 * grab})
    if t < GROW + 2.6 or FIST - 0.2 <= t < OPEN + 0.85:
        boss.watch(GOAL if t < GRAB else boss.palm)
    elif ROAR + 0.4 < t < WIND:
        boss.watch(None)
    else:
        boss.watch(learner)

    # ---- stín na dlažbě: tůň, do které se slil; na konci se odtud rozběhne k učni
    if t < RUSH:
        shadow.alpha = 0.0
        pool = key(t, [(RISE + 0.7, 0), (RISE + 1.5, 1), (GROW + 2.6, 1), (ROAR, 0.55), (WIND, 0.5)])
    else:
        run = ramp(t, DIVE + 0.50, DARK + 0.1, "in")
        shadow.sway = 0.45 * math.sin((t - DIVE) * 5.0) * (1 - run)
        shadow.way, shadow.width = 270.0, 1.0
        shadow.length = 7.4 * ramp(t, DIVE + 0.50, DIVE + 1.75)
        shadow.root = GATE + V((0, -0.2 - 1.9 * run, 0))
        shadow.claws, shadow.look = ramp(t, DIVE + 0.8, DIVE + 1.85), ramp(t, DIVE + 0.7, DIVE + 0.95)
        shadow.alpha = 0.9 * ramp(t, DIVE + 0.45, DIVE + 0.65)
        pool = key(t, [(RUSH, 0.5), (DIVE + 0.4, 1.25, "out"), (DARK, 1.0)])
    st.pool.radius, st.pool.alpha = 1.75 * pool, 0.92 * clamp(pool * 1.5)


def play_goal(st, t: float, howl: float) -> None:
    """Světlo na konci niti a nit sama."""
    crushed, out = ramp(t, GRAB, GRAB + 0.45), 1 - ramp(t, OPEN - 0.45, OPEN)
    beat = 1.0 + 0.08 * math.sin(t * 3.1)
    if t < LOWER:                                             # v pěsti jde konec niti s dlaní; když ruka klesne, zůstane viset
        st.held = goal_at(min(t, GRAB)).lerp(st.boss.palm, ramp(t, GRAB + 0.05, GRAB + 0.35))
    goal = st.held
    st.goal.hide_render = t >= GRAB + 0.12
    m = kit.Matrix
    st.goal.matrix_world = m.Translation(goal) @ m.Rotation(t * 0.9, 4, "Z") @ m.Scale(beat, 4)
    flash = math.exp(-((t - GRAB - 0.1) / 0.12) ** 2)
    st.goal_glow.at, st.goal_glow.size = goal, 0.62 * beat * (1 - 0.35 * crushed)
    st.goal_glow.power = (0.85 - 0.55 * crushed + 0.5 * flash) * out
    st.goal_lamp.location, st.goal_lamp.data.energy = goal + V((0.05, -0.35, 0)), 26.0 * beat * (1 - 0.6 * crushed) * out
    st.goal_lamp.data.energy += 8.0 * ramp(t, OPEN, OPEN + 0.6) * (1 - ramp(t, LOWER, RUSH))     # konec niti svítí do prázdné dlaně
    st.thread.end = goal
    st.thread.blow = howl * (0.75 + 0.25 * noise(t * 3.0, 9))
    st.thread.loose = ramp(t, OPEN + 0.5, OPEN + 1.4)
    st.thread.power = 1.0 - 0.45 * ramp(t, OPEN - 0.4, OPEN + 0.1)
    st.thread.draw(t, 1.0 / st.fps)
    if OPEN + 0.15 < t < OPEN + 0.75 and st.pulse(2):      # z dlaně se vysype už jen prach světla
        st.thread.sparks.emit(3, tuple(goal), velocity=(0, -0.15, 0.1), speed=0.25, size=0.028, life=1.0, variety=0.5, jitter=0.08)


def play_air(st, t: float, howl: float) -> None:
    """Pochodně, prach a tahy větru: všechno uhýbá od řevu."""
    for i, (fire, lamp, energy, out) in enumerate(st.torches):
        x, y = TORCHES[i][0]
        gutter = 1.0 - 0.55 * math.exp(-((t - out + 0.35) / 0.12) ** 2)              # než zhasne, jednou se přikrčí
        fire.strength = (1.0 - ramp(t, out - 0.05, out + 0.22)) * gutter
        fire.push = (V((x, y, 0)) - GATE).normalized() * 1.25 * howl * (0.95 + 0.3 * noise(t * 5.0 + i, 20 + i))
        fire.push += V((0.12 * noise(t * 1.3 + i * 3, 41), 0.12 * noise(t * 1.1 + i * 3, 42), 0))
        lamp.data.energy = energy * 1.15 * fire.strength * (0.92 + 0.08 * noise(t * 5 + i * 3.1, 40 + i)) * (1 - 0.25 * howl)
        if out < t < out + 0.9 and st.pulse(2):
            st.puffs.emit(1, (x, y, 1.74), velocity=(0.05, 0, 0.7), speed=0.06, size=0.085, life=1.8, jitter=0.02)
    for lamp, energy in st.crystals:
        lamp.data.energy = 0.75 * energy * (0.9 + 0.1 * math.sin(t * 1.6 + lamp.location.x))
    st.gust.clear()
    if howl < 0.05:
        return
    if t < ROAR + 5.0 and st.pulse(3):
        a = rand(round(t * 24), 5) * math.tau
        st.dust.puff(GATE + V((math.cos(a) * 1.3, math.sin(a) * 1.3, 0.05)), 0.8 + 0.7 * howl, V((math.cos(a), math.sin(a), 0.06)))
    if once(st, "vlna", t, ROAR + VOICE_IN):
        st.dust.burst(GATE + V((0, 0, 0.04)), 1.5, 1.35)
    pale = kit.col("mist")[:3]
    steps = np.linspace(0, 1, 8)
    for k in range(16):
        life = (t * (0.8 + 0.4 * rand(k, 3)) + rand(k, 4)) % 1.0
        x, z, y = (rand(k, 6) - 0.5) * 9.0 * (1 + 0.35 * life), 0.35 + 2.6 * rand(k, 7), -6.5 - 9.0 * life
        fade = math.sin(math.pi * life) * howl * 0.10
        st.gust.line([(10.5 + x + 0.10 * math.sin(s * 5 + k), y + 1.7 * s, z + 0.05 * math.sin(s * 4 + t * 3 + k)) for s in steps], 0.05,
                     [(*pale, fade * math.sin(math.pi * s)) for s in steps])


def play_learner(st, t: float) -> None:
    """Nit → za sebe → stín na zemi → Stín → světlo → prázdná dlaň → stín u nohou."""
    hero, boss, shadow = st.hero, st.boss, st.shadow
    if t < GROW + 1.0:
        hero.watch(GATE + V((0, 0, 0.6)))
    elif t < FIST or OPEN + 1.0 < t < DIVE:
        hero.watch(boss.head())
    elif t < OPEN + 1.0:
        hero.watch(st.held)
    else:
        hero.watch(shadow.point(0.9, 0.0))
    grip = ROAR + 0.9 < t < WIND + 2.0 or t > DIVE + 1.0
    if grip:                                                  # druhá ruka chytí hůl těsně nad první
        hold, ahead = hero.hand_world("a"), direction(hero.yaw)
        hero.set(reach_a=hero.chest_world() + V((-ahead.y, ahead.x, 0)) * 0.18 + ahead * 0.36 + V((0, 0, -0.12)))
        hero.set(reach_b=hold + (hero.staff_top() - hold).normalized() * 0.17, hand_b="fist")
    lit = key(t, [(RISE, 0.35), (WIND, 0.6), (DIVE + 0.8, 0.6), (DIVE + 1.4, 1.5), (DARK - 0.25, 1.4), (DARK, 0.2)])
    st.staff_glow.at = st.staff_lamp.location = hero.staff_top()
    st.staff_glow.size, st.staff_glow.power = 0.28 + 0.12 * lit, 0.5 * lit
    st.staff_lamp.data.energy = 26.0 * lit


# ---------------------------------------------------------------------------------------------------- světlo
#: Slunce (azimut, výška, barva, síla, zisk), stín, protisvětlo, obloha (obzor, střed, vrchol), mlha, ladění, světla postav (klíč, obrys, výplň).
WARM = dict(sun=(*LOW_SUN, (1.0, 0.64, 0.36), 1.5, 1.15), shade=(0.045, 0.036, 0.105), rim=(-60, 25, "orchid", 0.35),
            sky=((0.33, 0.13, 0.42), (0.085, 0.050, 0.19), (0.014, 0.016, 0.055)), fog=(0.80, 14.0, 120.0, (0.13, 0.075, 0.22)),
            grade=(1.0, 0.98, 1.02), figure=(0.9, 1.2, 0.8))
COLD = dict(sun=(66, 34, (0.70, 0.62, 1.0), 1.25, 0.60), shade=(0.085, 0.075, 0.19), rim=(98, 20, "ice", 0.75),
            sky=((0.42, 0.16, 0.55), (0.12, 0.065, 0.27), (0.016, 0.018, 0.065)), fog=(0.80, 12.0, 110.0, (0.17, 0.085, 0.28)),
            grade=(0.98, 0.97, 1.04), figure=(0.8, 1.7, 0.9))
LOOK = {RISE: COLD, ROAR: COLD, BEHIND: COLD,
        WIND: {**COLD, "sun": (62, 30, (0.72, 0.68, 1.0), 1.3, 0.58), "rim": (215, 25, "orchid", 0.5)},
        FIST: {**COLD, "sun": (300, 38, (0.74, 0.68, 1.0), 1.2, 0.50), "rim": (100, 22, "ice", 0.8)},
        RUSH: {**COLD, "sun": (40, 48, (0.70, 0.66, 1.0), 1.2, 0.62)}}


#: Totéž pro příchod: teplý kruh pochodně ve fialovém šeru.
LOOK_IN = {ARRIVE: {**WARM, "sun": (*LOW_SUN, (1.0, 0.64, 0.36), 1.3, 0.22), "figure": (0.9, 1.6, 0.8)}, WALL: {**WARM, "figure": (1.6, 1.2, 1.6)}, TRICK: {**WARM, "figure": (1.9, 1.2, 1.9)}}


def shot_of(t: float) -> float:
    return max(start for start in LOOK if start <= t + 1e-6)


def light(st, t: float) -> None:
    shot = shot_of(t)
    look = LOOK[shot]
    azimuth, height, color, power, gain = look["sun"]
    shade = look["shade"]
    if shot == RUSH:                                          # na konci zhasne i zbytek
        lost = 0.5 * ramp(t, 33.6, 34.0) + 0.5 * ramp(t, 34.4, 34.8)
        gain, shade = gain * (1 - 0.6 * lost), tuple(c * (1 - 0.45 * lost) for c in shade)
    st.sun(azimuth, height, color, power, shade, gain)
    dress(st, look, shot)


def dress(st, look: dict, name) -> None:
    """Obloha, mlha, protisvětlo a světla postav; mění se jen na střihu."""
    if getattr(st, "lit", None) == name:
        return
    st.lit = name
    st.rimlight(*look["rim"])
    horizon, middle, top = look["sky"]
    st.sky(horizon, top, middle)
    st.fog(*look["fog"])
    st.grade(look["grade"])
    st.hero_light(**dict(zip(("key", "rim", "fill"), look["figure"])))
    st.contrast(0.003, 0.84)
    st.painted_clouds(0.5)


# ---------------------------------------------------------------------------------------------------- kamera
def shoot(st, t: float) -> None:
    hero = st.hero
    breath = V((noise(t * 0.7, 3), noise(t * 0.6, 8), noise(t * 0.8, 12) * 0.6))
    shot = shot_of(t)
    st.focus(None)
    if shot == RISE:                                          # přes nit k bráně: stín doteče, slije se do tůně a vyroste z ní celý Stín
        w = ease((t - RISE) / (ROAR - RISE), "sine")
        at = V((7.3, -13.3, 2.7)).lerp(V((7.6, -12.8, 2.3)), w)      # zleva, ať světlo a nit neleží přes lebku
        look = V((10.6, -5.8, key(t, [(RISE, 0.8), (RISE + 0.9, 0.9), (GROW + 2.0, 2.45), (ROAR, 2.5)], "sine")))
        st.camera(at + breath * 0.015, look, 74)
    elif shot in (ROAR, BEHIND):
        shake = 0.035 * key(t, [(ROAR + VOICE_IN, 0), (ROAR + VOICE_IN + 0.1, 1, "out"), (ROAR + 2.4, 0.35), (ROAR + 5, 0)])
        tremor = V((noise(t * 13, 51), noise(t * 12, 52), noise(t * 14, 53))) * shake
        if shot == ROAR:                                      # podhled z boku, oblet dopředu
            w = ease((t - ROAR) / (BEHIND - ROAR), "sine")
            a, far = math.radians(-36 - 20 * w), 7.9 - 0.7 * w
            at, look, fov = GATE + V((math.cos(a) * far, math.sin(a) * far, 0.75)), GATE + V((0.0, 0.0, 3.25)), 63
        else:                                                 # od země za učněm: jak je proti němu veliký
            w = ease((t - BEHIND) / (WIND - BEHIND), "sine")
            at, look, fov = V((12.0, -14.65, 0.75)).lerp(V((11.8, -14.65, 0.60)), w), V((9.45, -7.5, 2.55)), 60 - 2 * w
        st.camera(at + breath * 0.02 + tremor, look + tremor * 0.5, fov)
    elif shot == WIND:
        w = ease((t - WIND) / (FIST - WIND), "sine")
        at = V((12.7, -10.9, 0.95)).lerp(V((12.45, -11.1, 1.0)), w)
        st.camera(at + breath * 0.02, V((10.25, -12.32, 1.25)), 54)
        st.focus((hero.head_world() - at).length, 2.4)
    elif shot == FIST:
        w = ease((t - FIST) / (RUSH - FIST), "sine")
        at = V((12.45, -9.75, 3.15)).lerp(V((12.20, -9.40, 3.30)), w)
        st.camera(at + breath * 0.012, V((11.1, -6.3, key(t, [(GRAB, 3.12), (OPEN, 3.06, "inout")]))), 48 - 2 * w)
        st.focus((GOAL - at).length + 0.2, 3.2)
    else:
        w = ease((t - RUSH) / (DARK - RUSH), "sine")
        at = V((18.4, -3.9, 5.7)).lerp(V((15.4, -6.4, 4.6)), w)
        look = V((11.0, -7.4, 2.45)).lerp(V((10.4, -9.8, 0.5)), ramp(t, RUSH + 1.4, DARK, "sine"))
        look.z = key(t, [(RUSH + 0.75, 2.5), (DIVE + 1.0, 0.75, "inout"), (DARK, 0.85)])
        st.camera(at + breath * 0.02, look, 70 - 10 * w)

"""Sochané filmové postavy: hrdina, Ada, dítě. Těla pro kostru loutky (film/puppet.py), oblékne je film/people.py.

Míry jsou v jednotkách loutky (postava bez klobouku asi 107, jednotka 13,5 mm). Tvar i kresba se píšou v klidové póze:
x k ruce a (levá ruka postavy, vpravo z pohledu diváka), z nahoru, d dopředu k divákovi. V klidové póze visí paže i nohy
rovně dolů a žádný kloub není natočený, takže klidová poloha kosti je jen bod.

Stavebnice (hmoty, lofty, skořepiny, atlas) je společná s bossy: creature_sculpt.py. Hábit od pasu dolů nemá kosti, leží
na mřížce loutky (film/cloth.py). Oči, obočí a ústa jsou pohyblivé tvary, které film/people.py klade na výškovou mapu
tváře uloženou tady. Spuštění ručně: py -3.12 tools/cinematics/people_sculpt.py <složka> [jméno …]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "art")]
import creature_sculpt as cs  # noqa: E402
import puppet_art  # noqa: E402
from creature_sculpt import DITHER, INK, PALETTE, Clay, Path as Axis, Studio, bind, smooth, spline, unit  # noqa: E402
from film.cloth import COLS, Drape, rest_net  # noqa: E402

PPU = 3                                                             # texelů na jednotku (4,5 mm: tváře se točí zblízka)
TAU = 2*np.pi
#: Barva z LOOKS → rampa od stínu ke světlu (jen paleta hry).
RAMPS = {
    "denim": "night navy denim sky", "violet": "night plum violet orchid", "plum": "black night plum violet",
    "moss": "abyss forest moss leaf", "gold": "clay rust gold yellow cream", "tan": "clay rust tan peach",
    "umber": "black umber bark clay", "bark": "umber bark clay rust", "mist": "dusk ash mist white",
    "skin": "clay rust tan peach peach", "swarthy": "umber clay rust tan tan", "cyan": "ocean sky cyan ice white", "amber": "brick orange amber yellow cream",
    "lime": "moss leaf lime glow", "black": "black night slate dusk", "slate": "night slate dusk ash", "steel": "slate dusk ash mist white",
    "white": "ash mist white white", "cream": "tan peach cream cream white", "wine": "umber wine red salmon", "red": "umber wine red red salmon",
    "brick": "umber wine brick salmon", "rust": "umber clay rust tan", "leather": "black umber clay rust", "brown": "black umber bark clay",
    "navy": "night navy denim sky", "deep": "black night navy denim",
}


#: Přebarvitelné barvy obyvatel (viz build): kresba si místo barvy zapíše místo v rampě, barvu dosadí až podoba postavy.
SLOTS = {"cloth": 4, "trim": 4, "hair": 5, "skin": 6, "under": 4, "hat": 4}


def _slots():
    """Přidá přebarvitelná místa do společné palety jako barvy, které v ní jinak nejsou."""
    global PALETTE
    rows = []
    for i, (slot, n) in enumerate(SLOTS.items()):
        for k in range(n):
            INK[f"{slot}{k}"] = len(PALETTE)+len(rows)
            rows.append((1, 200+i, k))
        RAMPS["*"+slot] = " ".join(f"{slot}{k}" for k in range(n))
    PALETTE = cs.PALETTE = np.concatenate((PALETTE, np.array(rows, np.uint8)))


_slots()


def tone(colors, level, u, v, amount=.5):
    """Uspořádané tečkování v texelech modelu. Vrací indexy barev palety."""
    ramp = np.array([INK[k] for k in RAMPS.get(colors, colors).split()])
    z = level + amount*DITHER[np.floor(v*PPU).astype(int) % 4, np.floor(u*PPU).astype(int) % 4]
    return ramp[np.clip(np.floor(z+.5).astype(int), 0, len(ramp)-1)]


def put(where, ink, base):
    return np.where(where, ink, base)


def gauss(*pairs):
    return np.exp(-sum((v/w)**2 for v, w in pairs))


#: Prsty od ukazováku k malíčku: místo napříč dlaní, délka, tloušťka.
FINGERS = ((2.75, .93, 1.02), (.92, 1.0, 1.08), (-.92, .97, 1.04), (-2.65, .82, .92))


class Person:
    """Kosti postavy (klidové polohy) a údaje, které Studio potřebuje od modelu."""

    def __init__(self, name, look, dims, tail=None):
        self.rig, self.look, self.dims, self.spec, self.checks = name, look, dims, {}, []
        self.kid = dims["head"][0] > 33                                # dětské proporce
        self.skin, self.build = "skin", None                           # rampa kůže; vlastní průřez trupu (viz waist)
        self.stoop, self.hand_k = dims.get("stoop", 0), dims.get("hand_k", 1)      # hlava předsunutá před ramena, velikost rukou
        hips = dims["hips"]
        self.chest = hips+1+dims["belly"]
        self.top = self.chest+dims["torso"][2]-dims["belly"]          # ramena
        self.head = self.top+dims["neck"]
        uh, fh = dims["upper"][2], dims["fore_h"]
        self.arm_x = dims["torso"][0]/2+dims["upper"][0]/2-.5
        z = self.top-4
        self.shoulder, self.elbow, self.wrist = z, z-uh, z-uh-fh
        # jméno: (x, d, z)
        self.bones = {"pelvis": (0, 0, hips), "belly": (0, 0, hips+1), "chest": (0, 0, self.chest),
                      "neck": (0, self.stoop-1, self.head), "head": (0, self.stoop-1, self.head), "jaw": (0, self.stoop-1, self.head),
                      "skirt": (0, 0, 0)}
        k = self.hand_k
        for tag, s in (("a", 1), ("b", -1)):
            x = s*self.arm_x
            self.bones |= {f"sh_{tag}": (x, 0, z), f"upper_{tag}": (x, 0, z), f"el_{tag}": (x, 0, self.elbow),
                           f"fore_{tag}": (x, 0, self.elbow), f"cuff_{tag}": (x, 0, self.wrist), f"hand_{tag}": (x, 0, self.wrist),
                           f"t1_{tag}": (x-s*.6*k, 2.5*k, self.wrist-1.6*k), f"t2_{tag}": (x-s*1.5*k, 4.0*k, self.wrist-4.4*k),
                           f"thigh_{tag}": (s*dims["hip_w"], 0, hips-1), f"knee_{tag}": (s*dims["hip_w"], 0, hips-1-dims["thigh"]),
                           f"shin_{tag}": (s*dims["hip_w"], 0, hips-1-dims["thigh"]), f"boot_{tag}": (s*dims["hip_w"], 0, 0)}
            for i, (d, *_) in enumerate(FINGERS):
                self.bones |= {f"f1{i}_{tag}": (x+s*.4*k, d*k, self.wrist-5.6*k), f"f2{i}_{tag}": (x+s*.4*k, d*1.06*k, self.wrist-8.3*k)}
        for k, spot in enumerate(tail or ()):
            self.bones[f"tail{k+1}"] = (spot[0], spot[2]-1+self.stoop, self.head+spot[1])
        self.parts = {b: {} for b in self.bones}
        self.depth = {b: float(p[1]) for b, p in self.bones.items()}


class Bench(Studio):
    """Studio s osou z nahoru: body (x, z, d), kresby dostanou (x, z, d)."""

    def __init__(self, person):
        super().__init__(person)
        self.drapes, self.group, self.groups, self.net, self.lap, self.calm = [], "", [], None, None, []

    def mesh(self, *args, **kw):
        """Díl patří do právě otevřené skupiny (self.group); podoba obyvatele ji ukáže, nebo vynechá."""
        super().mesh(*args, **kw)
        self.groups.append(self.group)

    def drape(self, paint, u, s, out, **kw):
        """Díl ležící na mřížce hábitu: u po obvodu, s shora dolů, out nad látkou (stejně velká pole řady × body)."""
        points = Drape(u.ravel(), s.ravel(), out.ravel()).shape(self.net)
        self.drapes.append((self.count, u.ravel(), s.ravel(), out.ravel()))
        self.grid("skirt", self.ink(paint), self.up(np.stack((points[:, 0], points[:, 2], -points[:, 1]), 1).reshape(*u.shape, 3)), **kw)

    def smooth_last(self):
        """Poslední díl (velká hmota látky) dostane vyhlazené normály, aby hranice stínu nebyla hranatá."""
        self.calm.append((self.count-len(self.pieces[-1][0]), self.count))

    @staticmethod
    def up(points):
        points = np.array(points, float)
        points[..., 1] *= -1
        return points

    @staticmethod
    def ink(paint):
        return (lambda x, y, d: paint(x, -y, d)) if callable(paint) else paint

    def bones(self, bone):
        return (lambda q: bone(self.up(q))) if callable(bone) else bone

    def ring(self, bone, paint, points, **kw):
        self.grid(self.bones(bone), self.ink(paint), self.up(points), closed=True, **kw)

    def cover(self, bone, paint, rings, thick, lining, soft=True):
        self.shell(self.bones(bone), self.ink(paint), self.up(rings), thick, self.ink(lining), soft)

    def stone(self, bone, paint, center, radii, axes=((1, 0, 0), (0, 1, 0), (0, 0, 1)), **kw):
        """Oblý tvar: první osa je dlouhá (póly)."""
        self.pebble(bone, self.ink(paint), self.up(center), self.up(axes), radii, **kw)

    def rod(self, bone, paint, knots, count=8, sides=8, guide=(0, 0, 1), soft=True, flat=1.0):
        """Trubka podél křivky (x, z, d, poloměr). flat = poměr druhého poloměru."""
        rows = spline(self.up(knots), count)
        self.loft(bone, self.ink(paint), np.column_stack((rows, rows[:, 3]*flat)), sides=sides, guide=guide, soft=soft)

    def cloth(self, bone, paint, front, thick):
        """Kus látky s tloušťkou: řady shora dolů × body proti směru hodin (při pohledu shora od +x k divákovi)."""
        self.sheet(self.bones(bone), self.ink(paint), self.up(front), thick)

    def strand(self, bone, ramp, knots, wide, thick, center, level=1.7, count=11, tip=.06, root=.55, seed=0.):
        """Pramen vlasů: plochá čočka podél křivky (x, z, d), leží na hlavě se středem center, ke špičce se zužuje."""
        path = spline(self.up(knots), count)
        out = unit(path-self.up(center))
        way = unit(np.gradient(path, axis=0))
        side = unit(np.cross(way, out))
        out = np.cross(side, way)
        t = np.linspace(0, 1, count)
        shape = np.interp(t, (0, .25, .55, .82, 1), (root, 1, .92, .56, tip))[:, None]
        ring = [path+side*wide*shape*a+out*thick*np.maximum(shape, .25)*b
                for a, b in ((-1, -.15), (-.62, .55), (0, .95), (.62, .55), (1, -.15), (.5, -.5), (0, -.6), (-.5, -.5))]
        axis = Axis(np.column_stack((path, np.full(count, wide))), belly=out)

        def paint(x, y, d):
            _, s, a, _ = axis.project(x, y, d, frame=True)
            across, u = np.sin(a), s/axis.length
            shine = gauss((u-.3+.05*np.sin(across*5+seed), .13))
            line = np.sin(across*7+seed*3+.6*np.sin(u*6))
            return tone(ramp, level+.95*shine+.38*line-.75*smooth(.72, 1, abs(across))-.6*smooth(.16, 0, u)-.35*smooth(.7, 1, u), x+d, y, .45)
        self.grid(self.bones(bone), paint, np.stack(ring, axis=1), closed=True)


# ============================================================================================================ tělo
def waist(p):
    """Půlšířka, půlhloubka a posun středu dopředu podle výšky (z). p.build = řádky (z od ramen, šířka, hloubka[, posun])."""
    if p.build is not None:
        rows = np.array([(*row, -.6)[:4] for row in p.build], float)
        fine = spline(rows, 80)
        z = np.maximum.accumulate(fine[:, 0])+p.top
        return tuple((lambda v, c=c: np.interp(v, z, c)) for c in fine[:, 1:].T)
    w, top = p.dims["torso"][0]/32, p.top
    z = np.array((top-32, top-27, top-20, top-12, top-6, top-2.5, top-.6, top+1.2, top+3))
    fore = lambda v: np.full(np.shape(v), -.6)
    if p.kid:
        return (lambda v: np.interp(v, z, np.array((13.6, 13.9, 16.9, 16.8, 16.8, 16.4, 14.2, 10.4, 6.4))*w),
                lambda v: np.interp(v, z, np.array((9.3, 9.6, 12.8, 12.0, 10.8, 9.6, 8.4, 7.2, 6.2))*w), fore)
    return (lambda v: np.interp(v, z, np.array((13.6, 13.4, 14.8, 16.6, 17.6, 17.4, 15.4, 10.8, 6.4))*w),
            lambda v: np.interp(v, z, np.array((9.3, 9.0, 9.9, 10.9, 10.7, 9.8, 8.6, 7.2, 6.2))*w), fore)


def torso_weights(p):
    """Váhy trupu podle výšky; látka u podpaží jde zpola za ramenem."""
    girth, w = p.bones["belly"][2]+3.5, p.dims["torso"][0]/32

    def hang(q):
        z = q[..., 1]
        out = bind([(girth-6, "pelvis"), (girth-1, "belly"), (p.chest-2, "belly"), (p.chest+5, "chest")], z)
        pull = smooth(12.5*w, 18*w, abs(q[..., 0]))*smooth(p.top-15, p.top-6, z)*.55
        left = q[..., 0] > 0
        out = {k: v*(1-pull) for k, v in out.items()}
        out["sh_a"], out["sh_b"] = pull*left, pull*~left
        return out
    return hang


def robe(st, p, cloth, trim, stripe=True, deco=None, calm=1.0):
    """Horní díl: sbíhá se k opasku, od ramen k němu vedou tahy, vpředu je lišta. deco(x, z, d, úhel, barvy) dokreslí
    šněrování, prošívání…, calm zmenší sklady (pevná látka, zbroj)."""
    wide, deep, fore = waist(p)
    n, girth = 88, p.bones["belly"][2]+3.5
    a = np.arange(n)*TAU/n

    def gather(a, z):
        """Nabrání nad opaskem a tahy od ramen: −1 údolí … 1 hřbet."""
        low = smooth(girth+17, girth+1, z)
        pulls = np.sin(a*9+1.4*np.sin(a*2+.5)+(z-girth)*.05)
        slant = np.sin(abs(np.cos(a))*5.5-(z-girth)*.34+np.sin(a)*2)
        return pulls*low+slant*(1-low)*.65
    rows = []
    for z in np.concatenate((np.linspace(p.top+2.4, p.top-6, 9), np.linspace(p.top-8.5, girth-5, 13))):
        w, h = wide(z), deep(z)
        c, s = np.cos(a), np.sin(a)
        c, s = np.sign(c)*abs(c)**.92, np.sign(s)*abs(s)**.92
        out = .62*calm*gather(a, z)*smooth(p.top+1, p.top-6, z)
        if stripe:
            front = smooth(3.4, 2.0, abs(w*c))*(s > 0)
            out = out*(1-front)+.55*front*(abs(w*c) < 2.1)
        rows.append(np.stack((c*(w+out), np.full(n, z), s*(h+out)+fore(z)), 1))

    def paint(x, z, d):
        a = np.arctan2((d-fore(z))/deep(z), x/wide(z))
        g = gather(a, z)*calm
        level = 1.65+.62*g+.25*smooth(p.top-12, p.top, z)-.75*smooth(girth+4.5, girth+1.5, z)-.35*smooth(.2, -.8, np.sin(a))
        level = level-.55*smooth(12, 15.5, abs(x)*32/p.dims["torso"][0])*smooth(p.top-18, p.top-9, z)*smooth(p.top-1, p.top-5, z)        # stín pod paží
        ink = tone(cloth, level, x+.6*d, z)
        if deco:
            ink = deco(x, z, d, a, ink)
        if not stripe:
            return ink
        ink = put((abs(abs(x)-2.35) < .3) & (d > 0), tone(cloth, .35, x, z), ink)
        return put((abs(x) < 1.75) & (d > 0), tone(trim, 1.85+.5*np.sin(z*.9)-.7*smooth(1.0, 1.7, abs(x)), x, z), ink)

    st.ring(torso_weights(p), paint, np.array(rows), caps=False)


def belt(st, p, ramp, metal, buckle=True):
    """Pás látky s mosaznou sponou; sedí na spáře mezi horním dílem a sukní."""
    wide, deep, fore = waist(p)
    z0 = p.bones["belly"][2]+4.2
    mid = float(fore(z0))
    n = 64
    a = np.arange(n)*TAU/n
    rows = []
    for dz, out in ((-3.0, .4), (-2.7, 1.5), (-1.4, 1.75), (-.2, 1.35), (.2, 1.35), (1.4, 1.75), (2.7, 1.5), (3.0, .4)):
        rows.append(np.stack((np.cos(a)*(wide(z0)+out), z0+dz-.5*np.sin(a), np.sin(a)*(deep(z0)+out)+mid), 1))

    def paint(x, z, d):
        a = np.arctan2(d, x)
        v = z-z0+.5*np.sin(a)
        level = 1.95+.55*np.sin(v*2.1+.7*np.sin(a*4))-.75*smooth(2.2, 2.9, abs(v))+.35*smooth(0, 1, np.sin(a))
        return put(abs(v) < .28, tone(ramp, .6, x+d, z), tone(ramp, level, x+d, z))
    st.ring("belly", paint, np.array(rows))
    if not buckle:
        return
    front = deep(z0)+1.7+mid

    def brass(x, z, d):
        return tone(metal, 2.35+.8*np.sin(x*1.1-(z-z0)*1.3), x, z)
    ring = np.arange(16)*TAU/16

    def square(r, k=.55):
        return np.stack((np.sign(np.cos(ring))*abs(np.cos(ring))**k*r, z0-.5+np.sign(np.sin(ring))*abs(np.sin(ring))**k*r*1.02), 1)
    rows = [np.column_stack((square(r), np.full(16, front+d))) for r, d in ((4.0, -1), (4.2, .1), (3.8, 1.0), (2.7, 1.0), (2.3, .35))]
    st.ring("belly", brass, np.array(rows), caps=False, soft=False)
    st.stone("belly", lambda x, z, d: tone(metal, 1.35+.5*np.sin(x*2), x, z), (0, z0-.5, front+.1), (.7, 2.5, 2.5), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), sides=12)
    st.rod("belly", brass, [(-.2, z0-2.9, front+1.1, .5), (0, z0-.5, front+1.5, .55), (.2, z0+1.9, front+1.1, .5)], 5, 6, guide=(1, 0, 0))


def pleats(u, s):
    """Sklady hábitu: 0 v údolí, 1 na hřbetu. Od pasu se rozbíhají a dělí."""
    t = u/COLS*TAU
    phase = 6.5*t+.55*np.sin(2*t+.8)+.35*np.sin(5*t+s*1.6)
    big = abs(np.sin(phase))**.66
    fine = .5+.5*np.sin(phase*2+1.3*np.sin(3*t)+s*2)
    return big*.78+fine*.22


class Lap:
    """Mřížka hábitu v klidu a cesta zpět: z bodu (x, z, d) místo na látce (u po obvodu, s shora dolů)."""

    def __init__(self, p):
        self.net = net = rest_net(p.dims, p.bones["belly"][2], p.dims["hips"]-1, 3.9)
        flat = lambda u, s: Drape(u, s, np.zeros(len(u))).shape(net)
        self.line = flat(np.zeros(60), np.linspace(0, 1, 60))[::-1, 2]
        around = flat(np.linspace(0, COLS, 241), np.full(241, .7))
        self.turn = np.unwrap(np.arctan2(around[:, 0]/around[:, 0].max(), -around[:, 1]/abs(around[:, 1]).max()))
        self.size = np.array([np.ptp(flat(np.linspace(0, COLS, 49), np.full(49, q)), axis=0)/2 for q in np.linspace(0, 1, 12)])

    def where(self, x, z, d):
        s = np.interp(z, self.line, np.linspace(1, 0, 60))
        w, h = (np.interp(s, np.linspace(0, 1, 12), self.size[:, k]) for k in (0, 1))
        a = np.arctan2(x/w, d/h)
        return np.interp(np.where(a < self.turn[0], a+TAU, a), self.turn, np.linspace(0, COLS, 241)), s


def skirt(st, p, cloth, trim, stripe=True, band=.925, reach=.95, full=1.0, deco=None, fold=pleats):
    """Hábit od pasu k lemu na mřížce loutky: sklady jsou posun po normále, uvnitř je tmavá podšívka. reach = kam sahá lem
    (0,5 kolena), full = hloubka skladů, deco(u, s, x, z, barvy) dokreslí vzor, fold = kresba skladů."""
    lap = Lap(p)
    st.net, st.lap = lap.net, lap
    n = 132
    u = np.arange(n)*COLS/n
    s = np.concatenate((np.linspace(0, band-.025, 17), (band-.007, band+.007, band+.04, .992, 1.0)))
    uu, ss = np.meshgrid(u, s)

    def lift(uu, ss):
        calm = 1-.85*gauss((uu-2, .42)) if stripe else 1
        out = full*(.35+2.7*smooth(.02, .95, ss*reach**.5))*(fold(uu, ss)-.62)*calm+.35
        return out+.42*smooth(band-.004, band+.006, ss)-.35*smooth(.985, 1, ss)
    out = lift(uu, ss)+.5*((abs(uu-2) < .16) & stripe)*(ss < band)

    def paint(x, z, d):
        u, q = lap.where(x, z, d)
        q = q/reach
        f = fold(u, q)
        calm = 1-.7*gauss((u-2, .42)) if stripe else 1
        level = .5+1.75*f*calm+.75*(1-calm)+.3*smooth(.9, .3, q)-.55*smooth(.1, .0, q)-.3*smooth(3, 6, abs(u-2))
        ink = tone(cloth, level, x+.6*d, z)
        if deco:
            ink = deco(u, q, x, z, ink)
        if stripe:
            ink = put(abs(abs(u-2)-.235) < .035, tone(cloth, .3, x, z), ink)
            ink = put(abs(u-2) < .175, tone(trim, 1.9+.5*np.sin(z*.8)-.7*smooth(.1, .17, abs(u-2)), x, z), ink)
        rim = tone(trim, 1.0+1.35*f-.9*smooth(1-(1-band)*.4, 1, q)-.5*smooth(band+.02, band, q), x+.6*d, z)
        return put(q > band, rim, ink)
    st.drape(paint, uu, ss*reach, out, closed=True, caps=False)
    # Podšívka je vidět jen zespodu, stačí jí spodní polovina.
    u2, s2 = np.meshgrid(u[::2], np.array((1.0, .985, .9, .75, .55, .4)))
    low = p.dims["hips"]*(1-reach)
    st.drape(lambda x, z, d: tone(cloth, .1+.4*smooth(12, 4, z-low), x+d, z), u2, s2*reach, lift(u2, s2)-1.0, closed=True, caps=False)


def sleeve(st, p, tag, cloth, trim, bell=1.0, arm=1.0, loose=True, deco=None):
    """Rukáv: všitá hlavice, volný loket, rozšířená manžeta s lemem a tmavým vnitřkem. bell = šířka manžety, arm = tloušťka
    paže, loose = manžeta za rukou dojíždí (úzký rukáv drží na zápěstí)."""
    s = 1 if tag == "a" else -1
    x0, z0, ze, zw = s*p.arm_x, p.shoulder, p.elbow, p.wrist
    n = 40
    a = np.arange(n)*TAU/n
    end = zw+.6
    zs = np.concatenate((z0+np.array((2.9, 2.5, 1.6, .2)), np.linspace(z0-2, ze+3, 7), np.linspace(ze+1.5, ze-3, 4), np.linspace(ze-5.5, end+3, 5), (end+2.2, end+1, end)))
    key = np.array((end-.1, end+3, (ze+zw)/2, ze-2, ze+3, z0-6, z0-1.5, z0+.8, z0+2.2, z0+3.0))
    size = np.array((6.5*bell, 6.1*bell, 2.75*(1+bell) if bell < 1 else 5.5, 4.9*arm, 4.7*arm, 5.1*arm, 5.3*arm, 4.7*arm, 3.2*arm, .6))

    def crease(a, z):
        bend = gauss((z-ze, 4.5))
        long = np.sin(a*4+.9*np.sin(a*2+1)+(z-ze)*.09*s)
        cross = np.sin((z-ze)*1.25+1.2*np.sin(a+.6))
        return long*(1-.8*bend)*(.35+.65*smooth(z0, end, z))+cross*bend*(.6+.4*np.sin(a))

    def shift(z):
        return -s*2.2*smooth(z0-10, z0+4, z)
    rows = []
    for z in zs:
        r = np.interp(z, key, size)
        out = .62*crease(a, z)*smooth(z0+4, z0-1, z)+.35*smooth(end+3.05, end+2.8, z)
        rows.append(np.stack((x0+shift(z)+np.cos(a)*(r*.95+out), np.full(n, z), np.sin(a)*(r*1.08+out)), 1))

    def paint(x, z, d):
        a = np.arctan2(d, x-x0-shift(z))
        c = crease(a, z)
        level = 1.6+.62*c+.35*smooth(z0-4, z0+3, z)-.35*smooth(.4, -.9, np.cos(a)*s)-.5*smooth(end+5.5, end+3, z)
        ink = tone(cloth, level, x+.6*d, z)
        ink = deco(x, z, d, a, ink) if deco else ink
        return put(z < end+2.95, tone(trim, 1.75+.8*c-.6*smooth(end+.8, end, z), x+d, z), ink)
    keys = [(-(z0+4.5), f"sh_{tag}"), (-(z0-5), f"upper_{tag}"), (-(ze+4.2), f"upper_{tag}"), (-ze, f"el_{tag}"), (-(ze-4.2), f"fore_{tag}"),
            (-(ze-8), f"fore_{tag}"), (-end, f"cuff_{tag}" if loose else f"fore_{tag}")]
    st.cover(lambda q: bind(keys, -q[..., 1]), paint, np.array(rows), .8, lambda x, z, d: tone(cloth, .55+.6*smooth(end+5, end, z), x+d, z))


def skin_tone(x, z, d, level=2.55, amount=.4, ramp="skin"):
    return tone(ramp, level, x+.7*d, z, amount)


def hand(st, p, tag, bare=False):
    """Ruka: hřbet a dlaň, čtyři prsty po dvou článcích, palec se dvěma. V klidu míří prsty dolů, dlaň k tělu, palec dopředu.
    bare = holé předloktí až k lokti (vyhrnuté rukávy), 2 = svalnaté."""
    s, k = 1 if tag == "a" else -1, p.hand_k
    x0, z0, ze = s*p.arm_x, p.wrist, p.elbow

    def at(x, z, d):
        return np.array((x0+s*x*k, z0+z*k, d*k))

    def paint(x, z, d):
        q, v, e = (x-x0)*s/k, (z-z0)/k, d/k
        knuckle = sum(gauss((e-f, .55), (v+5.2, .8)) for f, *_ in FINGERS)*(q > .6)
        gap = sum(gauss((e-f, .2)) for f in (1.84, 0, -1.8))*smooth(-4.4, -5.6, v)*(v > -7)
        return skin_tone(x, z, d, 2.95-.18*smooth(.4, -1.6, q)-.2*smooth(-9.5, -12, v)-.28*gauss((v+8.2, .5))-.45*gap+.2*knuckle, ramp=p.skin)
    m = f"hand_{tag}"
    # Předloktí drží kost předloktí, zápěstí se mezi ním a dlaní ohýbá.
    if bare:
        long = ze-z0

        def muscle(x, z, d):
            v, a = (z-z0)/long, np.arctan2(d, (x-x0)*s)
            return skin_tone(x, z, d, 2.85-.75*(bare > 1)*gauss((np.sin(a*1.5+v*2.2), .13))*smooth(.2, .5, v)*smooth(.95, .7, v), amount=.2, ramp=p.skin)
        rows = [(*at(0, (z*long)/k, d), (r if bare > 1 else 2.7+(r-2.7)*.62)*p.dims["upper"][0]/9) for z, d, r in
                ((1.12, .1, 4.1), (.97, .2, 4.3), (.78, .4, 4.75), (.55, .3, 4.2), (.3, 0, 3.15), (.09, -.1, 2.6), (-.05, 0, 2.7))]
        st.rod(lambda q, r: bind([(-ze-3, f"upper_{tag}"), (-ze, f"el_{tag}"), (-ze+4, f"fore_{tag}"), (-z0-5, f"fore_{tag}"), (-z0+.8, m)], q[..., 1]),
               muscle, rows, 20, 14, flat=.93)
    else:
        st.rod(lambda q, r: bind([(-z0-5, f"fore_{tag}"), (-z0+.8, m)], q[..., 1]), paint,
               [(*at(0, 13, 0), 2.9*k), (*at(0, 6, -.2), 2.5*k), (*at(0, 1.5, -.1), 2.05*k), (*at(.1, -.8, 0), 2.35*k)], 12, 10, flat=.9)
    clay = Clay()
    for c, r, w in (((.25, -3.1, -.1), (1.75, 3.3, 3.2), 1.2), ((.35, -5.0, -.1), (1.6, 1.7, 3.6), 1.4),
                    ((-.7, -2.7, 1.9), (1.45, 2.4, 1.5), 1.2), ((-.6, -3.2, -2.0), (1.2, 2.2, 1.3), 1.2)):   # bříško palce, malíková hrana
        clay.mass(m, Bench.up(at(*c)), tuple(np.array(r)*k), w*k)
    clay.sculpt(st, st.ink(paint), step=.75*k)
    for i, (d, long, r) in enumerate(FINGERS):
        a, b, c = at(.4, -5.0, d), at(.4, -8.3, d*1.09), at(.35, -8.3-3.3*long, d*1.2)
        r = r*k

        def nail(x, z, d_, c=c):
            tip = (z < c[1]+1.7*k) & (z > c[1]+.35*k) & ((x-x0)*s > .85*k)
            return put(tip, INK["cream" if p.skin != "swarthy" else "peach"], paint(x, z, d_))
        st.rod(f"f1{i}_{tag}", paint, [(*a, r*.98), (*((a+b)/2), r), (*b, r)], 5, 8)
        st.stone(f"f2{i}_{tag}", paint, b, (r*1.02,)*3, sides=8)
        st.rod(f"f2{i}_{tag}", nail, [(*b, r), (*(b*.45+c*.55), r*.97), (*(b*.1+c*.9), r*.78), (*c, r*.25)], 7, 8)
    a, b, c = at(-.6, -1.6, 2.5), at(-1.5, -4.4, 4.0), at(-1.7, -7.0, 4.6)
    st.rod(f"t1_{tag}", paint, [(*a, 1.35*k), (*((a+b)/2), 1.3*k), (*b, 1.15*k)], 5, 8, guide=(1, 0, 0))
    st.stone(f"t2_{tag}", paint, b, (1.17*k,)*3, sides=8)
    st.rod(f"t2_{tag}", paint, [(*b, 1.15*k), (*(b*.4+c*.6), 1.12*k), (*(b*.1+c*.9), .85*k), (*c, .3*k)], 7, 8, guide=(1, 0, 0))


def boot(st, p, tag, leather="umber", cuff="bark", high=13.6, wide=1.0):
    """Bota: měkká kůže, podrážka s prošitím, ohrnutý okraj ve výšce high (holínky mají holeň za lýtkem)."""
    s = 1 if tag == "a" else -1
    x0 = s*p.dims["hip_w"]
    m = f"boot_{tag}"
    clay = Clay()
    clay.mass(m, (x0+s*.5, -3.0, 4.3), (4.9*wide, 3.9, 5.6), 2)
    clay.mass(m, (x0+s*.2, -4.4, 1.2), (4.2*wide, 3.9, 5.0), 2.5)
    clay.mass(m, (x0, -3.2, -3.6), (4.1*wide, 4.0, 3.9), 2)
    clay.tube(m, Axis([(x0, -5, -2.4, 4.0*wide), (x0, -9, -2.6, 3.9*wide), (x0, -12.5, -2.6, 4.2*wide)], side=(1, 0, 0)), 2)
    clay.cut(lambda x, y, d: -y, .5)

    def paint(x, z, d):
        crease = np.sin(z*1.5+d*.5)*gauss((d-1.5, 3), (z-6.5, 3))
        ink = tone(leather, 1.75+.5*crease+.7*gauss((d-6, 2.6), (z-5.5, 1.6))-.6*smooth(3, 1.6, z), x+d, z)
        ink = put((z > 1.3) & (z < 1.75), tone("bark rust tan", .8+np.sin((x+d)*4), x+d, z), ink)
        return put(z < 1.35, tone("black umber", .35, x+d, z), ink)
    clay.sculpt(st, st.ink(paint), step=1.0)
    ring = np.arange(16)*TAU/16
    lean = lambda z: -2.6+1.7*smooth(10, 24, z)                       # holeň stoupá k ose nohy
    if high > 15:
        def shaft(x, z, d):
            return tone(leather, 1.7+.55*np.sin(z*1.1+1.3*np.sin(np.arctan2(d, x-x0)*2))*smooth(high, high-7, z)+.4*np.cos(np.arctan2(x-x0-1.5, d+2)), x+d, z)
        rows = [(x0, z, lean(z), (4.1+.09*max(0, z-11)+.25*np.sin(z*1.1))*wide) for z in np.linspace(9.5, high-.6, 9)]
        st.rod(lambda q, r: bind([(-12.5, f"shin_{tag}"), (-8.5, m)], q[..., 1]), shaft, rows, 11, 16)
    top = 4.0+.09*max(0, high-13.6)
    rows = [np.stack((x0+np.cos(ring)*q*top*wide, np.full(16, high+z), lean(high)+np.sin(ring)*q*top*1.02*wide), 1)
            for z, q in ((0, .9), (.2, 1.17), (-1.0, 1.27), (-2.6, 1.2), (-2.9, 1.0))]
    st.ring({m: .6, f"shin_{tag}": .4} if high < 15 else f"shin_{tag}",
            lambda x, z, d: tone(cuff, 2.0-.8*smooth(high-2, high-2.8, z)+.4*np.sin(np.arctan2(d-lean(high), x-x0)*5), x+d, z), np.array(rows), caps=False)
    if high < 15:
        st.rod(f"shin_{tag}", lambda x, z, d: tone("black night slate", .8+.4*np.sin(z*.9+d), x+d, z),
               [(x0, 11, -2, 3.4), (x0, 15, -1.4, 3.5), (x0, 19, -.8, 3.2)], 5, 10)


# ============================================================================================================ hlava
#: Lebka jako hmoty: (x, z, d, poloměry) v osách hlavy; cheek a jaw jsou zrcadlené páry. Každá postava má vlastní odchylky.
SKULL = dict(cran=(0, 16.8, -1.4, 13.3, 11.2, 12.4), mid=(0, 11.0, 3.0, 11.3, 9.4, 9.7), cheek=(5.4, 7.4, 6.1, 5.3, 4.6, 5.2),
             jaw=(4.5, 5.9, .2, 5.0, 4.5, 6.6), chin=(0, 2.7, 7.2, 4.1, 2.5, 3.9), lip=(0, 5.55, 11.6, 2.6, .9, 1.0), brow=0.,
             blush=(7.7, 7.4, 2.3, 1.4), extra=())


class Head:
    """Hlava v místních osách (počátek = kloub hlavy). k = zvětšení proti dospělé hlavě 30 × 28, skull = odchylky od SKULL."""

    def __init__(self, st, p, k=1.0, **skull):
        self.st, self.p, self.k, self.z0, self.d0 = st, p, k, p.head, p.stoop-1
        self.skull = {**SKULL, **skull}
        c, base = self.skull["cran"], SKULL["cran"]
        self.grow = np.array([c[i]/base[i] for i in (3, 4, 5)])           # vlasy a klobouk jdou za velikostí lebky
        self.centre = np.array((0, 15.6+c[1]-base[1], -1.6+c[2]-base[2]))

    def at(self, x, z, d):
        return np.array((x*self.k, self.z0+z*self.k, d*self.k+self.d0))

    def local(self, x, z, d):
        return x/self.k, (z-self.z0)/self.k, (d-self.d0)/self.k

    def surface(self, x, z):
        """Jak daleko vpředu je v místě (x, z) kůže tváře (osy hlavy)."""
        x0, z0, step, high = self.st.facemap
        i = np.clip(np.round((np.asarray(x, float)*self.k-x0)/step).astype(int), 0, high.shape[0]-1)
        j = np.clip(np.round((np.asarray(z, float)*self.k-z0)/step).astype(int), 0, high.shape[1]-1)
        return high[i, j]/self.k

    def mass(self, clay, bone, c, r, blend, angle=0):
        clay.mass(bone, Bench.up(self.at(*c)), tuple(np.array(r, float)*self.k), blend*self.k, angle)

    def tube(self, clay, bone, knots, blend, count=16, belly=(0, 0, 1)):
        rows = [(*Bench.up(self.at(x, z, d)), r*self.k) for x, z, d, r in knots]
        clay.tube(bone, Axis(spline(rows, count), belly=belly), blend*self.k)

    def face(self, ears=True, blush="salmon", shade=0.):
        """Lebka, čelo, tváře, čelist a brada v jedné hmotě (nos je pohyblivá část tváře). Vrací pole hmoty."""
        clay, k, q = Clay(), self.k, self.skull
        self.mass(clay, "head", q["cran"][:3], q["cran"][3:], 4)
        self.mass(clay, "head", q["mid"][:3], q["mid"][3:], 4)
        for s in (-1, 1):
            for part in ("cheek", "jaw"):
                x, z, d, *radii = q[part]
                self.mass(clay, "head", (s*x, z, d), radii, 3.5)
            if q["brow"]:                                                     # nadočnicový oblouk
                self.tube(clay, "head", [(s*1.6, 15.9, 10.6, q["brow"]), (s*5.6, 16.6, 9.6, q["brow"]*1.1), (s*9.4, 15.6, 6.6, q["brow"]*.7)], 2.4)
        self.mass(clay, {"jaw": .8, "head": .2}, q["chin"][:3], q["chin"][3:], 3.2)
        for bone, x, z, d, *radii in q["extra"]:
            for s in (-1, 1) if x else (1,):
                self.mass(clay, bone, (s*x, z, d), radii, 2.6)
        self.mass(clay, "head", q["lip"][:3], q["lip"][3:], 1.8)              # horní ret vystupuje
        bx, bz, bw, bh = q["blush"]
        wide, skin = q["cran"][3]/13.3, self.p.skin

        def paint(x, z, d):
            x, z, d = self.local(x, z, d)
            side, z = abs(x)/wide, z-q["chin"][1]+SKULL["chin"][1]             # stín pod bradou začíná až pod ní
            level = 2.78-.1*smooth(10.5, 14, side)-.85*smooth(2.6, 1.6, z)*smooth(8, 6, d)
            level = level-shade*smooth(17, 24, z)
            rose = gauss((abs(x)-bx, bw), (z+q["chin"][1]-SKULL["chin"][1]-bz, bh))*(d > 0)
            u, v = np.floor((x+.7*d)*k*PPU).astype(int) % 4, np.floor(z*k*PPU).astype(int) % 4
            return put(rose+.5*DITHER[v, u] > .68, INK[blush], skin_tone(x*k, z*k, d*k, level, .34, skin))
        clay.sculpt(self.st, self.st.ink(paint), step=.9*k)
        self.map(self.st.pieces[-1])
        points = self.st.pieces[-1][0]
        x, z, d = self.local(points[:, 0], -points[:, 1], points[:, 2])
        round_ = np.stack((x/(13.3*wide)**2, (z-12)/14**2, (d+1)/13**2), 1)          # tvář se svítí jako hladké vejce, ne po hrbolech
        self.st.egg = (self.st.count-len(points), round_/np.linalg.norm(round_, axis=1)[:, None])
        if ears:
            for s in (-1, 1):
                self.ear(s)
        z0 = self.z0
        d0, t = self.d0, self.p.dims["torso"][0]/32
        neck = np.array([(0, z0+3, d0, 5.0*t, 5.0*t), (0, z0-1, d0-.4, 4.7*t, 4.7*t), (0, z0-5, -1.6+.4*self.p.stoop, 5.6*t, 5.6*t)])
        self.st.loft(lambda q, r: bind([(-z0-1.5, "neck"), (-z0+4, "chest")], q[..., 1]),
                     self.st.ink(lambda x, z, d: skin_tone(x, z, d, 2.0, .2, skin)), Bench.up(neck), sides=14)
        return clay

    def ear(self, s, size=1.0):
        """Boltec: lalok, okraj a mušle."""
        k, w = self.k, self.grow[0]

        def paint(x, z, d):
            a, b, c = self.local(x, z, d)
            return skin_tone(x, z, d, 2.8-.85*(np.hypot((b-11.2)/3.4, (c+.9)/2.3) < .55)*(abs(a) > 13.6*w), .2, self.p.skin)
        q = k*size
        self.st.stone("head", paint, self.at(s*13.5*w, 11, -1.0), (3.5*q, 2.4*q, 1.15*k), ((s*.18, 1, -.12), (s*.25, 0, -1), (1, 0, s*.25)), sides=12)
        ring = [self.at(s*(13.5*w+.85+.3*np.sin(t*2)), 11.2+3.1*size*np.cos(t), -1.2-2.0*size*np.sin(t)) for t in np.linspace(-.5, 2.9, 9)]
        self.st.rod("head", paint, [(*c, .55*k) for c in ring], 12, 6, guide=(1, 0, 0))

    def scalp(self, ramp, back=0., level=1.0):
        """Podklad vlasů: těsná čepice s výřezem pro tvář, aby mezi prameny nebyla kůže. back = objem v týle."""
        clay = Clay()
        (w, h, deep), low = self.grow, self.centre[1]-15.6
        self.mass(clay, "head", (0, 17.2+low, -2.4), (14.0*w, 11.9*h, 12.9*deep), 3)
        self.mass(clay, "head", (0, 9.5, -6.5), (12.6*w, 7.5+back, 8.2*deep), 4)
        clay.cut(lambda x, y, d: (lambda a, b, c: np.sqrt((a/(12.6*w))**2+((b-9)/12.4)**2+((c-13)/14.5)**2)-1)(*self.local(x, -y, d))*12*self.k, 1.0)

        def paint(x, z, d):
            a, b, c = self.local(x, z, d)
            return tone(ramp, level+.5*np.sin(np.arctan2(a, c+2)*22+b*.2)-.4*smooth(10, 3, b), x+d, z)
        clay.sculpt(self.st, self.st.ink(paint), step=1.2*self.k)

    def lock(self, ramp, a0, a1, start, low, wide, thick=.8, seed=0., level=1.6, lift=1.0, flick=.6, hang=None, count=12):
        """Pramen po lebce: vyrůstá ve směru a0 (stupně, 0 = čelo, 90 = k ruce a) start stupňů od temene, stáčí se k a1
        a končí ve výšce low. hang = (x, z, d): od spánku dál visí volně k tomuto bodu."""
        centre, size = self.centre, np.array((14.1, 12.9, 13.0))*self.grow*lift
        end = np.degrees(np.arccos(np.clip((low-centre[1])/size[1], -.93, 1)))
        knots = []
        for t in np.linspace(0, 1, 5):
            polar, a = np.radians(start+(end-start)*t), np.radians(a0+(a1-a0)*t**1.3)
            grow = 1+.02*flick*t**3*4
            knots.append(centre+size*np.array((np.sin(polar)*np.sin(a), np.cos(polar), np.sin(polar)*np.cos(a)))*(grow, 1, grow))
        if hang is not None:
            last, drop = knots[-1], np.array(hang, float)
            knots += [last*.55+drop*.45+(0, 0, -.4), drop*.8+last*.2, drop]
        z0, k = self.z0, self.k
        soft = lambda q: bind([(-(z0+3*k), "head"), (-(z0-5), "neck"), (-(z0-14), "chest")], -q[..., 1])
        self.st.strand("head" if hang is None else soft, ramp, [self.at(*q) for q in knots], wide*k, thick*k, self.at(*(centre-(0, 3, 0))),
                       level, count if hang is None else count+6, seed=seed)

    def map(self, piece):
        """Výšková mapa předku tváře: kam si sednou oči a ústa (d podle x, z v osách hlavy)."""
        points, quads = piece[0], piece[1]-(self.st.count-len(piece[0]))
        step = .5
        xs, zs = np.arange(-14, 14.01, step)*self.k, np.arange(-1, 28.01, step)*self.k
        high = np.full((len(xs), len(zs)), -99.)
        tri = np.concatenate((points[quads[:, [0, 1, 2]]], points[quads[:, [0, 2, 3]]]))
        tri = np.stack((tri[..., 0], -tri[..., 1]-self.z0, tri[..., 2]-self.d0), -1)
        for t in tri[tri[..., 2].min(1) > 0]:
            i0, i1 = np.searchsorted(xs, (t[:, 0].min(), t[:, 0].max()))
            j0, j1 = np.searchsorted(zs, (t[:, 1].min(), t[:, 1].max()))
            (ax, az, ad), (bx, bz, bd), (cx, cz, cd) = t
            det = (bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
            if i0 == i1 or j0 == j1 or abs(det) < 1e-9:
                continue
            gx, gz = np.meshgrid(xs[i0:i1], zs[j0:j1], indexing="ij")
            u = ((bz-cz)*(gx-cx)+(cx-bx)*(gz-cz))/det
            v = ((cz-az)*(gx-cx)+(ax-cx)*(gz-cz))/det
            ok = (u > -1e-6) & (v > -1e-6) & (u+v < 1+1e-6)
            spot = high[i0:i1, j0:j1]
            spot[ok] = np.maximum(spot, u*ad+v*bd+(1-u-v)*cd)[ok]
        self.st.facemap = (float(xs[0]), float(zs[0]), step*self.k, high)


def hood(st, p, h, cloth, stitch="orchid"):
    """Kapuce: hluboká látka kolem hlavy, silný převislý okraj, vzadu cíp. Dole přechází v krátký límec přes ramena."""
    clay, k = Clay(), h.k
    h.mass(clay, "head", (0, 16.4, -2.8), (16.6, 14.9, 14.8), 4)
    h.mass(clay, "head", (0, 13.6, 2.8), (15.4, 15.2, 11.2), 4)
    h.tube(clay, "head", [(0, 25.5, -5, 6.5), (0, 27, -11, 5.4)], 5)
    h.tube(clay, "tail1", [(0, 26.8, -11, 5.2), (0, 25.6, -17, 3.7)], 3.5)
    h.tube(clay, "tail2", [(0, 25.6, -17, 3.5), (0, 23.2, -22, 2.1), (0, 20.8, -25.5, .7)], 2.5)
    h.mass(clay, {"head": .55, "neck": .45}, (0, 3.2, -1.6), (13.8, 6.2, 11.8), 4)
    h.mass(clay, {"neck": .6, "chest": .4}, (0, -1.8, -1.2), (13.0, 4.2, 10.8), 3)
    arch = [(0, 26.9, 12.3, 1.9), (6.6, 25.0, 11.6, 1.9), (11.2, 19.6, 9.8, 1.85), (12.3, 12.6, 8.4, 1.8), (10.6, 5.6, 8.6, 1.85),
            (6.0, .9, 10.2, 1.95), (0, -1.2, 11.4, 2.1)]
    for s in (1, -1):
        h.tube(clay, "head", [(x*s, z, d, r) for x, z, d, r in arch], 1.5, 30)
        for knots in (((12.6, 21, 6, .9), (15.4, 19.5, -2, 1.2), (11.6, 16.5, -11, .5)), ((12.9, 12, 5, 1.0), (14.2, 9.5, -2, 1.3), (9.4, 7, -10, .5)),
                      ((9, 26, 7, .8), (10.4, 26.0, -3, 1.0), (5.0, 26.5, -11, .5)), ((11.5, 5, 6, .9), (13.0, 3.2, -1, 1.2), (8.5, 1.2, -9, .5))):
            h.tube(clay, "head", [(x*s, z, d, r) for x, z, d, r in knots], 3.2, 14, belly=(0, 1, 0))

    def hollow(x, z, d, grow=0.):
        return np.sqrt((x/(11.6+grow))**2+((z-12.9)/(13.4+grow))**2+((d-9)/(17+grow))**2)-1
    clay.cut(lambda x, y, d: hollow(*h.local(x, -y, d))*11.6*k, 1.0)

    def paint(x, z, d):
        x, z, d = h.local(x, z, d)
        side = abs(x)
        q = np.hypot(x/12.1, (z-12.9)/14.0)
        a = np.arctan2(z-13, side)
        rim = (q < 1.14) & (d > 6.5)
        fold = np.sin(a*6+d*.24+.7*np.sin(side*.35))*smooth(4, 12, np.hypot(side, z-13))
        nape = .75*np.sin(np.arctan2(x, 31-z)*13+.4*np.sin(z*.25))*smooth(29, 20, z)               # tahy od cípu dolů
        w = smooth(-3, -10, d)
        level = 1.75+.55*(fold*(1-w)+nape*w)+.55*smooth(16, 27, z)-.5*smooth(5, -1, z)-.35*smooth(-8, -20, d)
        ink = tone(cloth, level, x+.6*d, z, .36)
        ink = put(rim, tone(cloth, 2.0+.22*np.sin(a*9)-1.0*smooth(1.05, 1.14, q), x+.6*d, z, .3), ink)
        ink = put(rim & (abs(q-1.06) < .013) & (np.sin(a*52) > 0), INK[stitch], ink)                  # steh podél okraje
        inside = (hollow(x, z, d, .6) < 0) & ~((q > .95) & (d > 8))
        return put(inside, tone(cloth, .15+.6*smooth(6, 12, d), x+d, z), ink)
    clay.sculpt(st, st.ink(paint), step=.82*k)
    st.smooth_last()


def capelet(st, p, cloth, deep=1.0, rim=None, drop=0., wave=1.0):
    """Límec kapuce: leží na ramenou, vpředu a vzadu splývá níž, má tlustý obroubený okraj. drop = o kolik je delší (pláštík,
    šál), rim = barva lemu, wave = hloubka skladů."""
    n, top = 96, p.top
    a = np.arange(n)*TAU/n
    c, s = np.cos(a), np.sin(a)
    k, f0 = p.dims["torso"][0]/32, p.stoop*.35
    hump = -p.stoop*1.1*np.maximum(0, -s)**.7                         # ohnutá záda vystupují

    def waves(a):
        return abs(np.sin(5.5*(a-np.pi/2)+.3*np.sin(2*a)))**.8
    rows = []
    for t in np.linspace(0, 1, 11):
        w = np.interp(t, (0, .25, .5, .75, 1), (9.5, 14.5, 18.4, 21.2, 22.4))*k
        h = np.interp(t, (0, .25, .5, .75, 1), (9.5, 11.4, 12.4, 13.0, 13.4))*k
        w, h = w+drop*.12*t*t, h+drop*.1*t*t
        z = top+np.interp(t, (0, .25, .5, .75, 1), (4.2, 3.4, 2.5, .6, -2.6))-drop*t**1.5
        low = (1-abs(c)**1.6)*np.interp(t, (0, .4, 1), (0, 1.5, 5.6*deep))+1.1*(waves(a)-.5)*t
        out = 1.6*wave*(waves(a)-.55)*smooth(.15, 1, t)
        rows.append(np.stack((c*(w+out), z-low, s*(h+out)-.8+f0*(1-t)+hump*smooth(0, .45, t)), 1))
    rows = np.array(rows)

    def turn(x, d):
        return np.arctan2((d+.8)/(13.4*k), x/(22.4*k)) % TAU
    edge = rows[-1][np.argsort(turn(rows[-1][:, 0], rows[-1][:, 2]))]

    def paint(x, z, d):
        q = turn(x, d)
        rest = z-np.interp(q, turn(edge[:, 0], edge[:, 2]), edge[:, 1], period=TAU)
        f = waves(q)
        ink = tone(cloth, 1.0+1.25*f+.35*smooth(top-3, top+3, z)-.7*smooth(top+2.2, top+4.2, z), x+.6*d, z)
        return put(rest < 1.5, tone(rim or cloth, 1.75+.9*f-.7*smooth(.5, 0, rest), x+.6*d, z), ink)

    def hang(v):
        x = v[..., 0]
        side = smooth(12*k, 21*k, abs(x))*(.8 if drop else .6)
        mid = smooth(top+1.5, top+4.5, v[..., 1])*.5*(1-side)
        return {"chest": 1-side-mid, "neck": mid, "sh_a": side*(x > 0), "sh_b": side*(x <= 0)}
    st.cover(hang, paint, rows, .9, lambda x, z, d: tone(cloth, .2, x+d, z))


# ============================================================================================================ hůl
def staff(p, wood, metal, gem, curl=False, fork=False):
    """Hůl: křivolaké dřevo s letokruhy a suky, obroučka a broušený krystal v drápech (curl: ve stočené větvi, fork: hladký
    kámen mezi kořeny). Výška 0 je v dlani."""
    st = Bench(Person(p.rig+"_staff", p.look, p.dims))
    low, high = p.dims["staff"]
    bone = "pelvis"                                                 # hůl je tuhá, na kosti nezáleží
    zs = np.concatenate((np.linspace(low+3, high-4, 26), (high-2, high)))

    def crook(z):
        still = smooth(low, low+20, z)*smooth(high, high-15, z)
        return .55*np.sin(z*.11+.6)*still, .45*np.sin(z*.083+2)*still
    knots = ((-31, .7), (-8, .45), (21, .85), (44, .7), (59, .55))
    n = 10
    a = np.arange(n)*TAU/n
    rows = []
    for z in zs:
        cx, cd = crook(z)
        r = np.interp(z, (low, 0, high-12, high), (1.15, 1.45, 1.6, 2.1))+sum(g*gauss((z-k, 1.5)) for k, g in knots)
        r = r*(1+.1*np.sin(a*3+z*.16))
        rows.append(np.stack((cx+np.cos(a)*r, np.full(n, z), cd+np.sin(a)*r), 1))

    def bark(x, z, d):
        cx, cd = crook(z)
        a = np.arctan2(d-cd, x-cx)
        grain = np.sin(a*3+z*.16+.8*np.sin(z*.31))+.5*np.sin(a*7+z*.22)
        eye = sum(gauss((z-k, 1.3))*np.sin(4*np.hypot(a, (z-k)*.8)) for k, _ in knots)
        cord = tone("umber clay rust tan", 1.2+1.0*np.sin(z*3.1+a), a*2, z)
        return put(abs(z) < 7, cord, tone(wood, 1.75+.55*grain+.6*eye, a*2, z))
    st.ring(bone, bark, np.array(rows))
    ring = np.arange(14)*TAU/14

    def brass(x, z, d):
        return tone(metal, 2.2+.9*np.sin(np.arctan2(d, x)*3+z), x+d, z)

    def band(z, r, h):
        st.ring(bone, brass, np.array([np.stack((np.cos(ring)*q, np.full(14, z+t), np.sin(ring)*q), 1)
                                       for t, q in ((-h, r*.7), (-h, r), (-h*.35, r*1.12), (h*.35, r*1.12), (h, r), (h, r*.7))]), soft=False)
    band(low+2, 1.75, 2.0)
    band(high-1.5, 2.9, 1.3)
    if curl:                                                        # větev se stáčí kolem krystalu
        turn = np.linspace(-np.pi/2, np.pi*1.3, 12)
        ring = [(np.cos(t)*(7.2-.55*k*.6), high+8.6+np.sin(t)*(7.4-.55*k*.6), .7*np.sin(t*2), 1.75-.125*k) for k, t in enumerate(turn)]
        st.rod(bone, lambda x, z, d: tone(wood, 1.7+.6*np.sin(np.arctan2(z-high-8.6, x)*9+d), x+d, z), [(0, high-2, 0, 1.9), *ring], 40, 8, guide=(0, 0, 1))
    if fork:                                                        # dva kořeny objímají kulatý kámen, třetí odrůstá stranou
        root = lambda x, z, d: tone(wood, 1.7+.6*np.sin(z*.9+3*np.arctan2(d, x)), x+d, z)
        for branch in ([(0, -3, 0, 2.2), (4.6, 1.6, .6, 1.9), (7.6, 7.5, .3, 1.5), (6.6, 13.5, -.6, 1.0), (3.4, 17.6, .2, .35)],
                      [(0, -3, 0, 2.2), (-4.4, 1.2, -.6, 1.9), (-7.4, 5.8, 0, 1.6), (-8.4, 11.5, .8, 1.2), (-6.0, 16.0, .4, .8), (-7.8, 20.5, -.6, .25)],
                      [(-6.6, 4.6, 0, 1.3), (-10.4, 5.6, 1.2, .8), (-13.0, 8.4, .6, .25)], [(0, -2, -1, 1.7), (.4, 3, -5.4, 1.4), (.2, 8, -6.2, .9), (0, 12, -4.4, .25)]):
            st.rod(bone, root, [(x, high+z, d, q) for x, z, d, q in branch], 14, 8, guide=(0, 0, 1) if abs(branch[-1][0]) > 1 else (1, 0, 0))
    for k in range(0 if curl or fork else 4):
        c, s = np.cos(k*TAU/4+.5), np.sin(k*TAU/4+.5)
        st.rod(bone, lambda x, z, d: tone(wood, 1.7+.8*np.sin(z*1.3+x), x+d, z),
               [(c*r, high+z, s*r, q) for r, z, q in ((1.2, -3, 1.1), (4.4, 1.5, 1.15), (5.6, 7, .85), (4.3, 12, .5), (2.9, 14.2, .12))], 10, 6, guide=(-s, 0, c))
    st.gem = st.count
    if fork:
        st.stone(bone, lambda x, z, d: tone(gem, 1.7+1.1*gauss((x+1.8, 2.2), (z-high-10, 2.4))-.7*smooth(9, 4, z-high), x+d, z, .4),
                 (0, high+7.6, 0), (5.0, 5.0, 5.0), ((0, 1, 0), (1, 0, 0), (0, 0, 1)), sides=14)
        return st
    ring = np.arange(6)*TAU/6

    def shine(x, z, d):
        a = np.arctan2(d, x)/TAU*6
        up = z-high
        return tone(gem, 1.9+.75*np.sin(np.floor(a)*2.4+1)+.55*smooth(5, 13, up)-.5*smooth(5.5, 3, up)+1.3*(abs(a % 1-.5) > .43), x+d, z, .35)
    st.ring(bone, shine, np.array([np.stack((np.cos(ring)*r, np.full(6, high+z), np.sin(ring)*r), 1) for z, r in ((1.6, .3), (5.2, 3.9), (9.6, 4.3), (15.4, .3))]), soft=False)
    return st


# ============================================================================================================ postavy
def dress(st, p, cloth, trim, bell=1.0, stripe=True, reach=.95):
    robe(st, p, cloth, trim, stripe)
    belt(st, p, trim, trim if trim == "gold" else "gold")
    skirt(st, p, cloth, trim, stripe, reach=reach)
    for tag in "ab":
        sleeve(st, p, tag, cloth, trim, bell)
        hand(st, p, tag)
        boot(st, p, tag)


def hero(p):
    st = Bench(p)
    dress(st, p, "denim", "gold")
    h = Head(st, p)
    h.face(ears=False, shade=.9)
    # Pěšinka vlevo od středu, ofina se rozčesává do stran a končí nad obočím.
    for k, (a0, a1, low, w) in enumerate(((-34, -66, 13.5, 2.1), (-26, -47, 17.6, 2.3), (-16, -29, 19.6, 2.3), (48, 68, 13.5, 2.1), (38, 52, 17.4, 2.4),
                                          (24, 36, 19.2, 2.5), (8, 20, 20.2, 2.5), (-6, 4, 21.0, 2.2), (-9, -13, 20.6, 2.0))):
        h.lock("umber bark clay rust", a0, a1, 38, low, w, seed=k*1.7, level=1.45, lift=1+.012*(k % 3))
    hood(st, p, h, "violet")
    capelet(st, p, "violet")
    return st, staff(p, "umber bark clay rust", "gold", "cyan"), dict(brow="umber", iris=("black", "umber", "clay"), lash="black", nose={})


def collar(st, p, cloth, trim, points=2.6):
    """Přeložený límeček na hrudi: dva cípy vpředu, lem barvou lišty."""
    wide, deep, fore = waist(p)
    n = 72
    a = np.arange(n)*TAU/n
    front = gauss((np.angle(np.exp(1j*(a-np.pi/2-.36))), .3))+gauss((np.angle(np.exp(1j*(a-np.pi/2+.36))), .3))
    slit = gauss((np.angle(np.exp(1j*(a-np.pi/2))), .1))
    long = 6.4+points*front-3.2*slit
    rows = []
    for t in np.linspace(0, 1, 8):
        z = p.top+2.9-long*t
        out = 1.0+.75*np.sin(np.pi*min(1, t*1.4))-.35*smooth(.85, 1, t)
        rows.append(np.stack((np.cos(a)*(wide(z)+out), z, np.sin(a)*(deep(z)+out)+fore(z)), 1))

    def paint(x, z, d):
        q = np.arctan2((d-fore(z))/deep(z), x/wide(z)) % TAU
        t = (p.top+2.9-z)/np.interp(q, a, long, period=TAU)
        return put(t > .8, tone(trim, 2.1-.9*smooth(.93, 1, t), x+d, z), tone(cloth, 2.1+.35*np.sin(q*8), x+.6*d, z))

    def hang(q):
        side = smooth(12, 18, abs(q[..., 0]))*.45
        return {"chest": 1-side, "sh_a": side*(q[..., 0] > 0), "sh_b": side*(q[..., 0] <= 0)}
    st.cover(hang, paint, np.array(rows), .7, lambda x, z, d: tone(cloth, .3, x+d, z))


def hat(st, p, h, cloth, trim, brim=1.0, cone=None, folds=((13.5, .7, .4), (20.5, 1.0, 2.6), (27, .9, 5.0), (33, .6, 1.4)), star=(0, 0)):
    """Čarodějnický klobouk: zvlněná krempa s obrubou, zlatá stuha s hvězdou a měkký kužel se zlomy, špička se ohýbá dozadu."""
    n = 80
    a = np.arange(n)*TAU/n
    c, s = np.cos(a), np.sin(a)
    d0 = h.d0
    at = lambda x, z, d: np.stack((x, p.head+z, d+d0), -1)

    def wave(a):
        return .9*np.sin(2*a+.5)+.55*np.sin(3*a-1.1)
    rows = []
    for r, z in ((11.5, 27.6), (13.6, 26.9), (16.5, 26.2), (19.5, 25.9), (21.8, 26.2), (22.9, 26.7)):
        t = (r-11.5)/11.4
        r = 11.5+(r-11.5)*brim
        rows.append(at(c*r, z+wave(a)*t**1.5-1.1*t*np.maximum(0, -s)+.5*t*np.maximum(0, s), s*r*.97))

    def felt(x, z, d):
        q, r = np.arctan2(d-d0, x), np.hypot(x, d-d0)
        r = 11.5+(r-11.5)/brim
        ink = tone(cloth, 1.55+.45*np.sin(q*5+r*.35)+.3*smooth(16, 21, r)-.7*smooth(15.5, 13, r), x, d, .4)
        return put(r > 21.7, tone(trim, 1.7+.4*np.sin(q*9), x+z, d), ink)
    st.cover("head", felt, np.array(rows), 1.1, lambda x, z, d: tone(cloth, .55+.35*np.sin(np.arctan2(d-d0, x)*9), x, d, .4))
    # Kužel: řezy podél ohnuté osy, u každého zlomu se látka složí.
    axis = spline(cone or [(0, 26.6, 0, 13.4), (0, 33, -.3, 11.6), (.1, 40, -1.0, 9.0), (.4, 46.5, -2.4, 6.7), (1.2, 52, -4.5, 4.7),
                           (2.8, 57, -8.2, 3.1), (4.6, 59.8, -12.6, 1.8), (6.0, 60.2, -16.2, .4)], 34)
    way = unit(np.gradient(axis[:, :3], axis=0))
    side = unit(np.cross(way, (0, 0, 1)))
    fore = np.cross(side, way)*(-1)
    m = 48
    b = np.arange(m)*TAU/m
    long = np.concatenate(((0,), np.cumsum(np.linalg.norm(np.diff(axis[:, :3], axis=0), axis=1))))

    def dent(b, l):
        return sum(-g*gauss((l-at_-1.3*np.sin(b+turn), 1.25))+.6*g*gauss((l-at_-2.8-1.3*np.sin(b+turn), 1.5)) for at_, g, turn in folds)
    rows = []
    for q, u, v, l in zip(axis, side, fore, long):
        r = q[3]*(1+.02*np.sin(b*3+l*.2))+dent(b, l)*min(1, q[3]/5)
        spot = q[:3]+u*(np.cos(b)*r)[:, None]+v*(np.sin(b)*r)[:, None]
        rows.append(at(*spot.T))
    line = np.stack((axis[:, 0], axis[:, 1]+p.head, axis[:, 2]+d0), 1)

    def felt_cone(x, z, d):
        q = np.stack((x, z, d), -1)
        near = ((q[..., None, :]-line)**2).sum(-1).argmin(-1)
        w = q-line[near]
        l = long[near]+(w*way[near]).sum(-1)
        b = np.arctan2((w*fore[near]).sum(-1), (w*side[near]).sum(-1))
        ink = tone(cloth, 1.75+.9*dent(b, l)+.35*np.sin(b*4+l*.16)-.4*smooth(8, 5, l), x+d, z, .4)
        u, t = abs(x-star[0]), abs(z-p.head-37.2-star[1])
        spark = (np.sqrt(u/3.4)+np.sqrt(t/3.9) < 1) & (d > 0)
        return put(spark, tone("gold yellow cream", 1.2-.8*np.hypot(u, t)/3, x, z), ink)

    def bend(q):
        z = q[..., 1]-p.head
        return bind([(37, "head"), (44, "tail1"), (50, "tail1"), (55, "tail2")], z-.35*q[..., 2]*(z > 50))
    st.ring(bend, felt_cone, np.array(rows))
    rows = [at(c*r, z+.35*np.sin(a), s*r) for r, z in ((12.6, 27.0), (14.3, 27.1), (14.6, 28.2), (14.0, 30.6), (13.6, 31.6), (11.6, 31.7))]
    st.ring("head", lambda x, z, d: tone(trim, 2.0+.45*np.sin((z-p.head)*1.9+np.sin(np.arctan2(d-d0, x)*3))-.7*smooth(28, 27, z-p.head), x+d, z), np.array(rows))


def ada(p):
    st = Bench(p)
    dress(st, p, "violet", "gold")
    collar(st, p, "violet", "gold")
    # Vysoké lícní kosti, úzká čelist a špičatá brada: starší dáma, ne hrdina v paruce.
    h = Head(st, p, cran=(0, 17.0, -1.6, 12.9, 11.2, 12.4), mid=(0, 11.4, 2.8, 10.5, 9.2, 9.4), cheek=(5.9, 8.8, 5.9, 4.5, 3.3, 4.5),
             jaw=(3.7, 5.5, .8, 4.3, 4.4, 5.8), chin=(0, 1.7, 7.4, 2.9, 2.5, 3.3), lip=(0, 5.2, 10.8, 2.3, .9, 1.0), blush=(7.6, 8.7, 2.3, 1.1))
    h.face(ears=False)
    ramp = "dusk ash mist white"
    h.scalp(ramp, back=2)
    k = 0
    # Vzadu dlouhé vlasy ve dvou vrstvách, u tváře prameny za spánky, nad čelem pěšinka.
    for layer, low, spread in ((0, -15, 1.0), (1, -9.5, 1.035)):
        for a in np.arange(116+11*layer, 250, 22):
            x = np.sin(np.radians(a))
            k += 1
            h.lock(ramp, a, a, 48, 15.5, 4.0, .95, k*1.3, 1.75-.1*layer, spread, hang=(x*12.6, low+5.5*abs(x)**2+1.6*np.sin(k*2.1), -14.9-.8*layer+5.5*x*x), count=11)
    for s in (-1, 1):
        for a0, a1, low, w, drop in ((74, 86, 14, 3.3, (13.0, -1.5, -2.2)), (62, 74, 14, 3.0, (12.4, -4.5, 5.2)), (46, 65, 14, 2.4, (11.7, 1.0, 8.0))):
            k += 1
            h.lock(ramp, s*a0, s*a1, 42, low, w, .9, k*1.7, 1.75, 1.02, hang=(s*drop[0], *drop[1:]), count=11)
        for a0, a1, low, w in ((4, 58, 15.5, 2.5), (3, 44, 19.2, 2.6), (2, 27, 21.6, 2.4)):
            k += 1
            h.lock(ramp, s*a0, s*a1, 34, low, w, .8, k*1.9, 1.8, 1.0+.012*(k % 3))
    hat(st, p, h, "plum", "gold")
    return st, staff(p, "umber bark clay rust", "gold", "amber", curl=True), dict(
        brow="slate", iris=("night", "plum", "violet"), lash="black", brow_size=.62, brow_arch=1.7, lid=.86, lines=("fold", "bag"), eye_w=1.02, eye_h=.88,
        tilt=.55, nose=dict(top=13.4, tip=7.6, w0=1.0, w1=1.65, h0=.75, h1=2.5), mouth_w=.95, mouth_up=-.5)


def child(p):
    st = Bench(p)
    dress(st, p, "moss", "tan", bell=.95, reach=.86)
    collar(st, p, "moss", "tan", 1.6)
    # Široké tváře nízko u brady, velké čelo a skoro žádná čelist.
    h = Head(st, p, 1.2, cran=(0, 16.6, -1.4, 14.3, 11.0, 12.8), mid=(0, 10.6, 3.0, 12.4, 9.0, 9.8), cheek=(6.1, 6.7, 5.4, 5.9, 4.8, 5.8),
             jaw=(3.9, 5.9, 0, 6.0, 4.3, 6.6), chin=(0, 3.3, 7.2, 3.6, 2.4, 3.6), blush=(8.7, 6.2, 2.4, 1.5))
    h.face()
    ramp = "clay rust gold gold yellow cream"
    h.scalp(ramp, back=-1.5, level=2.1)
    k = 0
    for layer, lift, up in ((0, 1.0, 0), (1, 1.035, 3.6), (2, 1.065, 7.0)):                  # delší spodní vrstva, přes ni kratší
        for a in np.arange(-180+9*layer, 178, 24+3*layer):
            side = abs(a)
            low = np.interp(side, (0, 40, 62, 90, 125, 180), (20.2, 19.2, 14.5, 12.0, 6.0, 2.6))+up*np.interp(side, (0, 60), (.3, 1))+1.1*np.sin(k*2.3)
            k += 1
            h.lock(ramp, a-14, a+15*np.sin(k*1.9)+8, 26-4*layer, low, 3.3, 1.0, k*1.3, 2.75, lift, flick=.5+1.6*(side > 110))
    for a in range(0, 360, 60):
        k += 1
        h.lock(ramp, a, a+38, 4, 24.5, 3.4, .95, k*1.7, 2.95, 1.075, flick=1.0)
    for x, z, d, w in ((3.6, 33.6, -8.5, 1.3), (-1.4, 32.6, -9.5, 1.1)):       # neposedný chomáček na temeni
        st.strand("tail1", ramp, [h.at(1.2, 27.6, -4.5), h.at(1.2+x*.2, 30.4, -5.0), h.at(x*.7, z-.6, d*.8), h.at(x, z-1.2, d)], w*h.k, .7, h.at(0, 20, 6), 2.8, 9, seed=k)
    return st, None, dict(brow="bark", iris=("black", "forest", "moss"), lash="black", brow_size=.7, eye_size=1.1, drop=1.3, mouth_up=1.7, jaw=.5,
                          nose=dict(top=10.4, tip=8.3, w0=.8, w1=1.45, h0=.2, h1=1.35))


#: jméno → (stavba, klouby cípu kapuce, klobouku nebo pramene v osách hlavy: x, z, d)
PEOPLE = {"hero": (hero, [(0, 26.8, -11), (0, 25.6, -17)]),
          "ada": (ada, [(0, 42, -1.5), (1.2, 52, -4.5)]),
          "child": (child, [(1.5, 28, -5)])}


def flip(path):
    """Osy dílny (x, y dolů, d k divákovi) → osy loutky (x, y dozadu, z nahoru)."""
    with np.load(path) as old:
        data = dict(old)
    data["vertices"] = data["vertices"][:, [0, 2, 1]]*np.array((1, -1, -1), "f")
    return data


def cast():
    """Všechny sochané postavy. Vedlejší postavy jsou v people_town.py."""
    from people_town import TOWN
    return {**PEOPLE, **TOWN}


def recolor(image, ramps):
    """Dosadí za přebarvitelná místa barvy podoby: ramps = místo → rampa od stínu ke světlu."""
    image = image.copy()
    spots = image[..., 0] == 1
    slot, level = image[..., 1][spots].astype(int)-200, image[..., 2][spots]
    table = np.zeros((len(SLOTS), max(SLOTS.values()), 3), np.uint8)
    for i, (key, n) in enumerate(SLOTS.items()):
        colors = [INK[c] for c in RAMPS.get(ramps.get(key), ramps.get(key, "black")).split()]
        table[i] = PALETTE[[colors[min(k, len(colors)-1)] for k in range(max(SLOTS.values()))]]
    image[spots] = table[slot, level]
    return image


def build(name, folder):
    persona = puppet_art.PERSONA.get(name, {})
    make, tail = cast()[name]
    p = Person(name, puppet_art.CAST[name], {**puppet_art.DIMS, **persona.get("dims", {})}, tail)
    st, rod, face = make(p)
    size = st.save(folder, PPU, False)
    # Pod atlas přijde vzorník palety: barvy pohyblivých částí tváře.
    png = folder/f"{name}.png"
    image = np.array(Image.open(png))
    high, wide = image.shape[:2]
    strip = np.zeros((8, wide, 3), np.uint8)
    for i, c in enumerate(PALETTE):
        strip[:, i*8:i*8+8] = c
    image = np.concatenate((image, strip))
    # Podoby obyvatel: stejný tvar, jiné barvy a jiné vynechané skupiny dílů. Podoba 0 je postava ze hry.
    looks = face.pop("looks", None) or [{}]
    for i, one in enumerate(looks):
        Image.fromarray(recolor(image, one.get("ink", {}))).save(folder/(f"{name}~{i}.png" if i else f"{name}.png"))
    names = sorted(set(st.groups))
    data = flip(folder/f"{name}.npz")
    data["uv"][..., 1] = 1-(1-data["uv"][..., 1])*high/(high+8)
    starts, us, ss, outs = zip(*st.drapes)
    data |= dict(cloth_at=np.array(starts), cloth_n=np.array([len(u) for u in us]), cloth_u=np.concatenate(us).astype("f"),
                 cloth_s=np.concatenate(ss).astype("f"), cloth_out=np.concatenate(outs).astype("f"), cloth_net=st.net.astype("f"),
                 calm=np.array(st.calm, "i").reshape(-1, 2), group=np.repeat([names.index(g) for g in st.groups], [len(piece[1]) for piece in st.pieces]).astype("i"), face=st.facemap[3].astype("f"), egg_at=st.egg[0], egg=(st.egg[1][:, [0, 2, 1]]*(1, -1, 1)).astype("f"))
    np.savez_compressed(folder/f"{name}.npz", **data)
    triangles = size["triangles"]
    if rod:
        triangles += rod.save(folder, PPU, False)["triangles"]
        data = flip(folder/f"{name}_staff.npz")
        data["gem"] = data["faces"][:, 0] >= rod.gem
        np.savez_compressed(folder/f"{name}_staff.npz", **data)
    tool = face.pop("tool", None)
    if tool:                                                        # předmět v ruce: (stavba, sevření prstů)
        tool[0].save(folder, PPU, False)
        data = flip(folder/f"{name}_tool.npz")
        np.savez_compressed(folder/f"{name}_tool.npz", **data)
    meta = dict(tool=tool[1] if tool else 0, groups=names, looks=[{k: v for k, v in one.items() if k != "ink"} for one in looks], name=name, order=st.names, bones={b: (q[0], -q[1], q[2]) for b, q in p.bones.items()}, atlas=[wide, high+8], inks=INK,
                face=dict(face, x0=st.facemap[0], z0=st.facemap[1], step=st.facemap[2]), staff=bool(rod), tail=len(tail or ()), triangles=triangles)
    (folder/f"{name}.json").write_text(json.dumps(meta), encoding="utf-8")
    return meta


def build_all(folder: Path, only=None):
    """Vyrobí sochané postavy; co je novější než zdroje, nechá být."""
    folder.mkdir(parents=True, exist_ok=True)
    newest = max(q.stat().st_mtime for q in (Path(__file__), HERE/"people_town.py", Path(cs.__file__), HERE/"puppet_art.py", HERE/"film"/"cloth.py"))
    for name in only or cast():
        meta = folder/f"{name}.json"
        if not only and meta.exists() and meta.stat().st_mtime > newest:
            continue
        print(f"{name}: {build(name, folder)['triangles']} trojúhelníků")


if __name__ == "__main__":
    build_all(Path(sys.argv[1]), sys.argv[2:])

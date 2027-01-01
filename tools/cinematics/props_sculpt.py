"""Dílna rekvizit: knihy, svíčka, lucerna, nádobí, cvičné terče, loďka, dveře, brána, krystaly.

Stejný postup jako u postav a bossů: tvar z profilů a hmot (creature_sculpt.Studio, people_sculpt.Bench), na něm malovaná
pixelová textura jen z palety hry. Souřadnice jsou v centimetrech: x doprava, z nahoru, d k divákovi. Každá věc se skládá
z tuhých dílů (part), které film hýbe zvlášť (deska knihy, křídlo dveří, spona); ohebné listy, látku a plamen dopočítává
film/props.py. Barva GLOW v kresbě znamená „tady svítí znak“: při ukládání se přepíše na barvu z meta["glow"] a do druhého
obrázku se uloží maska, podle které materiál přidá světlo.

    py -3.12 tools/cinematics/props_sculpt.py <složka> [jméno …]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "art")]
import creature_sculpt as cs  # noqa: E402
from creature_sculpt import DITHER, INK, PALETTE, Clay, smooth, unit  # noqa: E402
from people_sculpt import Bench, gauss, put  # noqa: E402

TAU = 2 * np.pi
GLOW = INK["lime"]
WOOD, OAK, PALE = "night umber bark clay rust", "umber bark clay rust tan", "bark clay rust tan peach"
GOLD, IRON, SILVER = "umber clay rust gold yellow cream", "black night slate dusk ash", "night slate dusk ash mist white"
STONE, PAPER = "night slate dusk ash mist", "clay tan peach cream white"


def hashed(*v):
    """Náhoda 0..1 podle celých čísel (pole)."""
    x = sum(np.asarray(a, float) * k for a, k in zip(v, (12.9898, 78.233, 37.719, 9.151)))
    return np.modf(abs(np.sin(x) * 43758.5453))[0]


def grain(u, v, seed=0.0):
    """Léta dřeva podél v: −1..1."""
    return np.sin(u * 2.1 + 1.3 * np.sin(v * .13 + seed) + .6 * np.sin(v * .37 + u * .4 + seed * 2)) * .7 \
        + .3 * np.sin(u * 5.3 + .8 * np.sin(v * .21 + seed))


def mottle(u, v, w=0.0):
    """Skvrnitost kůže a kamene: −1..1."""
    return (np.sin(u * 1.1 + 1.7 * np.sin(v * .7 + w)) + np.sin(v * 1.3 + 1.9 * np.sin(u * .6 - w)) + .7 * np.sin((u + v) * 2.3 + w * 3)) / 2.7


def _arc(cx, cy, r, a0, a1, n=14, squash=1.0):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack((cx + np.cos(a) * r * squash, cy + np.sin(a) * r), 1)


def _signs():
    """Šest vymyšlených znamení z několika čistých tahů: čitelná jsou i na dvaceti texelech. Žádné písmo ani kód."""
    line = lambda *p: np.array(p, float)
    side = np.linspace(-1, 1, 15)
    petal = lambda s: np.stack((s * .62 * np.cos(side * np.pi / 2) ** .8 * (1 - .18 * side), side * .95), 1)
    branch = lambda s, y, r: _arc(s * r, y + r, r, 270, 270 - s * 80 if s < 0 else 350, 8)
    u = np.linspace(-1, 1, 21)
    turn = np.linspace(0, 1, 40)
    spiral = np.stack((np.cos(turn * 10.2) * (.12 + .74 * turn), np.sin(turn * 10.2) * (.12 + .74 * turn)), 1)
    return [[petal(1), petal(-1), line((0, -.95), (0, .1)), line((-.95, -.75), (-.62, -.42)), line((.95, -.75), (.62, -.42))],                    # plamen
            [_arc(0, .05, .5, 0, 180), np.stack((u * .95, -.42 + .16 * np.sin(u * 6.3)), 1), line((0, .75), (0, 1)), line((-.62, .6), (-.8, .8)), line((.62, .6), (.8, .8)),
             line((-.45, -.85), (.45, -.85))],                                                                                                      # slunce nad vodou
            [line((0, -1), (0, .95)), *(branch(s, y, r) for s in (-1, 1) for y, r in ((-.55, .72), (0, .5)))],                                     # strom
            [spiral, line((.2, -1), (.95, -.88))],                                                                                                  # spirála
            [_arc(0, 0, .92, 55, 305, 22), _arc(.42, 0, .66, 78, 282, 18), line((.62, .3), (.86, 0), (.62, -.3), (.38, 0), (.62, .3))],            # luna s hvězdou
            [line((0, 1), (.68, .22), (0, -1), (-.68, .22), (0, 1)), line((-.68, .22), (0, -.08), (.68, .22)), line((0, -.08), (0, -1)),
             line((-.95, -.45), (-.72, -.8)), line((.95, -.45), (.72, -.8))]]                                                                      # krystal


def strokes(index, seed=0):
    """Znamení číslo index (opakují se po šesti): seznam lomených čar v jednotkovém kruhu, y nahoru."""
    return _signs()[index % 6]


def near(lines, u, v):
    """Vzdálenost bodů (u, v) od lomených čar."""
    best = np.full(np.shape(u), 9.0)
    for line in lines:
        for (ax, ay), (bx, by) in zip(line[:-1], line[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((u - ax) * dx + (v - ay) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            best = np.minimum(best, np.hypot(u - ax - t * dx, v - ay - t * dy))
    return best


class Item(Bench):
    """Jedna věc: parts = jméno dílu → čep (x, z, d) v cm; ppu = texelů na centimetr."""

    def __init__(self, name, parts=None, ppu=2.6, **meta):
        parts = parts or {"body": (0, 0, 0)}
        super().__init__(SimpleNamespace(rig=name, parts={p: {} for p in parts}, depth={p: at[1] for p, at in parts.items()},
                                         spec={}, checks=[]))
        self.name, self.pivots, self.ppu, self.meta = name, parts, ppu, meta

    def tone(self, ramp, level, u, v, amount=.5):
        """Uspořádané tečkování v texelech této věci."""
        ramp = np.array([INK[k] for k in ramp.split()])
        z = level + amount * DITHER[np.floor(np.asarray(v) * self.ppu).astype(int) % 4, np.floor(np.asarray(u) * self.ppu).astype(int) % 4]
        return ramp[np.clip(np.floor(z + .5).astype(int), 0, len(ramp) - 1)]

    # ---- tvary -------------------------------------------------------------------------------------------------
    def block(self, part, paint, center, half, bevel=.25, cells=(3, 3, 3), warp=None, soft=False, turn=None):
        """Zaoblený kvádr (x, z, d). cells = dělení stěn, warp(body) ho může prohnout, turn = matice 3×3."""
        half, center = np.array(half, float), np.array(center, float)
        bevel = min(bevel, half.min() * .98)
        lines = []
        for h, n in zip(half, cells):
            inner = np.linspace(-h + bevel, h - bevel, n + 1)
            lines.append(np.concatenate(([-h], inner, [h])))
        for axis in range(3):
            a, b = [k for k in range(3) if k != axis]
            for sign in (-1, 1):
                p, q = np.meshgrid(lines[a], lines[b], indexing="ij")
                if (sign > 0) == (axis == 1):
                    p, q = p[::-1], q[::-1]
                cube = np.zeros((*p.shape, 3))
                cube[..., a], cube[..., b], cube[..., axis] = p, q, sign * half[axis]
                core = np.clip(cube, -(half - bevel), half - bevel)
                points = core + bevel * unit(cube - core)
                if turn is not None:
                    points = points @ np.asarray(turn, float).T
                points = points + center
                if warp is not None:
                    points = warp(points)
                self.grid(part, self.ink(paint), self.up(points), soft=soft)

    def turned(self, part, paint, profile, center=(0, 0, 0), sides=18, soft=True, squash=1.0, wobble=None):
        """Točený tvar: profil (poloměr, výška) kolem svislé osy. wobble(úhel, z) násobí poloměr."""
        a = np.arange(sides) * TAU / sides
        rows = []
        for r, z in profile:
            q = r * (wobble(a, z) if wobble else 1.0)
            rows.append(np.stack((center[0] + np.cos(a) * q, np.full(sides, center[1] + z), center[2] + np.sin(a) * q * squash), 1))
        self.ring(part, paint, np.array(rows), soft=soft)

    def plate(self, part, paint, outline, z0, z1, axis=2, soft=False):
        """Deska z obrysu: outline = body (u, v) proti směru, vytažená mezi z0 a z1 podél osy axis (0 x, 1 z, 2 d)."""
        o = np.asarray(outline, float)
        if len(o) % 2:
            o = np.concatenate((o, o[:1] * .5 + o[-1:] * .5))
        c = o.mean(0)
        rows = []
        for f, z in ((.96, z0), (1.0, z0 + (z1 - z0) * .15), (1.0, z1 - (z1 - z0) * .15), (.96, z1)):
            p = c + (o - c) * f
            point = np.zeros((len(o), 3))
            rest = [k for k in range(3) if k != axis]
            point[:, rest[0]], point[:, rest[1]], point[:, axis] = p[:, 0], p[:, 1], z
            rows.append(point)
        self.ring(part, paint, np.array(rows), soft=soft)

    # ---- uložení -----------------------------------------------------------------------------------------------
    def store(self, folder: Path):
        size = self.save(folder, self.ppu, False)
        stem = folder / self.name
        with np.load(stem.with_suffix(".npz")) as archive:
            data = dict(archive)
        points = data["vertices"][:, [0, 2, 1]] * np.array((.01, -.01, -.01), "f")
        image = Image.open(stem.with_suffix(".png")).convert("RGBA")
        split_glow(image, stem, self.meta.get("glow", "amber"), self.meta.get("dull", "gold"))
        owner, out = data["bones"][data["faces"][:, 0], 0], {}
        corners = data["uv"].reshape(-1, 4, 2)
        for i, part in enumerate(self.names):
            pick = np.flatnonzero(owner == i)
            if not len(pick):
                continue
            used, faces = np.unique(data["faces"][pick], return_inverse=True)
            x, z, d = self.pivots[part]
            out |= {part + "_v": points[used] - np.array((x, -d, z), "f") * .01, part + "_f": faces.reshape(-1, 4).astype("i"),
                    part + "_uv": corners[pick].reshape(-1, 2), part + "_soft": data["soft"][pick]}
        np.savez_compressed(stem.with_suffix(".npz"), **out)
        meta = dict(name=self.name, order=[p for p in self.names if p + "_v" in out], triangles=size["triangles"],
                    parts={p: [x * .01, -d * .01, z * .01] for p, (x, z, d) in self.pivots.items()}, **self.meta)
        stem.with_suffix(".json").write_text(json.dumps(meta), encoding="utf-8")
        return size["triangles"]


def split_glow(image, stem, light, dull):
    """Místo značkovací barvy dá do textury barvu zhasnutého znaku a masku znaku uloží zvlášť."""
    px = np.array(image)
    mark = (px[..., :3] == PALETTE[GLOW]).all(-1)
    px[mark, :3] = PALETTE[INK[dull]]
    cut = (px[..., 3] < 255).any()
    Image.fromarray(px if cut else px[..., :3]).save(stem.with_suffix(".png"))
    mask = stem.with_name(stem.name + "_glow.png")
    if mark.any():
        rgb = np.zeros((*mark.shape, 3), np.uint8)
        rgb[mark] = PALETTE[INK[light]]
        Image.fromarray(rgb).save(mask)
    else:
        mask.unlink(missing_ok=True)


# ============================================================================================================ knihy
#: Rozměry v cm: šířka a výška listu, tloušťka bloku, deska, přesah desky; listy = počet otočných dvojstran.
BOOKS = {
    "grimoire": dict(b=21.0, h=28.0, T=3.6, c=.55, lip=.7, glow="amber", dull="gold"),
    "school": dict(b=14.5, h=19.5, T=2.2, c=.35, lip=.45, glow="ice", dull="cream"),
    "ada": dict(b=17.0, h=23.0, T=2.6, c=.45, lip=.55, glow="cyan", dull="mist"),
}
PAGES = 8                                                          # obrázků stran v jednom atlasu (4 dvojstrany)
PAGE_PPU = 4.0


def book(name):
    """Zavřená kniha stojí na hřbetu: desky v rovinách x = ±T/2, listy nahoru (+z), hlava knihy dozadu (−d)."""
    q = BOOKS[name]
    b, h, T, c, lip = q["b"], q["h"], q["T"], q["c"], q["lip"]
    high = h / 2 + lip
    st = Item(f"book_{name}", {"left": (-T / 2, 0, 0), "right": (T / 2, 0, 0), "spine": (0, 0, 0),
                               **({"clasp": (T / 2 + c * .5, b + lip, 0)} if name == "grimoire" else {})},
              ppu=3.6, glow=q["glow"], dull=q["dull"], book={k: v * .01 for k, v in q.items() if not isinstance(v, str)})
    leather = {"grimoire": "black night wine wine brick", "school": "abyss forest forest moss leaf", "ada": "night plum plum violet orchid"}[name]
    metal = {"grimoire": GOLD, "school": PAPER, "ada": SILVER}[name]
    sign = strokes({"grimoire": 0, "school": 1, "ada": 4}[name])
    mid = b * .52                                                 # střed desky od hřbetu

    def cover(x, z, d):
        """Kresba desky: u = od hřbetu k ořízce, v = výška strany nahoru."""
        outside = abs(x) > T / 2 + c * .55
        u, v = z, -d
        eu, ev = np.minimum(u - .4, b + lip - u), high - abs(v)    # vzdálenost od okrajů
        edge = np.minimum(eu, ev)
        worn = smooth(.9, .0, edge) * (hashed(np.floor(u * 1.7), np.floor(v * 1.7)) > .45)
        level = 1.95 + .55 * mottle(u * .8, v * .8) + .9 * worn - .6 * smooth(2.2, 1.2, u)
        if name == "grimoire":
            level = level + .35 * np.sin(u * 2.4) * np.sin(v * 2.4)                       # ražená kůže
            ink = st.tone(leather, level, u, v)
            for a, w in ((1.55, .2), (2.35, .1)):                                         # zlatá linka kolem dokola
                ink = put(abs(edge - a) < w, st.tone(GOLD, 2.6 + .8 * np.sin((u + v) * .6), u, v), ink)
            r = np.hypot(u - mid, v)
            petals = abs(np.sin(np.arctan2(v, u - mid) * 4))
            ink = put((r < 6.9 + .9 * petals) & (r > 6.3 + .9 * petals), st.tone(GOLD, 2.4 + 1.2 * petals, u, v), ink)
            ink = put(abs(r - 5.2) < .22, st.tone(GOLD, 3.1, u, v), ink)
        elif name == "school":
            weave = np.sin(u * 7) * np.sin(v * 7)                                         # plátno
            ink = st.tone(leather, level + .5 * weave, u, v)
            ink = put(u < 2.6, st.tone("umber bark clay rust", 1.6 + .5 * mottle(u, v), u, v), ink)       # kožený hřbet přesahuje
            stitch = (abs(edge - .75) < .16) & (np.modf(abs(np.where(ev < eu, u, v)) * .9)[0] < .6)
            stitch |= (abs(u - 2.2) < .16) & (np.modf(abs(v) * .9)[0] < .6)
            ink = put(stitch, INK["cream"], ink)
            label = np.maximum(abs(u - mid - .9) / 4.0, abs(v - 2.8) / 2.7)                # nalepený štítek
            ink = put(label < 1, st.tone(PAPER, 2.7 + .3 * mottle(u, v) - .8 * smooth(.86, 1, label), u, v), ink)
            for k, w in enumerate((2.6, 1.7)):
                ink = put((abs(v - 1.2 + k * 1.1) < .16) & (abs(u - mid - .9 + .4 * k) < w), INK["bark"], ink)
        else:
            star = 5.8 + 1.7 * abs(np.cos(np.arctan2(v, u - mid) * 2.5))
            ink = st.tone(leather, level + .3 * np.sin(u * 1.3 + v * 1.3), u, v)
            r = np.hypot(u - mid, v)
            ink = put(abs(edge - 1.35) < .16, st.tone(SILVER, 3.2 + np.sin((u - v) * .8), u, v), ink)
            ink = put(abs(r - star) < .24, st.tone(SILVER, 3.4 + np.sin(r + v), u, v), ink)
            for k in range(9):                                                             # hvězdičky
                a, far = k * 2.4 + .5, 8.4 + 1.5 * math.sin(k * 5.1)
                su, sv = mid + math.cos(a) * min(far, b * .4), math.sin(a) * far * 1.05
                ink = put(abs(u - su) + abs(v - sv) < .42, INK["white" if k % 3 else "ice"], ink)
        inner = st.tone({"grimoire": "bark clay rust tan", "school": "tan peach cream white", "ada": "dusk ash mist white"}[name],
                        1.7 + .5 * mottle(u * .6, v * .6, 2) - .8 * smooth(1.2, .2, edge), u, v)
        rim = st.tone(leather, 1.0 + .8 * worn, u, v)
        return np.where(outside, ink, np.where((edge < .75) | (abs(x) > T / 2 + .12), rim, inner))
    for part, s in (("left", -1), ("right", 1)):
        st.block(part, cover, (s * (T / 2 + c / 2), (b + lip) / 2 + .15, 0), (c / 2, (b + lip) / 2 - .15, high), .14, (1, 6, 7))

    # hřbet: mělký oblouk s vystouplými vazy, u hran kulatá drážka
    n = 9
    a = np.linspace(0, np.pi, n)
    bands = {"grimoire": (-10, -3.6, 3.6, 10), "school": (), "ada": (-7, 7)}[name]
    outer = np.stack((-np.cos(a) * (T / 2 + c), -np.sin(a) ** .8 * (c + .55) + .25), 1)
    inside = np.stack((np.cos(a) * (T / 2 - .05), np.full(n, .02)), 1)

    def back(x, z, d):
        v = -d
        band = sum(gauss((v - k, .55)) for k in bands) if bands else 0 * v
        level = 1.5 + .5 * mottle(x * 1.2 + 9, v * .8) + 1.0 * band + .4 * smooth(-.2, -.9, z)
        if name == "school":
            return put(abs(abs(v) - high + 1) < .15, INK["cream"], st.tone("umber bark clay rust", level + .3, x, v))
        ink = st.tone(leather, level, x, v)
        lines = sum((abs(abs(v - k) - .85) < .14) for k in bands) > 0
        ink = put(lines | (abs(abs(v) - high + .8) < .16), st.tone(metal, 2.8 + .8 * np.sin(x * 2), x, v), ink)
        r = np.hypot(x * 1.3, v - (0 if name == "ada" else 6.8))
        return put((r < 1.25) & (r > .75), st.tone(metal, 3, x, v), ink)
    rows = []
    knots = sorted({-high, -high + .12, high - .12, high, *(k + e for k in bands for e in (-.9, -.5, 0, .5, .9)), *np.linspace(-high, high, 8)})
    for v in knots:
        lift = 1 + .3 * sum(math.exp(-((v - k) / .55) ** 4) for k in bands)
        shape = outer.copy()
        shape[:, 1] = np.where(shape[:, 1] < 0, shape[:, 1] * lift, shape[:, 1])
        ring = np.concatenate((shape, inside))
        rows.append(np.stack((ring[:, 0], ring[:, 1], np.full(len(ring), -v)), 1))
    st.ring("spine", back, np.array(rows), soft=True)
    for s in (-1, 1):                                               # drážka: kulatý závěs desky
        st.rod("spine", back, [(s * (T / 2 + c * .5), .12, d, c * .55) for d in np.linspace(-high, high, 4)], 4, 8, guide=(1, 0, 0))

    def brass(x, z, d):
        return st.tone(metal, 2.3 + .8 * np.sin(z * 1.1 + d * .9) + .5 * mottle(z, d), z, d)
    if name == "grimoire":
        for s, part in ((-1, "left"), (1, "right")):
            x0, x1 = s * (T / 2 + c - .02), s * (T / 2 + c + .22)
            for e in (-1, 1):                                       # rohy: kované trojúhelníky s nýtem
                u1, v1 = b + lip + .12, e * (high + .12)
                shape = [(u1, v1), (u1 - 5.2, v1), (u1 - 4.6, v1 - e * 1.1), (u1 - 2.5, v1 - e * 1.7), (u1 - 1.7, v1 - e * 2.5),
                         (u1 - 1.1, v1 - e * 4.6), (u1, v1 - e * 5.2)]
                st.plate(part, brass, [(u, -v) for u, v in shape], *sorted((x0, x1)), axis=0)
                st.stone(part, brass, (s * (T / 2 + c + .25), u1 - 1.5, -(v1 - e * 1.5)), (.3, .55, .55), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), sides=8)
        disc = np.arange(20) * TAU / 20
        rows = [np.stack((np.full(20, -(T / 2 + c + x)), mid + np.cos(disc) * r, np.sin(disc) * r), 1)
                for r, x in ((4.75, -.05), (4.8, .32), (4.2, .42), (3.9, .22), (2.6, .22), (1.3, .22), (.2, .22))]

        def medal(x, z, d):
            u, v = z - mid, -d
            r = np.hypot(u, v)
            dark = st.tone("black night wine", 1.2 + .5 * smooth(3.8, 0, r), u, v)
            gem = put(near([l * 3.1 for l in sign], u, v) < .3, GLOW, dark)
            return np.where(r > 3.9, st.tone(GOLD, 2.7 + 1.2 * np.sin(np.arctan2(v, u) * 2 + 1), u, v), gem)
        st.ring("left", medal, np.array(rows), soft=False)
        for v in (-7.5, 7.5):                                       # řemínky přes ořízku se sponou
            w = 1.1

            def strap(x, z, d, v=v):
                rim = abs(abs(-d - v) - w + .25) < .16
                return put(rim, INK["rust"], st.tone("night umber bark clay", 1.8 + .5 * mottle(x + z, d), x + z, d))
            top, x1 = b + lip, T / 2 + c
            path = [(x1 + .12, top - 3.2), (x1 + .16, top + .1), (x1 - .5, top + .42), (0, top + .5), (-x1 + .5, top + .42), (-x1 - .16, top), (-x1 - .16, top - 1.9)]
            pts = cs.spline([(x, z, 0) for x, z in path], 13)
            front = np.stack([np.stack((pts[:, 0], pts[:, 1], np.full(13, e)), 1) for e in (-v - w, -v + w)], 1)
            self_ink = st.ink(strap)
            st.sheet("clasp", self_ink, st.up(front), .22, soft=False)
            st.block("clasp", brass, (-x1 - .3, top - 2.2, -v), (.2, .95, 1.35), .12, (1, 1, 1))
            st.stone("right", brass, (x1 + .2, top - 3.0, -v), (.25, .5, .5), sides=8)
    elif name == "ada":
        for s, part in ((-1, "left"), (1, "right")):
            for e in (-1, 1):                                       # malé stříbrné růžky
                u1, v1 = b + lip + .1, e * (high + .1)
                st.plate(part, brass, [(u, -v) for u, v in ((u1, v1), (u1 - 2.9, v1), (u1 - 1.2, v1 - e * 1.2), (u1, v1 - e * 2.9))],
                         *sorted((s * (T / 2 + c - .02), s * (T / 2 + c + .16))), axis=0)

        def moon(x, z, d):
            u, v = z - mid, -d
            r = np.hypot(u, v)
            dark = st.tone("night plum", .5 + .6 * smooth(3.6, 0, r), u, v)
            return np.where(r > 3.7, st.tone(SILVER, 3.4 + 1.2 * np.sin(np.arctan2(v, u) * 2 + 1), u, v), put(near([l * 2.7 for l in sign], u, v) < .28, GLOW, dark))
        disc = np.arange(20) * TAU / 20
        st.ring("left", moon, np.array([np.stack((np.full(20, -(T / 2 + c + x)), mid + np.cos(disc) * r, np.sin(disc) * r), 1)
                                        for r, x in ((4.3, -.05), (4.35, .28), (3.9, .36), (3.7, .2), (2.5, .2), (1.2, .2), (.2, .2))]), soft=False)
    else:
        def seal(x, z, d):                                             # pečeť na štítku
            u, v = z - mid - .9, -d - 3.6
            return put(near([l * 1.35 for l in sign], u, v) < .19, GLOW, st.tone("wine brick red", 1.2 + .5 * smooth(1.4, 1.8, np.hypot(u, v)), u, v))
        disc = np.arange(16) * TAU / 16
        st.ring("left", seal, np.array([np.stack((np.full(16, -(T / 2 + c + x)), mid + .9 + np.cos(disc) * r, -3.6 + np.sin(disc) * r), 1)
                                        for r, x in ((1.85, -.02), (1.9, .12), (1.6, .16), (.8, .16), (.1, .16))]), soft=False)
    return st


def pages(name, folder: Path):
    """Atlas stran: PAGES obrázků vedle sebe, pod nimi pruh ořízky. Písmo jsou vymyšlené čárky, kresby mapy a znamení."""
    q = BOOKS[name]
    ppu = PAGE_PPU
    w, h = round(q["b"] * ppu), round(q["h"] * ppu)
    r = np.random.default_rng({"grimoire": 5, "school": 21, "ada": 33}[name])
    ink_dark, ink_mid, accent = {"grimoire": ("umber", "clay", "brick"), "school": ("denim", "teal", "red"), "ada": ("plum", "violet", "teal")}[name]
    sheet = np.zeros((h + 16, w * PAGES), np.uint8)

    def tone(ramp, level, u, v, amount=.5):
        ramp = np.array([INK[k] for k in ramp.split()])
        z = level + amount * DITHER[v % 4, u % 4]
        return ramp[np.clip(np.floor(z + .5).astype(int), 0, len(ramp) - 1)]
    v, u = np.mgrid[0:h, 0:w]
    for k in range(PAGES):
        left = k % 2 == 0                                          # sudé strany leží vlevo: hřbet mají vpravo
        gut = (w - 1 - u) if left else u                           # vzdálenost od hřbetu v texelech
        edge = np.minimum(np.minimum(v, h - 1 - v), w - 1 - gut)
        paper = tone("tan peach cream cream white", 2.7 + .35 * mottle(u * .13, v * .13, k) - 1.0 * smooth(10, 0, gut) - .75 * smooth(4, 0, edge), u, v)
        page = paper

        def glyph(cx, cy, size, index, color, thin=.17):
            nonlocal page
            dist = near([l * size for l in strokes(index)], u - cx, cy - v)
            page = np.where(dist < max(.62, size * thin), color, page)

        def text(x0, x1, y0, y1, step=7):
            nonlocal page
            for y in range(y0, y1, step):
                x, end = x0, x1 - int(r.integers(0, 9) if r.random() > .3 else r.integers(8, max(9, (x1 - x0) // 2)))
                while x < end - 3:
                    n = int(r.integers(3, 8))
                    for i in range(x, min(x + n, end)):             # slovo: svislé a šikmé čárky jako drobné runy
                        tall = int(r.integers(1, 4))
                        if r.random() > .25:
                            page[y + 3 - tall:y + 4, i] = INK[ink_mid if r.random() > .3 else ink_dark]
                        elif r.random() > .4:
                            page[y + int(r.integers(0, 3)), i] = INK[ink_dark]
                    page[y + 3, x:min(x + n, end)] = INK[ink_dark]
                    x += n + 3
        m = max(8, w // 9)
        inner, outer = (m, w - m - 5) if left else (m + 5, w - m)
        kind = (k + {"grimoire": 0, "school": 1, "ada": 2}[name]) % 4
        cx, cy = (inner + outer) // 2, h // 3
        if k in (2, 3):                                            # hlavní dvojstrana: velké svítící znamení přes obě strany
            R = w * .33
            page = np.where(abs(np.hypot(u - cx, v - h * .4) - R * 1.22) < .7, INK[ink_mid], page)
            dots = (abs(np.hypot(u - cx, v - h * .4) - R * 1.36) < 1.1) & (np.sin(np.arctan2(v - h * .4, u - cx) * 12) > .55)
            page = np.where(dots, INK[ink_dark], page)
            glyph(cx, h * .4, R, 4 if k == 2 else 7, GLOW, .055)
            text(inner, outer, int(h * .78), h - m)
        elif kind == 0:
            for i in range(3):
                glyph(inner + 5, m + 7 + i * (h // 4), 5, 20 + k * 3 + i, INK[accent], .16)
                text(inner + 15, outer, m + i * (h // 4), m - 8 + (i + 1) * (h // 4))
            text(inner, outer, m + 3 * (h // 4), h - m)
        elif kind == 1:                                            # bylina nebo bylinná kresba
            t = v - (h * .62)
            stem = (abs(u - cx - 3 * np.sin(v * .09)) < .8) & (v < h * .62) & (v > h * .14)
            leaves = np.zeros_like(stem)
            for i in range(5):
                y, s = h * (.55 - i * .085), (-1) ** i
                lx = (u - cx - 3 * np.sin(y * .09)) * s
                leaves |= (lx > 0) & (lx < 15 - i) & (abs(v - y + lx * .5) < 3.2 * np.sin(np.clip(lx / (15 - i), 0, 1) * np.pi) ** .7)
            page = np.where(leaves, tone("forest moss leaf", 1.1 + .06 * (u - cx), u, v), page)
            page = np.where(stem, INK["forest"], page)
            page = np.where(np.hypot(u - cx - 3 * np.sin(h * .14 * .09), v - h * .13) < 5, tone(f"{accent} salmon peach", .9 - .12 * (v - h * .13), u, v), page)
            text(inner, outer, int(h * .7), h - m)
            del t
        elif kind == 2:
            text(inner, outer, m, int(h * .4))
            for i in range(4):
                glyph(inner + 7 + i * (outer - inner - 14) / 3, h * .52, 6, 40 + k * 5 + i, INK[(accent, ink_dark)[i % 2]], .14)
            text(inner, outer, int(h * .62), h - m)
        else:                                                      # fáze měsíce v rámečku a řádky
            for i in range(3):
                mx = inner + 9 + i * (outer - inner - 18) / 2
                disc = np.hypot(u - mx, v - cy) < 8
                lit = np.hypot(u - mx - (i - 1) * 6, v - cy) < 8
                page = np.where(disc, np.where(lit, tone("gold yellow cream", 1.4, u, v), INK[ink_dark]), page)
            frame = (abs(np.maximum(abs(u - cx) / ((outer - inner) / 2), abs(v - cy) / 16) - 1) < .03)
            page = np.where(frame, INK[accent], page)
            text(inner, outer, m, int(h * .2))
            text(inner, outer, int(h * .5), h - m)
        sheet[:h, k * w:(k + 1) * w] = page
    v, u = np.mgrid[0:16, 0:w * PAGES]                              # ořízka: jemné vodorovné listy
    level = 2.4 + .9 * np.sin(v * 1.57) + .5 * hashed(v, u // 23) - .4 * hashed(v, u // 5 + 90)
    sheet[h:] = tone("clay tan peach cream white", level - .4, u, v)
    if name == "grimoire":                                          # zlacená ořízka
        sheet[h:] = tone("rust gold tan yellow cream", level - .5, u, v)
    stem = folder / f"pages_{name}"
    image = Image.fromarray(PALETTE[sheet]).convert("RGBA")
    split_glow(image, stem, {"ice": "sky"}.get(q["glow"], q["glow"]), ink_dark)
    return dict(pages=PAGES, strip=16 / (h + 16))


# ============================================================================================================ světlo
def candle():
    """Svíčka na plechovém talířku s ouškem. Knot je zvlášť, aby po sfouknutí žhnul."""
    st = Item("candle", {"body": (0, 0, 0), "wick": (0, 11.4, 0)}, ppu=3.4, glow="orange", dull="umber", flame=[0, 0, .128])

    def tin(x, z, d):
        a = np.arctan2(d, x)
        return st.tone("umber clay rust gold yellow", 1.6 + .8 * np.sin(a * 2 + .6) + .5 * mottle(x, d) + .5 * smooth(1.0, 1.7, z), x + d, z + a)
    st.turned("body", tin, [(5.9, .0), (6.4, .25), (7.0, 1.3), (7.2, 1.75), (6.8, 1.8), (6.2, .9), (3.1, .75), (2.6, 1.9), (2.75, 2.1), (2.1, 2.1), (2.0, 1.2)], sides=20)
    st.rod("body", tin, [(6.7, 1.3, 0, .35), (8.6, 2.6, 0, .4), (9.9, 1.9, 0, .4), (9.6, .5, 0, .4), (8.0, .35, 0, .35), (6.2, .7, 0, .3)], 14, 6)

    def wax(x, z, d):
        a = np.arctan2(d, x)
        drip = np.sin(a * 5 + 1.3 * np.sin(a * 2)) * smooth(2, 9, z)
        return st.tone("rust tan peach cream white", 2.4 + .5 * drip + .9 * smooth(7, 11, z) - .5 * smooth(4, 2, z), x + d, z)
    drips = lambda a, z: 1 + .07 * np.sin(a * 5 + 1.3 * np.sin(a * 2)) * smooth(2, 9, z) + .02 * np.sin(z * 2 + a)
    st.turned("body", wax, [(1.75, 1.3), (1.8, 3), (1.75, 6), (1.8, 9), (1.75, 10.6), (1.45, 11.15), (.9, 10.95), (.3, 10.8)], sides=16, wobble=drips)
    st.rod("body", wax, [(1.75, 9.5, .3, .15), (2.0, 7.5, .35, .32), (1.95, 5.6, .3, .42), (1.9, 5.0, .3, .1)], 7, 6, guide=(1, 0, 0))
    st.rod("wick", lambda x, z, d: put(z > 11.9, GLOW, INK["night"]), [(0, 10.7, 0, .16), (.03, 11.5, 0, .15), (.14, 12.2, .02, .13), (.3, 12.45, .02, .06)], 7, 6)
    return st


def lantern():
    """Závěsná lucerna: kovaná klec s oblým vrškem, sklíčka a svíčka uvnitř. Visí za kroužek (počátek je v kroužku)."""
    st = Item("lantern", {"body": (0, 0, 0), "glass": (0, 0, 0), "wick": (0, -18.4, 0)}, ppu=2.8, glow="yellow", dull="tan", flame=[0, 0, -.172])

    def iron(x, z, d):
        return st.tone(IRON, 2.0 + .7 * np.sin(z * .8 + x * .5) + .6 * mottle(x + z, d + z), x + d, z)

    def brass(x, z, d):
        return st.tone(GOLD, 2.2 + 1.0 * np.sin(np.arctan2(d, x) * 3 + z), x + d, z)
    a = np.linspace(0, TAU, 15)
    st.rod("body", brass, [(math.cos(t) * 1.9, -1.9 + math.sin(t) * 1.9, 0, .28) for t in a], 16, 6)
    st.turned("body", iron, [(.4, -3.4), (.9, -3.9), (.8, -4.8), (2.4, -5.6), (5.2, -7.6), (6.9, -9.2), (7.1, -9.8), (6.5, -9.9), (2, -9.6)], sides=12, soft=False)
    st.turned("body", brass, [(6.2, -9.7), (6.5, -10.2), (6.2, -10.8), (5.6, -10.8)], sides=12, soft=False)
    st.turned("body", iron, [(2.4, -24.6), (5.8, -24.5), (6.8, -23.7), (6.8, -22.6), (6.0, -22.1), (1.0, -22.2)], sides=12, soft=False)
    for k in range(6):
        c, s = math.cos((k + .5) * TAU / 6), math.sin((k + .5) * TAU / 6)
        st.rod("body", iron, [(c * r, z, s * r, .34) for r, z in ((5.7, -10.4), (6.15, -13.5), (6.2, -19), (5.7, -22.6))], 6, 6, guide=(-s, 0, c))

    def glass(x, z, d):
        a = np.arctan2(d, x) * 6 / TAU
        return st.tone("rust gold yellow cream", 1.5 + 1.3 * gauss((z + 17.5, 3.6)) + .7 * (abs(a % 1 - .3) < .07), x + d, z, .6)
    hexa = [(5.3, -10.7), (5.75, -13.5), (5.8, -19), (5.3, -22.3)]
    st.turned("glass", glass, hexa, sides=12, soft=False)
    st.turned("body", lambda x, z, d: st.tone("tan peach cream white", 2 + .8 * smooth(-21, -19, z), x + d, z), [(1.5, -22.3), (1.55, -20.5), (1.4, -19.2), (.5, -18.9)], sides=12)
    st.rod("wick", lambda x, z, d: INK["night"], [(0, -19, 0, .15), (.1, -18.2, 0, .12), (.2, -17.9, 0, .05)], 4, 6)
    return st


# ============================================================================================================ stůl
def mug():
    """Hliněný hrnek s ouškem, glazura stéká od okraje."""
    st = Item("mug", ppu=3.4, hollow=3.1)

    def clay(x, z, d):
        a = np.arctan2(d, x)
        run = 5.4 + 1.1 * np.sin(a * 5 + .7) + .7 * np.sin(a * 9)
        body = st.tone("umber clay rust tan", 1.6 + .5 * np.sin(z * 2.6) + .4 * mottle(x, z + d), a * 4, z)
        glaze = st.tone("abyss teal mint ice", 1.5 + .6 * np.sin(a * 2 + 2.4) + .7 * smooth(8.2, 9.6, z) - .7 * smooth(run + .5, run, z), a * 4, z)
        return put((z > run) & (np.hypot(x, d) > 3.55), glaze, put(np.hypot(x, d) < 3.5, st.tone("night umber clay", 1.0 + .1 * z, x, z), body))
    st.turned("body", clay, [(3.2, 0), (3.9, .25), (4.25, 1.5), (4.2, 4.5), (4.0, 7.4), (4.15, 9.3), (4.0, 9.65), (3.65, 9.4), (3.5, 7), (3.6, 1.6), (.4, 1.2)], sides=18)
    st.rod("body", clay, [(3.8, 8.1, 0, .6), (5.7, 8.3, 0, .62), (6.9, 6.7, 0, .62), (6.6, 4.4, 0, .6), (5.3, 3.0, 0, .58), (3.9, 2.8, 0, .62)], 13, 8)
    return st


def bowl():
    """Dřevěná miska s kouřící polévkou (life_returns)."""
    st = Item("bowl", ppu=3.0)

    def wood(x, z, d):
        a = np.arctan2(d, x)
        return st.tone(OAK, 1.8 + .7 * np.sin(np.hypot(x, d) * 2.2 + z * 1.6 + .6 * np.sin(a * 3)) + .5 * smooth(5, 6.5, z), a * 6, z)
    st.turned("body", wood, [(3.6, 0), (3.9, .5), (3.7, .9), (6.2, 2.6), (8.3, 5.2), (8.7, 6.6), (8.2, 6.8), (7.7, 5.4), (6.6, 4.6)], sides=20)

    def soup(x, z, d):
        r = np.hypot(x, d)
        bit = hashed(np.floor(x * .7), np.floor(d * .7)) > .8
        return put(bit & (r < 6.6), INK["leaf"], st.tone("rust orange amber gold", 1.6 + .6 * np.sin(x * 1.1 + np.sin(d)) - .8 * smooth(5.8, 7, r), x, d))
    st.turned("body", soup, [(7.4, 5.0), (7.2, 5.15), (4, 5.25), (.4, 5.3)], sides=20)
    return st


def sheet_art(name, folder: Path):
    """List papíru: líc s vymyšlenými runami a kresbou, rub skoro prázdný. Dva obrázky vedle sebe."""
    ppu, w, h = 4.0, 62, 84
    st = Item("tmp", ppu=1)
    v, u = np.mgrid[0:h, 0:w]
    edge = np.minimum(np.minimum(v, h - 1 - v), np.minimum(u, w - 1 - u))
    base = st.tone("clay tan peach cream white", 2.9 + .4 * mottle(u * .15, v * .15) - 1.1 * smooth(4, 0, edge), u, v)
    front = base.copy()
    r = np.random.default_rng(8)
    front = np.where(near([l * 15 for l in strokes(12)], u - w / 2, 26 - v) < 1.0, GLOW, front)
    for y in range(50, h - 9, 7):
        for x in range(9, w - 9):
            if r.random() > .24:
                front[y + 3 - int(r.integers(1, 4)):y + 4, x] = INK["bark" if r.random() > .4 else "umber"]
    Image.new("RGB", (1, 1))
    split_glow(Image.fromarray(PALETTE[np.concatenate((front, base[:, ::-1]), 1)]).convert("RGBA"), folder / name, "amber", "brick")
    (folder / f"{name}.json").write_text(json.dumps(dict(name=name, size=[w / ppu * .01, h / ppu * .01], order=[], parts={})), encoding="utf-8")


# ============================================================================================================ cvičiště
def sign_paint(st, index, radius, glow=GLOW, wide=.09):
    lines = [l * radius for l in strokes(index)]
    return lambda u, v, base: put(near(lines, u, v) < radius * wide, glow, base)


def target():
    """Cvičný terč: slaměný kotouč v kožené obruči na dřevěném stojanu, na plátně svítí znak."""
    st = Item("target", {"stand": (0, 0, 0), "disc": (0, 105, 0)}, ppu=2.2, glow="amber", dull="brick")
    mark = sign_paint(st, 0, 14)

    def wood(x, z, d):
        return st.tone(WOOD, 2.2 + .7 * grain(x + d, z), x + d, z)
    for s in (-1, 1):
        st.rod("stand", wood, [(s * 34, 0, 9, 2.7), (s * 21, 70, 1, 2.6), (s * 9, 134, -7, 2.3)], 8, 8)
    st.rod("stand", wood, [(0, 0, -42, 2.6), (2, 66, -23, 2.5), (0, 131, -9, 2.2)], 8, 8, guide=(1, 0, 0))
    st.rod("stand", wood, [(-28, 38, 5, 1.8), (0, 37, 5.5, 1.9), (28, 38, 5, 1.8)], 6, 6)

    def rope(x, z, d):
        return st.tone("bark clay rust tan", 1.4 + 1.0 * np.sin(x * 1.6 + z * 2 + d), x + d, z)
    st.turned("stand", rope, [(4.6, 124), (5.8, 126), (5.8, 129.5), (4.6, 132)], center=(0, 0, -5), sides=12)

    def straw(x, z, d):
        u, v = x, z - 105
        r, a = np.hypot(u, v), np.arctan2(v, u)
        coil = np.sin(r * 1.55 + a)
        face = st.tone("bark clay rust tan peach", 2.1 + .75 * coil + .4 * np.sin(a * 60 + np.floor(r / 4) * 2) - .6 * smooth(28, 33, r), u, v)
        cloth = st.tone("rust tan peach cream", 2.3 + .4 * mottle(u * .4, v * .4) - .5 * smooth(18.5, 21, r), u, v)
        front = np.where(r < 21, np.where(abs(r - 18.5) < .7, INK["brick"], mark(u, v, cloth)), face)
        return np.where(d > 2, front, face)
    a = np.arange(32) * TAU / 32
    rows = [np.stack((np.cos(a) * r, 105 + np.sin(a) * r, np.full(32, d)), 1) for r, d in ((4, -4.6), (30, -4.4), (34, -2), (34.5, 0), (34, 2.4), (30, 4.4), (21.5, 4.9), (21, 5.6), (10, 5.9), (1, 6.0))]
    st.ring("disc", straw, np.array(rows))
    for k in range(6):                                              # obšití kůží
        c, s = math.cos((k + .5) * TAU / 6), math.sin((k + .5) * TAU / 6)
        st.block("disc", lambda x, z, d: st.tone("umber bark clay rust", 1.6 + .6 * mottle(x, z, d), x + d, z), (c * 32.4, 105 + s * 32.4, 0), (3.2, 2.0, 5.4), .8, (1, 1, 1),
                 turn=((c, -s, 0), (s, c, 0), (0, 0, 1)))
    return st


def dummy():
    """Cvičná figurína: kůl, slaměný trup v pytlovině převázaný provazem, příčka místo paží. Hlava je hladký pytel bez tváře."""
    st = Item("dummy", {"base": (0, 0, 0), "body": (0, 34, 0)}, ppu=2.2, glow="amber", dull="brick")
    mark = sign_paint(st, 3, 9)

    def wood(x, z, d):
        return st.tone(WOOD, 2.2 + .7 * grain(x + d, z), x + d, z)
    for t in (0, 1):
        c, s = math.cos(t * TAU / 4 + .5), math.sin(t * TAU / 4 + .5)
        st.block("base", wood, (0, 3, 0), (31, 3, 4), .8, (5, 1, 1), turn=((c, 0, -s), (0, 1, 0), (s, 0, c)))
    st.rod("base", wood, [(0, 0, 0, 4), (.5, 20, 0, 3.7), (0, 44, 0, 3.5)], 5, 10)
    st.rod("body", wood, [(-43, 111, 0, 2.5), (-15, 112.5, .5, 2.9), (15, 111.5, .5, 2.9), (43, 112, 0, 2.5)], 9, 8)

    def straw(x, z, d):
        return st.tone("clay rust tan peach cream", 2.0 + 1.0 * np.sin(x * 2.4 + np.sin(z * .5)) * np.sin(z * .22 + x), x + d, z)

    def sack(x, z, d):
        a = np.arctan2(d, x)
        weave = np.sin(x * 3 + d * 3) * np.sin(z * 3)
        tie = sum(gauss((z - k, 3.5)) for k in (58, 94))
        fold = np.sin(a * 9 + z * .05) * tie
        level = 2.3 + .3 * weave + .55 * fold + .4 * mottle(x * .3, z * .3) - .7 * smooth(46, 36, z) - .5 * smooth(-.2, -.9, np.sin(a))
        ink = st.tone("bark clay rust tan peach", level, x + d, z)
        patch = (np.maximum(abs(x + 7) / 5.5, abs(z - 68) / 5) < 1) & (d > 0)
        ink = put(patch, st.tone("umber bark clay rust", 2 + .5 * weave, x, z), ink)
        ink = put(patch & (np.maximum(abs(x + 7) / 5.5, abs(z - 68) / 5) > .8) & (np.sin((x + z) * 2.4) > 0), INK["cream"], ink)
        return put(d > 4, mark(x - 1, z - 85, ink), ink)
    clay = Clay()
    for c, r, k in (((0, 84, 0), (17.5, 20, 12.5), 5), ((0, 62, 0), (14.5, 19, 11.5), 6), ((0, 101, 0), (15, 9, 9.5), 5)):
        clay.mass("body", Bench.up(c), r, k)
    clay.sculpt(st, st.ink(sack), step=2.6)

    def head(x, z, d):
        a = np.arctan2(d, x)
        seam = (abs(x + .9 * np.sin(z * .4)) < .5) & (d > 0)
        ink = st.tone("clay rust tan peach cream", 2.3 + .5 * np.sin(a * 8) * smooth(119, 112, z) + .35 * mottle(x * .5, z * .5) - .5 * smooth(0, -.9, np.sin(a)), x + d, z)
        return put(seam & (np.sin(z * 2.2) > -.2), INK["bark"], ink)
    clay = Clay()
    clay.mass("body", Bench.up((0, 129, .5)), (11.5, 13.5, 11), 3)
    clay.mass("body", Bench.up((0, 114, 0)), (6.5, 5, 6), 5)
    clay.sculpt(st, st.ink(head), step=2.2)

    def rope(x, z, d):
        return st.tone("umber clay rust tan peach", 1.8 + 1.1 * np.sin(np.arctan2(d, x) * 14 + z * 2), x + d, z)
    for z, r, q in ((58, 14.6, .8), (55.6, 14.5, .8), (115.5, 6.9, .92), (96, 15.4, .72)):
        ring = np.linspace(0, TAU, 17)
        st.rod("body", rope, [(math.cos(t) * r, z + .8 * math.sin(t * 2 + z), math.sin(t) * r * q, 1.05) for t in ring], 26, 6, guide=(0, 1, 0))
    rng = np.random.default_rng(4)
    for k in range(34):                                             # sláma čouhá z rukávů, od krku a zespodu
        spot = k % 4
        t = rng.uniform(0, TAU)
        if spot < 2:
            s = (-1, 1)[spot]
            base = (s * 34, 112, 0)
            tip = (s * rng.uniform(43, 51), 112 + math.sin(t) * 6, math.cos(t) * 6)
        elif spot == 2:
            base, tip = (math.cos(t) * 7, 46, math.sin(t) * 6), (math.cos(t) * rng.uniform(10, 15), rng.uniform(27, 35), math.sin(t) * 12)
        else:
            base, tip = (math.cos(t) * 4, 114, math.sin(t) * 4), (math.cos(t) * 11, rng.uniform(107, 118), math.sin(t) * 10)
        mid = [(p + q) / 2 + rng.uniform(-1, 1) for p, q in zip(base, tip)]
        st.rod("body", straw, [(*base, 1.0), (*mid, .8), (*tip, .2)], 4, 4, guide=(0, 0, 1) if abs(tip[0]) > 20 else (1, 0, 0), soft=False)
    for s in (-1, 1):                                               # rukáv z pytloviny na konci příčky
        a = np.arange(14) * TAU / 14
        rows = [np.stack((np.full(14, s * x), 112 + np.cos(a) * r, np.sin(a) * r), 1) for x, r in ((14, 7), (22, 6.4), (32, 5.6), (37, 5.0), (39, 5.8))]
        st.ring("body", sack, np.array(rows))
    return st


def wheel(name, slices=0):
    """Kotouč na čepu (element_ice: dvě stejná kola; element_shadow: 16 dílků). Leží v rovině x–z, čelem k divákovi."""
    st = Item(name, {"stand": (0, 0, 0), "disc": (0, 92, 0)}, ppu=2.2, glow="ice" if not slices else "orchid", dull="ash" if not slices else "plum")
    R = 36.0

    def wood(x, z, d):
        return st.tone(WOOD, 2.2 + .7 * grain(x + d, z), x + d, z)

    def iron(x, z, d):
        return st.tone(IRON, 2.3 + .7 * np.sin(np.arctan2(z - 92, x) * 2 + 1) + .15 * mottle(x * .4, z * .4), x + d, z)
    st.block("stand", wood, (0, 3, -11), (27, 3, 7), .8, (4, 1, 1))
    for s in (-1, 1):
        st.rod("stand", wood, [(s * 23, 4, -11, 3.2), (s * 11, 52, -10, 3.0), (s * 3, 96, -9, 2.8)], 7, 8)
    st.turned("stand", iron, [(3.4, 0), (3.6, 1), (3.4, 2)], center=(0, 91, -9), sides=10)
    a = np.arange(16) * TAU / 16
    st.ring("stand", iron, np.array([np.stack((np.cos(a) * r, 92 + np.sin(a) * r, np.full(16, d)), 1) for r, d in ((2.4, -13), (2.6, -8), (2.2, 6), (.8, 6.4))]))
    if slices:
        def face(x, z, d):
            u, v = x, z - 92
            r, t = np.hypot(u, v), (np.arctan2(v, u) % TAU) * slices / TAU
            k = np.floor(t).astype(int)
            dark = k % 2 == 0
            ink = np.where(dark, st.tone("black night plum", 1.1 + .4 * mottle(u * .4, v * .4), u, v), st.tone("ash mist white", .9 + .4 * mottle(u * .4, v * .4), u, v))
            ink = put(abs(t - np.round(t)) * r * TAU / slices < .45, INK["gold"], ink)
            ink = put(abs(r - 11) < .6, INK["gold"], ink)
            return put(r < 10.4, sign_paint(st, 11, 8)(u, v, st.tone("night plum violet", 1, u, v)), ink)
    else:
        def face(x, z, d):
            u, v = x, z - 92
            r, t = np.hypot(u, v), np.arctan2(v, u)
            ink = st.tone(OAK, 1.9 + .7 * grain(u, v) - .5 * (abs(np.modf(abs(u + 200) / 9)[0]) < .08), u, v)
            ink = put(abs(r - 25) < .8, INK["rust"], ink)
            return sign_paint(st, 13, 15)(u, v, put(r < 18, st.tone("denim sky ice", .8 + .5 * smooth(17, 4, r) + .3 * mottle(u * .4, v * .4), u, v), ink))
    a = np.arange(48) * TAU / 48
    st.ring("disc", face, np.array([np.stack((np.cos(a) * r, 92 + np.sin(a) * r, np.full(48, d)), 1) for r, d in ((5, -2.4), (R, -2.2), (R, 2.2), (12, 2.6), (3, 2.6))]), soft=False)
    st.ring("disc", iron, np.array([np.stack((np.cos(a) * r, 92 + np.sin(a) * r, np.full(48, d)), 1) for r, d in ((R - .5, -3), (R + 1.5, -2.8), (R + 1.9, 0), (R + 1.5, 2.8), (R - .5, 3.1), (R - 1.8, 2.7))]), caps=False, soft=False)
    for k in range(8):
        t = (k + .5) * TAU / 8
        st.stone("disc", iron, (math.cos(t) * (R - .4), 92 + math.sin(t) * (R - .4), 3), (.9, 1.1, 1.1), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), sides=6)
    if not slices:                                                  # rukojeť na okraji: je vidět, že se kolo točí
        st.rod("disc", wood, [(27, 92, 2, 1.7), (27, 92, 8, 1.5), (27, 92, 12, 1.8), (27, 92, 13.4, .7)], 7, 8, guide=(1, 0, 0))
    return st


def practice_stone():
    """Cvičný kámen se znakem země (element_earth) – otlučený balvan do výšky pasu."""
    st = Item("practice_stone", ppu=2.2, glow="gold", dull="umber")
    mark = sign_paint(st, 17, 15)

    def rock(x, z, d):
        crack = abs(np.sin(x * .12 + 1.3 * np.sin(z * .09 + d * .05)) * np.cos(z * .1 + d * .08 + 1)) < .035
        level = 2.1 + .8 * mottle(x * .22, z * .22, d * .2) + .5 * mottle(x * .9, z * .9, d) + .6 * smooth(40, 78, z) - .7 * smooth(14, 0, z)
        ink = put(crack, INK["night"], st.tone(STONE, level, x + d, z))
        moss = (mottle(x * .3 + 4, d * .3, z * .05) + .025 * (z - 62) > .55)
        ink = put(moss, st.tone("forest moss leaf", 1 + .6 * mottle(x, d + z), x + d, z), ink)
        return put(d > 6, mark(x + 1, z - 44, ink), ink)
    clay = Clay()
    for c, r, k in (((0, 34, 0), (34, 42, 27), 6), ((-14, 22, 4), (27, 26, 26), 7), ((17, 18, 2), (24, 24, 24), 7), ((4, 63, -2), (22, 18, 18), 7)):
        clay.mass("body", Bench.up(c), r, k)
    clay.cut(lambda x, y, d: 27.5 - d - .12 * x, 3)                 # odlomená přední stěna pro znak
    clay.cut(lambda x, y, d: -y + 0 * x, 1)                          # rovná spodní strana (y dolů)
    clay.sculpt(st, st.ink(rock), step=3.4)
    return st


def flag_art(name, folder: Path):
    """Praporek: látka 60 × 34 cm (kreslí se tady, vlní se ve filmu) a žerď jako věc flag_pole."""
    w, h = 132, 76
    st = Item("tmp", ppu=1)
    v, u = np.mgrid[0:h, 0:w]
    edge = np.minimum(np.minimum(v, h - 1 - v), w - 1 - u)
    base = st.tone("navy denim teal mint", 1.6 + .35 * np.sin(u * .9) * np.sin(v * .9) + .3 * mottle(u * .06, v * .06), u, v)
    base = np.where(edge < 6, st.tone("rust gold yellow", 1.1 + .5 * np.sin((u + v) * .5), u, v), base)
    base = np.where((edge > 7) & (edge < 9), INK["navy"], base)
    base = np.where(near([l * 21 for l in strokes(19)], u - w * .42, h / 2 - v) < 1.9, GLOW, base)
    cut = (u - w * .8) / (w * .2) > abs(v - h / 2) / (h / 2)           # vlaštovčí ocas
    px = PALETTE[np.where(cut, 0, base)]
    image = Image.fromarray(np.dstack((px, np.where(cut, 0, 255).astype(np.uint8))))
    split_glow(image, folder / name, "cream", "cream")
    (folder / f"{name}.json").write_text(json.dumps(dict(name=name, size=[.6, .345], order=[], parts={})), encoding="utf-8")


def flag_pole():
    st = Item("flag_pole", ppu=2.4)

    def wood(x, z, d):
        stripe = np.modf(z / 26 + np.arctan2(d, x) / TAU + 5)[0] < .22
        return put(stripe & (z < 176), st.tone("wine brick red", 1 + .5 * mottle(x, z), x, z), st.tone(PALE, 2.2 + .6 * grain(x + d, z), x + d, z))
    st.rod("body", wood, [(0, 0, 0, 1.9), (0, 90, 0, 1.75), (0, 190, 0, 1.5)], 6, 8)
    st.turned("body", lambda x, z, d: st.tone(GOLD, 2.5 + np.sin(z + np.arctan2(d, x)), x + d, z), [(1.4, 188), (2.6, 189), (2.4, 191), (3.0, 194), (2.3, 197), (.4, 201)], sides=10)
    st.turned("body", lambda x, z, d: st.tone(STONE, 2 + .8 * mottle(x * .5, d * .5, z), x + d, z), [(15, 0), (14, 6), (9, 10), (3, 11)], sides=10, soft=False)
    return st


# ============================================================================================================ voda, dřevo, kámen
def boat():
    """Pramice převozníka: 4,4 m dlouhá, podle herní boat_row; příď +x. Hladina má ve věci výšku 0, podlaha 6 cm nad ní."""
    st = Item("boat", ppu=1.7, floor=.06)
    L, W = 220.0, 62.0
    s = np.linspace(-1, 1, 23)

    def frame(u):
        """Půlšířka, výška boku a kýlu v místě u (−1 záď, 1 příď)."""
        wide = W * (1 - abs(u) ** 3.2 * (.42 if u < 0 else .80)) ** .9
        return wide, 34 + 19 * max(0, u) ** 2.4 + 9 * max(0, -u) ** 2.4, -15 + 23 * max(0, u) ** 3 + 11 * max(0, -u) ** 3

    def plank(x, z, d):
        row = np.floor((z + 18) / 9.5)
        gap = np.modf((z + 18) / 9.5)[0] < .09
        level = 2.0 + .6 * grain(z + d, x, 1) + .35 * (hashed(row, 1) - .5) - .8 * smooth(4, -6, z)
        ink = put(gap, INK["umber"], st.tone(OAK, level, x, z))
        band = (z > 30) & (z < 36)
        ink = put(abs(z - 24.5) < 2.4, st.tone("navy denim teal mint", 1.7 + .5 * grain(d, x, 3), x, z), ink)
        nail = (np.modf((x + 400) / 24)[0] < .045) & (np.modf((z + 14) / 9.5)[0] < .24)
        return put(nail, INK["night"], put(band, st.tone(PALE, 2.0 + .5 * grain(z, x), x, z), ink))

    def inside(x, z, d):
        gap = np.modf((d + 200) / 12)[0] < .07
        floor = z < 9
        return put(gap & floor, INK["night"], st.tone(WOOD, 2.2 + .6 * grain(d, x, 5) - .35 * smooth(26, 8, z), x, d + z))
    hull, inner = [], []
    for u in s:
        w, top, low = frame(u)
        x = u * L
        a = np.linspace(-1, 1, 13)
        shape = np.sign(a) * abs(a) ** .55
        hull.append(np.stack((np.full(13, x + 6 * u * (top - 20) / 30), low + (top - low) * abs(a) ** 2.4, w * shape * (.80 + .2 * abs(a) ** 2)), 1))
        wi, ti = max(2.0, w - 4), top
        zi = np.maximum(6.0, low + 5 + (ti - low - 5) * abs(a) ** 2.4)
        inner.append(np.stack((np.full(13, x * .975 + 6 * u * (top - 20) / 30), zi, wi * shape * (.80 + .2 * abs(a) ** 2)), 1))
    st.grid("body", st.ink(plank), st.up(np.array(hull)), soft=True)
    st.grid("body", st.ink(inside), st.up(np.array(inner)[:, ::-1]), soft=True)
    for side in (0, -1):                                            # obruba boků
        rail = np.array(hull)[:, side]
        knots = [(p[0], p[1] + .8, p[2] * .975, 3.1) for p in rail]
        st.rod("body", lambda x, z, d: st.tone(PALE, 1.9 + .8 * grain(d, x, 2), x, d), knots, 26, 8, guide=(0, 1, 0))
    for u, wide in ((-.98, 1), (.99, 1)):                           # čela lodi
        i = 0 if u < 0 else -1
        ring = np.concatenate((np.array(hull)[i], np.array(inner)[i][::-1]))
        x = ring[:, 0].mean()
        st.block("body", plank, (x, 24 + (8 if u > 0 else 2), 0), (4.5, 24 if u > 0 else 20, abs(ring[:, 2]).max() * .98 + 2), 1.5, (1, 3, 3))
    for x, z in ((-128, 26), (38, 25), (128, 29)):                  # lavičky
        w = frame(x / L)[0] - 4
        st.block("body", lambda x, z, d: st.tone(PALE, 2.0 + .7 * grain(x, d, 4), x, d), (x, z, 0), (13, 2.2, w), .8, (2, 1, 6))
        for k in (-1, 1):
            st.block("body", inside, (x, z / 2 + 2, k * w * .5), (2.5, z / 2 - 3, 3), .6, (1, 1, 1))
    for u in (-.62, -.15, .42, .78):                                # žebra
        w, top, low = frame(u)
        rows = [(u * L + 2, max(7.5, low + 5 + (top - low - 5) * abs(a) ** 2.4) + 1, (w - 4.5) * math.copysign(abs(a) ** .55, a) * (.8 + .2 * a * a), 2.0) for a in np.linspace(-.97, .97, 13)]
        st.rod("body", inside, rows, 24, 6, guide=(1, 0, 0))
    ring = np.linspace(0, TAU, 13)
    st.rod("body", lambda x, z, d: st.tone(IRON, 2.6 + np.sin(z), x, z), [(L + 6 + 4 * math.cos(t), 42 + 4 * math.sin(t), 0, .8) for t in ring], 14, 6)
    return st


def pole():
    """Bidlo převozníka: 3,4 m, okovaný konec. Počátek má uprostřed úchopu, 0,9 m pod horním koncem."""
    st = Item("pole", ppu=2.4)

    def wood(x, z, d):
        return st.tone(PALE, 2.1 + .7 * grain(x * 2 + d * 2, z), x + d, z)
    st.rod("body", wood, [(0, -246, 0, 1.9), (.8, -150, .3, 2.0), (-.4, -40, 0, 1.95), (0, 90, 0, 1.7)], 12, 8)
    st.turned("body", lambda x, z, d: st.tone(IRON, 2.2 + np.sin(z * .8), x + d, z), [(2.4, -238), (2.6, -246), (2.2, -252), (.4, -262)], sides=8, soft=False)
    return st


def leaf(st, part, x0, wide, high, planks, wood, seed=0):
    """Dveřní křídlo z fošen: x od pantu x0 do x0 + wide."""
    step = wide / planks
    for k in range(planks):
        x = x0 + (k + .5) * step
        lift = 0
        st.block(part, lambda x, z, d, k=k: st.tone(wood, 2.1 + .3 * (hashed(k, seed) - .5) * 2 + .75 * grain((x - x0) * .55, z, k * 1.7 + seed) - .9 * smooth(16, 2, z), x + d, z),
                 (x, high / 2 + lift, 0), (abs(step) / 2 - .35, high / 2, 3.2), .9, (2, 7, 1))


def strap(st, part, x0, x1, z, d, paint, thick=5.0):
    """Kované pásy s trojlístkem na konci."""
    s = 1 if x1 > x0 else -1
    long = abs(x1 - x0)
    shape = [(0, -thick), (long * .62, -thick * .62), (long * .78, -thick * .5), (long * .84, -thick * 1.35), (long * .93, -thick * 1.05), (long * .92, -thick * .4), (long, 0)]
    shape += [(u, -v) for u, v in shape[-2::-1]]
    if s < 0:
        shape = [(-u, v) for u, v in shape][::-1]
    lo, hi = sorted((d, d + (1.3 if d > 0 else -1.3)))
    st.plate(part, paint, [(x0 + u, z + v) for u, v in shape], lo, hi, axis=2)
    for k in range(3):
        st.stone(part, paint, (x0 + s * long * (.1 + .26 * k), z, d + (1.5 if d > 0 else -1.5)), (.9, 1.5, 1.5), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), sides=8)


def door():
    """Dveře věže: obloukové křídlo z fošen, kované pásy, kruhové klepadlo a svítící znak nad ním. Pant je v x = 0."""
    st = Item("door", {"leaf": (0, 0, 0), "ring": (92, 107, 4.6)}, ppu=1.9, glow="amber", dull="gold", size=[1.10, 2.10])
    W, H = 110.0, 210.0
    arch = lambda x: H - 26 + 26 * np.sqrt(np.clip(1 - ((x - W / 2) / (W / 2 + 4)) ** 2, 0, 1))
    n = 7
    for k in range(n):
        a, b = k * W / n + .35, (k + 1) * W / n - .35

        def shape(p, a=a, b=b):
            p = p.copy()
            p[..., 1] = p[..., 1] / H * np.minimum(arch(p[..., 0]), H)
            return p
        st.block("leaf", lambda x, z, d, k=k: st.tone(WOOD, 2.35 + .5 * (hashed(k, 7) - .5) + .75 * grain(x * .55, z, k * 1.7) - .8 * smooth(22, 2, z), x + d, z),
                 ((a + b) / 2, H / 2, 0), ((b - a) / 2, H / 2, 3.4), 1.0, (2, 8, 1), warp=shape)

    def iron(x, z, d):
        return st.tone("night slate dusk ash mist", 1.9 + .3 * mottle(x * .16, z * .16) + .8 * (hashed(np.floor(x / 5.5), np.floor(z / 4)) > .8), x + d, z)
    for z in (36, 158):
        strap(st, "leaf", 1, 97, z, 3.3, iron, 5.4)
        strap(st, "leaf", 1, 97, z, -3.3, iron, 5.4)
        st.rod("leaf", iron, [(-1.5, z - 7, 0, 2.6), (-1.5, z, 0, 2.7), (-1.5, z + 7, 0, 2.6)], 5, 10)
    a = np.arange(24) * TAU / 24
    st.ring("leaf", iron, np.array([np.stack((92 + np.cos(a) * r, 107 + np.sin(a) * r, np.full(24, d)), 1) for r, d in ((7, 3.2), (6.8, 4.4), (3, 4.9), (.6, 5))]), soft=False)
    ring = np.linspace(-np.pi / 2 - 2.8, -np.pi / 2 + 2.8, 15)
    st.rod("ring", lambda x, z, d: st.tone(GOLD, 2.5 + 1.0 * np.sin(np.arctan2(z - 100, x - 92) * 2), x + d, z),
           [(92 + math.cos(t) * 7.2, 100 + math.sin(t) * 7.2, 6.4, .95) for t in ring], 22, 8)
    mark = sign_paint(st, 4, 11.5)

    def seal(x, z, d):
        u, v = x - 55, z - 146
        r = np.hypot(u, v)
        return np.where(r > 14.4, st.tone(GOLD, 2.4 + np.sin(np.arctan2(v, u) * 3), u, v), mark(u, v, st.tone("black night slate", 1.1 + .4 * mottle(u * .4, v * .4), u, v)))
    st.ring("leaf", seal, np.array([np.stack((55 + np.cos(a) * r, 146 + np.sin(a) * r, np.full(24, d)), 1) for r, d in ((16.5, 3.2), (16.5, 5.0), (14.6, 5.2), (14.2, 4.4), (9.5, 4.4), (4.8, 4.4), (.5, 4.4))]), soft=False)
    return st


def door_frame():
    """Kamenné ostění dveří: opracované bloky, klenák a práh. Otvor má 1,14 × 2,13 m, začíná v x = −0,02 m."""
    st = Item("door_frame", ppu=1.7)

    def stone(x, z, d):
        return st.tone(STONE, 2.15 + .9 * (hashed(np.floor(z / 26.6 + .02), x > 55, 3) - .5) + .3 * mottle(x * .11, z * .11, d * .1) + .45 * mottle(x * .5, z * .5, d * .3) ** 3 - .6 * smooth(20, 0, z), x + d, z)
    x0, x1, H = -3.0, 113.0, 187.0
    for k in range(7):
        deep = 15 if k % 2 else 12
        wide = 14 if k % 2 else 11
        z = 13.2 + k * 26.6
        for s, x in ((-1, x0), (1, x1)):
            st.block("body", stone, (x + s * wide, z, 0), (wide, 12.9, deep), 1.6, (2, 2, 2))
    n = 7
    for k in range(n):                                              # klenba
        t0, t1 = np.pi - np.pi * k / n, np.pi - np.pi * (k + 1) / n
        big = 6 if k == n // 2 else 0

        def shape(p, t0=t0, t1=t1, big=big):
            u, v = p[..., 0], p[..., 1]                             # 0..1 podél oblouku, 0..1 od otvoru ven
            t = t0 + (t1 - t0) * (.015 + .97 * u)
            grow = 24 + big
            out = np.empty_like(p)
            out[..., 0] = 55 + np.cos(t) * (58.5 + v * grow)
            out[..., 1] = H + np.sin(t) * (27.5 + v * grow)
            out[..., 2] = p[..., 2]
            return out
        st.block("body", stone, (.5, .5, 0), (.5, .5, 13 + big / 3), .06, (3, 2, 2), warp=shape)
    st.block("body", stone, (55, -3, 4), (72, 4, 20), 1.4, (5, 1, 2))
    return st


def gate():
    """Městská brána: dvě křídla a závora. Panty v x = ±1,6 m, křídla vysoká 2,9 m."""
    st = Item("gate", {"left": (-160, 0, 0), "right": (160, 0, 0), "bar": (0, 118, 12)}, ppu=1.4, size=[3.2, 2.9])

    def iron(x, z, d):
        return st.tone("night slate dusk ash", 1.7 + .3 * mottle(x * .12, z * .12) + .8 * (hashed(np.floor(x / 7), np.floor(z / 5)) > .8), x + d, z)
    for part, s in (("left", -1), ("right", 1)):
        leaf(st, part, s * 159, -s * 157, 290, 7, WOOD, 3 + s)
        for z in (45, 150, 252):
            strap(st, part, s * 158, s * 14, z, 3.2, iron, 7)
            strap(st, part, s * 158, s * 14, z, -3.2, iron, 7)
        for z in (118,):                                            # skoby pro závoru
            for x in (120, 42):
                st.block(part, iron, (s * x, z - 9, 11), (4, 2.6, 8), .8, (1, 1, 1))
                st.block(part, iron, (s * x, z, 19), (4, 11, 1.8), .8, (1, 1, 1))
    st.block("bar", lambda x, z, d: st.tone(OAK, 2.0 + .8 * grain(z + d, x, 6), x, z + d), (0, 118, 11), (142, 6.4, 5.4), 1.2, (9, 1, 1))
    return st


def shutter():
    """Okenice stánku (life_returns): dvě lať na závěsu nahoře, otevírá se vzhůru a podepře se."""
    st = Item("shutter", {"leaf": (0, 0, 0)}, ppu=2.0, size=[1.4, .8])

    def wood(x, z, d):
        row = np.floor((z + 100) / 13.2)
        return st.tone(OAK, 1.9 + .7 * (hashed(row, 5) - .5) + .5 * grain((z + d) * .35, x * .5, row * 2.1), x, z + d)
    for k in range(6):
        st.block("leaf", wood, (0, -7 - k * 13.2, 0), (70, 6.3, 1.5), .7, (6, 1, 1))
    for x in (-48, 48):
        st.block("leaf", wood, (x, -40, 2.3), (4.5, 38, 1.2), .6, (1, 5, 1))
    a = np.linspace(0, TAU, 11)
    st.rod("leaf", lambda x, z, d: st.tone(IRON, 2.5 + np.sin(x), x, z), [(math.cos(t) * 3.4, -72 + math.sin(t) * 3.4, 3.2, .6) for t in a], 12, 6)
    return st


def facet_paint(st, ramp, seed=0):
    """Broušený krystal: každá plocha má svůj tón, hrany svítí, uvnitř běží žilky."""
    def paint(x, z, d):
        a = (np.arctan2(d, x) / TAU + 1 + .02 * seed) * 6
        k = np.floor(a)
        edge = abs(a % 1 - .5) > .455
        slash = np.modf((z * .5 + (a % 1) * 34 + 60 * hashed(k, seed)) / 62 + 9)[0]        # šikmé odlesky přes celou plochu
        level = 1.7 + 1.2 * (hashed(k, seed + 3) - .5) * 2 - .5 * (slash < .30) + .9 * ((slash > .62) & (slash < .74)) + .8 * edge
        speck = hashed(np.floor(x / 3), np.floor(z / 3), np.floor(d / 3)) > .985
        return st.tone(ramp, level + 1.3 * speck - .5 * smooth(40, 0, z), x + d, z, .45)
    return paint


def shard():
    """Úlomek krystalu do dlaně: nepravidelně seříznutý, z jedné strany odlomený, 13 cm."""
    st = Item("shard", ppu=4.2, glow="ice", dull="cyan")
    n = 7
    a = np.arange(n) * TAU / n + np.array((0, .22, -.16, .1, -.2, .18, .05))
    rows = []
    for z, r, lean, tilt in ((-5.9, .5, (-.9, .3), .2), (-4.6, 2.2, (-.5, .1), .5), (-1.2, 3.25, (0, 0), .3), (2.8, 2.7, (.6, .1), -.5), (4.6, 2.0, (1.0, 0), -1.5), (7.1, .35, (1.9, -.2), .1)):
        wide = r * np.array((1.12, .86, 1.05, .8, 1.15, .92, 1.0))
        rows.append(np.stack((lean[0] + np.cos(a) * wide, z + tilt * np.cos(a - .6), lean[1] + np.sin(a) * wide * .78), 1))

    def ice(x, z, d):
        t = (np.arctan2(d, x - .12 * z) % TAU)
        k = np.searchsorted(np.sort(a % TAU), t)
        mid = np.sort(a % TAU)
        gap = np.min(abs(t[..., None] - mid), axis=-1)
        base = st.tone("ocean sky cyan ice white", 1.5 + 1.25 * np.sin(k * 2.3 + .4) + .35 * np.sin(z * 1.4 + k), x + d, z, .8)
        rough = st.tone("abyss ocean sky cyan", 1.6 + .9 * mottle(x * 1.6, d * 1.6, z), x + d, z)
        ink = put(gap < .07, INK["white"], base)
        ink = put(abs(np.sin(z * .9 + 1.5 * np.sin(x * 1.1 + d))) < .07, GLOW, ink)
        return put(z < -3.9 + .8 * np.sin(x * 2 + d), rough, ink)
    st.ring("body", ice, np.array(rows + []), soft=False) if n % 2 == 0 else st.ring("body", ice, np.array([np.concatenate((r, (r[:1] + r[-1:]) / 2)) for r in rows]), soft=False)
    return st


def crystal():
    """Krystal Strážce typů / vzpomínek: velká faseta, ve které je vidět jiné místo. Rovina fasety je díl window."""
    st = Item("crystal", {"body": (0, 0, 0), "window": (0, 95, 24)}, ppu=1.7, glow="ice", dull="cyan", window=[.62, 1.12])
    paint = facet_paint(st, "ocean sky cyan ice white", 1)
    n = 8
    a = np.arange(n) * TAU / n + np.pi / n
    rows = [np.stack((np.cos(a) * r * 1.08, np.full(n, z) + 4 * np.cos(a * 2 + 1) * (z > 10), np.sin(a) * r * .72), 1) for z, r in ((0, 30), (20, 42), (95, 45), (158, 38), (196, 5))]
    st.ring("body", paint, np.array(rows), soft=False)
    for x, d, tall, r, tip in ((-41, 10, 70, 13, -16), (36, 16, 52, 11, 15), (-22, 30, 38, 9, -8), (52, -6, 86, 13, 19)):
        b = np.arange(6) * TAU / 6
        st.ring("body", facet_paint(st, "abyss ocean sky cyan ice", x), np.array([np.stack((x + tip * f + np.cos(b) * r * q, np.full(6, tall * f), d + np.sin(b) * r * q), 1)
                                                                                 for f, q in ((0, .8), (.2, 1), (.75, .85), (1, .08))]), soft=False)
    a = np.arange(8) * TAU / 8 + np.pi / 8
    out = lambda k: np.stack((np.sign(np.cos(a)) * abs(np.cos(a)) ** .6 * 31 * k, 95 + np.sign(np.sin(a)) * abs(np.sin(a)) ** .6 * 56 * k), 1)
    rows = [np.column_stack((out(k), np.full(8, d))) for k, d in ((1.16, 22), (1.13, 33.5), (1.02, 34.5), (.99, 31.5))]
    st.ring("body", lambda x, z, d: st.tone("sky cyan ice white", 1.8 + np.sin(np.arctan2(z - 95, x) * 4), x, z), np.array(rows), caps=False, soft=False)
    return st


THINGS = {"book_grimoire": lambda: book("grimoire"), "book_school": lambda: book("school"), "book_ada": lambda: book("ada"),
          "candle": candle, "lantern": lantern, "mug": mug, "bowl": bowl, "target": target, "dummy": dummy,
          "wheel": lambda: wheel("wheel"), "wheel16": lambda: wheel("wheel16", 16), "practice_stone": practice_stone, "flag_pole": flag_pole,
          "boat": boat, "pole": pole, "door": door, "door_frame": door_frame, "gate": gate, "shutter": shutter, "shard": shard, "crystal": crystal}


def build_all(folder: Path, only=None):
    """Vyrobí rekvizity; co je novější než zdroje, nechá být."""
    folder.mkdir(parents=True, exist_ok=True)
    newest = max(p.stat().st_mtime for p in (Path(__file__), Path(cs.__file__), HERE / "people_sculpt.py"))
    fresh = lambda name: not only and (folder / f"{name}.json").exists() and (folder / f"{name}.json").stat().st_mtime > newest
    for name, art in (("sheet", sheet_art), ("flag", flag_art)):
        if (not only or name in only) and not fresh(name):
            art(name, folder)
    for name, make in THINGS.items():
        if (only and name not in only) or fresh(name):
            continue
        item = make()
        if name.startswith("book_"):
            item.meta["art"] = pages(name[5:], folder)
        print(f"{name}: {item.store(folder)} trojúhelníků")


if __name__ == "__main__":
    build_all(Path(sys.argv[1]), sys.argv[2:])

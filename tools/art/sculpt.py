"""„Sochařský“ renderer pixel-artu pro bossy a monstra (D-124).

Postava se skládá z částí (elipsy, mnohoúhelníky, zužující se končetiny). Každá část má materiál = rampu barev
z palety (tmavá → světlá). Renderer z tvaru části odhadne objem (vzdálenost od okraje + směr okraje), nasvítí
ji zleva shora, barvy kvantuje na rampu s jemným ditheringem, mezi částmi kreslí vnitřní obrys tmavým
odstínem a kolem celé postavy černý obrys. Svítící části (oči, runy, krystaly) mají plnou barvu a rozsvítí
okolí. Výsledek používá jen barvy palety (kontrola v build_all.py).
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from palette import RGB

# rampy materiálů: tmavá → světlá (jen barvy palety)
RAMPS: dict[str, list[str]] = {
    "stone": ["night", "slate", "dusk", "ash", "mist"],
    "stone_dark": ["black", "night", "slate", "dusk", "ash"],
    "ice": ["abyss", "ocean", "sky", "cyan", "ice"],
    "fire": ["wine", "red", "orange", "amber", "yellow"],
    "magma": ["umber", "wine", "red", "orange", "amber"],
    "purple": ["night", "plum", "violet", "orchid", "pink"],
    "shadow": ["black", "night", "plum", "violet", "orchid"],
    "gold": ["umber", "bark", "rust", "gold", "yellow", "cream"],
    "steel": ["black", "navy", "denim", "ash", "mist", "white"],
    "fur": ["black", "night", "slate", "dusk", "ash"],
    "fur_warm": ["umber", "bark", "clay", "rust", "tan"],
    "leather": ["black", "umber", "bark", "clay", "rust"],
    "paper": ["bark", "rust", "tan", "peach", "cream"],
    "moss": ["forest", "moss", "leaf", "lime"],
    "bone": ["slate", "dusk", "ash", "mist", "white"],
    "slime": ["forest", "moss", "leaf", "lime", "glow"],
    "slime_blue": ["abyss", "ocean", "sky", "cyan", "ice"],
    "teal": ["abyss", "teal", "mint", "ice"],
    "flesh": ["umber", "clay", "rust", "tan", "peach"],
    "red": ["black", "wine", "red", "brick", "salmon"],
    "cloth_blue": ["black", "navy", "denim", "sky"],
    "green_skin": ["forest", "moss", "leaf", "lime"],
    "wood": ["black", "umber", "bark", "rust"],
}
# svítící barvy: [okraj, jádro]
GLOWS: dict[str, list[str]] = {
    "cyan": ["sky", "cyan", "ice"], "amber": ["orange", "amber", "yellow"], "red": ["red", "orange", "yellow"],
    "lime": ["leaf", "lime", "glow"], "pink": ["orchid", "pink", "white"], "violet": ["violet", "orchid", "pink"],
    "white": ["mist", "ice", "white"], "gold": ["gold", "yellow", "cream"], "mint": ["teal", "mint", "ice"],
}
LIGHT = np.array([-0.55, -0.83])   # světlo zleva shora
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.5


def _dist(mask: np.ndarray, limit: int = 24) -> np.ndarray:
    """Vzdálenost od okraje masky (4-okolí, chamfer), bez scipy."""
    d = np.zeros(mask.shape, dtype=np.float32)
    cur = mask.copy()
    for i in range(1, limit + 1):
        if not cur.any():
            break
        d[cur] = i
        n = cur.copy()
        n[1:, :] &= cur[:-1, :]
        n[:-1, :] &= cur[1:, :]
        n[:, 1:] &= cur[:, :-1]
        n[:, :-1] &= cur[:, 1:]
        cur = n
    return d


class Part:
    def __init__(self, mask: np.ndarray, mat: str, z: float, glow: bool, flat: float | None, rim: bool, cells: int = 0):
        self.mask, self.mat, self.z, self.glow, self.flat, self.rim, self.cells = mask, mat, z, glow, flat, rim, cells


class Rig:
    """Plátno s částmi. Souřadnice v pixelech rámečku, z = pořadí kreslení (větší = vpředu)."""

    def __init__(self, w: int, h: int, seed: int = 1, k: float = 1.0, ox: float = 0.0, oy: float = 0.0):
        self.w, self.h = w, h
        self.k, self.ox, self.oy = k, ox, oy     ## měřítko: kreslicí kód počítá v souřadnicích 128 px
        self.parts: list[Part] = []
        self.details: list[tuple] = []
        self.sparks: list[tuple] = []
        self.rng = random.Random(seed)

    # ------------------------------------------------------------------ tvary
    def X(self, x):
        return x * self.k + self.ox

    def Y(self, y):
        return y * self.k + self.oy

    def R(self, r):
        return max(0.5, r * self.k)

    def _pts(self, pts):
        return [(self.X(x), self.Y(y)) for x, y in pts]

    def _mask(self, draw_fn) -> np.ndarray:
        im = Image.new("L", (self.w, self.h), 0)
        draw_fn(ImageDraw.Draw(im))
        return np.array(im) > 127

    def _add(self, mask, mat, z, glow=False, flat=None, rim=True, cells=0):
        if mask.any():
            self.parts.append(Part(mask, mat, z, glow, flat, rim, cells))
        return mask

    def rock(self, mask_fn_result, cells: int):
        """Poslední přidanou část rozdělí na kamenné desky (fazetové stínování, spáry mezi deskami)."""
        if self.parts:
            self.parts[-1].cells = cells
        return mask_fn_result

    def ellipse(self, cx, cy, rx, ry, mat, z=0.0, rot=0.0, glow=False, flat=None, cells=0):
        if self.k != 1.0 or self.ox or self.oy:
            cx, cy, rx, ry = self.X(cx), self.Y(cy), self.R(rx), self.R(ry)
            k0 = (self.k, self.ox, self.oy)
            self.k, self.ox, self.oy = 1.0, 0.0, 0.0
            try:
                return self.ellipse(cx, cy, rx, ry, mat, z, rot, glow, flat, cells)
            finally:
                self.k, self.ox, self.oy = k0
        if rot == 0.0:
            return self._add(self._mask(lambda d: d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)), mat, z, glow, flat, cells=cells)
        pts = []
        for i in range(32):
            a = TAU * i / 32
            x, y = math.cos(a) * rx, math.sin(a) * ry
            pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
        return self.poly(pts, mat, z, glow, flat, cells=cells)

    def poly(self, pts, mat, z=0.0, glow=False, flat=None, cells=0):
        pts = self._pts(pts)
        return self._add(self._mask(lambda d: d.polygon([(float(x), float(y)) for x, y in pts], fill=255)), mat, z, glow, flat, cells=cells)

    def rect(self, x0, y0, x1, y1, mat, z=0.0, glow=False, flat=None, cells=0):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], mat, z, glow, flat, cells=cells)

    def limb(self, x0, y0, x1, y1, r0, r1, mat, z=0.0, glow=False, flat=None, cells=0):
        """Zužující se končetina (kapsle) z (x0,y0) o poloměru r0 do (x1,y1) o poloměru r1."""
        x0, y0, x1, y1, r0, r1 = self.X(x0), self.Y(y0), self.X(x1), self.Y(y1), self.R(r0), self.R(r1)
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        pts = [(x0 + nx * r0, y0 + ny * r0), (x1 + nx * r1, y1 + ny * r1), (x1 - nx * r1, y1 - ny * r1), (x0 - nx * r0, y0 - ny * r0)]

        def fn(d):
            d.polygon(pts, fill=255)
            d.ellipse([x0 - r0, y0 - r0, x0 + r0, y0 + r0], fill=255)
            d.ellipse([x1 - r1, y1 - r1, x1 + r1, y1 + r1], fill=255)
        return self._add(self._mask(fn), mat, z, glow, flat, cells=cells)

    def blob(self, pts_r, mat, z=0.0, glow=False, flat=None, cells=0):
        """Sjednocení kruhů [(x, y, r)] – svaly, oblé tvary, slizové tělo."""
        pts_r = [(self.X(x), self.Y(y), self.R(r)) for x, y, r in pts_r]
        def fn(d):
            for x, y, r in pts_r:
                d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return self._add(self._mask(fn), mat, z, glow, flat, cells=cells)

    # ------------------------------------------------------------------ detaily po nasvícení
    def crack(self, pts, depth=2, z=None):
        """Prasklina/rýha: ztmaví podklad o `depth` stupňů rampy (jen uvnitř postavy)."""
        self.details.append(("crack", self._pts(pts), depth, z))

    def line(self, pts, color, width=1):
        """Čára přesnou barvou palety (nápisy, struny, řetězy) – kreslí se přes vše."""
        self.details.append(("line", self._pts(pts), color, width))

    def dot(self, x, y, color):
        self.details.append(("dot", self.X(x), self.Y(y), color))

    def spark(self, x, y, glow, size=1):
        """Svítící jiskra kolem postavy (nabíjení, aura) – mimo siluetu, bez obrysu."""
        self.sparks.append((self.X(x), self.Y(y), glow, size if self.k >= 0.75 else min(size, 2)))

    def _facets(self, p, m, s, d, dmax):
        """Voronoiovy desky: každá deska má jeden odstín podle „koule“ části (střed = těžiště masky)."""
        ys, xs = np.nonzero(m)
        cy, cx = ys.mean(), xs.mean()
        ry = max(4.0, (ys.max() - ys.min()) / 2)
        rx = max(4.0, (xs.max() - xs.min()) / 2)
        rng = random.Random(len(xs) * 7 + p.cells)
        pick = [rng.randrange(len(xs)) for _ in range(p.cells)]
        sx = np.array([xs[i] for i in pick], dtype=np.float32)
        sy = np.array([ys[i] for i in pick], dtype=np.float32)
        h, w = m.shape
        yy, xx = np.mgrid[0:h, 0:w]
        best = np.full((h, w), 1e9, dtype=np.float32)
        lab = np.full((h, w), -1, dtype=np.int32)
        for i in range(len(sx)):
            dd = (xx - sx[i]) ** 2 * 1.0 + (yy - sy[i]) ** 2 * 1.4
            sel = dd < best
            best[sel] = dd[sel]
            lab[sel] = i
        lab[~m] = -1
        out = s.copy()
        for i in range(len(sx)):
            sel = lab == i
            if not sel.any():
                continue
            ccx, ccy = xx[sel].mean(), yy[sel].mean()
            nx, ny = (ccx - cx) / rx, (ccy - cy) / ry
            lam = nx * LIGHT[0] + ny * LIGHT[1]
            jitter = (rng.random() - 0.5) * 0.08
            out[sel] = 0.5 + 0.26 * lam + jitter + 0.7 * (s[sel] - 0.5)
        right = np.zeros_like(m)
        right[:, :-1] = lab[:, :-1] != lab[:, 1:]
        down = np.zeros_like(m)
        down[:-1, :] = lab[:-1, :] != lab[1:, :]
        self._seams = (right | down) & m & (d > 1)
        up = np.zeros_like(m)
        up[1:, :] = self._seams[:-1, :]
        left = np.zeros_like(m)
        left[:, 1:] = self._seams[:, :-1]
        self._lit_edge = (up | left) & m
        return out

    # ------------------------------------------------------------------ render
    def render(self, outline: str = "black") -> Image.Image:
        h, w = self.h, self.w
        mats = sorted({p.mat for p in self.parts})
        col = np.zeros((h, w, 3), dtype=np.uint8)
        alpha = np.zeros((h, w), dtype=bool)
        owner = np.full((h, w), -1, dtype=np.int32)
        shade_idx = np.zeros((h, w), dtype=np.int32)
        ramp_of = np.full((h, w), -1, dtype=np.int32)
        ramp_list: list[list[str]] = []
        yy, xx = np.mgrid[0:h, 0:w]
        order = sorted(range(len(self.parts)), key=lambda i: self.parts[i].z)
        for pi in order:
            p = self.parts[pi]
            ramp = GLOWS[p.mat] if p.glow else RAMPS[p.mat]
            ramp_list.append(ramp)
            rid = len(ramp_list) - 1
            m = p.mask
            n = len(ramp)
            if p.glow:
                d = _dist(m, 4)
                idx = np.where(d >= 2, n - 1, n - 2)
            else:
                d = _dist(m)
                dmax = max(1.0, float(d.max()))
                gx = np.zeros_like(d)
                gy = np.zeros_like(d)
                gx[:, 1:-1] = d[:, 2:] - d[:, :-2]
                gy[1:-1, :] = d[2:, :] - d[:-2, :]
                gl = np.hypot(gx, gy) + 1e-6
                nx, ny = -gx / gl, -gy / gl           # normála ven z tvaru
                lam = nx * LIGHT[0] + ny * LIGHT[1]   # -1..1
                depth = np.clip(d / (dmax * 0.75), 0, 1)
                ys = yy[m]
                top, bot = ys.min(), ys.max()
                vert = np.zeros_like(d)
                vert[m] = (yy[m] - top) / max(1, bot - top)
                s = 0.5 + 0.42 * lam * (1 - depth) + 0.12 * depth - 0.22 * (vert - 0.4)
                if p.flat is not None:
                    s = s * 0.4 + p.flat * 0.6
                s = s + BAYER[yy % 4, xx % 4] * (0.55 / n)
                if p.cells:
                    s = self._facets(p, m, s, d, dmax)
                idx = np.clip(np.round(s * (n - 1)).astype(np.int32), 0, n - 1)
                if p.cells:
                    idx = np.where(self._seams, np.maximum(0, idx - 2), idx)
                    idx = np.where(self._lit_edge & ~self._seams, np.minimum(n - 1, idx + 1), idx)
                # odlesk na horním levém okraji, tvrdý stín dole vpravo
                edge = (d == 1) & m
                idx = np.where(edge & (lam > 0.55), n - 1, idx)
                idx = np.where(edge & (lam < -0.5), np.maximum(0, idx - 1), idx)
            # vnitřní obrys: hranice této části proti části za ní
            behind = alpha & m
            border = np.zeros_like(m)
            inner = m.copy()
            inner[1:, :] &= m[:-1, :]
            inner[:-1, :] &= m[1:, :]
            inner[:, 1:] &= m[:, :-1]
            inner[:, :-1] &= m[:, 1:]
            border = m & ~inner
            # obrys jen tam, kde za ní už něco je (jinak udělá obrys celé postavy černý)
            touch = np.zeros_like(m)
            touch[1:, :] |= alpha[:-1, :] & ~m[:-1, :]
            touch[:-1, :] |= alpha[1:, :] & ~m[1:, :]
            touch[:, 1:] |= alpha[:, :-1] & ~m[:, :-1]
            touch[:, :-1] |= alpha[:, 1:] & ~m[:, 1:]
            if not p.glow:
                idx = np.where(border & touch, 0, idx)
            shade_idx[m] = idx[m]
            ramp_of[m] = rid
            owner[m] = pi
            alpha |= m
        # svítící části rozsvítí sousední pixely postavy (měkká záře ditheringem)
        for pi in order:
            p = self.parts[pi]
            if not p.glow:
                continue
            m = p.mask
            grown = m.copy()
            for _ in range(2):
                g = grown.copy()
                g[1:, :] |= grown[:-1, :]
                g[:-1, :] |= grown[1:, :]
                g[:, 1:] |= grown[:, :-1]
                g[:, :-1] |= grown[:, 1:]
                grown = g
            halo = grown & ~m & alpha & ((xx + yy) % 2 == 0)
            for y, x in zip(*np.nonzero(halo)):
                r = ramp_of[y, x]
                if r >= 0 and r < len(ramp_list) and ramp_list[r] not in GLOWS.values():
                    shade_idx[y, x] = min(len(ramp_list[r]) - 1, shade_idx[y, x] + 1)
        # barvy
        for rid, ramp in enumerate(ramp_list):
            sel = ramp_of == rid
            if not sel.any():
                continue
            table = np.array([RGB[nm] for nm in ramp], dtype=np.uint8)
            col[sel] = table[np.clip(shade_idx[sel], 0, len(ramp) - 1)]
        img = np.zeros((h, w, 4), dtype=np.uint8)
        img[..., :3] = col
        img[..., 3] = np.where(alpha, 255, 0)
        out = Image.fromarray(img, "RGBA").copy()
        # detaily
        draw = ImageDraw.Draw(out)
        px = out.load()
        for det in self.details:
            if det[0] == "crack":
                _, pts, depth, _z = det
                tmp = Image.new("L", (w, h), 0)
                ImageDraw.Draw(tmp).line([(float(x), float(y)) for x, y in pts], fill=255, width=1)
                for y, x in zip(*np.nonzero(np.array(tmp) > 127)):
                    if alpha[y, x] and ramp_of[y, x] >= 0:
                        ramp = ramp_list[ramp_of[y, x]]
                        k = max(0, shade_idx[y, x] - depth)
                        px[int(x), int(y)] = (*RGB[ramp[k]], 255)
                        # světlá hrana praskliny pod ní
                        if y + 1 < h and alpha[y + 1, x] and ramp_of[y + 1, x] >= 0 and tmp.getpixel((int(x), int(y) + 1)) == 0:
                            r2 = ramp_list[ramp_of[y + 1, x]]
                            px[int(x), int(y) + 1] = (*RGB[r2[min(len(r2) - 1, shade_idx[y + 1, x] + 1)]], 255)
            elif det[0] == "line":
                _, pts, color, width = det
                draw.line([(float(x), float(y)) for x, y in pts], fill=(*RGB[color], 255), width=width)
            elif det[0] == "dot":
                _, x, y, color = det
                if 0 <= x < w and 0 <= y < h:
                    px[int(x), int(y)] = (*RGB[color], 255)
        out = _outline(out, outline)
        # jiskry mimo siluetu
        px = out.load()
        for x, y, g, size in self.sparks:
            ramp = GLOWS[g]
            x, y = int(round(x)), int(round(y))
            pts = [(0, 0)] if size <= 1 else [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
            if size >= 3:
                pts += [(2, 0), (-2, 0), (0, 2), (0, -2)]
            for dx, dy in pts:
                X, Y = x + dx, y + dy
                if 0 <= X < w and 0 <= Y < h:
                    core = dx == 0 and dy == 0
                    px[X, Y] = (*RGB[ramp[-1] if core else ramp[1]], 255)
        return out


TAU = math.tau


def _outline(img: Image.Image, color: str) -> Image.Image:
    a = np.array(img)
    m = a[..., 3] > 0
    ring = np.zeros_like(m)
    ring[1:, :] |= m[:-1, :]
    ring[:-1, :] |= m[1:, :]
    ring[:, 1:] |= m[:, :-1]
    ring[:, :-1] |= m[:, 1:]
    ring &= ~m
    a[ring, :3] = RGB[color]
    a[ring, 3] = 255
    return Image.fromarray(a, "RGBA").copy()


# ---------------------------------------------------------------------- pomocné animace
def flash(img: Image.Image, color: str = "white") -> Image.Image:
    """Bílý záblesk zásahu (silueta jednou barvou, obrys zůstane)."""
    a = np.array(img)
    m = a[..., 3] > 0
    black = np.all(a[..., :3] == RGB["black"], axis=-1)
    a[m & ~black, :3] = RGB[color]
    return Image.fromarray(a, "RGBA").copy()


def tint_hurt(img: Image.Image) -> Image.Image:
    """Zčervenání zásahu: každá barva → nejbližší z červené rampy podle jasu."""
    ramp = ["black", "wine", "red", "salmon", "peach"]
    a = np.array(img).astype(np.int32)
    m = a[..., 3] > 0
    lum = (a[..., 0] * 3 + a[..., 1] * 6 + a[..., 2]) / 10.0
    k = np.clip((lum / 255.0 * (len(ramp) - 0.01)).astype(np.int32), 0, len(ramp) - 1)
    out = a.copy()
    for i, nm in enumerate(ramp):
        sel = m & (k == i)
        out[sel, :3] = RGB[nm]
    return Image.fromarray(out.astype(np.uint8), "RGBA").copy()


def dissolve(img: Image.Image, t: float, ember: str = "amber", seed: int = 7, rise: int = 0) -> Image.Image:
    """Rozpad smrti: pixely mizí podle šumu odspodu nahoru i náhodně, hrana hoří barvou `ember`."""
    a = np.array(img)
    h, w = a.shape[:2]
    rng = np.random.default_rng(seed)
    noise = rng.random((h, w))
    yy = np.mgrid[0:h, 0:w][0] / h
    thr = noise * 0.6 + (1 - yy) * 0.4      # shora mizí dřív (popel stoupá)
    m = a[..., 3] > 0
    gone = m & (thr < t)
    edge = m & ~gone & (thr < t + 0.08)
    ramp = GLOWS[ember]
    a[edge, :3] = RGB[ramp[1]]
    a[gone, 3] = 0
    out = Image.fromarray(a, "RGBA").copy()
    # popel/jiskry stoupají
    px = out.load()
    for y, x in zip(*np.nonzero(gone)):
        if rng.random() < 0.05:
            ny = int(y - rise - rng.integers(0, 6))
            if 0 <= ny < h:
                px[int(x), ny] = (*RGB[ramp[2] if rng.random() < 0.3 else ramp[0]], 255)
    return out


def shift(img: Image.Image, dx: int, dy: int) -> Image.Image:
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(img, (0, 0), (max(0, -dx), max(0, -dy)))
    res = Image.new("RGBA", img.size, (0, 0, 0, 0))
    res.alpha_composite(img, (max(0, dx), max(0, dy)), (max(0, -dx), max(0, -dy)))
    return res


def aura(img: Image.Image, glow: str, k: int, width: int = 3, density: int = 3) -> Image.Image:
    """Energetická aura kolem siluety (nabíjení): přerušovaný svítící lem, posouvá se se snímkem k."""
    a = np.array(img)
    m = a[..., 3] > 0
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w]
    grown = m.copy()
    rings = []
    for _ in range(width):
        g = grown.copy()
        g[1:, :] |= grown[:-1, :]
        g[:-1, :] |= grown[1:, :]
        g[:, 1:] |= grown[:, :-1]
        g[:, :-1] |= grown[:, 1:]
        rings.append(g & ~grown)
        grown = g
    ramp = GLOWS[glow]
    for i, ring in enumerate(rings):
        pat = ((xx + yy * 2 + k * 2 + i) % density) == 0 if i else ((yy + k) % 2 == 0) | ((xx + k) % 3 == 0)
        sel = ring & pat & (yy < h - 3)
        a[sel, :3] = RGB[ramp[min(len(ramp) - 1, 2 - min(i, 2))]] if i == 0 else RGB[ramp[max(0, 1 - i + 1)]]
        a[sel, 3] = 255
    return Image.fromarray(a, "RGBA").copy()

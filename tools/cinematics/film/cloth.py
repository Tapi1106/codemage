"""Hladká látka nad řídkou mřížkou hábitu loutky (Actor._skirt: 5 prstenců po 12 bodech).

Loutka počítá jen hrubou mřížku, která drží nohy uvnitř. Sochaný hábit na ní leží jako hladká plocha: poloha každého
vrcholu je pevná kombinace bodů mřížky plus posun po normále (sklady). Čistý numpy, aby stejný předpis použila dílna
(people_sculpt.py, klidová póza a kresba) i Blender (film/people.py, každý snímek).
"""
import numpy as np

COLS, RINGS = 12, np.array((0.0, 0.2, 0.5, 0.78, 1.0))
#: Sloupce po obvodu: 0–4 zepředu zleva doprava (z pohledu diváka), 5 bok, 6–10 vzadu, 11 druhý bok.
SX = np.array((-1, -.5, 0, .5, 1, 1, 1, .5, 0, -.5, -1, -1), float)
SY = np.array((-1, -1, -1, -1, -1, 0, 1, 1, 1, 1, 1, 0), float)
CORNERS = (0, 4, 6, 10)


def rounding(waist=(.84, .86)):
    """60 × 60: hranatý průřez mřížky na oválný (rohy k ose, boky ven) a užší pas pod opaskem."""
    out = np.zeros((60, 60))
    for r in range(5):
        for c in range(COLS):
            k = np.full(COLS, 1/COLS)
            scale = .80 if c in CORNERS else (.95 if c in (1, 3, 7, 9) else 1.05)
            if r == 0:
                scale *= .5*sum(waist)
            row = (1-scale)*k
            row[c] += scale
            out[r*COLS+c, r*COLS:(r+1)*COLS] = row
    return out


def _around(u):
    """Periodická kubika po obvodu (hodnota, derivace): mezi interpolací a B-spline, rohy se zaoblí."""
    i = np.floor(u).astype(int)
    t = (u-i)[:, None]
    one = np.ones_like(t)
    p = np.concatenate((one, t, t*t, t**3), 1)
    dp = np.concatenate((0*one, one, 2*t, 3*t*t), 1)
    cr = .5*np.array(((0, 2, 0, 0), (-1, 0, 1, 0), (2, -5, 4, -1), (-1, 3, -3, 1)))
    bs = np.array(((1, 4, 1, 0), (-3, 0, 3, 0), (3, -6, 3, 0), (-1, 3, -3, 1)))/6
    m = .3*cr+.7*bs
    w, d = np.zeros((len(u), COLS)), np.zeros((len(u), COLS))
    for k in range(4):
        at = (np.arange(len(u)), (i-1+k) % COLS)
        w[at] += (p@m)[:, k]
        d[at] += (dp@m)[:, k]
    return w, d


def _down(s):
    """Hermitova kubika prstenci shora dolů (hodnota, derivace podle s)."""
    n = len(RINGS)
    slope = np.zeros((n, n))
    for i in range(n):
        a, b = max(0, i-1), min(n-1, i+1)
        slope[i, b] += 1/(RINGS[b]-RINGS[a])
        slope[i, a] -= 1/(RINGS[b]-RINGS[a])
    i = np.clip(np.searchsorted(RINGS, s, side="right")-1, 0, n-2)
    h = (RINGS[i+1]-RINGS[i])[:, None]
    t = (s[:, None]-RINGS[i][:, None])/h
    eye = np.eye(n)
    w = ((2*t**3-3*t*t+1)*eye[i] + (t**3-2*t*t+t)*h*slope[i] + (3*t*t-2*t**3)*eye[i+1] + (t**3-t*t)*h*slope[i+1])
    d = ((6*t*t-6*t)/h*eye[i] + (3*t*t-4*t+1)*slope[i] + (6*t-6*t*t)/h*eye[i+1] + (3*t*t-2*t)*slope[i+1])
    return w, d


class Drape:
    """Vrcholy látky na místech (u po obvodu 0..12, s shora dolů 0..1) s posunem out po normále ven."""

    def __init__(self, u, s, out):
        a, da = _around(np.asarray(u, float))
        b, db = _down(np.asarray(s, float))
        turn = rounding()
        join = lambda q, r: ((r[:, :, None]*q[:, None, :]).reshape(len(q), -1)@turn).astype(np.float32)
        self.at, self.du, self.ds = join(a, b), join(da, b), join(a, db)
        self.out = np.asarray(out, np.float32)[:, None]
        self.rest = None

    def shape(self, net, relax=True):
        """Mřížka 60 × 3 → vrcholy. Napnutá látka (kolenem, krokem) sklady vyhladí, povolená je prohloubí."""
        net = np.asarray(net, np.float32)
        along = self.du@net
        normal = np.cross(self.ds@net, along)
        normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-6)
        length = np.linalg.norm(along, axis=1, keepdims=True)
        if self.rest is None:
            self.rest = np.maximum(length, 1e-3)
        fold = np.clip(1.7-.7*length/self.rest, .35, 1.25) if relax else 1
        self.normal = normal
        return self.at@net + normal*self.out*fold

    def over(self, points, legs):
        """Krátká suknice leží na stehnech: vrchol uvnitř nohy (nebo pod ní) vyjede po normále na její povrch.
        legs = (kyčel, koleno, poloměr u kyčle, u kolene); mřížka se drží průměru obou nohou, jedno zvednuté koleno by jí prošlo."""
        for hip, knee, thick, thin in legs:
            axis = knee-hip
            t = np.clip((points-hip)@axis/(axis@axis), 0, 1)[:, None]
            w = points-hip-t*axis
            n = np.where((t > 0) & (t < 1), self.normal-(self.normal@axis)[:, None]*axis/(axis@axis), self.normal)
            a, b = (n*n).sum(1)+1e-6, (w*n).sum(1)
            c = (w*w).sum(1)-(thick+(thin-thick)*t[:, 0]+.6*self.out[:, 0])**2
            root = b*b-a*c
            k = (np.sqrt(np.maximum(root, 0))-b)/a
            points = points+self.normal*np.where((root > 0) & (k > 0), k*np.clip((14-k)/4, 0, 1), 0)[:, None]
        return points


def rest_net(dims, belly, hip, hem):
    """Mřížka stojící loutky v jednotkách návrhu (x k ruce a, y dozadu, z nahoru)."""
    lerp = lambda a, b, t: a+(b-a)*t
    (tw, td), (bw, bd) = dims["skirt_top"], dims["skirt_bottom"]
    rows = []
    for k, s in enumerate(RINGS):
        w, d = lerp(tw/2+.35, bw/2, s**.8), lerp(td/2+.35, bd/2, s**.8)
        z = belly+2.2 if k == 0 else lerp(hip, hem, s)
        rows.append(np.stack((SX*w, SY*d, np.full(COLS, z)), 1))
    return np.concatenate(rows)

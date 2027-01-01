"""Dílna filmových tvorů. Souřadnice (x doprava, y dolů, d k divákovi) jsou v pixelech předlohy.

Clay spojuje anatomické objemy v jedno pole vzdáleností. Surface nets položí do každé
protnuté buňky jediný vrchol a zachová spojitost povrchu při ohybu. Pro řízené hrany,
šupiny, záhyby a dutiny je tu loft z profilů. Oba postupy zapisují společnou síť,
váhy v klidové póze a atlas s kresbou vzorkovanou na povrchu před deformací.
"""
from __future__ import annotations

import json
from itertools import product

import numpy as np
from PIL import Image

from palette import RGB

DITHER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) - 7.5) / 16
PALETTE = np.array(list(RGB.values()), np.uint8)
INK = {name: i for i, name in enumerate(RGB)}
CLEAR = INK["clear"] = 255                # vynechaný pixel: díra v látce, roztřepený lem, okénko blány


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-8)


def smooth(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def tone(colors, level, u, v, amount=.52):
    """Uspořádaný rastr v prostoru modelu. Vrací indexy, nikdy mezibarvy."""
    ramp = np.array([INK[k] for k in colors.split()])
    z = level + amount * DITHER[np.floor(u * 4).astype(int) % 4, np.floor(v * 4).astype(int) % 4]
    return ramp[np.clip(np.floor(z + .5).astype(int), 0, len(ramp) - 1)]


def frayed(amount, u, v, grain=1.3):
    """Kde látka chybí (0 celá, 1 nic): po hrubých pixelech, takže se okraj rozpadá do kostiček."""
    return amount > .5 + DITHER[np.floor(u*grain).astype(int) % 4, np.floor(v*grain).astype(int) % 4] + 1e-6


def mix(a, b, t):
    return {a: 1 - t, b: t}


def bind(keys, v):
    """Lineární přechody mezi popsanými kostmi podél profilu (i opakované kosti)."""
    out = {}
    for i, (pos, name) in enumerate(keys):
        left = 1 if not i else smooth(keys[i-1][0], pos, v)
        right = 1 if i+1 == len(keys) else smooth(keys[i+1][0], pos, v)
        out[name] = out.get(name, 0) + left * right
    return out


def spline(knots, count):
    """Hladká křivka (Catmull–Rom) kontrolními body, vzorky rovnoměrně podle délky. Sloupce smí nést i poloměr."""
    k = np.asarray(knots, float)
    k = np.concatenate((2*k[:1] - k[1:2], k, 2*k[-1:] - k[-2:-1]))
    a, b, c, d = (k[i:len(k)-3+i, None] for i in range(4))
    u = np.linspace(0, 1, 24, endpoint=False)[None, :, None]
    fine = .5*(2*b + (c-a)*u + (2*a-5*b+4*c-d)*u*u + (3*b-a-3*c+d)*u**3)
    fine = np.concatenate((fine.reshape(-1, k.shape[1]), k[-2:-1]))
    run = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(fine[:, :3], axis=0), axis=1))))
    at = np.linspace(0, run[-1], count)
    return np.stack([np.interp(at, run, column) for column in fine.T], axis=1)


class Path:
    """Osa trubicového těla (krk, ocas, závit): řádky (x, y, d, poloměr). `side` je směr do boku; s ním je dané, kde
    má tělo břicho (`belly`): kolmo na osu i na bok. Průmět bodu dá délku podél osy, vzdálenost a úhel od břicha."""

    def __init__(self, rows, side=None, belly=None):
        rows = np.asarray(rows, float)
        self.p, self.r = rows[:, :3], rows[:, 3]
        self.run = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))))
        self.length = self.run[-1]
        self.tangent = unit(np.gradient(self.p, axis=0))
        if belly is None:
            belly = np.cross(self.tangent, np.array(side, float))
        else:
            belly = np.broadcast_to(np.array(belly, float), self.p.shape)
        belly = belly - self.tangent*(belly*self.tangent).sum(1, keepdims=True)
        self.belly = unit(belly)
        self.side = np.cross(self.tangent, self.belly)

    def at(self, s, angle=0., out=1.):
        """Bod na povrchu: délka po ose, úhel od břicha (stupně, + k boku `side`), násobek poloměru. Vrací i normálu."""
        pick = lambda a: np.array([np.interp(s, self.run, c) for c in np.atleast_2d(a.T)]).squeeze()
        co, si = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        normal = unit(pick(self.belly)*co + pick(self.side)*si)
        return pick(self.p) + normal*pick(self.r)*out, normal, unit(pick(self.tangent)), float(pick(self.r))

    def project(self, x, y, d, frame=False):
        best, along, seg = None, 0., 0
        for i in range(len(self.p)-1):
            a, ab = self.p[i], self.p[i+1]-self.p[i]
            rx, ry, rz = x-a[0], y-a[1], d-a[2]
            t = np.clip((rx*ab[0] + ry*ab[1] + rz*ab[2]) / (ab@ab), 0, 1)
            away = np.sqrt((rx-t*ab[0])**2 + (ry-t*ab[1])**2 + (rz-t*ab[2])**2)
            value = away - (self.r[i] + t*(self.r[i+1]-self.r[i]))
            s = self.run[i] + t*(self.run[i+1]-self.run[i])
            if best is None:
                best, along, seg = value, s, np.zeros(np.shape(value), int)
            else:
                near = value < best
                best, along, seg = np.where(near, value, best), np.where(near, s, along), np.where(near, i, seg)
        if not frame:
            return best, along
        t = (along-self.run[seg]) / (self.run[seg+1]-self.run[seg])
        pick = lambda a: a[seg] + t[..., None]*(a[seg+1]-a[seg])
        off = np.stack((x, y, d), axis=-1) - pick(self.p)
        angle = np.arctan2((off*pick(self.side)).sum(-1), (off*pick(self.belly)).sum(-1))
        return best, along, angle, np.interp(along, self.run, self.r)


def scales(along, across, size=3.2):
    """Šupiny v řadách jako střešní tašky: +1 na hřbetu šupiny, −1 v tmavé spáře pod jejím okrajem."""
    v = along/size
    row = np.floor(v)
    u = across/(size*1.25) + .5*(row % 2)
    a, b = (u % 1)*2-1, v % 1
    edge = b - (.18+.55*a*a)
    return np.where(abs(edge) < .13, -1., np.where((edge > .13) & (edge < .42), .5, 0.))


class Clay:
    """Hladké sjednocení elipsoidů a trubic. Stejná funkce smísí i váhy kostí na rozhraní hmot."""

    def __init__(self):
        self.forms = []

    def mass(self, bone, center, radii, blend=4, angle=0):
        self.forms.append((bone, np.array(center), radii, blend, np.radians(angle)))

    def tube(self, bone, path, blend=3):
        """Trubice podél osy. bone = jméno, váhy, nebo funkce (délka po ose, x, y, d) → váhy."""
        reach = path.r.max()
        center = (path.p.min(0) + path.p.max(0))/2
        half = np.ptp(path.p, axis=0)/2 + reach
        self.forms.append((bone, center, half, blend, path))

    def cut(self, distance, blend=1):
        """Vyříznutí (tlama, rovná spodní plocha): distance(x, y, d) < 0 je odebraný prostor."""
        self.forms.append((None, None, None, blend, distance))

    def field(self, x, y, d, weights=None):
        value = 1e4
        for bone, center, size, radius, shape in self.forms:
            if bone is None:
                inside = -shape(x, y, d)
                t = np.clip(.5 + .5*(inside-value)/radius, 0, 1)
                value = value + (inside-value)*t + radius*t*(1-t)
                continue
            if isinstance(shape, Path):
                distance, along = shape.project(x, y, d)
                if weights is not None and callable(bone):
                    bone = bone(along, x, y, d)
            else:
                a, b, c = size
                dx, dy, dz = x - center[0], y - center[1], d - center[2]
                co, si = np.cos(shape), np.sin(shape)
                q = ((co*dx + si*dy)/a)**2 + ((co*dy - si*dx)/b)**2 + (dz/c)**2
                distance = (np.sqrt(q) - 1) * min(a, b, c)
            t = np.clip(.5 + .5 * (value - distance) / radius, 0, 1)
            value = value + (distance-value)*t - radius*t*(1-t)
            if weights is not None:
                for key in weights:
                    weights[key] *= 1-t
                for name, w in ({bone: 1} if isinstance(bone, str) else bone).items():
                    weights[name] = weights.get(name, 0) + w*t
        return value

    def normal(self, points, e=.6):
        """Směr ven z hmoty."""
        axes = np.eye(3)*e
        return unit(np.stack([self.field(*(points+a).T) - self.field(*(points-a).T) for a in axes], axis=-1))

    def land(self, points, out=0.):
        """Posadí body na povrch (out = o kolik nad něj)."""
        points = np.array(points, float)
        for _ in range(5):
            points -= self.normal(points)*(self.field(*points.T) - out)[:, None]
        return points

    def relief(self, reach=4., step=2.):
        """Funkce (x, y, d) → prohlubeň (−1) až hřbet (+1): kresba podle ní ztmaví rýhy mezi svaly a zesvětlí jejich vrchol."""
        low = np.min([c-np.max(r)-8 for b, c, r, *_ in self.forms if b is not None], axis=0)
        high = np.max([c+np.max(r)+8 for b, c, r, *_ in self.forms if b is not None], axis=0)
        axes = [np.arange(a, b+step, step) for a, b in zip(low, high)]
        shape = tuple(len(a) for a in axes)
        value = self.field(*np.ix_(*axes))
        for axis in range(3):                                          # rozmazané pole minus pole = křivost
            n = max(1, round(reach/step))
            pad = np.pad(value, [(n, n) if i == axis else (0, 0) for i in range(3)], mode="edge")
            value = sum(np.take(pad, np.arange(shape[axis])+k, axis=axis) for k in range(2*n+1))/(2*n+1)
        value = value - self.field(*np.ix_(*axes))

        def at(x, y, d):
            index, part = [], []
            for v, a in zip((x, y, d), axes):
                f = np.clip((v-a[0])/step, 0, len(a)-1.001)
                index.append(f.astype(int)), part.append(f % 1)
            total = 0.
            for corner in product((0, 1), repeat=3):
                w = np.prod([p if c else 1-p for p, c in zip(part, corner)], axis=0)
                total = total + w*value[tuple(i+c for i, c in zip(index, corner))]
            return np.clip(total/(.32*reach), -1, 1)
        return at

    def weights(self, point):
        """Váhy kostí povrchu v bodě: štítek nebo trn se pak hýbe přesně s kůží pod sebou."""
        found = {}
        self.field(*np.array(point, float)[:, None], found)
        found = {bone: float(np.squeeze(w)) for bone, w in found.items() if np.squeeze(w) > .01}
        return {bone: w/sum(found.values()) for bone, w in found.items()}

    def sculpt(self, model, paint, step=1.6):
        bounds = np.array([[center - (r if isinstance(shape, Path) else max(r)) - k, center + (r if isinstance(shape, Path) else max(r)) + k]
                           for bone, center, r, k, shape in self.forms if bone is not None])
        origin, high = bounds[:, 0].min(0), bounds[:, 1].max(0)
        axes = [np.arange(a, b+step, step, dtype=np.float32) for a, b in zip(origin, high)]
        field = self.field(*np.ix_(*axes))
        shape = np.array(field.shape) - 1
        corners = np.array(list(product(range(2), repeat=3)))
        signs = field < 0
        cut = np.zeros(shape, bool)
        for corner in corners[1:]:
            cut |= signs[tuple(slice(i, i+n) for i, n in zip(corner, shape))] != signs[:-1, :-1, :-1]
        cells = np.argwhere(cut)
        index = np.full(shape, -1, np.int32)
        index[tuple(cells.T)] = np.arange(len(cells))
        offsets = np.zeros_like(cells, float)
        counts = np.zeros((len(cells), 1))
        faces = []
        for axis in range(3):
            along, u, v = np.roll(np.eye(3, dtype=int), -axis, axis=0)
            for corner in corners[corners[:, axis] == 0]:
                a = field[tuple((cells+corner).T)]
                b = field[tuple((cells+corner+along).T)]
                mask = (a < 0) != (b < 0)
                offsets[mask] += corner + along * (a[mask]/(a[mask]-b[mask]))[:, None]
                counts[mask] += 1
                if not corner.any():
                    # Osy předlohy jsou levotočivé, Blender pravotočivý.
                    loop = np.array([index[tuple((cells[mask]-k).T)] for k in (0, u, u+v, v)]).T
                    loop[a[mask] < 0] = loop[a[mask] < 0, ::-1]
                    faces.append(loop)
        points = origin + step * (cells + offsets/counts)
        quads = np.concatenate(faces)
        assert np.min(quads) >= 0
        # Vyhlazení mřížky, vybrání stínu ve vnitřních obloucích.
        edges = np.stack((quads.ravel(), np.roll(quads, 1, axis=1).ravel()))
        for factor in (.48, .36, .24):
            delta = np.zeros_like(points)
            np.add.at(delta, edges[0], points[edges[1]] - points[edges[0]])
            delta /= np.bincount(edges[0])[:, None]
            points += factor * delta
        weights = {}
        self.field(*points.T, weights)
        model.mesh(points, quads, weights, paint)
        return points


class Studio:
    def __init__(self, model):
        self.model = model
        self.names = list(model.parts)
        self.pieces = []
        self.count = 0

    def mesh(self, points, quads, weights, paint, *, smooth_faces=True):
        points = np.reshape(points, (-1, 3))
        if isinstance(weights, str):
            weights = {weights: 1}
        w = np.zeros((len(points), len(self.names)), np.float32)
        for name, value in weights.items():
            w[:, self.names.index(name)] = np.ravel(value)
        # Síť se deformuje v každém snímku. Stačí tři nejbližší kosti.
        ids = np.argsort(-w, axis=1)[:, :3]
        coeff = np.take_along_axis(w, ids, axis=1)
        assert np.allclose(w.sum(1), 1)
        coeff /= coeff.sum(1, keepdims=True)
        self.pieces.append((points, np.asarray(quads, np.int32) + self.count, ids, coeff, paint, smooth_faces))
        self.count += len(points)

    def loft(self, bone, paint, rows, *, sides=12, guide=(0, 0, 1), power=1, warp=None, soft=True, axis=None):
        """Řádky (x,y,d,poloměr podél guide,druhý poloměr). Osa automaticky sleduje křivku.
        warp(p, úhel, pořadí) může upravit prstence, bone může být funkce (p, pořadí) → váhy.
        """
        data = np.asarray(rows, float)
        center = data[:, :3]
        tangent = unit(np.gradient(center, axis=0)) if axis is None else np.broadcast_to(unit(np.array(axis)), center.shape)
        v = unit(np.cross(tangent, guide))
        assert np.all(np.linalg.norm(v, axis=1) > .99), 'guide je rovnoběžný s osou profilu'
        u = np.cross(v, tangent)
        angle = np.arange(sides) * (2*np.pi/sides)
        def curve(x):
            return np.sign(x) * abs(x)**power
        points = (center[:, None] + (u * data[:, 3:4])[:, None] * curve(np.cos(angle))[:, None]
                  + (v * data[:, 4:5])[:, None] * curve(np.sin(angle))[:, None])
        row = np.broadcast_to(np.arange(len(rows))[:, None], points.shape[:2])
        if warp:
            warp(points, angle, row)
        weights = bone(points, row) if callable(bone) else bone
        i = np.arange((len(rows)-1)*sides)
        j = i + 1 - sides * ((i+1) % sides == 0)
        # Uzavření obou čel vějířem čtyřúhelníků.
        assert sides % 2 == 0
        cap = np.array([[0, a, a+1, a+2] for a in range(1, sides-1, 2)])
        quads = np.concatenate([np.stack((i, i+sides, j+sides, j), axis=1), cap, cap[:, ::-1]+len(i)])
        self.mesh(points, quads, weights, paint, smooth_faces=soft)

    def bud(self, bone, paint, p, radii, *, sides=10, power=1, tilt=0, soft=True):
        """Tvar podél y, natočení dlouhé osy v rovině xy."""
        x, y, d = p
        a, b, c = radii
        def turn(points, angle, row):
            u, v = (points-p)[..., :2].copy().T
            co, si = np.cos(tilt), np.sin(tilt)
            points[..., 0], points[..., 1] = x + (u*co - v*si).T, y + (u*si + v*co).T
        rows = [(x, y + b*np.sign(t)*abs(t)**power, d, c*r**power, a*r**power)
                for t, r in zip((-.99, -.75, -.4, 0, .4, .75, .99), (.14, .66, .92, 1, .92, .66, .14))]
        self.loft(bone, paint, rows, sides=sides, warp=turn, power=power, soft=soft)

    def pebble(self, bone, paint, center, axes, radii, *, power=1, sides=10, soft=True):
        """Oblý kámen v libovolném natočení (štítek, vejce, kloub prstu): axes = tři směry, radii = poloměry podél nich."""
        a, b, c = (unit(np.array(v, float)) for v in axes)
        ring = np.arange(sides)*(2*np.pi/sides)
        def curve(v):
            return np.sign(v)*abs(v)**power
        lat = np.array((-.99, -.75, -.4, 0, .4, .75, .99))
        wide = np.array((.14, .66, .92, 1, .92, .66, .14))
        points = (np.array(center) + (curve(lat)*radii[0])[:, None, None]*a
                  + (np.outer(wide, curve(np.cos(ring)))*radii[1])[..., None]*b
                  + (np.outer(wide, curve(np.sin(ring)))*radii[2])[..., None]*c)
        self.grid(bone, paint, points, closed=True, soft=soft)

    def grid(self, bone, paint, points, *, closed=False, caps=True, soft=True):
        """Síť z pole bodů (řady × body × 3). closed = řady jsou prstence, caps = oba konce se zavřou."""
        rows, n = points.shape[:2]
        i = np.arange((rows-1)*n).reshape(rows-1, n)
        if closed:
            j = np.roll(i, -1, axis=1)
            quads = np.stack((i, i+n, j+n, j), axis=-1).reshape(-1, 4)
            if caps:
                cap = np.array([[0, a, a+1, a+2] for a in range(1, n-1, 2)])
                quads = np.concatenate([quads, cap, cap[:, ::-1]+(rows-1)*n])
        else:
            i = i[:, :-1]
            quads = np.stack((i, i+n, i+n+1, i+1), axis=-1).reshape(-1, 4)
        self.mesh(points, quads, bone(points) if callable(bone) else bone, paint, smooth_faces=soft)

    def shell(self, bone, paint, rings, thick, lining="black", soft=True):
        """Látka jako dutá skořepina: řady prstenců odshora k lemu, uvnitř podšívka v jiné barvě."""
        rings = np.asarray(rings, float)
        inner = rings + unit(rings.mean(1, keepdims=True)-rings)*thick
        self.grid(bone, paint, np.concatenate((rings, inner[-1:])), closed=True, caps=False, soft=soft)
        self.grid(bone, lining, inner[::-1], closed=True, caps=False, soft=soft)

    def sheet(self, bone, paint, front, thick, *, soft=True, lining=None):
        """List s tloušťkou (blána, pergamen, látka, obálka): přední plocha řady × body × 3, tloušťka proti normále.
        lining = jiná kresba rubu."""
        front = np.asarray(front, float)
        normal = unit(np.cross(np.gradient(front, axis=0), np.gradient(front, axis=1)))
        back = front - normal*(thick if np.isscalar(thick) else np.asarray(thick)[..., None])
        ring = np.concatenate((front, back[:, ::-1]), axis=1)
        rows, n = ring.shape[:2]
        i = np.arange((rows-1)*n).reshape(rows-1, n)
        j = np.roll(i, -1, axis=1)
        m = n//2
        k = np.arange(m-1)
        cap = np.stack((k, k+1, n-2-k, n-1-k), axis=1)
        quads = np.concatenate([np.stack((i, i+n, j+n, j), axis=-1).reshape(-1, 4), cap, cap[:, ::-1]+(rows-1)*n])
        weights = bone(ring) if callable(bone) else bone
        if lining is not None:
            paint = ([paint]*m + [lining]*(n-m))*(rows-1) + [paint]*(2*len(cap))
        self.mesh(ring, quads, weights, paint, smooth_faces=soft)

    def lock(self, bone, paints, path, normal, width, thick):
        """Chomáče srsti: path = n × stanice × 3 (osa od kořene ke špičce), průřez je plochá čočka přitisklá ke kůži.
        paints = barvy úseků od kořene ke špičce (jeden seznam pro všechny, nebo seznam pro každý chomáč)."""
        path, normal = np.asarray(path, float), np.asarray(normal, float)
        n, m = path.shape[:2]
        t = np.linspace(0, 1, m)
        shape = np.interp(t, (0, .22, .5, .8, 1), (.62, 1, .86, .45, .03))
        side = unit(np.cross(np.gradient(path, axis=1), normal))
        wide = side*(np.reshape(width, (-1, 1))*shape)[..., None]
        high = normal*(np.reshape(thick, (-1, 1))*np.maximum(shape, .1))[..., None]
        ring = np.stack((path-wide, path-wide*.45+high*.8, path+wide*.45+high*.8, path+wide, path-high*.7), axis=2)      # n × m × 5 × 3
        k = ring.shape[2]
        i = np.arange(n*m*k).reshape(n, m, k)
        j = np.roll(i, -1, axis=2)
        quads = np.stack((i[:, :-1], i[:, 1:], j[:, 1:], j[:, :-1]), axis=-1).reshape(-1, 4)
        many = isinstance(paints[0], (list, tuple))
        brush = [(paints[a] if many else paints)[b] for a in range(n) for b in range(m-1) for _ in range(k)]
        self.mesh(ring, quads, bone(ring) if callable(bone) else bone, brush, smooth_faces=False)

    def fur(self, clay, paints, skin, where, flow, length, spacing, *, seed=1, width=.27, thick=.09, lift=.12):
        """Srst na hmotě: kořeny rozházené po povrchu (where = hustota 0..1), chomáče sledují kůži ve směru flow
        a překrývají se. length(x, y, d) v pixelech, spacing = nejmenší rozestup kořenů při plné hustotě."""
        rng = np.random.default_rng(seed)
        skin = skin[rng.permutation(len(skin))]
        dense = where(*skin.T)
        skin, dense = skin[dense > .05], dense[dense > .05]
        cell, roots = {}, []
        for p, w in zip(skin, dense):
            r = spacing/np.sqrt(w)
            key = tuple((p//(spacing*2)).astype(int))
            near = [q for o in product((-1, 0, 1), repeat=3) for q in cell.get(tuple(a+b for a, b in zip(key, o)), ())]
            if not near or np.min(np.sum((np.array(near)-p)**2, axis=1)) > r*r:
                cell.setdefault(key, []).append(p)
                roots.append(p)
        roots = clay.land(roots)
        long = length(*roots.T)*rng.uniform(.8, 1.25, len(roots))
        path, at = [roots], roots
        way = np.zeros_like(roots)
        for k in range(1, 5):
            normal = clay.normal(at)
            want = flow(*at.T) + rng.normal(0, .1, roots.shape)
            way = unit(unit(want-normal*(want*normal).sum(1, keepdims=True)) + way*.6)
            at = clay.land(at + way*(long/4)[:, None])
            path.append(at + normal*(lift*long*(k/4)**1.6)[:, None])
        path = np.stack(path, axis=1)
        normal = np.repeat(clay.normal(roots)[:, None], 5, axis=1)
        path -= normal*.35
        order = rng.integers(0, len(paints), len(roots))
        weights = {}
        clay.field(*clay.land(path.reshape(-1, 3)).T, weights)
        def bone(ring):
            return {name: np.repeat(np.reshape(np.broadcast_to(w, path.shape[0]*5), path.shape[:2])[..., None], ring.shape[2], axis=2)
                    for name, w in weights.items()}
        self.lock(bone, [paints[k] for k in order], path, normal, long*width, long*thick)
        return len(roots)

    def thorn(self, bone, paint, base, tip, width, bend=(0, 0, 0), sides=8, ratio=1):
        a, b = np.array(base), np.array(tip)
        guide = np.eye(3)[np.argmin(abs(b-a))]
        rows = [(*(a+(b-a)*t + np.array(bend)*4*t*(1-t)), width*r, width*r*ratio)
                for t, r in ((0, .83), (.21, 1), (.6, .54), (1, .025))]
        self.loft(bone, paint, rows, sides=sides, guide=guide, soft=False)

    def save(self, folder, ppu, dry):
        pts, faces, ids, weights, brushes, soft = zip(*self.pieces)
        points, quads = np.concatenate(pts), np.concatenate(faces)
        indices, coeff = np.concatenate(ids), np.concatenate(weights)
        loose = {self.names.index(f["part"]) for f in self.model.spec.get("floaters", [])}
        w, h, d = np.ptp(points[~np.isin(indices[:, 0], list(loose))], axis=0)
        size = dict(width=round(w, 1), height=round(h, 1), depth=round(d, 1), ratio=round(d/w, 2),
                    checks=self.model.checks, triangles=len(quads)*2)
        if dry:
            return size
        # Každá ploška dostane vlastní výřez. Lak se vzorkuje ve 3D, kresba přes hrany pokračuje.
        lengths = np.linalg.norm(np.diff(points[quads[:, [0, 1, 2, 3, 0]]], axis=1), axis=2)
        sizes = np.maximum(2, np.ceil(lengths.reshape(-1, 2, 2).mean(axis=1)*ppu).astype(int))
        sizes = np.minimum(128, (sizes + 1) // 2 * 2)
        width = 2048 if np.prod(sizes+2, axis=1).sum() < 3400000 else 4096
        spot = np.zeros_like(sizes)
        x = y = row = 0
        for k in (-sizes[:, 1]).argsort():
            tw, th = sizes[k]
            if x+tw+2 > width:
                x, y, row = 0, y+row, 0
            spot[k] = (x+1, y+1)
            x, row = x+tw+2, max(row, th+2)
        height = y+row
        atlas = np.zeros((height, width), np.uint8)
        uv = (spot[:, None] + sizes[:, None]*np.array([[0, 0], [1, 0], [1, 1], [0, 1]]))/(width, height)
        uv[..., 1] = 1 - uv[..., 1]
        groups = {}
        start = 0
        for f, brush in zip(faces, brushes):
            for k in range(start, start+len(f)):                       # kresba celé části, nebo každé plošky zvlášť
                groups.setdefault((brush[k-start] if isinstance(brush, list) else brush, *sizes[k]), []).append(k)
            start += len(f)
        for (brush, tw, th), group in groups.items():
            yy, xx = np.mgrid[-1:th+1, -1:tw+1]
            u, v = np.clip((xx+.5)/tw, 0, 1), np.clip((yy+.5)/th, 0, 1)
            coeffs = np.stack(((1-u)*(1-v), u*(1-v), u*v, (1-u)*v), axis=-1)
            for offset in range(0, len(group), 512):
                pick = group[offset:offset+512]
                positions = np.einsum("ijk,nkl->nijl", coeffs, points[quads[pick]])
                ink = INK[brush] if isinstance(brush, str) else brush(*np.moveaxis(positions, -1, 0))
                sx, sy = spot[pick].T
                atlas[sy[:, None, None]+yy, sx[:, None, None]+xx] = ink
        cut = atlas == CLEAR
        rgb = PALETTE[np.where(cut, INK["night"], atlas)]
        centers = (spot + sizes//2).T
        stem = folder / self.model.rig
        folder.mkdir(parents=True, exist_ok=True)
        pixels = np.dstack((rgb, np.where(cut, 0, 255).astype(np.uint8))) if cut.any() else rgb
        Image.fromarray(pixels).save(stem.with_suffix(".png"))
        np.savez_compressed(stem.with_suffix(".npz"), vertices=points.astype("f"), faces=quads, uv=uv.astype("f"),
                            bones=indices.astype("i"), weights=coeff, colors=rgb[centers[1], centers[0]],
                            soft=np.repeat(soft, [len(q) for q in faces]))
        metadata = dict(skin=True, rig=self.model.rig, ppu=ppu, box=size, size=[int(width), int(height)], cut=bool(cut.any()),
                        parts={k: dict(depth=v) for k, v in self.model.depth.items()})
        stem.with_suffix(".json").write_text(json.dumps(metadata), encoding="utf8")
        return size

"""Silnice ve světě (D-258): hledání trasy po souši s mírným stoupáním a odstupem od vody. Řeku přejde jen v místě,
které crossings.candidates uznalo za vhodné pro most, takže most vede vždy kolmo přes proud a cesta u řeky zůstává na břehu."""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse import csgraph

import crossings

STEP = 3               # hrana uzlu trasovací mřížky (m)
GRADE = 0.11           # stoupání, od kterého se cesta začne vyhýbat (hledá vrstevnici)
BRIDGE_COST = 45.0     # kolik metrů zajížďky má cena jednoho mostu
BRIDGE_METER = 6.0
SPACING = 70.0         # u postaveného mostu se do této vzdálenosti nestaví další
NEIGHBORS = [(0, 1), (1, 0), (1, 1), (1, -1)]


class Network:
    def __init__(self, height, water, blocked, penalty, kind_at):
        """height = vrcholy terénu, water = řeky a jezera, blocked = kam cesta nesmí (regiony), penalty = přirážka na
        metr (okraj světa), kind_at(x, z, šířka) = druh mostu."""
        self.water = water
        H, W = water.shape
        self.H, self.W = H // STEP, W // STEP
        cut = (slice(0, self.H * STEP), slice(0, self.W * STEP))
        blocks = lambda m, f: f(m[cut].reshape(self.H, STEP, self.W, STEP), axis=(1, 3))
        self.height = blocks(ndimage.gaussian_filter(height, 2.5)[:H, :W], np.mean)
        dist = ndimage.distance_transform_edt(~water)
        self.near_water = blocks(dist, np.min)
        self.closed = blocks(blocked, np.any) | (self.near_water < 2.5)
        self.cost = 1.0 + 5.0 * np.exp(-self.near_water / 5.0) + blocks(penalty, np.mean)
        self.road = np.zeros((self.H, self.W), dtype=bool)
        self.kind_at = kind_at
        self.bridges = []
        self.used = {}
        self.planned = set()
        firm = ~water & ~blocked
        found = crossings.candidates(water, firm, reach=30.0, spacing=1, width=4.0, tolerance=14.0)
        # v každém úseku 10 × 10 m nech jen nejkratší přechod
        best = {}
        for c in found:
            key = (int(c[0] // 10), int(c[1] // 10))
            if key not in best or c[5] - c[4] < best[key][5] - best[key][4]:
                best[key] = c
        self.options = {k: c for k, c in enumerate(best.values()) if self._node_ends(c)}

    def _node_ends(self, c):
        out = []
        for low, s in ((c[4], -1), (c[5], 1)):
            at = low + s * (crossings.INTO_BANK + 5.0)
            n = self.node(c[0] + c[2] * at, c[1] + c[3] * at)
            if n is None or self.closed[n]:
                return None
            out.append(n)
        return out if out[0] != out[1] else None

    def node(self, x, z):
        j, i = int(z // STEP), int(x // STEP)
        return (j, i) if 0 <= j < self.H and 0 <= i < self.W else None

    def graph(self):
        idx = np.arange(self.H * self.W).reshape(self.H, self.W)
        cost = np.where(self.road, 0.45, self.cost)
        rows, cols, data = [], [], []
        for dj, di in NEIGHBORS:
            a = (slice(0, self.H - dj), slice(max(0, -di), self.W - max(0, di)))
            b = (slice(dj, self.H), slice(max(0, di), self.W + min(0, di)))
            length = STEP * math.hypot(dj, di)
            ok = ~self.closed[a] & ~self.closed[b]
            grade = np.abs(self.height[a] - self.height[b]) / length
            w = length * ((cost[a] + cost[b]) / 2 + np.minimum((grade / GRADE) ** 2, 40.0))
            rows.append(idx[a][ok]), cols.append(idx[b][ok]), data.append(w[ok])
        self.edges = {}
        for k, c in self.options.items():
            a, b = self._node_ends(c)
            i, j = int(idx[a]), int(idx[b])
            length = c[5] - c[4]
            free = k in self.used
            self.edges[(i, j)] = self.edges[(j, i)] = k
            rows.append([i]), cols.append([j]), data.append([length if free else BRIDGE_COST + BRIDGE_METER * length])
        n = self.H * self.W
        g = sparse.coo_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsr()
        return g

    def open_around(self, x, z, radius=9):
        """Výjezd z regionu musí být volný i u jeho hranice (voda zůstává zavřená)."""
        j, i = self.node(x, z)
        r = radius // STEP
        zone = (slice(max(0, j - r), j + r + 1), slice(max(0, i - r), i + r + 1))
        self.closed[zone] &= self.near_water[zone] < 1.0

    def route(self, start, goals, limit=np.inf):
        """Trasa z bodu do nejbližšího z cílových uzlů (seznam bodů, nebo None = kterákoli hotová silnice).
        → seznam úseků po souši (pole bodů) a mostů mezi nimi, nebo None."""
        s = self.node(*start)
        src = s[0] * self.W + s[1]
        if goals is None:
            targets = np.flatnonzero(self.road)
        else:
            targets = np.array([j * self.W + i for j, i in (self.node(*p) for p in goals)])
        best = self._shortest(src, targets, limit)
        if best is None:
            return None
        # dva nové mosty kousek od sebe: když existuje trasa jen o málo delší bez jednoho z nich, vezme se ta
        for _ in range(6):
            pairs = self._crowded(best[2])
            if not pairs:
                break
            pair = pairs[0]
            tries = []
            for k, stay in (pair, pair[::-1]):
                if k not in self.used:
                    every, o = self.options, self.options[stay]
                    self.options = {i: c for i, c in every.items() if i == stay or i in self.used
                                    or math.hypot(c[0] - o[0], c[1] - o[1]) > SPACING}
                    other = self._shortest(src, targets, min(limit, best[0] * 1.6 + 150.0))
                    self.options = every
                    if other and len(self._crowded(other[2])) < len(pairs):
                        tries.append(other)
            if not tries:
                break
            best = min(tries, key=lambda t: t[0])
        self._shortest(src, targets, limit, only_graph=True)          # self.edges zase se všemi přechody
        path = best[1]
        lines, bridges, line = [], [], [self.point(path[0])]
        self.planned = {self.edges[p] for p in zip(path, path[1:]) if p in self.edges}
        for a, b in zip(path, path[1:]):
            k = self.edges.get((a, b))
            if k is not None:
                record = self._bridge(k, self.point(a))
                near, far = self._sides(record, self.point(a))
                lines.append(line[:-1] + near)
                bridges.append(record)
                line = far
            else:
                line.append(self.point(b))
            self.road[divmod(b, self.W)] = True
        self.road[s] = True
        lines.append(line)
        return lines, bridges

    def _shortest(self, src, targets, limit, only_graph=False):
        """(cena, uzly trasy, použité přechody) do nejbližšího cíle, nebo None. Nastaví self.edges."""
        g = self.graph()
        if only_graph:
            return None
        dist, prev = csgraph.dijkstra(g, directed=False, indices=src, return_predecessors=True, limit=limit)
        if len(targets) == 0 or not np.isfinite(dist[targets]).any():
            return None
        path = [int(targets[np.argmin(dist[targets])])]
        cost = float(dist[path[0]])
        while path[-1] != src:
            path.append(int(prev[path[-1]]))
        path.reverse()
        return cost, path, [self.edges[p] for p in zip(path, path[1:]) if p in self.edges]

    def _crowded(self, taken):
        """Dvojice mostů trasy blíž než SPACING, ze kterých je aspoň jeden nový."""
        pairs = []
        for i, k in enumerate(taken):
            for m in taken[i + 1:]:
                a, b = self.options[k], self.options[m]
                if (k not in self.used or m not in self.used) and math.hypot(a[0] - b[0], a[1] - b[1]) < SPACING:
                    pairs.append((k, m))
        return pairs

    def _bridge(self, k, _from):
        if k not in self.used:
            c = self.options[k]
            b = crossings.make(c, self.kind_at(c[0], c[1], c[5] - c[4]), f"world_{len(self.bridges):03d}")
            self.used[k] = b
            self.bridges.append(b)
            # okolní místa už další most nedostanou; trasa, která se právě staví, je ale může mít naplánovaná
            self.options = {i: o for i, o in self.options.items()
                            if i in self.used or i in self.planned or math.hypot(o[0] - c[0], o[1] - c[1]) > SPACING}
        return self.used[k]

    def _sides(self, b, point):
        """Body osy mostu před a za ním ve směru jízdy (cesta najíždí rovně)."""
        one = [crossings.ends(b, d) for d in (7.0, 4.0, 1.0)]
        a_side = [p[0] for p in one]
        b_side = [p[1] for p in one]
        if math.dist(point, a_side[0]) <= math.dist(point, b_side[0]):
            return a_side, b_side[::-1]
        return b_side, a_side[::-1]

    def point(self, n):
        j, i = divmod(n, self.W)
        return (i * STEP + STEP / 2, j * STEP + STEP / 2)

    def smooth(self, line):
        """Trasa bez zubů mřížky: hladký oblouk, konce (u mostu, u brány regionu) zůstávají rovné."""
        p = np.array(line, dtype=float)
        if len(p) < 3:
            return resample(p, 1.0)
        fine = resample(p, 1.0)
        keep_out = ndimage.distance_transform_edt(~self.water) < 3.0
        for sigma in (9.0, 6.0, 3.5, 2.0):
            soft = np.stack([ndimage.gaussian_filter1d(fine[:, a], sigma, mode="nearest") for a in (0, 1)], axis=1)
            at = np.arange(len(fine))
            hold = np.maximum(np.exp(-((at - 0) / (sigma * 0.9)) ** 2), np.exp(-((at - len(fine) + 1) / (sigma * 0.9)) ** 2))[:, None]
            out = soft * (1 - hold) + fine * hold
            x, z = out[:, 0].astype(int), out[:, 1].astype(int)
            inner = (at > 5) & (at < len(at) - 6)
            if not keep_out[np.clip(z, 0, keep_out.shape[0] - 1), np.clip(x, 0, keep_out.shape[1] - 1)][inner].any():
                return out
        return out


def resample(p, step):
    d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    n = max(2, int(d[-1] / step) + 1)
    at = np.linspace(0, d[-1], n)
    return np.stack([np.interp(at, d, p[:, 0]), np.interp(at, d, p[:, 1])], axis=1)


def carve(grid, owner, line, radius=1.45, ch="="):
    """Cesta do mapy: kruhová stopa podél hladké čáry, jen po souši mimo regiony. Vrací pole cesty."""
    H, W = grid.shape
    cells = {}
    for x, z in line:
        for zz in range(int(z - radius - 1), int(z + radius + 2)):
            for xx in range(int(x - radius - 1), int(x + radius + 2)):
                if not (0 <= xx < W and 0 <= zz < H) or (xx, zz) in cells or owner[zz, xx] >= 0:
                    continue
                d = math.hypot(xx + 0.5 - x, zz + 0.5 - z)
                if d <= radius + 0.2 and grid[zz, xx] not in "~B":
                    grid[zz, xx] = ch
                    cells[(xx, zz)] = True
                elif d <= radius + 1.6 and grid[zz, xx] in "TYAR":
                    grid[zz, xx] = ","
    return list(cells)

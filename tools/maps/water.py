"""Voda podle fyziky (D-255): jezera a rybníky mají rovnou hladinu, řeky klesají jen po proudu a nejsou příčně
nakloněné, břehy leží nad hladinou a dá se po nich vyjít. Volá tools/maps/world.py po položení všech znaků mapy.

Výška vrcholu, kterého se dotýká voda, je úroveň břehu; hladinu kreslí hra o 0,35 m níž (GridWorld.WATER_DEPTH)."""
from __future__ import annotations

import heapq
import math

import numpy as np
from scipy import ndimage, optimize, sparse
from scipy.sparse import csgraph

WATER_CHARS = "~B"   # voda, mosty, kotviště a věci stojící ve vodě
BAND = 3.0           # délka úseku řeky se společnou hladinou (m), pak se vyhladí
FALL = 0.28          # nejvyšší spád klidné řeky (m/m), prudší místo je peřej
RAPIDS = 40.0        # cena metru peřeje navíc (kolik pole·metrů terénu se kvůli ní vyplatí nehýbat)
LAKE = 11.0          # poloměr (m), od kterého je voda jezero; řeky mají do 14 m, na soutoku víc
RIM = 4                # do jaké dálky (m) od vody se hlídá nižší země regionu
BANK_UP = 0.55       # nejstrmější břeh nad vodou (m/m ≈ 29°)
BANK_DOWN = 0.45     # svah hráze, když je krajina pod úrovní řeky
BANK_REACH = 130     # jak daleko (m) smí břeh zasáhnout do kopce
EIGHT = np.ones((3, 3), dtype=int)
STEPS = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
         (-1, -1, 2 ** 0.5), (-1, 1, 2 ** 0.5), (1, -1, 2 ** 0.5), (1, 1, 2 ** 0.5)]


def touching(cells):
    """Vrcholy, kterých se dotýká některé pole masky."""
    H, W = cells.shape
    v = np.zeros((H + 1, W + 1), dtype=bool)
    for dz in (0, 1):
        for dx in (0, 1):
            v[dz:H + dz, dx:W + dx] |= cells
    return v


def water_cells(grid):
    return np.isin(grid, list(WATER_CHARS))


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def cone(seed, slope, rounds):
    """Nejmenší z (seed + slope · vzdálenost) přes okolí; seed = inf mimo zdroje."""
    u = seed.copy()
    H, W = u.shape
    for _ in range(rounds):
        new = u.copy()
        for dz, dx, length in STEPS:
            to = (slice(max(dz, 0), H + min(dz, 0)), slice(max(dx, 0), W + min(dx, 0)))
            frm = (slice(max(-dz, 0), H + min(-dz, 0)), slice(max(-dx, 0), W + min(-dx, 0)))
            np.minimum(new[to], u[frm] + slope * length, out=new[to])
        if np.array_equal(new, u):
            break
        u = new
    return u


def split_water(grid, region):
    """(voda v krajině, voda regionů) – region = vrcholy patřící regionům; jejich vodu dává mapa regionu."""
    cells = water_cells(grid)
    inner = region[:-1, :-1] & region[:-1, 1:] & region[1:, :-1] & region[1:, 1:]
    return cells & ~inner, cells & inner


def shape_banks(out, grid, region, keep=None):
    """Souš u vody v krajině: nikde pod úrovní břehu a nikde strmější, než se dá vyjít (i na kraji regionu, podél
    kterého řeka teče). keep = další vrcholy, které se nemění."""
    todo, own = split_water(grid, region)
    wv = touching(todo)
    protect = wv | touching(own)
    if keep is not None:
        protect |= keep
    upper = cone(np.where(wv, out, np.inf), BANK_UP, BANK_REACH)
    lower = -cone(np.where(wv, -out, np.inf), BANK_DOWN, 40) + 1.25     # za korunou hráze (asi 3 m) svah dolů
    dist, (iz, ix) = ndimage.distance_transform_edt(~wv, return_indices=True)
    lower = np.minimum(lower, out[iz, ix] + 0.12)
    land = ~protect
    shaped = np.where(land, np.maximum(np.minimum(out, upper), lower), out)
    # svahy nad břehem nejsou rovné plochy: dál od vody se zaoblí a zvlní
    cut = land & (np.abs(shaped - out) > 0.02)
    cut = ndimage.gaussian_filter(cut.astype(float), 2.0) * smoothstep((dist - 1.5) / 5.0) * land
    if keep is not None:
        cut *= smoothstep((ndimage.distance_transform_edt(~keep) - 1.0) / 4.0)
    waves = ndimage.gaussian_filter(np.random.default_rng(255).standard_normal(out.shape), 4.0)
    waves *= 0.5 / waves.std()
    out[:] = shaped + (ndimage.gaussian_filter(shaped, 3.0) + waves - shaped) * cut


def flow_order(height, a, b, pinned, edge_nodes):
    """Pořadí úseků od odtoku proti proudu (zaplavení od odtoků podle výšky). Odtok je okraj světa, nejnižší úsek
    samostatné vody a voda regionu, která leží níž než řeka k ní vedoucí (řeka do regionu vtéká)."""
    n = len(height)
    near = sparse.csr_matrix((np.ones(len(a)), (a, b)), shape=(n, n))
    body = csgraph.connected_components(near, directed=False)[1]
    level = np.full(n, np.inf)
    level[edge_nodes] = 0.0
    rank = np.lexsort((height, np.isinf(level), body))       # nejdřív úsek na okraji světa, pak nejnižší
    roots = set(int(k) for k in rank[np.unique(body[rank], return_index=True)[1]])
    while True:
        order = np.full(n, -1, dtype=np.int64)
        heap = [(float(height[k]), k) for k in sorted(roots)]
        heapq.heapify(heap)
        seen = np.zeros(n, dtype=bool)
        seen[list(roots)] = True
        flood = np.full(n, np.inf)
        count = 0
        while heap:
            top, k = heapq.heappop(heap)
            order[k], flood[k] = count, top
            count += 1
            for m in near.indices[near.indptr[k]:near.indptr[k + 1]]:
                if not seen[m]:
                    seen[m] = True
                    heapq.heappush(heap, (max(top, float(height[m])), int(m)))
        pits = np.nonzero(np.isfinite(pinned) & (flood > pinned + 0.5))[0]
        if len(pits) == 0:
            return order
        roots.add(int(pits[np.argmin(pinned[pits])]))


def settle_water(out, grid, region):
    """Srovná hladiny mimo regiony (region = vrcholy regionů, jejich voda je dána). Mění out na místě."""
    H, W = grid.shape
    cells = water_cells(grid)
    wv = touching(cells)
    todo, own = split_water(grid, region)
    fixed = touching(own)
    fixed_cell = np.zeros((H, W), dtype=bool)
    level_cell = (out[:-1, :-1] + out[:-1, 1:] + out[1:, :-1] + out[1:, 1:]) / 4.0
    for dz in (0, 1):
        for dx in (0, 1):
            fixed_cell |= fixed[dz:H + dz, dx:W + dx]

    comp, n = ndimage.label(todo, EIGHT)
    sizes = np.bincount(comp.ravel(), minlength=n + 1)
    anchored = np.zeros(n + 1, dtype=bool)
    anchored[np.unique(comp[todo & fixed_cell])] = True
    on_edge = np.zeros(n + 1, dtype=bool)
    border = np.concatenate([comp[0], comp[-1], comp[:, 0], comp[:, -1]])
    on_edge[np.unique(border)] = True
    # jezera: voda širší než nejširší řeka i její soutok (otevření kruhem LAKE) a malé samostatné tůně
    near = ndimage.distance_transform_edt(todo) > LAKE
    wide = (ndimage.distance_transform_edt(~near) <= LAKE) & todo
    pond = todo & ((sizes < 400) & ~anchored & ~on_edge)[comp]
    lake_id, n_lake = ndimage.label(wide | pond, EIGHT)

    # geodetická vzdálenost od konce řeky (příčné řezy korytem); přes jezero zadarmo
    idx = np.full((H, W), -1, dtype=np.int64)
    zz, xx = np.nonzero(todo)
    idx[zz, xx] = np.arange(len(zz))
    rows, cols, cost = [], [], []
    for dz, dx, length in STEPS:
        nz, nx = zz + dz, xx + dx
        ok = (nz >= 0) & (nz < H) & (nx >= 0) & (nx < W)
        a = np.nonzero(ok)[0]
        b = idx[nz[a], nx[a]]
        a, b = a[b >= 0], b[b >= 0]
        same = (lake_id[zz[a], xx[a]] > 0) & (lake_id[zz[a], xx[a]] == lake_id[zz[b], xx[b]])
        rows.append(a), cols.append(b), cost.append(np.where(same, 1e-5, length))
    graph = sparse.csr_matrix((np.concatenate(cost), (np.concatenate(rows), np.concatenate(cols))), shape=(len(zz),) * 2)
    flat = level_cell[zz, xx]
    lab = comp[zz, xx]
    # odtok: u řek k okraji světa nejnižší pole na okraji, jinak nejnižší pole
    rank = flat + np.where(on_edge[lab] & ~((zz == H - 1) | (zz == 0) | (xx == 0) | (xx == W - 1)), 1e6, 0.0)
    order = np.lexsort((rank, lab))
    roots = order[np.unique(lab[order], return_index=True)[1]]
    dist = csgraph.dijkstra(graph, indices=roots, min_only=True)

    # úseky řeky (stejné pásmo vzdálenosti, souvislé) a jezera = uzly
    key = np.where(lake_id[zz, xx] > 0, -lake_id[zz, xx], (dist / BAND).astype(np.int64))
    r, c = graph.nonzero()
    same = key[r] == key[c]
    links = sparse.csr_matrix((np.ones(int(same.sum())), (r[same], c[same])), shape=graph.shape)
    count, node = csgraph.connected_components(links, directed=False)
    node_dist = ndimage.minimum(dist, node, np.arange(count))
    want = ndimage.median(flat, node, np.arange(count)) + 0.2
    # řeka nesmí stát nad sousední zemí regionu (ta je daná): hladina nejvýš po její dolní desetinu
    rim = np.where(region & ~wv, out, np.inf)
    rim = np.minimum.reduce([rim[:-1, :-1], rim[:-1, 1:], rim[1:, :-1], rim[1:, 1:]])
    rim = ndimage.minimum_filter(rim, size=2 * RIM + 1, mode="nearest")[zz, xx]
    near_rim = np.nonzero(np.isfinite(rim) & (lake_id[zz, xx] == 0))[0]      # jezero by kvůli jednomu cípu kleslo celé
    near_rim = near_rim[np.lexsort((rim[near_rim], node[near_rim]))]
    owner, first, many = np.unique(node[near_rim], return_index=True, return_counts=True)
    want[owner] = np.minimum(want[owner], rim[near_rim[first + many // 10]] + 0.1)
    pinned = np.full(count, np.nan)
    pin = np.nonzero(fixed_cell[zz, xx])[0]
    fixed_level = np.where(fixed & wv, out, np.nan)
    corner = np.stack([fixed_level[zz[pin] + dz, xx[pin] + dx] for dz in (0, 1) for dx in (0, 1)])
    for k, value in zip(node[pin], np.nanmin(corner, axis=0)):
        pinned[k] = np.fmin(pinned[k], value)
    a, b = node[r[~same]], node[c[~same]]
    pairs = np.unique(np.stack([a, b]), axis=1)
    a, b = pairs
    edge_nodes = np.unique(node[(zz == H - 1) | (zz == 0) | (xx == 0) | (xx == W - 1)])
    order = flow_order(np.where(np.isfinite(pinned), pinned, want), a, b, pinned, edge_nodes)
    up = order[a] > order[b]
    high, low = a[up], b[up]                         # high teče do low
    run = np.maximum(np.abs(node_dist[high] - node_dist[low]), 1.0) * FALL
    calm = np.zeros(count, dtype=bool)                     # u mostů voda nepadá v peřejích (opěry by stály na schodu)
    calm[node[ndimage.binary_dilation(grid == "B", iterations=7)[zz, xx]]] = True
    calm = calm[high] & calm[low]
    run[calm] *= 0.1

    # nejmenší celková změna krajiny (L1, váha = počet polí), při které voda nikde neteče do kopce a prudčeji než FALL
    # padá jen v peřejích (steep, stojí RAPIDS za metr); jinak by jeden schod zvedl celou řeku nad krajinu.
    # Hladiny regionů mají obrovskou váhu.
    has_pin = np.isfinite(pinned)
    want = np.where(has_pin, pinned, want)
    weight = np.bincount(node, minlength=count).astype(float) + np.where(has_pin, 1e5, 0.0)
    m = len(high)
    line = np.arange(m)
    diff = sparse.csr_matrix((np.concatenate([np.ones(m), -np.ones(m)]), (np.concatenate([line, line]), np.concatenate([low, high]))), shape=(m, count))
    # v = want + plus − minus
    steep = -sparse.identity(m, format="csr")
    rules = sparse.vstack([sparse.hstack([diff, -diff, 0 * steep]), sparse.hstack([-diff, diff, steep])]).tocsr()
    slack = np.concatenate([-(diff @ want), run + diff @ want])
    best = optimize.linprog(np.concatenate([weight, weight, np.where(calm, 50.0 * RAPIDS, RAPIDS)]), A_ub=rules, b_ub=slack, method="highs")
    assert best.success, best.message
    level = want + best.x[:count] - best.x[count:2 * count]
    off = int((np.abs(level - want)[has_pin] > 0.01).sum())

    # zpět na pole a vrcholy: řeky lehce vyhladit, jezera a regiony přesně
    surface = np.where(cells, level_cell, 0.0)
    surface[zz, xx] = level[node]
    still = (lake_id > 0) | own
    weight = cells.astype(float)
    soft = ndimage.gaussian_filter(surface * weight, 1.6) / np.maximum(ndimage.gaussian_filter(weight, 1.6), 1e-6)
    surface = np.where(cells & ~still, soft, surface)
    total = np.zeros((H + 1, W + 1))
    many = np.zeros((H + 1, W + 1))
    weight = np.where(still, 1000.0, 1.0) * cells
    for dz in (0, 1):
        for dx in (0, 1):
            total[dz:H + dz, dx:W + dx] += surface * weight
            many[dz:H + dz, dx:W + dx] += weight
    change = wv & ~fixed
    out[change] = (total / np.maximum(many, 1e-9))[change]
    # samostatná tůň těsně nad řekou by visela na útesu – klesne, aby mezi nimi byl schůdný svah
    rest = touching(cells & ~pond)
    reach = cone(np.where(rest, out, np.inf), BANK_UP, BANK_REACH)
    ids, _ = ndimage.label(pond, EIGHT)
    for k, part in enumerate(ndimage.find_objects(ids), 1):
        v = touching(ids[part] == k)
        zone = (slice(part[0].start, part[0].stop + 1), slice(part[1].start, part[1].stop + 1))
        out[zone][v] = np.minimum(out[zone][v], reach[zone][v].min())
    shape_banks(out, grid, region)
    print("voda:", n_lake, "stojatých hladin,", count, "úseků,", off, "napojení regionů proti spádu")


def spread_min(f, slope, rounds):
    """Dolní obálka: nejnižší výška, ke které se dá dojít se stoupáním nejvýš slope na metr."""
    g = f.copy()
    for _ in range(rounds):
        before = g.copy()
        for dz, dx, length in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, math.sqrt(2.0)), (1, -1, math.sqrt(2.0))):
            a = (slice(0, g.shape[0] - dz), slice(max(0, -dx), g.shape[1] - max(0, dx)))
            b = (slice(dz, g.shape[0]), slice(max(0, dx), g.shape[1] + min(0, dx)))
            g[a] = np.minimum(g[a], g[b] + slope[a] * length)
            g[b] = np.minimum(g[b], g[a] + slope[b] * length)
        if not (g < before - 0.01).any():
            break
    return g


def relax_slopes(out, fixed, rounds=60):
    """D-258: krajina bez svislých schodů. Kde se sousední vrcholy liší víc, než snese přirozený svah (hlína kolem 45°,
    v horách podle okolí strměji), rozloží se schod do svahu na obě strany. fixed = voda, cesty a stavby (nemění se)."""
    soft = ndimage.gaussian_filter(out, 6.0)
    slope = np.clip(1.35 * np.hypot(*np.gradient(soft)), 0.95, 2.0)
    far = np.where(fixed, out, np.inf)
    upper = spread_min(far, slope, rounds)
    lower = -spread_min(np.where(fixed, -out, np.inf), slope, rounds)
    swap = lower > upper
    middle = (np.where(swap, lower, 0.0) + np.where(swap, upper, 0.0)) / 2.0
    upper, lower = np.where(swap, middle, upper), np.where(swap, middle, lower)
    land = ~fixed
    shaped = np.where(land, np.clip(out, lower, upper), out)
    shaped = np.where(land, (spread_min(shaped, slope, rounds) - spread_min(-shaped, slope, rounds)) / 2.0, out)
    out[land] = np.clip(shaped, lower, upper)[land]


def level_pads(out, grid, buildings, keep, reach=2, town=None):
    """Domy, stodoly a mlýny v přírodě stojí na srovnaném plácku, okolí na něj navazuje mírným svahem.
    town = vrcholy regionů, které se smí upravit jen u domu na opravdu strmém místě."""
    H, W = out.shape
    for z, x in zip(*np.nonzero(np.isin(grid, list(buildings)))):
        z0, z1, x0, x1 = max(z - 16, 0), min(z + 18, H), max(x - 16, 0), min(x + 18, W)
        zs, xs = np.mgrid[z0:z1, x0:x1]
        d = np.maximum(np.maximum(np.maximum(z - reach + 1 - zs, zs - z - reach), np.maximum(x - reach + 1 - xs, xs - x - reach)), 0)
        part = out[z0:z1, x0:x1]
        free = ~keep[z0:z1, x0:x1]
        if town is not None and np.ptp(part[d <= 3]) > 2.4:
            free |= town[z0:z1, x0:x1]                 # na hranici regionu se okolí přizpůsobilo krajině, dům ne
        if not (free & (d == 0)).any():
            continue
        level = float(np.median(part[d == 0]))
        part[free] = np.clip(part, level - 0.3 * d, level + 0.3 * d)[free]


def door_pads(out, grid, buildings, keep, road, reach=3, limit=0.9):
    """Dům, u kterého se terén pod půdorysem a metr před ním liší o víc než limit, dostane rovný plácek ve výšce cesty
    (nebo okolí), aby dveře nebyly zasypané ani ve vzduchu (D-259). keep = vrcholy, které se nesmí změnit."""
    H, W = out.shape
    for z, x in zip(*np.nonzero(np.isin(grid, list(buildings)))):
        far = reach + 9
        z0, z1, x0, x1 = max(z - far, 0), min(z + far + 2, H), max(x - far, 0), min(x + far + 2, W)
        zs, xs = np.mgrid[z0:z1, x0:x1]
        d = np.maximum(np.maximum(np.maximum(z - reach + 1 - zs, zs - z - reach), np.maximum(x - reach + 1 - xs, xs - x - reach)), 0)
        part, fixed = out[z0:z1, x0:x1], keep[z0:z1, x0:x1]
        pad = (d == 0) & ~fixed
        if not pad.any() or np.ptp(part[pad]) <= limit:
            continue
        paved = road[z0:z1, x0:x1] & (d <= 1)
        level = float(np.median(part[paved] if paved.any() else part[pad]))
        free = ~fixed & ~road[z0:z1, x0:x1]
        part[free] = np.clip(part, level - 0.45 * d, level + 0.45 * d)[free]


# ------------------------------------------------------------------ tok řek (D-258)

def river_width(acc):
    """Šířka koryta (m) podle povodí (počet polí hrubé mřížky 2×2)."""
    return np.clip(0.034 * np.sqrt(acc), 2.4, 14.0)


def trace_courses(parent, acc, active, cut=()):
    """Rozloží strom odtoku na toky: hlavní tok vede od ústí proti proudu za největším povodím, přítoky začínají u něj.
    cut = pole, kde řeka končí (vtéká do regionu). → [{"cells": [... po proudu], "join": pole hlavního toku nebo None}]"""
    kids = {}
    for c in np.flatnonzero(active):
        p = int(parent[c])
        if p >= 0 and c not in cut:
            kids.setdefault(p, []).append(int(c))
    mouths = [int(c) for c in np.flatnonzero(active) if parent[c] < 0 or c in cut or not active[parent[c]]]
    mouths.sort(key=lambda c: -acc[c])
    todo = [(m, None) for m in mouths]
    out = []
    while todo:
        c, join = todo.pop(0)
        path = [c]
        while kids.get(c):
            branch = sorted(kids[c], key=lambda k: -acc[k])
            for other in branch[1:]:
                todo.append((other, c))
            c = branch[0]
            path.append(c)
        out.append({"cells": path[::-1], "join": join})
    return out


def shape_courses(courses, acc, gw, C, slope, calm, rnd, target=None, minimum=None):
    """Z buněk mřížky udělá hladké řeky: bez schodů, v rovině s meandry, šířka roste po proudu a přítok se vlévá šikmo
    ve směru toku. slope = místní sklon krajiny, calm = 0–1 kde smí meandrovat (ne u regionů a jezer).
    target = {pole: bod}, kam má tok na konci (nebo začátku) dosáhnout. → [(body, šířky)] po 1 m."""
    target = target or {}
    minimum = minimum or {}
    where = {}
    done = []
    for course in courses:
        cells = course["cells"]
        if course["join"] is not None and len(cells) < 14 and not any(c in target for c in cells):
            continue                                     # krátké čárky do sítě nepatří
        pts = np.array([((c % gw) * C + C / 2, (c // gw) * C + C / 2) for c in cells], dtype=float)
        width = river_width(np.array([acc[c] for c in cells], dtype=float))
        width = np.maximum(width, max([minimum.get(c, 0.0) for c in cells]))
        if cells[0] in target and "head" in target[cells[0]]:
            pts, width = np.vstack([target[cells[0]]["head"], pts]), np.append(width[0], width)
        end = None
        if course["join"] is not None:
            if course["join"] not in where:
                continue
            k, at = where[course["join"]]
            main = done[k][0]
            end = main[min(len(main) - 1, at + 9)]       # vlévá se o kus níž po proudu
        elif cells[-1] in target and "tail" in target[cells[-1]]:
            end = target[cells[-1]]["tail"]
        if end is not None:
            pts, width = np.vstack([pts, end]), np.append(width, width[-1])
        if len(pts) < 3:
            continue
        d = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
        n = int(d[-1]) + 1
        at = np.linspace(0, d[-1], n)
        line = np.stack([np.interp(at, d, pts[:, a]) for a in (0, 1)], axis=1)
        w = ndimage.gaussian_filter1d(np.interp(at, d, width), 14.0, mode="nearest")
        edge = np.minimum(np.arange(n), np.arange(n)[::-1]).astype(float)
        hold = np.exp(-(edge / 9.0) ** 2)[:, None]
        soft = np.stack([ndimage.gaussian_filter1d(line[:, a], 11.0, mode="nearest") for a in (0, 1)], axis=1)
        line = soft * (1 - hold) + line * hold
        # meandry: v rovině široké oblouky, ve svahu skoro žádné
        ix, iz = np.clip(line[:, 0].astype(int), 0, slope.shape[1] - 1), np.clip(line[:, 1].astype(int), 0, slope.shape[0] - 1)
        flat = 1.0 - smoothstep((slope[iz, ix] - 0.05) / 0.22)
        size = ndimage.gaussian_filter1d((1.6 * w + 4.0) * flat * calm[iz, ix], 12.0, mode="nearest") * smoothstep(edge / 30.0)
        wave = 9.0 * w + 34.0
        drift = ndimage.gaussian_filter1d(rnd.standard_normal(n), 25.0, mode="nearest")
        drift *= 1.1 / (drift.std() + 1e-9) if n > 60 else 0.0
        phase = np.cumsum(2 * np.pi / wave) + drift + rnd.random() * 6.28
        tangent = np.gradient(line, axis=0)
        tangent = np.stack([ndimage.gaussian_filter1d(tangent[:, a], 8.0, mode="nearest") for a in (0, 1)], axis=1)
        tangent /= np.maximum(np.hypot(*tangent.T), 1e-6)[:, None]
        line = line + np.stack([-tangent[:, 1], tangent[:, 0]], axis=1) * (size * np.sin(phase))[:, None]
        w = w * (1.0 + 0.10 * np.sin(phase * 0.5) + 0.05 * np.sin(phase * 1.7)) * (0.82 + 0.18 * flat)
        spread = np.interp(at, d, np.arange(len(pts)))   # pole mřížky → místo na hotové čáře
        first = len(pts) - len(cells) - (1 if end is not None else 0)
        for i, c in enumerate(cells):
            where[c] = (len(done), int(np.searchsorted(spread, i + first)))
        done.append((line, w))
    return done


def draw_courses(rivers, shape):
    """Koryta do mřížky polí. → (voda, vnitřní strany zákrutů pro štěrk)"""
    H, W = shape
    wet = np.zeros(shape, dtype=bool)
    bar = np.zeros(shape, dtype=bool)
    for line, width in rivers:
        t = np.gradient(ndimage.gaussian_filter1d(line, 3.0, axis=0, mode="nearest"), axis=0)
        turn = ndimage.gaussian_filter1d(np.gradient(np.unwrap(np.arctan2(t[:, 1], t[:, 0]))), 4.0, mode="nearest")
        for (x, z), w, k, (tx, tz) in zip(line, width, turn, t):
            r = max(w / 2, 1.2)
            for zz in range(int(z - r - 3), int(z + r + 4)):
                for xx in range(int(x - r - 3), int(x + r + 4)):
                    if 0 <= xx < W and 0 <= zz < H:
                        dx, dz = xx + 0.5 - x, zz + 0.5 - z
                        d = dx * dx + dz * dz
                        if d <= r * r:
                            wet[zz, xx] = True
                        elif abs(k) > 0.035 and d <= (r + 1.0 + 14 * abs(k)) ** 2 and (tx * dz - tz * dx) * k > 0:
                            bar[zz, xx] = True
    return wet, bar & ~wet


def shape_valley(out, rivers, level, keep, width):
    """Řeka teče nejnižším místem údolí: podél ní je plochá niva, za ní se země mírně zvedá; nikde poblíž není níž než
    řeka. rivers = pole řek, level = hladina v jejich polích, width = místní šířka, keep = vrcholy, které se nemění."""
    dist, (iz, ix) = ndimage.distance_transform_edt(~rivers, return_indices=True)
    base, w = level[iz, ix], width[iz, ix]
    base = ndimage.gaussian_filter(base, 4.0)
    w = ndimage.gaussian_filter(w, 4.0)
    plain = 2.0 + 1.3 * w                                 # poloviční šířka nivy
    past = np.maximum(dist - plain, 0.0)
    ceiling = base + 0.35 + 0.05 * np.minimum(dist, plain) + 0.24 * past + 0.004 * past ** 2
    floor = base + 0.25 + 0.03 * np.minimum(dist, 40.0) - 0.16 * np.maximum(dist - 40.0, 0.0)
    pad = lambda m: np.pad(m, ((0, 1), (0, 1)), mode="edge")
    dist, ceiling, floor = pad(dist), pad(ceiling), pad(floor)
    near = (dist > 0) & (dist < 110.0) & ~keep
    shaped = np.maximum(np.minimum(out, ceiling), floor)
    out[near] = shaped[near]

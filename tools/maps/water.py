"""Voda podle fyziky (D-255): jezera a rybníky mají rovnou hladinu, řeky klesají jen po proudu a nejsou příčně
nakloněné, břehy leží nad hladinou a dá se po nich vyjít. Volá tools/maps/world.py po položení všech znaků mapy.

Výška vrcholu, kterého se dotýká voda, je úroveň břehu; hladinu kreslí hra o 0,35 m níž (GridWorld.WATER_DEPTH)."""
from __future__ import annotations

import heapq

import numpy as np
from scipy import ndimage, optimize, sparse
from scipy.sparse import csgraph

WATER_CHARS = "~B"   # voda, mosty a věci stojící ve vodě
BAND = 3.0           # délka úseku řeky se společnou hladinou (m), pak se vyhladí
FALL = 0.28          # nejvyšší spád řeky (m/m)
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
    # jezera: široká voda (otevření kruhem o poloměru 6) a malé samostatné tůně
    disk = np.hypot(*np.mgrid[-6:7, -6:7]) <= 6.3
    near = ndimage.distance_transform_edt(todo) > 6.3
    wide = (ndimage.distance_transform_edt(~near) <= 6.3) & todo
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

    # nejmenší celková změna krajiny (L1, váha = počet polí), při které voda nikde neteče do kopce ani nepadá prudčeji
    # než FALL; hladiny regionů mají obrovskou váhu
    has_pin = np.isfinite(pinned)
    want = np.where(has_pin, pinned, want)
    weight = np.bincount(node, minlength=count).astype(float) + np.where(has_pin, 1e5, 0.0)
    m = len(high)
    line = np.arange(m)
    diff = sparse.csr_matrix((np.concatenate([np.ones(m), -np.ones(m)]), (np.concatenate([line, line]), np.concatenate([low, high]))), shape=(m, count))
    # v = want + plus − minus
    rules = sparse.vstack([sparse.hstack([diff, -diff]), sparse.hstack([-diff, diff])]).tocsr()
    slack = np.concatenate([-(diff @ want), run + diff @ want])
    best = optimize.linprog(np.concatenate([weight, weight]), A_ub=rules, b_ub=slack, method="highs")
    assert best.success, best.message
    level = want + best.x[:count] - best.x[count:]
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


def level_pads(out, grid, buildings, keep, reach=2):
    """Domy, stodoly a mlýny v přírodě stojí na srovnaném plácku, okolí na něj navazuje mírným svahem."""
    H, W = out.shape
    for z, x in zip(*np.nonzero(np.isin(grid, list(buildings)))):
        z0, z1, x0, x1 = max(z - 7, 0), min(z + 9, H), max(x - 7, 0), min(x + 9, W)
        zs, xs = np.mgrid[z0:z1, x0:x1]
        d = np.maximum(np.maximum(np.maximum(z - reach + 1 - zs, zs - z - reach), np.maximum(x - reach + 1 - xs, xs - x - reach)), 0)
        part = out[z0:z1, x0:x1]
        free = ~keep[z0:z1, x0:x1]
        if not (free & (d == 0)).any():
            continue
        level = float(np.median(part[d == 0]))
        part[free] = np.clip(part, level - 0.3 * d, level + 0.3 * d)[free]

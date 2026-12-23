"""Mosty jako objekty (D-256): hledání míst, kde se řeka dá přejít kolmo na proud, zápis půdorysu `B` do mapy
a soubor `<mapa>.bridges.json` pro hru. Používá tools/maps/kingdoms.py i world.py."""
from __future__ import annotations

import json
import math

import numpy as np
from scipy import ndimage

# druh → (šířka, nejdelší most, délka pole)
KINDS = {"ford": (2.4, 9.0, 2.0), "log": (1.0, 5.5, 4.0), "plank": (1.4, 11.0, 3.0), "wood": (3.0, 26.0, 4.0),
         "stone": (4.0, 60.0, 6.0), "draw": (3.2, 8.0, 4.0)}
INTO_BANK = 1.3      # o kolik metrů paluba přesahuje hranu vody na souš
DIRS = 24            # počet zkoušených os (po 7,5°)
FLOW_RADIUS = 12     # okolí, ze kterého se počítá směr toku


def kind_for(water_width, road=False, main=False, town=False, wild=False):
    """Druh mostu podle šířky vody a významu cesty."""
    if town or (main and water_width > 7.5):
        return "stone"
    if road:
        return "wood" if water_width <= 22 else "stone"
    if water_width <= 2.8:
        return "log"
    if water_width <= 6.2:
        return "ford"
    return "plank" if water_width <= 8.2 else "wood"


def flow_axis(water, x, z, radius=FLOW_RADIUS):
    """Směr toku (jednotkový vektor) a protáhlost 0–1 z tvaru souvislé vody kolem bodu."""
    H, W = water.shape
    x0, z0 = max(0, int(x) - radius), max(0, int(z) - radius)
    part = water[z0:min(H, int(z) + radius + 1), x0:min(W, int(x) + radius + 1)]
    lab, n = ndimage.label(part, np.ones((3, 3)))
    if n > 1:
        zz, xx = np.nonzero(lab)
        near = np.argmin((xx + x0 + 0.5 - x) ** 2 + (zz + z0 + 0.5 - z) ** 2)
        part = lab == lab[zz[near], xx[near]]
    zz, xx = np.nonzero(part)
    inside = (xx + x0 + 0.5 - x) ** 2 + (zz + z0 + 0.5 - z) ** 2 <= radius ** 2
    zz, xx = zz[inside], xx[inside]
    if len(zz) < 4:
        return (1.0, 0.0), 0.0
    values, vectors = np.linalg.eigh(np.cov(np.stack([xx, zz]).astype(float)))
    v = vectors[:, 1]
    return (float(v[0]), float(v[1])), float(1.0 - max(values[0], 0.0) / max(values[1], 1e-9))


def chords(water, xs, zs, reach):
    """Pro body ve vodě a všechny osy: vzdálenost k souši na obě strany. → (plus, minus) tvaru (počet, DIRS)."""
    H, W = water.shape
    step = 0.25
    count = int(reach / step)
    plus = np.full((len(xs), DIRS), np.inf)
    minus = np.full((len(xs), DIRS), np.inf)
    for k in range(DIRS):
        a = math.pi * k / DIRS
        for sign, out in ((1, plus), (-1, minus)):
            open_ = np.ones(len(xs), dtype=bool)
            for i in range(1, count + 1):
                px = np.floor(xs + sign * math.cos(a) * i * step).astype(int)
                pz = np.floor(zs + sign * math.sin(a) * i * step).astype(int)
                ok = (px >= 0) & (pz >= 0) & (px < W) & (pz < H)
                wet = np.zeros(len(xs), dtype=bool)
                wet[ok] = water[pz[ok], px[ok]]
                hit = open_ & ok & ~wet
                out[hit, k] = i * step
                open_ &= ok & wet
                if not open_.any():
                    break
    return plus, minus


def strip_ok(water, firm, cx, cz, ux, uz, low, high, width):
    """Pruh pod mostem: oba konce celou šířkou na pevné souši (ještě 2,5 m za koncem)."""
    H, W = water.shape
    for along in (low - INTO_BANK, low - INTO_BANK - 1.2, low - INTO_BANK - 2.5, high + INTO_BANK, high + INTO_BANK + 1.2, high + INTO_BANK + 2.5):
        for side in np.linspace(-width / 2, width / 2, max(3, int(width) + 1)):
            x = math.floor(cx + ux * along - uz * side)
            z = math.floor(cz + uz * along + ux * side)
            if not (0 <= x < W and 0 <= z < H) or water[z, x] or not firm[z, x]:
                return False
    return True


def candidates(water, firm, reach=14.0, spacing=3, width=3.0, zone=None, still=None, tolerance=16.0):
    """Místa, kde jde postavit most kolmo na proud. firm = souš, na které smí stát opěra; still = jezera (bez mostů).
    → seznam (x, z, ux, uz, low, high): střed, osa a vzdálenosti hran vody podél osy."""
    dist = ndimage.distance_transform_edt(water)
    ridge = water & (dist >= ndimage.maximum_filter(dist, size=3) - 0.01) & (dist <= reach / 2 + 1.5)
    if zone is not None:
        ridge &= zone
    if still is not None:
        ridge &= ~still
    zz, xx = np.nonzero(ridge)
    keep = (xx // spacing + zz // spacing) % 2 == 0 if spacing > 1 else np.ones(len(xx), dtype=bool)
    zz, xx = zz[keep], xx[keep]
    out = []
    for start in range(0, len(xx), 20000):
        px, pz = xx[start:start + 20000] + 0.5, zz[start:start + 20000] + 0.5
        plus, minus = chords(water, px, pz, reach)
        total = plus + minus
        best = np.min(total, axis=1)
        for i in np.nonzero(best <= reach)[0]:
            (fx, fz), stretch = flow_axis(water, px[i], pz[i])
            if stretch < 0.35:
                continue
            # osa nejblíž kolmici na proud mezi těmi, které jsou skoro nejkratší
            options = []
            for k in np.nonzero(total[i] <= best[i] * 1.12 + 0.6)[0]:
                a = math.pi * k / DIRS
                off = math.degrees(math.asin(min(1.0, abs(math.cos(a) * fx + math.sin(a) * fz))))
                options.append((off, k))
            off, k = min(options)
            if off > tolerance:
                continue
            a = math.pi * k / DIRS
            ux, uz = math.cos(a), math.sin(a)
            if strip_ok(water, firm, px[i], pz[i], ux, uz, -minus[i, k], plus[i, k], width):
                out.append((float(px[i]), float(pz[i]), ux, uz, float(-minus[i, k]), float(plus[i, k])))
    return out


def make(cand, kind, name):
    """Záznam mostu z místa přechodu (výšky doplní settle)."""
    x, z, ux, uz, low, high = cand
    low, high = low - INTO_BANK, high + INTO_BANK
    length = high - low
    width, _, piece = KINDS[kind]
    return {"id": name, "type": kind, "a": [round(float(x + ux * low), 2), round(float(z + uz * low), 2)],
            "b": [round(float(x + ux * high), 2), round(float(z + uz * high), 2)], "width": width,
            "spans": max(1, round(length / piece))}


def straight(water, x0, z0, x1, z1, kind, name):
    """Most mezi dvěma body daného směru: konce se posunou těsně za hranu vody. None, když mezi nimi voda není."""
    length = math.hypot(x1 - x0, z1 - z0)
    ux, uz = (x1 - x0) / length, (z1 - z0) / length
    width = KINDS[kind][0]
    wet = []
    for i in range(int(length / 0.25) + 1):
        s = i * 0.25
        for side in np.linspace(-width / 2 + 0.1, width / 2 - 0.1, 5):
            x, z = math.floor(x0 + ux * s - uz * side), math.floor(z0 + uz * s + ux * side)
            if 0 <= z < water.shape[0] and 0 <= x < water.shape[1] and water[z, x]:
                wet.append(s)
    if not wet:
        return None
    return make((x0, z0, ux, uz, min(wet), max(wet)), kind, name)


def geometry(bridge):
    (ax, az), (bx, bz) = bridge["a"], bridge["b"]
    length = math.hypot(bx - ax, bz - az)
    return ax, az, (bx - ax) / length, (bz - az) / length, length


def rectangle(bridge, shape, extra=0.0, beyond=0.0):
    """Pole, jejichž střed leží v půdorysu mostu: (řezy, maska, podél, napříč)."""
    ax, az, ux, uz, length = geometry(bridge)
    half = max(bridge["width"], 1.5) / 2 + extra
    pad = half + beyond + 1
    H, W = shape
    x0, x1 = max(0, int(min(ax, bridge["b"][0]) - pad)), min(W, int(max(ax, bridge["b"][0]) + pad) + 1)
    z0, z1 = max(0, int(min(az, bridge["b"][1]) - pad)), min(H, int(max(az, bridge["b"][1]) + pad) + 1)
    zs, xs = np.mgrid[z0:z1, x0:x1]
    along = (xs + 0.5 - ax) * ux + (zs + 0.5 - az) * uz
    side = (zs + 0.5 - az) * ux - (xs + 0.5 - ax) * uz
    return (slice(z0, z1), slice(x0, x1)), (along >= -beyond) & (along <= length + beyond) & (np.abs(side) <= half), along, side


def stamp(grid, bridge, ends="=", keep=""):
    """Půdorys do mapy: nad vodou `B`, konce na břehu znak cesty (ends=None nechá souš být)."""
    zone, mask, _, _ = rectangle(bridge, grid.shape)
    part = grid[zone]
    wet = np.isin(part, ["~", "B"])
    if ends:
        part[mask & ~wet & ~np.isin(part, list(keep) or ["\0"])] = ends
    part[mask & wet] = "B"


def settle(out, bridges, fixed=None):
    """Srovná terén pod konci mostů (celou šířkou, navazuje svahem) a doplní výšky do záznamů. Voda se nemění."""
    H, W = out.shape
    for b in bridges:
        ax, az, ux, uz, length = geometry(b)
        half = b["width"] / 2
        for end in (0, 1):
            ex, ez = (ax, az) if end == 0 else (ax + ux * length, az + uz * length)
            sx, sz = (-ux, -uz) if end == 0 else (ux, uz)     # od mostu do břehu
            x0, x1, z0, z1 = max(0, int(ex - 36)), min(W, int(ex + 37)), max(0, int(ez - 36)), min(H, int(ez + 37))
            zs, xs = np.mgrid[z0:z1, x0:x1]
            along = (xs - ex) * sx + (zs - ez) * sz
            side = np.abs((zs - ez) * sx - (xs - ex) * sz)
            part = out[z0:z1, x0:x1]
            free = np.ones(part.shape, dtype=bool) if fixed is None else ~fixed[z0:z1, x0:x1]
            core = (along >= -1.2) & (along <= 2.2) & (side <= half + 0.8)
            level = float(np.median(part[core & free])) if (core & free).any() else float(np.median(part[core]))
            water_level = b.get("bank")
            if water_level is not None:
                level = min(max(level, water_level), water_level + 0.4)      # víc by na posledním poli cesty udělalo schod
            d = np.hypot(np.maximum(np.maximum(-1.2 - along, along - 2.2), 0), np.maximum(side - half - 0.8, 0))
            reach = 0.38 * d + 0.012 * d * d            # u kraje okna už skoro volno, ať tam nezůstane schod
            land = free & (along > -1.6)
            part[land] = np.clip(part, level - reach, level + reach)[land]
            b["ha" if end == 0 else "hb"] = round(level, 2)
        crown = {"ford": 0.0, "log": 0.0, "plank": 0.12, "draw": 0.0}.get(b["type"])
        if crown is None:
            crown = min(0.35 + 0.012 * length, 0.7) if b["type"] == "wood" else min(0.8 + 0.035 * length, 1.5)
            crown *= b["spans"] > 1
        b["crown"] = round(crown, 2)


def bank_levels(out, grid, bridges):
    """Hladina pod mostem (úroveň břehu u vody) – podle ní se drží výška opěr."""
    for b in bridges:
        zone, mask, _, _ = rectangle(b, grid.shape)
        wet = mask & np.isin(grid[zone], ["B", "~"])
        zz, xx = np.nonzero(wet)
        if len(zz):
            b["bank"] = float(np.median(out[zz + zone[0].start, xx + zone[1].start]))
            b["water"] = round(b["bank"] - 0.35, 2)
            b["bed"] = round(b["water"] - min(2.0, 0.4 + 0.25 * geometry(b)[4]), 2)


def save(path, bridges):
    keys = ("id", "type", "a", "b", "width", "ha", "hb", "crown", "water", "bed", "spans")
    rows = [json.dumps({k: b[k] for k in keys if k in b}, ensure_ascii=False) for b in bridges]
    path.write_text('{"version": 1, "bridges": [\n' + ",\n".join(rows) + "\n]}\n", encoding="utf-8", newline="\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))["bridges"] if path.exists() else []


def shifted(bridge, dx, dz, name):
    return {**bridge, "id": name, "a": [bridge["a"][0] + dx, bridge["a"][1] + dz], "b": [bridge["b"][0] + dx, bridge["b"][1] + dz]}


# ------------------------------------------------------------------ úpravy hotových map

EIGHT = np.ones((3, 3), dtype=int)
ROADS = "=csp"
GATES = "EP\ue16b\ue1a0"


def near(cands, x, z, radius, count=1):
    """Nejlepší místa do vzdálenosti radius: krátký most blízko daného bodu."""
    scored = []
    for c in cands:
        d = math.hypot(c[0] - x, c[1] - z)
        if d <= radius:
            scored.append((c[5] - c[4] + d * 0.6, c))
    scored.sort(key=lambda t: t[0])
    return [c for _, c in scored[:count]]


def ends(bridge, beyond=2.0):
    """Body na souši kousek za oběma konci mostu (sem míří cesta v ose mostu)."""
    ax, az, ux, uz, length = geometry(bridge)
    return (ax - ux * beyond, az - uz * beyond), (ax + ux * (length + beyond), az + uz * (length + beyond))


def carve(grid, points, radius=1.0, ch="=", soft=".,*dkTYAmr_|"):
    """Pěšina po souši podél lomené čáry; vodu a stavby nechá být."""
    H, W = grid.shape
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        steps = int(math.hypot(x1 - x0, z1 - z0) / 0.4) + 1
        for i in range(steps + 1):
            x, z = x0 + (x1 - x0) * i / steps, z0 + (z1 - z0) * i / steps
            for zz in range(int(z - radius - 1), int(z + radius + 2)):
                for xx in range(int(x - radius - 1), int(x + radius + 2)):
                    if 0 <= xx < W and 0 <= zz < H and math.hypot(xx + 0.5 - x, zz + 0.5 - z) <= radius + 0.25 and grid[zz, xx] in soft:
                        grid[zz, xx] = ch


def walk_path(grid, walk, start, goals, limit=60):
    """Nejkratší cesta po souši z pole start na některé z polí goals (množina), přednost má volná plocha."""
    import heapq
    H, W = grid.shape
    s = (int(start[0]), int(start[1]))
    heap, seen, prev = [(0.0, s)], {s: 0.0}, {}
    while heap:
        d, c = heapq.heappop(heap)
        if c in goals:
            path = [c]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return path[::-1]
        if d > limit or d > seen[c]:
            continue
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                n = (c[0] + dx, c[1] + dz)
                if (dx or dz) and 0 <= n[0] < W and 0 <= n[1] < H and walk[n[1], n[0]]:
                    if dx and dz and not (walk[c[1], n[0]] and walk[n[1], c[0]]):
                        continue
                    nd = d + math.hypot(dx, dz) * (0.6 if grid[n[1], n[0]] in ROADS else 1.0)
                    if nd < seen.get(n, 1e9):
                        seen[n] = nd
                        prev[n] = c
                        heapq.heappush(heap, (nd, n))
    return None


def refit(grid, walkable, prefix, protected=None, road_kind="wood"):
    """Nahradí staré mosty (skupiny B bez záznamu) skutečnými: kolmo přes vodu v nejbližším vhodném místě, s cestou
    na oba břehy. Kde vhodné místo není (zub u břehu, louže), B zmizí. walkable(znak) → jde tudy projít."""
    old = grid == "B"
    lab, n = ndimage.label(old, EIGHT)
    if not n:
        return []
    water = np.isin(grid, ["~", "B"])
    walk = np.vectorize(walkable, otypes=[bool])(grid) & ~water
    wet, _ = ndimage.label(water, EIGHT)
    real = np.unique(wet[water & ~old])
    dry = old & ~np.isin(wet, real)          # „most“ na suchu byl jen kus cesty
    grid[dry] = "="
    walk |= dry
    old &= ~dry
    lab[dry] = 0
    water &= ~dry
    grid[old] = "~"
    firm = walk & ~dry if protected is None else walk & ~protected
    cands = candidates(water, firm, reach=22.0, spacing=1, width=2.4)
    bridges = []
    for k in range(1, n + 1):
        zz, xx = np.nonzero(lab == k)
        if not len(zz):
            continue
        shore = ndimage.binary_dilation(lab == k, EIGHT) & walk
        roads, count = ndimage.label(shore & np.isin(grid, list(ROADS)), EIGHT)
        banks = [np.argwhere(roads == i + 1)[0] for i in range(count)]
        limit = 10 + 2.2 * (max(np.ptp(xx), np.ptp(zz)) + 1)      # kratší objížďka kolem tůně je lepší než most
        gate = np.argwhere(ndimage.binary_dilation(lab == k) & np.isin(grid, list(GATES)))
        if len(gate):
            b = _drawbridge(grid, water, lab == k, gate[0], f"{prefix}_{len(bridges):02d}")
            if b:
                bridges.append(b)
                continue
        first = None
        for bz, bx in banks:
            if first is None:
                first = (int(bx), int(bz))
                continue
            now = np.vectorize(walkable, otypes=[bool])(grid)
            path = walk_path(grid, now, (int(bx), int(bz)), {first}, limit)
            if path is None:                        # vodu nejde rozumně obejít → most
                path = _replace(grid, now, cands, bridges, (int(bx), int(bz)), first, f"{prefix}_{len(bridges):02d}", road_kind)
            if path is None:                        # mokřad bez pevných břehů → násep v místě starého mostu
                grid[lab == k] = "="
                break
            carve(grid, [(x + 0.5, z + 0.5) for x, z in path], 0.8)
    return bridges


def _drawbridge(grid, water, group, gate, name):
    """Padací most přes příkop kolmo k bráně; konec a je u brány."""
    zz, xx = np.nonzero(group)
    gz, gx = gate
    dx, dz = np.mean(xx) - gx, np.mean(zz) - gz
    axis = (float(np.sign(dx)), 0.0) if abs(dx) >= abs(dz) else (0.0, float(np.sign(dz)))
    x, z = float(gx) + 0.5, float(gz) + 0.5
    b = straight(water, x, z, x + axis[0] * 14, z + axis[1] * 14, "draw", name)
    if b and geometry(b)[4] <= KINDS["draw"][1]:
        stamp(grid, b, keep="#QEPDhH" + GATES)
        return b
    return None


def _replace(grid, walk, cands, bridges, start, goal, name, kind):
    """Most v místě, přes které je cesta mezi dvěma břehy nejkratší. Zapíše ho a vrátí None, když nejde."""
    mx, mz = (start[0] + goal[0]) / 2, (start[1] + goal[1]) / 2
    for c in near(cands, mx, mz, 16 + math.hypot(start[0] - goal[0], start[1] - goal[1]) / 2, 40):
        b = make(c, kind, name)
        sides = ends(b)
        for one, two in (sides, sides[::-1]):
            before = walk_path(grid, walk, start, {(int(one[0]), int(one[1]))}, 45)
            after = walk_path(grid, walk, (int(two[0]), int(two[1])), {goal}, 45)
            if before and after:
                stamp(grid, b)
                bridges.append(b)
                carve(grid, [(x + 0.5, z + 0.5) for x, z in before], 0.8)
                return after
    return None


def link(grid, bridges, walkable, prefix, min_size=30, reach=16.0, zone=None, still=None, kind=None, width=1.6, main=None):
    """Spojí kusy souše oddělené vodou nejmenším počtem mostů v nejlepších místech (minimální kostra).
    zone = kde se smí stavět. Vrací pole štítků, které zůstaly odříznuté."""
    water = np.isin(grid, ["~", "B"])
    walk = np.vectorize(walkable, otypes=[bool])(grid)
    lab, n = ndimage.label(walk)
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    cands = candidates(water, walk & ~water, reach=reach, spacing=3, width=width, zone=zone, still=still)
    parent = list(range(n + 1))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def side(c, s):
        x, z, ux, uz, low, high = c
        at = low - INTO_BANK if s < 0 else high + INTO_BANK
        return int(lab[math.floor(z + uz * at), math.floor(x + ux * at)])

    placed = [((b["a"][0] + b["b"][0]) / 2, (b["a"][1] + b["b"][1]) / 2) for b in bridges]
    for c in sorted(cands, key=lambda c: c[5] - c[4]):
        i, j = side(c, -1), side(c, 1)
        if not i or not j or root(i) == root(j) or sizes[i] < min_size or sizes[j] < min_size:
            continue
        if any(math.hypot(c[0] - px, c[1] - pz) < 25 for px, pz in placed):
            continue
        b = make(c, kind or kind_for(c[5] - c[4]), f"{prefix}_{len(bridges):03d}")
        bridges.append(b)
        placed.append((c[0], c[1]))
        stamp(grid, b, ends=None)
        parent[root(i)] = root(j)
    return lab, [root(i) for i in range(n + 1)], sizes


def check(name, rows, bridges):
    """Záznamy mostů musí patřit k mapě: každý most stojí na poli B a každé B patří mostu. Jinak se mapa přegenerovala
    a mosty zůstaly staré."""
    grid = np.array([list(r.ljust(max(map(len, rows)))) for r in rows], dtype="<U1")
    deck = np.zeros(grid.shape, dtype=bool)
    for b in bridges:
        zone, mask, _, _ = rectangle(b, grid.shape)
        assert (grid[zone][mask] == "B").any(), f"{name}: most {b['id']} není v mapě, smaž {name}.bridges.json a spusť crossings.py {name}"
        deck[zone] |= mask
    stray = int(((grid == "B") & ~ndimage.binary_dilation(deck, iterations=1)).sum())
    assert stray == 0, f"{name}: {stray} polí B nemá záznam mostu, smaž {name}.bridges.json a spusť crossings.py {name}"


def refit_file(path, walkable):
    """Jednou převede ručně kreslenou mapu regionu na mosty se záznamy (mapa.txt + mapa.bridges.json, výšky doplní hra
    a world.py). Když záznamy už jsou, nic nedělá."""
    target = path.with_suffix(".bridges.json")
    if target.exists():
        bridges = load(target)
        check(path.stem, path.read_text(encoding="utf-8").replace("\r", "").split("\n"), bridges)
        return bridges
    rows = path.read_text(encoding="utf-8").replace("\r", "").rstrip("\n").split("\n")
    width = max(map(len, rows))
    grid = np.array([list(r.ljust(width)) for r in rows], dtype="<U1")
    before = grid.copy()
    bridges = refit(grid, walkable, path.stem)
    lab, roots, sizes = link(grid, bridges, walkable, path.stem, min_size=12, reach=22.0)
    flat = np.zeros((grid.shape[0] + 1, grid.shape[1] + 1))
    bank_levels(flat, grid, bridges)
    settle(flat, bridges)
    path.write_text("\n".join("".join(r) for r in grid) + "\n", encoding="utf-8", newline="\n")
    save(target, bridges)
    big = sorted((int(s) for s in np.bincount(np.array(roots)[lab][lab > 0]) if s >= 12), reverse=True)
    print(path.stem, "mostů", len(bridges), "z", int(ndimage.label(before == "B", EIGHT)[1]), "skupin; kusy souše", big[:8])
    return bridges


if __name__ == "__main__":
    import sys
    from build_maps import OUT, _walkable
    for name in sys.argv[1:]:
        refit_file(OUT / f"{name}.txt", _walkable)

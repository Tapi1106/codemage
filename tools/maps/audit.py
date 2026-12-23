"""Audit hotových map CodeMage; souřadnice nálezů jsou indexy polí (x, z)."""

import argparse
from collections import Counter, deque
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import struct
import sys
from time import perf_counter

import numpy as np
from scipy import ndimage as ndi, sparse
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

import crossings


MAPS = Path(__file__).resolve().parents[2] / "game/data/maps"
FOUR = ndi.generate_binary_structure(2, 1)
EIGHT = np.ones((3, 3), dtype=bool)
CARDINAL = ((0, 1), (1, 0), (-1, 0), (0, -1))  # pořadí při remíze v GridWorld
RING = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))
PAVING = "=cs"
ROADS = PAVING + "p"
GATES = "EP\ue16b\ue1a0"
WALLISH = "#QDYRkw" + GATES
WATER = "~B\ue16a\ue173\ue175\ue178\ue1b0\ue1b1"
BLOCKING = (
    " ]¶#QKwDIHJVFhOM~xuCTYARoNZyzq!\ue196\ue197\ue198\ue19b\ue19c"
    "\ue1a1\ue1a2\ue1a3\ue1a4\ue1a5\ue1a6\ue1a7\ue1a8\ue1a9\ue1ad\ue1ae"
)
WATER_DEPTH = 0.35
# Poloměry značek stamp() a rozměry COLLIDER v GridWorld; počítáme středy polí.
FOOTPRINT = {
    "H": (1, 1), "J": (1, 1), "V": (1, 1), "F": (1, 1),
    "K": (2, 2), "\ue198": (1, 1), "\ue19b": (5, 3), "\ue19c": (1, 2),
    "\ue1a1": (1, 1), "\ue1a2": (10, 8), "\ue1a3": (4, 8), "\ue1a4": (3, 2),
    "\ue1a7": (1, 1), "\ue1a8": (1, 2), "\ue1a9": (1, 2),
}
HOUSES = "HJV\ue198\ue1a1"
CASTLES = "K\ue19b\ue1a2"
GROUND = {ch: ch for ch in ".,*=cs_pdm\ue199\ue19a "}
GROUND.update(dict.fromkeys("HJVh\ue16b+$¤\ue160\ue161", "="))
GROUND.update(dict.fromkeys("FEPOMnluxCo!]¶\ue197\ue198\ue1a0\ue1a1\ue172", "c"))
GROUND.update(dict.fromkeys("#QKwDIqtGWZ%^\ue19b\ue19c\ue1a2\ue1a3\ue1a4\ue1a5\ue1a6\ue1af", "s"))
GROUND.update(dict.fromkeys("N\ue174\ue176\ue177\ue1a7\ue1a8\ue1a9", "."))
GROUND.update(dict.fromkeys("&XYL", "d"))
GROUND.update(dict.fromkeys("\ue1ad\ue1ae", ","))
GROUND.update(dict.fromkeys("\ue1ab\ue1ac", "\ue199"))
GROUND["\ue1aa"] = "\ue19a"
GROUND.update(dict.fromkeys(WATER, "~"))


@dataclass
class Finding:
    kind: str
    x: int
    z: int
    region: str
    value: object
    message: str
    severity: str


@dataclass
class Bridge:
    a: np.ndarray
    b: np.ndarray
    width: float
    kind: str
    name: str
    bounds: list[int] | None = None

    @property
    def length(self):
        return float(np.linalg.norm(self.b - self.a))

    @property
    def axis(self):
        return (self.b - self.a) / self.length

    @property
    def center(self):
        return (self.a + self.b) / 2


def normal(axis):
    return np.array([-axis[1], axis[0]])


def points(mask):
    return np.argwhere(mask)[:, ::-1]


def membership(grid, chars):
    return np.isin(grid, list(chars))


def components(mask):
    labels, count = ndi.label(mask, EIGHT)
    for index, (rows, cols) in enumerate(ndi.find_objects(labels, count), 1):
        yield points(labels[rows, cols] == index) + (cols.start, rows.start)


def thin(mask):
    """Zhang–Suen: střednice širokých pásů při zachování osmisouvislosti."""
    padded = np.pad(mask, 1)
    z, x = np.nonzero(padded)
    while len(x):
        changed = False
        for phase in (0, 1):
            neighbors = [padded[z + dz, x + dx] for dx, dz in RING]
            count = np.count_nonzero(neighbors, axis=0)
            turns = np.count_nonzero(
                [~neighbors[i - 1] & neighbors[i] for i in range(8)], axis=0
            )
            n, e, s, w = neighbors[::2]
            interior = ((n & e & s) | (e & s & w)) if phase == 0 else ((n & e & w) | (n & s & w))
            remove = (count >= 2) & (count <= 6) & (turns == 1) & ~interior
            if remove.any():
                changed = True
                padded[z[remove], x[remove]] = False
                z, x = z[~remove], x[~remove]
        if not changed:
            break
    return padded[1:-1, 1:-1]


def skeleton_graph(skeleton):
    """Diagonální hranu vypusť, pokud ji nahrazují dvě osové hrany."""
    coords = points(skeleton)
    index = np.pad(np.full(skeleton.shape, -1, dtype=np.int32), 1)
    x, z = (coords + 1).T
    index[z, x] = np.arange(len(coords))
    rows, cols, costs = [], [], []
    for dx, dz in ((1, 0), (0, 1), (1, 1), (-1, 1)):
        neighbor = index[z + dz, x + dx]
        valid = neighbor >= 0
        if dx and dz:
            valid &= (index[z + dz, x] < 0) & (index[z, x + dx] < 0)
        rows.extend((index[z[valid], x[valid]], neighbor[valid]))
        cols.extend((neighbor[valid], index[z[valid], x[valid]]))
        costs.extend([np.full(valid.sum(), math.hypot(dx, dz))] * 2)
    graph = sparse.csr_matrix(
        (np.concatenate(costs), (np.concatenate(rows), np.concatenate(cols))),
        shape=(len(coords), len(coords)),
    )
    return coords, graph


def neighbor_ids(graph, node):
    return graph.indices[graph.indptr[node]:graph.indptr[node + 1]]


def fit_legacy_bridge(coords, label):
    # Minimální orientovaný obdélník. Osa nejdelší hrany popíše i šikmý pruh.
    center = coords.mean(axis=0) + 0.5
    angles = np.radians(np.arange(90))
    axes = np.column_stack((np.cos(angles), np.sin(angles)))
    cross = np.column_stack((-axes[:, 1], axes[:, 0]))
    offsets = coords + 0.5 - center
    along, across = offsets @ axes.T, offsets @ cross.T
    spans = np.abs(axes).sum(axis=1)
    index = int(np.argmin((np.ptp(along, axis=0) + spans) * (np.ptp(across, axis=0) + spans)))
    u, v = axes[index], cross[index]
    forward, sideways = along[:, index], across[:, index]
    if np.ptp(forward) < np.ptp(sideways):
        u, v, forward, sideways = v, u, sideways, forward
    mid = center + v * (sideways.min() + sideways.max()) / 2
    border = spans[index] / 2
    bounds = [*coords.min(axis=0).tolist(), *(coords.max(axis=0) + 1).tolist()]
    return Bridge(mid + u * (forward.min() - border), mid + u * (forward.max() + border),
                  float(np.ptp(sideways) + 2 * border), "legacy", str(label), bounds)


class MapAudit:
    def __init__(self, name):
        self.name = name
        rows = (MAPS / f"{name}.txt").read_text(encoding="utf-8-sig").splitlines()
        if not rows or not max(map(len, rows)):
            raise ValueError("Prázdná mapa.")
        self.height, self.width = len(rows), max(map(len, rows))
        self.grid = np.asarray(rows, dtype=f"U{self.width}").view("U1").reshape(self.height, self.width).copy()
        self.grid[self.grid == ""] = " "
        self.findings = []
        self.notes = []
        metadata = self.read_json("json") if name == "world" else {}
        self.sectors = metadata.get("sectors", [])
        self.hamlets = metadata.get("hamlets", [])
        self.region_ids = np.zeros(self.grid.shape, dtype=np.int16)
        for index, sector in enumerate(self.sectors, 1):
            x, z = sector["origin"]
            w, h = sector["size"]
            self.region_ids[z:z + h, x:x + w] = index
        self.bridge_data = self.read_json("bridges.json", optional=True)
        for jetty in (self.read_json("harbour.json", optional=True) or {}).get("bridges", []):      # molo není most: pro kontrolu vody je pod ním řeka
            zone, mask, _, _ = crossings.rectangle(jetty, self.grid.shape)
            self.grid[zone][mask & (self.grid[zone] == "B")] = "~"
        self.vertices = self.read_heights()
        self.water = membership(self.grid, WATER)
        self.road = membership(self.grid, ROADS)
        self.paving = membership(self.grid, PAVING)
        self.walk = ~membership(self.grid, BLOCKING)
        self.walk[self.water & ~(self.grid == "B")] = False
        self.buildings = []
        for x, z in points(membership(self.grid, FOOTPRINT)):
            x, z = int(x), int(z)
            ch = self.grid[z, x]
            front = self.front(x, z, ch)
            xx, zz = self.footprint(x, z, ch, front)
            self.buildings.append((x, z, ch, front, xx, zz))
            self.walk[zz, xx] = False
        self.start, self.reachable = self.walk_from_start()
        self.water_labels, _ = ndi.label(self.water, EIGHT)
        self.water_radius = (ndi.distance_transform_edt(np.pad(self.water, 1))[1:-1, 1:-1]
                             if self.water.any() else np.zeros(self.grid.shape))
        self.lake = self.find_lakes()

    def find_lakes(self):
        # Otevření široké vody jako v D-255, malé kompaktní tůně navíc.
        wide = self.water_radius > 6.3
        lakes = (ndi.distance_transform_edt(~wide) <= 6.3) & self.water if wide.any() else wide
        sizes = np.bincount(self.water_labels.ravel())
        ponds = np.zeros(len(sizes), dtype=bool)
        for index, view in enumerate(ndi.find_objects(self.water_labels), 1):
            rows, cols = view
            if (not 3 <= sizes[index] < 400 or rows.start == 0 or cols.start == 0
                    or rows.stop == self.height or cols.stop == self.width):
                continue
            outline = points(self.water_labels[view] == index)
            eig = np.linalg.eigvalsh(np.cov(outline.T))
            ponds[index] = eig[0] > 0 and eig[1] < 4 * eig[0]
        return lakes | ponds[self.water_labels]

    def read_json(self, suffix, optional=False):
        path = MAPS / f"{self.name}.{suffix}"
        if optional and not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8-sig"))

    def read_heights(self):
        path = MAPS / f"{self.name}.heights"
        if not path.exists():
            self.notes.append("Chybí CMH1, kontroly vyžadující výšky se přeskočily.")
            return None
        data = path.read_bytes()
        if len(data) < 8:
            raise ValueError(f"{path.name}: neúplná hlavička CMH1.")
        magic, width, height = struct.unpack_from("<4sHH", data)
        if magic != b"CMH1" or (width, height) != (self.width + 1, self.height + 1):
            raise ValueError(f"{path.name}: hlavička CMH1 neodpovídá rozměrům mapy.")
        if len(data) != 8 + 2 * width * height:
            raise ValueError(f"{path.name}: nesprávná délka výškových dat.")
        return np.frombuffer(data, dtype="<i2", offset=8).reshape(height, width).astype(np.float32) / 100

    def inside(self, x, z):
        return 0 <= x < self.width and 0 <= z < self.height

    def cell(self, x, z):
        return self.grid[z, x] if self.inside(x, z) else " "

    def ground(self, x, z):
        ch = self.cell(x, z)
        if ch in GROUND:
            return GROUND[ch]
        neighbors = (
            GROUND.get(self.cell(x + dx, z + dz), ".")
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        counts = Counter(g for g in neighbors if g not in " ~")
        return counts.most_common(1)[0][0] if counts else "."

    def report(self, kind, x, z, value, message, severity="error"):
        x, z = int(x), int(z)
        region = "příroda"
        if self.inside(x, z) and (i := self.region_ids[z, x]):
            region = self.sectors[i - 1]["name"]
        self.findings.append(Finding(kind, x, z, region, value, message, severity))

    def front(self, x, z, ch):
        if ch == "\ue198":
            north, south = (self.ground(x, z + d) in PAVING and self.cell(x, z + d) not in tuple("h#QTYAR") for d in (-2, 2))
            return (0, -1) if north and not south else (0, 1)
        if ch in "\ue1a1\ue1a7\ue1a8\ue1a9":
            grades = {g: 3 for g in PAVING} | {"p": 1, ".": 1}

            def score(d):                      # stejně jako GridWorld.street_rotation: dvorek ani hradba nejsou ulice
                total = 0
                for k in (2, 3):
                    if self.cell(x + d[0] * k, z + d[1] * k) in tuple("h#QTYAR"):
                        break
                    total += grades.get(self.ground(x + d[0] * k, z + d[1] * k), 0)
                return total
            return max(CARDINAL, key=score)
        if ch in "\ue1a2\ue1a3\ue1a4":
            reach = {"\ue1a2": 10, "\ue1a3": 9, "\ue1a4": 3}[ch]
            return max(CARDINAL, key=lambda d: sum(
                self.ground(x + d[0] * k, z + d[1] * k) in PAVING for k in range(reach, reach + 3)
            ))
        return 0, 1

    def footprint(self, x, z, ch, front):
        rx, rz = FOOTPRINT[ch]
        area = set()

        def add_box(cx, cz, sx, sz):
            area.update((i, j) for j in range(max(0, cz - sz), min(self.height, cz + sz + 1))
                        for i in range(max(0, cx - sx), min(self.width, cx + sx + 1)))

        add_box(x, z, rx, rz)
        # Otočený model může přesahovat neotočenou značku ve zdrojové mapě.
        if front[0] and ch in "\ue1a2\ue1a3\ue1a4\ue1a8\ue1a9":
            add_box(x, z, rz, rx)
        if ch == "\ue1a2":
            for sx, sz in {(rx, rz), (rz, rx)} if front[0] else {(rx, rz)}:
                for dx in (-sx, sx):
                    for dz in (-sz, sz):
                        add_box(x + dx, z + dz, 1, 1)
        xx, zz = np.asarray(sorted(area)).T
        return xx, zz

    def walk_from_start(self):
        starts = points(self.grid == "@")
        for index, sector in enumerate(self.sectors, 1):
            if sector["name"] == "village":
                village = starts[self.region_ids[starts[:, 1], starts[:, 0]] == index]
                if len(village):
                    starts = village
                break
        if not len(starts):
            self.notes.append("Chybí start @, dosažitelnost se nevyhodnotila.")
            return None, np.zeros(self.walk.shape, dtype=bool)
        x, z = starts[0]
        if not self.walk[z, x]:
            self.notes.append("Start @ je uvnitř překážky, hráč z něj nemůže vyjít.")
            return (int(x), int(z)), np.zeros(self.walk.shape, dtype=bool)
        seed = np.zeros(self.walk.shape, dtype=bool)
        seed[z, x] = True
        return (int(x), int(z)), ndi.binary_propagation(seed, structure=FOUR, mask=self.walk)

    def near(self, mask, xy, radius):
        x, z = xy
        x0, x1 = max(0, math.floor(x - radius)), min(self.width, math.ceil(x + radius) + 1)
        z0, z1 = max(0, math.floor(z - radius)), min(self.height, math.ceil(z + radius) + 1)
        if x1 <= x0 or z1 <= z0:
            return False
        zz, xx = np.ogrid[z0:z1, x0:x1]
        return bool(np.any((mask[z0:z1, x0:x1] != 0) & ((xx + 0.5 - x)**2 + (zz + 0.5 - z)**2 <= radius**2)))

    def water_axis(self, xy, label):
        x, z = np.floor(xy).astype(int)
        x0, x1 = max(0, x - 12), min(self.width, x + 13)
        z0, z1 = max(0, z - 12), min(self.height, z + 13)
        if not label or x1 <= x0 or z1 <= z0:
            return None
        local = points(self.water_labels[z0:z1, x0:x1] == label) + (x0 + 0.5, z0 + 0.5)
        local = local[np.linalg.norm(local - xy, axis=1) <= 12]
        if len(local) < 8:
            return None
        spread, axes = np.linalg.eigh(np.cov(local.T))
        return axes[:, -1] if spread[-1] > 1.65 * spread[0] else None

    def water_width(self, xy, direction, label):
        """Souvislý mokrý interval řezu procházející středem přechodu."""
        steps = np.arange(-100, 100.25, 0.25)
        sample = np.floor(xy + steps[:, None] * direction).astype(int)
        x, z = sample.T
        valid = (x >= 0) & (x < self.width) & (z >= 0) & (z < self.height)
        wet = np.zeros(len(sample), dtype=bool)
        wet[valid] = self.water_labels[z[valid], x[valid]] == label
        middle = len(steps) // 2
        if not wet[middle]:
            return None
        lo = np.flatnonzero(~wet[:middle])
        hi = np.flatnonzero(~wet[middle:])
        if not len(lo) or not len(hi):
            return None
        lo, hi = lo[-1], middle + hi[0]
        if not valid[lo] or not valid[hi]:
            return None
        return (lo + 0.5 - middle) * 0.25, (hi - 0.5 - middle) * 0.25

    def bank(self, end, outward, legacy):
        steps = np.arange(0.10, 2.61, 0.25) if legacy else (0.0,)
        for step in steps:
            x, z = np.floor(end + step * outward).astype(int)
            if self.inside(x, z) and self.walk[z, x] and not self.water[z, x]:
                return (int(x), int(z))
            if self.cell(x, z) != "B":
                break
        return None

    def bank_detour(self, start, end, limit):
        if sum(abs(i - j) for i, j in zip(start, end)) > limit:
            return None
        queue = deque([(start, 0)])
        seen = {start}
        while queue:
            (x, z), distance = queue.popleft()
            if (x, z) == end:
                return distance
            for dx, dz in CARDINAL:
                nx, nz = x + dx, z + dz
                if distance + 1 + abs(nx - end[0]) + abs(nz - end[1]) > limit:
                    continue
                if ((nx, nz) not in seen and self.inside(nx, nz)
                        and self.walk[nz, nx] and not self.water[nz, nx]):
                    seen.add((nx, nz))
                    queue.append(((nx, nz), distance + 1))
        return None


    def bridge_records(self, labels, covered):
        if not isinstance(self.bridge_data, dict) or self.bridge_data.get("version") != 1:
            raise ValueError("Nepodporovaný formát bridges.json (očekává se verze 1).")
        records = []
        ids = set()
        for row in self.bridge_data["bridges"]:
            name, kind = row["id"], row["type"]
            a, b = np.asarray(row["a"], dtype=float), np.asarray(row["b"], dtype=float)
            width = float(row["width"])
            bridge = Bridge(a, b, width, kind, name)
            if (a.shape != (2,) or b.shape != (2,) or not np.isfinite([a, b]).all()
                    or not math.isfinite(width) or width <= 0 or bridge.length <= 0
                    or name in ids or kind not in {"wood", "stone", "draw", "ford", "plank", "log"}):
                raise ValueError(f"Neplatný nebo duplicitní záznam mostu {name!r}.")
            ids.add(name)
            margin = abs(normal(bridge.axis)) * width / 2
            lo = np.maximum(0, np.minimum(a, b) - margin).astype(int)
            hi = np.minimum((self.width, self.height), np.ceil(np.maximum(a, b) + margin)).astype(int)
            zz, xx = np.mgrid[lo[1]:max(lo[1], hi[1]), lo[0]:max(lo[0], hi[0])]
            relative = np.stack((xx + 0.5 - a[0], zz + 0.5 - a[1]), axis=-1)
            along = relative @ bridge.axis
            across = relative @ normal(bridge.axis)
            box = (along >= 0) & (along <= bridge.length) & (abs(across) <= width / 2)
            inside = box & (labels[zz, xx] > 0)
            covered[zz[inside], xx[inside]] += 1
            records.append((bridge, xx, zz, box, inside))
        return records

    def audit_bridges(self):
        bridge_tiles = self.grid == "B"
        labels, _ = ndi.label(bridge_tiles, EIGHT)
        bridge_views = ndi.find_objects(labels)
        if self.bridge_data is None:
            bridges = []
            for index, (rows, cols) in enumerate(bridge_views, 1):
                coords = points(labels[rows, cols] == index) + (cols.start, rows.start)
                bridge = fit_legacy_bridge(coords, index)
                bridges.append(bridge)
                area = bridge.length * bridge.width
                # Plocha obálky počítá i roztřepené hrany na březích. U krátkých
                # pruhů tolerujeme rasterizaci a nejvýše několik chybějících polí.
                if (len(coords) > 3 and area - len(coords) > max(3, 0.32 * area)
                        or bridge.width > 6 and bridge.length < 2 * bridge.width):
                    x, z = np.floor(bridge.center).astype(int)
                    self.report("bridge_irregular", x, z,
                                {"fields": len(coords), "envelope_m2": round(area, 1), "bounds": bridge.bounds},
                                "Skupina B nevyplňuje jeden rovný pruh.")
        else:
            covered = np.zeros(self.grid.shape, dtype=np.int32)
            records = self.bridge_records(labels, covered)
            bridges = []
            for bridge, xx, zz, box, inside in records:
                bridges.append(bridge)
                missing = int(np.count_nonzero(box & self.water[zz, xx] & ~inside))
                duplicated = int(np.count_nonzero(inside & (covered[zz, xx] > 1)))
                fragments = ndi.label(inside, EIGHT)[1]
                extra = 0
                for index in np.unique(labels[zz[inside], xx[inside]]):
                    # Část skupiny pokrytá jiným záznamem patří jinému mostu.
                    rows, cols = bridge_views[index - 1]
                    extra += int(np.count_nonzero((labels[rows, cols] == index) & (covered[rows, cols] == 0)))
                if missing or duplicated or fragments != 1 or extra:
                    x, z = np.floor(bridge.center).astype(int)
                    self.report("bridge_irregular", x, z,
                                {"id": bridge.name, "missing": missing, "extra": extra,
                                 "shared": duplicated, "fragments": fragments},
                                "Půdorys B nad vodou neodpovídá obdélníku záznamu mostu.")
            for coords in components(bridge_tiles & (covered == 0)):
                x, z = coords[len(coords) // 2]
                # Chybný přesah už patří k mostu, zcela nepřiřazená skupina je vlastní vada.
                index = labels[z, x]
                rows, cols = bridge_views[index - 1]
                if not np.any((labels[rows, cols] == index) & (covered[rows, cols] > 0)):
                    self.report("bridge_irregular", x, z, len(coords), "Skupina B nemá záznam v bridges.json.")
                self.report("road_in_water", x, z, len(coords), "Přechod přes vodu leží mimo evidované mosty.")

        by_water = {}
        for bridge in bridges:
            label, wet = self.audit_bridge(bridge)
            if label:
                by_water.setdefault(label, []).append((bridge, wet))
        for group in by_water.values():
            centers = np.asarray([bridge.center for bridge, _ in group])
            for i, j in sorted(cKDTree(centers).query_pairs(25)):
                left, a = group[i]
                right, b = group[j]
                # Zabraňuje párování přechodů v odlišných ramenech meandru.
                if not self.water_connected_nearby(a, b):
                    continue
                middle = (left.center + right.center) / 2
                x, z = np.floor(middle).astype(int)
                self.report("bridges_close", x, z,
                            {"bridges": [left.name, right.name],
                             "distance_m": round(float(np.linalg.norm(left.center - right.center)), 1)},
                            "Dva mosty přes stejný úsek vody leží nejvýše 25 m od sebe.", "warning")

    def water_connected_nearby(self, a, b):
        ax, az = np.floor(a).astype(int)
        bx, bz = np.floor(b).astype(int)
        x0, x1 = max(0, min(ax, bx) - 6), min(self.width, max(ax, bx) + 7)
        z0, z1 = max(0, min(az, bz) - 6), min(self.height, max(az, bz) + 7)
        wet = self.water[z0:z1, x0:x1]
        start = np.zeros(wet.shape, dtype=bool)
        start[az - z0, ax - x0] = True
        nearby = ndi.binary_propagation(start, structure=EIGHT, mask=wet)
        return nearby[bz - z0, bx - x0]

    def audit_bridge(self, bridge):
        legacy = bridge.kind == "legacy"
        x, z = np.floor(bridge.center).astype(int)
        common = {"id": bridge.name, "length_m": round(bridge.length, 2), "width_m": round(bridge.width, 2),
                  "a": bridge.a.round(2).tolist(), "b": bridge.b.round(2).tolist()}
        if bridge.bounds is not None:
            common["bounds"] = bridge.bounds
        banks = [self.bank(bridge.a, -bridge.axis, legacy), self.bank(bridge.b, bridge.axis, legacy)]
        detour = self.bank_detour(*banks, math.floor(2.5 * bridge.length)) if all(banks) else None
        if not all(banks) or detour is not None:
            self.report("bridge_no_banks", x, z, common | {"banks": banks, "detour_m": detour},
                        "Konce osy mostu nespojují dva různé pochozí břehy.")
        if bridge.kind not in {"log", "plank", "ford"}:
            has_road = [self.near(self.paving, end, 6) for end in (bridge.a, bridge.b)]
            if not all(has_road):
                self.report("bridge_no_road", x, z, common | {"road_at_ends": has_road},
                            "Alespoň u jednoho konce mostu chybí cesta nebo dlažba do 6 m.")
        # Střed obálky nepravidelného B může ležet na suchu. Vzorek vybereme
        # nejblíže ke středu osy, případně mimo osu v jeho okolí.
        lo = np.maximum(0, (x - 5, z - 5))
        hi = np.minimum((self.width, self.height), (x + 6, z + 6))
        local = points(self.water[lo[1]:hi[1], lo[0]:hi[0]]) + lo + 0.5 if np.all(hi > lo) else []
        crossing = None
        label = 0
        wet = None
        if len(local):
            wet = local[np.argmin(np.linalg.norm(local - bridge.center, axis=1))]
            wx, wz = np.floor(wet).astype(int)
            label = int(self.water_labels[wz, wx])
            axis = self.water_axis(wet, label)
            if self.lake[wz, wx]:
                self.report("bridge_over_lake", x, z, common | {"water_radius_m": round(self.water_radius[wz, wx], 1)},
                            "Most přechází stojatou nebo příliš širokou vodu pro určení směru proudu.", "warning")
                # U jezerního zálivu bez směru toku pomůže nejkratší souvislý
                # řez vodou. Dlouhý přechod přes záliv podél jeho délky je stále vada.
                if bridge.length > 26:
                    sections = [self.water_width(wet, np.array([math.cos(a), math.sin(a)]), label)
                                for a in np.linspace(0, np.pi, 16, endpoint=False)]
                    widths = [b - a for section in sections if section is not None for a, b in [section]]
                    crossing = min(widths, default=None)
            elif axis is not None:
                angle = math.degrees(math.acos(np.clip(abs(bridge.axis @ axis), 0, 1)))
                if angle < 70:
                    self.report("bridge_along_river", x, z, common | {"angle_deg": round(angle, 1)},
                                "Osa mostu svírá s místním směrem řeky úhel menší než 70°.")
                if section := self.water_width(wet, normal(axis), label):
                    crossing = section[1] - section[0]
        if bridge.length > 60 or (crossing is not None and bridge.length > max(1.6 * crossing, crossing + 5.0)):
            self.report("bridge_too_long", x, z, common | {"water_width_m": None if crossing is None else round(crossing, 1)},
                        "Délka mostu překračuje 60 m nebo 1,6násobek naměřené šířky vody.")
        return label, wet

    def report_patches(self, kind, mask, metric, message):
        for coords in components(mask):
            xx, zz = coords.T
            score = metric[zz, xx]
            x, z = coords[np.argmax(score)]
            self.report(kind, x, z, {"fields": len(coords), "maximum": round(float(score.max()), 2)}, message)

    def audit_roads(self):
        path = self.grid == "="
        if not self.sectors and not path.any():
            return
        coords, graph = skeleton_graph(thin(self.road | (self.grid == "B")))
        degrees = np.diff(graph.indptr)
        entrances = membership(self.grid, GATES + "B\ue190\ue191\ue192")
        entrances |= self.occupied
        for n in np.flatnonzero(degrees <= 1):
            x, z = coords[n]
            if self.region_ids[z, x] or not self.near(path, (x + 0.5, z + 0.5), 1):
                continue
            if min(x, z, self.width - 1 - x, self.height - 1 - z) <= 3:
                continue
            if self.near(entrances, (x + 0.5, z + 0.5), 4):
                continue
            if self.near(self.region_ids, (x + 0.5, z + 0.5), 4):
                continue
            length, junction = self.branch_length(graph, degrees, n)
            if junction and length <= 6:
                continue
            self.report("road_dead_end", x, z,
                        {"branch_m": round(length, 1), "neighbors": int(degrees[n])},
                        "Cesta v přírodě končí mimo stavbu, bránu, křižovatku a okraj regionu.")

    @staticmethod
    def branch_length(graph, degrees, start):
        prev, node, length = -1, start, 0.0
        while True:
            if node != start and degrees[node] != 2:
                return length, degrees[node] > 2
            neighbors = neighbor_ids(graph, node)
            next_node = next((int(i) for i in neighbors if i != prev), None)
            if next_node is None or next_node == start:
                return length, False
            length += float(graph[node, next_node])
            prev, node = node, next_node

    def audit_road_heights(self, low, high, grade, level):
        self.report_patches("road_step", self.road & (grade > 0.6001), grade,
                            "Sklon trojúhelníku na cestě je větší než 0,6 m/m.")
        if not self.water.any():
            return
        xx, zz = points(self.road & ndi.binary_dilation(self.water, structure=EIGHT)).T
        mismatch = np.full(len(xx), np.inf)
        for dx, dz in RING:
            wx, wz = xx + dx, zz + dz
            valid = (wx >= 0) & (wz >= 0) & (wx < self.width) & (wz < self.height)
            i = np.flatnonzero(valid)
            i = i[self.water[wz[i], wx[i]]]
            water_level = level[wz[i], wx[i]]
            diff = np.maximum(abs(low[zz[i], xx[i]] - water_level), abs(high[zz[i], xx[i]] - water_level))
            mismatch[i] = np.minimum(mismatch[i], diff)
        wet = np.zeros(self.grid.shape, dtype=bool)
        matched = mismatch <= 0.061  # lokální hladina je odhadnutá z výšek v cm
        wet[zz[matched], xx[matched]] = True
        gaps = np.zeros(self.grid.shape, dtype=np.float32)
        gaps[zz[matched], xx[matched]] = mismatch[matched]
        self.report_patches("road_in_water", wet, gaps,
                            "Všechny čtyři vrcholy cesty leží v úrovni sousední hladiny.")


    def audit_buildings(self):
        claims = np.zeros(self.grid.shape, dtype=np.int16)
        for _, _, _, _, xx, zz in self.buildings:
            claims[zz, xx] += 1
        self.occupied = claims > 0
        self.slope_regions = {}
        for x, z, ch, front, xx, zz in self.buildings:
            name = f"U+{ord(ch):04X}" if ord(ch) > 127 else ch
            for kind, selection, message in (
                ("building_in_water", self.water[zz, xx], "Část půdorysu stavby leží ve vodě."),
                ("building_on_road", self.road[zz, xx], "Část půdorysu stavby překrývá cestu nebo dlažbu."),
                ("building_overlap", claims[zz, xx] > 1, "Půdorys stavby se překrývá s další stavbou."),
            ):
                if selection.any():
                    self.report(kind, x, z, {"tile": name, "fields": int(selection.sum()),
                                             "example": [int(xx[selection][0]), int(zz[selection][0])]}, message)
            if ch not in HOUSES:
                continue
            if self.start is not None and not self.door_access(x, z, front, xx, zz):
                self.report("building_door_blocked", x, z, {"tile": name, "front": front, "range_m": 3},
                            "Před průčelím domu chybí pochozí místo dosažitelné ze startu hráče.")
            if self.vertices is not None:
                # Střed pole je x+0,5 / z+0,5; 9 m proto obsahuje 10 vrcholů na každou osu.
                patch = self.vertices[max(0, z - 4):z + 6, max(0, x - 4):x + 6]
                span = round(float(np.ptp(patch)), 2)
                region_id = self.region_ids[z, x]
                region = self.sectors[region_id - 1]["name"] if region_id else "příroda"
                stats = self.slope_regions.setdefault(region, Counter())
                stats["houses"] += 1
                if span > 1.5:
                    severity = "error" if span > 2.5 else "warning"
                    stats[severity] += 1
                    self.report("house_on_slope", x, z, {"tile": name, "height_range_m": span},
                                "Rozdíl výšek vrcholů v okolí 9 × 9 m překračuje 1,5 m.", severity)

    def door_access(self, x, z, front, xx, zz):
        dx, dz = front
        reach = int(np.max((xx - x) * dx + (zz - z) * dz))
        for side in (-1, 0, 1):
            for depth in range(reach + 1, reach + 4):
                nx, nz = x + dx * depth - dz * side, z + dz * depth + dx * side
                if not self.inside(nx, nz) or not self.walk[nz, nx]:
                    break
                if self.reachable[nz, nx]:
                    return True
        return False

    def audit_landmarks(self):
        for x, z in points(membership(self.grid, GATES)):
            north_south = sum(self.cell(x, z + side) in WALLISH for side in (-1, 1))
            west_east = sum(self.cell(x + side, z) in WALLISH for side in (-1, 1))
            dx, dz = (1, 0) if north_south > west_east else (0, 1)
            sides = []
            for side in (-1, 1):
                sides.append(next((k for k in range(1, 5)
                                   if self.cell(x + side * dx * k, z + side * dz * k) in PAVING), None))
            if None in sides:
                self.report("gate_road", x, z, {"axis": [dx, dz], "road_distances_m": sides},
                            "Na ose průchodu brány chybí do 4 m cesta nebo dlažba na jedné či obou stranách.")
            if self.start is not None and not self.reachable[z, x]:
                self.report("unreachable", x, z, {"target": "brána", "start": self.start},
                            "K bráně se nedá dojít ze startu hráče.")
        if self.start is None:
            return
        for x, z, ch, front, xx, zz in self.buildings:
            if ch in CASTLES and not self.door_access(x, z, front, xx, zz):
                self.report("unreachable", x, z, {"target": "hrad", "start": self.start},
                            "K průčelí hradu se nedá dojít ze startu hráče.")
        for sector in self.sectors:
            ox, oz = sector["origin"]
            w, h = sector["size"]
            self.audit_destination(ox + w // 2, oz + h // 2, f"střed regionu {sector['name']}")
        for x, z in self.hamlets:
            self.audit_destination(x, z, "osada")

    def audit_destination(self, x, z, name):
        # Cíl je bod oblasti; střed může ležet na objektu a pochozí okolí je
        # potřeba najít dřív, než se porovná s komponentou hráčova startu.
        candidates = []
        for dz in range(-4, 5):
            for dx in range(-4, 5):
                nx, nz = x + dx, z + dz
                if self.inside(nx, nz) and self.walk[nz, nx] and dx**2 + dz**2 <= 16:
                    candidates.append((dx**2 + dz**2, nx, nz))
        closest = min((entry[0] for entry in candidates), default=None)
        if not any(self.reachable[nz, nx] for d, nx, nz in candidates if d == closest):
            self.report("unreachable", x, z, {"target": name, "start": self.start},
                        "K bodu oblasti se nedá dojít ze startu hráče.")

    def audit_terrain(self):
        h = self.vertices
        a, b, c, d = h[:-1, :-1], h[:-1, 1:], h[1:, 1:], h[1:, :-1]
        grade = np.maximum(np.hypot(b - a, c - b), np.hypot(c - d, d - a))
        low = np.minimum(np.minimum(a, b), np.minimum(c, d))
        high = np.maximum(np.maximum(a, b), np.maximum(c, d))
        level = (a + c) / 2 - WATER_DEPTH
        self.audit_road_heights(low, high, grade, level)
        rocks = membership(self.grid, "Rr")
        rock_fraction = ndi.uniform_filter(rocks.astype(np.float32), 15, mode="constant")
        area_fraction = ndi.uniform_filter(np.ones(self.grid.shape, dtype=np.float32), 15, mode="constant")
        self.report_patches("terrain_break",
                            (grade > 1.2001) & ~rocks & (self.grid != " ") & (rock_fraction < 0.05 * area_fraction),
                            grade, "Souvislý shluk mimo skalnatý terén obsahuje sklon větší než 1,2 m/m.")
        for x, z, ch, _, _, _ in self.buildings:
            if ch == "\ue1a2":
                self.audit_castle(x, z)
        return level

    def audit_castle(self, x, z):
        angle = np.arange(16) * (2 * np.pi / 16)
        distance = np.arange(0, 121, 5)
        xx = x + 0.5 + np.cos(angle)[:, None] * distance
        zz = z + 0.5 + np.sin(angle)[:, None] * distance
        valid = (xx >= 0) & (xx <= self.width) & (zz >= 0) & (zz <= self.height)
        heights = np.full(xx.shape, np.nan)
        ix = np.minimum(xx[valid].astype(int), self.width - 1)
        iz = np.minimum(zz[valid].astype(int), self.height - 1)
        u, v = xx[valid] - ix, zz[valid] - iz
        a = self.vertices[iz, ix]
        c = self.vertices[iz + 1, ix + 1]
        corner = np.where(u >= v, self.vertices[iz, ix + 1], self.vertices[iz + 1, ix])
        heights[valid] = a + (corner - a) * abs(u - v) + (c - a) * np.minimum(u, v)
        drop = (heights[:, :-4] - heights[:, 4:]) / 20
        steep = int(np.count_nonzero(np.any(drop > 0.35, axis=1)))
        if steep > 4:
            profile = [
                [int(r), round(float(np.mean(column[np.isfinite(column)])), 2)
                 if np.isfinite(column).any() else None]
                for r, column in zip(distance, heights.T)
            ]
            self.report("castle_cone", x, z, {"steep_directions": steep, "mean_profile_m": profile},
                        "V okolí hradu terén padá o více než 0,35 m/m na 20 m ve více než čtyřech směrech.")

    def audit_rivers(self, level):
        river = self.water & ~self.lake
        if not river.any():
            return
        self.audit_shores(river)
        coords, graph = skeleton_graph(thin(river))
        if not len(coords):
            return
        xx, zz = coords.T
        total, groups = connected_components(graph, directed=False)
        degrees = np.diff(graph.indptr)
        widths = self.water_radius[zz, xx]
        edge = np.minimum.reduce([xx, zz, self.width - 1 - xx, self.height - 1 - zz])
        outlets = (edge <= widths + 2)
        if self.lake.any():
            lake_distance = ndi.distance_transform_edt(~self.lake)
            outlets |= lake_distance[zz, xx] <= widths + 3
        heights = level[zz, xx] if level is not None else np.zeros(len(coords))
        peaks = np.full(total, -np.inf)
        np.maximum.at(peaks, groups, heights)
        terminals = np.flatnonzero(degrees <= 1)
        for node in terminals:
            # Vynecháme krátké slepé větve vzniklé ztenčením záhybů břehu.
            length, junction = self.branch_length(graph, degrees, node)
            if outlets[node] or length < 10 or (junction and length < 3 * widths[node] + 8):
                continue
            x, z = coords[node]
            high_tip = level is not None and heights[node] >= max(12, peaks[groups[node]] - 2)
            if not (high_tip or self.river_source(graph, heights, widths, node, level is not None)):
                self.report("river_dead_end", x, z,
                            {"tip_width_m": round(float(2 * widths[node]), 1), "branch_m": round(length, 1)},
                            "Střednice řeky končí na souši mimo jezero, okraj mapy a pravděpodobný pramen.", "warning")
        if level is None:
            return
        # Jeden odtok na komponentu, přednost mají známá ústí a jejich hladina.
        # Směr je odvozený z topologie, aby místní výškový zlom nemohl obrátit šipku proudu.
        rank = np.lexsort((heights, degrees > 1, ~outlets, groups))
        roots = rank[np.unique(groups[rank], return_index=True)[1]]
        assert len(roots) == total
        distance, previous, _ = dijkstra(graph, indices=roots, min_only=True, return_predecessors=True)
        uphill, valley = [], []
        for node in np.flatnonzero(np.isfinite(distance) & (distance >= 12)):
            first = previous[node]
            if first < 0 or int(distance[first] // 8) == int(distance[node] // 8):
                continue
            downstream = node
            while previous[downstream] >= 0 and distance[node] - distance[downstream] < 16:
                downstream = previous[downstream]
            rise = float(heights[downstream] - heights[node])
            if rise > 0.05 and distance[node] - distance[downstream] >= 12:
                uphill.append((node, rise))
            x, z = coords[node]
            center = coords[node] + 0.5
            label = self.water_labels[z, x]
            axis = self.water_axis(center, label)
            if axis is None:
                continue
            lower = self.valley_drop(center, normal(axis), label, float(heights[node]), level)
            if lower > 0.30:
                valley.append((node, lower))
        self.report_river_segments("river_uphill", coords, groups, uphill,
                                   "Odhadovaný průtok míří proti stoupající hladině.", "rise_m")
        self.report_river_segments("river_not_in_valley", coords, groups, valley,
                                   "Země 15–40 m od břehu leží nejméně o 0,3 m níž než hladina řeky.", "drop_m")

    @staticmethod
    def river_source(graph, heights, widths, node, has_height):
        prev, end, distance = -1, node, 0.0
        while distance < 15:
            candidates = [i for i in neighbor_ids(graph, end) if i != prev]
            if len(candidates) != 1:
                break
            nxt = candidates[0]
            distance += float(graph[end, nxt])
            prev, end = end, nxt
        if end == node:
            return False
        fall = heights[node] - heights[end]
        mountain = has_height and heights[node] >= 12 and fall >= 0.3
        tapered = widths[node] <= 1.5 and widths[end] >= 1.35 * widths[node] and fall >= -0.1
        return mountain or tapered

    def valley_drop(self, center, across, label, surface, level):
        section = self.water_width(center, across, label)
        if section is None:
            return 0
        low = surface
        for side, bank in zip((-1, 1), section):
            sample = np.floor(center + (bank + side * np.arange(15, 41))[:, None] * across).astype(int)
            xx, zz = sample.T
            valid = (xx >= 0) & (xx < self.width) & (zz >= 0) & (zz < self.height)
            xx, zz = xx[valid], zz[valid]
            land = ~self.water[zz, xx] & (self.grid[zz, xx] != " ")
            if land.any():
                # Na souši se posuzuje zem, u level jsme odečetli hloubku hladiny.
                low = min(low, float(level[zz[land], xx[land]].min() + WATER_DEPTH))
        return surface - low

    def report_river_segments(self, kind, coords, groups, samples, message, metric):
        if not samples:
            return
        nodes = np.asarray([node for node, _ in samples])
        xy = coords[nodes]
        pairs = cKDTree(xy).query_pairs(18, output_type="ndarray")
        first, second = pairs.T
        same = groups[nodes[first]] == groups[nodes[second]]
        graph = sparse.csr_matrix((np.ones(int(same.sum())), (first[same], second[same])),
                                  shape=(len(nodes), len(nodes)))
        count, segment = connected_components(graph, directed=False)
        scores = np.asarray([value for _, value in samples])
        for i in range(count):
            indices = np.flatnonzero(segment == i)
            top = indices[np.argmax(scores[indices])]
            x, z = xy[top]
            self.report(kind, x, z, {metric: round(float(scores[top]), 2), "samples": len(indices)},
                        message, "warning")

    def audit_shores(self, river):
        # Čtyřsousední břeh nemíchá dva břehy úzké řeky do jednoho pásu.
        bank = river & ndi.binary_dilation(~self.water, structure=FOUR)
        padded = np.pad(bank, 1)
        x, z = (points(bank) + 1).T
        for dx, dz in ((1, 0), (0, 1), (1, 1), (-1, 1)):
            starts = ~padded[z - dz, x - dx]
            step = math.hypot(dx, dz)
            for sx, sz in zip(x[starts], z[starts]):
                span = 1
                while padded[sz + span * dz, sx + span * dx]:
                    span += 1
                length = (span - 1) * step
                if length > 40:
                    self.report("river_stairs", sx - 1, sz - 1,
                                {"length_m": round(length, 1), "end": [int(sx - 1 + (span - 1) * dx),
                                                                         int(sz - 1 + (span - 1) * dz)]},
                                "Břeh řeky drží stejný osový nebo úhlopříčný směr déle než 40 m.", "warning")

    def run(self):
        if self.bridge_data is None:
            self.notes.append("Chybí bridges.json, mosty se posoudily podle skupin B.")
        self.audit_buildings()
        self.audit_bridges()
        self.audit_roads()
        self.audit_landmarks()
        level = self.audit_terrain() if self.vertices is not None else None
        self.audit_rivers(level)
        self.findings.sort(key=lambda f: (f.kind, f.region, f.z, f.x))


def counts(findings):
    return dict(sorted(Counter(finding.kind for finding in findings).items()))


def print_results(audit, duration, limit):
    print(f"\n{audit.name} · {audit.width} × {audit.height} · {duration:.2f} s")
    for note in audit.notes:
        print(f"  {note}")
    for finding in audit.findings[:limit]:
        measurement = json.dumps(finding.value, ensure_ascii=False, separators=(",", ":"))
        severity = "CHYBA" if finding.severity == "error" else "VAROVÁNÍ"
        print(f"{severity} {finding.kind} ({finding.x}, {finding.z}) [{finding.region}] "
              f"{measurement}  {finding.message}")
    if limit is not None and limit < len(audit.findings):
        print(f"  Zobrazeno {limit} z {len(audit.findings)} nálezů.")
    totals = counts(audit.findings)
    if audit.sectors:
        regions = {
            region: counts([f for f in audit.findings if f.region == region])
            for region in [s["name"] for s in audit.sectors] + ["příroda"]
        }
    else:
        regions = {}
    print("Druh\tCelkem" + "".join(f"\t{region}" for region in regions))
    for kind, count in totals.items():
        print(f"{kind}\t{count}" + "".join(f"\t{entries.get(kind, 0)}" for entries in regions.values()))
    print(f"Celkem\t{len(audit.findings)}" + "".join(f"\t{sum(e.values())}" for e in regions.values()))
    if audit.slope_regions:
        print("Domy na svahu\tDomy\tVarování\tChyby")
        for region, entry in sorted(audit.slope_regions.items()):
            print(f"{region}\t{entry['houses']}\t{entry['warning']}\t{entry['error']}")
    return {
        "map": audit.name, "size": [audit.width, audit.height], "seconds": round(duration, 3),
        "start": audit.start, "notes": audit.notes, "counts": totals, "regions": regions,
        "house_slopes": audit.slope_regions, "findings": [asdict(f) for f in audit.findings],
    }


def main():
    parser = argparse.ArgumentParser(description="Prověří hotová data map CodeMage.")
    parser.add_argument("maps", metavar="mapa", nargs="*", default=["world"])
    parser.add_argument("--json", metavar="soubor", type=Path, help="Zapíše všechna zjištění do JSON.")
    parser.add_argument("--limit", metavar="N", type=int, help="Omezí výpis jednotlivých nálezů na mapu.")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 0:
        parser.error("--limit musí být nezáporné číslo.")
    if args.json and any(args.json.resolve() == (MAPS / f"{name}.{suffix}").resolve()
                         for name in set(args.maps) | {"world"}
                         for suffix in ("txt", "heights", "json", "bridges.json")):
        parser.error("--json nesmí přepsat vstupní data mapy.")
    results = []
    failed = False
    for name in args.maps:
        start = perf_counter()
        try:
            if not name or Path(name).name != name or name in {".", ".."}:
                raise ValueError("Zadej název mapy bez cesty a přípony.")
            audit = MapAudit(name)
            audit.run()
            results.append(print_results(audit, perf_counter() - start, args.limit))
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"{name}: {error}", file=sys.stderr)
            failed = True
    if args.json:
        try:
            args.json.write_text(json.dumps({"maps": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except OSError as error:
            parser.exit(1, f"{error}\n")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

"""Lidé při práci a veslice na vodě (D-277).

Čte hotový svět (world.txt, výšky, přístavy, obyvatele měst) a nic v něm nemění. Píše game/data/work_life.json:
pracující lidi (souřadnice světa, směr, kam pracují) a trasy veslic po volné vodě.
Spuštění po mapách a town_life.py: py -3.12 tools/data/work_life.py
"""
import functools
import heapq
import json
import math
from pathlib import Path
import random
import struct
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "maps"))
import crossings
from build_maps import BLOCKING_CH
from harbours import Harbour, WATER_DEPTH
from town_content import WORK_TALK
from town_life import QUIET

DATA = Path(__file__).resolve().parents[2] / "game" / "data"
MAPS = DATA / "maps"
HOUSES = "HJVFOM"
GREAT = "\ue1a5\ue1a6\ue1a7\ue1a8\ue1a9\ue1ad\ue1ae"            # hrady, chrámy a hradby
PAVED, GRASS = "=cs", ".,d_m"
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))
# povolání: co má být blízko a do kolika metrů (None = stačí domy), na čem stojí, nejmenší osada (pole domů)
JOBS = {
    "smith": (HOUSES, 7, PAVED + GRASS, 8), "woodcutter": ("TYA", 9, GRASS, 1), "farmer": ("", 2.5, PAVED + GRASS, 1),
    "carpenter": (HOUSES, 6, PAVED + GRASS, 4), "sweeper": (HOUSES, 6, PAVED, 12), "cook": ("M" + HOUSES, 6, PAVED, 14),
    "bard": ("M" + HOUSES, 10, PAVED, 20), "trainee": ("Q#", 9, PAVED + GRASS, 20),
    "miner": ("Rr", 1.6, PAVED + GRASS, 1), "fisher": ("~", 1.6, PAVED + GRASS, 1),
    "washer": (HOUSES, 7, PAVED + GRASS, 1), "baker": (HOUSES, 5, PAVED + GRASS, 6), "potter": (HOUSES, 6, PAVED + GRASS, 6),
    "painter": (HOUSES, 12, PAVED + GRASS, 10), "weaver": (HOUSES, 5, PAVED + GRASS, 6), "grinder": (HOUSES, 6, PAVED + GRASS, 8),
    "shepherd": (HOUSES, 24, GRASS, 1), "milker": (HOUSES, 14, GRASS, 1), "gardener": (HOUSES, 8, GRASS, 1),
    "mason": (HOUSES, 9, PAVED + GRASS, 14), "scribe": (HOUSES, 8, PAVED, 20), "alchemist": (HOUSES, 8, PAVED + GRASS, 14),
    "archer": ("Q#", 14, PAVED + GRASS, 14), "juggler": ("M" + HOUSES, 10, PAVED, 20), "wellman": (HOUSES, 10, PAVED + GRASS, 1),
    "beekeeper": (HOUSES, 16, GRASS, 1), "adept": (HOUSES, 14, PAVED + GRASS, 12), "loader": (HOUSES, 8, PAVED + GRASS, 6),
    "henwife": (HOUSES, 9, PAVED + GRASS, 1),
}
SHORE = ("fisher", "miner", "farmer")                      # stojí přímo u vody, skály a pole
RURAL = ("woodcutter", "farmer", "washer", "shepherd", "milker", "gardener", "wellman", "beekeeper", "henwife", "miner", "fisher")
APART = 6                       # rozestup pracujících lidí
SAME = 20                       # rozestup stejného povolání
CROWD = (200, 7, 135), (0, 1, 13)                          # domů aspoň, lidí jednoho povolání, lidí celkem
HAMLET_WORKERS, HAMLET_WALKERS = 6, 5
ROUTES, LONGEST = 24, 120


class World:
    def __init__(self) -> None:
        rows = [r for r in (MAPS / "world.txt").read_text(encoding="utf-8").split("\n") if r]
        self.grid = np.array([list(r) for r in rows], dtype="<U1")
        raw = (MAPS / "world.heights").read_bytes()
        w, h = struct.unpack("<HH", raw[4:8])
        self.heights = np.frombuffer(raw[8:8 + w * h * 2], dtype="<i2").reshape(h, w) / 100.0
        self.meta = json.loads((MAPS / "world.json").read_text(encoding="utf-8"))
        open_ground = ~np.isin(self.grid, list(BLOCKING_CH) + list(" ~|" + HOUSES + GREAT))
        labels, _ = ndimage.label(open_ground)
        start = np.argwhere(self.grid == "@")[0]
        self.reached = labels == labels[tuple(start)]
        self.taken = np.zeros(self.grid.shape, dtype=bool)
        self.taken |= ~np.isin(self.grid, list(QUIET + " pg"))            # postavy, truhly, průchody a monstra z map
        for x, z in self._people():
            self.taken[int(z), int(x)] = True

    def _people(self):
        origins = {s["name"]: s["origin"] for s in self.meta["sectors"]}
        towns = json.loads((DATA / "towns.json").read_text(encoding="utf-8"))["maps"]
        for name, town in towns.items():
            for who in town["folk"] + town["vendors"]:
                yield who["cell"][0] + origins[name][0], who["cell"][1] + origins[name][1]
        for path in (DATA / "field_quests.json", DATA / "town_quests.json"):
            for q in json.loads(path.read_text(encoding="utf-8")):
                for key in ("contact", "site"):
                    if q["map"] in origins:
                        yield q[key][0] + origins[q["map"]][0], q[key][1] + origins[q["map"]][1]
        for place in self.meta["wild"]:
            yield place["pos"]


@functools.cache
def _near(chars):
    return ndimage.distance_transform_edt(~np.isin(_GRID[0], list(chars)))


_GRID = []


def near(grid, chars):
    """Vzdálenost k nejbližšímu poli některého druhu (počítá se jednou)."""
    _GRID[:] = [grid]
    return _near(chars)


def stamp(mask, x, z, reach):
    mask[max(0, z - reach):z + reach + 1, max(0, x - reach):x + reach + 1] = True


def walkers(world, rnd):
    """Pár lidí na cestách každé osady; chodí stejně jako měšťané (town_life.gd)."""
    street = world.reached & np.isin(world.grid, list(PAVED))
    out = []
    for hx, hz in world.meta["hamlets"]:
        cells = [(int(x) + hx - 24, int(z) + hz - 24) for z, x in np.argwhere(street[hz - 24:hz + 25, hx - 24:hx + 25])]
        rnd.shuffle(cells)
        chosen = []
        for x, z in cells:
            if len(chosen) < HAMLET_WALKERS and not world.taken[z - 1:z + 2, x - 1:x + 2].any() and all(math.hypot(x - a, z - b) > 6 for a, b in chosen):
                chosen.append((x, z))
        for x, z in chosen:
            world.taken[z, x] = True
            out.append({"cell": [x, z], "job": rnd.choice(["farmer", "farmer", "folk"])})
    return out


def workers(world, rnd):
    grid = world.grid
    homes = near(grid, HOUSES)
    settled, count = ndimage.label(homes < 13)
    size = ndimage.sum(np.isin(grid, list(HOUSES)), settled, range(count + 1))[settled]
    clear = ndimage.minimum_filter(world.reached & ~np.isin(grid, list("B~")), size=3)      # kolem je kam šlápnout
    level = ndimage.maximum_filter(world.heights, 4) - ndimage.minimum_filter(world.heights, 4) < 0.55
    level = level[:grid.shape[0], :grid.shape[1]]
    apart = ndimage.distance_transform_cdt(~world.taken, "chessboard")
    house = np.isin(grid, list(HOUSES))
    hidden = np.zeros(grid.shape, dtype=bool)               # dům na jih od něj by ho kameře zakryl
    for what, deep, wide in (house, 6, 2), (np.isin(grid, list(GREAT)), 15, 4):
        for dz in range(1, deep + 1):
            for dx in range(-wide, wide + 1):
                hidden |= np.roll(what, (-dz, dx), (0, 1))
    roadside = near(grid, PAVED) <= 4                       # pracují u cest, kde je hráč potká
    usual = level & (apart >= 3) & (homes > 2.2) & ~hidden
    busy = np.zeros(grid.shape, dtype=bool)
    same = {job: np.zeros(grid.shape, dtype=bool) for job in JOBS}

    def try_place(job, zone, most):
        chars, reach, ground, least = JOBS[job]
        top, left, bottom, right = zone
        cut = np.s_[top:bottom, left:right]
        shore = job in SHORE
        good = (near(grid, chars)[cut] <= reach) & np.isin(grid[cut], list(ground)) & usual[cut] & ~busy[cut] & ~same[job][cut] & (homes[cut] < 40)
        good &= world.reached[cut] if shore else clear[cut]
        if not shore and job != "woodcutter":
            good &= (size[cut] >= least) & (roadside[cut] | (job == "shepherd"))
        cells = [(int(x) + left, int(z) + top) for z, x in np.argwhere(good)]
        rnd.shuffle(cells)
        done = 0
        for x, z in cells:
            if done >= most:
                break
            look = None if busy[z, x] or same[job][z, x] else facing(x, z, chars if shore else None)
            if look is None:
                continue
            stamp(busy, x, z, APART - 1)
            stamp(same[job], x, z, SAME)
            found.append({"job": job, "at": [x, z], "look": look})
            done += 1
        return done

    def fill(name, zone, jobs, most, total):
        """Kolečka po jednom člověku od každého povolání, dokud je kam a dokud není plno."""
        before = len(found)
        jobs = list(jobs)
        rnd.shuffle(jobs)
        for _ in range(most):
            for job in list(jobs):
                if len(found) - before < total and not try_place(job, zone, 1):
                    jobs.remove(job)
        print(f"{name:14} {len(found) - before}")

    def facing(x, z, chars):
        """Kam se otočí: k vodě, skále a poli, jinak tam, kde má dva metry místa na špalek."""
        for dx, dz in ((1, 0), (-1, 0)) if chars == "~" or chars is None else SIDES:
            ahead = [grid[z + dz * k, x + dx * k] for k in (1, 2)]
            if chars and (ahead[0] in chars or ahead[1] in chars) and (chars != "~" or ahead[1] == "~" and grid[z + dz * 3, x + dx * 3] == "~"):
                return [dx, dz]
            if chars is None and all(ch in PAVED + GRASS for ch in ahead):
                return [dx, dz]
        return None

    found = []
    for s in world.meta["sectors"]:
        (x, z), (w, h) = s["origin"], s["size"]
        houses = int(house[z:z + h, x:x + w].sum())
        if houses:
            most, total = next(row[1:] for row in CROWD if houses >= row[0])
            fill(f"{s['name']} ({houses})", (z, x, z + h, x + w), JOBS, most, total)
    for x, z in world.meta["hamlets"]:
        fill("osada", (z - 30, x - 30, z + 31, x + 31), RURAL, 1, HAMLET_WORKERS)
    everywhere = (0, 0, *grid.shape)
    try_place("fisher", everywhere, 14)
    try_place("woodcutter", everywhere, 14)
    return found


def routes(world, rnd):
    """Trasy veslic: od břehu osady po volné vodě co nejdál, středem řeky, mimo mosty, mola a ostatní lodě."""
    harbour = json.loads((MAPS / "world.harbour.json").read_text(encoding="utf-8"))
    water = Harbour(world.grid.copy(), world.heights, crossings.load(MAPS / "world.bridges.json") + harbour["bridges"])
    free = water.wet & (water.depth > 2.4) & (water.near_bridge > 5)
    zz, xx = np.mgrid[0:free.shape[0], 0:free.shape[1]]
    for b in harbour["boats"]:
        reach = b.get("course", 0.0) + b["size"][0] / 2 + 3.4
        x0, x1, z0, z1 = (int(max(0, v)) for v in (b["x"] - reach, b["x"] + reach + 1, b["z"] - reach, b["z"] + reach + 1))
        part = np.hypot(xx[z0:z1, x0:x1] + 0.5 - b["x"], zz[z0:z1, x0:x1] + 0.5 - b["z"]) < reach
        free[z0:z1, x0:x1] &= ~part
    labels, _ = ndimage.label(free)
    sizes = np.bincount(labels.ravel())
    town = near(world.grid, HOUSES)
    starts = np.argwhere(free & (town < 60) & (sizes[labels] > 260))
    order = list(range(len(starts)))
    rnd.shuffle(order)
    order.sort(key=lambda i: int(town[tuple(starts[i])] // 15))
    made = []
    for i in order:
        if len(made) >= ROUTES:
            break
        z, x = map(int, starts[i])
        if any(min(math.hypot(x - p[0], z - p[2]) for p in r["path"]) < 75 for r in made):
            continue
        path = longest(free, water.depth, x, z)
        if path is None:
            continue
        path = smooth(path, free)
        if path is None or any(math.hypot(p[0] - q[0], p[1] - q[2]) < 12 for p in path for r in made for q in r["path"]):
            continue
        points = [[round(px, 2), round(water.bank(px, pz) - WATER_DEPTH, 2), round(pz, 2)] for px, pz in path]
        if any(abs(a[1] - b[1]) > 0.12 for a, b in zip(points, points[1:])):         # peřeje
            continue
        made.append({"path": points, "variant": len(made) % 3})
    return made


def longest(free, depth, x, z):
    """Dijkstra s přirážkou u břehu; vrátí cestu k nejvzdálenějšímu dosažitelnému místu."""
    dist, back, heap = {(x, z): 0.0}, {}, [(0.0, x, z)]
    end = None
    while heap:
        d, cx, cz = heapq.heappop(heap)
        if d > dist[(cx, cz)]:
            continue
        if d > LONGEST:
            break
        end = (cx, cz)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                to = (cx + dx, cz + dz)
                if to == (cx, cz) or not (0 <= to[1] < free.shape[0] and 0 <= to[0] < free.shape[1]) or not free[to[1], to[0]]:
                    continue
                cost = d + math.hypot(dx, dz) * (1.0 + 1.5 / float(depth[to[1], to[0]]))
                if cost < dist.get(to, 1e9):
                    dist[to] = cost
                    back[to] = (cx, cz)
                    heapq.heappush(heap, (cost, *to))
    path = [end]
    while path[-1] in back:
        path.append(back[path[-1]])
    return path if len(path) > 34 else None


def smooth(path, free):
    """Zaoblená trasa po 2,5 metru; každý bod i s okolím veslic musí zůstat na volné vodě."""
    line = np.array(path, dtype=float) + 0.5
    for _ in range(3):
        padded = np.pad(line, ((4, 4), (0, 0)), mode="edge")
        line = np.stack([np.convolve(padded[:, k], np.ones(9) / 9, mode="valid") for k in (0, 1)], axis=1)
    gone = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    if gone[-1] < 28:
        return None
    marks = np.linspace(0, gone[-1], max(12, round(gone[-1] / 2.5)))
    points = [(float(np.interp(m, gone, line[:, 0])), float(np.interp(m, gone, line[:, 1]))) for m in marks]
    return points if all(free[int(z), int(x)] for x, z in points) else None


def main() -> None:
    world = World()
    strollers = walkers(world, random.Random(27702))
    people = workers(world, random.Random(27700))
    boats = routes(world, random.Random(27701))
    talk = {job: [{"cs": cs, "en": en} for cs, en in lines] for job, lines in WORK_TALK.items()}
    dump = lambda rows: ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    (DATA / "work_life.json").write_text('{"talk": %s,\n"workers": [\n%s\n],\n"boats": [\n%s\n],\n"walkers": [\n%s\n]}\n' % (json.dumps(talk, ensure_ascii=False, indent=1), dump(people), dump(boats), dump(strollers)),
                                         encoding="utf-8", newline="\n")
    jobs = [p["job"] for p in people]
    print("chodců v osadách", len(strollers), "pracujících", len(people), {j: jobs.count(j) for j in JOBS}, "veslic", len(boats), [round(len(b["path"]) * 2.5) for b in boats])


if __name__ == "__main__":
    main()

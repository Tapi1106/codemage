"""Jeden velký svět (D-223, D-227): všechny regiony v jedné mapě a volná příroda mezi nimi.

Spuštění (po build_maps.py a kingdoms.py; výšky původních regionů z tools/heights_dump.gd v heights_cache/):
    python tools/maps/world.py            (celý svět, přes 15 minut)
    python tools/maps/world.py --finish   (jen voda, břehy, sklon cest a plácky pod domy na hotových datech)
Výstup do game/data/maps/: world.txt, world.heights (CMH1), world.json (regiony, stráže, místa v přírodě,
arény, dominanty), world_lod.png (barvy dálky a mapy světa) a world_field_sites.json (úkoly v přírodě).

Rozložení (D-227): 16 regionů leží v kruhu kolem Síně Rady uprostřed (pořadí příběhu po směru hodin). Mezi nimi
je otevřená krajina – lesy, louky, jezera, řeky, kopce, osady, zříceniny, tábory nepřátel a poklady – kam se dá
volně jít. Okraj světa tvoří neprostupné hory. Regiony mají nepravidelný obrys (D-228), který se s krajinou
prolíná, a hranice je otevřená (D-229): hráč chodí, kam chce, postup vedou úkoly. Část polních úkolů regionu se
odehrává v okolní přírodě.
"""
from __future__ import annotations

import heapq
import json
import math
import random
import re
import struct
from pathlib import Path

import numpy as np
from scipy import ndimage

import water

ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT / "game" / "data" / "maps"
SCENES = ROOT / "game" / "scenes" / "main"
CACHE = Path(__file__).resolve().parent / "heights_cache"

ORDER = ["village", "forest", "mountains", "city", "swamp", "abyss", "citadel", "tower", "core",
         "compiler_gate", "headers_city", "warehouses", "memory_forge", "court", "tool_workshop", "academy", "council_hall"]
CENTER = "council_hall"
GAP = 170           # volná krajina mezi sousedními regiony v kruhu
RIM = 150           # hory a kraj kolem kruhu regionů
TERRITORY = 110     # okolí regionu, které patří k jeho datům (úkoly, mapa, navigace) – viz Game.world_mode
TRAVEL = ""
BOSS = ""
HOUSE = ""
WHEAT, VEG, FURROWS, BARN, MILL = "", "", "", "", ""
LANDMARKS = set("")
BLOCKING = set("]¶#QKwDIHJVFhOM~xuCTYARoNZyzq!"
               "")
WILD_QUEST_ACTIONS = ("scout", "hunt", "cache", "trial")
WILD_QUESTS_PER_REGION = 6


# ------------------------------------------------------------------ vstupy

def parse_scene(name: str) -> dict:
    text = (SCENES / f"{name}.tscn").read_text(encoding="utf-8")

    def val(key, default=None):
        m = re.search(rf"^{key} = (.+)$", text, re.M)
        return m.group(1) if m else default

    def color(s):
        m = re.match(r"Color\(([^)]*)\)", s or "")
        return [float(v) for v in m.group(1).split(",")] if m else None

    def vec(s):
        m = re.match(r"Vector3\(([^)]*)\)", s or "")
        return [float(v) for v in m.group(1).split(",")] if m else None

    portals = []
    for item in re.findall(r"\{([^}]*)\}", val("portals", "[]")):
        entry = {}
        for key, value in re.findall(r'"(\w+)": ("[^"]*"|Vector3\([^)]*\))', item):
            entry[key] = vec(value) if value.startswith("Vector3") else value.strip('"')
        portals.append(entry)
    cfg = {"scene": f"res://scenes/main/{name}.tscn", "region": int(val("region", "1")),
           "music": (val("music", '"village"') or '"village"').strip('"'), "portals": portals}
    for key in ("ambient_energy", "sun_energy", "fog_density", "torch_energy"):
        v = val(key)
        if v is not None:
            cfg[key] = float(v)
    for key in ("ambient_color", "sun_color", "fog_color"):
        v = color(val(key))
        if v:
            cfg[key] = v
    return cfg


def read_heights(name: str, w: int, h: int) -> np.ndarray:
    path = MAPS / f"{name}.heights"
    if not path.exists():
        path = CACHE / f"{name}.heights"
    data = path.read_bytes()
    hw, hh = struct.unpack("<HH", data[4:8])
    arr = np.frombuffer(data[8:8 + hw * hh * 2], dtype="<i2").reshape(hh, hw) / 100.0
    out = np.zeros((h + 1, w + 1))
    out[:min(hh, h + 1), :min(hw, w + 1)] = arr[:h + 1, :w + 1]
    return out


def value_noise(w, h, cell, rnd):
    gw, gh = w // cell + 3, h // cell + 3
    grid = np.array([[rnd.random() for _ in range(gw)] for _ in range(gh)])
    zs, xs = np.mgrid[0:h, 0:w]
    fx, fz = xs / cell, zs / cell
    x0, z0 = fx.astype(int), fz.astype(int)
    tx, tz = fx - x0, fz - z0
    tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)
    a = grid[z0, x0] * (1 - tx) + grid[z0, x0 + 1] * tx
    b = grid[z0 + 1, x0] * (1 - tx) + grid[z0 + 1, x0 + 1] * tx
    return a * (1 - tz) + b * tz


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def dist_to(mask: np.ndarray) -> np.ndarray:
    """Vzdálenost k nejbližší buňce masky."""
    if not mask.any():
        return np.full(mask.shape, 1e6)
    return ndimage.distance_transform_edt(~mask)


# ------------------------------------------------------------------ rozložení

def load_sectors():
    sectors = []
    for name in ORDER:
        rows = (MAPS / f"{name}.txt").read_text(encoding="utf-8").splitlines()
        w = max(len(r) for r in rows)
        rows = [r.ljust(w, " ") for r in rows]
        s = {"name": name, "rows": rows, "w": w, "h": len(rows), "cfg": parse_scene(name), "west": None, "east": None}
        for z, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch in TRAVEL:
                    s["west" if x < w / 2 else "east"] = (x, z)
        sectors.append(s)
    return sectors


def layout(sectors):
    """Kruh po směru hodin od vesnice (jihozápad), Síň Rady uprostřed."""
    ring = [s for s in sectors if s["name"] != CENTER]
    spans = [math.hypot(s["w"], s["h"]) * 0.62 + GAP for s in ring]
    circumference = sum(spans)
    radius = circumference / (2 * math.pi)
    rx, rz = radius * 1.12, radius * 1.0
    angle = math.radians(140)     # vesnice vlevo dole
    for s, span in zip(ring, spans):
        step = span / circumference * 2 * math.pi
        angle += step * 0.5
        s["cx"], s["cz"] = rx * math.cos(angle), rz * math.sin(angle)
        angle += step * 0.5
    center = next(s for s in sectors if s["name"] == CENTER)
    center["cx"], center["cz"] = 0.0, 0.0
    min_x = min(s["cx"] - s["w"] / 2 for s in sectors)
    min_z = min(s["cz"] - s["h"] / 2 for s in sectors)
    for s in sectors:
        s["ox"] = int(round(s["cx"] - s["w"] / 2 - min_x)) + RIM
        s["oz"] = int(round(s["cz"] - s["h"] / 2 - min_z)) + RIM
    W = max(s["ox"] + s["w"] for s in sectors) + RIM
    H = max(s["oz"] + s["h"] for s in sectors) + RIM
    for a in sectors:
        for b in sectors:
            if a is b:
                continue
            gap_x = max(b["ox"] - (a["ox"] + a["w"]), a["ox"] - (b["ox"] + b["w"]))
            gap_z = max(b["oz"] - (a["oz"] + a["h"]), a["oz"] - (b["oz"] + b["h"]))
            assert max(gap_x, gap_z) >= 60, f"regiony {a['name']} a {b['name']} jsou moc blízko"
    return W, H


# ------------------------------------------------------------------ tvar regionu (D-228)

BLEND = ".,*dTYAkrR_m"   # znaky, které se na hranici regionu prolínají s krajinou
GROUND_CHARS = set(".,*dmscp_=\ue199\ue19a")
NATURE = set(".,*dTYAkrR_m=~|cspXLt\ue199\ue19a\ue1aa\ue1ab\ue1ac\ue1ad\ue1ae\ue1af ")


def region_shape(s, field, travel, rnd):
    """Nepravidelný obrys regionu uvnitř jeho obdélníku: zaoblený tvar s vlnitým okrajem a výběžky kolem
    všeho důležitého (postavy, stavby, truhly, místa úkolů, cesty k východům). Příroda regionu za obrysem
    ustoupí krajině světa, takže regiony nejsou čtverce."""
    w, h = s["w"], s["h"]
    zs, xs = np.mgrid[0:h, 0:w]
    u = (xs + 0.5 - w / 2) / (w / 2 - 1.5)
    v = (zs + 0.5 - h / 2) / (h / 2 - 1.5)
    theta = np.arctan2(v, u)
    p1, p2, p3 = (rnd.random() * 6.28 for _ in range(3))
    radius = 0.93 + 0.07 * np.sin(3 * theta + p1) + 0.045 * np.sin(5 * theta + p2) + 0.03 * np.sin(9 * theta + p3)
    expo = 2.7
    shape = (np.abs(u) ** expo + np.abs(v) ** expo) ** (1 / expo) < radius
    content = np.zeros((h, w), dtype=bool)
    for z, row in enumerate(s["rows"]):
        for x, ch in enumerate(row):
            if ch not in NATURE:
                content[z, x] = True
    for q in field:
        if q["map"] != s["name"]:
            continue
        for key in ("site", "contact"):
            x, z = int(q[key][0]), int(q[key][1])
            if 0 <= x < w and 0 <= z < h:
                content[z, x] = True
    stone = travel.get(s["name"], {}).get("stone")
    if stone:
        content[int(stone[1]), int(stone[0])] = True
    for side in ("west", "east"):
        if s[side]:
            tx, tz = s[side]
            xs_ = range(0, min(w, tx + 30)) if side == "west" else range(max(0, tx - 30), w)
            for x in xs_:
                content[max(0, tz - 1):tz + 2, x] = True
    keep = ndimage.binary_dilation(content, iterations=4)
    shape = shape | keep
    shape = ndimage.binary_closing(np.pad(shape, 8), iterations=7)[8:-8, 8:-8]
    shape = ndimage.binary_fill_holes(shape)
    blur = ndimage.gaussian_filter(shape.astype(float), 2.2)
    shape = (blur > 0.5) | keep
    # ostrůvky (statek v rohu mapy, truhla u kraje) připoj k hlavnímu tvaru pásem podél spojnice
    for _ in range(6):
        lab, n = ndimage.label(shape)
        if n <= 1:
            break
        sizes = ndimage.sum(shape, lab, range(1, n + 1))
        main = 1 + int(np.argmax(sizes))
        cz, cx = ndimage.center_of_mass(lab == main)
        for k in range(1, n + 1):
            if k == main:
                continue
            iz, ix = ndimage.center_of_mass(lab == k)
            steps = int(max(abs(ix - cx), abs(iz - cz))) + 1
            for t in range(steps + 1):
                x = int(round(ix + (cx - ix) * t / steps))
                z = int(round(iz + (cz - iz) * t / steps))
                shape[max(0, z - 4):z + 5, max(0, x - 4):x + 5] = True
        shape = ndimage.binary_fill_holes(shape)
    return shape, content


# ------------------------------------------------------------------ krajina

def build():
    rnd = random.Random(22701)
    sectors = load_sectors()
    W, H = layout(sectors)
    print("svět", W, "x", H, f"({W * H / 1e6:.1f} km²)")

    field = json.loads((ROOT / "game" / "data" / "field_quests.json").read_text(encoding="utf-8"))
    travel = json.loads((MAPS / "travel.json").read_text(encoding="utf-8"))
    owner = np.full((H, W), -1, dtype=np.int16)
    for i, s in enumerate(sectors):
        s["shape"], s["content"] = region_shape(s, field, travel, rnd)
        view = owner[s["oz"]:s["oz"] + s["h"], s["ox"]:s["ox"] + s["w"]]
        view[s["shape"]] = i
    inside = owner >= 0
    d_sector = dist_to(inside)
    # území regionu (podle vzdálenosti k jeho obdélníku) – komu patří tábory, poklady a úkoly v přírodě
    zs, xs = np.mgrid[0:H, 0:W]
    best = np.full((H, W), 1e9)
    territory = np.zeros((H, W), dtype=np.int16)
    for i, s in enumerate(sectors):
        dx = np.maximum(np.maximum(s["ox"] - xs, xs - (s["ox"] + s["w"] - 1)), 0)
        dz = np.maximum(np.maximum(s["oz"] - zs, zs - (s["oz"] + s["h"] - 1)), 0)
        d = np.hypot(dx, dz)
        closer = d < best
        best[closer] = d[closer]
        territory[closer] = i
    rim = np.minimum(np.minimum(xs, W - 1 - xs), np.minimum(zs, H - 1 - zs)).astype(float)

    n_forest = value_noise(W + 1, H + 1, 60, rnd)
    n_detail = value_noise(W + 1, H + 1, 9, rnd)
    n_lake = value_noise(W + 1, H + 1, 110, rnd)
    n_hill = value_noise(W + 1, H + 1, 45, rnd) * 0.65 + value_noise(W + 1, H + 1, 16, rnd) * 0.35
    rand = np.random.default_rng(22701).random((H, W))

    # --- D-230: krajina jako ve skutečnosti – pohoří, údolí, řeky tekoucí podle spádu, jezera v kotlinách,
    # okolí podle regionu (u Hor skály a jehličnany, u Bažiny mokřady, u vesnic pole)
    rim_v = np.pad(rim, ((0, 1), (0, 1)), mode="edge")
    zv, xv = np.mgrid[0:H + 1, 0:W + 1]
    d_sector_v = np.pad(d_sector, ((0, 1), (0, 1)), mode="edge")
    # vliv regionů na okolní krajinu
    BIOME = {"mountains": "high", "citadel": "high", "tower": "high", "core": "high",
             "swamp": "wet", "abyss": "wet", "memory_forge": "wet",
             "forest": "wood", "warehouses": "wood", "compiler_gate": "wood", "tool_workshop": "wood",
             "village": "farm", "academy": "farm", "court": "farm", "council_hall": "farm",
             "city": "valley", "headers_city": "valley"}
    weight = {b: np.zeros((H + 1, W + 1)) for b in ("high", "wet", "wood", "farm", "valley")}
    for s in sectors:
        dx = np.maximum(np.maximum(s["ox"] - xv, xv - (s["ox"] + s["w"])), 0)
        dz = np.maximum(np.maximum(s["oz"] - zv, zv - (s["oz"] + s["h"])), 0)
        weight[BIOME[s["name"]]] = np.maximum(weight[BIOME[s["name"]]], smoothstep(300.0, 40.0, np.hypot(dx, dz)))
    n_range = value_noise(W + 1, H + 1, 260, rnd)
    n_ridge = value_noise(W + 1, H + 1, 70, rnd)
    ridged = (1.0 - np.abs(2.0 * n_ridge - 1.0)) ** 2.2
    ranges = smoothstep(0.5, 0.8, n_range + 0.25 * weight["high"]) * ridged * (55.0 + 35.0 * weight["high"])
    ranges *= smoothstep(45.0, 170.0, d_sector_v)            # pohoří nezasahují až k regionům
    base = 4.0 + 14.0 * smoothstep(0.3, 0.95, n_hill) + 2.0 * n_detail
    base += 10.0 * weight["high"] * n_hill - 5.0 * weight["wet"] - 3.0 * weight["valley"]
    gap = np.exp(-((xv - W * 0.55) / 90.0) ** 2) * (zv > H * 0.6)   # průlom v horách: odtok vody na jihu
    rim_mount = 75.0 * smoothstep(RIM * 0.75, 6.0, rim_v) * (1.0 - 0.97 * gap)
    macro = base + ranges + rim_mount - 12.0 * gap * smoothstep(RIM, 0.0, rim_v)
    # celý kraj se mírně svažuje k odtoku na jihu, ať voda teče a nevznikají obří bezodtoká jezera
    macro += 0.04 * np.hypot(xv - W * 0.55, zv - H)

    # regiony sedí v krajině: vlastní reliéf + posun na průměrnou výšku okolí
    region_h = np.zeros((H + 1, W + 1))
    has = np.zeros((H + 1, W + 1), dtype=bool)
    for s in sectors:
        vert = np.zeros((s["h"] + 1, s["w"] + 1), dtype=bool)
        for dz_ in (0, 1):
            for dx_ in (0, 1):
                vert[dz_:dz_ + s["h"], dx_:dx_ + s["w"]] |= s["shape"]
        rh = read_heights(s["name"], s["w"], s["h"])
        sl = (slice(s["oz"], s["oz"] + s["h"] + 1), slice(s["ox"], s["ox"] + s["w"] + 1))
        pv = np.pad(vert, 12)
        ring = ndimage.binary_dilation(pv, iterations=12) & ~pv
        win = macro[s["oz"] - 12:s["oz"] + s["h"] + 13, s["ox"] - 12:s["ox"] + s["w"] + 13]
        s["offset"] = float(np.median(win[ring])) - float(np.median(rh[vert & ~ndimage.binary_erosion(vert, iterations=3)]))
        region_h[sl][vert] = (rh + s["offset"])[vert]
        has[sl] |= vert
    d_has, idx = ndimage.distance_transform_edt(~has, return_indices=True)
    nearest_region = region_h[idx[0], idx[1]]
    blend = smoothstep(2.0, 45.0, d_has)
    out = np.where(has, region_h, nearest_region * (1 - blend) + macro * blend)

    # --- voda: zaplavení od odtoku (priority flood) v hrubé mřížce 2×2, regiony jsou překážka
    C = 2
    hc = out[:H:C, :W:C]
    gh, gw = hc.shape
    inside_c = ndimage.binary_dilation(inside[::C, ::C][:gh, :gw], iterations=1)
    filled = hc.copy()
    parent = np.full(gh * gw, -1, dtype=np.int64)
    seen = inside_c.copy().ravel()
    order = []
    heap = []
    out_x = int(W * 0.55 / C)
    for x in range(max(0, out_x - 20), min(gw, out_x + 21)):
        c = (gh - 1) * gw + x
        heap.append((float(hc[gh - 1, x]), c))
        seen[c] = True
    heapq.heapify(heap)
    flat = filled.ravel()
    hflat = hc.ravel()
    jitter = value_noise(gw, gh, 7, rnd).ravel()   # rovinou teče voda v oblouku, ne rovně
    nbrs = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    while heap:
        level, c = heapq.heappop(heap)
        order.append(c)
        cz, cx = divmod(c, gw)
        for dz_, dx_ in nbrs:
            nz, nx = cz + dz_, cx + dx_
            if 0 <= nz < gh and 0 <= nx < gw:
                n = nz * gw + nx
                if not seen[n]:
                    seen[n] = True
                    flat[n] = max(hflat[n], level + 0.002 + 0.03 * jitter[n])
                    parent[n] = c
                    heapq.heappush(heap, (flat[n], n))
    acc = np.ones(gh * gw)
    for c in reversed(order):
        p = parent[c]
        if p >= 0:
            acc[p] += acc[c]
    acc = acc.reshape(gh, gw)
    depth = filled - hc
    lake_c = (depth > 0.35) & ~inside_c
    lab_c, n_c = ndimage.label(lake_c)
    if n_c:
        sizes = ndimage.sum(lake_c, lab_c, range(1, n_c + 1))
        ok_ids = np.nonzero((sizes >= 300) & (sizes <= 9000))[0]
        keep_ids = ok_ids[np.argsort(-sizes[ok_ids])][:16] + 1     # jen pár skutečných jezer, zbytek kotlin zanesený
        lake_c = np.isin(lab_c, keep_ids)
    stream_c = (acc > 1500) & ~inside_c & ~lake_c
    river_c = (acc > 9000) & ~inside_c & ~lake_c

    # voda regionů na jejich hranici (řeka Města Funkcí, jezera, kanály) se napojí na síť:
    # dolní konec teče po spádu dál, horní dostane přítok z hor
    forced = np.zeros((gh, gw), dtype=bool)
    def trace_down(c):
        path = []
        for _ in range(4000):
            path.append(c)
            p = parent[c]
            if p < 0:
                break
            pz, px = divmod(int(p), gw)
            if river_c[pz, px] or lake_c[pz, px]:
                path.append(p)
                break
            c = int(p)
        return path
    children = {}
    for c in order:
        p = parent[c]
        if p >= 0:
            children.setdefault(int(p), []).append(c)
    def trace_up(c):
        path = [c]
        for _ in range(900):
            kids = children.get(c, [])
            if not kids:
                break
            c = max(kids, key=lambda k: acc.ravel()[k])
            if acc.ravel()[c] < 120:
                break
            path.append(c)
        return path
    connections = []
    for i, s in enumerate(sectors):
        block = np.array([list(r) for r in s["rows"]], dtype="<U1")
        water = (block == "~") & s["shape"]
        if not water.any():
            continue
        edge = water & ~ndimage.binary_erosion(np.pad(s["shape"], 1), iterations=1)[1:-1, 1:-1]
        lab_e, n_e = ndimage.label(ndimage.binary_dilation(edge, iterations=4))
        ends = []
        for k in range(1, n_e + 1):
            zz, xx = np.nonzero((lab_e == k) & edge)
            if len(zz) == 0:
                continue
            ez, ex = int(np.mean(zz)), int(np.mean(xx))
            # krok ven z regionu (od jeho středu)
            vx, vz = ex - s["w"] / 2, ez - s["h"] / 2
            norm = math.hypot(vx, vz) or 1.0
            gx, gz = s["ox"] + ex, s["oz"] + ez
            for step in range(4, 40):
                ox_ = int(gx + vx / norm * step)
                oz_ = int(gz + vz / norm * step)
                cx_, cz_ = ox_ // C, oz_ // C
                if 0 <= cz_ < gh and 0 <= cx_ < gw and parent[cz_ * gw + cx_] >= 0 and not inside_c[cz_, cx_]:
                    ends.append({"edge": (gx, gz), "cell": cz_ * gw + cx_, "level": float(region_h[gz, gx])})
                    break
        if not ends:
            continue
        ends.sort(key=lambda e: e["level"] + float(filled.ravel()[e["cell"]]) * 0.01)
        connections.append((i, ends))
        for k, e in enumerate(ends):
            path = trace_down(e["cell"]) if k == 0 else trace_up(e["cell"])
            e["path"] = path
            for c in path:
                cz_, cx_ = divmod(int(c), gw)
                forced[cz_, cx_] = True
    stream_c |= forced

    # zpět do plného rozlišení: šířka podle povodí
    up = lambda m: np.repeat(np.repeat(m, C, axis=0), C, axis=1)[:H, :W]
    lake = up(lake_c) & ~inside
    # řeky jako plynulé čáry mezi středy buněk a jejich odtokem (ne schody 2×2), šířka podle povodí
    lines = {1: np.zeros((H, W), dtype=bool), 2: np.zeros((H, W), dtype=bool), 3: np.zeros((H, W), dtype=bool)}
    acc_flat = acc.ravel()
    for c in np.nonzero((stream_c | forced).ravel())[0]:
        p = parent[c]
        if p < 0:
            continue
        cz_, cx_ = divmod(int(c), gw)
        pz_, px_ = divmod(int(p), gw)
        a = acc_flat[c]
        w_ = 3 if a > 30000 else (2 if a > 9000 or forced[cz_, cx_] else 1)
        x0, z0, x1, z1 = cx_ * C + 1, cz_ * C + 1, px_ * C + 1, pz_ * C + 1
        for t in range(4):
            x = int(round(x0 + (x1 - x0) * t / 3))
            z = int(round(z0 + (z1 - z0) * t / 3))
            if 0 <= x < W and 0 <= z < H:
                lines[w_][z, x] = True
    rivers = ndimage.binary_dilation(lines[1]) | ndimage.binary_dilation(lines[2], np.ones((3, 3))) | ndimage.binary_dilation(lines[3], iterations=2)
    rivers = ndimage.gaussian_filter(rivers.astype(float), 0.8) > 0.33   # zaoblené břehy
    square = np.ones((3, 3))
    rivers |= ndimage.binary_dilation(rivers & ~ndimage.binary_opening(rivers, square), square)   # žádná zúžení na jedno pole
    rivers &= ~inside & ~lake
    # spojení od kraje vody regionu k síti (rovně pár polí)
    for i, ends in connections:
        for e in ends:
            gx, gz = e["edge"]
            cz_, cx_ = divmod(int(e["cell"]), gw)
            tx, tz = cx_ * C, cz_ * C
            steps = max(abs(tx - gx), abs(tz - gz), 1)
            for t in range(steps + 1):
                x = int(round(gx + (tx - gx) * t / steps))
                z = int(round(gz + (tz - gz) * t / steps))
                for dz_ in (-1, 0, 1):
                    for dx_ in (-1, 0, 1):
                        if 0 <= z + dz_ < H and 0 <= x + dx_ < W and not inside[z + dz_, x + dx_]:
                            rivers[z + dz_, x + dx_] = True

    # výšky vody: jezera rovná na hladině přelivu, řeky zaříznuté a po proudu klesající
    filled_full = np.repeat(np.repeat(filled, C, axis=0), C, axis=1)[:H, :W]
    s_out = out[:H, :W]
    # kotliny bez jezera jsou zanesené (rovina), terén všude odtéká
    s_out[~inside] = np.maximum(s_out[~inside], filled_full[~inside])
    s_out[lake] = filled_full[lake] - 0.4
    shore = ndimage.binary_dilation(lake, iterations=3) & ~lake & ~inside
    s_out[shore] = np.minimum(s_out[shore], filled_full[shore] + 0.4)
    filled_soft = ndimage.gaussian_filter(filled_full, 3.0)
    s_out[rivers] = np.minimum(s_out[rivers], filled_soft[rivers]) - 0.7   # hladina plynule klesá po proudu
    banks = ndimage.binary_dilation(rivers, iterations=2) & ~rivers & ~inside & ~lake
    s_out[banks] = np.minimum(s_out[banks], filled_full[banks] + 0.3)
    for i, ends in connections:
        for k, e in enumerate(ends):
            level = e["level"]
            for c in e["path"]:
                cz_, cx_ = divmod(int(c), gw)
                z0, x0 = cz_ * C, cx_ * C
                cell = s_out[z0:z0 + C, x0:x0 + C]
                if k == 0:
                    level = min(level, float(filled[cz_, cx_]) - 0.7)
                else:
                    level = max(level, float(filled[cz_, cx_]) - 0.7)
                cell[...] = np.where(inside[z0:z0 + C, x0:x0 + C], cell, level)
    out[:H, :W] = s_out
    # příroda: hladší tvary bez schodů po zaplavení, k tomu drobné nerovnosti (ne „plastové“ plochy)
    soft = ndimage.gaussian_filter(out, 2.0)
    bumps = 0.9 * (value_noise(W + 1, H + 1, 5, rnd) - 0.5) + 0.5 * (n_detail - 0.5)
    water_v = np.pad(lake | rivers, ((0, 1), (0, 1)), mode="edge")
    near_water = ndimage.binary_dilation(water_v, iterations=2)
    out = np.where(has, out, np.where(near_water, soft, soft + bumps))
    slope = np.hypot(*np.gradient(out))[:H, :W]

    # --- znaky přírody podle biomu, výšky a sklonu
    grid = np.full((H, W), ".", dtype="<U1")
    wv = {b: weight[b][:H, :W] for b in weight}
    nf = n_forest[:H, :W] + 0.18 * wv["wood"] - 0.12 * wv["farm"] - 0.08 * wv["wet"]
    forest = nf > 0.52
    deep = nf > 0.72
    elev = out[:H, :W] - 0.04 * np.hypot(xs - W * 0.55, zs - H)   # výška nad sklonem kraje (hory, ne sever)
    high = (wv["high"] > 0.4) | (elev > 38)
    tree_kind = np.where(high | (n_hill[:H, :W] > 0.6), "Y", np.where(n_detail[:H, :W] > 0.62, "A", "T"))
    tree_p = np.where(deep, 0.34, np.where(forest, 0.2, 0.025))
    tree_p = np.where((slope > 0.6) & (elev > 18), np.maximum(tree_p, 0.14), tree_p)   # zalesněné svahy
    tree_kind = np.where((slope > 0.6) & (elev > 18), "Y", tree_kind)
    tree_p = np.where(elev > 55, tree_p * 0.25, tree_p)              # nad hranicí lesa řídne
    trees = rand < tree_p
    grid[forest] = "d"
    grid[(~forest) & (rand > 0.7)] = ","
    grid[(~forest) & (n_detail[:H, :W] > 0.78) & (rand > 0.8)] = "*"
    grid[trees] = tree_kind[trees]
    grid[(rand > 0.9985) & ~trees] = "r"
    grid[forest & (rand > 0.95) & ~trees] = "k"
    rocky = ((slope > 1.6) & (elev > 20) & (rand < 0.22)) | ((elev > 60) & (rand < 0.06)) | (high & (rand < 0.012))
    grid[rocky & (rand < 0.6)] = "R"
    grid[rocky & (rand >= 0.6) & ~trees] = "r"
    # mokřady: tůňky, bláto a keře na rovině
    wet = (wv["wet"] > 0.45) & (slope < 0.25)
    pond = wet & (n_detail[:H, :W] > 0.74)
    grid[wet & (rand < 0.18) & ~trees] = "m"
    grid[wet & (rand > 0.9)] = "k"
    grid[pond] = "~"
    # pole a meze kolem vesnic (lány podél vrstevnic)
    farm = (wv["farm"] > 0.5) & (slope < 0.35) & ~forest
    pz, px = (zs // 9) % 1000, (xs // 17) % 1000
    parcel = ((pz * 31 + px * 17) % 7)
    plots = farm & (parcel < 4)
    rowsel = (zs % 2) == 0
    grid[plots & rowsel] = FURROWS
    grid[plots & ~rowsel] = np.where((parcel[plots & ~rowsel] % 2) == 0, WHEAT, VEG)
    edge_hedge = plots & ((zs % 9) == 0) & (rand < 0.6)
    grid[edge_hedge] = ""
    grid[(rim < RIM * 0.5) & (rand < 0.55) & (elev > 30)] = "R"
    grid[rim < 10] = "R"
    shore_c = ndimage.binary_dilation(lake, iterations=2) & ~lake
    grid[shore_c] = "_"
    grid[lake] = "~"
    grid[rivers] = "~"
    # brody a lávky přes řeky (aby příroda zůstala průchozí)
    lab_r, n_r = ndimage.label(rivers)
    zz, xx = np.nonzero(rivers)
    for z, x in zip(zz[::997], xx[::997]):
        for d in range(-4, 5):
            for zz2, xx2 in ((z + d, x), (z, x + d)):
                if 0 <= zz2 < H and 0 <= xx2 < W and rivers[zz2, xx2]:
                    grid[zz2, xx2] = "B"

    # --- regiony vložené beze změny (jen cestovní značky → silnice, proražené východy). D-229: hranice je
    # otevřená – příroda regionu a krajina světa se v pásu kolem obrysu prolínají a pěšiny pokračují ven.
    for s in sectors:
        block = np.array([list(r) for r in s["rows"]], dtype="<U1")
        view = grid[s["oz"]:s["oz"] + s["h"], s["ox"]:s["ox"] + s["w"]]
        wild_view = view.copy()
        # původní okraj mapy regionu (pás stromů a skal) i okraj jádra v královstvích (D-219) nesmí tvořit
        # rovné čáry – místo nich krajina
        bz, bx = np.mgrid[0:s["h"], 0:s["w"]]
        ring = np.minimum(np.minimum(bx, bz), np.minimum(s["w"] - 1 - bx, s["h"] - 1 - bz)) < 3
        if s["w"] >= 256:
            ring |= ((bx >= 124) & (bx < 128) & (bz < 97)) | ((bz >= 93) & (bz < 97) & (bx < 128))
        wall = ring & np.isin(block, list("TYARk"))
        block[wall] = np.where(np.isin(wild_view[wall], list("~=B")), ",", wild_view[wall])
        shape = s["shape"]
        d_in = ndimage.distance_transform_edt(np.pad(shape, 1))[1:-1, 1:-1]
        d_out = ndimage.distance_transform_edt(~shape)
        rr = rand[s["oz"]:s["oz"] + s["h"], s["ox"]:s["ox"] + s["w"]]
        band = 8.0
        soft_region = np.isin(block, list(BLEND))
        soft_wild = np.isin(wild_view, list(BLEND))
        take_wild = shape & soft_region & soft_wild & (rr < np.clip((band - d_in) / (band * 1.7), 0, 1))
        take_region = ~shape & soft_region & soft_wild & (rr < np.clip((band - d_out) / (band * 1.7), 0, 1))
        trails = ~shape & (block == "=") & (d_out <= 14)
        view[shape] = block[shape]
        view[take_wild] = wild_view[take_wild]
        view[take_region] = block[take_region]
        view[trails] = "="
    boss_portals, exits = [], []
    for i, s in enumerate(sectors):
        for z, row in enumerate(s["rows"]):
            for x, ch in enumerate(row):
                gx, gz = s["ox"] + x, s["oz"] + z
                if ch in TRAVEL:
                    grid[gz, gx] = "="
                elif ch in BOSS:
                    idx = ord(ch) - 0xE193
                    cfg = s["cfg"]["portals"][idx] if idx < len(s["cfg"]["portals"]) else {}
                    boss_portals.append({"pos": [gx, gz], "sector": i, "scene": cfg.get("scene", "")})
        exit_rows = set()
        shape = s["shape"]
        for side in ("west", "east"):
            if not s[side]:
                continue
            tx, tz = s[side]
            outward = range(tx, -1, -1) if side == "west" else range(tx, s["w"])
            last_inside = tx
            for lx in outward:
                for dz in (-1, 0, 1):
                    here = grid[s["oz"] + tz + dz, s["ox"] + lx]
                    if here != "B" and (here in NATURE or here in "D#"):   # most, start i postavy zůstávají
                        grid[s["oz"] + tz + dz, s["ox"] + lx] = "="
                    exit_rows.add((lx, tz + dz))
                if shape[tz, lx]:
                    last_inside = lx
            edge_x = s["ox"] + (0 if side == "west" else s["w"] - 1)
            exits.append({"sector": i, "side": side, "edge": (s["ox"] + last_inside, s["oz"] + tz),
                          "out": (edge_x + (-10 if side == "west" else 10), s["oz"] + tz)})

    # kolem regionů volný pruh louky (ne les až ke zdi)
    apron = (d_sector > 0) & (d_sector < 7) & (rim > RIM * 0.6)
    grid[apron & np.isin(grid, list("TYAR"))] = ","

    # --- silnice: hledání cesty v hrubé mřížce (vyhýbá se regionům, horám a vodě; přes vodu most)
    roads = []
    for ia in range(len(sectors) - 1):
        a, b = sectors[ia], sectors[ia + 1]
        ea = next(e for e in exits if e["sector"] == ia and e["side"] == "east")
        eb = next(e for e in exits if e["sector"] == ia + 1 and e["side"] == "west")
        path = route(ea["out"], eb["out"], inside, grid, rim, W, H)
        pts = [ea["edge"], ea["out"]] + path + [eb["out"], eb["edge"]]
        cells = carve_road(grid, owner, chaikin(pts, 2), W, H)
        roads.append({"from": a["name"], "to": b["name"], "cells": cells})
    road = np.isin(grid, ["=", "B"]) & ~inside

    # --- osady, tábory, zříceniny a poklady v přírodě
    wild = []
    spots = []

    def ok(x, z):
        return 0 <= x < W and 0 <= z < H and not inside[z, x] and rim[z, x] > RIM * 0.85

    def free_spot(min_d, max_d, avoid, radius, sector):
        for _ in range(3000):
            s = sectors[sector]
            x = rnd.randint(s["ox"] - max_d, s["ox"] + s["w"] + max_d)
            z = rnd.randint(s["oz"] - max_d, s["oz"] + s["h"] + max_d)
            if not ok(x, z) or territory[z, x] != sector or not (min_d <= d_sector[z, x] <= max_d):
                continue
            if any(abs(x - ax) < avoid and abs(z - az) < avoid for ax, az in spots):
                continue
            area = grid[max(0, z - radius):z + radius + 1, max(0, x - radius):x + radius + 1]
            if np.isin(area, ["~", "=", "B"]).any() or inside[max(0, z - radius):z + radius + 1, max(0, x - radius):x + radius + 1].any():
                continue
            return x, z
        return None

    hamlets = []
    road_cells = list(zip(*np.nonzero(road)))
    rnd.shuffle(road_cells)
    for z, x in road_cells:
        if len(hamlets) >= 12:
            break
        if d_sector[z, x] < 50 or rim[z, x] < RIM or any(math.hypot(x - hx, z - hz) < 170 for hx, hz in hamlets):
            continue
        hamlets.append((int(x), int(z)))
        hamlet(grid, inside, int(x), int(z), rnd, wild, int(territory[z, x]), W, H)
    spots.extend(hamlets)
    for i, s in enumerate(sectors):
        for kind, count_, rng_ in (("camp", 3, (25, 100)), ("pack", 4, (15, 105)), ("treasure", 3, (20, 105)),
                                   ("ruin", 1, (40, 105))):
            for _ in range(count_):
                spot = free_spot(rng_[0], rng_[1], 30, 7, i)
                if not spot:
                    continue
                spots.append(spot)
                x, z = spot
                clearing(grid, x, z, 7 if kind == "ruin" else 5, rnd)
                if kind == "ruin":
                    ruin(grid, x, z, rnd)
                    wild.append({"type": "treasure", "pos": [x, z], "sector": i, "chest": "iron"})
                    wild.append({"type": "pack", "pos": [x + 3, z + 2], "sector": i, "count": 3})
                elif kind == "camp":
                    camp(grid, x, z)
                    wild.append({"type": "pack", "pos": [x, z + 2], "sector": i, "count": 4})
                    wild.append({"type": "treasure", "pos": [x + 1, z - 2], "sector": i, "chest": "guarded"})
                elif kind == "pack":
                    wild.append({"type": "pack", "pos": [x, z], "sector": i, "count": 3})
                else:
                    wild.append({"type": "treasure", "pos": [x, z], "sector": i,
                                 "chest": "gold" if rnd.random() < 0.25 else "wood"})

    # --- úkoly regionů v přírodě (část polních úkolů přesunutá do okolí; zadavatel zůstává v regionu)
    field_sites = {}
    for i, s in enumerate(sectors):
        chosen = [q for q in field if q["map"] == s["name"] and q["action"] in WILD_QUEST_ACTIONS]
        rnd.shuffle(chosen)
        for q in chosen[:WILD_QUESTS_PER_REGION]:
            spot = free_spot(20, 80, 24, 5, i)
            if not spot:
                continue
            spots.append(spot)
            clearing(grid, spot[0], spot[1], 5, rnd)
            field_sites[q["id"]] = [spot[0] - s["ox"], spot[1] - s["oz"]]
            wild.append({"type": "quest", "pos": list(spot), "sector": i, "quest": q["id"]})

    # --- výšky: silnice uhlazené (regiony, jezera a řeky už jsou)
    full = lambda m: np.pad(m, ((0, 1), (0, 1)), mode="edge")
    road_full = full(road)
    smooth = ndimage.uniform_filter(out, size=15)
    out[road_full] = smooth[road_full]
    d_road, idx = ndimage.distance_transform_edt(~road_full, return_indices=True)
    road_level = out[idx[0], idx[1]]
    wgt = smoothstep(1.0, 6.0, d_road)
    near_road = (d_road > 0) & (d_road < 6) & ~has
    out[near_road] = (road_level * (1 - wgt) + out * wgt)[near_road]
    water_full = full(lake | rivers)
    out = np.where(has, region_h, np.where(water_full, np.minimum(out, smooth), out))
    out = np.where(has, region_h, out)

    connect_islands(grid, inside, sectors)
    finish_terrain(out, grid, has)
    write_heights(MAPS / "world.heights", out)
    (MAPS / "world.txt").write_text("\n".join("".join(r) for r in grid) + "\n", encoding="utf-8", newline="\n")
    write_lod_colors(grid, out, W, H)

    guards = []   # D-229: bez stráží – hráč chodí, kam chce; postup vedou úkoly
    landmarks = [[int(x), int(z)] for z, x in zip(*np.nonzero(np.isin(grid, list(LANDMARKS))))]
    meta = {"size": [W, H], "territory": TERRITORY, "sectors": [], "boss_portals": boss_portals,
            "guards": guards, "landmarks": landmarks, "wild": wild, "hamlets": hamlets,
            "roads": [{"from": r["from"], "to": r["to"], "length": len(r["cells"]) // 3} for r in roads]}
    for s in sectors:
        stone = travel.get(s["name"], {}).get("stone")
        entry = {"name": s["name"], "origin": [s["ox"], s["oz"]], "size": [s["w"], s["h"]],
                 "coverage": round(float(s["shape"].mean()), 3),
                 "stone": [s["ox"] + stone[0], s["oz"] + stone[1]] if stone else None}
        entry.update(s["cfg"])
        meta["sectors"].append(entry)
    (MAPS / "world.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    (MAPS / "world_field_sites.json").write_text(json.dumps(field_sites, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("regiony:", len(sectors), "stráže:", len(guards), "místa v přírodě:", len(wild), "úkoly venku:", len(field_sites),
          "osady:", len(hamlets), "jezera:", int(ndimage.label(lake)[1]), "řeky (pole):", int(rivers.sum()), "silnice (m):", sum(len(r["cells"]) // 3 for r in roads))
    import os
    if not os.environ.get("SKIP_VERIFY"): verify(grid, owner, sectors, guards, field_sites, W, H)


# ------------------------------------------------------------------ silnice

def route(start, goal, inside, grid, rim, W, H, cell=4):
    """A* v mřížce 4×4: regiony neprůchozí, hory a voda drahé; vrací body ve světových souřadnicích."""
    gw, gh = W // cell, H // cell
    blocked = ndimage.binary_dilation(inside, iterations=8)[::cell, ::cell][:gh, :gw].copy()
    water = (grid == "~")[::cell, ::cell][:gh, :gw]
    rim_c = rim[::cell, ::cell][:gh, :gw]
    cost = 1.0 + 8.0 * water + 30.0 * (rim_c < RIM * 0.8)
    s = (min(gw - 1, start[0] // cell), min(gh - 1, start[1] // cell))
    g = (min(gw - 1, goal[0] // cell), min(gh - 1, goal[1] // cell))
    for p in (s, g):
        blocked[p[1], p[0]] = False
    dist = {s: 0.0}
    prev = {}
    heap = [(0.0, s)]
    while heap:
        _, cur = heapq.heappop(heap)
        if cur == g:
            break
        for dx, dz, step in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.41), (1, -1, 1.41), (-1, 1, 1.41), (-1, -1, 1.41)):
            n = (cur[0] + dx, cur[1] + dz)
            if not (0 <= n[0] < gw and 0 <= n[1] < gh) or blocked[n[1], n[0]]:
                continue
            nd = dist[cur] + step * cost[n[1], n[0]]
            if nd < dist.get(n, 1e18):
                dist[n] = nd
                prev[n] = cur
                heapq.heappush(heap, (nd + math.hypot(g[0] - n[0], g[1] - n[1]), n))
    assert g in prev, f"silnice {start}→{goal} nenalezena"
    path = [g]
    while path[-1] != s:
        path.append(prev[path[-1]])
    path.reverse()
    return [(p[0] * cell + cell // 2, p[1] * cell + cell // 2) for p in path[1:-1:2]]


def connect_islands(grid, inside, sectors):
    """Řeky a jezera nesmí odříznout kus přírody: každý ostrůvek souše se napojí na pevninu lávkou nebo
    brodem (přes vodu most „B“, přes houští průsek)."""
    H, W = grid.shape
    s0 = sectors[0]
    start = next((s0["ox"] + x, s0["oz"] + z) for z, r in enumerate(s0["rows"]) for x, c in enumerate(r) if c == "@")
    for _ in range(400):
        walk = ~np.isin(grid, list(BLOCKING)) & (grid != " ")
        lab, n = ndimage.label(walk)
        main = lab == lab[start[1], start[0]]
        sizes = ndimage.sum(walk, lab, range(1, n + 1))
        islands = [k + 1 for k in np.argsort(-sizes) if sizes[k] >= 30 and k + 1 != lab[start[1], start[0]]]
        if not islands:
            return
        dist, idx = ndimage.distance_transform_edt(~main, return_indices=True)
        for k in islands[:60]:
            comp = lab == k
            d = np.where(comp, dist, np.inf)
            z0, x0 = np.unravel_index(np.argmin(d), d.shape)
            z1, x1 = idx[0][z0, x0], idx[1][z0, x0]
            steps = int(max(abs(x1 - x0), abs(z1 - z0))) + 1
            for t in range(steps + 1):
                x = int(round(x0 + (x1 - x0) * t / steps))
                z = int(round(z0 + (z1 - z0) * t / steps))
                for dz in (0, 1):
                    zz = min(H - 1, z + dz)
                    if inside[zz, x]:
                        continue
                    c = grid[zz, x]
                    if c == "~":
                        grid[zz, x] = "B"
                    elif c in BLOCKING:
                        grid[zz, x] = ","


def chaikin(pts, rounds):
    head, tail = pts[:2], pts[-2:]
    mid = pts[1:-1]
    for _ in range(rounds):
        new = [mid[0]]
        for a, b in zip(mid, mid[1:]):
            new.append((a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25))
            new.append((a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75))
        new.append(mid[-1])
        mid = new
    return [head[0]] + [(round(x), round(z)) for x, z in mid] + [tail[-1]]


# ------------------------------------------------------------------ sklon cest (D-249)

ROAD_CHARS = "=cspB"     # cesty, dlažba a mosty (B), po kterých se chodí
ROAD_SLOPE = 0.40        # nejvyšší převýšení na 1 m po hraně pole cesty; sklon trojúhelníku je pak nejvýš 0,40·√2 = 0,566 (≈29,5°)
ROAD_TRIGGER = 0.60     # úprava se spustí, jakmile je nějaké pole cesty strmější než ~31° (0,60 m/m)
ROAD_TAPER = 5.0         # okolní terén navazuje na upravenou cestu násypem / zářezem: změna o 1 m se vytratí zhruba na 5 m


def cell_slopes(h):
    """Sklon (m/m) většího ze dvou trojúhelníků každého pole: a-b-d a a-d-c, jak je skládá hra."""
    a, b, c, d = h[:-1, :-1], h[:-1, 1:], h[1:, :-1], h[1:, 1:]
    return np.maximum(np.hypot(b - a, d - b), np.hypot(d - c, c - a))


def _lipschitz_floor(f, i, j, cost, rounds=4000):
    """Největší funkce ≤ f, která mezi sousedy (hrany i→j s cenou cost) nestoupá víc než cost (min-plus relaxace)."""
    u = f.copy()
    for _ in range(rounds):
        new = u.copy()
        np.minimum.at(new, i, u[j] + cost)
        if np.array_equal(new, u):
            break
        u = new
    return u


def limit_road_slope(out, grid):
    """D-249: na cestách a dlažbě (ROAD_CHARS) omezí sklon, aby šlo vyjít (hráč má floor_max_angle 45°).
    1) Výšky vrcholů pod cestami se upraví na nejbližší profil, který po hranách polí cesty (vodorovná, svislá
       a úhlopříčka a-d, ze kterých hra skládá trojúhelníky) nestoupá víc než ROAD_SLOPE na metr: průměr dvou
       Lipschitzových obálek (shora a zdola), tedy nejmenší možná největší změna – cesta zůstane tam, kde už
       sklon stačil, a strmý schod se rozloží do pozvolné rampy.
    2) Okolní terén o stejnou změnu sleduje a s rostoucí vzdáleností od cesty se jí zbavuje (násyp / zářez), aby
       vedle cesty nevznikl nový útes. Vrcholy u vody se nehýbou."""
    H, W = grid.shape
    road = np.isin(grid, list(ROAD_CHARS))
    if not (road & (cell_slopes(out)[:H, :W] > ROAD_TRIGGER)).any():
        return
    rv = np.zeros((H + 1, W + 1), dtype=bool)
    for dz in (0, 1):
        for dx in (0, 1):
            rv[dz:H + dz, dx:W + dx] |= road
    idx = np.full(rv.shape, -1, dtype=np.int64)
    idx[rv] = np.arange(int(rv.sum()))
    # hrany polí cesty: (z,x)-(z,x+1), (z,x)-(z+1,x) a úhlopříčka (z,x)-(z+1,x+1)
    edges_i, edges_j, cost = [], [], []
    cell_z, cell_x = np.nonzero(road)
    for dz1, dx1, dz2, dx2, length in ((0, 0, 0, 1, 1.0), (1, 0, 1, 1, 1.0), (0, 0, 1, 0, 1.0), (0, 1, 1, 1, 1.0),
                                       (0, 0, 1, 1, math.sqrt(2.0))):
        a = idx[cell_z + dz1, cell_x + dx1]
        b = idx[cell_z + dz2, cell_x + dx2]
        for p, q in ((a, b), (b, a)):
            edges_i.append(p)
            edges_j.append(q)
            cost.append(np.full(len(p), ROAD_SLOPE * length))
    edges_i, edges_j, cost = np.concatenate(edges_i), np.concatenate(edges_j), np.concatenate(cost)
    f = out[rv]
    # vrcholy u vody (mosty, nábřeží) drží úroveň břehu, cesta k nim sjede plynule (D-255)
    fixed = water.touching(np.isin(grid, ["~", "B"]))
    pin = fixed[rv]
    f = np.minimum(f, _lipschitz_floor(np.where(pin, f, 1e9), edges_i, edges_j, cost))
    f = np.maximum(f, -_lipschitz_floor(np.where(pin, -f, 1e9), edges_i, edges_j, cost))
    floor = _lipschitz_floor(f, edges_i, edges_j, cost)
    ceil = -_lipschitz_floor(-f, edges_i, edges_j, cost)
    delta = np.zeros_like(out)
    delta[rv] = (floor + ceil) / 2.0 - out[rv]
    # okolní terén: změna nejbližšího vrcholu cesty, která s odstupem mizí (tím pomaleji, čím je větší)
    dist, (iz, ix) = ndimage.distance_transform_edt(~rv, return_indices=True)
    near = delta[iz, ix]
    reach = np.clip(ROAD_TAPER * np.abs(near), 3.0, 40.0)
    weight = 1.0 - smoothstep(0.0, 1.0, dist / reach)
    weight[fixed & ~rv] = 0.0                    # hladiny jezer a řek se nemění
    spread = np.where(rv, delta, near * weight)
    spread = np.where(rv | fixed, spread, ndimage.gaussian_filter(spread, 2.0))   # bez švů mezi sousedními cestami
    out += spread


def carve_road(grid, owner, pts, W, H):
    cells = []
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(z1 - z0), 1)
        last = None
        for i in range(steps + 1):
            x = round(x0 + (x1 - x0) * i / steps)
            z = round(z0 + (z1 - z0) * i / steps)
            if last and last[0] != x and last[1] != z:
                cells.append((x, last[1]))
            cells.append((x, z))
            last = (x, z)
    out = []
    for x, z in cells:
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                xx, zz = x + dx, z + dz
                if not (0 <= xx < W and 0 <= zz < H) or owner[zz, xx] >= 0:
                    continue
                grid[zz, xx] = "B" if grid[zz, xx] in "~B" else "="
                out.append((xx, zz))
        for dz in (-2, 2):
            for dx in (-2, 0, 2):
                xx, zz = x + dx, z + dz
                if 0 <= xx < W and 0 <= zz < H and owner[zz, xx] < 0 and grid[zz, xx] in "TYAR":
                    grid[zz, xx] = ","
    return out


# ------------------------------------------------------------------ místa v přírodě

def clearing(grid, cx, cz, r, rnd):
    H, W = grid.shape
    for z in range(cz - r, cz + r + 1):
        for x in range(cx - r, cx + r + 1):
            if 0 <= x < W and 0 <= z < H and (x - cx) ** 2 + (z - cz) ** 2 <= r * r and grid[z, x] not in "~=B":
                grid[z, x] = rnd.choice(",,..*")


def camp(grid, cx, cz):
    """Tábor nepřátel: ohniště (pochodeň), bedny, sudy, dříví, seno a prapor."""
    for x, z, ch in ((cx, cz, "t"), (cx - 3, cz - 1, "x"), (cx + 3, cz - 1, "u"), (cx - 2, cz + 3, "z"),
                     (cx + 3, cz + 3, "y"), (cx, cz - 4, "f")):
        grid[z, x] = ch


def ruin(grid, cx, cz, rnd):
    """Zřícenina strážní tvrze: kusy zdí, dvě věže, runové kameny."""
    for x in range(cx - 5, cx + 6):
        for z in (cz - 5, cz + 5):
            if rnd.random() < 0.6 and x != cx:
                grid[z, x] = "#"
    for z in range(cz - 5, cz + 6):
        for x in (cx - 5, cx + 5):
            if rnd.random() < 0.6 and z != cz:
                grid[z, x] = "#"
    grid[cz - 5, cx - 5] = grid[cz + 5, cx + 5] = "Q"
    grid[cz + 2, cx - 2] = grid[cz - 2, cx + 2] = "N"


def hamlet(grid, inside, cx, cz, rnd, wild, sector, W, H):
    """Osada u silnice: domy po obou stranách, zahrádky, studna, pole, mlýn nebo stodola a vesničané."""
    houses = 0
    for k in range(-3, 4):
        for side in (-1, 1):
            x, z = cx + k * 5, cz + side * 5
            if rnd.random() < 0.25:
                continue
            if any(not (0 <= xx < W and 0 <= zz < H) or inside[zz, xx] or grid[zz, xx] in "=B~"
                   for zz in range(z - 2, z + 4) for xx in range(x - 2, x + 3)):
                continue
            for zz in range(z - 2, z + 3):
                for xx in range(x - 2, x + 3):
                    grid[zz, xx] = "."
            grid[z, x] = HOUSE
            houses += 1
            zz = z + side * 3
            for xx in range(x - 2, x + 3):
                if 0 <= zz < H and not inside[zz, xx] and grid[zz, xx] not in "=B~":
                    grid[zz, xx] = "|"
    if not inside[cz + 3, cx + 2] and grid[cz + 3, cx + 2] not in "=B~":
        grid[cz + 3, cx + 2] = "O"
    fz = cz + (12 if rnd.random() < 0.5 else -20)
    for z in range(fz, fz + 8):
        for x in range(cx - 14, cx + 15):
            if 0 <= x < W and 0 <= z < H and not inside[z, x] and grid[z, x] not in ("=", "B", "~", HOUSE, "|", "O"):
                grid[z, x] = (WHEAT if (x // 7) % 2 else VEG) if (z - fz) % 2 else FURROWS
    bx, bz = cx + 20, cz - 7
    if all(0 <= xx < W and 0 <= zz < H and not inside[zz, xx] and grid[zz, xx] not in "=B~"
           for zz in range(bz - 3, bz + 4) for xx in range(bx - 3, bx + 4)):
        for zz in range(bz - 3, bz + 4):
            for xx in range(bx - 3, bx + 4):
                grid[zz, xx] = "."
        grid[bz, bx] = MILL if rnd.random() < 0.5 else BARN
    for k in range(min(3, max(1, houses // 2))):
        wild.append({"type": "npc", "pos": [cx - 4 + k * 4, cz + (2 if k % 2 else -2)], "sector": sector,
                     "sprite": rnd.choice(["npc_villager", "npc_villager", "npc_merchant", "npc_monk"])})


# ------------------------------------------------------------------ kontrola

def verify(grid, owner, sectors, guards, field_sites, W, H):
    """Ze startu ve vesnici se dojde do přírody a do všech regionů, hranice regionů jsou otevřené (do regionu se
    dá vejít na mnoha místech, ne jen silnicí) a místa úkolů v přírodě jsou dosažitelná."""
    walk = ~np.isin(grid, list(BLOCKING)) & (grid != " ")
    s0 = sectors[0]
    start = next((s0["ox"] + x, s0["oz"] + z) for z, r in enumerate(s0["rows"]) for x, c in enumerate(r) if c == "@")
    lab, _ = ndimage.label(walk)
    reach = lab == lab[start[1], start[0]]
    for s in sectors:
        assert (reach[s["oz"]:s["oz"] + s["h"], s["ox"]:s["ox"] + s["w"]] & s["shape"]).sum() > 200, f"nedosažitelný region {s['name']}"
    outside = reach
    for i, s in enumerate(sectors):
        mask = np.zeros((H, W), dtype=bool)
        mask[s["oz"]:s["oz"] + s["h"], s["ox"]:s["ox"] + s["w"]] = s["shape"]
        border = mask & ndimage.binary_dilation(~mask) & walk
        if s["name"] not in ("core", "council_hall"):
            assert border.sum() > 0.25 * (mask & ndimage.binary_dilation(~mask)).sum(), f"{s['name']}: hranice je uzavřená"
    assert (reach & (owner < 0)).sum() > 0.25 * (owner < 0).sum(), "příroda není souvislá"
    by_name = {s["name"]: s for s in sectors}
    field = {q["id"]: q for q in json.loads((ROOT / "game" / "data" / "field_quests.json").read_text(encoding="utf-8"))}
    for qid, (lx, lz) in field_sites.items():
        s = by_name[field[qid]["map"]]
        x, z = s["ox"] + lx, s["oz"] + lz
        assert outside[z - 2:z + 3, x - 2:x + 3].any(), f"úkol {qid} v přírodě je nedosažitelný"
    print("kontrola: regiony i příroda jsou souvislé a úkoly v přírodě dosažitelné")


# ------------------------------------------------------------------ výstupy

LOD_STEP = 4
LOD_COLORS = [
    ("~B", "#2c6c80"), ("=+$", "#8f7352"),
    ("cs#QED", "#7c7468"), ("HJV", "#8a4f3c"),
    ("TYdk", "#3d4a22"), ("A", "#6e5a26"), ("Rr", "#77706a"), ("_", "#c9aa78"),
    ("", "#795037"), ("", "#a39a48"),
]


def write_lod_colors(grid, heights, W, H):
    """Barvy vzdáleného terénu a mapy světa: průměr políček 4×4 kolem vrcholu, svahy do šedé skály."""
    from PIL import Image
    cells = np.zeros((H, W, 3), dtype=np.float32)
    cells[:] = (0x6b, 0x7a, 0x34)
    for chars, hexcol in LOD_COLORS:
        rgb = tuple(int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
        cells[np.isin(grid, list(chars))] = rgb
    cols, rows = W // LOD_STEP + 1, H // LOD_STEP + 1
    avg = ndimage.uniform_filter(np.pad(cells, ((0, LOD_STEP), (0, LOD_STEP), (0, 0)), mode="edge"), size=(4, 4, 1))
    img = avg[::LOD_STEP, ::LOD_STEP][:rows, :cols]
    hz = heights[::LOD_STEP, ::LOD_STEP][:rows, :cols]
    gz, gx = np.gradient(hz)
    slope = np.clip((np.abs(gx) + np.abs(gz) - 3.0) / 6.0, 0.0, 0.5)[..., None]
    img = img * (1 - slope) + np.array([0x6f, 0x64, 0x58], dtype=np.float32) * slope
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(MAPS / "world_lod.png")
    # mapa ve hře (D-231): 1 pixel = 1 pole, barva podle políčka a stínovaný reliéf – ostrá i v přírodě
    detail = cells.copy()
    tree = np.isin(grid, list("TYA"))
    detail[tree] = detail[tree] * 0.62
    detail[np.isin(grid, ["Y"])] = (0x2b, 0x45, 0x2a)
    detail[np.isin(grid, ["A"])] = (0x8a, 0x5a, 0x2a)
    detail[np.isin(grid, list("\ue1a1\ue198HJVhF"))] = (0xb0, 0x5a, 0x3e)
    detail[np.isin(grid, list("#QDKE\ue1a0\ue1a2\ue1a3\ue1a4\ue19b\ue19c"))] = (0xc8, 0xbf, 0xb0)
    detail[np.isin(grid, ["=", "c", "s"])] = (0xc4, 0xa6, 0x74)
    detail[np.isin(grid, ["B"])] = (0x9a, 0x6e, 0x45)
    detail[np.isin(grid, ["*"])] = (0x9f, 0xa2, 0x4a)
    detail[np.isin(grid, ["~"])] = (0x2f, 0x6f, 0x86)
    hz = heights[:H, :W]
    gz, gx = np.gradient(hz)
    shade = np.clip(1.0 + (-gx * 0.7 - gz * 0.7) * 0.3, 0.6, 1.4)[..., None]
    water = np.isin(grid, ["~"])[..., None]
    detail = np.where(water, detail, detail * shade)
    Image.fromarray(np.clip(detail, 0, 255).astype(np.uint8)).save(MAPS / "world_map.png")


def write_heights(path, arr):
    h, w = arr.shape
    data = bytearray(b"CMH1") + struct.pack("<HH", w, h)
    data += np.clip(np.round(arr * 100), -32000, 32000).astype("<i2").tobytes()
    path.write_bytes(bytes(data))


def finish_terrain(out, grid, has):
    """Konečná úprava výšek nad hotovými znaky: voda a břehy, sklon cest, plácky pod domy (D-249, D-255)."""
    water.settle_water(out, grid, has)
    limit_road_slope(out, grid)
    road = water.touching(np.isin(grid, list(ROAD_CHARS)))
    water.shape_banks(out, grid, has, road)
    water.level_pads(out, grid, HOUSE + BARN + MILL, has | road | water.touching(water.water_cells(grid)))


def region_vertices(sectors):
    """Vrcholy, které patří regionům (jejich výšky jsou dané mapou regionu)."""
    rnd = random.Random(22701)
    W, H = layout(sectors)
    field = json.loads((ROOT / "game" / "data" / "field_quests.json").read_text(encoding="utf-8"))
    travel = json.loads((MAPS / "travel.json").read_text(encoding="utf-8"))
    cells = np.zeros((H, W), dtype=bool)
    for s in sectors:
        shape, _ = region_shape(s, field, travel, rnd)
        cells[s["oz"]:s["oz"] + s["h"], s["ox"]:s["ox"] + s["w"]] |= shape
    return water.touching(cells)


def finish_files():
    """Zopakuje jen finish_terrain na hotových datech světa (celé generování trvá přes 15 minut): načte world.txt
    a world.heights a přepíše world.heights, world_lod.png a world_map.png."""
    rows = [r for r in (MAPS / "world.txt").read_text(encoding="utf-8").split("\n") if r]
    grid = np.array([list(r) for r in rows], dtype="<U1")
    H, W = grid.shape
    data = (MAPS / "world.heights").read_bytes()
    hw, hh = struct.unpack("<HH", data[4:8])
    assert (hw, hh) == (W + 1, H + 1), "world.heights neodpovídá world.txt"
    out = np.frombuffer(data[8:8 + hw * hh * 2], dtype="<i2").reshape(hh, hw) / 100.0
    out = out.copy()
    finish_terrain(out, grid, region_vertices(load_sectors()))
    write_heights(MAPS / "world.heights", out)
    write_lod_colors(grid, out, W, H)


if __name__ == "__main__":
    import sys
    if "--finish" in sys.argv:
        finish_files()
    else:
        build()

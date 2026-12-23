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

import crossings
import harbours
import roads as roadnet
import water as hydro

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
BLOCKING = set("]¶#QKwDIHJVFhOM~xuCTYARoNZyzq!"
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
        s = {"name": name, "rows": rows, "w": w, "h": len(rows), "bridges": crossings.load(MAPS / f"{name}.bridges.json"), "cfg": parse_scene(name), "west": None, "east": None}
        crossings.check(name, rows, s["bridges"])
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

    # šum je z mřížky a kreslil by jezera a hřbety s rovnými hranami podle os: pokroucení souřadnic je zaoblí
    warp = np.random.RandomState(259)
    push = [34.0 * (value_noise(W + 1, H + 1, 95, warp) - 0.5) * 2 + 9.0 * (value_noise(W + 1, H + 1, 28, warp) - 0.5) * 2 for _ in range(2)]
    macro = ndimage.map_coordinates(macro, [zv + push[0], xv + push[1]], order=1, mode="nearest")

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
    # čím větší rozdíl výšek, tím delší svah – hřbet nebo kopec regionu tak vyznívá do krajiny, místo aby u hranice končil
    gap_h = ndimage.gaussian_filter(np.where(d_has < 200, np.abs(nearest_region - macro), 0.0), 14.0)
    blend = smoothstep(0.0, 1.0, (d_has - 2.0) / np.clip(9.0 * gap_h, 45.0, 170.0))
    out = np.where(has, region_h, nearest_region * (1 - blend) + macro * blend)

    # --- voda: zaplavení od odtoku (priority flood) v hrubé mřížce 2×2, regiony jsou překážka
    C = 2
    # řeka se drží dál od hranic regionů a hlavně od jejich výjezdů (cesta z brány nesmí končit ve vodě);
    # zvýšení platí jen pro hledání toku, terén se jím nemění
    shy = 2.0 * smoothstep(16.0, 0.0, d_sector)
    region_water = np.zeros((H, W), dtype=bool)
    for s in sectors:
        block = np.array([list(line) for line in s["rows"]], dtype="<U1")
        region_water[s["oz"]:s["oz"] + s["h"], s["ox"]:s["ox"] + s["w"]] |= (block == "~") & s["shape"]
    shy *= smoothstep(8.0, 30.0, ndimage.distance_transform_edt(~region_water))     # k vodě regionu řeka naopak smí
    for s in sectors:
        for side in ("west", "east"):
            if s[side]:
                tx, tz = s[side]
                ex, ez = s["ox"] + (-14 if side == "west" else s["w"] + 14), s["oz"] + tz
                shy += 7.0 * np.exp(-(((zv[:H, :W] - ez) ** 2 + (xv[:H, :W] - ex) ** 2) / 26.0 ** 2))
    hc = (out[:H, :W] + shy)[::C, ::C]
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
    acc = drainage(parent, order).reshape(gh, gw)
    depth = filled - hc
    lake_c = (depth > 0.35) & ~inside_c
    lab_c, n_c = ndimage.label(lake_c)
    if n_c:
        sizes = ndimage.sum(lake_c, lab_c, range(1, n_c + 1))
        ok_ids = np.nonzero((sizes >= 300) & (sizes <= 9000))[0]
        keep_ids = ok_ids[np.argsort(-sizes[ok_ids])][:16] + 1     # jen pár skutečných jezer, zbytek kotlin zanesený
        lake_c = np.isin(lab_c, keep_ids)
    stream_c = (acc > 4200) & ~inside_c & ~lake_c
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
        body, _ = ndimage.label(np.isin(block, ["~", "B"]) & s["shape"], np.ones((3, 3)))   # souvislá voda regionu
        ends = []
        for k in range(1, n_e + 1):
            zz, xx = np.nonzero((lab_e == k) & edge)
            if len(zz) == 0:
                continue
            ez, ex = int(np.mean(zz)), int(np.mean(xx))
            ez_, ex_ = int(zz[0]), int(xx[0])
            # krok ven z regionu (od jeho středu)
            vx, vz = ex - s["w"] / 2, ez - s["h"] / 2
            norm = math.hypot(vx, vz) or 1.0
            gx, gz = s["ox"] + ex, s["oz"] + ez
            for step in range(4, 40):
                ox_ = int(gx + vx / norm * step)
                oz_ = int(gz + vz / norm * step)
                cx_, cz_ = ox_ // C, oz_ // C
                if 0 <= cz_ < gh and 0 <= cx_ < gw and parent[cz_ * gw + cx_] >= 0 and not inside_c[cz_, cx_]:
                    ends.append({"width": max(3.0, len(zz) * 0.8), "edge": (gx, gz), "cell": cz_ * gw + cx_, "level": float(nearest_region[gz, gx]), "part": body[ez_, ex_]})
                    break
        if not ends:
            continue
        ends.sort(key=lambda e: e["level"] + float(filled.ravel()[e["cell"]]) * 0.01)
        connections.append((i, ends))
    capture_rivers(connections, parent, acc, filled, inside_c, lake_c)
    children.clear()
    order = flow_down_order(parent, order)
    acc[:] = drainage(parent, order).reshape(gh, gw)
    for c in order:
        p = parent[c]
        if p >= 0:
            children.setdefault(int(p), []).append(int(c))
    stream_c = (acc > 4200) & ~inside_c & ~lake_c
    river_c = (acc > 9000) & ~inside_c & ~lake_c
    for i, ends in connections:
        for k, e in enumerate(ends):
            path = trace_down(e["cell"]) if k == 0 else trace_up(e["cell"])
            e["path"] = path
            for c in path:
                cz_, cx_ = divmod(int(c), gw)
                forced[cz_, cx_] = True
    stream_c |= forced

    # zpět do plného rozlišení: šířka podle povodí
    up = lambda m: np.repeat(np.repeat(m, C, axis=0), C, axis=1)[:H, :W]
    lake = (ndimage.gaussian_filter(up(lake_c).astype(float), 2.2) > 0.5) & ~inside      # oblé břehy bez zubů mřížky
    # D-258: řeky jako hladké toky – v rovině meandrují, šířka roste po proudu, přítoky se vlévají šikmo po proudu
    acc_flat = acc.ravel()
    active = (stream_c | forced).ravel()
    target, minimum, into_region = {}, {}, set()
    for i, ends in connections:
        for k, e in enumerate(ends):
            c, point = int(e["cell"]), (e["edge"][0] + 0.5, e["edge"][1] + 0.5)
            target[c] = {"head" if k == 0 else "tail": point}
            minimum[c] = min(e["width"], 9.0)
            if k:
                into_region.add(c)
    # pramen přímo u výjezdu z regionu nemá smysl (cesta by hned stála ve vodě): takový začátek toku se vynechá
    at_exit = np.zeros((gh, gw), dtype=bool)
    for s in sectors:
        for side in ("west", "east"):
            if s[side]:
                ex, ez = s["ox"] + (-12 if side == "west" else s["w"] + 12), s["oz"] + s[side][1]
                at_exit |= np.hypot(xv[:H:C, :W:C] - ex, zv[:H:C, :W:C] - ez) < 26
    at_exit = at_exit.ravel()
    for c in reversed(order):
        if active[c] and at_exit[c] and c not in target and not any(active[k] for k in children.get(c, [])):
            active[c] = False
    ends_in = [c for c in np.flatnonzero(active) if parent[c] >= 0 and not active[parent[c]]]
    for c in ends_in:                                  # ústí do jezera: koryto sahá až do vody
        if c not in target:
            pz_, px_ = divmod(int(parent[c]), gw)
            target[int(c)] = {"tail": (px_ * C + C / 2, pz_ * C + C / 2)}
    macro_soft = ndimage.gaussian_filter(out, 10.0)
    fall = np.hypot(*np.gradient(macro_soft))[:H, :W]
    calm = smoothstep(6.0, 40.0, d_sector) * smoothstep(8.0, 60.0, rim)
    courses = hydro.trace_courses(parent, acc_flat, active, into_region)
    courses = hydro.shape_courses(courses, acc_flat, gw, C, fall, calm, np.random.default_rng(258), target, minimum)
    rivers, gravel = hydro.draw_courses(courses, (H, W))
    # pramen: tok nezačíná uprostřed lesa uťatým korytem, ale tůňkou mezi kameny
    spring = np.zeros((H, W), dtype=bool)
    for line, _ in courses:
        x, z = line[0]
        if rivers[max(0, int(z) - 9):int(z) + 10, max(0, int(x) - 9):int(x) + 10].sum() > 70:
            continue                                   # začíná u jiné vody
        spring |= np.hypot(xs + 0.5 - x, (zs + 0.5 - z) * 1.25) < 3.1
    spring &= ~ndimage.binary_dilation(inside | lake, iterations=6)
    rivers |= spring
    rivers &= ~inside & ~lake
    gravel &= ~inside & ~lake & ~rivers
    river_w = np.full((H, W), 3.0)
    for line, w_ in courses:
        river_w[np.clip(line[:, 1].astype(int), 0, H - 1), np.clip(line[:, 0].astype(int), 0, W - 1)] = w_
    mid = np.zeros((H, W), dtype=bool)
    for line, _ in courses:
        mid[np.clip(line[:, 1].astype(int), 0, H - 1), np.clip(line[:, 0].astype(int), 0, W - 1)] = True
    iz, ix = ndimage.distance_transform_edt(~mid, return_distances=False, return_indices=True)
    river_w = river_w[iz, ix]
    # hladina podél toku: vyhlazená čára občas přejde přes výběžek svahu, voda si ale drží úroveň, na kterou už klesla
    course_level = np.full((H, W), np.inf)
    for line, _ in courses:
        z, x = np.clip(line[:, 1].astype(int), 0, H - 1), np.clip(line[:, 0].astype(int), 0, W - 1)
        np.minimum.at(course_level, (z, x), np.minimum.accumulate(filled[np.minimum(z // C, gh - 1), np.minimum(x // C, gw - 1)] - np.where(lake[z, x], 0.0, shy[z, x])))
    course_level = course_level[iz, ix]
    print("toky:", len(courses), "délka (m):", sum(len(line) for line, _ in courses))

    # výšky vody: jezera rovná na hladině přelivu, řeky zaříznuté a po proudu klesající
    filled_full = np.repeat(np.repeat(filled, C, axis=0), C, axis=1)[:H, :W]
    filled_full = np.where(lake, filled_full, filled_full - shy)       # pomocné zvýšení u regionů do terénu nepatří
    s_out = out[:H, :W]
    # kotliny bez jezera jsou zanesené (rovina), terén všude odtéká
    s_out[~inside] = np.maximum(s_out[~inside], filled_full[~inside])
    s_out[lake] = filled_full[lake] - 0.4
    shore = ndimage.binary_dilation(lake, iterations=3) & ~lake & ~inside
    s_out[shore] = np.minimum(s_out[shore], filled_full[shore] + 0.4)
    filled_soft = ndimage.gaussian_filter(np.where(rivers, course_level, filled_full), 3.0)
    s_out[rivers] = np.minimum(course_level[rivers], filled_soft[rivers]) - 0.7   # hladina plynule klesá po proudu
    banks = ndimage.binary_dilation(rivers, iterations=2) & ~rivers & ~inside & ~lake
    s_out[banks] = np.minimum(s_out[banks], course_level[banks] + 0.3)
    # u hranice regionu navazuje hladina řeky na vodu regionu
    for i, ends in connections:
        for k, e in enumerate(ends):
            level = e["level"]
            for c in e["path"]:
                cz_, cx_ = divmod(int(c), gw)
                bottom = float(filled[cz_, cx_]) - 0.7
                level = min(level, bottom) if k == 0 else max(level, bottom)
                zone = (slice(max(0, cz_ * C - 3), cz_ * C + 5), slice(max(0, cx_ * C - 3), cx_ * C + 5))
                s_out[zone] = np.where(rivers[zone], level, s_out[zone])
    out[:H, :W] = s_out
    hydro.shape_valley(out, rivers, s_out, has | np.pad(ndimage.binary_dilation(lake, iterations=3), ((0, 1), (0, 1)), mode="edge"), river_w)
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
    rnd_soft = value_noise(W, H, 6, random.Random(260))
    # tůňka vznikne jen na rovině s odstupem od řek, jezer a svahů (na stráni by visela) a má oblý tvar
    plain = ndimage.maximum_filter(np.hypot(*np.gradient(ndimage.gaussian_filter(out, 4.0)))[:H, :W], size=13) < 0.2
    away = ndimage.distance_transform_edt(~(rivers | lake)) > 14
    pond = wet & plain & away & (ndimage.gaussian_filter(n_detail[:H, :W], 1.8) + 0.05 * (rnd_soft - 0.5) > 0.69)
    pond_id, _ = ndimage.label(pond)
    pond &= (np.bincount(pond_id.ravel()) >= 14)[pond_id]
    grid[wet & (rand < 0.18) & ~trees] = "m"
    grid[wet & (rand > 0.9)] = "k"
    grid[pond] = "~"
    # pole a meze kolem vesnic (lány podél vrstevnic)
    farm = (wv["farm"] > 0.5) & (ndimage.gaussian_filter(slope, 5.0) < 0.2) & (slope < 0.35) & ~forest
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
    # pláž u jezer nepravidelně široká; u řek štěrk na vnitřní straně zákrutů, jinde vrby, rákosí a kameny
    to_lake = ndimage.distance_transform_edt(~lake)
    grid[(to_lake > 0) & (to_lake < 0.8 + 2.6 * n_detail[:H, :W] ** 1.5) & ~inside] = "_"
    to_river = ndimage.distance_transform_edt(~(rivers | lake))
    bank = (to_river > 0) & (to_river < 3.6)
    grid[bank & np.isin(grid, ["R", "Y", FURROWS, WHEAT, VEG, ""])] = ","
    grid[bank & (rand < 0.10) & (n_forest[:H, :W] > 0.42)] = "k"
    grid[bank & (to_river > 1.5) & (rand > 0.965)] = "T"
    grid[bank & (to_river < 2.0) & (rand > 0.90) & (rand < 0.92)] = "r"
    grid[gravel & (to_river < 4.0)] = "_"
    around = ndimage.binary_dilation(spring, iterations=2) & ~rivers & ~inside
    grid[around] = np.where(rand[around] < 0.25, "r", np.where(rand[around] < 0.5, "k", ","))
    grid[lake] = "~"
    grid[rivers] = "~"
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
                    if here not in "B~" and (here in NATURE or here in "D#"):   # most, start i postavy zůstávají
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

    # --- mosty regionů a silnice (D-258): trasa po souši, řeku přejde jen kolmým mostem
    bridges = []
    for s in sectors:
        bridges += [crossings.shifted(b, s["ox"], s["oz"], b["id"]) for b in s["bridges"]]
    town = [s for s in sectors if s["w"] >= 256]

    def kind_at(x, z, wide):
        near_town = any(s["ox"] - 90 < x < s["ox"] + s["w"] + 90 and s["oz"] - 90 < z < s["oz"] + s["h"] + 90 for s in town)
        return crossings.kind_for(wide, road=True, main=near_town or wide > 11, town=False)

    ponds = (grid == "~") & ~lake & ~rivers & ~inside
    standing = (grid == "~") & ~ponds
    net = roadnet.Network(out, standing, ndimage.binary_dilation(inside, iterations=5), 25.0 * (rim < RIM * 0.8), kind_at)
    print("možných přechodů přes řeky:", len(net.options))
    roads = []

    def build_road(start, goals, name, limit=np.inf, gate=None, gate_end=None):
        found = net.route(start, goals, limit)
        if found is None:
            return None
        lines, _ = found
        if gate:
            lines[0] = [gate] + lines[0]
        if gate_end:
            lines[-1] = lines[-1] + [gate_end]
        smooth_lines = [net.smooth(line) for line in lines]
        cells = []
        for line in smooth_lines:                    # tůňky v trase i těsně vedle ní jsou vysušené
            for x, z in line:
                near = (slice(max(0, int(z) - 5), int(z) + 6), slice(max(0, int(x) - 5), int(x) + 6))
                grid[near] = np.where(ponds[near], ",", grid[near])
            cells += roadnet.carve(grid, owner, line)
        roads.append({**name, "cells": cells, "lines": smooth_lines})
        return roads[-1]

    for e in exits:
        net.open_around(*e["out"])
    for ia in range(len(sectors) - 1):
        a, b = sectors[ia], sectors[ia + 1]
        ea = next(e for e in exits if e["sector"] == ia and e["side"] == "east")
        eb = next(e for e in exits if e["sector"] == ia + 1 and e["side"] == "west")
        made = build_road(ea["out"], [eb["out"]], {"from": a["name"], "to": b["name"]}, gate=ea["edge"], gate_end=eb["edge"])
        assert made, f"silnice {a['name']} → {b['name']} nenalezena"
    # vedlejší cesty království, které míří ven z regionu, se napojí na nejbližší silnici (cesta nekončí v ničem)
    loose = np.isin(grid, ["="]) & inside & ndimage.binary_dilation(~inside, iterations=4)
    side_id, side_n = ndimage.label(ndimage.binary_dilation(loose, iterations=2))
    for k in range(1, side_n + 1):
        zz, xx = np.nonzero((side_id == k) & loose)
        x, z = int(np.mean(xx)), int(np.mean(zz))
        s = sectors[owner[zz[0], xx[0]]]
        if s["w"] < 256 or any(math.hypot(x - e["edge"][0], z - e["edge"][1]) < 25 for e in exits):
            continue
        vx, vz = x - (s["ox"] + s["w"] / 2), z - (s["oz"] + s["h"] / 2)
        side = (float(np.sign(vx)), 0.0) if abs(vx) / s["w"] > abs(vz) / s["h"] else (0.0, float(np.sign(vz)))
        start = next(((x + side[0] * d, z + side[1] * d) for d in range(8, 30, 2)
                      if net.node(x + side[0] * d, z + side[1] * d) and not inside[int(z + side[1] * d), int(x + side[0] * d)]), None)
        if start:
            net.open_around(*start)
            build_road(start, None, {"from": s["name"], "to": "silnice"}, limit=1500, gate=(x, z))
    bridges += net.bridges
    for b in net.bridges:
        crossings.stamp(grid, b)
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
            if not ok(x, z) or not reachable[z, x] or territory[z, x] != sector or not (min_d <= d_sector[z, x] <= max_d):
                continue
            if any(abs(x - ax) < avoid and abs(z - az) < avoid for ax, az in spots):
                continue
            area = grid[max(0, z - radius):z + radius + 1, max(0, x - radius):x + radius + 1]
            if np.isin(area, ["~", "=", "B"]).any() or inside[max(0, z - radius):z + radius + 1, max(0, x - radius):x + radius + 1].any():
                continue
            return x, z
        return None

    # osady: rovná místa u silnic, domy lemují cestu
    hamlets = []
    soft_h = ndimage.gaussian_filter(out, 4.0)
    places = []
    for road_ in roads:
        for line in road_["lines"]:
            for i in range(40, len(line) - 40, 6):
                x, z = line[i]
                xi, zi = int(x), int(z)
                if d_sector[zi, xi] < 50 or rim[zi, xi] < RIM:
                    continue
                area = (slice(zi - 22, zi + 23), slice(xi - 26, xi + 27))
                wet_share = float((grid[area] == "~").mean())
                if wet_share > 0.01 or to_river[zi, xi] < 34 or to_lake[zi, xi] < 60:
                    continue
                places.append((float(np.ptp(soft_h[area])) + 3.0 * rnd.random(), xi, zi, i, line))
    places.sort(key=lambda p: p[0])
    for _, x, z, i, line in places:
        if len(hamlets) >= 12:
            break
        if any(math.hypot(x - hx, z - hz) < 170 for hx, hz in hamlets):
            continue
        hamlets.append((x, z))
        level_site(out, has, x, z)
        hamlet(grid, inside, line, i, rnd, wild, int(territory[z, x]))
    # souvislost přírody: kusy souše oddělené řekou spojí lávky, klády a brody v úzkých místech
    wild_zone = ~ndimage.binary_dilation(inside, iterations=6) & (rim > RIM * 0.6)
    crossings.link(grid, bridges, lambda c: c not in BLOCKING and c != " ", "wild", min_size=250, reach=14.0, zone=wild_zone, still=lake | ponds)
    connect_islands(grid, inside, sectors)
    walk = ~np.isin(grid, list(BLOCKING)) & (grid != " ")
    lab, _ = ndimage.label(walk)
    s0 = sectors[0]
    start = next((s0["ox"] + x, s0["oz"] + z) for z, r_ in enumerate(s0["rows"]) for x, c in enumerate(r_) if c == "@")
    reachable = lab == lab[start[1], start[0]]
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

    # B je jen půdorys mostu ze záznamu, nic navíc
    deck = np.zeros((H, W), dtype=bool)
    for b in bridges:
        zone, mask, _, _ = crossings.rectangle(b, (H, W))
        deck[zone] |= mask
    grid[(grid == "B") & ~deck] = "~"
    finish_terrain(out, grid, has, bridges)
    # strmá stráň je skála: balvany a suť místo trávy a stromů (D-257)
    steep = cell_slopes(out)[:H, :W] > 1.1
    bare = steep & np.isin(grid, list(".,*dkTYAm"))
    grid[bare & (rand < 0.30)] = "r"
    grid[bare & (rand < 0.12)] = "R"
    crossings.save(MAPS / "world.bridges.json", bridges)
    write_heights(MAPS / "world.heights", out)
    harbours.save(harbours.Harbour(grid, out, bridges).place())      # mola a lodě (D-261)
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

def connect_islands(grid, inside, sectors):
    """Louka uzavřená v houštině se spojí průsekem s okolím. Vodu nepřekračuje – o tu se starají mosty (D-258)."""
    H, W = grid.shape
    s0 = sectors[0]
    start = next((s0["ox"] + x, s0["oz"] + z) for z, r in enumerate(s0["rows"]) for x, c in enumerate(r) if c == "@")
    walk = ~np.isin(grid, list(BLOCKING)) & (grid != " ")
    lab, n = ndimage.label(walk)
    sizes = np.bincount(lab.ravel(), minlength=n + 1)
    main = lab == lab[start[1], start[0]]
    dist, idx = ndimage.distance_transform_edt(~main, return_indices=True)
    for k in np.flatnonzero(sizes >= 30):
        if k == 0 or k == lab[start[1], start[0]]:
            continue
        part = ndimage.find_objects(lab == k)[0] if sizes[k] < 0 else None
        zz, xx = np.nonzero(lab == k) if part is None else (None, None)
        i = int(np.argmin(dist[zz, xx]))
        z0, x0 = int(zz[i]), int(xx[i])
        z1, x1 = int(idx[0][z0, x0]), int(idx[1][z0, x0])
        steps = int(max(abs(x1 - x0), abs(z1 - z0))) + 1
        path = [(round(x0 + (x1 - x0) * t / steps), min(H - 1, round(z0 + (z1 - z0) * t / steps) + d)) for t in range(steps + 1) for d in (0, 1)]
        if any(grid[z, x] in "~B" or inside[z, x] for x, z in path):
            continue
        for x, z in path:
            if grid[z, x] in BLOCKING:
                grid[z, x] = ","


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
    fixed = hydro.touching(np.isin(grid, ["~", "B"]))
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


def drainage(parent, order):
    """Povodí každého pole (počet polí, ze kterých sem steče voda); order = pole od odtoku proti proudu."""
    acc = np.ones(len(parent))
    for c in reversed(order):
        p = parent[c]
        if p >= 0:
            acc[p] += acc[c]
    return acc


def flow_down_order(parent, order):
    """Pořadí od odtoků proti proudu po změně stromu odtoku."""
    kids = {}
    roots = []
    for c in order:
        if parent[c] >= 0:
            kids.setdefault(int(parent[c]), []).append(c)
        else:
            roots.append(c)
    out = []
    while roots:
        c = roots.pop()
        out.append(c)
        roots.extend(kids.get(c, []))
    assert len(out) == len(order), "strom odtoku má smyčku"
    return out


def capture_rivers(connections, parent, acc, filled, blocked, lakes, reach=110):
    """D-258: široká řeka, která regionem protéká, nesmí na jeho horním konci začínat z ničeho. Nejbližší přirozený tok
    se do ní stočí (projde regionem) a od dolního konce teče dál; za odbočkou zůstane z původního koryta jen potok."""
    gh, gw = filled.shape
    level = filled.ravel()
    flow = acc.ravel()
    for _, ends in connections:
        outlet = ends[0]
        for e in ends[1:]:
            if e["width"] < 6 or e["part"] != outlet["part"]:
                continue
            below, c = set(), int(outlet["cell"])
            while c >= 0:
                below.add(c)
                c = int(parent[c])
            start = int(e["cell"])
            if start in below:
                continue
            heap, best, back, found = [(0.0, start)], {start: 0.0}, {}, None
            while heap:
                d, c = heapq.heappop(heap)
                if d > best[c]:
                    continue
                if flow[c] > 6000 and c not in below:
                    found = c
                    break
                cz, cx = divmod(c, gw)
                for dz in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nz, nx = cz + dz, cx + dx
                        if not (dz or dx) or not (0 <= nz < gh and 0 <= nx < gw) or blocked[nz, nx] or lakes[nz, nx]:
                            continue
                        n = nz * gw + nx
                        nd = d + math.hypot(dz, dx) * (1.0 + 0.5 * max(0.0, level[n] - level[start] - 2.0))
                        if n not in below and nd < best.get(n, reach):
                            best[n], back[n] = nd, c
                            heapq.heappush(heap, (nd, n))
            if found is None:
                continue
            path = [found]
            while path[-1] != start:
                path.append(back[path[-1]])
            for a, b in zip(path, path[1:]):
                parent[a] = b
                level[b] = min(level[b], level[a] - 0.002)
            parent[start] = outlet["cell"]
            print("řeka stočená do regionu:", divmod(found, gw)[::-1], "→", divmod(start, gw)[::-1], len(path) * 2, "m")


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


def level_site(out, has, cx, cz, rx=30, rz=26, slope=0.05):
    """Místo pro osadu: skoro rovná plocha (sklon nejvýš slope), do okolí přechází na 30 m."""
    H, W = out.shape
    z0, z1, x0, x1 = max(cz - rz - 32, 0), min(cz + rz + 33, H), max(cx - rx - 32, 0), min(cx + rx + 33, W)
    zs, xs = np.mgrid[z0:z1, x0:x1]
    part = out[z0:z1, x0:x1]
    core = ((xs - cx) / rx) ** 2 + ((zs - cz) / rz) ** 2 <= 1
    a = np.stack([xs[core] - cx, zs[core] - cz, np.ones(core.sum())], axis=1)
    gx, gz, level = np.linalg.lstsq(a, part[core], rcond=None)[0]
    k = min(1.0, slope / (math.hypot(gx, gz) + 1e-9))
    plane = level + k * (gx * (xs - cx) + gz * (zs - cz)) + 0.15 * (part - ndimage.gaussian_filter(part, 6.0))
    d = np.maximum(np.hypot((xs - cx) / rx, (zs - cz) / rz) - 1.0, 0.0) * min(rx, rz)
    w = smoothstep(30.0, 0.0, d) * ~has[z0:z1, x0:x1]
    out[z0:z1, x0:x1] = part * (1 - w) + plane * w


def hamlet(grid, inside, line, at, rnd, wild, sector):
    """Osada u silnice: domy po obou stranách cesty průčelím k ní, za nimi zahrady s plotem, studna na návsi, pole,
    na kraji stodola nebo větrný mlýn a vesničané."""
    H, W = grid.shape
    houses = 0

    def spot(i, side, off):
        i = min(max(i, 2), len(line) - 3)
        t = line[i + 2] - line[i - 2]
        t = t / max(math.hypot(*t), 1e-6)
        return int(round(line[i][0] - t[1] * side * off)), int(round(line[i][1] + t[0] * side * off)), t

    def free(x, z, r, chars="=B~|"):
        return all(0 <= xx < W and 0 <= zz < H and not inside[zz, xx] and grid[zz, xx] not in chars and grid[zz, xx] != HOUSE
                   for zz in range(z - r, z + r + 1) for xx in range(x - r, x + r + 1))

    for k in range(-3, 4):
        for side in (-1, 1):
            if rnd.random() < 0.22:
                continue
            for off in (4, 5):
                x, z, t = spot(at + k * 6, side, off)
                if free(x, z, 1) and free(x, z, 2, "|"):
                    for zz in range(z - 2, z + 3):
                        for xx in range(x - 2, x + 3):
                            if grid[zz, xx] not in "=B~":
                                grid[zz, xx] = "."
                    grid[z, x] = HOUSE
                    houses += 1
                    # plot zahrady za domem (na straně od cesty)
                    along_x = abs(t[0]) >= abs(t[1])
                    nx, nz = -t[1] * side, t[0] * side
                    for q in range(-2, 3):
                        fx, fz = (x + q, z + int(np.sign(nz)) * 4) if along_x else (x + int(np.sign(nx)) * 4, z + q)
                        if 0 <= fx < W and 0 <= fz < H and grid[fz, fx] not in "=B~" and grid[fz, fx] != HOUSE and not inside[fz, fx]:
                            grid[fz, fx] = "|"
                    break
    for off in (3, 4):
        x, z, _ = spot(at + 3, 1, off)
        if free(x, z, 0) and grid[z, x] == "." or free(x, z, 1):
            grid[z, x] = "O"
            break
    side = 1 if rnd.random() < 0.5 else -1
    fx, fz, t = spot(at, side, 17)
    along_x = abs(t[0]) >= abs(t[1])
    rx, rz = (15, 4) if along_x else (4, 15)
    for z in range(fz - rz, fz + rz + 1):
        for x in range(fx - rx, fx + rx + 1):
            if 0 <= x < W and 0 <= z < H and not inside[z, x] and grid[z, x] in ".,*dkTYAr" + WHEAT + VEG + FURROWS:
                grid[z, x] = (WHEAT if (x // 7) % 2 else VEG) if z % 2 else FURROWS
    for i, side in ((at + 27, 1), (at - 27, 1), (at + 27, -1), (at - 27, -1)):
        if not 4 < i < len(line) - 5:
            continue
        x, z, _ = spot(i, side, 7)
        if free(x, z, 3):
            for zz in range(z - 3, z + 4):
                for xx in range(x - 3, x + 4):
                    grid[zz, xx] = "."
            grid[z, x] = MILL if rnd.random() < 0.5 else BARN
            break
    for k in range(min(3, max(1, houses // 2))):
        x, z, _ = spot(at - 5 + k * 5, 1 if k % 2 else -1, 1)
        wild.append({"type": "npc", "pos": [x, z], "sector": sector,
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
    ("~", "#2c6c80"), ("=B+$", "#8f7352"),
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


def finish_terrain(out, grid, has, bridges):
    """Konečná úprava výšek nad hotovými znaky: voda a břehy, sklon cest, plácky pod domy (D-249, D-255)."""
    hydro.settle_water(out, grid, has)
    wet = hydro.touching(hydro.water_cells(grid))
    crossings.bank_levels(out, grid, bridges)
    crossings.settle(out, bridges, wet)
    limit_road_slope(out, grid)
    road = hydro.touching(np.isin(grid, list(ROAD_CHARS)))
    hydro.shape_banks(out, grid, has, road)
    hydro.level_pads(out, grid, HOUSE + BARN + MILL + "HJ", has | road | wet, town=has & ~wet)
    solid = road | wet | hydro.touching(np.isin(grid, list("#QHDE") + [HOUSE, BARN, MILL]))
    solid |= ndimage.binary_dilation(hydro.touching(np.isin(grid, [HOUSE, BARN, MILL])), iterations=1)
    for footprint, half in (("\ue1a2", 14), ("\ue1a3", 12), ("K", 5)):
        solid |= ndimage.binary_dilation(hydro.touching(grid == footprint), iterations=half, structure=np.ones((3, 3)))
    hydro.relax_slopes(out, solid)
    limit_road_slope(out, grid)
    hydro.door_pads(out, grid, HOUSE + BARN + MILL + "HJ", wet, road)
    crossings.settle(out, bridges, wet)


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
    return hydro.touching(cells)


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
    bridges = crossings.load(MAPS / "world.bridges.json")
    finish_terrain(out, grid, region_vertices(load_sectors()), bridges)
    crossings.save(MAPS / "world.bridges.json", bridges)
    write_heights(MAPS / "world.heights", out)
    harbours.save(harbours.Harbour(grid, out, bridges).place())
    (MAPS / "world.txt").write_text("\n".join("".join(r) for r in grid) + "\n", encoding="utf-8", newline="\n")
    write_lod_colors(grid, out, W, H)


if __name__ == "__main__":
    import sys
    if "--finish" in sys.argv:
        finish_files()
    else:
        build()

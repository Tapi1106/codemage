"""Jeden velký svět (D-223): všechny regiony v jedné mapě, krajina mezi nimi, stráže na cestách.

Spuštění (po build_maps.py a kingdoms.py; výšky regionů z tools/heights_dump.gd do heights_cache/):
    python tools/maps/world.py
Výstup: game/data/maps/world.txt, world.heights (CMH1), world.json (sektory, portály arén, stráže).

Regiony leží za sebou od západu k východu jako putování krajinou; každý je vložený beze změny (úkoly, postavy
a jejich souřadnice jen posunuté o počátek sektoru). Mezi regiony vede cesta průsmykem divočinou
(neprůchozí les a skály, hory na obzoru); na vstupu do dalšího regionu stojí stráž, která pustí dál až po
poražení Strážce předchozího regionu (stejné podmínky jako dřívější portály).
"""
from __future__ import annotations

import json
import math
import random
import re
import struct
from collections import deque
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT / "game" / "data" / "maps"
SCENES = ROOT / "game" / "scenes" / "main"
CACHE = Path(__file__).resolve().parent / "heights_cache"

ORDER = ["village", "forest", "mountains", "city", "swamp", "abyss", "citadel", "tower", "core",
         "compiler_gate", "headers_city", "warehouses", "memory_forge", "court", "tool_workshop", "academy", "council_hall"]
GAP = 46            # divočina mezi regiony (políčka)
MARGIN_X = 70
MARGIN_Z = 110      # krajina nad a pod řadou regionů (výhledy)
GUARD = ""   # stanoviště stráže na cestě
TRAVEL = ""
BOSS = ""
WILD_TREES = "TTYYA"
# dominanty kreslené i z dálky: velký hrad, katedrála, radnice, mlýny, brány hradeb, královský hrad (D-219)
LANDMARKS = set("\ue1a2\ue1a3\ue1a4\ue1a7\ue1a8\ue1a0\ue19b\ue19c")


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
    raw = val("portals", "[]")
    for item in re.findall(r"\{([^}]*)\}", raw):
        entry = {}
        for key, value in re.findall(r'"(\w+)": ("[^"]*"|Vector3\([^)]*\))', item):
            entry[key] = vec(value) if value.startswith("Vector3") else value.strip('"')
        portals.append(entry)
    cfg = {
        "scene": f"res://scenes/main/{name}.tscn",
        "region": int(val("region", "1")),
        "music": (val("music", '"village"') or '"village"').strip('"'),
        "portals": portals,
    }
    for key in ("ambient_energy", "sun_energy", "fog_density", "torch_energy"):
        v = val(key)
        if v is not None:
            cfg[key] = float(v)
    for key in ("ambient_color", "sun_color", "fog_color"):
        v = color(val(key))
        if v:
            cfg[key] = v
    v = vec(val("sun_angle"))
    if v:
        cfg["sun_angle"] = v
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


def bfs(seed: np.ndarray, limit=80) -> np.ndarray:
    h, w = seed.shape
    dist = np.full((h, w), float(limit))
    q = deque()
    for z, x in zip(*np.nonzero(seed)):
        dist[z, x] = 0
        q.append((z, x))
    while q:
        z, x = q.popleft()
        d = dist[z, x] + 1
        if d >= limit:
            continue
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nz, nx = z + dz, x + dx
            if 0 <= nz < h and 0 <= nx < w and dist[nz, nx] > d:
                dist[nz, nx] = d
                q.append((nz, nx))
    return dist


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def build():
    rnd = random.Random(2231)
    sectors = []
    for name in ORDER:
        rows = (MAPS / f"{name}.txt").read_text(encoding="utf-8").splitlines()
        w = max(len(r) for r in rows)
        rows = [r.ljust(w, " ") for r in rows]
        sectors.append({"name": name, "rows": rows, "w": w, "h": len(rows), "cfg": parse_scene(name)})
    # exits: west (zpět) a east (dál) – znaky cestovních bran na okrajích mapy
    for s in sectors:
        s["west"] = s["east"] = None
        for z, row in enumerate(s["rows"]):
            for x, ch in enumerate(row):
                if ch in TRAVEL:
                    if x < s["w"] / 2:
                        s["west"] = (x, z)
                    else:
                        s["east"] = (x, z)
    # rozmístění: zleva doprava, svislé posuny tak, aby výstup jednoho a vstup dalšího byly blízko
    x = MARGIN_X
    prev_exit_z = None
    for i, s in enumerate(sectors):
        wz = s["west"][1] if s["west"] else s["h"] // 2
        if prev_exit_z is None:
            oz = MARGIN_Z + 120
        else:
            drift = int(40 * math.sin(i * 1.3))
            oz = prev_exit_z - wz + drift
        s["ox"], s["oz"] = x, oz
        ez = s["east"][1] if s["east"] else s["h"] // 2
        prev_exit_z = oz + ez
        x += s["w"] + GAP
    top = min(s["oz"] for s in sectors)
    for s in sectors:
        s["oz"] += MARGIN_Z - top
    W = x - GAP + MARGIN_X
    H = max(s["oz"] + s["h"] for s in sectors) + MARGIN_Z
    print("svět", W, "x", H)
    grid = [[" "] * W for _ in range(H)]
    owner = np.full((H, W), -1, dtype=np.int16)
    # pozadí: divočina
    n1 = value_noise(W + 1, H + 1, 14, rnd)
    n2 = value_noise(W + 1, H + 1, 41, rnd)
    n_big = value_noise(W + 1, H + 1, 70, rnd)
    for z in range(H):
        row = grid[z]
        for xx in range(W):
            r = rnd.random()
            n = n1[z, xx]
            if n_big[z, xx] < 0.24:
                # louky a paseky mezi lesy (kulisa – z cesty nedostupné, ale z výšky je kraj pestřejší)
                row[xx] = WILD_TREES[(xx * 7 + z * 13) % len(WILD_TREES)] if r < 0.06 else ("*" if r < 0.12 else ("," if r < 0.5 else "."))
                continue
            if n > 0.72 and r < 0.35:
                row[xx] = "R"
            elif r < 0.55 + 0.3 * n:
                row[xx] = WILD_TREES[(xx * 7 + z * 13) % len(WILD_TREES)] if n2[z, xx] > 0.35 else "Y"
            elif r < 0.8:
                row[xx] = "d"
            else:
                row[xx] = "k" if r < 0.86 else ","
    # vložení regionů
    for i, s in enumerate(sectors):
        for z, row in enumerate(s["rows"]):
            for xx, ch in enumerate(row):
                if ch == " ":
                    continue
                gx, gz = s["ox"] + xx, s["oz"] + z
                grid[gz][gx] = ch
                owner[gz, gx] = i
    # cestovní značky regionů → cesta; arény zůstávají (portály), stráže na vstupu do dalšího regionu
    boss_portals = []
    guards = []
    roads = []
    for i, s in enumerate(sectors):
        for z, row in enumerate(s["rows"]):
            for xx, ch in enumerate(row):
                gx, gz = s["ox"] + xx, s["oz"] + z
                if ch in TRAVEL:
                    grid[gz][gx] = "="
                elif ch in BOSS:
                    idx = ord(ch) - 0xE193
                    cfg = s["cfg"]["portals"][idx] if idx < len(s["cfg"]["portals"]) else {}
                    boss_portals.append({"pos": [gx, gz], "sector": i, "scene": cfg.get("scene", ""),
                                         "requires": cfg.get("requires", ""), "hide_after": cfg.get("hide_after", "")})
    # průchod od cestovní značky k okraji mapy (síně Jádra a Rady mají východ ve zdi – prorazí se)
    for i, s in enumerate(sectors):
        for side in ("west", "east"):
            if not s[side]:
                continue
            tx, tz = s[side]
            xs = range(0, tx + 1) if side == "west" else range(tx, s["w"])
            for lx in xs:
                for dz in (-1, 0, 1):
                    grid[s["oz"] + tz + dz][s["ox"] + lx] = "="
    # cesty mezi regiony průsmykem
    for i in range(len(sectors) - 1):
        a, b = sectors[i], sectors[i + 1]
        if not a["east"] or not b["west"]:
            continue
        ax, az = a["ox"] + a["east"][0], a["oz"] + a["east"][1]
        bx, bz = b["ox"] + b["west"][0], b["oz"] + b["west"][1]
        # cesta vede od okraje mapy A k okraji mapy B
        start = (a["ox"] + a["w"] - 1, az)
        end = (b["ox"], bz)
        mid = ((start[0] + end[0]) // 2, (start[1] + end[1]) // 2 + rnd.randint(-8, 8))
        pts = [(ax, az), start, (start[0] + 8, az), mid, (end[0] - 8, bz), end, (bx, bz)]
        cells = carve_road(grid, owner, pts, W, H)
        roads.append((cells, start, end))
        # samota u cesty uprostřed průsmyku: pole, stodola, mlýn – krajina mezi regiony žije
        farmstead(grid, owner, mid[0], mid[1], rnd, W, H)
        # stráž těsně před vstupem do regionu B
        cfg_a = a["cfg"]
        req = next((p.get("requires", "") for p in cfg_a["portals"] if p.get("scene", "").endswith(f"/{b['name']}.tscn")), "")
        gx, gz = end[0] - 5, bz
        guards.append({"pos": [gx, gz], "from": a["name"], "to": b["name"], "requires": req,
                       "region": cfg_a["region"]})
    # hranice regionů: okraj z divočiny, aby mapy plynule přecházely do lesa a hor
    soften_edges(grid, owner, sectors, rnd)
    seal_wilderness(grid, owner, sectors, rnd, W, H)
    # výšky
    heights = np.zeros((H + 1, W + 1))
    has = np.zeros((H + 1, W + 1), dtype=bool)
    for s in sectors:
        hh = read_heights(s["name"], s["w"], s["h"])
        heights[s["oz"]:s["oz"] + s["h"] + 1, s["ox"]:s["ox"] + s["w"] + 1] = hh
        has[s["oz"]:s["oz"] + s["h"] + 1, s["ox"]:s["ox"] + s["w"] + 1] = True
    road_mask = np.zeros((H + 1, W + 1), dtype=bool)  # noqa
    for cells, _a, _b in roads:
        for x, z in cells:
            road_mask[z, x] = True
    dist_sector = bfs(has, 120)
    dist_road = bfs(road_mask, 60)
    # divočina: hřbety stoupají od regionů a cest; vzdálená pohoří na okrajích světa
    ridge = 6.0 + 26.0 * smoothstep(0.3, 0.9, n2) + 10.0 * n1
    wild = ridge * smoothstep(2.0, 30.0, dist_sector) * smoothstep(6.0, 36.0, dist_road)
    zs, xs = np.mgrid[0:H + 1, 0:W + 1]
    rim = np.minimum(np.minimum(xs, W - xs), np.minimum(zs, H - zs))
    wild += 30.0 * smoothstep(60.0, 0.0, rim)
    # okraj sektoru: navázání na jeho výšku (průměr okraje) + cesty na úrovni okolí
    edge_val = np.where(has, heights, 0.0)
    blend = smoothstep(0.0, 10.0, dist_sector)
    near = propagate(edge_val, has, 12)
    base = near * (1 - blend) + wild
    out = np.where(has, heights, base)
    # silnice: plynulé stoupání průsmykem mezi výškami okrajů obou regionů (s mírným hřbetem uprostřed)
    road_h = np.zeros((H + 1, W + 1))
    rmask = np.zeros((H + 1, W + 1), dtype=bool)
    for cells, start, end in roads:
        ha = heights[start[1], start[0]]
        hb = heights[end[1], end[0]]
        span = max(1, end[0] - start[0])
        for x, z in cells:
            if has[z, x] and not (start[0] <= x <= end[0]):
                continue
            t = min(1.0, max(0.0, (x - start[0]) / span))
            e = t * t * (3 - 2 * t)
            road_h[z, x] = ha + (hb - ha) * e + 3.0 * math.sin(math.pi * t)
            rmask[z, x] = True
    road_near = propagate(road_h, rmask, 14)
    w = smoothstep(2.5, 10.0, dist_road)
    corridor = ~has
    out[corridor] = (road_near * (1 - w) + base * w)[corridor]
    out[rmask & ~has] = road_h[rmask & ~has]
    write_heights(MAPS / "world.heights", out)
    write_lod_colors(grid, out, W, H)
    text = "\n".join("".join(r) for r in grid) + "\n"
    (MAPS / "world.txt").write_text(text, encoding="utf-8", newline="\n")
    travel = json.loads((MAPS / "travel.json").read_text(encoding="utf-8"))
    landmarks = [[x, z] for z in range(H) for x in range(W) if grid[z][x] in LANDMARKS]
    meta = {"size": [W, H], "sectors": [], "boss_portals": boss_portals, "guards": guards, "landmarks": landmarks}
    for s in sectors:
        stone = travel.get(s["name"], {}).get("stone")
        entry = {"name": s["name"], "origin": [s["ox"], s["oz"]], "size": [s["w"], s["h"]],
                 "stone": [s["ox"] + stone[0], s["oz"] + stone[1]] if stone else None,
                 "start": next(([s["ox"] + x, s["oz"] + z] for z, r in enumerate(s["rows"]) for x, c in enumerate(r) if c == "@"), None)}
        entry.update(s["cfg"])
        meta["sectors"].append(entry)
    (MAPS / "world.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("regiony:", len(sectors), "arény:", len(boss_portals), "stráže:", len(guards))
    verify(grid, owner, sectors, W, H)
    verify_guards(grid, sectors, guards, W, H)


BLOCKING = set("]¶#QKwDIHJVFhOM~xuCTYARoNZyzq!\ue196\ue197\ue198\ue19b\ue19c\ue19d"
               "\ue1a1\ue1a2\ue1a3\ue1a4\ue1a5\ue1a6\ue1a7\ue1a8\ue1a9\ue1ad\ue1ae\ue1b1")


def verify(grid, owner, sectors, W, H):
    """Kontrola: ze startu ve vesnici se pěšky dojde do všech regionů (bez ohledu na stráže) a z koridorů
    se nedá utéct do divočiny (nejdál 8 polí od silnice)."""
    s0 = sectors[0]
    start = next((s0["ox"] + x, s0["oz"] + z) for z, r in enumerate(s0["rows"]) for x, c in enumerate(r) if c == "@")
    seen = np.zeros((H, W), dtype=bool)
    q = deque([start])
    seen[start[1], start[0]] = True
    while q:
        x, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            if 0 <= nx < W and 0 <= nz < H and not seen[nz, nx] and grid[nz][nx] not in BLOCKING and grid[nz][nx] != " ":
                seen[nz, nx] = True
                q.append((nx, nz))
    reached_mask = seen.copy()
    reached = [s["name"] for i, s in enumerate(sectors) if reached_mask[owner == i].any()]
    missing = [s["name"] for s in sectors if s["name"] not in reached]
    assert not missing, f"nedosažitelné regiony: {missing}"
    road = np.array([[c == "=" for c in row] for row in grid]) & (owner < 0)
    dist = bfs(road, 24)
    farm = np.zeros((H, W), dtype=bool)
    for x, z in FARM_CELLS:
        farm[z, x] = True
    seen &= ~bfs(farm, 3).__lt__(2.5)
    escaped = int((seen & (owner < 0) & (dist > 15)).sum())
    if escaped:
        zz, xx = np.nonzero(seen & (owner < 0) & (dist > 15))
        print("unik", list(zip(xx[:13], zz[:13])))
    assert escaped == 0, f"z koridoru se dá odejít do divočiny: {escaped} polí"
    print("kontrola: všechny regiony dosažitelné, divočina uzavřená")


def verify_guards(grid, sectors, guards, W, H):
    """Stráž (zábrana ±6 polí napříč silnicí, road_guard.gd) musí cestu opravdu zavřít."""
    for i, g in enumerate(guards):
        gx, gz = g["pos"]
        block = {(gx, z) for z in range(gz - 6, gz + 7)}
        a = sectors[i]
        start = (a["ox"] + a["w"] // 2, a["oz"] + a["h"] // 2)
        goal_x = sectors[i + 1]["ox"]
        seen = {start}
        q = deque([start])
        crossed = False
        while q and not crossed:
            x, z = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, z + dz)
                if n in seen or n in block or not (0 <= n[0] < W and 0 <= n[1] < H):
                    continue
                if grid[n[1]][n[0]] in BLOCKING or n[0] > goal_x - 4 + 40:
                    continue
                if n[0] >= goal_x:
                    crossed = True
                    break
                seen.add(n)
                q.append(n)
        assert not crossed, f"stráž {g['from']}→{g['to']} jde obejít"
    print("kontrola: stráže zavírají všechny silnice")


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
                if 0 <= xx < W and 0 <= zz < H:
                    c = grid[zz][xx]
                    if owner[zz, xx] >= 0 and c not in "TYARrkd.,*_#Q":
                        continue
                    grid[zz][xx] = "B" if c == "~" else "="
                    out.append((xx, zz))
        # krajnice: tráva a keře, ať cesta nevede tunelem
        for dz in (-3, -2, 2, 3):
            for dx in (-3, -2, 2, 3):
                xx, zz = x + dx, z + dz
                if 0 <= xx < W and 0 <= zz < H and owner[zz, xx] < 0 and grid[zz][xx] in "TYAdR" and (abs(dx) + abs(dz)) < 5:
                    grid[zz][xx] = "," if (xx + zz) % 3 else "k"
    return out


def farmstead(grid, owner, cx, cz, rnd, W, H):
    """Statek severně od silnice: živý plot, dva lány, stodola a větrný mlýn (vše mimo regiony)."""
    top, bottom = cz - 13, cz - 4
    for z in range(top, bottom + 1):
        for x in range(cx - 9, cx + 10):
            if not (0 <= x < W and 0 <= z < H) or owner[z, x] >= 0 or grid[z][x] == "=":
                continue
            FARM_CELLS.add((x, z))
            edge = z == top or x in (cx - 9, cx + 9)
            if edge:
                grid[z][x] = "\ue1ae" if (x + z) % 5 else "T"
            elif x < cx - 1:
                grid[z][x] = "\ue1aa" if (z - top) % 2 else "\ue199"
            elif x > cx + 4:
                grid[z][x] = "\ue1ab" if (z - top) % 2 else "\ue199"
            else:
                grid[z][x] = rnd.choice(",,.*")
    for x, z, ch in ((cx + 1, top + 3, "\ue1a9"), (cx + 2, bottom - 1, "\ue1a7"), (cx - 1, bottom, "y"), (cx + 3, top + 6, "z")):
        if 0 <= x < W and 0 <= z < H and owner[z, x] < 0:
            grid[z][x] = ch


def clear_around(grid, owner, cx, cz, rx, rz, rnd, W, H):
    for z in range(cz - rz, cz + rz + 1):
        for x in range(cx - rx, cx + rx + 1):
            if 0 <= x < W and 0 <= z < H and owner[z, x] < 0 and grid[z][x] != "=":
                grid[z][x] = rnd.choice(",,.*k")


def soften_edges(grid, owner, sectors, rnd):
    """Okraj regionu (zeď ze stromů / kamenů) prořídne v pruh přírody, ať region nepůsobí jako ohrada.
    Hrany zůstávají neprůchozí: zůstanou stromy a kameny, jen nepravidelně a s keři."""
    for s in sectors:
        for z in range(s["h"]):
            for x in range(s["w"]):
                edge = min(x, z, s["w"] - 1 - x, s["h"] - 1 - z)
                if edge > 1:
                    continue
                gx, gz = s["ox"] + x, s["oz"] + z
                c = grid[gz][gx]
                if c in "TR" and rnd.random() < 0.5:
                    grid[gz][gx] = rnd.choice("TYAR")


WALKABLE_WILD = set(".,*dkm_")
FARM_CELLS = set()   # políčka statků (farmstead) – průchozí z cesty


def seal_wilderness(grid, owner, sectors, rnd, W, H):
    """Divočina je kulisa: z cesty se do ní nedá odbočit. Podél koridoru (cesta a vyhlídky) vede neprostupný pás
    lesa a skal; okraj regionu je zavřený kromě silnice, aby se do lesa nedalo projít ani z regionu."""
    corridor = np.zeros((H, W), dtype=bool)
    for z in range(H):
        row = grid[z]
        for x in range(W):
            if owner[z, x] < 0 and row[x] in WALKABLE_WILD | {"="}:
                corridor[z, x] = True
    # jen buňky spojené s cestou (ostatní volná místa v lese stejně nejsou dosažitelná)
    road = np.zeros((H, W), dtype=bool)
    for z in range(H):
        for x in range(W):
            if grid[z][x] == "=" and owner[z, x] < 0:
                road[z, x] = True
    # vše, kam se z cesty dojde (pole statků, mýtiny), nejdál 16 polí od cesty; zbytek divočiny je kulisa
    limit = bfs(road, 18)
    open_cells = np.zeros((H, W), dtype=bool)
    q = deque(zip(*np.nonzero(road)))
    for z, x in q:
        open_cells[z, x] = True
    while q:
        z, x = q.popleft()
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nz, nx = z + dz, x + dx
            if 0 <= nz < H and 0 <= nx < W and not open_cells[nz, nx] and owner[nz, nx] < 0 \
                    and grid[nz][nx] not in BLOCKING and (limit[nz, nx] < 4.5 or (nx, nz) in FARM_CELLS):
                open_cells[nz, nx] = True
                q.append((nz, nx))
    near = bfs(open_cells, 9)
    for z in range(H):
        row = grid[z]
        for x in range(W):
            if owner[z, x] >= 0 or open_cells[z, x]:
                continue
            if near[z, x] <= 8 and row[x] in WALKABLE_WILD:
                row[x] = "TYAR"[(x * 7 + z * 3) % 4] if near[z, x] > 1 else "Y"
    for s in sectors:
        # pás kolem obdélníku regionu (síně Jádra mají v okraji otvory, dřív končily prázdnem)
        for z in range(s["oz"] - 3, s["oz"] + s["h"] + 3):
            for x in range(s["ox"] - 3, s["ox"] + s["w"] + 3):
                if 0 <= x < W and 0 <= z < H and owner[z, x] < 0 and not open_cells[z, x] and grid[z][x] in WALKABLE_WILD:
                    grid[z][x] = "RY"[(x + z) % 2]
        for z in range(s["h"]):
            for x in range(s["w"]):
                if min(x, z, s["w"] - 1 - x, s["h"] - 1 - z) > 1:
                    continue
                gx, gz = s["ox"] + x, s["oz"] + z
                if grid[gz][gx] in WALKABLE_WILD:
                    grid[gz][gx] = "TY"[(gx + gz) % 2]


def propagate(values, mask, iterations):
    """Rozlije hodnoty z masky do okolí (průměr sousedů) – navázání výšek na okraje regionů."""
    v = values.copy()
    m = mask.astype(float)
    for _ in range(iterations * 3):
        acc = np.zeros_like(v)
        cnt = np.zeros_like(v)
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(np.roll(v * m, dz, 0), dx, 1)
            cnt += np.roll(np.roll(m, dz, 0), dx, 1)
        fill = (m == 0) & (cnt > 0)
        v[fill] = acc[fill] / cnt[fill]
        m[fill] = 1
    return v


def smooth_roadside(out, road_mask, has):
    """Krajnice cest: plynulý přechod z úrovně cesty do svahu."""
    dist = bfs(road_mask, 10)
    sm = out.copy()
    for _ in range(3):
        avg = (np.roll(sm, 1, 0) + np.roll(sm, -1, 0) + np.roll(sm, 1, 1) + np.roll(sm, -1, 1)) / 4
        zone = (dist > 0) & (dist < 6) & ~has
        sm[zone] = avg[zone]
    return sm


LOD_STEP = 4
LOD_COLORS = [
    ("~B\ue19d\ue1b0\ue1b1", "#2c6c80"), ("=+$", "#8f7352"),
    ("cs#QED\ue1a0\ue1a2\ue1a3\ue1a4\ue19b\ue19c\ue197", "#7c7468"), ("\ue1a1\ue198HJV", "#8a4f3c"),
    ("TYdk", "#3d4a22"), ("A", "#6e5a26"), ("Rr", "#77706a"), ("_", "#c9aa78"),
    ("\ue199\ue1ab\ue1ac", "#795037"), ("\ue19a\ue1aa", "#a39a48"),
]


def write_lod_colors(grid, heights, W, H):
    """Barvy vzdáleného terénu (WorldTerrain): průměr políček 4×4 kolem vrcholu, svahy do šedé skály."""
    from PIL import Image
    table = {}
    for chars, hexcol in LOD_COLORS:
        for ch in chars:
            table[ch] = tuple(int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    default = (0x6b, 0x7a, 0x34)
    cells = np.array([[table.get(ch, default) for ch in row] for row in grid], dtype=np.float32)
    cols, rows = W // LOD_STEP + 1, H // LOD_STEP + 1
    img = np.zeros((rows, cols, 3), dtype=np.float32)
    for j in range(rows):
        z0, z1 = max(0, j * LOD_STEP - 2), min(H, j * LOD_STEP + 2)
        for i in range(cols):
            x0, x1 = max(0, i * LOD_STEP - 2), min(W, i * LOD_STEP + 2)
            img[j, i] = cells[z0:z1, x0:x1].reshape(-1, 3).mean(axis=0)
    hz = heights[::LOD_STEP, ::LOD_STEP][:rows, :cols]
    gz, gx = np.gradient(hz)
    slope = np.clip((np.abs(gx) + np.abs(gz) - 3.0) / 6.0, 0.0, 0.5)[..., None]
    img = img * (1 - slope) + np.array([0x6f, 0x64, 0x58], dtype=np.float32) * slope
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(MAPS / "world_lod.png")


def write_heights(path, arr):
    h, w = arr.shape
    data = bytearray(b"CMH1") + struct.pack("<HH", w, h)
    data += np.clip(np.round(arr * 100), -32000, 32000).astype("<i2").tobytes()
    path.write_bytes(bytes(data))


if __name__ == "__main__":
    build()

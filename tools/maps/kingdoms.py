"""Obří království a propracovaná krajina (D-223).

Každé ze tří královských měst dostane mapu 256 × 304 políček (dřív 128 × 155). Původní část regionu
(levý horní blok 128 × 97 s úkoly, postavami a uloženými pozicemi) zůstává beze změny na svém místě;
nové území přibývá na východ a na jih. Výšky terénu (kopce s hrady, terasy, údolí řek) se ukládají do
game/data/maps/<mapa>.heights a hra je načte místo dosavadního výpočtu.

  Město Funkcí (city, styl river)       – řeka s mosty a přístavem, Staré město v oválných hradbách,
                                           Nové město s pravidelnými ulicemi, hrad na kopci za řekou.
  Citadela Tříd (citadel, styl slate)    – skalní hora uprostřed, trojí prstenec hradeb na terasách,
                                           město do svahu, serpentina k donjonu, horské jezero.
  Město Hlaviček (headers_city, white)   – město na poloostrově v jezeře, kanály mezi čtvrtěmi,
                                           katedrála na hlavním náměstí, palác na ostrově, přístav a vinice.
Venkov kolem měst: pole s plodinami, sady, vinice, mlýny, statky, lesy, potoky a pěšiny.
"""
from __future__ import annotations

from pathlib import Path
from pathlib import Path

import json
import math
import random
import struct
from collections import deque

import numpy as np
from scipy import ndimage

SQRT2 = 2 ** 0.5

from build_maps import Grid, OUT, _walkable

W, H = 256, 304
CORE_W, CORE_H = 128, 97

# znaky mapy (viz scripts/world/grid_world.gd)
GATEHOUSE, HOUSE, CASTLE, CATHEDRAL, HALL = "", "", "", "", ""
FOUNTAIN, STATUE, WINDMILL, WATERMILL, BARN = "", "", "", "", ""
WHEAT, VEG, VINE, ORCHARD, HEDGE, FLOWERS = "", "", "", "", "", ""
PIER, SAILBOAT = "", ""
FURROWS, CROPS = "", ""
TRAVEL = ""
GRASS = ".,*"
FREE = ".,*dk"          # sem lze stavět (tráva, les bez stromů, keře)
STREET = "cs="


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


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


class Kingdom:
    def __init__(self, name: str, seed: int) -> None:
        self.name = name
        self.rnd = random.Random(seed)
        # jádro regionu (původní mapa D-219 od ChatGPT, 128 polí) – ne už rozšířená mapa, jinak by se ztratil
        # východní výstup; kopie v tools/maps/kingdom_cores/
        rows = (Path(__file__).resolve().parent / "kingdom_cores" / f"{name}.txt").read_text(encoding="utf-8").splitlines()[:CORE_H]
        self.core = [row[:CORE_W] for row in rows]
        self.g = Grid(W, H, ".")
        for z, row in enumerate(self.core):
            for x, ch in enumerate(row):
                self.g.g[z][x] = ch
        self.land = np.zeros((H + 1, W + 1))        # tvar krajiny (kopce, hory) na vrcholech
        self.protect = np.zeros((H, W), dtype=bool)  # buňky, které se už nemají přepisovat
        self.protect[:CORE_H, :CORE_W] = True
        self.noise = value_noise(W + 1, H + 1, 9, self.rnd)
        self.noise2 = value_noise(W + 1, H + 1, 23, self.rnd)

    # ------------------------------------------------------------ základní nástroje
    def inside(self, x, z):
        return 1 <= x < W - 1 and 1 <= z < H - 1

    def core_cell(self, x, z):
        return x < CORE_W and z < CORE_H

    def get(self, x, z):
        return self.g.get(x, z)

    def set(self, x, z, ch, force=False):
        if not self.inside(x, z) or self.core_cell(x, z):
            return
        if self.protect[z, x] and not force:
            return
        self.g.set(x, z, ch)

    def mark(self, x, z):
        if 0 <= x < W and 0 <= z < H:
            self.protect[z, x] = True

    def rect(self, x0, z0, x1, z1, ch, force=False, protect=False):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, z, ch, force)
                if protect:
                    self.mark(x, z)

    def free(self, x, z):
        return self.inside(x, z) and not self.core_cell(x, z) and not self.protect[z, x] and self.get(x, z) in FREE

    def area_free(self, x0, z0, x1, z1):
        return all(self.free(x, z) for z in range(z0, z1 + 1) for x in range(x0, x1 + 1))

    def stamp(self, cx, cz, ch, rx, rz, protect=True):
        """Velký objekt: středový znak + neprůchozí půdorys 'h'."""
        for z in range(cz - rz, cz + rz + 1):
            for x in range(cx - rx, cx + rx + 1):
                self.set(x, z, "h", force=True)
                if protect:
                    self.mark(x, z)
        if ch == CASTLE:   # nárožní věže přesahují obdélník (D-255) – jejich pole jsou také neprůchozí
            for tx in (cx - 10, cx + 10):
                for tz in (cz - 8, cz + 8):
                    for z in range(tz - 1, tz + 2):
                        for x in range(tx - 1, tx + 2):
                            self.set(x, z, "h", force=True)
                            self.mark(x, z)
        self.set(cx, cz, ch, force=True)

    def road(self, pts, width=3, ch="c", force=False):
        """Lomená cesta přes body (4-souvislá), šířka v políčkách."""
        cells = []
        pts = [(round(p[0]), round(p[1])) for p in pts]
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
        r0 = -(width // 2)
        for x, z in cells:
            for dz in range(r0, r0 + width):
                for dx in range(r0, r0 + width):
                    c = self.get(x + dx, z + dz)
                    if c == "~":
                        self.set(x + dx, z + dz, "B", force=True)
                    elif force or c in FREE + "TYAkrR=c_" or c == FURROWS or c == CROPS:
                        if c not in "Bh#Q" and c != GATEHOUSE:
                            self.set(x + dx, z + dz, ch, force=force)
        return cells

    def curve(self, pts, samples=8):
        """Catmull-Rom přes body → hladká lomená čára (pro křivolaké uličky a cesty)."""
        out = []
        p = [pts[0]] + list(pts) + [pts[-1]]
        for i in range(1, len(p) - 2):
            for k in range(samples):
                t = k / samples
                t2, t3 = t * t, t * t * t
                x = 0.5 * ((2 * p[i][0]) + (-p[i - 1][0] + p[i + 1][0]) * t + (2 * p[i - 1][0] - 5 * p[i][0] + 4 * p[i + 1][0] - p[i + 2][0]) * t2
                           + (-p[i - 1][0] + 3 * p[i][0] - 3 * p[i + 1][0] + p[i + 2][0]) * t3)
                z = 0.5 * ((2 * p[i][1]) + (-p[i - 1][1] + p[i + 1][1]) * t + (2 * p[i - 1][1] - 5 * p[i][1] + 4 * p[i + 1][1] - p[i + 2][1]) * t2
                           + (-p[i - 1][1] + 3 * p[i][1] - 3 * p[i + 1][1] + p[i + 2][1]) * t3)
                out.append((round(x), round(z)))
        out.append((round(pts[-1][0]), round(pts[-1][1])))
        return out

    # ------------------------------------------------------------ opevnění
    def ellipse_cells(self, cx, cz, rx, rz):
        cells = []
        n = int(2 * math.pi * max(rx, rz) * 3)
        for i in range(n):
            a = i / n * math.tau
            c = (round(cx + math.cos(a) * rx), round(cz + math.sin(a) * rz))
            if cells and c == cells[-1]:
                continue
            if cells and abs(c[0] - cells[-1][0]) + abs(c[1] - cells[-1][1]) == 2:
                cells.append((c[0], cells[-1][1]))
            cells.append(c)
        out = []
        seen = set()
        for c in cells:
            if c not in seen:
                seen.add(c)
                out.append(c)
        return out

    def wall_ring(self, cx, cz, rx, rz, gates=("n", "s", "e", "w"), tower_every=13):
        """Hradby kolem elipsy s věžemi a branami ve světových stranách. Vrací buňky bran (vně, uvnitř)."""
        cells = self.ellipse_cells(cx, cz, rx, rz)
        gate_cells = {"e": (cx + rx, cz), "w": (cx - rx, cz), "s": (cx, cz + rz), "n": (cx, cz - rz)}
        wanted = {gate_cells[k] for k in gates}
        for i, (x, z) in enumerate(cells):
            if (x, z) in wanted:
                continue
            ch = "Q" if i % tower_every == 0 else "#"
            # D-250: brána má vlastní věže – věž hradeb těsně vedle by se s nimi prolínala
            if ch == "Q" and any(max(abs(x - gx), abs(z - gz)) <= 3 for gx, gz in wanted):
                ch = "#"
            if self.core_cell(x, z):
                continue
            self.set(x, z, ch, force=True)
            self.mark(x, z)
        result = {}
        for k in gates:
            x, z = gate_cells[k]
            if self.core_cell(x, z):
                continue
            self.set(x, z, GATEHOUSE, force=True)
            self.mark(x, z)
            # boční buňky brány = hradba (věže brány je zakryjí)
            if k in "ns":
                for dx in (-1, 1):
                    self.set(x + dx, z, "#", force=True)
                    self.mark(x + dx, z)
            else:
                for dz in (-1, 1):
                    self.set(x, z + dz, "#", force=True)
                    self.mark(x, z + dz)
            d = {"e": (1, 0), "w": (-1, 0), "s": (0, 1), "n": (0, -1)}[k]
            result[k] = ((x + d[0] * 2, z + d[1] * 2), (x - d[0] * 2, z - d[1] * 2), (x, z))
        return result

    def through_gate(self, gate, width=3):
        """Dlažba skrz bránu (vně ↔ uvnitř)."""
        (ox, oz), (ix, iz), (gx, gz) = gate
        for x, z in ((ox, oz), (ix, iz), ((ox + gx) // 2, (oz + gz) // 2), ((ix + gx) // 2, (iz + gz) // 2)):
            for dz in range(-1, 2):
                for dx in range(-1, 2):
                    if self.get(x + dx, z + dz) not in "#Q" + GATEHOUSE:
                        self.set(x + dx, z + dz, "c", force=True)

    # ------------------------------------------------------------ zástavba
    def house_rows(self, street, density=1.0, inside=None, kinds=(HOUSE,)):
        """Domy průčelím k ulici: půdorys 3×3 těsně vedle ulice, po obou stranách."""
        placed = 0
        for x, z in street[::3]:
            for nx, nz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                if self.rnd.random() > density:
                    continue
                for off in (2, 3):
                    cx, cz = x + nx * off, z + nz * off
                    if inside and not inside(cx, cz):
                        continue
                    if self.area_free(cx - 1, cz - 1, cx + 1, cz + 1):
                        self.stamp(cx, cz, self.rnd.choice(kinds), 1, 1)
                        placed += 1
                        break
        return placed

    def fill_block(self, x0, z0, x1, z1, inside=None, gardens=True):
        """Vnitřek bloku: domy v řadách po 3, mezi nimi dvorky se zahrádkami a uličkami."""
        for z in range(z0, z1 - 1, 4):
            for x in range(x0, x1 - 1, 3):
                cx, cz = x + 1, z + 1
                if inside and not inside(cx, cz):
                    continue
                if self.area_free(cx - 1, cz - 1, cx + 1, cz + 1) and self.touches_street(cx, cz, 3):
                    self.stamp(cx, cz, HOUSE, 1, 1)
        if gardens:
            for z in range(z0, z1 + 1):
                for x in range(x0, x1 + 1):
                    if self.free(x, z) and (not inside or inside(x, z)):
                        r = self.rnd.random()
                        if r < 0.05:
                            self.set(x, z, ORCHARD)
                        elif r < 0.09:
                            self.set(x, z, FLOWERS)
                        elif r < 0.11:
                            self.set(x, z, self.rnd.choice("uxzy"))
                        elif r < 0.5:
                            self.set(x, z, ",")

    def touches_street(self, cx, cz, reach):
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            for k in range(2, reach + 2):
                if self.get(cx + dx * k, cz + dz * k) in STREET:
                    return True
        return False

    def square(self, cx, cz, rx, rz, ch="s"):
        for z in range(cz - rz, cz + rz + 1):
            for x in range(cx - rx, cx + rx + 1):
                if self.get(x, z) not in "#Q" + GATEHOUSE:
                    self.set(x, z, ch, force=True)
                    self.mark(x, z)

    def market(self, cx, cz, rx, rz):
        self.square(cx, cz, rx, rz)
        self.stamp(cx, cz, FOUNTAIN, 1, 1)
        for i in range(10):
            x = cx + self.rnd.randint(-rx + 2, rx - 2)
            z = cz + self.rnd.randint(-rz + 2, rz - 2)
            if abs(x - cx) > 2 or abs(z - cz) > 2:
                if self.get(x, z) == "s" and self.get(x + 1, z) == "s":
                    self.set(x, z, "M", force=True)
        for x, z in ((cx - rx + 1, cz - rz + 1), (cx + rx - 1, cz - rz + 1), (cx - rx + 1, cz + rz - 1), (cx + rx - 1, cz + rz - 1)):
            self.set(x, z, "l", force=True)
        for _ in range(6):
            x = cx + self.rnd.randint(-rx + 1, rx - 1)
            z = cz + self.rnd.choice([-rz + 1, rz - 1])
            if self.get(x, z) == "s":
                self.set(x, z, self.rnd.choice("nuxC"), force=True)

    # ------------------------------------------------------------ voda
    def river(self, pts, width, bridges=(), quays=()):
        """Řeka podél bodů (šířka v políčkách); bridges = indexy vzorků, kde vede most."""
        line = self.curve(pts, 10)
        water = set()
        for i, (x, z) in enumerate(line):
            w = width + 1.5 * math.sin(i / 13.0)
            r = int(w / 2 + 0.5)
            for dz in range(-r - 1, r + 2):
                for dx in range(-r - 1, r + 2):
                    if dx * dx + dz * dz <= (w / 2) ** 2:
                        water.add((x + dx, z + dz))
        for x, z in water:
            if self.inside(x, z) and not self.core_cell(x, z):
                self.set(x, z, "~", force=True)
                self.mark(x, z)
        return line, water

    def lake(self, cx, cz, rx, rz, wobble=0.18):
        for z in range(cz - rz - 3, cz + rz + 4):
            for x in range(cx - rx - 3, cx + rx + 4):
                a = math.atan2(z - cz, x - cx)
                k = 1 + wobble * math.sin(a * 3 + 1.3) + wobble * 0.5 * math.sin(a * 7)
                if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 <= k * k:
                    self.set(x, z, "~", force=True)
                    self.mark(x, z)

    def bridge(self, x0, z0, x1, z1, width=3):
        """Most přes vodu: kde je voda, položí most, jinak dlažbu."""
        cells = self.road([(x0, z0), (x1, z1)], width=width, ch="c", force=True)
        for x, z in cells:
            for d in range(-(width // 2), width // 2 + 1):
                for xx, zz in ((x + d, z), (x, z + d)):
                    pass
        return cells

    def bridge_cells(self, x0, z0, x1, z1, width=3):
        steps = max(abs(x1 - x0), abs(z1 - z0), 1)
        for i in range(steps + 1):
            x = round(x0 + (x1 - x0) * i / steps)
            z = round(z0 + (z1 - z0) * i / steps)
            for d in range(-(width // 2), width // 2 + 1):
                xx, zz = (x + d, z) if abs(z1 - z0) > abs(x1 - x0) else (x, z + d)
                c = self.get(xx, zz)
                self.set(xx, zz, "B" if c in "~B" else "c", force=True)
                self.mark(xx, zz)

    def quay(self, water, step=1):
        """Nábřeží: dlážděný pás podél vody, sem tam molo a loď."""
        for x, z in sorted(water):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, nz = x + dx, z + dz
                if self.free(nx, nz) or self.get(nx, nz) in GRASS:
                    self.set(nx, nz, "c", force=True)

    def boats(self, water, count):
        cand = [c for c in water if all((c[0] + dx, c[1] + dz) in water for dx in range(-2, 3) for dz in range(-4, 5))]
        self.rnd.shuffle(cand)
        used = []
        for x, z in cand:
            if len(used) >= count:
                break
            if all(abs(x - ux) > 6 or abs(z - uz) > 9 for ux, uz in used):
                self.set(x, z, SAILBOAT, force=True)
                used.append((x, z))
        return used

    # ------------------------------------------------------------ venkov
    def forest(self, x0, z0, x1, z1, density=0.55, kinds="TTYA", noise_cut=0.45, skip=None):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if not self.free(x, z) or (skip and skip(x, z)):
                    continue
                n = self.noise[z, x] * 0.7 + self.noise2[z, x] * 0.3
                if n > noise_cut:
                    r = self.rnd.random()
                    if r < density * (n - noise_cut) / (1 - noise_cut) * 1.8:
                        self.set(x, z, self.rnd.choice(kinds))
                    elif r < 0.75:
                        self.set(x, z, "d")
                    elif r < 0.8:
                        self.set(x, z, "k")

    def field(self, x0, z0, x1, z1, kind):
        """Pole: brázdy s plodinou, okraj s živým plotem / plotem."""
        if not self.area_free(x0, z0, x1, z1):
            return False
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                if edge:
                    self.set(x, z, HEDGE if (kind != VINE and (x + z) % 7 and self.rnd.random() < 0.5) else ",")
                elif kind == WHEAT:
                    self.set(x, z, WHEAT if z % 2 == 0 or self.rnd.random() < 0.8 else CROPS)
                elif kind == VEG:
                    self.set(x, z, VEG if z % 2 == 0 else FURROWS)
                elif kind == VINE:
                    self.set(x, z, VINE if x % 2 == 0 else FURROWS)
                else:
                    self.set(x, z, ORCHARD if (x % 2 == 0 and z % 2 == 0) else ",")
                self.mark(x, z)
        return True

    def farmland(self, x0, z0, x1, z1, tries=40, kinds=(WHEAT, WHEAT, VEG, ORCHARD)):
        for _ in range(tries):
            w = self.rnd.randint(7, 15)
            d = self.rnd.randint(5, 10)
            x = self.rnd.randint(x0, max(x0, x1 - w))
            z = self.rnd.randint(z0, max(z0, z1 - d))
            self.field(x, z, x + w, z + d, self.rnd.choice(kinds))

    def hamlet(self, cx, cz, houses=5):
        """Osada: náves, studna, statky se stodolou, ploty, cesty."""
        self.square(cx, cz, 3, 3, "=")
        self.set(cx, cz, "O", force=True)
        spots = [(cx - 6, cz - 1), (cx + 6, cz + 1), (cx - 1, cz - 6), (cx + 1, cz + 6), (cx - 6, cz + 5), (cx + 6, cz - 5), (cx + 5, cz + 7)]
        self.rnd.shuffle(spots)
        for x, z in spots[:houses]:
            if self.area_free(x - 1, z - 1, x + 1, z + 1):
                self.road([(cx, cz), (x, z)], 1, "=")
                self.stamp(x, z, HOUSE, 1, 1)
                bx, bz = x + (4 if x > cx else -4), z
                if self.area_free(bx - 1, bz - 2, bx + 1, bz + 2):
                    self.stamp(bx, bz, BARN, 1, 2)
                for k in range(-2, 3):
                    if self.free(x + k, z + 3):
                        self.set(x + k, z + 3, "|")
                for k in (2, 3):
                    if self.free(x - 2, z + k):
                        self.set(x - 2, z + k, self.rnd.choice("yzu"))

    def path(self, pts, width=2, ch="="):
        return self.road(self.curve(pts, 6), width, ch)

    def scatter_free(self, ch, count, x0, z0, x1, z1):
        for _ in range(count * 20):
            if count <= 0:
                break
            x, z = self.rnd.randint(x0, x1), self.rnd.randint(z0, z1)
            if self.free(x, z):
                self.set(x, z, ch)
                count -= 1

    # ------------------------------------------------------------ výšky
    def heights(self, landform, flat_extra=()):
        """Výsledná výška vrcholů: tvar krajiny + mírné vlnění mimo cesty; voda a břehy na nule."""
        g = self.g
        flat = np.zeros((H, W), dtype=bool)
        water = np.zeros((H, W), dtype=bool)
        for z in range(H):
            row = g.g[z]
            for x in range(W):
                c = row[x]
                if c in "~B" + SAILBOAT + PIER:
                    water[z, x] = True
                    flat[z, x] = True
                elif c in "=cspP" or ord(c) in range(0xE190, 0xE197):
                    flat[z, x] = True
        flat[0, :] = flat[-1, :] = True
        flat[:, 0] = flat[:, -1] = True
        vflat = np.zeros((H + 1, W + 1), dtype=bool)
        vwater = np.zeros((H + 1, W + 1), dtype=bool)
        for dz in (0, 1):
            for dx in (0, 1):
                vflat[dz:H + dz, dx:W + dx] |= flat
                vwater[dz:H + dz, dx:W + dx] |= water
        dist = _bfs_distance(vflat)
        wdist = _bfs_distance(vwater)
        hills = 1.15 * smoothstep(0.35, 0.85, self.noise) * smoothstep(0.0, 5.0, dist)
        shape = landform * smoothstep(0.0, 7.0, wdist)
        out = hills + shape
        # původní jádro: stejný charakter jako dřív (jen mírné vlnění mimo cesty)
        out[:CORE_H + 1, :CORE_W + 1] = hills[:CORE_H + 1, :CORE_W + 1]
        # plynulý přechod jádra do nové krajiny
        zs, xs = np.mgrid[0:H + 1, 0:W + 1]
        edge = np.minimum(np.where(xs <= CORE_W, CORE_W - xs, 999), np.where(zs <= CORE_H, CORE_H - zs, 999))
        inside_core = (xs <= CORE_W) & (zs <= CORE_H)
        out = np.where(inside_core, hills + shape * smoothstep(8.0, 0.0, edge), out)
        out[vwater] = np.minimum(out[vwater], 0.0)
        out = self.limit_roads(out)
        out = self.level_footings(out)
        out[vwater] = np.minimum(out[vwater], 0.0)
        self.h = out
        return out

    ROAD_RISE = 0.40   ## D-251: max. převýšení po hraně pole cesty (m/m) = world.py ROAD_SLOPE; trojúhelník ≤ ≈ 29,5°
    BANK_RISE = 0.8    ## svah zářezu/náspu vedle cesty (m/m)

    def limit_roads(self, out):
        """D-250: cesty a ulice nesmí být strmější než ROAD_RISE. Výšky cest se shora omezí (cesta se zařízne do
        kopce, k vodě a mostům sjede plynule) a okolní terén na cestu navazuje svahem BANK_RISE."""
        g = self.g
        road = np.zeros((H + 1, W + 1), dtype=bool)
        for z in range(H):
            row = g.g[z]
            for x in range(W):
                if row[x] in "=cspPB" or ord(row[x]) in range(0xE190, 0xE197):
                    road[z:z + 2, x:x + 2] = True
        h = out.copy()
        big = 1e9
        for _ in range(800):
            hr = np.where(road, h, big)
            nb = np.full_like(h, big)
            nb[1:, :] = np.minimum(nb[1:, :], hr[:-1, :] + self.ROAD_RISE)
            nb[:-1, :] = np.minimum(nb[:-1, :], hr[1:, :] + self.ROAD_RISE)
            nb[:, 1:] = np.minimum(nb[:, 1:], hr[:, :-1] + self.ROAD_RISE)
            nb[:, :-1] = np.minimum(nb[:, :-1], hr[:, 1:] + self.ROAD_RISE)
            # úhlopříčka a-d, podél které hra dělí pole na trojúhelníky (stejně jako world.py limit_road_slope)
            nb[1:, 1:] = np.minimum(nb[1:, 1:], hr[:-1, :-1] + self.ROAD_RISE * SQRT2)
            nb[:-1, :-1] = np.minimum(nb[:-1, :-1], hr[1:, 1:] + self.ROAD_RISE * SQRT2)
            new = np.where(road, np.minimum(h, nb), h)
            if np.allclose(new, h):
                break
            h = new
        # terén vedle cesty: nanejvýš BANK_RISE na metr nad/pod nejbližší cestou (zářez i násep), do 6 m od cesty
        dist, (iz, ix) = ndimage.distance_transform_edt(~road, return_indices=True)
        near = h[iz, ix]
        reach = dist <= 6.0
        lo, hi = near - self.BANK_RISE * dist, near + self.BANK_RISE * dist
        h = np.where(reach & ~road, np.clip(h, lo, hi), h)
        return h

    CASTLE_PAD = (12, 10)   ## polovina rovné plochy pod velkým hradem: nárožní věže a schody přesahují půdorys 21×17

    def level_castles(self, out):
        """D-255: velký hrad stojí celý (i s nárožními věžemi a schody) na rovné plošině a okolní terén – i ulice – na ni
        navazuje svahem. Dřív se srovnal jen půdorys 21×17, takže věže přes něj přečnívaly a visely ve vzduchu."""
        zs, xs = np.mgrid[0:H + 1, 0:W + 1]
        for z in range(H):
            for x in range(W):
                if self.g.g[z][x] != CASTLE:
                    continue
                rx, rz = self.CASTLE_PAD
                d = np.hypot(np.maximum(np.maximum(x - rx - xs, xs - x - rx - 1), 0), np.maximum(np.maximum(z - rz - zs, zs - z - rz - 1), 0))
                level = np.median(out[d == 0])
                out = np.where(d <= 14, np.clip(out, level - 0.28 * d, level + 0.28 * d), out)
        return out

    def level_footings(self, out):
        """D-250: hradby, věže, brány a půdorys hradu stojí na rovném základu ve výšce nejvyššího rohu.
        Dřív stály ve svahu a z nižší strany visely ve vzduchu (model leží ve výšce středu pole)."""
        g = self.g
        out = self.level_castles(out)
        orig = out.copy()
        street = np.zeros((H + 1, W + 1), dtype=bool)   # vrcholy ulic a cest se nemění (jinak by na nich vznikly schody)
        for z in range(H):
            row = g.g[z]
            for x in range(W):
                if row[x] in "=cspPB" or ord(row[x]) in range(0xE190, 0xE197):
                    street[z:z + 2, x:x + 2] = True
        walls = np.zeros((H, W), dtype=bool)
        for z in range(H):
            row = g.g[z]
            for x in range(W):
                if row[x] in "#Q" + GATEHOUSE + CASTLE:
                    walls[z, x] = True
        # domy a velké stavby: půdorys (znak + okolní 'h') na výšku nejnižšího rohu – stavba nikdy nevisí, do svahu se zapustí
        # (sdílený roh dvou domů dostane vyšší z jejich úrovní a vrcholy ulic zůstávají – pod rohem nikdy není mezera)
        level = np.full(out.shape, -np.inf)
        for z in range(H):
            row = g.g[z]
            for x in range(W):
                if row[x] not in HOUSE + HALL + CATHEDRAL + BARN + WINDMILL + WATERMILL:
                    continue
                r = [0, 0, 0, 0]   # vpravo, vlevo, dolů, nahoru
                if row[x] == HOUSE:
                    r = [1, 1, 1, 1]   # dům má vždy půdorys 3×3 (sousední domy se 'h' dotýkají)
                while row[x] != HOUSE and x + r[0] + 1 < W and g.g[z][x + r[0] + 1] == "h" and r[0] < 12:
                    r[0] += 1
                while row[x] != HOUSE and x - r[1] - 1 >= 0 and g.g[z][x - r[1] - 1] == "h" and r[1] < 12:
                    r[1] += 1
                while row[x] != HOUSE and z + r[2] + 1 < H and g.g[z + r[2] + 1][x] == "h" and r[2] < 12:
                    r[2] += 1
                while row[x] != HOUSE and z - r[3] - 1 >= 0 and g.g[z - r[3] - 1][x] == "h" and r[3] < 12:
                    r[3] += 1
                zs_, xs_ = slice(z - r[3], z + r[2] + 2), slice(x - r[1], x + r[0] + 2)
                level[zs_, xs_] = np.maximum(level[zs_, xs_], out[zs_, xs_].min())
        out = np.where(np.isfinite(level), level, out)
        top = out.copy()
        for dz in (0, 1):
            for dx in (0, 1):
                top[:H, :W] = np.where(walls, np.maximum(top[:H, :W], out[dz:H + dz, dx:W + dx]), top[:H, :W])
        for dz in (0, 1):
            for dx in (0, 1):
                seg = out[dz:H + dz, dx:W + dx]
                out[dz:H + dz, dx:W + dx] = np.where(walls, np.maximum(seg, top[:H, :W]), seg)
        out[street] = orig[street]
        return out

    def save(self):
        _ensure_reachable_all(self)
        self.g.save(self.name + ".txt")
        data = bytearray(b"CMH1")
        data += struct.pack("<HH", W + 1, H + 1)
        cm = np.clip(np.round(self.h * 100), -32000, 32000).astype("<i2")
        data += cm.tobytes()
        (OUT / f"{self.name}.heights").write_bytes(bytes(data))

    def relocate_east_exit(self):
        """Východní výstup regionu přesune na nový východní okraj (stejná výška z), cestu prodlouží."""
        moved = None
        for z in range(CORE_H):
            for x in range(CORE_W - 12, CORE_W):
                if self.get(x, z) in TRAVEL:
                    moved = (x, z, self.get(x, z))
        if not moved:
            return None
        x, z, ch = moved
        self.g.g[z][x] = "="
        # cesta z jádra na nový okraj
        self.road([(x, z), (W - 5, z)], 3, "=", force=False)
        for xx in range(CORE_W - 6, CORE_W):
            for dz in (-1, 0, 1):
                c = self.g.g[z + dz][xx]
                if c in "TYARrk,.d#Q":
                    self.g.g[z + dz][xx] = "="
        self.g.g[z][W - 5] = ch
        self.mark(W - 5, z)
        for xx in range(W - 5, W):
            self.g.g[z][xx] = self.g.g[z][xx] if xx == W - 5 else "="
        return (W - 5, z)


def _bfs_distance(seed: np.ndarray) -> np.ndarray:
    h, w = seed.shape
    dist = np.full((h, w), 999.0)
    q = deque()
    for z, x in zip(*np.nonzero(seed)):
        dist[z, x] = 0
        q.append((z, x))
    while q:
        z, x = q.popleft()
        d = dist[z, x] + 1
        if d > 40:
            continue
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nz, nx = z + dz, x + dx
            if 0 <= nz < h and 0 <= nx < w and dist[nz, nx] > d:
                dist[nz, nx] = d
                q.append((nz, nx))
    return dist


def _ensure_reachable_all(k: Kingdom):
    """Všechny brány, náměstí a hrady musí jít dojít z hráčova startu; jinak prorazí cestu."""
    g = k.g
    start = next(((x, z) for z in range(H) for x in range(W) if g.g[z][x] == "@"), None)
    if start is None:
        return
    def walk(c):
        return _walkable(c) or c in GATEHOUSE + WHEAT + VEG + VINE + FLOWERS + PIER + FURROWS + CROPS
    seen = {start}
    q = deque([start])
    while q:
        x, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, z + dz)
            if n not in seen and 0 <= n[0] < W and 0 <= n[1] < H and walk(g.g[n[1]][n[0]]):
                seen.add(n)
                q.append(n)
    targets = [(x, z) for z in range(H) for x in range(W) if g.g[z][x] in GATEHOUSE + TRAVEL and (x, z) not in seen]
    for t in targets:
        best = min(seen, key=lambda s: abs(s[0] - t[0]) + abs(s[1] - t[1]))
        x, z = t
        while (x, z) != best:
            if x != best[0]:
                x += 1 if best[0] > x else -1
            else:
                z += 1 if best[1] > z else -1
            if k.core_cell(x, z):
                continue
            c = g.g[z][x]
            if c == "~":
                g.g[z][x] = "B"
            elif not walk(c):
                g.g[z][x] = "="
        q = deque([t])
        seen.add(t)
        while q:
            x, z = q.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, z + dz)
                if n not in seen and 0 <= n[0] < W and 0 <= n[1] < H and walk(g.g[n[1]][n[0]]):
                    seen.add(n)
                    q.append(n)


def border(k: Kingdom, kinds="TYR"):
    """Okraj nové části mapy: hustý les / skály, ať mapa nekončí holou hranou."""
    for z in range(H):
        for x in range(W):
            if k.core_cell(x, z):
                continue
            edge = min(x, z if x >= CORE_W else 999, W - 1 - x, H - 1 - z)
            if x < CORE_W and z >= CORE_H:
                edge = min(x, W - 1 - x, H - 1 - z)
            if edge <= 2 and k.get(x, z) in FREE + "=c":
                if k.get(x, z) in "=c" and edge > 0:
                    continue
                k.set(x, z, k.rnd.choice(kinds), force=True)


def connect_core(k: Kingdom, south_x: int, east_z: int):
    """Napojí jádro: z jižního okraje jádra a z východního okraje vedou cesty do nové krajiny."""
    # jižní okraj jádra (řádek CORE_H-1) – průchod
    for z in range(CORE_H - 4, CORE_H + 2):
        for dx in (-1, 0, 1):
            x = south_x + dx
            c = k.g.g[z][x] if z < H else "."
            if c in "TYARrk,.d#Qw" or (z >= CORE_H - 1):
                k.g.g[z][x] = "c" if c not in "~" else "B"
    for x in range(CORE_W - 4, CORE_W + 2):
        for dz in (-1, 0, 1):
            z = east_z + dz
            c = k.g.g[z][x]
            if c in "TYARrk,.d#Qw":
                k.g.g[z][x] = "="


# ====================================================================== Město Funkcí
def build_city():
    k = Kingdom("city", 4401)
    rnd = k.rnd
    land = np.zeros((H + 1, W + 1))
    zs, xs = np.mgrid[0:H + 1, 0:W + 1]
    # hradní kopec na východním břehu
    hill_c = (206, 196)
    d = np.hypot(xs - hill_c[0], (zs - hill_c[1]) * 1.1)
    # D-250: plochý vrchol pokryje hrad i hradby (poloměr 24 × 20); svah končí před řekou (≈ 45 polí od středu),
    # jinak ho srovnání břehu na hladinu useklo do srázu a cesta od mostu k bráně byla krpál
    land += 7.0 * (1 - smoothstep(27.0, 50.0, d))
    # mírné návrší Starého města a kopce na okrajích
    land += 2.2 * (1 - smoothstep(20.0, 60.0, np.hypot(xs - 82, zs - 196)))
    land += 6.0 * smoothstep(0.55, 0.95, k.noise2) * smoothstep(30.0, 0.0, np.minimum(np.minimum(xs, W - xs), H - zs))
    # řeka: od severovýchodu přes střed k jihu
    river_pts = [(196, 0), (182, 40), (166, 92), (150, 140), (150, 190), (162, 240), (150, 280), (146, 304)]
    line, water = k.river(river_pts, 9)
    # Staré město – oválné hradby na západním břehu
    oc = (84, 196)
    gates = k.wall_ring(oc[0], oc[1], 50, 44, gates=("n", "s", "e", "w"), tower_every=11)
    inside_old = lambda x, z: ((x - oc[0]) / 48.5) ** 2 + ((z - oc[1]) / 42.5) ** 2 < 1
    for g_ in gates.values():
        k.through_gate(g_)
    # hlavní ulice: kříž bran + okružní ulice + paprsky
    main_ns = k.road(k.curve([gates["n"][1], (86, 175), (82, 196), (84, 220), gates["s"][1]]), 3, "c", force=True)
    main_ew = k.road(k.curve([gates["w"][1], (60, 192), (84, 196), (110, 200), gates["e"][1]]), 3, "c", force=True)
    ring = [(oc[0] + math.cos(a) * 36, oc[1] + math.sin(a) * 31) for a in [i / 24 * math.tau for i in range(25)]]
    ring_cells = k.road([(round(x), round(z)) for x, z in ring], 2, "c")
    spokes = []
    for a in (0.8, 2.3, 3.9, 5.5):
        spokes += k.road(k.curve([(oc[0] + math.cos(a) * 8, oc[1] + math.sin(a) * 7), (oc[0] + math.cos(a + 0.15) * 24, oc[1] + math.sin(a + 0.15) * 20),
                                  (oc[0] + math.cos(a) * 46, oc[1] + math.sin(a) * 40)]), 2, "c")
    lanes = []
    for z in range(160, 236, 9):
        x0 = oc[0] - int(48 * math.sqrt(max(0, 1 - ((z - oc[1]) / 43) ** 2))) + 3
        x1 = oc[0] + int(48 * math.sqrt(max(0, 1 - ((z - oc[1]) / 43) ** 2))) - 3
        if x1 - x0 > 10:
            lanes += k.road(k.curve([(x0, z), ((x0 + x1) // 2, z + rnd.randint(-2, 2)), (x1, z)]), 1, "c")
    # náměstí s radnicí, katedrála, kašna
    k.market(84, 196, 9, 7)
    k.stamp(84, 186, HALL, 3, 2)
    k.square(62, 214, 6, 11)
    k.stamp(62, 214, CATHEDRAL, 4, 8)
    k.square(104, 180, 4, 4)
    k.set(104, 180, STATUE, force=True)
    for street, dens in ((main_ns, 1.0), (main_ew, 1.0), (ring_cells, 0.95), (spokes, 0.9), (lanes, 0.85)):
        k.house_rows(street, dens, inside_old)
    k.fill_block(oc[0] - 46, oc[1] - 40, oc[0] + 46, oc[1] + 40, inside_old)
    # nábřeží a přístav Starého města (řeka je za východní branou)
    k.road(k.curve([gates["e"][0], (gates["e"][0][0] + 6, 198), (146, 198)]), 3, "c", force=True)
    k.quay({c for c in water if 150 <= c[1] <= 236})
    k.boats({c for c in water if c[1] >= 120}, 5)
    for z in range(170, 232, 6):
        for x in range(120, 160):
            if k.get(x, z) == "~" and k.get(x - 1, z) == "c":
                for j in range(4):
                    if k.get(x + j, z) == "~":
                        k.set(x + j, z, PIER, force=True)
                break
    # kamenné mosty
    k.bridge_cells(134, 196, 176, 196, 3)
    k.bridge_cells(150, 120, 186, 120, 3)
    k.bridge_cells(128, 262, 174, 262, 3)
    # hrad na kopci za řekou
    k.square(206, 192, 12, 10, "s")
    k.stamp(206, 192, CASTLE, 10, 8)
    castle_gates = k.wall_ring(206, 194, 24, 20, gates=("w", "s"), tower_every=9)
    for g_ in castle_gates.values():
        k.through_gate(g_)
    k.road(k.curve([(176, 196), (186, 205), (184, 216), gates_s := castle_gates["s"][0], castle_gates["s"][1]]), 3, "c", force=True)
    k.road(k.curve([(176, 196), castle_gates["w"][0], castle_gates["w"][1]]), 3, "c", force=True)
    # podhradí – Malá strana mezi řekou a hradem
    for z in range(172, 236, 7):
        k.house_rows(k.road([(170, z), (182, z + 2)], 1, "c"), 0.8)
    # Nové město – pravidelné ulice na jihozápadě s vlastní hradbou
    nc = (70, 272)
    new_gates = k.wall_ring(nc[0], nc[1], 46, 22, gates=("n", "e", "w"), tower_every=12)
    for g_ in new_gates.values():
        k.through_gate(g_)
    inside_new = lambda x, z: ((x - nc[0]) / 44.5) ** 2 + ((z - nc[1]) / 20.5) ** 2 < 1
    k.road([new_gates["n"][1], (70, 286)], 3, "c", force=True)
    k.road([new_gates["w"][1], new_gates["e"][1]], 3, "c", force=True)
    for x in range(34, 110, 12):
        k.house_rows(k.road([(x, 256), (x, 288)], 2, "c"), 0.9, inside_new)
    for z in (262, 282):
        k.house_rows(k.road([(30, z), (110, z)], 2, "c"), 0.9, inside_new)
    k.market(70, 272, 5, 3)
    k.road([gates["s"][0], new_gates["n"][0]], 3, "c", force=True)
    # venkov: pole, sady, mlýny, osady, lesy
    k.road(k.curve([gates["w"][0], (24, 200), (10, 230), (4, 260)]), 2, "=")
    k.road(k.curve([gates["n"][0], (84, 140), (64, 110), (64, 96)]), 3, "=")
    k.road(k.curve([(186, 120), (210, 110), (236, 96), (252, 70)]), 2, "=")
    k.road(k.curve([(174, 262), (206, 270), (240, 282)]), 2, "=")
    k.hamlet(222, 60, 6)
    k.hamlet(226, 282, 4)
    k.stamp(214, 96, WINDMILL, 1, 1)
    k.stamp(236, 128, WINDMILL, 1, 1)
    for x, z in ((172, 150), (172, 238)):
        if k.area_free(x - 1, z - 2, x + 1, z + 2):
            k.stamp(x, z, WATERMILL, 1, 2)
    k.farmland(130, 4, 250, 92, 45)
    k.farmland(190, 236, 250, 296, 20)
    k.farmland(8, 106, 120, 150, 26, kinds=(WHEAT, VEG, ORCHARD, ORCHARD))
    k.forest(128, 0, 255, 160, 0.6)
    k.forest(0, 97, 255, 303, 0.55, noise_cut=0.52)
    border(k)
    k.relocate_east_exit()
    connect_core(k, 84, 59)
    land = land
    k.heights(land)
    return k


# ====================================================================== Citadela Tříd
def build_citadel():
    k = Kingdom("citadel", 7702)
    rnd = k.rnd
    zs, xs = np.mgrid[0:H + 1, 0:W + 1]
    mc = (150, 206)
    d = np.hypot((xs - mc[0]) * 0.95, (zs - mc[1]) * 1.12)
    # D-250: tři plošiny spojené mírnými svahy (max. ≈ 28°). Hradby stojí na rovné hraně plošiny (vnější d ≈ 75,
    # střední ≈ 44, hradní ≈ 23), svah začíná až za nimi. Dřív byly terasy schody 6–10 m na 6 polích přímo pod
    # hradbami (hradby visely, cesty přes brány se nedaly vyjít).
    land = 4.0 * (1 - smoothstep(77.0, 90.0, d)) + 6.0 * (1 - smoothstep(46.0, 72.0, d)) + 6.0 * (1 - smoothstep(25.0, 42.0, d))
    land += 9.0 * smoothstep(0.5, 0.95, k.noise2) * smoothstep(84.0, 100.0, d)   # horské hřbety mimo město
    land += 14.0 * smoothstep(40.0, 0.0, np.minimum(W - xs, H - zs))             # pohoří na jihovýchodě
    # tři prstence hradeb
    g1 = k.wall_ring(mc[0], mc[1], 78, 68, gates=("n", "w", "e", "s"), tower_every=10)
    g2 = k.wall_ring(mc[0], mc[1], 46, 40, gates=("n", "s"), tower_every=8)
    g3 = k.wall_ring(mc[0], mc[1], 24, 21, gates=("s",), tower_every=6)
    for gg in (g1, g2, g3):
        for g_ in gg.values():
            k.through_gate(g_)
    outer = lambda x, z: ((x - mc[0]) / 76.5) ** 2 + ((z - mc[1]) / 66.5) ** 2 < 1 and ((x - mc[0]) / 47.5) ** 2 + ((z - mc[1]) / 41.5) ** 2 > 1
    middle = lambda x, z: ((x - mc[0]) / 44.5) ** 2 + ((z - mc[1]) / 38.5) ** 2 < 1 and ((x - mc[0]) / 25.5) ** 2 + ((z - mc[1]) / 22.5) ** 2 > 1
    # vše uvnitř vnějších hradeb (serpentiny k hradu se nesmí vrátit trávě ani zarůst lesem)
    walled = lambda x, z: ((x - mc[0]) / 78.5) ** 2 + ((z - mc[1]) / 68.5) ** 2 < 1
    # hrad na vrcholu
    k.square(mc[0], mc[1], 13, 11)
    k.stamp(mc[0], mc[1] - 2, CASTLE, 10, 8)
    # serpentina: severní brána → okruh → střední brána → jižní hradní brána
    k.road(k.curve([g1["n"][1], (150, 150), (196, 170), (200, 210), (176, 246), g2["s"][0]]), 3, "c", force=True)
    k.road(k.curve([g2["s"][1], (128, 236), (118, 206), (132, 176), (166, 178), (176, 210), g3["s"][0]]), 3, "c", force=True)
    k.road([g3["s"][1], (mc[0], mc[1] + 9)], 3, "c", force=True)
    # pravidelné ulice dolního města (bastida) – mřížka v prstenci
    streets = []
    for x in range(78, 226, 10):
        streets += k.road([(x, 140), (x, 274)], 2, "c")
    for z in range(144, 274, 9):
        streets += k.road([(74, z), (228, z)], 2, "c")
    # dlažbu mimo prstenec vrať trávě (mřížka jen uvnitř dolního města)
    for z in range(130, 285):
        for x in range(66, 236):
            if k.get(x, z) == "c" and not outer(x, z) and not walled(x, z) and not k.protect[z, x]:
                k.set(x, z, ",")
    for z in range(130, 285):
        for x in range(66, 236):
            if k.get(x, z) == "c" and not outer(x, z) and not middle(x, z):
                pass
    k.house_rows(streets, 0.95, outer)
    k.fill_block(72, 138, 228, 276, outer)
    # střední terasa: kasárny, cvičiště, katedrála, radnice
    k.square(150, 246, 8, 4)
    k.stamp(150, 246, HALL, 3, 2)
    k.square(118, 206, 5, 9)
    k.stamp(118, 206, CATHEDRAL, 4, 8)
    for x, z in ((180, 196), (182, 214)):
        k.square(x, z, 5, 3)
        for dx in (-3, 0, 3):
            k.set(x + dx, z, "+", force=True)
    k.house_rows(k.road(k.curve([(128, 170), (150, 166), (172, 172)]), 2, "c"), 0.9, middle)
    k.fill_block(108, 168, 192, 244, middle, gardens=False)
    # tržiště u severní brány a jezero
    k.market(150, 150, 8, 4)
    k.lake(214, 62, 22, 14)
    k.lake(40, 270, 16, 10)
    # venkov: pastviny, horské osady, jehličnaté lesy, skály
    k.road(k.curve([(g1["n"][0]), (150, 120), (120, 100), (64, 96)]), 3, "=")
    k.road(k.curve([g1["w"][0], (40, 210), (20, 240), (6, 290)]), 2, "=")
    k.road(k.curve([g1["e"][0], (238, 200), (250, 160)]), 2, "=")
    k.road(k.curve([(150, 120), (180, 90), (200, 50), (236, 30)]), 2, "=")
    k.hamlet(186, 34, 5)
    k.hamlet(40, 160, 4)
    k.farmland(130, 4, 250, 110, 30, kinds=(WHEAT, VEG, WHEAT))
    k.forest(128, 0, 255, 303, 0.7, kinds="YYYT", noise_cut=0.42, skip=walled)
    k.forest(0, 97, 127, 303, 0.65, kinds="YYTR", noise_cut=0.45, skip=walled)
    k.scatter_free("R", 70, 0, 97, 255, 303)
    k.scatter_free("r", 120, 0, 97, 255, 303)
    border(k, "YRR")
    k.relocate_east_exit()
    connect_core(k, 57, 59)
    k.heights(land)
    return k


# ====================================================================== Město Hlaviček
def build_headers():
    k = Kingdom("headers_city", 9903)
    rnd = k.rnd
    zs, xs = np.mgrid[0:H + 1, 0:W + 1]
    land = 4.5 * smoothstep(0.45, 0.95, k.noise2)                       # vinicemi porostlé pahorky
    land += 8.0 * smoothstep(36.0, 0.0, np.minimum(xs, H - zs)) * (xs < 120)
    # velké jezero na jihovýchodě, město na poloostrově
    k.lake(196, 236, 58, 52, wobble=0.12)
    cc = (128, 206)
    # poloostrov: vysuší část jezera kolem města
    for z in range(150, 270):
        for x in range(80, 190):
            if ((x - cc[0]) / 52) ** 2 + ((z - cc[1]) / 50) ** 2 < 1:
                k.set(x, z, ".", force=True)
                k.protect[z, x] = False
    gates = k.wall_ring(cc[0], cc[1], 50, 48, gates=("n", "w", "e", "s"), tower_every=10)
    for g_ in gates.values():
        k.through_gate(g_)
    inside = lambda x, z: ((x - cc[0]) / 48.5) ** 2 + ((z - cc[1]) / 46.5) ** 2 < 1
    # kanály: dva křížící se kanály dělí město na čtyři čtvrti („soubory“), mosty
    canal_cells = set()
    for x in range(cc[0] - 48, cc[0] + 49):
        for dz in (-1, 0, 1):
            if inside(x, cc[1] + 14 + dz):
                canal_cells.add((x, cc[1] + 14 + dz))
    for z in range(cc[1] - 46, cc[1] + 47):
        for dx in (-1, 0, 1):
            if inside(cc[0] + 20 + dx, z):
                canal_cells.add((cc[0] + 20 + dx, z))
    for x, z in canal_cells:
        k.set(x, z, "~", force=True)
        k.mark(x, z)
    k.quay(canal_cells)
    # hlavní ulice a mosty přes kanály
    k.road([gates["n"][1], (cc[0], cc[1] + 44)], 3, "c", force=True)
    k.road([gates["w"][1], gates["e"][1]], 3, "c", force=True)
    for x, z in ((cc[0], cc[1] + 14), (cc[0] + 20, cc[1]), (cc[0] - 26, cc[1] + 14), (cc[0] + 20, cc[1] + 30), (cc[0] + 20, cc[1] - 26)):
        k.bridge_cells(x - 2, z, x + 2, z, 3) if abs(z - (cc[1] + 14)) > 2 else k.bridge_cells(x, z - 2, x, z + 2, 3)
    streets = []
    for z in range(cc[1] - 40, cc[1] + 44, 8):
        streets += k.road([(cc[0] - 46, z), (cc[0] + 46, z)], 2, "c")
    for x in range(cc[0] - 40, cc[0] + 44, 9):
        streets += k.road([(x, cc[1] - 44), (x, cc[1] + 44)], 2, "c")
    for z in range(140, 270):
        for x in range(70, 190):
            if k.get(x, z) == "c" and not inside(x, z) and not k.protect[z, x]:
                k.set(x, z, ",")
    # velké náměstí s katedrálou, radnice, univerzita (zahrady)
    k.square(cc[0] - 8, cc[1] - 6, 14, 10)
    k.stamp(cc[0] - 14, cc[1] - 6, CATHEDRAL, 4, 8)
    k.stamp(cc[0] + 2, cc[1] - 12, HALL, 3, 2)
    k.set(cc[0], cc[1] + 1, FOUNTAIN, force=True)
    for x in range(cc[0] - 6, cc[0] + 5, 4):
        k.set(x, cc[1] + 2, "M", force=True)
    # univerzitní zahrady na severovýchodě
    k.square(cc[0] + 34, cc[1] - 26, 9, 9, ",")
    for z in range(cc[1] - 34, cc[1] - 17, 2):
        for x in range(cc[0] + 26, cc[0] + 43, 2):
            k.set(x, z, FLOWERS if (x + z) % 4 else HEDGE, force=True)
    k.set(cc[0] + 34, cc[1] - 26, STATUE, force=True)
    k.house_rows(streets, 0.95, inside)
    k.fill_block(cc[0] - 46, cc[1] - 44, cc[0] + 46, cc[1] + 44, inside)
    # palác na ostrově v jezeře se mostem
    k.lake(214, 214, 2, 2)
    for z in range(196, 236):
        for x in range(196, 234):
            if ((x - 215) / 16) ** 2 + ((z - 216) / 15) ** 2 < 1:
                k.set(x, z, ".", force=True)
                k.protect[z, x] = False
    k.square(216, 218, 12, 10)
    k.stamp(216, 217, CASTLE, 10, 8)
    k.bridge_cells(gates["e"][0][0], cc[1], 202, cc[1], 3)
    k.road([(202, cc[1]), (204, 216)], 3, "c", force=True)
    lake_water = {(x, z) for z in range(170, 300) for x in range(130, 256) if k.get(x, z) == "~"}
    k.boats(lake_water, 9)
    for z in range(262, 300, 7):
        for x in range(120, 160):
            if k.get(x, z) == "~" and k.get(x - 1, z) in GRASS + "c":
                for j in range(4):
                    if k.get(x + j, z) == "~":
                        k.set(x + j, z, PIER, force=True)
                break
    # venkov: vinice na pahorcích, sady, mlýny, osady
    k.road(k.curve([gates["n"][0], (128, 130), (90, 110), (64, 96)]), 3, "=")
    k.road(k.curve([gates["w"][0], (50, 210), (20, 250), (6, 296)]), 2, "=")
    k.road(k.curve([(128, 130), (180, 120), (220, 100), (250, 60)]), 2, "=")
    k.hamlet(200, 60, 6)
    k.hamlet(40, 150, 5)
    k.hamlet(60, 280, 4)
    k.stamp(176, 140, WINDMILL, 1, 1)
    k.stamp(30, 200, WINDMILL, 1, 1)
    k.farmland(130, 4, 250, 160, 40, kinds=(VINE, VINE, WHEAT, ORCHARD))
    k.farmland(6, 106, 76, 296, 30, kinds=(VINE, ORCHARD, WHEAT))
    k.forest(128, 0, 255, 170, 0.45, kinds="TAAT", noise_cut=0.55)
    k.forest(0, 97, 255, 303, 0.45, kinds="TAT", noise_cut=0.58)
    border(k, "TAT")
    k.relocate_east_exit()
    connect_core(k, 71, 59)
    k.heights(land)
    return k


def update_travel(names_and_exits):
    path = OUT / "travel.json"
    travel = json.loads(path.read_text(encoding="utf-8"))
    for name, exit_pos in names_and_exits:
        if not exit_pos:
            continue
        data = travel[name]
        x, z = exit_pos
        for target, gate in data["gates"].items():
            if target.startswith("boss_"):
                continue
            if gate[0] > CORE_W - 15:
                data["gates"][target] = [x, z + 1]
                if target in data.get("arrivals", {}):
                    data["arrivals"][target] = [x - 3, z]
    path.write_text(json.dumps(travel, indent=2) + "\n", encoding="utf-8", newline="\n")


def build_all():
    exits = []
    for builder in (build_city, build_citadel, build_headers):
        k = builder()
        k.save()
        exit_pos = next(((x, z) for z in range(H) for x in range(W - 8, W) if k.g.g[z][x] in TRAVEL), None)
        exits.append((k.name, exit_pos))
        print(k.name, W, "x", H, "království")
    update_travel(exits)


if __name__ == "__main__":
    build_all()

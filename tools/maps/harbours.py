"""Mola a lodě ve světě (D-261): místo podle šířky, hloubky a proudu vody, loď vždy u břehu nebo mola a uvázaná.

Zapisuje data/maps/world.harbour.json: mola jako záznamy mostů druhu „jetty“ a lodě s polohou na hladině.
Samostatně (`py harbours.py`) přepočítá jen přístavy nad hotovým světem.
"""
from __future__ import annotations

import json
import math
import pathlib
import random
import struct

import numpy as np
from scipy import ndimage

import crossings

MAPS = pathlib.Path(__file__).resolve().parents[2] / "game" / "data" / "maps"
ANCHORAGE = "\ue1b0\ue1b1"                     # značky kotvišť v mapách regionů (kingdoms.py)
HOUSES = "\ue1a1\ue198HJV"
SOFT = ".,*dk=cspr_mg"                           # souš, po které se k molu dojde
WATER_DEPTH = 0.35                               # hladina pod úrovní břehu (grid_world.gd)
BED = (0.0, 0.8, 1.35, 1.8, 2.15)                # viditelné dno podle vzdálenosti od břehu (grid_world.gd BED_LOOK)
# druh: délka, šířka, ponor, výška podlahy, stěžeň, varianty se svinutou plachtou (nebo bez ní), varianta s napnutou
BOATS = {"boat_row": (4.6, 1.5, 0.28, 0.12, False, (0, 1, 2), None), "boat_barge": (8.5, 2.3, 0.3, 0.14, False, (0, 1, 2), None),
         "boat_fish": (5.8, 2.0, 0.4, 0.12, True, (0, 2), 1), "boat_cog": (11.0, 3.8, 0.9, 0.77, True, (0,), 1)}
JETTY_WIDTH, JETTY_RISE = 1.8, 0.15


class Harbour:
    def __init__(self, grid, heights, bridges, seed=26100) -> None:
        self.grid, self.heights, self.rnd = grid, heights, random.Random(seed)
        H, W = grid.shape
        deck = np.zeros((H, W), dtype=bool)
        for b in bridges:
            zone, mask, _, _ = crossings.rectangle(b, (H, W))
            deck[zone] |= mask
        grid[np.isin(grid, list(ANCHORAGE)) | ((grid == "B") & ~deck)] = "~"     # značky regionů a mola z minulého běhu
        self.wet = grid == "~"
        self.depth = ndimage.distance_transform_edt(self.wet) - 0.5          # metry od hrany břehu (střed pole)
        self.near_bridge = ndimage.distance_transform_edt(grid != "B")
        self.town = ndimage.distance_transform_edt(~np.isin(grid, list(HOUSES)))
        self.radius = ndimage.maximum_filter(ndimage.maximum_filter(self.depth, size=(1, 31)), size=(31, 1))
        smooth = ndimage.gaussian_filter(np.maximum(self.depth, -0.5), 2.0)
        self.gz, self.gx = np.gradient(smooth)
        self.jetties: list[dict] = []
        self.boats: list[dict] = []

    # ------------------------------------------------------------ měření

    def at(self, field, x, z) -> float:
        return float(ndimage.map_coordinates(field, [[z - 0.5], [x - 0.5]], order=1, mode="nearest")[0])

    def bank(self, x, z) -> float:
        """Úroveň břehu v místě (hladina je o WATER_DEPTH níž)."""
        return float(ndimage.map_coordinates(self.heights, [[z], [x]], order=1, mode="nearest")[0])

    def bed(self, x, z) -> float:
        """Hloubka vody pod hladinou."""
        d = max(0.0, self.at(self.depth, x, z))
        return float(np.interp(d, range(5), BED)) - WATER_DEPTH

    def fits(self, x, z, yaw, kind, gap=0.25) -> bool:
        """Leží celý trup na klidné vodě s dostatečnou hloubkou, mimo břeh, mosty, mola i ostatní lodě?"""
        length, beam, draft, _, mast = BOATS[kind][:5]
        ux, uz = math.sin(yaw), math.cos(yaw)
        levels = []
        for k in range(-6, 7):
            s = k / 6
            half = beam / 2 * (1 - abs(s) ** 2.4) + gap
            for side in (-1, 0, 1):
                px, pz = x + ux * s * (length / 2 + gap) + uz * side * half, z + uz * s * (length / 2 + gap) - ux * side * half
                ix, iz = int(px), int(pz)
                if not (0 <= iz < self.wet.shape[0] and 0 <= ix < self.wet.shape[1]) or not self.wet[iz, ix]:
                    return False
                if side == 0 and self.bed(px, pz) < draft * (1 - 0.6 * s * s) + 0.12:
                    return False
                levels.append(self.bank(px, pz))
        if max(levels) - min(levels) > 0.1:
            return False
        if self.near_bridge[int(z), int(x)] < length / 2 + (14 if mast else 4):
            return False
        for b in self.boats:
            if "course" in b and math.hypot(b["x"] - x, b["z"] - z) < b["course"] + b["size"][0] / 2 + length / 2 + 2:
                return False
            if math.hypot(b["x"] - x, b["z"] - z) < (b["size"][0] + length) / 2 + 0.5 and not self._apart(b, x, z, yaw, length, beam):
                return False
        return all(self._clear_of(j, x, z, yaw, length, beam) for j in self.jetties)

    @staticmethod
    def _corners(x, z, yaw, length, beam):
        ux, uz = math.sin(yaw), math.cos(yaw)
        return [(x + ux * a * length / 2 + uz * b * beam / 2, z + uz * a * length / 2 - ux * b * beam / 2) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]

    def _apart(self, b, x, z, yaw, length, beam) -> bool:
        return _separate(self._corners(x, z, yaw, length, beam), self._corners(b["x"], b["z"], b["yaw"], b["size"][0] + 0.4, b["size"][1] + 0.4))

    def _clear_of(self, j, x, z, yaw, length, beam) -> bool:
        ax, az, ux, uz, reach = crossings.geometry(j)
        box = self._corners(ax + ux * reach / 2, az + uz * reach / 2, math.atan2(ux, uz), reach + 0.1, j["width"] + 0.1)
        return _separate(self._corners(x, z, yaw, length, beam), box)

    def stream(self, x, z) -> tuple[float, bool]:
        """Směr podél břehu (yaw) a jestli tudy teče proud; příď míří po proudu."""
        nx, nz = self.at(self.gx, x, z), self.at(self.gz, x, z)
        yaw = math.atan2(-nz, nx)                                            # kolmo na spád vzdálenosti od břehu
        tx, tz = math.sin(yaw), math.cos(yaw)
        ahead, back = self.bank(x + tx * 14, z + tz * 14), self.bank(x - tx * 14, z - tz * 14)
        if abs(ahead - back) < 0.04:
            return yaw + (math.pi if self.rnd.random() < 0.5 else 0.0), False
        return yaw if ahead < back else yaw + math.pi, True

    # ------------------------------------------------------------ mola

    def jetty(self, x, z, length) -> dict | None:
        """Molo kolmo od břehu v okolí bodu (x, z); None, když se tam nevejde."""
        nx, nz = self.at(self.gx, x, z), self.at(self.gz, x, z)
        ln = math.hypot(nx, nz)
        if ln < 0.2:
            return None
        ux, uz = nx / ln, nz / ln
        d = self.at(self.depth, x, z)
        ax, az = x - ux * (d + 0.6), z - uz * (d + 0.6)                      # kousek na souši
        for back in (0.0, 0.8, 2.0, 3.0):
            ix, iz = int(ax - ux * back), int(az - uz * back)
            if not (0 <= iz < self.wet.shape[0] and 0 <= ix < self.wet.shape[1]) or self.grid[iz, ix] not in SOFT:
                return None
        level = self.bank(x + ux, z + uz)
        if abs(self.bank(ax - ux * 1.5, az - uz * 1.5) - level) > 0.45:
            return None
        for s in np.arange(1.8, length + 1.0, 0.5):
            for side in (-1.0, 0.0, 1.0):
                px, pz = ax + ux * s - uz * side, az + uz * s + ux * side
                if not (0 <= int(pz) < self.wet.shape[0] and 0 <= int(px) < self.wet.shape[1]) or not self.wet[int(pz), int(px)]:
                    return None
                if abs(self.bank(px, pz) - level) > 0.08:
                    return None
        if self.near_bridge[int(z), int(x)] < length + 7:
            return None
        return {"id": f"jetty_{len(self.jetties):02d}", "type": "jetty", "a": [round(ax, 2), round(az, 2)],
                "b": [round(ax + ux * length, 2), round(az + uz * length, 2)], "width": JETTY_WIDTH,
                "ha": round(self.bank(ax, az) + 0.02, 2), "hb": round(level + JETTY_RISE, 2), "crown": 0.0,
                "water": round(level - WATER_DEPTH, 2), "spans": max(1, round(length / 2))}

    # ------------------------------------------------------------ lodě

    def moor(self, kind, x, z, yaw, post=None, stake=False) -> dict:
        """Zapíše loď; post = [x, y, z] konec lana od přídě (stake = na vlastním kůlu na břehu), None = kotví."""
        length, beam, draft, deck, _, furled, _ = BOATS[kind]
        same = sum(b["kind"] == kind for b in self.boats)
        boat = {"kind": kind, "variant": furled[same % len(furled)], "x": round(x, 2), "z": round(z, 2),
                "y": round(self.bank(x, z) - WATER_DEPTH, 2), "yaw": round((yaw + math.pi) % math.tau - math.pi, 3),
                "size": [length, beam, draft, deck]}
        if post:
            boat["post"] = [round(v, 2) for v in post]
        if stake:
            boat["stake"] = True
        self.boats.append(boat)
        return boat

    def at_jetty(self, j, kind) -> bool:
        """Přiváže loď k molu: na jezeře podél mola, na řece k jeho konci po proudu."""
        ax, az, ux, uz, reach = crossings.geometry(j)
        length, beam = BOATS[kind][:2]
        x, z = ax + ux * (reach - 0.5), az + uz * (reach - 0.5)
        _, flows = self.stream(x, z)
        spots = []
        for side in (-1, 1):
            off = j["width"] / 2 + beam / 2 + 0.22
            along = max(reach - length / 2 + 0.6, length / 2 + 1.2)
            spots.append((ax + ux * along - uz * off * side, az + uz * along + ux * off * side, math.atan2(ux, uz)))
        head = (ax + ux * (reach + beam / 2 + 0.25), az + uz * (reach + beam / 2 + 0.25), self.stream(x, z)[0])
        for px, pz, yaw in ([head] if flows else self.rnd.sample(spots, 2) + [head]):
            if self.fits(px, pz, yaw, kind, gap=0.05):
                bx, bz = px + math.sin(yaw) * length * 0.45, pz + math.cos(yaw) * length * 0.45
                piles = [(ax + ux * reach * k / j["spans"] + side * -uz * (j["width"] / 2 - 0.1), az + uz * reach * k / j["spans"] + side * ux * (j["width"] / 2 - 0.1))
                         for k in range(1, j["spans"] + 1) for side in (-1, 1)]
                pile = min(piles, key=lambda p: math.hypot(p[0] - bx, p[1] - bz))
                self.moor(kind, px, pz, yaw, [pile[0], j["hb"] + 0.3, pile[1]])
                return True
        return False

    def at_shore(self, x, z, kind) -> bool:
        """Loď podél břehu, uvázaná ke kůlu na souši."""
        length, beam = BOATS[kind][:2]
        nx, nz = self.at(self.gx, x, z), self.at(self.gz, x, z)
        ln = math.hypot(nx, nz)
        if ln < 0.2:
            return False
        nx, nz = nx / ln, nz / ln
        for off in (0.7, 1.1, 1.6, 2.2):
            shift = beam / 2 + off - self.at(self.depth, x, z)
            px, pz = x + nx * shift, z + nz * shift
            yaw, _ = self.stream(px, pz)
            if self.fits(px, pz, yaw, kind):
                bx, bz = px + math.sin(yaw) * length * 0.48, pz + math.cos(yaw) * length * 0.48
                for reach in np.arange(0.5, 6.0, 0.25):                      # kůl na souši nejblíž přídi
                    sx, sz = bx - nx * reach, bz - nz * reach
                    ix, iz = int(sx), int(sz)
                    if 0 <= iz < self.wet.shape[0] and 0 <= ix < self.wet.shape[1] and self.grid[iz, ix] in SOFT and self.at(self.depth, sx, sz) <= -0.45:
                        ground = self.bank(sx, sz)
                        if abs(ground - self.bank(bx, bz)) < 0.8:
                            self.moor(kind, px, pz, yaw, [sx, ground + 0.53, sz], stake=True)
                            return True
                        break
        return False

    def at_anchor(self, x, z, kind) -> bool:
        yaw = self.rnd.uniform(0, math.tau)
        if self.fits(x, z, yaw, kind, gap=1.2):
            self.moor(kind, x, z, yaw)
            return True
        return False

    def under_sail(self, x, z, kind) -> bool:
        """Loď s napnutou plachtou krouží kolem bodu; celý okruh musí být volná hluboká voda."""
        length = BOATS[kind][0]
        for course in (26.0, 18.0, 12.0) if kind == "boat_cog" else (14.0, 9.0):
            ring = [(x + math.sin(a) * course, z + math.cos(a) * course, a + math.pi / 2) for a in np.linspace(0, math.tau, 24, endpoint=False)]
            if self.at(self.depth, x, z) > course + length / 2 + 3 and all(self.fits(px, pz, yaw, kind, gap=2.0) for px, pz, yaw in ring):
                boat = self.moor(kind, x, z, 0.0)
                boat["variant"], boat["course"] = BOATS[kind][6], course
                return True
        return False

    # ------------------------------------------------------------ rozvržení

    def spread(self, mask, step) -> list[tuple[float, float]]:
        """Náhodně zamíchané body masky s rozestupem aspoň step."""
        zz, xx = np.nonzero(mask)
        order = list(range(len(zz)))
        self.rnd.shuffle(order)
        kept: list[tuple[float, float]] = []
        taken: set[tuple[int, int]] = set()
        for i in order:
            x, z = float(xx[i]) + 0.5, float(zz[i]) + 0.5
            cell = (int(x // step), int(z // step))
            if any((cell[0] + a, cell[1] + b) in taken for a in (-1, 0, 1) for b in (-1, 0, 1)):
                continue
            taken.add(cell)
            kept.append((x, z))
        return kept

    def place(self) -> dict:
        shore = self.wet & (self.depth < 1.2) & (self.depth > 0.4)
        lake, river = self.radius > 11.0, (self.radius > 2.6) & (self.radius <= 11.0)
        village, close = self.town < 32, self.town < 20
        for x, z in self.spread(shore & village & lake, 4) + self.spread(shore & close & (self.radius > 3.4) & ~lake, 4):
            away = sorted(math.hypot(q["a"][0] - x, q["a"][1] - z) for q in self.jetties)
            if away and (away[0] < 18 or len(away) > 2 and away[2] < 90):       # nejvýš tři mola na jednom nábřeží
                continue
            j = self.jetty(x, z, 9.0 if self.radius[int(z), int(x)] > 18 else (7.0 if self.radius[int(z), int(x)] > 7 else 4.0))
            if j:
                self.jetties.append(j)
        big = sorted(self.jetties, key=lambda j: -self.radius[int(j["b"][1]), int(j["b"][0])])
        for k, j in enumerate(big):
            wide = self.radius[int(j["b"][1]), int(j["b"][0])]
            if wide > 11:
                wish = ("boat_cog", "boat_fish", "boat_row") if k % 4 == 0 and wide > 18 else (("boat_fish", "boat_row") if k % 2 else ("boat_row", "boat_fish"))
            else:
                wish = ("boat_barge", "boat_row") if wide > 4.5 else ("boat_row",)
            for n, kind in enumerate(wish):
                if self.at_jetty(j, kind) and n == 1:
                    break
        for mask, kind, step, most in ((shore & village & river & (self.radius > 4.2), "boat_barge", 60, 12), (shore & village, "boat_row", 26, 30),
                                       (shore & lake & (self.town >= 32), "boat_row", 150, 14), (shore & lake & (self.town < 90), "boat_fish", 70, 10)):
            done = 0
            for x, z in self.spread(mask, step):
                done += done < most and self.at_shore(x, z, kind)
        for mask, kind, step, most in (((self.depth > 20) & (self.town < 160), "boat_cog", 120, 2), ((self.depth > 15) & (self.town < 120), "boat_fish", 60, 4)):
            done = 0
            for x, z in self.spread(mask & self.wet, step):
                done += done < most and self.under_sail(x, z, kind)
        for mask, kind, step, most in ((lake & (self.depth > 7) & (self.depth < 22) & (self.town < 80), "boat_fish", 45, 12),
                                       (self.depth > 11, "boat_cog", 170, 4)):
            done = 0
            for x, z in self.spread(mask & self.wet, step):
                done += done < most and self.at_anchor(x, z, kind)
        for j in self.jetties:
            crossings.stamp(self.grid, j, ends=None)
        return {"bridges": self.jetties, "boats": self.boats}


def _separate(a, b) -> bool:
    """Neprotínají se dva obdélníky (oddělující osa)?"""
    for shape in (a, b):
        for p, q in zip(shape, shape[1:] + shape[:1]):
            nx, nz = q[1] - p[1], p[0] - q[0]
            first, second = [u * nx + v * nz for u, v in a], [u * nx + v * nz for u, v in b]
            if max(first) < min(second) or max(second) < min(first):
                return True
    return False


def save(data) -> None:
    dump = lambda rows: ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    (MAPS / "world.harbour.json").write_text('{"version": 1, "bridges": [\n%s\n], "boats": [\n%s\n]}\n' % (dump(data["bridges"]), dump(data["boats"])),
                                             encoding="utf-8", newline="\n")
    kinds = [b["kind"] for b in data["boats"]]
    print("mola:", len(data["bridges"]), "lodě:", {k: kinds.count(k) for k in BOATS})


def main() -> None:
    rows = [r for r in (MAPS / "world.txt").read_text(encoding="utf-8").split("\n") if r]
    grid = np.array([list(r) for r in rows], dtype="<U1")
    data = (MAPS / "world.heights").read_bytes()
    w, h = struct.unpack("<HH", data[4:8])
    heights = np.frombuffer(data[8:8 + w * h * 2], dtype="<i2").reshape(h, w) / 100.0
    save(Harbour(grid, heights, crossings.load(MAPS / "world.bridges.json")).place())
    (MAPS / "world.txt").write_text("\n".join("".join(r) for r in grid) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

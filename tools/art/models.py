"""Low-poly 3D modely (glTF .glb) s barvami ve vrcholech – styl „zlaté hodiny“ (D-021).

Bez externích knihoven: glb se skládá ručně (json + binární buffer). Každá stěna má vlastní
vrcholy (flat shading). Modely mají počátek uprostřed podstavy, 1 jednotka = 1 políčko mapy.
"""
from __future__ import annotations

import json
import math
import random
import struct

from common import out


def hexc(h: str, k: float = 1.0) -> tuple[float, float, float]:
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (min(1.0, r * k), min(1.0, g * k), min(1.0, b * k))


class Mesh:
    def __init__(self) -> None:
        self.pos: list[tuple[float, float, float]] = []
        self.nrm: list[tuple[float, float, float]] = []
        self.col: list[tuple[float, float, float]] = []

    def tri(self, a, b, c, color) -> None:
        ux, uy, uz = (b[i] - a[i] for i in range(3))
        vx, vy, vz = (c[i] - a[i] for i in range(3))
        n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        ln = math.sqrt(sum(x * x for x in n)) or 1.0
        n = tuple(x / ln for x in n)
        for p in (a, b, c):
            self.pos.append(tuple(p))
            self.nrm.append(n)
            self.col.append(color)

    def quad(self, a, b, c, d, color) -> None:
        # pořadí proti směru hodinových ručiček při pohledu zvenku (glTF)
        self.tri(a, b, c, color)
        self.tri(a, c, d, color)

    def box(self, cx, y0, cz, sx, sy, sz, color, top=None, shade=0.82, bottom=False) -> "Mesh":
        x0, x1 = cx - sx / 2, cx + sx / 2
        z0, z1 = cz - sz / 2, cz + sz / 2
        y1 = y0 + sy
        top = top or color
        side = tuple(c * shade for c in color)
        self.quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), top)        # vršek
        self.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), color)      # přední (+z)
        self.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), side)       # zadní
        self.quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), side)       # +x
        self.quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), color)      # -x
        if bottom:
            self.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), side)
        return self

    def cylinder(self, cx, y0, cz, r, h, color, sides=6, r_top=None, top=None) -> "Mesh":
        r_top = r if r_top is None else r_top
        top = top or color
        y1 = y0 + h
        for i in range(sides):
            a0 = i / sides * math.tau
            a1 = (i + 1) / sides * math.tau
            p0 = (cx + math.cos(a0) * r, y0, cz + math.sin(a0) * r)
            p1 = (cx + math.cos(a1) * r, y0, cz + math.sin(a1) * r)
            q0 = (cx + math.cos(a0) * r_top, y1, cz + math.sin(a0) * r_top)
            q1 = (cx + math.cos(a1) * r_top, y1, cz + math.sin(a1) * r_top)
            shade = 0.78 + 0.22 * (0.5 + 0.5 * math.cos(a0 + 0.6))
            self.quad(p1, p0, q0, q1, tuple(c * shade for c in color))
            if r_top > 0:
                self.tri((cx, y1, cz), q1, q0, top)
        return self

    def foundation(self, depth=2.5) -> "Mesh":
        """D-255: základy – každou spodní hranu stavby protáhne pod zem, takže na svahu nikdy nevisí a není vidět dovnitř."""
        for i in range(0, len(self.pos), 3):
            t, c = self.pos[i:i + 3], self.col[i]
            for k in range(3):
                a, b = t[k], t[(k + 1) % 3]
                if abs(a[1] - b[1]) > 1e-4 or a[1] > 0.06 or t[(k + 2) % 3][1] <= a[1] + 1e-4:
                    continue
                self.quad((a[0], -depth, a[2]), (b[0], -depth, b[2]), a, b, tuple(v * 0.9 for v in c[:3]))
        return self

    def merge(self, other: "Mesh", offset=(0.0, 0.0, 0.0), rot_y=0.0, rot_x=0.0, rot_z=0.0, scale=1.0) -> "Mesh":
        """Vloží jiný mesh s rotací (stupně, pořadí Z→X→Y), měřítkem a posunem."""
        def rot(v):
            x, y, z = v
            if rot_z:
                a = math.radians(rot_z)
                x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
            if rot_x:
                a = math.radians(rot_x)
                y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
            if rot_y:
                a = math.radians(rot_y)
                x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
            return (x, y, z)
        for p_, n, c in zip(other.pos, other.nrm, other.col):
            q = rot(tuple(v * scale for v in p_))
            self.pos.append((q[0] + offset[0], q[1] + offset[1], q[2] + offset[2]))
            self.nrm.append(rot(n))
            self.col.append(c)
        return self

    def beam(self, a, b, t, color) -> "Mesh":
        """Trám (kvádr) z bodu a do bodu b se čtvercovým průřezem t."""
        dx, dy, dz = (b[i] - a[i] for i in range(3))
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        part = Mesh().box(0, 0, 0, t, length, t, color)
        # osa Y → směr (dx,dy,dz): nejdřív sklon kolem Z/X, pak natočení kolem Y
        horiz = math.sqrt(dx * dx + dz * dz)
        tilt = math.degrees(math.atan2(horiz, dy))
        yaw = math.degrees(math.atan2(dx, dz))
        return self.merge(part, offset=a, rot_x=tilt, rot_y=yaw)

    def gable_roof(self, w, d, y, rise, color, overhang=0.25, thickness=0.18, steps=0, tiles=0) -> "Mesh":
        """Sedlová střecha (hřeben podél osy X). steps > 0 = šindele/došky ve vrstvách."""
        hw, hd = w / 2 + overhang, d / 2 + overhang
        dark = tuple(c * 0.78 for c in color)
        for sign in (1, -1):
            n = max(1, steps)
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n
                z0, z1 = sign * hd * (1 - t0), sign * hd * (1 - t1)
                y0, y1 = y + rise * t0, y + rise * t1
                col = color if sign > 0 else dark
                if steps and i % 2:
                    col = tuple(c * 0.92 for c in col)
                drop = thickness if steps else 0.0
                edges = [-hw] + [-hw + 2 * hw * (j + 0.5 * (i % 2)) / tiles
                                  for j in range(1, tiles)] + [hw]
                for j, (left, right) in enumerate(zip(edges, edges[1:])):
                    shade = (0.82, 0.96, 1.0, 0.91)[(j * 3 + i) % 4] if tiles else 1.0
                    tile_color = tuple(c * shade for c in col)
                    face = [(left, y0 - drop, z0), (right, y0 - drop, z0),
                            (right, y1, z1), (left, y1, z1)]
                    self.quad(*(face if sign > 0 else face[::-1]), tile_color)
                if drop and i + 1 < n:
                    lip = [(-hw, y1 - drop, z1), (hw, y1 - drop, z1), (hw, y1, z1), (-hw, y1, z1)]
                    self.quad(*(lip if sign > 0 else lip[::-1]), dark)
            ze = sign * hd
            self.box(0, y - thickness, ze, 2 * hw, thickness, 0.045, dark, bottom=True)
            for x in (-hw, hw):
                corners = [(x, y - thickness, ze), (x, y + rise - thickness, 0),
                           (x, y + rise, 0), (x, y, ze)]
                self.quad(*(corners if x * sign > 0 else corners[::-1]), dark)
        self.box(0, y + rise - 0.055, 0, 2 * hw + 0.06, 0.10, 0.15, dark, bottom=True)
        return self

    def blob(self, cx, cy, cz, r, color, seed=0, squash=1.0) -> "Mesh":
        """Low-poly „koule“ (koruna stromu, keř, kámen) – zdeformovaný oktaedr rozdělený 1×."""
        rnd = random.Random(seed)
        verts = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
        faces = [(4, 0, 2), (0, 5, 2), (5, 1, 2), (1, 4, 2), (0, 4, 3), (5, 0, 3), (1, 5, 3), (4, 1, 3)]
        mids = {}

        def mid(a, b):
            key = tuple(sorted((a, b)))
            if key not in mids:
                p = [(verts[a][i] + verts[b][i]) / 2 for i in range(3)]
                ln = math.sqrt(sum(x * x for x in p))
                verts.append(tuple(x / ln for x in p))
                mids[key] = len(verts) - 1
            return mids[key]

        new_faces = []
        for a, b, c_ in faces:
            ab, bc, ca = mid(a, b), mid(b, c_), mid(c_, a)
            new_faces += [(a, ab, ca), (ab, b, bc), (ca, bc, c_), (ab, bc, ca)]
        jitter = [1.0 + rnd.uniform(-0.12, 0.12) for _ in verts]
        pts = [(cx + v[0] * r * j, cy + v[1] * r * squash * j, cz + v[2] * r * j) for v, j in zip(verts, jitter)]
        for a, b, c_ in new_faces:
            ny = (pts[a][1] + pts[b][1] + pts[c_][1]) / 3 - cy
            k = 0.75 + 0.35 * max(-1.0, min(1.0, ny / (r * squash)))
            self.tri(pts[a], pts[b], pts[c_], tuple(min(1.0, x * k) for x in color))
        return self


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def write_glb(path, mesh: Mesh) -> None:
    n = len(mesh.pos)
    pos = b"".join(struct.pack("<3f", *p) for p in mesh.pos)
    nrm = b"".join(struct.pack("<3f", *p) for p in mesh.nrm)
    # glTF COLOR_0 je v lineárním prostoru – barvy palety (sRGB) převést
    col = b"".join(struct.pack("<4f", *(_lin(x) for x in c), 1.0) for c in mesh.col)
    buf = pos + nrm + col
    mins = [min(p[i] for p in mesh.pos) for i in range(3)]
    maxs = [max(p[i] for p in mesh.pos) for i in range(3)]
    gltf = {
        "asset": {"version": "2.0", "generator": "CodeMage tools/art/models.py"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "model"}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2}, "material": 0}]}],
        "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1}}],
        "buffers": [{"byteLength": len(buf)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(pos), "target": 34962},
            {"buffer": 0, "byteOffset": len(pos), "byteLength": len(nrm), "target": 34962},
            {"buffer": 0, "byteOffset": len(pos) + len(nrm), "byteLength": len(col), "target": 34962},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": mins, "max": maxs},
            {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": n, "type": "VEC4"},
        ],
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    buf += b"\0" * ((4 - len(buf) % 4) % 4)
    total = 12 + 8 + len(js) + 8 + len(buf)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(buf), 0x004E4942) + buf)


# ---------------------------------------------------------------- modely (vlastní design)

STONE = hexc("#a9a3bd")
STONE_DARK = hexc("#7d7695")
WOOD = hexc("#8a5a3b")
WOOD_DARK = hexc("#5e3b27")


def tree(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    h = rnd.uniform(1.4, 1.9)
    m.cylinder(0, 0, 0, 0.16, h, WOOD, sides=6, r_top=0.11)
    green = rnd.choice(["#5aa346", "#6bb04a", "#4e9a52", "#7cb342"])
    m.blob(0, h + 0.45, 0, rnd.uniform(0.85, 1.05), hexc(green), seed, squash=0.85)
    m.blob(rnd.uniform(-0.35, 0.35), h + 0.95, rnd.uniform(-0.3, 0.3), 0.6, hexc(green, 1.12), seed + 1, squash=0.9)
    return m


def autumn_tree(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    h = rnd.uniform(1.5, 2.0)
    m.cylinder(0, 0, 0, 0.17, h, WOOD, sides=6, r_top=0.12)
    col = rnd.choice(["#e8b23a", "#f28c6b", "#d9772f"])
    m.blob(0, h + 0.5, 0, 1.0, hexc(col), seed, squash=0.85)
    m.blob(0.3, h + 1.0, -0.2, 0.6, hexc(col, 1.1), seed + 3, squash=0.9)
    return m


def bush(seed: int) -> Mesh:
    return Mesh().blob(0, 0.3, 0, 0.45, hexc("#4e9a52"), seed, squash=0.7)


def rock(seed: int) -> Mesh:
    return Mesh().blob(0, 0.15, 0, 0.35, STONE_DARK, seed, squash=0.6)


def wall() -> Mesh:
    """Kamenná zeď 1×2×1 s vystouplou hlavou."""
    m = Mesh()
    m.box(0, 0, 0, 1.0, 1.75, 1.0, STONE, top=hexc("#c9c3dc"))
    m.box(0, 1.75, 0, 1.08, 0.25, 1.08, hexc("#c9c3dc"), top=hexc("#e2dcef"))
    return m


def low_wall() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.0, 0.45, 1.0, STONE, top=hexc("#c9c3dc"))
    return m


def pillar() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.9, 0.25, 0.9, STONE_DARK, top=STONE)
    m.cylinder(0, 0.25, 0, 0.3, 2.4, STONE, sides=8)
    m.box(0, 2.65, 0, 0.9, 0.25, 0.9, STONE, top=hexc("#e2dcef"))
    return m


def torch() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 0.07, 1.25, WOOD_DARK, sides=5)
    m.cylinder(0, 1.25, 0, 0.12, 0.12, hexc("#3a3352"), sides=6, r_top=0.15)
    return m


def bench() -> Mesh:
    m = Mesh()
    for x in (-0.55, 0.55):
        m.box(x, 0, 0, 0.1, 0.35, 0.35, hexc("#3a3352"))
    m.box(0, 0.35, 0, 1.4, 0.08, 0.4, WOOD, top=hexc("#b07a52"))
    m.box(0, 0.45, -0.17, 1.4, 0.35, 0.06, WOOD)
    return m


def lamp() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 0.08, 2.6, hexc("#2f8f8a"), sides=6)
    m.box(0.25, 2.55, 0, 0.6, 0.06, 0.08, hexc("#2f8f8a"))
    m.box(0.5, 2.38, 0, 0.22, 0.18, 0.22, hexc("#fff0c8"))
    return m


def crate() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.7, 0.7, 0.7, hexc("#b07a52"), top=hexc("#c48d63"))
    return m


def obelisk() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.0, 0.3, 1.0, STONE_DARK, top=STONE)
    m.cylinder(0, 0.3, 0, 0.4, 2.6, hexc("#3b4f9e"), sides=4, r_top=0.22)
    m.cylinder(0, 2.9, 0, 0.22, 0.35, hexc("#6fd0f0"), sides=4, r_top=0.0)
    return m


def house(seed: int) -> Mesh:
    """Domek vesnice: barevné stěny, střecha, dveře, okna."""
    rnd = random.Random(seed)
    m = Mesh()
    wall_col = hexc(rnd.choice(["#fff0c8", "#f2cf9e", "#c5f2ff", "#f28c6b"]))
    roof_col = hexc(rnd.choice(["#b8462e", "#3b4f9e", "#2f8f8a"]))
    w, d, h = 2.8, 2.4, 1.8
    m.box(0, 0, 0, w, h, d, wall_col)
    # sedlová střecha
    y = h
    rh = 1.1
    o = 0.2
    p = [(-w / 2 - o, y, d / 2 + o), (w / 2 + o, y, d / 2 + o), (w / 2 + o, y + rh, 0), (-w / 2 - o, y + rh, 0)]
    m.quad(*p, roof_col)
    q = [(w / 2 + o, y, -d / 2 - o), (-w / 2 - o, y, -d / 2 - o), (-w / 2 - o, y + rh, 0), (w / 2 + o, y + rh, 0)]
    m.quad(*q, tuple(c * 0.8 for c in roof_col))
    m.tri((-w / 2, y, d / 2), (-w / 2, y + rh, 0), (-w / 2, y, -d / 2), wall_col)
    m.tri((w / 2, y, -d / 2), (w / 2, y + rh, 0), (w / 2, y, d / 2), tuple(c * 0.82 for c in wall_col))
    # dveře a okna na přední stěně (+z)
    m.box(0, 0, d / 2 + 0.01, 0.6, 1.1, 0.04, WOOD_DARK)
    for x in (-0.9, 0.9):
        m.box(x, 0.8, d / 2 + 0.01, 0.55, 0.5, 0.04, hexc("#6fd0f0"))
    return m


CHEST_HINGE = (0, 0.43, -0.31)
CHEST_OPEN_ANGLE = -105


def chest_parts(kind: str) -> tuple[Mesh, Mesh]:
    body = {"wood": "#9c6a46", "iron": "#5d5d6e", "gold": "#e8b23a", "cursed": "#3b1f4f", "boss": "#b8462e"}[kind]
    band = {"wood": "#5e3b27", "iron": "#2a2a36", "gold": "#b07a1c", "cursed": "#a95bd1", "boss": "#e8b23a"}[kind]
    body, band = hexc(body), hexc(band)
    dark = tuple(channel * 0.52 for channel in body)
    trim = tuple(min(1.0, channel * 1.27) for channel in band)
    lock = hexc("#e590e6" if kind == "cursed" else "#ffd15c")
    base = Mesh()
    base.box(0, 0.035, 0, 0.94, 0.085, 0.64, band, bottom=True)
    base.box(0, 0.12, 0, 0.76, 0.026, 0.44, dark, bottom=True)
    for z in (-0.27, 0.27):
        base.box(0, 0.12, z, 0.94, 0.31, 0.10, body, bottom=True)
        base.box(0, 0.39, z, 0.96, 0.04, 0.106, band)
    for x in (-0.42, 0.42):
        base.box(x, 0.12, 0, 0.10, 0.31, 0.44, body, bottom=True)
        base.box(x, 0.39, 0, 0.117, 0.04, 0.44, band)
        for z in (-0.25, 0.25):
            base.box(x * 0.93, 0, z, 0.12, 0.065, 0.13, band)
    for x in (-0.31, 0.31):
        for z in (-0.32, 0.32):
            base.box(x, 0.10, z, 0.075, 0.285, 0.024, band, bottom=True)
        base.box(x, 0.19, 0.337, 0.035, 0.034, 0.012, trim)
    base.box(0, 0.245, 0.332, 0.144, 0.13, 0.043, lock, bottom=True)
    base.box(0, 0.279, 0.357, 0.027, 0.048, 0.01, dark)
    lid = Mesh()
    lid.box(0, 0, 0.31, 0.96, 0.14, 0.66, body, bottom=True)
    lid.box(0, 0.14, 0.31, 0.88, 0.06, 0.51, body, top=tuple(min(1.0, c * 1.15) for c in body), bottom=True)
    for x in (-0.31, 0.31):
        lid.box(x, -0.009, 0.31, 0.075, 0.165, 0.68, band, bottom=True)
        lid.box(x, 0.196, 0.31, 0.075, 0.023, 0.52, trim, bottom=True)
        lid.box(x, -0.02, 0.027, 0.13, 0.064, 0.092, band, bottom=True)
    lid.box(0, 0.006, 0.646, 0.092, 0.082, 0.024, lock, bottom=True)
    return base, lid


# ================================================================ středověk (D-022)

PLASTER = hexc("#efe0bd")
TIMBER = hexc("#4e3324")
THATCH = hexc("#c9a25a")
SHINGLE = hexc("#8a4b3a")
SLATE = hexc("#5d6b8a")
CASTLE = hexc("#9c97ad")
CASTLE_TOP = hexc("#bdb8cc")
DUNGEON = hexc("#4f4a63")
IRON = hexc("#3a3a48")
MOSS = hexc("#5f7f3a")


def _gable_ends(m: Mesh, w, d, y, rise, color) -> None:
    hw, hd = w / 2, d / 2
    m.tri((hw, y, -hd), (hw, y + rise, 0), (hw, y, hd), tuple(c * 0.85 for c in color))
    m.tri((-hw, y, hd), (-hw, y + rise, 0), (-hw, y, -hd), color)


def timber_house(seed: int, roof: str = "thatch", w: float = 2.6, d: float = 2.2, h: float = 1.7) -> Mesh:
    """Hrázděný dům: kamenná podezdívka, omítka s tmavými trámy, došková nebo šindelová střecha."""
    rnd = random.Random(seed)
    m = Mesh()
    m.box(0, 0, 0, w + 0.1, 0.3, d + 0.1, CASTLE, top=CASTLE_TOP)
    m.box(0, 0.3, 0, w, h, d, PLASTER)
    hw, hd = w / 2 + 0.01, d / 2 + 0.01
    y0, y1 = 0.3, 0.3 + h
    # trámy na přední (+z) a bočních stěnách
    for x in (-w / 2, 0.0, w / 2):
        m.beam((x, y0, hd), (x, y1, hd), 0.09, TIMBER)
    m.beam((-w / 2, y0 + h * 0.55, hd), (w / 2, y0 + h * 0.55, hd), 0.09, TIMBER)
    m.beam((-w / 2, y1 - 0.05, hd), (w / 2, y1 - 0.05, hd), 0.1, TIMBER)
    m.beam((-w / 2, y0 + h * 0.55, hd), (-w / 4, y1, hd), 0.07, TIMBER)
    m.beam((w / 2, y0 + h * 0.55, hd), (w / 4, y1, hd), 0.07, TIMBER)
    for z in (-d / 2, 0.0, d / 2):
        m.beam((hw, y0, z), (hw, y1, z), 0.09, TIMBER)
        m.beam((-hw, y0, z), (-hw, y1, z), 0.09, TIMBER)
    m.beam((hw, y0 + h * 0.55, -d / 2), (hw, y0 + h * 0.55, d / 2), 0.09, TIMBER)
    # dveře, okna s okenicemi
    door_x = rnd.choice([-0.65, 0.65])
    m.box(door_x, 0.3, hd, 0.5, 1.0, 0.05, hexc("#6b4430"))
    m.box(door_x, 0.3, hd + 0.03, 0.06, 1.0, 0.02, TIMBER)
    m.box(door_x, 1.3, hd + 0.035, 0.68, 0.10, 0.11, TIMBER)
    m.box(door_x + 0.17, 0.81, hd + 0.043, 0.055, 0.065, 0.027, IRON)
    m.box(door_x, 0.04, hd + 0.13, 0.75, 0.15, 0.29, CASTLE_TOP)
    for column in range(5):
        x = w * ((column + 0.5) / 5 - 0.5)
        m.box(x, 0.06 + (column % 2) * 0.04, hd, w / 5 - 0.025, 0.16, 0.075,
              CASTLE_TOP if column % 2 else CASTLE)
    win_x = -door_x
    m.box(win_x, 1.0, hd, 0.45, 0.4, 0.04, hexc("#f7c66a"))
    m.box(win_x - 0.32, 1.0, hd, 0.16, 0.42, 0.06, hexc("#3b6b4f"))
    m.box(win_x + 0.32, 1.0, hd, 0.16, 0.42, 0.06, hexc("#3b6b4f"))
    m.box(win_x, 0.99, hd + 0.028, 0.53, 0.075, 0.11, TIMBER)
    m.box(win_x, 1.01, hd + 0.025, 0.044, 0.36, 0.022, TIMBER)
    m.box(win_x, 1.16, hd + 0.024, 0.40, 0.045, 0.021, TIMBER)
    if h >= 2.6:
        for x in (-w * 0.26, w * 0.26):
            m.box(x, y0 + h * 0.68, hd, 0.44, 0.54, 0.04, TIMBER)
            for dx in (-0.10, 0.10):
                m.box(x + dx, y0 + h * 0.70, hd + 0.024, 0.14, 0.36, 0.015, hexc("#ecbd71"))
            m.box(x, y0 + h * 0.66, hd + 0.04, 0.54, 0.07, 0.08, TIMBER)
    # střecha
    rise = {"thatch": 0.92, "tile": 1.37}.get(roof, 1.16)
    if roof == "thatch":
        m.gable_roof(w, d, y1, rise, THATCH, overhang=0.35, thickness=0.22, steps=3)
    elif roof == "tile":
        m.gable_roof(w, d, y1, rise, hexc("#b85438"), overhang=0.25, thickness=0.07, steps=8, tiles=10)
        m.box(-0.45, y1 + rise * 0.34, d * 0.31, 0.59, 0.60, 0.48, PLASTER)
        m.box(-0.45, y1 + rise * 0.50, d * 0.31 + 0.25, 0.29, 0.24, 0.035, TIMBER)
        dormer = Mesh()
        dormer.gable_roof(0.58, 0.48, 0, 0.24, hexc("#843e32"), overhang=0.07)
        m.merge(dormer, offset=(-0.45, y1 + rise * 0.34 + 0.60, d * 0.31))
    else:
        m.gable_roof(w, d, y1, rise, rnd.choice([SHINGLE, SLATE]), overhang=0.25, thickness=0.12, steps=6)
    _gable_ends(m, w, d, y1, rise, PLASTER)
    # komín
    cx = rnd.choice([-w / 3, w / 3])
    m.box(cx, y1 + 0.2, -d / 4, 0.35, rise + 0.3, 0.35, CASTLE, top=hexc("#3a3352"))
    m.box(cx, y1 + rise + 0.42, -d / 4, 0.45, 0.12, 0.45, CASTLE_TOP, top=hexc("#3a3352"))
    return m


def tavern() -> Mesh:
    m = timber_house(77, "shingle", w=3.4, d=2.4, h=2.2)
    # vývěsní štít „korbel“
    m.beam((1.85, 1.9, 1.25), (1.85, 1.9, 1.75), 0.06, TIMBER)
    m.box(1.85, 1.35, 1.75, 0.05, 0.5, 0.45, hexc("#b07a52"))
    m.box(1.86, 1.48, 1.75, 0.05, 0.22, 0.16, hexc("#e8b23a"))
    # sudy u vchodu
    m.merge(barrel(), offset=(-1.95, 0, 1.0))
    m.merge(barrel(), offset=(-1.95, 0, 0.35))
    return m


def smithy() -> Mesh:
    """Kovárna: otevřený přístřešek, kamenná výheň se žhavým uhlím, kovadlina, nástroje."""
    m = Mesh()
    m.box(0, 0, 0, 2.8, 0.12, 2.4, hexc("#6d6a7a"))
    for x in (-1.3, 1.3):
        for z in (-1.1, 1.1):
            m.box(x, 0.12, z, 0.18, 2.0, 0.18, TIMBER)
    m.gable_roof(2.8, 2.4, 2.1, 0.8, SLATE, overhang=0.2, thickness=0.1, steps=4)
    m.box(-0.7, 0.12, -0.6, 1.2, 0.9, 0.9, CASTLE, top=CASTLE_TOP)
    m.box(-0.7, 1.02, -0.6, 0.8, 0.06, 0.6, hexc("#ff7a2e"), top=hexc("#ffb14e"))
    m.box(-0.7, 1.0, -0.95, 0.5, 2.48, 0.4, CASTLE)
    m.box(-0.7, 3.43, -0.95, 0.66, 0.17, 0.57, CASTLE_TOP, top=WOOD_DARK)
    m.box(0.6, 0.12, 0.3, 0.35, 0.45, 0.3, hexc("#5e3b27"))           # špalek
    m.box(0.6, 0.57, 0.3, 0.6, 0.14, 0.24, IRON, top=hexc("#5d5d6e"))  # kovadlina
    m.box(0.95, 0.57, 0.3, 0.2, 0.08, 0.12, IRON)
    m.merge(barrel(), offset=(1.0, 0.12, -0.7))
    return m


def well() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 0.55, 0.7, CASTLE, sides=8, top=hexc("#2a3a5a"))
    m.cylinder(0, 0.7, 0, 0.6, 0.08, CASTLE_TOP, sides=8, r_top=0.6)
    for x in (-0.5, 0.5):
        m.box(x, 0.7, 0, 0.1, 1.1, 0.1, TIMBER)
    m.beam((-0.55, 1.6, 0), (0.55, 1.6, 0), 0.07, TIMBER)
    m.gable_roof(1.3, 0.9, 1.75, 0.45, SHINGLE, overhang=0.12, thickness=0.06, steps=2)
    m.box(0.0, 1.05, 0, 0.18, 0.2, 0.18, hexc("#8a5a3b"))
    return m


def market_stall(seed: int) -> Mesh:
    rnd = random.Random(seed)
    cloth = hexc(rnd.choice(["#c2353f", "#3b4f9e", "#2f8f8a", "#e8b23a"]))
    m = Mesh()
    m.box(0, 0, 0.1, 1.6, 0.75, 0.8, hexc("#8a5a3b"), top=hexc("#b07a52"))
    for x in (-0.75, 0.75):
        for z in (-0.35, 0.55):
            m.box(x, 0, z, 0.08, 1.7 if z < 0 else 1.45, 0.08, TIMBER)
    # pruhovaná plachta (šikmá)
    for i in range(6):
        x0 = -0.85 + i * 0.283
        col = cloth if i % 2 == 0 else hexc("#fff0c8")
        m.quad((x0, 1.45, 0.75), (x0 + 0.283, 1.45, 0.75), (x0 + 0.283, 1.75, -0.45), (x0, 1.75, -0.45), col)
        m.quad((x0 + 0.283, 1.45, 0.75), (x0, 1.45, 0.75), (x0, 1.75, -0.45), (x0 + 0.283, 1.75, -0.45), tuple(c * 0.7 for c in col))
    # zboží
    goods = ["#c2353f", "#e8b23a", "#5aa346", "#f28c6b", "#a95bd1"]
    for i in range(5):
        m.box(-0.6 + i * 0.3, 0.75, 0.15 + (i % 2) * 0.2, 0.18, 0.14, 0.18, hexc(goods[(i + seed) % 5]))
    return m


def fence() -> Mesh:
    m = Mesh()
    for x in (-0.45, 0.45):
        m.box(x, 0, 0, 0.1, 0.8, 0.1, TIMBER)
    m.box(0, 0.35, 0, 1.0, 0.07, 0.05, hexc("#8a5a3b"))
    m.box(0, 0.62, 0, 1.0, 0.07, 0.05, hexc("#8a5a3b"))
    return m


def barrel() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 0.26, 0.7, hexc("#9c6a46"), sides=8, top=hexc("#b07a52"))
    for y in (0.12, 0.55):
        m.cylinder(0, y, 0, 0.275, 0.05, IRON, sides=8)
    return m


def crate_m() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.7, 0.7, 0.7, hexc("#b07a52"), top=hexc("#c48d63"))
    for y in (0.0, 0.62):
        m.box(0, y, 0.355, 0.72, 0.08, 0.02, hexc("#6b4430"))
    m.beam((-0.33, 0.06, 0.36), (0.33, 0.64, 0.36), 0.05, hexc("#6b4430"))
    return m


def wheel() -> Mesh:
    m = Mesh()
    m.cylinder(0, -0.04, 0, 0.32, 0.08, hexc("#6b4430"), sides=8, top=hexc("#8a5a3b"))
    return m


def cart() -> Mesh:
    m = Mesh()
    m.box(0, 0.35, 0, 1.6, 0.12, 0.9, hexc("#8a5a3b"), top=hexc("#a8744c"))
    for z in (-0.45, 0.45):
        m.box(0, 0.47, z, 1.6, 0.3, 0.06, hexc("#8a5a3b"))
    m.box(-0.8, 0.47, 0, 0.06, 0.3, 0.9, hexc("#8a5a3b"))
    for z in (-0.5, 0.5):
        m.merge(wheel(), offset=(0.25, 0.32, z), rot_x=90)
    m.beam((0.8, 0.4, -0.2), (1.6, 0.25, -0.2), 0.06, TIMBER)
    m.beam((0.8, 0.4, 0.2), (1.6, 0.25, 0.2), 0.06, TIMBER)
    m.box(-0.3, 0.59, 0.1, 0.5, 0.35, 0.5, THATCH)                     # seno
    return m


def conifer(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    m.cylinder(0, 0, 0, 0.13, 0.7, WOOD, sides=5)
    green = hexc(rnd.choice(["#2f5d3a", "#35683f", "#2a5236"]))
    h = 0.5
    for i, r in enumerate((0.95, 0.75, 0.5)):
        m.cylinder(0, h, 0, r, 1.0, tuple(min(1, c * (1 + 0.08 * i)) for c in green), sides=7, r_top=0.0)
        h += 0.65
    return m


def log() -> Mesh:
    return Mesh().merge(Mesh().cylinder(0, -0.6, 0, 0.16, 1.2, WOOD, sides=6, top=hexc("#c48d63")), offset=(0, 0.16, 0), rot_z=90)


def bridge() -> Mesh:
    """Dřevěný most přes potok (podél osy Z, 1 políčko)."""
    m = Mesh()
    for i in range(5):
        z = -0.4 + i * 0.2
        m.box(0, 0.0, z, 1.1, 0.08, 0.17, hexc("#9c6a46"), top=hexc("#b07a52"))
    for x in (-0.55, 0.55):
        m.box(x, -2.4, 0, 0.12, 3.3, 0.12, TIMBER)
        m.box(x, 0.65, 0, 0.08, 0.06, 1.0, hexc("#8a5a3b"))
    return m


def bridge_deck() -> Mesh:
    """Paluba mostu bez zábradlí (D-246): pole mostu ve světě skládá palubu a zábradlí jen k vodě."""
    m = Mesh()
    for i in range(5):
        z = -0.4 + i * 0.2
        m.box(0, 0.0, z, 1.02, 0.08, 0.19, hexc("#9c6a46"), top=hexc("#b07a52"))
    return m


def bridge_rail() -> Mesh:
    """Jedna strana zábradlí mostu na kraji pole (+X), podél osy Z (D-246)."""
    m = Mesh()
    m.box(0.47, -2.4, 0, 0.12, 3.3, 0.12, TIMBER)          # sloup až na dno (D-255)
    m.box(0.47, -0.16, 0, 0.1, 0.16, 1.02, hexc("#7d5338"))  # podélný trám pod palubou
    m.box(0.47, 0.65, 0, 0.08, 0.06, 1.04, hexc("#8a5a3b"))
    return m


def castle_wall() -> Mesh:
    """Hradba 1×3 m s cimbuřím; kameny s jemnou barevnou variací."""
    m = Mesh()
    m.box(0, 0, 0, 1.0, 2.6, 1.0, CASTLE, top=CASTLE_TOP)
    m.box(0, 0, 0, 1.0, 0.21, 1.06, hexc("#777586"))
    m.box(0, 2.45, 0, 1.0, 0.15, 1.04, CASTLE_TOP)
    # Recessed mortar and staggered facing on every side, including wall ends.
    masonry = [hexc(c) for c in ("#a29bab", "#8d8698", "#b3aabb", "#9a92a4")]
    for course in range(6):
        y = 0.22 + course * 0.36
        joints = (-0.5, -0.02, 0.5) if course % 2 == 0 else (-0.5, -0.26, 0.26, 0.5)
        for i, (left, right) in enumerate(zip(joints, joints[1:])):
            center = (left + right) / 2
            width = right - left - 0.023
            color = masonry[(course + i) % len(masonry)]
            for side in (-0.5, 0.5):
                m.box(center, y, side, width, 0.335, 0.035, color)
                m.box(side, y, center, 0.035, 0.335, width, color)
    m.box(0, 2.6, 0, 0.52, 0.42, 0.92, CASTLE_TOP, top=hexc("#d8d3e6"))
    m.box(0, 0, 0, 1.0, 0.13, 1.19, hexc("#5f5967"))
    m.box(0, 0.13, 0, 1.0, 0.10, 1.12, hexc("#817989"))
    return m


def tower() -> Mesh:
    m = Mesh()
    m.cylinder(0, 0, 0, 1.2, 4.2, CASTLE, sides=10, top=CASTLE_TOP)
    for i in range(10):
        if i % 2 == 0:
            a = i / 10 * math.tau
            m.box(math.cos(a) * 1.1, 4.2, math.sin(a) * 1.1, 0.4, 0.45, 0.4, CASTLE_TOP)
    m.cylinder(0, 4.25, 0, 1.0, 1.6, SLATE, sides=10, r_top=0.0)
    m.cylinder(0, 0, 0, 1.30, 0.23, hexc("#645d6e"), sides=10, top=CASTLE)
    m.cylinder(0, 3.92, 0, 1.25, 0.12, CASTLE_TOP, sides=10)
    for y in (1.6, 2.8):
        m.box(0, y, 1.18, 0.14, 0.4, 0.05, hexc("#1f1a2e"))          # střílna
    return m


def gate(opened: bool = False) -> Mesh:
    """Brána 3 m široká: dvě věžičky, oblouk a spuštěná padací mříž."""
    m = Mesh()
    for x in (-1.1, 1.1):
        m.box(x, 0, 0, 0.8, 3.4, 1.2, CASTLE, top=CASTLE_TOP)
        for dx in (-0.25, 0.25):
            m.box(x + dx, 3.4, 0, 0.3, 0.4, 1.2, CASTLE_TOP)
    for side in (-1, 1):
        for z in (-0.62, 0.62):
            m.box(side * 0.78, 0, z, 0.16, 2.38, 0.13, CASTLE_TOP)
            m.box(side * 1.1, 0.11, z, 0.77, 0.16, 0.18, hexc("#867c89"))
            m.beam((side * 0.77, 2.4, z), (side * 0.39, 2.73, z), 0.16, CASTLE_TOP)
        m.box(side * 1.1, 0, 0, 0.88, 0.13, 1.34, hexc("#655d6b"))
    m.box(0, 2.4, 0, 1.4, 1.0, 1.2, CASTLE, top=CASTLE_TOP)
    rise = 2.05 if opened else 0.0
    for x in (-0.5, -0.17, 0.17, 0.5):
        m.box(x, 0.35 + rise, 0.3, 0.07, 0.8 if opened else 2.05, 0.07, IRON)
    for y in ((2.65,) if opened else (0.6, 1.2, 1.8)):
        m.box(0, y, 0.3, 1.2, 0.07, 0.07, IRON)
    return m


def city_arcade() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 2.82, 0.16, 1.15, CASTLE)
    m.box(0, 0.16, -0.44, 2.74, 1.73, 0.20, CASTLE)
    for x in (-1.12, 0.0, 1.12):
        m.box(x, 0.16, 0.37, 0.34, 1.7, 0.34, CASTLE_TOP)
        m.box(x, 1.78, 0.37, 0.46, 0.16, 0.45, CASTLE_TOP)
    for x in (-0.56, 0.56):
        for side in (-1, 1):
            m.beam((x + side * 0.53, 1.84, 0.37), (x + side * 0.26, 2.14, 0.37), 0.25, CASTLE_TOP)
        m.box(x, 2.06, 0.38, 0.58, 0.28, 0.42, CASTLE)
        m.box(x, 0.45, -0.13, 0.62, 0.10, 0.37, WOOD_DARK)
    m.box(0, 2.28, 0, 2.94, 0.19, 1.28, hexc("#8b564d"), top=hexc("#ab7055"))
    m.box(-0.56, 1.96, 0.65, 0.35, 0.34, 0.04, hexc("#9f573c"))
    m.box(-0.56, 2.03, 0.68, 0.10, 0.16, 0.03, hexc("#edc47a"))
    return m

def mountain_cairn() -> Mesh:
    m = Mesh()
    for y, r, h, color in [(0, 0.88, 0.36, "#696676"), (0.32, 0.64, 0.40, "#827d88"),
                           (0.67, 0.48, 0.42, "#9691a0"), (1.03, 0.3, 0.48, "#a9a5ad")]:
        m.cylinder(0, y, 0, r, h, hexc(color), sides=6, r_top=r * 0.85)
    m.box(0, 1.11, 0.27, 0.12, 0.28, 0.06, hexc("#ffd074"))
    return m


def forge_chimney() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.28, 0.23, 1.28, hexc("#545160"))
    m.box(0, 0.23, 0, 0.98, 1.25, 0.98, hexc("#625360"))
    m.box(0, 1.48, 0, 0.66, 1.46, 0.66, hexc("#584c56"))
    m.box(0, 2.83, 0, 0.82, 0.25, 0.82, hexc("#494551"))
    for z in (-0.53, 0.53):
        m.box(0, 0.33, z, 0.5, 0.55, 0.10, hexc("#372c32"))
        m.box(0, 0.39, z * 1.12, 0.42, 0.19, 0.05, hexc("#ff9a42"))
    return m


def travel_arch(trial: bool = False) -> Mesh:
    m = Mesh()
    stone = hexc("#60577e") if trial else CASTLE
    inlay = hexc("#b49bff") if trial else hexc("#e3be79")
    for x in (-0.93, 0.93):
        m.box(x, 0, 0, 0.47, 0.24, 0.70, stone)
        m.box(x, 0.23, 0, 0.32, 1.65, 0.47, stone, top=CASTLE_TOP)
        m.box(x, 0.83, 0.24, 0.08, 0.53, 0.035, inlay)
        m.beam((x, 1.82, 0), (x * 0.55, 2.24, 0), 0.34, stone)
    m.box(0, 2.09, 0, 1.24, 0.32, 0.44, stone, top=CASTLE_TOP, bottom=True)
    m.box(0, 2.12, 0.23, 0.24, 0.24, 0.06, inlay)
    if trial:
        m.cylinder(0, -0.02, 0, 0.88, 0.06, stone, sides=10, top=inlay)
    return m


def keep() -> Mesh:
    """Hradní věž/citadela 4×4."""
    m = Mesh()
    m.box(0, 0, 0, 3.6, 5.5, 3.6, CASTLE, top=CASTLE_TOP)
    for x in (-1.6, 1.6):
        for z in (-1.6, 1.6):
            m.cylinder(x, 0, z, 0.55, 6.6, CASTLE_TOP, sides=8)
            m.cylinder(x, 6.6, z, 0.6, 1.0, SLATE, sides=8, r_top=0.0)
    m.box(0, 0, 1.81, 0.9, 1.5, 0.05, hexc("#4e3324"))
    for y in (2.5, 4.0):
        for x in (-0.8, 0.8):
            m.box(x, y, 1.81, 0.25, 0.5, 0.05, hexc("#f7c66a"))
    return m


def royal_castle(style: int) -> Mesh:
    stone = [hexc("#a9977d"), hexc("#8b8b91"), hexc("#bdab94")][style]
    roof = [hexc("#8b4333"), SLATE, hexc("#62443d")][style]
    trim = tuple(min(1.0, c * 1.18) for c in stone)
    m = Mesh()
    m.box(0, -0.3, 0, 10.1, 1.2, 6.7, stone)
    for x, z, width, depth, height in [
        (-0.5, -0.75, 4.1, 4.1, 7.7),
        (-3.15, 0.1, 3.0, 4.9, 4.9 + style * 0.3),
        (2.65, 0.4, 3.1, 4.5, 5.9 - style * 0.35),
    ]:
        m.box(x, 0.85, z, width, height - 0.85, depth, stone)
        m.box(x, height - 0.28, z, width + 0.15, 0.18, depth + 0.15, trim)
        wing = Mesh().gable_roof(width, depth, height, 1.8, roof, overhang=0.16, steps=7, tiles=8)
        _gable_ends(wing, width, depth, height, 1.8, stone)
        m.merge(wing, offset=(x, 0, z))
        for floor in range(2, int(height)):
            for dx in (-0.85, 0.0, 0.85):
                front = z + depth * 0.5
                m.box(x + dx, floor, front + 0.025, 0.27, 0.53, 0.04, hexc("#614734"))
                m.box(x + dx, floor - 0.07, front + 0.06, 0.42, 0.07, 0.12, trim)
    towers = [
        [(-4.3, -2.05, 0.74, 8.0), (3.85, -2.12, 0.9, 10.6), (-3.4, 1.96, 0.65, 6.2), (3.62, 1.94, 0.63, 7.3)],
        [(-4.05, -2.05, 1.0, 9.5), (3.9, -2.07, 1.0, 9.5), (-3.95, 1.9, 0.85, 7.8), (3.7, 1.94, 0.9, 7.8)],
        [(-3.9, -2.05, 0.82, 8.2), (3.85, -2.12, 0.69, 7.8), (0.25, 1.83, 0.95, 12.0), (3.62, 1.94, 0.63, 6.1)],
    ][style]
    for x, z, radius, height in towers:
        m.cylinder(x, 0.45, z, radius, height - 0.45, stone, sides=10)
        for y in (1.0, height - 0.7, height - 0.3):
            m.cylinder(x, y, z, radius + 0.08, 0.13, trim, sides=10)
        m.cylinder(x, height, z, radius + 0.14, 1.8 if style == 1 else 2.45, roof, sides=10, r_top=0.03)
        for y in (2.4, 4.2, height - 1.4):
            m.box(x, y, z + radius, 0.13, 0.48, 0.04, hexc("#4d4136"))
    for x in (-1.0, 1.0):
        m.box(x, 0.88, 2.95, 0.27, 2.25, 0.35, trim)
    m.box(0, 2.58, 2.95, 2.35, 0.45, 0.38, trim)
    m.box(0, 0.85, 2.82, 1.72, 1.8, 0.16, TIMBER)
    for x in (-0.6, -0.3, 0, 0.3, 0.6):
        m.box(x, 0.89, 2.93, 0.05, 1.72, 0.045, IRON)
    return m


def town_church() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 2.8, 3.1, 4.3, CASTLE)
    nave = Mesh().gable_roof(4.3, 2.8, 3.1, 1.5, SHINGLE, steps=7, tiles=10)
    _gable_ends(nave, 4.3, 2.8, 3.1, 1.5, CASTLE)
    m.merge(nave, rot_y=90)
    m.box(0, 0, 1.65, 1.75, 5.8, 1.55, CASTLE_TOP)
    m.cylinder(0, 5.8, 1.65, 1.08, 2.6, SLATE, sides=4, r_top=0.0)
    for side in (-1, 1):
        for z in (-1.5, -0.45, 0.6):
            m.box(side * 1.41, 1.25, z, 0.05, 1.02, 0.33, hexc("#ac8658"))
            m.box(side * 1.46, 1.4, z, 0.11, 0.05, 0.37, CASTLE_TOP)
    m.box(0, 0, 2.44, 0.65, 1.37, 0.08, TIMBER)
    m.box(0, 4.85, 2.44, 0.38, 0.67, 0.08, hexc("#443c3a"))
    return m


def riverboat() -> Mesh:
    m = Mesh()
    hull = hexc("#664332")
    for side in (-1, 1):
        m.quad((0, 0.35, -1.65), (side * 0.55, 0.34, -0.85),
               (side * 0.42, -0.13, -0.76), (0, -0.12, -1.38), hull)
        m.quad((side * 0.55, 0.34, -0.85), (side * 0.55, 0.34, 0.85),
               (side * 0.42, -0.13, 0.76), (side * 0.42, -0.13, -0.76), hull)
        m.quad((side * 0.55, 0.34, 0.85), (0, 0.35, 1.65),
               (0, -0.12, 1.38), (side * 0.42, -0.13, 0.76), hull)
        m.beam((0, 0.36, -1.65), (side * 0.56, 0.36, -0.85), 0.08, WOOD_DARK)
        m.beam((side * 0.56, 0.36, -0.85), (side * 0.56, 0.36, 0.85), 0.08, WOOD_DARK)
        m.beam((side * 0.56, 0.36, 0.85), (0, 0.36, 1.65), 0.08, WOOD_DARK)
    m.box(0, -0.08, 0, 0.82, 0.08, 1.9, hull)
    for z in (-0.65, 0, 0.65):
        m.box(0, 0.23, z, 1.05, 0.08, 0.25, hexc("#ae8057"))
    return m


def dungeon_wall() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 1.0, 2.8, 1.0, DUNGEON, top=hexc("#3a3650"))
    for i in range(5):
        m.box(-0.2 + (i % 2) * 0.3, 0.25 + i * 0.5, 0.505, 0.4, 0.2, 0.02, hexc("#5f5a75"))
    if True:
        m.box(0.35, 0.0, 0.45, 0.25, 0.3, 0.12, MOSS)
    return m


def dungeon_pillar() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.9, 0.3, 0.9, DUNGEON)
    m.cylinder(0, 0.3, 0, 0.32, 2.4, hexc("#5f5a75"), sides=8)
    m.box(0, 2.7, 0, 0.9, 0.3, 0.9, DUNGEON)
    m.box(0.2, 0.3, 0.3, 0.2, 0.5, 0.12, MOSS)
    return m


def chains() -> Mesh:
    m = Mesh()
    for i in range(9):
        y = 2.6 - i * 0.16
        if i % 2:
            m.box(0, y, 0, 0.1, 0.12, 0.03, IRON)
        else:
            m.box(0, y, 0, 0.03, 0.12, 0.1, IRON)
    m.box(0, 1.1, 0, 0.18, 0.18, 0.06, IRON)
    return m


def cobweb() -> Mesh:
    m = Mesh()
    web = hexc("#e8e4f0")
    for a in range(0, 90, 18):
        r = math.radians(a)
        m.beam((0, 0, 0), (math.cos(r) * 0.8, -math.sin(r) * 0.8, 0), 0.015, web)
    for k in (0.3, 0.55, 0.78):
        for a in range(0, 72, 18):
            r0, r1 = math.radians(a), math.radians(a + 18)
            m.beam((math.cos(r0) * k, -math.sin(r0) * k, 0), (math.cos(r1) * k, -math.sin(r1) * k, 0), 0.012, web)
    return m


def sarcophagus() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.9, 0.6, 1.8, hexc("#6d6880"), top=hexc("#8a85a0"))
    m.box(0, 0.6, 0, 0.95, 0.12, 1.85, hexc("#8a85a0"), top=hexc("#a29cb8"))
    m.box(0, 0.72, 0.2, 0.3, 0.05, 0.8, hexc("#6fd0f0"))              # runa
    return m


def rune_stone(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    m.box(0, 0, 0, 0.7, 1.6 + rnd.uniform(0, 0.4), 0.4, hexc("#7d7695"), top=hexc("#9c97ad"))
    rune = hexc(rnd.choice(["#6fd0f0", "#a95bd1", "#9bd45c"]))
    for i in range(3):
        y = 0.4 + i * 0.4
        m.box(0, y, 0.205, 0.32 if i % 2 else 0.12, 0.08, 0.02, rune)
        m.box(0, y, 0.205, 0.08, 0.3, 0.02, rune)
    return m


def waystone() -> Mesh:
    """Kompilační obelisk (fast travel): kamenný hranol se svítící runovou hlavicí."""
    m = Mesh()
    m.box(0, 0, 0, 1.3, 0.25, 1.3, CASTLE, top=CASTLE_TOP)
    m.box(0, 0.25, 0, 1.0, 0.25, 1.0, CASTLE_TOP)
    m.cylinder(0, 0.5, 0, 0.42, 2.5, hexc("#7d7695"), sides=4, r_top=0.26)
    m.cylinder(0, 3.0, 0, 0.26, 0.45, hexc("#6fd0f0"), sides=4, r_top=0.0)
    for y in (1.1, 1.7, 2.3):
        m.box(0, y, 0.33 - (y - 1.1) * 0.05, 0.2, 0.06, 0.02, hexc("#6fd0f0"))
    return m


def altar_self() -> Mesh:
    """Oltář Sebe (DESIGN 3.8): kamenný stupňovitý oltář s otevřenou knihou a dvěma svícny, fialové runy."""
    m = Mesh()
    rune = hexc("#a95bd1")
    m.box(0, 0, 0, 1.8, 0.2, 1.4, CASTLE, top=CASTLE_TOP)
    m.box(0, 0.2, 0, 1.4, 0.2, 1.0, CASTLE_TOP)
    m.box(0, 0.4, 0, 1.0, 0.6, 0.6, hexc("#7d7695"), top=hexc("#9c97ad"))
    m.box(0, 1.0, 0, 1.2, 0.12, 0.75, hexc("#9c97ad"))
    # runy na čelní straně
    for x in (-0.3, 0.0, 0.3):
        m.box(x, 0.55, 0.305, 0.08, 0.3, 0.02, rune)
    m.box(0, 0.7, 0.305, 0.7, 0.05, 0.02, rune)
    # otevřená kniha
    m.box(-0.17, 1.12, 0, 0.32, 0.06, 0.42, hexc("#efe2c0"))
    m.box(0.17, 1.12, 0, 0.32, 0.06, 0.42, hexc("#e4d2a6"))
    m.box(0, 1.1, 0, 0.7, 0.04, 0.46, hexc("#6b2f2a"))
    # svícny se svíčkami
    for x in (-0.5, 0.5):
        m.cylinder(x, 1.12, -0.22, 0.07, 0.12, hexc("#c8a24a"), sides=6)
        m.cylinder(x, 1.24, -0.22, 0.05, 0.22, hexc("#f4f1ea"), sides=6)
        m.cylinder(x, 1.46, -0.22, 0.03, 0.08, hexc("#ffd15c"), sides=4, r_top=0.0)
    # krystal nad oltářem
    m.cylinder(0, 1.5, -0.2, 0.0, 0.08, rune, sides=4, r_top=0.12)
    m.cylinder(0, 1.58, -0.2, 0.12, 0.3, rune, sides=4, r_top=0.0)
    return m


def notice_board() -> Mesh:
    """Nástěnka ve vesnici (DESIGN_ONBOARDING §7): dva sloupky, deska se stříškou a připíchnuté lístky výzev."""
    m = Mesh()
    post = hexc("#5c3b24")
    m.box(-0.62, 0, 0, 0.12, 1.9, 0.12, post)
    m.box(0.62, 0, 0, 0.12, 1.9, 0.12, post)
    m.box(0, 0.7, 0, 1.4, 1.0, 0.08, hexc("#8a5a34"), top=hexc("#9c6a46"))
    m.box(0, 1.72, 0, 1.6, 0.08, 0.36, hexc("#6b2f2a"))
    for (x, y, col) in [(-0.38, 1.25, "#efe2c0"), (0.05, 1.3, "#f4e6c4"), (0.4, 1.15, "#e4d2a6"), (-0.2, 0.85, "#f4f1ea"),
                        (0.3, 0.8, "#efe2c0")]:
        m.box(x, y - 0.18, 0.05, 0.3, 0.32, 0.02, hexc(col))
        m.box(x, y + 0.09, 0.065, 0.04, 0.04, 0.02, hexc("#c2353f"))
    return m


def crystal(seed: int) -> Mesh:
    rnd = random.Random(seed)
    m = Mesh()
    col = hexc(rnd.choice(["#a95bd1", "#6fd0f0", "#e590e6"]))
    for i in range(5):
        h = rnd.uniform(0.5, 1.3)
        part = Mesh().cylinder(0, 0, 0, 0.13, h, col, sides=5, r_top=0.0)
        m.merge(part, offset=(rnd.uniform(-0.25, 0.25), 0, rnd.uniform(-0.25, 0.25)),
                rot_x=rnd.uniform(-25, 25), rot_z=rnd.uniform(-25, 25))
    m.blob(0, 0.05, 0, 0.3, hexc("#5f5a75"), seed, squash=0.4)
    return m


def haystack() -> Mesh:
    return Mesh().blob(0, 0.35, 0, 0.6, THATCH, 3, squash=0.75)


def woodpile() -> Mesh:
    m = Mesh()
    for i, (y, z) in enumerate([(0, -0.2), (0, 0.15), (0.3, -0.02)]):
        m.merge(log(), offset=(0, y, z))
    return m


def lantern_post() -> Mesh:
    m = Mesh()
    m.box(0, 0, 0, 0.12, 2.2, 0.12, TIMBER)
    m.beam((0, 2.1, 0), (0.45, 2.1, 0), 0.07, TIMBER)
    m.box(0.45, 1.75, 0, 0.2, 0.28, 0.2, IRON)
    m.box(0.45, 1.79, 0, 0.14, 0.2, 0.21, hexc("#ffd15c"))
    return m


def banner(seed: int) -> Mesh:
    rnd = random.Random(seed)
    col = hexc(rnd.choice(["#c2353f", "#3b4f9e"]))
    m = Mesh()
    m.box(0, 0, 0, 0.08, 2.6, 0.08, TIMBER)
    m.box(0.3, 1.6, 0, 0.5, 0.9, 0.03, col)
    m.box(0.3, 1.95, 0, 0.18, 0.18, 0.04, hexc("#e8b23a"))
    return m


## stavby se základy pod zemí (D-255)
FOUNDED = ("house_", "town_house", "town_church", "royal_castle", "tavern", "smithy", "well", "castle_wall", "tower",
           "gate", "keep", "low_wall", "pillar", "city_arcade", "forge_chimney", "waystone", "altar_self")


def build_all() -> list[str]:
    models = {
        "low_wall": low_wall(), "pillar": pillar(), "torch": torch(), "bench": bench(),
        "bush": bush(5), "rock": rock(7), "rock_big": Mesh().blob(0, 0.35, 0, 0.75, STONE_DARK, 11, squash=0.65),
    }
    for i in range(3):
        models[f"tree_{i}"] = tree(10 + i)
        models[f"autumn_tree_{i}"] = autumn_tree(20 + i)
    models.update({
        "house_thatch_0": timber_house(41, "thatch"), "house_thatch_1": timber_house(42, "thatch", w=2.4, d=2.4),
        "house_shingle_0": timber_house(43, "shingle"), "house_shingle_1": timber_house(44, "tile", w=2.8, h=1.9),
        "town_house_0": timber_house(51, "tile", w=2.55, d=2.65, h=3.0),
        "town_house_1": timber_house(54, "shingle", w=2.5, d=2.7, h=2.7),
        "town_house_2": timber_house(55, "tile", w=2.3, d=2.7, h=3.35),
        "town_house_3": timber_house(57, "shingle", w=2.65, d=2.5, h=2.85),
        "town_church": town_church(), "riverboat": riverboat(),
        **{f"royal_castle_{style}": royal_castle(style) for style in range(3)},
        "tavern": tavern(), "smithy": smithy(), "well": well(), "fence": fence(), "barrel": barrel(),
        "crate": crate_m(), "cart": cart(), "bridge": bridge(), "bridge_deck": bridge_deck(), "bridge_rail": bridge_rail(), "castle_wall": castle_wall(), "tower": tower(),
        "city_arcade": city_arcade(), "mountain_cairn": mountain_cairn(), "forge_chimney": forge_chimney(),
        "gate": gate(), "gate_open": gate(opened=True), "travel_arch": travel_arch(), "trial_portal": travel_arch(True), "keep": keep(), "dungeon_wall": dungeon_wall(), "dungeon_pillar": dungeon_pillar(),
        "chains": chains(), "cobweb": cobweb(), "sarcophagus": sarcophagus(), "waystone": waystone(), "altar_self": altar_self(),
        "haystack": haystack(), "woodpile": woodpile(), "lantern_post": lantern_post(), "log": log(),
        "notice_board": notice_board(),
    })
    for k in ("wood", "iron", "gold", "cursed", "boss"):
        base, lid = chest_parts(k)
        models[f"chest_{k}"] = base
        models[f"chest_{k}_lid"] = lid
        models[f"chest_{k}_open"] = Mesh().merge(base).merge(lid, offset=CHEST_HINGE, rot_x=CHEST_OPEN_ANGLE)
    for i in range(3):
        models[f"market_stall_{i}"] = market_stall(50 + i)
        models[f"conifer_{i}"] = conifer(60 + i)
        models[f"rune_stone_{i}"] = rune_stone(70 + i)
        models[f"crystal_{i}"] = crystal(80 + i)
        models[f"banner_{i}"] = banner(90 + i)
    for name in models:
        if name.startswith(FOUNDED):
            models[name].foundation()
    for name, mesh in models.items():
        write_glb(out(f"models/{name}.glb"), mesh)
    return [f"models/{n}.glb" for n in models]


if __name__ == "__main__":
    for p in build_all():
        print(p)

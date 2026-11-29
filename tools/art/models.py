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

    def box(self, cx, y0, cz, sx, sy, sz, color, top=None, shade=0.82) -> "Mesh":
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


def build_all() -> list[str]:
    models = {
        "wall": wall(), "low_wall": low_wall(), "pillar": pillar(), "torch": torch(), "bench": bench(),
        "lamp": lamp(), "crate": crate(), "obelisk": obelisk(), "bush": bush(5), "rock": rock(7),
    }
    for i in range(3):
        models[f"tree_{i}"] = tree(10 + i)
        models[f"autumn_tree_{i}"] = autumn_tree(20 + i)
        models[f"house_{i}"] = house(30 + i)
    for name, mesh in models.items():
        write_glb(out(f"models/{name}.glb"), mesh)
    return [f"models/{n}.glb" for n in models]


if __name__ == "__main__":
    for p in build_all():
        print(p)

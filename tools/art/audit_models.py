#!/usr/bin/env python3
"""Kontrola geometrie modelů CodeMage v metrech a s pohledy hráče."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import hashlib
import itertools
import json
import os
from pathlib import Path
import struct
import sys
import time

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "tools/art/model_audit.json"
MODELS = ROOT / "game/assets/models"
HOLE_LIMIT = 0.001
WELD = 0.0005
BACK_PAIR = 0.002
PLANE = 0.0015
OVERLAP = 0.0004
CONTACT = 0.02
EYE = 1.6
PLAYER_HEIGHT = 1.8
PLAYER_RADIUS = 0.3
MAX_LOW_STEP = 0.18
EPS = 1e-8
KINDS = ("see_through", "open_edges", "hidden_open_edges", "gaps", "coplanar",
         "flipped", "degenerate", "floating")
# Klíčem je jméno modelu bez .glb, hodnotou slovník kontrol s odůvodněním.
EXCEPTIONS: dict[str, dict[str, str]] = {}


def dot(left, right):
    return np.einsum("...i,...i->...", left, right)


def unit(vectors):
    lengths = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.where(lengths > 0, lengths, 1)


def transform(node):
    if "matrix" in node:
        return np.array(node["matrix"], dtype=float).reshape((4, 4), order="F")
    x, y, z, w = unit(np.array(node.get("rotation", [0, 0, 0, 1]), dtype=float))
    rotation = np.array([
        [1 - 2 * (y*y + z*z), 2 * (x*y - z*w), 2 * (x*z + y*w)],
        [2 * (x*y + z*w), 1 - 2 * (x*x + z*z), 2 * (y*z - x*w)],
        [2 * (x*z - y*w), 2 * (y*z + x*w), 1 - 2 * (x*x + y*y)],
    ])
    matrix = np.eye(4)
    matrix[:3, :3] = rotation * node.get("scale", [1, 1, 1])
    matrix[:3, 3] = node.get("translation", [0, 0, 0])
    return matrix


def read_glb(data):
    if struct.unpack_from("<4sII", data) != (b"glTF", 2, len(data)):
        raise ValueError("Neplatná hlavička GLB 2.0")
    chunks = {}
    offset = 12
    while offset < len(data):
        length, kind = struct.unpack_from("<I4s", data, offset)
        offset += 8
        chunks[kind] = data[offset:offset + length]
        offset += length
    gltf = json.loads(chunks[b"JSON"])
    binary = chunks.get(b"BIN\0", b"")
    types = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}

    def view_array(index, count, width, dtype, offset=0):
        view = gltf["bufferViews"][index]
        if view["buffer"] != 0:
            raise ValueError("GLB odkazuje na externí buffer")
        stride = view.get("byteStride", width * dtype.itemsize)
        end = offset + (count - 1) * stride + width * dtype.itemsize if count else offset
        if end > view["byteLength"]:
            raise ValueError("Accessor přesahuje bufferView")
        return np.ndarray((count, width), dtype=dtype, buffer=binary,
                          offset=view.get("byteOffset", 0) + offset,
                          strides=(stride, dtype.itemsize))

    def accessor(index):
        spec = gltf["accessors"][index]
        width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[spec["type"]]
        dtype = np.dtype(types[spec["componentType"]])
        if "bufferView" in spec:
            values = view_array(spec["bufferView"], spec["count"], width, dtype,
                                spec.get("byteOffset", 0))
        else:
            values = np.zeros((spec["count"], width), dtype=dtype)
        if "sparse" in spec:
            sparse = spec["sparse"]
            indices, patches = sparse["indices"], sparse["values"]
            slots = view_array(indices["bufferView"], sparse["count"], 1,
                               np.dtype(types[indices["componentType"]]), indices.get("byteOffset", 0))
            values = values.copy()
            values[slots.ravel()] = view_array(patches["bufferView"], sparse["count"], width,
                                                dtype, patches.get("byteOffset", 0))
        if spec.get("normalized"):
            return np.maximum(values.astype(float) / np.iinfo(dtype).max, -1.0)
        return values

    triangles, normals, colors, has_normals = [], [], [], []

    def visit(index, parent):
        node = gltf["nodes"][index]
        matrix = parent @ transform(node)
        linear = matrix[:3, :3]
        determinant = np.linalg.det(linear)
        if "mesh" in node:
            for primitive in gltf["meshes"][node["mesh"]]["primitives"]:
                attributes = primitive["attributes"]
                positions = accessor(attributes["POSITION"]).astype(float)
                indices = (accessor(primitive["indices"]).ravel().astype(np.intp)
                           if "indices" in primitive else np.arange(len(positions)))
                mode = primitive.get("mode", 4)
                if mode == 4:
                    faces = indices.reshape(-1, 3)
                elif mode == 5:
                    faces = np.lib.stride_tricks.sliding_window_view(indices, 3).copy()
                    faces[1::2] = faces[1::2, [1, 0, 2]]
                elif mode == 6:
                    faces = np.column_stack((np.full(len(indices) - 2, indices[0]),
                                             indices[1:-1], indices[2:]))
                else:
                    continue
                # Zrcadlené uzly dle glTF obracejí i definici přední strany.
                if determinant < 0:
                    faces = faces[:, [0, 2, 1]]
                triangles.append(positions[faces] @ linear.T + matrix[:3, 3])
                with_normals = "NORMAL" in attributes
                has_normals.extend([with_normals] * len(faces))
                if with_normals:
                    basis = np.linalg.inv(linear).T if determinant else np.linalg.pinv(linear).T
                    normals.append(unit(accessor(attributes["NORMAL"])[faces] @ basis.T))
                else:
                    normals.append(np.zeros((len(faces), 3, 3)))
                rgba = np.ones((len(positions), 4))
                if "COLOR_0" in attributes:
                    vertex_colors = accessor(attributes["COLOR_0"])
                    rgba[:, :vertex_colors.shape[1]] = vertex_colors
                if "material" in primitive:
                    material = gltf["materials"][primitive["material"]]
                    rgba *= material.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1]*4)
                colors.append(rgba[faces])
        for child in node.get("children", []):
            visit(child, matrix)

    if gltf.get("scenes"):
        roots = gltf["scenes"][gltf.get("scene", 0)].get("nodes", [])
    else:
        nodes = gltf.get("nodes", [])
        children = {child for node in nodes for child in node.get("children", [])}
        roots = [index for index in range(len(nodes)) if index not in children]
    for root in roots:
        visit(root, np.eye(4))
    if not triangles or not any(len(faces) for faces in triangles):
        raise ValueError("Scéna neobsahuje žádné trojúhelníky")
    return np.concatenate(triangles), np.concatenate(normals), np.concatenate(colors), np.array(has_normals)


@dataclass
class Node:
    low: np.ndarray
    high: np.ndarray
    faces: np.ndarray | None = None
    children: tuple = ()


class Mesh:
    def __init__(self, triangles, colors):
        self.tri = triangles
        self.colors = colors
        self.center = triangles.mean(axis=1)
        self.low = triangles.min(axis=1)
        self.high = triangles.max(axis=1)
        self.a = triangles[:, 0]
        self.u = triangles[:, 1] - self.a
        self.v = triangles[:, 2] - self.a
        cross = np.cross(self.u, self.v)
        self.area2 = np.linalg.norm(cross, axis=1)
        self.normal = cross / self.area2[:, None]
        self.bary_u = np.cross(self.v, self.normal) / self.area2[:, None]
        self.bary_v = np.cross(self.normal, self.u) / self.area2[:, None]
        self.tree = self.build(np.arange(len(triangles)))

    def build(self, faces):
        low, high = self.low[faces].min(axis=0), self.high[faces].max(axis=0)
        if len(faces) <= 12:
            return Node(low, high, faces)
        axis = np.ptp(self.center[faces], axis=0).argmax()
        ordered = faces[np.argsort(self.center[faces, axis], kind="stable")]
        middle = len(faces) // 2
        return Node(low, high, children=(self.build(ordered[:middle]), self.build(ordered[middle:])))

    def boxes(self, low, high):
        """Páry dotazů a trojúhelníků s překryvem obalových kvádrů."""
        stack = [(self.tree, np.arange(len(low)))]
        while stack:
            node, rows = stack.pop()
            keep = ((low[rows] <= node.high) & (high[rows] >= node.low)).all(axis=1)
            rows = rows[keep]
            if not len(rows):
                continue
            if node.faces is None:
                stack.extend((child, rows) for child in node.children)
                continue
            faces = node.faces
            hit = ((low[rows, None] <= self.high[faces]) &
                   (high[rows, None] >= self.low[faces])).all(axis=-1)
            query, face = np.nonzero(hit)
            if len(query):
                yield rows[query], faces[face]

    def cast(self, origin, ray):
        """Nejbližší geometrický zásah a orientace jeho normály vůči paprsku."""
        distance = np.full(len(origin), np.inf)
        face = np.full(len(origin), -1, dtype=int)
        facing = np.zeros(len(origin))
        parallel = np.abs(ray) < EPS
        inv = 1.0 / np.where(parallel, 1, ray)
        stack = [(self.tree, np.arange(len(origin)))]
        while stack:
            node, rows = stack.pop()
            start = origin[rows]
            lo, hi = node.low - EPS - start, node.high + EPS - start
            first, last = lo * inv[rows], hi * inv[rows]
            still = parallel[rows]
            outside = (still & ((lo > 0) | (hi < 0))).any(axis=1)
            entry = np.where(still, -np.inf, np.minimum(first, last)).max(axis=1)
            exit_ = np.where(still, np.inf, np.maximum(first, last)).min(axis=1)
            rows = rows[~outside & (exit_ >= np.maximum(entry, 0)) & (entry <= distance[rows] + EPS)]
            if not len(rows):
                continue
            if node.faces is None:
                stack.extend((child, rows) for child in node.children)
                continue
            faces = node.faces
            start, direction = origin[rows, None], ray[rows, None]
            normal = self.normal[faces]
            d = dot(direction, normal)
            delta = self.a[faces] - start
            t = dot(delta, normal) / np.where(np.abs(d) > EPS, d, 1)
            at = t[..., None] * direction - delta
            u, v = dot(at, self.bary_u[faces]), dot(at, self.bary_v[faces])
            valid = ((np.abs(d) > EPS) & (t > EPS) & (t <= distance[rows, None] + EPS) &
                     (u >= -EPS) & (v >= -EPS) & (u + v <= 1 + EPS) &
                     (start[..., 1] + t * direction[..., 1] >= 0))
            # Při zásahu obou stran v témže bodě má přední přednost.
            best = np.where(valid, t, np.inf).min(axis=1)
            tie = valid & (t <= best[:, None] + EPS)
            col = np.where(tie, d, np.inf).argmin(axis=1)
            near = t[np.arange(len(rows)), col]
            orientation = d[np.arange(len(rows)), col]
            keep = (np.isfinite(best) &
                    ((face[rows] < 0) | (near < distance[rows] - EPS) |
                     ((near <= distance[rows] + EPS) & (orientation < facing[rows]))))
            take = rows[keep]
            distance[take], face[take], facing[take] = near[keep], faces[col[keep]], orientation[keep]
        return distance, face, facing

    def trace(self, origin, ray):
        distance, face, facing = self.cast(origin, ray)
        back = np.flatnonzero(facing > EPS)
        point = origin[back] + distance[back, None] * ray[back]
        normals = self.normal[face[back]]
        paired = np.zeros(len(back), dtype=bool)
        # Kolmý průmět potlačí i okrajové zásahy téměř totožných ploch.
        for rows, candidate in self.boxes(point - BACK_PAIR, point + BACK_PAIR):
            normal = self.normal[candidate]
            delta = point[rows] - self.a[candidate]
            u, v = dot(delta, self.bary_u[candidate]), dot(delta, self.bary_v[candidate])
            covered = ((dot(normals[rows], normal) < -0.9999) &
                       (np.abs(dot(delta, normal)) < BACK_PAIR) &
                       (u >= -EPS) & (v >= -EPS) & (u + v <= 1 + EPS))
            paired[rows[covered]] = True
        return distance, face, facing, back[~paired]


class Groups:
    def __init__(self, count):
        self.parent = list(range(count))

    def root(self, index):
        while self.parent[index] != index:
            self.parent[index] = self.parent[self.parent[index]]
            index = self.parent[index]
        return index

    def join(self, first, second):
        first, second = self.root(first), self.root(second)
        self.parent[max(first, second)] = min(first, second)


def weld(triangles):
    points, inverse = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    cells = np.floor(points / WELD).astype(np.int64)
    groups = Groups(len(points))
    buckets = {}
    deltas = tuple(itertools.product((-1, 0, 1), repeat=3))
    for index, (x, y, z) in enumerate(cells.tolist()):
        for dx, dy, dz in deltas:
            for other in buckets.get((x + dx, y + dy, z + dz), ()):
                separation = points[index] - points[other]
                if separation @ separation <= WELD**2:
                    groups.join(index, other)
        buckets.setdefault((x, y, z), []).append(index)
    roots = np.array([groups.root(index) for index in range(len(points))])
    return roots[inverse].reshape(-1, 3)


def topology(mesh):
    edges = {}
    groups = Groups(len(mesh.tri))
    for face, vertices in enumerate(weld(mesh.tri).tolist()):
        for corner in range(3):
            start, end = vertices[corner], vertices[(corner + 1) % 3]
            if start == end:
                continue
            edge = (min(start, end), max(start, end))
            neighbors = edges.setdefault(edge, [])
            if neighbors:
                groups.join(neighbors[0][0], face)
            neighbors.append((face, corner, start < end))

    boundary = []
    closed = np.ones(len(mesh.tri), dtype=bool)
    adjacency = [[] for _ in mesh.tri]
    for incident in edges.values():
        if len(incident) == 1:
            boundary.append(incident[0][:2])
        if len(incident) != 2:
            for face, _, _ in incident:
                closed[face] = False
            continue
        (first, _, first_direction), (second, _, second_direction) = incident
        sign = 1 if first_direction != second_direction else -1
        adjacency[first].append((second, sign))
        adjacency[second].append((first, sign))

    components = {}
    component_id = np.array([groups.root(face) for face in range(len(mesh.tri))])
    for face, root in enumerate(component_id.tolist()):
        components.setdefault(root, []).append(face)

    flipped = []
    orientation = np.zeros(len(mesh.tri), dtype=int)
    for root, faces in components.items():
        if not closed[faces].all():
            continue
        orientation[root] = 1
        stack = [root]
        orientable = True
        while stack and orientable:
            face = stack.pop()
            for neighbor, sign in adjacency[face]:
                expected = orientation[face] * sign
                if orientation[neighbor] == 0:
                    orientation[neighbor] = expected
                    stack.append(neighbor)
                elif orientation[neighbor] != expected:
                    orientable = False
                    break
        if orientable:
            relative = mesh.tri[faces] - mesh.tri[root, 0]
            volume6 = np.sum(orientation[faces] * dot(relative[:, 0],
                                                      np.cross(relative[:, 1], relative[:, 2])))
            if abs(volume6) > EPS:
                flipped.extend(np.array(faces)[orientation[faces] * volume6 < 0])
    return np.array(boundary, dtype=int).reshape(-1, 2), components, component_id, flipped


def clip_polygon(polygon, signed_distance):
    """Ořízne konvexní polygon podle jedné poloroviny."""
    clipped = []
    for index, end in enumerate(polygon):
        previous = index - 1
        d0, d1 = signed_distance[previous], signed_distance[index]
        if (d0 < 0) != (d1 < 0):
            start = polygon[previous]
            clipped.append(start + (end - start) * d0 / (d0 - d1))
        if d1 >= 0:
            clipped.append(end)
    return np.array(clipped)


def cross2(left, right):
    return left[..., 0] * right[..., 1] - left[..., 1] * right[..., 0]


def area2(polygon):
    return cross2(polygon, np.roll(polygon, -1, axis=0)).sum()


def coplanar(mesh):
    centers, faces = [], []
    large = mesh.area2 >= 2 * OVERLAP
    uniform = np.ptp(mesh.colors, axis=1).max(axis=1) < EPS
    for first, second in mesh.boxes(mesh.low - PLANE, mesh.high + PLANE):
        different = np.max(np.abs(mesh.colors[first, 0] - mesh.colors[second, 0]), axis=1) > 1e-5
        keep = ((first < second) & large[first] & large[second] &
                (~uniform[first] | ~uniform[second] | different) &
                (dot(mesh.normal[first], mesh.normal[second]) > 0.9999))
        first, second = first[keep], second[keep]
        delta = mesh.tri[second] - mesh.a[first, None]
        reverse = mesh.tri[first] - mesh.a[second, None]
        keep = ((np.abs(dot(delta, mesh.normal[first, None])).max(axis=1) < PLANE) &
                (np.abs(dot(reverse, mesh.normal[second, None])).max(axis=1) < PLANE))
        for a, b in zip(first[keep], second[keep]):
            axis = np.abs(mesh.normal[a]).argmax()
            dims = [i for i in range(3) if i != axis]
            reference = mesh.a[a, dims]
            triangle = mesh.tri[b][:, dims] - reference
            polygon = mesh.tri[a][:, dims] - reference
            sign = np.sign(area2(triangle))
            for p, q in zip(triangle, np.roll(triangle, -1, axis=0)):
                polygon = clip_polygon(polygon, sign * cross2(q - p, polygon - p))
                if len(polygon) < 3:
                    break
            if len(polygon) < 3 or abs(area2(polygon)) <= 2 * OVERLAP * abs(mesh.normal[a, axis]):
                continue
            points = np.empty((len(polygon), 3))
            points[:, dims] = polygon
            points[:, axis] = -dot(polygon, mesh.normal[a, dims]) / mesh.normal[a, axis]
            points += mesh.a[a]
            if not (uniform[a] and uniform[b]):
                weights = []
                for face in (a, b):
                    delta = points - mesh.a[face]
                    u, v = dot(delta, mesh.bary_u[face]), dot(delta, mesh.bary_v[face])
                    weights.append(np.column_stack((1 - u - v, u, v)) @ mesh.colors[face])
                if np.max(np.abs(weights[0] - weights[1])) <= 1e-5:
                    continue
            centers.append(points.mean(axis=0))
            faces.append((a, b))
    return np.array(centers).reshape(-1, 3), np.array(faces, dtype=int).reshape(-1, 2)


def disk_hits_polygon(points, polygon, radius):
    starts = polygon
    edges = np.roll(polygon, -1, axis=0) - starts
    relative = points[:, None] - starts
    lengths_sq = dot(edges, edges)
    t = np.clip(dot(relative, edges) / np.where(lengths_sq > EPS, lengths_sq, 1), 0, 1)
    error = relative - t[..., None] * edges
    near_edge = (dot(error, error) <= radius**2).any(axis=1)
    side = cross2(edges, relative)
    inside = ((side >= 0).all(axis=1) | (side <= 0).all(axis=1)) & (abs(area2(polygon)) > EPS)
    return near_edge | inside


def standing_clearance(mesh, eyes):
    base = eyes - [0, EYE, 0]
    blocked = np.zeros(len(base), dtype=bool)
    clearance_epsilon = 1e-5
    for rows, faces in mesh.boxes(base + [-PLAYER_RADIUS, clearance_epsilon, -PLAYER_RADIUS],
                                  base + [PLAYER_RADIUS, PLAYER_HEIGHT, PLAYER_RADIUS]):
        for face in np.unique(faces):
            candidates = rows[(faces == face) & ~blocked[rows]]
            for floor in np.unique(base[candidates, 1]):
                local = candidates[base[candidates, 1] == floor]
                polygon = mesh.tri[face]
                polygon = clip_polygon(polygon, polygon[:, 1] - floor - clearance_epsilon)
                if len(polygon):
                    polygon = clip_polygon(polygon, floor + PLAYER_HEIGHT - polygon[:, 1])
                if len(polygon):
                    blocked[local] |= disk_hits_polygon(base[local][:, [0, 2]],
                                                        polygon[:, [0, 2]], PLAYER_RADIUS)
    return ~blocked


def under_roof(mesh):
    low, high = mesh.tree.low, mesh.tree.high
    if high[1] < PLAYER_HEIGHT:
        return np.empty((0, 3))
    step = 0.24
    xz = [np.arange(low[d] - 2*step, high[d] + 3*step, step) for d in (0, 2)]
    blocked = np.zeros((len(xz[0]), len(xz[1])), dtype=bool)
    ground_x, ground_z = np.meshgrid(*xz, indexing="ij")
    points = np.column_stack((ground_x.ravel(), np.full(ground_x.size, MAX_LOW_STEP + 0.001),
                              ground_z.ravel()))
    distance, _, facing = mesh.cast(points, np.broadcast_to([0, -1, 0], points.shape))
    ground = np.round(np.where(facing < -EPS, points[:, 1] - distance, 0), 6).reshape(blocked.shape)
    ceilings = np.round(ground, 3) + PLAYER_HEIGHT
    # Nízký schod lze překročit a na jeho horní ploše stojí postava výš.
    for face in np.flatnonzero((mesh.high[:, 1] > MAX_LOW_STEP) &
                               (mesh.low[:, 1] < PLAYER_HEIGHT + MAX_LOW_STEP)):
        polygon = mesh.tri[face]
        polygon = clip_polygon(polygon, polygon[:, 1] - MAX_LOW_STEP - EPS)
        if not len(polygon):
            continue
        xz_poly = polygon[:, [0, 2]]
        bottom, top = xz_poly.min(axis=0) - PLAYER_RADIUS, xz_poly.max(axis=0) + PLAYER_RADIUS
        slices = tuple(slice(axis.searchsorted(a), axis.searchsorted(b, side="right"))
                       for axis, a, b in zip(xz, bottom, top))
        window = blocked[slices]
        if window.size:
            levels = ceilings[slices]
            grid = np.stack((ground_x[slices], ground_z[slices]), axis=-1)
            for ceiling in np.unique(levels[~window]):
                clipped = clip_polygon(polygon, ceiling - polygon[:, 1])
                if len(clipped):
                    mask = (levels == ceiling) & ~window
                    window[mask] = disk_hits_polygon(grid[mask], clipped[:, [0, 2]], PLAYER_RADIUS)

    # Do dutiny se musí dát dojít z okolí modelu.
    reachable = np.zeros_like(blocked)
    reachable[0, 0] = True
    pending = [(0, 0)]
    while pending:
        i, j = pending.pop()
        for a, b in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)):
            if (0 <= a < blocked.shape[0] and 0 <= b < blocked.shape[1] and
                    not (reachable[a, b] or blocked[a, b])):
                reachable[a, b] = True
                pending.append((a, b))
    i, j = np.nonzero(reachable)
    points = np.column_stack((xz[0][i], ground[i, j] + EYE, xz[1][j]))
    up = np.broadcast_to([0, 1, 0], points.shape)
    _, hit, _ = mesh.cast(points, up)
    roof = points[hit >= 0]
    roof = roof[standing_clearance(mesh, roof)]
    if len(roof) > 24:
        # Nejvzdálenější dosud nepokrytý bod, aby vzorky nebyly v jedné části.
        center = roof.mean(axis=0)
        indices = [np.argmin(np.sum((roof - center)**2, axis=1))]
        separation = np.full(len(roof), np.inf)
        while len(indices) < 24:
            separation = np.minimum(separation, np.sum((roof - roof[indices[-1]])**2, axis=1))
            indices.append(np.argmax(separation))
        roof = roof[indices]
    return roof


def views(mesh):
    center = (mesh.tree.low + mesh.tree.high) / 2
    angles = np.arange(24) * (2 * np.pi / 24)
    radial = np.column_stack((np.cos(angles), np.zeros_like(angles), np.sin(angles)))
    half_size = (mesh.tree.high - mesh.tree.low) / 2
    # Vzdálenost až od průsečíku s obalovým kvádrem, ne od středu modelu.
    radial_edge = np.min(np.divide(half_size[[0, 2]], np.abs(radial[:, [0, 2]]),
                                   out=np.full((24, 2), np.inf),
                                   where=np.abs(radial[:, [0, 2]]) > EPS), axis=1)
    eyes = np.concatenate([center + radial * (radial_edge + distance)[:, None]
                           for distance in (0.8, 3.0, 10.0)])
    eyes[:, 1] = EYE
    camera = center + radial * (radial_edge + 5.0)[:, None]
    camera[:, 1] = max(center[1], EYE) + radial_edge + 5.0
    return np.concatenate((eyes, camera))


def sample_rays(mesh, cameras, roof):
    rng = np.random.default_rng(413)
    face = np.flatnonzero(mesh.high[:, 1] >= 0)
    if not len(face):
        return np.empty((0, 3)), np.empty((0, 3)), np.empty(0, dtype=int)
    above = mesh.tri[mesh.low[:, 1] >= 0]
    clipped = []
    for index in face[mesh.low[face, 1] < 0]:
        tri = mesh.tri[index]
        polygon = clip_polygon(tri, tri[:, 1])
        clipped.extend([polygon[0], polygon[i], polygon[i+1]] for i in range(1, len(polygon) - 1))
    if clipped:
        above = np.concatenate((above, clipped))
    if not len(above):
        return np.empty((0, 3)), np.empty((0, 3)), np.empty(0, dtype=int)
    du, dv = above[:, 1] - above[:, 0], above[:, 2] - above[:, 0]
    weights = np.linalg.norm(np.cross(du, dv), axis=1)
    if weights.sum() <= EPS:
        return np.empty((0, 3)), np.empty((0, 3)), np.empty(0, dtype=int)
    count = 128
    samples = rng.choice(len(above), (len(cameras), count), p=weights / weights.sum())
    u, v = rng.random((2, len(cameras), count))
    mirror = u + v > 1
    u, v = np.where(mirror, 1-u, u), np.where(mirror, 1-v, v)
    targets = above[samples, 0] + u[..., None] * du[samples] + v[..., None] * dv[samples]
    camera_pos = np.broadcast_to(cameras[:, None], targets.shape)
    keep = np.linalg.norm(targets - camera_pos, axis=-1) > EPS
    view_kind = np.broadcast_to((np.arange(len(cameras)) // 24)[:, None], keep.shape)

    # Pod střechou kroužíme od vodorovné roviny po zenit.
    azimuth = np.arange(24) * (2 * np.pi / 24)
    pitch = np.deg2rad([0, 20, 45, 70])[:, None]
    headings = np.stack((np.cos(pitch) * np.cos(azimuth), np.sin(pitch) + azimuth*0,
                         np.cos(pitch) * np.sin(azimuth)), axis=-1).reshape(-1, 3)
    headings = np.concatenate((headings, [[0, 1, 0]]))
    return (np.concatenate((camera_pos[keep], np.repeat(roof, len(headings), axis=0))),
            np.concatenate((unit(targets[keep] - camera_pos[keep]), np.tile(headings, (len(roof), 1)))),
            np.concatenate((view_kind[keep], np.full(len(roof) * len(headings), 4, dtype=int))))


def edge_visibility(mesh, boundary, cameras, roof):
    slots, corners = boundary.T
    points = mesh.tri[slots, corners]
    ends = mesh.tri[slots, (corners + 1) % 3]
    middles = (points + ends) / 2
    tangents = unit(ends - points)
    inward = np.cross(mesh.normal[slots], tangents)
    altitude = dot(mesh.tri[slots, (corners + 2) % 3] - middles, inward)
    edge_hits = np.zeros(len(slots), dtype=bool)
    gap_hits = np.zeros(len(slots), dtype=bool)
    gap_where = middles.copy()
    # Průzkum okrajů se nepromítá do podílu plošně rozložených paprsků.
    probes = np.concatenate((middles, points*0.78 + ends*0.22, points*0.22 + ends*0.78))
    owner = np.tile(np.arange(len(slots)), 3)
    active = np.flatnonzero(probes[:, 1] > 0.001)
    edge = owner[active]
    for eyes in (*np.split(cameras, 4), roof):
        if not len(eyes) or not len(active):
            continue
        edge_to_eye = eyes - probes[active, None]
        score = np.abs(dot(unit(edge_to_eye), mesh.normal[slots[edge], None]))
        for choice in np.argsort(-score, axis=1, kind="stable")[:, :2].T:
            widths = np.column_stack((np.minimum(0.002, altitude[edge]*0.06),
                                      np.broadcast_to([-0.001, -0.004, -0.012, -0.032, -0.075],
                                                      (len(active), 5))))
            target = probes[active, None] + widths[..., None] * inward[edge, None]
            origin = np.broadcast_to(eyes[choice, None], target.shape).reshape(-1, 3)
            rays = unit(target.reshape(-1, 3) - origin)
            distance, hit, facing, back = mesh.trace(origin, rays)
            bad = np.zeros(len(hit), dtype=bool)
            bad[back] = True
            hit, facing, distance, bad = (array.reshape(widths.shape)
                                          for array in (hit, facing, distance, bad))
            aim = np.linalg.norm(target - eyes[choice, None], axis=-1)
            owns_edge = hit[:, 0] == slots[edge]
            beyond_edge = bad[:, 1:] & (distance[:, 1:] >= aim[:, 1:] - 0.003)
            front_edge = owns_edge & (facing[:, 0] < -EPS)
            seen = (owns_edge & bad[:, 0]) | (front_edge & beyond_edge.any(axis=1))
            edge_hits[edge[seen]] = True
            rim = ((facing[:, 1:] < -EPS) & (np.abs(distance[:, 1:] - aim[:, 1:]) < 0.05) &
                   (dot(mesh.normal[hit[:, 1:]], mesh.normal[slots[edge], None]) > 0.7))
            # Zadní zásah mezi dvěma čelními plochami vymezuje úzkou mezeru.
            found = beyond_edge & (np.cumsum(rim[:, ::-1], axis=1)[:, ::-1] > 0)
            rows, offset = np.nonzero(front_edge[:, None] & found & ~gap_hits[edge, None])
            gap_hits[edge[rows]] = True
            gap_where[edge[rows]] = target[rows, offset + 1]
    return middles, edge_hits, gap_hits, gap_where


def point_segment_sq(point, start, edge):
    t = np.clip(dot(point - start, edge) / dot(edge, edge), 0, 1)
    delta = point - start - t[..., None] * edge
    return dot(delta, delta)


def triangle_close(mesh, first, second):
    """Vzdálenost ploch ze zásahů hran, dvojic hran a vrcholů proti ploše."""
    starts = [mesh.tri[ids] for ids in (first, second)]
    edges = [np.roll(vertices, -1, axis=1) - vertices for vertices in starts]
    near = np.zeros(len(first), dtype=bool)
    for side, other in ((0, second), (1, first)):
        base = mesh.a[other, None]
        normal = mesh.normal[other, None]
        delta = starts[side] - base
        plane = dot(delta, normal)
        edge_plane = dot(edges[side], normal)
        t = -plane / np.where(np.abs(edge_plane) > EPS, edge_plane, 1)
        crossing = delta + t[..., None] * edges[side]
        for at, eligible in ((delta, np.abs(plane) <= CONTACT),
                             (crossing, (np.abs(edge_plane) > EPS) & (t >= 0) & (t <= 1))):
            u, v = dot(at, mesh.bary_u[other, None]), dot(at, mesh.bary_v[other, None])
            near |= (eligible & (u >= -EPS) & (v >= -EPS) & (u + v <= 1 + EPS)).any(axis=1)
        near |= (point_segment_sq(starts[side][:, :, None], starts[1-side][:, None],
                                  edges[1-side][:, None]) <= CONTACT**2).any(axis=(1, 2))
    u, v = edges[0][:, :, None], edges[1][:, None, :]
    w = starts[0][:, :, None] - starts[1][:, None, :]
    a, b, c, d, e = dot(u, u), dot(u, v), dot(v, v), dot(u, w), dot(v, w)
    divisor = a*c - b*b
    nonparallel = divisor > EPS * a * c
    divisor = np.where(nonparallel, divisor, 1)
    s, t = (b*e - c*d) / divisor, (a*e - b*d) / divisor
    delta = w + s[..., None]*u - t[..., None]*v
    near |= (nonparallel & (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1) &
             (dot(delta, delta) <= CONTACT**2)).any(axis=(1, 2))
    return near


def floating(mesh, components, component_id):
    candidates = {root for root, faces in components.items() if mesh.low[faces, 1].min() > CONTACT}
    if not candidates or len(components) == 1:
        return sorted(candidates)
    # Každá dvojice komponent se ověřuje jen do prvního skutečného kontaktu.
    eligible = np.zeros(len(mesh.tri), dtype=bool)
    eligible[list(candidates)] = True
    tests = np.flatnonzero(eligible[component_id])
    for query, second in mesh.boxes(mesh.low[tests] - CONTACT, mesh.high[tests] + CONTACT):
        first = tests[query]
        left, right = component_id[first], component_id[second]
        keep = (left != right) & (eligible[left] | eligible[right])
        first, second = first[keep], second[keep]
        close = triangle_close(mesh, first, second)
        eligible[component_id[first[close]]] = False
        eligible[component_id[second[close]]] = False
    return sorted(root for root in candidates if eligible[root])


def color_codes(colors):
    rgb = np.clip(colors[..., :3], 0, 1)
    srgb = np.where(rgb <= 0.0031308, 12.92*rgb, 1.055*rgb**(1/2.4) - 0.055)
    return np.rint(srgb * 255).astype(int)


def samples(points, colors, denominator, other_colors=None):
    """Místa seskupená do půlmetrových prostorových buněk podle barvy."""
    if not len(points):
        return []
    palette = [f"#{r:02x}{g:02x}{b:02x}" for r, g, b in color_codes(colors)]
    if other_colors is not None:
        other = [f"#{r:02x}{g:02x}{b:02x}" for r, g, b in color_codes(other_colors)]
        palette = ["/".join(sorted((a, b))) for a, b in zip(palette, other)]
    groups = {}
    for index, (cell, color) in enumerate(zip(np.floor(points / 0.5).astype(int), palette)):
        groups.setdefault((*cell, color), []).append(index)
    ordered = sorted(groups, key=lambda group: (-len(groups[group]), group))
    return [{"center": [round(float(value), 3) + 0.0 for value in points[groups[key]].mean(axis=0)],
             "color": key[-1], "count": len(groups[key]),
             "share": round(len(groups[key]) / max(denominator, 1), 8)}
            for key in ordered[:4]]


def analyze(triangles, normals, colors, has_normals):
    count = len(triangles)
    invalid = (~np.isfinite(triangles).all(axis=(1, 2)) |
               ~np.isfinite(normals).all(axis=(1, 2)) | ~np.isfinite(colors).all(axis=(1, 2)))
    with np.errstate(invalid="ignore", over="ignore"):
        cross = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
        invalid |= np.linalg.norm(cross, axis=1) <= 1e-12
    counts = dict.fromkeys(KINDS, 0)
    locations = {}
    counts["degenerate"] = int(invalid.sum())
    if invalid.any():
        points = np.where(np.isfinite(triangles[invalid]), triangles[invalid], 0).mean(axis=1)
        palette = np.where(np.isfinite(colors[invalid]), colors[invalid], 0).mean(axis=1)
        locations["degenerate"] = samples(points, palette, count)
    mesh_count = int((~invalid).sum())
    ray_count = 0
    viewpoints = {}
    if mesh_count:
        mesh = Mesh(triangles[~invalid], colors[~invalid])
        plain_colors = mesh.colors.mean(axis=1)
        boundary, components, component_id, inside_out = topology(mesh)
        cameras = views(mesh)
        roof = under_roof(mesh)
        eye, ray, view_kind = sample_rays(mesh, cameras, roof)
        distance, hit, _, bad = mesh.trace(eye, ray)
        ray_count = len(ray)
        hit_points = eye[bad] + distance[bad, None] * ray[bad]
        counts["see_through"] = len(bad)
        for index, name in enumerate(("eye_0.8m", "eye_3m", "eye_10m", "camera_45deg", "under_roof")):
            total = int((view_kind == index).sum())
            if total:
                holes = int((view_kind[bad] == index).sum())
                viewpoints[name] = {"rays": total, "holes": holes, "hole_ratio": round(holes / total, 8)}
        if len(bad):
            faces = hit[bad]
            delta = hit_points - mesh.a[faces]
            u, v = dot(delta, mesh.bary_u[faces]), dot(delta, mesh.bary_v[faces])
            color = np.einsum("ni,nij->nj", np.column_stack((1 - u - v, u, v)), mesh.colors[faces])
            locations["see_through"] = samples(hit_points, color, ray_count)

        edge_points, visible, gaps, gap_points = edge_visibility(mesh, boundary, cameras, roof)
        for kind, selection in (("open_edges", visible), ("hidden_open_edges", ~visible), ("gaps", gaps)):
            counts[kind] = int(selection.sum())
            if selection.any():
                points = gap_points if kind == "gaps" else edge_points
                locations[kind] = samples(points[selection], plain_colors[boundary[selection, 0]], len(boundary))
        overlap, pairs = coplanar(mesh)
        counts["coplanar"] = len(overlap)
        if len(overlap):
            locations["coplanar"] = samples(overlap, plain_colors[pairs[:, 0]], mesh_count,
                                            plain_colors[pairs[:, 1]])

        # Vyhlazené normály mohou být šikmé, rozhoduje opačná polokoule.
        bad_normals = has_normals[~invalid] & (dot(normals[~invalid], mesh.normal[:, None]) < -EPS).any(axis=1)
        bad_normals[inside_out] = True
        counts["flipped"] = int(bad_normals.sum())
        if bad_normals.any():
            locations["flipped"] = samples(mesh.center[bad_normals], plain_colors[bad_normals], mesh_count)

        free = floating(mesh, components, component_id)
        counts["floating"] = len(free)
        if free:
            points = [np.average(mesh.center[components[root]], axis=0, weights=mesh.area2[components[root]])
                      for root in free]
            locations["floating"] = samples(np.array(points), plain_colors[free], len(components))
    return {"hole_ratio": round(counts["see_through"] / max(ray_count, 1), 8), "rays": ray_count,
            "counts": counts, "locations": locations, "viewpoints": viewpoints}


def audit_file(path):
    try:
        data = path.read_bytes()
        entry = analyze(*read_glb(data))
    except (OSError, ValueError, KeyError, TypeError, IndexError, struct.error,
            np.linalg.LinAlgError) as error:
        raise ValueError(f"{path.name}: {error}") from error
    entry["sha256"] = hashlib.sha256(data).hexdigest()
    return path.stem, entry


def blockers(name, entry):
    exceptions = EXCEPTIONS.get(name, {})
    kinds = ["see_through"] if entry["hole_ratio"] > HOLE_LIMIT else []
    kinds.extend(kind for kind in ("coplanar", "flipped", "degenerate") if entry["counts"][kind])
    return [kind for kind in kinds if not exceptions.get(kind, "").strip()]


def table(models):
    print(f"{'model':30} {'díry':>7} {'hrany':>7} {'mezery':>7} {'překryv':>8} "
          f"{'otočené':>8} {'vadné':>6} {'volné':>6}")
    ordered = sorted(models.items(), key=lambda item: (-item[1]["hole_ratio"],
                     -sum(item[1]["counts"][kind] for kind in ("coplanar", "flipped", "degenerate")),
                     item[0]))
    for name, entry in ordered:
        counts = entry["counts"]
        edges = f"{counts['open_edges']}/{counts['hidden_open_edges']}"
        print(f"{name:30} {entry['hole_ratio']:7.2%} {edges:>7} {counts['gaps']:7} "
              f"{counts['coplanar']:8} {counts['flipped']:8} {counts['degenerate']:6} {counts['floating']:6}")
    holes = sum(entry["hole_ratio"] > 0 for entry in models.values())
    severe = sum(entry["hole_ratio"] >= 0.03 for entry in models.values())
    failed = sum(bool(blockers(name, entry)) for name, entry in models.items())
    print(f"Modely s dírou {holes}/{len(models)}, nejméně 3 % paprsků {severe}, "
          f"nesplnilo --check {failed}. Hrany uvádějí viditelné/skryté.")


def write_report(destination, models, partial):
    if partial and destination.is_file():
        old = json.loads(destination.read_text(encoding="utf-8"))
        models = {**old["models"], **models}
    report = {"version": 1, "hole_limit": HOLE_LIMIT, "exceptions": EXCEPTIONS, "models": models}
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(f"{destination.name}.{os.getpid()}.tmp")
    try:
        with temporary.open("w", encoding="utf-8", newline="\n") as output:
            json.dump(report, output, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
            output.write("\n")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def selftest():
    def quad(a, b, c, d):
        return [[a, b, c], [a, c, d]]

    def run(triangles, colors=None, normals=None):
        triangles = np.array(triangles, dtype=float)
        if colors is None:
            colors = np.ones((len(triangles), 3, 4))
        if normals is None:
            normals = unit(np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0]))
        return analyze(triangles, np.repeat(normals[:, None], 3, axis=1), colors,
                       np.ones(len(triangles), dtype=bool))

    a, b, c, d = (-1, 0, 1), (1, 0, 1), (1, 0, -1), (-1, 0, -1)
    e, f, g, h = (-1, 2, 1), (1, 2, 1), (1, 2, -1), (-1, 2, -1)
    shell = quad(e, f, g, h) + quad(a, b, f, e) + quad(c, d, h, g) + quad(b, c, g, f) + quad(d, a, e, h)
    cube = np.array(shell + quad(d, c, b, a), dtype=float)
    closed = run(cube)
    assert not any(closed["counts"].values()), closed

    lifted = np.array(shell) + [0, 2.2, 0]
    open_bottom = run(lifted)
    assert open_bottom["hole_ratio"] > HOLE_LIMIT and open_bottom["counts"]["open_edges"] == 4, open_bottom
    assert len(under_roof(Mesh(lifted, np.ones((10, 3, 4))))) > 0
    assert not len(under_roof(Mesh(cube, np.ones((12, 3, 4)))))

    front = quad(a, b, f, e)
    back = np.array(front)[:, ::-1]
    double_sided = run(np.concatenate((front, back)))
    assert not any(double_sided["counts"].values()), double_sided
    spaced = run(np.concatenate((front, back + [0, 0, 0.0019])))
    assert spaced["hole_ratio"] == 0, spaced

    left = quad(a, (-0.008, 0, 1), (-0.008, 2, 1), e)
    right = quad((0.008, 0, 1), b, f, (0.008, 2, 1))
    slit = run(np.concatenate((left, right, back - [0, 0, 0.1])))
    assert slit["counts"]["gaps"] >= 2, slit

    shades = np.array([[[1, 0, 0, 1]]*3]*2 + [[[0, 1, 0, 1]]*3]*2)
    overlap = run(front + front, shades)
    assert overlap["counts"]["coplanar"] == 2, overlap
    assert run(np.concatenate((front, np.array(front) + [0, 0, 0.0016])),
               shades)["counts"]["coplanar"] == 0

    normals = unit(np.cross(cube[:, 1] - cube[:, 0], cube[:, 2] - cube[:, 0]))
    reversed_face = cube.copy()
    reversed_face[0] = reversed_face[0, ::-1]
    assert run(reversed_face, normals=normals)["counts"]["flipped"] == 1
    assert run(cube[:, ::-1])["counts"]["flipped"] == len(cube)
    assert run(cube + [0, CONTACT + 0.01, 0])["counts"]["floating"] == 1
    bad = cube.copy()
    bad[0, 0, 0] = np.nan
    bad[1] = bad[1, 0]
    assert run(bad)["counts"]["degenerate"] == 2
    print("Selftest prošel (uzavřená a otevřená krychle, protilehlé plochy, mezery, překryvy, "
          "orientace, volná komponenta a degenerace).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="Jména modelů, případně s příponou .glb")
    parser.add_argument("--models", type=Path, default=MODELS, help="Složka modelů")
    parser.add_argument("--json", type=Path, help="Cesta k výstupnímu JSON")
    parser.add_argument("--write", action="store_true", help="Uložit report a zachovat nevybrané záznamy")
    parser.add_argument("--check", action="store_true", help="Vrátit 1 při nálezu, který má blokovat testy")
    parser.add_argument("--selftest", action="store_true", help="Ověřit kontroly na syntetických modelech")
    args = parser.parse_args()
    if args.selftest:
        selftest()
        if not (args.names or args.write or args.json or args.check):
            return 0
    available = {path.stem: path for path in sorted(args.models.glob("*.glb"))}
    names = sorted({Path(name).stem if name.lower().endswith(".glb") else name for name in args.names})
    missing = set(names) - available.keys()
    if missing:
        parser.error(f"Modely ve složce {args.models} chybí: {', '.join(sorted(missing))}")
    paths = [available[name] for name in names] if names else list(available.values())
    if not paths:
        parser.error(f"Složka {args.models} neobsahuje žádné modely .glb")
    start = time.perf_counter()
    workers = min(6, len(paths), os.cpu_count() or 1)
    try:
        if workers == 1:
            models = dict(map(audit_file, paths))
        else:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                models = dict(pool.map(audit_file, paths))
        if args.write or args.json:
            write_report(args.json or REPORT, models, args.write and bool(names))
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 2
    table(models)
    print(f"Doba běhu {time.perf_counter() - start:.2f} s.")
    return int(args.check and any(blockers(name, entry) for name, entry in models.items()))


if __name__ == "__main__":
    sys.exit(main())

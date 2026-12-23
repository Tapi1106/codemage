"""Stavebnice mostů a opěrných zdí (D-256). Spuštění: py -3.12 tools/art/bridge_models.py."""

from __future__ import annotations

import math
import random
import zlib

from common import out
from kingdom_models import STYLES, shade
from lowpoly import facing, hexc, tone
from models import IRON, TIMBER, WOOD, WOOD_DARK, Mesh, write_glb


STONE = STYLES["river"]
SLATE = STYLES["slate"]
ROPE = hexc("#b79a68")
WOOD_WIDTH = 3.0
STONE_WIDTH = 4.7
DECK_BOTTOM = -0.15
BEAM_BOTTOM = -0.40
PLANK_BEAM_BOTTOM = -0.32


def rng(name: str) -> random.Random:
    return random.Random(zlib.crc32(name.encode()))


def loft(mesh: Mesh, start, end, color, cap_color=None) -> None:
    """Uzavřené těleso mezi dvěma vypuklými obrysy se stejným počtem bodů."""
    middle = [sum(p[i] for p in (*start, *end)) / (2 * len(start)) for i in range(3)]
    faces = [(start, color), (end, cap_color or color)]
    for i in range(len(start)):
        j = (i + 1) % len(start)
        faces.append(([start[i], start[j], end[j], end[i]], shade(color, (0.90, 0.83, 0.94, 1.0)[i % 4])))
    mesh.hull([(facing(q, [sum(p[i] for p in q) / len(q) - middle[i] for i in range(3)]), c) for q, c in faces])


def masonry_face(mesh: Mesh, a, b, low, high, rows, columns, rnd, colors=STONE) -> None:
    """Nepravidelné kameny na svislé stěně; úsečka a→b vede podle vnějšího obrysu v XZ."""
    ax, az = a
    dx, dz = b[0] - ax, b[1] - az
    length = math.hypot(dx, dz)
    nx, nz = -dz / length, dx / length
    for row in range(rows):
        y = low + (high - low) * row / rows
        h = (high - low) / rows
        divisions = [0.0] + [(i + 0.36 * (row % 2) + rnd.uniform(-0.20, 0.20)) / columns
                             for i in range(1, columns)] + [1.0]
        for left, right in zip(divisions, divisions[1:]):
            gap = min(0.026 / length, (right - left) * 0.12)
            left += gap
            right -= gap
            skew = min(gap * 2.2, (right - left) * 0.10)
            corners = [(left, y + rnd.uniform(0.018, 0.038)), (right, y + rnd.uniform(0.018, 0.038)),
                       (right + rnd.uniform(-skew, gap * 0.5), y + h - rnd.uniform(0.018, 0.038)),
                       (left + rnd.uniform(-gap * 0.5, skew), y + h - rnd.uniform(0.018, 0.038))]
            depth = rnd.uniform(0.020, 0.050)
            start = [(ax + t * dx, height, az + t * dz) for t, height in corners]
            end = [(x + nx * depth, height, z + nz * depth) for x, height, z in start]
            loft(mesh, start, end, shade(colors["stone"], rnd.uniform(0.87, 1.13)))


def plank_deck(mesh: Mesh, width: float, length: float, count: int, rnd: random.Random) -> None:
    half = length / 2
    divisions = [-half] + [-half + (i + rnd.uniform(-0.17, 0.17)) * length / count
                          for i in range(1, count)] + [half]
    for i, (start, end) in enumerate(zip(divisions, divisions[1:])):
        if i not in (0, count - 1):
            board_width = width - rnd.uniform(0.0, 0.055)
            x = rnd.uniform(-1.0, 1.0) * (width - board_width) / 2
        else:
            board_width, x = width, 0.0
        start += 0.008 if i else 0.0
        end -= 0.008 if i < count - 1 else 0.0
        color = shade(WOOD, rnd.uniform(0.88, 1.14))
        mesh.box(x, DECK_BOTTOM, (start + end) / 2, board_width, -DECK_BOTTOM, end - start,
                 color, top=shade(color, 1.14), bottom=True)


def wood_rails(mesh: Mesh, x: float, start: float, end: float) -> None:
    for t in (0.13, 0.50, 0.87):
        mesh.box(x, -0.10, start + t * (end - start), 0.14, 0.94, 0.15, TIMBER, bottom=True)
    mesh.box(x, 0.76, (start + end) / 2, 0.16, 0.12, end - start, WOOD, top=shade(WOOD, 1.14), bottom=True)


def log_bridge() -> Mesh:
    mesh = Mesh()
    for left, right, color in [(-0.5, -0.16, WOOD), (-0.16, 0.17, shade(WOOD, 1.10)), (0.17, 0.5, WOOD)]:
        outline = [(left + 0.065, -0.30), (right - 0.056, -0.30), (right, -0.21),
                   (right, -0.055), (right - 0.047, 0), (left + 0.049, 0), (left, -0.061), (left, -0.19)]
        loft(mesh, [(x, y, -2) for x, y in outline], [(x, y, 2) for x, y in outline], color, WOOD_DARK)
    return mesh


def timber_bridge(width: float, length: float, beam_bottom: float, rails, board_count: int, name: str) -> Mesh:
    mesh = Mesh()
    plank_deck(mesh, width, length, board_count, rng(name))
    timber_x = (-0.42, 0.42) if name == "bridge_plank" else (-1.04, 0.0, 1.04)
    beam_width = 0.18 if name == "bridge_plank" else 0.26
    for x in timber_x:
        mesh.box(x, beam_bottom, 0, beam_width, DECK_BOTTOM - beam_bottom, length, WOOD_DARK, bottom=True)
    for x in rails:
        wood_rails(mesh, x, -length / 2, length / 2)
    return mesh


def post(mesh: Mesh, x: float, top: float, depth: float, radius: float) -> None:
    outline = [(math.cos(-i * math.tau / 8), math.sin(-i * math.tau / 8)) for i in range(8)]
    foot = [(x + radius * u, -depth, radius * v) for u, v in outline]
    head = [(x + 0.88 * radius * u, top, 0.88 * radius * v) for u, v in outline]
    loft(mesh, foot, head, WOOD_DARK, WOOD)


def timber_pier(light: bool) -> Mesh:
    mesh = Mesh()
    if light:
        for x in (-0.42, 0.42):
            post(mesh, x, PLANK_BEAM_BOTTOM + 0.025, 5, 0.13)
        return mesh
    for x in (-1.15, 0.0, 1.15):
        post(mesh, x, -0.50, 8, 0.17)
    mesh.box(0, -0.66, 0, WOOD_WIDTH, 0.285, 0.40, TIMBER, top=WOOD, bottom=True)
    for sign in (-1, 1):
        # Šikmé vzpěry se opírají o prostřední pilotu a příčný práh.
        start = (0, -1.86, 0)
        end = (sign * 1.12, -0.55, 0)
        length = math.hypot(end[0], end[1] - start[1])
        brace = Mesh().box(0, 0, 0, 0.16, length, 0.16, WOOD, bottom=True)
        mesh.merge(brace, offset=start, rot_z=-math.degrees(math.atan2(end[0], end[1] - start[1])))
    return mesh


def timber_end() -> Mesh:
    mesh = Mesh()
    mesh.box(0, -3, 0.628, WOOD_WIDTH, 3 + BEAM_BOTTOM, 1.144, STONE["base"], bottom=True)
    masonry_face(mesh, (1.5, 0.056), (-1.5, 0.056), -3, -0.65, 4, 5, rng("bridge_wood_end"))
    mesh.box(0, -0.65, 0.20, WOOD_WIDTH, 0.26, 0.40, TIMBER, bottom=True)
    for x in (-1.04, 0.0, 1.04):
        mesh.box(x, BEAM_BOTTOM, 0.605, 0.26, DECK_BOTTOM - BEAM_BOTTOM, 1.19, WOOD_DARK, bottom=True)
    mesh.box(0, DECK_BOTTOM, 0.60, WOOD_WIDTH, -DECK_BOTTOM, 1.2, WOOD, top=shade(WOOD, 1.14), bottom=True)
    return mesh


def stone_parapet(mesh: Mesh, start: float, end: float, rnd: random.Random) -> None:
    for sign in (-1, 1):
        x = sign * 2.175
        mesh.box(x, -0.12, (start + end) / 2, 0.29, 0.75, end - start, STONE["base"], bottom=True)
        count = round((end - start) / 0.49)
        for i in range(count):
            z = start + (i + 0.5) * (end - start) / count
            color = shade(STONE["stone"], rnd.uniform(0.88, 1.06))
            mesh.box(x, 0.025, z, 0.32, 0.59, (end - start) / count - 0.022, color, bottom=True)
        mesh.box(x, 0.62, (start + end) / 2, 0.35, 0.13, end - start,
                 STONE["stone"], top=STONE["top"], bottom=True)


def arch_strip(mesh: Mesh, x0, x1, lower, upper, color) -> None:
    """Jeden lichoběžníkový klenák. Profil v YZ jde od levé paty k pravé."""
    outline = [lower[0], upper[0], upper[1], lower[1]]
    loft(mesh, [(x0, y, z) for z, y in outline], [(x1, y, z) for z, y in outline], color, color)


def stone_bridge() -> Mesh:
    mesh, rnd = Mesh(), rng("bridge_stone")
    half, rise, crown = 3.0, 1.75, -0.45
    radius = (half * half + rise * rise) / (2 * rise)
    angle = math.asin(half / radius)
    segments = 14
    theta = [angle * (2 * i / segments - 1) for i in range(segments + 1)]
    inner = [(radius * math.sin(t), crown + radius * (math.cos(t) - 1)) for t in theta]
    outer = [((radius + 0.31) * math.sin(t), y + 0.31 * math.cos(t)) for t, (_, y) in zip(theta, inner)]
    for i in (0, -1):
        z = math.copysign(half, inner[i][0])
        inner[i] = (z, -2.2)
        outer[i] = (z, outer[i][1])

    for i, ((z0, y0), (z1, y1)) in enumerate(zip(inner, inner[1:])):
        # Uzavřený spodek probíhá přes celou šířku, bez spár skrz klenbu.
        color = shade(STONE["base"], rnd.uniform(0.90, 1.10))
        loft(mesh, *([(x, y0, z0), (x, -0.12, z0), (x, -0.12, z1), (x, y1, z1)] for x in (-2.30, 2.30)), color, STONE["base"])
        paving_start, paving_end = z0 + 0.008, z1 - 0.008
        for j in range(5):
            x0, x1 = -2.30 + j * 0.92, -2.30 + (j + 1) * 0.92
            color = shade(STONE["top"], rnd.uniform(0.79, 1.05))
            # Souvislá podkladní deska dovoluje mělké spáry mezi kameny.
            mesh.box((x0 + x1) / 2, -0.123, (paving_start + paving_end) / 2,
                     0.90, 0.123, paving_end - paving_start, color,
                     bottom=True)
        start = 0.0 if i == 0 else 0.022
        stop = 1.0 if i == segments - 1 else 0.978

        def trimmed(points):
            a, b = points[i:i + 2]
            return [tuple(u + (v - u) * t for u, v in zip(a, b)) for t in (start, stop)]

        for left, right in ((-2.35, -2.27), (2.27, 2.35)):
            arch_strip(mesh, left, right, trimmed(inner), trimmed(outer),
                       shade(STONE["top"], rnd.uniform(0.87, 1.08)))

    for sign in (-1, 1):
        # Nad klenáky zbývá zdivo v nábězích. Hranu řady sleduje spodní obrys.
        x = sign * 2.30
        for z0, z1 in ((-2.976, -2.43), (-2.41, -1.92), (-1.90, -1.45),
                       (1.45, 1.90), (1.92, 2.41), (2.43, 2.976)):
            floor = crown - radius + math.sqrt((radius + 0.37) ** 2 - min(abs(z0), abs(z1)) ** 2)
            rows = max(1, round((-0.15 - floor) / 0.26))
            a, b = (x, z1), (x, z0)
            if sign < 0:
                a, b = b, a
            masonry_face(mesh, a, b, floor, -0.14, rows, 1, rnd)
    stone_parapet(mesh, -3, 3, rnd)
    return mesh


def stone_pier() -> Mesh:
    mesh, rnd = Mesh(), rng("bridge_stone_pier")
    # Proud běží napříč mostem. Hroty ledolamů tedy míří po místní ose X.
    sides = [(-2.30, 0.545), (2.30, 0.545), (2.30, -0.545), (-2.30, -0.545)]
    outline = [(-2.8, 0), *sides[:2], (2.8, 0), *sides[2:]]
    loft(mesh, [(x, -9, z) for x, z in outline], [(x, -2.30, z) for x, z in outline], STONE["base"])
    top = [(-2.46, 0), *sides[:2], (2.46, 0), *sides[2:]]
    loft(mesh, [(x, -2.30, z) for x, z in outline], [(x, -1.28, z) for x, z in top], STONE["stone"], STONE["top"])
    mesh.box(0, -1.43, 0, 4.56, 0.22, 1.2, STONE["stone"], top=STONE["top"], bottom=True)
    for i, (a, b) in enumerate(zip(outline, outline[1:] + outline[:1])):
        columns = 5 if i in (1, 4) else 1
        masonry_face(mesh, a, b, -5.3, -2.30, 5, columns, rnd)
    return mesh


def stone_end() -> Mesh:
    mesh, rnd = Mesh(), rng("bridge_stone_end")
    mesh.box(0, -4, 1.028, 4.60, 3.88, 1.944, STONE["base"], bottom=True)
    mesh.box(0, -0.12, 1.0, 4.60, 0.12, 2, STONE["stone"], top=STONE["top"], bottom=True)
    masonry_face(mesh, (2.30, 0.056), (-2.30, 0.056), -3.9, -0.12, 6, 6, rnd)
    stone_parapet(mesh, 0, 1.45, rnd)
    for sign in (-1, 1):
        outline = [(2.24, 0), (2.24, 2.0), (3.03, 2.0)]
        if sign < 0:
            outline = [(-x, z) for x, z in reversed(outline)]
        # Křídla se rozbíhají do svahu a končí pod korunou mostu.
        loft(mesh, [(x, -4, z) for x, z in outline], [(x, -0.12, z) for x, z in outline],
             STONE["stone"], STONE["top"])
        mesh.box(sign * 2.18, 0, 1.62, 0.36, 0.80, 0.34, STONE["stone"], bottom=True)
        mesh.box(sign * 2.18, 0.80, 1.62, 0.44, 0.14, 0.42, STONE["top"], bottom=True)
    return mesh


def chain(mesh: Mesh, x: float) -> None:
    """Dvě navzájem kolmé orientace jednotlivých článků."""
    y0, z0, y1, z1 = 1.83, -1.63, 0.045, 1.54
    length = math.hypot(y1 - y0, z1 - z0)
    u = (0, (y1 - y0) / length, (z1 - z0) / length)
    v = (0, u[2], -u[1])
    count = 10
    for link in range(count):
        a = (x, y0, z0)
        b, c = (v, (1, 0, 0)) if link % 2 == 0 else ((1, 0, 0), tuple(-n for n in v))
        center = [a[i] + u[i] * length * (link + 0.5) / count for i in range(3)]
        sections = []
        for j in range(8):
            t = math.tau * j / 8
            sections.append([])
            for k in range(4):
                s = math.tau * k / 4
                sections[-1].append(tuple(center[i] + u[i] * (length / count * 0.54 + 0.020 * math.cos(s)) * math.cos(t)
                                          + b[i] * (0.071 + 0.020 * math.cos(s)) * math.sin(t)
                                          + c[i] * 0.020 * math.sin(s) for i in range(3)))
        for j in range(8):
            for k in range(4):
                nxt = sections[(j + 1) % 8]
                mesh.quad(sections[j][k], sections[j][(k + 1) % 4], nxt[(k + 1) % 4], nxt[k], shade(IRON, 1.34))


def drawbridge() -> Mesh:
    mesh = Mesh()
    plank_deck(mesh, 3.2, 4, 13, rng("bridge_draw"))
    for x in (-1.21, 0.0, 1.21):
        mesh.box(x, -0.36, 0, 0.25, 0.21, 4, TIMBER, bottom=True)
    for x in (-1.47, 1.47):
        mesh.box(x, -0.36, -1.79, 0.25, 2.47, 0.38, TIMBER, top=WOOD, bottom=True)
        for y in (0.36, 1.82):
            mesh.box(x, y, -1.78, 0.257, 0.105, 0.42, IRON, bottom=True)
        mesh.box(x, -0.005, 0.0, 0.13, 0.021, 4, IRON, top=shade(IRON, 1.35), bottom=True)
        mesh.box(x, -0.01, 1.53, 0.19, 0.078, 0.22, IRON, bottom=True)
        chain(mesh, x)
    for z in (-1.46, 1.46):
        mesh.box(0, -0.005, z, 2.8, 0.020, 0.105, IRON, bottom=True)
    return mesh


def ford() -> Mesh:
    """Brod z devíti velkých balvanů: nepravidelný obrys, oblé hrany, temena skoro v rovině, pata až pod dnem."""
    mesh, rnd = Mesh(), rng("ford_stones")
    rows = (((-1, -0.36), (-0.31, 0.3), (0.35, 1)), ((-1, -0.55), (-0.5, 0.17), (0.22, 1)), ((-1, -0.2), (-0.15, 0.5), (0.55, 1)))
    for lane in range(3):
        left, right = (-1.20, -0.43, 0.38)[lane], (-0.43, 0.38, 1.20)[lane]
        for row, (front, back) in enumerate(rows[lane]):
            cx, cz = (left + right) / 2, (front + back) / 2
            hx, hz = (right - left) / 2 * rnd.uniform(0.98, 1.06), (back - front) / 2 * rnd.uniform(0.98, 1.05)
            y = (-0.015, 0.0, -0.045)[lane] - (rnd.uniform(0.0, 0.012) if row == 1 else 0.0)
            sides, turn = 9, rnd.uniform(0, 0.6)
            rim = []
            for k in range(sides):                                  # zaoblený obdélník s mírně nestejnými rohy
                a = turn + k * math.tau / sides
                c, s = math.cos(a), math.sin(a)
                r = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2) * rnd.uniform(0.95, 1.0)
                rim.append((c * r, s * r))
            color = shade(SLATE["stone"], rnd.uniform(0.85, 1.06))
            rings = [[(cx + u * hx * k, yy, cz + v * hz * k) for u, v in rim]
                     for yy, k in ((-3.0, 0.86), (y - 0.3, 1.0), (y - 0.1, 0.98), (y - 0.03, 0.88), (y, 0.7))]
            for a, b, light in zip(rings, rings[1:], (0.66, 0.74, 0.84, 0.92)):
                loft(mesh, a, b, tone(color, light), tone(color, rnd.uniform(0.95, 1.03)))
    return mesh


def retaining_wall() -> Mesh:
    mesh, rnd = Mesh(), rng("retaining_wall")
    mesh.box(0, -5.0, 0, 1.89, 4.87, 0.55, STONE["base"], bottom=True)
    for sign in (-1, 1):
        masonry_face(mesh, (sign * 0.945, sign * 0.275), (-sign * 0.945, sign * 0.275),
                     -2.5, -0.13, 5, 4, rnd)
        masonry_face(mesh, (sign * 0.945, sign * 0.23), (sign * 0.945, -sign * 0.23),
                     -2.5, -0.13, 5, 1, rnd)
    for a, b in ((-1.0, -0.486), (-0.474, 0.074), (0.086, 0.474), (0.486, 1.0)):
        mesh.box((a + b) / 2, -0.15, 0, b - a, 0.15, 0.68,
                 STONE["stone"], top=shade(STONE["top"], rnd.uniform(0.91, 1.0)), bottom=True)
    return mesh


def jetty() -> Mesh:
    """Dva metry mola pro člověka, který z něj nastupuje do lodi: prkna napříč na dvou trámech."""
    mesh, rnd = Mesh(), rng("jetty")
    count = 8
    for i in range(count):
        z = -1 + (i + 0.5) * 2 / count
        long = 1.8 - rnd.uniform(0.0, 0.09)
        color = shade(WOOD, rnd.uniform(0.86, 1.12))
        mesh.box(rnd.uniform(-0.02, 0.02), -0.06, z, long, 0.06, 2 / count - 0.022, color, top=shade(color, 1.12), bottom=True)
        for x in (-0.6, 0.6):                               # hlavičky hřebů
            mesh.box(x, 0.0, z, 0.028, 0.006, 0.028, IRON)
    for x in (-0.6, 0.6):
        mesh.box(x, -0.23, 0, 0.13, 0.17, 2, WOOD_DARK, bottom=True)
    return mesh


def jetty_pier() -> Mesh:
    """Dvojice kůlů zaražených do dna, příčný práh pod trámy a vzpěry. Kůly přečnívají, dá se k nim uvázat loď."""
    mesh = Mesh()
    for x, top in ((-0.8, 0.40), (0.8, 0.46)):
        mesh.rod((x, -6, 0), (x, top, 0), 0.115, WOOD_DARK, sides=8, r_end=0.10)
        mesh.cylinder(x, top - 0.005, 0, 0.108, 0.03, shade(WOOD, 1.1), sides=8)
        for k in range(3):                                  # ovinuté lano
            mesh.tube(x, top - 0.17 + k * 0.034, 0, 0.128, 0.032, 0.03, shade(ROPE, 1.0 - 0.07 * (k % 2)), sides=8)
    mesh.box(0, -0.38, 0, 1.78, 0.15, 0.15, TIMBER, bottom=True)
    for sign in (-1, 1):
        mesh.beam((sign * 0.78, -1.15, 0.0), (sign * 0.2, -0.33, 0.0), 0.09, WOOD_DARK)
    return mesh


def mooring_post() -> Mesh:
    """Kůl na břehu pro lano lodi."""
    mesh = Mesh()
    mesh.rod((0, -1.3, 0), (0.03, 0.72, 0), 0.085, WOOD_DARK, sides=7, r_end=0.07)
    for k in range(3):
        mesh.tube(0.02, 0.48 + k * 0.034, 0, 0.1, 0.032, 0.028, shade(ROPE, 1.0 - 0.07 * (k % 2)), sides=8)
    return mesh


def build_all() -> list[str]:
    models = {
        "bridge_log": log_bridge(),
        "bridge_plank": timber_bridge(1.4, 3, PLANK_BEAM_BOTTOM, (-0.62,), 11, "bridge_plank"),
        "bridge_plank_pier": timber_pier(light=True),
        "bridge_wood": timber_bridge(WOOD_WIDTH, 4, BEAM_BOTTOM, (-1.42, 1.42), 14, "bridge_wood"),
        "bridge_wood_pier": timber_pier(light=False),
        "bridge_wood_end": timber_end(),
        "bridge_stone": stone_bridge(),
        "bridge_stone_pier": stone_pier(),
        "bridge_stone_end": stone_end(),
        "bridge_draw": drawbridge(),
        "ford_stones": ford(),
        "retaining_wall": retaining_wall(),
        "jetty": jetty(),
        "jetty_pier": jetty_pier(),
        "mooring_post": mooring_post(),
    }
    for name, mesh in models.items():
        write_glb(out(f"models/{name}.glb"), mesh, ground=name in ("retaining_wall", "mooring_post"))
    return [f"models/{name}.glb" for name in models]


if __name__ == "__main__":
    build_all()

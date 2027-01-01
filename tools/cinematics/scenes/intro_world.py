"""Svět CodeMage – úvodní film (nová hra). Jeden nepřerušený let od kapky rosy ve vesnici až k logu nad mraky.

Všechno jsou skutečná místa ze hry a leží na jedné mapě světa (scenes/_krajina.py): Vesnice Proměnných, řeka
s kamenným mostem, krajina na sever, jižní předměstí a Město Podmínek s náměstím. Kamera se mezi nimi nestříhá.

Scénář (časy viz T = route.at):

1. KAPKA NA LISTU. Makro na břehu řeky, v kapce se obráceně zrcadlí vesnice. Kapka spadne do vody a kamera se odrazí
   vzhůru.
2. VESNICE. Přes hradbu dolů na náměstí: stařešina ukazuje malému učedníkovi obelisk, obchodník smlouvá, nosič nese
   bednu, děti běží k bráně. Kamera proletí východní branou.
3. KRAJINA. Nad lesem k řece, těsně nad hladinou pod obloukem mostu a pak s řekou na sever, lesy, pole, hory, hrad
   v dálce. Za posledním ohybem se otevře pohled na město.
4. HLAVNÍ ULICE. Nad střechami předměstí a jižní bránou, pak klidně dolů do jediné rovné ulice, která vede až na náměstí
   (žádné kličkování: bylo dlouhé a rychlé). Lidé tu metou, nosí, čtou a smlouvají. Slunce zapadá a v oknech se rozsvěcí.
5. SVĚTLA HASNOU. Kamera stoupá spirálou nad náměstí. Okna od středu města zhasínají a jejich světla stoupají
   s kamerou k nebi, lidé se za nimi dívají.
6. LOGO. Kamera prolétne mraky; nad nimi svítí poslední slunce a z uletělých světel se skládá zlatý nápis CodeMage.
"""
from __future__ import annotations

import math
import os

import bpy
import numpy as np
from mathutils import Euler, Matrix

from film import fx, kit
from film.timeline import clamp, key, noise, ramp, rand

from scenes import _krajina as kraj, _svet as svet
from scenes._lide import Crowd
from scenes._logo import Clouds, Cubes, Logo

META = {
    "id": "intro_world", "duration": 137.5, "order": 10,
    "title": {"cs": "Svět CodeMage", "en": "The World of CodeMage"},
    "trigger": "new_game",
    "locations": [("village", 20, 27, 120), ("village", 75, -175, 135), ("village", 0, -330, 135),
                  ("village", 110, -520, 135), ("city", 85, 195, 95)],
    "captions": [
        (1.2, 5.0, "Svět CodeMage je psaný Jazykem Stvoření.", "The world of CodeMage is written in the Language of Creation."),
        (18.6, 22.8, "Kouzla v něm drží domy, mosty i každé světlo.", "Its spells hold up the houses, the bridges and every light."),
        (52.0, 56.4, "Kdo zná Jazyk, umí svět měnit.", "Those who know the Language can change the world."),
        (106.8, 111.2, "Teď ale světla jedno po druhém hasnou.", "But now the lights are going out, one by one."),
        (125.0, 128.8, "Svět potřebuje nového mága.", "The world needs a new mage."),
    ],
    "music": ("realm.ogg", 0.45),
}

V = kit.Vector

#: kde roste list s kapkou (jižní břeh řeky severně od vesnice) a kam se dívá: do vesnice
LEAF_AT = V((34.2, 10.2))
TOWN_LOOK = V((22.5, -9.5, 52.4))
#: hladina řeky leží o kousek níž než výška vodního políčka v mapě
WATER_SINK = 0.35
RELEASE = 4.45                    # kapka se utrhne
LEAF_LEN = 0.17
LEAF_END = 6.3                    # list už je mimo obraz

#: Trasa kamery: (x, y, výška nad zemí, rychlost, {kam se dívat, jméno místa}).
POINTS = [
    (34.55, 10.7, 0.05, 0.6, {"look": (34.0, 4.0, 1.2)}),
    (34.6, 11.8, 1.0, 1.6, {"look": (32.0, -1.0, 3.0)}),
    (34.4, 12.3, 3.0, 2.3, {"look": (30.5, -3.0, 3.4)}),
    (33.6, 11.0, 5.8, 2.9, {"look": (27.5, -6.0, 2.6)}),
    (31.6, 7.2, 8.6, 3.6, {"look": (24.0, -10.0, 1.4)}),
    (28.2, 3.0, 9.3, 3.9, {"look": (21.5, -13.0, 1.0)}),
    (25.0, 0.4, 8.4, 3.8, {"look": (21.0, -14, 0.8), "name": "hradba"}),
    (22.2, -2.6, 6.4, 3.5, {"look": (20.5, -14.6, 0.9)}),
    (21.1, -7.2, 2.9, 2.8, {"look": (20.2, -15.0, 0.9), "name": "ulice"}),
    (21.4, -11.2, 1.55, 2.0, {"look": (20.8, -16.5, 0.95), "name": "namesti"}),
    (22.4, -14.2, 1.45, 1.9, {"look": (26.0, -17.4, 1.0)}),
    (24.6, -16.2, 1.45, 2.3),
    (28.2, -16.55, 1.35, 3.0),
    (31.5, -16.5, 1.35, 3.6, {"name": "brana"}),
    (36.0, -16.4, 2.0, 4.4),
    (41.0, -13.4, 4.6, 5.6),
    (47.0, -4.0, 8.0, 7.0),
    (52.0, 12.0, 11.5, 8.2),
    (54.0, 28.0, 11.0, 8.4, {"look": (62.0, 71.0, 0.5)}),
    (55.6, 42.0, 5.6, 7.6, {"look": (63.0, 74.0, 0.5)}),
    (58.2, 53.0, 1.2, 6.6, {"look": (64.0, 74.0, 0.3)}),
    (60.3, 60.8, 0.14, 6.0),
    (63.1, 71.2, 0.05, 6.0, {"name": "most"}),
    (65.4, 80.5, 0.3, 6.6),
    (64.5, 92.0, 2.6, 8.0),
    (60.0, 106.0, 8.0, 10.5),
    (57.0, 126.0, 16.0, 13.5),
    (60.0, 154.0, 24.0, 16.0),
    (66.0, 192.0, 29.0, 21.5),
    (64.0, 232.0, 30.0, 23.5),
    (50.0, 270.0, 28.0, 24.0),
    (33.0, 304.0, 25.0, 24.0),
    (26.0, 336.0, 22.0, 23.5, {"name": "reka"}),
    (32.0, 372.0, 21.0, 23.5),
    (50.0, 406.0, 24.0, 23.5, {"look": (92, 540, 0)}),
    (74.0, 440.0, 29.0, 23.0, {"look": (100, 590, 0)}),
    (96.0, 478.0, 33.0, 21.5, {"look": (102, 650, 0)}),
    (107.0, 520.0, 32.0, 18.5, {"look": (102, 700, 0), "name": "vyhled"}),
    (108.0, 566.0, 27.0, 14.5, {"look": (102, 715, 0)}),
    (105.5, 606.0, 21.0, 11.5, {"look": (102, 725, 0)}),
    (103.6, 640.0, 16.5, 8.8, {"look": (102.4, 728, 1.0), "name": "mestska_hradba"}),
    (102.7, 664.0, 13.6, 6.8, {"look": (102.4, 730, 1.5), "name": "trh"}),
    (102.5, 682.0, 11.2, 5.2, {"look": (102.4, 732, 1.8), "name": "severni_brana"}),
    (102.5, 694.0, 8.9, 4.0, {"look": (102.4, 734, 2.0), "name": "jizni_brana"}),       # nad branou, dál rovnou hlavní ulicí
    (102.5, 702.0, 5.4, 3.2, {"look": (102.4, 736, 2.0)}),
    (102.5, 708.5, 2.7, 2.5, {"look": (102.4, 738, 1.8)}),
    (102.5, 713.5, 1.7, 2.1, {"look": (102.4, 740, 1.7), "name": "zatacka"}),
    (102.4, 718.5, 1.6, 2.1, {"look": (102.5, 741, 1.7)}),
    (102.3, 723.5, 1.6, 2.1, {"look": (102.5, 741, 1.7)}),
    (101.6, 727.8, 1.8, 2.0, {"look": (102.6, 738.5, 1.5), "name": "plaza"}),
    (99.4, 730.6, 2.7, 1.9, {"look": (102.7, 737.4, 1.4)}),
    (97.2, 733.4, 4.4, 2.1, {"look": (102.9, 738.0, 1.6)}),
    (97.2, 737.0, 5.7, 1.9, {"look": (102.0, 744.3, 4.4)}),
    (99.6, 739.0, 5.2, 1.5, {"look": (102.1, 744.3, 4.6), "name": "okna"}),        # okna radnice zblízka: tady začne zhasínání
    (101.4, 739.2, 4.9, 0.62, {"look": (102.1, 744.3, 4.75)}),
    (102.8, 738.8, 5.2, 0.75, {"look": (102.2, 744.3, 5.4)}),
    (103.6, 736.6, 7.4, 2.4, {"look": (102.3, 744.8, 7.6)}),
    (103.4, 730.6, 12.4, 4.6, {"look": (102.4, 744.0, 7.0)}),
    (102.8, 722.0, 18.0, 5.0, {"look": (102.5, 743.0, 2.0)}),
    (103.4, 714.6, 22.4, 4.6, {"look": (102.4, 744.0, 0.0), "name": "stoupani"}),
    (107.0, 709.0, 27.0, 4.2, {"look": (102.2, 750.0, 0.0)}),
    (112.0, 705.0, 34.0, 4.4, {"look": (102.0, 758.0, 2.0)}),
    (112.4, 703.6, 42.0, 5.4, {"look": (102.4, 763.0, 12.0)}),
    (109.0, 705.0, 52.0, 7.6, {"look": (103.0, 764.0, 40.0)}),
    (105.0, 706.0, 63.0, 10.0, {"look": (103.0, 755.0, 68.0), "name": "mraky"}),
    (100.0, 705.0, 75.0, 9.5, {"look": (103.0, 746.0, 84.0)}),
    (96.6, 704.5, 84.0, 5.4, {"look": (103.0, 742.0, 90.5)}),
    (97.6, 704.6, 87.6, 1.7, {"look": (103.0, 742.0, 91.6), "name": "logo"}),
    (100.6, 706.0, 89.0, 0.75, {"look": (103.0, 742.0, 91.6)}),
    (103.4, 708.0, 89.6, 0.55, {"look": (103.0, 742.0, 91.6)}),
    (104.4, 708.6, 89.8, 0.4, {"look": (103.0, 742.0, 91.6)}),
]
route = kraj.Route(POINTS, 5.0)
T = route.at
END = META["duration"]

PIECES = [
    kraj.Piece("village", (20, 27), 120, 0.0, T["reka"] - 3),
    kraj.Piece("village", (75, -175), 135, T["brana"], T["reka"] + 3),
    kraj.Piece("village", (0, -330), 135, T["most"] + 3, T["vyhled"] + 2),
    kraj.Piece("village", (110, -520), 135, T["reka"] - 2, T["trh"] + 3),
    kraj.Piece("city", (85, 195), 95, T["reka"] + 1, 999.0, kraj.CITY),
]
#: Náměstí Města Podmínek: odsud se šíří zhasínání a sem pod mraky míří uletělá světla.
SQUARE = V((102.5, 736.5))
LOGO_AT = V((103.0, 742.0, 73.5 + 92.0))
CLOUD_LOW = 73.5 + 62.0
HALL = V((102.2, 744.3))          # průčelí radnice, odkud zhasínání začne
DARK = T["okna"] + 0.9            # první okno zhasne
#: Vlna zhasínání: (čas, jak daleko od radnice už je tma v metrech). Zblízka okno po okně, pak se rozeběhne městem.
WAVE = np.array([(DARK, 0.0), (DARK + 3.4, 11.0), (DARK + 7.4, 16.0), (DARK + 9.8, 25.0), (DARK + 12.4, 43.0),
                 (DARK + 15.4, 78.0), (DARK + 20.0, 150.0)])
BUILD = T["mraky"] + 2.3          # první kostka loga dosedne


# ---- list a kapka --------------------------------------------------------------------------------------
def leaf_mesh(length: float = LEAF_LEN, width: float = 0.075):
    """List z plošek s pixelovou kresbou: žilka, žilky do stran, tmavší okraj. Osa listu je +X."""
    nu, nv = 26, 10
    verts, faces, colors = [], [], []
    for i in range(nu + 1):
        u = i / nu
        half = width / 2 * math.sin(math.pi * min(1.0, u * 1.08)) ** 0.75 * (1 - 0.25 * u) + 0.0005
        for j in range(nv + 1):
            v = j / nv * 2 - 1
            z = 0.012 * abs(v) ** 1.3 - 0.02 * u * u
            verts.append((u * length, v * half, z))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            faces.append((a, a + nv + 1, a + nv + 2, a + 1))
            v = (j + 0.5) / nv * 2 - 1
            u = (i + 0.5) / nu
            vein = abs(abs(v) - (u * 1.6 % 0.4) * 1.2) < 0.12 and abs(v) > 0.15
            if abs(v) < 0.12:
                name = "glow"
            elif abs(v) > 0.82:
                name = "moss"
            elif vein:
                name = "lime"
            else:
                name = "leaf" if (i + j) % 7 else "lime"
            colors.append(kit.col(name))
    mesh = bpy.data.meshes.new("leaf")
    mesh.from_pydata(verts, [], faces)
    layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    layer.data.foreach_set("color", np.repeat(np.array(colors, dtype=np.float32), 4, axis=0).ravel())
    return mesh


def drop_material(image) -> bpy.types.Material:
    """Kapka jako čočka: obraz městečka převrácený a u okraje stažený, tmavší lem, světlý spodek."""
    mat = kit._new_material("FilmDrop")
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    coord = nodes.new("ShaderNodeTexCoord")
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Normal"], split.inputs[0])

    def axis(socket, gain):
        m = nodes.new("ShaderNodeMath")
        m.operation = "MULTIPLY_ADD"
        m.inputs[1].default_value = gain
        m.inputs[2].default_value = 0.5
        links.new(socket, m.inputs[0])
        return m.outputs[0]

    uv = nodes.new("ShaderNodeCombineXYZ")
    links.new(axis(split.outputs["X"], -0.47), uv.inputs[0])
    links.new(axis(split.outputs["Z"], -0.5), uv.inputs[1])
    tex = nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation, tex.extension = image, "Linear", "EXTEND"
    links.new(uv.outputs[0], tex.inputs["Vector"])
    facing = nodes.new("ShaderNodeLayerWeight")
    facing.inputs["Blend"].default_value = 0.35
    rim = nodes.new("ShaderNodeMix")
    rim.data_type = "RGBA"
    links.new(facing.outputs["Facing"], rim.inputs["Factor"])
    links.new(tex.outputs["Color"], rim.inputs["A"])
    rim.inputs["B"].default_value = kit.col("forest")
    lift = nodes.new("ShaderNodeMath")
    lift.operation = "MULTIPLY"
    lift.inputs[1].default_value = -1.0
    links.new(split.outputs["Z"], lift.inputs[0])
    caustic = nodes.new("ShaderNodeMapRange")
    caustic.inputs["From Min"].default_value, caustic.inputs["From Max"].default_value = 0.55, 0.95
    caustic.inputs["To Min"].default_value, caustic.inputs["To Max"].default_value = 0.0, 0.55
    links.new(lift.outputs[0], caustic.inputs["Value"])
    bright = nodes.new("ShaderNodeMix")
    bright.data_type, bright.blend_type = "RGBA", "ADD"
    links.new(caustic.outputs["Result"], bright.inputs["Factor"])
    links.new(rim.outputs["Result"], bright.inputs["A"])
    bright.inputs["B"].default_value = kit.col("cream")
    kit._finish(mat, bright.outputs["Result"])
    return mat


def sphere_mesh(radius: float, rings: int = 14, segments: int = 22):
    verts, faces = [], []
    for i in range(rings + 1):
        a = math.pi * i / rings
        for j in range(segments):
            b = math.tau * j / segments
            verts.append((math.sin(a) * math.cos(b) * radius, math.sin(a) * math.sin(b) * radius, math.cos(a) * radius))
    for i in range(rings):
        for j in range(segments):
            a, b = i * segments + j, i * segments + (j + 1) % segments
            faces.append((a, a + segments, b + segments, b))
    mesh = bpy.data.meshes.new("drop")
    mesh.from_pydata(verts, [], faces)
    for poly in mesh.polygons:
        poly.use_smooth = True
    return mesh


# ---- lidé --------------------------------------------------------------------------------------------------
def people(st) -> Crowd:
    """Lidé stojí na místě od začátku (vesnice), nebo od chvíle, kdy je město ještě daleko: nikdo se nesmí objevit před kamerou."""
    c = Crowd(st)
    # ---- vesnice ----
    a, b = 0.0, T["brana"] + 1.5
    n = T["namesti"]
    elder = c.add("npc_elder", a, b, (19.3, -14.9), 20, seed=4)
    kid = c.add("child", a, b, (20.35, -14.35), 200, seed=8)
    elder.do(a, "watch", kid).do(n - 3.6, "talk", length=2.6).do(n - 0.7, "point", V((24.5, -14.5, 52.6)), length=2.6)
    kid.do(a, "watch", elder).do(n - 3.2, "listen", elder, length=2.4).do(n - 0.2, "watch", V((24.5, -14.5, 52.4)))
    kid.do(n + 0.1, "turn_to", -8).do(n + 0.7, "cheer")
    c.talk(a, b, ("npc_merchant", (17.4, -13.3)), ("npc_villager", (17.9, -12.1)))
    c.add("town_porter", a, b, (22.9, -20.6), 95).carry("crate").walk(n - 4.4, [(23.0, -18.6), (22.0, -17.6), (18.0, -17.3)])
    c.add("npc_guard", a, T["brana"] + 1, (30.2, -15.35), 200, seed=13).do(T["brana"] - 2.2, "nod")
    for k, (y, lag) in enumerate(((-17.15, 0.0), (-15.95, 0.55))):
        t0 = T["brana"] - 5.6 + lag
        runner = c.child(k, a, T["brana"] + 5, (27.6 - k * 0.8, y - 0.1), 0)
        runner.walk(t0, [(30.2, -16.6 + 0.1 * k), (32.8, -16.55 + 0.1 * k), (34.4, -17.4), (36.6 + k * 0.9, -19.7 + 0.5 * k)], 1.5, run=True)
        runner.do(T["brana"] + 0.3 + lag, "wave", length=2.0)
    # ---- předměstí a cesta k bráně, shora ----
    far = T["reka"] + 1                                                 # zároveň s městem; odtud jsou lidé menší než pár bodů
    a, b, m = far, T["severni_brana"] + 1, T["mestska_hradba"]
    c.talk(a, b, ("vendor_armorer", (103.6, 659.2)), ("town_noble", (104.6, 660.0)))
    c.add("town_porter", a, b, (99.9, 652.0), 90, seed=31).carry("crate", 0.42).walk(m - 4.0, [(99.9, 660.5), (103.0, 662.0)], 0.95)
    c.add("town_man", a, b, (108.0, 660.4), 180, seed=36).walk(m - 3.5, [(105.7, 660.6)], 0.9)
    c.add("npc_knight", a, b + 4, (98.5, 689.0), 0, seed=42).walk(b - 3, [(101.0, 689.2)], 0.9)
    # ---- hlavní ulice: rovně od brány k radnici; prostředkem letí kamera, lidé jdou po krajích ----
    a, b = far, T["plaza"] + 1
    g, z = T["jizni_brana"], T["zatacka"]
    for x, face in ((101.45, -60), (103.75, -120)):
        c.add("npc_guard", a, g + 4, (x, 695.2), 90, seed=int(x)).do(g - 1.0, "turn_to", face)
    c.add("town_sailor", a, b, (103.55, 700.5), 90, seed=53).carry("barrel", 0.42).walk(g - 1.0, [(103.55, 709.7)], 0.95)
    c.add("town_noble", a, b, (101.45, 710.8), -90, seed=51).walk(g + 0.5, [(101.4, 705.6), (98.0, 705.2)], 0.8)
    c.talk(a, b, ("vendor_alchemist", (103.75, 711.0)), ("town_maid", (104.7, 711.8)))
    c.add("town_old", a, b, (101.3, 712.0), 0, seed=54).read()
    c.add("town_maid", a, b, (101.3, 717.4), 60, seed=66).sweep()
    for k in range(3):                                                  # děti skotačí na křižovatce
        ang = k * math.tau / 3
        hop = c.child(k, a, b, (105.4 + 0.75 * math.cos(ang), 718.0 + 0.6 * math.sin(ang)), math.degrees(ang) + 180)
        for r in range(4):
            hop.do(z - 4.0 + r * 2.4 + k * 0.4, ("cheer", "laugh", "wave", "cheer")[(r + k) % 4])
    c.talk(a, b, ("npc_baker", (103.75, 723.4)), ("town_woman", (103.8, 724.6)))
    c.add("town_farmer", a, b, (101.15, 726.6), -90, seed=41).carry("barrel", 0.46).walk(z + 0.5, [(101.15, 716.0)], 0.75)
    # ---- náměstí ----
    a, b, p = far, T["mraky"] + 1, T["plaza"]
    look = DARK + 1.0
    crowd = [c.add("vendor_jewels", a, b, (107.3, 735.6), -90, seed=71), c.add("town_noble", a, b, (106.4, 733.0), 75, seed=72),
             c.add("vendor_armorer", a, b, (100.4, 734.7), -80, seed=73), c.add("town_scholar", a, b, (99.4, 738.6), -40, seed=74).read(),
             c.add("town_lady", a, b, (104.8, 739.6), 200, seed=75), c.add("npc_monk", a, b, (103.4, 740.3), -20, seed=76),
             c.add("npc_baker", a, b, (96.0, 737.0), -30, seed=77), c.add("town_man", a, b, (97.2, 736.4), 150, seed=78),
             c.add("vendor_wands", a, b, (98.7, 731.6), 60, seed=79)]
    for i, one in enumerate(crowd):
        if i % 2 == 0 and i + 1 < len(crowd):
            other = crowd[i + 1]
            one.do(a, "watch", other)
            for r in range(4):
                one.do(p - 3 + r * 4.6 + i * 0.3, "talk", length=2.4)
                other.do(p - 0.4 + r * 4.6 + i * 0.3, "nod")
    c.add("npc_guard", a, b, (101.2, 742.4), -90, seed=81)
    c.add("npc_guard", a, b, (104.6, 742.4), -90, seed=82)
    crowd.append(c.add("town_porter", a, b, (110.2, 736.4), 200, seed=83).carry("crate", 0.42).walk(p - 3.5, [(107.6, 732.0), (102.6, 731.0), (97.0, 730.2)], 0.9))
    crowd.append(c.add("npc_messenger", a, b, (94.0, 741.2), -60, seed=84).walk(p + 1.0, [(97.8, 739.6), (100.2, 741.4), (108.0, 741.2), (111.0, 733.0)], 2.2, run=True))
    ring = [(SQUARE.x + 0.1 + 1.9 * math.cos(q), SQUARE.y + 1.9 * math.sin(q)) for q in [math.radians(-70 + 24 * i) for i in range(34)]]
    for k in range(2):                                                  # honička kolem kašny
        crowd.append(c.child(k * 3, a, b, ring[3 - 3 * k], 20).walk(p - 3.4, ring[4 - 3 * k:len(ring) - 3 * k], 1.38, run=True))
    for i, one in enumerate(crowd):                                     # všichni se dívají za uletělými světly
        up = V((SQUARE.x + (rand(i, 7) - 0.5) * 6, SQUARE.y + (rand(i, 8) - 0.5) * 6, 88.0))
        one.do(look + rand(i, 9) * 1.4, "watch", up)
        if i % 3 == 0:
            one.do(look + 0.5 + rand(i, 9), "gasp")
    return c


# ---- stavba ---------------------------------------------------------------------------------------------
def build(st: kit.Stage) -> None:
    st.land = kraj.Land(st, PIECES, tuple(HALL))
    st.water_z = kraj.ground(LEAF_AT.x, LEAF_AT.y) - WATER_SINK
    st.leaf_base = V((LEAF_AT.x, LEAF_AT.y, st.water_z + 1.25))
    st.view = (TOWN_LOOK - st.leaf_base).normalized()
    # list na větvičce keře, který se sklání nad vodu
    st.leaf = st.add("leaf", leaf_mesh(), st.toon)
    st.twig = st.box((0.010, 0.010, 0.5), (0, 0, 0), "bark")
    st.drop_radius = 0.0125
    st.drop = st.add("drop", sphere_mesh(st.drop_radius), drop_material(mirror(st)), shadow=False)
    st.spark = fx.Glow(st, (0, 0, 0), "white", 0.004, 0.0)
    st.spark2 = fx.Glow(st, (0, 0, 0), "cream", 0.0025, 0.0)
    st.splash = fx.Particles(st, 160, additive=True, gravity=-9.0, drag=0.4)
    st.ripples = svet.Ripples(st, tag="a")
    st.pollen = svet.Motes(st, 60, st.leaf_base + V((0, 0, 0.05)), (1.2, 1.2, 0.6), ("cream", "peach", "yellow"),
                           size=0.0035, seed=3)
    st.release_at = drop_on_leaf(st, RELEASE)[0]
    st.splash_t = RELEASE + math.sqrt(max(0.01, st.release_at.z - st.water_z) / 4.9)
    st.splashed = False
    st.crowd = people(st)
    st.birds = svet.Birds(st, 11)
    st.stars = svet.Stars(st, (103, 700, 120))
    # mraky na obloze celé cesty a souvislá peřina nad městem
    sky = []
    for i in range(95):
        x, y = -230 + 620 * rand(i, 201), 60 + 960 * rand(i, 202)
        if (V((x, y)) - V((103, 735))).length < 150:
            continue
        sky.append((x, y, 142 + 46 * rand(i, 203), 20 + 24 * rand(i, 204), 0.0, T["mraky"]))
    k = 0
    hole = V((103.0 - 0.9 * T["mraky"], 706.0 - 0.25 * T["mraky"]))         # průhled, kterým kamera proletí (mraky plynou po větru)
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, y = 103 + (i + (rand(k, 211) - 0.5) * 0.9) * 19, 735 + (j + (rand(k, 212) - 0.5) * 0.9) * 15
            far = (V((x, y)) - V((103, 720))).length
            k += 1
            if far < 290 and (V((x, y)) - hole).length > 33:
                sky.append((x, y, CLOUD_LOW - 2 + 7 * rand(k, 213) + 0.012 * max(0.0, far - 60), 21 + 12 * rand(k, 214), T["stoupani"] + 1.0, 9999.0))
    st.clouds = Clouds(st, sky)
    st.logo = Logo(st, LOGO_AT)
    order = st.logo.home[:, 0] / st.logo.width + 0.5
    st.arrive = (BUILD + 3.4 * order + np.array([0.7 * rand(i, 221) for i in range(st.logo.count)])).astype(np.float32)
    st.takeoff = None
    st.lost = Cubes(st, 1700)


def mirror(st) -> bpy.types.Image:
    """Odraz v kapce: obraz vesnice z místa listu, vykreslený předem a nalepený do kapky jako čočka."""
    if st.wanted is not None and not any(n < LEAF_END * st.fps for n in st.wanted):
        return bpy.data.images.new("no_mirror", 4, 4)
    piece = PIECES[0]
    piece.build(st, st.land)
    daylight(st, 0.0)
    st.camera(st.leaf_base + V((0, 0, 5.5)), V((17.0, -15.0, 51.5)), fov=62)
    st.focus(None)
    st.tick(0.0)
    render = st.scene.render
    size = (render.resolution_x, render.resolution_y)
    render.resolution_x = render.resolution_y = 640
    path = kit.WORK / f"intro_drop_{os.getpid()}.png"
    st.render(path)
    render.resolution_x, render.resolution_y = size
    image = bpy.data.images.load(str(path))
    image.pack()
    try:
        path.unlink()
    except OSError:
        pass
    return image


# ---- světlo -----------------------------------------------------------------------------------------------
def moods() -> list:
    """Denní doba během letu: (čas, výška slunce, barva, síla, stín, obzor, střed, vršek oblohy, mlha, zabarvení)."""
    m = kit.mix
    return [
        (0.0, 27.0, m("cream", "peach", 0.7), 1.15, (0.31, 0.30, 0.46), m("cream", "peach", 0.7), m("sky", "ice", 0.45), "denim",
         m("ice", "peach", 0.65), (1.0, 0.98, 0.93)),
        (T["most"], 33.0, m("cream", "peach", 0.35), 1.2, (0.30, 0.31, 0.47), m("cream", "peach", 0.4), m("sky", "ice", 0.45), "denim",
         m("ice", "peach", 0.5), (1.0, 0.99, 0.96)),
        (T["vyhled"], 28.0, m("cream", "peach", 0.6), 1.2, (0.31, 0.30, 0.47), m("cream", "peach", 0.65), m("sky", "ice", 0.4), "denim",
         m("ice", "peach", 0.6), (1.0, 0.98, 0.94)),
        (T["severni_brana"], 25.0, m("cream", "peach", 0.9), 1.2, (0.34, 0.31, 0.47), m("cream", "peach", 0.9), m("sky", "peach", 0.4), "denim",
         m("mist", "peach", 0.7), (1.0, 0.97, 0.92)),
        (T["zatacka"], 21.0, m("peach", "orange", 0.22), 1.25, (0.37, 0.31, 0.45), m("peach", "salmon", 0.35), m("sky", "peach", 0.5), "denim",
         m("mist", "peach", 0.8), (1.0, 0.95, 0.90)),
        (T["plaza"], 17.0, m("peach", "orange", 0.42), 1.3, (0.37, 0.30, 0.42), m("peach", "orange", 0.35), m("dusk", "peach", 0.55),
         m("denim", "navy", 0.3), m("peach", "salmon", 0.4), (1.0, 0.94, 0.90)),
        (T["okna"] - 3.0, 10.0, m("peach", "orange", 0.8), 0.95, (0.28, 0.23, 0.39), m("salmon", "orange", 0.4), m("dusk", "salmon", 0.35),
         m("denim", "navy", 0.6), m("dusk", "salmon", 0.5), (0.98, 0.92, 0.95)),
        (T["okna"] + 1.6, 4.0, m("salmon", "orange", 0.4), 0.42, (0.17, 0.16, 0.33), m("salmon", "dusk", 0.35), m("dusk", "navy", 0.35), "navy",
         m("dusk", "navy", 0.35), (0.92, 0.90, 1.0)),
        (T["mraky"] - 1.2, -3.0, "salmon", 0.2, (0.16, 0.16, 0.33), m("salmon", "dusk", 0.5), m("dusk", "navy", 0.5), "abyss",
         m("dusk", "navy", 0.5), (0.86, 0.88, 1.0)),
        (T["mraky"], -3.0, "salmon", 0.2, (0.16, 0.16, 0.33), m("salmon", "dusk", 0.5), m("dusk", "navy", 0.5), "abyss",
         m("dusk", "navy", 0.5), (0.86, 0.88, 1.0)),
        (T["mraky"] + 0.7, 7.0, m("peach", "orange", 0.45), 1.15, (0.30, 0.24, 0.46), m("peach", "orange", 0.3), m("salmon", "violet", 0.5),
         m("navy", "violet", 0.25), m("peach", "salmon", 0.5), (1.0, 0.95, 0.96)),
    ]


MOODS = moods()


def daylight(st, t: float) -> None:
    """Slunce, obloha a mlha pro čas filmu: mezi klíči se plynule mění."""
    after = next((k for k, mood in enumerate(MOODS) if mood[0] > t), len(MOODS) - 1)
    a, b = MOODS[max(0, after - 1)], MOODS[after]
    w = clamp((t - a[0]) / max(1e-6, b[0] - a[0])) if b[0] > a[0] else 1.0
    w = w * w * (3 - 2 * w)
    color = lambda k: kit.mix(a[k], b[k], w)
    st.sun(-162.0, a[1] + (b[1] - a[1]) * w, color(2), a[3] + (b[3] - a[3]) * w, color(4))
    st.rimlight(-162.0, 22.0, "amber", 0.18)
    st.sky(color(5), color(7), color(6))
    st.fog(0.72, 90.0, 620.0, color(8))
    st.contrast(0.010, 0.86)
    st.grade(color(9))


# ---- děj po částech ------------------------------------------------------------------------------------------
def drop_on_leaf(st, t: float):
    """Matice listu a poloha kapky na něm v čase t (bez zápisu do scény)."""
    slide = ramp(t, 3.0, 4.35, "in")
    after = max(0.0, t - RELEASE)
    spring = 14 * slide if t < RELEASE else 14 * math.exp(-after * 4.0) * math.cos(after * 16)
    droop = 8 + spring + noise(t * 0.8, 5) * 2.5 + noise(t * 2.3, 6) * 0.8
    yaw = math.degrees(math.atan2(st.view.y, st.view.x)) + 90 + 22 + noise(t * 0.6, 7) * 3
    rot = Euler((0, math.radians(droop), math.radians(yaw)))
    matrix = Matrix.Translation(st.leaf_base) @ rot.to_matrix().to_4x4()
    u = 0.875 + 0.075 * slide
    z = 0.012 * 0.0 - 0.02 * u * u + st.drop_radius * 0.72
    return matrix @ V((u * LEAF_LEN, 0, z)), matrix, rot, slide


def drop_shot(st, t: float):
    """List, kapka a její pád. Vrací kameru makra (poloha, cíl, zorný úhel)."""
    drop_at, matrix, rot, slide = drop_on_leaf(st, t)
    st.leaf.location, st.leaf.rotation_euler = st.leaf_base, rot
    st.twig.location = st.leaf_base
    st.twig.rotation_euler = (math.radians(-62), 0, rot.z + math.pi * 0.55)
    r, hold = st.drop_radius, st.release_at
    if t >= RELEASE:
        fall = t - RELEASE
        drop_at = hold + V((0, 0, -4.9 * fall * fall))
    impact = V((hold.x, hold.y, st.water_z))
    splashed = t >= st.splash_t
    stretch = 1.0 + 0.35 * ramp(t, 4.0, RELEASE) + 0.05 * math.sin(t * 17) * (1 - slide)
    if t >= RELEASE:
        stretch = 1.12 + 0.08 * math.sin((t - RELEASE) * 40)
    st.drop.hide_render = splashed
    st.drop.location = drop_at
    # kamera: makro na kapku, nájezd a oblouk; při pádu se skloní za kapkou a sjede k hladině
    right = st.view.cross(V((0, 0, 1))).normalized()
    orbit = key(min(t, RELEASE), [(0.0, 0.45), (4.2, 0.1)])
    dist = key(min(t, RELEASE), [(0.0, 0.14), (4.2, 0.095)])
    dist += (0.6 - dist) * ramp(t, RELEASE - 0.22, RELEASE + 0.3, "inout")      # odstup, aby pád nebyl švih
    rise = key(min(t, RELEASE), [(0.0, 0.006), (4.2, 0.002)])
    cam_dir = (-st.view * math.cos(orbit) + right * math.sin(orbit)).normalized()
    if t < RELEASE:
        cam, look = drop_at + cam_dir * dist + V((0, 0, rise)), drop_at + V((0, 0, 0.002))
    else:
        # oko kapku sleduje a teprve pak za ní klesá; nikdy ne níž než kapka, jinak by cuklo do nebe
        w = ramp(t, RELEASE + 0.06, st.splash_t + 0.35, "inout")
        cam = hold + cam_dir * dist + V((0, 0, rise - (hold.z - st.water_z - 0.62) * w))
        look = V((hold.x, hold.y, max(st.water_z, drop_at.z))) + V((0, 0, 0.002))
    to_cam = cam - drop_at
    st.drop.rotation_euler = (0, 0, math.atan2(to_cam.y, to_cam.x) + math.pi / 2)
    st.drop.scale = (1.0 / math.sqrt(stretch), 1.0 / math.sqrt(stretch), 0.84 * stretch)
    toward = to_cam.normalized()
    side = V((0, 0, 1)).cross(toward).normalized()
    up = toward.cross(side)
    st.spark.at = drop_at + toward * r * 0.9 - side * r * 0.32 + up * r * 0.42
    st.spark.power, st.spark.size = (0.0 if splashed else 1.2), r * 0.12
    st.spark2.at = drop_at + toward * r * 0.8 + side * r * 0.25 - up * r * 0.5
    st.spark2.power, st.spark2.size = (0.0 if splashed else 0.5), r * 0.07
    if splashed and not st.splashed:
        st.splashed = True
        st.splash.emit(36, tuple(impact + V((0, 0, 0.005))), speed=0.9, color=["ice", "white", "mint"], size=0.0025,
                       life=0.6, spread=(0.6, 0.6, 1.4), push=(0, 0, 0.9))
    st.ripples.update(impact, (t - st.splash_t) if splashed else -1.0, 0.3)
    return cam, look, key(t, [(0, 30), (4.4, 26), (5.6, 44)])


def city_lights(st, t: float) -> None:
    """Okna: ve dne svítí málokteré, k večeru skoro všechna; pak je od náměstí zhasíná vlna."""
    lamps = st.land.lights
    lamps.lit = key(t, [(0.0, 0.16), (T["severni_brana"], 0.22), (T["plaza"], 0.6), (T["okna"] - 1, 1.01)])
    lamps.level = key(t, [(0.0, 0.55), (T["severni_brana"], 0.75), (T["plaza"], 1.0)])
    lamps.front = float(np.interp(t, WAVE[:, 0], WAVE[:, 1])) if t > DARK else -99.0
    if not st.drawn(t):
        return
    glass = [p.glass for p in st.land.loaded if p.name == "city"]
    if t < DARK or not glass:
        st.lost.hide()
    else:
        g = glass[0][np.argsort(glass[0][:, 4])]
        first = g[g[:, 4] < 13.0]                                      # z oken zblízka vyletí celá hrst kostek
        extra = np.concatenate([first] * 6)
        n = np.arange(len(extra), dtype=np.float32)
        extra[:, 0] += 0.42 * np.sin(n * 12.9)
        extra[:, 2] += 0.42 * np.sin(n * 7.3 + 1.0)
        extra[:, 3] = np.abs(np.sin(n * 3.7)) * 0.9
        extra[:, 4] += 1.6 * np.abs(np.sin(n * 5.1))
        g = np.concatenate([extra, g])[:st.lost.count]
        age = t - np.interp(g[:, 4] - 1.8, WAVE[:, 1], WAVE[:, 0])
        on = age > 0
        seed = g[:, 3] * 37.0
        rise = 0.35 * age + 0.75 * np.maximum(age, 0) ** 2
        away = np.array(tuple(SQUARE), np.float32) - g[:, :2]
        away = away / np.maximum(1.0, np.linalg.norm(away, axis=1))[:, None] * (0.9 * (1 - np.exp(-1.6 * np.maximum(age, 0))))[:, None]
        pull = np.clip(age / 9.0, 0, 1) ** 1.5 * 0.75
        x = g[:, 0] + away[:, 0] + (SQUARE.x - g[:, 0]) * pull + np.sin(age * 1.3 + seed) * 0.35 * np.minimum(age, 3)
        y = g[:, 1] + away[:, 1] + (SQUARE.y - g[:, 1]) * pull + np.cos(age * 1.1 + seed * 1.7) * 0.35 * np.minimum(age, 3)
        at = np.stack([x, y, g[:, 2] + rise], 1).astype(np.float32)
        show = np.where(on, np.clip(age * 3, 0, 1) * np.clip((CLOUD_LOW + 14 - at[:, 2]) / 12, 0, 1), 0.0)
        far = np.linalg.norm(at - np.array(tuple(st.cam.matrix_world.translation), np.float32), axis=1)
        size = np.maximum(0.15, 0.011 * far) * (1.0 + 0.3 * np.sin(seed)) * show * np.clip((far - 1.5) / 2, 0, 1)   # z dálky by se jinak ztratila
        st.lost.show(at, size.astype(np.float32), age * 1.5 + seed)
    if st.takeoff is None and glass:
        near = glass[0][np.argsort(glass[0][:, 4])]
        pick = near[np.linspace(0, len(near) * 0.6, st.logo.count).astype(int)][:, :3].copy()
        middle = np.array((*SQUARE, CLOUD_LOW - 4), np.float32)
        pick = middle + (pick - middle) * np.array((0.35, 0.35, 0.0), np.float32)
        st.takeoff = pick


def frame(st: kit.Stage, t: float) -> None:
    st.land.update(t)
    daylight(st, t)
    st.crowd.update(t)
    # ---- kamera ----
    cam, look, fov, roll = route.pos(t), route.look(t), key(t, [(5.0, 44), (8.0, 64), (T["logo"] - 4, 64), (T["logo"], 58)]), route.bank(t)
    macro = t < LEAF_END
    for obj in (st.leaf, st.twig, st.drop):
        obj.hide_render = t > st.splash_t + 0.12        # kamera už hledí na hladinu; větvička by pak trčela do záběru
    if macro:
        w = ramp(t, st.splash_t, LEAF_END, "inout")
        near, at, angle = drop_shot(st, t)
        away, back = (at - near).normalized(), (look - cam).normalized()
        cam, fov = near.lerp(cam, w), angle + (fov - angle) * w
        look = cam + away.lerp(back, w).normalized() * ((at - near).length if t < st.splash_t + 0.5 else 4.0)
        roll *= w
        st.pollen.strength = 1.0 - w
        st.focus((cam - look).length - (st.drop_radius * 0.85 if t < RELEASE else 0.0) if t < st.splash_t + 0.5 else None,
                 16.0 if t < RELEASE else 6.0 + 30 * w)
        st.cam.data.clip_start = 0.008
    else:
        st.spark.power = st.spark2.power = st.pollen.strength = 0.0
        st.ripples.update((st.release_at.x, st.release_at.y, st.water_z), t - st.splash_t, 0.3)
        st.focus(None)
        st.cam.data.clip_start = 0.04
    st.pollen.update(t)
    calm = 0.012 * ramp(t, 7.0, 9.0) * (1 - ramp(t, T["mraky"], T["logo"]))
    cam = cam + V((noise(t * 1.1, 1), noise(t * 1.3, 2), noise(t * 1.2, 3))) * calm
    st.camera(cam, look, fov=fov, roll=roll)
    if not st.drawn(t):                     # nekreslený snímek: stačí pohyb postav a kamery
        return
    # ---- krajina a město ----
    st.birds.route((-60, 420, 92), (70, 470, 104), 5.0, 9.0)
    st.birds.visible = T["reka"] < t < T["vyhled"] + 2
    st.birds.update(st, t, ramp(t, T["reka"] + 0.5, T["vyhled"] + 2, "linear"))
    st.clouds.update(t)
    st.stars.update(t, 0.75 * ramp(t, T["mraky"], T["logo"]))
    city_lights(st, t)
    st.land.shine()
    # ---- logo ----
    if t > BUILD - 3.0 and st.takeoff is not None:
        done = float(st.arrive.max())
        st.logo.update(t, st.arrive, st.takeoff, shine=done + 0.5)
        st.logo.halo.at = LOGO_AT + V((0, 7.0, 0.0))
        st.logo.halo.size = 24.0
        st.logo.halo.power = 0.42 * ramp(t, BUILD, done + 0.6) + 0.18 * math.exp(-max(0.0, t - done) * 2.0) * (t > done)
    else:
        st.logo.hide()
    # ---- zatmívačky: rozednění a průlet mrakem ----
    height = cam.z - CLOUD_LOW
    inside = clamp(1.0 - abs(height - 2.5) / 5.5) if t > T["stoupani"] else 0.0
    if inside > 0.0:
        st.fade(0.94 * inside * inside * (3 - 2 * inside), kit.mix("peach", "cream", 0.45))
    else:
        st.fade(max(1.0 - ramp(t, 0.0, 1.1), ramp(t, END - 1.4, END - 0.1, "in")))

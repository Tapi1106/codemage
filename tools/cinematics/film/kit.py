"""Filmová dílna v Blenderu: scéna, materiály ve stylu hry, modely ze hry, kamera, světla a vykreslení.

Blender tu běží bez okna. Scény nepoužívají klíčové snímky: pro každý snímek se zavolá frame(stage, t),
ta nastaví polohy a Stage snímek vykreslí. Barvy jsou jen z herní palety (tools/art/palette.py).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
GAME = ROOT / "game"
MODELS = GAME / "assets" / "models"
SPRITES = GAME / "assets" / "sprites"
WORK = Path(os.environ.get("CINE_WORK", ROOT / "build" / "cinematics"))
PALETTE: dict[str, list[int]] = json.loads((WORK / "palette.json").read_text(encoding="utf-8"))

#: Velikost pixelu herních spritů ve světě (game/scripts/world/visual.gd).
SPRITE_PIXEL = 0.028


def linear(value: float) -> float:
    value /= 255.0
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def col(name, alpha: float = 1.0) -> tuple[float, float, float, float]:
    """Barva z palety (jméno) v lineárním prostoru, jak ji chtějí uzly materiálů."""
    if not isinstance(name, str):
        return (*name[:3], alpha)
    r, g, b = PALETTE[name]
    return linear(r), linear(g), linear(b), alpha


def mix(a, b, w: float) -> tuple[float, float, float, float]:
    """Směs dvou barev palety. Jen pro světlo, oblohu a mlhu, ne pro kreslené plochy."""
    a, b = col(a), col(b)
    return tuple(x + (y - x) * w for x, y in zip(a, b))


def patches(x: float, y: float, names, scale: float = 6.0, seed: int = 0) -> str:
    """Organické skvrny pro ground(): podle plynulého šumu vybere jednu z barev (louka, hlína, kamení)."""
    from .timeline import rand
    fx, fy = x / scale, y / scale
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    corner = lambda i, j: rand((ix + i) * 7919 + (iy + j) * 104729, seed)
    low = corner(0, 0) + (corner(1, 0) - corner(0, 0)) * tx
    high = corner(0, 1) + (corner(1, 1) - corner(0, 1)) * tx
    value = low + (high - low) * ty
    return names[min(len(names) - 1, int(value * len(names)))]


def _socket(group, name: str, kind: str, output: bool = False):
    return group.interface.new_socket(name=name, in_out="OUTPUT" if output else "INPUT", socket_type=kind)


def _look_group():
    """Společný konec všech materiálů: mlha podle vzdálenosti a barevné ladění záběru."""
    group = bpy.data.node_groups.get("FilmLook")
    if group:
        return group
    group = bpy.data.node_groups.new("FilmLook", "ShaderNodeTree")
    _socket(group, "Color", "NodeSocketColor")
    _socket(group, "Color", "NodeSocketColor", output=True)
    nodes, links = group.nodes, group.links
    inp, out = nodes.new("NodeGroupInput"), nodes.new("NodeGroupOutput")
    cam = nodes.new("ShaderNodeCameraData")
    span = nodes.new("ShaderNodeMapRange")
    span.name = "fog_range"
    span.inputs["From Min"].default_value, span.inputs["From Max"].default_value = 30.0, 160.0
    amount = nodes.new("ShaderNodeMath")
    amount.name, amount.operation = "fog_amount", "MULTIPLY"
    amount.inputs[1].default_value = 0.0
    fog = nodes.new("ShaderNodeRGB")
    fog.name = "fog_color"
    fogged = nodes.new("ShaderNodeMix")
    fogged.data_type = "RGBA"
    grade = nodes.new("ShaderNodeRGB")
    grade.name = "grade"
    grade.outputs[0].default_value = (1, 1, 1, 1)
    graded = nodes.new("ShaderNodeMix")
    graded.data_type, graded.blend_type = "RGBA", "MULTIPLY"
    graded.inputs["Factor"].default_value = 1.0
    links.new(cam.outputs["View Z Depth"], span.inputs["Value"])
    links.new(span.outputs["Result"], amount.inputs[0])
    # přízemní opar: v dálce leží u země, takže se před ním nohy a trup postav oddělí (Stage.ground_mist)
    place = nodes.new("ShaderNodeSeparateXYZ")
    links.new(nodes.new("ShaderNodeNewGeometry").outputs["Position"], place.inputs[0])
    low, away = nodes.new("ShaderNodeMapRange"), nodes.new("ShaderNodeMapRange")
    low.name, away.name = "mist_height", "mist_range"
    low.interpolation_type = away.interpolation_type = "SMOOTHSTEP"
    links.new(place.outputs["Z"], low.inputs["Value"])
    links.new(cam.outputs["View Z Depth"], away.inputs["Value"])
    low.inputs["To Min"].default_value, low.inputs["To Max"].default_value = 0.0, 0.0
    away.inputs["From Min"].default_value, away.inputs["From Max"].default_value = 7.0, 30.0
    veil = _math(nodes, links, "MULTIPLY", low.outputs["Result"], away.outputs["Result"])
    total = _math(nodes, links, "ADD", amount.outputs[0], _math(nodes, links, "MULTIPLY", veil, _math(
        nodes, links, "SUBTRACT", 1.0, amount.outputs[0])))
    links.new(total, fogged.inputs["Factor"])
    links.new(inp.outputs["Color"], fogged.inputs["A"])
    links.new(fog.outputs[0], fogged.inputs["B"])
    links.new(fogged.outputs["Result"], graded.inputs["A"])
    links.new(grade.outputs[0], graded.inputs["B"])
    links.new(graded.outputs["Result"], out.inputs["Color"])
    return group


def _finish(mat, color_socket, alpha_socket=None, blended: bool = False, additive: bool = False):
    """Dotáhne materiál: barva → FilmLook → svítící plocha, případně průhlednost."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    look = nodes.new("ShaderNodeGroup")
    look.node_tree = _look_group()
    links.new(color_socket, look.inputs["Color"])
    glow = nodes.new("ShaderNodeEmission")
    links.new(look.outputs["Color"], glow.inputs["Color"])
    out = nodes.new("ShaderNodeOutputMaterial")
    if alpha_socket is None and not additive:
        links.new(glow.outputs[0], out.inputs["Surface"])
        return
    clear = nodes.new("ShaderNodeBsdfTransparent")
    if additive:
        both = nodes.new("ShaderNodeAddShader")
        if alpha_socket is not None:
            links.new(alpha_socket, glow.inputs["Strength"])
        links.new(clear.outputs[0], both.inputs[0])
        links.new(glow.outputs[0], both.inputs[1])
    else:
        both = nodes.new("ShaderNodeMixShader")
        links.new(alpha_socket, both.inputs["Fac"])
        links.new(clear.outputs[0], both.inputs[1])
        links.new(glow.outputs[0], both.inputs[2])
    links.new(both.outputs[0], out.inputs["Surface"])
    mat.surface_render_method = "BLENDED" if (blended or additive) else "DITHERED"
    mat.use_backface_culling = False


def _new_material(name: str):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    return mat


#: Světlo lamp, ohňů a kouzel (bodová světla) na plochách: měkký úbytek bez stupňů. Jas plochy b (jak ho spočítá
#: Blender) se převede na LAMP_CAP · (1 − exp(−(LAMP_GAIN · b) ^ LAMP_GAMMA)): u zdroje se plocha nepřepálí a do
#: dálky světlo plynule slábne. Pod LAMP_TOE zmizí úplně (žádný nekonečný závoj).
LAMP_GAIN, LAMP_GAMMA, LAMP_CAP, LAMP_TOE = 2.5, 0.75, 1.45, 0.004
#: Měkké částice (kouř, mlha, sníh, prach, listí) berou světlo lamp jen zblízka: SOFT_LAMP_CAP · (1 − exp(−SOFT_LAMP_GAIN · b)).
#: U táboráku svítí kouř a mlha teple do ~2 m, dál už mají barvu noci (žádná růžová opona, žádný lososový sloupec).
SOFT_LAMP_GAIN, SOFT_LAMP_CAP = 0.12, 1.15
#: Podíl jasu slunce, který nese lesklá složka v masce stínu (viz _rig_group): měřeno 0,20–0,25 podle úhlu pohledu.
_SHADE_LOW, _SHADE_HIGH = 0.04, 0.13


def _math(nodes, links, op, a, b=None, clamp=False):
    """Uzel Math: vstupy jsou čísla nebo zásuvky. Vrací výstupní zásuvku."""
    node = nodes.new("ShaderNodeMath")
    node.operation, node.use_clamp = op, clamp
    for index, value in enumerate((a, b)):
        if value is None:
            continue
        if isinstance(value, (int, float)):
            node.inputs[index].default_value = value
        else:
            links.new(value, node.inputs[index])
    return node.outputs[0]


def _vec(nodes, links, op, a, b=None, scale=None):
    """Uzel Vector Math: vrací (vektorový výstup, číselný výstup)."""
    node = nodes.new("ShaderNodeVectorMath")
    node.operation = op
    for index, value in enumerate((a, b)):
        if value is None:
            continue
        if isinstance(value, (tuple, list)):
            node.inputs[index].default_value = value
        else:
            links.new(value, node.inputs[index])
    if scale is not None:
        if isinstance(scale, (int, float)):
            node.inputs["Scale"].default_value = scale
        else:
            links.new(scale, node.inputs["Scale"])
    return node.outputs[0], node.outputs.get("Value")


def _rig_group():
    """Světla scény pro všechny stínované materiály: slunce, protisvětlo, barva stínu a stíny mraků.

    Slunce a protisvětlo se počítají přímo v materiálu z jejich směru a barvy (uzly sun_dir, sun_light, rim_dir,
    rim_light; plní je Stage těsně před vykreslením podle objektů světel). Z Blenderu se bere jen vržený stín slunce:
    slunce svítí pouze do lesklé složky a ta se čte lesklým odrazem natočeným přesně ke slunci – vyjde maska
    0 = stín, 1 = slunce, nezávislá na pohledu. Bodová světla (lampy, ohně, kouzla) naopak svítí jen do matné složky,
    takže je materiály dostanou zvlášť a mohou je zpracovat jinak než slunce (FilmLight: slunce ve stupních, lampy
    měkce). Výstupy: Sun, SunDir, Rim, RimDir, Ambient, Shade (stín slunce), Gain (síla slunce × stín mraků).
    """
    group = bpy.data.node_groups.get("FilmRig")
    if group:
        return group
    group = bpy.data.node_groups.new("FilmRig", "ShaderNodeTree")
    for name, kind in (("Sun", "NodeSocketColor"), ("SunDir", "NodeSocketVector"), ("Rim", "NodeSocketColor"),
                       ("RimDir", "NodeSocketVector"), ("Ambient", "NodeSocketColor"), ("Shade", "NodeSocketFloat"),
                       ("Gain", "NodeSocketFloat")):
        _socket(group, name, kind, output=True)
    nodes, links = group.nodes, group.links
    out = nodes.new("NodeGroupOutput")

    def color(name, value):
        node = nodes.new("ShaderNodeRGB")
        node.name = name
        node.outputs[0].default_value = value
        return node.outputs[0]

    def vector(name, value):
        node = nodes.new("ShaderNodeCombineXYZ")
        node.name = name
        for index in range(3):
            node.inputs[index].default_value = value[index]
        return node.outputs[0]

    def number(name, value):
        node = nodes.new("ShaderNodeValue")
        node.name = name
        node.outputs[0].default_value = value
        return node.outputs[0]

    sun, sun_dir = color("sun_light", (0.6, 0.6, 0.6, 1)), vector("sun_dir", (0.0, 0.0, 1.0))
    rim, rim_dir = color("rim_light", (0, 0, 0, 1)), vector("rim_dir", (0.0, 0.0, 1.0))
    ambient = color("ambient", (0.42, 0.38, 0.55, 1))
    gain, norm = number("sun_gain", 1.0), number("sun_norm", 1.0)
    geo = nodes.new("ShaderNodeNewGeometry")
    # maska stínu slunce: lesklý odraz s normálou v půli mezi pohledem a sluncem (slunce je vždy přesně v odrazu)
    half, _ = _vec(nodes, links, "ADD", geo.outputs["Incoming"], sun_dir)
    half, _ = _vec(nodes, links, "NORMALIZE", half)
    try:
        gloss = nodes.new("ShaderNodeBsdfGlossy")
    except RuntimeError:
        gloss = nodes.new("ShaderNodeBsdfAnisotropic")
    gloss.inputs["Color"].default_value = (1, 1, 1, 1)
    gloss.inputs["Roughness"].default_value = 1.0
    links.new(half, gloss.inputs["Normal"])
    seen = nodes.new("ShaderNodeShaderToRGB")
    links.new(gloss.outputs[0], seen.inputs[0])
    bw = nodes.new("ShaderNodeRGBToBW")
    links.new(seen.outputs["Color"], bw.inputs[0])
    shade = nodes.new("ShaderNodeMapRange")
    shade.interpolation_type = "SMOOTHSTEP"
    shade.inputs["From Min"].default_value, shade.inputs["From Max"].default_value = _SHADE_LOW, _SHADE_HIGH
    links.new(_math(nodes, links, "MULTIPLY", bw.outputs[0], norm), shade.inputs["Value"])
    # stíny mraků: měkké skvrny šumu, které plují po krajině (Stage.cloud_shadow, nature.CloudShadows)
    drift = nodes.new("ShaderNodeVectorMath")
    drift.name, drift.operation = "cloud_drift", "MULTIPLY_ADD"
    links.new(geo.outputs["Position"], drift.inputs[0])
    drift.inputs[1].default_value = (0.02, 0.02, 0.0)
    drift.inputs[2].default_value = (0.0, 0.0, 0.0)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "2D"
    noise.inputs["Scale"].default_value = 1.0
    noise.inputs["Detail"].default_value = 1.5
    noise.inputs["Roughness"].default_value = 0.45
    links.new(drift.outputs[0], noise.inputs["Vector"])
    cover = nodes.new("ShaderNodeMapRange")
    cover.name, cover.interpolation_type = "cloud_cover", "SMOOTHSTEP"
    cover.inputs["From Min"].default_value, cover.inputs["From Max"].default_value = 0.52, 0.62
    links.new(noise.outputs["Fac"], cover.inputs["Value"])
    amount = number("cloud_amount", 0.0)
    clear = _math(nodes, links, "SUBTRACT", 1.0, _math(nodes, links, "MULTIPLY", cover.outputs["Result"], amount))
    for name, socket in (("Sun", sun), ("SunDir", sun_dir), ("Rim", rim), ("RimDir", rim_dir), ("Ambient", ambient),
                         ("Shade", shade.outputs["Result"]), ("Gain", _math(nodes, links, "MULTIPLY", gain, clear))):
        links.new(socket, out.inputs[name])
    return group


def _lamp_light(nodes, links, both_sides: bool = False, normal=None):
    """Světlo bodových světel na ploše (barva): matná odezva z Blenderu zmáčknutá do měkké křivky bez stupňů.
    both_sides = sečíst světlo zepředu i zezadu (měkké částice: kouř u ohně svítí, ať je oheň kdekoli)."""
    white = nodes.new("ShaderNodeBsdfDiffuse")
    white.inputs["Color"].default_value = (1, 1, 1, 1)
    if normal is not None:
        links.new(normal, white.inputs["Normal"])
    seen = nodes.new("ShaderNodeShaderToRGB")
    links.new(white.outputs[0], seen.inputs[0])
    light = seen.outputs["Color"]
    if both_sides:
        geo = nodes.new("ShaderNodeNewGeometry")
        back, _ = _vec(nodes, links, "SCALE", geo.outputs["Normal"], scale=-1.0)
        other = nodes.new("ShaderNodeBsdfDiffuse")
        other.inputs["Color"].default_value = (1, 1, 1, 1)
        links.new(back, other.inputs["Normal"])
        seen_back = nodes.new("ShaderNodeShaderToRGB")
        links.new(other.outputs[0], seen_back.inputs[0])
        light, _ = _vec(nodes, links, "ADD", light, seen_back.outputs["Color"])
    bw = nodes.new("ShaderNodeRGBToBW")
    links.new(light, bw.inputs[0])
    b = bw.outputs[0]
    if both_sides:
        near = _math(nodes, links, "MULTIPLY", _math(nodes, links, "SUBTRACT", 1.0, _math(
            nodes, links, "EXPONENT", _math(nodes, links, "MULTIPLY", b, -SOFT_LAMP_GAIN))), SOFT_LAMP_CAP)
        return _vec(nodes, links, "SCALE", light, scale=_math(nodes, links, "DIVIDE", near, _math(nodes, links, "MAXIMUM", b, 1e-5)))[0]
    curve = _math(nodes, links, "POWER", _math(nodes, links, "MULTIPLY", b, LAMP_GAIN), LAMP_GAMMA)
    soft = _math(nodes, links, "MULTIPLY", _math(nodes, links, "SUBTRACT", 1.0,
                                                 _math(nodes, links, "EXPONENT", _math(nodes, links, "MULTIPLY", curve, -1.0))),
                 LAMP_CAP)
    toe = _math(nodes, links, "DIVIDE", b, _math(nodes, links, "ADD", b, LAMP_TOE))
    level = _math(nodes, links, "DIVIDE", _math(nodes, links, "MULTIPLY", soft, toe), _math(nodes, links, "MAXIMUM", b, 1e-5))
    return _vec(nodes, links, "SCALE", light, scale=level)[0]


def _light_group(kind="solid"):
    """Světlo jako ve hře, společné všem stínovaným materiálům.

    FilmLight (kulisy, figurky, bossové): slunce a protisvětlo ve třech tónech (stín, polostín, plné světlo – uzel
    steps), zabarvený stín a k tomu lampy, ohně a kouzla s měkkým úbytkem (žádné kotouče na zemi).
    FilmLightSoft (kind="soft", měkké částice: kouř, prach, mlha, listí, sníh): bez stupňů a bez závislosti na natočení
    plošky – chomáč je nasvícený sluncem, když na něj slunce vidí, a lampami z obou stran.
    FilmLightLeaf (kind="leaf"): koruny a tráva. Normála je směr ven z koruny a platí z obou stran listu.
    FilmLightActor (kind="actor"): postavy a bossové. Tóny do sebe krátce přecházejí: velká rovná plocha (hlava loutky)
    by při pomalém otáčení jinak v jediném snímku přeskočila z polostínu do světla.
    """
    kind = {True: "soft", False: "solid"}.get(kind, kind)
    soft = kind == "soft"
    name = {"solid": "FilmLight", "soft": "FilmLightSoft", "leaf": "FilmLightLeaf", "actor": "FilmLightActor"}[kind]
    group = bpy.data.node_groups.get(name)
    if group:
        return group
    group = bpy.data.node_groups.new(name, "ShaderNodeTree")
    _socket(group, "Light", "NodeSocketColor", output=True)
    nodes, links = group.nodes, group.links
    out = nodes.new("NodeGroupOutput")
    rig = nodes.new("ShaderNodeGroup")
    rig.node_tree = _rig_group()
    if soft:
        bw = nodes.new("ShaderNodeRGBToBW")
        links.new(rig.outputs["Sun"], bw.inputs[0])
        level = _math(nodes, links, "MULTIPLY", _math(nodes, links, "MULTIPLY", bw.outputs[0], 2.4, clamp=True), 0.85)
        level = _math(nodes, links, "MULTIPLY", _math(nodes, links, "MULTIPLY", level, rig.outputs["Shade"]), rig.outputs["Gain"])
        level = _math(nodes, links, "DIVIDE", level, _math(nodes, links, "MAXIMUM", bw.outputs[0], 0.001))
        lit, _ = _vec(nodes, links, "SCALE", rig.outputs["Sun"], scale=level)
    else:
        geo = nodes.new("ShaderNodeNewGeometry")
        normal = geo.outputs["Normal"]
        if kind == "leaf":                                  # Blender normálu rubu obrací; list má mít obě strany stejné
            normal, _ = _vec(nodes, links, "SCALE", normal, scale=_math(
                nodes, links, "SUBTRACT", 1.0, _math(nodes, links, "MULTIPLY", geo.outputs["Backfacing"], 2.0)))
        _, to_sun = _vec(nodes, links, "DOT_PRODUCT", normal, rig.outputs["SunDir"])
        _, to_rim = _vec(nodes, links, "DOT_PRODUCT", normal, rig.outputs["RimDir"])
        sun, _ = _vec(nodes, links, "SCALE", rig.outputs["Sun"],
                      scale=_math(nodes, links, "MULTIPLY", _math(nodes, links, "MAXIMUM", to_sun, 0.0), rig.outputs["Shade"]))
        rim, _ = _vec(nodes, links, "SCALE", rig.outputs["Rim"], scale=_math(nodes, links, "MAXIMUM", to_rim, 0.0))
        both, _ = _vec(nodes, links, "ADD", sun, rim)
        bw = nodes.new("ShaderNodeRGBToBW")
        links.new(both, bw.inputs[0])
        steps = nodes.new("ShaderNodeValToRGB")
        steps.name = "steps"
        ramp = steps.color_ramp
        ramp.interpolation = "LINEAR" if kind == "actor" else "CONSTANT"
        tones = [(0.035, 0.55), (0.42, 1.0), (1.6, 1.5)]        # poslední: velmi silné slunce (záblesk) plochu rozzáří
        if kind == "actor":
            tones = [(0.02, 0.0), (0.06, 0.55), (0.34, 0.55), (0.5, 1.0), (1.5, 1.0), (1.7, 1.5)]
        ramp.elements[0].position, ramp.elements[0].color = 0.0, (0, 0, 0, 1)
        ramp.elements[1].position, ramp.elements[1].color = tones[0][0], (*(tones[0][1],) * 3, 1)
        for position, tone in tones[1:]:
            ramp.elements.new(position).color = (tone, tone, tone, 1)
        links.new(bw.outputs[0], steps.inputs[0])
        bw_tone = nodes.new("ShaderNodeRGBToBW")
        links.new(steps.outputs["Color"], bw_tone.inputs[0])
        level = _math(nodes, links, "DIVIDE", _math(nodes, links, "MULTIPLY", bw_tone.outputs[0], rig.outputs["Gain"]),
                      _math(nodes, links, "MAXIMUM", bw.outputs[0], 0.001))
        lit, _ = _vec(nodes, links, "SCALE", both, scale=level)
    ambient = rig.outputs["Ambient"]
    if not soft:                                            # stín není všude stejný: shora ho prosvětluje nebe, zdola je tma
        height = nodes.new("ShaderNodeSeparateXYZ")
        links.new(normal, height.inputs[0])
        ambient, _ = _vec(nodes, links, "SCALE", ambient, scale=_math(
            nodes, links, "ADD", 0.93, _math(nodes, links, "MULTIPLY", height.outputs["Z"], 0.3)))
    total, _ = _vec(nodes, links, "ADD", lit, ambient)
    total, _ = _vec(nodes, links, "ADD", total, _lamp_light(nodes, links, both_sides=soft, normal=normal if kind == "leaf" else None))
    links.new(total, out.inputs["Light"])
    return group


def _hero_group():
    """Světla postav (film/look.py): klíč, obrys a výplň vůči kameře. Light se přičte ke světlu scény, Edge (obrys) až
    k hotové barvě, aby byl zřetelný i na černé srsti. Amount = síla pro jednu postavu."""
    group = bpy.data.node_groups.get("FilmHero")
    if group:
        return group
    group = bpy.data.node_groups.new("FilmHero", "ShaderNodeTree")
    _socket(group, "Amount", "NodeSocketFloat")
    _socket(group, "Light", "NodeSocketColor", output=True)
    _socket(group, "Edge", "NodeSocketColor", output=True)
    nodes, links = group.nodes, group.links
    inp, out = nodes.new("NodeGroupInput"), nodes.new("NodeGroupOutput")
    normal = nodes.new("ShaderNodeNewGeometry").outputs["Normal"]

    def color(name):
        node = nodes.new("ShaderNodeRGB")
        node.name = name
        node.outputs[0].default_value = (0, 0, 0, 1)
        return node.outputs[0]

    def facing(name, low, high):
        way = nodes.new("ShaderNodeCombineXYZ")
        way.name = name
        _, dot = _vec(nodes, links, "DOT_PRODUCT", normal, way.outputs[0])
        span = nodes.new("ShaderNodeMapRange")
        span.interpolation_type = "SMOOTHSTEP"
        span.inputs["From Min"].default_value, span.inputs["From Max"].default_value = low, high
        links.new(dot, span.inputs["Value"])
        return span.outputs["Result"]

    key, _ = _vec(nodes, links, "SCALE", color("hero_key"), scale=facing("key_dir", 0.3, 0.62))
    light, _ = _vec(nodes, links, "ADD", key, color("hero_fill"))
    light, _ = _vec(nodes, links, "SCALE", light, scale=inp.outputs["Amount"])
    # obrys: plochy natočené ke světlu za postavou, a jen ty, které kamera vidí zešikma (střed těla zůstane tmavý)
    _, front = _vec(nodes, links, "DOT_PRODUCT", normal, nodes.new("ShaderNodeNewGeometry").outputs["Incoming"])
    slant = nodes.new("ShaderNodeMapRange")
    slant.interpolation_type = "SMOOTHSTEP"
    slant.inputs["From Min"].default_value, slant.inputs["From Max"].default_value = 0.78, 0.42
    links.new(front, slant.inputs["Value"])
    rim = _math(nodes, links, "MULTIPLY", facing("rim_dir", 0.3, 0.55), slant.outputs["Result"])
    edge, _ = _vec(nodes, links, "SCALE", color("hero_rim"), scale=_math(nodes, links, "MULTIPLY", rim, inp.outputs["Amount"]))
    links.new(light, out.inputs["Light"])
    links.new(edge, out.inputs["Edge"])
    return group


def _lit(mat, albedo_socket, kind="solid"):
    """Vynásobí barvu světlem scény a vrátí výstup. kind = "solid", "leaf", "soft" (True): měkké částice bez stupňů, nebo
    "hero": postavy a bossové, kteří mají navíc vlastní světla (klíč, obrys, výplň – Stage.hero_light)."""
    if kind == "hero":
        return _lit_hero(mat, albedo_socket)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    light = nodes.new("ShaderNodeGroup")
    light.node_tree = _light_group(kind)
    final = nodes.new("ShaderNodeVectorMath")
    final.operation = "MULTIPLY"
    links.new(albedo_socket, final.inputs[0])
    links.new(light.outputs["Light"], final.inputs[1])
    return final.outputs[0]


def _lit_hero(mat, albedo_socket):
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    scene, hero, amount = nodes.new("ShaderNodeGroup"), nodes.new("ShaderNodeGroup"), nodes.new("ShaderNodeValue")
    scene.node_tree, hero.node_tree = _light_group("actor"), _hero_group()
    amount.name = "hero"
    amount.outputs[0].default_value = 1.0
    links.new(amount.outputs[0], hero.inputs["Amount"])
    light, _ = _vec(nodes, links, "ADD", scene.outputs["Light"], hero.outputs["Light"])
    lit, _ = _vec(nodes, links, "MULTIPLY", albedo_socket, light)
    # obrys nese hlavně barvu světla a jen trochu barvy povrchu
    tint, _ = _vec(nodes, links, "SCALE", albedo_socket, scale=0.85)
    tint, _ = _vec(nodes, links, "ADD", tint, (0.16, 0.16, 0.16))
    edge, _ = _vec(nodes, links, "MULTIPLY", hero.outputs["Edge"], tint)
    return _vec(nodes, links, "ADD", lit, edge)[0]


def toon_material():
    """Stínování jako ve hře: barva z vrcholů, světlo ve třech tónech, zabarvený stín."""
    mat = bpy.data.materials.get("FilmToon")
    if mat:
        return mat
    mat = _new_material("FilmToon")
    albedo = mat.node_tree.nodes.new("ShaderNodeAttribute")
    albedo.attribute_name = "Color"
    _finish(mat, _lit(mat, albedo.outputs["Color"]))
    return mat


def solid_material(name: str):
    """Těleso z barevných kostek (reliéf bosse): barva z vrcholů × světlo, záblesk, průhlednost a odkrývání odspodu.

    Uzly: flash (Factor 0..1), fade (vstup 1 = průhlednost), reveal (vstup 1 = výška v místních metrech,
    nad kterou těleso ještě není vidět).
    """
    mat = _new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    albedo = nodes.new("ShaderNodeAttribute")
    albedo.attribute_name = "Color"
    flash = nodes.new("ShaderNodeMix")
    flash.name, flash.data_type = "flash", "RGBA"
    flash.inputs["Factor"].default_value = 0.0
    flash.inputs["B"].default_value = (1, 1, 1, 1)
    links.new(_lit(mat, albedo.outputs["Color"], "hero"), flash.inputs["A"])
    coords = nodes.new("ShaderNodeTexCoord")
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords.outputs["Object"], split.inputs[0])
    reveal = nodes.new("ShaderNodeMath")
    reveal.name, reveal.operation = "reveal", "LESS_THAN"
    reveal.inputs[1].default_value = 1000.0
    links.new(split.outputs["Z"], reveal.inputs[0])
    fade = nodes.new("ShaderNodeMath")
    fade.name, fade.operation = "fade", "MULTIPLY"
    fade.inputs[1].default_value = 1.0
    links.new(reveal.outputs[0], fade.inputs[0])
    _finish(mat, flash.outputs["Result"], fade.outputs[0])
    return mat


def puppet_material(image_path: Path, name: str):
    """Figurka: pixelová textura nasvícená světlem scény. Průhledné pixely se vynechají (oči, ústa)."""
    mat = _new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    image = bpy.data.images.load(str(image_path), check_existing=True)
    image.alpha_mode = "STRAIGHT"
    tex = nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation, tex.extension = image, "Closest", "EXTEND"
    flash = nodes.new("ShaderNodeMix")
    flash.name, flash.data_type = "flash", "RGBA"
    flash.inputs["Factor"].default_value = 0.0
    flash.inputs["B"].default_value = (1, 1, 1, 1)
    links.new(_lit(mat, tex.outputs["Color"], "hero"), flash.inputs["A"])
    fade = nodes.new("ShaderNodeMath")
    fade.name, fade.operation = "fade", "MULTIPLY"
    fade.inputs[1].default_value = 1.0
    links.new(tex.outputs["Alpha"], fade.inputs[0])
    _finish(mat, flash.outputs["Result"], fade.outputs[0])
    mat["size"] = list(image.size)
    return mat


def frustum(name: str, bottom, top, height: float, faces: dict, z0: float = 0.0, lean: float = 0.0):
    """Kvádr nebo komolý jehlan: bottom a top = (šířka, hloubka), stojí na z0, předek míří k -Y.

    faces: stěna → (u0, v0, u1, v1) v atlasu pro front, back, left, right, top, bottom. left = stěna -X.
    Boční dlaždice se kreslí předkem doprava. lean posune horní podstavu dozadu (ohnutá špička klobouku).
    """
    (w0, d0), (w1, d1) = bottom, top
    z1 = z0 + height
    v = [(-w0 / 2, -d0 / 2, z0), (w0 / 2, -d0 / 2, z0), (w0 / 2, d0 / 2, z0), (-w0 / 2, d0 / 2, z0),
         (-w1 / 2, -d1 / 2 + lean, z1), (w1 / 2, -d1 / 2 + lean, z1), (w1 / 2, d1 / 2 + lean, z1), (-w1 / 2, d1 / 2 + lean, z1)]
    quads = {"front": (0, 1, 5, 4), "back": (2, 3, 7, 6), "right": (1, 2, 6, 5), "left": (3, 0, 4, 7),
             "top": (4, 5, 6, 7), "bottom": (3, 2, 1, 0)}
    mesh = bpy.data.meshes.new(name)
    order = [key for key in quads if key in faces]
    mesh.from_pydata(v, [], [quads[key] for key in order])
    layer = mesh.uv_layers.new(name="UVMap")
    for index, key in enumerate(order):
        u0, v0, u1, v1 = faces[key]
        if key == "right":                       # z této strany je předek vlevo, dlaždice se zrcadlí
            u0, u1 = u1, u0
        for corner, pair in zip(range(index * 4, index * 4 + 4), ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
            layer.data[corner].uv = pair
    return mesh


def flat_material(name: str = "FilmFlat", additive: bool = False, blended: bool = False, fixed=None):
    """Nestínovaná barva z vrcholů (částice, jiskry, záře, stíny pod postavou). fixed = jedna barva s alfou."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = _new_material(name)
    nodes = mat.node_tree.nodes
    if fixed is not None:
        rgb = nodes.new("ShaderNodeRGB")
        rgb.name = "color"
        rgb.outputs[0].default_value = (*fixed[:3], 1)
        alpha = nodes.new("ShaderNodeValue")
        alpha.name = "alpha"
        alpha.outputs[0].default_value = fixed[3]
        _finish(mat, rgb.outputs[0], alpha.outputs[0], blended=True, additive=additive)
        return mat
    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Color"
    _finish(mat, attr.outputs["Color"], attr.outputs["Alpha"], blended=blended, additive=additive)
    return mat


#: Tvary měkkých spritů (soft_material): kruhová skvrna s měkkým okrajem a její varianty. Nic z toho není čtverec.
SOFT_SHAPES = ("soft", "glow", "smoke", "puff", "chunk", "flame", "ring", "star", "leaf", "bubble", "drop", "rune", "band")


def soft_material(shape: str = "soft", blend: str = "add", fog: bool = True):
    """Měkký sprite pro částice a stuhy (fx.Soft, fx.Trails, fx.Glow).

    Tvar se počítá z UV plošky, takže okraj je vždy hladký a nezávisí na rozlišení:
      soft – kulatá skvrna s měkkým okrajem, glow – jasné jádro s dlouhou září, smoke – chomáč kouře s šumem,
      puff – kreslený chomáč (kouř, prach, mrak, pára): hrbolatý obrys s ostrou hranou, nahoře světlý, dole tmavší,
      chunk – hranatý chomáč složený z plošek (low-poly kouř a prach, který sedí k hranatému světu); se stářím
              se plošky od kraje odlupují,
      flame – jazyk plamene (kapka se špičkou ve směru +X plošky, tj. po směru letu u protažených částic),
      ring – prstenec (tloušťka v atributu Soft.b), star – třpyt se čtyřmi paprsky, leaf – lístek se žilkou
      (šířka a nesouměrnost podle parametru), bubble – plná bublina s tmavším středem, lesklým okrajem a odleskem,
      drop – kapka: kulatá hlava ve směru letu (+X plošky), za ní ocásek, na boku odlesk,
      rune – ostrý glyf z fx.rune (parametr = číslo runy) se září kolem; se stářím nad 0,7 se rozpadá,
      band – stuha měkká napříč (blesky, paprsky, pruhy větru).
    blend: add (sčítá se, světlo a oheň), mix (prolíná se, kouř a prach – bez stínování), lit (prolíná se a je
    nasvícený scénou: sluncem, stínem a lampami – kouř, prach, listí, mlha, sníh). fog=False: bez mlhy a ladění
    (hvězdy, mraky na obloze).
    Barva a průhlednost jsou ve vrcholech (atribut Color), atribut Soft = (náhoda, stáří 0..1, parametr tvaru,
    natočení plošky v otáčkách – podle něj tvary puff a chunk poznají, kde je nahoře).
    """
    name = f"FilmSoft_{shape}_{blend}" + ("" if fog else "_nofog")
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    if shape not in SOFT_SHAPES:
        raise ValueError(f"Neznámý tvar {shape}, známé: {', '.join(SOFT_SHAPES)}")
    mat = _new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links

    def math(op, a, b=None, clamp=False):
        node = nodes.new("ShaderNodeMath")
        node.operation, node.use_clamp = op, clamp
        for index, value in enumerate((a, b)):
            if value is None:
                continue
            if isinstance(value, (int, float)):
                node.inputs[index].default_value = value
            else:
                links.new(value, node.inputs[index])
        return node.outputs[0]

    uv = nodes.new("ShaderNodeUVMap")
    centered = nodes.new("ShaderNodeVectorMath")
    centered.operation = "MULTIPLY_ADD"
    links.new(uv.outputs[0], centered.inputs[0])
    centered.inputs[1].default_value = (2.0, 2.0, 0.0)
    centered.inputs[2].default_value = (-1.0, -1.0, 0.0)
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(centered.outputs[0], split.inputs[0])
    x, y = split.outputs["X"], split.outputs["Y"]
    length = nodes.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    links.new(centered.outputs[0], length.inputs[0])
    r = length.outputs["Value"]
    color = nodes.new("ShaderNodeAttribute")
    color.attribute_name = "Color"
    extra = nodes.new("ShaderNodeAttribute")
    extra.attribute_name = "Soft"
    extra_split = nodes.new("ShaderNodeSeparateColor")
    links.new(extra.outputs["Color"], extra_split.inputs[0])
    seed, age, param = extra_split.outputs[0], extra_split.outputs[1], extra_split.outputs[2]
    inside = math("SUBTRACT", 1.0, math("MULTIPLY", r, r), clamp=True)          # 1 − r², 0 na okraji
    tint = color.outputs["Color"]

    def scaled(socket, factor):
        node = nodes.new("ShaderNodeVectorMath")
        node.operation = "SCALE"
        links.new(socket, node.inputs[0])
        if isinstance(factor, (int, float)):
            node.inputs["Scale"].default_value = factor
        else:
            links.new(factor, node.inputs["Scale"])
        return node.outputs[0]

    def blended(a, b, factor):
        node = nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        for socket, value in ((node.inputs["A"], a), (node.inputs["B"], b)):
            if isinstance(value, tuple):
                socket.default_value = value
            else:
                links.new(value, socket)
        links.new(factor, node.inputs["Factor"])
        return node.outputs["Result"]

    def height():
        """Výška bodu plošky ve směru nahoru na obraze (−1..1), ať je ploška natočená jakkoli."""
        turn = math("MULTIPLY", extra.outputs["Alpha"], 6.2831853)
        return math("ADD", math("MULTIPLY", x, math("SINE", turn)), math("MULTIPLY", y, math("COSINE", turn)))
    if shape == "soft":
        alpha = math("MULTIPLY", inside, inside)
    elif shape == "glow":
        alpha = math("ADD", math("MULTIPLY", math("POWER", inside, 1.6), 0.55),
                     math("MULTIPLY", math("POWER", inside, 9.0), 0.45))
    elif shape == "smoke":
        noise = nodes.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value = 1.7
        noise.inputs["Detail"].default_value = 3.0
        noise.inputs["Roughness"].default_value = 0.55
        links.new(uv.outputs[0], noise.inputs["Vector"])
        links.new(math("ADD", math("MULTIPLY", seed, 37.0), math("MULTIPLY", age, 1.3)), noise.inputs["W"])
        base = math("POWER", inside, 1.3)
        puff = math("ADD", math("MULTIPLY", math("SUBTRACT", noise.outputs["Fac"], 0.5), 2.6),
                    math("MULTIPLY", base, 1.1), clamp=True)
        alpha = math("MULTIPLY", base, puff)
    elif shape == "puff":
        angle = math("ARCTAN2", y, x)
        s1, s2 = math("MULTIPLY", seed, 40.0), math("MULTIPLY", seed, 71.0)
        # každý chomáč jiný: jednou protáhlý (dva laloky), jindy hrbolatý (tři), k tomu drobné hrbolky – žádné
        # stejné „květáky“ ani trojlístky
        vary = math("FRACT", math("MULTIPLY", seed, 17.3))
        two = math("MULTIPLY", math("SINE", math("ADD", math("MULTIPLY", angle, 2.0), s2)), math("ADD", 0.03, math("MULTIPLY", vary, 0.09)))
        three = math("MULTIPLY", math("SINE", math("ADD", math("MULTIPLY", angle, 3.0), s1)), math("SUBTRACT", 0.12, math("MULTIPLY", vary, 0.09)))
        edge = math("ADD", math("ADD", 0.71, math("ADD", two, three)),
                    math("ADD", math("MULTIPLY", math("SINE", math("ADD", math("MULTIPLY", angle, 5.0), s2)), 0.06),
                         math("MULTIPLY", math("SINE", math("SUBTRACT", math("MULTIPLY", angle, 8.0), s1)), 0.04)))
        alpha = math("MULTIPLY", math("SUBTRACT", edge, r), 14.0, clamp=True)
        up = math("ADD", height(), math("MULTIPLY", math("SINE", math("ADD", math("MULTIPLY", angle, 4.0), s2)), math("MULTIPLY", r, 0.22)))
        lit_top = math("MULTIPLY", math("ADD", up, 0.12), 9.0, clamp=True)
        deep = math("MULTIPLY", math("SUBTRACT", -0.42, up), 9.0, clamp=True)
        tint = scaled(color.outputs["Color"], math("SUBTRACT", math("ADD", 0.86, math("MULTIPLY", lit_top, 0.26)),
                                                   math("MULTIPLY", deep, 0.2)))
    elif shape == "chunk":
        cells = nodes.new("ShaderNodeTexVoronoi")
        cells.voronoi_dimensions, cells.feature = "4D", "F1"
        cells.inputs["Scale"].default_value = 1.0
        cells.inputs["Randomness"].default_value = 0.9
        grid = nodes.new("ShaderNodeVectorMath")
        grid.operation = "SCALE"
        grid.inputs["Scale"].default_value = 2.3
        links.new(centered.outputs[0], grid.inputs[0])
        links.new(grid.outputs[0], cells.inputs["Vector"])
        links.new(math("MULTIPLY", seed, 53.0), cells.inputs["W"])
        center = nodes.new("ShaderNodeSeparateXYZ")
        links.new(cells.outputs["Position"], center.inputs[0])
        cx, cy = math("DIVIDE", center.outputs["X"], 2.3), math("DIVIDE", center.outputs["Y"], 2.3)
        random = nodes.new("ShaderNodeSeparateColor")
        links.new(cells.outputs["Color"], random.inputs[0])
        far = math("SQRT", math("ADD", math("MULTIPLY", cx, cx), math("MULTIPLY", cy, cy)))
        # plošky do poloměru, který se stářím zmenšuje (odlupují se od kraje); náhoda na plošku dá nepravidelný obrys
        reach = math("SUBTRACT", math("ADD", 0.5, math("MULTIPLY", random.outputs[0], 0.12)),
                     math("MULTIPLY", math("POWER", age, 2.0), 0.42))
        alpha = math("MULTIPLY", math("MULTIPLY", math("SUBTRACT", reach, far), 60.0, clamp=True),
                     math("MULTIPLY", math("SUBTRACT", 0.985, r), 40.0, clamp=True))
        turn = math("MULTIPLY", extra.outputs["Alpha"], 6.2831853)
        up = math("ADD", math("MULTIPLY", cx, math("SINE", turn)), math("MULTIPLY", cy, math("COSINE", turn)))
        level = math("DIVIDE", math("FLOOR", math("MULTIPLY", math("ADD", math("MULTIPLY", up, 1.25), 0.5, clamp=True), 2.999)), 2.0)
        tint = scaled(color.outputs["Color"], math("ADD", math("ADD", 0.66, math("MULTIPLY", level, 0.44)),
                                                   math("MULTIPLY", random.outputs[2], 0.07)))
    elif shape == "flame":
        u = math("MULTIPLY", math("ADD", x, 1.0), 0.5)                              # 0 dole (kořen), 1 špička
        width = math("ADD", math("MULTIPLY", math("POWER", math("SUBTRACT", 1.0, u, clamp=True), 0.8), 0.92), 0.02)
        across = math("DIVIDE", y, width)
        body = math("SUBTRACT", 1.0, math("MULTIPLY", across, across), clamp=True)
        root = math("MULTIPLY", math("ADD", x, 1.0), 2.2, clamp=True)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value = 2.2
        noise.inputs["Detail"].default_value = 2.0
        lifted = nodes.new("ShaderNodeVectorMath")
        lifted.operation = "SUBTRACT"
        links.new(uv.outputs[0], lifted.inputs[0])
        shift = nodes.new("ShaderNodeCombineXYZ")
        links.new(math("MULTIPLY", age, 2.5), shift.inputs["X"])
        links.new(shift.outputs[0], lifted.inputs[1])
        links.new(lifted.outputs[0], noise.inputs["Vector"])
        links.new(math("MULTIPLY", seed, 23.0), noise.inputs["W"])
        shape_a = math("MULTIPLY", body, root)
        eroded = math("SUBTRACT", shape_a, math("MULTIPLY", math("SUBTRACT", noise.outputs["Fac"], 0.35), math("ADD", 0.25, u)))
        alpha = math("MULTIPLY", eroded, 3.0, clamp=True)                           # skoro ostrý okraj (kreslený plamen)
        core = math("MULTIPLY", math("POWER", body, 3.0), math("SUBTRACT", 1.0, u, clamp=True))
        bright = nodes.new("ShaderNodeVectorMath")
        bright.operation = "SCALE"
        links.new(color.outputs["Color"], bright.inputs[0])
        links.new(math("ADD", 1.0, math("MULTIPLY", core, 0.9)), bright.inputs["Scale"])
        tint = bright.outputs[0]
    elif shape == "ring":
        thick = math("MAXIMUM", param, 0.02)
        d = math("DIVIDE", math("SUBTRACT", r, math("SUBTRACT", 1.0, thick)), thick)
        band = math("SUBTRACT", 1.0, math("MULTIPLY", d, d), clamp=True)
        alpha = math("MULTIPLY", band, band)
    elif shape == "star":
        # třpyt: malé jasné jádro a čtyři tenké dlouhé paprsky (svislý delší), které se ke špičce zužují
        ax, ay = math("ABSOLUTE", x), math("ABSOLUTE", y)
        core = math("POWER", math("SUBTRACT", 1.0, math("MULTIPLY", r, 2.6), clamp=True), 2.0)
        haze = math("MULTIPLY", math("POWER", inside, 4.0), 0.22)
        reach_h = math("SUBTRACT", 1.0, math("DIVIDE", ax, 0.72), clamp=True)
        reach_v = math("SUBTRACT", 1.0, ay, clamp=True)
        ray_h = math("MULTIPLY", math("SUBTRACT", 1.0, math("DIVIDE", ay, math("ADD", math("MULTIPLY", reach_h, 0.075), 0.004)), clamp=True),
                     math("POWER", reach_h, 1.4))
        ray_v = math("MULTIPLY", math("SUBTRACT", 1.0, math("DIVIDE", ax, math("ADD", math("MULTIPLY", reach_v, 0.075), 0.004)), clamp=True),
                     math("POWER", reach_v, 1.4))
        alpha = math("MAXIMUM", math("MAXIMUM", core, haze), math("MAXIMUM", ray_h, ray_v))
    elif shape == "leaf":
        # list podél osy Y: špičatý nahoře i dole, šířka a nesouměrnost podle parametru (každý lístek jiný)
        half = math("ADD", 0.26, math("MULTIPLY", param, 0.34))
        skew = math("ADD", 1.0, math("MULTIPLY", y, math("SUBTRACT", math("MULTIPLY", seed, 0.9), 0.45)))
        body = math("POWER", math("SUBTRACT", 1.0, math("MULTIPLY", y, y), clamp=True), 0.75)
        width = math("MULTIPLY", math("MULTIPLY", half, body), skew)
        ax = math("ABSOLUTE", x)
        alpha = math("MULTIPLY", math("SUBTRACT", width, ax), 16.0, clamp=True)
        vein = math("SUBTRACT", 1.0, math("MULTIPLY", math("SUBTRACT", 1.0, math("MULTIPLY", ax, 16.0), clamp=True), 0.3))
        fold = math("ADD", 0.88, math("MULTIPLY", math("MULTIPLY", x, 30.0, clamp=True), 0.2))       # půlky listu jinak nasvícené
        side = math("ADD", 0.92, math("MULTIPLY", y, 0.12))
        tint = scaled(color.outputs["Color"], math("MULTIPLY", math("MULTIPLY", vein, fold), side))
    elif shape == "bubble":
        d = math("DIVIDE", math("SUBTRACT", r, 0.84), 0.09)
        rim = math("SUBTRACT", 1.0, math("MULTIPLY", d, d), clamp=True)
        body = math("MULTIPLY", math("MULTIPLY", math("SUBTRACT", 0.86, r), 30.0, clamp=True),
                    math("ADD", 0.42, math("MULTIPLY", math("MULTIPLY", r, r), 0.3)))
        hx, hy = math("ADD", x, 0.34), math("SUBTRACT", y, 0.38)
        spot = math("MULTIPLY", math("SUBTRACT", 0.05, math("ADD", math("MULTIPLY", hx, hx), math("MULTIPLY", math("MULTIPLY", hy, hy), 1.8))),
                    60.0, clamp=True)
        gx, gy = math("SUBTRACT", x, 0.36), math("ADD", y, 0.42)
        glint = math("MULTIPLY", math("MULTIPLY", math("SUBTRACT", 0.012, math("ADD", math("MULTIPLY", gx, gx), math("MULTIPLY", gy, gy))),
                                      120.0, clamp=True), 0.6)
        shine = math("MAXIMUM", spot, glint)
        alpha = math("MAXIMUM", math("MAXIMUM", body, math("MULTIPLY", rim, 0.95)), shine)
        tone = math("ADD", math("ADD", 0.5, math("MULTIPLY", math("MULTIPLY", r, r), 0.45)), math("MULTIPLY", rim, 0.45))
        tint = blended(scaled(color.outputs["Color"], tone), (1.0, 1.0, 1.0, 1.0), shine)
    elif shape == "drop":
        # hlava kapky vpředu (+X), ocásek vzadu; ostrý obrys, odlesk nahoře, tmavší spodek
        head = math("SQRT", math("SUBTRACT", 1.0, math("POWER", math("DIVIDE", math("SUBTRACT", x, 0.4), 0.58), 2.0), clamp=True))
        tail = math("POWER", math("DIVIDE", math("ADD", x, 1.0), 1.5, clamp=True), 1.35)
        width = math("MULTIPLY", math("MINIMUM", head, tail), 0.56)
        alpha = math("MULTIPLY", math("SUBTRACT", width, math("ABSOLUTE", y)), 14.0, clamp=True)
        hx, hy = math("SUBTRACT", x, 0.42), math("SUBTRACT", y, 0.2)
        spot = math("MULTIPLY", math("SUBTRACT", 0.035, math("ADD", math("MULTIPLY", hx, hx), math("MULTIPLY", hy, hy))), 80.0, clamp=True)
        tone = math("ADD", 0.86, math("MULTIPLY", math("DIVIDE", y, math("MAXIMUM", width, 0.05)), 0.24))
        tint = blended(scaled(color.outputs["Color"], tone), (1.0, 1.0, 1.0, 1.0), math("MULTIPLY", spot, 0.9))
    elif shape == "rune":
        from . import fx
        atlas, count = fx.rune_atlas()
        tex = nodes.new("ShaderNodeTexImage")
        tex.image, tex.interpolation, tex.extension = atlas, "Linear", "EXTEND"
        uvs = nodes.new("ShaderNodeSeparateXYZ")
        links.new(uv.outputs[0], uvs.inputs[0])
        index = math("FLOOR", math("ADD", param, 0.5))
        where = nodes.new("ShaderNodeCombineXYZ")
        links.new(math("DIVIDE", math("ADD", index, math("MINIMUM", math("MAXIMUM", uvs.outputs["X"], 0.01), 0.99)), float(count)),
                  where.inputs["X"])
        links.new(uvs.outputs["Y"], where.inputs["Y"])
        links.new(where.outputs[0], tex.inputs["Vector"])
        parts = nodes.new("ShaderNodeSeparateColor")
        links.new(tex.outputs["Color"], parts.inputs[0])
        crisp, halo = parts.outputs[0], parts.outputs[1]
        # rozpad: od stáří 0,7 mizí kousky glyfu podle šumu, záře doznívá
        noise = nodes.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value = 9.0
        noise.inputs["Detail"].default_value = 0.0
        links.new(uv.outputs[0], noise.inputs["Vector"])
        links.new(math("MULTIPLY", seed, 31.0), noise.inputs["W"])
        gone = math("MULTIPLY", math("SUBTRACT", age, 0.7), 3.4, clamp=True)
        keep = math("MULTIPLY", math("SUBTRACT", math("ADD", noise.outputs["Fac"], 0.32), gone), 30.0, clamp=True)
        crisp = math("MULTIPLY", crisp, keep)
        halo = math("MULTIPLY", halo, math("SUBTRACT", 1.0, math("MULTIPLY", gone, 0.7)))
        alpha = math("MAXIMUM", crisp, math("MULTIPLY", halo, 0.5))
        tint = blended(color.outputs["Color"], (1.0, 1.0, 1.0, 1.0), math("MULTIPLY", crisp, 0.55))
    else:  # band
        across = math("SUBTRACT", 1.0, math("MULTIPLY", y, y), clamp=True)
        alpha = math("POWER", across, 1.5)
    total = math("MULTIPLY", alpha, color.outputs["Alpha"])
    if blend == "lit":
        _finish(mat, _lit(mat, tint, "soft"), total, blended=True)
    else:
        _finish(mat, tint, total, blended=True, additive=(blend == "add"))
    mat.use_transparency_overlap = True
    if not fog:
        look = next(n for n in nodes if n.type == "GROUP" and n.node_tree and n.node_tree.name == "FilmLook")
        links.new(look.inputs["Color"].links[0].from_socket, look.outputs["Color"].links[0].to_socket)
    return mat


def cut_material(image_path: Path, name: str | None = None, anchor=None, height: float = 1.5):
    """Kreslený výřez (loutka, herní sprite): ostré pixely, průhlednost z obrázku, barva × tint.

    Navíc filmové světlo: hrana obrácená ke světlu svítí (protisvětlo) a postava odspodu mírně tmavne.
    anchor = objekt, od jehož počátku se měří výška (u loutky její kořen).
    """
    name = name or "FilmCut_" + image_path.stem
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = _new_material(name)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    image = bpy.data.images.load(str(image_path), check_existing=True)
    image.alpha_mode = "STRAIGHT"
    uv = nodes.new("ShaderNodeUVMap")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image, tex.interpolation, tex.extension = image, "Closest", "CLIP"
    links.new(uv.outputs[0], tex.inputs["Vector"])
    tint = nodes.new("ShaderNodeRGB")
    tint.name = "tint"
    tint.outputs[0].default_value = (1, 1, 1, 1)
    toned = nodes.new("ShaderNodeMix")
    toned.data_type, toned.blend_type = "RGBA", "MULTIPLY"
    toned.inputs["Factor"].default_value = 1.0
    links.new(tex.outputs["Color"], toned.inputs["A"])
    links.new(tint.outputs[0], toned.inputs["B"])
    # tmavnutí odspodu: postava stojí na zemi, světlo jde shora
    coord = nodes.new("ShaderNodeTexCoord")
    coord.name = "anchor"
    coord.object = anchor
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coord.outputs["Object"], split.inputs[0])
    rise = nodes.new("ShaderNodeMapRange")
    rise.name = "ground_shade"
    rise.inputs["From Min"].default_value, rise.inputs["From Max"].default_value = 0.0, height * 0.55
    rise.inputs["To Min"].default_value, rise.inputs["To Max"].default_value = 0.62, 1.0
    links.new(split.outputs["Z"], rise.inputs["Value"])
    shaded = nodes.new("ShaderNodeMix")
    shaded.data_type, shaded.blend_type = "RGBA", "MULTIPLY"
    shaded.inputs["Factor"].default_value = 1.0
    links.new(toned.outputs["Result"], shaded.inputs["A"])
    links.new(rise.outputs["Result"], shaded.inputs["B"])
    # protisvětlo: kde směrem ke světlu už kresba končí, tam hrana svítí
    shift = nodes.new("ShaderNodeCombineXYZ")
    shift.name = "rim_dir"
    moved = nodes.new("ShaderNodeVectorMath")
    links.new(uv.outputs[0], moved.inputs[0])
    links.new(shift.outputs[0], moved.inputs[1])
    probe = nodes.new("ShaderNodeTexImage")
    probe.image, probe.interpolation, probe.extension = image, "Closest", "CLIP"
    links.new(moved.outputs[0], probe.inputs["Vector"])
    edge = nodes.new("ShaderNodeMath")
    edge.operation = "SUBTRACT"
    edge.use_clamp = True
    links.new(tex.outputs["Alpha"], edge.inputs[0])
    links.new(probe.outputs["Alpha"], edge.inputs[1])
    power = nodes.new("ShaderNodeMath")
    power.name, power.operation = "rim_amount", "MULTIPLY"
    power.inputs[1].default_value = 0.0
    links.new(edge.outputs[0], power.inputs[0])
    rim = nodes.new("ShaderNodeRGB")
    rim.name = "rim_color"
    rimmed = nodes.new("ShaderNodeMix")
    rimmed.data_type = "RGBA"
    links.new(power.outputs[0], rimmed.inputs["Factor"])
    links.new(shaded.outputs["Result"], rimmed.inputs["A"])
    links.new(rim.outputs[0], rimmed.inputs["B"])
    flash = nodes.new("ShaderNodeMix")
    flash.name, flash.data_type = "flash", "RGBA"
    flash.inputs["Factor"].default_value = 0.0
    flash.inputs["B"].default_value = (1, 1, 1, 1)
    links.new(rimmed.outputs["Result"], flash.inputs["A"])
    fade = nodes.new("ShaderNodeMath")
    fade.name, fade.operation = "fade", "MULTIPLY"
    fade.inputs[1].default_value = 1.0
    links.new(tex.outputs["Alpha"], fade.inputs[0])
    _finish(mat, flash.outputs["Result"], fade.outputs[0])
    mat["size"] = list(image.size)
    return mat


def set_rim(mat, rim: tuple, flip: int = 1) -> None:
    """Zapíše do výřezu protisvětlo scény. rim = (úhel na plátně ve stupních, barva, síla, šířka v pixelech)."""
    angle, color, amount, width = rim
    nodes = mat.node_tree.nodes
    w, h = mat["size"]
    nodes["rim_dir"].inputs[0].default_value = math.cos(math.radians(angle)) * width / w * flip
    nodes["rim_dir"].inputs[1].default_value = math.sin(math.radians(angle)) * width / h
    nodes["rim_color"].outputs[0].default_value = col(color)
    nodes["rim_amount"].inputs[1].default_value = amount


def quad_mesh(name: str, x0: float, z0: float, x1: float, z1: float, uv=(0, 0, 1, 1)):
    """Svislý obdélník v rovině XZ (kouká k -Y). uv = (u0, v0, u1, v1)."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new(name="UVMap")
    u0, v0, u1, v1 = uv
    for loop, pair in zip(layer.data, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        loop.uv = pair
    return mesh


def paint(mesh, color) -> None:
    """Obarví celou síť jednou barvou do vrstvy Color, kterou čtou materiály."""
    layer = mesh.color_attributes.get("Color") or mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    layer.data.foreach_set("color", np.tile(np.array(col(color), dtype=np.float32), len(mesh.loops)))


class Stage:
    """Jedno filmové plátno: scéna, kamera, světla a všechno, co se v ní hýbe."""

    def __init__(self, width: int = 1280, height: int = 544, fps: int | None = None, samples: int = 16, scale: float = 1.0) -> None:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = scene = bpy.context.scene
        fps = fps or int(os.environ.get("CINE_FPS", "24"))
        self.fps, self.time, self.dt = fps, 0.0, 1.0 / fps
        width, height = int(width * scale) // 2 * 2, int(height * scale) // 2 * 2
        self.tickers: list = []     # objekty s tick(stage), volají se před vykreslením (loutky, částice)
        self.finishers: list = []   # objekty s finish(stage): úplně nakonec, těsně před vykreslením (tráva kolem kamery)
        self.film = os.environ.get("CINE_PLAIN", "1") == "0"          # zadavatel chce prostředí jako ve hře; 0 = malované povrchy a sochaná zeleň
        self.cuts: list = []        # výřezy, kterým Stage nastavuje společný tint
        self.events: list = []      # co se ve filmu stalo (kroky, dopady, kouzla) – podle nich se míchá zvuk
        self.trace: list = []       # záznam každého snímku (kamera, střih, klouby postav) pro kontrolu pohybu
        self.wanted = None          # čísla snímků, které se v tomto běhu kreslí (None = všechny), viz drawn()
        self.is_cut = True          # právě tento snímek začíná nový záběr (střih); první snímek je střih vždy
        self.shot_cuts: list = []   # časy střihů
        self._cam_last, self._cam_step, self._cut_asked, self._notes = None, (0.0, 0.0), False, {}
        self.cam_shift = Vector((0, 0, 0))
        self.rim = (60.0, "cream", 0.0, 3.0)
        self._library: dict[str, object] = {}
        render = scene.render
        render.engine = "BLENDER_EEVEE"
        render.resolution_x, render.resolution_y, render.resolution_percentage = width, height, 100
        render.fps = fps
        render.filter_size = 0.9
        render.image_settings.file_format = "PNG"
        render.image_settings.color_mode = "RGB"
        render.image_settings.compression = 20
        render.use_file_extension = True
        scene.eevee.taa_render_samples = samples
        # Výchozích 512 MB na stíny nestačí: u velkých scén Blender jen vypíše „Shadow buffer full" a část stínů vynechá.
        # Poloviční hustota mapy stínů je na pohled stejná (42 dB) a kreslí se skoro dvakrát rychleji.
        scene.eevee.shadow_pool_size, scene.eevee.shadow_resolution_scale = "1024", 0.5
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.display_settings.display_device = "sRGB"
        cam_data = bpy.data.cameras.new("camera")
        cam_data.clip_start, cam_data.clip_end = 0.05, 900.0
        self.cam = bpy.data.objects.new("camera", cam_data)
        scene.collection.objects.link(self.cam)
        scene.camera = self.cam
        sun_data = bpy.data.lights.new("sun", "SUN")
        sun_data.angle = math.radians(2.6)         # polostín: u nohou ostrý, s výškou předmětu měkne
        self.sun_obj = bpy.data.objects.new("sun", sun_data)
        scene.collection.objects.link(self.sun_obj)
        self._world()
        from . import look
        self.actor_lights = look.HeroLight()
        self.look = _look_group()
        self.toon = toon_material()
        self._overlay()
        self.storms: list = []      # blesky scény (vfx.Lightning): mraky podle nich na okamžik zesvětlají
        self.contrast()
        self.sun()
        self.sky("sky", "ice")
        self.camera((0, -10, 2), (0, 0, 1))

    # ---- svět -------------------------------------------------------------------------------
    def _world(self) -> None:
        world = bpy.data.worlds.new("world")
        world.use_nodes = True
        self.scene.world = world
        # obloha nesvítí (světlo je v materiálech): vytahovat z ní v každém snímku slunce se stíny by zdvojnásobilo čas
        world.sun_threshold, world.use_sun_shadow, world.probe_resolution = 0.0, False, "128"
        nodes, links = world.node_tree.nodes, world.node_tree.links
        nodes.clear()
        coord = nodes.new("ShaderNodeTexCoord")
        split = nodes.new("ShaderNodeSeparateXYZ")
        links.new(coord.outputs["Generated"], split.inputs[0])
        span = nodes.new("ShaderNodeMapRange")
        span.inputs["From Min"].default_value, span.inputs["From Max"].default_value = -0.02, 0.6
        links.new(split.outputs["Z"], span.inputs["Value"])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.name = "sky"
        ramp.color_ramp.elements.new(0.45)
        links.new(span.outputs["Result"], ramp.inputs[0])
        path = nodes.new("ShaderNodeLightPath")
        pick = nodes.new("ShaderNodeMix")
        pick.data_type = "RGBA"
        pick.inputs["A"].default_value = (0, 0, 0, 1)      # obloha nesvítí, světlo řídí materiály
        links.new(path.outputs["Is Camera Ray"], pick.inputs["Factor"])
        links.new(self._paint_sky(links, coord.outputs["Generated"], split.outputs["Z"], ramp), pick.inputs["B"])
        back = nodes.new("ShaderNodeBackground")
        links.new(pick.outputs["Result"], back.inputs["Color"])
        out = nodes.new("ShaderNodeOutputWorld")
        links.new(back.outputs[0], out.inputs["Surface"])

    def _paint_sky(self, links, way, height, ramp):
        """Malovaná obloha: přechod z rampy, záře u slunce a tahy mraků ve třech tónech, u obzoru zploštělé perspektivou."""
        from .surface import Net
        net = Net(self.scene.world.node_tree)
        sun, warm, edge = net.node("ShaderNodeCombineXYZ"), net.node("ShaderNodeRGB"), net.node("ShaderNodeRGB")
        power, amount = net.node("ShaderNodeValue"), net.node("ShaderNodeValue")
        sun.name, warm.name, edge.name, power.name, amount.name = "sun_way", "sun_glow", "horizon", "glow_power", "clouds"
        power.outputs[0].default_value = amount.outputs[0].default_value = 0.0
        near = net.math("MAXIMUM", net.vec("DOT_PRODUCT", way, sun.outputs[0], value=True), 0.0)
        halo = net.math("ADD", net.math("MULTIPLY", net.math("POWER", near, 5.0), 0.4), net.math("MULTIPLY", net.math("POWER", near, 60.0), 0.6))
        base = net.vec("ADD", ramp.outputs["Color"], net.vec("SCALE", warm.outputs[0], scale=net.math("MULTIPLY", halo, power.outputs[0])))
        # rovina mraků nad krajinou: směr pohledu se promítne na strop, u obzoru se tahy zploští a zhustí
        rise = net.math("ADD", net.math("MAXIMUM", height, 0.0), 0.16)
        flat = net.vec("SCALE", net.vec("MULTIPLY", way, (0.62, 1.0, 0.0)), scale=net.math("DIVIDE", 1.0, rise))
        shape = net.node("ShaderNodeTexNoise", noise_dimensions="2D")
        for key, value in (("Scale", 1.15), ("Detail", 4.0), ("Roughness", 0.52), ("Distortion", 0.35)):
            shape.inputs[key].default_value = value
        links.new(flat, shape.inputs["Vector"])
        thick = shape.outputs["Fac"]
        body = 0.0
        for low, high in ((0.52, 0.545), (0.585, 0.605), (0.65, 0.668)):
            body = net.math("ADD", body, net.math("MULTIPLY", net.step(thick, low, high), 0.33))
        body = net.math("MULTIPLY", net.math("MULTIPLY", body, amount.outputs[0]), net.step(height, 0.0, 0.12))
        return net.mix(base, net.vec("ADD", net.vec("SCALE", base, scale=0.86), net.vec("SCALE", edge.outputs[0], scale=0.46)), body)

    def painted_clouds(self, amount: float = 0.6) -> None:
        """Malované mraky na obloze: 0 = čisto, 1 = zataženo tahy přes celou oblohu."""
        self.scene.world.node_tree.nodes["clouds"].outputs[0].default_value = amount

    def sky_colors(self) -> tuple:
        """Barva obzoru a vrcholu oblohy (lineární RGB) – pozadí a světla postav se podle nich ladí."""
        ramp = self.scene.world.node_tree.nodes["sky"].color_ramp
        return tuple(ramp.elements[0].color[:3]), tuple(ramp.elements[-1].color[:3])

    def mood(self, name: str, power: float = 1.0) -> None:
        """Nálada celého záběru (film/look.py MOODS): golden_morning, forest_dusk, moonlit, firelit, storm, cave, ice, ember,
        arcane. Nastaví slunce, stín, oblohu, mlhu, ladění i světla postav; power = síla slunce."""
        from . import look
        look.mood(self, name, power)

    def hero_light(self, subject=None, mood: str | None = None, key: float | None = None, rim: float | None = None,
                   fill: float | None = None, side: str | None = None) -> None:
        """Světla, která se drží postav: klíč, obrys proti pozadí a výplň. subject = postava (nebo seznam), na kterou se
        soustředí (ostatní dostanou třetinu), mood = barvy podle nálady, key/rim/fill = násobek síly (1 = výchozí,
        0 = vypnout), side = ze které strany svítí obrys ("left", "right", "auto")."""
        from . import look
        look.hero_light(self, subject, mood, key, rim, fill, side)

    def sky(self, horizon, top, middle=None) -> None:
        """Barvy oblohy od obzoru nahoru. Mlha dostane barvu obzoru."""
        ramp = self.scene.world.node_tree.nodes["sky"].color_ramp
        middle = middle if middle is not None else mix(horizon, top, 0.5)
        for element, color in zip(ramp.elements, (horizon, middle, top)):
            element.color = col(color)
        self.look.nodes["fog_color"].outputs[0].default_value = col(horizon)

    def fog(self, amount: float = 0.6, start: float = 20.0, end: float = 140.0, color=None) -> None:
        nodes = self.look.nodes
        nodes["fog_amount"].inputs[1].default_value = amount
        nodes["fog_range"].inputs["From Min"].default_value = start
        nodes["fog_range"].inputs["From Max"].default_value = end
        if color is not None:
            nodes["fog_color"].outputs[0].default_value = col(color)

    def ground_mist(self, amount: float = 0.3, floor: float = 0.0, height: float = 3.0, start: float = 7.0, end: float = 30.0) -> None:
        """Přízemní opar v dálce: amount = kolik ho je nejvýš, floor = výška země, height = kam sahá (m), start a end =
        od jaké a do jaké vzdálenosti houstne. Barvu má jako mlha. Location ho zapíná sama (place.film)."""
        low, away = self.look.nodes["mist_height"], self.look.nodes["mist_range"]
        low.inputs["From Min"].default_value, low.inputs["From Max"].default_value = floor, floor + height
        low.inputs["To Min"].default_value = amount
        away.inputs["From Min"].default_value, away.inputs["From Max"].default_value = start, end

    def grade(self, color=(1, 1, 1)) -> None:
        """Celkové zabarvení záběru (noc, západ slunce, vzpomínka)."""
        self.look.nodes["grade"].outputs[0].default_value = col(color)

    def contrast(self, black: float = 0.0, white: float = 1.0) -> None:
        """Rozsah obrazu: black = lineární jas, který se stáhne na černou, white = jas, který bude bílá. Vlhký vzduch
        a barevné stíny jinak zvednou nejtmavší místa a den vypadá „pod mlhou“. Nastavuje ho Location.daylight()
        a night(); platí pro celý obraz (i pro snímky --stills)."""
        view = self.scene.view_settings
        view.use_curve_mapping = black > 0.0 or white != 1.0
        curve = view.curve_mapping
        curve.black_level, curve.white_level = (black,) * 3, (white,) * 3
        curve.update()

    def sun(self, azimuth: float = 35.0, height: float = 50.0, color="cream", power: float = 1.0,
            ambient=(0.42, 0.38, 0.55), gain: float = 1.0) -> None:
        """Slunce: odkud svítí (stupně, 0 = od +X, proti směru hodin) a jak vysoko. ambient = barva stínu.

        power rozhoduje, které plochy dostanou plný tón a které polostín (plný tón od jasu 0,42: při power 1 a bílém
        slunci plochy natočené ke slunci do 47°). gain pak výsledek slunce násobí, aniž by tóny posunul: pod 1
        ztlumí celé slunce (noc, zataženo), nad 1 přidá kontrast proti stínu."""
        a, h = math.radians(azimuth), math.radians(height)
        towards = Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
        self.sun_obj.rotation_euler = towards.to_track_quat("Z", "Y").to_euler()
        self.sun_obj.data.color = col(color)[:3]
        self.sun_obj.data.energy = math.pi * 0.62 * power
        nodes = _rig_group().nodes
        nodes["ambient"].outputs[0].default_value = col(ambient)
        nodes["sun_gain"].outputs[0].default_value = gain

    def cloud_shadow(self, amount: float = 0.0, offset=(0.0, 0.0), size: float = 40.0, coverage: float = 0.35) -> None:
        """Stíny mraků na krajině: měkké skvrny, které slunce ztlumí o amount (0 = žádné, 0,6 = zřetelné).
        offset = posun vzoru v metrech (plynutí), size = velikost skvrn v metrech, coverage = podíl plochy ve stínu."""
        nodes = _rig_group().nodes
        nodes["cloud_amount"].outputs[0].default_value = amount
        k = 1.0 / max(1.0, size)
        nodes["cloud_drift"].inputs[1].default_value = (k, k, 0.0)
        nodes["cloud_drift"].inputs[2].default_value = (-offset[0] * k, -offset[1] * k, 0.0)
        edge = 0.5 + (0.5 - max(0.05, min(0.95, coverage))) * 0.5
        nodes["cloud_cover"].inputs["From Min"].default_value = edge - 0.03
        nodes["cloud_cover"].inputs["From Max"].default_value = edge + 0.04

    def rimlight(self, azimuth: float = 200.0, height: float = 25.0, color="ice", power: float = 0.5) -> None:
        """Protisvětlo: druhé světlo bez stínů, obvykle zezadu proti kameře. Oddělí postavy od pozadí."""
        if not hasattr(self, "rim_obj"):
            data = bpy.data.lights.new("rim", "SUN")
            data.use_shadow = False
            data.diffuse_factor = data.specular_factor = 0.0       # počítá se v materiálu (FilmRig), ne v Blenderu
            self.rim_obj = bpy.data.objects.new("rim", data)
            self.scene.collection.objects.link(self.rim_obj)
        a, h = math.radians(azimuth), math.radians(height)
        towards = Vector((math.cos(a) * math.cos(h), math.sin(a) * math.cos(h), math.sin(h)))
        self.rim_obj.rotation_euler = towards.to_track_quat("Z", "Y").to_euler()
        self.rim_obj.data.color = col(color)[:3]
        self.rim_obj.data.energy = math.pi * 0.62 * power

    def wind(self, objects, strength: float = 1.0) -> None:
        """Rozhýbe stromy, praporky nebo cedule: budou se lehce kývat ve větru."""
        self.tickers.append(_Wind(list(objects), strength))

    def tint(self, color=(1, 1, 1)) -> None:
        """Zabarvení všech kreslených výřezů, aby seděly do světla scény."""
        for mat in self.cuts:
            mat.node_tree.nodes["tint"].outputs[0].default_value = col(color)

    def backlight(self, angle: float = 60.0, color="cream", amount: float = 0.85, width: float = 3.0) -> None:
        """Protisvětlo na postavách: odkud na plátně svítí (0 = zprava, 90 = shora, 180 = zleva) a jak silně."""
        self.rim = (angle, color, amount, width)

    def day_level(self) -> float:
        """Jak moc je den: 0 = noc, 1 = plné slunce (zataženo a podvečer mezi tím). Počítá se z jasu a síly slunce
        scény. Efekty podle toho tlumí svá světla – oheň ve slunečném dni okolí neobarví, v noci je hlavním světlem."""
        sun = self.sun_obj.data
        bright = 0.2126 * sun.color[0] + 0.7152 * sun.color[1] + 0.0722 * sun.color[2]
        tone = bright * sun.energy / math.pi * _rig_group().nodes["sun_gain"].outputs[0].default_value
        return max(0.0, min(1.0, (tone - 0.2) / 0.5))

    def lamp(self, at, color="amber", power: float = 60.0, radius: float = 0.2):
        """Bodové světlo (lucerna, oheň, kouzlo). Vrací objekt, energii jde měnit přes .data.energy."""
        data = bpy.data.lights.new("lamp", "POINT")
        data.color, data.energy, data.shadow_soft_size = col(color)[:3], power, radius
        data.specular_factor = 0.0              # lesklá složka patří masce stínu slunce (FilmRig)
        obj = bpy.data.objects.new("lamp", data)
        obj.location = at
        self.scene.collection.objects.link(obj)
        return obj

    # ---- stavba kulis -----------------------------------------------------------------------
    def add(self, name: str, mesh, material=None, at=(0, 0, 0), shadow: bool = True):
        obj = bpy.data.objects.new(name, mesh)
        if mesh is not None and material is not None:
            mesh.materials.append(material)
        obj.location = at
        obj.visible_shadow = shadow
        self.scene.collection.objects.link(obj)
        return obj

    def model(self, name: str, at=(0, 0, 0), rot: float = 0.0, scale=1.0):
        """Postaví model ze hry (game/assets/models/<name>.glb). rot ve stupních kolem svislé osy. Stromy, keře a kameny
        se ve filmu vykreslí v lepší podobě (film/flora.py); film=False na plátně nebo CINE_PLAIN=1 to vypne."""
        library = self._library.get(name)
        if library is None:
            path = MODELS / f"{name}.glb"
            if not path.exists():
                raise FileNotFoundError(f"Model {name}.glb ve hře není.")
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=str(path))
            library = bpy.data.collections.new("lib_" + name)
            for obj in set(bpy.data.objects) - before:
                for owner in list(obj.users_collection):
                    owner.objects.unlink(obj)
                library.objects.link(obj)
                if obj.type == "MESH":
                    if "Color" not in obj.data.color_attributes:
                        base = obj.data.materials[0] if obj.data.materials else None
                        node = base.node_tree.nodes.get("Principled BSDF") if base else None
                        paint(obj.data, tuple(node.inputs["Base Color"].default_value) if node else "ash")
                    obj.data.materials.clear()
                    obj.data.materials.append(self.toon)
            self._library[name] = library
        holder = bpy.data.objects.new(name, None)
        holder.instance_type, holder.instance_collection = "COLLECTION", library
        holder.location, holder.rotation_euler = at, (0, 0, math.radians(rot))
        holder.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        self.scene.collection.objects.link(holder)
        self._film_variant(name, holder)
        return holder

    def _film_variant(self, name: str, holder) -> None:
        """Herní strom, keř nebo kámen uvidí jen výpočty scén (paprsky), do obrazu se vykreslí jeho filmová varianta."""
        from . import flora
        if not self.film or name not in flora.VARIANTS or not flora.ready():
            return
        kind = flora.variant(name, holder.location)
        key = f"both:{kind}"
        if key not in self._library:
            both = self._library[key] = bpy.data.collections.new(key)
            for obj in self._library[name].objects:
                plain = obj.copy()
                plain.hide_render = True
                both.objects.link(plain)
            both.objects.link(flora.library(self, kind).objects[0])
        holder.instance_collection = self._library[key]

    def box(self, size=(1, 1, 1), at=(0, 0, 0), color="ash", rot: float = 0.0, lit: bool = True):
        """Kvádr z palety, střed dole uprostřed. Stavebnice pro nábytek, zdi, schody."""
        sx, sy, sz = (s / 2 for s in size)
        verts = [(x, y, z) for z in (0, sz * 2) for y in (-sy, sy) for x in (-sx, sx)]
        faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        mesh = bpy.data.meshes.new("box")
        mesh.from_pydata(verts, [], faces)
        paint(mesh, color)
        obj = self.add("box", mesh, self.toon if lit else flat_material("FilmFlatSolid"), at)
        obj.rotation_euler = (0, 0, math.radians(rot))
        return obj

    def ground(self, size: float = 160.0, cells: int = 64, color=None, height=None, center=(0, 0)):
        """Terén z plošek. color(x, y) vrací jméno barvy z palety, height(x, y) výšku. Obojí je volitelné."""
        step = size / cells
        xs = np.linspace(-size / 2, size / 2, cells + 1) + center[0]
        ys = np.linspace(-size / 2, size / 2, cells + 1) + center[1]
        verts = [(x, y, height(x, y) if height else 0.0) for y in ys for x in xs]
        faces, colors = [], []
        for j in range(cells):
            for i in range(cells):
                a = j * (cells + 1) + i
                faces.append((a, a + 1, a + cells + 2, a + cells + 1))
                name = color(xs[i] + step / 2, ys[j] + step / 2) if callable(color) else (color or "leaf")
                colors.append(col(name))
        mesh = bpy.data.meshes.new("ground")
        mesh.from_pydata(verts, [], faces)
        layer = mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        layer.data.foreach_set("color", np.repeat(np.array(colors, dtype=np.float32), 4, axis=0).ravel())
        return self.add("ground", mesh, self.toon)

    def water_material(self, deep="ocean", light="sky", foam="ice", scale: float = 0.25):
        """Materiál hladiny s pruhy, které se pomalu posouvají."""
        mat = _new_material("FilmWater")
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        coord = nodes.new("ShaderNodeNewGeometry")
        drift = nodes.new("ShaderNodeVectorMath")
        drift.name = "drift"
        links.new(coord.outputs["Position"], drift.inputs[0])
        stretch = nodes.new("ShaderNodeVectorMath")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = (scale * 0.35, scale, scale)
        links.new(drift.outputs[0], stretch.inputs[0])
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0
        noise.inputs["Detail"].default_value = 1.0
        links.new(stretch.outputs[0], noise.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.0, col(deep)
        ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.52, col(light)
        ramp.color_ramp.elements.new(0.66).color = col(foam)
        links.new(noise.outputs["Fac"], ramp.inputs[0])
        _finish(mat, _lit(mat, ramp.outputs["Color"]))
        self.tickers.append(_Drift(mat))
        return mat

    def water(self, size=(80, 80), at=(0, 0, 0), deep="ocean", light="sky", foam="ice", scale: float = 0.25):
        """Vodní hladina s pruhy, které se pomalu posouvají."""
        mesh = bpy.data.meshes.new("water")
        sx, sy = size[0] / 2, size[1] / 2
        mesh.from_pydata([(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)], [], [(0, 1, 2, 3)])
        return self.add("water", mesh, self.water_material(deep, light, foam, scale), at, shadow=False)

    # ---- kamera a obraz ---------------------------------------------------------------------
    def camera(self, at, look_at, fov: float = 40.0, roll: float = 0.0) -> None:
        """Postaví kameru. fov = vodorovný zorný úhel ve stupních, roll = naklonění."""
        at, look_at = Vector(at) + self.cam_shift, Vector(look_at) + self.cam_shift
        quat = (look_at - at).to_track_quat("-Z", "Y")
        self.cam.matrix_world = Matrix.Translation(at) @ quat.to_matrix().to_4x4() @ Matrix.Rotation(
            math.radians(roll), 4, "Z")
        self.cam.data.sensor_fit = "HORIZONTAL"
        self.cam.data.angle = math.radians(fov)

    def focus(self, distance: float | None, fstop: float = 1.4) -> None:
        """Hloubka ostrosti: zaostří na vzdálenost od kamery, zbytek rozmaže. None = všechno ostré."""
        dof = self.cam.data.dof
        dof.use_dof = distance is not None
        if distance is not None:
            dof.focus_distance, dof.aperture_fstop = distance, fstop

    def drawn(self, t: float) -> bool:
        """Kreslí se snímek v čase t, nebo se jen počítá pohyb? (Film se dělí na běhy a každý počítá pózy od nuly.)"""
        return self.wanted is None or round(t * self.fps) in self.wanted

    def pulse(self, every: int = 1) -> bool:
        """Pravda jednou za every/24 s, ať film běží na kolika chce snímcích: částice přidávané „každý snímek" by jinak
        při 60 snímcích za sekundu přibývaly 2,5krát rychleji. Místo `int(t * 24) % 2 == 0` se píše `st.pulse(2)`."""
        k = int(self.now * 24 + 1e-4)
        return k % every == 0 and (self.now <= 0 or int((self.now - 1.0 / self.fps) * 24 + 1e-4) != k)

    def count(self, rate: float) -> int:
        """Kolik částic přidat v tomto snímku, aby jich za vteřinu bylo rate (celé číslo, zbytek se přenese dál)."""
        return int(rate * self.now + 1e-4) - int(rate * max(0.0, self.now - 1.0 / self.fps) + 1e-4)

    def frames24(self, n: int) -> int:
        """Počet snímků, které trvají stejně dlouho jako n snímků při 24 sn./s (délky ocasů a stop)."""
        return max(1, round(n * self.fps / 24))

    def begin(self, t: float) -> None:
        """Před frame() scény: loutky se vrátí do výchozí pózy, aby se pózy nepřelévaly mezi snímky."""
        self.now, self._cut_asked, self._notes = t, False, {}
        for item in self.tickers:
            if hasattr(item, "reset"):
                item.reset()

    # ---- události a záznam --------------------------------------------------------------------
    def emit(self, kind: str, pos=None, strength: float = 1.0, t: float | None = None, **info) -> dict:
        """Ohlásí událost filmu (krok, dopad, kouzlo, řev…). Čas t je okamžik dopadu či vrcholu, ne začátek zvuku.

        Události se ukládají do events.json a míchá se podle nich zvuk – zvuky se proto nepíšou ručně podle času,
        ale hlásí je to, co se ve scéně opravdu stalo. pos = místo ve světě (hlasitost a strana podle kamery).
        """
        event = {"t": round(self.now if t is None else t, 4), "kind": kind, "strength": round(float(strength), 3),
                 "pos": [round(v, 3) for v in Vector(pos)] if pos is not None else None, **info}
        self.events.append(event)
        return event

    def cut(self) -> None:
        """Scéna hlásí střih v tomto snímku (kamera skočila do nového záběru). Většinou se pozná sám."""
        self._cut_asked = True

    def note(self, group: str, name: str, data) -> None:
        """Přidá do záznamu snímku údaj pro kontrolu pohybu, např. note("actors", "hero", {...})."""
        self._notes.setdefault(group, {})[name] = data

    def _watch_camera(self) -> None:
        """Pozná střih podle skoku kamery a zapíše kameru do záznamu snímku."""
        at = self.cam.matrix_world.translation.copy()
        _, _, forward = self.camera_axes()
        cut = self._cut_asked or self._cam_last is None
        if self._cam_last is not None:
            move = (at - self._cam_last[0]).length
            turn = math.degrees(forward.angle(self._cam_last[1], 0.0))
            was_move, was_turn = self._cam_step
            cut = cut or (move > 0.5 and move > 6.0 * was_move + 0.05) or (turn > 8.0 and turn > 6.0 * was_turn + 1.0)
            self._cam_step = (0.0, 0.0) if cut else (move, turn)
        self._cam_last, self.is_cut = (at, forward.copy()), cut
        if cut:
            self.shot_cuts.append(round(self.time, 4))

    def _overlay(self) -> None:
        self.fade_mat = flat_material("FilmFade", fixed=(0, 0, 0, 0))
        mesh = quad_mesh("fade", -1, -1, 1, 1)
        self.fade_obj = self.add("fade", mesh, self.fade_mat, shadow=False)
        self.fade_obj.parent = self.cam
        self.fade_obj.rotation_euler = (math.radians(90), 0, 0)
        self.fade_obj.location = (0, 0, -0.06)
        self.fade_obj.hide_render = True

    def fade(self, amount: float, color="black") -> None:
        """Zatmívačka (0 = čistý obraz, 1 = plná barva). S bílou poslouží jako záblesk."""
        self.fade_obj.hide_render = amount <= 0.001
        self.fade_mat.node_tree.nodes["color"].outputs[0].default_value = col(color)
        self.fade_mat.node_tree.nodes["alpha"].outputs[0].default_value = max(0.0, min(1.0, amount))

    def camera_axes(self) -> tuple[Vector, Vector, Vector]:
        """Kam míří pravá, horní a přední osa kamery."""
        rot = self.cam.matrix_world.to_3x3()
        return rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0)), rot @ Vector((0, 0, -1))

    def tick(self, t: float) -> None:
        """Dopočítá vše, co se hýbe samo (loutky, částice, voda). Volá se po frame() scény."""
        self.dt, self.time = max(1e-4, t - self.time) if t > self.time else 1.0 / self.fps, t
        bpy.context.view_layer.update()
        self._watch_camera()
        self.actor_lights.tick(self)
        for item in self.tickers:
            item.tick(self)
        right, up, forward = self.camera_axes()
        frame = {"t": round(t, 4), "cut": self.is_cut, "fov": round(math.degrees(self.cam.data.angle), 2),
                 "cam": [round(v, 3) for v in self.cam.matrix_world.translation],
                 "forward": [round(v, 4) for v in forward], "right": [round(v, 4) for v in right],
                 "fade": round(self.fade_mat.node_tree.nodes["alpha"].outputs[0].default_value, 3)
                 if not self.fade_obj.hide_render else 0.0}
        frame.update(self._notes)
        self.trace.append(frame)

    def render(self, path: Path) -> None:
        for item in self.finishers:
            item.finish(self)
        self._transparency()
        self._idle_lights()
        self._sync_light()
        if os.environ.get("CINE_FAST") == "1":       # rychlý náhled pohybu (build.py --fast): bez stínů a vyhlazení
            self.scene.eevee.use_shadows, self.scene.eevee.taa_render_samples = False, 1
        self.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)

    def _sync_light(self) -> None:
        """Přepíše slunce a protisvětlo z objektů světel do materiálů (FilmRig) a rozdělí složky světel: slunce svítí
        jen do lesklé složky (čte se z ní maska stínu), všechna ostatní světla jen do matné. Dělá se těsně před
        vykreslením, takže platí i pro světla, která scéna změnila přímo (energie, barva, natočení)."""
        nodes = _rig_group().nodes

        def push(obj, light: str, direction: str) -> float:
            color, energy = obj.data.color, obj.data.energy
            towards = obj.rotation_euler.to_matrix() @ Vector((0.0, 0.0, 1.0))
            for index in range(3):
                nodes[direction].inputs[index].default_value = towards[index]
            nodes[light].outputs[0].default_value = (*(c * energy / math.pi for c in color), 1.0)
            return (0.2126 * color[0] + 0.7152 * color[1] + 0.0722 * color[2]) * energy

        sun = self.sun_obj.data
        sun.diffuse_factor, sun.specular_factor = 0.0, 1.0
        nodes["sun_norm"].outputs[0].default_value = 1.0 / max(1e-4, push(self.sun_obj, "sun_light", "sun_dir"))
        if hasattr(self, "rim_obj"):
            push(self.rim_obj, "rim_light", "rim_dir")
        self.actor_lights.write(self, _hero_group().nodes)
        world = self.scene.world.node_tree.nodes
        for index in range(3):
            world["sun_way"].inputs[index].default_value = nodes["sun_dir"].inputs[index].default_value
        world["sun_glow"].outputs[0].default_value = nodes["sun_light"].outputs[0].default_value
        horizon = self.sky_colors()[0]
        # záře slunce patří ke světlé obloze; tmavou by obarvila víc než slunce samo
        world["glow_power"].outputs[0].default_value = min(0.3, max(horizon) * 0.65) * nodes["sun_gain"].outputs[0].default_value if self.film else 0.0
        world["horizon"].outputs[0].default_value = (*horizon, 1.0)
        for obj in self.scene.objects:
            if obj.type == "LIGHT" and obj is not self.sun_obj and obj.data.specular_factor != 0.0:
                obj.data.specular_factor = 0.0

    def _transparency(self) -> None:
        """Prolínání bez zrnění: materiál s uzlem "fade" (figurky, reliéfy bossů, výřezy) se při průhlednosti
        přepne na míchané kreslení (BLENDED) s jedinou vrstvou – je vidět jen přední plocha tělesa, ne jeho vnitřek –
        a těleso přestane vrhat stín. Neprůhledné zůstávají rozptýlené (DITHERED): jen ty se správně rozostří a vrhají
        stín. Rozhoduje se těsně před vykreslením, kdy už všechny tick() nastavily průhlednost."""
        fading = set()
        for mat in bpy.data.materials:
            node = mat.node_tree.nodes.get("fade") if mat.use_nodes and mat.node_tree else None
            if node is None or node.type != "MATH":
                continue
            soft = node.inputs[1].default_value < 0.995
            want = "BLENDED" if soft else "DITHERED"
            if mat.surface_render_method != want:
                mat.surface_render_method = want
                mat.use_transparency_overlap = False
            if soft:
                fading.add(mat.name)
        changed = getattr(self, "_shadowless", {})
        if not fading and not changed:
            return
        for obj in self.scene.objects:
            if obj.type != "MESH":
                continue
            mats = obj.data.materials
            soft = any(m is not None and m.name in fading for m in mats)
            if soft and obj.name not in changed:
                changed[obj.name] = obj.visible_shadow
                obj.visible_shadow = False
            elif not soft and obj.name in changed:
                obj.visible_shadow = changed.pop(obj.name)
        self._shadowless = changed

    def _idle_lights(self) -> None:
        """Zhasnutá bodová světla (efekty mimo svou chvíli) se nevykreslují: nezabírají místo pro stíny."""
        for obj in self.scene.objects:
            if obj.type == "LIGHT" and obj.data.type != "SUN":
                if obj.data.energy <= 0.01:
                    if not obj.hide_render:
                        obj.hide_render, obj["idle"] = True, True
                elif obj.get("idle"):
                    obj.hide_render, obj["idle"] = False, False

    # ---- noc --------------------------------------------------------------------------------
    def night(self, moon_azimuth: float = 150.0, moon_height: float = 38.0, strength: float = 1.0, warm=None,
              stars: bool = True, moon: bool = True) -> None:
        """Čitelná noc: měsíc jako klíčové světlo se stíny, modrá výplň ve stínech, chladné protisvětlo a tmavomodrá
        obloha. Obraz je zřetelně tmavší a chladnější než den (měsíční světlo má zhruba čtvrtinu síly slunce), postavy
        i kulisy ale zůstanou čitelné – stín je tmavě modrý, ne černý. Ohně, lucerny a kouzla jsou pak v obraze hlavní
        světlo a barva.

        strength 0..1 – jak jasná noc je (0,6 hluboká noc, 1 měsíčná). warm = barva lamp scény, jen pro ladění
        mlhy (výchozí bez). Hvězdy (stars) jsou body na kopuli kolem kamery, jejich jas jde měnit přes .stars;
        moon = kotouč měsíce se září tam, odkud měsíc svítí.
        """
        s = max(0.0, strength)
        self.sun(moon_azimuth, moon_height, mix("ice", "sky", 0.45), 1.3, mix((0.02, 0.03, 0.075), (0.045, 0.065, 0.15), s),
                 gain=NIGHT_GAIN * (0.45 + 0.55 * s))
        self.rimlight(moon_azimuth + 180.0, 24.0, "ice", 0.35 * s)
        horizon = mix("black", mix("navy", "denim", 0.35 * s), 0.55 + 0.25 * s)
        self.sky(horizon, mix("black", "navy", 0.35), mix("black", "navy", 0.6))
        self.fog(0.7, 14.0, 150.0, horizon if warm is None else mix(horizon, warm, 0.12))
        self.grade(mix((0.7, 0.8, 1.0), (0.8, 0.88, 1.04), s)[:3])
        self.backlight(70.0, "ice", 0.55 * s, 2.5)
        self.hero_light(mood="moonlit")
        self.painted_clouds(0.35 if self.film else 0.0)
        self.contrast(0.006, 0.86)
        if stars and not hasattr(self, "stars"):
            self.stars = _Stars(self)
            self.tickers.append(self.stars)
        if hasattr(self, "stars"):
            self.stars.strength = 1.0 if stars else 0.0
            self.stars.moon = (0.7 + 0.3 * s) if moon else 0.0


#: Síla měsíčního světla proti slunci (Stage.night): plný tón měsíce = 0,3 × barva plochy.
NIGHT_GAIN = 0.3


class _Wind:
    def __init__(self, objects, strength: float) -> None:
        self.items = [(obj, obj.rotation_euler.copy(), index) for index, obj in enumerate(objects)]
        self.strength = strength

    def tick(self, stage: Stage) -> None:
        from .timeline import noise
        for obj, rest, index in self.items:
            gust = noise(stage.time * 0.45 + index * 0.37, 11) + 0.4 * noise(stage.time * 1.7 + index, 12)
            obj.rotation_euler = (rest.x + math.radians(3.6 * gust * self.strength),
                                  rest.y + math.radians(2.5 * gust * self.strength), rest.z)


class _Stars:
    """Hvězdy: měkké body na kopuli, která jede s kamerou (jsou pořád „v nekonečnu“) a lehce se třpytí."""

    def __init__(self, stage: Stage, count: int = 520, radius: float = 600.0) -> None:
        rng = np.random.default_rng(17)
        a = rng.uniform(0, math.tau, count)
        h = np.arcsin(rng.uniform(0.08, 0.97, count))
        self.dirs = np.stack([np.cos(a) * np.cos(h), np.sin(a) * np.cos(h), np.sin(h)], axis=1).astype(np.float32)
        self.size = (radius * rng.uniform(0.0016, 0.0042, count) * np.where(rng.random(count) < 0.06, 1.8, 1.0)).astype(np.float32)
        self.tone = rng.uniform(0.35, 1.0, count).astype(np.float32)
        self.phase = rng.uniform(0, math.tau, count).astype(np.float32)
        self.radius, self.strength, self.moon = radius, 1.0, 0.0
        # poslední dvě plošky jsou měsíc: kotouč a jeho záře (směr se bere každý snímek ze světla scény)
        self.dirs = np.concatenate([self.dirs, np.zeros((2, 3), np.float32)])
        self.size = np.concatenate([self.size, np.array((radius * 0.026, radius * 0.2), np.float32)])
        self.tone = np.concatenate([self.tone, np.ones(2, np.float32)])
        self.phase = np.concatenate([self.phase, np.zeros(2, np.float32)])
        count += 2
        self.count = count
        mesh = bpy.data.meshes.new("stars")
        mesh.from_pydata([(0, 0, 0)] * (count * 4), [], [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(count)])
        uv = mesh.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], np.float32), count))
        mesh.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
        mesh.color_attributes.new("Soft", "FLOAT_COLOR", "CORNER")
        mat = soft_material("glow", "add", fog=False)          # hvězdy bez mlhy: jen tvar a barva z vrcholů
        self.mesh = mesh
        self.obj = stage.add("stars", mesh, mat, shadow=False)

    def tick(self, stage: Stage) -> None:
        self.obj.hide_render = self.strength <= 0.01
        if self.strength <= 0.01:
            return
        right, up, _ = stage.camera_axes()
        cam = np.array(tuple(stage.cam.matrix_world.translation), np.float32)
        self.dirs[-2:] = np.array(tuple(stage.sun_obj.rotation_euler.to_matrix() @ Vector((0.0, 0.0, 1.0))), np.float32)
        centers = cam + self.dirs * self.radius
        ax = np.array(tuple(right), np.float32)[None, :] * self.size[:, None]
        ay = np.array(tuple(up), np.float32)[None, :] * self.size[:, None]
        corners = np.stack([centers - ax - ay, centers + ax - ay, centers + ax + ay, centers - ax + ay], axis=1)
        self.mesh.vertices.foreach_set("co", corners.ravel())
        level = self.strength * self.tone * (0.7 + 0.3 * np.sin(stage.time * 2.3 + self.phase))
        colors = np.empty((self.count, 4), np.float32)
        colors[:, 0], colors[:, 1], colors[:, 2], colors[:, 3] = 0.8, 0.88, 1.0, level * 1.6
        colors[-2] = (0.86, 0.92, 1.0, 7.0 * self.moon * self.strength)
        colors[-1] = (0.45, 0.6, 1.0, 0.32 * self.moon * self.strength)
        self.mesh.color_attributes["Color"].data.foreach_set("color", np.repeat(colors, 4, axis=0).ravel())
        self.mesh.update()


class _Drift:
    def __init__(self, mat) -> None:
        self.node = mat.node_tree.nodes["drift"]

    def tick(self, stage: Stage) -> None:
        self.node.inputs[1].default_value = (stage.time * 1.4, stage.time * 0.25, stage.time * 0.5)

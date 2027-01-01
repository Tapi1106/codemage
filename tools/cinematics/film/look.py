"""Filmové světlo: nálady záběru a světla, která se drží postav.

    st.mood("forest_dusk")                       celý záběr: slunce, stín, obloha, mlha, barevné ladění i světla postav
    st.hero_light(hero, mood="moonlit")          jen světla postav; bez subject platí pro všechny postavy a bosse

Postavy a bossové mají v materiálu tři vlastní světla navíc ke slunci: klíčové (kreslí objem ze strany kamery),
obrysové (jasná hrana na straně odvrácené od kamery) a výplň stínů. Počítají se vůči kameře, takže obrys drží při jízdě
kamery i při pohybu postavy, a kulis se nedotknou. Výchozí hodnoty nastaví Location podle místa a denní doby
(Stage.night() je přepne na měsíční), scéna nic volat nemusí.
"""
from __future__ import annotations

import bpy
import numpy as np

#: Světla postav: barvy klíče, obrysu a výplně (lineární RGB) a jejich síly.
#: Nálada celého záběru má navíc sky (obzor, střed, vrchol), fog (množství, od, do, barva), sun (azimut, výška, barva,
#: síla, stín, zisk), grade, contrast, clouds.
MOODS: dict[str, dict] = {
    "neutral": dict(key=((1.0, .96, .9), .16), rim=((.95, .97, 1.0), .5), fill=((.8, .85, 1.0), .05)),
    "golden_morning": dict(
        key=((1.0, .86, .62), .22), rim=((1.0, .82, .5), .75), fill=((.62, .72, 1.0), .07),
        sky=((.95, .62, .36), (.62, .56, .55), (.2, .36, .6)), fog=(.5, 14, 90, (.86, .62, .42)),
        sun=(200, 24, (1.0, .74, .44), 1.75, (.18, .165, .25), 1.12), grade=(1.03, 1.0, .95), contrast=(.012, .84), clouds=.7),
    "forest_dusk": dict(
        key=((1.0, .8, .56), .2), rim=((.62, .9, .84), .62), fill=((.4, .62, .66), .06),
        sky=((.2, .3, .235), (.085, .15, .14), (.03, .065, .08)), fog=(.6, 8, 46, (.13, .2, .16)),
        sun=(208, 15, (1.0, .7, .42), 1.35, (.1, .135, .15), .9), grade=(1.0, 1.0, .97), contrast=(.006, .74), clouds=.35),
    "moonlit": dict(
        key=((.62, .76, 1.0), .16), rim=((.6, .8, 1.0), .62), fill=((.28, .4, .8), .035),
        sky=((.03, .052, .11), (.013, .025, .062), (.004, .009, .028)), fog=(.7, 12, 120, (.022, .04, .085)),
        sun=(150, 38, (.62, .78, 1.0), 1.3, (.04, .058, .13), .3), grade=(.8, .88, 1.04), contrast=(.004, .72), clouds=.3),
    "firelit": dict(
        key=((1.0, .62, .3), .2), rim=((1.0, .55, .24), .6), fill=((.4, .36, .7), .04),
        sky=((.05, .03, .035), (.02, .015, .025), (.008, .007, .014)), fog=(.5, 10, 60, (.05, .03, .035)),
        sun=(120, 40, (.5, .58, .9), .8, (.07, .055, .1), .25), grade=(1.03, .98, .93), contrast=(.004, .78), clouds=0.0),
    "storm": dict(
        key=((.8, .88, 1.0), .16), rim=((.78, .9, 1.0), .7), fill=((.45, .55, .75), .05),
        sky=((.2, .235, .27), (.09, .11, .14), (.035, .045, .065)), fog=(.7, 8, 60, (.15, .18, .21)),
        sun=(160, 48, (.72, .82, 1.0), 1.0, (.13, .15, .2), .55), grade=(.96, 1.0, 1.04), contrast=(.008, .72), clouds=1.0),
    "cave": dict(
        key=((.62, .82, 1.0), .14), rim=((.42, .85, 1.0), .62), fill=((.3, .4, .62), .05),
        sky=((.045, .075, .1), (.018, .03, .045), (.006, .01, .018)), fog=(.75, 5, 42, (.035, .058, .08)),
        sun=(200, 62, (.7, .85, 1.0), .9, (.07, .085, .12), .4), grade=(.97, 1.0, 1.03), contrast=(.004, .7), clouds=0.0),
    "ice": dict(
        key=((.92, .96, 1.0), .16), rim=((1.0, .86, .72), .62), fill=((.6, .75, 1.0), .06),
        sky=((.62, .72, .83), (.36, .5, .68), (.12, .24, .46)), fog=(.6, 14, 90, (.55, .66, .78)),
        sun=(205, 22, (1.0, .86, .7), 1.5, (.2, .26, .4), .95), grade=(.98, 1.0, 1.03), contrast=(.014, .86), clouds=.8),
    "ember": dict(
        key=((1.0, .68, .42), .2), rim=((1.0, .5, .2), .72), fill=((.5, .35, .5), .05),
        sky=((.42, .15, .065), (.15, .058, .05), (.045, .024, .035)), fog=(.65, 8, 54, (.24, .092, .05)),
        sun=(206, 20, (1.0, .66, .42), 1.4, (.15, .1, .115), .9), grade=(1.03, .99, .95), contrast=(.006, .76), clouds=.6),
    "arcane": dict(
        key=((.9, .8, 1.0), .16), rim=((.74, .6, 1.0), .7), fill=((.4, .36, .8), .05),
        sky=((.2, .13, .32), (.075, .055, .15), (.024, .02, .06)), fog=(.65, 8, 54, (.115, .08, .19)),
        sun=(206, 26, (.95, .8, .95), 1.25, (.11, .095, .18), .8), grade=(1.0, .98, 1.03), contrast=(.005, .74), clouds=.5),
}


def mix(a, b, w: float) -> tuple:
    return tuple(x + (y - x) * w for x, y in zip(a, b))


def shade(color, saturation: float = 1.0, gain: float = 1.0) -> tuple:
    """Sytější a světlejší (tmavší) odstín lineární barvy."""
    bright = .2126 * color[0] + .7152 * color[1] + .0722 * color[2]
    return tuple(max(0.0, bright + (c - bright) * saturation) * gain for c in color[:3])


def of_place(fog, sun_color, sky: bool) -> dict:
    """Výchozí světla postav podle barev místa: klíč má barvu slunce, obrys barvu vzduchu za postavou, jen světlejší."""
    top = max(max(fog), 1e-3)
    air = tuple(c / top for c in fog)
    return dict(key=(mix(sun_color, (1, 1, 1), .3), .14), rim=(mix(air, (1, 1, 1), .45), .42 if sky else .62),
                fill=(mix(air, (.7, .8, 1), .5), .05))


class HeroLight:
    """Nastavení světel postav. Stage je každý snímek přepočte vůči kameře a zapíše do materiálů (FilmHero)."""

    def __init__(self) -> None:
        self.colors = {k: MOODS["neutral"][k] for k in ("key", "rim", "fill")}
        self.gain = dict(key=1.0, rim=1.0, fill=1.0)
        self.side = self._side = None                        # 1 = obrys zprava, -1 = zleva, None = podle slunce

    def use(self, colors: dict) -> None:
        self.colors.update({k: colors[k] for k in ("key", "rim", "fill") if k in colors})

    def tick(self, stage) -> None:
        """Strana obrysu se drží celý záběr (jen střih nebo výrazný obrat ji smí změnit), aby obrys nepřeskakoval."""
        across = float(np.array(tuple(stage.sun_obj.rotation_euler.to_matrix().col[2])) @ np.array(tuple(stage.camera_axes()[0])))
        if self._side is None or stage.is_cut or abs(across) > .5:
            self._side = 1.0 if across >= 0 else -1.0

    def write(self, stage, nodes) -> None:
        if self._side is None:
            self.tick(stage)
        right, _, forward = (np.array(tuple(a)) for a in stage.camera_axes())
        side = self.side or self._side
        level = np.array((0, 0, 1.0))
        for name, way in (("rim_dir", forward * .3 + right * side * .8 + level * .5), ("key_dir", -forward * .62 + right * side * .62 + level * .55)):
            way = way / np.linalg.norm(way)
            for i in range(3):
                nodes[name].inputs[i].default_value = float(way[i])
        for name, (color, power) in self.colors.items():
            nodes["hero_" + name].outputs[0].default_value = (*(c * power * self.gain[name] for c in color), 1.0)


def hero_light(stage, subject=None, mood=None, key=None, rim=None, fill=None, side=None) -> None:
    light = stage.actor_lights
    if mood is not None:
        light.use(MOODS[mood])
    for name, value in (("key", key), ("rim", rim), ("fill", fill)):
        if value is not None:
            light.gain[name] = value
    if side is not None:
        light.side = {"left": -1.0, "right": 1.0, "auto": None}[side]
    if subject is not None:
        chosen = {item.mat.name for item in (subject if isinstance(subject, (list, tuple)) else [subject])}
        for mat in bpy.data.materials:
            node = mat.node_tree.nodes.get("hero") if mat.node_tree else None
            if node:
                node.outputs[0].default_value = 1.0 if mat.name in chosen else 0.35


def mood(stage, name: str, power: float = 1.0) -> None:
    m = MOODS[name]
    stage.actor_lights.use(m)
    if "sky" not in m:
        return
    horizon, middle, top = m["sky"]
    stage.sky(horizon, top, middle)
    stage.fog(*m["fog"])
    azimuth, height, tone, strength, ambient, gain = m["sun"]
    stage.sun(azimuth, height, tone, strength, ambient, gain * power)
    stage.grade(m["grade"])
    stage.contrast(*m["contrast"])
    stage.painted_clouds(m["clouds"])

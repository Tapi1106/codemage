"""Hranatí bossové: stejný převod ze spritu do 3D jako u hrdiny (puppet_art.py + film/puppet.py).

Každý díl těla je jeden nebo pár velkých kvádrů, stěna má jednu barvu palety se světlým a tmavým okrajem a černou linku.
Žádné drobné kostičky ani hladké sochy: co není vidět ve spritu, na modelu není. Souřadnice jsou pixely spritu
(x doprava, y dolů, d k divákovi), klouby drží rig v film/rigs.py. Bossové sami jsou v creature_cast.py.
"""
from __future__ import annotations

import json
import math

import numpy as np
from PIL import Image, ImageDraw

from puppet_art import Tile, c

TEXELS = 4                  # texelů stěny na pixel spritu
LINE = .75                  # síla vnějšího obrysu v pixelech spritu
UP = (0., 1., 0.)


class Wall:
    """Stěna kvádru v pixelech spritu, počátek vlevo dole, y nahoru."""

    def __init__(self, w, h, color, frame, shade):
        self.w, self.h, self.frame = w, h, frame
        self.tile = Tile(w*2, h*2, color)
        if shade:
            self.tile.shade(color, light=max(2, min(5, round(min(w, h)*.28))), dark=max(2, min(7, round(min(w, h)*.4))))

    def rect(self, x0, y0, x1, y1, color):
        self.tile.rect(x0*2, y0*2, x1*2, y1*2, color)
        return self

    def poly(self, points, color):
        self.tile.poly([(x*2, y*2) for x, y in points], color)
        return self

    def crack(self, points, color="night", width=.6):
        self.tile.d.line([(x*4, (self.h-y)*4) for x, y in points], fill=c(color), width=max(2, round(width*4)))
        return self

    def clear(self):
        """Průhledná stěna (mříž štítu)."""
        self.tile.img.paste((0, 0, 0, 0), (0, 0, *self.tile.img.size))
        self.tile.d = ImageDraw.Draw(self.tile.img)
        return self

    def pixels(self):
        a = np.array(self.tile.img)
        ink = (13, 11, 20, 255)
        if "x" in self.frame:
            a[:, :2] = a[:, -2:] = ink
        if "y" in self.frame:
            a[:2] = a[-2:] = ink
        return a


class Blocks:
    def __init__(self, model):
        self.model = model
        self.names = [p["name"] for p in model.spec["parts"]]
        self.boxes = []

    def box(self, bone, c, s, color, *, up=UP, toward=(0, 0, 1), top=(1, 1), low=(1, 1), shift=(0, 0), frame="xy", shade=True, line=LINE, **walls):
        """Kvádr: střed c (x, y dolů, d), rozměry s (šířka, výška, hloubka). top / low = zúžení horní a dolní podstavy, shift = posun
        horní podstavy, up = kam míří vršek (x, nahoru, d). Stěny: front, back, sides, top_, under, every = malíř(stěna)."""
        self.boxes.append(dict(bone=self.names.index(bone), c=(c[0], -c[1], c[2]), s=s, color=color, up=up, toward=toward, top=top, low=low,
                               shift=shift, frame=frame, shade=shade, line=line, walls=walls))
        return self

    def limb(self, bone, a, b, w, dep, color, *, over=2., k=1., k0=1., **more):
        """Kvádr podél kosti z a do b; over = přesah přes klouby, k = zúžení u b, k0 = u a. Vršek stěny je vždycky nahoře ve světě."""
        a, b = np.array(a, float), np.array(b, float)
        way = b-a
        long = np.linalg.norm(way)
        way = way/long
        a, b = a-way*over, b+way*over
        rises = way[1] < 0                                           # y míří dolů
        axis = way if rises else -way
        ends = dict(top=(k, k), low=(k0, k0)) if rises else dict(top=(k0, k0), low=(k, k))
        return self.box(bone, (a+b)/2, (w, long+2*over, dep), color, up=(axis[0], -axis[1], axis[2]), **{**ends, **more})

    def save(self, folder, dry):
        points, faces, bones, hulls, walls = [], [], [], [], []
        for b in self.boxes:
            U = np.array(b["up"], float)
            U /= np.linalg.norm(U)
            D = np.array(b["toward"], float)
            if abs(D@U) > .95:
                D = np.array((0., 1., 0.)) if abs(U[1]) < .9 else np.array((1., 0., 0.))
            D -= U*(D@U)
            D /= np.linalg.norm(D)
            X = np.cross(U, D)
            w, h, dep = b["s"]
            corner = {}
            for iy, (kx, kd), move in ((-1, b["low"], (0, 0)), (1, b["top"], b["shift"])):
                for ix in (-1, 1):
                    for iz in (-1, 1):
                        corner[ix, iy, iz] = len(points)
                        at = np.array(b["c"]) + X*(ix*w/2*kx+move[0]) + U*iy*h/2 + D*(iz*dep/2*kd+move[1])
                        points.append((at[0], -at[1], at[2]))
                        out = (X*ix+U*iy+D*iz)*b["line"]
                        hulls.append((out[0], -out[1], out[2]))
                        bones.append(b["bone"])
            wide, deep = w*max(b["top"][0], b["low"][0]), dep*max(b["top"][1], b["low"][1])
            for name, group, size, ring in (
                    ("front", "every", (wide, h), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))),
                    ("back", "every", (wide, h), ((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1))),
                    ("right", "sides", (deep, h), ((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1))),
                    ("left", "sides", (deep, h), ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1))),
                    ("top_", "caps", (wide, deep), ((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1))),
                    ("under", "caps", (wide, deep), ((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)))):
                wall = Wall(*size, b["color"], b["frame"] if name not in ("top_", "under") else "xy", b["shade"])
                for key in ("every",) if group == "every" else (("every", group) if group == "sides" else (group,)):
                    if key in b["walls"]:
                        b["walls"][key](wall)
                if name in b["walls"]:
                    b["walls"][name](wall)
                walls.append(wall.pixels())
                faces.append([corner[r] for r in ring])
        points, faces, bones = np.array(points), np.array(faces), np.array(bones)
        loose = [self.names.index(f["part"]) for f in self.model.spec.get("floaters", [])]
        w, h, d = np.ptp(points[~np.isin(bones, loose)], axis=0)
        size = dict(width=round(w, 1), height=round(h, 1), depth=round(d, 1), ratio=round(d/w, 2), triangles=len(faces)*2)
        if dry:
            return size
        # Atlas: řady podle výšky, dva texely okraje ve stejné barvě.
        wide = 1024
        spots, x, y, row = [None]*len(walls), 0, 0, 0
        for k in sorted(range(len(walls)), key=lambda k: -walls[k].shape[0]):
            th, tw = walls[k].shape[:2]
            if x+tw+4 > wide:
                x, y, row = 0, y+row, 0
            spots[k] = (x+2, y+2)
            x, row = x+tw+4, max(row, th+4)
        high = y+row
        atlas = np.zeros((high, wide, 4), np.uint8)
        uv = np.zeros((len(walls), 4, 2))
        for k, wall in enumerate(walls):
            th, tw = wall.shape[:2]
            sx, sy = spots[k]
            atlas[sy-2:sy+th+2, sx-2:sx+tw+2] = np.pad(wall, ((2, 2), (2, 2), (0, 0)), mode="edge")
            uv[k] = [(sx/wide, 1-(sy+th)/high), ((sx+tw)/wide, 1-(sy+th)/high), ((sx+tw)/wide, 1-sy/high), (sx/wide, 1-sy/high)]
        cut = bool((atlas[..., 3][atlas[..., :3].any(2)] < 128).any() or any((w[..., 3] < 128).any() for w in walls))
        stem = folder/self.model.rig
        folder.mkdir(parents=True, exist_ok=True)
        Image.fromarray(atlas if cut else atlas[..., :3]).save(stem.with_suffix(".png"))
        many = np.zeros((len(points), 3), np.int32)
        many[:, 0] = bones
        weights = np.zeros((len(points), 3), np.float32)
        weights[:, 0] = 1
        middle = np.array([w[w.shape[0]//2, w.shape[1]//2, :3] for w in walls], np.uint8)
        np.savez_compressed(stem.with_suffix(".npz"), vertices=points.astype("f"), faces=faces.astype("i"), uv=uv.astype("f"), bones=many,
                            weights=weights, colors=middle, soft=np.zeros(len(faces), bool), hull=np.array(hulls, np.float32), cube=np.float32(1.2))
        meta = dict(skin=True, rig=self.model.rig, ppu=TEXELS, box=size, size=[wide, int(high)], cut=cut,
                    parts={k: dict(depth=v) for k, v in self.model.depth.items()})
        stem.with_suffix(".json").write_text(json.dumps(meta), encoding="utf-8")
        return size


# ---------------------------------------------------------------------------------------------------------------- pomůcky kresby
def zigzag(color, count, tall):
    """Cípy srsti nebo látky při spodní hraně stěny."""
    def paint(w):
        step = w.w/count
        for i in range(count):
            w.poly([(i*step, 0), ((i+1)*step, 0), ((i+.5)*step, tall)], color)
    return paint


def cracks(*lines, color="night"):
    """Spáry kamene; souřadnice v podílu šířky a výšky stěny."""
    def paint(w):
        for line in lines:
            w.crack([(x*w.w, y*w.h) for x, y in line], color)
    return paint


def both(*painters):
    def paint(w):
        for one in painters:
            one(w)
    return paint


def turned(angle):
    """Směr vršku pootočený ve směru hodin o úhel ve stupních (pohled zepředu)."""
    return math.sin(math.radians(angle)), math.cos(math.radians(angle)), 0.


def gem(k, bone, c, w, h, color, dep=None):
    """Krystal ze dvou jehlanů postavených základnami k sobě."""
    dep = dep or w
    shine = lambda wall: wall.rect(wall.w*.25, wall.h*.3, wall.w*.42, wall.h*.62, "white")
    k.box(bone, (c[0], c[1]-h/4, c[2]), (w, h/2, dep), color, top=(.12, .12), front=shine)
    k.box(bone, (c[0], c[1]+h/4, c[2]), (w, h/2, dep), color, low=(.12, .12))

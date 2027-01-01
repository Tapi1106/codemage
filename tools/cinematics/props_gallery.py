"""Kontrolní listy rekvizit z Blenderu. py -3.12 tools/cinematics/props_gallery.py <prehled|kontakt> <výstup> [--only jméno,…]"""
import argparse
import os
import re
from pathlib import Path

from PIL import Image, ImageDraw

import build
from boss_gallery import sheet


def stills(mode, times, scale="1.25"):
    os.environ["VECI"] = mode
    folder = build.WORK / "gallery" / "veci" / mode
    build.run_blender("zkouska_veci", folder, ["--stills", ",".join(f"{t:.4f}" for t in times), "--scale", scale, "--samples", "16"])
    return [Image.open(folder / f"f_{round(t * 24):05d}.png").convert("RGB") for t in times]


def names():
    source = (build.HERE / "scenes" / "_veci.py").read_text(encoding="utf-8")
    return re.findall(r'^    \("(\w+)", ', source[source.index("ITEMS = ("):source.index("def lights")], re.M)


def moments():
    """(název, čas) pohledů na ruce ze scény _veci.py."""
    source = (build.HERE / "scenes" / "_veci.py").read_text(encoding="utf-8")
    found = re.findall(r'\("(\w+)", ([\d.]+), ["(]', source[source.index("KONTAKT = ("):source.index("def build_kontakt")])
    return sorted(((n, float(t)) for n, t in found), key=lambda f: f[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prehled", "kontakt"))
    parser.add_argument("dest", type=Path)
    parser.add_argument("--only", default="")
    parser.add_argument("--scale", default="0.8")
    args = parser.parse_args()
    build.prepare()
    args.dest.mkdir(parents=True, exist_ok=True)
    only = args.only.split(",") if args.only else []
    if args.mode == "kontakt":
        pick = [m for m in moments() if not only or m[0] in only]
        images, columns = stills("kontakt", [t for _, t in pick], args.scale), min(6, len(pick))
        for (name, _), image in zip(pick, images):
            ImageDraw.Draw(image).text((8, 6), name, fill="#fff3d0")
    else:
        pick = [i for i, n in enumerate(names()) if not only or n in only]
        images, columns = stills("prehled", [((i * 3 + k) * 2 + 1) / 24 for i in pick for k in range(3)], args.scale), 9 if len(pick) > 2 else 3
    while len(images) % columns:
        images.append(Image.new("RGB", images[0].size, "#1f1a2e"))
    sheet(images, columns, args.dest / f"{args.mode}.png")

"""Kontrolní listy z Blenderu, bez arény. py -3.12 tools/cinematics/boss_gallery.py <rig> <výstup>"""
import argparse
import os
from pathlib import Path

from PIL import Image

import build

# Sekundy v režimu jednoho tvora: klid, řev, špička úderu (zaokrouhlená nahoru na snímek události), zásah, pád, po pádu.
POSES = {"two_headed_wolf": (9.5, 6.12, 14.792, 16.54, 18.6, 21.0),
         "hydra": (4.4, 6.9, 15.25, 16.58, 19.4, 21.5),
         "archivist": (4.4, 6.05, 15.46, 16.54, 19.2, 21.2),
         "dangling_shadow": (4.4, 6.05, 14.9, 15.17, 16.62, 20.5),
         "generic_mage": (4.4, 6.05, 3.2, 15.3, 16.62, 21.0),
         "undefined_behavior": (4.4, 6.0, 14.96, 15.17, 16.58, 21.0),
         "type_guardian": (4.4, 6.3, 15.42, 16.62, 19.0, 21.8),
         "avalanche_golem": (4.9, 7.1, 15.8, 16.75, 18.9, 22.8),
         "inheritance_knight": (4.4, 6.5, 15.1, 16.05, 18.9, 22.5),
         "memory_guardian": (4.4, 6.3, 15.42, 16.62, 19.0, 21.8)}


SPRITES = {"memory_guardian": "type_guardian"}                       # kdo ve hře vlastní sprite nemá


def render(name, camera, times):
    os.environ.update(ZKOUSKA_BOSS=name, ZKOUSKA_CAM=camera)
    folder = build.WORK / "gallery" / name / camera
    build.run_blender("zkouska_boss", folder, ["--stills", ",".join(map(str, times)), "--scale", "1.25", "--samples", "16"])
    return [Image.open(folder / f"f_{round(t*24):05d}.png").convert("RGB") for t in times]


def sheet(images, columns, path):
    w, h = images[0].size
    canvas = Image.new("RGB", (columns*w, (len(images)//columns)*h), "#1f1a2e")
    for i, image in enumerate(images):
        canvas.paste(image, ((i % columns)*w, (i // columns)*h))
    canvas.save(path)


def gallery(name, dest):
    dest.mkdir(parents=True, exist_ok=True)
    views = render(name, "turn", [2+i*.2 for i in range(15)])
    w, h = views[0].size
    tile = Image.new("RGB", (w, h), "#3a3352")
    sprite = Image.open(build.ROOT / "game/assets/sprites/enemies" / f"{SPRITES.get(name, name)}.png").crop((0, 0, 128, 128))
    n = 128*(h//128)
    sprite = sprite.resize((n, n), Image.Resampling.NEAREST)
    tile.paste(sprite, ((w-n)//2, (h-n)//2), sprite)
    # Oba profily a úhly po 45°, detail hlavy, nadhled, podhled, čtyři detaily, herní předloha.
    sheet([*views, tile], 4, dest / f"turnaround_{name}.png")
    sheet(render(name, "pose", POSES[name]), 3, dest / f"pozy_{name}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=POSES)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    build.prepare()
    gallery(args.name, args.dest)

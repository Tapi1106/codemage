"""Kontrolní listy sochaných postav z Blenderu. py -3.12 tools/cinematics/people_gallery.py <jméno|srovnani|obsazeni|dav> <výstup>

--only turn,poses,mimika vykreslí jen vybrané listy."""
import argparse
import os
from pathlib import Path

from PIL import Image

import build
from boss_gallery import sheet

#: Sprite v game/assets/sprites/characters. Dítě herní sprite nemá: předlohou je loutka z kvádrů.
#: Pořadí v řadě obsazení, stejné jako LINE ve scéně zkouska_postavy (ta se mimo Blender nedá načíst).
TOWN = ("npc_elder", "npc_teacher", "npc_baker", "npc_smith", "npc_merchant", "npc_guard", "npc_villager", "town_woman", "town_sailor")
SPRITES = {"hero": "player.png", "ada": "npc_ada.png", "child": None, **{name: f"{name}.png" for name in TOWN}}
LINE = ("child", "hero", "ada", *TOWN)


def render(name, camera, times, scale="1.25"):
    os.environ.update(POSTAVY=name, POSTAVY_CAM=camera)
    folder = build.WORK / "gallery" / "people" / name / camera
    build.run_blender("zkouska_postavy", folder, ["--stills", ",".join(map(str, times)), "--scale", scale, "--samples", "16"])
    return [Image.open(folder / f"f_{round(t * 24):05d}.png").convert("RGB") for t in times]


def sprite_tile(name, size):
    """Herní předloha: první políčka spritu, celočíselně zvětšená."""
    if SPRITES[name] is None:
        os.environ["CINE_BODY"] = "blocks"
        tile = render(name, "turn", [2.0])[0]
        del os.environ["CINE_BODY"]
        return tile
    sheet_ = Image.open(build.ROOT / "game/assets/sprites/characters" / SPRITES[name]).convert("RGBA")
    k = size[0] // (64 * 3)
    tile = Image.new("RGB", size, "#3a3352")
    for i in range(3):                                          # tři natočení spritu vedle sebe
        image = sheet_.crop((0, 64 * i, 64, 64 * i + 64)).resize((64 * k, 64 * k), Image.Resampling.NEAREST)
        tile.paste(image, (size[0] * (2 * i + 1) // 6 - 32 * k, (size[1] - 64 * k) // 2), image)
    return tile


def lineup(dest):
    """Celé obsazení v řadě a pod každým jeho herní sprite (dítě herní předlohu nemá)."""
    top = render("obsazeni", "turn", [1.5], "1.0")[0]
    step = top.width / len(LINE)
    k = int(step // 64)
    canvas = Image.new("RGB", (top.width, top.height + 64 * k + 24), "#3a3352")
    canvas.paste(top, (0, 0))
    for i, name in enumerate(LINE):
        if SPRITES[name]:
            image = Image.open(build.ROOT / "game/assets/sprites/characters" / SPRITES[name]).convert("RGBA").crop((0, 0, 64, 64))
            image = image.resize((64 * k, 64 * k), Image.Resampling.NEAREST)
            canvas.paste(image, (round(step * (i + .5)) - 32 * k, top.height + 12), image)
    canvas.save(dest / "obsazeni.png")


def gallery(name, dest, only):
    dest.mkdir(parents=True, exist_ok=True)
    if name == "obsazeni":
        lineup(dest)
        return
    if name == "dav":
        render(name, "turn", [2.0], "1.5")[0].save(dest / "dav.png")
        return
    if name == "srovnani":
        render(name, "turn", [2.0], "1.5")[0].save(dest / "srovnani.png")
        return
    if "turn" in only:
        views = render(name, "turn", [round(2 + i * .2, 2) for i in range(15)])
        sheet([*views, sprite_tile(name, views[0].size)], 4, dest / f"turnaround_{name}.png")
    if "poses" in only:
        sheet(render(name, "poses", POSES), 4, dest / f"pozy_{name}.png")
    if "mimika" in only:
        sheet(render(name, "mimika", [k + .6 for k in range(12)]), 4, dest / f"mimika_{name}.png")


#: Totéž co POSES ve scéně (scéna se mimo Blender nedá načíst): otevřená dlaň, ukázání, kouzlo, chůze, sed, klek, leknutí, jásot.
POSES = (2.6, 5.6, 9.0, 11.3, 15.0, 18.5, 20.75, 23.6)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=[*SPRITES, "srovnani", "obsazeni", "dav"])
    parser.add_argument("dest", type=Path)
    parser.add_argument("--only", default="turn,poses,mimika")
    args = parser.parse_args()
    build.prepare()
    gallery(args.name, args.dest, args.only.split(","))

"""Vzhledy táborových monster ve stávající pixelové paletě."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from common import out
from palette import c

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "data"))
from bestiary_content import THEMES, variants


def _frame(original, dark, middle, light, motif, decorate):
    if original.getbbox() is None:
        return original
    recolored = original.copy()
    palette = [c("black"), c(dark), c(middle), c(light), c("white")]
    colors = {}
    for y in range(original.height):
        for x in range(original.width):
            px = original.getpixel((x, y))
            if px[3] == 0:
                continue
            if px not in colors:
                intensity = (2 * px[0] + 5 * px[1] + px[2]) // 8
                colors[px] = palette[min(4, intensity // 53)]
            recolored.putpixel((x, y), colors[px])
    if not decorate:
        return recolored
    left, top, right, bottom = original.getbbox()
    center = (left + right) // 2
    unit = max(2, original.width // 17)
    y = max(unit * 3, top + unit)
    edge = c("black")
    glow = c(light)
    metal = c(middle)
    draw = ImageDraw.Draw(recolored)

    def shape(points, fill=glow):
        draw.polygon([(center + dx * unit, y + dy * unit) for dx, dy in points], fill=fill, outline=edge)

    if motif == "thorn":
        for dx in (-3, 0, 3):
            shape([(dx-1, 1), (dx-2, -2), (dx+1, 0), (dx+2, 2)])
    elif motif == "crown":
        shape([(-4, 1), (-4, -2), (-2, 0), (0, -3), (2, 0), (4, -2), (4, 1)])
    elif motif == "horns":
        for side in (-1, 1):
            shape([(side*2, 1), (side*4, -3), (side*5, -2), (side*4, 2)], c("cream"))
    elif motif == "spires":
        for dx, height in ((-3, 2), (0, 3), (3, 2)):
            shape([(dx-1, 1), (dx, -height), (dx+1, 0), (dx, 2)])
    elif motif == "bolts":
        for side in (-1, 1):
            shape([(side*5, -2), (side*2, -1), (side*3, 0), (side*1, 2), (side*1, -1)])
    elif motif == "drops":
        for dx in (-4, 0, 4):
            shape([(dx, -2), (dx + 1, 0), (dx + 1, 1), (dx - 1, 1), (dx - 1, 0)])
    elif motif == "halo":
        draw.ellipse((center - 4*unit, y - 3*unit, center + 4*unit, y), outline=glow, width=unit)
    elif motif == "crescent":
        shape([(-4, -2), (-2, 0), (2, 0), (4, -2), (3, 1), (0, 2), (-3, 1)])
    elif motif == "plates":
        for side in (-1, 1):
            shape([(side*2, -1), (side*5, 0), (side*5, 2), (side*2, 1)], metal)
            shape([(side*3, 0), (side*4, 0), (side*4, 1), (side*3, 1)])
    elif motif == "eyes":
        for dx in (-3, 0, 3):
            shape([(dx - 1, 0), (dx, -1), (dx + 1, 0), (dx, 1)])
    elif motif == "runes":
        for dx in (-3, 0, 3):
            shape([(dx, -2), (dx + 1, -1), (dx, 0), (dx - 1, -1)])
        draw.line((center, y, center, y + 3*unit), fill=glow, width=unit)
    else:
        for dx in (-3, 0, 3):
            shape([(dx - 1, 1), (dx - 1, -1), (dx + 1, -3), (dx + 1, 0), (dx + 2, 1)])
    return recolored


def build_all():
    built = []
    for entry in variants():
        base = f"sprites/{entry['directory']}/{entry['sprite']}"
        original = Image.open(out(base + ".png")).convert("RGBA")
        meta = json.loads(out(base + ".json").read_text(encoding="utf-8"))
        width, height = meta["frame_size"]
        output = Image.new("RGBA", original.size)
        look = THEMES[entry["theme"]][2:6]
        for anim, info in meta["animations"].items():
            for direction in range(len(meta["directions"])):
                for column in range(info["frames"]):
                    x, y = column * width, (info["row"] + direction) * height
                    frame = original.crop((x, y, x + width, y + height))
                    output.paste(_frame(frame, *look, anim not in ("death", "hit")), (x, y))
        destination = f"sprites/bestiary/{entry['id']}.png"
        output.save(out(destination))
        built.append(destination)
    return built

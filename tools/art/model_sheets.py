"""Skládá listy ze snímků z game/tools/model_sheets.gd.

py -3.12 tools/art/model_sheets.py <složka snímků> --out <složka listů> [--models a,b]
py -3.12 tools/art/model_sheets.py --before <snímky> --after <snímky> --out <složka> [--models a,b]
py -3.12 tools/art/model_sheets.py --contact <složka snímků> --out <arch.jpg> [--models a,b]
"""
import argparse
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VIEWS = [("1_front", "zepředu"), ("2_right", "zprava"), ("3_back", "zezadu"),
         ("4_left", "zleva"), ("5_under", "zespodu"), ("6_fp", "1. osoba")]
TILE = (480, 270)
HEADER = 26
MAX_BYTES = 70_000
CONTACT_TILE = (240, 135)
CONTACT_GRID = (4, 5)          # modelů vedle sebe / pod sebou na jednom archu
CONTACT_VIEWS = ["1_front", "5_under"]


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default(size)


def models_in(folder):
    return sorted(p.name[:-len("_1_front.png")] for p in folder.glob("*_1_front.png"))


def tile(folder, model, view, size):
    path = folder / f"{model}_{view}.png"
    if not path.is_file():
        sys.exit(f"chybí snímek: {path}")
    with Image.open(path) as im:
        return im.convert("RGB").resize(size, Image.LANCZOS)


def block(folder, model, title):
    """Šest pohledů (3×2) s nadpisem."""
    w, h = TILE
    out = Image.new("RGB", (w * 3, HEADER + h * 2), "#202020")
    draw = ImageDraw.Draw(out)
    draw.text((8, 3), title, fill="white", font=font(18))
    for i, (view, label) in enumerate(VIEWS):
        x, y = (i % 3) * w, HEADER + (i // 3) * h
        out.paste(tile(folder, model, view, TILE), (x, y))
        draw.text((x + 6, y + 3), label, fill="white", font=font(15), stroke_width=2, stroke_fill="black")
    draw.line([(w, HEADER), (w, HEADER + 2 * h)], fill="black")
    draw.line([(2 * w, HEADER), (2 * w, HEADER + 2 * h)], fill="black")
    draw.line([(0, HEADER + h), (3 * w, HEADER + h)], fill="black")
    return out


def save_jpg(image, path):
    """Kvalita 72, při větším souboru ji postupně sníží a nakonec list zmenší."""
    quality = 72
    while True:
        buffer = io.BytesIO()
        image.save(buffer, "JPEG", quality=quality, optimize=True, progressive=True)
        if buffer.tell() <= MAX_BYTES:
            break
        if quality > 52:
            quality -= 6
        else:
            image = image.resize((int(image.width * 0.88), int(image.height * 0.88)), Image.LANCZOS)
    path.write_bytes(buffer.getvalue())


def contact(folder, names, out):
    w, h = CONTACT_TILE
    cols, rows = CONTACT_GRID
    cell = (w * len(CONTACT_VIEWS), h + 18)
    per_page = cols * rows
    pages = (len(names) + per_page - 1) // per_page
    for page in range(pages):
        chunk = names[page * per_page:(page + 1) * per_page]
        used_rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cell[0] * cols, cell[1] * used_rows), "#202020")
        draw = ImageDraw.Draw(sheet)
        for i, model in enumerate(chunk):
            x, y = (i % cols) * cell[0], (i // cols) * cell[1]
            draw.text((x + 4, y + 1), model, fill="#ffe070", font=font(14))
            for j, view in enumerate(CONTACT_VIEWS):
                sheet.paste(tile(folder, model, view, CONTACT_TILE), (x + j * w, y + 18))
            draw.rectangle([x, y, x + cell[0] - 1, y + cell[1] - 1], outline="white")
        path = out if pages == 1 else out.with_name(f"{out.stem}_{page + 1:02d}{out.suffix}")
        sheet.save(path, quality=85)
        print(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shots", nargs="?", type=Path, help="složka snímků")
    ap.add_argument("--before", type=Path)
    ap.add_argument("--after", type=Path)
    ap.add_argument("--contact", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--models", help="jména oddělená čárkou (jinak všechny)")
    args = ap.parse_args()

    compare = args.before is not None or args.after is not None
    if compare and not (args.before and args.after):
        ap.error("--before a --after patří k sobě")
    if sum([compare, args.contact is not None, args.shots is not None]) != 1:
        ap.error("zadej právě jedno: složku snímků, --before/--after, nebo --contact")
    source = args.after if compare else (args.contact or args.shots)
    names = args.models.split(",") if args.models else models_in(source)
    if not names:
        sys.exit(f"ve složce {source} nejsou snímky")

    if args.contact:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        contact(args.contact, names, args.out)
        return
    args.out.mkdir(parents=True, exist_ok=True)
    for model in names:
        if compare and not (args.before / f"{model}_1_front.png").is_file():
            sheet = block(args.after, model, f"{model} – nový model")
        elif compare:
            top = block(args.before, model, f"{model} – před")
            bottom = block(args.after, model, f"{model} – po")
            sheet = Image.new("RGB", (top.width, top.height + bottom.height + 6), "#e0b030")
            sheet.paste(top, (0, 0))
            sheet.paste(bottom, (0, top.height + 6))
        else:
            sheet = block(source, model, model)
        save_jpg(sheet, args.out / f"{model}.jpg")
    print(f"listů: {len(names)} -> {args.out}")


if __name__ == "__main__":
    main()

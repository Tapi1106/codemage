#!/usr/bin/env python3
"""Připraví videa filmových předělů k nahrání a zapíše jejich seznam tools/install/films.tsv (D-297).

  py -3.12 tools/install/build_films.py films-1 <složka pro soubory k nahrání>

Videa bere z build/films/<kvalita>/<film>.ogv (tools/cinematics/build.py). Jméno souboru nese kousek součtu, takže se
po výměně jednoho filmu stahuje znovu jen ten. Filmy nahraj do vydání se zadaným tagem dřív, než zveřejníš hru se seznamem.
Nezměněný film zůstane v seznamu u vydání, kde už je nahraný, a do složky se nedává.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
INSTALL = ROOT / "tools" / "install"
LIST = INSTALL / "films.tsv"
QUALITIES = ("full", "small")
LIMIT = 2_000_000_000        # GitHub přijme soubor do 2 GiB


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path=LIST):
    if not path.exists():
        return []
    return [line.split("\t") for line in path.read_text(encoding="ascii").splitlines()]


def check_sizes(rows):
    """Velikosti, které instalátory ukazují hráči, musí odpovídat seznamu."""
    sizes = [f"{sum(int(r[3]) for r in rows if r[0] == q) / 1e9:.1f}".replace(".", ",") for q in QUALITIES]
    windows = (INSTALL / "windows" / "Installer.cs").read_text(encoding="utf-8")
    linux = (INSTALL / "linux" / "CodeMage-Instalator-Linux.sh").read_text(encoding="utf-8")
    if f'FilmSizes = {{ "{sizes[0]}", "{sizes[1]}" }}' not in windows or f"film_sizes='{sizes[0]} {sizes[1]}'" not in linux:
        raise SystemExit(f"Oprav velikosti filmů v obou instalátorech: {sizes[0]} a {sizes[1]} GB.")
    print(f"Filmy: plná kvalita {sizes[0]} GB, úsporná {sizes[1]} GB")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("release", help="tag vydání s filmy, například films-1")
    parser.add_argument("output", type=Path, help="nová složka pro soubory k nahrání")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]+", args.release):
        parser.error("Tag smí mít jen malá písmena, číslice a pomlčky.")
    # Délky a titulky podle skutečných filmů: se starým seznamem by je hra usekla.
    subprocess.run([sys.executable, ROOT / "tools" / "cinematics" / "build.py", "--list"], check=True)
    films = json.loads((ROOT / "game" / "data" / "cinematics.json").read_text(encoding="utf-8"))
    known = {(row[0], row[1]): row for row in read()}
    args.output.mkdir(parents=True)
    rows = []
    for quality in QUALITIES:
        for film in films:            # pořadí příběhu: úvod je první a instalátor ho stáhne hned
            source = ROOT / "build" / "films" / quality / f"{film}.ogv"
            if not source.exists():
                raise SystemExit(f"Chybí {source}")
            size, checksum = source.stat().st_size, digest(source)
            if size > LIMIT:
                raise SystemExit(f"{source} je na GitHub moc velký.")
            old = known.get((quality, film))
            if old and old[4] == checksum and old[5] != args.release:
                rows.append(old)
                continue
            name = f"{quality}-{film}-{checksum[:8]}.ogv"
            try:
                os.link(source, args.output / name)
            except OSError:
                shutil.copyfile(source, args.output / name)
            rows.append([quality, film, name, str(size), checksum, args.release])
    LIST.write_text("".join("\t".join(row) + "\n" for row in rows), encoding="ascii", newline="\n")
    print(f"{len(rows)} souborů v seznamu, {len(list(args.output.iterdir()))} k nahrání")
    check_sizes(rows)


if __name__ == "__main__":
    sys.exit(main())

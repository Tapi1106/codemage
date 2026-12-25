#!/usr/bin/env python3
"""Znovu vygeneruje VŠECHNY assety hry a zkontroluje, že grafika používá jen paletu.

    python tools/art/build_all.py            # vše
    python tools/art/build_all.py tiles      # jen vybrané moduly
"""
from __future__ import annotations

import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from PIL import Image  # noqa: E402

from common import ASSETS  # noqa: E402
from palette import check_image  # noqa: E402

# pořadí: paleta a textury první
MODULES = ["tiles", "characters", "workers", "enemies", "monsters", "bestiary", "bosses", "effects", "shots", "zones", "explosions", "models", "kingdom_models", "bridge_models", "boat_models", "event_models", "find_models", "goods", "font", "ui", "audio"]
OPTIONAL: list[str] = []
# soubory, které záměrně obsahují poloprůhlednost / barvy mimo paletu
PALETTE_EXEMPT = {"textures/shadow.png", "textures/noise.png", "fonts/codemage_pixel.png"}


def main(argv: list[str]) -> int:
    wanted = argv or MODULES + [m for m in OPTIONAL if (pathlib.Path(__file__).parent / f"{m}.py").exists()]
    produced: list[str] = []
    for name in wanted:
        mod = importlib.import_module(name)
        files = mod.build_all()
        produced += files
        print(f"[{name}] {len(files)} souborů")
    errors = 0
    for rel in produced:
        if not rel.endswith(".png") or rel in PALETTE_EXEMPT:
            continue
        bad = check_image(Image.open(ASSETS / rel))
        if bad:
            errors += 1
            print(f"  ! {rel}: {len(bad)} barev mimo paletu, např. {bad[:3]}")
    print(f"Hotovo: {len(produced)} assetů, {errors} s chybou palety.")
    return 1 if errors else 0


if __name__ == "__main__":
    import sys as _sys
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # čeština i v konzoli Windows
    sys.exit(main(sys.argv[1:]))

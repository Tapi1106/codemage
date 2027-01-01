"""Filmoví bossové: soupis hranatých modelů a jejich výroba.

Bossové jsou převod herního spritu do 3D stejně jako hrdina: stavebnice kvádrů je v `creature_block.py`, deset modelů
v `creature_cast.py`. Tady je jen seznam, měření a uložení.

Souřadnice modelu jsou pixely herního spritu 128×128: x doprava, y dolů (země y = 123) a d = hloubka k divákovi
(u bosse kresleného zepředu je +d jeho předek, u vlka kresleného z boku je +d jeho levý bok). Klouby a kosti dílů
se berou z `film/rigs.py`. Výstup: `<boss>.png` (atlas textury), `<boss>.json` (hloubky kloubů, rozměry) a
`<boss>.npz` (vrcholy, kosti, stěny, UV, obrys a barvy pro částice). Čte to `film/creature.py`; spouští `build.py`
v `prepare()`.

    py -3.12 tools/cinematics/creature_art.py build/cinematics/creatures      # vše
    py -3.12 tools/cinematics/creature_art.py build/cinematics/creatures --check   # jen změří rozměry modelů
"""
from __future__ import annotations

import fnmatch
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "art"))

from film import rigs  # noqa: E402
from creature_block import Blocks  # noqa: E402
from creature_cast import BLOCKS  # noqa: E402

#: Jak hluboký má boss být proti své šířce (ohraničující kvádr v klidu bez levitujících dílů) – kontrola stavby.
MIN_DEPTH = {"type_guardian": 0.42, "avalanche_golem": 0.42, "memory_guardian": 0.42, "inheritance_knight": 0.42}


class Model:
    """Kostra pro stavbu bosse: klouby (x, y) a kosti má rig v rigs.py, tady k nim přibude hloubka."""

    def __init__(self, rig: str) -> None:
        self.rig, self.spec = rig, rigs.RIGS[rig]
        self.parts = {s["name"]: s for s in self.spec["parts"]}
        self.depth = {name: float(s.get("deep", 0.0)) for name, s in self.parts.items()}

    def names(self, pattern: str) -> list[str]:
        found = [n for n in self.parts if fnmatch.fnmatchcase(n, pattern)]
        assert found, f"{self.rig}: žádný díl {pattern}"
        return found

    def at(self, depth: float, *patterns: str) -> None:
        """Hloubka kloubu dílů (kde v ose d díl visí na rodiči)."""
        for pattern in patterns:
            for name in self.names(pattern):
                self.depth[name] = float(depth)

    def pivot(self, name: str) -> tuple[float, float, float]:
        return (*self.parts[name]["pivot"], self.depth[name])

    def tip(self, name: str) -> tuple[float, float, float]:
        return (*self.parts[name]["tip"], float(self.parts[name].get("tip_deep", self.depth[name])))


def build(rig: str, folder: Path, dry=False) -> dict:
    blocks = Blocks(Model(rig))
    BLOCKS[rig](blocks)
    return blocks.save(folder, dry)


def check(sizes: dict[str, dict]) -> list[str]:
    """Kontrola stavby: boss nesmí být deska. Vrací seznam výhrad."""
    problems = []
    for rig, size in sizes.items():
        need = MIN_DEPTH.get(rig)
        if need and size["ratio"] < need:
            problems.append(f"{rig}: hloubka / šířka {size['ratio']} < {need}")
    return problems


def build_all(folder: Path, only: list[str] | None = None, dry: bool = False) -> dict[str, dict]:
    """Vyrobí stavby všech bossů (nebo vyjmenovaných). Co je novější než zdroje, nechá být. dry = jen změří."""
    sizes = {}
    newest = max(p.stat().st_mtime for p in (Path(rigs.__file__), *HERE.glob("creature_*.py")))
    for rig in BLOCKS:
        if only and rig not in only:
            continue
        meta = folder / f"{rig}.json"
        if not dry and not only and meta.exists() and meta.stat().st_mtime > newest and all((folder / f"{rig}.{ext}").exists() for ext in ("npz", "png")):
            sizes[rig] = json.loads(meta.read_text(encoding="utf-8"))["box"]
            continue
        sizes[rig] = build(rig, folder, dry)
    return sizes


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    found = build_all(Path(args[0]), args[1:] or None, dry="--check" in sys.argv)
    for rig_, size_ in found.items():
        print(f"{rig_:20s} šířka {size_['width']:6.1f}  hloubka {size_['depth']:6.1f}  výška {size_['height']:6.1f}  hloubka/šířka {size_['ratio']:.2f}")
    bad = check(found)
    for line in bad:
        print("VÝHRADA:", line)
    sys.exit(1 if bad else 0)

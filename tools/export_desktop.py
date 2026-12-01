#!/usr/bin/env python3
"""Sestaví vývojové balíky CodeMage s release šablonami Godotu."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game"
TARGETS = {
    "windows": ("Windows Desktop", "CodeMage.exe", "dll"),
    "linux": ("Linux", "CodeMage.x86_64", "so"),
}


def extension_name(target: str, mode: str) -> str:
    suffix = TARGETS[target][2]
    return f"libcpplite.{target}.template_{mode}.x86_64.{suffix}"


def run_godot(executable: str, *args: str) -> None:
    subprocess.run([executable, "--headless", "--path", str(GAME), *args], check=True)


def export(executable: str, target: str, output: Path) -> None:
    preset, filename, _suffix = TARGETS[target]
    library = extension_name(target, "release")
    destination = output / target
    destination.mkdir(parents=True, exist_ok=True)
    binary = destination / filename
    run_godot(executable, "--export-release", preset, str(binary))

    required = [binary, binary.with_suffix(".pck"), destination / library]
    for path in required:
        if not path.is_file() or path.stat().st_size == 0:
            raise FileNotFoundError(f"Neúplný export: {path}")
    shutil.copyfile(ROOT / "LICENSE", destination / "LICENSE.txt")
    shutil.copyfile(GAME / "assets/branding/codemage.png", destination / "CodeMage.png")
    shutil.copyfile(
        GAME / "assets/fonts/AtkinsonHyperlegibleMono-OFL.txt",
        destination / "AtkinsonHyperlegibleMono-OFL.txt",
    )
    shutil.copytree(ROOT / "tools/licenses", destination / "licenses", dirs_exist_ok=True)
    print(f"{target}: {destination}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["windows", "linux", "all"])
    parser.add_argument("--godot", default="godot", help="cesta ke konzolové binárce Godot 4.7.2")
    parser.add_argument("--output", default=GAME / "export", type=Path, help="nadřazená výstupní složka")
    args = parser.parse_args()
    executable = shutil.which(args.godot)
    if executable is None:
        parser.error(f"Godot nenalezen: {args.godot}")

    targets = list(TARGETS) if args.target == "all" else [args.target]
    host = {"win32": "windows", "linux": "linux"}.get(sys.platform)
    if host is None:
        parser.error("Import vyžaduje Godot na Windows nebo Linuxu.")
    libraries = [extension_name(host, "debug"), *(extension_name(target, "release") for target in targets)]
    for filename in libraries:
        library = GAME / "bin" / filename
        if not library.is_file():
            parser.error(f"Chybí knihovna GDExtension: {library}")

    run_godot(executable, "--import")
    for target in targets:
        export(executable, target, args.output.resolve())


if __name__ == "__main__":
    main()

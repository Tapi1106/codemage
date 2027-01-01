#!/usr/bin/env python3
"""Zabalí hotové desktopové exporty, sestaví instalátor a vytvoří údaje pro aktualizace."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import zipfile

import build_films


ROOT = Path(__file__).resolve().parents[2]
INSTALL = ROOT / "tools" / "install"
ICON = ROOT / "game" / "assets" / "branding" / "codemage.ico"
FILMS = Path(os.environ.get("CODEMAGE_FILMS_LIST", INSTALL / "films.tsv"))   # proměnná je pro test_update.py
GUIDE = ROOT / "docs" / "HRANI.md"


def files(folder, launcher, launcher_name):
    yield from (
        (path, "CodeMage/" + path.relative_to(folder).as_posix())
        for path in sorted(folder.rglob("*")) if path.is_file()
    )
    yield launcher, "CodeMage/launcher/" + launcher_name
    yield FILMS, "CodeMage/launcher/films.tsv"
    yield GUIDE, "CodeMage/JAK-HRAT.md"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def package(exports, output, rcedit):
    windows = exports / "windows"
    linux = exports / "linux"
    for folder, executable in ((windows, "CodeMage.exe"), (linux, "CodeMage.x86_64")):
        for name in (executable, "CodeMage.pck", "CodeMage.png"):
            if not (folder / name).is_file():
                raise FileNotFoundError(folder / name)
    if rcedit:
        subprocess.run([rcedit, str(windows / "CodeMage.exe"), "--set-icon", str(ICON)], check=True)
    win = output / "CodeMage-Windows-x86_64.zip"
    with zipfile.ZipFile(win, "w", zipfile.ZIP_DEFLATED) as archive:
        for path, name in files(windows, output / "CodeMage-Instalator-Windows.exe", "CodeMage Launcher.exe"):
            archive.write(path, name)
    with zipfile.ZipFile(win) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Poškozený ZIP")
    lin = output / "CodeMage-Linux-x86_64.tar.gz"
    with tarfile.open(lin, "w:gz") as archive:
        for path, name in files(linux, output / "CodeMage-Instalator-Linux.sh", "CodeMage.sh"):
            info = archive.gettarinfo(str(path), name)
            info.mode = 0o755 if name in ("CodeMage/CodeMage.x86_64", "CodeMage/launcher/CodeMage.sh") else 0o644
            with path.open("rb") as stream:
                archive.addfile(info, stream)
    return win, lin


def native(path):
    """csc.exe bere dopředná lomítka jako přepínače; Python z MSYS2 je vrací i na Windows."""
    return str(path).replace("/", "\\")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("exports", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rcedit", type=Path, help="Nastaví ikonu souboru CodeMage.exe")
    args = parser.parse_args()
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:-[a-zA-Z0-9][a-zA-Z0-9.-]*)?", args.version):
        parser.error("Zadej tag jako v0.1.1-playtest.")
    if os.name != "nt":
        parser.error("Instalátor WinForms se sestavuje na Windows.")
    if "CODEMAGE_FILMS_LIST" not in os.environ:
        build_films.check_sizes(build_films.read())
    windir = Path(os.environ["WINDIR"])
    compiler = windir / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        str(compiler), "/nologo", "/target:winexe", "/platform:x64", "/codepage:65001",
        "/win32icon:" + native(ICON), "/out:" + native(output / "CodeMage-Instalator-Windows.exe"),
        "/reference:System.IO.Compression.dll", "/reference:System.IO.Compression.FileSystem.dll",
        "/reference:System.Windows.Forms.dll", "/reference:System.Drawing.dll", "/reference:Microsoft.CSharp.dll",
        native(INSTALL / "windows" / "Installer.cs"),
    ], check=True)
    shutil.copyfile(INSTALL / "linux" / "CodeMage-Instalator-Linux.sh", output / "CodeMage-Instalator-Linux.sh")
    win, lin = package(args.exports.resolve(), output, args.rcedit)
    (output / "release.tsv").write_text(
        f"{args.version}\t{digest(win)}\t{digest(lin)}\n", encoding="ascii", newline="\n"
    )


if __name__ == "__main__":
    main()

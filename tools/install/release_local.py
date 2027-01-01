"""Sestaví a ověří CodeMage v dočasném adresáři."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def run(*args, env=None):
    subprocess.run([str(arg) for arg in args], cwd=ROOT, env=env, check=True)


def verify_packages(output):
    with zipfile.ZipFile(output / "CodeMage-Windows-x86_64.zip") as archive:
        launcher = archive.read("CodeMage/launcher/CodeMage Launcher.exe")
        if not launcher or launcher != (output / "CodeMage-Instalator-Windows.exe").read_bytes():
            raise RuntimeError("Spouštěč v balíčku pro Windows neodpovídá instalátoru.")
        films = archive.read("CodeMage/launcher/films.tsv")
        if not films or any(name.startswith("CodeMage/films/") for name in archive.namelist()):
            raise RuntimeError("Balíček má mít seznam filmů, ale ne filmy samotné.")
    with tarfile.open(output / "CodeMage-Linux-x86_64.tar.gz", "r:gz") as archive:
        for name in ("CodeMage.x86_64", "CodeMage.pck", "libcpplite.linux.template_release.x86_64.so"):
            if archive.getmember("CodeMage/" + name).size <= 0:
                raise RuntimeError(f"Prázdný soubor v linuxovém balíčku: {name}")
        with archive.extractfile("CodeMage/launcher/films.tsv") as stream:
            if stream.read() != films:
                raise RuntimeError("Oba balíčky musí mít stejný seznam filmů.")
        member = archive.getmember("CodeMage/launcher/CodeMage.sh")
        if not member.isfile() or not member.size or member.mode != 0o755:
            raise RuntimeError("Linuxový spouštěč je prázdný nebo nemá práva 0755.")
        with archive.extractfile(member) as launcher:
            if launcher.read() != (output / "CodeMage-Instalator-Linux.sh").read_bytes():
                raise RuntimeError("Linuxový spouštěč neodpovídá instalátoru.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("--godot", default="Godot_v4.7.2-stable_win64_console.exe")
    parser.add_argument("--rcedit", type=Path)
    parser.add_argument("--cmake-generator", help="Například Ninja s GCC z MSYS2 v PATH.")
    parser.add_argument("--keep-packages", type=Path, help="Nová složka pro ověřené balíčky.")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="codemage-release-") as work:
        work = Path(work)
        build = work / "native-tests"
        exports = work / "exports"
        output = work / "packages"
        env = dict(os.environ, APPDATA=str(work / "profile"), XDG_DATA_HOME=str(work / "profile"))
        configure = ["cmake", "-S", "cpplite", "-B", build, "-DCMAKE_BUILD_TYPE=Release"]
        if args.cmake_generator:
            configure.extend(("-G", args.cmake_generator))
        run(*configure)
        run("cmake", "--build", build, "--config", "Release", "--parallel", "4")
        run("ctest", "--test-dir", build, "-C", "Release", "--output-on-failure")
        run("python", "tools/export_desktop.py", "all", "--godot", args.godot, "--output", exports)
        run(args.godot, "--headless", "--path", "game", "-s", "res://addons/gut/gut_cmdln.gd",
            "-gexit", env=env)
        pack = ["python", "tools/install/build_release.py", args.version, exports, output]
        if args.rcedit:
            pack.extend(("--rcedit", args.rcedit))
        run(*pack)
        binary = exports / "windows" / "CodeMage.exe"
        run(binary, "--headless", "--quit-after", "8", env=env)
        verify_packages(output)
        if args.keep_packages:
            shutil.copytree(output, args.keep_packages.resolve())
    print("Ověření dokončeno. Dočasné výstupy byly odstraněny.")


if __name__ == "__main__":
    main()

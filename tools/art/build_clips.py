"""Natočí ukázky dovedností, reakcí a stop elementů (game/tools/clips.gd) a uloží je jako němá videa Theora.

py -3.12 tools/art/build_clips.py --godot <Godot> [skills/fire_ground reactions/steam …]
Potřebuje grafickou kartu a FFmpeg. Potom spusť godot --headless --path game --import.
"""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[2] / "game"
FPS = 30
CROP = "crop=1152:720"      # záznam má 1280x720
SIZE = (384, 240)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("only", nargs="*", help="jen vybrané ukázky, jinak všechny")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="codemage-clips-") as folder:
        movie = Path(folder) / "clips.avi"
        env = dict(os.environ, APPDATA=str(Path(folder) / "profile"), XDG_DATA_HOME=str(Path(folder) / "profile"))
        run = subprocess.run([args.godot, "--path", str(GAME), "--fixed-fps", str(FPS),
                              "--write-movie", str(movie), "-s", "res://tools/clips.gd", "--", *args.only],
                             env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=2400)
        output = run.stdout + run.stderr
        errors = [line for line in output.splitlines() if "SCRIPT ERROR" in line]
        clips = re.findall(r"^CLIP (\S+) (\d+) (\d+)", output, re.M)
        if run.returncode or not clips or errors:
            raise SystemExit(f"Natáčení selhalo ({run.returncode}):\n" + "\n".join(errors[:10] or output.splitlines()[-15:]))
        for name, first, last in clips:
            target = GAME / "assets/video" / f"{name}.ogv"
            target.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{int(first) / FPS:.4f}", "-i", str(movie),
                            "-frames:v", str(int(last) - int(first)), "-an", "-vf", f"{CROP},scale={SIZE[0]}:{SIZE[1]}:flags=area",
                            "-c:v", "libtheora", "-q:v", "6", "-pix_fmt", "yuv420p", str(target)], check=True)
            print(name, f"{(int(last) - int(first)) / FPS:.1f} s", target.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()

"""Build the silent main-menu video from real game scenes (Godot, FFmpeg and Pillow)."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "game"
SIZE = (832, 468)
FPS = 30
FRAMES = 156
DISSOLVE = 27
FRAME_BYTES = SIZE[0] * SIZE[1] * 3
SHADOW_LIFT = [round(255 * (value / 255) ** 0.73) for value in range(256)]


def read_frame(source, region: str) -> Image.Image:
    image = Image.frombytes("RGB", SIZE, source.read(FRAME_BYTES))
    if region in {"abyss", "core"}:
        image = image.point(SHADOW_LIFT * 3)
    return image


def encode(folder: Path) -> None:
    layouts = json.loads((GAME / "data/maps/travel.json").read_text(encoding="utf-8"))
    regions = [region for region in layouts if region != "village_core"]
    sources = [folder / f"{region}.rgb" for region in regions]
    for source in sources:
        if source.stat().st_size != FRAMES * FRAME_BYTES:
            raise ValueError(f"Incomplete capture: {source}")

    output = GAME / "assets/ui/menu_flythrough.ogv"
    command = [
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{SIZE[0]}x{SIZE[1]}", "-framerate", str(FPS), "-i", "-",
        "-an", "-c:v", "libtheora", "-q:v", "6", "-pix_fmt", "yuv420p", str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        with encoder.stdin as stream:
            for index, source in enumerate(sources):
                incoming = sources[(index + 1) % len(sources)]
                with source.open("rb") as current, incoming.open("rb") as following:
                    current.seek(DISSOLVE * FRAME_BYTES)
                    for _ in range(FRAMES - 2 * DISSOLVE):
                        stream.write(read_frame(current, source.stem).tobytes())
                    for frame in range(DISSOLVE):
                        progress = frame / (DISSOLVE - 1)
                        alpha = progress * progress * (3 - 2 * progress)
                        outgoing = read_frame(current, source.stem)
                        arrived = read_frame(following, incoming.stem)
                        stream.write(Image.blend(outgoing, arrived, alpha).tobytes())
        if encoder.wait() != 0:
            raise RuntimeError("FFmpeg could not encode the menu video")


WORLD_SIZE = (960, 540)
WORLD_FRAMES = 150


def encode_world(folder: Path) -> None:
    """D-232: průlet jedním světem (tools/world_flythrough.gd) – záběry shot_XX.rgb s prolínačkami."""
    sources = sorted(folder.glob("shot_*.rgb"))
    size = WORLD_SIZE[0] * WORLD_SIZE[1] * 3
    for source in sources:
        if source.stat().st_size != WORLD_FRAMES * size:
            raise ValueError(f"Incomplete capture: {source}")
    output = GAME / "assets/ui/menu_flythrough.ogv"
    command = [
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{WORLD_SIZE[0]}x{WORLD_SIZE[1]}", "-framerate", str(FPS), "-i", "-",
        "-an", "-c:v", "libtheora", "-q:v", "5", "-pix_fmt", "yuv420p", str(output),
    ]
    frame = lambda f: Image.frombytes("RGB", WORLD_SIZE, f.read(size))
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        with encoder.stdin as stream:
            for index, source in enumerate(sources):
                incoming = sources[(index + 1) % len(sources)]
                with source.open("rb") as current, incoming.open("rb") as following:
                    current.seek(DISSOLVE * size)
                    for _ in range(WORLD_FRAMES - 2 * DISSOLVE):
                        stream.write(frame(current).tobytes())
                    for k in range(DISSOLVE):
                        progress = k / (DISSOLVE - 1)
                        alpha = progress * progress * (3 - 2 * progress)
                        stream.write(Image.blend(frame(current), frame(following), alpha).tobytes())
        if encoder.wait() != 0:
            raise RuntimeError("FFmpeg could not encode the menu video")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot", help="Path to the Godot executable")
    parser.add_argument("--frames-dir", type=Path, help="Reuse a complete set of raw captures")
    parser.add_argument("--world", action="store_true", help="D-232: průlet jedním světem (shot_XX.rgb)")
    args = parser.parse_args()
    if args.world and args.frames_dir:
        encode_world(args.frames_dir)
        return
    if args.frames_dir:
        encode(args.frames_dir)
        return
    with tempfile.TemporaryDirectory(prefix="codemage-menu-") as directory:
        profile = str(Path(directory) / "profile")
        env = dict(os.environ, APPDATA=profile, XDG_DATA_HOME=profile, XDG_CONFIG_HOME=profile)
        subprocess.run([
            args.godot, "--path", str(GAME), "--rendering-method", "gl_compatibility",
            "--resolution", f"{SIZE[0]}x{SIZE[1]}", "--disable-vsync", "--fixed-fps", str(FPS),
            "--script", "res://tools/menu_flythrough.gd", "--", directory,
        ], check=True, env=env)
        encode(Path(directory))


if __name__ == "__main__":
    main()

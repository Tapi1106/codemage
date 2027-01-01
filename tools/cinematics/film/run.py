"""Vstup pro Blender: postaví scénu a vykreslí snímky. Pouští ho tools/cinematics/build.py.

blender -b --factory-startup --python film/run.py -- <scéna> <složka> [--frames a:b] [--stills t1,t2] [--scale 0.5]
                                                                     [--dry 1]
Pózy se počítají od nuly i pro snímky, které se nekreslí, aby pružiny a kroky vyšly v každém běhu stejně.
--dry 1 nic nekreslí, jen projde celý film. Běh, který dojde na poslední snímek, zapíše events.json (události
pro zvuk) a trace.json (kamera, střihy a klouby postav snímek po snímku pro kontrolu pohybu).
"""
import importlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from film import kit  # noqa: E402


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    scene_id, out = args[0], Path(args[1])
    options = dict(zip(args[2::2], args[3::2]))
    scene = importlib.import_module("scenes." + scene_id)
    meta = dict(scene.META)
    stage = kit.Stage(scale=float(options.get("--scale", 1.0)), samples=int(options.get("--samples", 16)))
    total = round(meta["duration"] * stage.fps)
    if "--dry" in options:
        wanted = set()
    elif "--stills" in options:
        wanted = {min(total - 1, round(float(x) * stage.fps)) for x in options["--stills"].split(",")}
    else:
        first, last = (int(x) for x in options.get("--frames", f"0:{total}").split(":"))
        wanted = set(range(first, min(last, total)))
        if "--resume" in options:          # navázání na přerušený render: co už je na disku, se nekreslí znovu
            done = {n for n in wanted if (out / f"f_{n:05d}.png").exists()}
            if total - 1 in wanted and not (out / "events.json").exists():
                done.discard(total - 1)    # poslední snímek zapisuje i události pro zvuk
            wanted -= done
            if not wanted:
                print(f"CINE {scene_id}: hotovo už dřív", flush=True)
                return
    stage.wanted = wanted                  # scéna podle toho nestaví velké kusy světa, které se v tomto běhu nekreslí
    scene.build(stage)
    out.mkdir(parents=True, exist_ok=True)
    meta.update(frames=total, fps=stage.fps, size=[stage.scene.render.resolution_x, stage.scene.render.resolution_y])
    (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    started = time.time()
    last = max(wanted) + 1 if wanted else total
    for n in range(last):
        t = n / stage.fps
        stage.begin(t)
        scene.frame(stage, t)
        stage.tick(t)
        if n in wanted:
            part = out / f"cast_{n:05d}.png"         # hotový snímek dostane jméno až po dopsání, přerušený běh nenechá půlku
            stage.render(part)
            part.replace(out / f"f_{n:05d}.png")
    print(f"CINE {scene_id}: {len(wanted)} snímků za {time.time() - started:.1f} s", flush=True)
    if last < total:
        return
    dump = dict(ensure_ascii=False, separators=(",", ":"))
    (out / "events.json").write_text(json.dumps(sorted(stage.events, key=lambda e: e["t"]), **dump), encoding="utf-8")
    (out / "trace.json").write_text(json.dumps({"fps": stage.fps, "cuts": stage.shot_cuts, "frames": stage.trace},
                                               **dump), encoding="utf-8")


main()

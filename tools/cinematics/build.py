"""Výroba filmových předělů: loutky → Blender → ffmpeg → video pro hru.

  py -3.12 tools/cinematics/build.py intro_world ada_wake     vyrobí vybrané filmy
  py -3.12 tools/cinematics/build.py all                      všechny (scény bez "internal")
  py -3.12 tools/cinematics/build.py ada_wake --stills 1,4.5  jen snímky v daných časech (ladění)
  py -3.12 tools/cinematics/build.py ada_wake --remix         jen přemíchá zvuk hotového filmu (rychlé ladění)
  py -3.12 tools/cinematics/build.py --sound-lib <složka>     zvuková knihovna + ukázky a spektrogramy

Potřebuje Blender (proměnná BLENDER nebo běžná instalace), ffmpeg a Pillow s numpy. Hráči nic z toho
nepotřebují. Videa pro hráče jdou do build/films/<kvalita>/<id>.ogv (mimo git, jsou velká) a k vydání je připraví
tools/install/build_films.py; do hry jde jen seznam game/data/cinematics.json. Mezivýsledky leží v build/cinematics.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GAME = ROOT / "game"
WORK = Path(os.environ.get("CINE_WORK", ROOT / "build" / "cinematics"))
VIDEO = Path(os.environ.get("CINE_FILMS", ROOT / "build" / "films"))
AUDIO = GAME / "assets" / "audio"
MUSIC = GAME / "assets" / "music"
LIST = GAME / "data" / "cinematics.json"

#: Podoby filmu pro hráče: plná a úsporná (menší obraz a poloviční počet snímků pro slabší počítače).
VARIANTS = ("full", "small")
SMALL_WIDTH = 1280

#: Zakódování zvuku podle druhu souboru a špička, kterou smí mít hotový soubor (kodek ji proti mixu zvedne).
AUDIO_CODEC = {".ogv": ["-c:a", "libvorbis", "-q:a", "5"], ".mp4": ["-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart"]}
PEAK_MAX, PEAK_AIM = -1.0, -1.5

#: Obrazová úprava po vykreslení: záře světlých míst (rozmazaná úměrně šířce obrazu) a jen lehce ztmavené rohy (o 12 %).
GLOW = ("format=gbrp,split=2[base][hot];[hot]lutrgb=r='clip((val-165)*2.6,0,255)':g='clip((val-165)*2.6,0,255)':"
        "b='clip((val-165)*2.6,0,255)',gblur=sigma=%g[halo];[base][halo]blend=all_mode=screen:all_opacity=0.38,"
        "vignette=angle=PI/12.5,format=yuv420p")


def blender() -> str:
    found = os.environ.get("BLENDER") or shutil.which("blender")
    if found:
        return found
    base = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Blender Foundation"
    for exe in sorted(base.glob("Blender */blender.exe"), reverse=True):
        return str(exe)
    sys.exit("Blender nenalezen. Nainstaluj ho, nebo nastav proměnnou BLENDER na cestu k blender(.exe).")


def godot() -> str:
    found = os.environ.get("GODOT") or shutil.which("godot")
    if found:
        return found
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Godot"
    for exe in sorted(base.glob("Godot_v*_console.exe"), reverse=True):
        return str(exe)
    sys.exit("Godot nenalezen. Nastav proměnnou GODOT na cestu ke konzolovému Godotu 4.7.")


def location_name(scene: str, spot=None, radius=None) -> str:
    name = scene if not spot else f"{scene}@{int(spot[0])}_{int(spot[1])}"
    return name + (f"_r{int(radius)}" if radius else "")


def export_location(scene: str, spot=None, radius=None, force: bool = False) -> Path:
    """Vyveze skutečné herní místo z Godotu (glTF + popis).

    spot = (x, z) v mapě regionu, kolem kterého se svět načte; radius = jak daleko od něj (jen jeden svět,
    výchozí 120 m). Godot potřebuje naimportovaný projekt (game/.godot); jiný checkout hry jde zadat
    proměnnou CINE_GAME.
    """
    folder = Path(os.environ.get("CINE_MAPS", WORK / "maps"))
    folder.mkdir(parents=True, exist_ok=True)
    name = location_name(scene, spot, radius)
    target = folder / f"{name}.glb"
    if target.exists() and not force:
        return target
    project = Path(os.environ.get("CINE_GAME", GAME))
    user = WORK / "godot_user"
    user.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, APPDATA=str(user), XDG_DATA_HOME=str(user))      # nesahat na uložené hry
    extra = [str(spot[0]), str(spot[1]), *([str(radius)] if radius else [])] if spot else []
    cmd = [godot(), "--headless", "--path", str(project), "-s", str(HERE / "export_location.gd"), "--", scene, str(folder),
           name, *extra]
    done = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          stdin=subprocess.DEVNULL)
    if "CINE-EXPORT" not in done.stdout or not target.exists():
        raise RuntimeError(f"Vývoz místa {name} selhal:\n" + "\n".join((done.stdout + done.stderr).splitlines()[-25:]))
    return target


def scene_meta(scene: str) -> dict:
    """META scény bez Blenderu: čte se ze zdrojáku."""
    import ast
    tree = ast.parse((HERE / "scenes" / f"{scene}.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "META":
            return ast.literal_eval(node.value)
    raise RuntimeError(f"Scéna {scene} nemá META.")


def ensure_locations(scene: str) -> None:
    """Vyveze místa, která scéna potřebuje: META["locations"] = ["prologue", ("village", 20, 27), ("city", 90, 40, 200)]."""
    for item in scene_meta(scene).get("locations", []):
        if isinstance(item, str):
            export_location(item)
        else:
            export_location(item[0], item[1:3], item[3] if len(item) > 3 else None)


def scene_ids() -> list[str]:
    return sorted(p.stem for p in (HERE / "scenes").glob("*.py") if not p.stem.startswith("_"))


def prepare() -> None:
    """Paleta, loutky a díly bossů pro Blender (jeho Python nemá Pillow)."""
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(ROOT / "tools" / "art"))
    import puppet_art
    from palette import RGB
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "palette.json").write_text(json.dumps({k: list(v) for k, v in RGB.items()}), encoding="utf-8")
    puppet_art.build_all(WORK / "puppets")
    import people_sculpt
    people_sculpt.build_all(WORK / "people")
    import surface_art
    surface_art.build_all(WORK / "surface")
    import flora_sculpt
    flora_sculpt.build_all(WORK / "flora")
    import backdrop_art
    backdrop_art.build_all(WORK / "backdrop")
    import props_sculpt
    props_sculpt.build_all(WORK / "props")
    import creature_art
    sizes = creature_art.build_all(WORK / "creatures")
    problems = creature_art.check(sizes)
    if problems:
        raise ValueError("\n".join(problems))


def run_blender(scene: str, out: Path, extra: list[str]) -> None:
    env = dict(os.environ, CINE_WORK=str(WORK), PYTHONUTF8="1")
    cmd = [blender(), "-b", "--factory-startup", "--python-exit-code", "3", "--python", str(HERE / "film" / "run.py"),
           "--", scene, str(out), *extra]
    sys.path.insert(0, str(HERE))
    import fronta
    with fronta.slot(short="--frames" not in extra):
        done = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0 or "CINE " not in done.stdout:
        tail = "\n".join((done.stdout + "\n" + done.stderr).splitlines()[-40:])
        raise RuntimeError(f"Blender u scény {scene} selhal:\n{tail}")
    full = (done.stdout + done.stderr).count("Shadow buffer full")
    if full:
        print(f"  VADA: {scene} {' '.join(extra)}: {full}× plná paměť stínů, část stínů chybí (kit.py: shadow_pool_size)", flush=True)


def frame_count(scene: str) -> tuple[int, int]:
    fps = int(os.environ.get("CINE_FPS", "24"))
    return round(scene_meta(scene)["duration"] * fps), fps


def split(total: int, pieces: int) -> list[int]:
    """Hranice kusů. Každý kus počítá pózy od začátku filmu, proto jsou pozdější kusy kratší, aby skončily zhruba naráz."""
    pose = 0.1                                          # čas výpočtu pózy proti vykreslení snímku
    ends, start = [0], 0.0
    low, high = 0.0, total * (1 + pose) * 2.0
    for _ in range(60):                                 # práce na kus: délka + pose × konec
        work, start = (low + high) / 2, 0.0
        for _ in range(pieces):
            start = (work + start) / (1 + pose)
        low, high = (low, work) if start > total else (work, high)
    start = 0.0
    for _ in range(pieces):
        start = min(float(total), (high + start) / (1 + pose))
        ends.append(round(start))
    ends[-1] = total
    return ends


def render(scene: str, jobs: int, scale: float, samples: int, resume: bool = False) -> Path:
    """Vykreslí snímky filmu. resume = nechat snímky z přerušeného běhu se stejným nastavením a dokreslit jen chybějící."""
    out = WORK / scene
    total, fps = frame_count(scene)
    stamp = json.dumps({"fps": fps, "scale": scale, "samples": samples, "total": total, "fast": os.environ.get("CINE_FAST") == "1", "shadows": 2})
    mark = out / "render.json"
    if out.exists() and not (resume and mark.exists() and mark.read_text(encoding="utf-8") == stamp):
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    mark.write_text(stamp, encoding="utf-8")
    edges = split(total, max(1, min(jobs, total // 24 or 1)))
    common = ["--scale", str(scale), "--samples", str(samples), *(["--resume", "1"] if resume else [])]
    with concurrent.futures.ThreadPoolExecutor(len(edges) - 1) as pool:
        tasks = [pool.submit(run_blender, scene, out, ["--frames", f"{a}:{b}", *common]) for a, b in zip(edges, edges[1:])]
        for task in tasks:
            task.result()
    missing = [n for n in range(total) if not (out / f"f_{n:05d}.png").exists()]
    if missing:
        raise RuntimeError(f"Scéna {scene}: chybí {len(missing)} snímků (první {missing[0]}).")
    return out


def sound(scene: str, meta: dict, out: Path, check: bool = True) -> Path:
    """Zvuková stopa filmu: hudba podle META["sound"]["music"] a řev bossů z events.json (sound/mix.py: score). Zapíše sound.wav a sound_report.json;
    když kontrola najde vadu (hlasitost, výpadek hudby) a check je zapnutý, sestavení selže."""
    sys.path.insert(0, str(HERE))
    from sound import mix, preview
    result = mix.score(meta, json.loads((out / "events.json").read_text(encoding="utf-8")), meta["duration"])
    target = preview.write_wav(out / "sound.wav", result.audio)
    report = dict(result.report, scene=scene, duration=meta["duration"], ffmpeg=measure(target))
    (out / "sound_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    music = report["music"]                            # příběhy a živly: seznam skladeb; bossové (boss_score): jedna skladba a její úseky
    pieces = music["file"] if isinstance(music, dict) else ", ".join(f"{m['file']} od {m['at']:g} s" for m in music)
    roars = "".join(f", řev v {r['t']:g} s" for r in report["roars"])
    print(f"{scene}: hudba {report['lufs']:.1f} LUFS, špička {report['ffmpeg'].get('true_peak', '?')} dBTP ({pieces}{roars})")
    for line in report["warnings"]:
        print(f"  varování: {line}")
    for line in report["problems"]:
        print(f"  VADA: {line}")
    if check and report["problems"]:
        raise RuntimeError(f"Hudba scény {scene} neprošla kontrolou (vypnout: --no-sound-check):\n  " + "\n  ".join(report["problems"]))
    return target


def measure(wav: Path) -> dict:
    """Nezávislé měření ffmpegem (filtr ebur128: integrovaná hlasitost, LRA, skutečná špička). Změří i zvuk ve videu."""
    import re
    done = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128=peak=true", "-f", "null",
                           "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = done.stderr[done.stderr.rfind("Summary:"):]
    found = {k: re.search(rf"{k}:\s+(-?[\d.]+)", text) for k in ("I", "LRA", "Peak")}
    if not all(found.values()):
        return {}
    return {"lufs": float(found["I"].group(1)), "lra": float(found["LRA"].group(1)),
            "true_peak": float(found["Peak"].group(1))}


def mux(video: Path, track: Path, codec: list[str]) -> None:
    """Vymění zvuk v hotovém videu (obraz se nepřekódovává)."""
    temp = video.with_name(video.stem + ".remix" + video.suffix)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(track), "-map", "0:v:0", "-map",
                    "1:a:0", "-c:v", "copy", *codec, "-fflags", "+bitexact", str(temp)], check=True)
    temp.replace(video)


def guard_peak(video: Path, track: Path, out: Path, check: bool = True) -> dict:
    """Změří zvuk v hotovém souboru, jak ho dekóduje přehrávač: AAC i Vorbis špičku proti mixu zvednou. Nad PEAK_MAX
    se zvuk jednou zakóduje znovu, tišeji o přebytek nad PEAK_AIM; když nestačí ani to, sestavení selže. Výsledek
    se zapíše do sound_report.json (klíč "files")."""
    found, lowered = measure(video), 0.0
    if found and found["true_peak"] > PEAK_MAX:
        lowered = round(found["true_peak"] - PEAK_AIM, 2)
        mux(video, track, ["-af", f"volume={-lowered}dB", *AUDIO_CODEC[video.suffix]])
        found = measure(video)
    found["lowered_db"] = lowered
    path = out / "sound_report.json"
    report = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    report.setdefault("files", {})[f"{video.parent.name}/{video.name}"] = found
    path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    peak = found.get("true_peak")
    print(f"  {video.name}: v hotovém souboru {found.get('lufs', '?')} LUFS, špička {'?' if peak is None else peak} dBTP"
          + (f" (ztišeno o {lowered:g} dB)" if lowered else "") + (f" – nad cílem {PEAK_AIM:g}" if peak is not None and peak > PEAK_AIM else ""))
    if check and (peak is None or peak > PEAK_MAX):
        raise RuntimeError(f"{video.name}: špička hotového zvuku {'nejde změřit' if peak is None else f'{peak} dBTP'} (smí {PEAK_MAX:g}).")
    return found


def remix(scene: str, preview: Path | None, quality: int, check: bool, draft: bool = False) -> None:
    """Přemíchá jen zvuk už vykresleného filmu (nebo suchého běhu --dry) podle aktuální META scény."""
    out = next((f for f in (WORK / scene, WORK / "dry" / scene) if (f / "events.json").exists()), None)
    if out is None:
        raise RuntimeError(f"Scéna {scene}: není co přemíchat – chybí events.json (vykresli film, nebo pusť --dry).")
    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    meta.update({k: v for k, v in scene_meta(scene).items() if k not in ("frames", "fps", "size")})
    track = sound(scene, meta, out, check)
    done = []
    for video in (*(VIDEO / v / f"{scene}.ogv" for v in VARIANTS), preview / f"{scene}.mp4" if preview else None):
        if video is not None and video.exists() and not (video.suffix == ".ogv" and (draft or meta.get("internal"))):
            mux(video, track, AUDIO_CODEC[video.suffix])
            guard_peak(video, track, out, check)
            done.append(str(video))
    if not done and (out / "f_00000.png").exists():
        encode(scene, out, preview, quality, check, draft)
        done.append("nové video ze snímků")
    print(f"{scene}: zvuk přemíchán ({', '.join(done) or 'jen ' + str(track)})")


def master(scene: str, out: Path, folder: Path) -> Path:
    """Obraz filmu bez zvuku a titulků v téměř bezztrátové kvalitě; snímky se po ověření počtu smažou (jeden film jich má
    i 30 GB). Video do hry se z něj dá vyrobit kdykoli znovu bez renderu (--from-master)."""
    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    folder.mkdir(parents=True, exist_ok=True)
    target, part = folder / f"{scene}.mkv", folder / f"{scene}.part.mkv"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(meta["fps"]), "-i", str(out / "f_%05d.png"), "-vf",
                    GLOW % (meta["size"][0] / 80), "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(part)], check=True)
    count = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets",
                            "-of", "csv=p=0", str(part)], capture_output=True, text=True).stdout.strip().strip(",")
    if count != str(meta["frames"]):
        raise RuntimeError(f"Scéna {scene}: předloha má {count} snímků, čekáno {meta['frames']}.")
    part.replace(target)
    for name in ("meta.json", "events.json"):
        shutil.copyfile(out / name, folder / f"{scene}.{name}")
    for frame in out.glob("f_*.png"):
        frame.unlink()
    return target


def encode(scene: str, out: Path, preview: Path | None, quality: int, check: bool = True, draft: bool = False,
           source: Path | None = None) -> dict:
    """Snímky (nebo předloha z master()) a zvuk → video do hry (.ogv) a náhled MP4 s titulky. draft = jen náhled, soubory
    hry se nezmění."""
    meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
    track = sound(scene, meta, out, check)
    frames = ["-framerate", str(meta["fps"]), "-i", str(out / "f_%05d.png")]
    look = "null" if source else GLOW % (meta["size"][0] / 80)
    if source:
        frames = ["-i", str(source)]
    base = ["ffmpeg", "-y", "-loglevel", "error", *frames, "-i", str(track), "-map", "0:v:0", "-map", "1:a:0", "-vf", look]
    if not draft and not meta.get("internal"):
        def variant(name: str) -> Path:
            fps, size = meta["fps"], look
            if name == "small":
                fps = fps // 2 if fps >= 100 else fps
                size += f",fps={fps},scale={SMALL_WIDTH}:-2:flags=lanczos"
            target = VIDEO / name / f"{scene}.ogv"
            target.parent.mkdir(parents=True, exist_ok=True)
            part = target.with_name(f"{scene}.part.ogv")
            subprocess.run([*base[:-1], size, "-c:v", "libtheora", "-q:v", str(quality), "-pix_fmt", "yuv420p", "-g", str(fps * 2),
                            "-fflags", "+bitexact",   # stejné video = stejný součet, build_films.py ho nenahraje znovu
                            *AUDIO_CODEC[".ogv"], str(part)], check=True)
            part.replace(target)
            return target

        with concurrent.futures.ThreadPoolExecutor(len(VARIANTS)) as pool:
            for target in pool.map(variant, VARIANTS):
                guard_peak(target, track, out, check)
    if preview:
        preview.mkdir(parents=True, exist_ok=True)
        base[-1] = look + subtitles(meta, out)
        subprocess.run([*base, "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
                        *AUDIO_CODEC[".mp4"], str(preview / f"{scene}.mp4")], check=True, cwd=out)
        guard_peak(preview / f"{scene}.mp4", track, out, check)
    return meta


def subtitles(meta: dict, out: Path) -> str:
    """Filtr, který do náhledového MP4 vpálí české titulky (ve hře je kreslí přehrávač z cinematics.json)."""
    captions = meta.get("captions") or []
    if not captions:
        return ""

    def stamp(t: float) -> str:
        return f"{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}"

    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {meta['size'][0]}", f"PlayResY: {meta['size'][1]}", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, "
             "Shadow, Alignment, MarginL, MarginR, MarginV",
             f"Style: film,Arial,{round(meta['size'][1] * 0.058)},&H00D8ECF4,&H00100408,&H80000000,0,1,2.5,0,2,90,90,"
             f"{round(meta['size'][1] * 0.06)}", "",
             "[Events]", "Format: Layer, Start, End, Style, Text"]
    for a, b, cs, *_ in captions:
        lines.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},film,{cs}")
    (out / "titulky.ass").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ",ass=titulky.ass"


def sound_library(folder: Path | None) -> None:
    """Vyrobí celou zvukovou knihovnu do mezipaměti; se složkou uloží i ukázky (WAV) a spektrogramy.

    Každý zvuk dostane posudek (čistý tón, podzvuk pod 30 Hz, useknutý konec i surový konec generátoru,
    slyšitelnost těžkých zvuků na malých reproduktorech, ostrost úderů do tvrdého) a knihovna jako celek druhý:
    varianty druhu se musejí lišit průběhem nebo barvou, druhy téže rodiny nesmějí znít zaměnitelně a složené
    zvuky nesmějí být jeden šumový záblesk. Vady se vypíšou a příkaz skončí chybou – knihovna s vadou do filmů
    nepatří. Ostatní soubory v cílové složce se nemění."""
    sys.path.insert(0, str(HERE))
    from sound import library, preview as pv
    count, problems = library.build_all()
    print(f"knihovna: {count} zvuků ({len(library.SPECS)} jmen) v {library.CACHE}")
    if folder:
        for name in library.SPECS:
            wav = pv.write_wav(folder / "knihovna" / f"{name}.wav", pv.demo(name))
            pv.spectrogram(wav, folder / "spektra" / f"{name}.png")
        print(f"ukázky (o {-pv.DEMO_GAIN:g} dB tišší než knihovna, aby se náběhy neořízly): {folder / 'knihovna'},"
              f" spektrogramy: {folder / 'spektra'}")
    for line in problems:
        print(f"  VADA: {line}")
    if problems:
        raise SystemExit(f"knihovna: {len(problems)} vad v posudcích zvuků")
    print("knihovna: posudky všech zvuků bez vad")


def contact_sheet(folder: Path, columns: int = 3, width: int = 640) -> Path:
    """Složí vykreslené snímky do jednoho obrázku, ať jde záběr zkontrolovat jedním pohledem."""
    from PIL import Image
    files = sorted(folder.glob("f_*.png"))
    tiles = [Image.open(f).convert("RGB") for f in files]
    height = round(width * tiles[0].height / tiles[0].width)
    rows = (len(tiles) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * width, rows * height), (0, 0, 0))
    for index, tile in enumerate(tiles):
        sheet.paste(tile.resize((width, height), Image.LANCZOS), (index % columns * width, index // columns * height))
    target = folder / "sheet.png"
    sheet.save(target)
    return target


def write_list() -> None:
    """Seznam filmů pro hru: délka, titulky a pořadí v galerii. Skládá se z META všech hotových scén."""
    entries = {}
    for scene in scene_ids():
        meta_path = WORK / scene / "meta.json"
        if not meta_path.exists() or not (VIDEO / "full" / f"{scene}.ogv").exists():
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("internal"):
            continue
        entries[scene] = {
            "title": meta.get("title", {"cs": scene, "en": scene}),
            "duration": meta["duration"],
            "order": meta.get("order", 100),
            "trigger": meta.get("trigger", ""),
            "captions": [{"from": a, "to": b, "cs": cs, "en": en} for a, b, cs, en in meta.get("captions", [])],
        }
    if LIST.exists():
        old = json.loads(LIST.read_text(encoding="utf-8"))
        for scene, entry in old.items():
            if scene not in entries and (HERE / "scenes" / f"{scene}.py").exists():
                entries[scene] = entry
    ordered = dict(sorted(entries.items(), key=lambda item: (item[1]["order"], item[0])))
    LIST.write_text(json.dumps(ordered, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenes", nargs="*")
    parser.add_argument("--stills", help="časy v sekundách oddělené čárkou; vykreslí jen tyto snímky")
    parser.add_argument("--dry", action="store_true",
                        help="nic nekreslí, jen projde film a zapíše events.json a trace.json do build/cinematics/dry/<scéna>")
    parser.add_argument("--jobs", type=int, default=3, help="kolik Blenderů běží najednou")
    parser.add_argument("--scale", type=float, default=1.0, help="zmenšení obrazu pro rychlý náhled")
    parser.add_argument("--samples", type=int, default=16)
    parser.add_argument("--quality", type=int, default=5, help="kvalita Theory 0–10")
    parser.add_argument("--preview", type=Path, help="složka pro náhledová MP4")
    parser.add_argument("--no-prepare", action="store_true")
    parser.add_argument("--remix", action="store_true",
                        help="jen přemíchá zvuk už vykreslených filmů (bez renderu) a vymění ho ve videích")
    parser.add_argument("--sound-lib", nargs="?", const="", metavar="SLOŽKA",
                        help="vyrobí zvukovou knihovnu filmů; se složkou uloží i ukázky WAV a spektrogramy")
    parser.add_argument("--draft", action="store_true",
                        help="jen náhled (--preview): nepřepíše video ve hře ani seznam filmů – pro rozdělanou práci")
    parser.add_argument("--fast", action="store_true",
                        help="rychlý náhled pohybu ke schválení: bez stínů a vyhlazení, 60 sn./s, 5× rychlejší; jen s --preview")
    parser.add_argument("--resume", action="store_true",
                        help="naváže na přerušený render se stejným nastavením (dokreslí jen chybějící snímky)")
    parser.add_argument("--master", type=Path, metavar="SLOŽKA",
                        help="uloží i předlohu bez zvuku v téměř bezztrátové kvalitě, snímky smaže a videa vyrobí z ní")
    parser.add_argument("--from-master", action="store_true", help="nic nekreslí, videa vyrobí z předlohy ve složce --master")
    parser.add_argument("--list", action="store_true", help="jen znovu složí game/data/cinematics.json z hotových filmů")
    parser.add_argument("--no-sound-check", action="store_true",
                        help="vady zvuku (hlasitost, useknutý konec, ticho, zaniklé události) jen vypíše, nezastaví")
    parser.add_argument("--export", action="store_true",
                        help="jen vyveze herní místo: build.py --export <scéna hry> [x z [poloměr]]")
    args = parser.parse_args()
    if args.fast:
        args.draft = True
        args.scale = args.scale if args.scale != 1.0 else 0.6
        os.environ["CINE_FAST"] = "1"
        os.environ.setdefault("CINE_FPS", "60")
    if args.preview:
        args.preview = args.preview.resolve()       # ffmpeg běží v pracovní složce filmu
    elif args.draft:
        parser.error("--draft vyrábí jen náhled, přidej --preview SLOŽKA")
    if args.sound_lib is not None:
        sound_library(Path(args.sound_lib) if args.sound_lib else None)
        if not args.scenes:
            return
    if args.list:
        write_list()
        return
    if not args.scenes:
        parser.error("zadej scénu (nebo all)")
    if args.export:
        spot = (float(args.scenes[1]), float(args.scenes[2])) if len(args.scenes) >= 3 else None
        radius = float(args.scenes[3]) if len(args.scenes) >= 4 else None
        print(export_location(args.scenes[0], spot, radius, force=True))
        return
    scenes = [s for s in scene_ids() if not scene_meta(s).get("internal")] if args.scenes == ["all"] else args.scenes
    check = not args.no_sound_check
    if args.remix:
        for scene in scenes:
            remix(scene, args.preview, args.quality, check, args.draft)
        if not args.draft and any(not scene_meta(s).get("internal") for s in scenes):
            write_list()
        return
    if not args.no_prepare:
        prepare()
    for scene in scenes:
        if not args.from_master:
            ensure_locations(scene)
        if args.dry:
            out = WORK / "dry" / scene
            run_blender(scene, out, ["--dry", "1", "--scale", "0.25"])
            print(f"{scene}: záznam v {out}")
            continue
        if args.stills:
            out = WORK / "stills" / scene
            if out.exists():
                shutil.rmtree(out)
            run_blender(scene, out, ["--stills", args.stills, "--scale", str(args.scale), "--samples", str(args.samples)])
            print(f"{scene}: snímky v {out}, přehled {contact_sheet(out)}")
            continue
        source = args.master.resolve() / f"{scene}.mkv" if args.master else None
        if args.from_master:
            out = WORK / scene
            out.mkdir(parents=True, exist_ok=True)
            for name in ("meta.json", "events.json"):
                shutil.copyfile(source.with_name(f"{scene}.{name}"), out / name)
        else:
            out = render(scene, args.jobs, args.scale, args.samples, args.resume)
            if source:
                master(scene, out, source.parent)
        meta = encode(scene, out, args.preview, args.quality, check, args.draft, source)
        print(f"{scene}: {meta['frames']} snímků, {meta['duration']} s")
    if not args.stills and not args.dry and not args.draft:
        write_list()


if __name__ == "__main__":
    main()

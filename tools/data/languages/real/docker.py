"""Společné spuštění C# a Javy: jeden kontejner, složka s úlohami připojená do /work.

Runner v kontejneru zapisuje results.jsonl po řádcích. Po časovém limitu nebo pádu skončí a skript ho pustí znovu;
úlohu, na které skončil, přeskočí.
"""
import json
import shutil
import subprocess
import uuid
from pathlib import Path

from real.common import Unavailable

LIMIT = 110          # sekund na celý jazyk
LOOP = 'n=0; until {command}; do n=$((n+1)); [ $n -ge 60 ] && break; done'


def run(image, work, setup, command):
    """setup je shellový skript překladu runneru, command jeho spuštění. Vrací {(úloha, test): výsledek}."""
    docker = shutil.which("docker.exe") or shutil.which("docker")
    if not docker:
        raise Unavailable("chybí docker")
    name = "codemage-verify-" + uuid.uuid4().hex[:8]
    script = "set -e\n%s\nset +e\n%s\n" % (setup, LOOP.format(command=command))
    try:
        process = subprocess.run(
            [docker, "run", "--rm", "--network", "none", "--pull", "never", "--name", name,
             "--mount", "type=bind,source=%s,target=/work" % Path(work).resolve().as_posix(), image, "sh", "-c", script],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=LIMIT)
    except subprocess.TimeoutExpired:
        subprocess.run([docker, "kill", name], capture_output=True)
        process = None
    if process and process.returncode and not (Path(work) / "results.jsonl").exists():
        raise Unavailable("kontejner %s skončil chybou:\n%s" % (image, (process.stdout + process.stderr)[-2000:]))
    return read(work)


def read(work):
    log = Path(work) / "results.jsonl"
    results, broken = {}, {}
    for line in log.read_text(encoding="utf-8", errors="replace").split("\n") if log.exists() else []:
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if "compile" in record:
            broken[record["job"]] = record["compile"]
        else:
            results[(record.pop("job"), record.pop("case"))] = record
    return results, broken


def complete(jobs, results, broken):
    """Doplní testy bez výsledku: nepřeložené, přeskočené po limitu, nedoběhlé."""
    for number, job in enumerate(jobs):
        stopped = False
        for i in range(len(job.cases)):
            if number in broken:
                results[(number, i)] = {"status": "compile", "error": broken[number]}
            elif (number, i) not in results:
                results[(number, i)] = {"status": "skipped"} if stopped else {"status": "crash", "error": "nedoběhlo"}
            stopped = stopped or results[(number, i)]["status"] in ("timeout", "crash")
    return results

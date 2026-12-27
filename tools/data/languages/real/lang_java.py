"""Java: Runner.java přeloží každou úlohu zvlášť jako třídu Q. Stačí JDK 25+ v PATH nebo JAVA_HOME, jinak kontejner."""
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from real import docker, typed

IMAGE = "eclipse-temurin:25-jdk"
HERE = Path(__file__).resolve().parent
SETUP = "javac -encoding utf-8 -d /tmp/shim /work/Game.java\njavac -encoding utf-8 -d /tmp/run /work/Runner.java"
OPTIONS = ["-Xss4m", "-Duser.language=en", "-Duser.country=US", "-Dfile.encoding=UTF-8"]
COMMAND = "java %s -cp /tmp/run Runner" % " ".join(OPTIONS)


def source(job):
    """Funkce mimo třídu patří do třídy Q; importy musí před ni."""
    imports, body = typed.hoist("java", job.code)
    members = typed.harness("java", job) if job.kind == "call" else ""
    return "import module java.base;\n%sclass Q extends Game {\n%s\n%s\n}\n" % (imports, body, members)


def local_jdk():
    """Složka bin s JDK 25 nebo novějším, jinak None."""
    javac = shutil.which("javac", path=os.path.join(os.environ.get("JAVA_HOME", ""), "bin")) or shutil.which("javac")
    if not javac:
        return None
    said = subprocess.run([javac, "-version"], capture_output=True, text=True)
    version = re.search(r"javac (\d+)", said.stdout + said.stderr)
    return Path(javac).parent if version and int(version[1]) >= 25 else None


def run_local(jdk, work):
    """Stejný postup jako v kontejneru: po limitu nebo pádu se runner pustí znovu a úlohu přeskočí."""
    tmp = work / "tmp"
    for folder, name in (("shim", "Game.java"), ("run", "Runner.java")):
        subprocess.run([jdk / "javac", "-encoding", "utf-8", "-d", tmp / folder, work / name], check=True)
    command = [jdk / "java", *OPTIONS, "-Dwork=%s" % work, "-Dtmp=%s" % tmp, "-cp", tmp / "run", "Runner"]
    end = time.monotonic() + docker.LIMIT
    for _ in range(60):
        try:
            if subprocess.run(command, capture_output=True, timeout=max(1, end - time.monotonic())).returncode == 0:
                break
        except subprocess.TimeoutExpired:
            break
    return docker.read(work)


def run(jobs):
    early = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        work = Path(work)
        for name in ("Runner.java", "Game.java"):
            shutil.copy(HERE / name, work)
        (work / "count").write_text(str(len(jobs)))
        for number, job in enumerate(jobs):
            folder = work / "jobs" / str(number)
            folder.mkdir(parents=True)
            kind = job.kind
            try:
                code = source(job)
            except (ValueError, TypeError, KeyError) as error:
                early[number], code, kind = str(error), "class Q {}", "compile"
            (folder / "Q.java").write_text(code, encoding="utf-8", newline="\n")
            (folder / "cases").write_text("\n".join([kind] + [str(i) for i in range(len(job.cases))]) + "\n")
            for i, case in enumerate(job.cases):
                (folder / ("in_%d" % i)).write_bytes(case.stdin.encode("utf-8"))
        jdk = local_jdk()
        results, broken = run_local(jdk, work) if jdk else docker.run(IMAGE, work, SETUP, COMMAND)
    broken.update(early)
    return docker.complete(jobs, results, broken), [""] * len(jobs)

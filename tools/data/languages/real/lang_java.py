"""Java: Runner.java v kontejneru přeloží každou úlohu zvlášť jako třídu Q."""
import shutil
import tempfile
from pathlib import Path

from real import docker, typed

IMAGE = "eclipse-temurin:25-jdk"
HERE = Path(__file__).resolve().parent
SETUP = "javac -encoding utf-8 -d /tmp/shim /work/Game.java\njavac -encoding utf-8 -d /tmp/run /work/Runner.java"
COMMAND = "java -Xss4m -Duser.language=en -Duser.country=US -Dfile.encoding=UTF-8 -cp /tmp/run Runner"


def source(job):
    """Funkce mimo třídu patří do třídy Q; importy musí před ni."""
    imports, body = typed.hoist("java", job.code)
    members = typed.harness("java", job) if job.kind == "call" else ""
    return "import module java.base;\n%sclass Q extends Game {\n%s\n%s\n}\n" % (imports, body, members)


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
        results, broken = docker.run(IMAGE, work, SETUP, COMMAND)
    broken.update(early)
    return docker.complete(jobs, results, broken), [""] * len(jobs)

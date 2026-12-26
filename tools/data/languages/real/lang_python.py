"""Python: každá úloha má vlastní proces Pythonu 3.12, každý test vlastní jmenný prostor (runner.py)."""
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from real.common import RUN_SECONDS

RUNNER = Path(__file__).with_name("runner.py")


def _run(job):
    payload = {"code": job.code, "kind": job.kind, "entry": job.entry,
               "cases": [{"args": c.args, "stdin": c.stdin, "expect": c.expect[0]} for c in job.cases]}
    with tempfile.TemporaryDirectory() as folder:   # programy smějí psát soubory
        process = subprocess.Popen([sys.executable, "-I", "-X", "utf8", str(RUNNER)], cwd=folder, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                                   env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        try:
            out, _ = process.communicate(json.dumps(payload), timeout=RUN_SECONDS * max(1, len(job.cases)))
            late = "crash"
        except subprocess.TimeoutExpired:
            process.kill()
            out, _ = process.communicate()
            late = "timeout"
    rows = [json.loads(line) for line in out.split("\n") if line]
    if len(rows) < len(job.cases):
        rows.append({"status": late})
    return rows + [{"status": "skipped"}] * (len(job.cases) - len(rows))


def run(jobs):
    with ThreadPoolExecutor(8) as pool:
        done = list(pool.map(_run, jobs))
    return {(j, c): row for j, rows in enumerate(done) for c, row in enumerate(rows)}, [""] * len(jobs)

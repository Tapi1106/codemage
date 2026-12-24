"""JavaScript: jeden proces node, každý test ve vlastním kontextu (runner.js)."""
import json
import shutil
import subprocess
from pathlib import Path

from real.common import RUN_SECONDS, Unavailable


def run(jobs):
    node = shutil.which("node")
    if not node:
        raise Unavailable("chybí node")
    payload = [{"code": job.code, "kind": job.kind, "entry": job.entry,
                "cases": [{"args": c.args, "stdin": c.stdin, "expect": c.expect[0]} for c in job.cases]} for job in jobs]
    process = subprocess.run([node, str(Path(__file__).with_name("runner.js")), str(RUN_SECONDS * 1000)],
                             input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8")
    results = {}
    for line in process.stdout.split("\n"):
        if line:
            record = json.loads(line)
            results[(record.pop("job"), record.pop("case"))] = record
    return results, [""] * len(jobs)

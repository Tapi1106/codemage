"""C#: Runner.cs v kontejneru .NET přeloží každou úlohu Roslynem jako samostatný program."""
import json
import shutil
import tempfile
from pathlib import Path

from real import docker, typed

IMAGE = "mcr.microsoft.com/dotnet/sdk:9.0"
HERE = Path(__file__).resolve().parent
SETUP = r"""
C=$(ls -d /usr/share/dotnet/sdk/*/Roslyn/bincore)
mkdir /tmp/run
cp $C/Microsoft.CodeAnalysis.dll $C/Microsoft.CodeAnalysis.CSharp.dll /tmp/run/
for f in /usr/share/dotnet/packs/Microsoft.NETCore.App.Ref/*/ref/net9.0/*.dll; do echo "-r:$f"; done > /tmp/refs.rsp
dotnet $C/csc.dll -noconfig -nologo -nowarn:CS1701,CS8632 @/tmp/refs.rsp -r:/tmp/run/Microsoft.CodeAnalysis.dll \
    -r:/tmp/run/Microsoft.CodeAnalysis.CSharp.dll -out:/tmp/run/Runner.dll /work/Runner.cs
V=$(ls /usr/share/dotnet/shared/Microsoft.NETCore.App | head -n 1)
echo "{\"runtimeOptions\":{\"tfm\":\"net9.0\",\"framework\":{\"name\":\"Microsoft.NETCore.App\",\"version\":\"$V\"}}}" > /tmp/run/Runner.runtimeconfig.json
"""


def run(jobs):
    payload, early = [], {}
    for number, job in enumerate(jobs):
        members = ""
        try:
            if job.kind == "call":
                members = typed.harness("csharp", job)
        except (ValueError, TypeError, KeyError) as error:
            early[number] = str(error)
        usings, body = typed.hoist("csharp", job.code)
        payload.append({"kind": "compile" if number in early else job.kind, "code": "" if number in early else usings + body,
                        "members": members, "cases": [{"stdin": c.stdin} for c in job.cases]})
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        for name in ("Runner.cs", "Game.cs"):
            shutil.copy(HERE / name, work)
        (Path(work) / "jobs.json").write_text(json.dumps(payload), encoding="utf-8")
        results, broken = docker.run(IMAGE, work, SETUP, "dotnet /tmp/run/Runner.dll")
    broken.update(early)
    return docker.complete(jobs, results, broken), [""] * len(jobs)

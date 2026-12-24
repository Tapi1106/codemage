"""Znovu vytvoří očekávané výstupy *.out skutečným sqlite3 (py -3.12 expected.py). Potřebuje sqlite3 3.52 nebo novější v PATH."""
import pathlib
import subprocess

for script in sorted(pathlib.Path(__file__).parent.glob("*.sql")):
    done = subprocess.run(["sqlite3", "-bail", "-cmd", ".nullvalue NULL", "-cmd", "PRAGMA foreign_keys=ON;", ":memory:"],
                          input=script.read_bytes(), capture_output=True)
    if done.returncode or done.stderr:
        print(script.name, done.stderr.decode("utf-8", "replace"))
    script.with_suffix(".out").write_bytes(done.stdout.replace(b"\r\n", b"\n"))

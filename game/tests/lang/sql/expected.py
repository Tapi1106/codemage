"""Znovu vytvoří očekávané výstupy *.out skutečným sqlite3 (py -3.12 expected.py). Potřebuje sqlite3 3.52 nebo novější v PATH."""
import pathlib
import subprocess

SETTINGS = b".nullvalue NULL\nPRAGMA foreign_keys=ON;\n"

for script in sorted(pathlib.Path(__file__).parent.glob("*.sql")):
    done = subprocess.run(["sqlite3", ":memory:"], input=SETTINGS + script.read_bytes(), capture_output=True)
    if done.returncode or done.stderr:
        print(script.name, done.stderr.decode("utf-8", "replace"))
    script.with_suffix(".out").write_bytes(done.stdout.replace(b"\r\n", b"\n"))

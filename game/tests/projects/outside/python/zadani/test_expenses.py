from pathlib import Path
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory() as work:
    def run(commands):
        return subprocess.check_output([sys.executable, Path(__file__).with_name("main.py").resolve()],
                                       cwd=work, input=commands, text=True)
    assert run("pridej vlak 9\ncelkem\n") == "9\n"
    assert run("pridej vlak 0\nsoucet vlak\n") == "chyba\n9\n"

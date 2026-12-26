"""stdin: úloha z lang_python.py, stdout: jeden řádek JSON za každý test."""
import contextlib
import copy
import io
import json
import math
import re
import sys
from enum import IntEnum
from pathlib import Path

ELEMENTS = "ARCANE FIRE ICE LIGHTNING EARTH POISON WIND LIGHT SHADOW".split()
EVENTS = "LOW_HP ENEMY_KILLED MANA_EMPTY HIT CAST DASH LEVEL_UP SHIELD_BLOCK PRECISE_HIT".split()


class Vec2:
    def __init__(self, x=0, y=0): self.x, self.y = x, y
    def __add__(self, o): return Vec2(self.x + o.x, self.y + o.y)
    def __sub__(self, o): return Vec2(self.x - o.x, self.y - o.y)
    def __mul__(self, k): return Vec2(self.x * k, self.y * k)
    def length(self): return math.hypot(self.x, self.y)
    def normalized(self): return self * (1 / self.length()) if self.length() else Vec2()


def world():
    return {"__name__": "__main__", "vec2": Vec2, "wait": lambda *a: None, "rand": lambda a, b=0: a, "level": lambda: 1,
            "Element": IntEnum("Element", ELEMENTS, start=0), "Event": IntEnum("Event", EVENTS, start=0)}


def split(code):
    """Víc souborů v jednom textu, stejné značky jako CompilerBackend.split_files."""
    parts = re.split(r"(?m)^// ===== soubor: (\S+) =====[ \t]*\n?", code)
    return dict(zip(parts[1::2], parts[2::2])) if len(parts) > 1 else {"main.py": code}


def plain(value):
    if isinstance(value, (list, tuple, set, frozenset)):
        return [plain(v) for v in value]
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    return value if value is None or isinstance(value, (bool, int, float, str)) else str(value)


def one(job, case, sources):
    out = io.StringIO()
    space, value, args = world(), None, copy.deepcopy(case["args"])
    for name in [n for n in sys.modules if n + ".py" in sources]:
        del sys.modules[name]
    sys.stdin = io.StringIO(case["stdin"])
    try:
        programs = {name: compile(text, name, "exec") for name, text in sources.items()}
    except SyntaxError as error:
        return {"status": "compile", "error": "%s:%s: %s: %s" % (error.filename, error.lineno, type(error).__name__, error.msg)}
    if job["kind"] == "compile":
        return {"status": "ok", "value": None, "stdout": ""}
    calls = []
    sys.setprofile(lambda frame, event, _: calls.append(1) if event == "call" and frame.f_code.co_name == "main" else None)
    try:
        with contextlib.redirect_stdout(out):
            exec(programs["main.py"], space)
            sys.setprofile(None)
            entry = space.get(job["entry"])
            if job["kind"] == "call":
                if entry is None:
                    return {"status": "error", "error": "chybí funkce " + job["entry"]}
                value = entry(*args)
            elif callable(entry) and not calls:
                value = entry()
    except SystemExit:
        pass
    except Exception as error:
        return {"status": "error", "error": "%s: %s" % (type(error).__name__, error), "stdout": out.getvalue()}
    finally:
        sys.setprofile(None)
    return {"status": "ok", "value": plain(args if case["expect"] == "args" else value), "stdout": out.getvalue()}


def main():
    job = json.loads(sys.stdin.read())
    sources = split(job["code"])
    for name, text in sources.items():
        if name != "main.py":
            Path(name).write_text(text, encoding="utf-8")
    sys.path.insert(0, str(Path.cwd()))
    for case in job["cases"]:
        print(json.dumps(one(job, case, sources)), file=sys.__stdout__, flush=True)


main()

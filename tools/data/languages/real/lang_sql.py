"""SQL: skutečné SQLite z Pythonu, pro každý test nová databáze v paměti."""
import sqlite3
import time

from real.common import RUN_SECONDS

# Tabulky herních kouzel a háčků (docs/LANGUAGES.md, část SQL), každá s jedním řádkem.
GAME_TABLES = {
    "me": "hp max_hp mana max_mana x y face_x face_y level", "enemies": "id hp max_hp x y distance weakness is_boss",
    "world": "time", "incoming": "amount element critical pierce", "spell": "hit damage element target",
    "stats": "hp speed magic mana regen", "event": "name", "owl": "x y", "state": "key value", "ticks": "n dt",
    "finish": "n",
}
ACTIONS = "action element power target dx dy seconds reach text"


def quote(name):
    return '"%s"' % name.replace('"', '""')


def column(spec):
    """Sloupec tabulky úkolu: jen jméno, nebo jméno s typem a pravidlem (id INTEGER PRIMARY KEY)."""
    return spec if " " in spec else quote(spec)


def statements(script):
    """Rozdělí skript po příkazech; středník v textu ani v triggeru nedělí."""
    buffer = ""
    for piece in script.split(";"):
        buffer += piece + ";"
        if sqlite3.complete_statement(buffer):
            yield buffer
            buffer = ""
    if buffer.strip(" \t\r\n;"):
        yield buffer


def text(value):
    """Jako sqlite3 se zapnutým .nullvalue NULL."""
    if value is None:
        return "NULL"
    if isinstance(value, float):
        out = "%.15g" % value
        return out if any(c in out for c in ".en") else out + ".0"
    return str(value)


def execute(job, case):
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")   # hra REFERENCES vynucuje
    db.create_function("RANDOM_BETWEEN", 2, lambda low, high: low)
    try:
        tables = case.tables
        if job.kind == "compile":
            tables = {name: {"columns": columns.split(), "rows": [[1] * len(columns.split())]} for name, columns in GAME_TABLES.items()}
            tables["actions"] = {"columns": ACTIONS.split(), "rows": []}
        for name, table in tables.items():
            columns = table["columns"]
            db.execute("CREATE TABLE %s (%s)" % (quote(name), ", ".join(map(column, columns))))
            db.executemany("INSERT INTO %s VALUES (%s)" % (quote(name), ", ".join("?" * len(columns))), table["rows"])
        deadline = time.monotonic() + RUN_SECONDS
        db.set_progress_handler(lambda: time.monotonic() > deadline, 1000)
        rows, output = [], []
        for statement in statements(job.code):
            cursor = db.execute(statement)
            if cursor.description is None:
                continue
            rows = [list(row) for row in cursor.fetchall()]
            output += ["|".join(map(text, row)) for row in rows]
        if case.check:
            rows = [list(row) for row in db.execute(case.check).fetchall()]
        return {"status": "ok", "value": rows, "stdout": "".join(line + "\n" for line in output)}
    except sqlite3.OperationalError as error:
        if str(error) == "interrupted":
            return {"status": "timeout"}
        return {"status": "error", "error": str(error)}
    except (sqlite3.Error, sqlite3.Warning) as error:
        return {"status": "error", "error": str(error)}
    finally:
        db.close()


def run(jobs):
    results = {(n, i): execute(job, case) for n, job in enumerate(jobs) for i, case in enumerate(job.cases)}
    return results, [""] * len(jobs)

"""Z dat jazyka poskládá úlohy (Job) stejně, jak je hodnotí hra (quests.gd, tutorial.gd)."""
import copy
import json
import re
from pathlib import Path

from real.common import Case, Job, signature

DATA = Path(__file__).resolve().parents[4] / "game" / "data"


def read(path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def whole(value):
    """JSON z Godotu může mít celá čísla jako 3.0; hra je bere jako celá (Quests.json_value)."""
    if isinstance(value, list):
        return [whole(v) for v in value]
    if isinstance(value, dict):
        return {k: whole(v) for k, v in value.items()}
    return int(value) if isinstance(value, float) and value.is_integer() else value


def label(index, test):
    return "test %d%s" % (index + 1, " (%s)" % test["category"] if test.get("category") else "")


def function_cases(tests, sql):
    cases = []
    for i, test in enumerate(tests):
        expect = ("args", test["expect_args"]) if "expect_args" in test else ("value", test.get("expect"))
        cases.append(Case(label(i, test), whole(expect), whole(test.get("args", [])), tables=whole(test.get("tables", {})),
                          check=test.get("check", ""), partial=test.get("partial", False),
                          ordered=test.get("ordered", False) if sql else True))
    return cases


def function_jobs(job_id, source, code, entry, tests, language):
    """Úloha s testy funkce. Testy s fixture mají každý vlastní překlad."""
    if tests and "fixture" in tests[0]:
        return [Job(job_id, source, code + "\n\n" + test["fixture"], "call", entry,
                    [Case(label(i, test), ("fails", test.get("expect_failure", False)))]) for i, test in enumerate(tests)]
    return [Job(job_id, source, code, "call", entry, function_cases(tests, language == "sql"))]


def run_job(job_id, source, code, entry, expect, language, tables=None):
    """Program bez testů funkce. Lekce může mít místo programu funkci, která výsledek vrací."""
    kind = "program"
    if expect[0] == "example" and language in ("java", "csharp", "c"):
        found = signature(code, entry)
        if found and found[0] != "void" and not (language == "c" and entry == "main"):
            kind = "call"
    return Job(job_id, source, code, kind, entry, [Case("spuštění", expect, tables=whole(tables or {}))])


def quest_jobs(job_id, q, language):
    kind, solution, entry = q["type"], q.get("solution", ""), q.get("entry", "main")
    if kind == "program":
        return [Job(job_id, "quests", solution, "program", entry,
                    [Case(label(i, t), ("stdout", t["expect_output"]), stdin=t.get("input", "")) for i, t in enumerate(q["tests"])])]
    if kind == "predict_output":
        return [run_job(job_id, "quests", q["code"], entry, ("stdout_trim", solution), language, q.get("tables"))]
    if kind == "demo":
        return [run_job(job_id, "quests", solution or q.get("starter_code", ""), entry, ("ran", None), language, q.get("tables"))]
    if kind == "hack":
        return [compile_job(job_id, "quests", solution, entry)]
    return function_jobs(job_id, "quests", solution, entry, q.get("tests", []), language)


def compile_job(job_id, source, code, entry="main"):
    return Job(job_id, source, code, "compile", entry, [Case("překlad", ("ran", None))])


def master_jobs(challenges, language):
    """Čekané výsledky spočítá vzorové řešení v Pythonu (stejné id a argumenty)."""
    python = {c["id"]: c for c in read(DATA / "languages" / "python" / "master.json")["challenges"]}
    for challenge in challenges:
        reference = python[challenge["id"]]
        namespace = {}
        exec(reference["solution"], namespace)
        cases = []
        for i, sample in enumerate(challenge.get("samples", [])):
            sample = whole(sample)
            expected = namespace[reference["entry"]](*copy.deepcopy(sample))
            args, tables = sample, {}
            if language == "c":   # za každým polem jeho délka (CodeLanguage.master_case)
                args = [x for value in sample for x in ([value, len(value)] if isinstance(value, list) else [value])]
            if language == "sql":
                args, tables = [], sql_tables(challenge.get("inputs", []), sample)
                expected = [[int(v) if isinstance(v, bool) else v] for v in (expected if isinstance(expected, list) else [expected])]
            cases.append(Case("ukázka %d" % (i + 1), ("value", expected), args, tables=tables))
        yield Job(challenge["id"], "master", challenge["solution"], "call", challenge.get("entry", "main"), cases)


def sql_tables(names, sample):
    tables, single = {}, {"columns": [], "rows": [[]]}
    for name, value in zip(names, sample):
        if isinstance(value, list):
            tables[name] = {"columns": ["poradi", "hodnota"], "rows": [[i + 1, v] for i, v in enumerate(value)]}
        else:
            single["columns"].append(name)
            single["rows"][0].append(value)
    if single["columns"]:
        tables["vstup"] = single
    return tables


def curriculum_jobs(data, language):
    for concept, lesson in data.get("lessons", {}).items():
        example, question = lesson.get("example"), lesson.get("question")
        if not example or not question:
            continue
        code = example["code"].replace("{v}", str(whole(example["start"])))
        answer = question["options"][question["correct"]]
        answer = str(answer.get("cs", "") if isinstance(answer, dict) else answer)
        yield run_job(concept, "curriculum", code, example.get("entry", "main"), ("example", answer), language)
    for challenge in data.get("challenges", []):
        low = {name: str(whole(bounds[0])) for name, bounds in (challenge.get("params") or {}).items()}

        def fill(value):
            if isinstance(value, str):
                exact = re.fullmatch(r"\{(\w+)\}", value)
                if exact and exact[1] in low:
                    return int(low[exact[1]])
                return re.sub(r"\{(\w+)\}", lambda m: low.get(m[1], m[0]), value)
            if isinstance(value, list):
                return [fill(v) for v in value]
            if isinstance(value, dict):
                return {k: fill(v) for k, v in value.items()}
            return value

        cases = [Case(label(i, t), ("ran", None), fill(whole(t.get("args", []))), tables=fill(whole(t.get("tables", {}))),
                      check=fill(t.get("check", "")), stdin=t.get("input", "")) for i, t in enumerate(challenge.get("tests", []))]
        yield Job(challenge["id"], "curriculum", fill(challenge["solution"]), "call", challenge.get("entry", "main"), cases)


def spells(node):
    """Všechna kouzla prologu: spell.code a final_spell.code kdekoli v datech."""
    if isinstance(node, list):
        for item in node:
            yield from spells(item)
    elif isinstance(node, dict):
        for key, value in node.items():
            if key in ("spell", "final_spell") and isinstance(value, dict) and "code" in value:
                yield value
            else:
                yield from spells(value)


def alternatives(language):
    """[(id, kód)] jiných správných řešení, viz game/tests/lang/check_content.gd."""
    text = (DATA.parent / "tests" / "lang" / "alternatives" / (language + ".txt")).read_text(encoding="utf-8")
    return [tuple(part.split("\n", 1)) for part in ("\n" + text).split("\n### ")[1:]]


def load_alternatives(language, data_root, wanted):
    """Totéž co load, ale místo vzorových řešení ta jiná."""
    folder = (data_root or DATA / "languages") / language
    quests, tasks = read(folder / "quests.json"), read(folder / "field_quests.json", {}).get("tasks", {})
    lessons = read(folder / "field_lessons.json", {})   # Python: úlohy podle id polního úkolu
    jobs, problems, found = [], [], set()
    for number, (name, code) in enumerate(alternatives(language), 1):
        name = name.strip()
        if wanted and name not in wanted:
            continue
        found.add(name)
        job_id = "%s (%d. v souboru)" % (name, number)
        try:
            if name in lessons:
                lesson = lessons[name]
                jobs += function_jobs(job_id, "alternatives", code, lesson["entry"], lesson["tests"], language)
            elif name.startswith("field_"):
                _, region, index = name.split("_")
                lesson = tasks[str(int(region))][int(index) - 1]
                jobs += function_jobs(job_id, "alternatives", code, lesson["entry"], lesson["tests"], language)
            else:
                jobs += quest_jobs(job_id, {**quests[name], "solution": code}, language)
        except (KeyError, IndexError, TypeError, ValueError) as error:
            problems.append("%s: vadná data (%s: %s)" % (job_id, type(error).__name__, error))
    return jobs, problems, found


def load(language, data_root, wanted):
    """(úlohy, chyby v datech, nalezená id z wanted)."""
    folder = (data_root or DATA / "languages") / language
    jobs, problems, found = [], [], set()

    def select(*ids):
        hit = wanted.intersection(ids)
        found.update(hit)
        return bool(hit) or not wanted

    def add(build, job_id, *ids):
        if select(job_id, *ids):
            try:
                jobs.extend(build())
            except (KeyError, IndexError, TypeError, ValueError) as error:
                problems.append("%s: vadná data (%s: %s)" % (job_id, type(error).__name__, error))

    for job_id, q in read(folder / "quests.json", {}).items():
        if "type" in q:   # příběhy hlavních úkolů kód nemají
            add(lambda: quest_jobs(job_id, q, language), job_id)

    field = read(folder / "field_quests.json", {})
    for region, tasks in field.get("tasks", {}).items():
        for i, lesson in enumerate(tasks, 1):
            job_id = "field_%02d_%d" % (int(region), i)
            add(lambda: function_jobs(job_id, "field_quests", lesson["solution"], lesson["entry"], lesson["tests"], language), job_id)
    for job_id, lesson in read(folder / "field_lessons.json", {}).items():   # Python má místa a postavy společné s C++
        add(lambda: function_jobs(job_id, "field_lessons", lesson["solution"], lesson["entry"], lesson["tests"], language), job_id)
    for q in field.get("quests", []):
        if "riddle" in q:
            riddle = q["riddle"]
            shown = {"type": "predict_output", "code": riddle["code"], "solution": riddle["answers"][riddle["correct"]], "tables": riddle.get("tables", {})}
            add(lambda: quest_jobs(q["id"], shown, language), q["id"])

    broken = read(DATA / "tutorial" / "broken_things.json", {})
    tutorial = {entry["entry"]: entry for entry in [*broken.values(), *read(DATA / "tutorial" / "forest_golem.json", [])]}
    for entry, variant in read(folder / "repairs.json", {}).items():
        lesson = {**tutorial.get(entry, {}), **variant}
        called = lesson.get("entry", entry)
        if language == "csharp" and called[0].upper() + called[1:] + "(" in lesson["solution"]:   # metody v C# začínají velkým písmenem
            called = called[0].upper() + called[1:]
        add(lambda: function_jobs(entry, "repairs", lesson["solution"], called, lesson["tests"], language),
            entry, *[key for key, value in broken.items() if value["entry"] == entry])

    for challenge in read(folder / "master.json", {}).get("challenges", []):
        add(lambda: list(master_jobs([challenge], language)), challenge["id"])

    for job in curriculum_jobs(read(folder / "curriculum.json", {}), language):
        if select(job.id):
            jobs.append(job)

    for job_id, spell in read(folder / "boss_spells.json", {}).items():
        add(lambda: [compile_job(job_id, "boss_spells", spell["source"], spell["entry"])], job_id)

    for i, spell in enumerate(spells(read(folder / "prologue.json", {}))):
        job_id = "prolog_%d" % (i + 1)
        add(lambda: [compile_job(job_id, "prologue", spell["code"], "cast")], job_id, "prologue")

    return jobs, problems, found

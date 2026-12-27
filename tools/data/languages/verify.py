"""Ověří vzorová řešení úkolů skutečnými překladači (docs/LANGUAGES.md, Obsah jazyka).

py -3.12 tools/data/languages/verify.py <python|javascript|csharp|java|c|sql> [id …] [--data <složka>] [--alternatives]

id je úkol, polní úkol, oprava (entry), výzva Mistrů, lekce, výzva nástěnky nebo kouzlo bosse.
--data je složka s podsložkami <jazyk>/*.json místo game/data/languages. Kód 1 = neshoda.
Potřebuje: Python 3.12 (python), node (javascript), gcc (c), JDK 25+ nebo Docker (java), Docker s obrazem jazyka (csharp).
"""
import argparse
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from real import common, content  # noqa: E402

LANGUAGES = ["python", "javascript", "csharp", "java", "c", "sql"]


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("language", choices=LANGUAGES)
    parser.add_argument("ids", nargs="*")
    parser.add_argument("--data", type=Path, help="složka s <jazyk>/*.json místo game/data/languages")
    parser.add_argument("--alternatives", action="store_true", help="jiná správná řešení z game/tests/lang/alternatives místo vzorových")
    options = parser.parse_args()

    load = content.load_alternatives if options.alternatives else content.load
    jobs, problems, found = load(options.language, options.data, set(options.ids))
    problems += ["%s: takový úkol v datech není" % i for i in options.ids if i not in found]
    if not jobs and not problems:
        problems.append("%s: žádný obsah k ověření" % options.language)

    try:
        results, warnings = importlib.import_module("real.lang_" + options.language).run(jobs)
    except common.Unavailable as error:
        sys.exit("Ověření neproběhlo: %s" % error)

    for job, text in zip(jobs, warnings):
        if text:
            print("upozornění %s [%s]:\n%s" % (job.id, job.source, common.indent(text)))
    cases, bad = 0, set()
    for number, job in enumerate(jobs):
        broken = None
        for index, case in enumerate(job.cases):
            cases += 1
            result = results.get((number, index)) or {"status": "crash", "error": "běh nevrátil žádný výsledek"}
            message = common.check(case, result)
            if not message:
                continue
            bad.add(number)
            if result["status"] == "compile":   # chyba překladu platí pro všechny testy, vypíše se jednou
                broken = broken or message
                continue
            problems.append("%s [%s] %s: %s" % (job.id, job.source, case.label, message))
        if broken:
            problems.append("%s [%s] %s" % (job.id, job.source, broken))

    for problem in problems:
        print(problem)
    print("%s: %d řešení, %d testů, %d řešení s chybou, %d hlášek, %d upozornění" % (
        options.language, len(jobs), cases, len(bad), len(problems), sum(bool(w) for w in warnings)))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

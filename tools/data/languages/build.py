"""Sestaví obsah jazyků do game/data/languages/<id>/.

py -3.12 tools/data/languages/build.py [python javascript csharp java c sql]

Bez argumentů sestaví všechny jazyky, které mají složku. Chyby vypíše a skončí s kódem 1, soubory přesto zapíše,
aby šla rozpracovaná část zkoušet ve hře i přes verify.py.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import kit  # noqa: E402


def build(language_id):
    language = kit.Language(language_id)
    for path in sorted((HERE / language_id).glob("*.py")):
        spec = importlib.util.spec_from_file_location("content_%s_%s" % (language_id, path.stem), path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if hasattr(module, "fill"):
            module.fill(language)
    language.save()
    return language


def main():
    chosen = sys.argv[1:] or [i for i in kit.IDS if (HERE / i).is_dir()]
    failed = False
    for language_id in chosen:
        language = build(language_id)
        errors = language.check()
        failed = failed or bool(errors)
        print("%s: %d úkolů, %d polních úloh, %d témat, %d chyb" % (language_id, len(language.quests), sum(len(p) for p in language.pools.values()), len(language.topics), len(errors)))
        for error in errors:
            print("  " + error)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

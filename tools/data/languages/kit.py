"""Společný základ obsahu jazyků (docs/LANGUAGES.md, část Obsah jazyka).

Obsah jazyka píše modul tools/data/languages/<id>/*.py. Každý modul má funkci fill(lang), která volá metody
třídy Language. Tady jsou jen tvary dat a jejich kontrola, žádné texty.

    from kit import show, hide

    def fill(js):
        js.write("r1_q02", "baker", ("Cena pečiva", "Price of pastry"),
            ("Vrať cenu za všechny housky.", "Return the price of all rolls."),
            entry="cena",
            starter="function cena(kusy, zaKus) {\\n    \\n}\\n",
            solution="function cena(kusy, zaKus) {\\n    return kusy * zaKus;\\n}\\n",
            tests=[show([3, 4], 12), show([0, 9], 0), hide([7, 1], 7)],
            hints=[("Každá houska stojí stejně.", "Every roll costs the same.")])
"""
import json
import re
import sys
import textwrap
from pathlib import Path

import errands

sys.path.append(str(Path(__file__).resolve().parents[1]))
from reflect import reflectable  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "game" / "data"
IDS = ["python", "javascript", "csharp", "java", "c", "sql"]
CODE_TYPES = {"write_function", "fix_bug", "fill_blanks", "puzzle", "predict_output", "hack", "parsons", "demo",
              "modify", "program", "native"}


def load(path):
    return json.loads((DATA / path).read_text(encoding="utf-8"))


# Jména oblastí Stromu Znalostí, která v C++ mluví o věcech jen z C++; jazyk si je smí přepsat přes region().
PLAIN_REGIONS = {
    "6": {"cs": "Propast Ozvěn", "en": "Abyss of Echoes"},
    "7": {"cs": "Citadela Záznamů", "en": "Citadel of Records"},
    "8": {"cs": "Věž Algoritmů", "en": "Tower of Algorithms"},
    "9": {"cs": "Brána Programů", "en": "Program Gate"},
    "10": {"cs": "Město Funkčních Cechů", "en": "City of Function Guilds"},
    "11": {"cs": "Sklady Algoritmů", "en": "Algorithm Warehouses"},
    "15": {"cs": "Akademie Pythonu", "en": "Python Academy"},
}
# Opravy rozbitých věcí a lekce s golemem (entry funkcí), které musí mít každý jazyk.
REPAIRS = ["uderu", "prkna", "utocit", "kroky", "stit", "reaguj"]
# Verze zadání: úkoly s jiným zadáním než ve starší vydané hře. Rozepsaný kód z uložené hry jim hra převede (Quests.ASSIGNMENTS).
# Kdo změní zadání vydaného úkolu tak, že starý kód neplatí, zvýší verzi tady i ve hře.
REVISED = {2: {"javascript": "r7_q06 r9_q07 r11_q01 r16_q03 r16_q06", "csharp": "r7_q06 r9_q07 r11_q04 r13_q04 r14_q04 r16_q05",
               "java": "r9_q07 r12_q02 r14_q04", "c": "r9_q07 r11_q04 r16_q04",
               "sql": "r9_q07 r10_q05 r11_q04 r14_q01 r14_q04 r16_q02 r17_q01"}}
BASE = {q["id"]: q for q in (load("quests/" + f.name) for f in sorted((DATA / "quests").glob("*.json")))}
# Nepovinné mezikroky 2. dějství (tools/data/act2_practice.py). Jazyk si je smí napsat po svém, zadavatel, oblast a odměny zůstanou.
PRACTICE = {q["id"]: q for q in (load("practice/" + f.name) for f in sorted((DATA / "practice").glob("*.json")))}
ANY = {**BASE, **PRACTICE}
SLOTS = [i for i, q in BASE.items() if q["type"] in CODE_TYPES]
MAINS = [i for i, q in BASE.items() if (q["type"] in ("talk", "boss") or i == "r1_meadow_patrol")]
# Zadavatel, kterého drží dialog, zámek studny nebo zkouška oblasti.
FIXED_GIVER = {"r1_q01", "r1_q06", "r4_program", *("r%d_d1" % r for r in range(2, 10)), *("r%d_boss" % r for r in range(10, 18))}


def region_of(quest_id):
    return int(re.match(r"r(\d+)_", quest_id)[1])


def givers(region):
    """Postavy, které v oblasti zadávají úkoly."""
    return {q["giver"] for q in BASE.values() if region_of(q["id"]) == region and q.get("giver")}


# ---------------------------------------------------------------- testy

def show(args, expect, category="", **more):
    """Viditelný test funkce."""
    return {"args": args, "expect": expect, "visible": True, **({"category": category} if category else {}), **more}


def hide(args, expect, category="", **more):
    """Skrytý test funkce (hraniční případ)."""
    return {**show(args, expect, category, **more), "visible": False}


def changed(args, after, visible=True):
    """Test funkce, která mění argumenty na místě (pole v C, seznam): porovná argumenty po doběhnutí."""
    return {"args": args, "expect_args": after, "visible": visible}


def io(given, printed, visible=True):
    """Test programu: přesný vstup a přesný výpis včetně konců řádků."""
    return {"input": given, "expect_output": printed, "visible": visible}


def check_code(fixture, must_fail, category, visible=True):
    """Test hráčových testů: spustí je na dodané (správné, nebo rozbité) verzi kódu."""
    return {"args": [], "fixture": fixture, "expect_failure": must_fail, "visible": visible, "category": category}


def table(columns, *rows):
    """Tabulka SQL: table("nazev kusy", ["chleba", 4], ["sůl", 1])."""
    return {"columns": columns.split() if isinstance(columns, str) else columns, "rows": [list(r) for r in rows]}


def query(tables, expect, ordered=False, check="", visible=True, category=""):
    """Test SQL: tabulky před dotazem, očekávané řádky, kontrolní dotaz pro INSERT, UPDATE a CREATE."""
    return {"args": [], "tables": tables, "expect": [list(r) for r in expect], "ordered": ordered, "check": check,
            "visible": visible, **({"category": category} if category else {})}


def show_rows(tables, expect, ordered=False, check=""):
    """Viditelný test SQL. ordered=True, když zadání chce pořadí řádků."""
    return query(tables, expect, ordered, check)


def hide_rows(tables, expect, category="", ordered=False, check=""):
    """Skrytý test SQL. category říká hráči, jaký případ nesedí."""
    return query(tables, expect, ordered, check, False, category)


# ---------------------------------------------------------------- texty

def pair(text):
    cs, en = text
    if not cs.strip() or not en.strip():
        raise ValueError("prázdný text: %r" % (text,))
    return {"cs": cs, "en": en}


def rule(pattern, cs, en):
    """Pravidlo pro constraints: vzor v kódu bez komentářů a textů, hláška při porušení."""
    re.compile(pattern)
    return {"pattern": pattern, "text_cs": cs, "text_en": en}


def code(source):
    """Kód zapsaný odsazeně v trojitých uvozovkách → bez společného odsazení a s koncem řádku."""
    return textwrap.dedent(source).strip("\n") + "\n"


class Language:
    """Obsah jednoho jazyka.

    Volitelné údaje každého úkolu: hints=[(cs, en), …] (nejvýš dvě), uses/avoid=[rule(…)], max_steps (výchozí 10000),
    after=[id] (co musí být hotové dřív, jinak platí pořadí z C++), statements (třetí hvězda za řešení do tolika příkazů), scene=(cs, en, cs při chybě, en při chybě) s {0} za první vstup a {result} za výsledek
    (v SQL je {0} první sloupec prvního řádku první tabulky a {result} poslední sloupec prvního řádku výsledku),
    similar=((cs, en), kód, (cs, en)) podobný vyřešený příklad.
    continues=id (jen mezikrok): otevře se s hráčovými soubory z toho kroku, ze starter přibudou jen soubory, které nemá.
    Mezikrok (id rN_pM z game/data/practice) je nepovinný a do kontrol povinných úkolů se nepočítá.
    """

    def __init__(self, language_id):
        self.id = language_id
        self.quests, self.pools, self.topics = {}, {}, []
        self.own_field = {}          # {id polního úkolu: úloha jen pro něj}
        self.regions, self.dialogue, self.repairs, self.boss_spells = {}, {}, {}, {}
        self.challenges, self.guide, self.prologue_edit, self.practised = {}, {}, None, {}
        self.chains, self.guild_def, self.mains = [], None, {}
        self.extra = {}
        # Python prožívá stejný příběh a polní úkoly jako C++, vlastní má jen kód (jinak by staré hry ztratily rozdělané úkoly).
        self.shared_story = language_id == "python"
        self.errors = []

    # ------------------------------------------------------------ úkoly oblastí

    def _quest(self, quest_id, kind, giver, title, story, **fields):
        if quest_id in self.quests:
            self.errors.append("%s: dvakrát" % quest_id)
        base = ANY[quest_id]
        region = region_of(quest_id)
        if (quest_id in FIXED_GIVER or quest_id in PRACTICE) and giver != base.get("giver"):
            self.errors.append("%s: zadavatel musí zůstat %s" % (quest_id, base.get("giver")))
        elif giver not in givers(region) and not (giver is None and not base.get("giver")):
            self.errors.append("%s: %s v oblasti %d úkoly nezadává (%s)" % (quest_id, giver, region, ", ".join(sorted(givers(region)))))
        hints = [pair(h) for h in fields.pop("hints", [])]
        rules = {key: fields.pop(key) for key in ("uses", "avoid", "max_steps") if key in fields}
        prerequisites = fields.pop("after", None)
        stars = {"no_hints": True, "first_try": True}
        if "statements" in fields:   # třetí hvězda za krátké řešení
            stars["statements_le"] = fields.pop("statements")
        scene, similar = fields.pop("scene", None), fields.pop("similar", None)
        q = {"type": kind, "code_language": self.id, "own_title": pair(title), "own_story": pair(story), "hints": hints,
             "constraints": rules, "stars": stars, "tests": fields.pop("tests", []), **fields}
        if scene:
            q["showcase"] = dict(zip(("cs", "en", "bad_cs", "bad_en"), scene))
        if similar:
            name, source, explain = similar
            q["similar"] = {"title": pair(name), "code": source.strip("\n"), "explain": pair(explain)}
        if giver:
            q["giver"] = giver
        if prerequisites is not None:
            q["prerequisites"] = prerequisites
        self.quests[quest_id] = q

    def _signature(self, starter, entry):
        """Řádek šablony s hlavičkou funkce, bez složené závorky."""
        for line in starter.split("\n"):
            if re.search(r"\b%s\s*\(" % re.escape(entry), line) or (self.id == "javascript" and re.search(r"\b%s\s*=" % re.escape(entry), line)):
                return line.strip().rstrip("{").strip()
        return ""

    def _function(self, kind, quest_id, giver, title, story, entry, starter, solution, tests, more):
        self._quest(quest_id, kind, giver, title, story, entry=entry, starter_code=starter, solution=solution,
                    signature="" if self.id == "sql" else self._signature(starter, entry), tests=tests, **more)

    def write(self, quest_id, giver, title, story, entry="main", starter="", solution="", tests=(), **more):
        """Napiš funkci (v SQL dotaz nebo skript, entry se neuvádí)."""
        self._function("write_function", quest_id, giver, title, story, entry, starter, solution, list(tests), more)

    def fix(self, quest_id, giver, title, story, entry="main", starter="", solution="", tests=(), **more):
        """Oprav chybu: šablona je celý kód s jednou skutečnou chybou."""
        self._function("fix_bug", quest_id, giver, title, story, entry, starter, solution, list(tests), more)

    def modify(self, quest_id, giver, title, story, entry="main", starter="", solution="", tests=(), **more):
        """Uprav hotový fungující kód podle nového zadání."""
        self._function("modify", quest_id, giver, title, story, entry, starter, solution, list(tests), more)

    def puzzle(self, quest_id, giver, title, story, entry="main", starter="", solution="", tests=(), **more):
        """Zámek studny (r1_q06): jako write, po vyřešení se studna otevře."""
        self._function("puzzle", quest_id, giver, title, story, entry, starter, solution, list(tests), more)

    def blanks(self, quest_id, giver, title, story, entry="main", starter="", solution="", tests=(), **more):
        """Doplň místa označená ____ (čtyři podtržítka)."""
        if "____" not in starter:
            self.errors.append("%s: šablona nemá ____" % quest_id)
        self._function("fill_blanks", quest_id, giver, title, story, entry, starter, solution, list(tests), more)

    def parsons(self, quest_id, giver, title, story, entry="main", lines=(), distractors=(), tests=(), **more):
        """Seřaď řádky: lines ve správném pořadí s odsazením, distractors navíc."""
        solution = "\n".join(lines) + "\n"
        self._function("parsons", quest_id, giver, title, story, entry, "", solution, list(tests),
                       {"lines": list(lines), "distractors": list(distractors), **more})
        self.quests[quest_id]["signature"] = "" if self.id == "sql" else self._signature(solution, entry)

    def predict(self, quest_id, giver, title, story, source, output, **more):
        """Předpověz výpis programu. output je přesný výpis bez posledního konce řádku. V SQL můžou být tables={…}."""
        self._quest(quest_id, "predict_output", giver, title, story, entry="main", code=source, solution=output, **more)

    def demo(self, quest_id, giver, title, story, source, **more):
        """Ukázka: hotový program, který hráč jen spustí. V SQL můžou být tables={…}, nad kterými ukázka běží."""
        self._quest(quest_id, "demo", giver, title, story, entry="main", starter_code=source, solution=source, **more)

    def program(self, quest_id, giver, title, story, starter="", solution="", tests=(), **more):
        """Celý program: čte vstup a vypisuje. Testy přes io()."""
        self._quest(quest_id, "program", giver, title, story, entry="main", starter_code=starter, solution=solution,
                    signature="", tests=list(tests), **more)

    def hack(self, quest_id, giver, title, story, entry, starter, solution, points=None, damage=None, **more):
        """Hack kouzla: měnit jde jen řádky s [EDIT]. Uspěje slabý, odražený nebo minutý zásah."""
        base = BASE[quest_id]
        self._quest(quest_id, "hack", giver, title, story, entry=entry, starter_code=starter, solution=solution,
                    signature="", hack_points=points or base.get("hack_points", 3),
                    goal={"max_damage": damage if damage is not None else base.get("goal", {}).get("max_damage", 0)}, **more)

    # ------------------------------------------------------------ ostatní části

    def field(self, region, desc, entry="main", starter="", solution="", tests=(), quest=None):
        """Malá úloha pro polní úkoly oblasti (zámek bedny, oprava kouzla u překážky): krátká chyba nebo doplnění.

        Úlohy oblasti se rozdělí jejím polním úkolům po řadě dokola, proto jich má být v oblasti aspoň pět
        a nesmějí mluvit o konkrétním místě ani postavě. quest dá úlohu jen jednomu polnímu úkolu (Python).
        """
        task = errands.task(desc, entry, starter, solution, tests)
        if quest:
            self.own_field[quest] = task
        else:
            self.pools.setdefault(region, []).append(task)

    def guild(self, name, about, relic, slot="amulet"):
        """Cech, jehož příběh se táhne všemi oblastmi. relic=(cs, en) je předmět za poslední kapitolu."""
        self.guild_def = {"name": pair(name), "about": pair(about), "relic": {**pair(relic), "slot": slot, "tier": "legendary"}}

    def chain(self, region, who, idle, steps, guild=False):
        """Zadavatel polních úkolů a jeho kroky za sebou (errands.py). idle říká, když pro hráče nic nemá."""
        self.chains.append({"region": region, "who": who, "idle": pair(idle), "steps": steps, "guild": guild})

    def main(self, quest_id, title, story):
        """Příběh hlavního úkolu oblasti (rN_main), bosse (rN_boss oblastí 1 až 9) nebo hlídky r1_meadow_patrol."""
        if quest_id not in MAINS:
            self.errors.append("%s: příběh přes main mají jen %s" % (quest_id, ", ".join(MAINS)))
        self.mains[quest_id] = {"own_title": pair(title), "own_story": pair(story)}

    def _field_story(self):
        """Polní úkoly jazyka: vlastní řetězce, k nim úlohy z field() a jejich zadavatelé."""
        errors = []
        quests, tasks = errands.build(self.id, self.chains, self.guild_def, self.pools, errors)
        idle = {}
        for region in range(1, 18):
            for number, chain in enumerate([c for c in self.chains if c["region"] == region], 1):
                idle["%s_%02d_%d" % (self.id, region, number)] = chain["idle"]
        return {"guild": self.guild_def, "idle": idle, "tasks": tasks, "quests": quests}, errors

    def topic(self, topic_id, region, name, text, mistake, example, start, options, why, task, starter, solution,
              entry="cviceni", tests=None, params=None, correct=0, note=None, main=True, columns="n"):
        """Téma: kapitola Kodexu, minilekce s ukázkou, uzel Stromu Znalostí a výzva na nástěnku. region je oblast 1 až 17.

        example obsahuje {v}, místo kterého hráč zkouší hodnoty (začíná na start). options jsou odpovědi na otázku
        „co ukázka vypíše pro start“, správná je correct. V SQL jsou testy výzvy z tables přes query(), jinak z args.
        """
        self.topics.append({"id": topic_id, "region": str(region), "name": pair(name), "text": pair(text), "mistake": pair(mistake),
                            "example": example, "start": start, "options": options, "why": pair(why), "correct": correct,
                            "note": pair(note or ("Změň vstup a sleduj výsledek.", "Change the input and watch the result.")),
                            "task": pair(task), "starter": starter, "solution": solution, "entry": entry,
                            "tests": tests, "params": params, "main": main, "columns": columns})

    def practice(self, topic_id, title, task, starter, solution, entry="cviceni", tests=None, params=None):
        """Další úloha k tématu na nástěnku a ke zkoušce. Téma jich má mít s tou z topic() aspoň tři, každou jinak postavenou.

        Text v args, expect i tables smí obsahovat {jméno} parametru z params={"a": [od, do]}; hra ho losuje.
        """
        self.extra.setdefault(topic_id, []).append({"title": pair(title), "task": pair(task), "starter": starter,
            "solution": solution, "entry": entry, "tests": tests, "params": params, "start": 5})

    def region(self, region, name):
        """Jméno oblasti ve Stromu Znalostí. Klíče: 1 až 8, jadro, 9 až 15, finale2 (viz knowledge/concepts.json)."""
        self.regions[str(region)] = pair(name)

    def say(self, key, cs, en):
        """Replika postavy "witch.done" (jména uzlů v game/data/dialogs)."""
        self.dialogue[key] = pair((cs, en))

    def repair(self, entry, template, solution, story):
        """Rozbitá věc ve vesnici a dílna golema: uderu, prkna, utocit, kroky, stit, reaguj."""
        self.repairs[entry] = {"code_language": self.id, "template": template, "solution": solution, "story": pair(story)}

    def boss_spell(self, spell_id, entry, source, hint):
        """Kouzlo bosse nebo cvičné kouzlo Ady. Upravit jde řádek s [EDIT]."""
        self.boss_spells[spell_id] = {"entry": entry, "source": reflectable(spell_id, source, self.id), "hint": pair(hint)}

    def challenge(self, challenge_id, entry, story, starter, solution, samples, inputs=None):
        """Výzva Tabule Mistrů (m_primes, m_run, m_brackets, m_pairs, m_islands, m_maze, m_knapsack, m_lis)."""
        self.challenges[challenge_id] = {"entry": entry, "story": pair(story), "starter_code": starter, "solution": solution,
                                         "samples": samples, **({"inputs": inputs} if inputs else {})}

    def guide_section(self, heading_en, cs, en, source=None, heading=None, after=None):
        """Oddíl příručky podle anglického nadpisu v guidebook.json. heading mění nadpis (cs, en).

        after je anglický nadpis oddílu z guidebook.json, za který přijde nový oddíl jen pro tento jazyk (s heading).
        """
        self.guide[heading_en] = (pair((cs, en)), source, pair(heading) if heading else None, after)

    def concepts(self, table):
        """Témata, která úkoly procvičují: {id úkolu: [id tématu, …]}. První je hlavní, z něj je lekce před úkolem."""
        self.practised.update(table)

    def prologue(self, edit):
        """edit(data) upraví kopii game/data/tutorial/prologue.json a vrátí ji."""
        self.prologue_edit = edit

    # ------------------------------------------------------------ výstup

    def _curriculum(self):
        original = load("knowledge/concepts.json")
        lessons, concepts, challenges, primary = {}, [], [], {}
        previous = []
        for t in self.topics:
            lessons[t["id"]] = {"title": t["name"], "text": t["text"], "tip": t["text"], "mistake": t["mistake"],
                "example": {"code": t["example"], "entry": "main", "start": t["start"], "note": t["note"]},
                "question": {"q": {"cs": "Co ukázka vypíše pro hodnotu %s?" % t["start"], "en": "What does the example print for %s?" % t["start"]},
                             "options": t["options"], "correct": t["correct"], "why": t["why"]}}
            concepts.append({"id": t["id"], "region": original["region_order"][int(t["region"]) - 1], "name": t["name"], "requires": previous, "main": t["main"]})
            if t["main"]:
                previous = [t["id"]]
            region = int(t["region"])
            primary.setdefault(region, t["id"])
            first = {**t, "title": t["name"]}
            for number, c in enumerate([first, *self.extra.get(t["id"], [])], 1):
                tests = c["tests"]
                if tests is None:
                    tests = [{"args": ["{a}"], "visible": True}, {"args": [c["start"]], "visible": True}, {"args": ["{b}"], "visible": False}]
                challenges.append({"id": "k_%s_%s%s" % (self.id, t["id"], "_%d" % number if number > 1 else ""), "code_language": self.id,
                    "entry": c["entry"], "concepts": [t["id"]], "phase": min(region, 8), "title": c["title"], "story": c["task"],
                    "params": c["params"] or {"a": [2, 9], "b": [3, 20]},
                    "signature": "" if self.id == "sql" else self._signature(c["starter"], c["entry"]),
                    "starter_code": c["starter"], "solution": c["solution"], "tests": tests})
        out = {"lessons": lessons, "aliases": {"expressions": "variables", "vector": "arrays", "game_vs_cpp": "variables", "hacking": "conditions",
               "nested_loops": "loops", "logic": "short_circuit", "string_index": "string"}, "primary": primary, "concepts": concepts,
               "regions": {**original["regions"], **PLAIN_REGIONS, **self.regions}, "region_order": original["region_order"], "challenges": challenges}
        return out

    def _guidebook(self):
        chapters = load("guidebook.json")
        headings = {s["heading_en"] for c in chapters for s in c["sections"]}
        for heading_en, (_, _, heading, after) in sorted(self.guide.items()):
            if (after or heading_en) not in headings:
                self.errors.append("příručka: oddíl „%s“ v guidebook.json není" % (after or heading_en))
            elif after:
                for chapter in chapters:
                    at = next((i for i, s in enumerate(chapter["sections"]) if s["heading_en"] == after), None)
                    if at is not None:
                        chapter["sections"].insert(at + 1, {"heading_cs": heading["cs"], "heading_en": heading_en})
        for chapter in chapters:
            for section in chapter["sections"]:
                if "spell" in section:
                    section["code"] = self.boss_spells[section["spell"]]["source"].strip()
                if section["heading_en"] not in self.guide:
                    continue
                text, source, heading, _ = self.guide[section["heading_en"]]
                section.update(text_cs=text["cs"], text_en=text["en"])
                section.pop("code", None)
                if source:
                    section["code"] = source
                if heading:
                    section.update(heading_cs=heading["cs"], heading_en=heading["en"])
        return chapters

    def _master(self):
        original = load("master/challenges.json")
        rows = []
        for q in original["challenges"]:
            if q["id"] in self.challenges:
                rows.append({"id": q["id"], "title": q["title"], "difficulty": q["difficulty"], **self.challenges[q["id"]]})
        return {"challenges": rows, "hidden_tests": 4}

    def check(self):
        """Kontroly, které nepotřebují spustit kód. Vrací seznam chyb."""
        errors = list(self.errors)
        errors += ["chybí úkol %s" % i for i in SLOTS if i not in self.quests]
        for region in range(1, 18):
            pool, least = self.pools.get(region, []), 9 if self.shared_story else 5
            if len(pool) < least:
                errors.append("oblast %d má %d polních úloh, má jich být aspoň %d" % (region, len(pool), least))
            for lesson in pool:
                if sum(t["visible"] for t in lesson["tests"]) < 2 or lesson["template"] == lesson["solution"]:
                    errors.append("polní úloha %s v oblasti %d: chce 2 viditelné testy a šablonu jinou než řešení" % (lesson["entry"], region))
        for quest_id, q in self.quests.items():
            region = region_of(quest_id)
            for other in q.get("prerequisites", []):
                if other not in ANY or region_of(other) > region:
                    errors.append("%s: podmínka %s neexistuje nebo je později" % (quest_id, other))
                if other in PRACTICE and quest_id not in PRACTICE:
                    errors.append("%s: povinný úkol nesmí čekat na mezikrok %s" % (quest_id, other))
            if "continues" in q and (quest_id not in PRACTICE or q["continues"] not in q.get("prerequisites", [])):
                errors.append("%s: continues smí mít jen mezikrok a předchozí krok patří i do after" % quest_id)
            if q["type"] in ("write_function", "fix_bug", "fill_blanks", "modify", "parsons", "program"):
                visible = sum(t["visible"] for t in q["tests"])
                if visible < 2 or len(q["tests"]) < 3:
                    errors.append("%s: chce aspoň 2 viditelné a 1 skrytý test" % quest_id)
                if q["type"] not in ("parsons", "program") and self.id != "sql" and not q["signature"]:
                    errors.append("%s: v šabloně není hlavička %s" % (quest_id, q["entry"]))
            if q.get("starter_code") == q["solution"] and q["type"] != "demo":
                errors.append("%s: šablona je rovnou řešení" % quest_id)
            for lang in ("cs", "en"):
                if q["type"] not in ("demo", "predict_output") and len(q["own_story"][lang]) < 25:
                    errors.append("%s: zadání (%s) je moc krátké" % (quest_id, lang))
        errors += self._check_concepts()
        required = {i: q for i, q in self.quests.items() if i not in PRACTICE}
        moved = [i for i, q in required.items() if q.get("giver") != BASE[i].get("giver")]
        if len(required) == len(SLOTS) and len(moved) < 60 and not self.shared_story:
            errors.append("jiného zadavatele než v C++ má jen %d úkolů, má jich být aspoň 60" % len(moved))
        for i in range(1, 18):
            if not any(t["region"] == str(i) for t in self.topics):
                errors.append("oblast %d nemá téma" % i)
        errors += ["chybí kouzlo %s" % i for i in sorted(f.stem for f in (DATA / "boss_spells").glob("*.json")) if i not in self.boss_spells]
        errors += ["chybí oprava %s" % i for i in REPAIRS if i not in self.repairs]
        errors += ["chybí výzva %s" % q["id"] for q in load("master/challenges.json")["challenges"] if q["id"] not in self.challenges]
        if self.prologue_edit is None:
            errors.append("chybí prolog")
        errors += ["practice: téma %s neexistuje" % i for i in self.extra if i not in {t["id"] for t in self.topics}]
        if self.shared_story:
            return errors
        story, broken = self._field_story()
        errors += broken + errands.check(story["quests"], self.chains)
        errors += ["chybí příběh %s" % i for i in MAINS if i not in self.mains]
        if self.guild_def is None:
            errors.append("chybí cech")
        return errors

    def _field_lessons(self):
        """Polní úkoly společné s C++ dostanou po řadě úlohy z field() své oblasti."""
        lessons, turn = {}, {}
        for q in load("field_quests.json"):
            region = int(q["region"])
            pool = self.pools.get(region)
            if q["id"] in self.own_field:
                lessons[q["id"]] = {"code_language": self.id, "revision": 2, **self.own_field[q["id"]]}
            elif "lesson" in q and pool:
                at = turn[region] = turn.get(region, -1) + 1
                lessons[q["id"]] = {"code_language": self.id, "revision": 2, **pool[at % len(pool)]}
        return lessons

    def _check_concepts(self):
        errors, regions = [], {t["id"]: int(t["region"]) for t in self.topics}
        for quest_id in self.quests:
            topics = self.practised.get(quest_id, [])
            if not 1 <= len(topics) <= 4:
                errors.append("%s: chce 1 až 4 témata (concepts)" % quest_id)
            for topic in topics:
                if topic not in regions:
                    errors.append("%s: téma %s neexistuje" % (quest_id, topic))
                elif regions[topic] > region_of(quest_id):
                    errors.append("%s: téma %s se učí až v oblasti %d" % (quest_id, topic, regions[topic]))
        errors += ["neznámý úkol %s v concepts" % i for i in self.practised if i not in self.quests]
        used = [topic for quest_id, topics in self.practised.items() if quest_id not in PRACTICE for topic in topics]
        errors += ["téma %s procvičují jen %d úkoly, mají aspoň 2" % (t, used.count(t)) for t in regions if used.count(t) < (1 if t == "familiar" else 2)]
        return errors

    def save(self):
        out = DATA / "languages" / self.id
        out.mkdir(parents=True, exist_ok=True)
        for quest_id, topics in self.practised.items():
            if quest_id in self.quests:
                self.quests[quest_id]["topics"] = topics
        for revision, changed in REVISED.items():
            for quest_id in changed.get(self.id, "").split():
                self.quests[quest_id]["revision"] = revision
        if self.shared_story:   # kurz Pythonu je od verze 2 celý nový (D-290)
            for q in self.quests.values():
                q.setdefault("revision", 2)
        field = {"field_lessons": self._field_lessons()} if self.shared_story else {"field_quests": self._field_story()[0]}
        files = {"quests": {**self.quests, **self.mains}, **field, "curriculum": self._curriculum(), "dialogue": self.dialogue,
                 "repairs": self.repairs, "boss_spells": self.boss_spells, "master": self._master(), "guidebook": self._guidebook()}
        if self.prologue_edit:
            files["prologue"] = self.prologue_edit(load("tutorial/prologue.json"))
        for name, value in files.items():
            (out / (name + ".json")).write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        return files

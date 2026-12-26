#!/usr/bin/env python3
"""Questy Regionu 1 a „Kouzlo bez magie“ pro Region 4, Kodex, dialogy a texty (CSV cs/en).

Spuštění: python tools/data/region1_content.py  → přepíše game/data/quests/r1_*.json a r4_program.json, data/codex/region1.json,
data/dialogs/region1.json, data/translations/quests.csv a codex.csv. Texty jsou tady, aby šly snadno upravovat.
"""
from __future__ import annotations

import csv
import json
import pathlib

from reflect import reflectable

GAME = pathlib.Path(__file__).resolve().parents[2] / "game"
STRINGS: list[tuple[str, str, str]] = []


def tr(key: str, cs: str, en: str) -> str:
    STRINGS.append((key, cs, en))
    return key


def quest(q: dict, title: tuple[str, str], story: tuple[str, str], hints: list[tuple[str, str]]) -> dict:
    qid = q["id"]
    q["title_key"] = tr(f"quest.{qid}.title", *title)
    q["story_key"] = tr(f"quest.{qid}.story", *story)
    q["hints"] = [tr(f"hint.{qid}.{i + 1}", *h) for i, h in enumerate(hints)]
    q.setdefault("region", 1)
    q.setdefault("features_required", [])
    q.setdefault("constraints", {})
    q.setdefault("prerequisites", [])
    q.setdefault("stars", {"no_hints": True, "first_try": True})
    return q


QUESTS = [
    quest({
        "id": "r1_main", "type": "talk", "giver": "elder", "main": True,
        "requires": ["r1_q01", "r1_q02", "r1_q03", "r1_q04", "r1_q05", "r1_q06", "r1_q07", "r1_q08", "r1_q09"],
        "rewards": {"xp": 60, "gold": 30, "unlocks": ["codex:spell_types"]},
    }, ("Strážce Typů", "The Type Guardian"),
        ("Stařešina tě prosí: pomoz vesničanům s jejich malými kouzly – funkcemi. Až budeš připraven, porazíš Strážce Typů v pevnosti na severu.",
         "The elder asks you to help the villagers with their small spells – functions. When you are ready, defeat the Type Guardian in the fortress to the north."),
        []),
    quest({
        "id": "r1_q01", "type": "fill_blanks", "giver": "elder", "concepts": ["variables"],
        "signature": "int poklad()", "entry": "poklad",
        "starter_code": "int poklad() {\n    int zlataki = ____;\n    return zlataki;\n}\n",
        "tests": [{"args": [], "expect": 10, "visible": True}],
        "rewards": {"xp": 30, "gold": 10, "unlocks": ["codex:variables", "codex:return"]},
        "stars": {"no_hints": True, "first_try": True},
        "solution": "int poklad() {\n    int zlataki = 10;\n    return zlataki;\n}\n",
        "showcase": {"cs": "Stařešina otevře pokladnici a napočítá {result} zlaťáků.", "en": "The elder opens the treasury and counts {result} coins.",
                     "bad_cs": "Stařešina počítá… {result}? „Kam se poděla zbytek?“", "bad_en": "The elder counts… {result}? “Where did the rest go?”"},
    }, ("Vesnická pokladnice", "The Village Treasury"),
        ("V pokladnici leží 10 zlaťáků, ale kouzlo, které je počítá, má díru. Doplň místo ____ správné číslo.",
         "There are 10 gold coins in the treasury, but the counting spell has a hole. Fill in ____ with the right number."),
        [("Kodex: Proměnné – proměnná je krabička na hodnotu.", "Codex: Variables – a variable is a box for a value."),
         ("Funkce vrací hodnotu proměnné zlataki. Kolik zlaťáků má vrátit?", "The function returns zlataki. How many coins should it return?"),
         ("int zlataki = 1_; – doplň druhou číslici.", "int zlataki = 1_; – fill in the second digit.")]),
    quest({
        "id": "r1_q02", "type": "write_function", "giver": "merchant", "concepts": ["expressions", "return"],
        "signature": "int cena(int kusy, int zaKus)", "entry": "cena",
        "starter_code": "int cena(int kusy, int zaKus) {\n    // vrať celkovou cenu\n    return 0;\n}\n",
        "constraints": {"max_statements": 3, "max_steps": 200},
        "tests": [
            {"args": [3, 5], "expect": 15, "visible": True},
            {"args": [0, 9], "expect": 0, "visible": True},
            {"args": [7, 4], "expect": 28, "visible": False, "category": "větší čísla"},
            {"args": [1, 1], "expect": 1, "visible": False, "category": "jeden kus"},
        ],
        "rewards": {"xp": 40, "gold": 15, "unlocks": ["codex:expressions"]},
        "stars": {"statements_le": 1, "no_hints": True, "first_try": True},
        "prerequisites": ["r1_q01"],
        "solution": "int cena(int kusy, int zaKus) {\n    return kusy * zaKus;\n}\n",
        "guided_template": "int cena(int kusy, int zaKus) {\n    return [[0]];\n}\n",
        "showcase": {"cs": "{0} jablek po {1} zl. – obchodník napíše na ceduli: {result} zl.", "en": "{0} apples at {1} gold – the merchant writes: {result} gold.",
                     "bad_cs": "Obchodník napíše {result} zl. a chytá se za hlavu: „Tím bych zkrachoval!“", "bad_en": "The merchant writes {result} gold: “That would ruin me!”"},
    }, ("Poctivá cena", "An Honest Price"),
        ("Obchodník prodává jablka po kusech. Napiš funkci, která spočítá cenu za všechny kusy.",
         "The merchant sells apples by the piece. Write a function that computes the price of all pieces."),
        [("Kodex: Výrazy a operátory.", "Codex: Expressions and operators."),
         ("Cena = počet kusů krát cena za kus. Který operátor násobí?", "Price = number of pieces times price per piece. Which operator multiplies?"),
         ("return kusy ? zaKus;", "return kusy ? zaKus;")]),
    quest({
        "id": "r1_q03", "type": "write_function", "giver": "smith", "concepts": ["expressions", "variables", "return", "functions_basics"],
        "signature": "int prumer(int a, int b)", "entry": "prumer",
        "starter_code": "int prumer(int a, int b) {\n    // průměrná délka obou prutů\n    return 0;\n}\n",
        "guided_template": "int prumer(int a, int b) {\n    return [[0]];\n}\n",
        "constraints": {"max_statements": 3, "max_steps": 200, "forbidden": ["loops"]},
        "tests": [
            {"args": [4, 8], "expect": 6, "visible": True},
            {"args": [10, 2], "expect": 6, "visible": True},
            {"args": [7, 8], "expect": 7, "visible": False, "category": "lichý součet"},
            {"args": [0, 0], "expect": 0, "visible": False, "category": "nula"},
        ],
        "rewards": {"xp": 50, "gold": 20, "unlocks": ["codex:expressions"]},
        "stars": {"statements_le": 1, "no_hints": True, "first_try": True},
        "prerequisites": ["r1_q02"],
        "solution": "int prumer(int a, int b) {\n    return (a + b) / 2;\n}\n",
        "showcase": {"cs": "Kovář přeložil pruty {0} a {1} – oba teď mají {result} pídí.", "en": "The smith reforged bars {0} and {1} – both are now {result} spans long.",
                     "bad_cs": "Kovář měří… {result} pídí? „To se mi nezdá, jeden prut je pořád kratší!“", "bad_en": "The smith measures… {result} spans? “That's not right!”"},
    }, ("Dva stejné pruty", "Two Equal Bars"),
        ("Kovář má dva pruty železa různé délky a chce z nich ukout dva stejné. Spočítej průměrnou délku: sečti obě délky a vyděl dvěma. "
         "Pozor na pořadí – sčítat se musí dřív, než se dělí.",
         "The smith has two iron bars of different length and wants two equal ones. Compute the average length: add both and divide by two. "
         "Mind the order – add before you divide."),
        [("Kodex: Výrazy a operátory.", "Codex: Expressions and operators."),
         ("a + b / 2 vydělí jen b. Jak zařídíš, aby se nejdřív sčítalo?", "a + b / 2 divides only b. How do you make the addition happen first?"),
         ("return (a + b) / _;", "return (a + b) / _;")]),
    quest({
        "id": "r1_q04", "type": "fix_bug", "giver": "baker", "concepts": ["integer_division", "types"],
        "signature": "double polovina(int x)", "entry": "polovina",
        "starter_code": "double polovina(int x) {\n    return x / 2;\n}\n",
        "constraints": {"max_statements": 2, "max_steps": 200, "max_changes": 3},
        "tests": [
            {"args": [5], "expect": 2.5, "visible": True},
            {"args": [4], "expect": 2.0, "visible": True},
            {"args": [-3], "expect": -1.5, "visible": False, "category": "záporná čísla"},
            {"args": [0], "expect": 0.0, "visible": False, "category": "nula"},
        ],
        "rewards": {"xp": 50, "gold": 20, "unlocks": ["codex:integer_division", "codex:types"]},
        "stars": {"statements_le": 1, "no_hints": True, "first_try": True},
        "prerequisites": ["r1_q03"],
        "solution": "double polovina(int x) {\n    return x / 2.0;\n}\n",
        "guided_template": "double polovina(int x) {\n    return [[x / 2]];\n}\n",
        "showcase": {"cs": "Z {0} kil těsta upekl pekař dva bochníky po {result} kilech.", "en": "From {0} kilos of dough the baker bakes two loaves of {result} kilos.",
                     "bad_cs": "Bochníky mají po {result} kilech… a kus těsta upadl pekaři na zem.", "bad_en": "The loaves weigh {result} kilos each… and a lump of dough falls on the floor."},
    }, ("Půl bochníku", "Half a Loaf"),
        ("Pekař dělí těsto napůl, ale z 5 kilo mu vyjdou 2 místo 2,5. Oprav jeho recept (max. 3 úpravy).",
         "The baker halves the dough, but 5 kilos give 2 instead of 2.5. Fix his recipe (at most 3 edits)."),
        [("Kodex: Celočíselné dělení.", "Codex: Integer division."),
         ("x i 2 jsou int – a int / int je zase int. Jak udělat, aby jedno z nich bylo double?", "x and 2 are both int – and int / int is int. How can one of them be a double?"),
         ("return x / 2._;", "return x / 2._;")]),
    quest({
        "id": "r1_q05", "type": "predict_output", "giver": "villager", "concepts": ["modulo", "print"],
        "code": "void ukaz() {\n    int a = 7;\n    a = a % 3;\n    print(a);\n}\n", "entry": "ukaz",
        "tests": [{"args": [], "expect_output": "1\n", "visible": True}],
        "rewards": {"xp": 30, "gold": 10, "unlocks": ["codex:modulo"]},
        "stars": {"no_hints": True, "first_try": True},
        "prerequisites": ["r1_q02"],
        "solution": "1",
    }, ("Zbytek po dělení", "The Remainder"),
        ("Vesničanka počítá vejce do košíků po třech. Co vypíše tohle kouzlo? Napiš přesně, co se objeví na výstupu.",
         "The villager packs eggs into baskets of three. What does this spell print? Write exactly what appears on the output."),
        [("Kodex: Operátor % (zbytek).", "Codex: The % operator (remainder)."),
         ("7 vajec do košíků po 3: kolik vajec zbude?", "7 eggs into baskets of 3: how many eggs are left?"),
         ("7 = 2 · 3 + ?", "7 = 2 · 3 + ?")]),
    quest({
        "id": "r1_q06", "type": "puzzle", "giver": "well", "concepts": ["bool", "comparison"],
        "signature": "bool otevri(int hloubka)", "entry": "otevri",
        "starter_code": "bool otevri(int hloubka) {\n    // studna se otevře pro hloubku aspoň 3\n    return false;\n}\n",
        "guided_template": "bool otevri(int hloubka) {\n    return [[false]];\n}\n",
        "constraints": {"max_statements": 3, "max_steps": 200},
        "tests": [
            {"args": [4], "expect": True, "visible": True},
            {"args": [2], "expect": False, "visible": True},
            {"args": [3], "expect": True, "visible": False, "category": "přesně na hranici"},
            {"args": [10], "expect": True, "visible": False, "category": "hodně hluboko"},
            {"args": [-1], "expect": False, "visible": False, "category": "záporná hloubka"},
        ],
        "rewards": {"xp": 50, "gold": 30, "unlocks": ["codex:bool", "codex:comparison", "flag:well_open"], "items": [{"slot": "ring", "tier": "uncommon"}]},
        "stars": {"statements_le": 1, "no_hints": True, "first_try": True},
        "prerequisites": ["r1_q02"],
        "solution": "bool otevri(int hloubka) {\n    return hloubka >= 3;\n}\n",
        "showcase": {"cs": "Hloubka {0} sáhů: mříž studny zaskřípe a {result_word}.", "en": "Depth {0}: the well grate creaks and {result_word}.",
                     "words": {"true": ["otevře se", "opens"], "false": ["zůstane zavřená", "stays shut"]}},
    }, ("Zámek studny", "The Well Lock"),
        ("Na roubení studny jsou runy: mříž se otevře jen tehdy, když kouzlo řekne true pro hloubku aspoň 3 sáhy – jinak ne. "
         "Porovnání samo vrací true nebo false, takže ho můžeš rovnou vrátit.",
         "Runes on the well say: the grate opens only if the spell says true for a depth of at least 3 fathoms. "
         "A comparison already gives true or false, so you can return it directly."),
        [("Kodex: bool a porovnání.", "Codex: bool and comparison."),
         ("„Aspoň 3“ znamená 3 a víc. Který operátor zahrne i trojku?", "'At least 3' means 3 and more. Which operator includes 3?"),
         ("return hloubka __ 3;", "return hloubka __ 3;")]),
    quest({
        "id": "r1_q07", "type": "combat", "giver": "teacher", "concepts": ["spells", "elements"],
        "goal": {"kills": 3, "kind": "dummy", "one_cast": True},
        "constraints": {"max_statements": 3},
        "rewards": {"xp": 60, "gold": 20, "unlocks": ["codex:elements"]},
        "stars": {"statements_le": 1, "no_hints": True, "first_try": True},
        "prerequisites": ["r1_q01"],
        "solution": "void cast(Mage& me, World& world) {\n    me.shoot(Element::Lightning, world.nearestEnemy()->pos() - me.pos(), 25);\n}\n",
    }, ("Tři panáci", "Three Dummies"),
        ("Učitel postavil v tréninkovém dvoře tři panáky. Poraz je všechny JEDNÍM kouzlem, které má nejvýš 3 řádky (příkazy). Uprav kouzlo v grimoáru (Tab).",
         "The teacher set up three dummies in the training yard. Defeat them all with ONE spell of at most 3 lines (statements). Edit a spell in your grimoire (Tab)."),
        [("Kodex: Elementy.", "Codex: Elements."),
         ("Jedna střela zasáhne jen jeden cíl… ale který element přeskakuje na další nepřátele?", "One bolt hits only one target… but which element jumps to other enemies?"),
         ("me.shoot(Element::Lightning, world.nearestEnemy()->pos() - me.pos(), 25);", "me.shoot(Element::Lightning, world.nearestEnemy()->pos() - me.pos(), 25);")]),
    quest({
        "id": "r1_q08", "type": "hack", "giver": "teacher", "concepts": ["hacking", "variables"],
        "entry": "cvicne",
        "starter_code": "// Cvičné kouzlo učitele\nSpell cvicne(Target& t, Target& ucitel) {\n    Spell s;\n    s.hit = true;\n    s.damage = 10;              // [EDIT]\n    s.element = Element::Arcane;\n    s.target = t;               // [EDIT]\n    return s;\n}\n",
        "hack_points": 3,
        "goal": {"max_damage": 0},
        "rewards": {"xp": 60, "gold": 20, "unlocks": ["codex:hacking"]},
        "stars": {"no_hints": True, "first_try": True},
        "prerequisites": ["r1_q07"],
        "solution": "// Cvičné kouzlo učitele\nSpell cvicne(Target& t, Target& ucitel) {\n    Spell s;\n    s.hit = true;\n    s.damage = 0;               // [EDIT]\n    s.element = Element::Arcane;\n    s.target = t;               // [EDIT]\n    return s;\n}\n",
    }, ("Cvičný hack", "Practice Hack"),
        ("Učitel na tebe sešle cvičné kouzlo s.damage = 10. Uprav ho tak, aby tě nezranilo. Smíš měnit jen řádky označené [EDIT] (max. 3 Hack Points). Bonus: zkus kouzlo odrazit zpátky na učitele!",
         "The teacher casts a practice spell s.damage = 10 at you. Change it so it doesn't hurt you. Only [EDIT] lines may change (max 3 Hack Points). Bonus: try to reflect it back at the teacher!"),
        [("Kodex: Hackování kouzel.", "Codex: Hacking spells."),
         ("Poškození je obyčejné číslo v proměnné. Jaké číslo nikoho nezraní?", "Damage is just a number in a variable. Which number hurts nobody?"),
         ("s.damage = _;", "s.damage = _;")]),
    quest({
        "id": "r1_q09", "type": "write_function", "giver": "guard", "concepts": ["expressions", "modulo", "variables"],
        "signature": "int pokladna(int jablka, int hrusky)", "entry": "pokladna",
        "starter_code": "int pokladna(int jablka, int hrusky) {\n    int trzba = 0;      // jablko 3 zl., hruška 4 zl.\n    return 0;           // co zbude po rozdělení mezi 3 kupce\n}\n",
        "guided_template": "int pokladna(int jablka, int hrusky) {\n    int trzba = [[0]];\n    return [[0]];\n}\n",
        "constraints": {"max_statements": 4, "max_steps": 200, "forbidden": ["loops"]},
        "tests": [
            {"args": [2, 1], "expect": 1, "visible": True},
            {"args": [3, 3], "expect": 0, "visible": True},
            {"args": [5, 2], "expect": 2, "visible": False, "category": "jiný nákup"},
            {"args": [0, 0], "expect": 0, "visible": False, "category": "nic neprodali"},
        ],
        "rewards": {"xp": 60, "gold": 25, "unlocks": []},
        "stars": {"statements_le": 2, "no_hints": True, "first_try": True},
        "prerequisites": ["r1_q05", "r1_v2"],
        "solution": "int pokladna(int jablka, int hrusky) {\n    int trzba = jablka * 3 + hrusky * 4;\n    return trzba % 3;\n}\n",
        "showcase": {"cs": "Prodalo se {0} jablek a {1} hrušek. Kupci si rozdělili zlato a do pokladny cinkly {result} zl.",
                     "en": "{0} apples and {1} pears were sold. The buyers split the gold and {result} gold clinked into the chest.",
                     "bad_cs": "Strážný přepočítává pokladnu… {result} zl.? „Tady něco nesedí!“", "bad_en": "The guard recounts… {result} gold? “Something's off!”"},
    }, ("Opakování: Večer na trhu", "Review: Evening at the Market"),
        ("Před výpravou za Strážcem Typů ti strážný dá poslední zkoušku. Spočítej tržbu (jablko 3 zl., hruška 4 zl.). Zlato se pak "
         "rozdělí rovným dílem mezi 3 kupce – kolik zlaťáků zbude v pokladně? Použiješ proměnnou, výraz i zbytek po dělení.",
         "Before you face the Type Guardian, the guard gives you a final test. Compute the takings (apple 3 gold, pear 4 gold). The gold is "
         "split evenly between 3 buyers – how many coins are left in the chest? You will need a variable, an expression and the remainder."),
        [("Kodex: Zbytek po dělení %.", "Codex: Remainder %."),
         ("Nejdřív spočítej tržbu: jablka krát 3 plus hrušky krát 4. Zbytek po dělení třemi dá operátor %.",
          "First compute the takings: apples times 3 plus pears times 4. The remainder after dividing by three comes from %."),
         ("int trzba = jablka * 3 + hrusky * 4;\nreturn trzba % _;", "int trzba = jablka * 3 + hrusky * 4;\nreturn trzba % _;")]),
    quest({
        "id": "r1_boss", "type": "boss", "giver": "elder", "main": True,
        "rewards": {"xp": 150, "gold": 60, "unlocks": ["phase:2", "codex:overflow"], "items": [{"slot": "wand", "tier": "rare"}]},
    }, ("Zkouška: Strážce Typů", "Trial: The Type Guardian"),
        ("Strážce Typů má Typový štít: tvoje kouzla mu ubírají jen pětinu poškození. Když na tebe sešle kouzlo, stiskni F a uprav jeho kód. Rozbitím (dělení, přetečení, podmínka) kouzlo jen zrušíš. Když ale změníš s.target = t na s.target = strazce, kouzlo se odrazí zpátky – zasáhne Strážce, ubere mu svou sílu a na pár sekund ho omráčí. Pak útoč naplno. Dvojitý náboj se odrazí, jen když ho zároveň oslabíš (nejvýš 40).",
         "The Type Guardian has a Type Shield: your spells deal only a fifth of their damage. When he casts at you, press F and edit the spell's code. Breaking it (division, overflow, condition) only cancels it. But change s.target = t to s.target = strazce and the spell bounces back – it hits the Guardian, deals its own damage and stuns him for a few seconds. Then attack at full power. The Double Charge only reflects if you also weaken it (40 or less)."),
        []),
    quest({
        "id": "r1_meadow_patrol", "type": "combat", "giver": "meadow_patrol",
        "prerequisites": ["r1_boss"], "goal": {"kind": "bug", "kills": 2},
        "rewards": {"xp": 55, "gold": 25},
    }, ("Brouci u jižní cesty", "Beetles by the South Road"),
        ("Zbav jižní louku dvou brouků. Hledej je východně od hlídky.",
         "Defeat two beetles on the south meadow. Look east of the patrol."), []),
    quest({
        "id": "r1_road_lanterns", "type": "write_function", "giver": "road_mender",
        "prerequisites": ["r1_boss"], "concepts": ["expressions", "return"],
        "signature": "int olej(int lucerny, int naLucernu)", "entry": "olej",
        "starter_code": "int olej(int lucerny, int naLucernu) {\n    return 0;\n}\n",
        "solution": "int olej(int lucerny, int naLucernu) {\n    return lucerny * naLucernu;\n}\n",
        "tests": [{"args": [4, 3], "expect": 12, "visible": True}, {"args": [0, 7], "expect": 0, "visible": True},
                  {"args": [6, 5], "expect": 30, "visible": False}],
        "rewards": {"xp": 55, "gold": 25},
    }, ("Světla na východní cestě", "Lights on the East Road"),
        ("Cestářka doplňuje olej do luceren. Vrať celkovou spotřebu podle počtu luceren a dávek pro jednu lucernu.",
         "The road mender is refilling the lanterns. Return the total oil needed from the number of lanterns and the amount per lantern."),
        [("Sečti stejnou dávku pro každou lucernu. Jde to nahradit násobením.", "Add the same amount for each lantern. Multiplication can do this.")]),
    quest({
        "id": "r1_shrine_ward", "type": "write_function", "giver": "field_keeper",
        "prerequisites": ["r1_boss"], "concepts": ["comparisons", "return"],
        "signature": "bool drzi(int sila, int minimum)", "entry": "drzi",
        "starter_code": "bool drzi(int sila, int minimum) {\n    return false;\n}\n",
        "solution": "bool drzi(int sila, int minimum) {\n    return sila >= minimum;\n}\n",
        "tests": [{"args": [5, 6], "expect": False, "visible": True}, {"args": [6, 6], "expect": True, "visible": True},
                  {"args": [10, 4], "expect": True, "visible": False}],
        "rewards": {"xp": 65, "gold": 30},
    }, ("Ochrana polní svatyně", "Ward of the Field Shrine"),
        ("Ochrana svatyně má držet, pokud síla dosáhne požadovaného minima. Vrať true i při přesné shodě.",
         "The shrine ward should hold when the power reaches the minimum. Return true even when the values are equal."),
        [("K porovnání „větší nebo rovno“ použij >=.", "Use >= to check for greater than or equal to.")]),
]

CODEX = [
    ("variables", ("Proměnné", "Variables"),
     ("Proměnná je pojmenovaná krabička na hodnotu. Má typ, jméno a hodnotu. Hodnotu jde později změnit přiřazením.",
      "A variable is a named box for a value. It has a type, a name and a value. Its value can change later by assignment."),
     "int mana = 50;\nmana = mana - 10;   // teď 40",
     ("Použít proměnnou dřív, než ji deklaruješ: mana = 5; bez int mana.", "Using a variable before declaring it: mana = 5; without int mana."),
     ["r1_q01"]),
    ("return", ("Návratová hodnota", "Return value"),
     ("return ukončí funkci a vrátí výsledek tomu, kdo ji zavolal. Typ před jménem funkce říká, co vrací. void nevrací nic.",
      "return ends the function and hands the result back to the caller. The type before the function name says what it returns. void returns nothing."),
     "int dvojnasobek(int x) {\n    return 2 * x;\n}",
     ("Zapomenout return v int funkci – kouzlo pak spadne s chybou „chybí return“.", "Forgetting return in an int function – the spell fails with 'missing return'."),
     ["r1_q01", "r1_q02"]),
    ("types", ("Typy int, double, bool", "Types int, double, bool"),
     ("int je celé číslo, double desetinné číslo, bool pravda nebo nepravda. Typ určuje, co do proměnné smí a jak se s ní počítá.",
      "int is a whole number, double a decimal number, bool true or false. The type decides what fits and how it is computed."),
     "int kusy = 3;\ndouble vaha = 2.5;\nbool hotovo = true;",
     ("Uložit 2.7 do int – desetinná část se tiše zahodí a zbude 2.", "Storing 2.7 in an int – the decimal part is silently dropped, leaving 2."),
     ["r1_q04"]),
    ("expressions", ("Výrazy a operátory", "Expressions and operators"),
     ("Výraz spočítá hodnotu z čísel, proměnných a operátorů + - * / %. Násobení a dělení mají přednost před sčítáním; závorky pořadí změní.",
      "An expression computes a value from numbers, variables and operators + - * / %. Multiplication and division go before addition; parentheses change the order."),
     "int cena = kusy * zaKus + 2;",
     ("Napsat 2 + 3 * 4 a čekat 20 – vyjde 14.", "Writing 2 + 3 * 4 and expecting 20 – it is 14."),
     ["r1_q02"]),
    ("integer_division", ("Celočíselné dělení", "Integer division"),
     ("Když dělíš dvě celá čísla, výsledek je zase celé číslo – desetinná část se zahodí. Aby vyšlo desetinné číslo, musí být aspoň jedna strana double.",
      "Dividing two integers gives an integer – the decimal part is dropped. To get a decimal result, at least one side must be a double."),
     "7 / 2      // 3\n7 / 2.0    // 3.5\nstatic_cast<double>(7) / 2   // 3.5",
     ("double polovina = x / 2; – dělí se ještě jako int, double pomůže až potom.", "double half = x / 2; – the division is still int, the double comes too late."),
     ["r1_q04", "r1_boss"]),
    ("modulo", ("Zbytek po dělení %", "Remainder %"),
     ("Operátor % vrátí zbytek po celočíselném dělení. Hodí se na sudá/lichá čísla nebo na rozdělování do skupin.",
      "The % operator returns the remainder of integer division. Useful for even/odd numbers or splitting into groups."),
     "7 % 3    // 1\n10 % 2   // 0 (sudé)",
     ("Plést si % s procenty – 50 % 3 není polovina, ale 2.", "Confusing % with percent – 50 % 3 is not half, it is 2."),
     ["r1_q05"]),
    ("comparison", ("Porovnání", "Comparison"),
     ("Operátory < > <= >= == != porovnají dvě hodnoty a vrátí bool. == je porovnání, = je přiřazení.",
      "Operators < > <= >= == != compare two values and return a bool. == compares, = assigns."),
     "bool blizko = vzdalenost < 5;",
     ("Napsat if (a = b) místo if (a == b).", "Writing if (a = b) instead of if (a == b)."),
     ["r1_q06"]),
    ("conditions", ("Podmínky if / else", "Conditions if / else"),
     ("if provede příkaz jen tehdy, když platí podmínka v závorce. else se provede, když neplatí.",
      "if runs a statement only when the condition in parentheses holds. else runs when it doesn't."),
     "if (a > b) return a;\nelse return b;",
     ("Zapomenout na případ, kdy jsou čísla stejná.", "Forgetting the case when the numbers are equal."),
     []),
    ("bool", ("Logické hodnoty a && ||", "Booleans and && ||"),
     ("bool je true nebo false. && znamená „a zároveň“, || znamená „nebo“, ! je „ne“. Výsledek porovnání je bool.",
      "bool is true or false. && means 'and', || means 'or', ! means 'not'. A comparison gives a bool."),
     "bool otevri = hloubka >= 3 && hloubka <= 5;",
     ("Napsat 3 <= hloubka <= 5 jako v matematice – v C++ to znamená něco jiného.", "Writing 3 <= depth <= 5 as in maths – in C++ it means something else."),
     ["r1_q06", "r1_boss"]),
    ("overflow", ("Přetečení a unsigned", "Overflow and unsigned"),
     ("int má rozsah -2147483648 až 2147483647. Když výsledek signed int přeteče, je to v C++ nedefinované chování (UB) – program může udělat cokoli. V CodeMage se kouzlo rozbije s chybou „Přetečení“. Typ unsigned se naopak přetáčí podle definice: po maximu přijde 0.",
      "int ranges from -2147483648 to 2147483647. Signed int overflow is undefined behaviour (UB) in C++ – the program may do anything. In CodeMage the spell breaks with an 'Overflow' error. unsigned types wrap by definition: after the maximum comes 0."),
     "int x = 2147483647;\nx + 1;          // UB – kouzlo se rozbije\nunsigned u = 4294967295u;\nu + 1;          // 0 – přetočí se",
     ("Spoléhat na to, že int „přeteče do záporných čísel“ – v reálném C++ to zaručené není.", "Relying on int 'wrapping to negative numbers' – real C++ does not guarantee it."),
     ["r1_boss"]),
    ("print", ("Výpis print", "print output"),
     ("print vypíše hodnoty do konzole kouzla. Hodí se ke zjištění, co se v kódu děje.",
      "print writes values to the spell console. Useful to find out what is happening in the code."),
     "print(\"mana: \", me.mana());",
     ("Čekat, že print změní hodnotu – jen ji ukáže.", "Expecting print to change a value – it only shows it."),
     ["r1_q05"]),
    ("elements", ("Elementy", "Elements"),
     ("Oheň pálí, led zpomaluje, blesk přeskočí na další 2 nepřátele, země odhazuje a tajemná magie (Arcane) prochází štíty. Slabina = dvojnásobné poškození, odolnost = poloviční.",
      "Fire burns, ice slows, lightning jumps to 2 more enemies, earth knocks back and Arcane ignores shields. Weakness = double damage, resistance = half."),
     "me.shoot(Element::Lightning, smer, 10);",
     ("Střílet ohněm na ohnivého slizu – má odolnost.", "Shooting fire at a fire slime – it resists."),
     ["r1_q07"]),
    ("hacking", ("Hackování kouzel", "Hacking spells"),
     ("Kouzla nepřátel jsou kód. Stiskni F, uprav řádky označené [EDIT] a změň, co kouzlo udělá. Každá změna stojí Hack Points.",
      "Enemy spells are code. Press F, edit the lines marked [EDIT] and change what the spell does. Every change costs Hack Points."),
     "s.damage = 0;   // kouzlo nikoho nezraní",
     ("Měnit zamčený řádek – hack se nepovede.", "Changing a locked line – the hack fails."),
     ["r1_q08", "r1_boss"]),
    ("spell_types", ("Typy kouzel", "Spell types"),
     ("Typ kouzla určí jeho chování: Reflex (bez cyklu, max. 3 akce, rychlý), Rituál (cyklus s akcemi aspoň 2×, síla ×1,6), Velký rituál (vnořené cykly) a Prastaré kouzlo (rekurze). Prázdný cyklus se nepočítá.",
      "The spell type comes from its behaviour: Reflex (no loop, max 3 actions, fast), Ritual (a loop with actions at least twice, power ×1.6), Grand ritual (nested loops) and Ancient (recursion). An empty loop does not count."),
     "for (int i = 0; i < 4; i++)\n    me.shoot(Element::Fire, smer, 3);   // Rituál",
     ("Rozepsat 6 střel pod sebe – Reflex unese jen 3 akce.", "Writing 6 bolts one after another – a Reflex holds only 3 actions."),
     ["r1_main"]),
    ("build", ("Oltář Sebe: Stats build()", "Altar of Self: Stats build()"),
     ("Vlastnosti mága určuje funkce Stats build(). Rozdělíš body do hp, speed, magic, mana a regen. Každý další bod do jedné vlastnosti je dražší (1, 2, 3, 4). Za každou úroveň dostaneš 3 body.",
      "Your mage's stats come from Stats build(). Split points into hp, speed, magic, mana and regen. Each further point in one stat costs more (1, 2, 3, 4). You get 3 points per level."),
     "Stats build() {\n    Stats s;\n    s.hp = 4;\n    s.magic = level() >= 3 ? 4 : 2;\n    return s;\n}",
     ("Dát všechno do jedné vlastnosti – rychle zdražuje.", "Putting everything into one stat – it gets expensive fast."),
     []),
]


# ---------------------------------------------------------------- žebřík obtížnosti (DESIGN_ONBOARDING §4)
# Prolog pokryl u proměnných Ukázku, Předpověz, Uprav a Seřaď; tady jsou chybějící příčky regionu.
# Proměnné:  Doplň r1_q01 → Seřaď r1_v1 → Oprav r1_v2 → Napiš r1_q03 → Použij r1_q07/q08 → Zkouška r1_boss
# Výrazy:    Ukázka r1_e1 → Předpověz r1_e2 → Uprav r1_e3 → Doplň r1_e4 → Seřaď r1_e5 → Oprav r1_q04 → Napiš r1_q02
#            → Použij r1_q06 → Zkouška r1_boss.  §14.2: char + const v r1_c1, auto v r1_e1, static_cast v r1_e3, += v r1_e4/e5.

QUESTS += [
    quest({
        "id": "r1_v1", "type": "parsons", "giver": "guard", "concepts": ["variables", "return", "blocks", "semicolon"],
        "signature": "int hlidka()", "entry": "hlidka",
        "lines": ["int hlidka() {", "int strazni = 4;", "strazni = strazni + 2;", "return strazni;", "}"],
        "distractors": ["return strazni", "int strazni == 4;"], "solution_order": [0, 1, 2, 3, 4],
        "tests": [{"args": [], "expect": 6, "visible": True}],
        "rewards": {"xp": 35, "gold": 10, "unlocks": ["codex:blocks"]},
        "prerequisites": ["r1_q01"],
        "solution": "int hlidka() {\n    int strazni = 4;\n    strazni = strazni + 2;\n    return strazni;\n}\n",
    }, ("Rozsypaný rozkaz", "The Scattered Order"),
        ("Strážnému vítr rozfoukal rozkaz: na hlídce mají být 4 strážní a pak přijdou další 2. Seřaď řádky funkce – dva jsou falešné.",
         "The wind scattered the guard's order: 4 guards, then 2 more arrive. Order the lines – two are fake."),
        [("Kodex: Bloky { } – funkce začíná hlavičkou a končí }.", "Codex: Blocks { }."),
         ("Krabičku nejdřív vytvoř, pak změň a nakonec vrať.", "Create the box, then change it, then return it."),
         ("Falešné řádky: chybí středník / == místo =.", "Fake lines: missing semicolon / == instead of =.")]),
    quest({
        "id": "r1_v2", "type": "fix_bug", "giver": "guard", "concepts": ["variables", "ub"],
        "signature": "int posila()", "entry": "posila",
        "starter_code": "int posila() {\n    int vojaci;\n    vojaci = vojaci + 3;\n    return vojaci;\n}\n",
        "constraints": {"max_changes": 2, "max_steps": 200},
        "tests": [{"args": [], "expect": 3, "visible": True}],
        "rewards": {"xp": 40, "gold": 15, "unlocks": ["codex:uninitialized"]},
        "prerequisites": ["r1_v1"],
        "solution": "int posila() {\n    int vojaci = 0;\n    vojaci = vojaci + 3;\n    return vojaci;\n}\n",
    }, ("Hlídka bez čísla", "A Watch Without a Number"),
        ("Na prázdnou hlídku mají přijít 3 vojáci, ale kouzlo se rozpadá. Najdi chybu – krabička vojaci nemá žádnou počáteční hodnotu.",
         "3 soldiers should join an empty watch, but the spell falls apart. The box has no initial value."),
        [("Kodex: Neinicializovaná proměnná.", "Codex: Uninitialized variable."),
         ("Co je v krabičce vojaci, než do ní něco dáš? V C++ náhodné smetí.", "What is in the box before you store anything?"),
         ("int vojaci = _;", "int vojaci = _;")]),
    quest({
        "id": "r1_e1", "type": "demo", "giver": "teacher", "concepts": ["expressions", "integer_division", "auto", "modulo"],
        "entry": "ukazka",
        "starter_code": "void ukazka() {\n    print(7 / 2);       // dvě celá čísla\n    print(7 / 2.0);     // jedno je double\n    print(7 % 2);       // zbytek po dělení\n    auto pul = 7 / 2.0; // auto: typ se odvodí (double)\n    print(pul);\n}\n",
        "tests": [], "rewards": {"xp": 15, "unlocks": ["codex:integer_division", "codex:auto"]}, "stars": {},
        "prerequisites": ["r1_q01"],
        "solution": "void ukazka() {\n    print(7 / 2);       // dvě celá čísla\n    print(7 / 2.0);     // jedno je double\n    print(7 % 2);       // zbytek po dělení\n    auto pul = 7 / 2.0; // auto: typ se odvodí (double)\n    print(pul);\n}\n",
    }, ("Ukázka: jak počítá magie", "Demo: how magic counts"),
        ("Učitel ti ukáže, jak Jazyk Stvoření dělí čísla. Spusť ukázku a podívej se na výstup. Klidně v ní něco změň a spusť znovu.",
         "The teacher shows how the Language divides numbers. Run the demo and look at the output."),
        []),
    quest({
        "id": "r1_e2", "type": "predict_output", "giver": "teacher", "concepts": ["integer_division", "expressions"],
        "code": "void hadej() {\n    int a = 7 / 2;\n    print(a);\n}\n", "entry": "hadej",
        "choices": ["3.5", "3", "4"],
        "tests": [{"args": [], "expect_output": "3\n", "visible": True}],
        "rewards": {"xp": 25, "gold": 5},
        "prerequisites": ["r1_e1"], "solution": "3",
    }, ("Předpověz: dělení", "Predict: division"),
        ("Co vypíše tohle kouzlo? Vyber jednu z možností.", "What does this spell print? Choose one."),
        [("Kodex: Celočíselné dělení.", "Codex: Integer division."),
         ("7 i 2 jsou int. Co je int / int?", "7 and 2 are ints. What is int / int?"),
         ("Desetinná část se zahodí (nezaokrouhluje se).", "The fraction is dropped, not rounded.")]),
    quest({
        "id": "r1_e3", "type": "modify", "giver": "teacher", "concepts": ["integer_division", "static_cast", "expressions"],
        "signature": "double prumer(int a, int b)", "entry": "prumer",
        "starter_code": "double prumer(int a, int b) {\n    return (a + b) / 2;\n}\n",
        "constraints": {"max_changes": 6, "max_steps": 200},
        "tests": [
            {"args": [3, 4], "expect": 3.5, "visible": True},
            {"args": [2, 2], "expect": 2.0, "visible": True},
            {"args": [-1, 2], "expect": 0.5, "visible": False, "category": "záporné číslo"},
        ],
        "rewards": {"xp": 40, "gold": 15, "unlocks": ["codex:static_cast"]},
        "prerequisites": ["r1_e2"],
        "solution": "double prumer(int a, int b) {\n    return static_cast<double>(a + b) / 2;\n}\n",
    }, ("Uprav: průměr", "Modify: average"),
        ("Průměr 3 a 4 má být 3,5, ale kouzlo vrací 3. Uprav ho pomocí static_cast<double>(…), aby počítalo s desetinnými čísly.",
         "The average of 3 and 4 should be 3.5. Use static_cast<double>(…)."),
        [("Kodex: static_cast.", "Codex: static_cast."),
         ("Převeď součet na double dřív, než ho vydělíš.", "Convert the sum to double before dividing."),
         ("return static_cast<double>(a + b) / _;", "return static_cast<double>(a + b) / _;")]),
    quest({
        "id": "r1_e4", "type": "fill_blanks", "giver": "teacher", "concepts": ["modulo", "compound_ops", "expressions"],
        "signature": "int zbyde(int kusy)", "entry": "zbyde",
        "starter_code": "int zbyde(int kusy) {\n    int zbytek = kusy ____ 4;\n    zbytek ____ 1;\n    return zbytek;\n}\n",
        "tests": [
            {"args": [10], "expect": 3, "visible": True},
            {"args": [8], "expect": 1, "visible": True},
            {"args": [3], "expect": 4, "visible": False, "category": "méně než 4"},
        ],
        "rewards": {"xp": 40, "gold": 15, "unlocks": ["codex:compound_ops"]},
        "prerequisites": ["r1_e3"],
        "solution": "int zbyde(int kusy) {\n    int zbytek = kusy % 4;\n    zbytek += 1;\n    return zbytek;\n}\n",
    }, ("Doplň: zbytky lektvarů", "Fill in: leftover potions"),
        ("Lektvary se balí po 4. Kolik jich zbyde – a jeden navíc dostaneš od učitele. Doplň oba operátory.",
         "Potions are packed by 4. How many are left – plus one from the teacher?"),
        [("Kodex: Zbytek % a operátory += ++.", "Codex: % and +=."),
         ("Zbytek po dělení je %. Přičíst k proměnné jde zkráceně +=.", "Remainder is %. Adding to a variable: +=."),
         ("kusy % 4  …  zbytek += 1", "kusy % 4  …  zbytek += 1")]),
    quest({
        "id": "r1_e5", "type": "parsons", "giver": "teacher", "concepts": ["expressions", "compound_ops", "return"],
        "signature": "int celkem(int kusy, int cena)", "entry": "celkem",
        "lines": ["int celkem(int kusy, int cena) {", "int suma = kusy * cena;", "suma += 2;", "return suma;", "}"],
        "distractors": ["suma = 2;", "return kusy;"], "solution_order": [0, 1, 2, 3, 4],
        "tests": [
            {"args": [3, 5], "expect": 17, "visible": True},
            {"args": [0, 4], "expect": 2, "visible": True},
            {"args": [10, 10], "expect": 102, "visible": False, "category": "větší čísla"},
        ],
        "rewards": {"xp": 40, "gold": 15},
        "prerequisites": ["r1_e4"],
        "solution": "int celkem(int kusy, int cena) {\n    int suma = kusy * cena;\n    suma += 2;\n    return suma;\n}\n",
    }, ("Seřaď: účet s poplatkem", "Order: a bill with a fee"),
        ("Cena za kusy plus poplatek 2 zlaťáky. Seřaď řádky funkce – dva řádky jsou navíc.", "Price plus a fee of 2. Two lines are extra."),
        [("Kodex: Výrazy a operátory.", "Codex: Expressions."),
         ("Nejdřív spočítej, pak přičti poplatek, pak vrať.", "Compute, add the fee, return."),
         ("suma = 2; by výsledek přepsal.", "suma = 2; would overwrite the result.")]),
    quest({
        "id": "r1_c1", "type": "predict_output", "giver": "baker", "concepts": ["char", "const"],
        "code": "void cedulka() {\n    const int POCET = 3;\n    char c = 'A';\n    c++;\n    print(c);\n    print(POCET * 2);\n}\n",
        "entry": "cedulka", "choices": ["A\n6", "B\n6", "66\n6"],
        "tests": [{"args": [], "expect_output": "B\n6\n", "visible": True}],
        "rewards": {"xp": 25, "gold": 10, "unlocks": ["codex:char", "codex:const"]},
        "prerequisites": ["r1_q04"], "solution": "B\n6",
    }, ("Pekařovy cedulky", "The baker's labels"),
        ("Pekař píše na pytle písmena. Co vypíše jeho kouzlo? char je jeden znak, const je hodnota, která se nemění.",
         "The baker labels sacks with letters. What is printed?"),
        [("Kodex: char a const.", "Codex: char and const."),
         ("Znak je uvnitř malé číslo – c++ ho posune na další písmeno.", "A char is a small number inside."),
         ("Po 'A' následuje 'B'.", "'B' follows 'A'.")]),
]

# Podobný vyřešený příklad pro adaptivní pomoc po 5 neúspěších (DESIGN_ONBOARDING §6).
SIMILAR = {
    "r1_q01": ({"cs": "Krabička s jablky", "en": "A box of apples"}, "int jablka() {\n    int pocet = 4;\n    return pocet;\n}",
               {"cs": "Do krabičky dáš číslo a vrátíš krabičku – funkce vrátí číslo v ní.", "en": "Put a number in the box and return it."}),
    "r1_q02": ({"cs": "Obvod čtverce", "en": "Square perimeter"}, "int obvod(int strana) {\n    return 4 * strana;\n}",
               {"cs": "Výsledek výpočtu jde vrátit rovnou: return výraz;", "en": "Return the expression directly."}),
    "r1_q03": ({"cs": "Průměr tří", "en": "Average of three"}, "int prumer3(int a, int b, int c) {\n    return (a + b + c) / 3;\n}",
               {"cs": "Závorky zařídí, že se nejdřív všechno sečte a teprve pak dělí.", "en": "Parentheses make the addition happen before the division."}),
    "r1_q04": ({"cs": "Třetina", "en": "A third"}, "double tretina(int x) {\n    return x / 3.0;\n}",
               {"cs": "Stačí, aby jedno číslo bylo double – pak je i výsledek double.", "en": "One double makes the result double."}),
    "r1_v1": ({"cs": "Seřazená funkce", "en": "An ordered function"}, "int zasoby() {\n    int pytle = 5;\n    pytle = pytle - 1;\n    return pytle;\n}",
              {"cs": "Hlavička {, vytvoř, změň, vrať, }.", "en": "Header, create, change, return, }."}),
    "r1_v2": ({"cs": "Počáteční hodnota", "en": "Initial value"}, "int body() {\n    int skore = 0;\n    skore = skore + 10;\n    return skore;\n}",
              {"cs": "Než krabičku přečteš, musí v ní něco být: = 0.", "en": "Initialize before reading."}),
    "r1_e3": ({"cs": "Poměr", "en": "Ratio"}, "double pomer(int a, int b) {\n    return static_cast<double>(a) / b;\n}",
              {"cs": "static_cast<double>(a) udělá z a desetinné číslo ještě před dělením.", "en": "Convert before dividing."}),
    "r1_e4": ({"cs": "Lichá čísla", "en": "Odd numbers"}, "int licha(int n) {\n    int z = n % 2;\n    z += 10;\n    return z;\n}",
              {"cs": "n % 2 je zbytek po dělení dvěma; z += 10 přičte 10.", "en": "% then +=."}),
    "r1_e5": ({"cs": "Cena se slevou", "en": "Price with a discount"}, "int sleva(int cena) {\n    int c = cena * 2;\n    c -= 3;\n    return c;\n}",
              {"cs": "Spočítej, uprav, vrať – v tomhle pořadí.", "en": "Compute, adjust, return."}),
}
for _q in QUESTS:
    if _q["id"] in SIMILAR:
        _t, _code, _e = SIMILAR[_q["id"]]
        _q["similar"] = {"title": _t, "code": _code, "explain": _e}


# ---------------------------------------------------------------- První samostatný program (DESIGN_ONBOARDING §8)
PROGRAM_STARTER = """#include <iostream>

int main() {
    int radky = 0;
    int sloupce = 0;
    std::cin >> radky >> sloupce;
    // Vypiš počet polí a ukonči řádek.
}
"""
PROGRAM_SOLUTION = PROGRAM_STARTER.replace(
    "    // Vypiš počet polí a ukonči řádek.",
    "    std::cout << radky * sloupce << std::endl;",
)
QUESTS.append(quest({
    "id": "r4_program", "region": 4, "phase": 4, "type": "program",
    "entry": "main", "signature": "int main()", "concepts": ["main_cout"],
    "starter_code": PROGRAM_STARTER, "solution": PROGRAM_SOLUTION,
    "tests": [
        {"input": "3 4", "expect_output": "12\n"},
        {"input": "2\n7", "expect_output": "14\n", "visible": False, "category": "vstup na dvou řádcích"},
        {"input": "1 9", "expect_output": "9\n", "visible": False},
    ],
    "rewards": {"xp": 25, "gold": 10, "unlocks": ["codex:main_cout"]},
}, ("Kouzlo bez magie", "A Spell Without Magic"),
   ("Rozkresli dlažbu v sále funkcí. Program načte počet řádků a sloupců. Vypiš jen počet polí, potom nový řádek. Zkus do konzole zadat 3 4.",
    "Plan the tiles in the hall of functions. The program reads the row and column counts. Print only the number of tiles, then a newline. Try entering 3 4 in the console."),
   [("Začni v main(). Vstup přečte std::cin a výstup zapíše std::cout.",
     "Start in main(). std::cin reads input and std::cout writes output."),
    ("Počet polí je počet řádků krát počet sloupců. Za výsledkem použij std::endl.",
     "Multiply the number of rows by the number of columns. Follow the result with std::endl.")]))

# ---------------------------------------------------------------- Kodex k výuce začátečníků (DESIGN_ONBOARDING §5, §8)
# real_world = „Ve skutečném světě“: totéž v normálním C++ programu; note = kde se hra záměrně liší od C++.
RW_HEAD = "#include <iostream>\n\n"

EXTRA_CODEX = [
    {"id": "classes", "title": ("Vlastní typy struct a class", "User-defined struct and class types"),
     "text": ("Struktura spojuje několik hodnot do jednoho objektu. Členy čteš a měníš přes tečku, přes ukazatel použij ->. Kopie má vlastní hodnoty členů. Členy struct jsou ve výchozím stavu veřejné, členy class soukromé. Klíčová slova public a private přístup nastaví výslovně.",
              "A record groups several values into one object. Use a dot for a member and -> through a pointer. A copy has its own member values. Struct members are public by default and class members are private. Use public and private to set access explicitly."),
     "example": "struct Bod { int x; int y = 5; };\nBod a{2};  // x = 2, y = 5\nBod b = a;\nb.x = 4;   // a.x zůstává 2",
     "mistake": ("Bod a; nechá místní x bez hodnoty. Bod a{}; doplní nulu pro x a použije výchozí hodnotu členu y.",
                 "Bod a; leaves the local x uninitialized. Bod a{}; zero-initializes x and uses the default for y."),
     "note": ("Členem může být i jiná struktura, pole, std::array, std::vector nebo const hodnota. Výchozí hodnota členu může být libovolný výraz (int y = x + 1;) a spočítá se pro každý nový objekt. Objekt s const členem nejde přiřadit pomocí =. Ve {…} hra stejně jako C++ odmítne převod, který by změnil hodnotu (int a{2.5}). Referenční členy a konstruktory přijdou v dalších kapitolách.",
              "A member can also be another struct, an array, std::array, std::vector or a const value. A default member value can be any expression (int y = x + 1;) and is computed for every new object. An object with a const member cannot be assigned with =. Inside {…} the game, like C++, rejects a conversion that would change the value (int a{2.5}). Reference members and constructors come in later chapters.")},
    {"id": "encapsulation", "title": ("Zapouzdření a metody", "Encapsulation and methods"),
     "text": ("Metoda je funkce, která pracuje s jedním objektem. Soukromý člen může používat jiná metoda téže třídy. Zápis this->stav označuje člen právě používaného objektu i tehdy, když se stejně jmenuje parametr. Metoda s const za závorkami může nad stejným objektem volat jen const metody a nemůže měnit jeho hodnotové členy.",
              "A member function works on one object. Methods of the same class can use its private members. Write this->state to name the current object's member even when a parameter has the same name. A const member function cannot change value members or call a non-const method on the same object."),
     "example": "class Pocitadlo {\n    int stav = 0;\npublic:\n    void pridej(int stav) { this->stav += stav; }\n    int hodnota() const { return stav; }\n};",
     "mistake": ("Přímý přístup k soukromému členu z jiné funkce selže. Místo něj zavolej veřejnou metodu.",
                 "Direct access to a private member from another function fails. Call a public method instead."),
     "note": ("Metodu lze definovat přímo ve třídě, nebo ji ve třídě jen deklarovat a definovat mimo ni: int Pocitadlo::hodnota() const { … }. V const metodě má this typ const T*. Metoda může vracet referenci (S& pridej() { …; return *this; }), takže volání jde řetězit.",
              "A method can be defined inside the class, or declared there and defined outside: int Counter::value() const { … }. In a const method, this has type const T*. A method can return a reference (S& add() { …; return *this; }), so calls can be chained.")},
    {"id": "const_pointers", "title": ("const u ukazatelů a vracení referencí", "const with pointers and returning references"),
     "text": ("const int* p je ukazatel na konstantu: přes p hodnotu nezměníš, ale p můžeš přesměrovat jinam. int* const p je konstantní ukazatel: míří pořád na stejné místo, ale hodnotu přes něj měnit lze. Z ukazatele na const nejde udělat obyčejný ukazatel. Funkce může vracet referenci (int& prvni(std::vector<int>& v)) – výsledek pak jde přiřadit: prvni(v) = 7;",
              "const int* p points to a constant: you cannot change the value through p, but p can point elsewhere. int* const p is a constant pointer: it always points to the same place, but the value can change through it. A pointer to const cannot become a plain pointer. A function can return a reference (int& first(std::vector<int>& v)) – then first(v) = 7; works."),
     "example": "int x = 1, y = 2;\nconst int* p = &x;  // *p = 5; je chyba\np = &y;             // v pořádku\nint* const q = &x;  // q = &y; je chyba\n*q = 5;             // v pořádku",
     "mistake": ("Vrácení reference na lokální proměnnou: po návratu z funkce proměnná zanikne a reference míří do prázdna (nedefinované chování).",
                 "Returning a reference to a local variable: it dies when the function returns, so the reference dangles (undefined behaviour).")},
    {"id": "constructors", "title": ("Konstruktory a inicializační seznam", "Constructors and the initializer list"),
     "text": ("Konstruktor je metoda se jménem třídy bez návratového typu, která připraví nový objekt. Za dvojtečkou následuje inicializační seznam: členy dostanou hodnoty dřív, než začne tělo. Členy se inicializují v pořadí deklarace ve třídě. Jakmile napíšeš konstruktor s parametry, automatický konstruktor bez parametrů zmizí – vrátíš ho zápisem S() = default;. Konstruktor může předat práci jinému (delegace): S() : S(0) {}. explicit zakáže skrytý převod (S s = 3;).",
              "A constructor is a method named after the class with no return type that prepares a new object. After a colon comes the initializer list: members get values before the body starts, in their declaration order. Once you write a constructor with parameters, the implicit parameterless one disappears – bring it back with S() = default;. A constructor can delegate to another: S() : S(0) {}. explicit forbids hidden conversions (S s = 3;)."),
     "example": "class Bod {\n    int x_, y_;\npublic:\n    Bod() : Bod(0, 0) {}\n    Bod(int x, int y) : x_(x), y_(y) {}\n};\nBod a;        // 0, 0\nBod b(1, 2);\nBod c{3, 4};",
     "mistake": ("Přiřazování v těle místo inicializace: const člen a člen bez výchozího konstruktoru jde nastavit jen v inicializačním seznamu.",
                 "Assigning in the body instead of initializing: a const member or a member without a default constructor can only be set in the initializer list."),
     "note": ("Objekt deklarovaný jako proměnná nebo vytvořený přes new vzniká přímo na svém místě (this ukazuje na něj). Dočasný objekt (S(1) ve výrazu) vzniká v pomocné paměti a přesune se. Vlastní kopírovací konstruktor a destruktor přijdou s pravidlem 0/3/5.",
              "An object declared as a variable or created with new is built in place (this points to it). A temporary (S(1) in an expression) is built in helper memory and moved. Custom copy constructors and destructors come with the rule of 0/3/5.")},
    {"id": "rule_of_three", "title": ("Destruktor a pravidlo 0/3/5", "Destructors and the rule of 0/3/5"),
     "text": ("Destruktor ~Typ() se zavolá sám, když objekt zaniká: na konci bloku (v opačném pořadí, než objekty vznikly), při delete, když zanikne poslední chytrý ukazatel nebo když prvek opustí vector. Nejdřív proběhne tělo destruktoru, pak zaniknou členy (od posledního). Pravidlo 3: když třída potřebuje vlastní destruktor (např. uvolňuje paměť z new), potřebuje i vlastní kopírovací konstruktor Typ(const Typ&) a operator=. Pravidlo 5 přidává přesun: Typ(Typ&&) a operator=(Typ&&), které jen převezmou zdroje. Pravidlo 0: nejlepší je třída, která nic z toho nepotřebuje – zdroje drží std::vector, std::string nebo std::unique_ptr.",
              "A destructor ~Type() runs by itself when an object dies: at the end of a block (in reverse order of creation), on delete, when the last smart pointer goes away or when an element leaves a vector. The body runs first, then members die (last first). Rule of 3: a class that needs its own destructor (e.g. freeing memory from new) also needs a copy constructor Type(const Type&) and operator=. Rule of 5 adds moves: Type(Type&&) and operator=(Type&&). Rule of 0: best is a class needing none of these – let std::vector, std::string or std::unique_ptr hold resources."),
     "example": "class Pole {\n    int* data;\npublic:\n    Pole(int n) : data(new int[n]{}) {}\n    Pole(const Pole& o);            // kopie\n    Pole& operator=(const Pole& o); // přiřazení\n    ~Pole() { delete[] data; }      // úklid\n};",
     "mistake": ("Vlastní destruktor bez kopírovacího konstruktoru: dvě kopie pak uvolní stejnou paměť dvakrát (dvojité delete).",
                 "A custom destructor without a copy constructor: two copies then free the same memory twice (double delete)."),
     "note": ("Hra volá destruktory na stejných místech jako C++. Zjednodušení: vector nemá kapacitu (reserve nic nemění a prvky se nikdy nepřesouvají), erase zničí přímo smazaný prvek a return lokálního objektu ho vždy předá bez kopie (jako běžné překladače). Dočasný objekt předaný parametrem hodnotou zaniká na konci volané funkce.",
              "The game calls destructors in the same places as C++. Simplifications: vector has no capacity (reserve changes nothing, elements never move), erase destroys the erased element directly, and returning a local object always hands it over without a copy (like common compilers).")},
    {"id": "inheritance", "title": ("Dědičnost a virtuální metody", "Inheritance and virtual methods"),
     "text": ("class Mag : public Postava zdědí členy a metody Postavy. Konstruktor potomka nejdřív zavolá konstruktor předka (Mag(…) : Postava(…), …), destruktory běží opačně: nejdřív potomek, pak předek. protected člen vidí potomci, private jen sama třída. Metoda označená virtual se při volání přes ukazatel nebo referenci na předka vybere podle skutečného objektu; v potomkovi ji označ override. Metoda = 0 dělá třídu abstraktní – objekt z ní nejde vytvořit. Předek, přes kterého se mažou potomci, potřebuje virtual ~Predek().",
              "class Mage : public Character inherits Character's members and methods. A derived constructor first calls the base constructor (Mage(…) : Character(…), …); destructors run the other way round. protected members are visible to descendants, private ones only to the class itself. A virtual method called through a base pointer or reference is chosen by the real object; mark it override in the derived class. A = 0 method makes the class abstract. A base deleted through a pointer needs virtual ~Base()."),
     "example": "struct Zvire {\n    virtual ~Zvire() = default;\n    virtual int zvuk() const = 0;\n};\nstruct Pes : Zvire {\n    int zvuk() const override { return 1; }\n};\nstd::unique_ptr<Zvire> z = std::make_unique<Pes>();\nz->zvuk();   // 1 – podle skutečného objektu",
     "mistake": ("Zvire z = pes; zkopíruje jen část předka (slicing) a virtuální volání pak zavolá verzi předka. Pro polymorfismus používej reference nebo ukazatele.",
                 "Animal a = dog; copies only the base part (slicing), so virtual calls use the base version. Use references or pointers for polymorphism."),
     "note": ("Hra podporuje jednoho veřejného předka (žádná vícenásobná ani private dědičnost). Třída s předkem se inicializuje konstruktorem, ne agregátně (C++17 by dovolil D d{{…}, …}). V konstruktoru i destruktoru předka volá virtuální metoda verzi předka jako v C++.",
              "The game supports one public base (no multiple or private inheritance). A class with a base is initialized by a constructor, not as an aggregate. Inside a base constructor or destructor, a virtual call uses the base version, as in C++.")},
    {"id": "operators", "title": ("Přetěžování operátorů", "Operator overloading"),
     "text": ("Pro vlastní typ můžeš definovat, co znamená a + b, a == b, a[i], ++a nebo std::cout << a. Výraz a + b se pak přeloží jako a.operator+(b) (členská metoda) nebo operator+(a, b) (volná funkce). Členský operátor má o jeden parametr méně – levým operandem je objekt sám. Operátory, které objekt nemění (+, ==, <), označ const. Výpis do proudu se píše jako volná funkce std::ostream& operator<<(std::ostream& os, const T& x) { return os << …; }. a++ je operator++(int) se skrytým parametrem.",
              "For a user type you can define what a + b, a == b, a[i], ++a or std::cout << a mean. a + b becomes a.operator+(b) (member) or operator+(a, b) (free function). A member operator has one parameter fewer – the left operand is the object itself. Mark operators that do not change the object (+, ==, <) const. Printing is a free function std::ostream& operator<<(std::ostream& os, const T& x). a++ is operator++(int)."),
     "example": "struct V {\n    int x, y;\n    V operator+(const V& o) const { return {x + o.x, y + o.y}; }\n    bool operator==(const V& o) const { return x == o.x && y == o.y; }\n};\nstd::ostream& operator<<(std::ostream& os, const V& v) {\n    return os << \"(\" << v.x << \", \" << v.y << \")\";\n}",
     "mistake": ("Zapomenuté const u operator== – pak nejde porovnat konstantní objekty.", "Forgetting const on operator== – then const objects cannot be compared."),
     "note": ("Hra zkouší nejdřív členský operátor levého operandu, pak volné funkce (C++ je porovná najednou). Složené operátory (+=) a [] musí být členské. Proud std::ostream je ve hře jediný (cout) a předává se hodnotou.",
              "The game tries the left operand's member operator first, then free functions (C++ compares them together). Compound operators (+=) and [] must be members. std::ostream is a single object in the game (cout) passed by value.")},
    {"id": "templates", "title": ("Šablony", "Templates"),
     "text": ("Šablona je předpis s typovým parametrem: template<typename T> T vetsi(T a, T b) funguje pro int, double i std::string. Typ T si překladač obvykle odvodí z argumentů (vetsi(3, 7) → T = int), nebo ho napíšeš výslovně: vetsi<double>(1, 2.5). Šablona třídy (template<typename T> class Zasobnik) dává typy Zasobnik<int>, Zasobnik<std::string> … – každá instance je samostatná třída. Kód šablony se kontroluje až s dosazeným typem, takže chyba typu se ukáže uvnitř šablony.",
              "A template is a recipe with a type parameter: template<typename T> T max(T a, T b) works for int, double and std::string. The compiler usually deduces T from the arguments (max(3, 7) → T = int), or you spell it: max<double>(1, 2.5). A class template (template<typename T> class Stack) gives types Stack<int>, Stack<std::string> … – each instance is a separate class. Template code is checked only with the type filled in, so a type error shows up inside the template."),
     "example": "template<typename T>\nT vetsi(T a, T b) { return a > b ? a : b; }\n\ntemplate<typename T>\nclass Zasobnik {\n    std::vector<T> data;\npublic:\n    void vloz(const T& x) { data.push_back(x); }\n    T vyjmi() { T x = data.back(); data.pop_back(); return x; }\n};\n\nZasobnik<int> z;\nz.vloz(vetsi(3, 7));",
     "mistake": ("vetsi(1, 2.5) – T nemůže být zároveň int i double. Napiš vetsi<double>(1, 2.5).", "max(1, 2.5) – T cannot be both int and double. Write max<double>(1, 2.5)."),
     "note": ("Hra podporuje typové parametry (typename/class), dedukci z argumentů, výslovné argumenty a šablony tříd. Nepodporuje netypové parametry (template<int N>), výchozí argumenty šablon, specializace, variadické šablony ani metody šablony definované mimo třídu. Při shodě vyhrává obyčejná funkce nad šablonou jako v C++; jména ze šablony se ale hledají až při dosazení (C++ hledá nezávislá jména už v místě definice).",
              "The game supports type parameters (typename/class), deduction, explicit arguments and class templates. It does not support non-type parameters (template<int N>), default template arguments, specializations, variadic templates or template methods defined outside the class. On a tie a plain function beats a template, as in C++; names in a template are looked up at instantiation (C++ looks up non-dependent names at the definition).")},
    {"id": "lambdas", "title": ("Lambdy", "Lambdas"),
     "text": ("Lambda je funkce zapsaná přímo ve výrazu: [](int x) { return x * 2; }. V hranatých závorkách je, co si z okolí vezme: [k] kopii k (jen pro čtení), [&soucet] odkaz, přes který může proměnnou měnit, [=] kopie všeho použitého, [&] odkazy na vše a [this] objekt metody. Lambdu uložíš do auto nebo do std::function<int(int)> a předáš jiné funkci – například algoritmu, který ji zavolá pro každý prvek. Návratový typ se odvodí z return, nebo ho napíšeš za šipku: [](double d) -> int { … }.",
              "A lambda is a function written right inside an expression: [](int x) { return x * 2; }. The square brackets say what it takes from around it: [k] a read-only copy, [&sum] a reference it can change, [=] copies of everything used, [&] references to everything, [this] the method's object. Store a lambda in auto or std::function<int(int)> and pass it to another function – e.g. an algorithm calling it for each element. The return type is deduced from return, or written after an arrow: [](double d) -> int { … }."),
     "example": "int soucet = 0;\nint k = 3;\nauto pridej = [&soucet, k](int x) { soucet += x * k; };\npridej(1);\npridej(2);   // soucet je 9\n\nstd::function<int(int)> dvakrat = [](int x) { return 2 * x; };",
     "mistake": ("Zachytit referencí [&x] proměnnou, která zanikne dřív než lambda (lambda vrácená z funkce) – odkaz pak míří do prázdna. Ve hře je to běhová chyba, v C++ nedefinované chování.",
                 "Capturing by reference [&x] a variable that dies before the lambda (a lambda returned from a function) – the reference then points nowhere. A runtime error in the game, undefined behaviour in C++."),
     "note": ("Ve hře má každá lambda typ std::function<…> (v C++ má každá lambda vlastní nepojmenovaný typ a std::function je obal). Nepodporováno: mutable, obecné lambdy s auto parametry, zachycení objektu s destruktorem nebo chytrého ukazatele hodnotou (zachyť referencí) a ukazatele na funkce.",
              "In the game every lambda has type std::function<…> (in C++ each lambda has its own unnamed type and std::function is a wrapper). Not supported: mutable, generic lambdas with auto parameters, capturing an object with a destructor or a smart pointer by value (capture by reference), and function pointers.")},
    {"id": "stl_algorithms", "title": ("Algoritmy: sort, find_if, transform, accumulate", "Algorithms: sort, find_if, transform, accumulate"),
     "text": ("Knihovny <algorithm> a <numeric> mají hotové cykly pro běžné úlohy. Každý algoritmus dostane rozsah [začátek, konec) – nejčastěji v.begin(), v.end() – a často lambdu: std::sort řadí (podle < nebo tvé lambdy), std::find / std::find_if hledají a vrací iterátor (end(), když nic nenajdou), std::count / std::count_if počítají, std::accumulate sčítá, std::transform zapíše výsledek pro každý prvek jinam, std::reverse, std::fill, std::min_element / std::max_element, std::any_of / all_of / none_of, std::for_each a std::iota. Funguje to i pro C pole: std::sort(a, a + n).",
              "<algorithm> and <numeric> have ready-made loops for common tasks. Each algorithm gets a range [first, last) – usually v.begin(), v.end() – and often a lambda: std::sort sorts (by < or your lambda), std::find / std::find_if search and return an iterator (end() if nothing is found), std::count / count_if count, std::accumulate adds, std::transform writes a result for each element elsewhere, plus reverse, fill, min_element / max_element, any_of / all_of / none_of, for_each and iota. Works for C arrays too: std::sort(a, a + n)."),
     "example": "std::vector<int> v{5, 3, 9, 1};\nstd::sort(v.begin(), v.end());                       // 1 3 5 9\nint sude = std::count_if(v.begin(), v.end(), [](int x) { return x % 2 == 0; });\nint soucet = std::accumulate(v.begin(), v.end(), 0);  // 18\nauto it = std::find(v.begin(), v.end(), 5);\nif (it != v.end()) { /* našel */ }",
     "mistake": ("std::accumulate(v.begin(), v.end(), 0) nad vectorem double sčítá do int – desetinná část se ztratí. Napiš 0.0. A std::transform do prázdného vectoru zapisuje za konec – cíl musí mít předem dost prvků.",
                 "std::accumulate(v.begin(), v.end(), 0) over doubles adds into an int and loses the fractions – write 0.0. std::transform into an empty vector writes past the end – the output needs enough elements first."),
     "note": ("Hra řadí stabilně (std::sort se chová jako std::stable_sort – v C++ může std::sort prohodit stejné prvky) a špatné porovnání (např. <=) nezpůsobí pád jako v C++. Prvky se při řazení přesouvají bez volání vlastního operator=. count vrací int (v C++ ptrdiff_t). Chybí iterátory std::string, std::back_inserter, ukazatele na funkce místo lambd a verze algoritmů se dvěma vstupními rozsahy.",
              "The game sorts stably (std::sort behaves like std::stable_sort – in C++ std::sort may swap equal elements) and a bad comparison (e.g. <=) does not crash as it can in C++. Elements are moved without calling a user operator=. count returns int (ptrdiff_t in C++). Missing: std::string iterators, std::back_inserter, function pointers instead of lambdas, and two-input-range versions.")},
    {"id": "exceptions", "title": ("Výjimky: try, catch, throw", "Exceptions: try, catch, throw"),
     "text": ("Když funkce narazí na problém, který sama nevyřeší, vyhodí výjimku: throw std::runtime_error(\"málo many\");. Funkce okamžitě končí, lokální objekty zaniknou (zavolají se jejich destruktory) a program hledá nejbližší try { … }, jehož catch typ sedí. catch (const std::exception& e) zachytí i všechny potomky (runtime_error, out_of_range …) a e.what() vrátí zprávu. Vlastní výjimku napíšeš jako potomka std::runtime_error. Když výjimku nikdo nezachytí, program skončí. v.at(i) mimo rozsah vyhodí std::out_of_range.",
              "When a function hits a problem it cannot solve, it throws: throw std::runtime_error(\"low mana\");. The function ends at once, local objects are destroyed (their destructors run) and the program looks for the nearest try { … } whose catch type matches. catch (const std::exception& e) also catches all derived types and e.what() returns the message. Write your own exception as a class derived from std::runtime_error. If nobody catches it, the program ends. v.at(i) out of range throws std::out_of_range."),
     "example": "struct MaloMany : std::runtime_error {\n    MaloMany() : std::runtime_error(\"málo many\") {}\n};\n\nint sesli(int mana) {\n    if (mana < 10) throw MaloMany();\n    return mana * 2;\n}\n\ntry {\n    sesli(3);\n} catch (const std::exception& e) {\n    std::cout << e.what();   // málo many\n}",
     "mistake": ("catch (std::exception e) bez & – výjimka se zkopíruje jako předek a what() vrátí obecný text. Chytej referencí: catch (const std::exception& e).",
                 "catch (std::exception e) without & copies the exception as the base type. Catch by reference: catch (const std::exception& e)."),
     "note": ("Ve hře what() vrací std::string (v C++ const char*) – vlastní what() tedy nejde přepsat s const char*; místo toho předej zprávu konstruktoru std::runtime_error. Nezachycená výjimka je běhová chyba s typem a zprávou. Úklid při odvíjení probíhá jen pro programy, které výjimky používají (jinak hned konec jako std::terminate). Nepodporováno: noexcept kontrola, function-try-block, std::exception_ptr, výjimky z destruktorů.",
              "In the game what() returns std::string (const char* in C++), so you cannot override what() with const char* – pass the message to the std::runtime_error constructor instead. An uncaught exception is a runtime error with the type and message. Not supported: noexcept checks, function-try-blocks, std::exception_ptr, exceptions from destructors.")},
    {"id": "containers", "title": ("std::map, std::set a std::pair", "std::map, std::set and std::pair"),
     "text": ("std::map<std::string, int> sklad; je slovník: sklad[\"meč\"] = 3; uloží hodnotu pod klíčem, sklad[\"meč\"] ji přečte – a chybějící klíč tiše vytvoří s hodnotou 0. Bez vytváření se ptej sklad.count(k) nebo sklad.find(k) != sklad.end(); sklad.at(k) chybějící klíč ohlásí výjimkou std::out_of_range. Prvky jsou std::pair s .first (klíč) a .second (hodnota) a cyklus je prochází seřazené podle klíče: for (const auto& [jmeno, pocet] : sklad). std::set<T> drží každou hodnotu jen jednou (insert, count, erase). Klíč musí jít porovnat operátorem <. Konstruktor z rozsahu přebírá dvojici iterátorů [první, za posledním), například std::set<int> s(v.begin(), v.end());",
              "std::map<std::string, int> stock; is a dictionary: stock[\"sword\"] = 3; stores a value under a key and stock[\"sword\"] reads it – silently creating a missing key with 0. Ask without creating via stock.count(k) or stock.find(k) != stock.end(); stock.at(k) reports a missing key with std::out_of_range. Elements are std::pair with .first (key) and .second (value), and a loop visits them sorted by key: for (const auto& [name, count] : stock). std::set<T> keeps each value once (insert, count, erase). Keys must be comparable with <. A range constructor takes a pair of iterators [first, past the end), for example std::set<int> s(v.begin(), v.end());"),
     "example": "std::map<std::string, int> sklad;\nsklad[\"meč\"] = 3;\nsklad[\"lektvar\"] += 2;\nfor (const auto& [jmeno, pocet] : sklad)\n    std::cout << jmeno << \": \" << pocet << \"\\n\";   // lektvar: 2, meč: 3\n\nstd::set<int> videno{3, 1, 3};   // 1 3",
     "mistake": ("if (sklad[\"štít\"] > 0) – samotné čtení přes [] přidá klíč „štít“ s hodnotou 0. Na otázku „je tam?“ použij count nebo find.",
                 "if (stock[\"shield\"] > 0) – just reading with [] adds the key with 0. To ask \"is it there?\" use count or find."),
     "note": ("Ve hře jsou std::map a std::set seřazené vectory (hledání půlením); iterátor, který si schováš, se po vložení nového prvku může posunout (v C++ zůstane platný). std::unordered_map / unordered_set procházejí prvky seřazeně (v C++ v nedefinovaném pořadí) a klíč potřebuje < místo hashe. Klíč v páru jde ve hře změnit (v C++ je const). insert vrací void a typ iterátoru (std::map<…>::iterator) nejde napsat – použij auto. Konstrukce z rozsahu podporuje iterátory a ukazatele na prvky stejného typu. Chybí multimap, lower_bound a vlastní porovnání.",
              "In the game std::map and std::set are sorted vectors; an iterator you keep may shift after an insert (in C++ it stays valid). std::unordered_map / unordered_set iterate in sorted order (unspecified in C++) and need < instead of a hash. The key in a pair can be changed in the game (const in C++). insert returns void and the iterator type cannot be spelled – use auto. Range construction supports iterators and pointers to elements of the matching type. Missing: multimap, lower_bound and custom comparators.")},
    {"id": "optional", "title": ("std::optional – hodnota, nebo nic", "std::optional – a value or nothing"),
     "text": ("Funkce, která někdy nemá co vrátit, vrátí std::optional<T>: buď hodnotu (return i;), nebo std::nullopt (return std::nullopt; i return {};). Volající se zeptá if (o) nebo o.has_value(), hodnotu získá *o nebo o.value() (ta při prázdném optional vyhodí std::bad_optional_access) a o.value_or(nahradni) vrátí náhradu, když hodnota chybí. o.reset() optional vyprázdní. Je to čitelnější než „kouzelné“ hodnoty jako -1.",
              "A function that sometimes has nothing to return returns std::optional<T>: either a value (return i;) or std::nullopt (return std::nullopt; or return {};). The caller checks if (o) or o.has_value(), gets the value with *o or o.value() (which throws std::bad_optional_access when empty), and o.value_or(fallback) returns a fallback. o.reset() empties it. Clearer than magic values like -1."),
     "example": "std::optional<int> najdi(const std::vector<int>& v, int x) {\n    for (int i = 0; i < static_cast<int>(v.size()); ++i)\n        if (v[i] == x) return i;\n    return std::nullopt;\n}\n\nauto kde = najdi(v, 8);\nif (kde) std::cout << *kde;\nint i = najdi(v, 99).value_or(-1);",
     "mistake": ("*o u prázdného optional – v C++ nedefinované chování (ve hře dostaneš výchozí hodnotu). Nejdřív se zeptej if (o), nebo použij o.value() či value_or.",
                 "*o on an empty optional is undefined behaviour in C++ (the game gives a default value). Check if (o) first, or use o.value() / value_or."),
     "note": ("Ve hře std::optional<T> potřebuje T s výchozím konstruktorem, nemá operator-> (piš (*o).clen), porovnání o == hodnota ani emplace. *o u prázdného optional nehlásí chybu. explicit operator bool vlastních tříd funguje v podmínkách (if, !, &&, ||, ?:).",
              "In the game std::optional<T> needs a default-constructible T, has no operator-> (write (*o).member), no comparison o == value and no emplace. *o on an empty optional does not report an error. explicit operator bool of your own classes works in conditions.")},
    {"id": "sizeof", "title": ("sizeof – velikost v bajtech", "sizeof – size in bytes"),
     "text": ("sizeof(T) nebo sizeof výraz vrátí, kolik bajtů zabírá typ nebo hodnota. Výraz se přitom nevyhodnotí. Častý trik: počet prvků C pole je sizeof(a) / sizeof(a[0]). Struktura bývá větší než součet členů, protože překladač členy zarovnává.",
              "sizeof(T) or sizeof expression gives how many bytes a type or value takes. The expression is not evaluated. A common trick: the number of elements of a C array is sizeof(a) / sizeof(a[0]). A struct is often bigger than the sum of its members because of alignment."),
     "example": "int a[10];\nint n = sizeof(a) / sizeof(a[0]);  // 10\nstruct S { char c; int i; };\n// sizeof(S) je 8, ne 5",
     "mistake": ("sizeof(v) u std::vector nevrací počet prvků – na to je v.size().", "sizeof(v) of a std::vector is not the number of elements – use v.size()."),
     "note": ("Hra počítá velikosti jako typická 64bitová platforma (int 4, double 8, ukazatel 8, std::string 32, std::vector 24 bajtů). Ve skutečném C++ závisí na překladači a platformě a sizeof vrací size_t (ve hře int).",
              "The game uses the sizes of a typical 64-bit platform (int 4, double 8, pointer 8, std::string 32, std::vector 24 bytes). In real C++ they depend on the compiler and platform, and sizeof returns size_t (int in the game).")},
    {"id": "main_cout", "title": ("První program: main, cin a cout", "First program: main, cin and cout"),
     "text": ("Program začíná v int main(). std::cin >> promenna načte hodnotu ze vstupu, std::cout << hodnota ji vypíše a std::endl ukončí řádek. Více vstupů odděl mezerou nebo novým řádkem.",
              "A program starts in int main(). std::cin >> variable reads a value, std::cout << value prints it, and std::endl ends the line. Separate input values with spaces or newlines."),
     "example": "int main() {\n    int n;\n    std::cin >> n;\n    std::cout << n + 1 << std::endl;\n}",
     "mistake": ("Šipky míří od zdroje k cíli: vstup >> proměnná, výstup << hodnota. Testy porovnávají i nový řádek.",
                 "The arrows point from source to destination: input >> variable, output << value. Tests also compare newlines."),
     "real_world": RW_HEAD + "int main() {\n    int n;\n    if (std::cin >> n) {\n        std::cout << n + 1 << std::endl;\n    }\n}",
     "note": ("Herní interpret předem dostane celý vstup z políčka konzole, zpracování #include přeskočí a nepodporuje kontrolu stavu proudu. Skutečný C++ program potřebuje <iostream> a při ručním zadávání může na vstup čekat.",
              "The game interpreter receives all input up front, skips #include processing, and does not support checking the stream state. Real C++ requires <iostream> and can wait for interactive input.")},
    {"id": "functions_basics", "title": ("Svitek = funkce", "Scroll = function"),
     "text": ("Kouzlo je funkce: hlavička (návratový typ, jméno, parametry v závorce) a tělo ve složených závorkách. Hra zavolá funkci cast, když kouzlo sešleš. Tečka (me.shoot) znamená „použij schopnost objektu“.",
              "A spell is a function: a header (return type, name, parameters) and a body in braces. The game calls cast when you cast."),
     "example": "void cast(Mage& me, World& world) {\n    me.shoot(Element::Fire, me.facing(), 3);\n}",
     "mistake": ("Zapomenout zavírací } na konci funkce.", "Forgetting the closing }."),
     "real_world": RW_HEAD + "void pozdrav() {\n    std::cout << \"Ahoj, mágu!\\n\";\n}\n\nint main() {   // skutečný program začíná funkcí main\n    pozdrav();\n    return 0;\n}",
     "note": ("Mage, World a cast jsou herní API. Skutečný program místo toho začíná funkcí int main().", "Mage, World and cast are game API; real programs start in int main().")},
    {"id": "semicolon", "title": ("Středník a chyby překladu", "Semicolons and compile errors"),
     "text": ("Každý příkaz v C++ končí středníkem ;. Když chybí, překladač (i ten herní) ohlásí chybu a ukáže řádek – někdy až ten následující. Chyba je normální: přečti ji, oprav, zkus znovu.",
              "Every statement ends with ;. A missing one is reported, sometimes on the next line."),
     "example": "int sila = 5;          // příkaz\nme.shoot(Element::Ice, me.facing(), sila);",
     "mistake": ("Psát středník za hlavičku if (…); nebo za } funkce.", "Putting ; after if (…) or after a function's }."),
     "real_world": "g++ kouzlo.cpp\nkouzlo.cpp:3:17: error: expected ';' before '}' token",
     "note": ("Herní hlášky jsou česky a s radou. Skutečné kompilátory píšou anglicky – ve 2. dějství je budeš číst v originále.", "Real compilers report in English.")},
    {"id": "blocks", "title": ("Bloky { }", "Blocks { }"),
     "text": ("Složené závorky ohraničují blok – příkazy, které patří k sobě (tělo funkce, if, cyklu). K if/for/while bez { } patří jen jeden příkaz, i když je další řádek odsazený.",
              "Braces group statements. Without braces only one statement belongs to if/for/while."),
     "example": "if (mana > 10) {\n    me.shoot(Element::Fire, me.facing(), 5);\n    me.heal(2);\n}",
     "mistake": ("Odsadit dva řádky pod if bez { } – druhý se provede vždy.", "Indenting two lines under if without braces."),
     "real_world": "", "note": ("", "")},
    {"id": "uninitialized", "title": ("Neinicializovaná proměnná", "Uninitialized variable"),
     "text": ("int x; vytvoří krabičku bez hodnoty. Ve skutečném C++ v ní je náhodné „smetí“ a její přečtení je nedefinované chování (UB). CodeMage ji proto při čtení zastaví chybou. Vždy dej proměnné počáteční hodnotu.",
              "Reading an uninitialized local is undefined behaviour; CodeMage stops with an error."),
     "example": "int vojaci;          // bez hodnoty\nvojaci = vojaci + 3; // UB – čte smetí\nint ok = 0;          // správně",
     "mistake": ("Myslet si, že nová proměnná má automaticky 0. To platí jen pro globální proměnné.", "Assuming new variables start at 0 (only globals do)."),
     "real_world": "g++ -Wall -O2 a.cpp\nwarning: 'vojaci' is used uninitialized [-Wuninitialized]",
     "note": ("Hra hlásí chybu za běhu vždy; skutečný kompilátor jen někdy varuje a program pak dělá cokoli.", "The game always stops; real compilers only sometimes warn.")},
    {"id": "ub", "title": ("Nedefinované chování (UB)", "Undefined behaviour (UB)"),
     "text": ("Některé chyby C++ nehlídá: přetečení int, čtení neinicializované proměnné nebo změna a čtení téže proměnné v jednom výrazu (x++ + ++x). Výsledek pak může být cokoli – a pokaždé jiný. CodeMage takové chyby zastaví, abys je poznal.",
              "Overflow, uninitialized reads and unsequenced modifications are UB. CodeMage stops them."),
     "example": "int x = 5;\nint y = x++ + ++x;   // UB – ve hře chyba při překladu\nx++;                 // správně: rozděl na dva příkazy\nint z = x + x;",
     "mistake": ("Spoléhat na výsledek, který „u mě funguje“ – jiný kompilátor dá jiný.", "Trusting a result that 'works on my machine'."),
     "real_world": "g++ -Wall a.cpp\nwarning: operation on 'x' may be undefined [-Wsequence-point]\n// program se přeloží a spustí, výsledek není definovaný",
     "note": ("Ve hře je x++ + ++x chyba při překladu. Skutečné kompilátory to obvykle přeloží jen s varováním (g++ -Wsequence-point, clang -Wunsequenced) a výsledek je nedefinované chování.",
              "In the game x++ + ++x is a compile error. Real compilers usually accept it with only a warning and the result is undefined behaviour.")},
    {"id": "char", "title": ("char – znaky", "char – characters"),
     "text": ("char je jeden znak v apostrofech: 'A'. Uvnitř je to malé číslo (kód znaku), takže c++ posune 'A' na 'B'.", "char is one character; inside it is a small number."),
     "example": "char c = 'A';\nc++;          // 'B'\nchar d = c + 1;  // 'C'",
     "mistake": ("Psát znak v uvozovkách \"A\" – to je text (string), ne char.", "Writing \"A\" – that is a string."),
     "real_world": RW_HEAD + "int main() {\n    char c = 'A';\n    c++;\n    std::cout << c << \"\\n\";   // B\n}", "note": ("", "")},
    {"id": "const", "title": ("const – konstanta", "const"),
     "text": ("const int CENA = 5; je krabička, jejíž obsah se už nesmí změnit. Překladač ohlásí chybu, když se o to pokusíš. Hodí se na pevná čísla v kouzle.", "A const can't change after creation."),
     "example": "const int CENA = 5;\nint celkem = 3 * CENA;\n// CENA = 6;   // chyba",
     "mistake": ("Zapomenout počáteční hodnotu – const ji musí dostat hned.", "Forgetting the initializer."),
     "real_world": "", "note": ("", "")},
    {"id": "auto", "title": ("auto", "auto"),
     "text": ("auto nechá typ odvodit z hodnoty: auto x = 2.5; je double, auto n = 7 / 2; je int (3!).", "auto deduces the type from the value."),
     "example": "auto pul = 7 / 2.0;   // double 3.5\nauto cele = 7 / 2;    // int 3",
     "mistake": ("Čekat, že auto „opraví“ celočíselné dělení.", "Expecting auto to fix integer division."),
     "real_world": "", "note": ("", "")},
    {"id": "static_cast", "title": ("static_cast – převod typu", "static_cast"),
     "text": ("static_cast<double>(x) převede x na double naschvál a čitelně. Převod double na int zahodí desetinnou část (nezaokrouhluje).", "Explicit conversion."),
     "example": "double p = static_cast<double>(7) / 2;   // 3.5\nint c = static_cast<int>(3.9);           // 3",
     "mistake": ("static_cast<double>(7 / 2) – to převede až výsledek 3, tedy 3.0.", "Casting after the integer division."),
     "real_world": "", "note": ("", "")},
    {"id": "compound_ops", "title": ("Operátory += ++ --", "Operators += ++ --"),
     "text": ("x += 2 je zkratka za x = x + 2 (podobně -=, *=, /=, %=). x++ zvětší x o 1, x-- zmenší o 1.", "Shorthand operators."),
     "example": "int zlato = 10;\nzlato += 5;   // 15\nzlato++;      // 16",
     "mistake": ("Použít x++ a x v jednom výrazu – to je nedefinované chování.", "Using x++ and x in one expression (UB)."),
     "real_world": "", "note": ("", "")},
    {"id": "game_vs_cpp", "title": ("Co je herní a co skutečné C++", "Game API vs real C++"),
     "text": ("Jazyk (proměnné, typy, výrazy, if, cykly, funkce) je skutečné C++ a chová se stejně. Herní jsou: Mage, World, Enemy, Spell, Stats, Vec2, Element a funkce print, wait, rand, level. Záměrné rozdíly: dělení nulou, přetečení a čtení neinicializované proměnné hra zastaví chybou (v C++ je to nedefinované chování); kouzlo má limit kroků; print vypíše bool jako true/false (std::cout vypíše 1/0); long má ve hře 32 bitů – ve skutečném C++ záleží na platformě (Windows 32 bitů, Linux a macOS 64 bitů); když potřebuješ 64 bitů, použij long long (i jeho přetečení je UB). Spell, Stats a Vec2 jsou struktury s výchozími hodnotami členů (int hp = 0;), proto Stats s; začíná nulami. Metoda size() vrací ve hře int (ve skutečném C++ size_t – číslo bez znaménka, proto kompilátor u i < v.size() s int varuje). Nenalezené find() vrací ve hře -1 (std::string::npos je ve skutečném C++ největší size_t). Iterátory zůstávají platné i po push_back (v C++ by mohly přestat platit – nespoléhej na to). Přístup mimo pole přes [] i at() hra zastaví chybou (v C++ je [] mimo rozsah UB a at() vyhodí výjimku). Starý enum bez class hra přeloží stejně jako C++, jen upozorní, že enum class je bezpečnější. U vlastních typů: kopie objektu s neinicializovaným členem hru zastaví (v C++ je to nedefinované chování); objekt se tvoří v pomocné paměti a pak se přesune na místo, proto this uložený z výchozí hodnoty členu ukazuje do zaniklého bloku; sizeof počítá jako typická 64bitová platforma a vrací int (v C++ size_t).",
              "Language features are real C++; Mage, World, print, wait, rand… are game API. Deliberate differences: UB is stopped with an error, step limit, print shows bools as true/false, long is 32-bit in the game (platform dependent in real C++: Windows 32, Linux/macOS 64), size() and sizeof return int (size_t in C++), copying an object with an uninitialized member stops the game, and objects are built in a helper block and then moved into place."),
     "example": "struct Stats { int hp = 0; int speed = 0; int magic = 0; int mana = 0; int regen = 0; };\nenum class Element { Arcane, Fire, Ice, Lightning, Earth };",
     "mistake": ("Hledat print nebo Mage ve skutečném C++ – to jsou jen herní pomocníci.", "Looking for print or Mage in real C++."),
     "real_world": "print(\"mana: \", 5);                 // hra\nstd::cout << \"mana: \" << 5 << \"\\n\";  // skutečné C++\nprint(true);                           // hra: true\nstd::cout << true;                     // C++: 1",
     "note": ("Každé uložení kouzla v grimoáru vytvoří grimoar.cpp a soubor codemage_api.hpp, který herní API nahradí – kouzla pak jdou přeložit skutečným kompilátorem.", "Grimoire export adds codemage_api.hpp.")},
    {"id": "real_world_r1", "title": ("Ve skutečném světě: Region 1", "In the real world: Region 1"),
     "text": ("Všechno z Vesnice Proměnných funguje i v normálním C++ programu: proměnné, typy int/double/bool/char, const, auto, výrazy, celočíselné dělení, %, static_cast a funkce s return. Program jen potřebuje #include <iostream> a funkci main, kde začíná. Místo print se píše std::cout <<.",
              "Everything from Region 1 works in a real C++ program with #include <iostream> and main()."),
     "example": "int cena(int kusy, int zaKus) {\n    return kusy * zaKus;\n}",
     "mistake": ("Zapomenout v main na return 0; – v main je nepovinný, jinde ne.", "return in main is optional, elsewhere not."),
     "real_world": RW_HEAD + "int cena(int kusy, int zaKus) {\n    return kusy * zaKus;\n}\n\ndouble polovina(int x) {\n    return x / 2.0;\n}\n\nint main() {\n    const int KUSY = 3;\n    std::cout << cena(KUSY, 5) << \"\\n\";   // 15\n    std::cout << polovina(5) << \"\\n\";     // 2.5\n    std::cout << 7 / 2 << \" \" << 7 % 2 << \"\\n\";  // 3 1\n    return 0;\n}\n// překlad: g++ -std=c++20 -Wall vesnice.cpp -o vesnice",
     "note": ("Skutečný kompilátor si nainstaluješ ve 2. dějství (Kovárna Překladače).", "You'll install a real compiler in Act 2.")},
]

# „Ve skutečném světě“ pro existující záznamy
RW_EXISTING = {
    "variables": RW_HEAD + "int main() {\n    int mana = 50;\n    mana = mana - 10;\n    std::cout << mana << \"\\n\";   // 40\n}",
    "integer_division": RW_HEAD + "int main() {\n    std::cout << 7 / 2 << \"\\n\";     // 3\n    std::cout << 7 / 2.0 << \"\\n\";   // 3.5\n}",
    "print": RW_HEAD + "int main() {\n    std::cout << \"mana: \" << 50 << \"\\n\";\n}",
    "overflow": "int x = 2147483647;\nx + 1;   // C++: nedefinované chování (g++ -fsanitize=undefined ho odhalí)",
}

DIALOGS = {
    "elder": [
        {"id": "start", "if_not": "quest_started:r1_main",
         "cs": "Vítej, mladý mágu. Naše vesnice je v nesnázích – kouzla se rozpadají, protože nikdo nerozumí proměnným a typům. Pomůžeš nám?",
         "en": "Welcome, young mage. Our village is in trouble – spells fall apart because nobody understands variables and types. Will you help?",
         "choices": [{"cs": "Pomůžu.", "en": "I will help.", "action": "start_quest:r1_main", "next": "help"},
                     {"cs": "Později.", "en": "Later.", "next": ""}]},
        {"id": "help", "only_next": True,
         "cs": "Začni u mě: naše pokladnice má díru v kouzle. Pak pomoz obchodníkovi, kovářovi, pekaři, vesničance a učiteli v tréninkovém dvoře. Úkoly najdeš v deníku (J).",
         "en": "Start with me: our treasury spell has a hole. Then help the merchant, the smith, the baker, the villager and the teacher in the training yard. See your journal (J).",
         "choices": [{"cs": "Ukaž mi pokladnici.", "en": "Show me the treasury.", "action": "start_quest:r1_q01;open_quest:r1_q01", "next": ""}]},
        {"id": "not_ready", "if": "quest_ready:r1_main&!boss_ready:r1_boss",
         "cs": "Pomohl jsi všem – díky! Ale Strážce Typů tě nepustí, dokud jeho jazyk opravdu neovládáš. Ještě si procvič: {missing}. Zkus úkoly u učitele a strážného nebo výzvy na nástěnce. Strom Znalostí (K) ti ukáže, co ti chybí.",
         "en": "You helped everyone – thank you! But the Guardian won't let you in until you truly master: {missing}. Try the teacher, the guard or the noticeboard. The Tree of Knowledge (K) shows what is missing."},
        {"id": "ready", "if": "quest_ready:r1_main",
         "cs": "Výborně! Teď jsi připraven. Strážce Typů hlídá pevnost na severu. Jeho štít tlumí zásahy. Pamatuješ na cvičný hack? Odraž mu kouzlo zpátky (F, s.target = strazce) – to ho omráčí a pak můžeš udeřit naplno.",
         "en": "Excellent! Now you are ready. The Type Guardian guards the fortress to the north. His shield softens hits. Remember the practice hack? Reflect his spell back (F, s.target = strazce) – it stuns him, then strike at full power.",
         "choices": [{"cs": "Vyrazím.", "en": "I'll go.", "action": "complete_quest:r1_main;start_quest:r1_boss", "next": ""}]},
        {"id": "waiting", "if": "quest_active:r1_main",
         "cs": "Ještě ne všichni vesničané mají svá kouzla. Podívej se do deníku (J).",
         "en": "Not all villagers have their spells yet. Check your journal (J)."},
        {"id": "boss", "if": "quest_active:r1_boss",
         "cs": "Strážce čeká v pevnosti na severu. Pamatuj: jeho kouzla jsou jen kód – rozbij je (F) a pak udeř.",
         "en": "The Guardian waits in the fortress to the north. Remember: his spells are just code – break them (F) and then strike."},
    ],
    "teacher": [
        {"id": "idle", "if": "quest_done:r1_q08",
         "cs": "Panáci tu stojí pro tebe – zkoušej kouzla, jak chceš. Tady nic nestojí víc než trochu many.",
         "en": "The dummies are here for you – try any spell you like. It costs nothing but a little mana."},
    ],
}


def main() -> None:
    import region2_content, region3_content, region4_content, region5_content, region6_content, region7_content, region8_content, region9_content, region10_content, region11_content, region12_content, region13_content, region14_content, region15_content, region16_content, region17_content   # regiony M8; sdílí quest() a tr()
    regions = [(2, region2_content), (3, region3_content), (4, region4_content), (5, region5_content), (6, region6_content), (7, region7_content), (8, region8_content), (9, region9_content), (10, region10_content), (11, region11_content), (12, region12_content), (13, region13_content), (14, region14_content), (15, region15_content), (16, region16_content), (17, region17_content)]
    built = {n: mod.build(quest, tr) for n, mod in regions}
    extra_quests = [q for n, _ in regions for q in built[n]["quests"]]
    import act2_practice   # nepovinné mezikroky 2. dějství, jen C++
    practice = act2_practice.build(quest)
    for folder, content in (("quests", QUESTS + extra_quests), ("practice", practice)):
        qdir = GAME / "data" / folder
        qdir.mkdir(exist_ok=True)
        for old in qdir.glob("*.json"):
            old.unlink()
        for q in content:
            (qdir / f"{q['id']}.json").write_text(json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for q in practice:   # Kodex: „Procvičíš v“ uvede i mezikroky (jiné jazyky je vynechají, viz codex.gd)
        built[q["region"]]["quests"].append(q)
    entries = []
    for cid, title, text, example, mistake, quests in CODEX:
        entries.append({"id": cid, "title_key": tr(f"codex.{cid}.title", *title), "text_key": tr(f"codex.{cid}.text", *text),
                        "example": example, "mistake_key": tr(f"codex.{cid}.mistake", *mistake), "quests": quests})
        if cid in RW_EXISTING:
            entries[-1]["real_world"] = RW_EXISTING[cid]
    for e in EXTRA_CODEX:
        cid = e["id"]
        d = {"id": cid, "title_key": tr(f"codex.{cid}.title", *e["title"]), "text_key": tr(f"codex.{cid}.text", *e["text"]),
             "example": e["example"], "mistake_key": tr(f"codex.{cid}.mistake", *e["mistake"]),
             "quests": [q["id"] for q in QUESTS if cid in q.get("concepts", [])]}
        if e.get("real_world"):
            d["real_world"] = e["real_world"]
        if e.get("note") and e["note"][0]:
            d["note_key"] = tr(f"codex.{cid}.note", *e["note"])
        entries.append(d)
    cdir = GAME / "data" / "codex"
    bdir = GAME / "data" / "boss_spells"
    extra_entries = 0
    region_entries = {}
    by_id = {d["id"]: d for d in entries}   # záznam se stejným id jen jednou (první vyhrává), questy se připojí
    for n, mod in regions:
        region = built[n]
        entries_n = []
        for e in region["codex"]:
            cid = e["id"]
            if cid in by_id:
                by_id[cid]["quests"] += [q["id"] for q in region["quests"] if cid in q.get("concepts", []) and q["id"] not in by_id[cid]["quests"]]
                continue
            d = {"id": cid, "title_key": tr(f"codex.{cid}.title", *e["title"]), "text_key": tr(f"codex.{cid}.text", *e["text"]),
                 "example": e["example"], "mistake_key": tr(f"codex.{cid}.mistake", *e["mistake"]),
                 "quests": [q["id"] for q in region["quests"] if cid in q.get("concepts", [])]}
            if e.get("note") and e["note"][0]:
                d["note_key"] = tr(f"codex.{cid}.note", *e["note"])
            entries_n.append(d)
            by_id[cid] = d
        extra_entries += len(entries_n)
        region_entries[n] = entries_n
        (GAME / "data" / "dialogs" / f"region{n}.json").write_text(json.dumps(region["dialogs"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        for sid, spell in mod.BOSS_SPELLS.items():
            (bdir / f"{sid}.cpp").write_text(reflectable(sid, spell["cpp"], "cpp"), encoding="utf-8", newline="\n")
            (bdir / f"{sid}.json").write_text(json.dumps({**spell["json"], "reflectable": True}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for n, entries_n in region_entries.items():   # až po všech regionech – pozdější questy se připojují k dřívějším záznamům
        (cdir / f"region{n}.json").write_text(json.dumps({"entries": entries_n}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (cdir / "region1.json").write_text(json.dumps({"entries": entries}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (GAME / "data" / "dialogs" / "region1.json").write_text(json.dumps(DIALOGS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for name, prefix in (("quests.csv", ("quest.", "hint.")), ("codex.csv", ("codex.",))):
        with open(GAME / "data" / "translations" / name, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["key", "cs", "en"])
            for row in STRINGS:
                if row[0].startswith(prefix):
                    w.writerow(row)
    print(len(QUESTS) + len(extra_quests), "questů,", len(practice), "mezikroků,", len(entries) + extra_entries, "záznamů Kodexu,", len(STRINGS), "textů")


if __name__ == "__main__":
    import sys as _sys
    _sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # čeština i v konzoli Windows
    main()

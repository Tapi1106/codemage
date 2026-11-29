#!/usr/bin/env python3
"""Obsah Regionu 1 podle DESIGN_QUESTS_SPELLS.md §5: questy (JSON), Kodex, dialogy a texty (CSV cs/en).

Spuštění: python tools/data/region1_content.py  → přepíše game/data/quests/r1_*.json, data/codex/region1.json,
data/dialogs/region1.json, data/translations/quests.csv a codex.csv. Texty jsou tady, aby šly snadno upravovat.
"""
from __future__ import annotations

import csv
import json
import pathlib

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
        "requires": ["r1_q01", "r1_q02", "r1_q03", "r1_q04", "r1_q05", "r1_q06", "r1_q07", "r1_q08"],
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
    }, ("Poctivá cena", "An Honest Price"),
        ("Obchodník prodává jablka po kusech. Napiš funkci, která spočítá cenu za všechny kusy.",
         "The merchant sells apples by the piece. Write a function that computes the price of all pieces."),
        [("Kodex: Výrazy a operátory.", "Codex: Expressions and operators."),
         ("Cena = počet kusů krát cena za kus. Který operátor násobí?", "Price = number of pieces times price per piece. Which operator multiplies?"),
         ("return kusy ? zaKus;", "return kusy ? zaKus;")]),
    quest({
        "id": "r1_q03", "type": "write_function", "giver": "smith", "concepts": ["variables", "comparison", "return"],
        "signature": "int vetsi(int a, int b)", "entry": "vetsi",
        "starter_code": "int vetsi(int a, int b) {\n    // tvůj kód\n    return 0;\n}\n",
        "features_required": ["conditions"],
        "constraints": {"max_statements": 4, "max_steps": 200, "must_use": [], "forbidden": ["loops"]},
        "tests": [
            {"args": [3, 7], "expect": 7, "visible": True},
            {"args": [10, 2], "expect": 10, "visible": True},
            {"args": [-5, -9], "expect": -5, "visible": False, "category": "záporná čísla"},
            {"args": [4, 4], "expect": 4, "visible": False, "category": "stejná čísla"},
        ],
        "rewards": {"xp": 50, "gold": 20, "unlocks": ["codex:conditions", "codex:comparison"]},
        "stars": {"statements_le": 3, "no_hints": True, "first_try": True},
        "prerequisites": ["r1_q02"],
        "solution": "int vetsi(int a, int b) {\n    if (a > b) return a;\n    return b;\n}\n",
    }, ("Těžší prut", "The Heavier Bar"),
        ("Kovář váží dva pruty železa a chce vždy ten těžší. Ukáže ti první podmínku: if (a > b) return a;  Napiš funkci vetsi.",
         "The smith weighs two iron bars and always wants the heavier one. He shows you your first condition: if (a > b) return a;  Write vetsi."),
        [("Kodex: Podmínky if / else.", "Codex: Conditions if / else."),
         ("Co vrátíš, když jsou čísla stejná? A co když je b větší?", "What do you return when the numbers are equal? And when b is bigger?"),
         ("if (a > b) return a;\nreturn __;", "if (a > b) return a;\nreturn __;")]),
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
        "starter_code": "bool otevri(int hloubka) {\n    // studna se otevře jen pro hloubku 3 až 5\n    return false;\n}\n",
        "constraints": {"max_statements": 4, "max_steps": 200},
        "tests": [
            {"args": [4], "expect": True, "visible": True},
            {"args": [6], "expect": False, "visible": True},
            {"args": [3], "expect": True, "visible": False, "category": "dolní hranice"},
            {"args": [5], "expect": True, "visible": False, "category": "horní hranice"},
            {"args": [2], "expect": False, "visible": False, "category": "pod hranicí"},
            {"args": [-1], "expect": False, "visible": False, "category": "záporná hloubka"},
        ],
        "rewards": {"xp": 50, "gold": 30, "unlocks": ["codex:bool", "flag:well_open"], "items": [{"slot": "ring", "tier": "uncommon"}]},
        "stars": {"statements_le": 1, "no_hints": True, "first_try": True},
        "prerequisites": ["r1_q03"],
        "solution": "bool otevri(int hloubka) {\n    return hloubka >= 3 && hloubka <= 5;\n}\n",
    }, ("Zámek studny", "The Well Lock"),
        ("Na roubení studny jsou runy: mříž se otevře jen tehdy, když kouzlo řekne true pro hloubku 3 až 5 sáhů – jinak ne.",
         "Runes on the well say: the grate opens only if the spell says true for a depth of 3 to 5 fathoms – otherwise not."),
        [("Kodex: bool a porovnání.", "Codex: bool and comparison."),
         ("Potřebuješ dvě podmínky zároveň: hloubka aspoň 3 A nejvýš 5. Jak se v C++ píše „a zároveň“?", "You need two conditions at once: depth at least 3 AND at most 5. How do you write 'and' in C++?"),
         ("return hloubka >= 3 && hloubka __ 5;", "return hloubka >= 3 && hloubka __ 5;")]),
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
        "id": "r1_boss", "type": "boss", "giver": "elder", "main": True,
        "rewards": {"xp": 150, "gold": 60, "unlocks": ["phase:2", "codex:overflow"], "items": [{"slot": "wand", "tier": "rare"}]},
    }, ("Zkouška: Strážce Typů", "Trial: The Type Guardian"),
        ("Strážce Typů je chráněný Typovým štítem. Když na tebe sešle kouzlo, stiskni F a rozbij ho – celočíselným dělením, přetečením nebo změnou podmínky. Rozbité kouzlo ho omráčí a pak ho zraníš.",
         "The Type Guardian is protected by a Type Shield. When he casts at you, press F and break the spell – with integer division, overflow or a changed condition. A broken spell stuns him and then you can hurt him."),
        []),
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
     ["r1_q03", "r1_q06"]),
    ("conditions", ("Podmínky if / else", "Conditions if / else"),
     ("if provede příkaz jen tehdy, když platí podmínka v závorce. else se provede, když neplatí.",
      "if runs a statement only when the condition in parentheses holds. else runs when it doesn't."),
     "if (a > b) return a;\nelse return b;",
     ("Zapomenout na případ, kdy jsou čísla stejná.", "Forgetting the case when the numbers are equal."),
     ["r1_q03"]),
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
        {"id": "ready", "if": "quest_ready:r1_main",
         "cs": "Výborně! Teď jsi připraven. Strážce Typů hlídá pevnost na severu. Jeho štít neprorazíš – ale jeho kouzla jsou jen kód. Rozbij je (F) a pak udeř.",
         "en": "Excellent! Now you are ready. The Type Guardian guards the fortress to the north. You cannot pierce his shield – but his spells are just code. Break them (F) and then strike.",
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
    qdir = GAME / "data" / "quests"
    for old in qdir.glob("*.json"):
        old.unlink()
    for q in QUESTS:
        (qdir / f"{q['id']}.json").write_text(json.dumps(q, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    entries = []
    for cid, title, text, example, mistake, quests in CODEX:
        entries.append({"id": cid, "title_key": tr(f"codex.{cid}.title", *title), "text_key": tr(f"codex.{cid}.text", *text),
                        "example": example, "mistake_key": tr(f"codex.{cid}.mistake", *mistake), "quests": quests})
    cdir = GAME / "data" / "codex"
    for old in cdir.glob("*.json"):
        old.unlink()
    (cdir / "region1.json").write_text(json.dumps({"entries": entries}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (GAME / "data" / "dialogs" / "region1.json").write_text(json.dumps(DIALOGS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, prefix in (("quests.csv", ("quest.", "hint.")), ("codex.csv", ("codex.",))):
        with open(GAME / "data" / "translations" / name, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["key", "cs", "en"])
            for row in STRINGS:
                if row[0].startswith(prefix):
                    w.writerow(row)
    print(len(QUESTS), "questů,", len(entries), "záznamů Kodexu,", len(STRINGS), "textů")


if __name__ == "__main__":
    main()

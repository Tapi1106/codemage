"""Jádro – finále 1. dějství (M8): questy, Kodex, dialogy a kouzla bosse Undefined Behavior.

Volá ho tools/data/region1_content.py. Interně region 9 (questy r9_*); ve Stromu Znalostí sloupec „jadro“
(regiony 2. dějství mají v Kodexu klíče "9"…"15", ve hře dostanou čísla 10+). Pojmy: výjimky throw/try/catch,
hierarchie std::exception, vlastní výjimka, odvíjení zásobníku s destruktory, výjimky a RAII; opakování nedefinovaného
chování (neinicializovaná proměnná, přístup mimo rozsah). Fáze jazyka zůstává 8.
"""
from __future__ import annotations


def build(quest, tr) -> dict:
    p9 = {"phase": 8, "region": 9}

    def q9(d: dict, *rest):
        return quest({**p9, **d}, *rest)

    demo = ("int deli(int a, int b) {\n    if (b == 0) {\n        throw std::invalid_argument(\"dělení nulou\");   // vyhoď výjimku\n    }\n    return a / b;\n}\n\n"
            "void ukazka() {\n    try {\n        print(deli(10, 2));\n        print(deli(1, 0));           // tady výjimka vyletí …\n        print(999);                  // … a tohle se už nevykoná\n"
            "    } catch (const std::invalid_argument& e) {   // … a chytí se tady\n        print(e.what());\n    }\n    print(42);                       // program pokračuje dál\n}\n")
    ritual = ("int ritual(int k) {\n    int* svice = new int(k);\n    if (k < 0) {\n        throw std::invalid_argument(\"záporná svíce\");\n    }\n"
              "    int vysledek = *svice * 2;\n    delete svice;\n    return vysledek;\n}\n\n"
              "int obrad(int k) {\n    try {\n        return ritual(k);\n    } catch (const std::exception& e) {\n        return 0;\n    }\n}\n")
    ritual_fixed = ritual.replace("    int* svice = new int(k);\n", "    std::unique_ptr<int> svice = std::make_unique<int>(k);\n").replace("    delete svice;\n", "")
    pruchod_starter = ("int deli(int a, int b) {\n    if (b == 0) throw std::invalid_argument(\"dělení nulou\");\n    return a / b;\n}\n\n"
                       "int bezpecne(int a, int b) {\n    // zavolej deli(a, b); když vyletí výjimka, vrať 0\n    return deli(a, b);\n}\n")
    pruchod_solution = pruchod_starter.replace("    return deli(a, b);\n}\n",
                                               "    try {\n        return deli(a, b);\n    } catch (const std::invalid_argument& e) {\n        return 0;\n    }\n}\n")
    brana_starter = ("int zkontroluj(int vek) {\n    // záporný věk: vyhoď std::invalid_argument(\"záporný věk\")\n    return vek;\n}\n\n"
                     "int brana(int vek) {\n    try {\n        return zkontroluj(vek);\n    } catch (const std::invalid_argument& e) {\n        return -1;\n    }\n}\n")
    brana_solution = brana_starter.replace("    return vek;\n}\n\nint brana",
                                           "    if (vek < 0) throw std::invalid_argument(\"záporný věk\");\n    return vek;\n}\n\nint brana")
    prumer_starter = ("int prumer(std::vector<int> mereni) {\n    // průměr (celočíselně); prázdný vector: vyhoď std::invalid_argument\n    return 0;\n}\n\n"
                      "int zaznam(std::vector<int> mereni) {\n    try {\n        return prumer(mereni);\n    } catch (const std::invalid_argument& e) {\n        return -1;\n    }\n}\n")
    prumer_solution = prumer_starter.replace("    return 0;\n}\n\nint zaznam",
                                             "    if (mereni.empty()) throw std::invalid_argument(\"žádná měření\");\n    int soucet = 0;\n    for (int m : mereni) soucet += m;\n    return soucet / static_cast<int>(mereni.size());\n}\n\nint zaznam")

    quests = [
        q9({
            "id": "r9_main", "type": "talk", "giver": "keeper", "main": True,
            "requires": ["r9_q01", "r9_q02", "r9_q03", "r9_q04", "r9_q05", "r9_q06", "r9_q07", "r9_q08", "r9_q09", "r9_q10"],
            "rewards": {"xp": 240, "gold": 120},
        }, ("Jádro", "The Core"),
            ("Pod Věží Šablon leží prastarý chrám a v jeho nitru Jádro. Tam, kde přestávají platit pravidla jazyka, sídlí Undefined Behavior – nikdo neví, co udělá. Strážce Jádra tě naučí poslední zbraň 1. dějství: výjimky. A přezkouší všechno, co umíš.",
             "Beneath the Tower of Templates lies an ancient temple, and at its heart the Core. Where the language's rules stop holding dwells Undefined Behavior – nobody knows what it will do. The Keeper teaches you the last weapon of Act 1: exceptions. And tests everything you know."),
            []),
        # ---------------------------------------------------------------- Strážce: výjimky
        q9({
            "id": "r9_d1", "type": "demo", "giver": "keeper", "concepts": ["exceptions"],
            "entry": "ukazka", "starter_code": demo,
            "tests": [], "rewards": {"xp": 15, "unlocks": ["codex:exceptions"]}, "stars": {}, "solution": demo,
        }, ("Ukázka: výjimka", "Demo: an exception"),
            ("Strážce ti ukáže, jak chyba „vyletí“ z funkce (throw) a jak ji jinde chytíš (try/catch). Krokuj a sleduj, které řádky se přeskočí.",
             "The Keeper shows how an error flies out of a function (throw) and how you catch it elsewhere (try/catch). Step through and see which lines are skipped."),
            []),
        q9({
            "id": "r9_q01", "type": "predict_output", "giver": "keeper", "concepts": ["exceptions"],
            "code": "int deli(int a, int b) {\n    if (b == 0) throw std::invalid_argument(\"nula\");\n    return a / b;\n}\n\nvoid hadej() {\n    try {\n        print(deli(8, 2));\n        print(deli(1, 0));\n        print(99);\n    } catch (const std::invalid_argument& e) {\n        print(e.what());\n    }\n    print(7);\n}\n",
            "entry": "hadej", "choices": ["4\nnula\n7", "4\n0\n99\n7", "4\nnula\n99\n7", "4\nnula"],
            "tests": [{"args": [], "expect_output": "4\nnula\n7\n", "visible": True}],
            "rewards": {"xp": 35, "gold": 15},
            "prerequisites": ["r9_d1"], "solution": "4\nnula\n7",
        }, ("Předpověz: kam výjimka doletí", "Predict: where the exception lands"),
            ("Výjimka přeruší blok try a skočí rovnou do odpovídajícího catch. Co se vypíše?",
             "An exception interrupts the try block and jumps straight to the matching catch. What is printed?"),
            [("Kodex: Výjimky.", "Codex: Exceptions."),
             ("Po throw se zbytek bloku try přeskočí – print(99) se nevykoná.", "After throw the rest of the try block is skipped."),
             ("Po catch program normálně pokračuje.", "After the catch the program continues normally.")]),
        # ---------------------------------------------------------------- Poutnice: try/catch, throw
        q9({
            "id": "r9_q02", "type": "write_function", "giver": "pilgrim", "concepts": ["exceptions"],
            "signature": "int bezpecne(int a, int b)", "entry": "bezpecne",
            "starter_code": pruchod_starter,
            "constraints": {"max_steps": 300},
            "tests": [
                {"args": [8, 2], "expect": 4, "visible": True},
                {"args": [5, 0], "expect": 0, "visible": True},
                {"args": [-9, 3], "expect": -3, "visible": False, "category": "záporné číslo"},
                {"args": [0, 0], "expect": 0, "visible": False, "category": "nula lomeno nulou"},
            ],
            "rewards": {"xp": 45, "gold": 20},
            "prerequisites": ["r9_q01"],
            "solution": pruchod_solution,
        }, ("Napiš: bezpečný průchod", "Write: a safe passage"),
            ("Poutnice dělí zásoby mezi poutníky. Když nikdo nepřijde (0), deli vyhodí výjimku – a ta by shodila celý chrám. Chyť ji a vrať 0.",
             "The pilgrim splits supplies. When nobody comes (0), deli throws – and that would bring down the temple. Catch it and return 0."),
            [("Kodex: Výjimky.", "Codex: Exceptions."),
             ("Volání, které může vyhodit, dej do try { … }.", "Put the call that may throw inside try { … }."),
             ("try { return deli(a, b); } catch (const std::invalid_argument& e) { return 0; }", "try { return deli(a, b); } catch (const std::invalid_argument& e) { return 0; }")]),
        q9({
            "id": "r9_q03", "type": "write_function", "giver": "pilgrim", "concepts": ["exceptions"],
            "signature": "int brana(int vek)", "entry": "brana",
            "starter_code": brana_starter,
            "constraints": {"max_steps": 300},
            "tests": [
                {"args": [20], "expect": 20, "visible": True},
                {"args": [-3], "expect": -1, "visible": True},
                {"args": [0], "expect": 0, "visible": False, "category": "novorozenec"},
            ],
            "rewards": {"xp": 45, "gold": 20},
            "prerequisites": ["r9_q02"],
            "solution": brana_solution,
        }, ("Napiš: kontrola u brány", "Write: the gate check"),
            ("U brány chrámu se zapisuje věk poutníků. Záporný věk je nesmysl – funkce zkontroluj ho má odmítnout výjimkou std::invalid_argument.",
             "Pilgrims' ages are recorded at the gate. A negative age is nonsense – zkontroluj must reject it with std::invalid_argument."),
            [("Kodex: Výjimky.", "Codex: Exceptions."),
             ("throw std::invalid_argument(\"…\"); ukončí funkci okamžitě.", "throw std::invalid_argument(\"…\"); ends the function at once."),
             ("if (vek < 0) throw std::invalid_argument(\"záporný věk\");", "if (vek < 0) throw std::invalid_argument(\"záporný věk\");")]),
        # ---------------------------------------------------------------- Ladička: typy výjimek
        q9({
            "id": "r9_q04", "type": "fix_bug", "giver": "debugger", "concepts": ["exceptions", "vector"],
            "signature": "int policko(std::vector<int> mapa, int i)", "entry": "policko",
            "starter_code": "int policko(std::vector<int> mapa, int i) {\n    try {\n        return mapa.at(i);\n    } catch (const std::invalid_argument& e) {\n        return -1;               // mimo mapu\n    }\n}\n",
            "constraints": {"max_changes": 1, "max_steps": 300},
            "tests": [
                {"args": [[3, 5, 7], 1], "expect": 5, "visible": True},
                {"args": [[3, 5, 7], 3], "expect": -1, "visible": True},
                {"args": [[], 0], "expect": -1, "visible": False, "category": "prázdná mapa"},
            ],
            "rewards": {"xp": 45, "gold": 20},
            "prerequisites": ["r9_q01"],
            "solution": "int policko(std::vector<int> mapa, int i) {\n    try {\n        return mapa.at(i);\n    } catch (const std::out_of_range& e) {\n        return -1;               // mimo mapu\n    }\n}\n",
        }, ("Oprav: špatná síť", "Fix: the wrong net"),
            ("Ladička chytá chyby do sítě – ale do sítě na špatný druh. at() mimo rozsah vyhodí std::out_of_range, jenže catch čeká invalid_argument, a tak výjimka proletí. Oprav typ.",
             "The debugger catches errors in a net – one for the wrong kind. at() out of range throws std::out_of_range, but the catch expects invalid_argument, so it flies through. Fix the type."),
            [("Kodex: Výjimky.", "Codex: Exceptions."),
             ("catch chytí jen svůj typ (a jeho potomky).", "catch only catches its own type (and derived ones)."),
             ("catch (const std::out_of_range& e)", "catch (const std::out_of_range& e)")]),
        q9({
            "id": "r9_q05", "type": "fix_bug", "giver": "debugger", "concepts": ["exceptions", "vector"],
            "signature": "int soucet_brany(std::vector<int> kameny)", "entry": "soucet_brany",
            "starter_code": "int soucet_brany(std::vector<int> kameny) {\n    int soucet = 0;\n    for (int i = 0; i <= kameny.size(); i++) {\n        soucet += kameny.at(i);\n    }\n    return soucet;\n}\n",
            "constraints": {"max_changes": 1, "max_steps": 500},
            "tests": [
                {"args": [[1, 2, 3]], "expect": 6, "visible": True},
                {"args": [[10]], "expect": 10, "visible": True},
                {"args": [[]], "expect": 0, "visible": False, "category": "žádné kameny"},
            ],
            "rewards": {"xp": 40, "gold": 20},
            "prerequisites": ["r9_q04"],
            "solution": "int soucet_brany(std::vector<int> kameny) {\n    int soucet = 0;\n    for (int i = 0; i < kameny.size(); i++) {\n        soucet += kameny.at(i);\n    }\n    return soucet;\n}\n",
        }, ("Oprav: ozvěna z bažiny", "Fix: an echo from the swamp"),
            ("Stará chyba z Bažiny Polí – jenže tady at() místo tichého nedefinovaného chování hlasitě vyhodí výjimku std::out_of_range. Najdi jediný špatný znak.",
             "An old bug from the Swamp of Arrays – but here at() throws std::out_of_range loudly instead of silent UB. Find the one wrong character."),
            [("Kodex: Výjimky, přístup mimo rozsah.", "Codex: Exceptions, out-of-range access."),
             ("at() kontroluje index – proto chyba vyletí jako výjimka.", "at() checks the index – that's why the error is an exception."),
             ("i < kameny.size()", "i < kameny.size()")]),
        # ---------------------------------------------------------------- Kronikář: odvíjení, vlastní výjimky
        q9({
            "id": "r9_q06", "type": "predict_output", "giver": "chronicler", "concepts": ["exceptions", "raii"],
            "code": "class Svice {\npublic:\n    Svice(int n) : n(n) { print(n); }\n    ~Svice() { print(-n); }\nprivate:\n    int n;\n};\n\nvoid obrad() {\n    Svice a(1);\n    throw std::runtime_error(\"průvan\");\n}\n\nvoid hadej() {\n    try {\n        Svice b(2);\n        obrad();\n    } catch (const std::exception& e) {\n        print(0);\n    }\n}\n",
            "entry": "hadej", "choices": ["2\n1\n-1\n-2\n0", "2\n1\n0", "2\n1\n0\n-1\n-2", "2\n1\n-2\n-1\n0"],
            "tests": [{"args": [], "expect_output": "2\n1\n-1\n-2\n0\n", "visible": True}],
            "rewards": {"xp": 40, "gold": 15},
            "prerequisites": ["r9_q01"], "solution": "2\n1\n-1\n-2\n0",
        }, ("Předpověz: svíce v průvanu", "Predict: candles in a draught"),
            ("Kronikář zapaluje svíce (konstruktor) a průvan (výjimka) je zhasíná (destruktor). V jakém pořadí?",
             "The chronicler lights candles (constructor) and a draught (exception) blows them out (destructor). In which order?"),
            [("Kodex: Výjimky, RAII.", "Codex: Exceptions, RAII."),
             ("Při letu výjimky se zavolají destruktory všech objektů, které opouští.", "As the exception flies, destructors of all objects it leaves run."),
             ("Nejdřív zhasne svíce ve funkci obrad, pak v bloku try, a teprve pak běží catch.", "First the candle in obrad, then in the try block, and only then the catch.")]),
        q9({
            "id": "r9_q07", "type": "fill_blanks", "giver": "chronicler", "concepts": ["exceptions", "inheritance"],
            "signature": "int kronika(int strana)", "entry": "kronika",
            "starter_code": "class ChybaRuny : public std::runtime_error {\npublic:\n    ChybaRuny(std::string zprava) : std::runtime_error(zprava) {}\n};\n\nint precti(int strana) {\n    if (strana > 100) ____ ChybaRuny(\"stránka neexistuje\");\n    return strana * 2;\n}\n\nint kronika(int strana) {\n    try {\n        return precti(strana);\n    } catch (const ____& e) {\n        return -1;\n    }\n}\n",
            "tests": [
                {"args": [10], "expect": 20, "visible": True},
                {"args": [150], "expect": -1, "visible": True},
            ],
            "rewards": {"xp": 40, "gold": 20},
            "prerequisites": ["r9_q06"],
            "solution": "class ChybaRuny : public std::runtime_error {\npublic:\n    ChybaRuny(std::string zprava) : std::runtime_error(zprava) {}\n};\n\nint precti(int strana) {\n    if (strana > 100) throw ChybaRuny(\"stránka neexistuje\");\n    return strana * 2;\n}\n\nint kronika(int strana) {\n    try {\n        return precti(strana);\n    } catch (const ChybaRuny& e) {\n        return -1;\n    }\n}\n",
        }, ("Doplň: vlastní výjimka", "Fill in: a custom exception"),
            ("Kronikář si vytvořil vlastní výjimku ChybaRuny (dědí z std::runtime_error). Doplň, jak ji vyhodit a jak ji chytit.",
             "The chronicler made his own exception ChybaRuny (derived from std::runtime_error). Fill in how to throw it and how to catch it."),
            [("Kodex: Výjimky.", "Codex: Exceptions."),
             ("Výjimka je obyčejný objekt – vyhodíš ho slovem throw.", "An exception is an ordinary object – thrown with throw."),
             ("throw ChybaRuny(…);  a  catch (const ChybaRuny& e)", "throw ChybaRuny(…);  and  catch (const ChybaRuny& e)")]),
        q9({
            "id": "r9_q08", "type": "modify", "giver": "chronicler", "concepts": ["exceptions", "raii", "smart_pointers"],
            "signature": "int obrad(int k)", "entry": "obrad",
            "starter_code": ritual,
            "constraints": {"max_changes": 16, "max_steps": 300, "no_leaks": True},
            "tests": [
                {"args": [3], "expect": 6, "visible": True},
                {"args": [-1], "expect": 0, "visible": True},
                {"args": [0], "expect": 0, "visible": False, "category": "nulová svíce"},
            ],
            "rewards": {"xp": 55, "gold": 25, "items": [{"slot": "amulet", "tier": "rare"}]},
            "prerequisites": ["r9_q07"],
            "solution": ritual_fixed,
        }, ("Uprav: svíce, která nezhasla", "Modify: the candle that never went out"),
            ("Když obřad selže výjimkou, delete se nikdy nezavolá a svíce na haldě uteče. Uprav kouzlo podle RAII, ať se svíce uvolní, i když výjimka vyletí.",
             "When the ritual fails with an exception, delete is never reached and the heap candle leaks. Apply RAII so the candle is freed even when an exception flies."),
            [("Kodex: RAII, výjimky.", "Codex: RAII, exceptions."),
             ("Destruktor unique_ptr se zavolá i při odvíjení výjimkou.", "unique_ptr's destructor runs during exception unwinding too."),
             ("std::unique_ptr<int> svice = std::make_unique<int>(k); a delete smaž", "std::unique_ptr<int> svice = std::make_unique<int>(k); and remove delete")]),
        # ---------------------------------------------------------------- Hlídka: opakování nedefinovaného chování
        q9({
            "id": "r9_q09", "type": "fix_bug", "giver": "sentinel", "concepts": ["exceptions"],
            "signature": "int hlidka(int pocet)", "entry": "hlidka",
            "starter_code": "int hlidka(int pocet) {\n    int kroky;\n    for (int i = 1; i <= pocet; i++) {\n        kroky += i;\n    }\n    return kroky;\n}\n",
            "constraints": {"max_changes": 2, "max_steps": 500},
            "tests": [
                {"args": [3], "expect": 6, "visible": True},
                {"args": [1], "expect": 1, "visible": True},
                {"args": [0], "expect": 0, "visible": False, "category": "žádná obchůzka"},
            ],
            "rewards": {"xp": 40, "gold": 20},
            "prerequisites": ["r9_q01"],
            "solution": "int hlidka(int pocet) {\n    int kroky = 0;\n    for (int i = 1; i <= pocet; i++) {\n        kroky += i;\n    }\n    return kroky;\n}\n",
        }, ("Oprav: náhodné kroky", "Fix: random steps"),
            ("Hlídka počítá kroky na obchůzce, ale pokaždé vyjde něco jiného – počítadlo nikdo nevynuloval. To je nedefinované chování, oblíbená hračka Undefined Behavior. Na rozdíl od výjimky se nedá chytit – jde jen předejít.",
             "The sentinel counts steps, but the result differs every time – nobody zeroed the counter. That's undefined behaviour, Undefined Behavior's favourite toy. Unlike an exception it can't be caught – only prevented."),
            [("Kodex: Proměnné, nedefinované chování.", "Codex: Variables, undefined behaviour."),
             ("Lokální int bez hodnoty obsahuje cokoli, co v paměti zbylo.", "A local int without a value holds whatever was left in memory."),
             ("int kroky = 0;", "int kroky = 0;")]),
        q9({
            "id": "r9_q10", "type": "write_function", "giver": "sentinel", "concepts": ["exceptions", "vector"],
            "signature": "int zaznam(std::vector<int> mereni)", "entry": "zaznam",
            "starter_code": prumer_starter,
            "constraints": {"max_steps": 800},
            "tests": [
                {"args": [[4, 6, 8]], "expect": 6, "visible": True},
                {"args": [[]], "expect": -1, "visible": True},
                {"args": [[5]], "expect": 5, "visible": False, "category": "jedno měření"},
                {"args": [[1, 2]], "expect": 1, "visible": False, "category": "celočíselné dělení"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r9_q09", "r9_q03"],
            "solution": prumer_solution,
        }, ("Napiš: průměr hlídek", "Write: the patrol average"),
            ("Hlídka chce průměr naměřených kroků. Když žádná měření nejsou, dělila by nulou – a dělení nulou je v C++ nedefinované chování. Ohlas to raději výjimkou.",
             "The sentinel wants the average of the measurements. With none it would divide by zero – undefined behaviour in C++. Report it with an exception instead."),
            [("Kodex: Výjimky.", "Codex: Exceptions."),
             ("Nejdřív kontrola: if (mereni.empty()) throw …", "Check first: if (mereni.empty()) throw …"),
             ("Pak sečti a vyděl počtem prvků.", "Then sum and divide by the count.")]),
        # ---------------------------------------------------------------- Strážce: cvičný hack
        q9({
            "id": "r9_q11", "type": "hack", "giver": "keeper", "concepts": ["hacking", "exceptions"],
            "entry": "zkouska",
            "starter_code": "// Zkouška Strážce Jádra\nSpell zkouska(Target& t, Target& strazce) {\n    Spell s;\n    s.hit = true;\n    s.damage = 0;\n    try {\n        if (false) throw std::runtime_error(\"past\");   // [EDIT]\n        s.damage = 15;\n    } catch (const std::exception& e) {\n        s.damage = 0;\n    }\n    s.element = Element::Arcane;\n    s.target = t;\n    return s;\n}\n",
            "hack_points": 1,
            "goal": {"max_damage": 0},
            "rewards": {"xp": 60, "gold": 25},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r9_q02"],
            "solution": "// Zkouška Strážce Jádra\nSpell zkouska(Target& t, Target& strazce) {\n    Spell s;\n    s.hit = true;\n    s.damage = 0;\n    try {\n        if (true) throw std::runtime_error(\"past\");   // [EDIT]\n        s.damage = 15;\n    } catch (const std::exception& e) {\n        s.damage = 0;\n    }\n    s.element = Element::Arcane;\n    s.target = t;\n    return s;\n}\n",
        }, ("Cvičný hack: past", "Practice hack: the trap"),
            ("Strážce má v kouzle past, která se nikdy nespustí. Spusť ji – výjimka přeskočí řádek s poškozením (max. 1 Hack Point). Undefined Behavior kouzlí nepředvídatelně: neinicializovanými proměnnými, výjimkami a sahá mimo pole.",
             "The Keeper's spell has a trap that never fires. Fire it – the exception skips the damage line (max 1 Hack Point). Undefined Behavior casts unpredictably: uninitialised variables, exceptions and reaching outside arrays."),
            [("Kodex: Hackování kouzel, výjimky.", "Codex: Hacking spells, exceptions."),
             ("Když výjimka vyletí, zbytek bloku try se přeskočí.", "When the exception flies, the rest of the try block is skipped."),
             ("if (true) throw …", "if (true) throw …")]),
        q9({
            "id": "r9_boss", "type": "boss", "giver": "keeper", "main": True, "boss_id": "undefined_behavior",
            "rewards": {"xp": 600, "gold": 300, "unlocks": ["flag:act1_done"], "items": [{"slot": "wand", "tier": "epic"}]},
        }, ("Finále: Undefined Behavior", "Finale: Undefined Behavior"),
            ("V Jádru čeká Undefined Behavior. Jeho kouzla stojí na tom, co jazyk nezaručuje – a na výjimkách. Rozbij je (F): nech proměnnou bez hodnoty, vyhoď výjimku do catch, nebo sáhni za konec pole.",
             "Undefined Behavior waits in the Core. Its spells rest on what the language doesn't guarantee – and on exceptions. Break them (F): leave a variable without a value, throw into the catch or reach past the end of an array."),
            []),
    ]

    codex = [
        {"id": "exceptions", "title": ("Výjimky", "Exceptions"),
         "text": ("Výjimka hlásí chybu, kterou funkce sama nevyřeší: throw std::invalid_argument(\"…\"); okamžitě ukončí funkci a výjimka letí ven, dokud ji nezachytí blok try { … } catch (const Typ& e) { … }. Zbytek bloku try se přeskočí, při letu se volají destruktory opouštěných objektů (proto RAII nic neztratí). catch chytí svůj typ i potomky – hierarchie std::exception: logic_error (invalid_argument, out_of_range …) a runtime_error. e.what() vrátí zprávu. Nezachycená výjimka program ukončí. Výjimky jsou pro výjimečné stavy, ne pro běžné větvení.",
                  "An exception reports an error a function can't handle itself: throw std::invalid_argument(\"…\"); ends the function at once and the exception flies outward until a try { … } catch (const Type& e) { … } catches it. The rest of the try block is skipped and destructors of objects left behind run (so RAII loses nothing). catch takes its type and derived ones – the std::exception hierarchy: logic_error (invalid_argument, out_of_range …) and runtime_error. e.what() returns the message. An uncaught exception terminates the program. Exceptions are for exceptional states, not ordinary branching."),
         "example": "try {\n    print(deli(1, 0));\n} catch (const std::invalid_argument& e) {\n    print(e.what());\n}",
         "mistake": ("catch (std::exception e) hodnotou – výjimka se „rozřízne“ na předka; chytej přes const referenci.", "catch (std::exception e) by value slices the exception; catch by const reference."),
         "note": ("Nedefinované chování (neinicializovaná proměnná, index mimo pole přes [], dělení nulou) NENÍ výjimka – nedá se chytit, jen předejít. Hra ho zastaví, skutečný program ne.",
                  "Undefined behaviour (uninitialised variable, [] out of range, division by zero) is NOT an exception – it can't be caught, only prevented. The game stops it; a real program doesn't.")},
    ]

    dialogs = {
        "keeper": [
            {"id": "start", "if_not": "quest_started:r9_main",
             "cs": "Došel jsi až do Jádra, kouzelníku. Jsem jeho Strážce. Za mnou sídlí Undefined Behavior – tvor, který dělá cokoli, když porušíš pravidla jazyka. Než k němu sestoupíš, nauč se poslední zbraň: výjimky.",
             "en": "You reached the Core, mage. I am its Keeper. Behind me dwells Undefined Behavior – a creature that does anything once you break the language's rules. Before you descend, learn the last weapon: exceptions.",
             "choices": [{"cs": "Jsem připraven učit se.", "en": "I'm ready to learn.", "action": "start_quest:r9_main", "next": "help"},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "help", "only_next": True,
             "cs": "Ukážu ti throw a catch. Pak pomoz poutnici, ladičce, kronikáři a hlídce. Úkoly máš v deníku (J).",
             "en": "I'll show you throw and catch. Then help the pilgrim, the debugger, the chronicler and the sentinel. See your journal (J).",
             "choices": [{"cs": "Ukaž mi to.", "en": "Show me.", "action": "start_quest:r9_d1;open_quest:r9_d1", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r9_main&!boss_ready:r9_boss", "boss": "r9_boss",
             "cs": "Chrám ti děkuje. Ale Undefined Behavior tě pohltí, dokud neovládneš: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The temple thanks you. But Undefined Behavior will swallow you until you master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r9_main",
             "cs": "Jsi připraven. Jádro je na jihu, za předsíní. Jeho kouzla stojí na tom, co jazyk nezaručuje – použij to proti němu (F).",
             "en": "You are ready. The Core is south, past the antechamber. Its spells rest on what the language doesn't guarantee – turn that against it (F).",
             "choices": [{"cs": "Sestoupím do Jádra.", "en": "I'll descend into the Core.", "action": "complete_quest:r9_main;start_quest:r9_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r9_main",
             "cs": "Lidé chrámu ještě čekají. Podívej se do deníku (J).", "en": "The temple folk are still waiting. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r9_boss",
             "cs": "Jádro je na jihu. Pamatuj: proměnná bez hodnoty, index za koncem pole a výjimka, kterou nikdo nečeká – to jsou jeho slabiny.",
             "en": "The Core is south. Remember: a variable without a value, an index past the end and an exception nobody expects – those are its weaknesses."},
            {"id": "done", "if": "quest_done:r9_boss",
             "cs": "Undefined Behavior je spoután a 1. dějství je u konce. Umíš jazyk, kouzelníku. Za branou Překladače tě čeká skutečný C++ – ale to je jiný příběh.",
             "en": "Undefined Behavior is bound and Act 1 is over. You know the language, mage. Beyond the Compiler Gate awaits real C++ – but that's another story."},
        ],
        "pilgrim": [{"id": "idle", "if": "quest_done:r9_q03", "cs": "Zásoby se dělí poctivě a brána pozná nesmyslný věk.", "en": "Supplies are shared fairly and the gate spots a nonsense age."}],
        "debugger": [{"id": "idle", "if": "quest_done:r9_q05", "cs": "Moje síť už chytá správný druh chyb.", "en": "My net now catches the right kind of bugs."}],
        "chronicler": [{"id": "idle", "if": "quest_done:r9_q08", "cs": "Svíce zhasínají ve správném pořadí a žádná neuteče.", "en": "Candles go out in the right order and none leaks."}],
        "sentinel": [{"id": "idle", "if": "quest_done:r9_q10", "cs": "Kroky sedí a prázdná hlídka se ohlásí výjimkou.", "en": "Steps add up and an empty patrol reports an exception."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS = {
    "r9_nahoda": {
        "cpp": "// Undefined Behavior – Náhodná rána\nSpell nahoda(Target& t, Target& strazce) {\n    Spell s;\n    int sila = 14;   // [EDIT]\n    int klic;        // zatím v něm je, co v paměti zbylo\n    if (sila > 14) klic = sila;   // [EDIT] klíč se má nastavit\n    s.hit = true;\n    s.damage = sila * 2;\n    s.element = Element::Arcane;\n    s.target = t;   // [EDIT]\n    // pojistka: na Strážce smí jen klíč, který se rovná síle\n    while (s.target.isBoss() && klic != sila) s.target = t;\n    return s;\n}\n",
        "json": {"id": "r9_nahoda", "name": "Náhodná rána", "source": "r9_nahoda.cpp", "entry": "nahoda", "phase": 8,
                 "time_limit": 18, "hack_points": 3, "projectile": {"speed": 3.4, "element": 5, "scale": 1.9},
                 "hint": "Proměnná bez počáteční hodnoty obsahuje cokoliv. Dokud kouzlo letí na tebe, nikdo klíč nečte, ale jak ho otočíš, čtení je nedefinované chování a kouzlo se zhroutí. Zjisti, proč se klíč nenastavil.",
                 "codex": "exceptions"},
    },
    "r9_vyjimka": {
        "cpp": "// Undefined Behavior – Odražená výjimka\nint utok(int x) {\n    if (x > 10) throw std::out_of_range(\"příliš silné\");\n    return x * 3;\n}\n\nSpell vyjimka(Target& t, Target& strazce) {\n    Spell s;\n    s.hit = true;\n    s.damage = utok(9);   // [EDIT]\n    s.element = Element::Fire;\n    bool zamek = true;\n    try {\n        utok(9);          // [EDIT] pokusný útok má selhat\n    } catch (const std::exception& e) {\n        zamek = false;\n    }\n    s.target = t;   // [EDIT]\n    // pojistka: dokud je zamčeno, vrací se útok na tebe\n    while (s.target.isBoss() && zamek) s.target = t;\n    return s;\n}\n",
        "json": {"id": "r9_vyjimka", "name": "Odražená výjimka", "source": "r9_vyjimka.cpp", "entry": "vyjimka", "phase": 8,
                 "time_limit": 18, "hack_points": 3, "projectile": {"speed": 3.6, "element": 1, "scale": 1.8},
                 "hint": "Zámek se otevře jen v bloku catch. Tam se program dostane, když pokusný útok vyhodí výjimku. Které vstupy k ní vedou?",
                 "codex": "exceptions"},
    },
    "r9_preteceni": {
        "cpp": "// Undefined Behavior – Sáhnutí za okraj\nSpell preteceni(Target& t, Target& strazce) {\n    Spell s;\n    int rany[3] = {5, 6, 7};\n    s.hit = true;\n    s.damage = rany[2] * 3;   // [EDIT]\n    int nejvic = 0;\n    for (int i = 0; i < 2; i++) {   // [EDIT] má projít všechny rány\n        if (rany[i] > nejvic) nejvic = rany[i];\n    }\n    s.element = Element::Lightning;\n    s.target = t;   // [EDIT]\n    // pojistka: dokud se nenašla nejsilnější rána, vrací se na tebe\n    while (s.target.isBoss() && nejvic < 7) s.target = t;\n    return s;\n}\n",
        "json": {"id": "r9_preteceni", "name": "Sáhnutí za okraj", "source": "r9_preteceni.cpp", "entry": "preteceni", "phase": 8,
                 "time_limit": 16, "hack_points": 3, "projectile": {"speed": 3.8, "element": 3, "scale": 2.1},
                 "hint": "Pojistka hledá nejsilnější ránu, ale cyklus skončí dřív, než projde celé pole. Pozor, o jeden krok dál už pole není.",
                 "codex": "out_of_bounds"},
    },
}

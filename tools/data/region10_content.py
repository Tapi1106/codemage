"""2. dějství, Brána Překladače (M10): questy, Kodex a dialogy. Ve Stromu Znalostí sloupec "9", ve hře region 10.

Volá ho tools/data/region1_content.py. Všechny questy jsou typu „native“: skutečný kompilátor hráče (CompilerBackend),
testy stdin → stdout + návratový kód. Pojmy: main a #include, std::cout/std::cin, getline, čtení do konce vstupu,
překlad a spuštění, chyby kompilátoru vs. linkeru, návratový kód a std::cerr. DESIGN_ONBOARDING §14.3.
Zkouškou regionu je program, který načte vstup a spočítá výsledek (quest r10_boss, bez arény).
"""
from __future__ import annotations

MARK = "// ===== soubor: %s ====="


def files(**named: str) -> str:
    """Projekt z více souborů jako jeden text (stejný formát jako CompilerBackend.join_files)."""
    out = []
    for name, body in named.items():
        out.append((MARK % name.replace("_h", ".h").replace("_cpp", ".cpp")) + "\n" + body + ("" if body.endswith("\n") else "\n"))
    return "".join(out)


def build(quest, tr) -> dict:
    p10 = {"phase": 8, "region": 10, "type": "native"}

    def q10(d: dict, *rest):
        return quest({**p10, **d}, *rest)

    hello = "#include <iostream>\n\nint main() {\n    std::cout << \"Ahoj, světe!\\n\";\n    return 0;\n}\n"
    sila_h = "#pragma once\n\nint sila(int uroven);\n"
    sila_bad = "#include \"kouzla.h\"\n\nint sila(double uroven) {\n    return static_cast<int>(uroven * 3);\n}\n"
    sila_ok = "#include \"kouzla.h\"\n\nint sila(int uroven) {\n    return uroven * 3;\n}\n"
    sila_main = "#include <iostream>\n#include \"kouzla.h\"\n\nint main() {\n    int u;\n    std::cin >> u;\n    std::cout << sila(u) << \"\\n\";\n}\n"

    quests = [
        q10({
            "id": "r10_main", "type": "talk", "giver": "gatekeeper", "main": True,
            "requires": ["r10_kovarna", "r10_q01", "r10_q02", "r10_q03", "r10_q04", "r10_q05", "r10_q06", "r10_q07", "r10_q08"],
            "rewards": {"xp": 260, "gold": 120},
        }, ("Brána Překladače", "The Compiler Gate"),
            ("Za Jádrem stojí Brána Překladače. Za ní už kouzla nepočítá herní svět, ale skutečný kompilátor ve tvém počítači – a skutečné programy čtou vstup a píšou výstup. Strážkyně Brány tě pustí dál, až to zvládneš.",
             "Beyond the Core stands the Compiler Gate. Past it spells are no longer computed by the game world but by a real compiler on your computer – and real programs read input and write output. The Gatekeeper lets you through once you can do it."),
            []),
        # ---------------------------------------------------------------- Kovárna Překladače
        q10({
            "id": "r10_kovarna", "giver": "forgemaster", "concepts": ["compiler"], "starter_passes": True,
            "starter_code": hello,
            "tests": [{"input": "", "expect_output": "Ahoj, světe!\n", "visible": True}],
            "rewards": {"xp": 60, "gold": 30, "unlocks": ["codex:compiler"]},
            "solution": hello,
        }, ("Kovárna Překladače", "The Compiler Forge"),
            ("Kovář Překladače ti ukáže, kde se kouzla mění ve stroje: nainstaluj si kompilátor C++. Linux: g++ z balíčkovače (např. sudo apt install g++, sudo pacman -S gcc, sudo dnf install gcc-c++). Windows: MinGW-w64 jedním příkazem winget install BrechtSanders.WinLibs.POSIX.UCRT (nebo Visual Studio s C++). Pak hru restartuj a spusť testy – program je hotový, ověřuješ jen, že kompilátor funguje. Hra spouští jen kód, který napíšeš sám, ve tvém počítači a s časovým limitem.",
             "The Forgemaster shows where spells become machines: install a C++ compiler. Linux: g++ from your package manager (e.g. sudo apt install g++, sudo pacman -S gcc, sudo dnf install gcc-c++). Windows: MinGW-w64 with one command, winget install BrechtSanders.WinLibs.POSIX.UCRT (or Visual Studio with C++). Then restart the game and run the tests – the program is ready, you only check the compiler works. The game only runs code you write yourself, on your computer, with a time limit."),
            [("Kodex: Překlad a spuštění.", "Codex: Compiling and running."),
             ("Když hra hlásí, že chybí kompilátor, napíše ti i příkaz k instalaci pro tvůj systém.", "If the game reports a missing compiler, it also shows the install command for your system."),
             ("Po instalaci hru zavři a znovu otevři – kompilátor se hledá při spuštění.", "After installing, close and reopen the game – the compiler is detected at startup.")]),
        q10({
            "id": "r10_q01", "giver": "forgemaster", "concepts": ["compiler", "main_cout"],
            "starter_code": "#include <iostream>\n\nint main() {\n    // vypiš tři runy, každou na vlastní řádek: OHEN, LED, BLESK\n    return 0;\n}\n",
            "tests": [{"input": "", "expect_output": "OHEN\nLED\nBLESK\n", "visible": True}],
            "rewards": {"xp": 40, "gold": 20},
            "prerequisites": ["r10_kovarna"],
            "solution": "#include <iostream>\n\nint main() {\n    std::cout << \"OHEN\\n\";\n    std::cout << \"LED\\n\";\n    std::cout << \"BLESK\\n\";\n    return 0;\n}\n",
        }, ("Napiš: první skutečný program", "Write: your first real program"),
            ("V 1. dějství kouzla vypisovala přes print(). Skutečný program má funkci main a píše na standardní výstup přes std::cout. Vypiš tři runy, každou na vlastní řádek.",
             "In Act 1 spells printed with print(). A real program has main and writes to standard output with std::cout. Print three runes, each on its own line."),
            [("Kodex: Překlad a spuštění.", "Codex: Compiling and running."),
             ("std::cout << \"text\"; vypíše text, \"\\n\" je konec řádku.", "std::cout << \"text\"; prints text, \"\\n\" ends the line."),
             ("Potřebuješ tři výpisy. Mění se jen text v uvozovkách, na konci každého hlídej \\n.", "You need three outputs. Only the text in quotes changes; mind the \\n at the end of each.")]),
        # ---------------------------------------------------------------- Tlumočnice: std::cin
        q10({
            "id": "r10_q02", "giver": "translator", "concepts": ["cin", "main_cout"],
            "starter_code": "#include <iostream>\n\nint main() {\n    // načti dvě celá čísla a vypiš na jeden řádek jejich součet a součin oddělené mezerou\n    return 0;\n}\n",
            "tests": [
                {"input": "3 4\n", "expect_output": "7 12\n", "visible": True},
                {"input": "10\n-2\n", "expect_output": "8 -20\n", "visible": True},
                {"input": "0 0\n", "expect_output": "0 0\n", "visible": False, "category": "nuly"},
            ],
            "rewards": {"xp": 45, "gold": 20, "unlocks": ["codex:cin"]},
            "prerequisites": ["r10_q01"],
            "solution": "#include <iostream>\n\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    std::cout << a + b << \" \" << a * b << \"\\n\";\n    return 0;\n}\n",
        }, ("Napiš: tlumočení čísel", "Write: translating numbers"),
            ("Tlumočnice dostává zprávy na standardním vstupu. Načti dvě čísla přes std::cin a vypiš jejich součet a součin. Je jedno, jestli jsou na jednom řádku, nebo na dvou – >> přeskočí mezery i konce řádků.",
             "The translator receives messages on standard input. Read two numbers with std::cin and print their sum and product. One line or two doesn't matter – >> skips spaces and newlines."),
            [("Kodex: std::cin – vstup.", "Codex: std::cin – input."),
             ("Nejdřív vytvoř proměnné, teprve pak do nich čti. Čtení jde řetězit: std::cin >> prvni >> druhe;", "Create the variables first, then read into them. Reading can be chained: std::cin >> first >> second;"),
             ("Výpis se řetězí stejně, jen šipkami na druhou stranu: std::cout << ____ << \" \" << ____ << \"\\n\";", "Output chains the same way with arrows pointing the other way: std::cout << ____ << \" \" << ____ << \"\\n\";")]),
        q10({
            "id": "r10_q03", "giver": "translator", "concepts": ["cin", "string"],
            "starter_code": "#include <iostream>\n#include <string>\n\nint main() {\n    // 1. řádek: celé jméno (může mít mezery), 2. řádek: věk\n    // vypiš: Vítej, <jméno>! Za rok ti bude <věk + 1>.\n    return 0;\n}\n",
            "tests": [
                {"input": "Ada Lovelace\n36\n", "expect_output": "Vítej, Ada Lovelace! Za rok ti bude 37.\n", "visible": True},
                {"input": "Linus\n20\n", "expect_output": "Vítej, Linus! Za rok ti bude 21.\n", "visible": True},
                {"input": "Bjarne Stroustrup ml.\n0\n", "expect_output": "Vítej, Bjarne Stroustrup ml.! Za rok ti bude 1.\n", "visible": False, "category": "tři slova"},
            ],
            "rewards": {"xp": 50, "gold": 25},
            "prerequisites": ["r10_q02"],
            "solution": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string jmeno;\n    std::getline(std::cin, jmeno);\n    int vek;\n    std::cin >> vek;\n    std::cout << \"Vítej, \" << jmeno << \"! Za rok ti bude \" << vek + 1 << \".\\n\";\n    return 0;\n}\n",
        }, ("Napiš: jméno s mezerami", "Write: a name with spaces"),
            ("Poutníci u brány mají jména s mezerami. std::cin >> jmeno přečte jen první slovo – celý řádek načte std::getline(std::cin, jmeno).",
             "Travellers at the gate have names with spaces. std::cin >> jmeno reads only the first word – std::getline(std::cin, jmeno) reads the whole line."),
            [("Kodex: std::cin – vstup.", "Codex: std::cin – input."),
             ("Rozhodni, co je celý řádek a co jediné slovo nebo číslo. Podle toho vyber způsob čtení.", "Decide what is a whole line and what is a single word or number. Pick the way of reading accordingly."),
             ("Pořadí: std::getline(std::cin, ____); a věk pak klidně přes >>.", "In this order: std::getline(std::cin, ____); and then read the age with >>.")]),
        q10({
            "id": "r10_q04", "giver": "translator", "concepts": ["cin", "loops"],
            "starter_code": "#include <iostream>\n\nint main() {\n    // čti čísla až do konce vstupu; vypiš jejich počet a součet: \"pocet soucet\"\n    return 0;\n}\n",
            "tests": [
                {"input": "1 2 3 4\n", "expect_output": "4 10\n", "visible": True},
                {"input": "5\n6\n7\n", "expect_output": "3 18\n", "visible": True},
                {"input": "", "expect_output": "0 0\n", "visible": False, "category": "prázdný vstup"},
            ],
            "rewards": {"xp": 50, "gold": 25},
            "prerequisites": ["r10_q02"],
            "solution": "#include <iostream>\n\nint main() {\n    int x, pocet = 0, soucet = 0;\n    while (std::cin >> x) {\n        pocet++;\n        soucet += x;\n    }\n    std::cout << pocet << \" \" << soucet << \"\\n\";\n    return 0;\n}\n",
        }, ("Napiš: až do konce svitku", "Write: to the end of the scroll"),
            ("Kolik čísel přijde, se předem neví. while (std::cin >> x) čte, dokud vstup nedojde – výraz je nepravdivý, když už číslo přečíst nejde.",
             "Nobody knows in advance how many numbers come. while (std::cin >> x) reads until input runs out – the expression is false once no number can be read."),
            [("Kodex: std::cin – vstup.", "Codex: std::cin – input."),
             ("Podmínkou cyklu je samo čtení. Uvnitř už jen zpracuj číslo, které se právě přečetlo.", "The reading itself is the loop's condition. Inside, just process the number that was read."),
             ("Počítadlo i součet inicializuj na 0 – prázdný vstup je taky vstup.", "Initialise the counter and the sum to 0 – empty input is input too.")]),
        # ---------------------------------------------------------------- Spojovač: chyby kompilátoru a linkeru
        q10({
            "id": "r10_q05", "giver": "linker", "concepts": ["compiler_errors"],
            "starter_code": "#include <iostream>\n\nint main() {\n    string runa = \"ohen\";\n    std::cout << runa.size() << \"\\n\"\n    return 0;\n}\n",
            "tests": [{"input": "", "expect_output": "4\n", "visible": True}],
            "rewards": {"xp": 45, "gold": 20, "unlocks": ["codex:compiler_errors"]},
            "prerequisites": ["r10_q01"],
            "solution": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string runa = \"ohen\";\n    std::cout << runa.size() << \"\\n\";\n    return 0;\n}\n",
        }, ("Oprav: hlášky kompilátoru", "Fix: compiler messages"),
            ("Spojovač ti podá program se dvěma chybami. Spusť testy a přečti si, co hlásí kompilátor – originál i vysvětlení. Oprav první chybu, spusť znovu, pak druhou. Zbytek hlášek bývá jen následek první.",
             "The Linker hands you a program with two errors. Run the tests and read what the compiler says – the original and the explanation. Fix the first error, run again, then the second. Later messages are often just follow-ups of the first."),
            [("Kodex: Chyby kompilátoru vs. linkeru.", "Codex: Compiler vs linker errors."),
             ("string patří do std – a potřebuje #include <string>.", "string lives in std – and needs #include <string>."),
             ("Chybějící středník kompilátor hlásí až na dalším řádku.", "The compiler reports a missing semicolon on the next line.")]),
        q10({
            "id": "r10_q06", "giver": "linker", "concepts": ["compiler_errors"],
            "starter_code": files(main_cpp=sila_main, kouzla_h=sila_h, kouzla_cpp=sila_bad),
            "tests": [
                {"input": "4\n", "expect_output": "12\n", "visible": True},
                {"input": "0\n", "expect_output": "0\n", "visible": False, "category": "nula"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r10_q05"],
            "solution": files(main_cpp=sila_main, kouzla_h=sila_h, kouzla_cpp=sila_ok),
        }, ("Oprav: chyba linkeru", "Fix: a linker error"),
            ("Tři soubory: main.cpp, kouzla.h a kouzla.cpp. Kompilátor je s každým souborem spokojený – a přesto program nevznikne. Linker hlásí undefined reference: deklarace v hlavičce a definice v kouzla.cpp nesedí. Přepínej soubory záložkami nad editorem. Hlavička (.h) obsahuje jen podpisy funkcí, těla jsou v souboru .cpp. Řádek #include \"kouzla.h\" ty podpisy vloží na začátek jiného souboru a #pragma once hlídá, aby se to stalo jen jednou. Víc se dozvíš ve Městě Hlaviček.",
             "Three files: main.cpp, kouzla.h and kouzla.cpp. The compiler is happy with each – and still no program. The linker reports an undefined reference: the declaration in the header and the definition in kouzla.cpp don't match. Switch files with the tabs above the editor. A header (.h) holds only function signatures, the bodies are in a .cpp file. The line #include \"kouzla.h\" pastes those signatures into another file, and #pragma once makes sure it happens only once. You'll learn more in the City of Headers."),
            [("Kodex: Chyby kompilátoru vs. linkeru.", "Codex: Compiler vs linker errors."),
             ("sila(int) a sila(double) jsou pro C++ dvě různé funkce (přetížení).", "sila(int) and sila(double) are two different functions in C++ (overloads)."),
             ("Porovnej typ v závorkách v kouzla.h a v kouzla.cpp. Změň ten, který neplní slib z hlavičky.", "Compare the type in the parentheses in kouzla.h and kouzla.cpp. Change the one that breaks the header's promise.")]),
        # ---------------------------------------------------------------- Kurýr: kouzla z grimoáru, návratový kód
        q10({
            "id": "r10_q07", "giver": "courier", "concepts": ["compiler", "functions"],
            "starter_code": "#include <iostream>\n\n// Kouzlo z grimoáru 1. dějství – tady je to obyčejná funkce C++.\nint ohnivaKoule(int uroven) {\n    int poskozeni = 10;\n    for (int i = 1; i < uroven; i++) {\n        poskozeni += poskozeni / 2;\n    }\n    return poskozeni;\n}\n\nint main() {\n    // načti počet úrovní N a pak vypiš poškození pro úrovně 1 až N, každé na řádek\n    return 0;\n}\n",
            "tests": [
                {"input": "3\n", "expect_output": "10\n15\n22\n", "visible": True},
                {"input": "1\n", "expect_output": "10\n", "visible": True},
                {"input": "5\n", "expect_output": "10\n15\n22\n33\n49\n", "visible": False, "category": "pět úrovní"},
            ],
            "rewards": {"xp": 55, "gold": 25, "items": [{"slot": "ring", "tier": "rare"}]},
            "prerequisites": ["r10_q04"],
            "solution": "#include <iostream>\n\n// Kouzlo z grimoáru 1. dějství – tady je to obyčejná funkce C++.\nint ohnivaKoule(int uroven) {\n    int poskozeni = 10;\n    for (int i = 1; i < uroven; i++) {\n        poskozeni += poskozeni / 2;\n    }\n    return poskozeni;\n}\n\nint main() {\n    int n;\n    std::cin >> n;\n    for (int u = 1; u <= n; u++) {\n        std::cout << ohnivaKoule(u) << \"\\n\";\n    }\n    return 0;\n}\n",
        }, ("Napiš: kouzlo z grimoáru", "Write: a spell from the grimoire"),
            ("Kurýr nese tvé kouzlo z grimoáru (Export grimoáru ho umí uložit jako .cpp). Ve skutečném programu je to obyčejná funkce – chybí jen main, který načte vstup a kouzlo zavolá.",
             "The courier carries your spell from the grimoire (Grimoire export can save it as .cpp). In a real program it's an ordinary function – only main is missing, to read input and call it."),
            [("Kodex: Překlad a spuštění.", "Codex: Compiling and running."),
             ("Co se má opakovat a kolikrát? Úrovně jdou od 1 do n včetně.", "What should repeat, and how many times? Levels go from 1 to n inclusive."),
             ("V cyklu zavolej hotové kouzlo s číslem úrovně a výsledek vypiš: std::cout << ____(____) << \"\\n\";", "In the loop call the finished spell with the level and print the result: std::cout << ____(____) << \"\\n\";")]),
        q10({
            "id": "r10_q08", "giver": "courier", "concepts": ["compiler", "cin"],
            "starter_code": "#include <iostream>\n\nint main() {\n    int zasilky;\n    std::cin >> zasilky;\n    // záporný počet: vypiš chybu na std::cerr a vrať 1\n    // jinak vypiš na std::cout: Doručeno: <počet>\n    return 0;\n}\n",
            "tests": [
                {"input": "3\n", "expect_output": "Doručeno: 3\n", "visible": True},
                {"input": "-1\n", "expect_output": "", "expect_exit": 1, "visible": True},
                {"input": "0\n", "expect_output": "Doručeno: 0\n", "visible": False, "category": "nula zásilek"},
            ],
            "rewards": {"xp": 50, "gold": 25},
            "prerequisites": ["r10_q07"],
            "solution": "#include <iostream>\n\nint main() {\n    int zasilky;\n    std::cin >> zasilky;\n    if (zasilky < 0) {\n        std::cerr << \"Chyba: záporný počet zásilek\\n\";\n        return 1;\n    }\n    std::cout << \"Doručeno: \" << zasilky << \"\\n\";\n    return 0;\n}\n",
        }, ("Napiš: chybová hlášení", "Write: error reports"),
            ("Program hlásí chybu dvěma cestami: zprávu pro člověka na std::cerr (chybový výstup, do testu stdout se nepočítá) a kód pro ostatní programy – návratovou hodnotu main. 0 = v pořádku, cokoli jiného = chyba.",
             "A program reports errors two ways: a message for humans on std::cerr (error output, not part of stdout) and a code for other programs – main's return value. 0 = fine, anything else = error."),
            [("Kodex: Překlad a spuštění.", "Codex: Compiling and running."),
             ("Chybu poznej hned po načtení. V té větvi napiš zprávu na std::cerr a skonči jinou návratovou hodnotou než 0.", "Detect the error right after reading. In that branch write the message to std::cerr and finish with a return value other than 0."),
             ("Na std::cout v chybovém případě nic nepiš.", "Print nothing to std::cout in the error case.")]),
        # ---------------------------------------------------------------- Zkouška brány
        q10({
            "id": "r10_boss", "giver": "gatekeeper", "main": True, "concepts": ["cin", "compiler"],
            "starter_code": "#include <iostream>\n\nint main() {\n    // 1. řádek: počet hodnot N (N >= 1), pak N celých čísel\n    // vypiš na tři řádky: nejmenší, největší a součet\n    return 0;\n}\n",
            "tests": [
                {"input": "3\n4 -1 7\n", "expect_output": "-1\n7\n10\n", "visible": True},
                {"input": "1\n5\n", "expect_output": "5\n5\n5\n", "visible": False, "category": "jedna hodnota"},
                {"input": "4\n-3 -8 -1 -5\n", "expect_output": "-8\n-1\n-17\n", "visible": False, "category": "samé záporné"},
                {"input": "5\n1000000 2000000 3 4 5\n", "expect_output": "3\n2000000\n3000012\n", "visible": False, "category": "velká čísla"},
            ],
            "rewards": {"xp": 400, "gold": 200, "unlocks": ["flag:compiler_gate_open"], "items": [{"slot": "wand", "tier": "epic"}]},
            "stars": {"no_hints": True, "first_try": True},
            "solution": "#include <iostream>\n\nint main() {\n    int n;\n    std::cin >> n;\n    int x;\n    std::cin >> x;\n    int nejmensi = x, nejvetsi = x;\n    long long soucet = x;\n    for (int i = 1; i < n; i++) {\n        std::cin >> x;\n        if (x < nejmensi) nejmensi = x;\n        if (x > nejvetsi) nejvetsi = x;\n        soucet += x;\n    }\n    std::cout << nejmensi << \"\\n\" << nejvetsi << \"\\n\" << soucet << \"\\n\";\n    return 0;\n}\n",
        }, ("Zkouška: Brána Překladače", "Trial: The Compiler Gate"),
            ("Strážkyně tě pustí, až napíšeš skutečný program, který načte vstup a spočítá výsledek: N čísel → nejmenší, největší a součet. Testy jsou většinou skryté – mysli na krajní případy.",
             "The Gatekeeper lets you through once you write a real program that reads input and computes a result: N numbers → smallest, largest and sum. Most tests are hidden – think about edge cases."),
            [("Hlídej skryté testy: jedna jediná hodnota, samá záporná čísla a velký součet. Právě na nich se pozná, z čeho nejmenší a největší hodnota začíná.",
              "Mind the hidden tests: a single value, only negative numbers and a large sum. They show what the smallest and the largest value start from."),
             ("Čísla si nemusíš ukládat, stačí je číst po jednom a průběžně upravovat tři proměnné. Nezačínej od nuly, ta mezi čísly být nemusí. Začni první načtenou hodnotou a cyklem projdi zbytek.",
              "You need not store the numbers; read them one at a time and keep three variables up to date. Don't start from zero, it may not be among the numbers. Start with the first value read and loop over the rest."),
             ("int n, x;\nstd::cin >> n >> x;\nint nejmensi = x;\n// TODO: další dvě proměnné; součet může být velký\nfor (/* TODO: zbývajících n - 1 čísel */) {\n    std::cin >> x;\n    // TODO: porovnej x s oběma rekordy a přičti ho\n}\n// TODO: tři řádky výstupu",
              "int n, x;\nstd::cin >> n >> x;\nint nejmensi = x;\n// TODO: two more variables; the sum can be large\nfor (/* TODO: the remaining n - 1 numbers */) {\n    std::cin >> x;\n    // TODO: compare x with both records and add it\n}\n// TODO: three lines of output")]),
    ]

    codex = [
        {"id": "compiler", "title": ("Překlad a spuštění", "Compiling and running"),
         "text": ("Skutečný program v C++ začíná funkcí int main(). Kompilátor (g++, clang++, MSVC cl) přeloží zdrojové soubory .cpp na strojový kód a linker je spojí do spustitelného programu; teprve ten se spustí. #include <iostream> vloží deklarace std::cout a std::cin. Hra překládá s -std=c++20 -Wall -Wextra (MSVC /std:c++20 /W4), aby tě kompilátor upozornil i na podezřelá místa. Návratová hodnota main je kód pro ostatní programy: 0 = v pořádku. Zprávy pro člověka o chybě patří na std::cerr.",
                  "A real C++ program starts at int main(). The compiler (g++, clang++, MSVC cl) translates .cpp sources into machine code and the linker joins them into an executable, which is then run. #include <iostream> brings in std::cout and std::cin. The game compiles with -std=c++20 -Wall -Wextra (MSVC /std:c++20 /W4) so the compiler warns about suspicious code too. main's return value is a code for other programs: 0 = fine. Human-readable error messages go to std::cerr."),
         "example": "#include <iostream>\n\nint main() {\n    std::cout << \"Ahoj, světe!\\n\";\n    return 0;\n}",
         "mistake": ("Zapomenout #include – kompilátor pak std::cout nezná.", "Forgetting #include – then the compiler doesn't know std::cout."),
         "note": ("Ručně: g++ -std=c++20 -Wall main.cpp -o program a pak ./program (Windows program.exe). Projekty hry jsou v user://projects/ – jde je otevřít i ve VS Code.",
                  "By hand: g++ -std=c++20 -Wall main.cpp -o program, then ./program (program.exe on Windows). The game's projects live in user://projects/ – you can open them in VS Code.")},
        {"id": "compiler_errors", "title": ("Chyby kompilátoru vs. linkeru", "Compiler vs linker errors"),
         "text": ("Chyba kompilátoru se týká jednoho souboru: syntaxe, neznámé jméno, špatný typ – hláška má tvar soubor:řádek:sloupec: error: …. Oprav vždy první chybu a přelož znovu – další hlášky bývají jen její následek. Chyba linkeru přijde, až jsou všechny soubory přeložené: undefined reference (funkce je deklarovaná, ale definice chybí nebo nesedí) nebo multiple definition (definice je víckrát). Varování (warning) program nezastaví, ale často ukazuje skutečnou chybu.",
                  "A compiler error concerns one file: syntax, unknown name, wrong type – formatted file:line:col: error: …. Always fix the first error and compile again – later messages are often follow-ups. A linker error comes once all files are compiled: undefined reference (declared but the definition is missing or doesn't match) or multiple definition (defined more than once). Warnings don't stop the build but often point at a real bug."),
         "example": "main.cpp:5:5: error: expected ';' before 'return'\n/usr/bin/ld: main.o: undefined reference to `sila(int)'",
         "mistake": ("Opravovat poslední hlášku v seznamu – správně je začít první.", "Fixing the last message in the list – start with the first."),
         "note": ("", "")},
        {"id": "cin", "title": ("std::cin – vstup", "std::cin – input"),
         "text": ("std::cin >> x přečte ze standardního vstupu jednu hodnotu typu proměnné; mezery a konce řádků přeskočí. Výraz std::cin >> x je pravdivý, když se čtení povedlo – while (std::cin >> x) tak čte až do konce vstupu. Celý řádek i s mezerami přečte std::getline(std::cin, s). Pozor při střídání: po std::cin >> n zůstane ve vstupu konec řádku, takže následný getline přečte prázdný řádek – pomůže std::cin >> std::ws.",
                  "std::cin >> x reads one value of the variable's type from standard input, skipping spaces and newlines. The expression std::cin >> x is true when reading succeeded – so while (std::cin >> x) reads until input ends. A whole line with spaces is read by std::getline(std::cin, s). Careful when mixing: after std::cin >> n a newline stays in the input, so the next getline reads an empty line – std::cin >> std::ws helps."),
         "example": "int x, soucet = 0;\nwhile (std::cin >> x) {\n    soucet += x;\n}\nstd::cout << soucet << \"\\n\";",
         "mistake": ("std::cin >> jmeno u jména s mezerou – přečte jen první slovo.", "std::cin >> name for a name with a space – reads only the first word."),
         "note": ("", "")},
    ]

    dialogs = {
        "gatekeeper": [
            {"id": "start", "if_not": "quest_started:r10_main",
             "cs": "Stůj, kouzelníku. Za touto branou už kouzla nepočítá svět – počítá je skutečný stroj ve tvém počítači. Než projdeš, musíš umět napsat opravdový program. Začni v Kovárně Překladače.",
             "en": "Halt, mage. Beyond this gate spells are no longer computed by the world – a real machine on your computer computes them. Before you pass, you must write a real program. Start at the Compiler Forge.",
             "choices": [{"cs": "Jsem připraven.", "en": "I'm ready.", "action": "start_quest:r10_main", "next": ""},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r10_main&!boss_ready:r10_boss", "boss": "r10_boss",
             "cs": "Ještě ne. Brána tě nepustí, dokud neovládneš: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "Not yet. The gate won't let you through until you master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r10_main",
             "cs": "Umíš přeložit program, číst vstup a rozumíš hláškám kompilátoru. Teď zkouška: program, který načte vstup a spočítá výsledek.",
             "en": "You can build a program, read input and understand compiler messages. Now the trial: a program that reads input and computes a result.",
             "choices": [{"cs": "Ukaž zadání.", "en": "Show the task.", "action": "complete_quest:r10_main;start_quest:r10_boss;open_quest:r10_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r10_main",
             "cs": "Kovář, tlumočnice, spojovač a kurýr tě čekají. Podívej se do deníku (J).", "en": "The forgemaster, translator, linker and courier are waiting. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r10_boss",
             "cs": "Zkouška čeká v deníku (J). Mysli na jednu hodnotu, samá záporná čísla a velké součty.",
             "en": "The trial is in your journal (J). Think of a single value, all negatives and large sums."},
            {"id": "done", "if": "quest_done:r10_boss",
             "cs": "Brána je otevřená. Za ní leží Město Hlaviček – kde se programy skládají z mnoha souborů.",
             "en": "The gate is open. Beyond lies the City of Headers – where programs are built from many files."},
        ],
        "forgemaster": [{"id": "idle", "if": "quest_done:r10_q01", "cs": "Výheň hoří a tvůj kompilátor kuje programy.", "en": "The forge burns and your compiler forges programs."}],
        "translator": [{"id": "idle", "if": "quest_done:r10_q04", "cs": "Každá zpráva na vstupu je přeložená až do konce.", "en": "Every message on the input is translated to the end."}],
        "linker": [{"id": "idle", "if": "quest_done:r10_q06", "cs": "Deklarace a definice konečně sedí – spojil jsem je.", "en": "Declarations and definitions finally match – I linked them."}],
        "courier": [{"id": "idle", "if": "quest_done:r10_q08", "cs": "Kouzla z grimoáru teď běží jako skutečné programy.", "en": "Grimoire spells now run as real programs."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS: dict = {}

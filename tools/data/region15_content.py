"""2. dějství, Dílna Nástrojů (M12): questy, Kodex a dialogy. Ve Stromu Znalostí sloupec "14", ve hře region 15.

Volá ho tools/data/region1_content.py. Questy typu „native“. DESIGN_ONBOARDING §14.3: „dílna, kde se opravují rozbité
stroje (připravené bugy) – najít 3 bugy debuggerem, projekt s CMake a testy“.
Nové možnosti questů (Quests._evaluate_native): constraints.werror (varování = chyba), pravidlo souboru „matches“ (regex),
přibalené soubory (bundled: doctest.h z data/compiler/), test.sources (který program z projektu se překládá),
test.expect_contains a test.mutant (hráčovy testy musí odhalit podvrženou chybnou verzi souboru).
Hra neumí ověřit, že hráč opravdu použil debugger – hodnota z debuggeru se ale jinak než během programu zjistit nedá
(nebo výpisem, což je také v pořádku). CMake se ověřuje pravidly na CMakeLists.txt; hra překládá sama.
"""
from __future__ import annotations

FM = "// ===== soubor: %s =====\n"


def files(*pairs) -> str:
    return "".join(FM % name + body + ("\n" if not body.endswith("\n") else "") for name, body in pairs)


def secret_code() -> int:
    kod = 7
    for i in range(1, 26):
        kod = (kod * 31 + i * i) % 1000003
    return kod


DT_MAIN = "#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN\n#include \"doctest.h\"\n"


def build(quest, tr) -> dict:
    p15 = {"phase": 8, "region": 15, "type": "native"}

    def q15(d: dict, *rest):
        return quest({**p15, **d}, *rest)

    lock_start = r'''#include <iostream>

// Stroj spočítá tajný kód zámku, ale nikde ho nevypíše.
// Zastav program v debuggeru na řádku „return kod;“ a podívej se, jakou hodnotu má proměnná kod.
//   gdb:  g++ -g main.cpp -o stroj && gdb ./stroj   pak  break tajny_kod,  run,  finish  (ukáže vrácenou hodnotu)
//   VS / VS Code: klikni vlevo od řádku (breakpoint), F5, najeď myší na kod
const long long ODPOVED = 0;   // TODO: sem napiš kód zjištěný v debuggeru (číslo)

long long tajny_kod() {
    long long kod = 7;
    for (int i = 1; i <= 25; i++) {
        kod = (kod * 31 + i * i) % 1000003;
    }
    return kod;
}

int main() {
    if (tajny_kod() == ODPOVED) {
        std::cout << "zamek otevren\n";
    } else {
        std::cout << "zamek zavren\n";
    }
    return 0;
}
'''
    lock_ok = lock_start.replace("const long long ODPOVED = 0;   // TODO: sem napiš kód zjištěný v debuggeru (číslo)",
                                 "const long long ODPOVED = %d;   // zjištěno v debuggeru" % secret_code())

    gears_start = r'''#include <iostream>
#include <vector>

// Stroj padá s výjimkou std::out_of_range. Spusť ho v debuggeru: gdb ./stroj, pak  catch throw,  run,  bt
// – výpis zásobníku (backtrace) ukáže funkci a řádek, kde výjimka vznikla.
int soucet_ozubeni(const std::vector<int>& kola) {
    int s = 0;
    for (std::size_t i = 0; i <= kola.size(); i++) {
        s += kola.at(i);
    }
    return s;
}

int main() {
    int n;
    std::cin >> n;
    std::vector<int> kola(n);
    for (int& k : kola) std::cin >> k;
    std::cout << soucet_ozubeni(kola) << "\n";
    return 0;
}
'''
    gears_ok = gears_start.replace("i <= kola.size()", "i < kola.size()")

    meter_start = r'''#include <iostream>

// Měřič energie ukazuje u velkých hodnot nesmysly (záporná čísla!). Sleduj v debuggeru proměnnou celkem
// (gdb: break main, run, watch celkem, continue …) a zjisti, kdy se pokazí.
int main() {
    int n;
    std::cin >> n;
    int celkem = 0;
    for (int i = 0; i < n; i++) {
        int x;
        std::cin >> x;
        celkem += x;
    }
    std::cout << celkem << "\n";
    return 0;
}
'''
    meter_ok = meter_start.replace("    int celkem = 0;", "    long long celkem = 0;   // int přetekl přes 2 147 483 647")

    warn_start = r'''#include <iostream>
#include <vector>

int main() {
    std::vector<int> v;
    int x;
    int nepouzita = 42;
    while (std::cin >> x) {
        v.push_back(x);
    }
    int kladnych = 0;
    for (int i = 0; i < v.size(); i++) {
        if (v[i] > 0) kladnych++;
    }
    int rezim = 0;
    if (rezim = 1) {
        std::cout << "kladnych: " << kladnych << "\n";
    }
    return 0;
}
'''
    warn_ok = r'''#include <iostream>
#include <vector>

int main() {
    std::vector<int> v;
    int x;
    while (std::cin >> x) {
        v.push_back(x);
    }
    int kladnych = 0;
    for (std::size_t i = 0; i < v.size(); i++) {
        if (v[i] > 0) kladnych++;
    }
    std::cout << "kladnych: " << kladnych << "\n";
    return 0;
}
'''

    gear_h = "#pragma once\n\nint otacky(int zuby_hnaci, int zuby_hnane, int vstup);\n"
    gear_cpp = "#include \"prevod.h\"\n\nint otacky(int zuby_hnaci, int zuby_hnane, int vstup) {\n    return vstup * zuby_hnaci / zuby_hnane;\n}\n"
    gear_main = "#include <iostream>\n#include \"prevod.h\"\n\nint main() {\n    int a, b, v;\n    std::cin >> a >> b >> v;\n    std::cout << otacky(a, b, v) << \"\\n\";\n    return 0;\n}\n"
    cmake_start = ("cmake_minimum_required(VERSION 3.20)\nproject(Prevodovka CXX)\n\n# TODO: požaduj C++20 a přidej do programu i prevod.cpp – jinak linker zahlásí\n"
                   "#       undefined reference to `otacky(int, int, int)'\nadd_executable(prevodovka main.cpp)\n")
    cmake_ok = ("cmake_minimum_required(VERSION 3.20)\nproject(Prevodovka CXX)\n\nset(CMAKE_CXX_STANDARD 20)\nset(CMAKE_CXX_STANDARD_REQUIRED ON)\n\n"
                "add_executable(prevodovka main.cpp prevod.cpp)\n")

    clock_h = "#pragma once\n\n// Kolik minut uplyne od h1:m1 do h2:m2 (přes půlnoc dál, nikdy záporně).\nint minuty_mezi(int h1, int m1, int h2, int m2);\n"
    clock_bug = "#include \"hodiny.h\"\n\nint minuty_mezi(int h1, int m1, int h2, int m2) {\n    return (h2 * 60 + m2) - (h1 * 60 + m1);\n}\n"
    clock_fix = "#include \"hodiny.h\"\n\nint minuty_mezi(int h1, int m1, int h2, int m2) {\n    int rozdil = (h2 * 60 + m2) - (h1 * 60 + m1);\n    return (rozdil % 1440 + 1440) % 1440;   // přes půlnoc\n}\n"
    clock_main = "#include <iostream>\n#include \"hodiny.h\"\n\nint main() {\n    int h1, m1, h2, m2;\n    std::cin >> h1 >> m1 >> h2 >> m2;\n    std::cout << minuty_mezi(h1, m1, h2, m2) << \"\\n\";\n    return 0;\n}\n"
    clock_tests = (DT_MAIN + "#include \"hodiny.h\"\n\nTEST_CASE(\"během dne\") {\n    CHECK(minuty_mezi(8, 0, 9, 30) == 90);\n    CHECK(minuty_mezi(12, 15, 12, 15) == 0);\n}\n\n"
                   "TEST_CASE(\"přes půlnoc\") {\n    CHECK(minuty_mezi(23, 30, 0, 15) == 45);\n    CHECK(minuty_mezi(22, 0, 6, 0) == 480);\n}\n")
    clock_cmake = ("cmake_minimum_required(VERSION 3.20)\nproject(Hodiny CXX)\nset(CMAKE_CXX_STANDARD 20)\n\n"
                   "add_executable(hodiny main.cpp hodiny.cpp)\nadd_executable(testy testy.cpp hodiny.cpp)   # druhý program: testy (doctest)\n"
                   "enable_testing()\nadd_test(NAME testy COMMAND testy)\n")

    def clock_proj(lib: str) -> str:
        return files(("hodiny.cpp", lib), ("hodiny.h", clock_h), ("testy.cpp", clock_tests), ("main.cpp", clock_main), ("CMakeLists.txt", clock_cmake))

    test_sources = ["testy.cpp", "hodiny.cpp"]

    scale_h = "#pragma once\n\n// Váha zásilky v kg zaokrouhlená nahoru na celé kusy po 5 kg (0 kg → 0, 1–5 kg → 5, 6 kg → 10 …).\nint zaokrouhli_na_5(int kg);\n"
    scale_cpp = "#include \"vaha.h\"\n\nint zaokrouhli_na_5(int kg) {\n    return (kg + 4) / 5 * 5;\n}\n"
    scale_tests_start = DT_MAIN + "#include \"vaha.h\"\n\n// TODO: napiš TEST_CASE s aspoň třemi CHECK – hlavně hraniční případy (0, 5, 6 …)\n"
    scale_tests_ok = (DT_MAIN + "#include \"vaha.h\"\n\nTEST_CASE(\"zaokrouhlení na 5 kg\") {\n    CHECK(zaokrouhli_na_5(0) == 0);\n    CHECK(zaokrouhli_na_5(1) == 5);\n"
                      "    CHECK(zaokrouhli_na_5(5) == 5);\n    CHECK(zaokrouhli_na_5(6) == 10);\n    CHECK(zaokrouhli_na_5(12) == 15);\n}\n")
    scale_cmake = "cmake_minimum_required(VERSION 3.20)\nproject(Vaha CXX)\nset(CMAKE_CXX_STANDARD 20)\n\nadd_executable(testy testy.cpp vaha.cpp)\n"

    def scale_proj(tests: str) -> str:
        return files(("testy.cpp", tests), ("vaha.h", scale_h), ("vaha.cpp", scale_cpp), ("CMakeLists.txt", scale_cmake))

    stat_h = ("#pragma once\n#include <vector>\n\n// Průměr (desetinné číslo) – prázdný seznam má průměr 0.\ndouble prumer(const std::vector<int>& v);\n"
              "// Prostřední hodnota po seřazení; u sudého počtu menší ze dvou prostředních; prázdný seznam → 0.\nint median(std::vector<int> v);\n")
    stat_bug = ("#include \"statistika.h\"\n#include <algorithm>\n\ndouble prumer(const std::vector<int>& v) {\n    if (v.empty()) return 0;\n    int soucet = 0;\n"
                "    for (int i = 0; i < v.size(); i++) soucet += v[i];\n    return soucet / v.size();\n}\n\n"
                "int median(std::vector<int> v) {\n    if (v.empty()) return 0;\n    return v[(v.size() - 1) / 2];\n}\n")
    stat_fix = ("#include \"statistika.h\"\n#include <algorithm>\n\ndouble prumer(const std::vector<int>& v) {\n    if (v.empty()) return 0;\n    long long soucet = 0;\n"
                "    for (std::size_t i = 0; i < v.size(); i++) soucet += v[i];\n    return static_cast<double>(soucet) / static_cast<double>(v.size());\n}\n\n"
                "int median(std::vector<int> v) {\n    if (v.empty()) return 0;\n    std::sort(v.begin(), v.end());\n    return v[(v.size() - 1) / 2];\n}\n")
    stat_mutant = stat_fix.replace("    std::sort(v.begin(), v.end());\n", "")
    stat_main = ("#include <iomanip>\n#include <iostream>\n#include <vector>\n#include \"statistika.h\"\n\nint main() {\n    std::vector<int> v;\n    int x;\n"
                 "    while (std::cin >> x) v.push_back(x);\n    std::cout << std::fixed << std::setprecision(2) << prumer(v) << \" \" << median(v) << \"\\n\";\n    return 0;\n}\n")
    stat_tests_start = (DT_MAIN + "#include \"statistika.h\"\n\nTEST_CASE(\"průměr\") {\n    CHECK(prumer({}) == 0);\n    CHECK(prumer({2, 4}) == 3);\n    CHECK(prumer({1, 2}) == doctest::Approx(1.5));\n}\n\n"
                        "// TODO: TEST_CASE(\"medián\") – aspoň tři CHECK, i pro neseřazený seznam\n")
    stat_tests_ok = (DT_MAIN + "#include \"statistika.h\"\n\nTEST_CASE(\"průměr\") {\n    CHECK(prumer({}) == 0);\n    CHECK(prumer({2, 4}) == 3);\n    CHECK(prumer({1, 2}) == doctest::Approx(1.5));\n}\n\n"
                     "TEST_CASE(\"medián\") {\n    CHECK(median({}) == 0);\n    CHECK(median({5}) == 5);\n    CHECK(median({9, 1, 5}) == 5);\n    CHECK(median({4, 1, 3, 2}) == 2);\n}\n")
    stat_cmake_start = ("cmake_minimum_required(VERSION 3.20)\nproject(Statistika CXX)\n\n# TODO: C++20, program statistika (main.cpp + statistika.cpp) a program testy (testy.cpp + statistika.cpp)\n"
                        "add_executable(statistika main.cpp)\n")
    stat_cmake_ok = ("cmake_minimum_required(VERSION 3.20)\nproject(Statistika CXX)\n\nset(CMAKE_CXX_STANDARD 20)\nset(CMAKE_CXX_STANDARD_REQUIRED ON)\n\n"
                     "add_executable(statistika main.cpp statistika.cpp)\nadd_executable(testy testy.cpp statistika.cpp)\n\nenable_testing()\nadd_test(NAME testy COMMAND testy)\n")

    def stat_proj(lib: str, tests: str, cmake: str) -> str:
        return files(("statistika.cpp", lib), ("statistika.h", stat_h), ("testy.cpp", tests), ("main.cpp", stat_main), ("CMakeLists.txt", cmake))

    app_sources = ["main.cpp", "statistika.cpp"]
    stat_test_sources = ["testy.cpp", "statistika.cpp"]
    cxx20 = {"file": "CMakeLists.txt", "matches": r"(?i)(CMAKE_CXX_STANDARD\s+20|cxx_std_20)",
             "message": "požaduj C++20: set(CMAKE_CXX_STANDARD 20) nebo target_compile_features(… cxx_std_20)"}

    quests = [
        q15({
            "id": "r15_main", "type": "talk", "giver": "toolmaster", "main": True,
            "requires": ["r15_q01", "r15_q02", "r15_q03", "r15_q04", "r15_q05", "r15_q06", "r15_q07"],
            "rewards": {"xp": 340, "gold": 170},
        }, ("Dílna Nástrojů", "The Tool Workshop"),
            ("Za Soudem stojí Dílna Nástrojů. Mistryně Ida tu opravuje rozbité stroje – a ne hádáním, ale nástroji: debugger ukáže, co program opravdu dělá, varování kompilátoru najdou chyby dřív, než nastanou, CMake poskládá projekt a unit testy hlídají, aby se opravené znovu nerozbilo.",
             "Beyond the Court stands the Tool Workshop. Master Ida repairs broken machines – not by guessing, but with tools: a debugger shows what the program really does, compiler warnings find bugs before they happen, CMake assembles the project and unit tests keep fixed things fixed."),
            []),
        q15({
            "id": "r15_q01", "giver": "mechanic", "concepts": ["debugger"],
            "starter_code": lock_start,
            "constraints": {"files": [{"file": "main.cpp", "matches": r"const long long ODPOVED = -?\d+;",
                                       "message": "ODPOVED musí být číslo zjištěné v debuggeru (const long long ODPOVED = …;)"}]},
            "tests": [{"input": "", "expect_output": "zamek otevren\n", "visible": True}],
            "rewards": {"xp": 60, "gold": 28, "unlocks": ["codex:debugger"]},
            "solution": lock_ok,
        }, ("Najdi: tajný kód zámku", "Find: the lock's secret code"),
            ("Stroj si spočítá kód zámku, ale nikomu ho neřekne. V debuggeru můžeš program zastavit kdekoli a podívat se do proměnných. Zjisti hodnotu kod na konci funkce tajny_kod a zapiš ji do ODPOVED. (Projekt je ve složce, kterou ukazuje editor – otevři ji v gdb, VS Code nebo Visual Studiu.)",
             "The machine computes the lock code but tells no one. In a debugger you can stop the program anywhere and look into variables. Find the value of kod at the end of tajny_kod and write it into ODPOVED. (The project is in the folder shown by the editor – open it in gdb, VS Code or Visual Studio.)"),
            [("Kodex: Debugger.", "Codex: Debugger."),
             ("gdb: break tajny_kod → run → finish (vypíše „Value returned is …“).", "gdb: break tajny_kod → run → finish (prints 'Value returned is …')."),
             ("Bez debuggeru: dočasně přidej std::cout << kod; – a pak ho zase smaž.", "Without a debugger: temporarily add std::cout << kod; – then remove it.")]),
        q15({
            "id": "r15_q02", "giver": "mechanic", "concepts": ["debugger"],
            "starter_code": gears_start,
            "tests": [
                {"input": "3\n1 2 3\n", "expect_output": "6\n", "visible": True},
                {"input": "0\n", "expect_output": "0\n", "visible": False, "category": "žádná kola"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r15_q01"],
            "solution": gears_ok,
        }, ("Oprav: stroj, který padá", "Fix: the crashing machine"),
            ("Stroj spadne s výjimkou std::out_of_range a neřekne kde. Debugger ano: zastav se při vyhození výjimky (gdb: catch throw) a výpis zásobníku (bt) ukáže, ze které funkce a řádku přišla. Pak chybu oprav.",
             "The machine dies with std::out_of_range and doesn't say where. A debugger does: stop when the exception is thrown (gdb: catch throw) and the backtrace (bt) shows the function and line. Then fix the bug."),
            [("Kodex: Debugger.", "Codex: Debugger."),
             ("Backtrace čti odspodu nahoru: main → soucet_ozubeni → at.", "Read a backtrace bottom-up: main → soucet_ozubeni → at."),
             ("Platné indexy jsou 0 až size() - 1.", "Valid indices are 0 to size() - 1.")]),
        q15({
            "id": "r15_q03", "giver": "inspector", "concepts": ["debugger"],
            "starter_code": meter_start,
            "tests": [
                {"input": "2\n2000000000 2000000000\n", "expect_output": "4000000000\n", "visible": True},
                {"input": "3\n5 -2 7\n", "expect_output": "10\n", "visible": False, "category": "malá čísla"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r15_q01"],
            "solution": meter_ok,
        }, ("Oprav: měřič, který přetéká", "Fix: the overflowing meter"),
            ("Měřič sčítá energii a u velkých hodnot ukáže záporné číslo. Sleduj proměnnou celkem v debuggeru (gdb: watch celkem) a uvidíš, kdy „přeskočí“ do záporu: int má jen 32 bitů. Přetečení int je nedefinované chování – použij větší typ.",
             "The meter sums energy and shows a negative number for big values. Watch celkem in the debugger (gdb: watch celkem) and see when it 'wraps' negative: int has only 32 bits. int overflow is undefined behaviour – use a bigger type."),
            [("Kodex: Debugger.", "Codex: Debugger."),
             ("Největší int je 2 147 483 647.", "The largest int is 2,147,483,647."),
             ("Změň jediné slovo: typ proměnné celkem. Potřebuješ celé číslo s 64 bity.", "Change a single thing: the type of celkem. You need a 64-bit integer.")]),
        q15({
            "id": "r15_q04", "giver": "inspector", "concepts": ["warnings"],
            "starter_code": warn_start, "constraints": {"werror": True},
            "tests": [
                {"input": "3 -1 4\n", "expect_output": "kladnych: 2\n", "visible": True},
                {"input": "", "expect_output": "kladnych: 0\n", "visible": False, "category": "prázdný vstup"},
            ],
            "rewards": {"xp": 55, "gold": 25, "unlocks": ["codex:warnings"]},
            "prerequisites": ["r15_q02"],
            "solution": warn_ok,
        }, ("Oprav: přísná kontrola", "Fix: the strict inspection"),
            ("Kontrolor překládá s -Werror (MSVC: /WX) – každé varování je chyba. Program „funguje“, ale kompilátor v něm vidí tři problémy: nepoužitou proměnnou, porovnání int s size_t a přiřazení v podmínce. Oprav je všechny.",
             "The inspector compiles with -Werror (MSVC: /WX) – every warning is an error. The program 'works', but the compiler sees three problems: an unused variable, comparing int with size_t and an assignment in a condition. Fix them all."),
            [("Kodex: Kompilační flagy a varování.", "Codex: Flags and warnings."),
             ("Čti hlášky odshora – každá má v hranatých závorkách jméno varování, např. [-Wunused-variable].", "Read the messages from the top – each names its warning in brackets, e.g. [-Wunused-variable]."),
             ("Nepoužitou proměnnou smaž, index měj ve stejném typu jako size() a u podmínky si řekni, jestli má přiřazovat, nebo porovnávat.", "Delete the unused variable, keep the index in the same type as size(), and ask whether the condition should assign or compare.")]),
        q15({
            "id": "r15_q05", "giver": "toolmaster", "concepts": ["cmake", "multi_file"],
            "starter_code": files(("CMakeLists.txt", cmake_start), ("main.cpp", gear_main), ("prevod.h", gear_h), ("prevod.cpp", gear_cpp)),
            "constraints": {"files": [
                {"file": "CMakeLists.txt", "matches": r"add_executable\s*\(\s*prevodovka[^)]*\bprevod\.cpp\b",
                 "message": "program prevodovka musí obsahovat i prevod.cpp: add_executable(prevodovka main.cpp prevod.cpp)"},
                cxx20,
            ]},
            "tests": [{"input": "20 10 300\n", "expect_output": "600\n", "visible": True}, {"input": "12 36 90\n", "expect_output": "30\n", "visible": False, "category": "zpomalení"}],
            "rewards": {"xp": 60, "gold": 28, "unlocks": ["codex:cmake"]},
            "prerequisites": ["r15_q01"],
            "solution": files(("CMakeLists.txt", cmake_ok), ("main.cpp", gear_main), ("prevod.h", gear_h), ("prevod.cpp", gear_cpp)),
        }, ("Oprav: převodovka bez převodu", "Fix: a gearbox without gears"),
            ("CMake je recept na stavbu projektu: které soubory, jaký standard, jaké programy. Převodovka se nepostaví – v receptu chybí prevod.cpp (linker by hlásil undefined reference) a není tam C++20. Oprav CMakeLists.txt. Doma pak stačí: cmake -S . -B build a cmake --build build.",
             "CMake is a recipe for building a project: which files, which standard, which programs. The gearbox won't build – the recipe lacks prevod.cpp (the linker would report undefined reference) and C++20. Fix CMakeLists.txt. At home: cmake -S . -B build and cmake --build build."),
            [("Kodex: CMake.", "Codex: CMake."),
             ("add_executable(jméno soubory…) – vypiš všechny .cpp, které program potřebuje (.h ne).", "add_executable(name files…) – list every .cpp the program needs (not .h)."),
             ("set(CMAKE_CXX_STANDARD ____)\nadd_executable(prevodovka main.cpp ____)", "set(CMAKE_CXX_STANDARD ____)\nadd_executable(prevodovka main.cpp ____)")]),
        q15({
            "id": "r15_q06", "giver": "tester", "concepts": ["unit_tests", "cmake"], "bundled": ["doctest.h"],
            "starter_code": clock_proj(clock_bug),
            "tests": [
                {"input": "", "expect_contains": "Status: SUCCESS!", "sources": test_sources, "visible": True, "category": "unit testy (doctest)"},
                {"input": "23 50 0 10\n", "expect_output": "20\n", "sources": ["main.cpp", "hodiny.cpp"], "visible": False, "category": "program hodiny"},
            ],
            "rewards": {"xp": 60, "gold": 28, "unlocks": ["codex:unit_tests"]},
            "prerequisites": ["r15_q05"],
            "solution": clock_proj(clock_fix),
        }, ("Oprav: hodiny, které neprošly testy", "Fix: the clock that failed its tests"),
            ("Projekt má dva programy (viz CMakeLists.txt): hodiny a testy. Testy používají knihovnu doctest – každý CHECK je jedna kontrola. Testy přes půlnoc padají. Přečti si, který CHECK selhal a s jakými hodnotami, a oprav hodiny.cpp. Testy neměň!",
             "The project has two programs (see CMakeLists.txt): hodiny and testy. The tests use the doctest library – each CHECK is one check. The over-midnight tests fail. Read which CHECK failed with which values and fix hodiny.cpp. Don't change the tests!"),
            [("Kodex: Unit testy.", "Codex: Unit tests."),
             ("23:30 → 0:15 dá rozdíl −1395 minut; den má 1440 minut.", "23:30 → 0:15 gives −1395 minutes; a day has 1440 minutes."),
             ("Zbytek po dělení záporného čísla je v C++ záporný. Přičti k rozdílu celý den a zbytek po dělení dnem udělej až potom, tak zůstane kladný i mezi 0 a 1439.", "In C++ the remainder of a negative number is negative. Add a whole day to the difference and take the remainder by a day only then; it stays between 0 and 1439.")]),
        q15({
            "id": "r15_q07", "giver": "tester", "concepts": ["unit_tests", "cmake"], "bundled": ["doctest.h"],
            "starter_code": scale_proj(scale_tests_start),
            "constraints": {"files": [{"file": "testy.cpp", "matches": r"TEST_CASE[\s\S]*(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)",
                                       "message": "napiš TEST_CASE s aspoň třemi CHECK"}]},
            "tests": [
                {"input": "", "expect_contains": "Status: SUCCESS!", "visible": True, "category": "tvoje testy na správném kódu"},
                {"input": "", "mutant": {"vaha.cpp": scale_cpp.replace("(kg + 4) / 5 * 5", "kg / 5 * 5")}, "visible": True, "category": "chyba: zaokrouhluje dolů",
                 "message": "Tvoje testy neodhalily verzi, která zaokrouhluje dolů (6 kg → 5). Přidej CHECK pro hodnotu mezi násobky 5."},
                {"input": "", "mutant": {"vaha.cpp": scale_cpp.replace("(kg + 4) / 5 * 5", "(kg / 5 + 1) * 5")}, "visible": True, "category": "chyba: násobky 5",
                 "message": "Tvoje testy neodhalily verzi, která 5 kg zaokrouhlí na 10 a 0 kg na 5. Otestuj hranice: 0 a přesné násobky 5."},
            ],
            "rewards": {"xp": 65, "gold": 30, "items": [{"slot": "gloves", "tier": "epic"}]},
            "prerequisites": ["r15_q06"],
            "solution": scale_proj(scale_tests_ok),
        }, ("Napiš: testy, které chytí chybu", "Write: tests that catch the bug"),
            ("Váha zaokrouhluje zásilky nahoru na 5 kg a funguje správně. Napiš k ní testy – ale dobré: zkoušečka pak tvoje testy pustí proti dvěma pokaženým verzím váhy a testy je musí obě odhalit (selhat). Hlídej hlavně hranice: 0, přesně 5, 6 …",
             "The scale rounds parcels up to 5 kg and works correctly. Write tests for it – good ones: the tester then runs your tests against two broken versions of the scale, and your tests must catch both (fail). Watch the boundaries: 0, exactly 5, 6 …"),
            [("Kodex: Unit testy.", "Codex: Unit tests."),
             ("Dobrý test hlídá hranice – tam se chyby schovávají nejčastěji.", "A good test checks boundaries – that's where bugs hide."),
             ("CHECK(zaokrouhli_na_5(____) == ____);\nZkus nulu, přesný násobek pěti a číslo hned za ním.", "CHECK(zaokrouhli_na_5(____) == ____);\nTry zero, an exact multiple of five and the number right after it.")]),
        q15({
            "id": "r15_boss", "giver": "toolmaster", "main": True, "concepts": ["unit_tests", "cmake", "warnings"], "bundled": ["doctest.h"],
            "starter_code": stat_proj(stat_bug, stat_tests_start, stat_cmake_start),
            "constraints": {"werror": True, "files": [
                {"file": "CMakeLists.txt", "matches": r"add_executable\s*\(\s*statistika[^)]*\bstatistika\.cpp\b", "message": "program statistika potřebuje main.cpp i statistika.cpp"},
                {"file": "CMakeLists.txt", "matches": r"add_executable\s*\(\s*testy[^)]*\btesty\.cpp\b[^)]*\bstatistika\.cpp\b|add_executable\s*\(\s*testy[^)]*\bstatistika\.cpp\b[^)]*\btesty\.cpp\b",
                 "message": "přidej program testy: add_executable(testy testy.cpp statistika.cpp)"},
                cxx20,
                {"file": "testy.cpp", "matches": r"TEST_CASE\s*\(\s*\"medi", "message": "přidej TEST_CASE(\"medián\")"},
            ]},
            "tests": [
                {"input": "", "expect_contains": "Status: SUCCESS!", "sources": stat_test_sources, "visible": True, "category": "unit testy (doctest)"},
                {"input": "1 2\n", "expect_output": "1.50 1\n", "sources": app_sources, "visible": True},
                {"input": "9 1 5 7\n", "expect_output": "5.50 5\n", "sources": app_sources, "visible": True},
                {"input": "", "expect_output": "0.00 0\n", "sources": app_sources, "visible": False, "category": "prázdný vstup"},
                {"input": "2000000000 2000000000\n", "expect_output": "2000000000.00 2000000000\n", "sources": app_sources, "visible": False, "category": "velká čísla"},
                {"input": "", "mutant": {"statistika.cpp": stat_mutant}, "sources": stat_test_sources, "visible": True, "category": "chyba: medián bez řazení",
                 "message": "Tvoje testy neodhalily medián, který zapomene seřadit čísla. Přidej CHECK s neseřazeným seznamem."},
            ],
            "rewards": {"xp": 570, "gold": 290, "unlocks": ["flag:tool_workshop_done"], "items": [{"slot": "wand", "tier": "epic"}]},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r15_q07", "r15_q04", "r15_q03"],
            "solution": stat_proj(stat_fix, stat_tests_ok, stat_cmake_ok),
        }, ("Zkouška: rozbitý stroj", "Trial: the broken machine"),
            ("Mistryně Ida ti dá rozbitý stroj na statistiku: dva programy, chybný kód, nedopsaný recept CMake a málo testů. Překládá se s -Werror. Oprav průměr i medián, doplň CMakeLists.txt (programy statistika a testy, C++20) a napiš testy mediánu tak dobré, aby odhalily i medián, který zapomene řadit.",
             "Master Ida gives you a broken statistics machine: two programs, buggy code, an unfinished CMake recipe and too few tests. It's compiled with -Werror. Fix the mean and the median, complete CMakeLists.txt (programs statistika and testy, C++20) and write median tests good enough to catch a median that forgets to sort."),
            [("Stroj má čtyři závady: průměr, medián, testy a CMakeLists.txt. S -Werror je chybou i každé varování, takže si přečti, na co si překladač stěžuje, a oprav to po jednom.",
              "The machine has four faults: the mean, the median, the tests and CMakeLists.txt. With -Werror every warning is an error, so read what the compiler complains about and fix it one by one."),
             ("Průměr dělí celá čísla, součet může přetéct a index se porovnává s číslem bez znaménka. Medián bere prostřední prvek neseřazeného seznamu. Tvůj test má takovou chybu odhalit, proto potřebuje vstup, kde prostřední prvek před seřazením není správná odpověď.",
              "The mean divides whole numbers, the sum can overflow and the index is compared with an unsigned number. The median takes the middle of an unsorted list. Your test should reveal such a bug, so it needs input where the middle element before sorting is not the right answer."),
             ("// statistika.cpp, prumer:\n/* TODO: typ, do kterého se součet vejde */ soucet = 0;\nfor (std::size_t i = 0; i < v.size(); i++) soucet += v[i];\nreturn /* TODO: dělení desetinných čísel */;\n// median: TODO: co chybí před výběrem prostředního prvku?\n\n// testy.cpp\nTEST_CASE(\"medián\") {\n    CHECK(median({}) == 0);\n    // TODO: neseřazený seznam a sudý počet\n}\n\n# CMakeLists.txt\nset(CMAKE_CXX_STANDARD TODO)\nadd_executable(statistika main.cpp TODO)\n# TODO: program testy",
              "// statistika.cpp, prumer:\n/* TODO: a type the sum fits into */ soucet = 0;\nfor (std::size_t i = 0; i < v.size(); i++) soucet += v[i];\nreturn /* TODO: division of decimal numbers */;\n// median: TODO: what is missing before picking the middle element?\n\n// testy.cpp\nTEST_CASE(\"medián\") {\n    CHECK(median({}) == 0);\n    // TODO: an unsorted list and an even count\n}\n\n# CMakeLists.txt\nset(CMAKE_CXX_STANDARD TODO)\nadd_executable(statistika main.cpp TODO)\n# TODO: the testy program")]),
    ]

    codex = [
        {"id": "debugger", "title": ("Debugger", "Debugger"),
         "text": ("Debugger spustí program pod dohledem: zastaví ho na breakpointu (řádek nebo funkce), krokuje po řádcích (next/step), ukáže proměnné (print x) a výpis zásobníku (bt) – kdo koho volal. Watchpoint (watch x) zastaví, kdykoli se x změní. Program musí být přeložený s -g (ladicí informace) a ideálně bez optimalizací (-O0). gdb a lldb jsou v terminálu, VS Code a Visual Studio mají totéž v okně (F9 breakpoint, F5 start, F10/F11 krok).",
                  "A debugger runs a program under supervision: stops at a breakpoint (line or function), steps line by line (next/step), shows variables (print x) and the call stack (bt) – who called whom. A watchpoint (watch x) stops whenever x changes. The program must be built with -g (debug info), ideally without optimisation (-O0). gdb and lldb run in a terminal; VS Code and Visual Studio offer the same in a window (F9 breakpoint, F5 start, F10/F11 step)."),
         "example": "g++ -std=c++20 -g -O0 main.cpp -o stroj\ngdb ./stroj\n(gdb) break tajny_kod\n(gdb) run\n(gdb) next\n(gdb) print kod\n(gdb) bt\n(gdb) catch throw      # zastav při vyhození výjimky\n(gdb) watch celkem    # zastav při změně proměnné",
         "mistake": ("Ladit program přeložený s -O2 – proměnné „zmizí“ a řádky přeskakují. Na ladění -O0 -g.", "Debugging a -O2 build – variables 'vanish' and lines jump around. Debug with -O0 -g."),
         "note": ("Projekt questu je ve složce user://projects/<quest>/ – editor ukazuje cestu. Otevři ji v debuggeru, jak jsi zvyklý.",
                  "A quest's project lives in user://projects/<quest>/ – the editor shows the path. Open it in your debugger of choice.")},
        {"id": "warnings", "title": ("Kompilační flagy a varování", "Flags and warnings"),
         "text": ("Varování není chyba překladu, ale často chyba programu: nepoužitá proměnná, porovnání int s size_t, = místo == v podmínce, proměnná použitá bez inicializace. Zapni je vždy: g++/clang++ -Wall -Wextra (případně -Wpedantic), MSVC /W4. S -Werror (MSVC /WX) se z varování stanou chyby – hodí se pro hotový kód a CI, aby varování nezůstala ležet. Další užitečné přepínače: -std=c++20 (standard), -g (ladění), -O2 (optimalizace pro vydání), -fsanitize=address,undefined (sanitizery).",
                  "A warning isn't a build error, but often a program bug: an unused variable, int vs size_t comparison, = instead of == in a condition, a variable used uninitialised. Always enable them: g++/clang++ -Wall -Wextra (maybe -Wpedantic), MSVC /W4. With -Werror (MSVC /WX) warnings become errors – good for finished code and CI. Other useful flags: -std=c++20, -g (debug), -O2 (release optimisation), -fsanitize=address,undefined."),
         "example": "g++ -std=c++20 -Wall -Wextra -Werror -g main.cpp -o program\n# MSVC:\ncl /std:c++20 /W4 /WX /EHsc main.cpp",
         "mistake": ("Vypnout varování, protože „otravují“ – schovají se tím skutečné chyby.", "Turning warnings off because they're 'annoying' – it hides real bugs."),
         "note": ("Ve 2. dějství hra vždy překládá s -Wall -Wextra (MSVC /W4) a varování ukazuje.", "In Act 2 the game always compiles with -Wall -Wextra (MSVC /W4) and shows warnings.")},
        {"id": "cmake", "title": ("CMake", "CMake"),
         "text": ("CMake popisuje projekt nezávisle na kompilátoru a systému: v CMakeLists.txt řekneš, jaké programy (add_executable) nebo knihovny (add_library) se staví z jakých .cpp, jaký standard C++ chceš a co se s čím linkuje (target_link_libraries). CMake z toho vyrobí soubory pro make, Ninja nebo Visual Studio. Postup: cmake -S . -B build (konfigurace), cmake --build build (stavba), ctest --test-dir build (testy). VS Code, CLion i Visual Studio CMakeLists.txt otevřou přímo.",
                  "CMake describes a project independent of compiler and OS: CMakeLists.txt says which programs (add_executable) or libraries (add_library) are built from which .cpp files, which C++ standard you want and what links to what (target_link_libraries). CMake generates files for make, Ninja or Visual Studio. Steps: cmake -S . -B build (configure), cmake --build build (build), ctest --test-dir build (tests). VS Code, CLion and Visual Studio open CMakeLists.txt directly."),
         "example": "cmake_minimum_required(VERSION 3.20)\nproject(Stroj CXX)\nset(CMAKE_CXX_STANDARD 20)\n\nadd_library(jadro jadro.cpp)\nadd_executable(stroj main.cpp)\ntarget_link_libraries(stroj PRIVATE jadro)\n\nadd_executable(testy testy.cpp)\ntarget_link_libraries(testy PRIVATE jadro)\nenable_testing()\nadd_test(NAME testy COMMAND testy)",
         "mistake": ("Zapomenout .cpp v add_executable – překlad projde, ale linker hlásí undefined reference.", "Forgetting a .cpp in add_executable – compiling works but the linker reports undefined reference."),
         "note": ("Hra projekty questů překládá sama; CMakeLists.txt kontroluje pravidly. Doma si ho vyzkoušej s nainstalovaným CMake.", "The game builds quest projects itself and checks CMakeLists.txt with rules. Try it at home with CMake installed.")},
        {"id": "unit_tests", "title": ("Unit testy", "Unit tests"),
         "text": ("Unit test je malý program, který zavolá kus tvého kódu a zkontroluje výsledek. Knihovna doctest (jeden soubor doctest.h) dává TEST_CASE(\"jméno\") { … } a uvnitř CHECK(výraz) – když neplatí, test vypíše hodnoty a pokračuje; REQUIRE test hned ukončí. Desetinná čísla porovnávej přes doctest::Approx. Testy patří do vlastního programu (testy.cpp + tvé .cpp bez main.cpp). Dobré testy hlídají hranice a zvláštní případy a selžou, když se kód pokazí.",
                  "A unit test is a small program that calls a piece of your code and checks the result. The doctest library (one file, doctest.h) gives TEST_CASE(\"name\") { … } with CHECK(expr) inside – if false it prints the values and continues; REQUIRE stops the test. Compare floating point via doctest::Approx. Tests live in their own program (testy.cpp + your .cpp files without main.cpp). Good tests check boundaries and special cases, and fail when the code breaks."),
         "example": "#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN\n#include \"doctest.h\"\n#include \"vaha.h\"\n\nTEST_CASE(\"zaokrouhlení\") {\n    CHECK(zaokrouhli_na_5(0) == 0);\n    CHECK(zaokrouhli_na_5(6) == 10);\n    CHECK(0.1 + 0.2 == doctest::Approx(0.3));\n}",
         "mistake": ("Testovat jen „hezké“ hodnoty uprostřed – chyby bývají na hranicích (0, prázdný seznam, přesně limit).", "Testing only 'nice' values in the middle – bugs live at boundaries (0, empty list, exactly the limit)."),
         "note": ("doctest © Viktor Kirilov, licence MIT – hra ho do projektů questů přibalí.", "doctest © Viktor Kirilov, MIT licence – the game bundles it into quest projects.")},
    ]

    dialogs = {
        "toolmaster": [
            {"id": "start", "if_not": "quest_started:r15_main",
             "cs": "Vítej v Dílně Nástrojů. Jsem Ida. Stroje se tu nespravují kladivem, ale nástroji: debugger, varování, CMake a testy. Kdo je umí, nehádá – ví. Začneme?",
             "en": "Welcome to the Tool Workshop. I'm Ida. Machines here aren't fixed with a hammer but with tools: debugger, warnings, CMake and tests. Who knows them doesn't guess – they know. Shall we start?",
             "choices": [{"cs": "Začneme.", "en": "Let's start.", "action": "start_quest:r15_main", "next": ""},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r15_main&!boss_ready:r15_boss", "boss": "r15_boss",
             "cs": "Dílna děkuje. Na zkoušku ještě potřebuješ ovládat: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The workshop thanks you. For the trial you still need to master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r15_main",
             "cs": "Umíš najít chybu, nechat kompilátor hlídat, postavit projekt i napsat testy. Zkouška: rozbitý stroj na statistiku.",
             "en": "You can find bugs, let the compiler watch, build a project and write tests. The trial: a broken statistics machine.",
             "choices": [{"cs": "Ukaž stroj.", "en": "Show the machine.", "action": "complete_quest:r15_main;start_quest:r15_boss;open_quest:r15_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r15_main",
             "cs": "Mechanik, kontrolor a zkoušečka tě čekají – a převodovku ti dám já. Podívej se do deníku (J).", "en": "The mechanic, inspector and tester are waiting – and the gearbox is mine to give. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r15_boss",
             "cs": "Stroj čeká v deníku (J). Nejdřív testy, pak oprava – a varování jsou tu chyby.", "en": "The machine is in your journal (J). Tests first, then the fix – and warnings count as errors here."},
            {"id": "done", "if": "quest_done:r15_boss",
             "cs": "Stroj běží a testy ho hlídají. Za dílnou je Akademie Moderního C++ – tam tě naučí psát starý kód nově.",
             "en": "The machine runs and the tests guard it. Beyond the workshop is the Academy of Modern C++ – where old code is written anew."},
        ],
        "mechanic": [{"id": "idle", "if": "quest_done:r15_q02", "cs": "Zámek je otevřený a ozubení už nepadá. Debugger je nejlepší kamarád mechanika.", "en": "The lock is open and the gears don't crash. A debugger is a mechanic's best friend."}],
        "inspector": [{"id": "idle", "if": "quest_done:r15_q04", "cs": "Žádné přetečení, žádné varování. Tak to má být.", "en": "No overflow, no warnings. As it should be."}],
        "tester": [{"id": "idle", "if": "quest_done:r15_q07", "cs": "Tvoje testy by chytily i chybu, kterou ještě nikdo neudělal.", "en": "Your tests would catch even a bug nobody has made yet."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS: dict = {}

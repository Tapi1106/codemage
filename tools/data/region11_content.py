"""2. dějství, Město Hlaviček (M11): questy, Kodex a dialogy. Ve Stromu Znalostí sloupec "10", ve hře region 11.

Volá ho tools/data/region1_content.py. Všechny questy jsou typu „native“ (skutečný kompilátor). Pojmy: více souborů,
.h/.cpp, deklarace vs. definice, include guards / #pragma once, linkování (undefined reference, multiple definition),
inline, static / anonymní namespace, namespace, třída rozdělená do hlavičky a .cpp. Pravidla constraints.files hlídají,
že je kód opravdu rozdělený tak, jak quest chce. Zkouška: projekt ze 3 souborů. DESIGN_ONBOARDING §14.3.
"""
from __future__ import annotations

from region10_content import files


def build(quest, tr) -> dict:
    p11 = {"phase": 8, "region": 11, "type": "native"}

    def q11(d: dict, *rest):
        return quest({**p11, **d}, *rest)

    # ---------------------------------------------------------------- q01: rozděl funkci do .h a .cpp
    dane_main_start = ("#include <iostream>\n\nint dane(int prijem) {\n    if (prijem <= 100) return 0;\n    return (prijem - 100) / 10;\n}\n\n"
                       "int main() {\n    int p;\n    std::cin >> p;\n    std::cout << dane(p) << \"\\n\";\n}\n")
    dane_main = "#include <iostream>\n#include \"mesto.h\"\n\nint main() {\n    int p;\n    std::cin >> p;\n    std::cout << dane(p) << \"\\n\";\n}\n"
    dane_h = "#pragma once\n\nint dane(int prijem);\n"
    dane_cpp = "#include \"mesto.h\"\n\nint dane(int prijem) {\n    if (prijem <= 100) return 0;\n    return (prijem - 100) / 10;\n}\n"
    # ---------------------------------------------------------------- q02: include guard
    brana_h_bad = "struct Brana {\n    int sirka;\n    int vyska;\n};\n\nint plocha(const Brana& b);\n"
    brana_h_ok = "#pragma once\n\nstruct Brana {\n    int sirka;\n    int vyska;\n};\n\nint plocha(const Brana& b);\n"
    brana_cpp = "#include \"brana.h\"\n\nint plocha(const Brana& b) {\n    return b.sirka * b.vyska;\n}\n"
    hradby_h = "#pragma once\n#include \"brana.h\"\n\nint obvod_hradeb(const Brana& b, int delka);\n"
    hradby_cpp = "#include \"hradby.h\"\n\nint obvod_hradeb(const Brana& b, int delka) {\n    return 2 * delka - b.sirka;\n}\n"
    brana_main = ("#include <iostream>\n#include \"brana.h\"\n#include \"hradby.h\"\n\nint main() {\n    Brana b;\n    int delka;\n"
                  "    std::cin >> b.sirka >> b.vyska >> delka;\n    std::cout << plocha(b) << \" \" << obvod_hradeb(b, delka) << \"\\n\";\n}\n")
    # ---------------------------------------------------------------- q03: definice v hlavičce
    clo_h_bad = "#pragma once\n\nint clo(int zbozi) {\n    return zbozi / 5;\n}\n"
    clo_h_ok = "#pragma once\n\ninline int clo(int zbozi) {\n    return zbozi / 5;\n}\n"
    trh_h = "#pragma once\n\nint vyber_trhu(int zbozi);\n"
    trh_cpp = "#include \"trh.h\"\n#include \"clo.h\"\n\nint vyber_trhu(int zbozi) {\n    return clo(zbozi) * 2;\n}\n"
    clo_main = ("#include <iostream>\n#include \"clo.h\"\n#include \"trh.h\"\n\nint main() {\n    int z;\n    std::cin >> z;\n"
                "    std::cout << clo(z) << \" \" << vyber_trhu(z) << \"\\n\";\n}\n")
    # ---------------------------------------------------------------- q04: chybí definice
    most_h = "#pragma once\n\nint mytne(int vozy);\nint kapacita(int pilire);\n"
    most_cpp_start = "#include \"most.h\"\n\nint mytne(int vozy) {\n    return vozy * 3;\n}\n\n// kapacita(pilire): každý pilíř unese 4 vozy\n"
    most_cpp_ok = most_cpp_start + "int kapacita(int pilire) {\n    return pilire * 4;\n}\n"
    most_main = ("#include <iostream>\n#include \"most.h\"\n\nint main() {\n    int vozy, pilire;\n    std::cin >> vozy >> pilire;\n"
                 "    if (vozy > kapacita(pilire)) {\n        std::cout << \"most nevydrzi\\n\";\n        return 1;\n    }\n    std::cout << mytne(vozy) << \"\\n\";\n}\n")
    # ---------------------------------------------------------------- q05: namespace
    sever_h_bad = "#pragma once\n\nint dan(int domy);\n"
    jih_h_bad = "#pragma once\n\nint dan(int domy);\n"
    sever_cpp_bad = "#include \"sever.h\"\n\nint dan(int domy) {\n    return domy * 2;\n}\n"
    jih_cpp_bad = "#include \"jih.h\"\n\nint dan(int domy) {\n    return domy * 3;\n}\n"
    ns_main_bad = ("#include <iostream>\n#include \"sever.h\"\n#include \"jih.h\"\n\nint main() {\n    int d;\n    std::cin >> d;\n"
                   "    // sever bere 2 zlaťáky za dům, jih 3\n    std::cout << dan(d) << \" \" << dan(d) << \"\\n\";\n}\n")
    sever_h = "#pragma once\n\nnamespace sever {\nint dan(int domy);\n}\n"
    jih_h = "#pragma once\n\nnamespace jih {\nint dan(int domy);\n}\n"
    sever_cpp = "#include \"sever.h\"\n\nnamespace sever {\nint dan(int domy) {\n    return domy * 2;\n}\n}\n"
    jih_cpp = "#include \"jih.h\"\n\nnamespace jih {\nint dan(int domy) {\n    return domy * 3;\n}\n}\n"
    ns_main = ("#include <iostream>\n#include \"sever.h\"\n#include \"jih.h\"\n\nint main() {\n    int d;\n    std::cin >> d;\n"
               "    // sever bere 2 zlaťáky za dům, jih 3\n    std::cout << sever::dan(d) << \" \" << jih::dan(d) << \"\\n\";\n}\n")
    # ---------------------------------------------------------------- q06: static pomocná funkce
    pek_cpp_bad = "#include \"pekari.h\"\n\nint zaokrouhli(int x) {\n    return (x + 9) / 10 * 10;\n}\n\nint chleby(int mouka) {\n    return zaokrouhli(mouka / 2);\n}\n"
    kov_cpp_bad = "#include \"kovari.h\"\n\nint zaokrouhli(int x) {\n    return x / 10 * 10;\n}\n\nint podkovy(int zelezo) {\n    return zaokrouhli(zelezo * 3);\n}\n"
    pek_cpp = pek_cpp_bad.replace("int zaokrouhli(int x)", "static int zaokrouhli(int x)")
    kov_cpp = kov_cpp_bad.replace("int zaokrouhli(int x)", "static int zaokrouhli(int x)")
    pek_h = "#pragma once\n\nint chleby(int mouka);\n"
    kov_h = "#pragma once\n\nint podkovy(int zelezo);\n"
    cech_main = ("#include <iostream>\n#include \"pekari.h\"\n#include \"kovari.h\"\n\nint main() {\n    int m, z;\n    std::cin >> m >> z;\n"
                 "    std::cout << chleby(m) << \" \" << podkovy(z) << \"\\n\";\n}\n")
    # ---------------------------------------------------------------- q07: třída v .h a .cpp
    sklad_h = ("#pragma once\n#include <string>\n#include <vector>\n\nclass Sklad {\npublic:\n    void pridej(const std::string& zbozi, int kusy);\n"
               "    int celkem() const;\n    int druhu() const;\nprivate:\n    std::vector<std::string> nazvy_;\n    std::vector<int> kusy_;\n};\n")
    sklad_cpp_start = "#include \"sklad.h\"\n\n// sem napiš definice metod: void Sklad::pridej(...), int Sklad::celkem() const, int Sklad::druhu() const\n"
    sklad_cpp = ("#include \"sklad.h\"\n\nvoid Sklad::pridej(const std::string& zbozi, int kusy) {\n    for (std::size_t i = 0; i < nazvy_.size(); i++) {\n"
                 "        if (nazvy_[i] == zbozi) {\n            kusy_[i] += kusy;\n            return;\n        }\n    }\n    nazvy_.push_back(zbozi);\n    kusy_.push_back(kusy);\n}\n\n"
                 "int Sklad::celkem() const {\n    int s = 0;\n    for (int k : kusy_) s += k;\n    return s;\n}\n\nint Sklad::druhu() const {\n    return static_cast<int>(nazvy_.size());\n}\n")
    sklad_main = ("#include <iostream>\n#include \"sklad.h\"\n\nint main() {\n    Sklad s;\n    std::string nazev;\n    int kusy;\n"
                  "    while (std::cin >> nazev >> kusy) {\n        s.pridej(nazev, kusy);\n    }\n    std::cout << s.druhu() << \" \" << s.celkem() << \"\\n\";\n}\n")
    # ---------------------------------------------------------------- zkouška: projekt ze 3 souborů
    exam_main = ("#include <iostream>\n#include <vector>\n#include \"statistika.h\"\n\nint main() {\n    std::vector<int> v;\n    int x;\n"
                 "    while (std::cin >> x) v.push_back(x);\n    if (v.empty()) {\n        std::cerr << \"zadna data\\n\";\n        return 1;\n    }\n"
                 "    std::cout << stat::soucet(v) << \"\\n\" << stat::maximum(v) << \"\\n\" << stat::nad_prumerem(v) << \"\\n\";\n}\n")
    exam_h_start = "// statistika.h – deklarace v namespace stat: soucet, maximum, nad_prumerem (vše bere const std::vector<int>&)\n"
    exam_cpp_start = "// statistika.cpp – definice\n"
    exam_h = ("#pragma once\n#include <vector>\n\nnamespace stat {\nint soucet(const std::vector<int>& v);\nint maximum(const std::vector<int>& v);\n"
              "int nad_prumerem(const std::vector<int>& v);\n}\n")
    exam_cpp = ("#include \"statistika.h\"\n\nnamespace stat {\n\nint soucet(const std::vector<int>& v) {\n    int s = 0;\n    for (int x : v) s += x;\n    return s;\n}\n\n"
                "int maximum(const std::vector<int>& v) {\n    int m = v[0];\n    for (int x : v) if (x > m) m = x;\n    return m;\n}\n\n"
                "int nad_prumerem(const std::vector<int>& v) {\n    // x > soucet / pocet, bez zaokrouhlování: x * pocet > soucet\n    int s = soucet(v);\n    int n = static_cast<int>(v.size());\n"
                "    int pocet = 0;\n    for (int x : v) if (x * n > s) pocet++;\n    return pocet;\n}\n\n}\n")

    quests = [
        q11({
            "id": "r11_main", "type": "talk", "giver": "mayor", "main": True,
            "requires": ["r11_q01", "r11_q02", "r11_q03", "r11_q04", "r11_q05", "r11_q06", "r11_q07"],
            "rewards": {"xp": 280, "gold": 140},
        }, ("Město Hlaviček", "The City of Headers"),
            ("Za Branou Překladače leží Město Hlaviček. Každá čtvrť je jeden soubor a ulice mezi nimi jsou #include. Starostka Ota potřebuje, aby čtvrti spolu mluvily přes hlavičky – a aby je linker uměl spojit dohromady.",
             "Beyond the Compiler Gate lies the City of Headers. Each district is one file and the streets between them are #includes. Mayor Ota needs the districts to talk through headers – and the linker to join them together."),
            []),
        q11({
            "id": "r11_q01", "giver": "notary", "concepts": ["multi_file", "include_guards"],
            "starter_code": files(main_cpp=dane_main_start, mesto_h="// sem deklarace funkce dane\n", mesto_cpp="// sem definice funkce dane\n"),
            "constraints": {"files": [
                {"file": "mesto.h", "contains_any": ["int dane(int"], "message": "hlavička má obsahovat deklaraci int dane(int …);"},
                {"file": "mesto.cpp", "contains_any": ["int dane(int"], "message": "definice (tělo) funkce dane patří do mesto.cpp"},
                {"file": "main.cpp", "contains_any": ["#include \"mesto.h\""], "forbid": ["int dane(int"], "message": "main.cpp má funkci jen používat přes #include \"mesto.h\""}]},
            "tests": [
                {"input": "250\n", "expect_output": "15\n", "visible": True},
                {"input": "80\n", "expect_output": "0\n", "visible": True},
                {"input": "100\n", "expect_output": "0\n", "visible": False, "category": "přesně hranice"},
            ],
            "rewards": {"xp": 50, "gold": 25, "unlocks": ["codex:multi_file"]},
            "solution": files(main_cpp=dane_main, mesto_h=dane_h, mesto_cpp=dane_cpp),
        }, ("Rozděl: daně do vlastní čtvrti", "Split: taxes into their own district"),
            ("Notářka chce mít výpočet daní ve vlastní čtvrti. Přesuň deklaraci funkce dane do mesto.h, tělo do mesto.cpp a v main.cpp ji jen použij přes #include \"mesto.h\". Hra překládá všechny .cpp soubory projektu.",
             "The notary wants the tax computation in its own district. Move the declaration of dane to mesto.h, the body to mesto.cpp, and in main.cpp just use it via #include \"mesto.h\". The game compiles every .cpp in the project."),
            [("Kodex: Více souborů, .h/.cpp.", "Codex: Multiple files."),
             ("Hlavička = deklarace (podpis se středníkem), .cpp = definice (podpis s tělem).", "Header = declaration (signature with ;), .cpp = definition (signature with body)."),
             ("mesto.h: #pragma once a podpis se středníkem. mesto.cpp: vlož svou hlavičku a přestěhuj tam celou funkci. V main.cpp zbude jen vložení hlavičky a volání.", "mesto.h: #pragma once and the signature with a semicolon. mesto.cpp: include its header and move the whole function there. main.cpp keeps only the include and the call.")]),
        q11({
            "id": "r11_q02", "giver": "watchman", "concepts": ["include_guards", "multi_file"],
            "starter_code": files(main_cpp=brana_main, brana_h=brana_h_bad, hradby_h=hradby_h, brana_cpp=brana_cpp, hradby_cpp=hradby_cpp),
            "tests": [
                {"input": "3 4 20\n", "expect_output": "12 37\n", "visible": True},
                {"input": "1 1 1\n", "expect_output": "1 1\n", "visible": False, "category": "malá brána"},
            ],
            "rewards": {"xp": 50, "gold": 25, "unlocks": ["codex:include_guards"]},
            "prerequisites": ["r11_q01"],
            "solution": files(main_cpp=brana_main, brana_h=brana_h_ok, hradby_h=hradby_h, brana_cpp=brana_cpp, hradby_cpp=hradby_cpp),
        }, ("Oprav: brána postavená dvakrát", "Fix: a gate built twice"),
            ("main.cpp vkládá brana.h a hradby.h – a hradby.h vkládá brana.h znovu. Struktura Brana je tak v jednom souboru definovaná dvakrát (redefinition). Strážný ví, co s tím: hlavička se má vložit jen jednou.",
             "main.cpp includes brana.h and hradby.h – and hradby.h includes brana.h again. So struct Brana is defined twice in one file (redefinition). The watchman knows the fix: a header should be included only once."),
            [("Kodex: Include guards, #pragma once.", "Codex: Include guards."),
             ("Podívej se, čím začíná hradby.h – a čím ne brana.h.", "See how hradby.h starts – and how brana.h doesn't."),
             ("Chybí jediný řádek a patří úplně nahoru do hlavičky, která se vkládá víckrát.", "A single line is missing, and it belongs at the very top of the header that gets included more than once.")]),
        q11({
            "id": "r11_q03", "giver": "notary", "concepts": ["linking", "multi_file", "include_guards"],
            "starter_code": files(main_cpp=clo_main, clo_h=clo_h_bad, trh_h=trh_h, trh_cpp=trh_cpp),
            "tests": [
                {"input": "50\n", "expect_output": "10 20\n", "visible": True},
                {"input": "4\n", "expect_output": "0 0\n", "visible": False, "category": "malé zboží"},
            ],
            "rewards": {"xp": 50, "gold": 25, "unlocks": ["codex:linking"]},
            "prerequisites": ["r11_q02"],
            "solution": files(main_cpp=clo_main, clo_h=clo_h_ok, trh_h=trh_h, trh_cpp=trh_cpp),
        }, ("Oprav: clo vybírané dvakrát", "Fix: a toll collected twice"),
            ("Tentokrát #pragma once nepomůže: clo.h obsahuje celou definici funkce a vkládá ho main.cpp i trh.cpp. Každý .cpp se překládá zvlášť, takže funkce vznikne dvakrát – a linker hlásí multiple definition. Oprav to jedním slovem, nebo přesunem těla do .cpp. Tím slovem je inline před funkcí: dovolí, aby stejná definice byla ve víc souborech.",
             "This time #pragma once won't help: clo.h holds the whole function definition and both main.cpp and trh.cpp include it. Each .cpp compiles separately, so the function exists twice – the linker reports multiple definition. Fix it with one word or by moving the body into a .cpp. The word is inline in front of the function: it allows the same definition in several files."),
            [("Kodex: Deklarace vs. definice, linkování.", "Codex: Declarations and linking."),
             ("#pragma once chrání jeden soubor .cpp, ne celý program.", "#pragma once protects one .cpp, not the whole program."),
             ("Vyber jednu cestu: buď slovo před návratovým typem v clo.h, nebo v hlavičce nech jen podpis se středníkem a tělo dej do clo.cpp.", "Choose one way: a word before the return type in clo.h, or leave only the signature with a semicolon in the header and put the body in clo.cpp.")]),
        q11({
            "id": "r11_q04", "giver": "bridgekeeper", "concepts": ["linking", "compiler_errors"],
            "starter_code": files(main_cpp=most_main, most_h=most_h, most_cpp=most_cpp_start),
            "tests": [
                {"input": "5 2\n", "expect_output": "15\n", "visible": True},
                {"input": "9 2\n", "expect_output": "most nevydrzi\n", "expect_exit": 1, "visible": True},
                {"input": "8 2\n", "expect_output": "24\n", "visible": False, "category": "plně naložený most"},
            ],
            "rewards": {"xp": 45, "gold": 25},
            "prerequisites": ["r11_q01"],
            "solution": files(main_cpp=most_main, most_h=most_h, most_cpp=most_cpp_ok),
        }, ("Napiš: chybějící pilíř", "Write: the missing pillar"),
            ("Mostař slíbil v most.h dvě funkce, ale v most.cpp postavil jen jednu. Překlad projde, linker ne: undefined reference to kapacita(int). Dopiš definici.",
             "The bridgekeeper promised two functions in most.h but built only one in most.cpp. Compiling passes, linking doesn't: undefined reference to kapacita(int). Write the definition."),
            [("Kodex: Deklarace vs. definice, linkování.", "Codex: Declarations and linking."),
             ("Deklarace slibuje, definice plní. Linker hledá definici ve všech přeložených souborech.", "A declaration promises, a definition delivers. The linker looks in all compiled files."),
             ("Podpis opiš z most.h přesně, jen místo středníku přijde tělo: int kapacita(int pilire) { return ____; }", "Copy the signature from most.h exactly; the body replaces the semicolon: int kapacita(int pilire) { return ____; }")]),
        q11({
            "id": "r11_q05", "giver": "surveyor", "concepts": ["namespace", "linking"],
            "starter_code": files(main_cpp=ns_main_bad, sever_h=sever_h_bad, jih_h=jih_h_bad, sever_cpp=sever_cpp_bad, jih_cpp=jih_cpp_bad),
            "constraints": {"files": [
                {"file": "sever.h", "contains_any": ["namespace sever"], "message": "funkce severu patří do namespace sever"},
                {"file": "jih.h", "contains_any": ["namespace jih"], "message": "funkce jihu patří do namespace jih"}]},
            "tests": [
                {"input": "4\n", "expect_output": "8 12\n", "visible": True},
                {"input": "0\n", "expect_output": "0 0\n", "visible": False, "category": "žádné domy"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r11_q03"],
            "solution": files(main_cpp=ns_main, sever_h=sever_h, jih_h=jih_h, sever_cpp=sever_cpp, jih_cpp=jih_cpp),
        }, ("Oprav: dvě daně jednoho jména", "Fix: two taxes with one name"),
            ("Severní i jižní čtvrť má svou funkci dan – a obě se jmenují stejně. Linker je nerozezná (multiple definition) a main neví, kterou volá. Dej každou do vlastního jmenného prostoru (namespace sever, namespace jih) a v main volej sever::dan a jih::dan.",
             "Both the north and south districts have a function dan – with the same name. The linker can't tell them apart and main doesn't know which one it calls. Put each into its own namespace and call sever::dan and jih::dan."),
            [("Kodex: namespace.", "Codex: namespace."),
             ("Stejný namespace musí obalit deklaraci v .h i definici v .cpp, jinak vzniknou dvě různé funkce.", "The same namespace must wrap both the declaration in the .h and the definition in the .cpp, otherwise you get two different functions."),
             ("Volání má jméno čtvrti vpředu: ____::dan(d)", "A call has the district's name in front: ____::dan(d)")]),
        q11({
            "id": "r11_q06", "giver": "bridgekeeper", "concepts": ["linking"],
            "starter_code": files(main_cpp=cech_main, pekari_h=pek_h, kovari_h=kov_h, pekari_cpp=pek_cpp_bad, kovari_cpp=kov_cpp_bad),
            "constraints": {"files": [
                {"file": "pekari.cpp", "contains_any": ["static int zaokrouhli", "namespace {"], "message": "pomocná funkce pekařů má zůstat jen v pekari.cpp"},
                {"file": "kovari.cpp", "contains_any": ["static int zaokrouhli", "namespace {"], "message": "pomocná funkce kovářů má zůstat jen v kovari.cpp"}]},
            "tests": [
                {"input": "45 7\n", "expect_output": "30 20\n", "visible": True},
                {"input": "0 3\n", "expect_output": "0 0\n", "visible": False, "category": "nic"},
            ],
            "rewards": {"xp": 55, "gold": 25, "items": [{"slot": "amulet", "tier": "rare"}]},
            "prerequisites": ["r11_q04"],
            "solution": files(main_cpp=cech_main, pekari_h=pek_h, kovari_h=kov_h, pekari_cpp=pek_cpp, kovari_cpp=kov_cpp),
        }, ("Oprav: cechovní tajemství", "Fix: guild secrets"),
            ("Pekaři i kováři mají svou pomocnou funkci zaokrouhli – každý jinou a nikomu jinému do ní nic není. Linker ale vidí dvě funkce stejného jména. Schovej každou do jejího souboru (static, nebo anonymní namespace). Slovo static před funkcí říká „vidí ji jen tento .cpp“. Totéž udělá obal namespace { … } beze jména.",
             "Bakers and smiths each have a helper zaokrouhli – a different one, nobody else's business. The linker sees two functions of the same name. Hide each inside its own file (static or an anonymous namespace). The word static before a function says 'only this .cpp can see it'. Wrapping it in namespace { … } without a name does the same."),
            [("Kodex: Deklarace vs. definice, linkování.", "Codex: Declarations and linking."),
             ("static u funkce mimo třídu = viditelná jen v tomto .cpp souboru.", "static on a non-member function = visible only in this .cpp."),
             ("Stačí jedno slovo před návratovým typem, ale v obou souborech.", "One word before the return type is enough, but in both files.")]),
        q11({
            "id": "r11_q07", "giver": "surveyor", "concepts": ["multi_file", "classes"],
            "starter_code": files(main_cpp=sklad_main, sklad_h=sklad_h, sklad_cpp=sklad_cpp_start),
            "tests": [
                {"input": "chleba 3\nsul 2\nchleba 4\n", "expect_output": "2 9\n", "visible": True},
                {"input": "", "expect_output": "0 0\n", "visible": False, "category": "prázdný sklad"},
                {"input": "a 1\nb 1\nc 1\na 1\n", "expect_output": "3 4\n", "visible": False, "category": "opakované zboží"},
            ],
            "rewards": {"xp": 60, "gold": 30},
            "prerequisites": ["r11_q05"],
            "solution": files(main_cpp=sklad_main, sklad_h=sklad_h, sklad_cpp=sklad_cpp),
        }, ("Napiš: městský sklad", "Write: the city store"),
            ("Třída Sklad je deklarovaná v sklad.h – metody v ní mají jen podpisy. Těla napiš do sklad.cpp s plným jménem Sklad::pridej, Sklad::celkem a Sklad::druhu. Stejné zboží se sčítá do jednoho druhu.",
             "Class Sklad is declared in sklad.h – its methods have only signatures. Write the bodies in sklad.cpp with full names Sklad::pridej, Sklad::celkem and Sklad::druhu. The same goods add up into one kind."),
            [("Kodex: Více souborů, .h/.cpp.", "Codex: Multiple files."),
             ("Podpis opiš z hlavičky a před jméno metody dej Sklad::. Slovo const na konci k podpisu patří také.", "Copy the signature from the header and put Sklad:: before the method's name. The const at the end is part of the signature too."),
             ("pridej: projdi nazvy_; když zboží najdeš, přičti kusy, jinak přidej nový záznam.", "pridej: scan nazvy_; if found, add the pieces, otherwise push a new entry.")]),
        q11({
            "id": "r11_boss", "giver": "mayor", "main": True, "concepts": ["multi_file", "linking", "include_guards"],
            "starter_code": files(main_cpp=exam_main, statistika_h=exam_h_start, statistika_cpp=exam_cpp_start),
            "constraints": {"files": [
                {"file": "statistika.h", "contains_any": ["#pragma once", "#ifndef"], "message": "hlavička potřebuje #pragma once nebo include guard"},
                {"file": "statistika.h", "contains_any": ["namespace stat"], "message": "deklarace patří do namespace stat"},
                {"file": "statistika.cpp", "contains_any": ["#include \"statistika.h\""], "message": "statistika.cpp má vložit svou hlavičku"}]},
            "tests": [
                {"input": "3 9 4 8\n", "expect_output": "24\n9\n2\n", "visible": True},
                {"input": "5\n", "expect_output": "5\n5\n0\n", "visible": False, "category": "jedno číslo"},
                {"input": "-4 -1 -7\n", "expect_output": "-12\n-1\n1\n", "visible": False, "category": "záporná čísla"},
                {"input": "", "expect_output": "", "expect_exit": 1, "visible": False, "category": "žádná data"},
                {"input": "1 2\n", "expect_output": "3\n2\n1\n", "visible": False, "category": "průměr není celé číslo"},
            ],
            "rewards": {"xp": 450, "gold": 220, "unlocks": ["flag:city_of_headers_done"], "items": [{"slot": "wand", "tier": "epic"}]},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r11_q07"],
            "solution": files(main_cpp=exam_main, statistika_h=exam_h, statistika_cpp=exam_cpp),
        }, ("Zkouška: projekt ze tří souborů", "Trial: a three-file project"),
            ("Starostka chce městskou statistiku jako samostatnou knihovnu: statistika.h (deklarace v namespace stat, #pragma once) a statistika.cpp (definice). main.cpp je hotový a nic v něm neměň. Funkce: soucet, maximum a nad_prumerem – kolik čísel je ostře větších než průměr.",
             "The mayor wants city statistics as a separate library: statistika.h (declarations in namespace stat, #pragma once) and statistika.cpp (definitions). main.cpp is done – don't change it. Functions: soucet, maximum and nad_prumerem – how many numbers are strictly greater than the average."),
            [("main.cpp už volá stat::soucet, stat::maximum a stat::nad_prumerem. Hlavička slibuje, že existují, a statistika.cpp je dodá. Pozor na samá záporná čísla a na průměr, který není celý.",
              "main.cpp already calls stat::soucet, stat::maximum and stat::nad_prumerem. The header promises they exist and statistika.cpp delivers them. Mind all-negative input and an average that is not whole."),
             ("Začni hlavičkou: ochrana proti dvojímu vložení, #include <vector> a tři deklarace v namespace stat. Definice pak musí být ve stejném namespace. Dělení celých čísel průměr usekne, ale porovnání x > součet / počet jde násobením upravit tak, aby se nedělilo vůbec.",
              "Start with the header: a guard against double inclusion, #include <vector> and three declarations in namespace stat. The definitions must sit in the same namespace. Whole number division cuts the average, but x > sum / count can be rearranged by multiplying so that nothing is divided."),
             ("// statistika.h\n#pragma once\n#include <vector>\nnamespace stat {\nint soucet(const std::vector<int>& v);\n// TODO: zbylé dvě deklarace\n}\n\n// statistika.cpp\n#include \"statistika.h\"\nnamespace stat {\nint soucet(const std::vector<int>& v) { /* TODO */ }\nint maximum(const std::vector<int>& v) {\n    int m = /* TODO: čím začít, když jsou všechna čísla záporná? */;\n    // TODO\n}\nint nad_prumerem(const std::vector<int>& v) { /* TODO: porovnání bez dělení */ }\n}",
              "// statistika.h\n#pragma once\n#include <vector>\nnamespace stat {\nint soucet(const std::vector<int>& v);\n// TODO: the other two declarations\n}\n\n// statistika.cpp\n#include \"statistika.h\"\nnamespace stat {\nint soucet(const std::vector<int>& v) { /* TODO */ }\nint maximum(const std::vector<int>& v) {\n    int m = /* TODO: what to start with when all numbers are negative? */;\n    // TODO\n}\nint nad_prumerem(const std::vector<int>& v) { /* TODO: a comparison without division */ }\n}")]),
    ]

    codex = [
        {"id": "multi_file", "title": ("Více souborů, .h/.cpp", "Multiple files"),
         "text": ("Větší program se dělí do souborů: hlavička (.h) obsahuje deklarace – co existuje (podpisy funkcí se středníkem, definice tříd a struktur) – a .cpp obsahuje definice – jak to funguje (těla funkcí, metody Trida::metoda). Kdo chce funkci použít, vloží hlavičku: #include \"mesto.h\" (uvozovky = soubor projektu, <> = standardní knihovna). Každý .cpp se překládá samostatně a linker pak přeložené části spojí: g++ main.cpp mesto.cpp -o program.",
                  "A larger program is split into files: a header (.h) holds declarations – what exists (function signatures with ;, class and struct definitions) – and a .cpp holds definitions – how it works (function bodies, Class::method). Whoever uses a function includes the header: #include \"mesto.h\" (quotes = project file, <> = standard library). Each .cpp compiles separately and the linker joins the parts: g++ main.cpp mesto.cpp -o program."),
         "example": "// mesto.h\n#pragma once\nint dane(int prijem);\n\n// mesto.cpp\n#include \"mesto.h\"\nint dane(int prijem) { return prijem / 10; }",
         "mistake": ("#include \"mesto.cpp\" – vkládá se hlavička, ne .cpp (jinak vznikne dvojí definice).", "#include \"mesto.cpp\" – include the header, not the .cpp (or you get duplicate definitions)."),
         "note": ("", "")},
        {"id": "include_guards", "title": ("Include guards, #pragma once", "Include guards"),
         "text": ("#include doslova vloží text souboru. Když se jedna hlavička dostane do .cpp dvakrát (přímo i přes jinou hlavičku), definice struktur a tříd v ní by vznikly dvakrát – chyba redefinition. Proto má každá hlavička na začátku #pragma once, nebo klasický include guard: #ifndef BRANA_H / #define BRANA_H / … / #endif. Obojí zajistí, že se obsah v jednom .cpp vloží jen jednou.",
                  "#include literally pastes the file. If one header reaches a .cpp twice (directly and through another header), its struct and class definitions would appear twice – a redefinition error. So every header starts with #pragma once, or a classic include guard: #ifndef BRANA_H / #define BRANA_H / … / #endif. Both make sure the content is pasted only once per .cpp."),
         "example": "#ifndef BRANA_H\n#define BRANA_H\nstruct Brana { int sirka; int vyska; };\n#endif",
         "mistake": ("Myslet si, že #pragma once brání dvojí definici v celém programu – chrání jen jeden .cpp; funkce s tělem v hlavičce potřebuje inline.", "Thinking #pragma once prevents duplicates across the whole program – it protects one .cpp only; a function body in a header needs inline."),
         "note": ("", "")},
        {"id": "linking", "title": ("Deklarace vs. definice, linkování", "Declarations and linking"),
         "text": ("Deklarace říká „tohle existuje“, definice to vytváří. Deklarovat smíš kolikrát chceš, definovat jen jednou v celém programu (pravidlo jedné definice, ODR). Linker hledá ke každému použití právě jednu definici: když žádná není, hlásí undefined reference, když jsou dvě, multiple definition. Výjimky: inline funkce, šablony a třídy smí být definované v hlavičce. Funkce, která má zůstat jen v jednom souboru, dostane static nebo anonymní namespace { … } – pak se jména z různých souborů nepletou.",
                  "A declaration says 'this exists', a definition creates it. You may declare as often as you like but define only once in the whole program (the one-definition rule, ODR). The linker looks for exactly one definition per use: none → undefined reference, two → multiple definition. Exceptions: inline functions, templates and classes may be defined in headers. A function meant for one file only gets static or an anonymous namespace { … } – then names from different files don't clash."),
         "example": "// pekari.cpp\nstatic int zaokrouhli(int x) {   // jen pro tento soubor\n    return (x + 9) / 10 * 10;\n}",
         "mistake": ("Tělo funkce v hlavičce bez inline – projde překlad, ale linker najde definic víc.", "A function body in a header without inline – compiles, but the linker finds several definitions."),
         "note": ("", "")},
    ]

    dialogs = {
        "mayor": [
            {"id": "start", "if_not": "quest_started:r11_main",
             "cs": "Vítej v Městě Hlaviček! Jsem starostka Ota. Každá čtvrť je jeden soubor a ulice mezi nimi jsou #include. Pomůžeš nám, aby si čtvrti rozuměly?",
             "en": "Welcome to the City of Headers! I'm Mayor Ota. Each district is one file and the streets between them are #includes. Will you help the districts understand each other?",
             "choices": [{"cs": "Pomůžu.", "en": "I will.", "action": "start_quest:r11_main", "next": ""},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r11_main&!boss_ready:r11_boss", "boss": "r11_boss",
             "cs": "Město děkuje. Na zkoušku ale ještě potřebuješ ovládat: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The city thanks you. For the trial you still need to master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r11_main",
             "cs": "Čtvrti spolu mluví a linker je spojí. Teď zkouška: městská statistika jako projekt ze tří souborů.",
             "en": "The districts talk and the linker joins them. Now the trial: city statistics as a three-file project.",
             "choices": [{"cs": "Ukaž zadání.", "en": "Show the task.", "action": "complete_quest:r11_main;start_quest:r11_boss;open_quest:r11_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r11_main",
             "cs": "Notářka, strážný, mostař a zeměměřička tě čekají. Podívej se do deníku (J).", "en": "The notary, watchman, bridgekeeper and surveyor are waiting. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r11_boss",
             "cs": "Zkouška čeká v deníku (J). main.cpp nech, jak je – piš hlavičku a .cpp.",
             "en": "The trial is in your journal (J). Leave main.cpp as is – write the header and the .cpp."},
            {"id": "done", "if": "quest_done:r11_boss",
             "cs": "Město má svou knihovnu. Za branou na východě začínají Sklady STL – tam se počítá, jak rychle co najdeš.",
             "en": "The city has its library. Beyond the east gate begin the STL Warehouses – there it counts how fast you find things."},
        ],
        "notary": [{"id": "idle", "if": "quest_done:r11_q03", "cs": "Deklarace v hlavičkách, definice v .cpp – a každá jen jednou.", "en": "Declarations in headers, definitions in .cpp – each only once."}],
        "watchman": [{"id": "idle", "if": "quest_done:r11_q02", "cs": "Brána se staví jen jednou. #pragma once hlídá.", "en": "The gate is built only once. #pragma once keeps watch."}],
        "bridgekeeper": [{"id": "idle", "if": "quest_done:r11_q06", "cs": "Most drží a cechovní tajemství zůstala v cechách.", "en": "The bridge holds and guild secrets stayed in the guilds."}],
        "surveyor": [{"id": "idle", "if": "quest_done:r11_q07", "cs": "Sever, jih i sklad mají své místo na mapě.", "en": "North, south and the store each have their place on the map."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS: dict = {}

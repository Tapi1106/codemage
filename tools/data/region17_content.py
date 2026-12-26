"""2. dějství, Finále 2 – Mistrovské dílo (M12): questy, Kodex a dialogy. Ve Stromu Znalostí sloupec "finale2", ve hře region 17.

Volá ho tools/data/region1_content.py. DESIGN_ONBOARDING §14.3: „hráč samostatně vytvoří vlastní projekt podle zadání
(správce inventáře) s více soubory, třídami, STL, smart pointery, testy a CMake – projekt projde sadou testů a kontrolou
kvality“. Kontrola kvality = testy chování + unit testy (doctest) + -Werror + sanitizer (kde je) + pravidla souborů.
Dílo vzniká ve třech krocích (pojem masterwork potřebuje 3 questy): předměty (hierarchie tříd), testy inventáře
(ověřené mutanty) a celé dílo z kostry.
"""
from __future__ import annotations

FM = "// ===== soubor: %s =====\n"


def files(*pairs) -> str:
    return "".join(FM % name + body + ("\n" if not body.endswith("\n") else "") for name, body in pairs)


DT_MAIN = "#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN\n#include \"doctest.h\"\n"

PREDMET_H = r'''#pragma once
#include <string>
#include <utility>

class Predmet {
public:
    explicit Predmet(std::string jmeno) : jmeno_(std::move(jmeno)) {}
    virtual ~Predmet() = default;
    const std::string& jmeno() const { return jmeno_; }
    virtual int cena() const = 0;
    virtual std::string popis() const = 0;

private:
    std::string jmeno_;
};

class Zbran : public Predmet {
public:
    Zbran(std::string jmeno, int utok);
    int cena() const override;
    std::string popis() const override;

private:
    int utok_;
};

class Lektvar : public Predmet {
public:
    Lektvar(std::string jmeno, int sila);
    int cena() const override;
    std::string popis() const override;

private:
    int sila_;
};
'''

PREDMET_CPP = r'''#include "predmet.h"

Zbran::Zbran(std::string jmeno, int utok) : Predmet(std::move(jmeno)), utok_(utok) {}

int Zbran::cena() const {
    return utok_ * 10;
}

std::string Zbran::popis() const {
    return "zbran " + jmeno() + " (utok " + std::to_string(utok_) + ")";
}

Lektvar::Lektvar(std::string jmeno, int sila) : Predmet(std::move(jmeno)), sila_(sila) {}

int Lektvar::cena() const {
    return sila_ * 3 + 5;
}

std::string Lektvar::popis() const {
    return "lektvar " + jmeno() + " (sila " + std::to_string(sila_) + ")";
}
'''

INVENTAR_H = r'''#pragma once
#include <cstddef>
#include <memory>
#include <optional>
#include <string>
#include <string_view>
#include <vector>
#include "predmet.h"

class Inventar {
public:
    void pridej(std::unique_ptr<Predmet> p);
    // Prodá první předmět toho jména a vrátí jeho cenu; když tam není, vrátí std::nullopt.
    std::optional<int> prodej(std::string_view jmeno);
    int hodnota() const;
    std::size_t pocet() const;
    std::vector<std::string> seznam() const;   // popisy v pořadí přidání

private:
    std::vector<std::unique_ptr<Predmet>> predmety_;
};
'''

INVENTAR_CPP = r'''#include "inventar.h"
#include <algorithm>

void Inventar::pridej(std::unique_ptr<Predmet> p) {
    predmety_.push_back(std::move(p));
}

std::optional<int> Inventar::prodej(std::string_view jmeno) {
    auto it = std::ranges::find_if(predmety_, [jmeno](const auto& p) { return p->jmeno() == jmeno; });
    if (it == predmety_.end()) return std::nullopt;
    int cena = (*it)->cena();
    predmety_.erase(it);
    return cena;
}

int Inventar::hodnota() const {
    int soucet = 0;
    for (const auto& p : predmety_) soucet += p->cena();
    return soucet;
}

std::size_t Inventar::pocet() const {
    return predmety_.size();
}

std::vector<std::string> Inventar::seznam() const {
    std::vector<std::string> out;
    for (const auto& p : predmety_) out.push_back(p->popis());
    return out;
}
'''

INVENTAR_TESTS = DT_MAIN + r'''#include <memory>
#include "inventar.h"

TEST_CASE("ceny předmětů") {
    CHECK(Zbran("mec", 7).cena() == 70);
    CHECK(Lektvar("elixir", 4).cena() == 17);
}

TEST_CASE("prodej") {
    Inventar inv;
    inv.pridej(std::make_unique<Zbran>("mec", 7));
    inv.pridej(std::make_unique<Lektvar>("voda", 1));
    CHECK(inv.hodnota() == 78);
    CHECK(inv.prodej("mec") == 70);
    CHECK(inv.pocet() == 1u);
    CHECK(inv.hodnota() == 8);
    CHECK_FALSE(inv.prodej("stit").has_value());
}
'''

MAIN_CPP = r'''#include <iostream>
#include <memory>
#include <optional>
#include <sstream>
#include <string>
#include "inventar.h"

std::optional<int> cislo(const std::string& s) {
    try {
        std::size_t pouzito = 0;
        int v = std::stoi(s, &pouzito);
        if (pouzito != s.size() || v < 1 || v > 1000) return std::nullopt;
        return v;
    } catch (const std::exception&) {
        return std::nullopt;
    }
}

int main() {
    Inventar inv;
    std::string radek;
    while (std::getline(std::cin, radek)) {
        std::istringstream in(radek);
        std::string prikaz, jmeno, hodnota, navic;
        if (!(in >> prikaz)) continue;
        if (prikaz == "zbran" || prikaz == "lektvar") {
            std::optional<int> h;
            if (in >> jmeno >> hodnota && !(in >> navic)) h = cislo(hodnota);
            if (!h) {
                std::cout << "chyba: neplatny prikaz\n";
            } else if (prikaz == "zbran") {
                inv.pridej(std::make_unique<Zbran>(jmeno, *h));
            } else {
                inv.pridej(std::make_unique<Lektvar>(jmeno, *h));
            }
        } else if (prikaz == "prodej" && in >> jmeno && !(in >> navic)) {
            if (auto c = inv.prodej(jmeno)) {
                std::cout << "prodano " << jmeno << " za " << *c << "\n";
            } else {
                std::cout << "chyba: " << jmeno << " neni v inventari\n";
            }
        } else if (prikaz == "seznam" && !(in >> navic)) {
            if (inv.pocet() == 0) std::cout << "inventar je prazdny\n";
            for (const auto& p : inv.seznam()) std::cout << p << "\n";
        } else if (prikaz == "hodnota" && !(in >> navic)) {
            std::cout << "hodnota: " << inv.hodnota() << "\n";
        } else {
            std::cout << "chyba: neplatny prikaz\n";
        }
    }
    return 0;
}
'''

CMAKE_OK = r'''cmake_minimum_required(VERSION 3.20)
project(MistrovskeDilo CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(dilo predmet.cpp inventar.cpp)
add_executable(inventar main.cpp)
target_link_libraries(inventar PRIVATE dilo)
add_executable(testy testy.cpp)
target_link_libraries(testy PRIVATE dilo)

enable_testing()
add_test(NAME testy COMMAND testy)
'''

SPEC = r'''// MISTROVSKÉ DÍLO – správce inventáře. Příkazy ze vstupu (jeden na řádek, prázdné řádky přeskoč):
//   zbran <jmeno> <utok>     – přidá zbraň, cena = utok * 10, popis "zbran <jmeno> (utok <utok>)"
//   lektvar <jmeno> <sila>   – přidá lektvar, cena = sila * 3 + 5, popis "lektvar <jmeno> (sila <sila>)"
//   prodej <jmeno>           – prodá PRVNÍ předmět toho jména: "prodano <jmeno> za <cena>"
//                              není-li v inventáři: "chyba: <jmeno> neni v inventari"
//   seznam                   – popisy v pořadí přidání, každý na řádek; prázdný inventář: "inventar je prazdny"
//   hodnota                  – "hodnota: <součet cen>"
// Cokoli jiného (neznámý příkaz, chybějící nebo přebývající slovo, číslo mimo 1–1000, nečíslo):
//   "chyba: neplatny prikaz". Program nesmí spadnout ani nic ztratit (paměť hlídá sanitizer, kde je).
//
// Kontrola kvality: překlad s -Werror, třídy Predmet/Zbran/Lektvar v predmet.h/.cpp, Inventar s
// std::vector<std::unique_ptr<Predmet>> v inventar.h/.cpp, testy (doctest, aspoň 5 CHECK) v testy.cpp,
// CMakeLists.txt se dvěma programy (aplikace s main.cpp a testy s testy.cpp), C++20. Žádné new/delete.
'''


def build(quest, tr) -> dict:
    p17 = {"phase": 8, "region": 17, "type": "native"}

    def q17(d: dict, *rest):
        return quest({**p17, **d}, *rest)

    items_main = r'''#include <iostream>
#include <memory>
#include <string>
#include <vector>
#include "predmet.h"

int main() {
    std::vector<std::unique_ptr<Predmet>> truhla;
    std::string typ, jmeno;
    int hodnota;
    while (std::cin >> typ >> jmeno >> hodnota) {
        if (typ == "zbran") {
            truhla.push_back(std::make_unique<Zbran>(jmeno, hodnota));
        } else {
            truhla.push_back(std::make_unique<Lektvar>(jmeno, hodnota));
        }
    }
    int celkem = 0;
    for (const auto& p : truhla) {
        std::cout << p->popis() << " = " << p->cena() << "\n";   // virtuální volání: Zbran, nebo Lektvar?
        celkem += p->cena();
    }
    std::cout << "celkem: " << celkem << "\n";
    return 0;
}
'''
    items_h_start = r'''#pragma once
#include <string>

// TODO: abstraktní třída Predmet
//   – konstruktor se jménem, const std::string& jmeno() const
//   – virtual int cena() const = 0;  virtual std::string popis() const = 0;  virtuální destruktor
// TODO: class Zbran : public Predmet   (utok;  cena = utok * 10;  popis "zbran <jmeno> (utok <utok>)")
// TODO: class Lektvar : public Predmet (sila;  cena = sila * 3 + 5;  popis "lektvar <jmeno> (sila <sila>)")
'''
    items_cpp_start = "#include \"predmet.h\"\n\n// TODO: definice metod Zbran a Lektvar\n"
    pred_rules = [
        {"file": "predmet.h", "matches": r"virtual\s+~\s*Predmet", "message": "Predmet potřebuje virtuální destruktor (mažou se přes ukazatel na předka)"},
        {"file": "predmet.h", "matches": r"virtual\s+int\s+cena\s*\(\s*\)\s*const\s*=\s*0", "message": "cena() má být čistě virtuální: virtual int cena() const = 0;"},
        {"file": "predmet.h", "matches": r"class\s+Zbran\s*(final\s*)?:\s*public\s+Predmet", "message": "Zbran dědí veřejně z Predmet"},
        {"file": "predmet.h", "matches": r"class\s+Lektvar\s*(final\s*)?:\s*public\s+Predmet", "message": "Lektvar dědí veřejně z Predmet"},
    ]

    tests_start = DT_MAIN + "#include <memory>\n#include \"inventar.h\"\n\n// TODO: testy – ceny předmětů, prodej (vrácená cena, počet a hodnota potom), prodej neexistujícího\n"
    mutant_potion = PREDMET_CPP.replace("return sila_ * 3 + 5;", "return sila_ * 3;")
    mutant_sell = INVENTAR_CPP.replace("    predmety_.erase(it);\n", "")
    no_new = ["new ", "delete "]

    def inv_project(tests: str) -> str:
        return files(("testy.cpp", tests), ("inventar.h", INVENTAR_H), ("inventar.cpp", INVENTAR_CPP), ("predmet.h", PREDMET_H), ("predmet.cpp", PREDMET_CPP))

    boss_main_start = "#include <iostream>\n#include \"inventar.h\"\n\n" + SPEC + "\nint main() {\n    return 0;\n}\n"
    boss_inv_h_start = "#pragma once\n#include \"predmet.h\"\n\n// TODO: class Inventar – předměty ve std::vector<std::unique_ptr<Predmet>>\n"
    boss_inv_cpp_start = "#include \"inventar.h\"\n\n// TODO: metody inventáře\n"
    boss_cmake_start = "cmake_minimum_required(VERSION 3.20)\nproject(MistrovskeDilo CXX)\n\n# TODO: C++20, program s main.cpp a program testy s testy.cpp (oba potřebují predmet.cpp a inventar.cpp)\n"
    boss_tests_start = DT_MAIN + "#include \"inventar.h\"\n\n// TODO: aspoň 5 CHECK\n"
    app = ["main.cpp", "predmet.cpp", "inventar.cpp"]
    unit = ["testy.cpp", "predmet.cpp", "inventar.cpp"]

    def boss_project(main, inv_h, inv_cpp, pred_h, pred_cpp, tests, cmake) -> str:
        return files(("main.cpp", main), ("inventar.h", inv_h), ("inventar.cpp", inv_cpp), ("predmet.h", pred_h), ("predmet.cpp", pred_cpp),
                     ("testy.cpp", tests), ("CMakeLists.txt", cmake))

    t_errors_in = "seznam\nprodej stit\nkouzlo x 5\nzbran luk\nzbran luk 0\nzbran luk 1001\nzbran luk abc\nzbran luk 5 navic\nprodej\nseznam x\nhodnota\n"
    t_errors_out = "inventar je prazdny\nchyba: stit neni v inventari\n" + "chyba: neplatny prikaz\n" * 8 + "hodnota: 0\n"

    quests = [
        q17({
            "id": "r17_main", "type": "talk", "giver": "grandmaster", "main": True,
            "requires": ["r17_q01", "r17_q02"],
            "rewards": {"xp": 400, "gold": 200},
        }, ("Mistrovské dílo", "The Masterwork"),
            ("Rada mágů zasedá v Síni Mistrů. Kdo chce titul Arcimág C++, předloží Mistrovské dílo: celý program od návrhu tříd po testy a recept CMake, který projde přísnou kontrolou kvality. Mistrová Vela ti pomůže s prvními díly – zbytek je na tobě.",
             "The Council of Mages sits in the Hall of Masters. Whoever seeks the title Archmage of C++ presents a Masterwork: a whole program from class design to tests and a CMake recipe, passing a strict quality check. Artisan Vela helps with the first pieces – the rest is yours."),
            []),
        q17({
            "id": "r17_q01", "giver": "artisan", "concepts": ["masterwork", "virtual", "inheritance", "smart_pointers", "warnings"],
            "starter_code": files(("predmet.h", items_h_start), ("predmet.cpp", items_cpp_start), ("main.cpp", items_main)),
            "constraints": {"werror": True, "sanitize": True, "files": pred_rules},
            "tests": [
                {"input": "zbran mec 7\nlektvar elixir 4\n", "expect_output": "zbran mec (utok 7) = 70\nlektvar elixir (sila 4) = 17\ncelkem: 87\n", "visible": True},
                {"input": "", "expect_output": "celkem: 0\n", "visible": False, "category": "prázdná truhla"},
                {"input": "lektvar a 1\nlektvar b 2\nzbran c 3\n", "expect_output": "lektvar a (sila 1) = 8\nlektvar b (sila 2) = 11\nzbran c (utok 3) = 30\ncelkem: 49\n", "visible": False, "category": "víc předmětů"},
            ],
            "rewards": {"xp": 80, "gold": 40},
            "solution": files(("predmet.h", PREDMET_H), ("predmet.cpp", PREDMET_CPP), ("main.cpp", items_main)),
        }, ("Dílo 1: předměty", "Masterwork 1: items"),
            ("Každý předmět má jméno, cenu a popis – ale zbraň a lektvar je počítají jinak. Navrhni abstraktní třídu Predmet s čistě virtuálními metodami a virtuálním destruktorem a dva potomky. main.cpp je hotový: drží předměty ve vectoru unique_ptr<Predmet> a volá je přes ukazatel na předka.",
             "Every item has a name, price and description – but weapons and potions compute them differently. Design an abstract class Predmet with pure virtual methods and a virtual destructor, plus two derived classes. main.cpp is done: it keeps items in a vector of unique_ptr<Predmet> and calls them through the base pointer."),
            [("Kodex: Mistrovské dílo.", "Codex: Masterwork."),
             ("Bez virtuálního destruktoru by unique_ptr<Predmet> zavolal jen ~Predmet – sanitizer by to poznal.", "Without a virtual destructor unique_ptr<Predmet> would only call ~Predmet – the sanitizer would notice."),
             ("class Predmet {\npublic:\n    virtual ____ = default;\n    virtual int cena() const ____;\n    // TODO: jméno a popis\n};\nclass Zbran : public ____ { /* TODO: konstruktor a metody s override */ };", "class Predmet {\npublic:\n    virtual ____ = default;\n    virtual int cena() const ____;\n    // TODO: name and description\n};\nclass Zbran : public ____ { /* TODO: constructor and methods with override */ };")]),
        q17({
            "id": "r17_q02", "giver": "artisan", "concepts": ["masterwork", "unit_tests"], "bundled": ["doctest.h"],
            "starter_code": inv_project(tests_start),
            "constraints": {"werror": True, "files": [{"file": "testy.cpp", "matches": r"(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)",
                                                       "message": "napiš aspoň 4 kontroly (CHECK)"}]},
            "tests": [
                {"input": "", "expect_contains": "Status: SUCCESS!", "visible": True, "category": "tvoje testy na správném inventáři"},
                {"input": "", "mutant": {"predmet.cpp": mutant_potion}, "visible": True, "category": "chyba: cena lektvaru",
                 "message": "Tvoje testy neodhalily lektvar, který zapomene +5 v ceně. Otestuj cenu lektvaru."},
                {"input": "", "mutant": {"inventar.cpp": mutant_sell}, "visible": True, "category": "chyba: prodej nic neodebere",
                 "message": "Tvoje testy neodhalily prodej, který předmět v inventáři nechá. Po prodeji zkontroluj pocet() nebo hodnota()."},
            ],
            "rewards": {"xp": 80, "gold": 40},
            "prerequisites": ["r17_q01"],
            "solution": inv_project(INVENTAR_TESTS),
        }, ("Dílo 2: testy inventáře", "Masterwork 2: inventory tests"),
            ("Mistrová Vela dokončila inventář (inventar.h a .cpp). Než na něj Rada spolehne, napiš k němu testy – a Rada je pustí proti dvěma pokaženým verzím. Dobré testy obě odhalí. Metoda pocet() vrací číslo bez znaménka, proto ho porovnávej s 1u, ne s 1. A CHECK_FALSE(…) projde, když podmínka neplatí.",
             "Artisan Vela finished the inventory (inventar.h and .cpp). Before the Council relies on it, write tests for it – the Council runs them against two broken versions. Good tests catch both. pocet() returns an unsigned number, so compare it with 1u, not 1. And CHECK_FALSE(…) passes when the condition is false."),
            [("Kodex: Unit testy.", "Codex: Unit tests."),
             ("U každé metody si řekni, co by pokažená verze udělala jinak, a napiš kontrolu, která ten rozdíl uvidí. Prodej se pozná i podle toho, co v inventáři zbylo.", "For each method ask what a broken version would do differently and write a check that sees the difference. A sale also shows in what's left in the inventory."),
             ("Inventar inv;\ninv.pridej(std::make_unique<Lektvar>(\"voda\", 1));\nCHECK(inv.hodnota() == ____);\nCHECK(inv.prodej(\"voda\") == ____);\n// TODO: co má po prodeji vrátit pocet() a co prodej podruhé?", "Inventar inv;\ninv.pridej(std::make_unique<Lektvar>(\"voda\", 1));\nCHECK(inv.hodnota() == ____);\nCHECK(inv.prodej(\"voda\") == ____);\n// TODO: what should pocet() return after the sale, and what a second sale?")]),
        q17({
            "id": "r17_boss", "giver": "grandmaster", "main": True, "concepts": ["masterwork", "cmake", "unit_tests", "smart_pointers", "error_handling"],
            "bundled": ["doctest.h"],
            "starter_code": boss_project(boss_main_start, boss_inv_h_start, boss_inv_cpp_start, PREDMET_H, PREDMET_CPP, boss_tests_start, boss_cmake_start),
            "constraints": {"werror": True, "sanitize": True, "files": pred_rules + [
                {"file": "inventar.h", "matches": r"std::vector\s*<\s*std::unique_ptr\s*<\s*Predmet\s*>\s*>", "message": "Inventar drží předměty ve std::vector<std::unique_ptr<Predmet>>"},
                {"file": "inventar.cpp", "forbid": no_new, "message": "žádné new/delete – vlastnictví řeší unique_ptr"},
                {"file": "main.cpp", "forbid": no_new, "message": "žádné new/delete – použij std::make_unique"},
                {"file": "testy.cpp", "matches": r"(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)[\s\S]*(CHECK|REQUIRE)",
                 "message": "testy potřebují aspoň 5 kontrol (CHECK)"},
                {"file": "CMakeLists.txt", "matches": r"add_executable\s*\([^)]*\bmain\.cpp\b", "message": "CMakeLists.txt: program z main.cpp"},
                {"file": "CMakeLists.txt", "matches": r"add_executable\s*\([^)]*\btesty\.cpp\b", "message": "CMakeLists.txt: program testy z testy.cpp"},
                {"file": "CMakeLists.txt", "matches": r"(?i)(CMAKE_CXX_STANDARD\s+20|cxx_std_20)", "message": "CMakeLists.txt: C++20"},
            ]},
            "tests": [
                {"input": "zbran mec 7\nlektvar elixir 4\nseznam\nhodnota\nprodej mec\nhodnota\nseznam\n",
                 "expect_output": "zbran mec (utok 7)\nlektvar elixir (sila 4)\nhodnota: 87\nprodano mec za 70\nhodnota: 17\nlektvar elixir (sila 4)\n", "sources": app, "visible": True},
                {"input": t_errors_in, "expect_output": t_errors_out, "sources": app, "visible": True},
                {"input": "lektvar voda 1\nlektvar voda 2\nprodej voda\nseznam\n", "expect_output": "prodano voda za 8\nlektvar voda (sila 2)\n", "sources": app, "visible": False, "category": "stejná jména"},
                {"input": "\n\n   \nhodnota\n", "expect_output": "hodnota: 0\n", "sources": app, "visible": False, "category": "prázdné řádky"},
                {"input": "zbran a 1000\nzbran b 1000\nprodej b\nprodej a\nprodej a\nseznam\n", "expect_output": "prodano b za 10000\nprodano a za 10000\nchyba: a neni v inventari\ninventar je prazdny\n",
                 "sources": app, "visible": False, "category": "hranice a vyprodání"},
                {"input": "", "expect_contains": "Status: SUCCESS!", "sources": unit, "visible": True, "category": "tvoje unit testy (doctest)"},
            ],
            "rewards": {"xp": 1000, "gold": 500, "unlocks": ["flag:masterwork_done", "flag:act2_done"], "items": [{"slot": "amulet", "tier": "legendary"}]},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r17_q02"],
            "solution": boss_project(MAIN_CPP, INVENTAR_H, INVENTAR_CPP, PREDMET_H, PREDMET_CPP, INVENTAR_TESTS, CMAKE_OK),
        }, ("Mistrovské dílo", "The Masterwork"),
            ("Teď sám: správce inventáře podle zadání v main.cpp. Předměty z Díla 1 máš, zbytek napiš – Inventar, celý program se všemi chybovými stavy, unit testy a CMakeLists.txt se dvěma programy. Rada překládá s -Werror, hlídá paměť sanitizerem a pustí na tvůj program vlastní testy.",
             "Now on your own: an inventory manager per the spec in main.cpp. You have the items from Masterwork 1; write the rest – Inventar, the whole program with every error case, unit tests and a CMakeLists.txt with two programs. The Council compiles with -Werror, guards memory with a sanitizer and runs its own tests on your program."),
            [("Rozděl si dílo na části, které jdou zkoušet zvlášť: třída Inventar, čtení příkazů v main, testy a CMakeLists.txt. Předměty už máš hotové. Nejvíc testů míří na neplatné příkazy.",
              "Split the work into parts you can try separately: the Inventar class, reading commands in main, the tests and CMakeLists.txt. The items are already done. Most tests target invalid commands."),
             ("Začni třídou Inventar a hned k ní piš testy. Drží vektor unique_ptr, takže předmět do něj musíš přesunout. Prodej, který se nemusí povést, dobře vyjádří std::optional. Teprve potom piš main: čti po řádcích a příkaz přijmi, jen když sedí počet slov i rozsah čísla.",
              "Start with the Inventar class and write its tests along the way. It holds a vector of unique_ptr, so an item has to be moved in. A sale that may fail is well expressed by std::optional. Only then write main: read line by line and accept a command only when the word count and the number's range fit."),
             ("class Inventar {\npublic:\n    void pridej(std::unique_ptr<Predmet> p);\n    std::optional<int> prodej(std::string_view jmeno);   // cena, nebo nic\n    // TODO: hodnota, počet a popisy\nprivate:\n    std::vector<std::unique_ptr<Predmet>> predmety_;\n};\n\n// prodej: TODO: najdi první shodu, zapamatuj si cenu, teprve pak předmět odeber\n\n// main:\nwhile (std::getline(std::cin, radek)) {\n    std::istringstream in(radek);\n    if (!(in >> prikaz)) continue;\n    if (prikaz == \"zbran\" || prikaz == \"lektvar\") { /* TODO */ }\n    else if (prikaz == \"prodej\") { /* TODO */ }\n    // TODO: seznam, hodnota a všechno neplatné\n}\n\n# CMakeLists.txt\nadd_library(dilo predmet.cpp inventar.cpp)\n# TODO: C++20 a dva programy, oba propojené s knihovnou dilo",
              "class Inventar {\npublic:\n    void pridej(std::unique_ptr<Predmet> p);\n    std::optional<int> prodej(std::string_view jmeno);   // the price, or nothing\n    // TODO: value, count and descriptions\nprivate:\n    std::vector<std::unique_ptr<Predmet>> predmety_;\n};\n\n// prodej: TODO: find the first match, remember its price, only then remove the item\n\n// main:\nwhile (std::getline(std::cin, radek)) {\n    std::istringstream in(radek);\n    if (!(in >> prikaz)) continue;\n    if (prikaz == \"zbran\" || prikaz == \"lektvar\") { /* TODO */ }\n    else if (prikaz == \"prodej\") { /* TODO */ }\n    // TODO: seznam, hodnota and everything invalid\n}\n\n# CMakeLists.txt\nadd_library(dilo predmet.cpp inventar.cpp)\n# TODO: C++20 and two programs, both linked with the dilo library")]),
    ]

    codex = [
        {"id": "masterwork", "title": ("Mistrovské dílo", "Masterwork"),
         "text": ("Skutečný program se skládá ze všeho najednou: návrh tříd (co je společné → předek s virtuálními metodami), vlastnictví (kdo objekt maže → unique_ptr), vhodné kontejnery a algoritmy, ošetření špatného vstupu, rozdělení do souborů, recept CMake a testy. Postup: 1) přečti zadání a napiš si příklady vstupu a výstupu, 2) navrhni třídy a hlavičky, 3) napiš testy, 4) implementuj po malých krocích a průběžně překládej, 5) zapni -Wall -Wextra -Werror a sanitizer.",
                  "A real program combines everything: class design (what's shared → a base with virtual methods), ownership (who deletes → unique_ptr), suitable containers and algorithms, handling bad input, splitting into files, a CMake recipe and tests. Steps: 1) read the spec and write example inputs and outputs, 2) design classes and headers, 3) write tests, 4) implement in small steps, compiling as you go, 5) enable -Wall -Wextra -Werror and a sanitizer."),
         "example": "Inventar inv;\ninv.pridej(std::make_unique<Zbran>(\"mec\", 7));\nif (auto cena = inv.prodej(\"mec\")) {\n    std::cout << \"prodano za \" << *cena << \"\\n\";\n}",
         "mistake": ("Psát celý program najednou a poprvé ho přeložit na konci – chyby se pak hledají hodinu.", "Writing the whole program at once and compiling it for the first time at the end – then bug hunting takes an hour."),
         "note": ("Co dál po hře: vlákna (std::thread, std::jthread), síť, herní enginy (Godot, Unreal), Qt pro okenní aplikace – a vlastní projekty. Reference: cppreference.com.",
                  "What next after the game: threads (std::thread, std::jthread), networking, game engines (Godot, Unreal), Qt for desktop apps – and your own projects. Reference: cppreference.com.")},
    ]

    dialogs = {
        "grandmaster": [
            {"id": "start", "if_not": "quest_started:r17_main",
             "cs": "Došel jsi až do Síně Mistrů. Rada tě vyslechne – ale titul Arcimág C++ se nedává za slova. Předložíš Mistrovské dílo?",
             "en": "You've reached the Hall of Masters. The Council will hear you – but the title Archmage of C++ isn't given for words. Will you present a Masterwork?",
             "choices": [{"cs": "Předložím.", "en": "I will.", "action": "start_quest:r17_main", "next": ""},
                         {"cs": "Ještě ne.", "en": "Not yet.", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r17_main&!boss_ready:r17_boss", "boss": "r17_boss",
             "cs": "Rada tě ještě nepřijme. Potřebuješ ovládat: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The Council won't receive you yet. You need to master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r17_main",
             "cs": "Předměty i testy máš. Teď celé dílo – sám, od kostry po recept CMake.",
             "en": "You have the items and the tests. Now the whole work – on your own, from skeleton to CMake recipe.",
             "choices": [{"cs": "Začnu dílo.", "en": "I'll begin the work.", "action": "complete_quest:r17_main;start_quest:r17_boss;open_quest:r17_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r17_main",
             "cs": "Mistrová Vela ti připravila první díly. Podívej se do deníku (J).", "en": "Artisan Vela has the first pieces ready. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r17_boss",
             "cs": "Dílo čeká v deníku (J). Malé kroky, časté překlady – a testy napřed.", "en": "The work is in your journal (J). Small steps, frequent builds – and tests first."},
            {"id": "done", "if": "quest_done:r17_boss",
             "cs": "Rada uznává tvé Mistrovské dílo. Až zvládneš celý Strom Znalostí, ponese tvé jméno titul Arcimág C++. A Režim Mistra ti nabídne nové výzvy.",
             "en": "The Council recognises your Masterwork. Once you master the whole Tree of Knowledge, your name will carry the title Archmage of C++. And Master Mode offers new challenges."},
        ],
        "artisan": [{"id": "idle", "if": "quest_done:r17_q02", "cs": "Předměty drží tvar a testy hlídají. Zbytek díla je tvůj.", "en": "The items hold their shape and the tests stand guard. The rest of the work is yours."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS: dict = {}

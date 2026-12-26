"""2. dějství C++, Síň Mistrů (oblast 17): nepovinná cesta k Mistrovskému dílu, jeden program po modulech.

Hráč postaví vývěsku prací: návrh rozhraní → modul vývěsky s testy → modul příkazů → spojení a CMake → ukládání →
refaktoring. Každá šablona obsahuje hotové předchozí díly, takže jde navázat i po přeskočení. Program je schválně jiný než
správce inventáře z r17_boss, aby neprozradil jeho řešení. Nakonec úloha s otevřeným návrhem.
"""
from __future__ import annotations

from region17_content import DT_MAIN, files

BOARD_H = r'''#pragma once
#include <cstddef>
#include <string>
#include <vector>

struct Prace {
    int cislo = 0;         // čísluje se od 1 v pořadí přidání
    int dulezitost = 1;    // 1 až 5, 5 je nejdůležitější
    std::string popis;
    bool hotovo = false;
};

class Vyveska {
public:
    int pridej(int dulezitost, std::string popis);   // vrátí číslo nové práce
    bool dokonci(int cislo);                         // false: takové číslo není, nebo už je hotové
    std::vector<Prace> cekajici() const;             // nehotové, nejdůležitější první, při shodě nižší číslo
    const std::vector<Prace>& vse() const;           // všechny v pořadí přidání

private:
    std::vector<Prace> prace_;
};
'''

BOARD_CPP = r'''#include "vyveska.h"
#include <algorithm>
#include <utility>

int Vyveska::pridej(int dulezitost, std::string popis) {
    int cislo = static_cast<int>(prace_.size()) + 1;
    prace_.push_back(Prace{cislo, dulezitost, std::move(popis), false});
    return cislo;
}

bool Vyveska::dokonci(int cislo) {
    for (Prace& p : prace_) {
        if (p.cislo == cislo && !p.hotovo) {
            p.hotovo = true;
            return true;
        }
    }
    return false;
}

std::vector<Prace> Vyveska::cekajici() const {
    std::vector<Prace> out;
    for (const Prace& p : prace_) {
        if (!p.hotovo) out.push_back(p);
    }
    std::ranges::sort(out, [](const Prace& a, const Prace& b) {
        if (a.dulezitost != b.dulezitost) return a.dulezitost > b.dulezitost;
        return a.cislo < b.cislo;
    });
    return out;
}

const std::vector<Prace>& Vyveska::vse() const {
    return prace_;
}
'''

BOARD_CPP_START = r'''#include "vyveska.h"
#include <utility>

int Vyveska::pridej(int dulezitost, std::string popis) {
    int cislo = static_cast<int>(prace_.size()) + 1;
    prace_.push_back(Prace{cislo, dulezitost, std::move(popis), false});
    return cislo;
}

bool Vyveska::dokonci(int cislo) {
    // TODO: najdi nehotovou práci s tímto číslem a označ ji
    return cislo < 0;
}

std::vector<Prace> Vyveska::cekajici() const {
    // TODO: jen nehotové, seřazené podle popisu v hlavičce
    return prace_;
}

const std::vector<Prace>& Vyveska::vse() const {
    return prace_;
}
'''

BOARD_TESTS_START = DT_MAIN + r'''#include "vyveska.h"

TEST_CASE("přidání čísluje od jedné") {
    Vyveska v;
    CHECK(v.pridej(3, "oprav most") == 1);
    CHECK(v.pridej(5, "uhas ohen") == 2);
    CHECK(v.vse().size() == 2u);   // 2u je číslo bez znaménka, stejně jako size()
}

// TODO: TEST_CASE pro dokonci (neznámé číslo, první dokončení, druhé dokončení)
// TODO: TEST_CASE pro cekajici (pořadí, stejná důležitost, hotová práce zmizí)
'''

BOARD_TESTS = BOARD_TESTS_START.split("// TODO")[0] + r'''TEST_CASE("dokončení") {
    Vyveska v;
    v.pridej(3, "oprav most");
    CHECK_FALSE(v.dokonci(7));
    CHECK(v.dokonci(1));
    CHECK_FALSE(v.dokonci(1));
}

TEST_CASE("čekající práce") {
    Vyveska v;
    v.pridej(2, "a");
    v.pridej(5, "b");
    v.pridej(5, "c");
    v.pridej(1, "d");
    v.dokonci(4);
    auto c = v.cekajici();
    REQUIRE(c.size() == 3u);
    CHECK(c[0].popis == "b");
    CHECK(c[1].popis == "c");
    CHECK(c[2].popis == "a");
}
'''

DESIGN_MAIN = r'''#include <iostream>
#include "vyveska.h"

// Takhle se má vývěska používat. Podle toho navrhni vyveska.h.
int main() {
    Vyveska v;
    int most = v.pridej(3, "oprav most");      // důležitost a popis → číslo práce
    v.pridej(5, "uhas ohen");
    if (v.dokonci(most)) std::cout << "hotovo " << most << "\n";
    if (!v.dokonci(99)) std::cout << "99 neni\n";

    const Vyveska& jen_ke_cteni = v;           // i odtud musí jít zavolat cekajici() a vse()
    for (const Prace& p : jen_ke_cteni.cekajici()) {
        std::cout << "#" << p.cislo << " [" << p.dulezitost << "] " << p.popis << "\n";
    }
    std::cout << "celkem " << jen_ke_cteni.vse().size() << "\n";
    return 0;
}
'''
DESIGN_H_START = r'''#pragma once

// TODO: struct Prace – cislo, dulezitost, popis a hotovo (v tomto pořadí)
// TODO: class Vyveska – čtyři metody podle main.cpp a vyveska.cpp, data soukromá ve vectoru prace_
'''

COMMANDS_H = r'''#pragma once
#include <optional>
#include <string>

// Výčet: proměnná typu Druh má vždy právě jednu z těchto hodnot. Píše se Druh::Pridej.
enum class Druh { Pridej, Hotovo, Seznam };

struct Prikaz {
    Druh druh = Druh::Seznam;
    int cislo = 0;        // Pridej: důležitost 1 až 5, Hotovo: číslo práce (aspoň 1)
    std::string popis;    // jen Pridej, nesmí být prázdný
};

// "pridej 5 oprav most", "hotovo 2", "seznam". Cokoli jiného: std::nullopt.
std::optional<Prikaz> precti_prikaz(const std::string& radek);
'''
COMMANDS_START = r'''#include "prikazy.h"
#include <sstream>

// Příklad: zbytek řádku za prvním slovem, bez mezer na začátku:
//   std::string slovo, zbytek;
//   in >> slovo;
//   std::getline(in >> std::ws, zbytek);     // std::ws přeskočí mezery
std::optional<Prikaz> precti_prikaz(const std::string& radek) {
    std::istringstream in(radek);
    std::string slovo;
    in >> slovo;
    if (slovo == "seznam") return Prikaz{Druh::Seznam, 0, ""};
    // TODO: pridej a hotovo; slova navíc za seznam a hotovo jsou chyba
    return std::nullopt;
}
'''
COMMANDS_CPP = r'''#include "prikazy.h"
#include <sstream>

static std::optional<int> cislo(const std::string& s, int max) {
    try {
        std::size_t pouzito = 0;
        int v = std::stoi(s, &pouzito);
        if (pouzito != s.size() || v < 1 || v > max) return std::nullopt;
        return v;
    } catch (const std::exception&) {
        return std::nullopt;
    }
}

std::optional<Prikaz> precti_prikaz(const std::string& radek) {
    std::istringstream in(radek);
    std::string slovo, hodnota, zbytek;
    in >> slovo;
    if (slovo == "seznam") {
        if (in >> zbytek) return std::nullopt;
        return Prikaz{Druh::Seznam, 0, ""};
    }
    in >> hodnota;
    std::getline(in >> std::ws, zbytek);
    if (slovo == "pridej") {
        auto dulezitost = cislo(hodnota, 5);
        if (!dulezitost || zbytek.empty()) return std::nullopt;
        return Prikaz{Druh::Pridej, *dulezitost, zbytek};
    }
    if (slovo == "hotovo") {
        auto c = cislo(hodnota, 1000000);
        if (!c || !zbytek.empty()) return std::nullopt;
        return Prikaz{Druh::Hotovo, *c, ""};
    }
    return std::nullopt;
}
'''
COMMANDS_TESTS = DT_MAIN + r'''#include "prikazy.h"

TEST_CASE("platné příkazy") {
    auto p = precti_prikaz("pridej 5 oprav stary most");
    REQUIRE(p.has_value());          // když neplatí, test skončí a níž už se nesahá do prázdna
    CHECK(p->druh == Druh::Pridej);
    CHECK(p->cislo == 5);
    CHECK(p->popis == "oprav stary most");

    auto h = precti_prikaz("  hotovo   2");
    REQUIRE(h.has_value());
    CHECK(h->druh == Druh::Hotovo);
    CHECK(h->cislo == 2);

    auto s = precti_prikaz("seznam");
    REQUIRE(s.has_value());
    CHECK(s->druh == Druh::Seznam);
}

TEST_CASE("neplatné příkazy") {
    for (const char* radek : {"", "ahoj", "pridej", "pridej 5", "pridej 0 x", "pridej 6 x", "pridej 3x most",
                              "hotovo", "hotovo abc", "hotovo 0", "hotovo 1 2", "seznam vse"}) {
        CAPTURE(radek);              // při chybě ukáže, který řádek to byl
        CHECK_FALSE(precti_prikaz(radek).has_value());
    }
}
'''

APP_HEAD = r'''#include <iostream>
#include <string>
#include "prikazy.h"
#include "vyveska.h"

// Vývěska prací. Příkazy po řádcích, prázdné řádky přeskoč:
//   pridej <1-5> <popis>  → "pridano <cislo>"
//   hotovo <cislo>        → "hotovo <cislo>", nebo "chyba: prace <cislo> neceka"
//   seznam                → čekající práce, každá jako "#2 [5] uhas ohen"; když žádná není, "nic neceka"
//   cokoli jiného         → "chyba: neplatny prikaz"
int main() {
    Vyveska vyveska;
'''
APP_START = APP_HEAD + "    // TODO: čti řádky, každý předej funkci precti_prikaz a podle druhu zavolej vývěsku\n    return 0;\n}\n"
APP_MAIN = APP_HEAD + r'''    std::string radek;
    while (std::getline(std::cin, radek)) {
        if (radek.find_first_not_of(" \t\r") == std::string::npos) continue;
        auto p = precti_prikaz(radek);
        if (!p) {
            std::cout << "chyba: neplatny prikaz\n";
        } else if (p->druh == Druh::Pridej) {
            std::cout << "pridano " << vyveska.pridej(p->cislo, p->popis) << "\n";
        } else if (p->druh == Druh::Hotovo) {
            if (vyveska.dokonci(p->cislo)) {
                std::cout << "hotovo " << p->cislo << "\n";
            } else {
                std::cout << "chyba: prace " << p->cislo << " neceka\n";
            }
        } else {
            auto cekajici = vyveska.cekajici();
            if (cekajici.empty()) std::cout << "nic neceka\n";
            for (const Prace& x : cekajici) std::cout << "#" << x.cislo << " [" << x.dulezitost << "] " << x.popis << "\n";
        }
    }
    return 0;
}
'''
CMAKE_HEAD = "cmake_minimum_required(VERSION 3.20)\nproject(Vyveska CXX)\nset(CMAKE_CXX_STANDARD 20)\n\n"
APP_CMAKE_START = CMAKE_HEAD + "# TODO: knihovna jadro (vyveska.cpp, prikazy.cpp) a program vyveska (main.cpp), který ji používá\n"
APP_CMAKE = CMAKE_HEAD + "add_library(jadro vyveska.cpp prikazy.cpp)\nadd_executable(vyveska main.cpp)\ntarget_link_libraries(vyveska PRIVATE jadro)\n"

STORE_H = r'''#pragma once
#include <iosfwd>
#include <optional>
#include "vyveska.h"

// Jedna práce na řádek: <dulezitost> <0 nebo 1> <popis>, 1 znamená hotovo. Číslo práce je pořadí řádku.
// std::ostream je cokoli, kam jde psát přes <<: std::cout, soubor (std::ofstream) i text (std::ostringstream).
void uloz(const Vyveska& vyveska, std::ostream& kam);

// Opak: std::istream je std::cin, soubor (std::ifstream) i text. Pokažený řádek: std::nullopt.
std::optional<Vyveska> nacti(std::istream& odkud);
'''
STORE_START = r'''#include "uloziste.h"
#include <istream>
#include <ostream>
#include <sstream>
#include <string>

void uloz(const Vyveska& vyveska, std::ostream& kam) {
    kam << vyveska.vse().size() << "\n";   // TODO: místo počtu zapiš každou práci na řádek
}

std::optional<Vyveska> nacti(std::istream& odkud) {
    // TODO: čti po řádcích; platný řádek přidej (a případně dokonči), pokažený → std::nullopt
    std::string radek;
    std::getline(odkud, radek);
    return std::nullopt;
}
'''
STORE_CPP = r'''#include "uloziste.h"
#include <istream>
#include <ostream>
#include <sstream>
#include <string>

void uloz(const Vyveska& vyveska, std::ostream& kam) {
    for (const Prace& p : vyveska.vse()) {
        kam << p.dulezitost << " " << (p.hotovo ? 1 : 0) << " " << p.popis << "\n";
    }
}

std::optional<Vyveska> nacti(std::istream& odkud) {
    Vyveska vyveska;
    std::string radek;
    while (std::getline(odkud, radek)) {
        std::istringstream in(radek);
        int dulezitost = 0, hotovo = 0;
        std::string popis;
        if (!(in >> dulezitost >> hotovo) || !std::getline(in >> std::ws, popis) || popis.empty()) return std::nullopt;
        if (dulezitost < 1 || dulezitost > 5 || hotovo < 0 || hotovo > 1) return std::nullopt;
        int cislo = vyveska.pridej(dulezitost, popis);
        if (hotovo == 1) vyveska.dokonci(cislo);
    }
    return vyveska;
}
'''
STORE_TESTS = DT_MAIN + r'''#include <sstream>
#include "uloziste.h"

static Vyveska ukazka() {
    Vyveska v;
    v.pridej(3, "oprav stary most");
    v.pridej(5, "uhas ohen");
    v.dokonci(1);
    return v;
}

TEST_CASE("uložení") {
    std::ostringstream text;         // text, do kterého se píše jako do souboru
    uloz(ukazka(), text);
    CHECK(text.str() == "3 1 oprav stary most\n5 0 uhas ohen\n");
}

TEST_CASE("co se uloží, to se načte") {
    std::stringstream soubor;
    uloz(ukazka(), soubor);
    auto v = nacti(soubor);
    REQUIRE(v.has_value());
    REQUIRE(v->vse().size() == 2u);
    CHECK(v->vse()[0].hotovo);
    CHECK(v->vse()[1].popis == "uhas ohen");
    CHECK(v->cekajici().size() == 1u);
}

TEST_CASE("prázdný soubor je prázdná vývěska") {
    std::istringstream nic("");
    auto v = nacti(nic);
    REQUIRE(v.has_value());
    CHECK(v->vse().empty());
}

TEST_CASE("pokažený soubor") {
    for (const char* obsah : {"ahoj\n", "3 1\n", "9 0 x\n", "3 2 x\n", "3 0 a\nxx\n"}) {
        CAPTURE(obsah);
        std::istringstream in(obsah);
        CHECK_FALSE(nacti(in).has_value());
    }
}
'''

REFACTOR_H = r'''#pragma once
#include <iosfwd>
#include <string>
#include "vyveska.h"

// Provede jeden řádek od uživatele a odpověď napíše do out. Prázdný řádek nic nedělá.
void proved(Vyveska& vyveska, const std::string& radek, std::ostream& out);
'''
REFACTOR_START = "#include \"aplikace.h\"\n#include <ostream>\n#include \"prikazy.h\"\n\n// TODO: přestěhuj sem práci s příkazy z main.cpp; místo std::cout piš do out\n"
REFACTOR_CPP = r'''#include "aplikace.h"
#include <ostream>
#include "prikazy.h"

static void vypis_cekajici(const Vyveska& vyveska, std::ostream& out) {
    auto cekajici = vyveska.cekajici();
    if (cekajici.empty()) out << "nic neceka\n";
    for (const Prace& x : cekajici) out << "#" << x.cislo << " [" << x.dulezitost << "] " << x.popis << "\n";
}

static void dokonci(Vyveska& vyveska, int cislo, std::ostream& out) {
    if (vyveska.dokonci(cislo)) {
        out << "hotovo " << cislo << "\n";
    } else {
        out << "chyba: prace " << cislo << " neceka\n";
    }
}

void proved(Vyveska& vyveska, const std::string& radek, std::ostream& out) {
    if (radek.find_first_not_of(" \t\r") == std::string::npos) return;
    auto p = precti_prikaz(radek);
    if (!p) {
        out << "chyba: neplatny prikaz\n";
        return;
    }
    switch (p->druh) {
        case Druh::Pridej: out << "pridano " << vyveska.pridej(p->cislo, p->popis) << "\n"; break;
        case Druh::Hotovo: dokonci(vyveska, p->cislo, out); break;
        case Druh::Seznam: vypis_cekajici(vyveska, out); break;
    }
}
'''
REFACTOR_MAIN = r'''#include <iostream>
#include <string>
#include "aplikace.h"

int main() {
    Vyveska vyveska;
    std::string radek;
    while (std::getline(std::cin, radek)) proved(vyveska, radek, std::cout);
    return 0;
}
'''
REFACTOR_TESTS = DT_MAIN + r'''#include <sstream>
#include "aplikace.h"

static std::string odpoved(Vyveska& v, const std::string& radek) {
    std::ostringstream out;
    proved(v, radek, out);
    return out.str();
}

TEST_CASE("celý rozhovor bez klávesnice") {
    Vyveska v;
    CHECK(odpoved(v, "seznam") == "nic neceka\n");
    CHECK(odpoved(v, "pridej 2 zamet") == "pridano 1\n");
    CHECK(odpoved(v, "pridej 5 uhas ohen") == "pridano 2\n");
    CHECK(odpoved(v, "seznam") == "#2 [5] uhas ohen\n#1 [2] zamet\n");
    CHECK(odpoved(v, "hotovo 2") == "hotovo 2\n");
    CHECK(odpoved(v, "hotovo 2") == "chyba: prace 2 neceka\n");
    CHECK(odpoved(v, "  ") == "");
    CHECK(odpoved(v, "let") == "chyba: neplatny prikaz\n");
}
'''

EMPTY_MAIN = "#include <iostream>\n\nint main() {\n    return 0;\n}\n"
LIBRARY_OK = r'''#include <iostream>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <vector>

class Knihovna {
public:
    // Vrátí jméno toho, kdo knihu už má; když byla volná, půjčí ji a vrátí nullopt.
    std::optional<std::string> pujc(const std::string& kniha, const std::string& kdo) {
        auto it = pujceno_.find(kniha);
        if (it != pujceno_.end()) return it->second;
        pujceno_[kniha] = kdo;
        return std::nullopt;
    }

    bool vrat(const std::string& kniha) { return pujceno_.erase(kniha) > 0; }

    std::map<std::string, int> prehled() const {
        std::map<std::string, int> out;
        for (const auto& [kniha, kdo] : pujceno_) out[kdo]++;
        return out;
    }

private:
    std::map<std::string, std::string> pujceno_;
};

std::string vyrid(Knihovna& k, const std::vector<std::string>& slova) {
    if (slova[0] == "pujc" && slova.size() == 3) {
        if (auto kdo = k.pujc(slova[1], slova[2])) return "chyba: " + slova[1] + " ma " + *kdo + "\n";
        return "pujceno\n";
    }
    if (slova[0] == "vrat" && slova.size() == 2) {
        return k.vrat(slova[1]) ? "vraceno\n" : "chyba: " + slova[1] + " neni pujcena\n";
    }
    if (slova[0] == "prehled" && slova.size() == 1) {
        std::string out;
        for (const auto& [kdo, kolik] : k.prehled()) out += kdo + " " + std::to_string(kolik) + "\n";
        return out.empty() ? "vse je doma\n" : out;
    }
    return "chyba: neplatny prikaz\n";
}

int main() {
    Knihovna knihovna;
    std::string radek;
    while (std::getline(std::cin, radek)) {
        std::istringstream in(radek);
        std::vector<std::string> slova;
        std::string slovo;
        while (in >> slovo) slova.push_back(slovo);
        if (!slova.empty()) std::cout << vyrid(knihovna, slova);
    }
    return 0;
}
'''


def region17(q) -> list:
    board = [("vyveska.h", BOARD_H), ("vyveska.cpp", BOARD_CPP)]
    commands = [("prikazy.h", COMMANDS_H), ("prikazy.cpp", COMMANDS_CPP)]
    tests_ok = {"input": "", "expect_contains": "Status: SUCCESS!", "visible": True, "category": "unit testy (doctest)"}
    talk = {"input": "pridej 2 zamet dvur\npridej 5 uhas ohen\nseznam\nhotovo 2\nseznam\n",
            "expect_output": "pridano 1\npridano 2\n#2 [5] uhas ohen\n#1 [2] zamet dvur\nhotovo 2\n#1 [2] zamet dvur\n", "visible": True}
    errors = {"input": "seznam\nhotovo 1\nlet\npridej 9 x\n\npridej 1 x\nhotovo 1\nhotovo 1\n",
              "expect_output": "nic neceka\nchyba: prace 1 neceka\nchyba: neplatny prikaz\nchyba: neplatny prikaz\npridano 1\nhotovo 1\nchyba: prace 1 neceka\n", "visible": True}
    app = ["main.cpp", "vyveska.cpp", "prikazy.cpp", "aplikace.cpp"]
    twice = BOARD_CPP.replace("p.cislo == cislo && !p.hotovo", "p.cislo == cislo")
    unsorted = BOARD_CPP.replace("        if (a.dulezitost != b.dulezitost) return a.dulezitost > b.dulezitost;\n", "")
    keeps_done = BOARD_CPP.replace("if (!p.hotovo) out.push_back(p);", "out.push_back(p);")
    assert BOARD_CPP not in (twice, unsorted, keeps_done)
    return [
        q({
            "id": "r17_p1", "giver": "artisan", "concepts": ["masterwork", "multi_file", "classes"],
            "starter_code": files(("vyveska.h", DESIGN_H_START), ("main.cpp", DESIGN_MAIN), ("vyveska.cpp", BOARD_CPP)),
            "constraints": {"werror": True, "files": [{"file": "vyveska.h", "matches": r"private\s*:", "message": "data vývěsky mají být soukromá (private:)"}]},
            "tests": [{"input": "", "expect_output": "hotovo 1\n99 neni\n#2 [5] uhas ohen\ncelkem 2\n", "visible": True}],
            "rewards": {"xp": 60, "gold": 28},
            "solution": files(("vyveska.h", BOARD_H), ("main.cpp", DESIGN_MAIN), ("vyveska.cpp", BOARD_CPP)),
        }, ("Vývěska 1: návrh rozhraní", "Notice board 1: designing the interface"),
            ("Než se pustíš do Mistrovského díla, postav s Velou menší program po částech: vývěsku prací. Velký program začíná otázkou, jak se bude používat. Odpověď máš v main.cpp a těla metod ve vyveska.cpp. Chybí hlavička: struktura Prace a třída Vyveska. Vyčti z použití, co metody berou, co vracejí a které nic nemění (const).",
             "Before the Masterwork, build a smaller program with Vela piece by piece: a notice board of jobs. A big program starts with the question of how it will be used. The answer is in main.cpp and the method bodies are in vyveska.cpp. The header is missing: struct Prace (a job) and class Vyveska (the board). Read from the usage what the methods take, what they return and which change nothing (const)."),
            [("Rozhraní je smlouva: co smí ostatní volat a co je jen vnitřní věc třídy. Sepiš si nejdřív všechna volání z main.cpp.", "An interface is a contract: what others may call and what is the class's own business. First list every call in main.cpp."),
             ("Podpisy v hlavičce musí přesně sedět s vyveska.cpp, i s const. Vector vlastní třída, ven vede jen const reference nebo kopie.", "Signatures in the header must match vyveska.cpp exactly, const included. The class owns the vector; only a const reference or a copy leaves it."),
             ("struct Prace { int cislo = 0; ____ };\nclass Vyveska {\npublic:\n    int pridej(____);\n    ____ dokonci(int cislo);\n    std::vector<Prace> cekajici() ____;\n    ____ vse() const;\nprivate:\n    ____ prace_;\n};", "struct Prace { int cislo = 0; ____ };\nclass Vyveska {\npublic:\n    int pridej(____);\n    ____ dokonci(int cislo);\n    std::vector<Prace> cekajici() ____;\n    ____ vse() const;\nprivate:\n    ____ prace_;\n};")]),
        q({
            "id": "r17_p2", "giver": "artisan", "concepts": ["masterwork", "unit_tests", "stl_algorithms"], "bundled": ["doctest.h"],
            "starter_code": files(("testy.cpp", BOARD_TESTS_START), ("vyveska.h", BOARD_H), ("vyveska.cpp", BOARD_CPP_START)),
            "constraints": {"werror": True},
            "tests": [{**tests_ok, "category": "tvoje testy na tvém modulu"},
                      {"input": "", "mutant": {"vyveska.cpp": twice}, "visible": True, "category": "chyba: práci jde dokončit dvakrát",
                       "message": "Tvoje testy neodhalily vývěsku, na které jde stejná práce dokončit dvakrát. Zavolej dokonci dvakrát a zkontroluj druhý výsledek."},
                      {"input": "", "mutant": {"vyveska.cpp": unsorted}, "visible": True, "category": "chyba: důležitost se ignoruje",
                       "message": "Tvoje testy neodhalily seznam, který nehledí na důležitost. Přidej nejdřív méně důležitou práci a ověř pořadí."},
                      {"input": "", "mutant": {"vyveska.cpp": keeps_done}, "visible": True, "category": "chyba: hotové práce nezmizí",
                       "message": "Tvoje testy neodhalily seznam, ve kterém zůstávají hotové práce. Po dokončení zkontroluj cekajici()."}],
            "rewards": {"xp": 70, "gold": 32}, "prerequisites": ["r17_p1"],
            "solution": files(("testy.cpp", BOARD_TESTS), ("vyveska.h", BOARD_H), ("vyveska.cpp", BOARD_CPP)),
        }, ("Vývěska 2: první modul s testem", "Notice board 2: the first module with a test"),
            ("Hlavička je hotová, teď první modul. Zatím bez main: modul zkoušíš testy, takže víš, že funguje, dřív než na něm něco postavíš. Dopiš dokonci a cekajici a ke každé metodě test. Vela pak tvoje testy pustí i na tři pokažené verze.",
             "The header is done, now the first module. No main yet: you try the module with tests, so you know it works before building anything on it. Finish dokonci and cekajici, and write a test for each. Vela then runs your tests on three broken versions too."),
            [("Postupuj po jedné metodě: napiš test, podívej se, jak selže, dopiš metodu.", "Take one method at a time: write a test, watch it fail, finish the method."),
             ("dokonci musí měnit práci ve vectoru, proto ji v cyklu ber jako referenci. cekajici nejdřív vybere nehotové do nového vectoru a ten seřadí.", "dokonci must change the job inside the vector, so take it by reference in the loop. cekajici first picks the unfinished into a new vector and sorts that."),
             ("for (Prace& p : prace_) {\n    if (p.cislo == cislo && ____) { ____; return true; }\n}\nreturn ____;\n\n// test pořadí: přidej důležitosti 2, 5, 5 a zkontroluj\nauto c = v.cekajici();\nCHECK(c[0].popis == ____);", "for (Prace& p : prace_) {\n    if (p.cislo == cislo && ____) { ____; return true; }\n}\nreturn ____;\n\n// order test: add importances 2, 5, 5 and check\nauto c = v.cekajici();\nCHECK(c[0].popis == ____);")]),
        q({
            "id": "r17_p3", "giver": "artisan", "concepts": ["masterwork", "error_handling", "optional", "enum_class"], "bundled": ["doctest.h"],
            "starter_code": files(("prikazy.cpp", COMMANDS_START), ("prikazy.h", COMMANDS_H), ("testy.cpp", COMMANDS_TESTS)),
            "constraints": {"werror": True},
            "tests": [tests_ok],
            "rewards": {"xp": 75, "gold": 35}, "prerequisites": ["r17_p2"],
            "solution": files(("prikazy.cpp", COMMANDS_CPP), ("prikazy.h", COMMANDS_H), ("testy.cpp", COMMANDS_TESTS)),
        }, ("Vývěska 3: modul příkazů", "Notice board 3: the command module"),
            ("Druhý modul o vývěsce vůbec neví: dostane řádek textu a vrátí příkaz, nebo nic. Díky tomu ho jde zkoušet sám. Druh příkazu je enum class, výčet pojmenovaných možností. Testy jsou hotové a říkají přesně, co platí a co ne. Dopiš prikazy.cpp, testy neměň.",
             "The second module knows nothing about the board: it gets a line of text and returns a command or nothing. That's why it can be tested alone. The kind of command is an enum class, a list of named options. The tests are done and say exactly what is valid. Finish prikazy.cpp, don't change the tests."),
            [("Nejdřív si testy přečti jako zadání. Každý neplatný řádek odpovídá jedné kontrole, kterou funkce potřebuje.", "Read the tests as the specification first. Every invalid line corresponds to one check the function needs."),
             ("Převod čísla odděl do pomocné funkce s nejvyšší povolenou hodnotou, použiješ ji dvakrát. Čti ho jako slovo, jinak ti „3x“ projde.", "Move number conversion into a helper with a maximum allowed value; you'll use it twice. Read the number as a word, otherwise '3x' slips through."),
             ("static std::optional<int> cislo(const std::string& s, int max) { /* TODO: jako u soudu */ }\n\nin >> hodnota;\nstd::getline(in >> std::ws, zbytek);\nif (slovo == \"pridej\") { /* číslo 1 až ____ a zbytek nesmí být ____ */ }\nif (slovo == \"hotovo\") { /* zbytek musí být ____ */ }", "static std::optional<int> cislo(const std::string& s, int max) { /* TODO: like at the Court */ }\n\nin >> hodnota;\nstd::getline(in >> std::ws, zbytek);\nif (slovo == \"pridej\") { /* number 1 to ____ and zbytek must not be ____ */ }\nif (slovo == \"hotovo\") { /* zbytek must be ____ */ }")]),
        q({
            "id": "r17_p4", "giver": "artisan", "concepts": ["masterwork", "cmake", "multi_file"],
            "starter_code": files(("main.cpp", APP_START), *board, *commands, ("CMakeLists.txt", APP_CMAKE_START)),
            "constraints": {"werror": True, "files": [
                {"file": "CMakeLists.txt", "matches": r"add_library\s*\(\s*jadro[^)]*\bvyveska\.cpp\b", "message": "knihovna jadro má obsahovat vyveska.cpp"},
                {"file": "CMakeLists.txt", "matches": r"add_library\s*\(\s*jadro[^)]*\bprikazy\.cpp\b", "message": "knihovna jadro má obsahovat prikazy.cpp"},
                {"file": "CMakeLists.txt", "matches": r"add_executable\s*\([^)]*\bmain\.cpp\b", "message": "chybí program ze souboru main.cpp"},
                {"file": "CMakeLists.txt", "matches": r"target_link_libraries\s*\([^)]*\bjadro\b", "message": "připoj program ke knihovně jadro"}]},
            "tests": [talk, errors, {"input": "\n  \nseznam\n", "expect_output": "nic neceka\n", "visible": False, "category": "prázdné řádky"},
                      {"input": "pridej 3 b\npridej 3 a\nhotovo 3\nseznam", "expect_output": "pridano 1\npridano 2\nchyba: prace 3 neceka\n#1 [3] b\n#2 [3] a\n", "visible": False, "category": "stejná důležitost, konec bez nového řádku"}],
            "rewards": {"xp": 80, "gold": 38}, "prerequisites": ["r17_p3"],
            "solution": files(("main.cpp", APP_MAIN), *board, *commands, ("CMakeLists.txt", APP_CMAKE)),
        }, ("Vývěska 4: spojení", "Notice board 4: putting it together"),
            ("Oba moduly fungují a mají testy. Teď je spoj: main čte řádky, nechá je rozebrat modulem příkazů, zavolá vývěsku a vypíše odpověď. Přesné znění je v komentáři v main.cpp. Doplň i CMakeLists.txt: společný kód jako knihovnu jadro a k ní program.",
             "Both modules work and have tests. Now join them: main reads lines, lets the command module take them apart, calls the board and prints the answer. The exact wording is in the comment in main.cpp. Complete CMakeLists.txt too: the shared code as a library jadro and a program using it."),
            [("main má jen spojovat. Když v něm začneš znovu rozebírat text nebo řadit, patří to do modulu.", "main should only connect things. If you start parsing text or sorting in it, that belongs in a module."),
             ("Začni jediným příkazem seznam a přelož. Pak přidej pridej, hotovo a nakonec chyby. Prázdný řádek poznáš dřív, než zavoláš precti_prikaz.", "Start with the single command seznam and compile. Then add pridej, hotovo and errors last. Detect a blank line before calling precti_prikaz."),
             ("while (std::getline(std::cin, radek)) {\n    if (radek.find_first_not_of(\" \\t\\r\") == ____) continue;   // samé mezery\n    auto p = precti_prikaz(radek);\n    if (!p) { ____ }\n    else if (p->druh == Druh::____) { ____ }\n    …\n}", "while (std::getline(std::cin, radek)) {\n    if (radek.find_first_not_of(\" \\t\\r\") == ____) continue;   // only spaces\n    auto p = precti_prikaz(radek);\n    if (!p) { ____ }\n    else if (p->druh == Druh::____) { ____ }\n    …\n}")]),
        q({
            "id": "r17_p5", "giver": "artisan", "concepts": ["masterwork", "error_handling", "unit_tests"], "bundled": ["doctest.h"],
            "starter_code": files(("uloziste.cpp", STORE_START), ("uloziste.h", STORE_H), *board, ("testy.cpp", STORE_TESTS)),
            "constraints": {"werror": True},
            "tests": [tests_ok],
            "rewards": {"xp": 80, "gold": 38}, "prerequisites": ["r17_p4"],
            "solution": files(("uloziste.cpp", STORE_CPP), ("uloziste.h", STORE_H), *board, ("testy.cpp", STORE_TESTS)),
        }, ("Vývěska 5: ukládání", "Notice board 5: saving"),
            ("Vývěska po vypnutí všechno zapomene. Přidej třetí modul: uloz zapíše práce na řádky a nacti je přečte zpátky. Funkce neberou jméno souboru, ale proud (std::ostream, std::istream). Test jim podstrčí text a ve skutečném programu jim dáš std::ofstream soubor(\"vyveska.txt\") nebo std::ifstream z hlavičky <fstream>. Soubor mohl někdo pokazit, proto nacti umí vrátit i nic.",
             "The board forgets everything when it's switched off. Add a third module: uloz writes jobs as lines and nacti reads them back. The functions don't take a file name but a stream (std::ostream, std::istream). A test hands them text, and a real program gives them std::ofstream soubor(\"vyveska.txt\") or a std::ifstream from <fstream>. Somebody may have damaged the file, so nacti can also return nothing."),
            [("Nejdůležitější vlastnost: co uložíš, to musíš načíst stejné. Popis může mít mezery, proto patří na konec řádku.", "The key property: what you save must load back the same. A description may contain spaces, so it goes last on the line."),
             ("Při načítání použij hotové metody pridej a dokonci, čísla prací tak vyjdou sama. Jediný špatný řádek znamená, že souboru nejde věřit.", "When loading, use the existing methods pridej and dokonci, and the job numbers work out by themselves. A single bad line means the file can't be trusted."),
             ("for (const Prace& p : vyveska.vse()) kam << ____ << \" \" << ____ << \" \" << ____ << \"\\n\";\n\nwhile (std::getline(odkud, radek)) {\n    std::istringstream in(radek);\n    if (!(in >> dulezitost >> hotovo) || !std::getline(in >> std::ws, popis)) return ____;\n    // TODO: rozsahy, přidání a případné dokončení\n}", "for (const Prace& p : vyveska.vse()) kam << ____ << \" \" << ____ << \" \" << ____ << \"\\n\";\n\nwhile (std::getline(odkud, radek)) {\n    std::istringstream in(radek);\n    if (!(in >> dulezitost >> hotovo) || !std::getline(in >> std::ws, popis)) return ____;\n    // TODO: ranges, adding and finishing when needed\n}")]),
        q({
            "id": "r17_p6", "giver": "artisan", "concepts": ["masterwork", "unit_tests", "functions"], "bundled": ["doctest.h"],
            "starter_code": files(("main.cpp", APP_MAIN), ("aplikace.h", REFACTOR_H), ("aplikace.cpp", REFACTOR_START), *board, *commands, ("testy.cpp", REFACTOR_TESTS)),
            "constraints": {"werror": True, "files": [{"file": "main.cpp", "forbid": ["Druh::", "precti_prikaz"], "message": "main.cpp má jen číst řádky a volat proved, rozhodování patří do aplikace.cpp"}]},
            "tests": [{**tests_ok, "sources": ["testy.cpp", "aplikace.cpp", "vyveska.cpp", "prikazy.cpp"]}, {**talk, "sources": app}, {**errors, "sources": app}],
            "rewards": {"xp": 80, "gold": 38}, "prerequisites": ["r17_p5"],
            "solution": files(("main.cpp", REFACTOR_MAIN), ("aplikace.h", REFACTOR_H), ("aplikace.cpp", REFACTOR_CPP), *board, *commands, ("testy.cpp", REFACTOR_TESTS)),
        }, ("Vývěska 6: refaktoring", "Notice board 6: refactoring"),
            ("Program funguje, ale všechno rozhodování sedí v main a tam ho žádný test nezavolá. Refaktoring mění stavbu, ne chování. Přestěhuj práci s příkazem do funkce proved v aplikace.cpp, která píše do proudu out, a dlouhé větve rozděl na menší funkce. Testy celého rozhovoru jsou připravené.",
             "The program works, but all the decisions sit in main, where no test can call them. Refactoring changes the structure, not the behaviour. Move command handling into the function proved in aplikace.cpp, which writes to the stream out, and split long branches into smaller functions. Tests of a whole conversation are ready."),
            [("Po každém malém přesunu přelož a pusť testy. Když se něco rozbije, víš, který krok za to může.", "After every small move, compile and run the tests. If something breaks, you know which step did it."),
             ("Přesuň tělo cyklu tak, jak je, a změň jen dvě věci: std::cout na out a continue na návrat z funkce. Teprve potom z větví dělej pomocné static funkce.", "Move the loop body as it is and change only two things: std::cout to out, and continue to returning from the function. Only then turn the branches into static helpers."),
             ("// main.cpp\nwhile (std::getline(std::cin, radek)) ____(vyveska, radek, ____);\n\n// aplikace.cpp\nstatic void vypis_cekajici(const Vyveska& vyveska, std::ostream& out) { /* TODO */ }\nvoid proved(Vyveska& vyveska, const std::string& radek, std::ostream& out) { /* TODO */ }", "// main.cpp\nwhile (std::getline(std::cin, radek)) ____(vyveska, radek, ____);\n\n// aplikace.cpp\nstatic void vypis_cekajici(const Vyveska& vyveska, std::ostream& out) { /* TODO */ }\nvoid proved(Vyveska& vyveska, const std::string& radek, std::ostream& out) { /* TODO */ }")]),
        q({
            "id": "r17_p7", "giver": "artisan", "concepts": ["masterwork", "error_handling", "container_choice"],
            "starter_code": EMPTY_MAIN, "constraints": {"werror": True, "sanitize": True},
            "tests": [{"input": "pujc saga Eva\npujc atlas Jan\npujc bajky Eva\nprehled\nvrat saga\nprehled\n",
                       "expect_output": "pujceno\npujceno\npujceno\nEva 2\nJan 1\nvraceno\nEva 1\nJan 1\n", "visible": True},
                      {"input": "pujc saga Eva\npujc saga Jan\nvrat atlas\nvrat\nprehled ted\n",
                       "expect_output": "pujceno\nchyba: saga ma Eva\nchyba: atlas neni pujcena\nchyba: neplatny prikaz\nchyba: neplatny prikaz\n", "visible": True},
                      {"input": "prehled\npujc a Eva\nvrat a\nvrat a\nprehled\npujc a Jan\nprehled\n",
                       "expect_output": "vse je doma\npujceno\nvraceno\nchyba: a neni pujcena\nvse je doma\npujceno\nJan 1\n", "visible": False, "category": "vrácení a nové půjčení"},
                      {"input": "\n   \npujc a\npujc a b c\nPUJC a b\npujc a Eva\npujc a Eva\n",
                       "expect_output": "chyba: neplatny prikaz\n" * 3 + "pujceno\nchyba: a ma Eva\n", "visible": False, "category": "prázdné řádky a počet slov"}],
            "rewards": {"xp": 95, "gold": 45}, "prerequisites": ["r17_q02"],
            "solution": LIBRARY_OK,
        }, ("Navrhni: knihovna Síně", "Design: the Hall library"),
            ("Poslední příprava, a celý návrh je na tobě: třídy, funkce i soubory. Síň půjčuje knihy, příkazy chodí po řádcích. „pujc saga Eva“ vypíše „pujceno“, nebo „chyba: saga ma Eva“, když je kniha pryč. „vrat saga“ vypíše „vraceno“, nebo „chyba: saga neni pujcena“. „prehled“ vypíše podle abecedy, kdo má kolik knih („Eva 2“), nebo „vse je doma“. Cokoli jiného, i špatný počet slov, je „chyba: neplatny prikaz“. Prázdné řádky přeskoč. Překládá se s -Werror.",
             "The last preparation, and the whole design is yours: classes, functions and files. The Hall lends books and commands arrive line by line. 'pujc saga Eva' prints 'pujceno', or 'chyba: saga ma Eva' when the book is out. 'vrat saga' prints 'vraceno', or 'chyba: saga neni pujcena'. 'prehled' lists alphabetically who has how many books ('Eva 2'), or 'vse je doma'. Anything else, including a wrong number of words, is 'chyba: neplatny prikaz'. Skip blank lines. Compiled with -Werror."),
            [("Postupuj jako u vývěsky: co si program pamatuje, jaké otázky na to klade a teprve potom jak vypadá vstup a výstup.", "Work as with the notice board: what the program remembers, which questions it asks about it, and only then what input and output look like."),
             ("U každé knihy stačí vědět, kdo ji má. Přehled si z toho pokaždé spočítáš znovu, takže se nemůže rozejít se skutečností.", "For each book it's enough to know who has it. Compute the overview from that every time, so it can never disagree with reality."),
             ("Postup: 1) třída, která půjčuje, vrací a počítá, bez jediného výpisu, 2) rozdělení řádku na slova a kontrola jejich počtu, 3) funkce, která spojí obojí a vrátí odpověď, 4) main, který jen čte a vypisuje.", "Plan: 1) a class that lends, takes back and counts, without printing, 2) splitting a line into words and checking how many there are, 3) a function that joins both and returns the answer, 4) main that only reads and prints.")]),
    ]

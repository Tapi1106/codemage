"""2. dějství C++: nepovinné mezikroky oblastí 11 až 16 (oblast 17 je v act2_practice_board.py).

Volá ho tools/data/region1_content.py a ukládá do game/data/practice/. Načítá se jen v C++ (Quests.load_defs), protože
ostatní jazyky mají vlastní obsah. Pravidla: id rN_pM, pole practice, žádný jiný úkol na mezikroku nezávisí a nezadává ho
hlavní postava oblasti (její rozhovor vede příběh). První mezikrok oblasti má jednu novou věc a krátkou opravu, další je
malá samostatná úloha, od oblasti 12 následuje úloha s otevřeným návrhem: zadání popisuje jen chování a příklady.
"""
from __future__ import annotations

from region17_content import DT_MAIN, files

EMPTY_MAIN = "#include <iostream>\n\nint main() {\n    return 0;\n}\n"


def swap(text: str, *pairs) -> str:
    """Náhrada, která musí něco najít – jinak by se šablona a řešení nelišily."""
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


# ---------------------------------------------------------------- 11: Město Hlaviček
POST_H = "#pragma once\n\n// Deklarace: slib, že funkce někde existuje. Tělo má posta.cpp.\nint postovne(int kusy);\n"
POST_CPP = "#include \"posta.h\"\n\nint postovne(int kusy) {\n    return 20 + kusy * 5;\n}\n"
POST_MAIN = ("#include <iostream>\n// Příklad: #include <iostream> vloží hlavičku knihovny. Vlastní hlavička se vkládá v uvozovkách: #include \"jmeno.h\"\n\n"
             "int main() {\n    int kusy;\n    std::cin >> kusy;\n    std::cout << postovne(kusy) << \"\\n\";\n    return 0;\n}\n")
POST_OK = swap(POST_MAIN, ("#include \"jmeno.h\"\n", "#include \"jmeno.h\"\n#include \"posta.h\"\n"))

STALL_MAIN = r'''#include <iostream>
#include "stanek.h"

int main() {
    Stanek s;
    std::cin >> s.delka >> s.sirka;
    std::cout << plocha(s) << " " << najem(s) << "\n";
    return 0;
}
'''
STALL_H = "#pragma once\n\nstruct Stanek {\n    int delka = 0;\n    int sirka = 0;\n};\n\nint plocha(const Stanek& s);\nint najem(const Stanek& s);\n"
STALL_CPP = ("#include \"stanek.h\"\n\nint plocha(const Stanek& s) {\n    return s.delka * s.sirka;\n}\n\n"
             "int najem(const Stanek& s) {\n    int cena = plocha(s) * 3;\n    return cena < 30 ? 30 : cena;\n}\n")

SCALE_MAIN = r'''#include <iostream>
#include "vaha.h"

int main() {
    int gramy;
    while (std::cin >> gramy) {
        std::cout << vaha::popis(gramy) << ", platis za " << vaha::uctovana_kila(gramy) << " kg\n";
    }
    return 0;
}
'''
SCALE_H = "#pragma once\n#include <string>\n\nnamespace vaha {\nstd::string popis(int gramy);\nint uctovana_kila(int gramy);\n}\n"
SCALE_CPP = r'''#include "vaha.h"

namespace vaha {

static int cela_kila(int gramy) {   // jen pro tento soubor
    return gramy / 1000;
}

std::string popis(int gramy) {
    return std::to_string(cela_kila(gramy)) + " kg " + std::to_string(gramy % 1000) + " g";
}

int uctovana_kila(int gramy) {
    int kila = cela_kila(gramy);
    if (gramy % 1000 > 0) kila++;
    return kila;
}

}
'''


def region11(q) -> list:
    return [
        q({
            "id": "r11_p1", "giver": "notary", "concepts": ["multi_file", "include_guards"],
            "starter_code": files(("main.cpp", POST_MAIN), ("posta.h", POST_H), ("posta.cpp", POST_CPP)),
            "constraints": {"files": [{"file": "main.cpp", "matches": r'#include\s+"posta\.h"', "message": "main.cpp má vložit hlavičku posta.h"}]},
            "tests": [{"input": "3\n", "expect_output": "35\n", "visible": True},
                      {"input": "0\n", "expect_output": "20\n", "visible": False, "category": "prázdná zásilka"}],
            "rewards": {"xp": 35, "gold": 15},
            "solution": files(("main.cpp", POST_OK), ("posta.h", POST_H), ("posta.cpp", POST_CPP)),
        }, ("Oprav: pošta bez cedule", "Fix: the unsigned post office"),
            ("Pošta už stojí ve vlastních souborech: posta.h slibuje, jaké funkce má (deklarace), a posta.cpp je plní (definice). Jenže main.cpp o ní neví, protože nevložil její hlavičku. Prohlédni si všechny tři soubory a doplň jediný řádek.",
             "The post office already has its own files: posta.h promises which functions exist (declarations) and posta.cpp delivers them (definitions). But main.cpp knows nothing about it because it never included the header. Look at all three files and add a single line."),
            [("Překladač čte každý .cpp zvlášť a odshora. Jméno musí poznat dřív, než ho použiješ.", "The compiler reads each .cpp separately, top to bottom. It must know a name before you use it."),
             ("Hlavička knihovny je v < >, vlastní soubor projektu v uvozovkách. Soubor .cpp se nikdy nevkládá.", "A library header goes in < >, your own project file in quotes. A .cpp file is never included."),
             ("Nad main.cpp patří: #include \"____.h\"", "At the top of main.cpp: #include \"____.h\"")]),
        q({
            "id": "r11_p2", "giver": "notary", "concepts": ["multi_file", "include_guards"],
            "starter_code": files(("main.cpp", STALL_MAIN), ("stanek.h", "// TODO: ochrana proti dvojímu vložení, struktura Stanek (delka, sirka) a deklarace dvou funkcí\n"),
                                  ("stanek.cpp", "#include \"stanek.h\"\n\n// TODO: plocha = delka * sirka\n// TODO: najem = 3 za každý dílek plochy, nejméně 30\n")),
            "constraints": {"files": [{"file": "stanek.h", "matches": r"#pragma\s+once|#ifndef", "message": "stanek.h potřebuje #pragma once nebo include guard"},
                                      {"file": "stanek.cpp", "matches": r"int\s+najem\s*\([^)]*\)\s*\{", "message": "těla funkcí patří do stanek.cpp"}]},
            "tests": [{"input": "5 4\n", "expect_output": "20 60\n", "visible": True},
                      {"input": "2 3\n", "expect_output": "6 30\n", "visible": True},
                      {"input": "5 2\n", "expect_output": "10 30\n", "visible": False, "category": "přesně nejnižší nájem"}],
            "rewards": {"xp": 45, "gold": 20}, "prerequisites": ["r11_q01"],
            "solution": files(("main.cpp", STALL_MAIN), ("stanek.h", STALL_H), ("stanek.cpp", STALL_CPP)),
        }, ("Napiš: stánek na trhu", "Write: a market stall"),
            ("Teď celá dvojice souborů sama. main.cpp je hotový a ukazuje, co od stánku čeká: strukturu Stanek a funkce plocha a najem. Nájem je 3 za každý dílek plochy, ale nejméně 30. Struktura patří do hlavičky, protože ji potřebuje víc souborů.",
             "Now a whole pair of files on your own. main.cpp is done and shows what it expects from a stall: a struct Stanek and the functions plocha (area) and najem (rent). Rent is 3 per unit of area, but at least 30. The struct belongs in the header because several files need it."),
            [("Z main.cpp vyčti, jaká jména a typy musí hlavička znát. Tělo funkce do ní nepatří.", "Read from main.cpp which names and types the header must provide. Function bodies don't belong there."),
             ("Stánek je malá struktura jen ke čtení, předej ho jako const referenci. Funkce najem může zavolat plocha.", "A stall is a small read-only struct; pass it by const reference. najem can call plocha."),
             ("struct Stanek { int delka = 0; ____ };\nint plocha(____);\nint najem(____);", "struct Stanek { int delka = 0; ____ };\nint plocha(____);\nint najem(____);")]),
        q({
            "id": "r11_p3", "giver": "surveyor", "concepts": ["linking", "namespace", "multi_file"],
            "starter_code": files(("main.cpp", SCALE_MAIN), ("vaha.h", "#pragma once\n\n// TODO\n"), ("vaha.cpp", "#include \"vaha.h\"\n\n// TODO\n")),
            "constraints": {"files": [{"file": "vaha.h", "matches": r"namespace\s+vaha", "message": "funkce patří do namespace vaha"}]},
            "tests": [{"input": "2300\n", "expect_output": "2 kg 300 g, platis za 3 kg\n", "visible": True},
                      {"input": "4000 1\n", "expect_output": "4 kg 0 g, platis za 4 kg\n0 kg 1 g, platis za 1 kg\n", "visible": True},
                      {"input": "0 999 1001\n", "expect_output": "0 kg 0 g, platis za 0 kg\n0 kg 999 g, platis za 1 kg\n1 kg 1 g, platis za 2 kg\n", "visible": False, "category": "hranice kila"}],
            "rewards": {"xp": 50, "gold": 22}, "prerequisites": ["r11_q05"],
            "solution": files(("main.cpp", SCALE_MAIN), ("vaha.h", SCALE_H), ("vaha.cpp", SCALE_CPP)),
        }, ("Napiš: městská váha", "Write: the town scale"),
            ("Zeměměřič chce městskou váhu jako malou knihovnu v namespace vaha. Funkce popis z gramů složí text „2 kg 300 g“ a uctovana_kila řekne, kolik kil se platí: každé načaté kilo se počítá celé. main.cpp je hotový. Je to průprava na zkoušku starostky, proto začínáš od prázdné hlavičky.",
             "The surveyor wants the town scale as a small library in namespace vaha. popis turns grams into the text '2 kg 300 g', and uctovana_kila says how many kilos are charged: every started kilo counts as a whole one. main.cpp is done. It's a warm-up for the mayor's trial, so you start from an empty header."),
            [("Nejdřív urči podpisy: co funkce dostane a co vrátí. Napiš hlavičku, nech přeložit a teprve pak dopisuj těla.", "Settle the signatures first: what goes in and what comes out. Write the header, compile, and only then fill in the bodies."),
             ("Kila a zbylé gramy dostaneš celočíselným dělením a zbytkem. Číslo na text převede std::to_string. Definice musí být ve stejném namespace jako deklarace.", "Integer division and remainder give kilos and leftover grams. std::to_string turns a number into text. Definitions must sit in the same namespace as declarations."),
             ("namespace vaha {\nstd::string popis(int gramy);\n____ uctovana_kila(____);\n}\n// vaha.cpp: stejný namespace; kila navíc jen když zbytek není ____", "namespace vaha {\nstd::string popis(int gramy);\n____ uctovana_kila(____);\n}\n// vaha.cpp: same namespace; one extra kilo only when the remainder isn't ____")]),
    ]


# ---------------------------------------------------------------- 12: Sklady STL
SEEN_START = r'''#include <iostream>
#include <string>
#include <unordered_set>

// Příklad práce s množinou:
//   std::unordered_set<int> videna;
//   videna.insert(7);        // vloží 7 (podruhé už nic nezmění)
//   videna.count(7)          // 1, protože tam 7 je
//   videna.count(8)          // 0
int main() {
    std::unordered_set<std::string> videni;
    std::string jmeno;
    while (std::cin >> jmeno) {
        if (videni.count(jmeno) > 0) {
            std::cout << jmeno << " znovu\n";
        } else {
            std::cout << jmeno << " poprve\n";
        }
    }
    return 0;
}
'''
SEEN_OK = swap(SEEN_START, ("            std::cout << jmeno << \" poprve\\n\";\n", "            std::cout << jmeno << \" poprve\\n\";\n            videni.insert(jmeno);\n"))

SORT_START = r'''#include <algorithm>
#include <iostream>
#include <string>
#include <utility>
#include <vector>

int main() {
    std::vector<std::pair<std::string, int>> zbozi;   // dvojice: first = název, second = cena
    std::string nazev;
    int cena;
    while (std::cin >> nazev >> cena) zbozi.push_back({nazev, cena});

    // Příklad: řazení podle názvu. Lambda odpovídá na otázku „má a stát před b?“
    std::sort(zbozi.begin(), zbozi.end(), [](const auto& a, const auto& b) {
        return a.first < b.first;
    });

    for (const auto& z : zbozi) std::cout << z.first << " " << z.second << "\n";
    return 0;
}
'''
SORT_OK = swap(SORT_START, ("        return a.first < b.first;\n", "        if (a.second != b.second) return a.second > b.second;\n        return a.first < b.first;\n"),
               ("    // Příklad: řazení podle názvu. Lambda odpovídá na otázku „má a stát před b?“\n", ""))

FIND_START = r'''#include <iostream>
#include <string>
#include <unordered_map>

int main() {
    int n;
    std::cin >> n;
    std::unordered_map<std::string, int> cenik;
    for (int i = 0; i < n; i++) {
        std::string nazev;
        int cena;
        std::cin >> nazev >> cena;
        cenik[nazev] = cena;
    }
    std::string dotaz;
    while (std::cin >> dotaz) {
        // Pozor: cenik[dotaz] chybějící název tiše založí s cenou 0.
        std::cout << dotaz << ": " << cenik[dotaz] << "\n";
    }
    std::cout << "polozek: " << cenik.size() << "\n";
    return 0;
}
'''
FIND_OK = swap(FIND_START, ('''        // Pozor: cenik[dotaz] chybějící název tiše založí s cenou 0.
        std::cout << dotaz << ": " << cenik[dotaz] << "\\n";
''', '''        auto it = cenik.find(dotaz);
        if (it == cenik.end()) {
            std::cout << dotaz << ": nemame\\n";
        } else {
            std::cout << dotaz << ": " << it->second << "\\n";
        }
'''))

STORE_OK = r'''#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> sklad;   // jen zboží, kterého aspoň kus zbývá
    std::string prikaz;
    while (std::cin >> prikaz) {
        if (prikaz == "stav") {
            if (sklad.empty()) std::cout << "sklad je prazdny\n";
            for (const auto& [zbozi, kusy] : sklad) std::cout << zbozi << " " << kusy << "\n";
            continue;
        }
        std::string zbozi;
        int kusy;
        std::cin >> zbozi >> kusy;
        if (prikaz == "prijem") {
            sklad[zbozi] += kusy;
            continue;
        }
        auto it = sklad.find(zbozi);
        int mame = it == sklad.end() ? 0 : it->second;
        if (mame < kusy) {
            std::cout << "chybi " << kusy - mame << "\n";
        } else {
            std::cout << "vydano\n";
            it->second -= kusy;
            if (it->second == 0) sklad.erase(it);
        }
    }
    return 0;
}
'''


def region12(q) -> list:
    return [
        q({
            "id": "r12_p1", "giver": "clerk", "concepts": ["container_choice", "containers"],
            "starter_code": SEEN_START,
            "tests": [{"input": "Ada Bo Ada\n", "expect_output": "Ada poprve\nBo poprve\nAda znovu\n", "visible": True},
                      {"input": "x x x\n", "expect_output": "x poprve\nx znovu\nx znovu\n", "visible": False, "category": "stejné jméno třikrát"}],
            "rewards": {"xp": 40, "gold": 18},
            "solution": SEEN_OK,
        }, ("Oprav: zapomnětlivý vrátný", "Fix: the forgetful porter"),
            ("Vrátný si v množině std::unordered_set pamatuje, kdo už vešel. Množina každou hodnotu uloží jen jednou a na otázku „je tam?“ odpoví hned. Jenže tento vrátný se jen ptá a nic si nezapíše, takže je u něj každý poprvé. V komentáři máš příklad, doplň jediný řádek.",
             "The porter uses a std::unordered_set to remember who has come in. A set stores each value once and answers 'is it there?' immediately. But this porter only asks and never writes anything down, so everyone is new. The comment has an example; add a single line."),
            [("Množina ví jen to, co do ní vložíš. Podívej se, jestli se do ní vůbec něco dostane.", "A set knows only what you put in. Check whether anything ever gets there."),
             ("Jméno zapiš ve chvíli, kdy ho vidíš poprvé.", "Write the name down the moment you see it for the first time."),
             ("videni.____(jmeno);", "videni.____(jmeno);")]),
        q({
            "id": "r12_p2", "giver": "accountant", "concepts": ["container_choice", "stl_algorithms", "lambdas"],
            "starter_code": SORT_START,
            "tests": [{"input": "sul 5\nmed 9\nchleba 2\n", "expect_output": "med 9\nsul 5\nchleba 2\n", "visible": True},
                      {"input": "vino 9\nsul 5\nmed 9\n", "expect_output": "med 9\nvino 9\nsul 5\n", "visible": True},
                      {"input": "c 1\nb 1\na 1\n", "expect_output": "a 1\nb 1\nc 1\n", "visible": False, "category": "všechno za stejnou cenu"}],
            "rewards": {"xp": 45, "gold": 20}, "prerequisites": ["r12_q02"],
            "solution": SORT_OK,
        }, ("Uprav: ceník od nejdražšího", "Modify: the priciest first"),
            ("Účetní drží zboží jako dvojice std::pair: first je název, second cena. Seznam teď řadí podle názvu. Chce ho od nejdražšího a při stejné ceně podle abecedy. Změň jen porovnání v lambdě.",
             "The accountant keeps goods as std::pair values: first is the name, second the price. The list is sorted by name now. They want the priciest first and alphabetical order on equal prices. Change only the comparison in the lambda."),
            [("Porovnání odpovídá na otázku „má a stát před b?“. Máš dvě pravidla a druhé rozhoduje, jen když první nerozhodne.", "The comparison answers 'should a come before b?'. You have two rules, and the second only matters when the first can't decide."),
             ("Nejdřív zjisti, jestli se ceny liší. Od nejdražšího znamená, že vyhrává větší cena.", "First see whether the prices differ. Priciest first means the larger price wins."),
             ("if (a.second != b.second) return a.second ____ b.second;\nreturn a.first ____ b.first;", "if (a.second != b.second) return a.second ____ b.second;\nreturn a.first ____ b.first;")]),
        q({
            "id": "r12_p3", "giver": "accountant", "concepts": ["container_choice", "containers"],
            "starter_code": FIND_START,
            "tests": [{"input": "2\nsul 5\nmed 9\nmed ryby\n", "expect_output": "med: 9\nryby: nemame\npolozek: 2\n", "visible": True},
                      {"input": "1\nvoda 0\nvoda led led\n", "expect_output": "voda: 0\nled: nemame\nled: nemame\npolozek: 1\n", "visible": False, "category": "zboží zadarmo není chybějící"}],
            "rewards": {"xp": 45, "gold": 20}, "prerequisites": ["r12_q02"],
            "solution": FIND_OK,
        }, ("Oprav: ceník, který si vymýšlí", "Fix: the price list that makes things up"),
            ("Zákazník se zeptá na ryby a ceník tvrdí, že stojí 0. Navíc mu tím přibude položka. Hranaté závorky u mapy totiž chybějící klíč založí. Metoda find jen hledá: vrátí iterátor, tedy ukazatel na nalezenou položku, nebo end(), když tam není. U chybějícího zboží vypiš „nemame“.",
             "A customer asks for ryby and the price list claims it costs 0. It even gains an item that way, because square brackets on a map create a missing key. The find method only searches: it returns an iterator pointing at the found item, or end() when it isn't there. For missing goods print 'nemame'."),
            [("Rozliš dvě otázky: „je tam?“ a „kolik stojí?“. Cena 0 může být správná odpověď.", "Separate two questions: 'is it there?' and 'what does it cost?'. A price of 0 may be a correct answer."),
             ("Výsledek find porovnej s cenik.end(). Teprve když se liší, smíš se podívat na it->second (it->first je název).", "Compare the result of find with cenik.end(). Only when they differ may you look at it->second (it->first is the name)."),
             ("auto it = cenik.find(____);\nif (it == ____) { … } else { … it->____ … }", "auto it = cenik.find(____);\nif (it == ____) { … } else { … it->____ … }")]),
        q({
            "id": "r12_p4", "giver": "dispatcher", "concepts": ["container_choice", "containers"],
            "starter_code": EMPTY_MAIN,
            "tests": [{"input": "prijem sul 5\nprijem med 2\nvydej sul 3\nstav\n", "expect_output": "vydano\nmed 2\nsul 2\n", "visible": True},
                      {"input": "prijem sul 5\nvydej sul 8\nstav\n", "expect_output": "chybi 3\nsul 5\n", "visible": True},
                      {"input": "stav\nvydej led 4\nstav\n", "expect_output": "sklad je prazdny\nchybi 4\nsklad je prazdny\n", "visible": False, "category": "neznámé zboží"},
                      {"input": "prijem a 2\nprijem a 3\nvydej a 5\nstav\nprijem a 1\nstav\n", "expect_output": "vydano\nsklad je prazdny\na 1\n", "visible": False, "category": "vydáno přesně všechno"}],
            "rewards": {"xp": 65, "gold": 30}, "prerequisites": ["r12_q03"],
            "solution": STORE_OK,
        }, ("Navrhni: výdejní okénko", "Design: the issue window"),
            ("Tentokrát dostaneš jen popis chování, návrh je na tobě. Program čte příkazy do konce vstupu. „prijem sul 5“ přidá zboží. „vydej sul 3“ ho vydá a vypíše „vydano“; když ho není dost, vypíše „chybi 2“ (kolik chybí) a nevydá nic. „stav“ vypíše zbylé zboží podle abecedy, každé na řádek jako „sul 2“, nebo „sklad je prazdny“. Zboží, kterého nezbyl ani kus, se nevypisuje.",
             "This time you only get the behaviour; the design is yours. The program reads commands until the input ends. 'prijem sul 5' adds goods. 'vydej sul 3' issues them and prints 'vydano'; if there isn't enough it prints 'chybi 2' (how many are missing) and issues nothing. 'stav' lists what's left alphabetically, one per line like 'sul 2', or 'sklad je prazdny'. Goods with no pieces left aren't listed."),
            [("Než začneš psát, projdi příklady na papíře a rozhodni, co si program musí mezi příkazy pamatovat.", "Before writing, walk through the examples on paper and decide what the program must remember between commands."),
             ("Potřebuješ najít počet podle názvu a umět projít zboží podle abecedy. Který kontejner drží klíče seřazené? Zvlášť promysli zboží, které ve skladu nikdy nebylo.", "You need to look up a count by name and to walk goods alphabetically. Which container keeps its keys sorted? Think separately about goods that were never in stock."),
             ("Postup: 1) čti příkaz, 2) u stavu nic dalšího nečti, 3) u výdeje nejdřív zjisti, kolik máš, pak teprve odečítej, 4) nulové zboží odstraň.", "Plan: 1) read the command, 2) for stav read nothing more, 3) when issuing, first find out how much there is, only then subtract, 4) remove goods that reach zero.")]),
    ]


# ---------------------------------------------------------------- 13: Kovárna Paměti
OWNER_START = r'''#include <iostream>
#include <memory>
#include <string>
#include <utility>
#include <vector>

// Příklad předání vlastnictví:
//   auto a = std::make_unique<int>(5);
//   auto b = std::move(a);      // teď číslo vlastní b, v a zbyl prázdný ukazatel
int main() {
    std::vector<std::unique_ptr<std::string>> truhla;
    std::string jmeno;
    while (std::cin >> jmeno) {
        auto mec = std::make_unique<std::string>(jmeno);
        truhla.push_back(mec);   // tady by vznikli dva majitelé jednoho meče
    }
    for (const auto& mec : truhla) std::cout << *mec << "\n";
    std::cout << "mecu: " << truhla.size() << "\n";
    return 0;
}
'''
OWNER_OK = swap(OWNER_START, ("truhla.push_back(mec);   // tady by vznikli dva majitelé jednoho meče", "truhla.push_back(std::move(mec));"))

PURSE_START = r'''#include <iostream>
#include <utility>

class Mesec {
public:
    explicit Mesec(int mince) : mince_(mince) {}

    // Přesouvací konstruktor: zavolá se, když nový měšec vzniká ze starého, který už nikdo nepotřebuje.
    // Mesec&& o je odkaz na ten starý měšec. Teď z něj mince jen opíše, takže jsou najednou dvakrát.
    Mesec(Mesec&& o) noexcept : mince_(o.mince_) {
        // TODO: co má zbýt ve starém měšci?
    }

    int mince() const { return mince_; }

private:
    int mince_;
};

int main() {
    int n;
    std::cin >> n;
    Mesec stary(n);
    Mesec novy(std::move(stary));
    std::cout << "stary: " << stary.mince() << "\nnovy: " << novy.mince() << "\n";
    return 0;
}
'''
PURSE_OK = swap(PURSE_START, ("        // TODO: co má zbýt ve starém měšci?\n", "        o.mince_ = 0;\n"), (" Teď z něj mince jen opíše, takže jsou najednou dvakrát.", ""))

CASE_START = r'''#include <iostream>
#include <map>
#include <memory>
#include <string>
#include <utility>

int main() {
    std::map<int, std::unique_ptr<std::string>> dilna, vitrina;
    std::string prikaz;
    int cislo;
    while (std::cin >> prikaz >> cislo) {
        if (prikaz == "vyrob") {
            std::string jmeno;
            std::cin >> jmeno;
            dilna[cislo] = std::make_unique<std::string>(jmeno);
        } else if (prikaz == "vystav") {
            auto it = dilna.find(cislo);   // it->first je číslo, it->second šperk
            if (it != dilna.end()) {
                vitrina[cislo] = std::move(it->second);
                // TODO: v dílně zůstal záznam s prázdným ukazatelem
            }
        } else if (prikaz == "vrat") {
            // TODO: opačný směr, z vitríny do dílny
        }
    }
    std::cout << "dilna:";
    for (const auto& [c, sperk] : dilna) std::cout << " " << *sperk;
    std::cout << "\nvitrina:";
    for (const auto& [c, sperk] : vitrina) std::cout << " " << *sperk;
    std::cout << "\n";
    return 0;
}
'''
CASE_OK = swap(CASE_START, ("                // TODO: v dílně zůstal záznam s prázdným ukazatelem\n", "                dilna.erase(it);\n"),
               ("            // TODO: opačný směr, z vitríny do dílny\n", '''            auto it = vitrina.find(cislo);
            if (it != vitrina.end()) {
                dilna[cislo] = std::move(it->second);
                vitrina.erase(it);
            }
'''))

PILE_OK = r'''#include <iostream>
#include <string>
#include <utility>
#include <vector>

struct Kus {
    std::string jmeno;
    int vaha;
};

int main() {
    std::vector<Kus> hromada;   // poslední prvek leží nahoře
    std::string prikaz;
    while (std::cin >> prikaz) {
        if (prikaz == "poloz") {
            Kus k;
            std::cin >> k.jmeno >> k.vaha;
            hromada.push_back(std::move(k));
        } else if (prikaz == "vezmi") {
            if (hromada.empty()) {
                std::cout << "nic tu neni\n";
            } else {
                std::cout << "beru " << hromada.back().jmeno << "\n";
                hromada.pop_back();
            }
        } else if (prikaz == "prohod") {
            if (hromada.size() < 2) {
                std::cout << "neni co prohodit\n";
            } else {
                std::swap(hromada[hromada.size() - 1], hromada[hromada.size() - 2]);
            }
        } else if (prikaz == "vaha") {
            int celkem = 0;
            for (const Kus& k : hromada) celkem += k.vaha;
            std::cout << "vaha " << celkem << "\n";
        }
    }
    return 0;
}
'''


def region13(q) -> list:
    return [
        q({
            "id": "r13_p1", "giver": "jeweler", "concepts": ["move", "smart_pointers"],
            "starter_code": OWNER_START,
            "tests": [{"input": "Jiskra Mraz\n", "expect_output": "Jiskra\nMraz\nmecu: 2\n", "visible": True},
                      {"input": "", "expect_output": "mecu: 0\n", "visible": False, "category": "prázdná truhla"}],
            "rewards": {"xp": 45, "gold": 20}, "prerequisites": ["r13_q01"],
            "solution": OWNER_OK,
        }, ("Oprav: meč se dvěma majiteli", "Fix: the sword with two owners"),
            ("unique_ptr je jediný majitel, proto ho nejde zkopírovat a překladač program odmítne. Vlastnictví se dá jen předat: std::move řekne „tohle už nepotřebuju, vezmi si to“. V komentáři máš příklad. Oprav jeden řádek.",
             "A unique_ptr is the only owner, so it can't be copied and the compiler rejects the program. Ownership can only be handed over: std::move says 'I don't need this any more, take it'. The comment has an example. Fix one line."),
            [("Hledej místo, kde se z jednoho vlastníka mají stát dva.", "Look for the place where one owner is supposed to become two."),
             ("Hláška „use of deleted function“ říká, že kopírování je u unique_ptr zakázané. Truhla si má meč převzít.", "The message 'use of deleted function' says copying is forbidden for unique_ptr. The chest should take the sword over."),
             ("truhla.push_back(std::____(mec));", "truhla.push_back(std::____(mec));")]),
        q({
            "id": "r13_p2", "giver": "jeweler", "concepts": ["move", "rule_of_five"],
            "starter_code": PURSE_START,
            "constraints": {"files": [{"file": "main.cpp", "matches": r"Mesec\s*\(\s*Mesec\s*&&", "message": "nech v třídě přesouvací konstruktor Mesec(Mesec&& o)"}]},
            "tests": [{"input": "50\n", "expect_output": "stary: 0\nnovy: 50\n", "visible": True},
                      {"input": "0\n", "expect_output": "stary: 0\nnovy: 0\n", "visible": False, "category": "prázdný měšec"}],
            "rewards": {"xp": 45, "gold": 20}, "prerequisites": ["r13_q03"],
            "solution": PURSE_OK,
        }, ("Doplň: měšec, který se přesype", "Complete: the purse that pours out"),
            ("std::move sám nic nepřesune, jen dovolí zavolat přesouvací konstruktor. Ten pozná podle zápisu Mesec&&: je to odkaz na měšec, kterému smíš obsah vzít. Klenotnice ho má napsaný napůl, mince si opíše, ale staré nevysype. Dopiš jeden řádek.",
             "std::move moves nothing by itself, it only lets the move constructor be called. You recognise that one by Mesec&&: a reference to a purse whose contents you may take. The jeweler has it half written: it copies the coins but never empties the old purse. Add one line."),
            [("Po přesunu má mít obsah jen jeden majitel. Co musí platit o tom druhém?", "After a move only one owner holds the contents. What must be true of the other one?"),
             ("Uvnitř konstruktoru je o starý měšec a mince_ ten nový. Změnit smíš oba.", "Inside the constructor o is the old purse and mince_ belongs to the new one. You may change both."),
             ("o.____ = ____;", "o.____ = ____;")]),
        q({
            "id": "r13_p3", "giver": "assayer", "concepts": ["smart_pointers", "move", "containers"],
            "starter_code": CASE_START, "constraints": {"sanitize": True},
            "tests": [{"input": "vyrob 1 prsten\nvyrob 2 koruna\nvystav 1\n", "expect_output": "dilna: koruna\nvitrina: prsten\n", "visible": True},
                      {"input": "vyrob 1 prsten\nvystav 1\nvrat 1\n", "expect_output": "dilna: prsten\nvitrina:\n", "visible": True},
                      {"input": "vystav 9\nvrat 9\nvyrob 3 brosna\nvystav 3\nvystav 3\n", "expect_output": "dilna:\nvitrina: brosna\n", "visible": False, "category": "čísla, která tam nejsou"}],
            "rewards": {"xp": 55, "gold": 25}, "prerequisites": ["r13_q05"],
            "solution": CASE_OK,
        }, ("Doplň: z dílny do vitríny", "Complete: from workshop to showcase"),
            ("Šperky jsou v mapě podle čísla a vlastní je unique_ptr. Při vystavení se šperk přesune do vitríny, jenže v dílně po něm zůstane číslo s prázdným ukazatelem a výpis na něm spadne. Záznam odstraň metodou erase(it) a podle toho dopiš i opačný příkaz vrat.",
             "Jewels live in a map by number, each owned by a unique_ptr. When exhibited, a jewel moves to the showcase, but the workshop keeps its number with an empty pointer and printing crashes on it. Remove the entry with erase(it), then write the opposite command vrat the same way."),
            [("Přesun vyprázdní ukazatel, ale místo v mapě nezmizí. Mapa o přesunu neví.", "A move empties the pointer, but the slot in the map doesn't disappear. The map knows nothing about the move."),
             ("Pořadí je důležité: nejdřív najdi, pak přesuň it->second, nakonec záznam smaž. Po smazání už it nepoužívej.", "Order matters: find first, then move it->second, erase the entry last. Don't use it after erasing."),
             ("auto it = vitrina.find(cislo);\nif (it != ____) {\n    ____[cislo] = std::move(____);\n    vitrina.____(it);\n}", "auto it = vitrina.find(cislo);\nif (it != ____) {\n    ____[cislo] = std::move(____);\n    vitrina.____(it);\n}")]),
        q({
            "id": "r13_p4", "giver": "melter", "concepts": ["sanitizers", "move", "vector"],
            "starter_code": EMPTY_MAIN, "constraints": {"sanitize": True},
            "tests": [{"input": "poloz mec 5\npoloz stit 8\nvaha\nvezmi\nvaha\n", "expect_output": "vaha 13\nberu stit\nvaha 5\n", "visible": True},
                      {"input": "poloz mec 5\npoloz stit 8\nprohod\nvezmi\nvezmi\nvezmi\n", "expect_output": "beru mec\nberu stit\nnic tu neni\n", "visible": True},
                      {"input": "vezmi\nprohod\nvaha\n", "expect_output": "nic tu neni\nneni co prohodit\nvaha 0\n", "visible": False, "category": "prázdná hromada"},
                      {"input": "poloz a 1\nprohod\npoloz b 2\npoloz c 3\nprohod\nvezmi\nvaha\n", "expect_output": "neni co prohodit\nberu b\nvaha 4\n", "visible": False, "category": "jediný kus a prohození nahoře"}],
            "rewards": {"xp": 65, "gold": 30}, "prerequisites": ["r13_q02"],
            "solution": PILE_OK,
        }, ("Navrhni: hromada na tavení", "Design: the melting pile"),
            ("Návrh je na tobě, tavič popíše jen chování. „poloz mec 5“ položí kus s váhou 5 navrch hromady. „vezmi“ sebere vrchní kus a vypíše „beru mec“, nebo „nic tu neni“. „prohod“ prohodí dva vrchní kusy (nic nevypíše); když jsou míň než dva, vypíše „neni co prohodit“. „vaha“ vypíše součet, třeba „vaha 13“. Paměť hlídá sanitizer, kde ho překladač má.",
             "The design is yours; the melter only describes the behaviour. 'poloz mec 5' puts a piece weighing 5 on top of the pile. 'vezmi' takes the top piece and prints 'beru mec', or 'nic tu neni'. 'prohod' swaps the two top pieces (printing nothing); with fewer than two it prints 'neni co prohodit'. 'vaha' prints the total, e.g. 'vaha 13'. A sanitizer guards memory where the compiler has one."),
            [("Nejbezpečnější paměť je ta, o kterou se stará někdo jiný. Potřebuješ tu vůbec new?", "The safest memory is memory somebody else looks after. Do you need new here at all?"),
             ("Všechno se děje na jednom konci hromady. Který kontejner umí rychle přidat a ubrat na konci? A před každým sáhnutím na vrchní kus ověř, že tam nějaký je.", "Everything happens at one end of the pile. Which container adds and removes quickly at the end? And before touching the top piece, check that there is one."),
             ("Postup: 1) popiš jeden kus strukturou, 2) udělej poloz a vaha, 3) přidej vezmi a vyzkoušej prázdnou hromadu, 4) nakonec prohod.", "Plan: 1) describe one piece with a struct, 2) do poloz and vaha, 3) add vezmi and try an empty pile, 4) prohod last.")]),
    ]


# ---------------------------------------------------------------- 14: Soud Výjimek
LINE_START = r'''#include <iostream>
#include <sstream>
#include <string>

// Příklad: std::istringstream čte z textu stejně, jako std::cin čte ze vstupu.
//   std::istringstream in("Jan 20");
//   std::string jmeno;  int rok;
//   in >> jmeno >> rok;          // Jan, 20
//   if (in >> jmeno) …           // nepravda: slova došla
int main() {
    std::string radek;
    while (std::getline(std::cin, radek)) {
        std::istringstream in(radek);
        std::string jmeno, castka;
        in >> jmeno >> castka;
        std::cout << jmeno << " dluzi " << castka << "\n";
    }
    return 0;
}
'''
LINE_OK = swap(LINE_START, ('''        in >> jmeno >> castka;
        std::cout << jmeno << " dluzi " << castka << "\\n";
''', '''        if (in >> jmeno >> castka) {
            std::cout << jmeno << " dluzi " << castka << "\\n";
        } else {
            std::cout << "neuplny zapis\\n";
        }
'''))

JUDGE_START = r'''#include <iostream>
#include <stdexcept>
#include <string>

// Vrátí délku trestu ve dnech, když je v rozsahu 1 až 30.
// Příklad vyhození: throw std::invalid_argument("text pro cloveka");
int trest(int dny) {
    // TODO: méně než 1 → std::invalid_argument se zprávou "trest musi mit aspon den"
    // TODO: víc než 30 → std::out_of_range se zprávou "trest je moc dlouhy"
    return dny;
}

int main() {
    int dny;
    while (std::cin >> dny) {
        // TODO: zachyť výjimku a vypiš "zamitnuto: " a její zprávu
        const int potvrzeno = trest(dny);   // nejdřív výsledek, teprve pak výpis, jinak by se vypsala půlka řádku
        std::cout << "potvrzeno " << potvrzeno << "\n";
    }
    return 0;
}
'''
JUDGE_OK = swap(JUDGE_START,
    ("    // TODO: méně než 1 → std::invalid_argument se zprávou \"trest musi mit aspon den\"\n", "    if (dny < 1) throw std::invalid_argument(\"trest musi mit aspon den\");\n"),
    ("    // TODO: víc než 30 → std::out_of_range se zprávou \"trest je moc dlouhy\"\n", "    if (dny > 30) throw std::out_of_range(\"trest je moc dlouhy\");\n"),
    ('''        // TODO: zachyť výjimku a vypiš "zamitnuto: " a její zprávu
        const int potvrzeno = trest(dny);   // nejdřív výsledek, teprve pak výpis, jinak by se vypsala půlka řádku
        std::cout << "potvrzeno " << potvrzeno << "\\n";
''', '''        try {
            const int potvrzeno = trest(dny);
            std::cout << "potvrzeno " << potvrzeno << "\\n";
        } catch (const std::exception& e) {
            std::cout << "zamitnuto: " << e.what() << "\\n";
        }
'''))

TIME_START = r'''#include <iostream>
#include <optional>
#include <string>

// "8:30" → 510 minut od půlnoci. Hodiny 0 až 23, minuty 0 až 59, nic navíc. Jinak std::nullopt.
std::optional<int> minuty(const std::string& text) {
    // TODO
    return std::nullopt;
}

int main() {
    std::string text;
    while (std::cin >> text) {
        if (auto m = minuty(text)) {
            std::cout << *m << "\n";
        } else {
            std::cout << "neplatny cas\n";
        }
    }
    return 0;
}
'''
TIME_OK = swap(TIME_START, ('''std::optional<int> minuty(const std::string& text) {
    // TODO
    return std::nullopt;
}
''', '''std::optional<int> cislo(const std::string& s, int max) {
    if (s.empty() || s.size() > 2) return std::nullopt;
    for (char c : s) {
        if (c < '0' || c > '9') return std::nullopt;
    }
    int v = std::stoi(s);
    if (v > max) return std::nullopt;
    return v;
}

std::optional<int> minuty(const std::string& text) {
    std::size_t dvojtecka = text.find(':');
    if (dvojtecka == std::string::npos) return std::nullopt;
    auto h = cislo(text.substr(0, dvojtecka), 23);
    auto m = cislo(text.substr(dvojtecka + 1), 59);
    if (!h || !m) return std::nullopt;
    return *h * 60 + *m;
}
'''))

CALC_OK = r'''#include <iostream>
#include <optional>
#include <sstream>
#include <string>

std::optional<long long> cislo(const std::string& s) {
    try {
        std::size_t pouzito = 0;
        long long v = std::stoll(s, &pouzito);
        if (pouzito != s.size() || v < -1000000 || v > 1000000) return std::nullopt;
        return v;
    } catch (const std::exception&) {
        return std::nullopt;
    }
}

std::string spocitej(const std::string& radek) {
    std::istringstream in(radek);
    std::string prvni, znak, druhe, navic;
    if (!(in >> prvni >> znak >> druhe) || (in >> navic)) return "chyba: neplatny zapis";
    auto a = cislo(prvni);
    auto b = cislo(druhe);
    if (!a || !b) return "chyba: neplatny zapis";
    if (znak == "+") return std::to_string(*a + *b);
    if (znak == "-") return std::to_string(*a - *b);
    if (znak == "*") return std::to_string(*a * *b);
    if (znak != "/") return "chyba: neplatny zapis";
    if (*b == 0) return "chyba: deleni nulou";
    return std::to_string(*a / *b);
}

int main() {
    std::string radek;
    while (std::getline(std::cin, radek)) {
        if (radek.find_first_not_of(" \t\r") == std::string::npos) continue;
        std::cout << spocitej(radek) << "\n";
    }
    return 0;
}
'''


def region14(q) -> list:
    return [
        q({
            "id": "r14_p1", "giver": "recorder", "concepts": ["error_handling", "cin"],
            "starter_code": LINE_START,
            "tests": [{"input": "Jan 20\nEva\nPetr 5\n", "expect_output": "Jan dluzi 20\nneuplny zapis\nPetr dluzi 5\n", "visible": True},
                      {"input": "\nIva 1\n", "expect_output": "neuplny zapis\nIva dluzi 1\n", "visible": False, "category": "prázdný řádek"}],
            "rewards": {"xp": 45, "gold": 20},
            "solution": LINE_OK,
        }, ("Oprav: řádek, kde něco chybí", "Fix: the line with something missing"),
            ("Když na řádku chybí slovo, std::cin >> si ho klidně vezme z dalšího řádku a celý zápis se posune. Proto zapisovatel načte celý řádek a rozebere ho zvlášť přes std::istringstream, který čte z textu jako cin ze vstupu. Zapomněl ale ověřit, že se obě slova opravdu přečetla. U neúplného řádku vypiš „neuplny zapis“.",
             "When a word is missing on a line, std::cin >> happily takes it from the next one and the whole record shifts. So the recorder reads a whole line and takes it apart with std::istringstream, which reads from text the way cin reads input. But he forgot to check that both words were really read. For an incomplete line print 'neuplny zapis'."),
            [("Čtení se nemusí povést. Kdo to ověří, než program výsledek použije?", "Reading may fail. Who checks that before the program uses the result?"),
             ("Výraz in >> a >> b jde dát přímo do podmínky. Platí, jen když se přečetlo všechno.", "The expression in >> a >> b can go straight into a condition. It's true only when everything was read."),
             ("if (in >> ____ >> ____) { … } else { … }", "if (in >> ____ >> ____) { … } else { … }")]),
        q({
            "id": "r14_p2", "giver": "advocate", "concepts": ["exceptions", "error_handling"],
            "starter_code": JUDGE_START,
            "constraints": {"files": [{"file": "main.cpp", "matches": r"\bthrow\b", "message": "chybu má funkce trest ohlásit výjimkou (throw)"}]},
            "tests": [{"input": "5 0 31\n", "expect_output": "potvrzeno 5\nzamitnuto: trest musi mit aspon den\nzamitnuto: trest je moc dlouhy\n", "visible": True},
                      {"input": "1 30 -4\n", "expect_output": "potvrzeno 1\npotvrzeno 30\nzamitnuto: trest musi mit aspon den\n", "visible": False, "category": "krajní hodnoty"}],
            "rewards": {"xp": 45, "gold": 20}, "prerequisites": ["r14_q01"],
            "solution": JUDGE_OK,
        }, ("Napiš: rozsudek s důvodem", "Write: a verdict with a reason"),
            ("Dosud házela výjimky knihovna, teď ji vyhodíš sama. Funkce trest přijme 1 až 30 dní. Jinou hodnotu ohlásí výjimkou se zprávou a main ji zachytí a vypíše „zamitnuto:“ a důvod z metody what(). Přesné zprávy jsou v šabloně. Program musí po zamítnutí pokračovat dalším číslem.",
             "So far the library threw exceptions; now your code will. trest accepts 1 to 30 days. Any other value is reported by an exception with a message; main catches it and prints 'zamitnuto:' and the reason from what(). The exact messages are in the template. After a rejection the program must go on with the next number."),
            [("Funkce, která chybu najde, často neví, co s ní. Proto ji jen ohlásí a rozhodne ten, kdo volal.", "The function that finds an error often doesn't know what to do about it. So it just reports it and the caller decides."),
             ("Try patří dovnitř cyklu. Kdyby byl kolem celého cyklu, první chyba by ho ukončila.", "The try belongs inside the loop. Around the whole loop, the first error would end it."),
             ("if (dny < 1) throw std::____(\"…\");\n…\ntry { … } catch (const std::exception& e) { … e.____() … }", "if (dny < 1) throw std::____(\"…\");\n…\ntry { … } catch (const std::exception& e) { … e.____() … }")]),
        q({
            "id": "r14_p3", "giver": "recorder", "concepts": ["optional", "error_handling", "string"],
            "starter_code": TIME_START,
            "tests": [{"input": "8:30 0:00 23:59\n", "expect_output": "510\n0\n1439\n", "visible": True},
                      {"input": "24:00 8:60 830 ab:10\n", "expect_output": "neplatny cas\n" * 4, "visible": True},
                      {"input": "8:3x :15 7: -1:20 1:2:3 08:05\n", "expect_output": "neplatny cas\n" * 5 + "485\n", "visible": False, "category": "znaky navíc a chybějící části"}],
            "rewards": {"xp": 55, "gold": 25}, "prerequisites": ["r14_q03"],
            "solution": TIME_OK,
        }, ("Napiš: hodina jednání", "Write: the hearing time"),
            ("Zapisovatel potřebuje převést čas „8:30“ na minuty od půlnoci. Lidé ale píšou leccos, proto funkce minuty vrací std::optional: číslo, nebo nic. Zápis má jednu dvojtečku, před ní hodiny 0 až 23 a za ní minuty 0 až 59, obojí jednou nebo dvěma číslicemi. Pozici znaku v textu najde text.find(':') (když tam není, vrátí std::string::npos) a kus textu vyřízne text.substr(začátek, délka).",
             "The recorder needs to turn a time like '8:30' into minutes since midnight. People write all sorts of things, so minuty returns std::optional: a number or nothing. The text has one colon, hours 0 to 23 before it and minutes 0 to 59 after it, each with one or two digits. text.find(':') gives the position of a character (std::string::npos when it isn't there) and text.substr(start, length) cuts out a piece."),
            [("Rozděl problém: jedna malá funkce umí ověřit jedno číslo, druhá z nich složí čas.", "Split the problem: one small function validates a single number, another builds the time from two of them."),
             ("Pomocné funkci dej text a největší povolenou hodnotu. Odmítne prázdný text, jiný znak než číslici a moc velké číslo. Zavoláš ji dvakrát.", "Give the helper the text and the largest allowed value. It rejects an empty text, any non-digit and a number that's too big. Call it twice."),
             ("std::optional<int> cislo(const std::string& s, int max) { /* TODO */ }\n\nstd::size_t d = text.find(':');\nif (d == std::string::npos) return ____;\nauto h = cislo(text.substr(0, d), ____);\nauto m = cislo(text.substr(____), ____);\nif (____) return std::nullopt;", "std::optional<int> cislo(const std::string& s, int max) { /* TODO */ }\n\nstd::size_t d = text.find(':');\nif (d == std::string::npos) return ____;\nauto h = cislo(text.substr(0, d), ____);\nauto m = cislo(text.substr(____), ____);\nif (____) return std::nullopt;")]),
        q({
            "id": "r14_p4", "giver": "advocate", "concepts": ["error_handling", "optional", "exceptions"],
            "starter_code": EMPTY_MAIN,
            "tests": [{"input": "2 + 3\n7 / 2\n10 - 15\n", "expect_output": "5\n3\n-5\n", "visible": True},
                      {"input": "4 / 0\n4 +\nahoj\n6 * 7\n", "expect_output": "chyba: deleni nulou\nchyba: neplatny zapis\nchyba: neplatny zapis\n42\n", "visible": True},
                      {"input": "1 + 2 3\n2x + 1\n5 % 2\n1000001 + 1\n99999999999999999999 + 1\n", "expect_output": "chyba: neplatny zapis\n" * 5, "visible": False, "category": "slova navíc a nesmyslná čísla"},
                      {"input": "\n  \n1000000 * 1000000\n0 / 5\n-6 / 0\n", "expect_output": "1000000000000\n0\nchyba: deleni nulou\n", "visible": False, "category": "prázdné řádky a velký výsledek"}],
            "rewards": {"xp": 70, "gold": 32}, "prerequisites": ["r14_q02", "r14_q03"],
            "solution": CALC_OK,
        }, ("Navrhni: neprůstřelná počítadla", "Design: the unbreakable calculator"),
            ("Advokát chce počítadlo, které nic neshodí. Na každém řádku je příklad jako „7 / 2“: číslo, znak + - * /, číslo, oddělené mezerami. Vypiš výsledek (dělení je celočíselné, tedy 3). Za dělení nulou vypiš „chyba: deleni nulou“ a za cokoli, co nemá správný tvar, „chyba: neplatny zapis“. Čísla smějí být od -1000000 do 1000000, výsledek i větší. Prázdné řádky přeskoč. Funkce si navrhni podle sebe.",
             "The advocate wants a calculator nothing can crash. Each line has an exercise like '7 / 2': a number, one of + - * /, a number, separated by spaces. Print the result (integer division, so 3). For division by zero print 'chyba: deleni nulou' and for anything malformed 'chyba: neplatny zapis'. Numbers may go from -1000000 to 1000000, results may be bigger. Skip blank lines. Design the functions your own way."),
            [("Odděl tři věci: rozebrat řádek, ověřit čísla a spočítat výsledek. Každou jde zkoušet zvlášť.", "Separate three things: taking the line apart, validating numbers and computing the result. Each can be tried on its own."),
             ("Znak i čísla čti nejdřív jako slova, teprve pak je převáděj. Nezapomeň ověřit, že za posledním číslem už nic není. A vejde se milion krát milion do int?", "Read the sign and the numbers as words first, convert afterwards. Remember to check nothing follows the last number. And does a million times a million fit in an int?"),
             ("Postup: 1) po řádcích, prázdné přeskoč, 2) tři slova a žádné čtvrté, 3) převod obou čísel vrací „číslo, nebo nic“, 4) podle znaku počítej, neznámý znak je neplatný zápis.", "Plan: 1) line by line, skip blanks, 2) three words and no fourth, 3) converting a number returns 'a number or nothing', 4) compute by the sign, an unknown sign is malformed.")]),
    ]


# ---------------------------------------------------------------- 15: Dílna Nástrojů
LAMP_START = r'''#include <iostream>
#include <string>

// Barva kontrolky podle teploty: do 40 zelená, do 80 žlutá, jinak červená.
std::string kontrolka(int teplota) {
    if (teplota <= 40) {
        return "zelena";
    }
    if (teplota <= 80) {
        return "zluta";
    }
}

int main() {
    int teplota;
    while (std::cin >> teplota) {
        std::cout << kontrolka(teplota) << "\n";
    }
    return 0;
}
'''
LAMP_OK = swap(LAMP_START, ("        return \"zluta\";\n    }\n", "        return \"zluta\";\n    }\n    return \"cervena\";\n"))

SECOND_START = r'''#include <iostream>

// Stroj hledá druhou nejvyšší teplotu. Někdy se trefí, někdy ne. Kdy?
// Zastav se v cyklu (gdb: break 13, run, pak next) a po každém kroku si vypiš: print x, print nejvyssi, print druha
int main() {
    int n;
    std::cin >> n;
    int nejvyssi = -1000;
    int druha = -1000;
    for (int i = 0; i < n; i++) {
        int x;
        std::cin >> x;
        if (x > nejvyssi) {
            nejvyssi = x;
        } else if (x > druha) {
            druha = x;
        }
    }
    std::cout << druha << "\n";
    return 0;
}
'''
SECOND_OK = swap(SECOND_START, ("            nejvyssi = x;\n", "            druha = nejvyssi;\n            nejvyssi = x;\n"))

SHOP_H = "#pragma once\n\n// Cena po slevě: od 10 kusů o desetinu méně (zaokrouhleno dolů).\nint cena(int kusy, int za_kus);\n"
SHOP_CPP = "#include \"cena.h\"\n\nint cena(int kusy, int za_kus) {\n    int celkem = kusy * za_kus;\n    return kusy >= 10 ? celkem * 9 / 10 : celkem;\n}\n"
SHOP_MAIN = "#include <iostream>\n#include \"cena.h\"\n\nint main() {\n    int kusy, za_kus;\n    std::cin >> kusy >> za_kus;\n    std::cout << cena(kusy, za_kus) << \"\\n\";\n    return 0;\n}\n"
SHOP_TESTS = DT_MAIN + "#include \"cena.h\"\n\nTEST_CASE(\"sleva\") {\n    CHECK(cena(9, 10) == 90);\n    CHECK(cena(10, 10) == 90);\n}\n"
SHOP_CMAKE = '''cmake_minimum_required(VERSION 3.20)
project(Obchod CXX)
set(CMAKE_CXX_STANDARD 20)

# Knihovna: společný kód přeložený jednou. Programy se k ní jen připojí.
add_library(jadro cena.cpp)

add_executable(obchod main.cpp)
target_link_libraries(obchod PRIVATE jadro)

# TODO: druhý program testy ze souboru testy.cpp, připojený ke stejné knihovně
'''
SHOP_CMAKE_OK = swap(SHOP_CMAKE, ("# TODO: druhý program testy ze souboru testy.cpp, připojený ke stejné knihovně\n",
                                  "add_executable(testy testy.cpp)\ntarget_link_libraries(testy PRIVATE jadro)\n"))

LEAP_H = "#pragma once\n\n// Přestupný je rok dělitelný 4. Rok dělitelný 100 přestupný není, ledaže je dělitelný i 400.\nbool prestupny(int rok);\n"
LEAP_START = "#include \"rok.h\"\n\nbool prestupny(int rok) {\n    return rok % 4 == 0;\n}\n"
LEAP_CPP = "#include \"rok.h\"\n\nbool prestupny(int rok) {\n    return (rok % 4 == 0 && rok % 100 != 0) || rok % 400 == 0;\n}\n"
LEAP_TESTS = DT_MAIN + "#include \"rok.h\"\n\n// CHECK(podmínka) čeká pravdu, CHECK_FALSE(podmínka) nepravdu.\nTEST_CASE(\"obyčejné roky\") {\n    CHECK(prestupny(2024));\n    CHECK_FALSE(prestupny(2023));\n}\n\n// TODO: TEST_CASE pro roky dělitelné 100 a 400\n"
LEAP_TESTS_OK = swap(LEAP_TESTS, ("// TODO: TEST_CASE pro roky dělitelné 100 a 400\n", "TEST_CASE(\"století\") {\n    CHECK_FALSE(prestupny(1900));\n    CHECK(prestupny(2000));\n}\n"))

RISE_OK = r'''#include <cstddef>
#include <iostream>
#include <vector>

struct Rada {
    std::size_t zacatek = 0;
    std::size_t delka = 0;
};

Rada nejdelsi_stoupani(const std::vector<int>& mereni) {
    Rada nejlepsi, ted;
    for (std::size_t i = 0; i < mereni.size(); i++) {
        if (i == 0 || mereni[i] <= mereni[i - 1]) {
            ted.zacatek = i;
            ted.delka = 0;
        }
        ted.delka++;
        if (ted.delka > nejlepsi.delka) nejlepsi = ted;
    }
    return nejlepsi;
}

int main() {
    std::vector<int> mereni;
    int x;
    while (std::cin >> x) mereni.push_back(x);
    if (mereni.empty()) {
        std::cout << "zadna mereni\n";
        return 0;
    }
    const Rada r = nejdelsi_stoupani(mereni);
    std::cout << "delka " << r.delka << " od mereni " << r.zacatek + 1 << "\n";
    return 0;
}
'''


def region15(q) -> list:
    def shop(cmake: str) -> str:
        return files(("CMakeLists.txt", cmake), ("main.cpp", SHOP_MAIN), ("cena.h", SHOP_H), ("cena.cpp", SHOP_CPP), ("testy.cpp", SHOP_TESTS))

    def leap(code: str, tests: str) -> str:
        return files(("rok.cpp", code), ("rok.h", LEAP_H), ("testy.cpp", tests))

    return [
        q({
            "id": "r15_p1", "giver": "inspector", "concepts": ["warnings"],
            "starter_code": LAMP_START, "constraints": {"werror": True},
            "tests": [{"input": "20 60 95\n", "expect_output": "zelena\nzluta\ncervena\n", "visible": True},
                      {"input": "40 41 80 81\n", "expect_output": "zelena\nzluta\nzluta\ncervena\n", "visible": False, "category": "přesně na hranici"}],
            "rewards": {"xp": 45, "gold": 20}, "prerequisites": ["r15_q01"],
            "solution": LAMP_OK,
        }, ("Oprav: kontrolka bez odpovědi", "Fix: the lamp with no answer"),
            ("Jedno varování na zahřátí. Kontrolor překládá s -Werror, takže varování je chyba. Hláška [-Wreturn-type] říká, že funkce může dojít na konec a nic nevrátit. Bez varování by program běžel a u horkého stroje udělal cokoli. Přečti si, na který řádek ukazuje, a oprav ho.",
             "One warning to warm up. The inspector compiles with -Werror, so a warning is an error. The message [-Wreturn-type] says the function can reach its end without returning anything. Without the warning the program would run and do anything at all on a hot machine. Read which line it points to and fix it."),
            [("Varování popisuje cestu, na kterou autor zapomněl. Najdi vstup, který po ní půjde.", "A warning describes a path the author forgot. Find the input that takes it."),
             ("Projdi funkci pro teplotu 95. Kolik podmínek platí?", "Walk through the function for temperature 95. How many conditions hold?"),
             ("Za poslední if patří: return ____;", "After the last if: return ____;")]),
        q({
            "id": "r15_p2", "giver": "mechanic", "concepts": ["debugger"],
            "starter_code": SECOND_START,
            "tests": [{"input": "3\n9 5 7\n", "expect_output": "7\n", "visible": True},
                      {"input": "3\n5 7 9\n", "expect_output": "7\n", "visible": True},
                      {"input": "4\n1 9 2 10\n", "expect_output": "9\n", "visible": False, "category": "rekord až na konci"},
                      {"input": "2\n-5 -8\n", "expect_output": "-8\n", "visible": False, "category": "mráz"}],
            "rewards": {"xp": 50, "gold": 22}, "prerequisites": ["r15_q02"],
            "solution": SECOND_OK,
        }, ("Oprav: stříbrná teplota", "Fix: the silver temperature"),
            ("Tahle závada nespadne ani nevaruje, jen někdy vyjde špatné číslo. Pro 9 5 7 je výsledek správný, pro 5 7 9 ne. Takovou chybu najdeš krokováním: zastav se v cyklu, po každém čísle si vypiš obě proměnné a porovnej je s tím, co bys čekal ty. První rozdíl je místo chyby.",
             "This fault doesn't crash or warn, it just gives a wrong number sometimes. For 9 5 7 the result is right, for 5 7 9 it isn't. You find such a bug by stepping: stop in the loop, print both variables after every number and compare them with what you expect. The first difference is where the bug is."),
            [("Nejdřív si pro 5 7 9 napiš na papír, co má být v obou proměnných po každém čísle. Pak to porovnej s debuggerem.", "First write down for 5 7 9 what both variables should hold after each number. Then compare with the debugger."),
             ("Podívej se na okamžik, kdy přijde nový rekord. Kam se poděl ten starý?", "Look at the moment a new record arrives. Where did the old one go?"),
             ("Než přepíšeš nejvyssi, ulož její hodnotu: ____ = ____;", "Before overwriting nejvyssi, save its value: ____ = ____;")]),
        q({
            "id": "r15_p3", "giver": "tester", "concepts": ["cmake", "unit_tests"], "bundled": ["doctest.h"],
            "starter_code": shop(SHOP_CMAKE),
            "constraints": {"files": [
                {"file": "CMakeLists.txt", "matches": r"add_library\s*\(\s*jadro[^)]*\bcena\.cpp\b", "message": "knihovna jadro má obsahovat cena.cpp"},
                {"file": "CMakeLists.txt", "matches": r"add_executable\s*\(\s*testy[^)]*\btesty\.cpp\b", "message": "přidej program testy ze souboru testy.cpp"},
                {"file": "CMakeLists.txt", "matches": r"target_link_libraries\s*\(\s*testy[^)]*\bjadro\b", "message": "připoj program testy ke knihovně jadro"}]},
            "tests": [{"input": "", "expect_contains": "Status: SUCCESS!", "sources": ["testy.cpp", "cena.cpp"], "visible": True, "category": "unit testy (doctest)"},
                      {"input": "20 5\n", "expect_output": "90\n", "sources": ["main.cpp", "cena.cpp"], "visible": False, "category": "program obchod"}],
            "rewards": {"xp": 50, "gold": 22}, "prerequisites": ["r15_q06"],
            "solution": shop(SHOP_CMAKE_OK),
        }, ("Doplň: jedna knihovna, dva programy", "Complete: one library, two programs"),
            ("Když dva programy potřebují stejný kód, nemusíš ho vypisovat u obou. add_library z něj udělá knihovnu a target_link_libraries ji k programu připojí. Program obchod už to tak má. Podle něj přidej program testy. Kód ani testy neměň, chybí jen recept.",
             "When two programs need the same code, you don't have to list it for both. add_library turns it into a library and target_link_libraries attaches it to a program. The obchod program already does that. Add the testy program the same way. Don't change the code or tests, only the recipe is missing."),
            [("Recept odpovídá na dvě otázky: z čeho se program staví a co k němu ještě patří.", "The recipe answers two questions: what the program is built from and what else belongs to it."),
             ("Podívej se na dva řádky programu obchod. Pro testy se změní jméno a zdrojový soubor, knihovna zůstane.", "Look at the two lines of the obchod program. For testy the name and the source file change, the library stays."),
             ("add_executable(testy ____)\ntarget_link_libraries(____ PRIVATE ____)", "add_executable(testy ____)\ntarget_link_libraries(____ PRIVATE ____)")]),
        q({
            "id": "r15_p4", "giver": "tester", "concepts": ["unit_tests"], "bundled": ["doctest.h"],
            "starter_code": leap(LEAP_START, LEAP_TESTS),
            "tests": [{"input": "", "expect_contains": "Status: SUCCESS!", "visible": True, "category": "tvoje testy na tvém kódu"},
                      {"input": "", "mutant": {"rok.cpp": LEAP_START}, "visible": True, "category": "chyba: jen dělitelnost 4",
                       "message": "Tvoje testy neodhalily verzi, která rok 1900 prohlásí za přestupný. Přidej CHECK_FALSE pro rok dělitelný 100."},
                      {"input": "", "mutant": {"rok.cpp": LEAP_CPP.replace(" || rok % 400 == 0", "")}, "visible": True, "category": "chyba: zapomenutých 400",
                       "message": "Tvoje testy neodhalily verzi, která zapomíná na roky dělitelné 400. Přidej CHECK pro takový rok."}],
            "rewards": {"xp": 55, "gold": 25}, "prerequisites": ["r15_q07"],
            "solution": leap(LEAP_CPP, LEAP_TESTS_OK),
        }, ("Napiš: nejdřív test, pak oprava", "Write: test first, then the fix"),
            ("Kalendář dílny plete století. Pracuj v pořadí, které používají zkušení: nejdřív napiš test, který chybu ukáže, spusť ho a ověř, že opravdu selže. Teprve potom oprav rok.cpp. Pravidlo je v rok.h. K tomu nová kontrola: CHECK_FALSE projde, když podmínka neplatí.",
             "The workshop calendar gets centuries wrong. Work in the order experienced people use: first write a test that shows the bug, run it and see it really fail. Only then fix rok.cpp. The rule is in rok.h. And a new check: CHECK_FALSE passes when the condition is false."),
            [("Test, který nikdy neselhal, nic nedokazuje. Proto ho spusť ještě před opravou.", "A test that never failed proves nothing. So run it before the fix."),
             ("Pravidlo má dvě výjimky a každá potřebuje svůj rok. Vezmi takový, na kterém se výjimka projeví.", "The rule has two exceptions and each needs its own year. Pick one where the exception matters."),
             ("CHECK_FALSE(prestupny(____));   // dělitelný 100, ne 400\nCHECK(prestupny(____));         // dělitelný 400\n// rok.cpp: (dělitelný 4 a ne ____) nebo ____", "CHECK_FALSE(prestupny(____));   // divisible by 100, not 400\nCHECK(prestupny(____));         // divisible by 400\n// rok.cpp: (divisible by 4 and not ____) or ____")]),
        q({
            "id": "r15_p5", "giver": "inspector", "concepts": ["warnings", "debugger"],
            "starter_code": EMPTY_MAIN, "constraints": {"werror": True},
            "tests": [{"input": "3 5 4 6 8 2\n", "expect_output": "delka 3 od mereni 3\n", "visible": True},
                      {"input": "9 7 5\n", "expect_output": "delka 1 od mereni 1\n", "visible": True},
                      {"input": "", "expect_output": "zadna mereni\n", "visible": False, "category": "žádná měření"},
                      {"input": "1 2 2 3 1 5\n", "expect_output": "delka 2 od mereni 1\n", "visible": False, "category": "stejné hodnoty a shoda délek"},
                      {"input": "5 1 2 3 4\n", "expect_output": "delka 4 od mereni 2\n", "visible": False, "category": "řada až do konce"}],
            "rewards": {"xp": 70, "gold": 32}, "prerequisites": ["r15_q04"],
            "solution": RISE_OK,
        }, ("Navrhni: kdy se stroj zahříval", "Design: when the machine heated up"),
            ("Kontrolor má řadu teplot (celá čísla do konce vstupu) a chce vědět, kdy teplota nejdéle bez přestávky stoupala. Pro „3 5 4 6 8 2“ vypiš „delka 3 od mereni 3“, protože 4 6 8 začíná třetím měřením. Stejná hodnota stoupání přeruší. Při shodě platí dřívější úsek. Bez měření vypiš „zadna mereni“. Jak program rozdělíš, je na tobě, překládá se s -Werror.",
             "The inspector has a series of temperatures (integers until the input ends) and wants to know when it rose longest without a break. For '3 5 4 6 8 2' print 'delka 3 od mereni 3', because 4 6 8 starts at the third measurement. An equal value breaks the rise. On ties the earlier stretch wins. With no measurements print 'zadna mereni'. How you split the program is up to you; it's compiled with -Werror."),
            [("Projdi příklad rukou a všímej si, co si musíš pamatovat o úseku, ve kterém právě jsi, a co o nejlepším dosud.", "Walk the example by hand and notice what you must remember about the stretch you're in and what about the best so far."),
             ("U každého čísla rozhodni jedinou věc: pokračuje úsek, nebo začíná nový? Nejlepší úsek pak porovnej hned, ať nezapomeneš na ten poslední.", "For each number decide one thing: does the stretch go on or does a new one start? Compare with the best right away so the last one isn't forgotten."),
             ("Postup: 1) načti čísla a vyřeš prázdný vstup, 2) funkce najde začátek a délku, 3) main vypíše začátek počítaný od 1. Indexy měj ve stejném typu jako size(), jinak se ozve varování.", "Plan: 1) read the numbers and handle empty input, 2) a function finds start and length, 3) main prints the start counted from 1. Keep indices in the same type as size(), or a warning appears.")]),
    ]


# ---------------------------------------------------------------- 16: Akademie Moderního C++
WEEK_START = r'''#include <array>
#include <iostream>

// std::array je pole pevné délky. Délka je součást typu, proto ji překladač musí znát už při překladu.
// Příklad: std::array<int, 3> body = {};   // tři nuly
int main() {
    int dni;
    dni = 7;
    std::array<int, dni> hodiny = {};
    int den, h;
    while (std::cin >> den >> h) hodiny[(den - 1) % dni] += h;
    for (int x : hodiny) std::cout << x << " ";
    std::cout << "\n";
    return 0;
}
'''
WEEK_OK = swap(WEEK_START, ("    int dni;\n    dni = 7;\n", "    constexpr int dni = 7;\n"))

SPLIT_START = r'''#include <iostream>

// Funkce smí vrátit jen jednu hodnotu. Když potřebuješ dvě, zabal je do struktury:
struct Cas {
    int hodiny;
    int minuty;
};

Cas rozdel(int minut) {
    // TODO: vrať hodiny a zbylé minuty, například return {1, 30};
    return {0, minut};
}

int main() {
    int celkem;
    while (std::cin >> celkem) {
        // Příklad rozbalení: auto [a, b] = funkce();
        Cas vysledek = rozdel(celkem);   // TODO: rozbal do proměnných h a m
        std::cout << vysledek.hodiny << " h " << vysledek.minuty << " min\n";
    }
    return 0;
}
'''
SPLIT_OK = swap(SPLIT_START, ("    // TODO: vrať hodiny a zbylé minuty, například return {1, 30};\n    return {0, minut};\n", "    return {minut / 60, minut % 60};\n"),
                ("        // Příklad rozbalení: auto [a, b] = funkce();\n        Cas vysledek = rozdel(celkem);   // TODO: rozbal do proměnných h a m\n", "        auto [h, m] = rozdel(celkem);\n"),
                ("vysledek.hodiny << \" h \" << vysledek.minuty", "h << \" h \" << m"))

WINDOW_START = r'''#include <cstddef>
#include <iostream>
#include <span>
#include <vector>

// Součet libovolné souvislé řady. Příklad výřezu: std::span<const int>(v).subspan(2, 3) jsou tři prvky od indexu 2.
int soucet(std::span<const int> rada) {
    int s = 0;
    for (int x : rada) s += x;
    return s;
}

int main() {
    std::vector<int> body;
    int x;
    while (std::cin >> x) body.push_back(x);
    // TODO: vypiš největší součet tří sousedních čísel; když jich je méně než tři, vypiš "malo cisel"
    std::cout << soucet(body) << "\n";
    return 0;
}
'''
WINDOW_OK = swap(WINDOW_START, ('''    // TODO: vypiš největší součet tří sousedních čísel; když jich je méně než tři, vypiš "malo cisel"
    std::cout << soucet(body) << "\\n";
''', '''    if (body.size() < 3) {
        std::cout << "malo cisel\\n";
        return 0;
    }
    std::span<const int> pohled(body);
    int nejlepsi = soucet(pohled.subspan(0, 3));
    for (std::size_t i = 1; i + 3 <= pohled.size(); i++) {
        int s = soucet(pohled.subspan(i, 3));
        if (s > nejlepsi) nejlepsi = s;
    }
    std::cout << nejlepsi << "\\n";
'''))

GRADES_START = r'''#include <algorithm>
#include <iostream>
#include <string>
#include <vector>

struct Student {
    std::string jmeno;
    int body = 0;
};

int main() {
    std::vector<Student> studenti;
    Student s;
    while (std::cin >> s.jmeno >> s.body) studenti.push_back(s);

    // Příklad: std::ranges::sort(cisla, [](int a, int b) { return a > b; });      // celý kontejner, bez begin a end
    // Příklad: std::ranges::count_if(cisla, [](int x) { return x > 0; })          // kolik jich splní podmínku
    // Příklad: std::ranges::sort(slova, {}, [](const std::string& w) { return w.size(); });
    //          třetí argument je projekce: podle čeho se porovnává (tady podle délky)
    // TODO: seřaď od nejvíc bodů, při shodě podle jména
    // TODO: spočítej, kolik studentů má aspoň 50 bodů
    long long uspelo = 0;

    for (const Student& x : studenti) std::cout << x.jmeno << " " << x.body << "\n";
    std::cout << "uspelo: " << uspelo << "\n";
    return 0;
}
'''
GRADES_OK = swap(GRADES_START, ("    // TODO: seřaď od nejvíc bodů, při shodě podle jména\n    // TODO: spočítej, kolik studentů má aspoň 50 bodů\n    long long uspelo = 0;\n",
    '''    std::ranges::sort(studenti, [](const Student& a, const Student& b) {
        if (a.body != b.body) return a.body > b.body;
        return a.jmeno < b.jmeno;
    });
    auto uspelo = std::ranges::count_if(studenti, [](const Student& x) { return x.body >= 50; });
'''))

WORDS_OK = r'''#include <algorithm>
#include <iostream>
#include <map>
#include <ranges>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

std::vector<std::string> slova(std::string_view text) {
    std::vector<std::string> out;
    std::string slovo;
    for (char c : text) {
        if (c >= 'A' && c <= 'Z') c = static_cast<char>(c - 'A' + 'a');
        if (c >= 'a' && c <= 'z') {
            slovo += c;
        } else if (!slovo.empty()) {
            out.push_back(slovo);
            slovo.clear();
        }
    }
    if (!slovo.empty()) out.push_back(slovo);
    return out;
}

int main() {
    std::map<std::string, int> pocty;
    std::string radek;
    while (std::getline(std::cin, radek)) {
        for (const std::string& s : slova(radek)) pocty[s]++;
    }
    if (pocty.empty()) {
        std::cout << "zadna slova\n";
        return 0;
    }
    std::vector<std::pair<std::string, int>> poradi(pocty.begin(), pocty.end());
    std::ranges::sort(poradi, [](const auto& a, const auto& b) {
        if (a.second != b.second) return a.second > b.second;
        return a.first < b.first;
    });
    for (const auto& [slovo, pocet] : poradi | std::views::take(3)) std::cout << slovo << " " << pocet << "\n";
    return 0;
}
'''


def region16(q) -> list:
    return [
        q({
            "id": "r16_p1", "giver": "lecturer", "concepts": ["constexpr"],
            "starter_code": WEEK_START,
            "constraints": {"files": [{"file": "main.cpp", "matches": r"\bconstexpr\b", "message": "délku pole označ constexpr"}]},
            "tests": [{"input": "1 3\n7 2\n8 4\n", "expect_output": "7 0 0 0 0 0 2 \n", "visible": True},
                      {"input": "", "expect_output": "0 0 0 0 0 0 0 \n", "visible": False, "category": "volný týden"}],
            "rewards": {"xp": 45, "gold": 20},
            "solution": WEEK_OK,
        }, ("Oprav: týden neznámé délky", "Fix: a week of unknown length"),
            ("Rozvrh používá std::array, pole pevné délky. Překladač ho odmítne, protože proměnná dni dostane hodnotu až za běhu a on potřebuje délku znát předem. Slovo constexpr před proměnnou znamená „tuhle hodnotu spočítej už při překladu“. Uprav dva řádky s proměnnou dni.",
             "The timetable uses std::array, an array of fixed length. The compiler rejects it because dni only gets its value at run time and the length must be known in advance. The word constexpr before a variable means 'compute this value at compile time'. Change the two lines with dni."),
            [("Rozliš, co se ví při překladu a co až za běhu. Kam patří počet dní v týdnu?", "Separate what is known at compile time from what is known only at run time. Where does the number of days in a week belong?"),
             ("Konstanta musí hodnotu dostat hned při vzniku, ne na dalším řádku.", "A constant must get its value right when it's created, not on the next line."),
             ("____ int dni = ____;", "____ int dni = ____;")]),
        q({
            "id": "r16_p2", "giver": "lecturer", "concepts": ["structured_bindings"],
            "starter_code": SPLIT_START,
            "constraints": {"files": [{"file": "main.cpp", "matches": r"auto\s*&?\s*\[\s*\w+\s*,\s*\w+\s*\]\s*=\s*rozdel", "message": "výsledek rozbal: auto [h, m] = rozdel(…)"}]},
            "tests": [{"input": "90 45\n", "expect_output": "1 h 30 min\n0 h 45 min\n", "visible": True},
                      {"input": "0 60 1441\n", "expect_output": "0 h 0 min\n1 h 0 min\n24 h 1 min\n", "visible": False, "category": "celé hodiny"}],
            "rewards": {"xp": 45, "gold": 20}, "prerequisites": ["r16_q02"],
            "solution": SPLIT_OK,
        }, ("Napiš: dvě odpovědi najednou", "Write: two answers at once"),
            ("Structured bindings neumí rozbalit jen dvojice z mapy, ale i strukturu. Hodí se to, když funkce vrací víc hodnot. Dopiš rozdel, ať z minut udělá hodiny a zbylé minuty, a v main výsledek rozbal do dvou pojmenovaných proměnných.",
             "Structured bindings can unpack not only pairs from a map but also a struct. That's handy when a function returns several values. Finish rozdel so it turns minutes into hours and leftover minutes, and unpack the result in main into two named variables."),
            [("Pořadí jmen v hranatých závorkách odpovídá pořadí členů struktury.", "The order of names in the brackets follows the order of the struct's members."),
             ("Hodiny dá celočíselné dělení šedesáti, zbytek jsou minuty.", "Integer division by sixty gives hours, the remainder is minutes."),
             ("return {minut ____ 60, minut ____ 60};\nauto [____, ____] = rozdel(celkem);", "return {minut ____ 60, minut ____ 60};\nauto [____, ____] = rozdel(celkem);")]),
        q({
            "id": "r16_p3", "giver": "student", "concepts": ["string_view_span"],
            "starter_code": WINDOW_START,
            "constraints": {"files": [{"file": "main.cpp", "matches": r"subspan\s*\(\s*[A-Za-z_]", "message": "trojici vyřízni přes subspan, nekopíruj ji"}]},
            "tests": [{"input": "1 5 2 8 3\n", "expect_output": "15\n", "visible": True},
                      {"input": "4 4\n", "expect_output": "malo cisel\n", "visible": True},
                      {"input": "-5 -2 -9 -1\n", "expect_output": "-12\n", "visible": False, "category": "samá záporná čísla"},
                      {"input": "1 1 1 9 9 9\n", "expect_output": "27\n", "visible": False, "category": "nejlepší trojice na konci"}],
            "rewards": {"xp": 55, "gold": 25}, "prerequisites": ["r16_q04"],
            "solution": WINDOW_OK,
        }, ("Napiš: nejlepší tři dny", "Write: the best three days"),
            ("Student hledá tři dny po sobě, kdy získal nejvíc bodů. Funkce soucet už bere std::span, takže jí stačí ukázat správný kus: subspan(začátek, počet) vyřízne pohled a nic nekopíruje. Vypiš největší součet tří sousedních čísel, nebo „malo cisel“, když jich jsou méně než tři.",
             "The student looks for the three days in a row with the most points. soucet already takes a std::span, so you just have to show it the right piece: subspan(start, count) cuts a view and copies nothing. Print the largest sum of three neighbouring numbers, or 'malo cisel' when there are fewer than three."),
            [("Představ si okénko přes tři čísla, které se posouvá po jednom. Kde naposledy ještě nevyčnívá?", "Imagine a window over three numbers sliding by one. Where is the last place it doesn't stick out?"),
             ("Jako první nejlepší výsledek vezmi součet první trojice, ne nulu. Body můžou být záporné.", "Take the first triple's sum as the first best result, not zero. Points can be negative."),
             ("std::span<const int> pohled(body);\nint nejlepsi = soucet(pohled.subspan(0, 3));\nfor (std::size_t i = 1; i + 3 <= ____; i++) { … subspan(____, ____) … }", "std::span<const int> pohled(body);\nint nejlepsi = soucet(pohled.subspan(0, 3));\nfor (std::size_t i = 1; i + 3 <= ____; i++) { … subspan(____, ____) … }")]),
        q({
            "id": "r16_p4", "giver": "examiner", "concepts": ["ranges", "lambdas"],
            "starter_code": GRADES_START,
            "constraints": {"files": [{"file": "main.cpp", "matches": r"std::ranges::sort\s*\(\s*studenti", "message": "seřaď studenty přes std::ranges::sort"},
                                      {"file": "main.cpp", "matches": r"std::ranges::count_if\s*\(\s*studenti", "message": "spočítej úspěšné přes std::ranges::count_if"}]},
            "tests": [{"input": "Iva 40\nJan 90\nEva 60\n", "expect_output": "Jan 90\nEva 60\nIva 40\nuspelo: 2\n", "visible": True},
                      {"input": "Petr 50\nAda 50\nBo 49\n", "expect_output": "Ada 50\nPetr 50\nBo 49\nuspelo: 2\n", "visible": True},
                      {"input": "", "expect_output": "uspelo: 0\n", "visible": False, "category": "prázdná třída"}],
            "rewards": {"xp": 55, "gold": 25}, "prerequisites": ["r16_q05"],
            "solution": GRADES_OK,
        }, ("Napiš: výsledková listina", "Write: the results list"),
            ("Zkoušející chce výsledky od nejlepšího, při stejných bodech podle abecedy, a pod nimi počet těch, kdo mají aspoň 50 bodů. Algoritmy v std::ranges berou celý kontejner, bez begin a end. V šabloně máš příklady řazení, počítání i projekce, kterou využiješ v dalším úkolu.",
             "The examiner wants results from the best, alphabetical on equal points, followed by how many have at least 50 points. Algorithms in std::ranges take the whole container, without begin and end. The template has examples of sorting, counting and a projection, which you'll use in the next task."),
            [("Lambda pro řazení odpovídá na otázku, kdo má stát dřív. Lambda pro počítání odpovídá ano, nebo ne.", "The sorting lambda answers who comes first. The counting lambda answers yes or no."),
             ("Porovnání má dvě pravidla: body rozhodují, jméno jen při shodě. Studenta ber jako const Student&.", "The comparison has two rules: points decide, the name only on a tie. Take a student as const Student&."),
             ("std::ranges::sort(studenti, [](const Student& a, const Student& b) {\n    if (a.body != b.body) return ____;\n    return ____;\n});\nauto uspelo = std::ranges::count_if(studenti, ____);", "std::ranges::sort(studenti, [](const Student& a, const Student& b) {\n    if (a.body != b.body) return ____;\n    return ____;\n});\nauto uspelo = std::ranges::count_if(studenti, ____);")]),
        q({
            "id": "r16_p5", "giver": "student", "concepts": ["ranges", "structured_bindings", "string_view_span"],
            "starter_code": EMPTY_MAIN,
            "tests": [{"input": "Drak spi. Drak sni, spi drak!\n", "expect_output": "drak 3\nspi 2\nsni 1\n", "visible": True},
                      {"input": "b a\nc d\n", "expect_output": "a 1\nb 1\nc 1\n", "visible": True},
                      {"input": "... 123 !\n", "expect_output": "zadna slova\n", "visible": False, "category": "text bez písmen"},
                      {"input": "mec-stit,MEC\nstit2stit\n", "expect_output": "stit 3\nmec 2\n", "visible": False, "category": "slova bez mezer, jen dvě různá"},
                      {"input": "", "expect_output": "zadna slova\n", "visible": False, "category": "prázdný vstup"}],
            "rewards": {"xp": 75, "gold": 35}, "prerequisites": ["r16_q04", "r16_q02"],
            "solution": WORDS_OK,
        }, ("Navrhni: o čem se v knize mluví", "Design: what the book is about"),
            ("Student chce z textu tři nejčastější slova. Slovo je souvislá řada písmen a až z, na velikosti písmen nezáleží a cokoli jiného slova odděluje. Pro „Drak spi. Drak sni, spi drak!“ vypiš na tři řádky „drak 3“, „spi 2“ a „sni 1“. Při stejném počtu rozhoduje abeceda. Když je slov méně, vypiš všechna, a když není žádné, „zadna slova“. Návrh je na tobě, zkus využít, co učí Akademie.",
             "The student wants the three most frequent words of a text. A word is a run of letters a to z, case doesn't matter, and anything else separates words. For 'Drak spi. Drak sni, spi drak!' print 'drak 3', 'spi 2' and 'sni 1' on three lines. On equal counts the alphabet decides. With fewer words print them all, and with none 'zadna slova'. The design is yours; try to use what the Academy teaches."),
            [("Rozděl práci na tři kroky, které na sobě nezávisí: najít slova, spočítat je, vybrat nejčastější.", "Split the work into three independent steps: find the words, count them, pick the most frequent."),
             ("Čtení po slovech přes >> nestačí, protože „mec-stit“ jsou dvě slova. Text procházej po znacích. Mapa umí počítat, ale neseřadí se podle počtu, na to ji přelij do vectoru dvojic.", "Reading words with >> isn't enough, because 'mec-stit' is two words. Go through the text character by character. A map can count but won't sort by count; pour it into a vector of pairs for that."),
             ("Postup: 1) funkce vrátí slova z jednoho řádku, i to poslední na jeho konci, 2) mapa slovo → počet, 3) vector dvojic seřazený podle počtu a pak jména, 4) vypiš nejvýš tři.", "Plan: 1) a function returns the words of one line, including the last one at its end, 2) a map word → count, 3) a vector of pairs sorted by count, then name, 4) print at most three.")]),
    ]


def build(quest) -> list:
    """Všechny mezikroky 2. dějství; rozmístění do Kodexu dělá region1_content.main()."""
    import act2_practice_board

    def maker(region: int):
        return lambda d, *rest: quest({"phase": 8, "region": region, "type": "native", "practice": True, **d}, *rest)

    makers = {11: region11, 12: region12, 13: region13, 14: region14, 15: region15, 16: region16, 17: act2_practice_board.region17}
    return [q for region, make in makers.items() for q in make(maker(region))]

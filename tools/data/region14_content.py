"""2. dějství, Soud Výjimek (M12): questy, Kodex a dialogy. Ve Stromu Znalostí sloupec "13", ve hře region 14.

Volá ho tools/data/region1_content.py. Questy typu „native“ (skutečný kompilátor). DESIGN_ONBOARDING §14.3:
„soudní spory, validace vstupů – robustní program, který nespadne na špatný vstup“.
Pojmy: nezachycená výjimka ukončí program, std::stoi a jeho výjimky, vlastní výjimka z std::runtime_error,
std::optional místo výjimky, bezpečnost při výjimkách (RAII), noexcept a std::vector, std::expected (C++23) jen v Kodexu.
"""
from __future__ import annotations

FILE_COUNTER = r'''#include <iostream>
#include <stdexcept>

int otevrenych = 0;   // kolik spisů je právě otevřených

'''


def build(quest, tr) -> dict:
    p14 = {"phase": 8, "region": 14, "type": "native"}

    def q14(d: dict, *rest):
        return quest({**p14, **d}, *rest)

    stoi_start = r'''#include <iostream>
#include <string>

int main() {
    std::string radek;
    int soucet = 0;
    int zamitnuto = 0;
    while (std::getline(std::cin, radek)) {
        soucet += std::stoi(radek);   // "abc" vyhodí std::invalid_argument – a program spadne
    }
    std::cout << soucet << " " << zamitnuto << "\n";
    return 0;
}
'''
    stoi_ok = stoi_start.replace('''        soucet += std::stoi(radek);   // "abc" vyhodí std::invalid_argument – a program spadne
''', '''        try {
            soucet += std::stoi(radek);
        } catch (const std::exception&) {   // invalid_argument i out_of_range
            zamitnuto++;
        }
''')

    own_head = r'''#include <iostream>
#include <stdexcept>
#include <string>

'''
    own_todo = "// TODO: class NeplatnaZaloba – potomek std::runtime_error, konstruktor předá zprávu předkovi\n\n"
    own_def = ("class NeplatnaZaloba : public std::runtime_error {\npublic:\n"
               "    explicit NeplatnaZaloba(const std::string& zprava) : std::runtime_error(zprava) {}\n};\n\n")
    own_tail = r'''int posud(int dukazu) {
    if (dukazu < 0) throw NeplatnaZaloba("zaporny pocet dukazu");
    if (dukazu == 0) throw NeplatnaZaloba("bez dukazu");
    return dukazu >= 3 ? 1 : 0;
}

int main() {
    int d;
    while (std::cin >> d) {
        try {
            std::cout << (posud(d) ? "vinen" : "nevinen") << "\n";
        } catch (const NeplatnaZaloba& e) {
            std::cout << "zamitnuto: " << e.what() << "\n";
        }
    }
    return 0;
}
'''

    opt_head = r'''#include <iostream>
#include <optional>
#include <string>

'''
    opt_todo = r'''// Vrať číslo, nebo std::nullopt, když s není celé číslo (ani "4x", ani "abc").
std::optional<int> precti(const std::string& s) {
    return std::stoi(s);   // TODO: tohle u "abc" vyhodí výjimku a "4x" přečte jako 4
}
'''
    opt_def = r'''// Vrať číslo, nebo std::nullopt, když s není celé číslo (ani "4x", ani "abc").
std::optional<int> precti(const std::string& s) {
    try {
        std::size_t pouzito = 0;
        int v = std::stoi(s, &pouzito);
        if (pouzito != s.size()) return std::nullopt;   // za číslem něco zbylo
        return v;
    } catch (const std::exception&) {
        return std::nullopt;
    }
}
'''
    opt_tail = r'''
int main() {
    std::string s;
    int soucet = 0;
    int spatnych = 0;
    while (std::cin >> s) {
        std::optional<int> v = precti(s);
        if (v) {
            soucet += *v;
        } else {
            spatnych++;
        }
    }
    std::cout << soucet << " " << spatnych << "\n";
    return 0;
}
'''

    raii_body_start = r'''void otevri() { otevrenych++; }
void zavri() { otevrenych--; }

int zpracuj(int spis) {
    otevri();
    if (spis < 0) throw std::invalid_argument("zaporny spis");   // zavri() se pak nezavolá!
    int vysledek = spis * 2;
    zavri();
    return vysledek;
}
'''
    raii_body_ok = r'''class OtevrenySpis {   // RAII: konstruktor otevře, destruktor zavře – i když letí výjimka
public:
    OtevrenySpis() { otevrenych++; }
    ~OtevrenySpis() { otevrenych--; }
    OtevrenySpis(const OtevrenySpis&) = delete;
    OtevrenySpis& operator=(const OtevrenySpis&) = delete;
};

int zpracuj(int spis) {
    OtevrenySpis s;
    if (spis < 0) throw std::invalid_argument("zaporny spis");
    return spis * 2;
}
'''
    raii_main = r'''
int main() {
    int x;
    int soucet = 0;
    int chyb = 0;
    while (std::cin >> x) {
        try {
            soucet += zpracuj(x);
        } catch (const std::invalid_argument&) {
            chyb++;
        }
    }
    std::cout << soucet << " " << chyb << " otevreno:" << otevrenych << "\n";
    return 0;
}
'''

    nx_start = r'''#include <iostream>
#include <string>
#include <utility>
#include <vector>

int kopii = 0;

struct Spis {
    std::string text;
    explicit Spis(std::string t) : text(std::move(t)) {}
    Spis(const Spis& o) : text(o.text) { kopii++; }
    Spis(Spis&& o) : text(std::move(o.text)) {}   // přesun – ale bez slibu noexcept
    Spis& operator=(const Spis& o) { text = o.text; kopii++; return *this; }
    Spis& operator=(Spis&& o) { text = std::move(o.text); return *this; }
};

int main() {
    int n;
    std::cin >> n;
    std::vector<Spis> archiv;
    for (int i = 0; i < n; i++) {
        archiv.emplace_back("spis" + std::to_string(i));
    }
    std::size_t znaku = 0;
    for (const Spis& s : archiv) znaku += s.text.size();
    std::cout << archiv.size() << " " << znaku << " kopii:" << kopii << "\n";
    return 0;
}
'''
    nx_ok = nx_start.replace("    Spis(Spis&& o) : text(std::move(o.text)) {}   // přesun – ale bez slibu noexcept\n",
                             "    Spis(Spis&& o) noexcept : text(std::move(o.text)) {}   // noexcept: vector smí při růstu přesouvat\n") \
        .replace("    Spis& operator=(Spis&& o) {", "    Spis& operator=(Spis&& o) noexcept {")

    exam_start = r'''#include <iostream>
#include <map>
#include <sstream>
#include <string>

// Soudní kniha – každý řádek vstupu je jeden zápis:
//   pokuta <jmeno> <castka>   – jmeno dluží o castka víc
//   platba <jmeno> <castka>   – jmeno zaplatil castka
// castka je celé číslo 1 až 1000000 (nic za ním, žádné "12abc", "1e5" ani obří čísla).
// Cokoli jiného (neznámý příkaz, chybějící nebo přebývající slovo, špatná částka) zamítni a počítej.
// Prázdné řádky přeskoč. Program nesmí spadnout na žádný vstup.
// Výstup: pro každé jméno z platných zápisů (abecedně) "<jmeno> <dluh>", nakonec "zamitnuto: <N>".

int main() {
    return 0;
}
'''
    exam_ok = r'''#include <iostream>
#include <map>
#include <optional>
#include <sstream>
#include <string>

std::optional<long long> castka(const std::string& s) {
    try {
        std::size_t pouzito = 0;
        long long v = std::stoll(s, &pouzito);
        if (pouzito != s.size() || v < 1 || v > 1000000) return std::nullopt;
        return v;
    } catch (const std::exception&) {
        return std::nullopt;
    }
}

int main() {
    std::map<std::string, long long> dluh;
    int zamitnuto = 0;
    std::string radek;
    while (std::getline(std::cin, radek)) {
        std::istringstream in(radek);
        std::string prikaz, jmeno, cislo, navic;
        if (!(in >> prikaz)) continue;   // prázdný řádek
        if (!(in >> jmeno >> cislo) || (in >> navic)) {
            zamitnuto++;
            continue;
        }
        std::optional<long long> c = castka(cislo);
        if (!c || (prikaz != "pokuta" && prikaz != "platba")) {
            zamitnuto++;
            continue;
        }
        dluh[jmeno] += prikaz == "pokuta" ? *c : -*c;
    }
    for (const auto& [jmeno, d] : dluh) std::cout << jmeno << " " << d << "\n";
    std::cout << "zamitnuto: " << zamitnuto << "\n";
    return 0;
}
'''

    quests = [
        q14({
            "id": "r14_main", "type": "talk", "giver": "judge", "main": True,
            "requires": ["r14_q01", "r14_q02", "r14_q03", "r14_q04", "r14_q05"],
            "rewards": {"xp": 330, "gold": 165},
        }, ("Soud Výjimek", "The Court of Exceptions"),
            ("Na kopci nad Kovárnou zasedá Soud Výjimek. Soudkyně Lex rozhoduje, co se stane, když se něco pokazí: špatný vstup, chybějící důkaz, spis, který zůstal otevřený. Dobrý program na špatný vstup nespadne – odmítne ho a pokračuje.",
             "On the hill above the Forge sits the Court of Exceptions. Judge Lex decides what happens when things go wrong: bad input, missing evidence, a file left open. A good program doesn't crash on bad input – it rejects it and carries on."),
            []),
        q14({
            "id": "r14_q01", "giver": "recorder", "concepts": ["exceptions", "error_handling"],
            "starter_code": stoi_start,
            "tests": [
                {"input": "10\n20\nabc\n5\n", "expect_output": "35 1\n", "visible": True},
                {"input": "99999999999\n1\n", "expect_output": "1 1\n", "visible": False, "category": "obří číslo (out_of_range)"},
                {"input": "7\n", "expect_output": "7 0\n", "visible": False, "category": "bez chyb"},
            ],
            "rewards": {"xp": 55, "gold": 25, "unlocks": ["codex:error_handling"]},
            "solution": stoi_ok,
        }, ("Oprav: zapisovatel, který omdlí", "Fix: the fainting recorder"),
            ("Zapisovatel sčítá částky ze zápisů. Na řádku „abc“ std::stoi vyhodí výjimku std::invalid_argument – nikdo ji nezachytí, a tak program skončí (std::terminate). Obří číslo vyhodí std::out_of_range. Zachyť obě a špatné řádky jen počítej.",
             "The recorder sums amounts from the records. On the line 'abc' std::stoi throws std::invalid_argument – nobody catches it, so the program ends (std::terminate). A huge number throws std::out_of_range. Catch both and just count the bad lines."),
            [("Kodex: Chybové stavy, noexcept, expected.", "Codex: Error handling."),
             ("Obě výjimky dědí z std::exception – jeden catch na ně stačí.", "Both exceptions derive from std::exception – one catch is enough."),
             ("try { ____ } catch (const std::exception&) { ____ }\nCelé to patří dovnitř cyklu, ať jedna chyba neukončí sčítání.", "try { ____ } catch (const std::exception&) { ____ }\nIt all belongs inside the loop so one error doesn't stop the summing.")]),
        q14({
            "id": "r14_q02", "giver": "advocate", "concepts": ["exceptions", "inheritance"],
            "starter_code": own_head + own_todo + own_tail,
            "tests": [
                {"input": "5 0 1 -2\n", "expect_output": "vinen\nzamitnuto: bez dukazu\nnevinen\nzamitnuto: zaporny pocet dukazu\n", "visible": True},
                {"input": "3\n", "expect_output": "vinen\n", "visible": False, "category": "jeden spor"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r14_q01"],
            "solution": own_head + own_def + own_tail,
        }, ("Napiš: vlastní námitka", "Write: your own objection"),
            ("Advokát chce vlastní druh výjimky NeplatnaZaloba, aby se dal chytit zvlášť a nepletl se s jinými chybami. Odvoď ho od std::runtime_error – ten už umí uložit zprávu a vrátit ji metodou what().",
             "The advocate wants his own exception type NeplatnaZaloba, so it can be caught separately from other errors. Derive it from std::runtime_error – it already stores a message and returns it from what()."),
            [("Kodex: Výjimky try/catch/throw.", "Codex: Exceptions."),
             ("class NeplatnaZaloba : public std::runtime_error { … };", "class NeplatnaZaloba : public std::runtime_error { … };"),
             ("Konstruktor jen předá zprávu předkovi: explicit NeplatnaZaloba(const std::string& zprava) : ____(zprava) {}", "The constructor only passes the message to the base: explicit NeplatnaZaloba(const std::string& zprava) : ____(zprava) {}")]),
        q14({
            "id": "r14_q03", "giver": "recorder", "concepts": ["optional", "error_handling"],
            "starter_code": opt_head + opt_todo + opt_tail,
            "tests": [
                {"input": "12 abc 30 4x -5\n", "expect_output": "37 2\n", "visible": True},
                {"input": "1e3 99999999999 +\n", "expect_output": "0 3\n", "visible": False, "category": "záludné zápisy"},
                {"input": "", "expect_output": "0 0\n", "visible": False, "category": "prázdný vstup"},
            ],
            "rewards": {"xp": 60, "gold": 28},
            "prerequisites": ["r14_q01"],
            "solution": opt_head + opt_def + opt_tail,
        }, ("Uprav: zápis, nebo nic", "Modify: a value, or nothing"),
            ("Neplatný zápis není katastrofa, jen „žádné číslo“. Ať precti vrací std::optional<int>: číslo, nebo std::nullopt. Pozor: std::stoi(\"4x\") vrátí 4 a zbytek tiše ignoruje – druhý parametr ti řekne, kolik znaků opravdu přečetl.",
             "An invalid record isn't a disaster, just 'no number'. Make precti return std::optional<int>: a number, or std::nullopt. Careful: std::stoi(\"4x\") returns 4 and silently ignores the rest – its second parameter tells you how many characters it really read."),
            [("Kodex: Chybové stavy, noexcept, expected.", "Codex: Error handling."),
             ("std::stoi(s, &pouzito) uloží do pouzito, kolik znaků přečetl. Co znamená, když je to míň než délka textu?", "std::stoi(s, &pouzito) stores how many characters it read in pouzito. What does it mean when that's less than the text's length?"),
             ("Výjimku ze stoi chyť přímo v precti a vrať std::nullopt.", "Catch stoi's exception inside precti and return std::nullopt.")]),
        q14({
            "id": "r14_q04", "giver": "bailiff", "concepts": ["raii", "error_handling", "exceptions"],
            "starter_code": FILE_COUNTER + raii_body_start + raii_main,
            "tests": [
                {"input": "1 -2 3 -4\n", "expect_output": "8 2 otevreno:0\n", "visible": True},
                {"input": "-1 -1 -1\n", "expect_output": "0 3 otevreno:0\n", "visible": False, "category": "samé chyby"},
            ],
            "rewards": {"xp": 65, "gold": 30, "items": [{"slot": "boots", "tier": "epic"}]},
            "prerequisites": ["r14_q02"],
            "solution": FILE_COUNTER + raii_body_ok + raii_main,
        }, ("Oprav: spisy, které zůstaly otevřené", "Fix: files left open"),
            ("Soudní sluha otevírá spisy a zase je zavírá. Když ale letí výjimka, zavri() se přeskočí a spis zůstane otevřený navždy. Přepiš to podle RAII: objekt, jehož konstruktor spis otevře a destruktor zavře. Destruktor proběhne i při výjimce.",
             "The bailiff opens files and closes them again. But when an exception flies, zavri() is skipped and the file stays open forever. Rewrite it with RAII: an object whose constructor opens the file and destructor closes it. The destructor runs even during an exception."),
            [("Kodex: RAII.", "Codex: RAII."),
             ("Při výjimce se zničí všechny lokální objekty mezi throw a catch – a zavolají se jejich destruktory.", "During an exception every local object between throw and catch is destroyed – their destructors run."),
             ("Konstruktor udělá to, co dosud otevření, a destruktor to, co zavření. Objekt vytvoř na začátku práce se spisem a ruční zavírání smaž.", "The constructor does what opening did, the destructor what closing did. Create the object where work with the file starts and delete the manual closing.")]),
        q14({
            "id": "r14_q05", "giver": "bailiff", "concepts": ["error_handling", "move"],
            "starter_code": nx_start,
            "tests": [
                {"input": "10\n", "expect_output": "10 50 kopii:0\n", "visible": True},
                {"input": "1000\n", "expect_output": "1000 6890 kopii:0\n", "visible": False, "category": "velký archiv"},
            ],
            "rewards": {"xp": 60, "gold": 28},
            "prerequisites": ["r14_q04"],
            "solution": nx_ok,
        }, ("Uprav: slib, který zrychlí archiv", "Modify: a promise that speeds up the archive"),
            ("Když std::vector roste, přestěhuje prvky. Přesouvat je smí jen tehdy, když přesun slíbí, že nevyhodí výjimku (noexcept) – jinak by při chybě uprostřed stěhování přišel o data, a tak raději kopíruje. Přidej noexcept k přesouvacímu konstruktoru a přiřazení a kopie zmizí.",
             "When std::vector grows it relocates its elements. It may move them only if the move promises not to throw (noexcept) – otherwise an error halfway would lose data, so it copies instead. Add noexcept to the move constructor and assignment and the copies disappear."),
            [("Kodex: Chybové stavy, noexcept, expected.", "Codex: Error handling."),
             ("noexcept je slib: „tahle funkce nevyhodí výjimku“. Kdyby přesto vyhodila, program skončí.", "noexcept is a promise: 'this function won't throw'. If it does anyway, the program ends."),
             ("Slovo patří za závorky s parametry, u konstruktoru ještě před dvojtečku. Nezapomeň na přesouvací přiřazení.", "The word goes after the parameter list, in a constructor before the colon. Don't forget the move assignment.")]),
        q14({
            "id": "r14_boss", "giver": "judge", "main": True, "concepts": ["error_handling", "optional", "exceptions"],
            "starter_code": exam_start,
            "tests": [
                {"input": "pokuta ada 100\nplatba ada 30\npokuta bob 5\n", "expect_output": "ada 70\nbob 5\nzamitnuto: 0\n", "visible": True},
                {"input": "pokuta ada abc\nplatba bob\nzaloba cyril 10\npokuta dan 12abc\npokuta eva 3 navic\npokuta fik 1e5\n", "expect_output": "zamitnuto: 6\n", "visible": True},
                {"input": "pokuta ada 0\npokuta ada 1000001\npokuta ada 99999999999999999999\npokuta ada -5\npokuta ada 1000000\n", "expect_output": "ada 1000000\nzamitnuto: 4\n", "visible": True},
                {"input": "\nplatba zoe 10\n\n   \npokuta adam 2\n", "expect_output": "adam 2\nzoe -10\nzamitnuto: 0\n", "visible": False, "category": "prázdné řádky a přeplatek"},
                {"input": "", "expect_output": "zamitnuto: 0\n", "visible": False, "category": "prázdná kniha"},
            ],
            "rewards": {"xp": 560, "gold": 285, "unlocks": ["flag:court_done"], "items": [{"slot": "armor", "tier": "epic"}]},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r14_q05", "r14_q03"],
            "solution": exam_ok,
        }, ("Zkouška: kniha, která nespadne", "Trial: a ledger that never crashes"),
            ("Soudkyně Lex ti svěří soudní knihu. Zápisy píší lidé – s překlepy, chybějícími slovy a nesmyslnými částkami. Spočítej dluh každého jména a zamítnuté zápisy. Program nesmí spadnout na žádný vstup: každá chyba se musí zachytit nebo ověřit předem. Jeden řádek rozebereš přes std::istringstream in(radek); z hlavičky <sstream>, čte se z něj jako z cin. Velké částky převede std::stoll, dvojče std::stoi pro long long.",
             "Judge Lex hands you the court ledger. People write the records – with typos, missing words and nonsense amounts. Compute each name's debt and the rejected records. The program must not crash on any input: every error must be caught or checked first. Take a line apart with std::istringstream in(radek); from <sstream>; you read from it like from cin. std::stoll, the long long twin of std::stoi, converts large amounts."),
            [("Většina práce je v odmítání. Vypiš si, co všechno může být na řádku špatně: počet slov, příkaz a částka (12abc, 1e5, nula, obří číslo). Prázdný řádek chyba není.",
              "Most of the work is in rejecting. List everything that can be wrong with a line: the number of words, the command and the amount (12abc, 1e5, zero, a giant number). An empty line is not an error."),
             ("Čti celé řádky přes std::getline a každý rozeber zvlášť, chyba pak neovlivní ty další. Převod částky dej do vlastní funkce, která vrátí std::optional. std::stoll umí vyhodit výjimku a druhým parametrem řekne, kolik znaků opravdu přečetl.",
              "Read whole lines with std::getline and parse each on its own, so an error cannot affect the next ones. Put converting the amount into its own function returning std::optional. std::stoll can throw, and its second parameter tells how many characters it really read."),
             ("std::optional<long long> castka(const std::string& s) {\n    try {\n        std::size_t pouzito = 0;\n        long long v = std::stoll(s, &pouzito);\n        // TODO: kdy číslo odmítnout? (zbytek textu, rozsah)\n        return v;\n    } catch (const std::exception&) {\n        // TODO\n    }\n}\n\n// main:\nwhile (std::getline(std::cin, radek)) {\n    std::istringstream in(radek);\n    if (!(in >> prikaz)) continue;\n    // TODO: právě dvě další slova, známý příkaz, platná částka; jinak zamitnuto++\n    // TODO: uprav dluh v std::map<std::string, long long>\n}\n// TODO: výpis",
              "std::optional<long long> castka(const std::string& s) {\n    try {\n        std::size_t pouzito = 0;\n        long long v = std::stoll(s, &pouzito);\n        // TODO: when to reject the number? (leftover text, range)\n        return v;\n    } catch (const std::exception&) {\n        // TODO\n    }\n}\n\n// main:\nwhile (std::getline(std::cin, radek)) {\n    std::istringstream in(radek);\n    if (!(in >> prikaz)) continue;\n    // TODO: exactly two more words, a known command, a valid amount; otherwise zamitnuto++\n    // TODO: update the debt in std::map<std::string, long long>\n}\n// TODO: output")]),
    ]

    codex = [
        {"id": "error_handling", "title": ("Chybové stavy, noexcept, expected", "Error handling"),
         "text": ("Co dělat, když se něco pokazí? Výjimka (throw) se hodí pro chyby, které daná funkce sama nevyřeší – přeskočí volání až k nejbližšímu catch; když žádný není, program skončí (std::terminate). Pro „hodnota může chybět“ je čitelnější std::optional<T>: vrátí hodnotu, nebo std::nullopt. C++23 přidává std::expected<T, E> – hodnotu, nebo popis chyby (jen zmínka, ve hře se nepoužívá). Při výjimce se zničí lokální objekty, takže zdroje drží RAII objekty a nic nezůstane otevřené. noexcept je slib, že funkce nevyhodí výjimku; std::vector díky němu při růstu přesouvá místo kopírování.",
                  "What to do when something goes wrong? An exception (throw) suits errors the function can't handle itself – it skips calls up to the nearest catch; with none, the program ends (std::terminate). For 'a value may be missing' std::optional<T> reads better: a value or std::nullopt. C++23 adds std::expected<T, E> – a value or an error description (mentioned only, not used in the game). During an exception local objects are destroyed, so RAII objects hold resources and nothing stays open. noexcept promises a function won't throw; thanks to it std::vector moves instead of copying when it grows."),
         "example": "std::optional<int> precti(const std::string& s) {\n    try {\n        std::size_t pouzito = 0;\n        int v = std::stoi(s, &pouzito);\n        if (pouzito != s.size()) return std::nullopt;\n        return v;\n    } catch (const std::exception&) {\n        return std::nullopt;\n    }\n}",
         "mistake": ("Myslet si, že std::stoi(\"4x\") selže – vrátí 4 a zbytek tiše ignoruje.", "Assuming std::stoi(\"4x\") fails – it returns 4 and silently ignores the rest."),
         "note": ("Výjimky chytej referencí (catch (const std::exception& e)) a jen tam, kde s chybou umíš něco udělat.",
                  "Catch exceptions by reference (catch (const std::exception& e)) and only where you can do something about the error.")},
    ]

    dialogs = {
        "judge": [
            {"id": "start", "if_not": "quest_started:r14_main",
             "cs": "Ticho v soudní síni. Jsem soudkyně Lex. Tady se nerozhoduje, jestli se něco pokazí – ale co se stane potom. Program, který na špatný vstup spadne, u mě neobstojí. Chceš se to naučit?",
             "en": "Silence in court. I'm Judge Lex. Here we don't decide whether something goes wrong – but what happens next. A program that crashes on bad input doesn't stand before me. Will you learn?",
             "choices": [{"cs": "Chci.", "en": "I will.", "action": "start_quest:r14_main", "next": ""},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r14_main&!boss_ready:r14_boss", "boss": "r14_boss",
             "cs": "Soud ti děkuje. Ke zkoušce ještě potřebuješ ovládat: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The court thanks you. For the trial you still need to master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r14_main",
             "cs": "Umíš chybu chytit, odmítnout i uklidit po ní. Teď zkouška: soudní kniha plná lidských chyb.",
             "en": "You can catch an error, reject it and clean up after it. Now the trial: a court ledger full of human mistakes.",
             "choices": [{"cs": "Ukaž knihu.", "en": "Show the ledger.", "action": "complete_quest:r14_main;start_quest:r14_boss;open_quest:r14_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r14_main",
             "cs": "Zapisovatel, advokát a soudní sluha tě čekají. Podívej se do deníku (J).", "en": "The recorder, advocate and bailiff are waiting. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r14_boss",
             "cs": "Kniha čeká v deníku (J). Každý řádek prověř – i ten prázdný.", "en": "The ledger is in your journal (J). Check every line – even the empty one."},
            {"id": "done", "if": "quest_done:r14_boss",
             "cs": "Rozsudek: tvůj program obstál. Za soudem je Dílna Nástrojů – tam tě naučí debugger, CMake a testy.",
             "en": "Verdict: your program stands. Beyond the court lies the Tool Workshop – debugger, CMake and tests."},
        ],
        "recorder": [{"id": "idle", "if": "quest_done:r14_q03", "cs": "Špatný zápis už mě neporazí – zapíšu „nic“ a jedu dál.", "en": "A bad record no longer knocks me out – I write 'nothing' and carry on."}],
        "advocate": [{"id": "idle", "if": "quest_done:r14_q02", "cs": "Námitka zapsána – vlastním typem výjimky.", "en": "Objection recorded – with its own exception type."}],
        "bailiff": [{"id": "idle", "if": "quest_done:r14_q05", "cs": "Spisy se zavírají samy a archiv se stěhuje bez kopií.", "en": "Files close themselves and the archive moves without copies."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS: dict = {}

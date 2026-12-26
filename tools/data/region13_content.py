"""2. dějství, Kovárna Paměti (M11): questy, Kodex a dialogy. Ve Stromu Znalostí sloupec "12", ve hře region 13.

Volá ho tools/data/region1_content.py. Questy typu „native“; constraints.sanitize zapne AddressSanitizer/LeakSanitizer/UBSan,
kde ho kompilátor umí (Linux g++/clang++ s runtime). Kde ne (MinGW, MSVC), testy ověří výstup a hra to oznámí.
Pojmy: úniky paměti a RAII, zneplatněné reference, kopie vs. přesun, std::move, rvalue reference, move konstruktor
a přiřazení (pravidlo 5), sanitizery. DESIGN_ONBOARDING §14.3: „kovář přetavuje předměty (přesun ≠ kopie)“.
"""
from __future__ import annotations

INGOT = ("#include <iostream>\n#include <utility>\n#include <vector>\n\nint kopii = 0, presunu = 0;\n\nstruct Ingot {\n    int vaha;\n    explicit Ingot(int v) : vaha(v) {}\n"
         "    Ingot(const Ingot& o) : vaha(o.vaha) { kopii++; }\n    Ingot(Ingot&& o) noexcept : vaha(o.vaha) { o.vaha = 0; presunu++; }\n"
         "    Ingot& operator=(const Ingot& o) { vaha = o.vaha; kopii++; return *this; }\n    Ingot& operator=(Ingot&& o) noexcept { vaha = o.vaha; o.vaha = 0; presunu++; return *this; }\n};\n\n")


def build(quest, tr) -> dict:
    p13 = {"phase": 8, "region": 13, "type": "native"}

    def q13(d: dict, *rest):
        return quest({**p13, **d}, *rest)

    leak_start = ("#include <iostream>\n\nstruct Zbroj {\n    int odolnost;\n};\n\nint main() {\n    int n;\n    std::cin >> n;\n    int celkem = 0;\n"
                  "    for (int i = 1; i <= n; i++) {\n        Zbroj* z = new Zbroj{i * 10};\n        celkem += z->odolnost;\n    }\n"
                  "    std::cout << celkem << \"\\n\";\n    return 0;\n}\n")
    leak_ok = ("#include <iostream>\n#include <memory>\n\nstruct Zbroj {\n    int odolnost;\n};\n\nint main() {\n    int n;\n    std::cin >> n;\n    int celkem = 0;\n"
               "    for (int i = 1; i <= n; i++) {\n        auto z = std::make_unique<Zbroj>(Zbroj{i * 10});\n        celkem += z->odolnost;\n    }\n"
               "    std::cout << celkem << \"\\n\";\n    return 0;\n}\n")
    uaf_start = ("#include <iostream>\n#include <vector>\n\nint main() {\n    std::vector<int> vyhne = {100};\n    int& prvni = vyhne[0];   // reference do vectoru\n"
                 "    int n;\n    std::cin >> n;\n    for (int i = 0; i < n; i++) {\n        vyhne.push_back(i);   // vector může přesunout prvky jinam\n    }\n"
                 "    std::cout << prvni + vyhne.size() << \"\\n\";\n    return 0;\n}\n")
    uaf_ok = uaf_start.replace("    int& prvni = vyhne[0];   // reference do vectoru\n", "    int prvni = vyhne[0];   // kopie hodnoty – po push_back zůstane platná\n")
    move_start = INGOT + ("int main() {\n    std::vector<Ingot> sklad;\n    sklad.reserve(10);\n    int n;\n    std::cin >> n;\n    for (int i = 1; i <= n; i++) {\n"
                          "        Ingot surovy(i * 5);\n        sklad.push_back(surovy);   // kopie: kovář má pak ingot dvakrát\n    }\n    int vaha = 0;\n"
                          "    for (const Ingot& g : sklad) vaha += g.vaha;\n    std::cout << vaha << \" kopii:\" << kopii << \" presunu:\" << presunu << \"\\n\";\n    return 0;\n}\n")
    move_ok = move_start.replace("        sklad.push_back(surovy);   // kopie: kovář má pak ingot dvakrát\n", "        sklad.push_back(std::move(surovy));   // přesun: surový ingot se přetaví do skladu\n")
    sword_head = ("#include <algorithm>\n#include <iostream>\n#include <utility>\n\nint alokaci = 0;\n\nclass Mec {\npublic:\n"
                  "    explicit Mec(int delka) : delka_(delka), cepel_(new int[delka]) {\n        alokaci++;\n        for (int i = 0; i < delka_; i++) cepel_[i] = i;\n    }\n"
                  "    ~Mec() { delete[] cepel_; }\n    Mec(const Mec& o) : delka_(o.delka_), cepel_(new int[o.delka_]) {\n        alokaci++;\n"
                  "        std::copy(o.cepel_, o.cepel_ + delka_, cepel_);\n    }\n    Mec& operator=(const Mec& o) {\n        if (this != &o) {\n            Mec kopie(o);\n"
                  "            std::swap(delka_, kopie.delka_);\n            std::swap(cepel_, kopie.cepel_);\n        }\n        return *this;\n    }\n")
    sword_move_todo = ("    // TODO: přesouvací konstruktor Mec(Mec&& o) noexcept a přesouvací přiřazení – převezmou čepel bez alokace\n")
    sword_move = ("    Mec(Mec&& o) noexcept : delka_(o.delka_), cepel_(o.cepel_) {\n        o.delka_ = 0;\n        o.cepel_ = nullptr;\n    }\n"
                  "    Mec& operator=(Mec&& o) noexcept {\n        if (this != &o) {\n            delete[] cepel_;\n            delka_ = o.delka_;\n            cepel_ = o.cepel_;\n"
                  "            o.delka_ = 0;\n            o.cepel_ = nullptr;\n        }\n        return *this;\n    }\n")
    sword_tail = ("    int delka() const { return delka_; }\nprivate:\n    int delka_;\n    int* cepel_;\n};\n\n"
                  "Mec vykovej(int delka) {\n    Mec m(delka);\n    return m;\n}\n\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    Mec prvni = vykovej(a);\n"
                  "    Mec druhy(b);\n    Mec predany = std::move(prvni);\n    druhy = std::move(predany);\n    std::cout << druhy.delka() << \" alokaci:\" << alokaci << \"\\n\";\n    return 0;\n}\n")
    chest_start = INGOT + ("class Truhla {\npublic:\n    // TODO: void vloz(Ingot&& g) – přesune ingot do obsahu (žádná kopie)\n    int vaha() const {\n        int s = 0;\n"
                           "        for (const Ingot& g : obsah_) s += g.vaha;\n        return s;\n    }\nprivate:\n    std::vector<Ingot> obsah_;\n};\n\n"
                           "int main() {\n    Truhla t;\n    int x;\n    while (std::cin >> x) {\n        t.vloz(Ingot(x));\n    }\n"
                           "    std::cout << t.vaha() << \" kopii:\" << kopii << \"\\n\";\n    return 0;\n}\n")
    chest_ok = chest_start.replace("    // TODO: void vloz(Ingot&& g) – přesune ingot do obsahu (žádná kopie)\n",
                                   "    void vloz(Ingot&& g) {\n        obsah_.push_back(std::move(g));   // g má jméno, takže je to l-hodnota – bez std::move by se kopíroval\n    }\n")
    exam_start = ("#include <iostream>\n#include <map>\n#include <memory>\n#include <string>\n\nstruct Artefakt {\n    std::string jmeno;\n    int sila;\n};\n\n"
                  "// Příkazy (do konce vstupu):\n//   new <id> <jmeno> <sila>   – vykovej artefakt do dílny\n//   give <id>                 – přesuň artefakt z dílny do pokladnice\n"
                  "//   melt <id>                 – přetav (zniči) artefakt v dílně\n// Na konci vypiš: <počet v dílně> <počet v pokladnici> <součet síly v pokladnici>\n"
                  "// Neexistující id ignoruj. Žádná paměť nesmí uniknout.\n\nint main() {\n    return 0;\n}\n")
    exam_ok = ("#include <iostream>\n#include <map>\n#include <memory>\n#include <string>\n\nstruct Artefakt {\n    std::string jmeno;\n    int sila;\n};\n\n"
               "int main() {\n    std::map<int, std::unique_ptr<Artefakt>> dilna, pokladnice;\n    std::string prikaz;\n    while (std::cin >> prikaz) {\n        int id;\n        std::cin >> id;\n"
               "        if (prikaz == \"new\") {\n            std::string jmeno;\n            int sila;\n            std::cin >> jmeno >> sila;\n"
               "            dilna[id] = std::make_unique<Artefakt>(Artefakt{jmeno, sila});\n        } else if (prikaz == \"give\") {\n            auto it = dilna.find(id);\n"
               "            if (it != dilna.end()) {\n                pokladnice[id] = std::move(it->second);\n                dilna.erase(it);\n            }\n"
               "        } else if (prikaz == \"melt\") {\n            dilna.erase(id);\n        }\n    }\n    int sila = 0;\n    for (const auto& [id, a] : pokladnice) sila += a->sila;\n"
               "    std::cout << dilna.size() << \" \" << pokladnice.size() << \" \" << sila << \"\\n\";\n    return 0;\n}\n")

    san = {"sanitize": True}
    quests = [
        q13({
            "id": "r13_main", "type": "talk", "giver": "memsmith", "main": True,
            "requires": ["r13_q01", "r13_q02", "r13_q03", "r13_q04", "r13_q05"],
            "rewards": {"xp": 320, "gold": 160},
        }, ("Kovárna Paměti", "The Memory Forge"),
            ("V Kovárně Paměti se nic neztrácí a nic se nekove dvakrát. Mistr kovář Brok ti ukáže rozdíl mezi kopií a přesunem a naučí tě programy, ze kterých neuteče ani bajt. Kde to tvůj kompilátor umí, hlídá každý test AddressSanitizer.",
             "In the Memory Forge nothing is lost and nothing is forged twice. Master smith Brok shows you the difference between a copy and a move and teaches you programs that don't leak a byte. Where your compiler supports it, AddressSanitizer watches every test."),
            []),
        q13({
            "id": "r13_q01", "giver": "melter", "concepts": ["sanitizers", "smart_pointers", "raii"],
            "starter_code": leak_start, "constraints": san, "starter_needs_sanitizer": True,
            "tests": [{"input": "3\n", "expect_output": "60\n", "visible": True}, {"input": "100\n", "expect_output": "50500\n", "visible": True}],
            "rewards": {"xp": 55, "gold": 25, "unlocks": ["codex:sanitizers"]},
            "solution": leak_ok,
        }, ("Oprav: tekoucí zbroj", "Fix: leaking armour"),
            ("Tavič kuje zbroje na haldě a žádnou nevrací – výpočet je správně, ale paměť uteče. LeakSanitizer to při testu ohlásí. Nech zbroj spravovat std::unique_ptr (nebo ji vůbec nedávej na haldu).",
             "The melter forges armour on the heap and never returns it – the result is right but memory leaks. LeakSanitizer reports it in the test. Let std::unique_ptr manage the armour (or don't put it on the heap at all)."),
            [("Kodex: Sanitizery, úniky paměti.", "Codex: Sanitizers."),
             ("Každé new bez delete je únik – a ruční delete se snadno zapomene.", "Every new without delete is a leak – and manual delete is easy to forget."),
             ("std::make_unique<Zbroj>(…) vrátí ukazatel, který po sobě uklidí. Používá se stejně jako obyčejný (->), delete nepíšeš.", "std::make_unique<Zbroj>(…) returns a pointer that cleans up after itself. You use it like a plain one (->) and write no delete.")]),
        q13({
            "id": "r13_q02", "giver": "melter", "concepts": ["sanitizers", "vector"],
            "starter_code": uaf_start, "constraints": san, "starter_needs_sanitizer": True,
            "tests": [{"input": "1000\n", "expect_output": "1101\n", "visible": True}, {"input": "0\n", "expect_output": "101\n", "visible": True}],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r13_q01"],
            "solution": uaf_ok,
        }, ("Oprav: výheň, která se přestěhovala", "Fix: a furnace that moved"),
            ("Reference prvni ukazuje do vectoru. Když vector roste, přestěhuje prvky jinam a stará paměť se uvolní – reference pak ukazuje do prázdna (heap-use-after-free). Často to „funguje“, ale sanitizer to odhalí. Oprav to.",
             "The reference prvni points into the vector. When the vector grows it moves its elements and frees the old memory – the reference then points into nothing (heap-use-after-free). It often 'works', but the sanitizer catches it. Fix it."),
            [("Kodex: Sanitizery, úniky paměti.", "Codex: Sanitizers."),
             ("push_back může zneplatnit všechny reference, ukazatele a iterátory do vectoru.", "push_back may invalidate all references, pointers and iterators into the vector."),
             ("Hodnotu si zkopíruj, dokud je platná. Kopie se od reference liší jediným znakem.", "Copy the value while it's still valid. A copy differs from a reference by a single character.")]),
        q13({
            "id": "r13_q03", "giver": "jeweler", "concepts": ["move"],
            "starter_code": move_start, "constraints": san,
            "tests": [
                {"input": "3\n", "expect_output": "30 kopii:0 presunu:3\n", "visible": True},
                {"input": "1\n", "expect_output": "5 kopii:0 presunu:1\n", "visible": False, "category": "jeden ingot"},
            ],
            "rewards": {"xp": 55, "gold": 25, "unlocks": ["codex:move"]},
            "prerequisites": ["r13_q01"],
            "solution": move_ok,
        }, ("Uprav: přetav, nekopíruj", "Modify: melt, don't copy"),
            ("Klenotnice počítá kopie a přesuny. Surový ingot po vložení do skladu už nepotřebuješ – tak ho nekopíruj, ale přesuň: std::move(surovy) řekne „tohle si vezmi celé“. Cíl: 0 kopií.",
             "The jeweler counts copies and moves. You don't need the raw ingot after storing it – so don't copy it, move it: std::move(surovy) says 'take all of this'. Goal: 0 copies."),
            [("Kodex: Move sémantika, std::move.", "Codex: Move semantics."),
             ("std::move nic nepřesouvá – jen dovolí zavolat přesouvací verzi.", "std::move moves nothing itself – it allows the move version to be called."),
             ("Označ ingot, který už nepotřebuješ: sklad.push_back(std::____(____)); Potom už ho nepoužívej.", "Mark the ingot you no longer need: sklad.push_back(std::____(____)); Don't use it afterwards.")]),
        q13({
            "id": "r13_q04", "giver": "jeweler", "concepts": ["move", "rule_of_five", "sanitizers"],
            "starter_code": sword_head + sword_move_todo + sword_tail, "constraints": san,
            "tests": [
                {"input": "5 3\n", "expect_output": "5 alokaci:2\n", "visible": True},
                {"input": "1 1\n", "expect_output": "1 alokaci:2\n", "visible": False, "category": "krátké meče"},
            ],
            "rewards": {"xp": 65, "gold": 30, "items": [{"slot": "gloves", "tier": "epic"}]},
            "prerequisites": ["r13_q03"],
            "solution": sword_head + sword_move + sword_tail,
        }, ("Napiš: přesouvání mečů", "Write: moving swords"),
            ("Meč drží čepel na haldě. Má kopírovací konstruktor i přiřazení – každá kopie alokuje novou čepel. Přesouvat ale umí jen kopírováním. Dopiš přesouvací konstruktor a přesouvací přiřazení: převezmou ukazatel na čepel a původní meč nechají prázdný (nullptr). Pak se kovají jen 2 čepele. Zápis Mec&& znamená odkaz na meč, kterému smíš obsah vzít. Takový parametr dostane konstruktor právě po std::move.",
             "The sword keeps its blade on the heap. It has a copy constructor and assignment – each copy allocates a new blade. But it can only 'move' by copying. Write the move constructor and move assignment: take over the blade pointer and leave the old sword empty (nullptr). Then only 2 blades get forged. Mec&& means a reference to a sword whose contents you may take. That's what the constructor receives after std::move."),
            [("Kodex: Move sémantika, pravidlo 0/3/5.", "Codex: Move semantics, rule of 0/3/5."),
             ("Nový meč převezme délku i ukazatel. Starý musí zůstat prázdný, jinak by oba nakonec mazali tutéž čepel.", "The new sword takes over the length and the pointer. The old one must be left empty, otherwise both would delete the same blade in the end."),
             ("Mec(Mec&& o) noexcept : delka_(____), cepel_(____) { o.cepel_ = ____; o.delka_ = 0; }\nPřiřazení: ověř, že to není tentýž meč, smaž vlastní čepel, převezmi cizí, vyprázdni ji u starého a vrať *this.", "Mec(Mec&& o) noexcept : delka_(____), cepel_(____) { o.cepel_ = ____; o.delka_ = 0; }\nAssignment: check it isn't the same sword, delete your own blade, take the other one, empty the old sword and return *this.")]),
        q13({
            "id": "r13_q05", "giver": "assayer", "concepts": ["move"],
            "starter_code": chest_start, "constraints": san,
            "tests": [
                {"input": "4 6 10\n", "expect_output": "20 kopii:0\n", "visible": True},
                {"input": "", "expect_output": "0 kopii:0\n", "visible": False, "category": "prázdná truhla"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r13_q03"],
            "solution": chest_ok,
        }, ("Napiš: truhla na ingoty", "Write: an ingot chest"),
            ("Zkoušeč chce metodu vloz(Ingot&& g), která vezme dočasný ingot a přesune ho do truhly. Pozor na past: uvnitř funkce má parametr g jméno, takže je to zase l-hodnota – push_back(g) by kopíroval.",
             "The assayer wants vloz(Ingot&& g), taking a temporary ingot and moving it into the chest. Mind the trap: inside the function g has a name, so it's an lvalue again – push_back(g) would copy."),
            [("Kodex: Move sémantika, std::move.", "Codex: Move semantics."),
             ("Ingot&& je rvalue reference – váže se na dočasné hodnoty.", "Ingot&& is an rvalue reference – it binds to temporaries."),
             ("void vloz(____ g) { obsah_.push_back(____(g)); }", "void vloz(____ g) { obsah_.push_back(____(g)); }")]),
        q13({
            "id": "r13_boss", "giver": "memsmith", "main": True, "concepts": ["move", "sanitizers", "smart_pointers"],
            "starter_code": exam_start, "constraints": san,
            "tests": [
                {"input": "new 1 mec 10\nnew 2 stit 7\ngive 1\nmelt 2\n", "expect_output": "0 1 10\n", "visible": True},
                {"input": "new 5 hul 3\ngive 9\nmelt 9\n", "expect_output": "1 0 0\n", "visible": True},
                {"input": "new 1 a 1\nnew 2 b 2\nnew 3 c 3\ngive 1\ngive 3\ngive 1\nnew 4 d 4\nmelt 4\n", "expect_output": "1 2 4\n", "visible": True},
                {"input": "new 7 x 5\nnew 7 y 9\ngive 7\n", "expect_output": "0 1 9\n", "visible": True},
            ],
            "rewards": {"xp": 550, "gold": 280, "unlocks": ["flag:memory_forge_done"], "items": [{"slot": "helmet", "tier": "epic"}]},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r13_q05"],
            "solution": exam_ok,
        }, ("Zkouška: program bez úniků", "Trial: a leak-free program"),
            ("Brok tě nechá vést dílnu a pokladnici: artefakty se kovou, předávají (přesun vlastnictví, ne kopie) a tají. Na konci vypiš počty a sílu v pokladnici – a žádná paměť nesmí uniknout ani se uvolnit dvakrát. Nový artefakt se stejným id nahradí starý. Artefakty drž v mapě podle id. Nalezený záznam it má klíč it->first a hodnotu it->second a celý ho smaže erase(it).",
             "Brok lets you run the workshop and treasury: artefacts are forged, handed over (ownership moves, no copies) and melted. Print the counts and the treasury's power at the end – and no memory may leak or be freed twice. A new artefact with the same id replaces the old one. Keep artefacts in a map by id. A found entry it has the key it->first and the value it->second, and erase(it) deletes the whole entry."),
            [("Každý artefakt má v každé chvíli právě jednoho majitele: dílnu, nebo pokladnici. Projdi si i potíže: neznámé id, dvakrát předaný artefakt a nový artefakt s už použitým id.",
              "At any moment every artefact has exactly one owner: the workshop or the treasury. Go through the trouble cases too: an unknown id, an artefact given twice and a new artefact with an id already used."),
             ("Když bude majitelem std::unique_ptr uložený v mapě podle id, o uvolnění se postará sám. Předání je přesun přes std::move, ne kopie. V dílně ale po něm zůstane záznam s prázdným ukazatelem, a ten je potřeba odstranit.",
              "If the owner is a std::unique_ptr stored in a map by id, freeing takes care of itself. Handing over is a move with std::move, not a copy. It leaves an entry with an empty pointer in the workshop, though, and that one has to be removed."),
             ("std::map<int, std::unique_ptr<Artefakt>> dilna, pokladnice;\nstd::string prikaz;\nwhile (std::cin >> prikaz) {\n    int id;\n    std::cin >> id;\n    if (prikaz == \"new\") {\n        // TODO: načti zbytek a vytvoř artefakt přes std::make_unique\n    } else if (prikaz == \"give\") {\n        auto it = dilna.find(id);\n        // TODO: když existuje, přesuň ho a smaž prázdný záznam\n    } else if (prikaz == \"melt\") {\n        // TODO\n    }\n}\n// TODO: sečti sílu v pokladnici a vypiš tři čísla",
              "std::map<int, std::unique_ptr<Artefakt>> dilna, pokladnice;\nstd::string prikaz;\nwhile (std::cin >> prikaz) {\n    int id;\n    std::cin >> id;\n    if (prikaz == \"new\") {\n        // TODO: read the rest and create the artefact with std::make_unique\n    } else if (prikaz == \"give\") {\n        auto it = dilna.find(id);\n        // TODO: if it exists, move it and erase the empty entry\n    } else if (prikaz == \"melt\") {\n        // TODO\n    }\n}\n// TODO: add up the treasury's power and print three numbers")]),
    ]

    codex = [
        {"id": "move", "title": ("Move sémantika, std::move", "Move semantics"),
         "text": ("Kopie vytvoří druhý nezávislý objekt (u vectoru, stringu nebo vlastní čepele na haldě to znamená alokaci a kopírování dat). Přesun převezme vnitřnosti původního objektu – ukazatel na data – a původní objekt nechá platný, ale prázdný. Přesouvat smíš to, co už nepotřebuješ: dočasné hodnoty (r-hodnoty) se přesouvají samy, pojmenovanou proměnnou přesuneš přes std::move(x). Přesouvací konstruktor T(T&&) a přiřazení T& operator=(T&&) bývají noexcept – vector je pak používá i při růstu.",
                  "A copy creates a second independent object (for a vector, string or your own heap blade that means allocating and copying data). A move takes over the original's insides – the data pointer – and leaves the original valid but empty. Move what you no longer need: temporaries (rvalues) move automatically, a named variable moves via std::move(x). The move constructor T(T&&) and assignment T& operator=(T&&) are usually noexcept – then vector uses them when growing too."),
         "example": "std::vector<Ingot> sklad;\nIngot surovy(5);\nsklad.push_back(std::move(surovy));   // přesun, ne kopie\n// surovy je teď prázdný",
         "mistake": ("Používat objekt po std::move(x), jako by v něm data pořád byla – je platný, ale prázdný.", "Using an object after std::move(x) as if it still held its data – it's valid but empty."),
         "note": ("", "")},
        {"id": "sanitizers", "title": ("Sanitizery, úniky paměti", "Sanitizers"),
         "text": ("Sanitizer je kontrola přidaná kompilátorem do programu: g++/clang++ -fsanitize=address,undefined -g. AddressSanitizer zastaví program při čtení po delete (heap-use-after-free), mimo pole (buffer-overflow) nebo při dvojím delete a ukáže řádek; LeakSanitizer na konci vypíše všechno, co se neuvolnilo; UBSan hlásí nedefinované chování (přetečení int, posun bitů …). Program běží pomaleji, proto jen při ladění a testech. Na Windows ho má MSVC (/fsanitize=address); MinGW ho nemá.",
                  "A sanitizer is a check the compiler adds to the program: g++/clang++ -fsanitize=address,undefined -g. AddressSanitizer stops the program on use-after-free, out-of-bounds access or double delete and shows the line; LeakSanitizer lists everything not freed at exit; UBSan reports undefined behaviour (int overflow, bad shifts …). The program runs slower, so use it for debugging and tests. On Windows MSVC has it (/fsanitize=address); MinGW doesn't."),
         "example": "g++ -std=c++20 -g -fsanitize=address,undefined main.cpp -o program\n./program",
         "mistake": ("Myslet si, že program bez pádu je bez chyb paměti – nedefinované chování často „funguje“ až do chvíle, kdy ne.", "Assuming a program that doesn't crash has no memory bugs – UB often 'works' until it doesn't."),
         "note": ("Ve hře zapíná sanitizer Kovárna Paměti, kde to kompilátor umí (Linux g++). Jinde testy ověří jen výstup a hra to napíše.",
                  "The Memory Forge enables the sanitizer where your compiler supports it (Linux g++). Elsewhere tests only check output, and the game says so.")},
    ]

    dialogs = {
        "memsmith": [
            {"id": "start", "if_not": "quest_started:r13_main",
             "cs": "Vítej v Kovárně Paměti. Jsem Brok. Tady se nic neztrácí a nic se nekove dvakrát – kopie stojí železo, přesun ne. Naučíš se to?",
             "en": "Welcome to the Memory Forge. I'm Brok. Here nothing is lost and nothing is forged twice – a copy costs iron, a move doesn't. Will you learn?",
             "choices": [{"cs": "Naučím.", "en": "I will.", "action": "start_quest:r13_main", "next": ""},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r13_main&!boss_ready:r13_boss", "boss": "r13_boss",
             "cs": "Kovárna děkuje. Na zkoušku ještě potřebuješ ovládat: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The forge thanks you. For the trial you still need to master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r13_main",
             "cs": "Víš, kdy kopírovat a kdy přesouvat. Teď zkouška: dílna a pokladnice bez jediného uniklého bajtu.",
             "en": "You know when to copy and when to move. Now the trial: a workshop and treasury without a single leaked byte.",
             "choices": [{"cs": "Ukaž zadání.", "en": "Show the task.", "action": "complete_quest:r13_main;start_quest:r13_boss;open_quest:r13_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r13_main",
             "cs": "Tavič, klenotnice a zkoušeč tě čekají. Podívej se do deníku (J).", "en": "The melter, jeweler and assayer are waiting. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r13_boss",
             "cs": "Zkouška čeká v deníku (J). unique_ptr se nekopíruje – předává se přes std::move.",
             "en": "The trial is in your journal (J). unique_ptr doesn't copy – hand it over with std::move."},
            {"id": "done", "if": "quest_done:r13_boss",
             "cs": "Výheň chladne a nic neuteklo. Na kopci nad kovárnou zasedá Soud Výjimek – tam se rozhoduje, co dělat, když se něco pokazí.",
             "en": "The furnace cools and nothing leaked. On the hill above sits the Court of Exceptions – where it's decided what to do when things go wrong."},
        ],
        "melter": [{"id": "idle", "if": "quest_done:r13_q02", "cs": "Zbroj se vrací do haldy a výheň je tam, kde má být.", "en": "Armour returns to the heap and the furnace is where it should be."}],
        "jeweler": [{"id": "idle", "if": "quest_done:r13_q04", "cs": "Ingoty i meče se přesouvají – kopie jen tam, kde je opravdu chceš.", "en": "Ingots and swords move – copies only where you really want them."}],
        "assayer": [{"id": "idle", "if": "quest_done:r13_q05", "cs": "Truhla bere ingoty bez jediné kopie.", "en": "The chest takes ingots without a single copy."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS: dict = {}

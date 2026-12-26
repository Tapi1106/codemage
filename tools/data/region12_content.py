"""2. dějství, Sklady STL (M11): questy, Kodex a dialogy. Ve Stromu Znalostí sloupec "11", ve hře region 12.

Volá ho tools/data/region1_content.py. Questy typu „native“ s výkonovými testy (DESIGN_ONBOARDING §14.3): velký vstup
vyrobí generátor (C++), očekávaný výstup a časový limit dá referenční řešení přeložené stejným kompilátorem na stejném
počítači (Quests._prepare_perf_test, limit = factor × čas reference + rezerva). Pojmy: složitost v praxi, výběr
kontejneru (unordered_set, map, deque, prefixové součty, sort + upper_bound, unordered_map).
"""
from __future__ import annotations


def gen(body: str) -> str:
    """Generátor velkého vstupu: deterministický (pevné semínko), píše na stdout."""
    return "#include <cstdio>\n#include <random>\n\nint main() {\n    std::mt19937 rng(12345);\n" + body + "}\n"


def build(quest, tr) -> dict:
    p12 = {"phase": 8, "region": 12, "type": "native"}

    def q12(d: dict, *rest):
        return quest({**p12, **d}, *rest)

    distinct_start = "#include <iostream>\n#include <vector>\n\nint main() {\n    int n;\n    std::cin >> n;\n    // načti n kódů zboží a vypiš, kolik je různých\n    return 0;\n}\n"
    distinct_ok = ("#include <iostream>\n#include <unordered_set>\n\nint main() {\n    int n;\n    std::cin >> n;\n    std::unordered_set<int> kody;\n"
                   "    for (int i = 0; i < n; i++) {\n        int x;\n        std::cin >> x;\n        kody.insert(x);\n    }\n    std::cout << kody.size() << \"\\n\";\n    return 0;\n}\n")
    distinct_gen = gen("    const int n = 200000;\n    std::printf(\"%d\\n\", n);\n    for (int i = 0; i < n; i++) std::printf(\"%u \", static_cast<unsigned>(rng() % 1000000));\n    std::printf(\"\\n\");\n")
    words_ok = ("#include <iostream>\n#include <map>\n#include <string>\n\nint main() {\n    std::map<std::string, int> pocty;\n    std::string slovo;\n"
                "    while (std::cin >> slovo) pocty[slovo]++;\n    std::string nej;\n    int max = 0;\n    for (const auto& [s, k] : pocty) {\n"
                "        if (k > max) {   // map je seřazená – při shodě zůstane abecedně první\n            max = k;\n            nej = s;\n        }\n    }\n"
                "    std::cout << nej << \" \" << max << \"\\n\";\n    return 0;\n}\n")
    words_gen = gen("    for (int i = 0; i < 200000; i++) {\n        unsigned k = rng() % 20000;\n        std::printf(\"z%u \", k * k % 20011);\n    }\n    std::printf(\"\\n\");\n")
    queue_start = ("#include <iostream>\n#include <string>\n#include <vector>\n\nint main() {\n    std::vector<std::string> fronta;\n    std::string op;\n"
                   "    long long znaku = 0;\n    int vydano = 0;\n    while (std::cin >> op) {\n        if (op == \"+\") {\n            std::string jmeno;\n            std::cin >> jmeno;\n"
                   "            fronta.push_back(jmeno);\n        } else if (!fronta.empty()) {\n            znaku += fronta.front().size();\n"
                   "            fronta.erase(fronta.begin());   // pomalé: posune všechny ostatní\n            vydano++;\n        }\n    }\n"
                   "    std::cout << vydano << \" \" << znaku << \"\\n\";\n    return 0;\n}\n")
    queue_ok = queue_start.replace("#include <vector>", "#include <deque>").replace("std::vector<std::string> fronta;", "std::deque<std::string> fronta;") \
        .replace("            fronta.erase(fronta.begin());   // pomalé: posune všechny ostatní\n", "            fronta.pop_front();\n")
    queue_gen = gen("    for (int i = 0; i < 100000; i++) std::printf(\"+ zakaznik%u\\n\", static_cast<unsigned>(rng() % 100000));\n"
                    "    for (int i = 0; i < 100000; i++) std::printf(\"-\\n\");\n")
    ranges_start = ("#include <iostream>\n#include <vector>\n\nint main() {\n    int n, q;\n    std::cin >> n >> q;\n    std::vector<long long> a(n);\n"
                    "    for (auto& x : a) std::cin >> x;\n    long long celkem = 0;\n    for (int i = 0; i < q; i++) {\n        int l, r;   // 1 až n, včetně obou\n"
                    "        std::cin >> l >> r;\n        for (int j = l - 1; j < r; j++) celkem += a[j];\n    }\n    std::cout << celkem << \"\\n\";\n    return 0;\n}\n")
    ranges_ok = ("#include <iostream>\n#include <vector>\n\nint main() {\n    int n, q;\n    std::cin >> n >> q;\n    std::vector<long long> pre(n + 1, 0);   // pre[i] = součet prvních i čísel\n"
                 "    for (int i = 1; i <= n; i++) {\n        long long x;\n        std::cin >> x;\n        pre[i] = pre[i - 1] + x;\n    }\n    long long celkem = 0;\n"
                 "    for (int i = 0; i < q; i++) {\n        int l, r;\n        std::cin >> l >> r;\n        celkem += pre[r] - pre[l - 1];\n    }\n    std::cout << celkem << \"\\n\";\n    return 0;\n}\n")
    ranges_gen = gen("    const int n = 100000, q = 100000;\n    std::printf(\"%d %d\\n\", n, q);\n    for (int i = 0; i < n; i++) std::printf(\"%u \", static_cast<unsigned>(rng() % 1000));\n"
                     "    std::printf(\"\\n\");\n    for (int i = 0; i < q; i++) {\n        int l = static_cast<int>(rng() % n) + 1, r = static_cast<int>(rng() % n) + 1;\n"
                     "        if (l > r) { int t = l; l = r; r = t; }\n        std::printf(\"%d %d\\n\", l, r);\n    }\n")
    prices_start = ("#include <iostream>\n#include <vector>\n\nint main() {\n    int n, q;\n    std::cin >> n >> q;\n    std::vector<int> ceny(n);\n"
                    "    for (auto& c : ceny) std::cin >> c;\n    long long celkem = 0;\n    // pro každý dotaz x: kolik cen je <= x? Vypiš součet odpovědí.\n"
                    "    for (int i = 0; i < q; i++) {\n        int x;\n        std::cin >> x;\n    }\n    std::cout << celkem << \"\\n\";\n    return 0;\n}\n")
    prices_ok = ("#include <algorithm>\n#include <iostream>\n#include <vector>\n\nint main() {\n    int n, q;\n    std::cin >> n >> q;\n    std::vector<int> ceny(n);\n"
                 "    for (auto& c : ceny) std::cin >> c;\n    std::sort(ceny.begin(), ceny.end());\n    long long celkem = 0;\n    for (int i = 0; i < q; i++) {\n        int x;\n"
                 "        std::cin >> x;\n        celkem += std::upper_bound(ceny.begin(), ceny.end(), x) - ceny.begin();\n    }\n    std::cout << celkem << \"\\n\";\n    return 0;\n}\n")
    prices_gen = gen("    const int n = 100000, q = 100000;\n    std::printf(\"%d %d\\n\", n, q);\n    for (int i = 0; i < n; i++) std::printf(\"%u \", static_cast<unsigned>(rng() % 1000000));\n"
                     "    std::printf(\"\\n\");\n    for (int i = 0; i < q; i++) std::printf(\"%u \", static_cast<unsigned>(rng() % 1000000));\n    std::printf(\"\\n\");\n")
    exam_start = ("#include <iostream>\n#include <string>\n\nint main() {\n    // 1. řádek: n q\n    // n řádků: název cena (názvy jsou různé)\n"
                  "    // q řádků: název, na který se zákazník ptá\n    // výstup: součet cen nalezeného zboží, počet nenalezených\n"
                  "    //         a na dalším řádku 3 nejdražší názvy (při stejné ceně abecedně), oddělené mezerou\n    return 0;\n}\n")
    exam_ok = ("#include <algorithm>\n#include <iostream>\n#include <string>\n#include <unordered_map>\n#include <utility>\n#include <vector>\n\nint main() {\n"
               "    int n, q;\n    std::cin >> n >> q;\n    std::unordered_map<std::string, long long> cenik;\n    std::vector<std::pair<long long, std::string>> zbozi;\n"
               "    for (int i = 0; i < n; i++) {\n        std::string nazev;\n        long long cena;\n        std::cin >> nazev >> cena;\n        cenik[nazev] = cena;\n"
               "        zbozi.push_back({-cena, nazev});   // záporná cena: řazení od nejdražšího, při shodě abecedně\n    }\n    long long soucet = 0;\n    int chybi = 0;\n"
               "    for (int i = 0; i < q; i++) {\n        std::string nazev;\n        std::cin >> nazev;\n        auto it = cenik.find(nazev);\n"
               "        if (it == cenik.end()) chybi++;\n        else soucet += it->second;\n    }\n    std::cout << soucet << \" \" << chybi << \"\\n\";\n"
               "    int k = std::min(3, n);\n    std::partial_sort(zbozi.begin(), zbozi.begin() + k, zbozi.end());\n    for (int i = 0; i < k; i++) {\n"
               "        std::cout << zbozi[i].second << (i + 1 < k ? \" \" : \"\\n\");\n    }\n    return 0;\n}\n")
    exam_gen = gen("    const int n = 100000, q = 100000;\n    std::printf(\"%d %d\\n\", n, q);\n    for (int i = 0; i < n; i++) std::printf(\"zbozi%d %u\\n\", i, static_cast<unsigned>(rng() % 1000000));\n"
                   "    for (int i = 0; i < q; i++) std::printf(\"zbozi%u\\n\", static_cast<unsigned>(rng() % 150000));\n")

    quests = [
        q12({
            "id": "r12_main", "type": "talk", "giver": "quartermaster", "main": True,
            "requires": ["r12_q01", "r12_q02", "r12_q03", "r12_q04", "r12_q05"],
            "rewards": {"xp": 300, "gold": 150},
        }, ("Sklady STL", "The STL Warehouses"),
            ("Ve Skladech STL je zboží tolik, že na pomalé hledání nikdo nečeká. Správkyně skladů Mira ti ukáže, že správný kontejner je rozdíl mezi zlomkem sekundy a hodinou. Každý úkol má i výkonový test s obřím vstupem: tvůj program musí být nejvýš pětkrát pomalejší než referenční řešení na tvém počítači.",
             "The STL Warehouses hold so much that nobody waits for slow searches. Quartermaster Mira shows you that the right container is the difference between a split second and an hour. Each task has a performance test with a huge input: your program may be at most five times slower than the reference solution on your computer."),
            []),
        q12({
            "id": "r12_q01", "giver": "clerk", "concepts": ["complexity", "container_choice", "containers"],
            "starter_code": distinct_start,
            "tests": [
                {"input": "5\n3 1 3 7 1\n", "expect_output": "3\n", "visible": True},
                {"input": "1\n42\n", "expect_output": "1\n", "visible": False, "category": "jedno zboží"},
                {"perf": True, "generator": distinct_gen, "factor": 5, "visible": False, "category": "výkon: 200 000 kódů"},
            ],
            "rewards": {"xp": 55, "gold": 25, "unlocks": ["codex:complexity"]},
            "solution": distinct_ok,
        }, ("Napiš: různé zboží", "Write: distinct goods"),
            ("Písař dostal seznam 200 000 kódů zboží a má říct, kolik je různých. Kontrola „už jsem ho viděl?“ v obyčejném vectoru projde pro každý kód celý seznam – n² kroků. std::unordered_set se zeptá v průměru v konstantním čase.",
             "The clerk got 200,000 goods codes and must say how many are distinct. Checking 'seen it?' in a plain vector scans the whole list for each code – n² steps. std::unordered_set answers in constant time on average."),
            [("Kodex: Složitost (Big-O).", "Codex: Complexity."),
             ("O(n²) pro 200 000 čísel = 40 miliard kroků. O(n) = 200 tisíc.", "O(n²) for 200,000 numbers = 40 billion steps. O(n) = 200 thousand."),
             ("Množina duplicitu tiše zahodí: kody.insert(____); a na konci se zeptej, kolik hodnot v ní je.", "A set silently drops duplicates: kody.insert(____); and at the end ask how many values it holds.")]),
        q12({
            "id": "r12_q02", "giver": "clerk", "concepts": ["complexity", "container_choice", "containers"],
            "starter_code": "#include <iostream>\n#include <string>\n\nint main() {\n    // čti slova do konce vstupu; vypiš nejčastější slovo a jeho počet\n    // (při shodě abecedně první)\n    return 0;\n}\n",
            "tests": [
                {"input": "sul chleba sul med chleba sul\n", "expect_output": "sul 3\n", "visible": True},
                {"input": "med vino\n", "expect_output": "med 1\n", "visible": False, "category": "shoda – abecedně první"},
                {"perf": True, "generator": words_gen, "factor": 5, "visible": False, "category": "výkon: 200 000 slov"},
            ],
            "rewards": {"xp": 55, "gold": 25},
            "prerequisites": ["r12_q01"],
            "solution": words_ok,
        }, ("Napiš: nejžádanější zboží", "Write: the most wanted goods"),
            ("Ze záznamů výdeje zjisti nejčastější zboží. std::map<std::string, int> spočítá každé slovo a drží klíče seřazené – při shodě pak snadno vybereš abecedně první.",
             "Find the most frequent goods in the issue log. std::map<std::string, int> counts every word and keeps keys sorted – on a tie, the alphabetically first is easy to pick."),
            [("Kodex: Výběr kontejneru.", "Codex: Choosing a container."),
             ("pocty[slovo] je počítadlo, které u nového slova začíná na 0. Stačí ho pro každé přečtené slovo zvýšit.", "pocty[slovo] is a counter that starts at 0 for a new word. Just increase it for every word you read."),
             ("Projdi mapu a pamatuj si první slovo s největším počtem (k > max, ne >=).", "Walk the map and keep the first word with the highest count (k > max, not >=).")]),
        q12({
            "id": "r12_q03", "giver": "dispatcher", "concepts": ["complexity", "container_choice"],
            "starter_code": queue_start,
            "tests": [
                {"input": "+ Ada\n+ Linus\n-\n+ Bo\n-\n-\n-\n", "expect_output": "3 10\n", "visible": True},
                {"perf": True, "generator": queue_gen, "factor": 5, "visible": False, "category": "výkon: 200 000 operací"},
            ],
            "rewards": {"xp": 55, "gold": 25, "unlocks": ["codex:container_choice"]},
            "prerequisites": ["r12_q01"],
            "solution": queue_ok,
        }, ("Uprav: fronta u výdejny", "Modify: the counter queue"),
            ("Výdejna funguje, ale u velké fronty se zasekne: vector.erase(begin()) posune všechna ostatní jména o místo dopředu – při 100 000 čekajících je to pomalé. Kontejner, který umí rychle ubírat zepředu, je std::deque (nebo std::queue).",
             "The counter works but chokes on a big queue: vector.erase(begin()) shifts all other names forward – slow with 100,000 waiting. A container that removes from the front quickly is std::deque (or std::queue)."),
            [("Kodex: Výběr kontejneru.", "Codex: Choosing a container."),
             ("vector je rychlý na konci, pomalý na začátku.", "vector is fast at the back, slow at the front."),
             ("Změní se tři místa: vložená hlavička, typ fronty a řádek s mazáním. Kontejner z příběhu má na ubrání prvního prvku vlastní metodu pop_front.", "Three places change: the include, the queue's type and the erasing line. The container from the story has its own method for removing the first element, pop_front.")]),
        q12({
            "id": "r12_q04", "giver": "accountant", "concepts": ["complexity", "vector"],
            "starter_code": ranges_start,
            "tests": [
                {"input": "5 2\n1 2 3 4 5\n2 4\n1 5\n", "expect_output": "24\n", "visible": True},
                {"input": "1 1\n7\n1 1\n", "expect_output": "7\n", "visible": False, "category": "jeden prvek"},
                {"perf": True, "generator": ranges_gen, "factor": 5, "visible": False, "category": "výkon: 100 000 dotazů"},
            ],
            "rewards": {"xp": 60, "gold": 30},
            "prerequisites": ["r12_q02"],
            "solution": ranges_ok,
        }, ("Uprav: účetní knihy", "Modify: the ledgers"),
            ("Účetní sčítá úseky knihy: pro každý dotaz l, r znovu projde všechna čísla mezi nimi. Se 100 000 dotazy na 100 000 čísel je to miliarda kroků. Prefixové součty (pre[i] = součet prvních i čísel) odpoví na každý dotaz jedním odečtením.",
             "The accountant sums ranges of the ledger: for each query l, r he walks all numbers in between. With 100,000 queries on 100,000 numbers that's a billion steps. Prefix sums (pre[i] = sum of the first i numbers) answer each query with one subtraction."),
            [("Kodex: Složitost (Big-O).", "Codex: Complexity."),
             ("Součet úseku dostaneš, když od součtu prvních r čísel odečteš všechno, co leží před úsekem.", "You get a range's sum by taking the sum of the first r numbers and subtracting everything that lies before the range."),
             ("std::vector<long long> pre(n + 1, 0);\npre[i] = ____ + x;\ncelkem += pre[____] - pre[____];", "std::vector<long long> pre(n + 1, 0);\npre[i] = ____ + x;\ncelkem += pre[____] - pre[____];")]),
        q12({
            "id": "r12_q05", "giver": "accountant", "concepts": ["complexity", "stl_algorithms"],
            "starter_code": prices_start,
            "tests": [
                {"input": "4 3\n10 5 20 5\n5 15 1\n", "expect_output": "5\n", "visible": True},
                {"input": "2 2\n3 3\n3 2\n", "expect_output": "2\n", "visible": False, "category": "stejné ceny"},
                {"perf": True, "generator": prices_gen, "factor": 5, "visible": False, "category": "výkon: 100 000 dotazů"},
            ],
            "rewards": {"xp": 60, "gold": 30, "items": [{"slot": "ring", "tier": "epic"}]},
            "prerequisites": ["r12_q04"],
            "solution": prices_ok,
        }, ("Napiš: kolik si můžu dovolit", "Write: how much can I afford"),
            ("Zákazníci se ptají: „Kolik zboží stojí nejvýš x?“ Projít pro každý dotaz celý ceník je pomalé. Seřaď ceny jednou (std::sort, n·log n) a pak na každý dotaz odpověz binárním hledáním std::upper_bound (log n).",
             "Customers ask: 'How many goods cost at most x?' Scanning the whole price list per query is slow. Sort once (std::sort, n·log n) and answer each query with a binary search, std::upper_bound (log n)."),
            [("Kodex: Složitost (Big-O).", "Codex: Complexity."),
             ("upper_bound vrátí první prvek větší než x – počet menších nebo rovných je jeho pozice.", "upper_bound returns the first element greater than x – its position is the count of ≤ x."),
             ("auto it = std::upper_bound(____, ____, x);\n// pozice = it - ceny.begin(); řadit stačí jednou, před dotazy", "auto it = std::upper_bound(____, ____, x);\n// position = it - ceny.begin(); sorting once before the queries is enough")]),
        q12({
            "id": "r12_boss", "giver": "quartermaster", "main": True, "concepts": ["container_choice", "complexity"],
            "starter_code": exam_start,
            "tests": [
                {"input": "4 3\nsul 5\nmed 9\nvino 9\nchleba 2\nmed\nryby\nsul\n", "expect_output": "14 1\nmed vino sul\n", "visible": True},
                {"input": "1 1\nx 3\ny\n", "expect_output": "0 1\nx\n", "visible": False, "category": "jedno zboží"},
                {"perf": True, "generator": exam_gen, "factor": 5, "visible": False, "category": "výkon: 100 000 položek a dotazů"},
            ],
            "rewards": {"xp": 500, "gold": 250, "unlocks": ["flag:stl_warehouses_done"], "items": [{"slot": "armor", "tier": "epic"}]},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r12_q05"],
            "solution": exam_ok,
        }, ("Zkouška: ceník skladů", "Trial: the warehouse price list"),
            ("Mira chce rychlý ceník: n položek (název cena), pak q dotazů na názvy. Vypiš součet cen nalezeného zboží a počet nenalezených, na dalším řádku tři nejdražší názvy (při stejné ceně abecedně). Výkonový test má 100 000 položek i dotazů. Kdyby ses ptal přes hranaté závorky, chybějící název by se do mapy přidal. Metoda find jen hledá a vrátí end(), když nic nenajde.",
             "Mira wants a fast price list: n items (name price), then q name queries. Print the sum of found prices and the number not found, then the three most expensive names (alphabetically on ties). The performance test has 100,000 items and queries. Asking with square brackets would add a missing name to the map. The find method only searches and returns end() when it finds nothing."),
            [("Rozhoduje rychlost: 100 000 dotazů nad 100 000 položkami. Procházet kvůli každému dotazu celý seznam je příliš pomalé. A pozor, zboží může být méně než tři kusy.",
              "Speed decides: 100,000 queries over 100,000 items. Walking the whole list for every query is too slow. And mind that there may be fewer than three items."),
             ("Máš dva různé úkoly a každému sedí jiný kontejner. Na dotazy podle názvu se hodí hašovací tabulka, na tři nejdražší seznam, který jde seřadit. Při řazení rozhoduje nejdřív cena sestupně, potom název vzestupně.",
              "There are two different jobs and each suits a different container. Queries by name want a hash table; the three most expensive want a list you can sort. Sort by price descending first, then by name ascending."),
             ("std::unordered_map<std::string, long long> cenik;\nstd::vector<std::pair<long long, std::string>> zbozi;\nfor (int i = 0; i < n; i++) {\n    // TODO: načti název a cenu, ulož je do obou kontejnerů\n}\nfor (int i = 0; i < q; i++) {\n    auto it = cenik.find(/* TODO */);\n    // TODO: nenalezené počítej, nalezené sčítej\n}\nint k = std::min(3, n);\n// TODO: seřaď aspoň prvních k a vypiš je s mezerou jen mezi názvy",
              "std::unordered_map<std::string, long long> cenik;\nstd::vector<std::pair<long long, std::string>> zbozi;\nfor (int i = 0; i < n; i++) {\n    // TODO: read the name and price, store them in both containers\n}\nfor (int i = 0; i < q; i++) {\n    auto it = cenik.find(/* TODO */);\n    // TODO: count the missing, add up the found\n}\nint k = std::min(3, n);\n// TODO: sort at least the first k and print them with spaces only between names")]),
    ]

    codex = [
        {"id": "complexity", "title": ("Složitost (Big-O)", "Complexity"),
         "text": ("Složitost říká, jak roste počet kroků s velikostí vstupu n. O(1) – stejně rychle pro jakékoli n (přístup v[i], hledání v unordered_set v průměru). O(log n) – binární hledání v seřazených datech, map/set. O(n) – jeden průchod. O(n·log n) – řazení. O(n²) – dva vnořené průchody: pro 200 000 prvků 40 miliard kroků, tedy minuty místo zlomku sekundy. Malé vstupy ukážou správnost, velké odhalí složitost – proto mají Sklady výkonové testy.",
                  "Complexity tells how the number of steps grows with input size n. O(1) – equally fast for any n (v[i], unordered_set lookup on average). O(log n) – binary search in sorted data, map/set. O(n) – one pass. O(n·log n) – sorting. O(n²) – two nested passes: 40 billion steps for 200,000 items, minutes instead of a split second. Small inputs show correctness, large ones reveal complexity – that's why the Warehouses have performance tests."),
         "example": "// O(n²): pro každý prvek projdi všechny\n// O(n log n): std::sort a pak jeden průchod\n// O(1) průměrně: std::unordered_set::count",
         "mistake": ("Hledat v cyklu ve vectoru (std::find) pro každý prvek – skrytá kvadratická složitost.", "Searching a vector inside a loop (std::find) for each item – hidden quadratic complexity."),
         "note": ("Výkonové testy ve hře porovnávají tvůj program s referenčním řešením na stejném počítači (limit 5× + 0,5 s), takže nezáleží na tom, jak rychlý počítač máš.",
                  "The game's performance tests compare your program with a reference solution on the same computer (limit 5× + 0.5 s), so your computer's speed doesn't matter.")},
        {"id": "container_choice", "title": ("Výběr kontejneru", "Choosing a container"),
         "text": ("vector – výchozí volba: rychlý přístup podle indexu a přidávání na konec, pomalé vkládání a mazání na začátku a uprostřed. deque – rychlé přidávání i ubírání na obou koncích (fronta). set / map – seřazené, vyhledání O(log n), procházení podle pořadí klíčů. unordered_set / unordered_map – vyhledání v průměru O(1), bez pořadí. priority_queue – vždy nejvyšší prvek nahoře. Seřazený vector + lower_bound/upper_bound – rychlé dotazy, když se data už nemění.",
                  "vector – the default: fast indexing and push_back, slow insert/erase at the front or middle. deque – fast at both ends (a queue). set / map – sorted, O(log n) lookup, ordered iteration. unordered_set / unordered_map – O(1) average lookup, no order. priority_queue – the largest item always on top. A sorted vector + lower_bound/upper_bound – fast queries once data stops changing."),
         "example": "std::deque<int> fronta;\nfronta.push_back(5);\nint prvni = fronta.front();\nfronta.pop_front();   // O(1), vector.erase(begin()) je O(n)",
         "mistake": ("std::map tam, kde pořadí nepotřebuješ a hledáš hodně – unordered_map bývá rychlejší.", "std::map where you don't need order but search a lot – unordered_map is usually faster."),
         "note": ("", "")},
    ]

    dialogs = {
        "quartermaster": [
            {"id": "start", "if_not": "quest_started:r12_main",
             "cs": "Ve Skladech STL nikdo nečeká. Jsem Mira, správkyně skladů. Ukážu ti, že správný kontejner je rozdíl mezi zlomkem sekundy a hodinou. Jdeš do toho?",
             "en": "Nobody waits in the STL Warehouses. I'm Mira, the quartermaster. I'll show you the right container is the difference between a split second and an hour. In?",
             "choices": [{"cs": "Jdu.", "en": "I'm in.", "action": "start_quest:r12_main", "next": ""},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r12_main&!boss_ready:r12_boss", "boss": "r12_boss",
             "cs": "Sklady děkují. Na zkoušku ještě potřebuješ ovládat: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The warehouses thank you. For the trial you still need to master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r12_main",
             "cs": "Víš, kdy který kontejner. Teď zkouška: rychlý ceník pro sto tisíc položek.",
             "en": "You know which container when. Now the trial: a fast price list for a hundred thousand items.",
             "choices": [{"cs": "Ukaž zadání.", "en": "Show the task.", "action": "complete_quest:r12_main;start_quest:r12_boss;open_quest:r12_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r12_main",
             "cs": "Písař, výdejčí a účetní tě čekají. Podívej se do deníku (J).", "en": "The clerk, dispatcher and accountant are waiting. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r12_boss",
             "cs": "Zkouška čeká v deníku (J). Hledání podle názvu ať je O(1) a tři nejdražší nemusíš řadit celé.",
             "en": "The trial is in your journal (J). Make name lookup O(1) – and you don't need to sort everything for the top three."},
            {"id": "done", "if": "quest_done:r12_boss",
             "cs": "Sklady jsou rychlé jako nikdy. Na jihu dýmá Kovárna Paměti – tam se učí, kdy kopírovat a kdy přesouvat.",
             "en": "The warehouses are faster than ever. To the south smokes the Memory Forge – where you learn when to copy and when to move."},
        ],
        "clerk": [{"id": "idle", "if": "quest_done:r12_q02", "cs": "Různé zboží spočítané za mžik, nejžádanější taky.", "en": "Distinct goods counted in a blink, the most wanted too."}],
        "dispatcher": [{"id": "idle", "if": "quest_done:r12_q03", "cs": "Fronta odsýpá – deque ubírá zepředu bez posouvání.", "en": "The queue flows – deque removes from the front without shifting."}],
        "accountant": [{"id": "idle", "if": "quest_done:r12_q05", "cs": "Prefixové součty a binární hledání – knihy jsou v pořádku.", "en": "Prefix sums and binary search – the books are in order."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS: dict = {}

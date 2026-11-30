#!/usr/bin/env python3
"""Režim Mistra (M12, DESIGN_ONBOARDING §14.5): generované algoritmické výzvy po dohrání 2. dějství.

Zapíše game/data/master/challenges.json. Každá výzva: zadání, kostra, referenční řešení, ukázkové testy a generátor
vstupů (C++, ze stdin čte semínko, vypíše jeden vstup). Hra (MasterMode) přeloží generátor i referenční řešení
hráčovým kompilátorem, vyrobí skryté testy z několika semínek a očekávané výstupy spočítá referencí – každé kolo
je tak jiné. Spuštění: python3 tools/data/master_content.py
"""
from __future__ import annotations

import json
import pathlib

OUT = pathlib.Path(__file__).resolve().parents[2] / "game" / "data" / "master" / "challenges.json"

GEN_HEAD = "#include <cstdio>\n#include <random>\n\nint main() {\n    unsigned seed = 1;\n    if (std::scanf(\"%u\", &seed) != 1) seed = 1;\n    std::mt19937 rng(seed);\n"
GEN_TAIL = "    return 0;\n}\n"


def gen(body: str) -> str:
    return GEN_HEAD + body + GEN_TAIL


def t(cs: str, en: str) -> dict:
    return {"cs": cs, "en": en}


CHALLENGES = [
    {
        "id": "m_primes", "difficulty": 1,
        "title": t("Prvočísla v intervalu", "Primes in a range"),
        "story": t("Na vstupu jsou dvě čísla a ≤ b (1 ≤ a ≤ b ≤ 2 000 000). Vypiš, kolik prvočísel leží v intervalu ⟨a, b⟩. Pozor na rychlost – Eratosthenovo síto.",
                   "Input: two numbers a ≤ b (1 ≤ a ≤ b ≤ 2,000,000). Print how many primes lie in [a, b]. Mind the speed – the sieve of Eratosthenes."),
        "starter_code": "#include <iostream>\n\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    // TODO\n    return 0;\n}\n",
        "solution": "#include <iostream>\n#include <vector>\n\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    std::vector<bool> slozene(b + 1, false);\n    int pocet = 0;\n"
                    "    for (long long i = 2; i <= b; i++) {\n        if (slozene[i]) continue;\n        if (i >= a) pocet++;\n        for (long long j = i * i; j <= b; j += i) slozene[j] = true;\n    }\n"
                    "    std::cout << pocet << \"\\n\";\n    return 0;\n}\n",
        "samples": [{"input": "1 10\n", "expect_output": "4\n"}, {"input": "14 16\n", "expect_output": "0\n"}],
        "generator": gen("    unsigned b = 1000000 + rng() % 1000001;\n    unsigned a = 1 + rng() % b;\n    std::printf(\"%u %u\\n\", a, b);\n"),
    },
    {
        "id": "m_run", "difficulty": 1,
        "title": t("Nejdelší rostoucí úsek", "Longest increasing run"),
        "story": t("Na vstupu je n a pak n celých čísel. Vypiš délku nejdelšího souvislého úseku, kde je každé číslo ostře větší než předchozí (n = 0 → 0).",
                   "Input: n and then n integers. Print the length of the longest contiguous run where each number is strictly greater than the previous (n = 0 → 0)."),
        "starter_code": "#include <iostream>\n\nint main() {\n    int n;\n    std::cin >> n;\n    // TODO\n    return 0;\n}\n",
        "solution": "#include <iostream>\n\nint main() {\n    int n;\n    std::cin >> n;\n    int nej = 0, delka = 0;\n    long long predchozi = 0;\n    for (int i = 0; i < n; i++) {\n        long long x;\n        std::cin >> x;\n"
                    "        delka = (i > 0 && x > predchozi) ? delka + 1 : 1;\n        if (delka > nej) nej = delka;\n        predchozi = x;\n    }\n    std::cout << nej << \"\\n\";\n    return 0;\n}\n",
        "samples": [{"input": "7\n1 2 2 3 4 5 1\n", "expect_output": "4\n"}, {"input": "0\n", "expect_output": "0\n"}],
        "generator": gen("    int n = 1 + rng() % 200000;\n    std::printf(\"%d\\n\", n);\n    for (int i = 0; i < n; i++) std::printf(\"%d \", static_cast<int>(rng() % 50));\n    std::printf(\"\\n\");\n"),
    },
    {
        "id": "m_brackets", "difficulty": 1,
        "title": t("Závorky", "Brackets"),
        "story": t("Každý řádek vstupu je řetězec ze znaků ()[]{}. Pro každý vypiš ANO, když jsou závorky správně spárované a vnořené, jinak NE. Prázdný řádek je ANO.",
                   "Each input line is a string of ()[]{}. For each print ANO if the brackets are properly matched and nested, otherwise NE. An empty line is ANO."),
        "starter_code": "#include <iostream>\n#include <string>\n\nint main() {\n    std::string radek;\n    while (std::getline(std::cin, radek)) {\n        // TODO\n    }\n    return 0;\n}\n",
        "solution": "#include <iostream>\n#include <string>\n#include <vector>\n\nbool parove(const std::string& s) {\n    std::vector<char> zasobnik;\n    for (char c : s) {\n"
                    "        if (c == '(' || c == '[' || c == '{') {\n            zasobnik.push_back(c);\n        } else if (c == ')' || c == ']' || c == '}') {\n"
                    "            char o = c == ')' ? '(' : (c == ']' ? '[' : '{');\n            if (zasobnik.empty() || zasobnik.back() != o) return false;\n            zasobnik.pop_back();\n        }\n    }\n"
                    "    return zasobnik.empty();\n}\n\nint main() {\n    std::string radek;\n    while (std::getline(std::cin, radek)) {\n        if (!radek.empty() && radek.back() == '\\r') radek.pop_back();\n"
                    "        std::cout << (parove(radek) ? \"ANO\" : \"NE\") << \"\\n\";\n    }\n    return 0;\n}\n",
        "samples": [{"input": "([]{})\n([)]\n((\n", "expect_output": "ANO\nNE\nNE\n"}],
        "generator": gen("    const char* z = \"()[]{}\";\n    for (int r = 0; r < 200; r++) {\n        int n = rng() % 60;\n        if (rng() % 2) {\n            std::string s, st;\n"
                         "            for (int i = 0; i < n; i++) {\n                if (!st.empty() && rng() % 2) { char o = st.back(); st.pop_back(); s += o == '(' ? ')' : (o == '[' ? ']' : '}'); }\n"
                         "                else { char o = z[2 * (rng() % 3)]; st += o; s += o; }\n            }\n            while (!st.empty()) { char o = st.back(); st.pop_back(); s += o == '(' ? ')' : (o == '[' ? ']' : '}'); }\n"
                         "            std::printf(\"%s\\n\", s.c_str());\n        } else {\n            for (int i = 0; i < n; i++) std::putchar(z[rng() % 6]);\n            std::printf(\"\\n\");\n        }\n    }\n").replace("#include <random>\n", "#include <random>\n#include <string>\n"),
    },
    {
        "id": "m_pairs", "difficulty": 2,
        "title": t("Dvojice se součtem", "Pairs with a sum"),
        "story": t("Na vstupu je n, K a n celých čísel. Vypiš, kolik dvojic indexů i < j má a[i] + a[j] = K. n je až 200 000 – O(n²) nestačí.",
                   "Input: n, K and n integers. Print how many index pairs i < j have a[i] + a[j] = K. n is up to 200,000 – O(n²) is too slow."),
        "starter_code": "#include <iostream>\n\nint main() {\n    int n;\n    long long k;\n    std::cin >> n >> k;\n    // TODO\n    return 0;\n}\n",
        "solution": "#include <iostream>\n#include <unordered_map>\n\nint main() {\n    int n;\n    long long k;\n    std::cin >> n >> k;\n    std::unordered_map<long long, long long> videno;\n    long long dvojic = 0;\n"
                    "    for (int i = 0; i < n; i++) {\n        long long x;\n        std::cin >> x;\n        auto it = videno.find(k - x);\n        if (it != videno.end()) dvojic += it->second;\n        videno[x]++;\n    }\n"
                    "    std::cout << dvojic << \"\\n\";\n    return 0;\n}\n",
        "samples": [{"input": "5 6\n1 5 3 3 2\n", "expect_output": "2\n"}, {"input": "4 2\n1 1 1 1\n", "expect_output": "6\n"}],
        "generator": gen("    int n = 100000 + rng() % 100001;\n    int k = static_cast<int>(rng() % 2000);\n    std::printf(\"%d %d\\n\", n, k);\n    for (int i = 0; i < n; i++) std::printf(\"%d \", static_cast<int>(rng() % 2000));\n    std::printf(\"\\n\");\n"),
    },
    {
        "id": "m_islands", "difficulty": 2,
        "title": t("Ostrovy", "Islands"),
        "story": t("Na vstupu je výška h a šířka w mapy a pak h řádků z '#' (země) a '.' (voda). Ostrov je skupina zemí spojená stranami (ne úhlopříčně). Vypiš počet ostrovů. Mapa má až 1000 × 1000 polí.",
                   "Input: height h and width w, then h rows of '#' (land) and '.' (water). An island is land connected by edges (not diagonally). Print the number of islands. Up to 1000 × 1000."),
        "starter_code": "#include <iostream>\n#include <string>\n#include <vector>\n\nint main() {\n    int h, w;\n    std::cin >> h >> w;\n    std::vector<std::string> mapa(h);\n    for (auto& r : mapa) std::cin >> r;\n    // TODO\n    return 0;\n}\n",
        "solution": "#include <iostream>\n#include <string>\n#include <utility>\n#include <vector>\n\nint main() {\n    int h, w;\n    std::cin >> h >> w;\n    std::vector<std::string> mapa(h);\n    for (auto& r : mapa) std::cin >> r;\n"
                    "    int ostrovu = 0;\n    std::vector<std::pair<int, int>> fronta;\n    for (int y = 0; y < h; y++) {\n        for (int x = 0; x < w; x++) {\n            if (mapa[y][x] != '#') continue;\n            ostrovu++;\n"
                    "            mapa[y][x] = '.';\n            fronta.assign(1, {y, x});\n            while (!fronta.empty()) {\n                auto [cy, cx] = fronta.back();\n                fronta.pop_back();\n"
                    "                const int dy[] = {1, -1, 0, 0}, dx[] = {0, 0, 1, -1};\n                for (int d = 0; d < 4; d++) {\n                    int ny = cy + dy[d], nx = cx + dx[d];\n"
                    "                    if (ny >= 0 && ny < h && nx >= 0 && nx < w && mapa[ny][nx] == '#') {\n                        mapa[ny][nx] = '.';\n                        fronta.push_back({ny, nx});\n                    }\n                }\n            }\n        }\n    }\n"
                    "    std::cout << ostrovu << \"\\n\";\n    return 0;\n}\n",
        "samples": [{"input": "4 5\n##..#\n#...#\n..#..\n.....\n", "expect_output": "3\n"}],
        "generator": gen("    int h = 300 + rng() % 701, w = 300 + rng() % 701;\n    std::printf(\"%d %d\\n\", h, w);\n    for (int y = 0; y < h; y++) {\n        for (int x = 0; x < w; x++) std::putchar(rng() % 100 < 45 ? '#' : '.');\n        std::putchar('\\n');\n    }\n"),
    },
    {
        "id": "m_maze", "difficulty": 2,
        "title": t("Nejkratší cesta bludištěm", "Shortest path through a maze"),
        "story": t("Na vstupu je h, w a h řádků bludiště: '#' zeď, '.' chodba, 'S' start, 'E' cíl. Chodí se nahoru, dolů, doleva a doprava. Vypiš nejmenší počet kroků ze S do E, nebo -1, když cesta neexistuje.",
                   "Input: h, w and h maze rows: '#' wall, '.' corridor, 'S' start, 'E' exit. Moves go up, down, left and right. Print the minimum number of steps from S to E, or -1 if there's no path."),
        "starter_code": "#include <iostream>\n#include <string>\n#include <vector>\n\nint main() {\n    int h, w;\n    std::cin >> h >> w;\n    std::vector<std::string> mapa(h);\n    for (auto& r : mapa) std::cin >> r;\n    // TODO: BFS\n    return 0;\n}\n",
        "solution": "#include <iostream>\n#include <queue>\n#include <string>\n#include <utility>\n#include <vector>\n\nint main() {\n    int h, w;\n    std::cin >> h >> w;\n    std::vector<std::string> mapa(h);\n    for (auto& r : mapa) std::cin >> r;\n"
                    "    std::vector<std::vector<int>> vzdal(h, std::vector<int>(w, -1));\n    std::queue<std::pair<int, int>> fronta;\n    for (int y = 0; y < h; y++)\n        for (int x = 0; x < w; x++)\n"
                    "            if (mapa[y][x] == 'S') { vzdal[y][x] = 0; fronta.push({y, x}); }\n    while (!fronta.empty()) {\n        auto [y, x] = fronta.front();\n        fronta.pop();\n"
                    "        if (mapa[y][x] == 'E') { std::cout << vzdal[y][x] << \"\\n\"; return 0; }\n        const int dy[] = {1, -1, 0, 0}, dx[] = {0, 0, 1, -1};\n        for (int d = 0; d < 4; d++) {\n"
                    "            int ny = y + dy[d], nx = x + dx[d];\n            if (ny < 0 || ny >= h || nx < 0 || nx >= w || mapa[ny][nx] == '#' || vzdal[ny][nx] != -1) continue;\n"
                    "            vzdal[ny][nx] = vzdal[y][x] + 1;\n            fronta.push({ny, nx});\n        }\n    }\n    std::cout << -1 << \"\\n\";\n    return 0;\n}\n",
        "samples": [{"input": "3 4\nS..#\n.#.E\n....\n", "expect_output": "4\n"}, {"input": "1 3\nS#E\n", "expect_output": "-1\n"}],
        "generator": gen("    int h = 200 + rng() % 601, w = 200 + rng() % 601;\n    std::printf(\"%d %d\\n\", h, w);\n    int sy = rng() % h, sx = rng() % w, ey = rng() % h, ex = rng() % w;\n    if (sy == ey && sx == ex) ex = (ex + 1) % w;\n"
                         "    for (int y = 0; y < h; y++) {\n        for (int x = 0; x < w; x++) {\n            char c = rng() % 100 < 28 ? '#' : '.';\n            if (y == sy && x == sx) c = 'S';\n            if (y == ey && x == ex) c = 'E';\n            std::putchar(c);\n        }\n        std::putchar('\\n');\n    }\n"),
    },
    {
        "id": "m_knapsack", "difficulty": 3,
        "title": t("Batoh dobrodruha", "The adventurer's knapsack"),
        "story": t("Na vstupu je n předmětů a nosnost W (n ≤ 200, W ≤ 20 000), pak n dvojic váha cena. Každý předmět vezmeš nejvýš jednou. Vypiš největší možnou celkovou cenu s váhou nejvýš W. Zkoušet všechny kombinace nestačí – dynamické programování.",
                   "Input: n items and capacity W (n ≤ 200, W ≤ 20,000), then n pairs weight value. Take each item at most once. Print the maximum total value with weight at most W. Trying all combinations is too slow – dynamic programming."),
        "starter_code": "#include <iostream>\n\nint main() {\n    int n, nosnost;\n    std::cin >> n >> nosnost;\n    // TODO\n    return 0;\n}\n",
        "solution": "#include <algorithm>\n#include <iostream>\n#include <vector>\n\nint main() {\n    int n, nosnost;\n    std::cin >> n >> nosnost;\n    std::vector<long long> nej(nosnost + 1, 0);\n"
                    "    for (int i = 0; i < n; i++) {\n        int vaha;\n        long long cena;\n        std::cin >> vaha >> cena;\n        for (int k = nosnost; k >= vaha; k--) nej[k] = std::max(nej[k], nej[k - vaha] + cena);\n    }\n"
                    "    std::cout << nej[nosnost] << \"\\n\";\n    return 0;\n}\n",
        "samples": [{"input": "3 5\n2 3\n3 4\n4 5\n", "expect_output": "7\n"}, {"input": "1 1\n2 10\n", "expect_output": "0\n"}],
        "generator": gen("    int n = 100 + rng() % 101, w = 10000 + rng() % 10001;\n    std::printf(\"%d %d\\n\", n, w);\n    for (int i = 0; i < n; i++) std::printf(\"%d %d\\n\", static_cast<int>(1 + rng() % 1000), static_cast<int>(1 + rng() % 100000));\n"),
    },
    {
        "id": "m_lis", "difficulty": 3,
        "title": t("Nejdelší rostoucí podposloupnost", "Longest increasing subsequence"),
        "story": t("Na vstupu je n (až 200 000) a n celých čísel. Vypiš délku nejdelší ostře rostoucí podposloupnosti (prvky nemusí ležet vedle sebe). O(n²) nestačí – zkus O(n log n) s binárním vyhledáváním.",
                   "Input: n (up to 200,000) and n integers. Print the length of the longest strictly increasing subsequence (elements needn't be adjacent). O(n²) is too slow – try O(n log n) with binary search."),
        "starter_code": "#include <iostream>\n\nint main() {\n    int n;\n    std::cin >> n;\n    // TODO\n    return 0;\n}\n",
        "solution": "#include <algorithm>\n#include <iostream>\n#include <vector>\n\nint main() {\n    int n;\n    std::cin >> n;\n    std::vector<long long> konce;   // nejmenší možný konec rostoucí posloupnosti délky i+1\n"
                    "    for (int i = 0; i < n; i++) {\n        long long x;\n        std::cin >> x;\n        auto it = std::lower_bound(konce.begin(), konce.end(), x);\n        if (it == konce.end()) konce.push_back(x); else *it = x;\n    }\n"
                    "    std::cout << konce.size() << \"\\n\";\n    return 0;\n}\n",
        "samples": [{"input": "8\n10 9 2 5 3 7 101 18\n", "expect_output": "4\n"}, {"input": "3\n5 5 5\n", "expect_output": "1\n"}],
        "generator": gen("    int n = 100000 + rng() % 100001;\n    std::printf(\"%d\\n\", n);\n    for (int i = 0; i < n; i++) std::printf(\"%d \", static_cast<int>(rng() % 1000000));\n    std::printf(\"\\n\");\n"),
    },
]


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = {"_comment": "Generováno tools/data/master_content.py – needitovat ručně.", "hidden_tests": 4, "challenges": CHALLENGES}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(CHALLENGES)} výzev → {OUT}")


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # čeština i v konzoli Windows (cp1252)
    main()

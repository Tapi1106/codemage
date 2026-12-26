"""2. dějství, Akademie Moderního C++ (M12): questy, Kodex a dialogy. Ve Stromu Znalostí sloupec "15", ve hře region 16.

Volá ho tools/data/region1_content.py. Questy typu „native“. DESIGN_ONBOARDING §14.3: „akademie mágů – refaktor starého
kódu na moderní C++“. Pojmy: constexpr a static_assert, structured bindings, std::string_view (starts_with), std::span,
ranges (ranges::sort/max/count_if, views::filter/transform/take). Úlohy „Uprav“ fungují už na začátku – testy projdou,
ale pravidla souborů (constraints.files) chtějí moderní zápis.
"""
from __future__ import annotations


def build(quest, tr) -> dict:
    p16 = {"phase": 8, "region": 16, "type": "native"}

    def q16(d: dict, *rest):
        return quest({**p16, **d}, *rest)

    def rule(matches: str = "", forbid=None, message: str = "") -> dict:
        r = {"file": "main.cpp", "message": message}
        if matches:
            r["matches"] = matches
        if forbid:
            r["forbid"] = forbid
        return r

    pow_start = r'''#include <iostream>

// Akademie si spočítá tabulku mocnin už při překladu. static_assert kontroluje výsledek dřív, než program vůbec běží.
long long mocnina(long long zaklad, int exponent) {
    long long v = 1;
    for (int i = 0; i < exponent; i++) {
        v *= zaklad;
    }
    return v;
}

static_assert(mocnina(2, 10) == 1024, "2^10 musi byt 1024");
const long long MILION = mocnina(10, 6);

int main() {
    long long z;
    int e;
    std::cin >> z >> e;
    std::cout << mocnina(z, e) << " " << MILION << "\n";
    return 0;
}
'''
    pow_ok = pow_start.replace("long long mocnina(long long zaklad, int exponent) {", "constexpr long long mocnina(long long zaklad, int exponent) {") \
        .replace("const long long MILION", "constexpr long long MILION")

    sb_start = r'''#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> body;
    std::string jmeno;
    int b;
    while (std::cin >> jmeno >> b) {
        body[jmeno] += b;
    }
    for (const auto& par : body) {
        std::cout << par.first << ": " << par.second << "\n";
    }
    return 0;
}
'''
    sb_ok = sb_start.replace('''    for (const auto& par : body) {
        std::cout << par.first << ": " << par.second << "\\n";
    }''', '''    for (const auto& [student, soucet] : body) {
        std::cout << student << ": " << soucet << "\\n";
    }''')

    sv_start = r'''#include <iostream>
#include <string>

// Kolik řádků svitku začíná zaklínadlem "abra"? Funkce dostává kopii celého řádku a pak si vyrobí ještě jednu.
bool je_zaklinadlo(std::string radek) {
    return radek.substr(0, 4) == "abra";
}

int main() {
    std::string radek;
    int pocet = 0;
    while (std::getline(std::cin, radek)) {
        if (je_zaklinadlo(radek)) pocet++;
    }
    std::cout << pocet << "\n";
    return 0;
}
'''
    sv_ok = sv_start.replace("#include <string>\n", "#include <string>\n#include <string_view>\n") \
        .replace('''bool je_zaklinadlo(std::string radek) {
    return radek.substr(0, 4) == "abra";
}''', '''bool je_zaklinadlo(std::string_view radek) {   // jen „pohled“ na cizí text – nic se nekopíruje
    return radek.starts_with("abra");
}''')

    span_start = r'''#include <iostream>
#include <vector>

// Dvě skoro stejné funkce: jedna pro pole, druhá pro vector.
int nejsilnejsi(const int* sily, int n) {
    int m = sily[0];
    for (int i = 1; i < n; i++) {
        if (sily[i] > m) m = sily[i];
    }
    return m;
}

int nejsilnejsi(const std::vector<int>& sily) {
    return nejsilnejsi(sily.data(), static_cast<int>(sily.size()));
}

int main() {
    const int zakladni[] = {4, 9, 2};
    std::vector<int> nove;
    int x;
    while (std::cin >> x) nove.push_back(x);
    std::cout << nejsilnejsi(zakladni, 3) << " " << (nove.empty() ? 0 : nejsilnejsi(nove)) << "\n";
    return 0;
}
'''
    span_ok = r'''#include <algorithm>
#include <iostream>
#include <span>
#include <vector>

// Jedna funkce pro pole, vector i std::array: span je pohled na souvislou řadu prvků.
int nejsilnejsi(std::span<const int> sily) {
    return std::ranges::max(sily);
}

int main() {
    const int zakladni[] = {4, 9, 2};
    std::vector<int> nove;
    int x;
    while (std::cin >> x) nove.push_back(x);
    std::cout << nejsilnejsi(zakladni) << " " << (nove.empty() ? 0 : nejsilnejsi(nove)) << "\n";
    return 0;
}
'''

    views_start = r'''#include <algorithm>
#include <iostream>
#include <vector>

// Vypiš druhé mocniny sudých čísel, seřazené od nejmenší.
int main() {
    std::vector<int> v;
    int x;
    while (std::cin >> x) v.push_back(x);
    std::vector<int> vysledek;
    for (std::size_t i = 0; i < v.size(); i++) {
        if (v[i] % 2 == 0) {
            vysledek.push_back(v[i] * v[i]);
        }
    }
    std::sort(vysledek.begin(), vysledek.end());
    for (std::size_t i = 0; i < vysledek.size(); i++) {
        std::cout << vysledek[i] << " ";
    }
    std::cout << "\n";
    return 0;
}
'''
    views_ok = r'''#include <algorithm>
#include <iostream>
#include <ranges>
#include <vector>

// Vypiš druhé mocniny sudých čísel, seřazené od nejmenší.
int main() {
    std::vector<int> v;
    int x;
    while (std::cin >> x) v.push_back(x);
    auto sude_na_druhou = v | std::views::filter([](int n) { return n % 2 == 0; })
                            | std::views::transform([](int n) { return n * n; });
    std::vector<int> vysledek;
    for (int n : sude_na_druhou) vysledek.push_back(n);
    std::ranges::sort(vysledek);
    for (int n : vysledek) std::cout << n << " ";
    std::cout << "\n";
    return 0;
}
'''

    shop_start = r'''#include <iostream>
#include <string>
#include <utility>
#include <vector>

// Pokladna Akademie: kolik nákupů stálo aspoň 100 zlatých a který byl nejdražší?
int main() {
    std::vector<std::pair<std::string, int>> nakupy;
    std::string co;
    int cena;
    while (std::cin >> co >> cena) nakupy.push_back(std::make_pair(co, cena));
    int drahych = 0;
    for (std::size_t i = 0; i < nakupy.size(); i++) {
        if (nakupy[i].second >= 100) drahych++;
    }
    std::pair<std::string, int> nej = nakupy[0];
    for (std::size_t i = 1; i < nakupy.size(); i++) {
        if (nakupy[i].second > nej.second) nej = nakupy[i];
    }
    std::cout << drahych << " " << nej.first << " " << nej.second << "\n";
    return 0;
}
'''
    shop_ok = r'''#include <algorithm>
#include <iostream>
#include <string>
#include <utility>
#include <vector>

constexpr int LIMIT = 100;

// Pokladna Akademie: kolik nákupů stálo aspoň LIMIT zlatých a který byl nejdražší?
int main() {
    std::vector<std::pair<std::string, int>> nakupy;
    std::string co;
    int cena;
    while (std::cin >> co >> cena) nakupy.emplace_back(co, cena);
    auto drahych = std::ranges::count_if(nakupy, [](const auto& n) { return n.second >= LIMIT; });
    const auto& [nazev, nejvyssi] = *std::ranges::max_element(nakupy, {}, [](const auto& n) { return n.second; });
    std::cout << drahych << " " << nazev << " " << nejvyssi << "\n";
    return 0;
}
'''

    old_code = r'''#include <cstdio>
#include <cstdlib>
#include <cstring>

// Starý kód z knihovny Akademie (psaný „jako v C“). Funguje – ale je plný pastí.
#define MAX 100

struct Kouzlo {
    char jmeno[32];
    int sila;
};

int porovnej(const void* a, const void* b) {
    const Kouzlo* x = (const Kouzlo*)a;
    const Kouzlo* y = (const Kouzlo*)b;
    if (x->sila != y->sila) return y->sila - x->sila;
    return strcmp(x->jmeno, y->jmeno);
}

int main() {
    Kouzlo* kniha = new Kouzlo[MAX];
    int n = 0;
    char jmeno[32];
    int sila;
    while (n < MAX && scanf("%31s %d", jmeno, &sila) == 2) {
        strcpy(kniha[n].jmeno, jmeno);
        kniha[n].sila = sila;
        n++;
    }
    qsort(kniha, n, sizeof(Kouzlo), porovnej);
    int ohnive = 0;
    for (int i = 0; i < n; i++) {
        if (strncmp(kniha[i].jmeno, "ohn", 3) == 0) ohnive += kniha[i].sila;
    }
    for (int i = 0; i < n && i < 3; i++) {
        printf("%s %d\n", kniha[i].jmeno, kniha[i].sila);
    }
    printf("ohnive: %d\n", ohnive);
    delete[] kniha;
    return 0;
}
'''
    new_code = r'''#include <algorithm>
#include <iostream>
#include <ranges>
#include <string>
#include <string_view>
#include <vector>

constexpr int NEJLEPSICH = 3;

struct Kouzlo {
    std::string jmeno;
    int sila = 0;
};

bool je_ohnive(std::string_view jmeno) {
    return jmeno.starts_with("ohn");
}

int main() {
    std::vector<Kouzlo> kniha;
    Kouzlo k;
    while (std::cin >> k.jmeno >> k.sila) kniha.push_back(k);
    std::ranges::sort(kniha, [](const Kouzlo& a, const Kouzlo& b) {
        return a.sila != b.sila ? a.sila > b.sila : a.jmeno < b.jmeno;
    });
    int ohnive = 0;
    for (const auto& [jmeno, sila] : kniha | std::views::filter([](const Kouzlo& x) { return je_ohnive(x.jmeno); })) {
        ohnive += sila;
    }
    for (const auto& [jmeno, sila] : kniha | std::views::take(NEJLEPSICH)) {
        std::cout << jmeno << " " << sila << "\n";
    }
    std::cout << "ohnive: " << ohnive << "\n";
    return 0;
}
'''
    old_forbid = ["new ", "delete", "#define", "qsort", "strcpy", "strcmp", "strncmp", "scanf", "printf", "char jmeno", "malloc", "NULL"]

    quests = [
        q16({
            "id": "r16_main", "type": "talk", "giver": "dean", "main": True,
            "requires": ["r16_q01", "r16_q02", "r16_q03", "r16_q04", "r16_q05", "r16_q06"],
            "rewards": {"xp": 350, "gold": 175},
        }, ("Akademie Moderního C++", "The Academy of Modern C++"),
            ("Za Dílnou se tyčí Akademie Moderního C++. Děkanka Moderna tu učí, že C++ se za ta léta změnilo: výpočty při překladu, rozbalování dvojic, pohledy na text a pole bez kopírování a algoritmy, které se skládají jako kouzla. Starý kód funguje – ale nový se čte i opravuje líp.",
             "Beyond the Workshop rises the Academy of Modern C++. Dean Moderna teaches that C++ has changed over the years: compile-time computation, unpacking pairs, views on text and arrays without copying and algorithms that compose like spells. Old code works – but new code is easier to read and fix."),
            []),
        q16({
            "id": "r16_q01", "giver": "lecturer", "concepts": ["constexpr"],
            "starter_code": pow_start,
            "tests": [{"input": "3 4\n", "expect_output": "81 1000000\n", "visible": True}, {"input": "2 0\n", "expect_output": "1 1000000\n", "visible": False, "category": "nultá mocnina"}],
            "rewards": {"xp": 60, "gold": 28, "unlocks": ["codex:constexpr"]},
            "solution": pow_ok,
        }, ("Oprav: výpočet při překladu", "Fix: compute while compiling"),
            ("static_assert kontroluje podmínku už při překladu – a proto smí volat jen funkce, které umí běžet i v kompilátoru. Označ mocninu jako constexpr (a MILION také), aby se tabulka spočítala dřív, než program vůbec spustíš.",
             "static_assert checks a condition while compiling – so it may only call functions that can run inside the compiler. Mark mocnina as constexpr (and MILION too) so the table is computed before the program even starts."),
            [("Kodex: constexpr.", "Codex: constexpr."),
             ("Chyba „call to non-'constexpr' function“ říká přesně, co chybí.", "The error 'call to non-constexpr function' says exactly what's missing."),
             ("Stejné slovo patří na dvě místa: před návratový typ funkce a ke konstantě MILION.", "The same word belongs in two places: before the function's return type and at the constant MILION.")]),
        q16({
            "id": "r16_q02", "giver": "lecturer", "concepts": ["structured_bindings", "containers"],
            "starter_code": sb_start,
            "constraints": {"files": [rule(r"for\s*\(\s*const\s+auto\s*&\s*\[", [".first", ".second"], "rozbal dvojici: for (const auto& [jmeno, soucet] : body) – bez .first a .second")]},
            "tests": [{"input": "ada 3\nbob 2\nada 4\n", "expect_output": "ada: 7\nbob: 2\n", "visible": True}, {"input": "", "expect_output": "", "visible": False, "category": "prázdný vstup"}],
            "rewards": {"xp": 55, "gold": 25, "unlocks": ["codex:structured_bindings"]},
            "prerequisites": ["r16_q01"],
            "solution": sb_ok,
        }, ("Uprav: rozbal dvojici", "Modify: unpack the pair"),
            ("Výpis bodů funguje, ale par.first a par.second nic neříkají. Structured bindings rozbalí dvojici rovnou do pojmenovaných proměnných: for (const auto& [student, soucet] : body).",
             "The score list works, but par.first and par.second say nothing. Structured bindings unpack the pair straight into named variables: for (const auto& [student, soucet] : body)."),
            [("Kodex: Structured bindings.", "Codex: Structured bindings."),
             ("Jména v [ ] si vybereš sám – pojmenuj je podle významu.", "You pick the names in [ ] – name them by meaning."),
             ("for (const auto& [____, ____] : body) – uvnitř cyklu pak piš jen tahle jména.", "for (const auto& [____, ____] : body) – then use only these names inside the loop.")]),
        q16({
            "id": "r16_q03", "giver": "student", "concepts": ["string_view_span"],
            "starter_code": sv_start,
            "constraints": {"files": [rule(r"je_zaklinadlo\s*\(\s*std::string_view", ["substr"], "je_zaklinadlo má brát std::string_view a místo substr použít starts_with")]},
            "tests": [{"input": "abrakadabra\nabr\nkabra\nabra\n", "expect_output": "2\n", "visible": True}, {"input": "", "expect_output": "0\n", "visible": False, "category": "prázdný svitek"}],
            "rewards": {"xp": 55, "gold": 25, "unlocks": ["codex:string_view_span"]},
            "prerequisites": ["r16_q01"],
            "solution": sv_ok,
        }, ("Uprav: pohled místo kopie", "Modify: a view instead of a copy"),
            ("Funkce dostane kopii řádku a substr vyrobí další kopii – jen aby se podívala na 4 znaky. std::string_view je jen pohled na cizí text (ukazatel + délka), nic nekopíruje. A C++20 má starts_with.",
             "The function gets a copy of the line and substr makes another – just to look at 4 characters. std::string_view is only a view on someone else's text (pointer + length), copying nothing. And C++20 has starts_with."),
            [("Kodex: string_view, span.", "Codex: string_view, span."),
             ("#include <string_view> a parametr std::string_view radek.", "#include <string_view> and the parameter std::string_view radek."),
             ("Místo vyřezávání prvních čtyř znaků se pohledu rovnou zeptej: radek.____(\"abra\")", "Instead of cutting out the first four characters, ask the view directly: radek.____(\"abra\")")]),
        q16({
            "id": "r16_q04", "giver": "student", "concepts": ["string_view_span", "ranges"],
            "starter_code": span_start,
            "constraints": {"files": [
                rule(r"nejsilnejsi\s*\(\s*std::span\s*<\s*const\s+int\s*>", ["const int*"], "jedna funkce nejsilnejsi(std::span<const int> sily) místo dvou"),
                rule(r"ranges::max", None, "největší prvek najdi přes std::ranges::max"),
            ]},
            "tests": [{"input": "1 15 3\n", "expect_output": "9 15\n", "visible": True}, {"input": "", "expect_output": "9 0\n", "visible": False, "category": "žádné nové síly"}],
            "rewards": {"xp": 60, "gold": 28},
            "prerequisites": ["r16_q03"],
            "solution": span_ok,
        }, ("Uprav: jedna funkce pro všechna pole", "Modify: one function for every array"),
            ("Dvě skoro stejné funkce – jedna pro pole s ukazatelem a délkou, druhá pro vector. std::span<const int> je pohled na libovolnou souvislou řadu intů: pole, vector i std::array. A std::ranges::max najde největší prvek bez ruční smyčky.",
             "Two nearly identical functions – one for a pointer+length array, one for a vector. std::span<const int> is a view on any contiguous run of ints: array, vector or std::array. And std::ranges::max finds the largest without a hand-written loop."),
            [("Kodex: string_view, span.", "Codex: string_view, span."),
             ("Pole i vector se na span převedou samy: nejsilnejsi(zakladni), nejsilnejsi(nove).", "Arrays and vectors convert to span automatically."),
             ("int nejsilnejsi(std::span<const int> sily) { return ____; }\nDruhou funkci smaž, volání v main se skoro nezmění.", "int nejsilnejsi(std::span<const int> sily) { return ____; }\nDelete the second function; the calls in main barely change.")]),
        q16({
            "id": "r16_q05", "giver": "examiner", "concepts": ["ranges", "lambdas"],
            "starter_code": views_start,
            "constraints": {"files": [
                rule(r"views::filter", None, "vyber sudá čísla přes std::views::filter"),
                rule(r"views::transform", None, "druhé mocniny spočítej přes std::views::transform"),
                rule(r"ranges::sort", None, "řaď přes std::ranges::sort"),
            ]},
            "tests": [{"input": "5 2 3 -4 6\n", "expect_output": "4 16 36\n", "visible": True}, {"input": "1 3\n", "expect_output": "\n", "visible": False, "category": "žádné sudé"}],
            "rewards": {"xp": 60, "gold": 28, "unlocks": ["codex:ranges"]},
            "prerequisites": ["r16_q02"],
            "solution": views_ok,
        }, ("Uprav: kouzla, která se skládají", "Modify: spells that compose"),
            ("Ranges skládají kroky jako řetěz kouzel: v | std::views::filter(…) | std::views::transform(…). Nic se nekopíruje, dokud výsledek nečteš. Přepiš výběr sudých a jejich druhé mocniny na pohledy a seřaď přes std::ranges::sort.",
             "Ranges chain steps like a spell chain: v | std::views::filter(…) | std::views::transform(…). Nothing is copied until you read the result. Rewrite picking evens and squaring them as views and sort with std::ranges::sort."),
            [("Kodex: Ranges.", "Codex: Ranges."),
             ("#include <ranges>; pohled projdeš range-for a výsledky přidáš do vectoru.", "#include <ranges>; iterate the view with range-for and push results into a vector."),
             ("auto r = v | std::views::filter([](int n) { return ____; })\n           | std::views::transform([](int n) { return ____; });", "auto r = v | std::views::filter([](int n) { return ____; })\n           | std::views::transform([](int n) { return ____; });")]),
        q16({
            "id": "r16_q06", "giver": "examiner", "concepts": ["ranges", "structured_bindings", "constexpr"],
            "starter_code": shop_start,
            "constraints": {"files": [
                rule(r"constexpr\s+int\s+LIMIT\s*=\s*100", None, "hranici 100 dej do constexpr int LIMIT = 100;"),
                rule(r"ranges::count_if", None, "drahé nákupy spočítej přes std::ranges::count_if"),
                rule(r"auto\s*&?\s*\[", ["nej.first", "nej.second"], "nejdražší nákup rozbal: const auto& [nazev, cena] = …"),
            ]},
            "tests": [{"input": "lektvar 30\nsvitek 120\nhulka 250\n", "expect_output": "2 hulka 250\n", "visible": True},
                      {"input": "pero 5\n", "expect_output": "0 pero 5\n", "visible": False, "category": "jediný nákup"}],
            "rewards": {"xp": 65, "gold": 30, "items": [{"slot": "amulet", "tier": "epic"}]},
            "prerequisites": ["r16_q04", "r16_q05"],
            "solution": shop_ok,
        }, ("Uprav: pokladna Akademie", "Modify: the Academy till"),
            ("Pokladna funguje, ale je psaná postaru: číslo 100 uprostřed kódu, ruční smyčky a .first/.second. Dej limit do constexpr konstanty, spočítej drahé nákupy přes std::ranges::count_if a nejdražší nákup najdi přes std::ranges::max_element a rozbal ho. max_element vrací iterátor, k nákupu se dostaneš hvězdičkou. Třetí argument je projekce: lambda, která řekne, podle čeho se má porovnávat.",
             "The till works but is old-style: a bare 100 in the code, hand-written loops and .first/.second. Put the limit into a constexpr constant, count expensive purchases with std::ranges::count_if, find the priciest with std::ranges::max_element and unpack it. max_element returns an iterator; a star gets you the purchase. The third argument is a projection: a lambda that says what to compare by."),
            [("Kodex: Ranges.", "Codex: Ranges."),
             ("Podmínka pro count_if vrací ano, nebo ne. Projekce pro max_element vrací z nákupu jen cenu a samotné porovnání nech výchozí: {}.", "The condition for count_if returns yes or no. The projection for max_element returns only the price of a purchase; leave the comparison default: {}."),
             ("auto drahych = std::ranges::count_if(nakupy, ____);\nconst auto& [nazev, nejvyssi] = *std::ranges::max_element(nakupy, {}, ____);", "auto drahych = std::ranges::count_if(nakupy, ____);\nconst auto& [nazev, nejvyssi] = *std::ranges::max_element(nakupy, {}, ____);")]),
        q16({
            "id": "r16_boss", "giver": "dean", "main": True, "concepts": ["ranges", "string_view_span", "structured_bindings", "constexpr"],
            "starter_code": old_code,
            "constraints": {"files": [
                rule("", old_forbid, "bez pastí starého C: žádné new/delete, #define, qsort, strcpy/strcmp, scanf/printf, char pole ani NULL"),
                rule(r"std::vector\s*<\s*Kouzlo\s*>", None, "kouzla ulož do std::vector<Kouzlo>"),
                rule(r"std::string\s+jmeno", None, "jméno kouzla jako std::string jmeno"),
                rule(r"std::ranges::sort", None, "řaď přes std::ranges::sort"),
                rule(r"std::string_view", None, "test „ohnivého“ jména dělej přes std::string_view (starts_with)"),
            ]},
            "tests": [
                {"input": "ohnivak 50\nmrazik 70\nohnostroj 20\nblesk 90\n", "expect_output": "blesk 90\nmrazik 70\nohnivak 50\nohnive: 70\n", "visible": True},
                {"input": "voda 10\nvitr 10\noblak 5\n", "expect_output": "vitr 10\nvoda 10\noblak 5\nohnive: 0\n", "visible": True},
                {"input": "ohen 7\n", "expect_output": "ohen 7\nohnive: 0\n", "visible": False, "category": "jediné kouzlo"},
                {"input": "", "expect_output": "ohnive: 0\n", "visible": False, "category": "prázdná kniha"},
            ],
            "rewards": {"xp": 580, "gold": 295, "unlocks": ["flag:academy_done"], "items": [{"slot": "ring", "tier": "legendary"}]},
            "stars": {"no_hints": True, "first_try": True},
            "prerequisites": ["r16_q06"],
            "solution": new_code,
        }, ("Zkouška: refaktor starého svitku", "Trial: refactor the old scroll"),
            ("Děkanka ti dá starý kód z knihovny: funguje, ale je psaný jako v C – pevné char pole (jméno delší než 31 znaků ho rozbije), new/delete, makra, qsort a printf. Přepiš ho na moderní C++ tak, aby dělal přesně totéž: std::vector a std::string, std::ranges::sort, std::string_view, a klidně views a structured bindings.",
             "The Dean hands you old library code: it works but is written like C – fixed char arrays (a name over 31 characters breaks it), new/delete, macros, qsort and printf. Rewrite it in modern C++ doing exactly the same: std::vector and std::string, std::ranges::sort, std::string_view, and views and structured bindings if you like."),
            [("Chování se změnit nesmí: pořadí podle síly sestupně, při shodě podle jména, nejvýš tři řádky a součet kouzel začínajících na ohn. Nejdřív najdi, která část starého kódu dělá co, a pak je vyměňuj po jedné.",
              "The behaviour must not change: order by power descending, by name on ties, at most three lines and the sum of spells starting with ohn. First find which part of the old code does what, then replace them one at a time."),
             ("Každá past má moderní náhradu: pevné pole znaků std::string, ruční paměť std::vector, qsort std::ranges::sort s lambdou, strncmp metoda starts_with na std::string_view. Začni strukturou a načítáním, řazení a výpis nech na potom.",
              "Every trap has a modern replacement: a fixed char array std::string, manual memory std::vector, qsort std::ranges::sort with a lambda, strncmp the starts_with method of std::string_view. Begin with the struct and reading; leave sorting and output for later."),
             ("struct Kouzlo {\n    std::string jmeno;\n    int sila = 0;\n};\n\nbool je_ohnive(std::string_view jmeno) { /* TODO */ }\n\nint main() {\n    std::vector<Kouzlo> kniha;\n    // TODO: načítej dvojice, dokud vstup nedojde\n    std::ranges::sort(kniha, [](const Kouzlo& a, const Kouzlo& b) {\n        // TODO: kdy jde a před b? (síla, pak jméno)\n    });\n    for (const auto& [jmeno, sila] : kniha) { /* TODO: součet ohnivých */ }\n    // TODO: první tři kouzla (nebo méně) a řádek ohnive\n}",
              "struct Kouzlo {\n    std::string jmeno;\n    int sila = 0;\n};\n\nbool je_ohnive(std::string_view jmeno) { /* TODO */ }\n\nint main() {\n    std::vector<Kouzlo> kniha;\n    // TODO: read pairs until the input runs out\n    std::ranges::sort(kniha, [](const Kouzlo& a, const Kouzlo& b) {\n        // TODO: when does a go before b? (power, then name)\n    });\n    for (const auto& [jmeno, sila] : kniha) { /* TODO: the sum of the fiery ones */ }\n    // TODO: the first three spells (or fewer) and the ohnive line\n}")]),
    ]

    codex = [
        {"id": "constexpr", "title": ("constexpr", "constexpr"),
         "text": ("constexpr u proměnné říká „hodnota je známá už při překladu“, u funkce „smí běžet i v kompilátoru, když dostane konstanty“. Takovou hodnotu jde použít v static_assert, jako velikost pole nebo v šabloně – a za běhu nestojí nic. static_assert(podmínka, \"zpráva\") zastaví překlad, když podmínka neplatí. consteval (C++20) vynutí výpočet jen při překladu.",
                  "constexpr on a variable means 'known at compile time', on a function 'may run inside the compiler when given constants'. Such values can be used in static_assert, as array sizes or in templates – and cost nothing at run time. static_assert(cond, \"msg\") stops compilation when the condition fails. consteval (C++20) forces compile-time evaluation."),
         "example": "constexpr long long mocnina(long long z, int e) {\n    long long v = 1;\n    for (int i = 0; i < e; i++) v *= z;\n    return v;\n}\nstatic_assert(mocnina(2, 10) == 1024);\nconstexpr int LIMIT = 100;",
         "mistake": ("Použít #define místo constexpr – makro nemá typ ani rozsah platnosti.", "Using #define instead of constexpr – a macro has no type and no scope."),
         "note": ("", "")},
        {"id": "structured_bindings", "title": ("Structured bindings", "Structured bindings"),
         "text": ("auto [a, b] = dvojice; rozbalí std::pair, std::tuple, struct s veřejnými členy nebo pole do pojmenovaných proměnných. S referencí (auto& / const auto&) se nic nekopíruje. Nejčastěji při procházení mapy: for (const auto& [klic, hodnota] : mapa).",
                  "auto [a, b] = pair; unpacks a std::pair, std::tuple, struct with public members or an array into named variables. With a reference (auto& / const auto&) nothing is copied. Most common when iterating a map: for (const auto& [key, value] : map)."),
         "example": "std::map<std::string, int> body;\nfor (const auto& [student, soucet] : body) {\n    std::cout << student << \": \" << soucet << \"\\n\";\n}\nauto [podil, zbytek] = std::pair{17 / 5, 17 % 5};",
         "mistake": ("Psát auto [a, b] bez & u velkých objektů – zkopírují se.", "Writing auto [a, b] without & for big objects – they get copied."),
         "note": ("", "")},
        {"id": "string_view_span", "title": ("string_view, span", "string_view, span"),
         "text": ("std::string_view je pohled na cizí text: ukazatel a délka, nic nevlastní a nic nekopíruje. Hodí se jako parametr funkce, která text jen čte (přijme std::string, \"literál\" i část řetězce). Metody: size, substr (vrací zase pohled), starts_with/ends_with (C++20), find. std::span<T> je totéž pro souvislou řadu prvků: pole, vector, std::array. Pozor: pohled nesmí přežít text nebo pole, na které ukazuje.",
                  "std::string_view is a view on someone else's text: pointer and length, owning and copying nothing. Ideal as a parameter of a function that only reads text (accepts std::string, \"literals\" and substrings). Methods: size, substr (returns a view), starts_with/ends_with (C++20), find. std::span<T> is the same for a contiguous run of elements: array, vector, std::array. Careful: a view must not outlive the text or array it points to."),
         "example": "bool je_zaklinadlo(std::string_view radek) {\n    return radek.starts_with(\"abra\");\n}\nint nejsilnejsi(std::span<const int> sily) {\n    return std::ranges::max(sily);\n}",
         "mistake": ("Vrátit string_view na lokální std::string – po návratu z funkce ukazuje do prázdna.", "Returning a string_view to a local std::string – it dangles after return."),
         "note": ("", "")},
        {"id": "ranges", "title": ("Ranges (základ)", "Ranges"),
         "text": ("C++20 ranges: algoritmy berou celý kontejner (std::ranges::sort(v), std::ranges::max(v), std::ranges::count_if(v, pred), std::ranges::find(v, x)) a umí projekci – funkci, která z prvku vybere, podle čeho porovnávat. Pohledy (views) skládají kroky přes |: filter, transform, take, drop, reverse. Jsou líné – počítá se až při čtení – a nic nekopírují.",
                  "C++20 ranges: algorithms take a whole container (std::ranges::sort(v), max, count_if, find) and support projections – a function that picks what to compare. Views compose steps with |: filter, transform, take, drop, reverse. They're lazy – computed when read – and copy nothing."),
         "example": "auto sude = v | std::views::filter([](int n) { return n % 2 == 0; })\n             | std::views::transform([](int n) { return n * n; });\nstd::ranges::sort(kniha, {}, &Kouzlo::sila);   // projekce: řaď podle síly\nauto pocet = std::ranges::count_if(v, [](int n) { return n > 0; });",
         "mistake": ("Řadit pohled (views::filter) – pohled se řadit nedá, nejdřív ho přelij do vectoru.", "Sorting a view (views::filter) – you can't; copy it into a vector first."),
         "note": ("", "")},
    ]

    dialogs = {
        "dean": [
            {"id": "start", "if_not": "quest_started:r16_main",
             "cs": "Vítej v Akademii Moderního C++. Jsem děkanka Moderna. Starý kód tu nezahazujeme – přepisujeme ho, aby se dal číst. Chceš se přidat?",
             "en": "Welcome to the Academy of Modern C++. I'm Dean Moderna. We don't throw old code away – we rewrite it so it can be read. Will you join?",
             "choices": [{"cs": "Přidám se.", "en": "I'll join.", "action": "start_quest:r16_main", "next": ""},
                         {"cs": "Později.", "en": "Later.", "next": ""}]},
            {"id": "not_ready", "if": "quest_ready:r16_main&!boss_ready:r16_boss", "boss": "r16_boss",
             "cs": "Akademie děkuje. Ke zkoušce ještě potřebuješ ovládat: {missing}. Strom Znalostí (K) ti poradí.",
             "en": "The Academy thanks you. For the trial you still need to master: {missing}. The Tree of Knowledge (K) will help."},
            {"id": "ready", "if": "quest_ready:r16_main",
             "cs": "Mluvíš moderním C++. Zkouška: starý svitek z knihovny, přepsaný tak, aby dělal přesně totéž.",
             "en": "You speak modern C++. The trial: an old library scroll, rewritten to do exactly the same.",
             "choices": [{"cs": "Ukaž svitek.", "en": "Show the scroll.", "action": "complete_quest:r16_main;start_quest:r16_boss;open_quest:r16_boss", "next": ""}]},
            {"id": "waiting", "if": "quest_active:r16_main",
             "cs": "Docent, studentka a zkoušející tě čekají. Podívej se do deníku (J).", "en": "The lecturer, the student and the examiner are waiting. Check your journal (J)."},
            {"id": "boss", "if": "quest_active:r16_boss",
             "cs": "Svitek čeká v deníku (J). Chování se nesmí změnit – jen zápis.", "en": "The scroll is in your journal (J). Behaviour must not change – only the code."},
            {"id": "done", "if": "quest_done:r16_boss",
             "cs": "Svitek je jako nový. Zbývá poslední zkouška: Mistrovské dílo. Až budeš připraven, Rada mágů tě čeká.",
             "en": "The scroll is as good as new. One trial remains: the Masterwork. When you're ready, the Council of Mages awaits."},
        ],
        "lecturer": [{"id": "idle", "if": "quest_done:r16_q02", "cs": "Co jde spočítat při překladu, nemusí program počítat znovu.", "en": "What can be computed while compiling needn't be computed again."}],
        "student": [{"id": "idle", "if": "quest_done:r16_q04", "cs": "Pohledy jsou úžasné – nic nekopírují!", "en": "Views are amazing – they copy nothing!"}],
        "examiner": [{"id": "idle", "if": "quest_done:r16_q06", "cs": "Čistý, moderní zápis. Takhle se to dělá.", "en": "Clean, modern code. That's how it's done."}],
    }
    return {"quests": quests, "codex": codex, "dialogs": dialogs}


BOSS_SPELLS: dict = {}

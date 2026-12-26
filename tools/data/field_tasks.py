"""Polní úlohy C++ podle látky oblasti: devět pro každou z oblastí 1–17, od nejlehčí.

Zápis kódu: ⟨chybně¦správně⟩ – šablona pro hráče dostane levou část, referenční řešení pravou.
Testy: (argumenty, očekávaný výsledek). První dva hráč vidí, ostatní jsou skryté a hlídají okraje.
Pořadí v oblasti odpovídá pořadí polních úkolů s kódem (oprava, bedna, oprava, bedna, bedna, …),
proto úlohy nesmí jmenovat místo ani postavu.
"""
import re

_CHOICE = re.compile(r"⟨(.*?)¦(.*?)⟩", re.S)


def t(entry, concepts, cs, en, code, tests, phase=None):
    return {"entry": entry, "concepts": concepts.split(), "cs": cs, "en": en,
            "code": code.strip("\n"), "tests": tests, "phase": phase}


def variant(code, side):
    """side 1 = šablona s chybou, 2 = referenční řešení. Řádky po prázdné volbě zmizí."""
    filled = _CHOICE.sub(lambda m: m.group(side), code)
    return "\n".join(line.rstrip() for line in filled.split("\n") if line.strip())


def lesson(region, task):
    """Lekce ve tvaru, který čte hra. Fáze = látka oblasti, pokud úloha nepotřebuje víc."""
    # hra porovná vrácený vector s polem z JSON jako různé typy, proto úlohy vracejí jen jednoduché hodnoty
    assert not any(isinstance(expect, (list, dict)) for _, expect in task["tests"]), task["entry"]
    # revision 2: od v0.1.42 jiné zadání než ve starších uložených hrách (Quests.ASSIGNMENTS)
    return {"entry": task["entry"], "revision": 2, "phase": task["phase"] or min(region, 8),
            "template": variant(task["code"], 1), "solution": variant(task["code"], 2),
            "desc_cs": task["cs"], "desc_en": task["en"],
            "tests": [{"args": list(args), "expect": expect, "visible": i < 2}
                      for i, (args, expect) in enumerate(task["tests"])]}


TASKS = {}

# ---------------------------------------------------------------- 1: proměnné, typy, výrazy
TASKS[1] = [
    t("prumer", "expressions return",
      "Vrať celočíselný průměr dvou měření.", "Return the integer average of two readings.",
      """
int prumer(int a, int b) {
    return ⟨a + b / 2¦(a + b) / 2⟩;
}
""", [((4, 6), 5), ((10, 20), 15), ((0, 0), 0), ((7, 8), 7)]),
    t("zbyle_minuty", "modulo return",
      "Vrať, kolik minut zbude po odečtení všech celých hodin.", "Return the minutes left after removing all whole hours.",
      """
int zbyle_minuty(int minuty) {
    return ⟨minuty¦minuty % 60⟩;
}
""", [((135,), 15), ((59,), 59), ((60,), 0), ((0,), 0)]),
    t("pocet_beden", "integer_division expressions",
      "Kusy se balí do beden po `v_bedne`. Vrať počet beden, i když poslední nebude plná. `v_bedne` je kladné.",
      "Pieces are packed `v_bedne` to a crate. Return the number of crates, even if the last one is not full. `v_bedne` is positive.",
      """
int pocet_beden(int kusy, int v_bedne) {
    return ⟨kusy / v_bedne¦(kusy + v_bedne - 1) / v_bedne⟩;
}
""", [((10, 3), 4), ((12, 4), 3), ((0, 5), 0), ((1, 5), 1)]),
    t("soucet_cislic", "modulo integer_division variables",
      "Doplň kouzlo: vrať součet obou číslic čísla od 0 do 99.", "Finish the spell: return the sum of both digits of a number from 0 to 99.",
      """
int soucet_cislic(int n) {
    int desitky = n / 10;
    ⟨¦int jednotky = n % 10;⟩
    return desitky⟨¦ + jednotky⟩;
}
""", [((47,), 11), ((90,), 9), ((7,), 7), ((99,), 18)]),
    t("otevre_se", "bool comparison modulo",
      "Zámek se otevře, když je číslo dělitelné třemi nebo pěti. Vrať true, nebo false.",
      "The lock opens when the number is divisible by three or five. Return true or false.",
      """
bool otevre_se(int n) {
    return ⟨false¦n % 3 == 0 || n % 5 == 0⟩;
}
""", [((9,), True), ((7,), False), ((10,), True), ((0,), True), ((14,), False)]),
    t("procenta", "integer_division expressions",
      "Vrať, kolik procent úkolů je hotových (bez desetinné části). `celkem` je kladné.",
      "Return the percentage of finished tasks (without the fraction). `celkem` is positive.",
      """
int procenta(int hotovo, int celkem) {
    return ⟨hotovo / celkem * 100¦hotovo * 100 / celkem⟩;
}
""", [((1, 2), 50), ((5, 5), 100), ((3, 4), 75), ((0, 7), 0), ((2, 3), 66)]),
    t("polovina", "static_cast types",
      "Vrať přesnou polovinu dávky včetně desetinné části.", "Return exactly half of the dose, including the fraction.",
      """
double polovina(int davka) {
    return ⟨davka / 2¦static_cast<double>(davka) / 2⟩;
}
""", [((7,), 3.5), ((4,), 2), ((1,), 0.5), ((0,), 0)]),
    t("kod_pismene", "char modulo",
      "Vrať kód písmene, které je `k` míst za 'A'. Po 'Z' se pokračuje zase od 'A'.",
      "Return the code of the letter `k` places after 'A'. After 'Z' it starts again from 'A'.",
      """
int kod_pismene(int k) {
    char pismeno = 'A';
    ⟨¦pismeno += k % 26;⟩
    return pismeno;
}
""", [((2,), 67), ((27,), 66), ((0,), 65), ((26,), 65), ((25,), 90)]),
    t("na_sekundy", "const compound_ops variables",
      "Převeď hodiny, minuty a sekundy na celkový počet sekund.", "Convert hours, minutes and seconds to a total number of seconds.",
      """
int na_sekundy(int hodiny, int minuty, int sekundy) {
    const int ZA_HODINU = ⟨60¦3600⟩;
    int celkem = hodiny * ZA_HODINU;
    celkem ⟨=¦+=⟩ minuty * 60;
    celkem += sekundy;
    return celkem;
}
""", [((1, 2, 3), 3723), ((0, 5, 0), 300), ((0, 0, 0), 0), ((2, 0, 59), 7259)]),
]

# ---------------------------------------------------------------- 2: podmínky, switch, enum, zkratky
TASKS[2] = [
    t("vetsi_z_dvou", "conditions comparison",
      "Vrať větší ze dvou čísel.", "Return the larger of two numbers.",
      """
int vetsi_z_dvou(int a, int b) {
    if (a ⟨<¦>⟩ b) {
        return a;
    }
    return b;
}
""", [((3, 7), 7), ((8, 1), 8), ((6, 6), 6), ((-2, -9), -2)]),
    t("znamenko", "conditions comparison",
      "Vrať 1 pro kladné číslo, -1 pro záporné a 0 pro nulu.", "Return 1 for a positive number, -1 for a negative one and 0 for zero.",
      """
int znamenko(int n) {
    if (n > 0) {
        return 1;
    }
    ⟨¦if (n < 0) {
        return -1;
    }⟩
    return 0;
}
""", [((5,), 1), ((-3,), -1), ((0,), 0), ((-1,), -1)]),
    t("v_rozsahu", "conditions bool short_circuit",
      "Vrať 1, když hodnota leží v rozsahu od `od` do `po` včetně, jinak 0.",
      "Return 1 when the value lies in the range from `od` to `po` inclusive, otherwise 0.",
      """
int v_rozsahu(int x, int od, int po) {
    if (⟨x > od || x < po¦x >= od && x <= po⟩) {
        return 1;
    }
    return 0;
}
""", [((5, 1, 10), 1), ((12, 1, 10), 0), ((1, 1, 10), 1), ((10, 1, 10), 1), ((0, 1, 10), 0)]),
    t("mytne", "switch conditions",
      "Doplň ceník: druh 1 stojí 5, druh 2 stojí 12, druh 3 stojí 20 a neznámý druh 0.",
      "Finish the price list: kind 1 costs 5, kind 2 costs 12, kind 3 costs 20 and an unknown kind 0.",
      """
int mytne(int druh) {
    switch (druh) {
        case 1: return 5;
        ⟨¦case 2: return 12;
        case 3: return 20;⟩
        default: return 0;
    }
}
""", [((1,), 5), ((2,), 12), ((3,), 20), ((7,), 0), ((0,), 0)]),
    t("vydatny_dil", "short_circuit conditions integer_division",
      "Vrať 1, když na každý díl vyjde aspoň 10 jednotek zásoby. Když není žádný díl, vrať 0 a nulou nikdy neděl.",
      "Return 1 when every share gets at least 10 units of supplies. With zero shares return 0 without dividing by zero.",
      """
int vydatny_dil(int zasoba, int dily) {
    if (⟨false¦dily != 0 && zasoba / dily >= 10⟩) {
        return 1;
    }
    return 0;
}
""", [((100, 5), 1), ((30, 5), 0), ((50, 0), 0), ((40, 4), 1)]),
    t("body_za_zasah", "switch",
      "Zásah druhu 1 dává 10 bodů, druhu 2 dává 25 a jakýkoli jiný 1 bod.",
      "A hit of kind 1 gives 10 points, kind 2 gives 25 and any other kind 1 point.",
      """
int body_za_zasah(int druh) {
    int body = 0;
    switch (druh) {
        case 1:
            body = 10;
            ⟨¦break;⟩
        case 2:
            body = 25;
            break;
        default:
            body = 1;
    }
    return body;
}
""", [((1,), 10), ((2,), 25), ((3,), 1), ((0,), 1)]),
    t("prestupny", "conditions short_circuit modulo",
      "Vrať 1 pro přestupný rok: dělitelný čtyřmi, ale ne stem, ledaže je dělitelný i čtyřmi sty.",
      "Return 1 for a leap year: divisible by four but not by a hundred, unless it is also divisible by four hundred.",
      """
int prestupny(int rok) {
    if (⟨rok % 4 == 0¦rok % 400 == 0 || (rok % 4 == 0 && rok % 100 != 0)⟩) {
        return 1;
    }
    return 0;
}
""", [((2024,), 1), ((1900,), 0), ((2023,), 0), ((2000,), 1)]),
    t("sila_poplachu", "enum_class switch conditions",
      "Hluk pod 3 znamená klid (síla 0), pod 7 pozor (síla 5), jinak poplach (síla 20). Doplň určení stavu i jeho sílu.",
      "Noise below 3 means calm (strength 0), below 7 watch (strength 5), otherwise alarm (strength 20). Finish picking the state and its strength.",
      """
enum class Stav { Klid, Pozor, Poplach };
int sila_poplachu(int hluk) {
    Stav stav = Stav::Klid;
    ⟨¦if (hluk >= 7) {
        stav = Stav::Poplach;
    } else if (hluk >= 3) {
        stav = Stav::Pozor;
    }⟩
    switch (stav) {
        case Stav::Klid: return 0;
        case Stav::Pozor: return ⟨0¦5⟩;
        case Stav::Poplach: return ⟨0¦20⟩;
    }
    return 0;
}
""", [((5,), 5), ((9,), 20), ((1,), 0), ((3,), 5), ((7,), 20)]),
    t("prostredni", "conditions blocks",
      "Vrať prostřední ze tří čísel. Kouzlo je řadí výměnami sousedů.", "Return the middle one of three numbers. The spell orders them by swapping neighbours.",
      """
int prostredni(int a, int b, int c) {
    if (a > b) { int pom = a; a = b; b = pom; }
    if (b > c) { int pom = b; b = c; c = pom; }
    ⟨¦if (a > b) { int pom = a; a = b; b = pom; }⟩
    return b;
}
""", [((3, 2, 1), 2), ((9, 4, 7), 7), ((1, 2, 3), 2), ((5, 5, 1), 5), ((2, 3, 1), 2)]),
]

# ---------------------------------------------------------------- 3: cykly
TASKS[3] = [
    t("pocet_sudych", "loops conditions",
      "Vrať počet sudých čísel od 1 do `n` včetně.", "Return how many even numbers there are from 1 to `n` inclusive.",
      """
int pocet_sudych(int n) {
    int pocet = 0;
    for (int i = 1; i ⟨<¦<=⟩ n; i++) {
        if (i % 2 == 0) pocet++;
    }
    return pocet;
}
""", [((6,), 3), ((4,), 2), ((1,), 0), ((0,), 0), ((7,), 3)]),
    t("faktorial", "loops algorithms_basic",
      "Vrať součin všech čísel od 1 do `n`. Pro `n` = 0 je to 1.", "Return the product of all numbers from 1 to `n`. For `n` = 0 it is 1.",
      """
int faktorial(int n) {
    int vysledek = 1;
    ⟨¦for (int i = 2; i <= n; i++) {
        vysledek *= i;
    }⟩
    return vysledek;
}
""", [((4,), 24), ((5,), 120), ((0,), 1), ((1,), 1)]),
    t("mocnina", "loops compound_ops",
      "Vrať `zaklad` umocněný na nezáporný `exponent`.", "Return `zaklad` raised to the non-negative `exponent`.",
      """
int mocnina(int zaklad, int exponent) {
    int vysledek = ⟨0¦1⟩;
    for (int i = 0; i < exponent; i++) {
        vysledek *= zaklad;
    }
    return vysledek;
}
""", [((2, 3), 8), ((3, 2), 9), ((5, 0), 1), ((0, 4), 0)]),
    t("pocet_cifer", "do_while loops integer_division",
      "Vrať počet číslic nezáporného čísla. I nula má jednu číslici.", "Return the number of digits of a non-negative number. Zero has one digit too.",
      """
int pocet_cifer(int n) {
    int pocet = 0;
    ⟨¦do {
        pocet++;
        n /= 10;
    } while (n > 0);⟩
    return pocet;
}
""", [((12345,), 5), ((7,), 1), ((0,), 1), ((100,), 3)]),
    t("nejvyssi_cifra", "algorithms_basic loops modulo",
      "Vrať nejvyšší číslici nezáporného čísla.", "Return the highest digit of a non-negative number.",
      """
int nejvyssi_cifra(int n) {
    int nejvyssi = n % 10;
    ⟨¦while (n > 0) {
        if (n % 10 > nejvyssi) nejvyssi = n % 10;
        n /= 10;
    }⟩
    return nejvyssi;
}
""", [((4821,), 8), ((1009,), 9), ((5,), 5), ((0,), 0)]),
    t("nasobky_do_stropu", "loops conditions",
      "Sčítej násobky tří až po `limit` a skonči dřív, než by součet překročil `strop`.",
      "Add the multiples of three up to `limit` and stop before the sum would exceed `strop`.",
      """
int nasobky_do_stropu(int limit, int strop) {
    int soucet = 0;
    for (int i = 3; i <= limit; i += 3) {
        ⟨¦if (soucet + i > strop) break;⟩
        soucet += i;
        ⟨if (soucet > strop) break;¦⟩
    }
    return soucet;
}
""", [((30, 20), 18), ((9, 100), 18), ((2, 10), 0), ((12, 18), 18), ((3, 2), 0)]),
    t("runy_v_trojuhelniku", "nested_loops loops",
      "Runy leží v `n` řadách: v první jedna, ve druhé dvě a tak dál. Spočítej je dvěma vnořenými cykly.",
      "Runes lie in `n` rows: one in the first, two in the second and so on. Count them with two nested loops.",
      """
int runy_v_trojuhelniku(int n) {
    int pocet = 0;
    for (int rada = 1; rada <= n; rada++) {
        for (int i = 1; i <= ⟨n¦rada⟩; i++) {
            pocet++;
        }
    }
    return pocet;
}
""", [((3,), 6), ((4,), 10), ((1,), 1), ((0,), 0)]),
    t("delitelne_dvojice", "nested_loops conditions modulo",
      "Vrať počet dvojic různých čísel od 1 do `n`, jejichž součet je dělitelný `k`. Každou dvojici počítej jednou.",
      "Return how many pairs of different numbers from 1 to `n` have a sum divisible by `k`. Count each pair once.",
      """
int delitelne_dvojice(int n, int k) {
    int pocet = 0;
    ⟨¦for (int i = 1; i <= n; i++) {
        for (int j = i + 1; j <= n; j++) {
            if ((i + j) % k == 0) pocet++;
        }
    }⟩
    return pocet;
}
""", [((4, 5), 2), ((5, 3), 4), ((1, 2), 0), ((6, 2), 6)]),
    t("je_prvocislo", "algorithms_basic loops conditions",
      "Vrať 1 pro prvočíslo, jinak 0. O prvočíslu lze rozhodnout až po vyzkoušení všech dělitelů.",
      "Return 1 for a prime, otherwise 0. A number is prime only after every divisor has been tried.",
      """
int je_prvocislo(int n) {
    if (n < 2) return 0;
    for (int i = 2; i < n; i++) {
        if (n % i == 0) return 0;
        ⟨else return 1;¦⟩
    }
    return 1;
}
""", [((9,), 0), ((7,), 1), ((2,), 1), ((1,), 0), ((25,), 0)]),
]

# ---------------------------------------------------------------- 4: funkce, reference, rekurze
TASKS[4] = [
    t("dve_pole", "functions return",
      "Vrať součet ploch dvou obdélníků. Plochu počítá pomocná funkce `obsah`.", "Return the total area of two rectangles. The helper `obsah` computes an area.",
      """
int obsah(int a, int b) {
    return a ⟨+¦*⟩ b;
}
int dve_pole(int a, int b, int c, int d) {
    return obsah(a, b) + obsah(c, d);
}
""", [((2, 3, 4, 5), 26), ((1, 1, 1, 1), 2), ((0, 5, 2, 2), 4), ((3, 3, 0, 0), 9)]),
    t("nejvetsi_ze_tri", "functions conditions",
      "Doplň pomocnou funkci `vetsi`, která vrací větší ze dvou čísel. Kouzlo ji použije dvakrát.",
      "Finish the helper `vetsi` that returns the larger of two numbers. The spell uses it twice.",
      """
int vetsi(int a, int b) {
    ⟨return a;¦return a > b ? a : b;⟩
}
int nejvetsi_ze_tri(int a, int b, int c) {
    return vetsi(vetsi(a, b), c);
}
""", [((1, 9, 4), 9), ((7, 2, 3), 7), ((-5, -2, -9), -2), ((4, 4, 8), 8)]),
    t("zaklad_a_bonusy", "scope functions loops",
      "Vrať `zaklad` zvětšený o všechna čísla od 1 do `n`.", "Return `zaklad` increased by all numbers from 1 to `n`.",
      """
int zaklad_a_bonusy(int zaklad, int n) {
    int celkem = zaklad;
    for (int i = 1; i <= n; i++) {
        ⟨int celkem = 0;¦⟩
        celkem += i;
    }
    return celkem;
}
""", [((10, 3), 16), ((0, 4), 10), ((5, 0), 5), ((-3, 2), 0)]),
    t("nakup", "default_params functions",
      "Běžný kus stojí výchozí cenu funkce `cena`, vzácný 12. Vrať cenu `bezne` běžných a `vzacne` vzácných kusů.",
      "A common piece costs the default price of `cena`, a rare one 12. Return the price of `bezne` common and `vzacne` rare pieces.",
      """
int cena(int pocet, int za_kus = 5) {
    return pocet * za_kus;
}
int nakup(int bezne, int vzacne) {
    return cena(bezne)⟨¦ + cena(vzacne, 12)⟩;
}
""", [((2, 1), 22), ((3, 2), 39), ((0, 0), 0), ((0, 4), 48)]),
    t("soucet_cifer", "recursion functions modulo",
      "Rekurzí vrať součet všech číslic nezáporného čísla.", "Use recursion to return the sum of all digits of a non-negative number.",
      """
int soucet_cifer(int n) {
    if (n < 10) {
        return n;
    }
    return n % 10⟨¦ + soucet_cifer(n / 10)⟩;
}
""", [((123,), 6), ((9,), 9), ((0,), 0), ((90009,), 18)]),
    t("dva_utoky", "overloading functions",
      "Útok bez bonusu má dvojnásobek základu. Útok s bonusem má totéž a navíc bonus. Vrať součet obou útoků.",
      "An attack without a bonus is twice the base. With a bonus it is the same plus the bonus. Return the total of both attacks.",
      """
int sila(int zaklad) {
    return zaklad * 2;
}
int sila(int zaklad, int bonus) {
    return ⟨zaklad¦sila(zaklad)⟩ + bonus;
}
int dva_utoky(int zaklad, int bonus) {
    return sila(zaklad) + sila(zaklad, bonus);
}
""", [((5, 3), 23), ((1, 0), 4), ((0, 7), 7), ((10, 10), 50)]),
    t("rozdil_po_serazeni", "references functions",
      "Funkce `prohod` musí opravdu vyměnit hodnoty volajícího. Výsledkem je rozdíl větší a menší hodnoty.",
      "`prohod` must really swap the caller's values. The result is the difference between the larger and the smaller one.",
      """
void prohod(⟨int a, int b¦int& a, int& b⟩) {
    int pom = a;
    a = b;
    b = pom;
}
int rozdil_po_serazeni(int x, int y) {
    if (x > y) prohod(x, y);
    return y - x;
}
""", [((9, 4), 5), ((3, 8), 5), ((6, 6), 0), ((-1, -7), 6)], phase=6),
    t("obe_obrany", "namespace functions",
      "Dvě funkce `obrana` leží v různých jmenných prostorech. Vrať jejich součet.",
      "Two functions called `obrana` live in different namespaces. Return their sum.",
      """
namespace zbroj {
    int obrana(int k) { return k + 4; }
}
namespace kouzlo {
    int obrana(int k) { return k * 3; }
}
int obe_obrany(int k) {
    return ⟨zbroj::obrana(k)¦zbroj::obrana(k) + kouzlo::obrana(k)⟩;
}
""", [((2,), 12), ((10,), 44), ((0,), 4), ((-4,), -12)]),
    t("zpusoby_vystupu", "recursion functions",
      "Po schodech se jde po jednom nebo po dvou. Vrať, kolika způsoby lze vystoupat `n` schodů (pro 0 je to jeden způsob).",
      "Stairs are climbed one or two at a time. Return in how many ways `n` steps can be climbed (for 0 there is one way).",
      """
int zpusoby_vystupu(int n) {
    if (n <= 1) {
        return ⟨n¦1⟩;
    }
    return zpusoby_vystupu(n - 1) + zpusoby_vystupu(n - 2);
}
""", [((3,), 3), ((4,), 5), ((0,), 1), ((1,), 1), ((10,), 89)]),
]

# ---------------------------------------------------------------- 5: pole, vector, string, iterátory, 2D
TASKS[5] = [
    t("soucet_zasob", "vector arrays loops",
      "Vrať součet všech čísel ve vektoru.", "Return the sum of all numbers in the vector.",
      """
int soucet_zasob(std::vector<int> zasoby) {
    int soucet = 0;
    for (int i = ⟨1¦0⟩; i < zasoby.size(); i++) {
        soucet += zasoby[i];
    }
    return soucet;
}
""", [(([3, 4, 5],), 12), (([10],), 10), (([],), 0), (([-2, 2],), 0)]),
    t("pocet_a", "string loops",
      "Vrať, kolikrát je v textu malé písmeno 'a'.", "Return how many times the lowercase letter 'a' appears in the text.",
      """
int pocet_a(std::string text) {
    int pocet = 0;
    ⟨¦for (char znak : text) {
        if (znak == 'a') pocet++;
    }⟩
    return pocet;
}
""", [(("banana",), 3), (("abc",), 1), (("",), 0), (("xyz",), 0), (("Aha",), 1)]),
    t("nejvetsi_mereni", "vector algorithms_basic",
      "Vrať největší číslo ve vektoru. Pro prázdný vektor vrať 0.", "Return the largest number in the vector. Return 0 for an empty one.",
      """
int nejvetsi_mereni(std::vector<int> mereni) {
    if (mereni.empty()) return 0;
    int nejvetsi = ⟨0¦mereni[0]⟩;
    for (int m : mereni) {
        if (m > nejvetsi) nejvetsi = m;
    }
    return nejvetsi;
}
""", [(([-5, -2, -9],), -2), (([3, 8, 1],), 8), (([],), 0), (([-7],), -7)]),
    t("pozpatku", "string loops",
      "Vrať text napsaný pozpátku.", "Return the text written backwards.",
      """
std::string pozpatku(std::string text) {
    std::string vysledek = "";
    ⟨vysledek = text;¦for (int i = static_cast<int>(text.size()) - 1; i >= 0; i--) {
        vysledek += text[i];
    }⟩
    return vysledek;
}
""", [(("abc",), "cba"), (("runa",), "anur"), (("",), ""), (("a",), "a")]),
    t("sebrana_suda", "vector arrays conditions",
      "Posbírej sudá čísla do nového vektoru. Vrať jejich počet krát 100 plus poslední z nich, bez sudých čísel 0.",
      "Collect the even numbers into a new vector. Return their count times 100 plus the last of them, 0 when there are none.",
      """
int sebrana_suda(std::vector<int> cisla) {
    std::vector<int> suda;
    ⟨¦for (int c : cisla) {
        if (c % 2 == 0) suda.push_back(c);
    }⟩
    if (suda.empty()) return 0;
    int pocet = suda.size();
    return pocet * 100 + suda.back();
}
""", [(([1, 2, 3, 4],), 204), (([8, 6],), 206), (([5, 7],), 0), (([],), 0), (([2, 9],), 102)]),
    t("posledni_vyskyt", "vector loops",
      "Vrať index posledního výskytu hodnoty `x`, nebo -1, když ve vektoru není.",
      "Return the index of the last occurrence of `x`, or -1 when the vector does not contain it.",
      """
int posledni_vyskyt(std::vector<int> v, int x) {
    int index = -1;
    for (int i = 0; i < v.size(); i++) {
        if (v[i] == x) {
            index = i;
            ⟨break;¦⟩
        }
    }
    return index;
}
""", [(([1, 2, 1, 3], 1), 2), (([5], 5), 0), (([], 4), -1), (([7, 7, 7], 7), 2)]),
    t("prumer_pres_iteratory", "iterators vector integer_division",
      "Iterátory projdi celý vektor a vrať celočíselný průměr. Pro prázdný vektor vrať 0.",
      "Walk the whole vector with iterators and return the integer average. Return 0 for an empty one.",
      """
int prumer_pres_iteratory(std::vector<int> v) {
    if (v.empty()) return 0;
    int soucet = 0;
    for (auto it = ⟨v.begin() + 1¦v.begin()⟩; it != v.end(); ++it) {
        soucet += *it;
    }
    int pocet = v.size();
    return soucet / pocet;
}
""", [(([2, 4, 6],), 4), (([10],), 10), (([],), 0), (([1, 2],), 1)]),
    t("uhlopricka", "arrays_2d vector loops",
      "Vrať součet čísel na hlavní úhlopříčce čtvercové tabulky.", "Return the sum of the numbers on the main diagonal of a square table.",
      """
int uhlopricka(std::vector<std::vector<int>> tabulka) {
    int soucet = 0;
    ⟨¦for (int i = 0; i < tabulka.size(); i++) {
        soucet += tabulka[i][i];
    }⟩
    return soucet;
}
""", [(([[1, 2], [3, 4]],), 5), (([[2, 0, 0], [0, 3, 0], [0, 0, 4]],), 9), (([],), 0), (([[7]],), 7)]),
    t("sifra", "string char modulo",
      "Posuň každé malé písmeno o `k` míst v abecedě (po 'z' zase 'a'). Ostatní znaky nech být. `k` není záporné.",
      "Shift every lowercase letter by `k` places in the alphabet ('a' follows 'z'). Leave other characters alone. `k` is not negative.",
      """
std::string sifra(std::string text, int k) {
    for (int i = 0; i < text.size(); i++) {
        if (text[i] >= 'a' && text[i] <= 'z') {
            ⟨text[i] += k;¦text[i] = 'a' + (text[i] - 'a' + k) % 26;⟩
        }
    }
    return text;
}
""", [(("abc", 1), "bcd"), (("xyz", 3), "abc"), (("a b!", 2), "c d!"), (("", 5), ""), (("z", 27), "a")]),
]

# ---------------------------------------------------------------- 6: ukazatele, halda, chytré ukazatele
TASKS[6] = [
    t("po_posileni", "pointers functions",
      "Funkce `posil` dostane adresu hodnoty a má ji opravdu změnit.", "`posil` receives the address of a value and must really change it.",
      """
void posil(int* cil, int o) {
    ⟨int kopie = *cil;
    kopie += o;¦*cil += o;⟩
}
int po_posileni(int x, int o) {
    posil(&x, o);
    return x;
}
""", [((5, 3), 8), ((10, -4), 6), ((0, 0), 0), ((-2, 2), 0)]),
    t("po_vymene", "pointers functions",
      "Doplň výměnu dvou hodnot přes ukazatele. Výsledek je první hodnota krát 10 plus druhá.",
      "Finish swapping two values through pointers. The result is the first value times 10 plus the second.",
      """
void prohod(int* a, int* b) {
    ⟨¦int pom = *a;
    *a = *b;
    *b = pom;⟩
}
int po_vymene(int x, int y) {
    prohod(&x, &y);
    return x * 10 + y;
}
""", [((2, 7), 72), ((9, 1), 19), ((4, 4), 44), ((0, 5), 50)]),
    t("precti_bezpecne", "nullptr pointers conditions",
      "Když je `mam` rovno 1, ukazatel míří na `x` a vrátíš jeho hodnotu. Jinak je prázdný a vrátíš -1.",
      "When `mam` is 1 the pointer aims at `x` and you return its value. Otherwise it is empty and you return -1.",
      """
int precti(int* p) {
    if (p ⟨!=¦==⟩ nullptr) return -1;
    return *p;
}
int precti_bezpecne(int x, int mam) {
    int* p = nullptr;
    if (mam == 1) p = &x;
    return precti(p);
}
""", [((7, 1), 7), ((7, 0), -1), ((0, 1), 0), ((3, 2), -1)]),
    t("ctverce_na_halde", "heap pointers loops",
      "Naplň pole na haldě druhými mocninami čísel 1 až `n`, sečti je a pole uvolni.",
      "Fill a heap array with the squares of 1 to `n`, add them up and free the array.",
      """
int ctverce_na_halde(int n) {
    int* pole = new int[n];
    int soucet = 0;
    ⟨¦for (int i = 0; i < n; i++) {
        pole[i] = (i + 1) * (i + 1);
        soucet += pole[i];
    }⟩
    delete[] pole;
    return soucet;
}
""", [((3,), 14), ((4,), 30), ((0,), 0), ((1,), 1)]),
    t("drzi_nejvetsi", "smart_pointers raii conditions",
      "Chytrý ukazatel si sám uklidí paměť. Ulož do hodnoty, kterou drží, větší z obou čísel.",
      "A smart pointer cleans up its memory by itself. Store the larger of both numbers in the value it holds.",
      """
int drzi_nejvetsi(int a, int b) {
    auto p = std::make_unique<int>(a);
    ⟨¦if (b > *p) *p = b;⟩
    return *p;
}
""", [((3, 9), 9), ((5, 2), 5), ((-1, -8), -1), ((4, 4), 4)]),
    t("posledni_cteni", "heap pointers",
      "Zvětši hodnotu na haldě o 5 a vrať ji. Číst se smí jen před uvolněním paměti.",
      "Increase the heap value by 5 and return it. Memory may only be read before it is freed.",
      """
int posledni_cteni(int x) {
    int* p = new int(x);
    int* q = p;
    *q += 5;
    ⟨delete p;
    int vysledek = *q;¦int vysledek = *q;
    delete p;⟩
    return vysledek;
}
""", [((1,), 6), ((10,), 15), ((0,), 5), ((-5,), 0)]),
    t("sniz_vetsi", "pointers references conditions",
      "Sniž o 1 tu z hodnot, která je větší (při shodě druhou). Vrať první krát 10 plus druhou.",
      "Decrease the larger value by 1 (the second one on a tie). Return the first times 10 plus the second.",
      """
int* vetsi(int* a, int* b) {
    return *a ⟨>=¦>⟩ *b ? a : b;
}
int sniz_vetsi(int x, int y) {
    int* cil = vetsi(&x, &y);
    *cil -= 1;
    return x * 10 + y;
}
""", [((4, 4), 43), ((5, 3), 43), ((2, 8), 27), ((9, 9), 98)]),
    t("sdilene_pocitadlo", "smart_pointers heap",
      "Dva sdílené ukazatele vlastní jedno počítadlo. Přičti `b` přes druhý a vrať hodnotu krát 10 plus počet vlastníků.",
      "Two shared pointers own one counter. Add `b` through the second and return the value times 10 plus the number of owners.",
      """
int sdilene_pocitadlo(int a, int b) {
    auto prvni = std::make_shared<int>(a);
    ⟨int druhy = *prvni;
    druhy += b;¦auto druhy = prvni;
    *druhy += b;⟩
    return *prvni * 10 + prvni.use_count();
}
""", [((1, 2), 32), ((4, 4), 82), ((0, 0), 2), ((5, -5), 2)]),
    t("soucet_useku", "pointers heap loops",
      "Sečti čísla 1 až `n` z pole na haldě. Ukazatel `konec` míří těsně za poslední prvek, tam už se číst nesmí.",
      "Add the numbers 1 to `n` from a heap array. The pointer `konec` aims just past the last element, which must not be read.",
      """
int secti(int* zacatek, int* konec) {
    int soucet = 0;
    for (int* p = zacatek; p ⟨<=¦!=⟩ konec; p++) {
        soucet += *p;
    }
    return soucet;
}
int soucet_useku(int n) {
    int* pole = new int[n];
    for (int i = 0; i < n; i++) pole[i] = i + 1;
    int vysledek = secti(pole, pole + n);
    delete[] pole;
    return vysledek;
}
""", [((3,), 6), ((5,), 15), ((0,), 0), ((1,), 1)]),
]

# ---------------------------------------------------------------- 7: třídy, dědičnost, virtual, kopie, operátory
TASKS[7] = [
    t("po_doplneni", "classes encapsulation",
      "Nádrž na manu si má doplněná množství sčítat.", "The mana tank must add up every refill.",
      """
class Nadrz {
    int mana_ = 0;
public:
    void dopln(int m) { mana_ ⟨=¦+=⟩ m; }
    int stav() const { return mana_; }
};
int po_doplneni(int a, int b) {
    Nadrz n;
    n.dopln(a);
    n.dopln(b);
    return n.stav();
}
""", [((3, 4), 7), ((10, 5), 15), ((0, 0), 0), ((8, 0), 8)]),
    t("obsah_desky", "constructors classes",
      "Doplň konstruktor, aby si deska zapamatovala zadané strany.", "Finish the constructor so the plate remembers the given sides.",
      """
struct Deska {
    int a;
    int b;
    Deska(int x, int y) : ⟨a(0), b(0)¦a(x), b(y)⟩ {}
    int obsah() const { return a * b; }
};
int obsah_desky(int x, int y) {
    Deska d(x, y);
    return d.obsah();
}
""", [((3, 4), 12), ((5, 5), 25), ((0, 9), 0), ((1, 7), 7)]),
    t("po_dvou_nastavenich", "encapsulation classes conditions",
      "Štít smí mít sílu jen 0 až 100. Neplatné nastavení musí zůstat bez účinku.",
      "A shield may only have strength 0 to 100. An invalid setting must have no effect.",
      """
class Stit {
    int sila_ = 0;
public:
    void nastav(int s) {
        ⟨sila_ = s;¦if (s >= 0 && s <= 100) sila_ = s;⟩
    }
    int sila() const { return sila_; }
};
int po_dvou_nastavenich(int a, int b) {
    Stit stit;
    stit.nastav(a);
    stit.nastav(b);
    return stit.sila();
}
""", [((50, 200), 50), ((40, -3), 40), ((30, 70), 70), ((-5, -1), 0), ((0, 100), 100)]),
    t("utok_rytire", "inheritance classes",
      "Rytíř dědí sílu tvora. Jeho útok se zbraní je síla plus dvojnásobek zbraně.",
      "A knight inherits the creature's strength. An armed attack is the strength plus twice the weapon.",
      """
class Tvor {
protected:
    int sila_;
public:
    Tvor(int s) : sila_(s) {}
};
class Rytir : public Tvor {
public:
    Rytir(int s) : Tvor(s) {}
    int utok(int zbran) const {
        return ⟨0¦sila_ + zbran * 2⟩;
    }
};
int utok_rytire(int sila, int zbran) {
    Rytir r(sila);
    return r.utok(zbran);
}
""", [((5, 3), 11), ((10, 1), 12), ((0, 0), 0), ((7, 0), 7)]),
    t("sloz_mesce", "operator_overloading classes",
      "Doplň sčítání měšců: deset stříbrných je jeden zlatý. Výsledek je zlaté krát 100 plus stříbrné.",
      "Finish adding two purses: ten silver make one gold. The result is gold times 100 plus silver.",
      """
struct Mesec {
    int zlate;
    int stribrne;
    Mesec operator+(const Mesec& o) const {
        ⟨return Mesec{zlate + o.zlate, stribrne + o.stribrne};¦int s = stribrne + o.stribrne;
        return Mesec{zlate + o.zlate + s / 10, s % 10};⟩
    }
};
int sloz_mesce(int z1, int s1, int z2, int s2) {
    Mesec a{z1, s1};
    Mesec b{z2, s2};
    Mesec c = a + b;
    return c.zlate * 100 + c.stribrne;
}
""", [((1, 5, 2, 7), 402), ((2, 3, 0, 4), 207), ((0, 0, 0, 0), 0), ((0, 9, 0, 1), 100)]),
    t("obsah_pres_predka", "virtual inheritance",
      "Funkce `zmer` zná jen obecný tvar, přesto má dostat obsah skutečného čtverce.",
      "`zmer` only knows the general shape, yet it must get the area of the real square.",
      """
struct Tvar {
    ⟨int¦virtual int⟩ obsah() const { return 0; }
};
struct Ctverec : public Tvar {
    int a;
    Ctverec(int x) : a(x) {}
    int obsah() const { return a * a; }
};
int zmer(const Tvar& t) {
    return t.obsah();
}
int obsah_pres_predka(int a) {
    Ctverec c(a);
    return zmer(c);
}
""", [((3,), 9), ((5,), 25), ((0,), 0), ((1,), 1)]),
    t("zrusene_peceti", "constructors classes pointers",
      "Každá pečeť se při zániku sama zapíše do počítadla. Vrať, kolik jich po `n` kolech zaniklo.",
      "Every seal records itself in a counter when it is destroyed. Return how many were destroyed after `n` rounds.",
      """
struct Pecet {
    int* zruseno;
    Pecet(int* z) : zruseno(z) {}
    ~Pecet() {
        ⟨¦*zruseno += 1;⟩
    }
};
int zrusene_peceti(int n) {
    int zruseno = 0;
    for (int i = 0; i < n; i++) {
        Pecet p(&zruseno);
    }
    return zruseno;
}
""", [((3,), 3), ((7,), 7), ((0,), 0), ((1,), 1)]),
    t("sila_druziny", "virtual inheritance smart_pointers",
      "Úder má sílu 4, blesk 9. Doplň blesk a sečti sílu celé sestavy přes společného předka.",
      "A strike has strength 4, lightning 9. Finish the lightning and add up the whole set through the common base.",
      """
struct Utok {
    virtual int sila() const = 0;
    virtual ~Utok() = default;
};
struct Uder : public Utok {
    int sila() const override { return 4; }
};
struct Blesk : public Utok {
    int sila() const override { return ⟨0¦9⟩; }
};
int sila_druziny(int udery, int blesky) {
    std::vector<std::unique_ptr<Utok>> utoky;
    for (int i = 0; i < udery; i++) utoky.push_back(std::make_unique<Uder>());
    ⟨¦for (int i = 0; i < blesky; i++) utoky.push_back(std::make_unique<Blesk>());⟩
    int soucet = 0;
    for (const auto& u : utoky) soucet += u->sila();
    return soucet;
}
""", [((2, 1), 17), ((1, 3), 31), ((0, 0), 0), ((3, 0), 12)]),
    t("po_kopii", "rule_of_five constructors heap",
      "Kopie pytle musí mít vlastní zlato. Změna kopie nesmí změnit originál. Výsledek je originál krát 100 plus kopie.",
      "A copy of a bag must own its own gold. Changing the copy must not change the original. The result is the original times 100 plus the copy.",
      """
struct Pytel {
    int* zlato;
    Pytel(int z) : zlato(new int(z)) {}
    Pytel(const Pytel& o) : zlato(⟨o.zlato¦new int(*o.zlato)⟩) {}
    ~Pytel() { delete zlato; }
};
int po_kopii(int a, int b) {
    Pytel original(a);
    Pytel kopie = original;
    *kopie.zlato += b;
    return *original.zlato * 100 + *kopie.zlato;
}
""", [((3, 2), 305), ((5, 4), 509), ((0, 1), 1), ((5, 0), 505)]),
]

# ---------------------------------------------------------------- 8: šablony, lambdy, kontejnery, algoritmy, optional
TASKS[8] = [
    t("nejlevnejsi", "templates functions",
      "Šablona `mensi` vrací menší ze dvou hodnot. Vrať nejmenší ze tří cen.",
      "The template `mensi` returns the smaller of two values. Return the lowest of three prices.",
      """
template <typename T>
T mensi(T a, T b) {
    return a ⟨>¦<⟩ b ? a : b;
}
int nejlevnejsi(int a, int b, int c) {
    return mensi(mensi(a, b), c);
}
""", [((5, 3, 8), 3), ((9, 7, 2), 2), ((1, 1, 1), 1), ((-2, 4, 0), -2)]),
    t("silnejsich", "lambdas stl_algorithms",
      "Spočítej algoritmem s lambdou, kolik hodnot je ostře větších než `prah`.",
      "Use an algorithm with a lambda to count how many values are strictly greater than `prah`.",
      """
int silnejsich(std::vector<int> v, int prah) {
    return ⟨0¦std::count_if(v.begin(), v.end(), [prah](int x) { return x > prah; })⟩;
}
""", [(([1, 5, 9], 4), 2), (([10, 2], 0), 2), (([], 3), 0), (([4, 4], 4), 0)]),
    t("od_nejvetsiho", "stl_algorithms lambdas",
      "Vektor obsahuje číslice 0–9. Seřaď je od největší a slož z nich jedno číslo.",
      "The vector holds digits 0–9. Sort them from the largest and build a single number from them.",
      """
int od_nejvetsiho(std::vector<int> cislice) {
    std::sort(cislice.begin(), cislice.end(), [](int a, int b) { return a ⟨<¦>⟩ b; });
    int cislo = 0;
    for (int c : cislice) cislo = cislo * 10 + c;
    return cislo;
}
""", [(([3, 1, 2],), 321), (([2, 9, 9],), 992), (([5],), 5), (([],), 0)]),
    t("ruznych_run", "containers vector",
      "Vrať, kolik různých čísel run vektor obsahuje.", "Return how many different rune numbers the vector contains.",
      """
int ruznych_run(std::vector<int> runy) {
    std::set<int> videne;
    ⟨¦for (int r : runy) videne.insert(r);⟩
    return videne.size();
}
""", [(([1, 2, 2, 3],), 3), (([7, 7, 7],), 1), (([],), 0), (([4, 5],), 2)]),
    t("nejcastejsi", "containers string",
      "Vrať nejčastější slovo. Při shodě to abecedně první, pro prázdný seznam prázdný text.",
      "Return the most frequent word. On a tie the alphabetically first one, for an empty list an empty text.",
      """
std::string nejcastejsi(std::vector<std::string> slova) {
    std::map<std::string, int> pocty;
    for (const auto& s : slova) pocty[s]++;
    std::string vitez = "";
    int nejvic = 0;
    ⟨¦for (const auto& [slovo, pocet] : pocty) {
        if (pocet > nejvic) {
            vitez = slovo;
            nejvic = pocet;
        }
    }⟩
    return vitez;
}
""", [((["a", "b", "a"],), "a"), ((["x", "y", "y"],), "y"), (([],), ""), ((["b", "a"],), "a")]),
    t("soucet_ctvercu", "stl_algorithms lambdas",
      "Vrať součet druhých mocnin všech hodnot.", "Return the sum of the squares of all values.",
      """
int soucet_ctvercu(std::vector<int> v) {
    return std::accumulate(v.begin(), v.end(), ⟨1¦0⟩, [](int s, int x) { return s + x * x; });
}
""", [(([1, 2, 3],), 14), (([5],), 25), (([],), 0), (([-4],), 16)]),
    t("prvni_zaporne", "optional loops",
      "Vrať první záporné číslo. Když žádné není, funkce nic nenajde a hlášení je 100.",
      "Return the first negative number. When there is none, the function finds nothing and the report is 100.",
      """
std::optional<int> najdi(std::vector<int> v) {
    for (int x : v) {
        if (x < 0) return x;
    }
    return ⟨0¦std::nullopt⟩;
}
int prvni_zaporne(std::vector<int> v) {
    auto nalez = najdi(v);
    if (nalez.has_value()) return *nalez;
    return 100;
}
""", [(([3, -2, -5],), -2), (([1, 2],), 100), (([],), 100), (([-1],), -1)]),
    t("zesil", "stl_algorithms lambdas vector",
      "Algoritmem vynásob každou hodnotu číslem `k`. Pak vrať první krát 1000 plus poslední, pro prázdná data 0.",
      "Use an algorithm to multiply every value by `k`. Then return the first times 1000 plus the last, 0 for empty data.",
      """
int zesil(std::vector<int> v, int k) {
    if (v.empty()) return 0;
    ⟨¦std::transform(v.begin(), v.end(), v.begin(), [k](int x) { return x * k; });⟩
    return v.front() * 1000 + v.back();
}
""", [(([1, 2], 3), 3006), (([2, 7, 5], 2), 4010), (([], 5), 0), (([4], 0), 0)]),
    t("prvni_nad", "stl_algorithms lambdas iterators",
      "Vrať první hodnotu větší než `prah`, nebo -1, když taková není.", "Return the first value greater than `prah`, or -1 when there is none.",
      """
int prvni_nad(std::vector<int> v, int prah) {
    auto it = std::find_if(v.begin(), v.end(), [prah](int x) { return x > prah; });
    if (it == v.⟨begin¦end⟩()) return -1;
    return *it;
}
""", [(([9, 1], 5), 9), (([1, 2], 5), -1), (([], 0), -1), (([2, 8, 9], 5), 8)]),
]

# ---------------------------------------------------------------- 9: výjimky
TASKS[9] = [
    t("bezpecny_podil", "exceptions conditions",
      "Dělení nulou ohlas výjimkou a po jejím zachycení vrať -1.", "Report division by zero with an exception and return -1 after catching it.",
      """
int bezpecny_podil(int a, int b) {
    try {
        if (b == 0) throw std::runtime_error("nula");
        return a / b;
    } catch (const std::runtime_error& e) {
        return ⟨0¦-1⟩;
    }
}
""", [((10, 2), 5), ((7, 0), -1), ((0, 5), 0), ((0, 0), -1)]),
    t("zkontroluj", "exceptions functions",
      "Doplň kontrolu: pro záporné číslo vyhoď `std::invalid_argument`. Volající pak vrátí -1.",
      "Finish the check: throw `std::invalid_argument` for a negative number. The caller then returns -1.",
      """
void over(int n) {
    ⟨¦if (n < 0) throw std::invalid_argument("záporné");⟩
}
int zkontroluj(int n) {
    try {
        over(n);
        return n;
    } catch (const std::invalid_argument& e) {
        return -1;
    }
}
""", [((5,), 5), ((-3,), -1), ((0,), 0), ((-1,), -1)]),
    t("prvek", "exceptions vector",
      "Index mimo vektor vyhodí výjimku. Zachyť ji správným typem a vrať -1.",
      "An index outside the vector throws an exception. Catch it with the right type and return -1.",
      """
int prvek(std::vector<int> v, int i) {
    try {
        if (i < 0 || i >= v.size()) throw std::out_of_range("mimo");
        return v[i];
    } catch (const ⟨std::invalid_argument¦std::out_of_range⟩& e) {
        return -1;
    }
}
""", [(([4, 5], 1), 5), (([4, 5], 2), -1), (([], 0), -1), (([1], -1), -1)]),
    t("rozlis_chybu", "exceptions functions",
      "Vrať 10 za `std::out_of_range`, 20 za `std::runtime_error` a 0, když nic neselže.",
      "Return 10 for `std::out_of_range`, 20 for `std::runtime_error` and 0 when nothing fails.",
      """
void spust(int kod) {
    if (kod == 1) throw std::runtime_error("běh");
    if (kod == 2) throw std::out_of_range("rozsah");
}
int rozlis_chybu(int kod) {
    try {
        spust(kod);
        return 0;
    } ⟨catch (...) {
        return -1;
    }¦catch (const std::out_of_range& e) {
        return 10;
    } catch (const std::runtime_error& e) {
        return 20;
    }⟩
}
""", [((1,), 20), ((2,), 10), ((0,), 0), ((7,), 0)]),
    t("sesli", "exceptions classes",
      "Když nestačí mana, vyhoď `MaloMany` s chybějícím množstvím. Volající pak vrátí 1000 plus to množství, jinak zbylou manu.",
      "When mana is short, throw `MaloMany` with the missing amount. The caller then returns 1000 plus that amount, otherwise the mana left.",
      """
struct MaloMany : public std::runtime_error {
    int chybi;
    MaloMany(int c) : std::runtime_error("málo many"), chybi(c) {}
};
int zaplat(int mana, int cena) {
    ⟨¦if (mana < cena) throw MaloMany(cena - mana);⟩
    return mana - cena;
}
int sesli(int mana, int cena) {
    try {
        return zaplat(mana, cena);
    } catch (const MaloMany& e) {
        return 1000 + e.chybi;
    }
}
""", [((2, 5), 1003), ((10, 3), 7), ((5, 5), 0), ((0, 9), 1009)]),
    t("poradi_zachyceni", "exceptions inheritance",
      "Chyba rozsahu má kód 2, každá jiná standardní výjimka kód 1 a bez chyby je to 0.",
      "A range error has code 2, any other standard exception code 1 and no error is 0.",
      """
int poradi_zachyceni(int k) {
    try {
        if (k == 1) throw std::runtime_error("běh");
        if (k == 2) throw std::out_of_range("rozsah");
        return 0;
    }
    ⟨catch (const std::exception& e) { return 1; }
    catch (const std::out_of_range& e) { return 2; }¦catch (const std::out_of_range& e) { return 2; }
    catch (const std::exception& e) { return 1; }⟩
}
""", [((2,), 2), ((1,), 1), ((0,), 0), ((5,), 0)]),
    t("vnejsi", "exceptions functions",
      "Vnitřní funkce smí chybu zaznamenat, ale musí ji poslat dál. Vnější pak vrátí -100.",
      "The inner function may note the error but must pass it on. The outer one then returns -100.",
      """
int vnitrni(int x, int& chyb) {
    try {
        if (x < 0) throw std::invalid_argument("záporné");
    } catch (const std::invalid_argument& e) {
        chyb++;
        ⟨¦throw;⟩
    }
    return x * 2;
}
int vnejsi(int x) {
    int chyb = 0;
    try {
        return vnitrni(x, chyb);
    } catch (const std::invalid_argument& e) {
        return -100 * chyb;
    }
}
""", [((-4,), -100), ((3,), 6), ((0,), 0), ((-1,), -100)]),
    t("soucet_platnych", "exceptions loops vector",
      "Sečti platné hodnoty. Za každou zápornou přičti místo ní 1000 jako pokutu a pokračuj dál.",
      "Add up the valid values. For each negative one add a penalty of 1000 instead and carry on.",
      """
int over(int x) {
    if (x < 0) throw std::invalid_argument("záporné");
    return x;
}
int soucet_platnych(std::vector<int> v) {
    int soucet = 0;
    for (int x : v) {
        ⟨soucet += x;¦try {
            soucet += over(x);
        } catch (const std::invalid_argument& e) {
            soucet += 1000;
        }⟩
    }
    return soucet;
}
""", [(([1, -2, 3],), 1004), (([5],), 5), (([],), 0), (([-1, -1],), 2000)]),
    t("po_vybirani", "exceptions classes encapsulation",
      "Neúspěšný výběr nesmí změnit zásobu. Vrať, kolik zbude po dvou pokusech.",
      "A failed withdrawal must not change the stock. Return what is left after two attempts.",
      """
class Sklad {
    int zasoba_;
public:
    Sklad(int z) : zasoba_(z) {}
    void vyber(int n) {
        ⟨zasoba_ -= n;
        if (zasoba_ < 0) throw std::runtime_error("málo");¦if (n > zasoba_) throw std::runtime_error("málo");
        zasoba_ -= n;⟩
    }
    int stav() const { return zasoba_; }
};
int po_vybirani(int zasoba, int prvni, int druhy) {
    Sklad s(zasoba);
    try { s.vyber(prvni); } catch (const std::runtime_error& e) {}
    try { s.vyber(druhy); } catch (const std::runtime_error& e) {}
    return s.stav();
}
""", [((10, 15, 4), 6), ((10, 3, 3), 4), ((5, 5, 1), 0), ((0, 1, 0), 0)]),
]

# ---------------------------------------------------------------- 10: překlad, chyby překladače, vstup
TASKS[10] = [
    t("orizni_zasah", "compiler_errors conditions blocks",
      "Překladač varuje před klamným odsazením. Jen zásah nad `limit` se ořízne a započítá. Vrať sílu krát 10 plus počet ořezů.",
      "The compiler warns about misleading indentation. Only a hit above `limit` is clipped and counted. Return the force times 10 plus the number of clips.",
      """
int orizni_zasah(int x, int limit) {
    int orezy = 0;
    if (x > limit) ⟨¦{⟩
        x = limit;
        orezy += 1;
    ⟨¦}⟩
    return x * 10 + orezy;
}
""", [((5, 10), 50), ((15, 10), 101), ((10, 10), 100), ((0, 0), 0)]),
    t("cislo_z_textu", "cin string loops",
      "Jako `std::cin` slož z číslic v textu celé číslo. Text obsahuje jen číslice, prázdný znamená 0.",
      "Like `std::cin`, build an integer from the digits in the text. The text holds only digits; an empty one means 0.",
      """
int cislo_z_textu(std::string text) {
    int cislo = 0;
    ⟨¦for (char znak : text) {
        cislo = cislo * 10 + (znak - '0');
    }⟩
    return cislo;
}
""", [(("42",), 42), (("123",), 123), (("",), 0), (("007",), 7)]),
    t("energie", "compiler_errors static_cast types",
      "Překladač varuje před ztrátou desetinné části. Nejdřív vynásob dávku počtem a až potom odřízni zlomek.",
      "The compiler warns about losing the fraction. Multiply the dose by the count first and only then drop the fraction.",
      """
int energie(double davka, int pocet) {
    ⟨int cela = static_cast<int>(davka);
    return cela * pocet;¦return static_cast<int>(davka * pocet);⟩
}
""", [((2.5, 4), 10), ((1.5, 3), 4), ((0.9, 10), 9), ((3.0, 0), 0)]),
    t("pocet_slov", "cin string loops",
      "Spočítej slova na řádku vstupu. Slova oddělují mezery, i víc za sebou.",
      "Count the words on a line of input. Words are separated by spaces, possibly several in a row.",
      """
int pocet_slov(std::string radek) {
    int pocet = 0;
    bool ve_slove = false;
    ⟨¦for (char znak : radek) {
        if (znak == ' ') {
            ve_slove = false;
        } else if (!ve_slove) {
            ve_slove = true;
            pocet++;
        }
    }⟩
    return pocet;
}
""", [(("jeden dva",), 2), (("  a  ",), 1), (("",), 0), (("x y z",), 3)]),
    t("soucet_vstupu", "cin string loops",
      "Vstup obsahuje nezáporná čísla oddělená mezerami. Přečti je jako cyklus s `std::cin` a sečti.",
      "The input holds non-negative numbers separated by spaces. Read them like a `std::cin` loop and add them up.",
      """
int soucet_vstupu(std::string vstup) {
    int soucet = 0;
    int cislo = 0;
    for (char znak : vstup) {
        if (znak == ' ') {
            soucet += cislo;
            cislo = 0;
        } else {
            cislo = cislo * 10 + (znak - '0');
        }
    }
    return soucet⟨¦ + cislo⟩;
}
""", [(("3 4 5",), 12), (("10",), 10), (("",), 0), ((" 7  8 ",), 15)]),
    t("bez_prvniho", "compiler_errors string",
      "Překladač by upozornil na nevyužitý výsledek. Vrať text bez prvního znaku; prázdný zůstane prázdný.",
      "The compiler would point out an unused result. Return the text without its first character; an empty one stays empty.",
      """
std::string bez_prvniho(std::string text) {
    if (!text.empty()) {
        ⟨text.substr(1);¦text = text.substr(1);⟩
    }
    return text;
}
""", [(("abc",), "bc"), (("kouzlo",), "ouzlo"), (("x",), ""), (("",), "")]),
    t("po_zamceni", "compiler_errors comparison bool",
      "Překladač varuje před přiřazením v podmínce. Zamčeno (hodnota nad 5) vrací 0, jinak se vrací hodnota.",
      "The compiler warns about an assignment inside a condition. Locked (value above 5) returns 0, otherwise the value is returned.",
      """
int po_zamceni(int x) {
    bool zamceno = x > 5;
    if (zamceno ⟨=¦==⟩ true) return 0;
    return x;
}
""", [((3,), 3), ((9,), 0), ((5,), 5), ((6,), 0)]),
    t("nacti_cele", "cin conditions string loops",
      "Převeď text na celé číslo i se znaménkem minus. Neplatný vstup (prázdný, samotné minus, jiný znak) vrátí -999.",
      "Turn the text into an integer, including a minus sign. Invalid input (empty, a lone minus, any other character) returns -999.",
      """
int nacti_cele(std::string text) {
    int znamenko = 1;
    int zacatek = 0;
    if (!text.empty() && text[0] == '-') {
        znamenko = -1;
        zacatek = 1;
    }
    ⟨¦if (zacatek == text.size()) return -999;⟩
    int cislo = 0;
    for (int i = zacatek; i < text.size(); i++) {
        ⟨¦if (text[i] < '0' || text[i] > '9') return -999;⟩
        cislo = cislo * 10 + (text[i] - '0');
    }
    return cislo * znamenko;
}
""", [(("-12",), -12), (("a1",), -999), (("7",), 7), (("",), -999), (("-",), -999)]),
    t("stred_velkych", "compiler compiler_errors integer_division",
      "Vrať celočíselný průměr dvou nezáporných čísel. I u obrovských hodnot nesmí součet přetéct typ `int`.",
      "Return the integer average of two non-negative numbers. Even for huge values the sum must not overflow `int`.",
      """
int stred_velkych(int a, int b) {
    return ⟨(a + b) / 2¦a / 2 + b / 2 + (a % 2 + b % 2) / 2⟩;
}
""", [((2000000000, 2000000000), 2000000000), ((4, 6), 5), ((3, 3), 3), ((2000000001, 2000000003), 2000000002)]),
]

# ---------------------------------------------------------------- 11: deklarace a definice, víc souborů
TASKS[11] = [
    t("dvojity_objem", "linking functions",
      "Funkce je nahoře jen deklarovaná, jako v hlavičce. Oprav definici, aby vracela objem kvádru.",
      "The function is only declared at the top, as in a header. Fix the definition so it returns the volume of a box.",
      """
int objem(int a, int b, int c);
int dvojity_objem(int a, int b, int c) {
    return 2 * objem(a, b, c);
}
int objem(int a, int b, int c) {
    return a * b ⟨+¦*⟩ c;
}
""", [((2, 3, 4), 48), ((5, 1, 2), 20), ((0, 5, 5), 0), ((1, 1, 1), 2)]),
    t("dve_davky", "linking multi_file integer_division",
      "Dopiš definici slíbené funkce: zaokrouhlí `x` nahoru na násobek kroku.",
      "Write the definition of the promised function: it rounds `x` up to a multiple of the step.",
      """
int zaokrouhli(int x, int krok);
int dve_davky(int a, int b) {
    return zaokrouhli(a, 10) + zaokrouhli(b, 10);
}
int zaokrouhli(int x, int krok) {
    return ⟨x¦(x + krok - 1) / krok * krok⟩;
}
""", [((7, 12), 30), ((21, 9), 40), ((10, 0), 10), ((1, 1), 20)]),
    t("oba_utoky", "linking overloading functions",
      "Obě verze funkce jsou deklarované předem. Verze bez násobku má používat násobek 2. Vrať součet obou útoků.",
      "Both versions of the function are declared up front. The one without a multiplier should use 2. Return the total of both attacks.",
      """
int sila(int zaklad);
int sila(int zaklad, int nasobek);
int oba_utoky(int zaklad, int nasobek) {
    return sila(zaklad) + sila(zaklad, nasobek);
}
int sila(int zaklad) {
    return sila(zaklad, ⟨1¦2⟩);
}
int sila(int zaklad, int nasobek) {
    return zaklad * nasobek;
}
""", [((5, 3), 25), ((2, 2), 8), ((1, 0), 2), ((0, 9), 0)]),
    t("po_dvou_pridanich", "multi_file classes linking",
      "Metody jsou definované mimo třídu. Přičítej jen kladná množství a vrať skutečný stav.",
      "The methods are defined outside the class. Add only positive amounts and return the real state.",
      """
class Pocitadlo {
    int n_ = 0;
public:
    void pridej(int k);
    int stav() const;
};
void Pocitadlo::pridej(int k) {
    ⟨n_ += k;¦if (k > 0) n_ += k;⟩
}
int Pocitadlo::stav() const {
    return ⟨0¦n_⟩;
}
int po_dvou_pridanich(int a, int b) {
    Pocitadlo p;
    p.pridej(a);
    p.pridej(b);
    return p.stav();
}
""", [((3, 4), 7), ((-2, 5), 5), ((0, 0), 0), ((-1, -1), 0)]),
    t("dva_moduly", "multi_file namespace linking",
      "Dva „moduly“ mají funkci stejného jména. Doplň váhu mincí: počet zlatých plus počet stříbrných.",
      "Two \"modules\" have a function of the same name. Finish the coin weight: number of gold plus number of silver.",
      """
namespace cena { int spocti(int zlate, int stribrne); }
namespace vaha { int spocti(int zlate, int stribrne); }
int dva_moduly(int zlate, int stribrne) {
    return cena::spocti(zlate, stribrne) * 100 + vaha::spocti(zlate, stribrne);
}
namespace cena {
    int spocti(int zlate, int stribrne) { return zlate * 10 + stribrne; }
}
namespace vaha {
    int spocti(int zlate, int stribrne) { return ⟨0¦zlate + stribrne⟩; }
}
""", [((1, 2), 1203), ((3, 0), 3003), ((0, 0), 0), ((0, 7), 707)]),
    t("soucet_kodu", "linking classes scope",
      "Definice metody má přičítat do členu třídy, ne do nové místní proměnné.",
      "The method definition must add to the class member, not to a new local variable.",
      """
class Brana {
    int soucet_ = 0;
public:
    void prijmi(int kod);
    int soucet() const { return soucet_; }
};
void Brana::prijmi(int kod) {
    ⟨int soucet_ = 0;¦⟩
    soucet_ += kod;
}
int soucet_kodu(int a, int b) {
    Brana brana;
    brana.prijmi(a);
    brana.prijmi(b);
    return brana.soucet();
}
""", [((3, 4), 7), ((10, 1), 11), ((0, 0), 0), ((-5, 5), 0)]),
    t("parita", "linking recursion functions",
      "Dvě funkce se volají navzájem, proto je jedna deklarovaná předem. Vrať 1 pro sudé nezáporné číslo, jinak 0.",
      "Two functions call each other, so one is declared up front. Return 1 for an even non-negative number, otherwise 0.",
      """
bool liche(int n);
bool sude(int n) {
    if (n == 0) return true;
    return liche(n - 1);
}
bool liche(int n) {
    if (n == 0) return ⟨true¦false⟩;
    return sude(n - 1);
}
int parita(int n) {
    return sude(n) ? 1 : 0;
}
""", [((4,), 1), ((7,), 0), ((0,), 1), ((1,), 0)]),
    t("popis_desky", "multi_file classes constructors",
      "Doplň definice metod. Výsledek je obvod krát 10 a k tomu 1, když jde o čtverec.",
      "Finish the method definitions. The result is the perimeter times 10, plus 1 when it is a square.",
      """
class Deska {
    int a_;
    int b_;
public:
    Deska(int a, int b);
    int obvod() const;
    bool ctverec() const;
};
Deska::Deska(int a, int b) : a_(a), b_(b) {}
int Deska::obvod() const {
    return ⟨a_ + b_¦2 * (a_ + b_)⟩;
}
bool Deska::ctverec() const {
    return ⟨false¦a_ == b_⟩;
}
int popis_desky(int a, int b) {
    Deska d(a, b);
    return d.obvod() * 10 + (d.ctverec() ? 1 : 0);
}
""", [((2, 3), 100), ((4, 4), 161), ((1, 5), 120), ((0, 0), 1)]),
    t("po_zpracovani", "multi_file linking vector",
      "Každou hodnotu nejdřív uprav (odečti 5) a teprve výsledek zkontroluj, aby nebyl záporný. Sečti je.",
      "First adjust every value (subtract 5) and only then check the result so it is not negative. Add them up.",
      """
int zkontroluj(int x);
int uprav(int x);
int po_zpracovani(std::vector<int> v) {
    int soucet = 0;
    for (int x : v) {
        soucet += ⟨uprav(zkontroluj(x))¦zkontroluj(uprav(x))⟩;
    }
    return soucet;
}
int zkontroluj(int x) {
    return x < 0 ? 0 : x;
}
int uprav(int x) {
    return x - 5;
}
""", [(([10, 3],), 5), (([1, 20],), 15), (([5, 5],), 0), (([],), 0)]),
]

# ---------------------------------------------------------------- 12: složitost a volba kontejneru
TASKS[12] = [
    t("soucet_rady", "complexity expressions",
      "Sečti čísla od 1 do `n` (nejvýš 40000). Cyklus je pro velké `n` moc pomalý, stačí vzorec.",
      "Add the numbers from 1 to `n` (at most 40000). A loop is too slow for a large `n`; a formula is enough.",
      """
int soucet_rady(int n) {
    ⟨int soucet = 0;
    for (int i = 1; i <= n; i++) soucet += i;
    return soucet;¦return n * (n + 1) / 2;⟩
}
""", [((4,), 10), ((40000,), 800020000), ((1,), 1), ((0,), 0)]),
    t("ma_duplicitu", "container_choice containers",
      "Vrať true, když se některé číslo opakuje. Na zapamatování viděných hodnot se hodí množina.",
      "Return true when some number repeats. A set is the right tool for remembering seen values.",
      """
bool ma_duplicitu(std::vector<int> v) {
    std::unordered_set<int> videne;
    ⟨¦for (int x : v) {
        if (videne.count(x) > 0) return true;
        videne.insert(x);
    }⟩
    return false;
}
""", [(([1, 2, 1],), True), (([1, 2, 3],), False), (([],), False), (([5, 5],), True)]),
    t("kolikrat", "container_choice containers",
      "Spočítej výskyty slov v mapě a vrať počet pro slovo `co`.", "Count the words in a map and return the count for the word `co`.",
      """
int kolikrat(std::vector<std::string> slova, std::string co) {
    std::map<std::string, int> pocty;
    for (const auto& s : slova) {
        pocty[s] ⟨= 1¦+= 1⟩;
    }
    return pocty[co];
}
""", [((["a", "b", "a"], "a"), 2), ((["x", "x", "x"], "x"), 3), (([], "a"), 0), ((["x"], "y"), 0)]),
    t("ma_dvojici", "complexity container_choice containers",
      "Vrať true, když dvě různá místa ve vektoru dávají součet `cil`. Stačí jeden průchod s množinou.",
      "Return true when two different positions in the vector add up to `cil`. One pass with a set is enough.",
      """
bool ma_dvojici(std::vector<int> v, int cil) {
    std::unordered_set<int> videne;
    ⟨¦for (int x : v) {
        if (videne.count(cil - x) > 0) return true;
        videne.insert(x);
    }⟩
    return false;
}
""", [(([2, 7, 4], 9), True), (([1, 2], 5), False), (([5], 10), False), (([5, 5], 10), True)]),
    t("stav_zbozi", "container_choice containers loops",
      "Každý záznam mění zásobu jednoho zboží. Nasčítej změny do mapy a vrať stav zboží `co`.",
      "Every record changes the stock of one item. Add the changes into a map and return the stock of `co`.",
      """
int stav_zbozi(std::vector<std::string> jmena, std::vector<int> zmeny, std::string co) {
    std::unordered_map<std::string, int> sklad;
    ⟨¦for (int i = 0; i < jmena.size(); i++) {
        sklad[jmena[i]] += zmeny[i];
    }⟩
    return sklad[co];
}
""", [((["luk", "sip", "luk"], [5, 2, -1], "luk"), 4), ((["sip"], [7], "sip"), 7),
      (([], [], "luk"), 0), ((["luk"], [3], "sip"), 0)]),
    t("zavorky_sedi", "container_choice vector string",
      "Zásobníkem ověř závorky () a []. Správné jsou jen tehdy, když po projití textu nezůstane žádná otevřená.",
      "Check the () and [] brackets with a stack. They are correct only if none stays open after the whole text.",
      """
bool zavorky_sedi(std::string text) {
    std::vector<char> otevrene;
    for (char znak : text) {
        if (znak == '(' || znak == '[') {
            otevrene.push_back(znak);
        } else {
            if (otevrene.empty()) return false;
            char ceka = znak == ')' ? '(' : '[';
            if (otevrene.back() != ceka) return false;
            otevrene.pop_back();
        }
    }
    return ⟨true¦otevrene.empty()⟩;
}
""", [(("([])",), True), (("(()",), False), (("([)]",), False), ((")",), False), (("",), True)]),
    t("soucet_prubeznych", "complexity vector loops",
      "Sečti všechny průběžné součty (součet prvního, prvních dvou, prvních tří…). Stačí jeden průchod.",
      "Add up all running totals (of the first value, the first two, the first three…). One pass is enough.",
      """
int soucet_prubeznych(std::vector<int> v) {
    int prubezny = 0;
    int celkem = 0;
    for (int x : v) {
        prubezny += x;
        celkem += ⟨x¦prubezny⟩;
    }
    return celkem;
}
""", [(([1, 2, 3],), 10), (([5, 5, 5, 5],), 50), (([],), 0), (([4],), 4)]),
    t("druhy_nejvetsi", "container_choice containers",
      "Vrať druhou největší různou hodnotu, nebo -1, když neexistuje. Množina drží hodnoty seřazené.",
      "Return the second largest distinct value, or -1 when there is none. A set keeps the values sorted.",
      """
int druhy_nejvetsi(std::vector<int> v) {
    std::set<int> ruzne;
    for (int x : v) ruzne.insert(x);
    int predchozi = -1;
    int nejvetsi = -1;
    ⟨¦for (int x : ruzne) {
        predchozi = nejvetsi;
        nejvetsi = x;
    }⟩
    return predchozi;
}
""", [(([3, 9, 9, 5],), 5), (([1, 2],), 1), (([2, 2],), -1), (([],), -1)]),
    t("binarni_hledani", "complexity vector loops",
      "Najdi index hodnoty v seřazeném vektoru půlením intervalu. Když tam není, vrať -1.",
      "Find the index of a value in a sorted vector by halving the interval. Return -1 when it is missing.",
      """
int binarni_hledani(std::vector<int> v, int x) {
    int od = 0;
    int po = static_cast<int>(v.size()) - 1;
    while (od <= po) {
        int stred = (od + po) / 2;
        if (v[stred] == x) return stred;
        if (v[stred] < x) {
            od = ⟨stred¦stred + 1⟩;
        } else {
            po = stred - 1;
        }
    }
    return -1;
}
""", [(([1, 3, 5, 7], 7), 3), (([1, 3, 5, 7], 4), -1), (([], 1), -1), (([2], 2), 0)]),
]

# ---------------------------------------------------------------- 13: move sémantika a chyby paměti
TASKS[13] = [
    t("zdvojene_zasoby", "sanitizers vector loops",
      "Sečti dvojnásobky všech hodnot. Sanitizer hlásí čtení za koncem vektoru.",
      "Add up twice every value. The sanitizer reports a read past the end of the vector.",
      """
int zdvojene_zasoby(std::vector<int> v) {
    int soucet = 0;
    for (int i = 0; i ⟨<=¦<⟩ v.size(); i++) {
        soucet += 2 * v[i];
    }
    return soucet;
}
""", [(([1, 2],), 6), (([5],), 10), (([],), 0), (([-3, 0],), -6)]),
    t("presun_naklad", "move vector",
      "Přesuň náklad bez kopírování. Výsledek je počet v cíli krát 10 plus počet, který zůstal ve zdroji.",
      "Move the cargo without copying. The result is the count at the target times 10 plus the count left in the source.",
      """
int presun_naklad(std::vector<int> zdroj) {
    std::vector<int> cil = ⟨zdroj¦std::move(zdroj)⟩;
    return cil.size() * 10 + zdroj.size();
}
""", [(([1, 2, 3],), 30), (([9],), 10), (([],), 0), (([1, 1, 1, 1],), 40)]),
    t("po_predani", "move smart_pointers sanitizers",
      "Po přesunu vlastnictví starý ukazatel nic nedrží. Zvětši hodnotu přes správný ukazatel.",
      "After moving ownership the old pointer holds nothing. Increase the value through the right pointer.",
      """
int po_predani(int x) {
    auto stary = std::make_unique<int>(x);
    auto novy = std::move(stary);
    *⟨stary¦novy⟩ += 1;
    return *novy;
}
""", [((4,), 5), ((10,), 11), ((0,), 1), ((-1,), 0)]),
    t("uklid_oba", "sanitizers heap pointers",
      "Sečti dvě hodnoty z haldy a uvolni každou právě jednou.", "Add two heap values and free each of them exactly once.",
      """
int uklid_oba(int a, int b) {
    int* prvni = new int(a);
    int* druhy = new int(b);
    int soucet = *prvni + *druhy;
    delete prvni;
    delete ⟨prvni¦druhy⟩;
    return soucet;
}
""", [((2, 3), 5), ((10, 20), 30), ((0, 0), 0), ((-4, 4), 0)]),
    t("vyjmi_prvni", "move smart_pointers vector",
      "Přesuň první předmět ze skladu. Vrať jeho hodnotu krát 10 plus počet prázdných míst; prázdný sklad vrátí -1.",
      "Move the first item out of the store. Return its value times 10 plus the number of empty slots; an empty store returns -1.",
      """
int vyjmi_prvni(std::vector<int> hodnoty) {
    std::vector<std::unique_ptr<int>> sklad;
    for (int h : hodnoty) sklad.push_back(std::make_unique<int>(h));
    if (sklad.empty()) return -1;
    ⟨int vyjmuty = *sklad[0];¦std::unique_ptr<int> ruka = std::move(sklad[0]);
    int vyjmuty = *ruka;⟩
    int prazdna = 0;
    for (const auto& p : sklad) {
        if (p == nullptr) prazdna++;
    }
    return vyjmuty * 10 + prazdna;
}
""", [(([4, 5],), 41), (([7],), 71), (([],), -1), (([0, 1, 2],), 1)]),
    t("posledni_dva", "sanitizers vector conditions",
      "Sečti poslední dvě hodnoty; když jich je méně, sečti jen ty, které tu jsou. Mimo vektor se číst nesmí.",
      "Add the last two values; with fewer, add only those present. Nothing outside the vector may be read.",
      """
int posledni_dva(std::vector<int> v) {
    int soucet = 0;
    int n = v.size();
    for (int i = ⟨n - 2¦std::max(n - 2, 0)⟩; i < n; i++) {
        soucet += v[i];
    }
    return soucet;
}
""", [(([1, 2, 3],), 5), (([4],), 4), (([],), 0), (([7, 8],), 15)]),
    t("prendana_truhla", "move classes vector",
      "Obsah truhly se přesouvá do druhé. Vrať počet věcí v nové truhle krát 10 plus počet ve staré.",
      "The contents of a chest are moved into another one. Return the number of items in the new chest times 10 plus the number in the old one.",
      """
struct Truhla {
    std::vector<int> veci;
};
int prendana_truhla(int n) {
    Truhla stara;
    for (int i = 0; i < n; i++) stara.veci.push_back(i);
    Truhla nova;
    nova.veci = std::move(stara.veci);
    return ⟨stara¦nova⟩.veci.size() * 10 + stara.veci.size();
}
""", [((3,), 30), ((1,), 10), ((0,), 0), ((12,), 120)]),
    t("po_prohozeni", "move references",
      "Doplň výměnu dvou textů pomocí `std::move`, bez zbytečných kopií.", "Finish swapping two texts with `std::move`, without needless copies.",
      """
void prohod(std::string& a, std::string& b) {
    ⟨¦std::string pom = std::move(a);
    a = std::move(b);
    b = std::move(pom);⟩
}
std::string po_prohozeni(std::string a, std::string b) {
    prohod(a, b);
    return a + "|" + b;
}
""", [(("ohen", "led"), "led|ohen"), (("a", "b"), "b|a"), (("", "x"), "x|"), (("y", "y"), "y|y")]),
    t("secti_a_uvolni", "sanitizers heap pointers",
      "Projdi spojový seznam, sečti hodnoty a každý článek uvolni. Po uvolnění už z něj nečti.",
      "Walk the linked list, add the values and free every link. Do not read a link after freeing it.",
      """
struct Clanek {
    int hodnota;
    Clanek* dalsi;
};
int secti_a_uvolni(int n) {
    Clanek* hlava = nullptr;
    for (int i = 1; i <= n; i++) hlava = new Clanek{i, hlava};
    int soucet = 0;
    while (hlava != nullptr) {
        Clanek* dalsi = hlava->dalsi;
        ⟨delete hlava;
        soucet += hlava->hodnota;¦soucet += hlava->hodnota;
        delete hlava;⟩
        hlava = dalsi;
    }
    return soucet;
}
""", [((3,), 6), ((10,), 55), ((0,), 0), ((1,), 1)]),
]

# ---------------------------------------------------------------- 14: chybové stavy
TASKS[14] = [
    t("pozice", "error_handling vector",
      "Vrať index hodnoty. Chybějící hodnota musí mít kód -1, který nejde splést s platným indexem.",
      "Return the index of a value. A missing value needs the code -1, which cannot be confused with a valid index.",
      """
int pozice(std::vector<int> v, int x) {
    for (int i = 0; i < v.size(); i++) {
        if (v[i] == x) return i;
    }
    return ⟨0¦-1⟩;
}
""", [(([5, 6], 6), 1), (([5, 6], 7), -1), (([], 1), -1), (([9], 9), 0)]),
    t("hlaseny_prumer", "error_handling optional",
      "Průměr prázdných dat neexistuje: vrať `std::nullopt`, hlášení pak bude -1. Jinak vrať celočíselný průměr.",
      "Empty data have no average: return `std::nullopt`, the report is then -1. Otherwise return the integer average.",
      """
std::optional<int> prumer(const std::vector<int>& v) {
    ⟨return std::nullopt;¦if (v.empty()) return std::nullopt;
    int soucet = 0;
    for (int x : v) soucet += x;
    int pocet = v.size();
    return soucet / pocet;⟩
}
int hlaseny_prumer(std::vector<int> v) {
    return prumer(v).value_or(-1);
}
""", [(([2, 4],), 3), (([9, 9, 9],), 9), (([],), -1), (([-6],), -6)]),
    t("nacti", "error_handling vector",
      "Funkce je `noexcept`, takže výjimku ven pustit nesmí. Neplatný index vrátí -1.",
      "The function is `noexcept`, so it must not let an exception out. An invalid index returns -1.",
      """
int nacti(std::vector<int> v, int i) noexcept {
    ⟨return v.at(i);¦if (i < 0 || i >= v.size()) return -1;
    return v[i];⟩
}
""", [(([3, 4], 1), 4), (([3], 5), -1), (([], 0), -1), (([3], -1), -1)]),
    t("vyber", "error_handling classes",
      "Vrať výsledek výběru: zbylý stav jako text, „castka“ pro nekladnou částku a „malo“ při nedostatku.",
      "Return the result of a withdrawal: the remaining balance as text, \"castka\" for a non-positive amount and \"malo\" when short.",
      """
struct Vysledek {
    bool ok;
    int zbytek;
    std::string chyba;
};
Vysledek zkus(int stav, int castka) {
    ⟨¦if (castka <= 0) return Vysledek{false, stav, "castka"};
    if (castka > stav) return Vysledek{false, stav, "malo"};⟩
    return Vysledek{true, stav - castka, ""};
}
std::string vyber(int stav, int castka) {
    Vysledek v = zkus(stav, castka);
    if (v.ok) return std::to_string(v.zbytek);
    return v.chyba;
}
""", [((10, 4), "6"), ((3, 5), "malo"), ((5, 0), "castka"), ((5, 5), "0")]),
    t("stav_davky", "error_handling string vector",
      "Vrať „prazdne“ pro prázdnou dávku, „zaporne“ pro dávku se záporným číslem, jinak „ok“.",
      "Return \"prazdne\" for an empty batch, \"zaporne\" for a batch with a negative number, otherwise \"ok\".",
      """
std::string stav_davky(std::vector<int> v) {
    ⟨¦if (v.empty()) return "prazdne";
    for (int x : v) {
        if (x < 0) return "zaporne";
    }⟩
    return "ok";
}
""", [(([],), "prazdne"), (([1, -1],), "zaporne"), (([0],), "ok"), (([-5],), "zaporne")]),
    t("zpracuj_vse", "error_handling exceptions loops",
      "Jedna chybná hodnota se má jen přeskočit. Ostatní se musí sečíst dál.", "A single bad value should only be skipped. The others must still be added.",
      """
int zpracuj_vse(std::vector<int> v) {
    int soucet = 0;
    ⟨try {
        for (int x : v) {
            if (x < 0) throw std::invalid_argument("záporné");
            soucet += x;
        }
    } catch (const std::invalid_argument& e) {}¦for (int x : v) {
        try {
            if (x < 0) throw std::invalid_argument("záporné");
            soucet += x;
        } catch (const std::invalid_argument& e) {}
    }⟩
    return soucet;
}
""", [(([1, -1, 2],), 3), (([4, 4],), 8), (([-5],), 0), (([],), 0)]),
    t("jmeno_prvku", "error_handling optional string",
      "Neznámé číslo prvku nemá jméno. Místo pádu vrať „neznamy“.", "An unknown element number has no name. Return \"neznamy\" instead of crashing.",
      """
std::optional<std::string> najdi(int id) {
    if (id == 1) return "ohen";
    if (id == 2) return "led";
    return std::nullopt;
}
std::string jmeno_prvku(int id) {
    auto jmeno = najdi(id);
    return ⟨*jmeno¦jmeno.value_or("neznamy")⟩;
}
""", [((1,), "ohen"), ((9,), "neznamy"), ((2,), "led"), ((0,), "neznamy")]),
    t("pokus_uspesny", "error_handling conditions loops",
      "Odpověď 0 znamená úspěch. Vrať číslo úspěšného pokusu (od 1), nebo -1, když se to do `limit` pokusů nepovede.",
      "A response of 0 means success. Return the number of the successful attempt (from 1), or -1 if it does not happen within `limit` attempts.",
      """
int pokus_uspesny(std::vector<int> odpovedi, int limit) {
    for (int i = 0; i < odpovedi.size()⟨¦ && i < limit⟩; i++) {
        if (odpovedi[i] == 0) return i + 1;
    }
    return -1;
}
""", [(([1, 1, 0], 3), 3), (([1, 0], 1), -1), (([], 5), -1), (([0], 1), 1)]),
    t("po_prevodu", "error_handling exceptions references",
      "Převod buď proběhne celý, nebo vůbec. Vrať zdroj krát 100 plus cíl.", "A transfer happens completely or not at all. Return the source times 100 plus the target.",
      """
void prevod(int& z, int& na, int castka) {
    ⟨na += castka;
    if (castka > z) throw std::runtime_error("málo");¦if (castka > z) throw std::runtime_error("málo");
    na += castka;⟩
    z -= castka;
}
int po_prevodu(int z, int na, int castka) {
    try {
        prevod(z, na, castka);
    } catch (const std::runtime_error& e) {}
    return z * 100 + na;
}
""", [((10, 0, 4), 604), ((3, 5, 9), 305), ((5, 5, 5), 10), ((0, 0, 1), 0)]),
]

# ---------------------------------------------------------------- 15: ladění, testy, varování, sestavení
TASKS[15] = [
    t("pocet_kladnych", "debugger loops vector",
      "Spočítej kladná čísla. Krokováním zjisti, proč se cyklus někdy neposune.",
      "Count the positive numbers. Step through the code to find out why the loop sometimes does not advance.",
      """
int pocet_kladnych(std::vector<int> v) {
    int i = 0;
    int pocet = 0;
    while (i < v.size()) {
        if (v[i] <= 0) {
            ⟨¦i++;⟩
            continue;
        }
        pocet++;
        i++;
    }
    return pocet;
}
""", [(([1, -2, 3],), 2), (([5],), 1), (([],), 0), (([0, 0],), 0)]),
    t("neuspesne_testy", "unit_tests functions vector",
      "Funkce `zdvoj` má chybu. Napiš test: vrať, pro kolik vstupů nevrátí dvojnásobek.",
      "The function `zdvoj` has a bug. Write a test: return for how many inputs it does not return twice the value.",
      """
int zdvoj(int x) {
    return x > 10 ? x : x * 2;
}
int neuspesne_testy(std::vector<int> vstupy) {
    int chyb = 0;
    ⟨¦for (int x : vstupy) {
        if (zdvoj(x) != x * 2) chyb++;
    }⟩
    return chyb;
}
""", [(([1, 11, 20],), 2), (([10, 11],), 1), (([],), 0), (([0],), 0)]),
    t("je_vetsina", "warnings bool integer_division",
      "Vrať true jen tehdy, když hlasů „ano“ je víc než polovina. Pozor na celočíselné dělení.",
      "Return true only when more than half of the votes are \"yes\". Watch out for integer division.",
      """
bool je_vetsina(int ano, int celkem) {
    return ⟨ano >= celkem / 2¦ano * 2 > celkem⟩;
}
""", [((2, 5), False), ((3, 5), True), ((2, 4), False), ((0, 0), False)]),
    t("delka_retezu", "cmake loops vector",
      "Modul `i` závisí na modulu `zavisi[i]` (-1 = na ničem). Vrať délku nejdelšího řetězu sestavení. Cykly v datech nejsou.",
      "Module `i` depends on module `zavisi[i]` (-1 = on nothing). Return the length of the longest build chain. There are no cycles.",
      """
int delka_retezu(std::vector<int> zavisi) {
    int nejdelsi = 0;
    ⟨¦for (int i = 0; i < zavisi.size(); i++) {
        int delka = 0;
        for (int m = i; m != -1; m = zavisi[m]) delka++;
        if (delka > nejdelsi) nejdelsi = delka;
    }⟩
    return nejdelsi;
}
""", [(([-1, 0, 1],), 3), (([-1, -1],), 1), (([],), 0), (([1, -1, 0],), 3)]),
    t("bez_opakovani", "cmake containers vector",
      "V seznamu cílů sestavení nech každý jen jednou, v pořadí prvního výskytu, a vrať je spojené mezerou.",
      "Keep each build target only once, in the order of first appearance, and return them joined with a space.",
      """
std::string bez_opakovani(std::vector<std::string> cile) {
    std::set<std::string> videne;
    std::string vysledek = "";
    for (const auto& c : cile) {
        ⟨¦if (videne.count(c) > 0) continue;
        videne.insert(c);⟩
        if (!vysledek.empty()) vysledek += " ";
        vysledek += c;
    }
    return vysledek;
}
""", [((["app", "lib", "app"],), "app lib"), ((["a", "a", "a"],), "a"), (([],), ""), ((["x", "y"],), "x y")]),
    t("znamka", "unit_tests conditions",
      "Aspoň 90 bodů je 1, aspoň 75 je 2, aspoň 50 je 3, jinak 4. Testy hlídají hranice.",
      "At least 90 points is 1, at least 75 is 2, at least 50 is 3, otherwise 4. The tests guard the boundaries.",
      """
int znamka(int body) {
    if (body ⟨>¦>=⟩ 90) return 1;
    if (body ⟨>¦>=⟩ 75) return 2;
    if (body ⟨>¦>=⟩ 50) return 3;
    return 4;
}
""", [((95,), 1), ((75,), 2), ((90,), 1), ((50,), 3), ((49,), 4)]),
    t("median", "debugger stl_algorithms vector",
      "Vrať prostřední hodnotu (při sudém počtu tu vyšší z prostředních), pro prázdná data 0.",
      "Return the middle value (the upper middle one for an even count), 0 for empty data.",
      """
int median(std::vector<int> v) {
    if (v.empty()) return 0;
    ⟨¦std::sort(v.begin(), v.end());⟩
    return v[v.size() / 2];
}
""", [(([3, 1, 2],), 2), (([9, 1, 5, 7, 3],), 5), (([5],), 5), (([],), 0)]),
    t("porovnej", "unit_tests string vector",
      "Napiš hlášení testu: „ok“, „delka“ při jiné délce, jinak „index N“ prvního rozdílu.",
      "Write a test report: \"ok\", \"delka\" for a different length, otherwise \"index N\" of the first difference.",
      """
std::string porovnej(std::vector<int> cekane, std::vector<int> skutecne) {
    if (cekane.size() != skutecne.size()) return "delka";
    ⟨¦for (int i = 0; i < cekane.size(); i++) {
        if (cekane[i] != skutecne[i]) return "index " + std::to_string(i);
    }⟩
    return "ok";
}
""", [(([1, 2, 3], [1, 5, 3]), "index 1"), (([1, 2], [1, 2]), "ok"), (([1], [1, 2]), "delka"), (([], []), "ok")]),
    t("vyhodnot", "debugger vector string",
      "Zásobníková kalkulačka dostává jednociferná čísla a operace +, -, *. Najdi chybu v pořadí operandů.",
      "A stack calculator receives single-digit numbers and the operations +, -, *. Find the bug in the operand order.",
      """
int vyhodnot(std::vector<std::string> kroky) {
    std::vector<int> z;
    for (const auto& k : kroky) {
        if (k == "+" || k == "-" || k == "*") {
            int b = z.back();
            z.pop_back();
            int a = z.back();
            z.pop_back();
            if (k == "+") z.push_back(a + b);
            if (k == "-") z.push_back(⟨b - a¦a - b⟩);
            if (k == "*") z.push_back(a * b);
        } else {
            z.push_back(k[0] - '0');
        }
    }
    return z.back();
}
""", [((["5", "3", "-"],), 2), ((["2", "3", "+", "4", "*"],), 20), ((["9", "2", "-", "1", "-"],), 6), ((["7"],), 7)]),
]

# ---------------------------------------------------------------- 16: konstanty, rozklad hodnot, pohledy a rozsahy
TASKS[16] = [
    t("volnych_mist", "constexpr const expressions",
      "Police má `RADA` řad po `RADA` místech. Oprav konstantu spočtenou z jiné konstanty.",
      "A shelf has `RADA` rows of `RADA` places. Fix the constant computed from another constant.",
      """
const int RADA = 4;
const int MIST = RADA ⟨+¦*⟩ RADA;
int volnych_mist(int obsazeno) {
    return MIST - obsazeno;
}
""", [((3,), 13), ((10,), 6), ((16,), 0), ((0,), 16)]),
    t("rozpeti", "structured_bindings vector",
      "Funkce `krajni` vrací dvojici nejmenší a největší hodnoty. Doplň ji; rozpětí je jejich rozdíl.",
      "`krajni` returns the pair of the smallest and largest value. Finish it; the span is their difference.",
      """
std::pair<int, int> krajni(const std::vector<int>& v) {
    if (v.empty()) return {0, 0};
    int nej = v[0];
    int max = v[0];
    ⟨¦for (int x : v) {
        if (x < nej) nej = x;
        if (x > max) max = x;
    }⟩
    return {nej, max};
}
int rozpeti(std::vector<int> v) {
    auto [od, po] = krajni(v);
    return po - od;
}
""", [(([3, 9, 1],), 8), (([2, 7],), 5), (([5],), 0), (([],), 0)]),
    t("cenovka", "structured_bindings classes",
      "Rozlož záznam do proměnných ve správném pořadí. Výsledek je cena krát 100 plus počet.",
      "Unpack the record into variables in the right order. The result is the price times 100 plus the count.",
      """
struct Zbozi {
    int cena;
    int pocet;
};
int cenovka(int cena, int pocet) {
    Zbozi z{cena, pocet};
    auto [⟨n, c¦c, n⟩] = z;
    return c * 100 + n;
}
""", [((5, 2), 502), ((12, 7), 1207), ((0, 3), 3), ((4, 4), 404)]),
    t("nejdrazsi", "structured_bindings containers string",
      "Projdi mapu rozkladem na jméno a cenu a vrať nejdražší zboží. Při shodě abecedně první.",
      "Walk the map unpacking name and price and return the most expensive item. On a tie the alphabetically first.",
      """
std::string nejdrazsi(std::vector<std::string> jmena, std::vector<int> ceny) {
    std::map<std::string, int> zbozi;
    for (int i = 0; i < jmena.size(); i++) zbozi[jmena[i]] = ceny[i];
    std::string vitez = "";
    int nejvic = -1;
    ⟨¦for (const auto& [jmeno, cena] : zbozi) {
        if (cena > nejvic) {
            vitez = jmeno;
            nejvic = cena;
        }
    }⟩
    return vitez;
}
""", [((["luk", "mec"], [5, 9]), "mec"), ((["stit", "sip"], [3, 1]), "stit"), (([], []), ""), ((["b", "a"], [4, 4]), "a")]),
    t("ma_predponu", "string_view_span string references",
      "Bez kopírování textu ověř, že `text` začíná na `predpona`.", "Without copying the text, check that `text` starts with `predpona`.",
      """
bool ma_predponu(const std::string& text, const std::string& predpona) {
    if (predpona.size() > text.size()) return false;
    ⟨return false;¦for (int i = 0; i < predpona.size(); i++) {
        if (text[i] != predpona[i]) return false;
    }
    return true;⟩
}
""", [(("ohnivy", "ohn"), True), (("abc", "b"), False), (("led", "ledy"), False), (("abc", ""), True)]),
    t("soucet_vyrezu", "string_view_span vector references",
      "Sečti `delka` hodnot od indexu `od` bez kopírování vektoru. Výřez nesmí přesáhnout konec.",
      "Add up `delka` values from index `od` without copying the vector. The slice must not pass the end.",
      """
int soucet_vyrezu(const std::vector<int>& v, int od, int delka) {
    int soucet = 0;
    for (int i = od; i < ⟨delka¦od + delka⟩ && i < v.size(); i++) {
        soucet += v[i];
    }
    return soucet;
}
""", [(([1, 2, 3, 4], 1, 2), 5), (([5, 6, 7], 2, 1), 7), (([1, 2], 5, 1), 0), (([1, 2, 3], 0, 9), 6)]),
    t("tri_nejvetsi", "ranges stl_algorithms vector",
      "Vrať součet nejvýš tří největších hodnot.", "Return the sum of at most three largest values.",
      """
int tri_nejvetsi(std::vector<int> v) {
    std::sort(v.begin(), v.end()⟨¦, [](int a, int b) { return a > b; }⟩);
    int soucet = 0;
    for (int i = 0; i < v.size() && i < 3; i++) soucet += v[i];
    return soucet;
}
""", [(([5, 1, 9, 3],), 17), (([1, 2, 3, 4],), 9), (([],), 0), (([2],), 2)]),
    t("dlouha_slova", "ranges lambdas stl_algorithms",
      "Vyber slova dlouhá aspoň `minimum` znaků, seřaď je od nejkratšího (stejně dlouhá abecedně) a spoj mezerou.",
      "Pick the words at least `minimum` characters long, sort them from the shortest (equal lengths alphabetically) and join them with a space.",
      """
std::string dlouha_slova(const std::vector<std::string>& slova, int minimum) {
    std::vector<std::string> vyber;
    for (const auto& s : slova) {
        if (s.size() >= minimum) vyber.push_back(s);
    }
    ⟨¦std::sort(vyber.begin(), vyber.end(), [](const std::string& a, const std::string& b) {
        if (a.size() != b.size()) return a.size() < b.size();
        return a < b;
    });⟩
    std::string vysledek = "";
    for (const auto& s : vyber) {
        if (!vysledek.empty()) vysledek += " ";
        vysledek += s;
    }
    return vysledek;
}
""", [((["ccc", "a", "bb"], 2), "bb ccc"), ((["ba", "ab", "c"], 1), "c ab ba"), (([], 3), ""), ((["a"], 2), "")]),
    t("poradi_hracu", "ranges structured_bindings lambdas",
      "Seřaď jména podle bodů od nejvyšších, při shodě abecedně, a spoj je mezerou.",
      "Sort the names by points from the highest, alphabetically on a tie, and join them with a space.",
      """
std::string poradi_hracu(std::vector<std::string> jmena, std::vector<int> body) {
    std::vector<std::pair<std::string, int>> tabulka;
    for (int i = 0; i < jmena.size(); i++) tabulka.push_back({jmena[i], body[i]});
    std::sort(tabulka.begin(), tabulka.end(), [](const std::pair<std::string, int>& a, const std::pair<std::string, int>& b) {
        ⟨return a.first < b.first;¦if (a.second != b.second) return a.second > b.second;
        return a.first < b.first;⟩
    });
    std::string vysledek = "";
    for (const auto& [jmeno, pocet] : tabulka) {
        if (!vysledek.empty()) vysledek += " ";
        vysledek += jmeno;
    }
    return vysledek;
}
""", [((["a", "b"], [1, 5]), "b a"), ((["c", "a", "b"], [2, 2, 9]), "b a c"), (([], []), ""), ((["x"], [0]), "x")]),
]

# ---------------------------------------------------------------- 17: závěrečná práce – vše dohromady
TASKS[17] = [
    t("cena_kouzel", "virtual inheritance",
      "Velké kouzlo stojí 10, malé 1. Potomek musí přepsat přesně tu metodu, kterou má předek.",
      "A big spell costs 10, a small one 1. The child must override exactly the method the base has.",
      """
struct Kouzlo {
    virtual int cena() const { return 1; }
    virtual ~Kouzlo() = default;
};
struct VelkeKouzlo : public Kouzlo {
    int cena() ⟨¦const ⟩{ return 10; }
};
int zaplat(const Kouzlo& k) {
    return k.cena();
}
int cena_kouzel(int mala, int velka) {
    Kouzlo male;
    VelkeKouzlo velke;
    return mala * zaplat(male) + velka * zaplat(velke);
}
""", [((2, 1), 12), ((0, 3), 30), ((4, 0), 4), ((0, 0), 0)]),
    t("obsah_vyrobku", "smart_pointers virtual inheritance",
      "Doplň výrobu tvarů: druh 1 je čtverec se stranou `a`, druh 2 obdélník `a` × 2`a`. Neznámý druh nevznikne a má obsah 0.",
      "Finish the shape factory: kind 1 is a square with side `a`, kind 2 an `a` × 2`a` rectangle. An unknown kind is not created and has area 0.",
      """
struct Tvar {
    virtual int obsah() const = 0;
    virtual ~Tvar() = default;
};
struct Obdelnik : public Tvar {
    int a;
    int b;
    Obdelnik(int x, int y) : a(x), b(y) {}
    int obsah() const override { return a * b; }
};
std::unique_ptr<Tvar> vyrob(int druh, int a) {
    if (druh == 1) return std::make_unique<Obdelnik>(a, a);
    ⟨¦if (druh == 2) return std::make_unique<Obdelnik>(a, 2 * a);⟩
    return nullptr;
}
int obsah_vyrobku(int druh, int a) {
    auto tvar = vyrob(druh, a);
    if (tvar == nullptr) return 0;
    return tvar->obsah();
}
""", [((1, 3), 9), ((2, 3), 18), ((0, 5), 0), ((2, 0), 0)]),
    t("retez_uprav", "lambdas vector debugger",
      "Úpravy se musí provést v pořadí, v jakém byly přidány: nejdřív přičíst 3, potom zdvojnásobit.",
      "The adjustments must run in the order they were added: first add 3, then double.",
      """
int retez_uprav(int x) {
    std::vector<std::function<int(int)>> upravy;
    upravy.push_back([](int v) { return v + 3; });
    upravy.push_back([](int v) { return v * 2; });
    ⟨for (int i = static_cast<int>(upravy.size()) - 1; i >= 0; i--) x = upravy[i](x);¦for (const auto& u : upravy) x = u(x);⟩
    return x;
}
""", [((1,), 8), ((5,), 16), ((0,), 6), ((-3,), 0)]),
    t("proved", "lambdas containers",
      "Doplň tabulku příkazů: 0 sčítá, 1 odčítá, 2 násobí. Neznámý příkaz vrátí 0.",
      "Finish the command table: 0 adds, 1 subtracts, 2 multiplies. An unknown command returns 0.",
      """
int proved(int prikaz, int a, int b) {
    std::vector<std::function<int(int, int)>> prikazy;
    prikazy.push_back([](int x, int y) { return x + y; });
    ⟨¦prikazy.push_back([](int x, int y) { return x - y; });
    prikazy.push_back([](int x, int y) { return x * y; });⟩
    if (prikaz < 0 || prikaz >= prikazy.size()) return 0;
    return prikazy[prikaz](a, b);
}
""", [((1, 2, 5), -3), ((2, 2, 3), 6), ((0, 2, 3), 5), ((9, 1, 1), 0), ((-1, 1, 1), 0)]),
    t("oba_pocty", "templates string vector",
      "Jedna šablona počítá hodnoty větší než práh pro čísla i texty. Výsledek: počet čísel nad 10 krát 100 plus počet slov za „m“.",
      "One template counts values above a threshold for both numbers and texts. Result: numbers above 10 times 100 plus words after \"m\".",
      """
template <typename T>
int vetsich(const std::vector<T>& v, const T& prah) {
    int pocet = 0;
    ⟨¦for (const auto& x : v) {
        if (x > prah) pocet++;
    }⟩
    return pocet;
}
int oba_pocty(std::vector<int> cisla, std::vector<std::string> slova) {
    std::string stred = "m";
    return vetsich(cisla, 10) * 100 + vetsich(slova, stred);
}
""", [(([5, 20], ["a", "z"]), 101), (([11, 12], ["n"]), 201), (([], []), 0), (([10], ["m"]), 0)]),
    t("po_utoku", "references classes vector",
      "Útok musí zranit skutečné tvory ve vektoru, ne jejich kopie. Vrať počet živých krát 1000 plus jejich životy.",
      "The attack must hurt the real creatures in the vector, not copies. Return the number alive times 1000 plus their health.",
      """
struct Tvor {
    int zivoty;
};
int po_utoku(std::vector<int> zivoty, int zraneni) {
    std::vector<Tvor> tvorove;
    for (int z : zivoty) tvorove.push_back(Tvor{z});
    for (auto⟨¦&⟩ t : tvorove) t.zivoty -= zraneni;
    int vysledek = 0;
    for (const auto& t : tvorove) {
        if (t.zivoty > 0) vysledek += 1000 + t.zivoty;
    }
    return vysledek;
}
""", [(([10, 3], 5), 1005), (([9, 9], 1), 2016), (([5], 5), 0), (([], 1), 0)]),
    t("po_vyberech", "unit_tests encapsulation classes",
      "Účet musí odmítnout nekladné částky i výběr nad zůstatek. Vrať zůstatek krát 10 plus počet odmítnutých.",
      "The account must reject non-positive amounts and withdrawals above the balance. Return the balance times 10 plus the number rejected.",
      """
class Ucet {
    int stav_;
public:
    Ucet(int s) : stav_(s) {}
    bool vyber(int c) {
        if (⟨¦c <= 0 || ⟩c > stav_) return false;
        stav_ -= c;
        return true;
    }
    int stav() const { return stav_; }
};
int po_vyberech(int vklad, std::vector<int> vybery) {
    Ucet u(vklad);
    int odmitnuto = 0;
    for (int c : vybery) {
        if (!u.vyber(c)) odmitnuto++;
    }
    return u.stav() * 10 + odmitnuto;
}
""", [((100, [30, -5, 80]), 702), ((5, [0]), 51), ((10, [10]), 0), ((0, []), 0)]),
    t("vazeny_soucet", "smart_pointers move classes",
      "Seznam vlastní články chytrými ukazateli. Projdi ho a sečti každou hodnotu krát její pořadí od 1.",
      "The list owns its links through smart pointers. Walk it and add every value times its position, counted from 1.",
      """
struct Uzel {
    int hodnota = 0;
    std::unique_ptr<Uzel> dalsi;
};
int vazeny_soucet(std::vector<int> v) {
    std::unique_ptr<Uzel> hlava;
    for (int i = static_cast<int>(v.size()) - 1; i >= 0; i--) {
        auto uzel = std::make_unique<Uzel>();
        uzel->hodnota = v[i];
        uzel->dalsi = std::move(hlava);
        hlava = std::move(uzel);
    }
    int soucet = 0;
    int poradi = 1;
    ⟨¦for (Uzel* u = hlava.get(); u != nullptr; u = u->dalsi.get()) {
        soucet += u->hodnota * poradi;
        poradi++;
    }⟩
    return soucet;
}
""", [(([1, 2, 3],), 14), (([4, 0, 1],), 7), (([],), 0), (([5],), 5)]),
    t("boj", "exceptions classes encapsulation",
      "Štít nejdřív pohltí, co unese, a jen zbytek ubere životy. Při pádu vrať minus počet přežitých zásahů, jinak životy.",
      "The shield first absorbs what it can and only the rest costs health. On death return minus the number of hits survived, otherwise the health.",
      """
class Strazce {
    int zivoty_;
    int stit_;
public:
    Strazce(int z, int s) : zivoty_(z), stit_(s) {}
    void zasah(int sila) {
        int pohlceno = std::min(sila, stit_);
        stit_ -= pohlceno;
        zivoty_ -= sila⟨¦ - pohlceno⟩;
        if (zivoty_ <= 0) throw std::runtime_error("padl");
    }
    int zivoty() const { return zivoty_; }
};
int boj(int zivoty, int stit, std::vector<int> zasahy) {
    Strazce s(zivoty, stit);
    int prezito = 0;
    try {
        for (int sila : zasahy) {
            s.zasah(sila);
            prezito++;
        }
    } catch (const std::runtime_error& e) {
        return -prezito;
    }
    return s.zivoty();
}
""", [((10, 5, [3, 4]), 8), ((10, 10, [4]), 10), ((5, 0, [2, 9, 1]), -1), ((3, 2, []), 3)]),
]

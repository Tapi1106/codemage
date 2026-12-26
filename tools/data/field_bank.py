"""Banka celočíselných cvičení, z níž se skládají pythonové verze polních úkolů (python_field_lessons.py).

Úlohy C++ jsou podle látky oblasti v field_tasks.py. Python je odsud bere, dokud nedostane vlastní.
Každé cvičení má referenční řešení v Pythonu, z něhož se počítají testy.
"""


def _digits(n):
    return len(str(abs(n)))


def _isprime(n):
    if n < 2:
        return 0
    i = 2
    while i * i <= n:
        if n % i == 0:
            return 0
        i += 1
    return 1


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def _collatz(n):
    k = 0
    while n > 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        k += 1
    return k


def _fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a



# (fáze, signatura, řešení C++, [chybné varianty C++], python funkce, argumenty testů, popis cs, popis en)
BANK = [
    # ---------- fáze 1: výrazy a return
    (1, "int obvod(int a, int b)", "return 2 * (a + b);", ["return 2 * a + b;", "return a + b;"],
     lambda a, b: 2 * (a + b), [(3, 4), (5, 5), (10, 1), (0, 7)],
     "Vrať obvod obdélníku se stranami a a b.", "Return the perimeter of a rectangle with sides a and b."),
    (1, "int plocha(int a, int b)", "return a * b;", ["return a + b;", "return a * a;"],
     lambda a, b: a * b, [(3, 4), (6, 6), (9, 2), (0, 5)],
     "Vrať plochu pole o stranách a a b.", "Return the area of a field with sides a and b."),
    (1, "int sekundy(int minuty)", "return minuty * 60;", ["return minuty + 60;", "return minuty / 60;"],
     lambda m: m * 60, [(1,), (3,), (0,), (12,)],
     "Kouzlo počítá v sekundách. Převeď minuty na sekundy.", "The spell counts in seconds. Convert minutes to seconds."),
    (1, "int zbyle(int mana, int cena)", "return mana - cena;", ["return cena - mana;", "return mana + cena;"],
     lambda m, c: m - c, [(20, 5), (8, 8), (30, 12), (5, 1)],
     "Vrať, kolik many zbude po seslání kouzla za danou cenu.", "Return how much mana is left after a spell of the given cost."),
    (1, "int prumer(int a, int b)", "return (a + b) / 2;", ["return a + b / 2;", "return (a + b) * 2;"],
     lambda a, b: (a + b) // 2, [(4, 6), (10, 20), (7, 8), (0, 0)],
     "Vrať průměr dvou měření (celočíselně).", "Return the average of two readings (integer division)."),
    (1, "int balicky(int kusy, int vBalicku)", "return kusy / vBalicku;", ["return kusy % vBalicku;", "return kusy * vBalicku;"],
     lambda k, v: k // v, [(10, 3), (12, 4), (5, 6), (100, 7)],
     "Kolik plných balíčků naplníš? Vrať počet celých balíčků.", "How many full packs can you fill? Return the number of whole packs."),
    (1, "int zbytek(int kusy, int vBalicku)", "return kusy % vBalicku;", ["return kusy / vBalicku;", "return vBalicku % kusy;"],
     lambda k, v: k % v, [(10, 3), (12, 4), (5, 6), (100, 7)],
     "Kolik kusů zbude mimo plné balíčky? Použij operátor %.", "How many items are left outside full packs? Use the % operator."),
    (1, "int cena(int kusy, int zaKus, int sleva)", "return kusy * zaKus - sleva;", ["return kusy * (zaKus - sleva);", "return kusy + zaKus - sleva;"],
     lambda k, z, s: k * z - s, [(3, 5, 2), (1, 10, 0), (4, 4, 6), (10, 2, 5)],
     "Vrať cenu nákupu: počet kusů krát cena za kus, minus sleva.", "Return the bill: count times price, minus the discount."),
    (1, "int dosah(int sila, int bonus)", "return sila * 2 + bonus;", ["return sila * (2 + bonus);", "return sila + 2 * bonus;"],
     lambda s, b: s * 2 + b, [(3, 1), (5, 0), (0, 4), (7, 3)],
     "Dosah kouzla je dvojnásobek síly plus bonus.", "The spell's reach is double the power plus a bonus."),
    # ---------- fáze 2: podmínky
    (2, "int vetsi(int a, int b)", "if (a > b) { return a; }\n    return b;", ["if (a < b) { return a; }\n    return b;", "return a;"],
     lambda a, b: max(a, b), [(3, 7), (8, 1), (5, 5), (-2, -9)],
     "Vrať větší ze dvou čísel.", "Return the larger of two numbers."),
    (2, "int mensi(int a, int b)", "if (a < b) { return a; }\n    return b;", ["if (a > b) { return a; }\n    return b;", "return b;"],
     lambda a, b: min(a, b), [(3, 7), (8, 1), (5, 5), (-2, -9)],
     "Vrať menší ze dvou čísel.", "Return the smaller of two numbers."),
    (2, "int vzdalenost(int a, int b)", "if (a > b) { return a - b; }\n    return b - a;", ["return a - b;", "if (a > b) { return b - a; }\n    return a - b;"],
     lambda a, b: abs(a - b), [(3, 7), (8, 1), (5, 5), (-2, 4)],
     "Vrať vzdálenost dvou značek na stezce (vždy kladnou).", "Return the distance between two trail marks (never negative)."),
    (2, "int omez(int x, int lo, int hi)", "if (x < lo) { return lo; }\n    if (x > hi) { return hi; }\n    return x;",
     ["if (x < lo) { return hi; }\n    if (x > hi) { return lo; }\n    return x;", "if (x < lo) { return lo; }\n    return x;"],
     lambda x, lo, hi: min(max(x, lo), hi), [(5, 0, 10), (-3, 0, 10), (14, 0, 10), (10, 0, 10)],
     "Udrž sílu x v mezích lo až hi.", "Keep the power x between lo and hi."),
    (2, "int sleva(int cena)", "if (cena >= 100) { return cena - 15; }\n    return cena;", ["if (cena > 100) { return cena - 15; }\n    return cena;", "return cena - 15;"],
     lambda c: c - 15 if c >= 100 else c, [(120, ), (100,), (99,), (40,)],
     "Od ceny 100 a víc platí sleva 15 zlatých, jinak se cena nemění.", "From 100 gold up there is a 15 gold discount; otherwise the price stays."),
    (2, "int jeSude(int n)", "if (n % 2 == 0) { return 1; }\n    return 0;", ["if (n % 2 == 1) { return 1; }\n    return 0;", "return n % 2;"],
     lambda n: 1 if n % 2 == 0 else 0, [(4,), (7,), (0,), (12,)],
     "Vrať 1, když je číslo sudé, jinak 0.", "Return 1 if the number is even, otherwise 0."),
    (2, "int znamenko(int x)", "if (x > 0) { return 1; }\n    if (x < 0) { return -1; }\n    return 0;", ["if (x > 0) { return 1; }\n    return -1;", "if (x >= 0) { return 1; }\n    return -1;"],
     lambda x: (x > 0) - (x < 0), [(5,), (-3,), (0,), (100,)],
     "Vrať 1 pro kladné, -1 pro záporné a 0 pro nulu.", "Return 1 for positive, -1 for negative and 0 for zero."),
    (2, "int nejvetsi(int a, int b, int c)", "int m = a;\n    if (b > m) { m = b; }\n    if (c > m) { m = c; }\n    return m;",
     ["int m = a;\n    if (b > m) { m = b; }\n    return m;", "if (a > b) { return a; }\n    return c;"],
     lambda a, b, c: max(a, b, c), [(1, 2, 3), (9, 4, 7), (5, 8, 2), (6, 6, 6)],
     "Vrať největší ze tří hodnot.", "Return the largest of three values."),
    (2, "int prujezd(int vyska, int limit)", "if (vyska <= limit) { return 1; }\n    return 0;", ["if (vyska < limit) { return 1; }\n    return 0;", "if (vyska >= limit) { return 1; }\n    return 0;"],
     lambda v, l: 1 if v <= l else 0, [(3, 4), (4, 4), (5, 4), (0, 2)],
     "Vůz projede, když není vyšší než limit brány. Vrať 1 nebo 0.", "The cart passes if it is not taller than the gate limit. Return 1 or 0."),
    (2, "int zasah(int sila, int kriticky)", "if (kriticky == 1) { return sila * 2; }\n    return sila;", ["if (kriticky == 0) { return sila * 2; }\n    return sila;", "return sila * 2;"],
     lambda s, k: s * 2 if k == 1 else s, [(5, 1), (5, 0), (8, 1), (3, 0)],
     "Kritický zásah (kriticky == 1) dává dvojnásobek, jinak základní sílu.", "A critical hit (kriticky == 1) deals double, otherwise base power."),
    # ---------- fáze 3: cykly
    (3, "int soucetDo(int n)", "int s = 0;\n    for (int i = 1; i <= n; i++) { s += i; }\n    return s;",
     ["int s = 0;\n    for (int i = 1; i < n; i++) { s += i; }\n    return s;", "int s = 0;\n    for (int i = 0; i <= n; i++) { s = i; }\n    return s;"],
     lambda n: n * (n + 1) // 2, [(3,), (5,), (1,), (0,), (10,)],
     "Sečti čísla od 1 do n.", "Sum the numbers from 1 to n."),
    (3, "int faktorial(int n)", "int f = 1;\n    for (int i = 2; i <= n; i++) { f *= i; }\n    return f;",
     ["int f = 0;\n    for (int i = 2; i <= n; i++) { f *= i; }\n    return f;", "int f = 1;\n    for (int i = 2; i < n; i++) { f *= i; }\n    return f;"],
     lambda n: __import__("math").factorial(n), [(3,), (5,), (1,), (0,), (6,)],
     "Vrať faktoriál n (součin 1 · 2 · … · n, pro 0 je výsledek 1).", "Return n factorial (1 · 2 · … · n; it is 1 for 0)."),
    (3, "int mocnina(int zaklad, int exp)", "int v = 1;\n    for (int i = 0; i < exp; i++) { v *= zaklad; }\n    return v;",
     ["int v = 1;\n    for (int i = 0; i <= exp; i++) { v *= zaklad; }\n    return v;", "int v = 0;\n    for (int i = 0; i < exp; i++) { v += zaklad; }\n    return v;"],
     lambda z, e: z ** e, [(2, 3), (3, 2), (5, 0), (10, 2)],
     "Vrať zaklad umocněný na exp (exp je nezáporný).", "Return base raised to exp (exp is not negative)."),
    (3, "int pocetCifer(int n)", "int k = 1;\n    while (n >= 10) { n /= 10; k++; }\n    return k;",
     ["int k = 0;\n    while (n >= 10) { n /= 10; k++; }\n    return k;", "int k = 1;\n    while (n > 10) { n /= 10; k++; }\n    return k;"],
     lambda n: _digits(n), [(7,), (10,), (345,), (99999,), (0,)],
     "Vrať, kolik cifer má nezáporné číslo n.", "Return how many digits the non-negative number n has."),
    (3, "int cifernySoucet(int n)", "int s = 0;\n    while (n > 0) { s += n % 10; n /= 10; }\n    return s;",
     ["int s = 0;\n    while (n > 0) { s += n / 10; n /= 10; }\n    return s;", "int s = 0;\n    while (n > 10) { s += n % 10; n /= 10; }\n    return s;"],
     lambda n: sum(int(c) for c in str(n)), [(123,), (9,), (1000,), (987,), (0,)],
     "Vrať součet cifer čísla n.", "Return the digit sum of n."),
    (3, "int nasobky(int limit, int krok)", "int k = 0;\n    for (int i = krok; i <= limit; i += krok) { k++; }\n    return k;",
     ["int k = 0;\n    for (int i = krok; i < limit; i += krok) { k++; }\n    return k;", "int k = 0;\n    for (int i = 0; i <= limit; i += krok) { k++; }\n    return k;"],
     lambda l, k: l // k, [(10, 2), (9, 3), (5, 7), (20, 5)],
     "Spočítej kladné násobky kroku do limitu včetně. Krok je kladný.", "Count the positive multiples of step up to the limit, inclusive."),
    (3, "int fib(int n)", "int a = 0;\n    int b = 1;\n    for (int i = 0; i < n; i++) { int t = a + b; a = b; b = t; }\n    return a;",
     ["int a = 0;\n    int b = 1;\n    for (int i = 1; i < n; i++) { int t = a + b; a = b; b = t; }\n    return a;", "int a = 1;\n    int b = 1;\n    for (int i = 0; i < n; i++) { int t = a + b; a = b; b = t; }\n    return a;"],
     lambda n: _fib(n), [(0,), (1,), (2,), (7,), (10,)],
     "Vrať n-té Fibonacciho číslo (fib(0) = 0, fib(1) = 1).", "Return the n-th Fibonacci number (fib(0) = 0, fib(1) = 1)."),
    (3, "int sudaMezi(int a, int b)", "int k = 0;\n    for (int i = a; i <= b; i++) { if (i % 2 == 0) { k++; } }\n    return k;",
     ["int k = 0;\n    for (int i = a; i < b; i++) { if (i % 2 == 0) { k++; } }\n    return k;", "int k = 0;\n    for (int i = a; i <= b; i++) { if (i % 2 == 1) { k++; } }\n    return k;"],
     lambda a, b: sum(1 for i in range(a, b + 1) if i % 2 == 0), [(1, 10), (2, 2), (3, 3), (0, 6)],
     "Spočítej sudá čísla od a do b včetně.", "Count even numbers from a to b inclusive."),
    (3, "int vlny(int pocet, int sila)", "int celkem = 0;\n    for (int i = 0; i < pocet; i++) { celkem += sila + i; }\n    return celkem;",
     ["int celkem = 0;\n    for (int i = 0; i < pocet; i++) { celkem += sila; }\n    return celkem;", "int celkem = 0;\n    for (int i = 1; i < pocet; i++) { celkem += sila + i; }\n    return celkem;"],
     lambda p, s: sum(s + i for i in range(p)), [(3, 2), (0, 5), (4, 1), (1, 9)],
     "Každá vlna je o 1 silnější než předchozí. Vrať součet síly všech vln.", "Each wave is 1 stronger than the previous. Return the total power."),
    # ---------- fáze 4+: algoritmy
    (4, "int nsd(int a, int b)", "while (b != 0) { int t = a % b; a = b; b = t; }\n    return a;",
     ["while (b != 0) { int t = a % b; b = a; a = t; }\n    return a;", "while (b > 1) { int t = a % b; a = b; b = t; }\n    return a;"],
     lambda a, b: _gcd(a, b), [(12, 8), (17, 5), (100, 75), (9, 0)],
     "Vrať největší společný dělitel dvou čísel (Eukleidův algoritmus).", "Return the greatest common divisor (Euclid's algorithm)."),
    (4, "int jePrvocislo(int n)", "if (n < 2) { return 0; }\n    for (int i = 2; i * i <= n; i++) { if (n % i == 0) { return 0; } }\n    return 1;",
     ["for (int i = 2; i * i <= n; i++) { if (n % i == 0) { return 0; } }\n    return 1;", "if (n < 2) { return 0; }\n    for (int i = 2; i < n; i++) { if (n % i == 0) { return 1; } }\n    return 0;"],
     lambda n: _isprime(n), [(7,), (9,), (2,), (1,), (29,)],
     "Vrať 1, když je n prvočíslo, jinak 0.", "Return 1 if n is prime, otherwise 0."),
    (4, "int otoc(int n)", "int r = 0;\n    while (n > 0) { r = r * 10 + n % 10; n /= 10; }\n    return r;",
     ["int r = 0;\n    while (n > 0) { r = r + n % 10; n /= 10; }\n    return r;", "int r = 0;\n    while (n > 0) { r = r * 10 + n / 10; n /= 10; }\n    return r;"],
     lambda n: int(str(n)[::-1]), [(123,), (5,), (1200,), (908,)],
     "Vrať číslo s ciframi v opačném pořadí (1200 dá 21).", "Return the number with its digits reversed (1200 gives 21)."),
    (4, "int collatz(int n)", "int k = 0;\n    while (n > 1) {\n        if (n % 2 == 0) { n /= 2; } else { n = 3 * n + 1; }\n        k++;\n    }\n    return k;",
     ["int k = 0;\n    while (n > 1) {\n        if (n % 2 == 0) { n /= 2; } else { n = 3 * n - 1; }\n        k++;\n    }\n    return k;", "int k = 0;\n    while (n > 1) {\n        n /= 2;\n        k++;\n    }\n    return k;"],
     lambda n: _collatz(n), [(1,), (6,), (7,), (16,)],
     "Kolik kroků trvá, než se n dostane na 1? Sudé dělíme 2, liché měníme na 3n + 1.", "How many steps until n reaches 1? Halve even numbers, turn odd ones into 3n + 1."),
    (4, "int delitele(int n)", "int k = 0;\n    for (int i = 1; i <= n; i++) { if (n % i == 0) { k++; } }\n    return k;",
     ["int k = 0;\n    for (int i = 1; i < n; i++) { if (n % i == 0) { k++; } }\n    return k;", "int k = 0;\n    for (int i = 2; i <= n; i++) { if (i % n == 0) { k++; } }\n    return k;"],
     lambda n: sum(1 for i in range(1, n + 1) if n % i == 0), [(6,), (7,), (1,), (12,)],
     "Vrať, kolik má číslo n kladných dělitelů.", "Return how many positive divisors n has."),
    (4, "int jedenacky(int n)", "int k = 0;\n    while (n > 0) { if (n % 2 == 1) { k++; } n /= 2; }\n    return k;",
     ["int k = 0;\n    while (n > 0) { if (n % 2 == 0) { k++; } n /= 2; }\n    return k;", "int k = 0;\n    while (n > 1) { if (n % 2 == 1) { k++; } n /= 2; }\n    return k;"],
     lambda n: bin(n).count("1"), [(5,), (8,), (7,), (0,), (255,)],
     "Runa je zapsaná ve dvojkové soustavě. Vrať počet jedniček v zápisu n.", "The rune is written in binary. Return the number of ones in n."),
    (4, "int nejvetsiCifra(int n)", "int m = 0;\n    while (n > 0) { if (n % 10 > m) { m = n % 10; } n /= 10; }\n    return m;",
     ["int m = 0;\n    while (n > 0) { if (n % 10 < m) { m = n % 10; } n /= 10; }\n    return m;", "int m = 0;\n    while (n > 9) { if (n % 10 > m) { m = n % 10; } n /= 10; }\n    return m;"],
     lambda n: max(int(c) for c in str(n)), [(3829,), (7,), (1000,), (465,)],
     "Vrať největší cifru čísla n.", "Return the largest digit of n."),
    (4, "int nsn(int a, int b)", "int m = a;\n    while (m % b != 0) { m += a; }\n    return m;",
     ["int m = a;\n    while (m % b != 0) { m += b; }\n    return m;", "return a * b;"],
     lambda a, b: a * b // _gcd(a, b), [(4, 6), (3, 5), (7, 7), (6, 8)],
     "Vrať nejmenší společný násobek dvou kladných čísel.", "Return the least common multiple of two positive numbers."),
]


def bank_lesson(region, contact, step, used):
    """Vybere cvičení z banky podle toho, co hráč v regionu už umí, a bez opakování v regionu."""
    top = 2 if region <= 2 else (3 if region == 3 else 4)
    pool = [b for b in BANK if b[0] <= top and b[1] not in used]
    newest = [b for b in pool if b[0] == top]
    key = region * 31 + contact * 7 + step * 3
    choice = (newest if newest and key % 3 != 0 else pool)[key % len(newest if newest and key % 3 != 0 else pool)]
    used.add(choice[1])
    tier, signature, solution, bugs, ref, args, cs, en = choice
    bug = bugs[key % len(bugs)]
    phase = {1: 1, 2: 2, 3: 3, 4: 3}[tier]
    tests = [{"args": list(a), "expect": ref(*a), "visible": i < 2} for i, a in enumerate(args)]
    return {"entry": signature.split("(")[0].split()[1], "phase": phase,
            "template": f"{signature} {{\n    {bug}\n}}",
            "solution": f"{signature} {{\n    {solution}\n}}",
            "desc_cs": cs, "desc_en": en, "tests": tests}

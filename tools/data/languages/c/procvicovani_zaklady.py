"""Další úlohy k tématům oblastí 1 až 8 na nástěnku a ke zkoušce (vedle té z temata.py).

Testy bez tests= dostávají n z params a pevné 5. Kde to nestačí, testy jsou vypsané; očekávanou hodnotu
u nich hra spočítá ze vzorového řešení, proto je v nich jen zástupná nula.
"""
from kit import code, hide, show


def cases(*rows):
    """První dva řádky jsou vidět, zbytek je skrytý. Očekávanou hodnotu dopočítá hra."""
    return [(show if number < 2 else hide)(list(args), 0) for number, args in enumerate(rows)]


def fill(c):
    def add(topic, name, task, starter, solution, tests=None):
        c.practice(topic, name, task, code(starter), code(solution), tests=tests)

    number = lambda *extra: cases(["{a}"], [5], *extra, ["{b}"])

    # ------------------------------------------------------------ oblast 1
    add("variables", ("Prohození truhel", "Swapping the chests"),
        ("V první truhle je `n` mincí, ve druhé 10. Funkce je má prohodit a vrátit první * 100 + druhá. Teď vyjde v obou truhlách totéž, oprav prohození.",
         "The first chest holds `n` coins, the second 10. The function should swap them and return first * 100 + second. Right now both chests end up equal. Fix the swap."),
        r"""
        int cviceni(int n) {
            int prvni = n;
            int druha = 10;
            prvni = druha;
            druha = prvni;
            return prvni * 100 + druha;
        }
        """,
        r"""
        int cviceni(int n) {
            int prvni = n;
            int druha = 10;
            int odlozena = prvni;
            prvni = druha;
            druha = odlozena;
            return prvni * 100 + druha;
        }
        """)
    add("variables", ("Ceník povozu", "The cart price list"),
        ("Jedna bedna stojí 7 mincí a za celý povoz se jednou platí mýto 3 mince. Vrať cenu za `n` beden. Obě pevná čísla ulož do konstant `const`.",
         "One crate costs 7 coins and the whole cart pays a toll of 3 coins once. Return the price for `n` crates. Keep both fixed numbers in `const` variables."),
        r"""
        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int cviceni(int n) {
            const int za_bednu = 7;
            const int myto = 3;
            return n * za_bednu + myto;
        }
        """)

    add("integer_division", ("Průměr dvou vah", "The average of two weights"),
        ("Funkce má vrátit průměr čísla `n` a šestky i s desetinnou částí. Teď ji zahodí. Oprav výpočet.",
         "The function should return the average of `n` and six, fraction included. Right now the fraction is lost. Fix the calculation."),
        r"""
        double cviceni(int n) {
            return (n + 6) / 2;
        }
        """,
        r"""
        double cviceni(int n) {
            return (n + 6) / 2.0;
        }
        """)
    add("integer_division", ("Bedny na lahve", "Crates for bottles"),
        ("Do bedny se vejdou 4 lahve. Vrať nejmenší počet beden, do kterých se vejde `n` lahví. Poslední bedna nemusí být plná. Jde to i bez podmínky.",
         "A crate holds 4 bottles. Return the smallest number of crates that fits `n` bottles. The last one need not be full. It works without a condition."),
        r"""
        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int cviceni(int n) {
            return (n + 3) / 4;
        }
        """)

    add("modulo", ("Hodiny na věži", "The tower clock"),
        ("Ručička stojí na čísle 10 a posune se o `n` hodin. Vrať číslo, na kterém skončí. Místo dvanáctky vrať 0.",
         "The hand points at 10 and moves on by `n` hours. Return the number it stops at. Return 0 instead of 12."),
        r"""
        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int cviceni(int n) {
            return (10 + n) % 12;
        }
        """)
    add("modulo", ("Ciferný součet", "Digit sum"),
        ("`n` je nezáporné číslo menší než 100. Funkce má sečíst jeho desítky a jednotky. Jedna z číslic se teď počítá špatně.",
         "`n` is a non-negative number below 100. The function should add its tens and units. One of the digits is read wrongly."),
        r"""
        int cviceni(int n) {
            return n / 10 + n / 10;
        }
        """,
        r"""
        int cviceni(int n) {
            return n / 10 + n % 10;
        }
        """)

    # ------------------------------------------------------------ oblast 2
    add("conditions", ("Tři pásma mrazu", "Three frost bands"),
        ("Teploměr hlásí `n`. Pod 4 vrať -1, od 4 do 9 vrať 0 a od 10 vrať 1.",
         "The thermometer reads `n`. Return -1 below 4, 0 from 4 to 9 and 1 from 10."),
        r"""
        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int cviceni(int n) {
            if (n < 4) {
                return -1;
            }
            if (n < 10) {
                return 0;
            }
            return 1;
        }
        """, cases(["{a}"], [10], [3], [4], [9], ["{b}"]))
    add("conditions", ("Přiřazení v podmínce", "Assignment in a condition"),
        ("Funkce má vrátit 1 jen pro pětku, jinak 0. Vrací ale 1 pro každé číslo, protože podmínka hodnotu přiřazuje místo porovnání. Oprav ji.",
         "The function should return 1 only for five and 0 otherwise. It returns 1 for every number because the condition assigns instead of comparing. Fix it."),
        r"""
        int cviceni(int n) {
            if (n = 5) {
                return 1;
            }
            return 0;
        }
        """,
        r"""
        int cviceni(int n) {
            if (n == 5) {
                return 1;
            }
            return 0;
        }
        """, cases(["{a}"], [5], [4], ["{b}"]))

    add("short_circuit", ("Prázdný sud", "The empty barrel"),
        ("Vrať 1, když je `n` nula nebo je `60 / n` menší než 10. Jinak vrať 0. Nula nesmí dojít k dělení.",
         "Return 1 if `n` is zero or `60 / n` is below 10. Otherwise return 0. Zero must never reach the division."),
        r"""
        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int cviceni(int n) {
            return n == 0 || 60 / n < 10;
        }
        """, cases(["{a}"], [0], [5], ["{b}"]))
    add("short_circuit", ("Zábrana na špatné straně", "A guard on the wrong side"),
        ("Funkce má vrátit 1, když je `100 / n` větší než 10. Pro `n` rovné nule má vrátit 0, ale spadne. Oprav pořadí.",
         "The function should return 1 if `100 / n` is above 10. For `n` equal to zero it should return 0, but it crashes. Fix the order."),
        r"""
        int cviceni(int n) {
            return 100 / n > 10 && n != 0;
        }
        """,
        r"""
        int cviceni(int n) {
            return n != 0 && 100 / n > 10;
        }
        """, cases(["{a}"], [0], [5], ["{b}"]))

    # ------------------------------------------------------------ oblast 3
    add("loops", ("Každý třetí sud", "Every third barrel"),
        ("Vrať, kolik čísel od 1 do `n` je dělitelných třemi.",
         "Return how many numbers from 1 to `n` are divisible by three."),
        r"""
        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int cviceni(int n) {
            int pocet = 0;
            for (int i = 1; i <= n; i++) {
                if (i % 3 == 0) {
                    pocet++;
                }
            }
            return pocet;
        }
        """)
    add("loops", ("Součet čtverců", "Sum of squares"),
        ("Funkce má sečíst druhé mocniny čísel od 1 do `n` včetně. Poslední z nich vynechá. Oprav ji.",
         "The function should add the squares of numbers from 1 to `n` inclusive. It skips the last one. Fix it."),
        r"""
        int cviceni(int n) {
            int soucet = 0;
            for (int i = 1; i < n; i++) {
                soucet += i * i;
            }
            return soucet;
        }
        """,
        r"""
        int cviceni(int n) {
            int soucet = 0;
            for (int i = 1; i <= n; i++) {
                soucet += i * i;
            }
            return soucet;
        }
        """)

    # ------------------------------------------------------------ oblast 4
    add("functions", ("Největší ze tří", "Largest of three"),
        ("Vrať největší z čísel `n`, 8 a `2 * n - 7`. Použij dvakrát hotovou funkci `vetsi`.",
         "Return the largest of `n`, 8 and `2 * n - 7`. Call the given function `vetsi` (larger) twice."),
        r"""
        int vetsi(int x, int y) {
            return x > y ? x : y;
        }

        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int vetsi(int x, int y) {
            return x > y ? x : y;
        }

        int cviceni(int n) {
            return vetsi(vetsi(n, 8), 2 * n - 7);
        }
        """)
    add("functions", ("Kopie argumentu", "A copy of the argument"),
        ("Po zásobení má být v zásobě o 5 víc. Funkce `pridej` ale mění jen svou kopii. Uprav obě funkce tak, aby se nová hodnota vrátila.",
         "After restocking the supply should be 5 larger. The function `pridej` (add) only changes its own copy. Change both functions so the new value comes back."),
        r"""
        void pridej(int zasoba) {
            zasoba += 5;
        }

        int cviceni(int n) {
            pridej(n);
            return n;
        }
        """,
        r"""
        int pridej(int zasoba) {
            return zasoba + 5;
        }

        int cviceni(int n) {
            return pridej(n);
        }
        """)

    add("recursion", ("Zdvojování bez konce", "Doubling from nothing"),
        ("Funkce má rekurzí spočítat 2 na `n` (součin `n` dvojek). Pro všechno vrací nulu. Oprav ukončovací případ.",
         "The function should compute 2 to the power `n` (the product of `n` twos) recursively. It returns zero for everything. Fix the base case."),
        r"""
        int cviceni(int n) {
            if (n == 0) {
                return 0;
            }
            return 2 * cviceni(n - 1);
        }
        """,
        r"""
        int cviceni(int n) {
            if (n == 0) {
                return 1;
            }
            return 2 * cviceni(n - 1);
        }
        """)
    add("recursion", ("Cifry pečeti", "The digits of a seal"),
        ("Číslo pečeti je `n * 137`. Vrať součet jeho číslic. Napiš si k tomu rekurzivní funkci, která z čísla po jedné odebírá poslední číslici.",
         "The seal number is `n * 137`. Return the sum of its digits. Write a recursive function that takes off the last digit one at a time."),
        r"""
        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int soucet_cislic(int x) {
            if (x < 10) {
                return x;
            }
            return x % 10 + soucet_cislic(x / 10);
        }

        int cviceni(int n) {
            return soucet_cislic(n * 137);
        }
        """)

    # ------------------------------------------------------------ oblast 5
    add("arrays", ("Nejhlubší měření", "The deepest reading"),
        ("Vrať největší hodnotu v neprázdném poli zmenšenou o `n`. Pole smí obsahovat i samá záporná čísla. Teď pro ně odpovídá špatně.",
         "Return the largest value in a nonempty array minus `n`. The array may hold only negative numbers. It answers wrongly for those."),
        r"""
        int cviceni(const int hodnoty[], int pocet, int n) {
            int nejvetsi = 0;
            for (int i = 0; i < pocet; i++) {
                if (hodnoty[i] > nejvetsi) {
                    nejvetsi = hodnoty[i];
                }
            }
            return nejvetsi - n;
        }
        """,
        r"""
        int cviceni(const int hodnoty[], int pocet, int n) {
            int nejvetsi = hodnoty[0];
            for (int i = 1; i < pocet; i++) {
                if (hodnoty[i] > nejvetsi) {
                    nejvetsi = hodnoty[i];
                }
            }
            return nejvetsi - n;
        }
        """, cases([[3, 9, 2], 3, "{a}"], [[-4, -1, -9], 3, 5], [[7], 1, "{b}"]))
    add("arrays", ("Nad čarou", "Above the line"),
        ("Vrať, kolik z `pocet` čísel v poli je větších než `mez`. Prázdné pole dává nulu.",
         "Return how many of the `pocet` numbers in the array are greater than `mez`. An empty array gives zero."),
        r"""
        int cviceni(const int hodnoty[], int pocet, int mez) {
            (void)hodnoty;
            (void)pocet;
            (void)mez;
            return -99;
        }
        """,
        r"""
        int cviceni(const int hodnoty[], int pocet, int mez) {
            int nad = 0;
            for (int i = 0; i < pocet; i++) {
                if (hodnoty[i] > mez) {
                    nad++;
                }
            }
            return nad;
        }
        """, cases([[4, 11, 7, 2, 19], 5, "{a}"], [[5, 6, 5], 3, 5], [[], 0, "{b}"], [[21, 30], 2, "{b}"]))
    add("arrays", ("Délka, kterou pole nezná", "The length an array does not know"),
        ("Funkce má sečíst všech `pocet` hodnot. Délku si ale počítá přes `sizeof`, které uvnitř funkce vidí jen ukazatel. Oprav ji.",
         "The function should add all `pocet` values. It works the length out with `sizeof`, which only sees a pointer inside a function. Fix it."),
        r"""
        int cviceni(const int hodnoty[], int pocet) {
            int delka = sizeof(hodnoty) / sizeof(hodnoty[0]);
            int soucet = 0;
            for (int i = 0; i < delka && i < pocet; i++) {
                soucet += hodnoty[i];
            }
            return soucet;
        }
        """,
        r"""
        int cviceni(const int hodnoty[], int pocet) {
            int soucet = 0;
            for (int i = 0; i < pocet; i++) {
                soucet += hodnoty[i];
            }
            return soucet;
        }
        """, cases([[1, 2, 3, 4], 4], [[10, 20, 30], 3], [[5], 1], [[], 0]))

    add("string", ("Dlouhá jména", "Long names"),
        ("Vrať, kolik z `pocet` jmen má víc než `n` znaků.",
         "Return how many of the `pocet` names have more than `n` characters."),
        r"""
        #include <string.h>

        int cviceni(char *jmena[], int pocet, int n) {
            (void)jmena;
            (void)pocet;
            (void)n;
            return -99;
        }
        """,
        r"""
        #include <string.h>

        int cviceni(char *jmena[], int pocet, int n) {
            int dlouhych = 0;
            for (int i = 0; i < pocet; i++) {
                if ((int)strlen(jmena[i]) > n) {
                    dlouhych++;
                }
            }
            return dlouhych;
        }
        """, cases([["Ada", "Borek", "Cyril", "Dorota"], 4, "{a}"], [["Eliska", "Bo", "Kvetoslav"], 3, 5], [[], 0, "{b}"], [["Bartolomej"], 1, "{b}"]))
    add("string", ("Místo na koncovou nulu", "Room for the final zero"),
        ("Spočítej slova, která se vejdou do pole `char kopie[5]` i s koncovou nulou. Funkce teď počítá i ta, pro která na nulu místo nezbude.",
         "Count the words that fit into the array `char kopie[5]` together with the final zero. The function also counts those that leave no room for it."),
        r"""
        #include <string.h>

        int cviceni(char *slova[], int pocet) {
            char kopie[5];
            int vejde = 0;
            for (int i = 0; i < pocet; i++) {
                if (strlen(slova[i]) <= sizeof(kopie)) {
                    vejde++;
                }
            }
            return vejde;
        }
        """,
        r"""
        #include <string.h>

        int cviceni(char *slova[], int pocet) {
            char kopie[5];
            int vejde = 0;
            for (int i = 0; i < pocet; i++) {
                if (strlen(slova[i]) < sizeof(kopie)) {
                    vejde++;
                }
            }
            return vejde;
        }
        """, cases([["mec", "lano", "kovar"], 3], [["sirka", "luk"], 2], [["a"], 1], [[], 0]))
    add("string", ("Délka spojeného nápisu", "The length of a joined sign"),
        ("Slova se spojí do jednoho nápisu a mezi každými dvěma bude jedna mezera. Vrať, kolik znaků nápis bude mít bez koncové nuly. Bez slov je to nula.",
         "The words are joined into one sign with a single space between each two. Return how many characters the sign has, without the final zero. With no words it is zero."),
        r"""
        #include <string.h>

        int cviceni(char *slova[], int pocet) {
            (void)slova;
            (void)pocet;
            return -99;
        }
        """,
        r"""
        #include <string.h>

        int cviceni(char *slova[], int pocet) {
            int delka = 0;
            for (int i = 0; i < pocet; i++) {
                if (i > 0) {
                    delka++;
                }
                delka += (int)strlen(slova[i]);
            }
            return delka;
        }
        """, cases([["mec", "a", "stit"], 3], [["kovadlina"], 1], [[], 0], [["", ""], 2]))

    # ------------------------------------------------------------ oblast 6
    add("c_pointers", ("Prohození přes adresy", "Swapping through addresses"),
        ("Doplň funkci `prohod`, která prohodí hodnoty na dvou adresách. `cviceni` pak vrátí první * 100 + druhá.",
         "Write the function `prohod` (swap) that exchanges the values at two addresses. `cviceni` then returns first * 100 + second."),
        r"""
        void prohod(int *x, int *y) {
            (void)x;
            (void)y;
        }

        int cviceni(int n) {
            int prvni = n;
            int druha = 10;
            prohod(&prvni, &druha);
            return prvni * 100 + druha;
        }
        """,
        r"""
        void prohod(int *x, int *y) {
            int odlozena = *x;
            *x = *y;
            *y = odlozena;
        }

        int cviceni(int n) {
            int prvni = n;
            int druha = 10;
            prohod(&prvni, &druha);
            return prvni * 100 + druha;
        }
        """)
    add("c_pointers", ("Změna jen v kopii", "A change only in a copy"),
        ("Funkce `zdvoj` má zdvojnásobit hodnotu, na kterou ukazuje. Mění ale svou místní kopii. Oprav ji.",
         "The function `zdvoj` (double) should double the value it points to. It changes its own local copy. Fix it."),
        r"""
        void zdvoj(int *p) {
            int kopie = *p;
            kopie *= 2;
            (void)kopie;
        }

        int cviceni(int n) {
            int hodnota = n;
            zdvoj(&hodnota);
            return hodnota;
        }
        """,
        r"""
        void zdvoj(int *p) {
            *p *= 2;
        }

        int cviceni(int n) {
            int hodnota = n;
            zdvoj(&hodnota);
            return hodnota;
        }
        """)

    # ------------------------------------------------------------ oblast 7
    add("c_struct", ("Obsah stěny", "The area of a wall"),
        ("Doplň funkci `obsah`, která z předaného záznamu přes ukazatel spočítá šířku krát výšku.",
         "Write the function `obsah` (area) that computes width times height from the record it gets a pointer to."),
        r"""
        typedef struct {
            int sirka;
            int vyska;
        } Stena;

        int obsah(const Stena *stena) {
            (void)stena;
            return 0;
        }

        int cviceni(int n) {
            Stena stena = {n, 3};
            return obsah(&stena);
        }
        """,
        r"""
        typedef struct {
            int sirka;
            int vyska;
        } Stena;

        int obsah(const Stena *stena) {
            return stena->sirka * stena->vyska;
        }

        int cviceni(int n) {
            Stena stena = {n, 3};
            return obsah(&stena);
        }
        """)
    add("c_struct", ("Záznam předaný hodnotou", "A record passed by value"),
        ("Do bedny se má přidat `k` kusů. Funkce dostane celý záznam jako kopii, takže změna se ztratí. Uprav ji, aby dostala adresu.",
         "`k` items should be added to the crate. The function gets a copy of the whole record, so the change is lost. Change it to receive an address."),
        r"""
        typedef struct {
            int kusy;
        } Bedna;

        void pridej(Bedna bedna, int k) {
            bedna.kusy += k;
        }

        int cviceni(int n) {
            Bedna bedna = {2};
            pridej(bedna, n);
            return bedna.kusy;
        }
        """,
        r"""
        typedef struct {
            int kusy;
        } Bedna;

        void pridej(Bedna *bedna, int k) {
            bedna->kusy += k;
        }

        int cviceni(int n) {
            Bedna bedna = {2};
            pridej(&bedna, n);
            return bedna.kusy;
        }
        """)

    add("familiar", ("Nejvyšší zahlédnutá hodnota", "The highest value seen"),
        ("Doplň `zapis`: do `state[0]` uloží nejvyšší dosud zapsanou hodnotu. Hodnoty jsou kladné a paměť začíná nulami.",
         "Write `zapis` (record): keep the highest value written so far in `state[0]`. Values are positive and the memory starts with zeroes."),
        r"""
        void zapis(int state[8], int hodnota) {
            (void)state;
            (void)hodnota;
        }

        int cviceni(int n) {
            int state[8] = {0};
            zapis(state, 3);
            zapis(state, n);
            zapis(state, 7);
            return state[0];
        }
        """,
        r"""
        void zapis(int state[8], int hodnota) {
            if (hodnota > state[0]) {
                state[0] = hodnota;
            }
        }

        int cviceni(int n) {
            int state[8] = {0};
            zapis(state, 3);
            zapis(state, n);
            zapis(state, 7);
            return state[0];
        }
        """)
    add("familiar", ("Zapomnětlivá sova", "The forgetful owl"),
        ("`tik` má počítat volání v paměti, kterou dostane. Ta ale zůstává prázdná. Oprav funkci `tik`.",
         "`tik` (tick) should count calls in the memory it receives. The memory stays empty. Fix the function `tik`."),
        r"""
        void tik(int state[8]) {
            int pamet[8] = {0};
            pamet[0] = state[0] + 1;
            (void)pamet;
        }

        int cviceni(int n) {
            int state[8] = {0};
            for (int i = 0; i < n; i++) {
                tik(state);
            }
            return state[0];
        }
        """,
        r"""
        void tik(int state[8]) {
            state[0]++;
        }

        int cviceni(int n) {
            int state[8] = {0};
            for (int i = 0; i < n; i++) {
                tik(state);
            }
            return state[0];
        }
        """)

    # ------------------------------------------------------------ oblast 8
    add("c_callbacks", ("Dvakrát za sebou", "Twice in a row"),
        ("Doplň `dvakrat`: zavolá předanou funkci na `x` a na výsledek ji zavolá ještě jednou.",
         "Write `dvakrat` (twice): call the given function on `x` and then call it again on the result."),
        r"""
        int pricti_tri(int x) {
            return x + 3;
        }

        int dvakrat(int (*f)(int), int x) {
            (void)f;
            return x;
        }

        int cviceni(int n) {
            return dvakrat(pricti_tri, n);
        }
        """,
        r"""
        int pricti_tri(int x) {
            return x + 3;
        }

        int dvakrat(int (*f)(int), int x) {
            return f(f(x));
        }

        int cviceni(int n) {
            return dvakrat(pricti_tri, n);
        }
        """)
    add("c_callbacks", ("Tabulka operací", "A table of operations"),
        ("Zbytek po dělení třemi má vybrat sčítání, odčítání nebo násobení. Index do tabulky funkcí se ale počítá špatně. Oprav ho.",
         "The remainder modulo three should pick addition, subtraction or multiplication. The index into the function table is computed wrongly. Fix it."),
        r"""
        int secti(int x, int y) {
            return x + y;
        }

        int odecti(int x, int y) {
            return x - y;
        }

        int nasob(int x, int y) {
            return x * y;
        }

        int cviceni(int n) {
            int (*operace[3])(int, int) = {secti, odecti, nasob};
            return operace[n % 2](n, 4);
        }
        """,
        r"""
        int secti(int x, int y) {
            return x + y;
        }

        int odecti(int x, int y) {
            return x - y;
        }

        int nasob(int x, int y) {
            return x * y;
        }

        int cviceni(int n) {
            int (*operace[3])(int, int) = {secti, odecti, nasob};
            return operace[n % 3](n, 4);
        }
        """)

"""Další úlohy k tématům oblastí 9 až 17 na nástěnku a ke zkoušce (vedle té z temata.py)."""
from c.procvicovani_zaklady import cases
from kit import code


def fill(c):
    def add(topic, name, task, starter, solution, tests=None):
        c.practice(topic, name, task, code(starter), code(solution), tests=tests)

    number = lambda *extra: cases(["{a}"], [5], *extra, ["{b}"])

    # ------------------------------------------------------------ oblast 9
    add("c_status", ("Výdej ze zásoby", "Issuing from stock"),
        ("Doplň `odeber`: když je `kolik` záporné nebo víc než zásoba, vrať -1 a zásobu neměň. Jinak ubírej a vrať 0.",
         "Write `odeber` (take): if `kolik` is negative or more than the stock, return -1 and leave the stock alone. Otherwise subtract and return 0."),
        r"""
        int odeber(int *zasoba, int kolik) {
            (void)zasoba;
            (void)kolik;
            return -1;
        }

        int cviceni(int n) {
            int zasoba = 10;
            int stav = odeber(&zasoba, n);
            return stav == 0 ? zasoba : stav;
        }
        """,
        r"""
        int odeber(int *zasoba, int kolik) {
            if (kolik < 0 || kolik > *zasoba) {
                return -1;
            }
            *zasoba -= kolik;
            return 0;
        }

        int cviceni(int n) {
            int zasoba = 10;
            int stav = odeber(&zasoba, n);
            return stav == 0 ? zasoba : stav;
        }
        """, number([10], [11]))
    add("c_status", ("Přehlédnutý kód chyby", "An ignored error code"),
        ("Při dělení nulou má `cviceni` vrátit chybový kód -1. Stav funkce `vydel` se ale zahazuje. Oprav volání.",
         "On division by zero `cviceni` should return the error code -1. The status of `vydel` is thrown away. Fix the call."),
        r"""
        int vydel(int delitel, int *vysledek) {
            if (delitel == 0) {
                return -1;
            }
            *vysledek = 60 / delitel;
            return 0;
        }

        int cviceni(int n) {
            int x = 0;
            vydel(n, &x);
            return x;
        }
        """,
        r"""
        int vydel(int delitel, int *vysledek) {
            if (delitel == 0) {
                return -1;
            }
            *vysledek = 60 / delitel;
            return 0;
        }

        int cviceni(int n) {
            int x = 0;
            int stav = vydel(n, &x);
            return stav == 0 ? x : stav;
        }
        """, number([0]))

    # ------------------------------------------------------------ oblast 10
    add("c_stdio", ("Délka výpisu", "The length of the output"),
        ("Vrať, kolik znaků by zabral výpis čísla `n * n * n` formátem `%d`. Funkce `snprintf` s nulovou velikostí to umí spočítat, aniž by něco zapsala.",
         "Return how many characters printing `n * n * n` with `%d` would take. `snprintf` with a zero size can count that without writing anything."),
        r"""
        #include <stdio.h>

        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        #include <stdio.h>

        int cviceni(int n) {
            return snprintf(NULL, 0, "%d", n * n * n);
        }
        """)
    add("c_stdio", ("Řádky, které číslem nejsou", "Lines that are not numbers"),
        ("Sečti řádky, které se dají přečíst jako celé číslo, ostatní přeskoč. Funkce teď za vadný řádek přičte předchozí hodnotu. Oprav ji.",
         "Add the lines that read as whole numbers and skip the rest. The function adds the previous value for a bad line. Fix it."),
        r"""
        #include <stdio.h>

        int cviceni(char *radky[], int pocet) {
            int soucet = 0;
            int x = 0;
            for (int i = 0; i < pocet; i++) {
                sscanf(radky[i], "%d", &x);
                soucet += x;
            }
            return soucet;
        }
        """,
        r"""
        #include <stdio.h>

        int cviceni(char *radky[], int pocet) {
            int soucet = 0;
            int x = 0;
            for (int i = 0; i < pocet; i++) {
                if (sscanf(radky[i], "%d", &x) == 1) {
                    soucet += x;
                }
            }
            return soucet;
        }
        """, cases([["4", "abc", "6"], 3], [["7", "x"], 2], [["?"], 1], [[], 0]))

    # ------------------------------------------------------------ oblast 11
    add("c_static", ("Průběžný součet", "A running total"),
        ("Doplň `pridej`: ke svému vnitřnímu součtu přičte `k` a vrátí ho. Součet si musí pamatovat mezi voláními.",
         "Write `pridej` (add): add `k` to its internal total and return it. The total must survive between calls."),
        r"""
        int pridej(int k) {
            return k;
        }

        int cviceni(int n) {
            pridej(n);
            pridej(2);
            return pridej(0);
        }
        """,
        r"""
        int pridej(int k) {
            static int soucet = 0;
            soucet += k;
            return soucet;
        }

        int cviceni(int n) {
            pridej(n);
            pridej(2);
            return pridej(0);
        }
        """)
    add("c_static", ("Počítadlo, které zapomíná", "A counter that forgets"),
        ("Funkce `dalsi` má vydávat čísla 1, 2, 3 a tak dál. Pokaždé vrátí jedničku. Oprav ji.",
         "The function `dalsi` (next) should hand out 1, 2, 3 and so on. It returns one every time. Fix it."),
        r"""
        int dalsi(void) {
            int cislo = 0;
            return ++cislo;
        }

        int cviceni(int n) {
            int posledni = 0;
            for (int i = 0; i < n; i++) {
                posledni = dalsi();
            }
            return posledni;
        }
        """,
        r"""
        int dalsi(void) {
            static int cislo = 0;
            return ++cislo;
        }

        int cviceni(int n) {
            int posledni = 0;
            for (int i = 0; i < n; i++) {
                posledni = dalsi();
            }
            return posledni;
        }
        """)

    # ------------------------------------------------------------ oblast 12
    add("c_frequency", ("Nejčastější hod", "The most frequent roll"),
        ("V poli jsou hody od 0 do 9. Vrať, kolikrát padla ta nejčastější hodnota. Pro žádné hody vrať nulu.",
         "The array holds rolls from 0 to 9. Return how many times the most frequent value came up. Return zero for no rolls."),
        r"""
        int cviceni(const int hody[], int pocet) {
            (void)hody;
            (void)pocet;
            return -99;
        }
        """,
        r"""
        int cviceni(const int hody[], int pocet) {
            int pocty[10] = {0};
            int nejvic = 0;
            for (int i = 0; i < pocet; i++) {
                pocty[hody[i]]++;
                if (pocty[hody[i]] > nejvic) {
                    nejvic = pocty[hody[i]];
                }
            }
            return nejvic;
        }
        """, cases([[1, 4, 4, 2], 4], [[9, 9, 9], 3], [[], 0], [[0, 1, 0, 1, 0], 5]))
    add("c_frequency", ("Přihrádka, která nepočítá", "A bin that does not count"),
        ("Dávky se třídí podle zbytku po dělení třemi a funkce vrací, kolik jich patří do přihrádky 0. Počítadlo se ale jen nastaví. Oprav ho.",
         "Batches are sorted by their remainder modulo three and the function returns how many land in bin 0. The counter is only set, never raised. Fix it."),
        r"""
        int cviceni(const int davky[], int pocet) {
            int pocty[3] = {0};
            for (int i = 0; i < pocet; i++) {
                pocty[davky[i] % 3] = 1;
            }
            return pocty[0];
        }
        """,
        r"""
        int cviceni(const int davky[], int pocet) {
            int pocty[3] = {0};
            for (int i = 0; i < pocet; i++) {
                pocty[davky[i] % 3]++;
            }
            return pocty[0];
        }
        """, cases([[3, 6, 9], 3], [[1, 3, 4, 12], 4], [[], 0], [[2, 0], 2]))

    # ------------------------------------------------------------ oblast 13
    add("c_allocation", ("Pole druhých mocnin", "An array of squares"),
        ("Vyhraď pole `n` čísel, naplň ho druhými mocninami čísel 1 až `n`, sečti je a paměť uvolni. Když se vyhrazení nepovede, vrať -1.",
         "Allocate an array of `n` numbers, fill it with the squares of 1 to `n`, add them up and release the memory. Return -1 if allocation fails."),
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            int *mocniny = malloc(n * sizeof(int));
            if (mocniny == NULL) {
                return -1;
            }
            int soucet = 0;
            for (int i = 0; i < n; i++) {
                mocniny[i] = (i + 1) * (i + 1);
                soucet += mocniny[i];
            }
            free(mocniny);
            return soucet;
        }
        """)
    add("c_allocation", ("Paměť bez majitele", "Memory without an owner"),
        ("Funkce spočítá součet v dočasném poli, ale pole nikdy neuvolní. Doplň úklid na správné místo, až po posledním čtení.",
         "The function adds up a temporary array but never releases it. Put the clean-up in the right place, after the last read."),
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            int *cisla = malloc(n * sizeof(int));
            if (cisla == NULL) {
                return -1;
            }
            for (int i = 0; i < n; i++) {
                cisla[i] = i + 1;
            }
            int soucet = 0;
            for (int i = 0; i < n; i++) {
                soucet += cisla[i];
            }
            return soucet;
        }
        """,
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            int *cisla = malloc(n * sizeof(int));
            if (cisla == NULL) {
                return -1;
            }
            for (int i = 0; i < n; i++) {
                cisla[i] = i + 1;
            }
            int soucet = 0;
            for (int i = 0; i < n; i++) {
                soucet += cisla[i];
            }
            free(cisla);
            return soucet;
        }
        """)
    add("c_allocation", ("Řada pro volajícího", "A row for the caller"),
        ("Doplň `rada`: vyhradí `n` čísel, naplní je násobky tří (3, 6, 9 …) a vrátí adresu. Paměť uvolní volající. Při selhání vrať `NULL`.",
         "Write `rada` (row): allocate `n` numbers, fill them with multiples of three (3, 6, 9 …) and return the address. The caller releases the memory. Return `NULL` on failure."),
        r"""
        #include <stdlib.h>

        int *rada(int n) {
            (void)n;
            return NULL;
        }

        int cviceni(int n) {
            int *cisla = rada(n);
            if (cisla == NULL) {
                return -1;
            }
            int soucet = 0;
            for (int i = 0; i < n; i++) {
                soucet += cisla[i];
            }
            free(cisla);
            return soucet;
        }
        """,
        r"""
        #include <stdlib.h>

        int *rada(int n) {
            int *cisla = malloc(n * sizeof(int));
            if (cisla == NULL) {
                return NULL;
            }
            for (int i = 0; i < n; i++) {
                cisla[i] = 3 * (i + 1);
            }
            return cisla;
        }

        int cviceni(int n) {
            int *cisla = rada(n);
            if (cisla == NULL) {
                return -1;
            }
            int soucet = 0;
            for (int i = 0; i < n; i++) {
                soucet += cisla[i];
            }
            free(cisla);
            return soucet;
        }
        """)

    # ------------------------------------------------------------ oblast 14
    add("c_cleanup", ("Zapomenutá větev", "The forgotten branch"),
        ("Pro číslo nad 5 má funkce vrátit -1. V té větvi ale vyhrazenou paměť neuvolní. Oprav ji tak, aby se uklidilo vždy.",
         "For a number above 5 the function should return -1. That branch does not release the allocated memory. Fix it so it always cleans up."),
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            int *zaznam = malloc(sizeof(int));
            if (zaznam == NULL) {
                return -2;
            }
            *zaznam = n;
            if (*zaznam > 5) {
                return -1;
            }
            int vysledek = *zaznam * 2;
            free(zaznam);
            return vysledek;
        }
        """,
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            int *zaznam = malloc(sizeof(int));
            if (zaznam == NULL) {
                return -2;
            }
            *zaznam = n;
            int vysledek = *zaznam > 5 ? -1 : *zaznam * 2;
            free(zaznam);
            return vysledek;
        }
        """, cases(["{a}"], [12], [5], ["{b}"]))
    add("c_cleanup", ("Dvě pole, dva úklidy", "Two arrays, two clean-ups"),
        ("Pro `n` nejméně 1 vyhraď dvě pole délky `n`: do prvního zapiš 1 až `n`, do druhého totéž pozpátku. Vrať první prvek druhého * 10 + poslední. Když se druhé nepovede, uvolni i první. Vše po sobě ukliď.",
         "For `n` at least 1 allocate two arrays of length `n`: write 1 to `n` into the first and the same backwards into the second. Return the first element of the second * 10 + its last. If the second allocation fails, release the first. Clean up everything."),
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            int *rada = malloc(n * sizeof(int));
            if (rada == NULL) {
                return -1;
            }
            int *zpet = malloc(n * sizeof(int));
            if (zpet == NULL) {
                free(rada);
                return -1;
            }
            for (int i = 0; i < n; i++) {
                rada[i] = i + 1;
            }
            for (int i = 0; i < n; i++) {
                zpet[i] = rada[n - 1 - i];
            }
            int vysledek = zpet[0] * 10 + zpet[n - 1];
            free(zpet);
            free(rada);
            return vysledek;
        }
        """)
    add("c_cleanup", ("Uklizeno dvakrát", "Cleaned up twice"),
        ("Pro číslo nad 10 funkce uvolní paměť ve větvi a potom ještě jednou na konci. Ponech jediný úklid, kterým projdou obě cesty.",
         "For a number above 10 the function releases the memory in the branch and then again at the end. Keep a single clean-up that both paths go through."),
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            int *zaznam = malloc(sizeof(int));
            if (zaznam == NULL) {
                return -2;
            }
            *zaznam = n;
            int vysledek = *zaznam;
            if (*zaznam > 10) {
                vysledek = -1;
                free(zaznam);
            }
            free(zaznam);
            return vysledek;
        }
        """,
        r"""
        #include <stdlib.h>

        int cviceni(int n) {
            int *zaznam = malloc(sizeof(int));
            if (zaznam == NULL) {
                return -2;
            }
            *zaznam = n;
            int vysledek = *zaznam;
            if (*zaznam > 10) {
                vysledek = -1;
            }
            free(zaznam);
            return vysledek;
        }
        """, cases(["{a}"], [12], [5], ["{b}"]))

    # ------------------------------------------------------------ oblast 15
    add("c_assert", ("Sevření do mezí", "Clamping to limits"),
        ("Doplň `omez`: číslo pod 1 změní na 1 a nad 10 na 10. `cviceni` pak ověří meze přes `assert`.",
         "Write `omez` (clamp): a number below 1 becomes 1 and above 10 becomes 10. `cviceni` then checks the limits with `assert`."),
        r"""
        #include <assert.h>

        int omez(int x) {
            return x;
        }

        int cviceni(int n) {
            int vysledek = omez(n);
            assert(vysledek >= 1 && vysledek <= 10);
            return vysledek;
        }
        """,
        r"""
        #include <assert.h>

        int omez(int x) {
            if (x < 1) {
                return 1;
            }
            if (x > 10) {
                return 10;
            }
            return x;
        }

        int cviceni(int n) {
            int vysledek = omez(n);
            assert(vysledek >= 1 && vysledek <= 10);
            return vysledek;
        }
        """, number([12], [0]))
    add("c_assert", ("Příliš přísná kontrola", "A check that is too strict"),
        ("Funkce smí dostat jakékoli kladné číslo a vrátit ho. `assert` ale odmítne i platné vstupy. Oprav podmínku.",
         "The function may receive any positive number and return it. The `assert` rejects valid inputs too. Fix the condition."),
        r"""
        #include <assert.h>

        int cviceni(int n) {
            assert(n > 5);
            return n;
        }
        """,
        r"""
        #include <assert.h>

        int cviceni(int n) {
            assert(n > 0);
            return n;
        }
        """)

    # ------------------------------------------------------------ oblast 16
    add("c_bits", ("Čtvrtá kontrolka", "The fourth light"),
        ("Vrať 1, když je v `n` nastavený bit 3, jinak 0. Použij posun a `&`.",
         "Return 1 if bit 3 of `n` is set, otherwise 0. Use a shift and `&`."),
        r"""
        int cviceni(int n) {
            (void)n;
            return -99;
        }
        """,
        r"""
        int cviceni(int n) {
            return (n >> 3) & 1;
        }
        """)
    add("c_bits", ("Zhasnutí nejnižšího bitu", "Clearing the lowest bit"),
        ("Funkce má v `n` vynulovat nejnižší bit a ostatní nechat. Místo toho nechá jen ten nejnižší. Oprav masku.",
         "The function should clear the lowest bit of `n` and keep the rest. It keeps only the lowest one. Fix the mask."),
        r"""
        int cviceni(int n) {
            return n & (1u << 0);
        }
        """,
        r"""
        int cviceni(int n) {
            return n & ~(1u << 0);
        }
        """)

    # ------------------------------------------------------------ oblast 17
    add("c_ledger", ("Zápis do evidence", "Writing into the register"),
        ("Doplň `pridej`: nekladné množství odmítne kódem -1, plnou evidenci kódem -2, jinak záznam uloží a vrátí 0.",
         "Write `pridej` (add): reject a non-positive amount with -1 and a full register with -2, otherwise store the entry and return 0."),
        r"""
        typedef struct {
            int kusy[4];
            int pocet;
        } Evidence;

        int pridej(Evidence *evidence, int kusy) {
            (void)evidence;
            (void)kusy;
            return -1;
        }

        int cviceni(int n) {
            Evidence evidence = {0};
            pridej(&evidence, n);
            pridej(&evidence, -1);
            pridej(&evidence, 3);
            int soucet = 0;
            for (int i = 0; i < evidence.pocet; i++) {
                soucet += evidence.kusy[i];
            }
            return soucet;
        }
        """,
        r"""
        typedef struct {
            int kusy[4];
            int pocet;
        } Evidence;

        int pridej(Evidence *evidence, int kusy) {
            if (kusy <= 0) {
                return -1;
            }
            if (evidence->pocet >= 4) {
                return -2;
            }
            evidence->kusy[evidence->pocet++] = kusy;
            return 0;
        }

        int cviceni(int n) {
            Evidence evidence = {0};
            pridej(&evidence, n);
            pridej(&evidence, -1);
            pridej(&evidence, 3);
            int soucet = 0;
            for (int i = 0; i < evidence.pocet; i++) {
                soucet += evidence.kusy[i];
            }
            return soucet;
        }
        """)
    add("c_ledger", ("Odmítnutá položka zabírá místo", "A rejected item takes a slot"),
        ("Odmítnutý záznam nesmí zabrat místo. Funkce ho ale zapíše dřív, než zkontroluje množství. Vrací počet záznamů * 100 + součet.",
         "A rejected entry must not take a slot. The function writes it before checking the amount. It returns the entry count * 100 + the sum."),
        r"""
        typedef struct {
            int kusy[4];
            int pocet;
        } Evidence;

        int pridej(Evidence *evidence, int kusy) {
            evidence->kusy[evidence->pocet++] = kusy;
            if (kusy <= 0) {
                return -1;
            }
            return 0;
        }

        int cviceni(int n) {
            Evidence evidence = {0};
            pridej(&evidence, n);
            pridej(&evidence, -1);
            pridej(&evidence, 3);
            int soucet = 0;
            for (int i = 0; i < evidence.pocet; i++) {
                soucet += evidence.kusy[i];
            }
            return evidence.pocet * 100 + soucet;
        }
        """,
        r"""
        typedef struct {
            int kusy[4];
            int pocet;
        } Evidence;

        int pridej(Evidence *evidence, int kusy) {
            if (kusy <= 0) {
                return -1;
            }
            evidence->kusy[evidence->pocet++] = kusy;
            return 0;
        }

        int cviceni(int n) {
            Evidence evidence = {0};
            pridej(&evidence, n);
            pridej(&evidence, -1);
            pridej(&evidence, 3);
            int soucet = 0;
            for (int i = 0; i < evidence.pocet; i++) {
                soucet += evidence.kusy[i];
            }
            return evidence.pocet * 100 + soucet;
        }
        """)

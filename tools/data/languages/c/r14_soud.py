"""Soud: chybové kódy a úklid při předčasném návratu."""
from kit import code, changed
from c._ulohy import funkce, pole, pripady
from c.r13_kovarna import STDLIB


def fill(c):
    c.predict("r14_q01", "advocate", ("Spis vrácený u dveří", "A brief returned at the door"),
        ("Obhájkyně si připravila náhradní číslo jednací 42. Co vytiskne podatelna pro prázdný spis?",
         "The advocate has 42 as a fallback case number. What does the registry print for an empty brief?"),
        code(r"""
            #include <stdio.h>
            int podani(int listy, int *cislo) {
                if (listy == 0) return -1;
                *cislo = listy + 10;
                return 0;
            }

            int main(void) {
                int cislo = 42;
                int stav = podani(0, &cislo);
                printf("%d %d\n", stav, cislo);
                return 0;
            }
        """), "-1 42", hints=[("Který příkaz se provede jako poslední uvnitř podani?", "Which statement executes last inside podani?")])

    podpis = "int kauce(int cena, int *vysledek)"
    oprava = """
        if (cena < 0) return -1;
        *vysledek = cena / 4;
        return 0;
    """
    c.fix("r14_q02", "recorder", ("Čtvrtina do úschovy", "A quarter held in trust"),
        ("Písař zapisuje kauci ve výši čtvrtiny ceny, zaokrouhlené dolů. Pro nezápornou cenu ji zapiš přes ukazatel vysledek a vrať 0. Záporná cena znamená −1 a původní zápis se nemění.",
         "The recorder enters a deposit of one quarter of the price, rounded down. For a non-negative price write it through vysledek and return 0. A negative price means −1 and leaves the previous entry untouched."),
        "kauce", funkce(podpis, oprava.replace("< 0", "<= 0")), funkce(podpis, oprava),
        [changed([12, [99]], [12, [3]]), changed([0, [99]], [0, [0]]),
         changed([-1, [99]], [-1, [99]], False)],
        hints=[("Nulová cena je stále platný údaj.", "A zero price is still valid.")])

    podpis = "int spis(const int *listy, int n)"
    oprava = """
        if (n <= 0) return -1;
        int *kopie = malloc(n * sizeof(int));
        if (kopie == NULL) return -2;
        for (int i = 0; i < n; i++) {
            if (listy[i] < 1) {
                free(kopie);
                return -3;
            }
            kopie[i] = listy[i];
        }
        int prvni = kopie[0];
        free(kopie);
        return prvni;
    """
    c.fix("r14_q03", "bailiff", ("List pod lavicí", "A folio under the bench"),
        ("Biřic přepisuje pořadová čísla listů do dočasné kopie. Je-li spis platný, vrať číslo prvního listu. Pro n nejvýš 0 vrať −1, při selhání alokace −2 a za libovolné číslo listu menší než 1 vrať −3. Při vadném listu zůstává kopie otevřená v paměti.",
         "The bailiff transcribes folio numbers into a temporary copy. For a valid file return the first folio number. Return −1 for n at most 0, −2 on allocation failure and −3 if any folio number is below 1. A bad folio currently leaves the copy allocated."),
        "spis", funkce(podpis, oprava.replace("                free(kopie);\n", ""), STDLIB),
        funkce(podpis, oprava, STDLIB), pripady(([[3, 5], 2], 3), ([[6, 0], 2], -3), ([[], 0], -1), ([[-2], 1], -3)),
        hints=[("Sleduj cestu, která končí uvnitř cyklu.", "Follow the path that ends inside the loop.")])

    podpis = "int poradnik(int misto, int n)"
    puvodni = """
        if (misto < 1 || misto > n) return -1;
        return misto - 1;
    """
    c.modify("r14_q04", "advocate", ("Přednost námitky", "An objection takes precedence"),
        ("Obhájkyně čísluje n svědků od 1. Funkce vrací jejich index od 0 a pro neplatné místo dřív vracela −1. Nyní vrať −2, pokud není zapsaný žádný svědek (n je 0). V ostatních případech zachovej původní chování.",
         "The advocate numbers n witnesses from 1. The function returns their zero-based index and used to give −1 for an invalid position. Now return −2 if no witnesses are registered (n is 0). Preserve the previous behaviour otherwise."),
        "poradnik", funkce(podpis, puvodni), funkce(podpis, "if (n == 0) return -2;\n" + code(puvodni)),
        pripady(([2, 4], 1), ([1, 0], -2), ([0, 3], -1), ([4, 4], 3), ([5, 4], -1)),
        hints=[("Na prázdné lavici je každé místo neplatné. Která kontrola má přednost?", "Every seat on an empty bench is invalid. Which check gets priority?")])

    podpis = "int pecet(const int *otisky, int n)"
    c.write("r14_q05", "recorder", ("Dvojí pečeť", "A duplicate seal"),
        ("Písař zabaví spis s opakovaným číslem pečeti. Čísla jsou od 1 do 8. Vrať 0 pro spis bez vad (i prázdný), −1 pro číslo mimo rozsah a −2 pro opakování. Posuzuj otisky zleva a vrať první zjištěnou vadu.",
         "The recorder impounds files with duplicate seal numbers. Numbers run from 1 to 8. Return 0 for a clean file (including an empty one), −1 for an out-of-range number and −2 for a duplicate. Inspect seals from left to right and return the first error found."),
        "pecet", funkce(podpis, "(void)otisky;\n(void)n;\nreturn 0;"),
        funkce(podpis, """
            int videne[8] = {0};
            for (int i = 0; i < n; i++) {
                int cislo = otisky[i];
                if (cislo < 1 || cislo > 8) return -1;
                if (videne[cislo - 1]) return -2;
                videne[cislo - 1] = 1;
            }
            return 0;
        """), pripady(([[1, 8, 2], 3], 0), ([[8, 1, 8, 9], 4], -2),
            ([[0, 1, 1], 3], -1), ([[], 0], 0), ([[9], 1], -1)),
        hints=[("Seznam už prošlých pečetí ti stačí držet pro osm čísel.", "You only need to track eight different seal numbers.")])

    podpis = "int ulozeno(const int *vklady, int n, int limit)"
    c.write("r14_boss", "judge", ("Zkouška: soudní úschovna", "Trial: court deposits"),
        ("Soudní správce nejdřív zkopíruje n vkladů do pracovní knihy. Každý vklad přičti k zůstatku v pořadí vstupu. První záporný vklad znamená −1, první překročení limitu znamená −2. Při selhání alokace vrať −3. Jinak vrať konečný součet, včetně 0 pro prázdnou knihu. Limit je nezáporný, pracovní kniha nesmí zůstat v paměti.",
         "The court custodian first copies n deposits into a working ledger. Add each deposit to the balance in input order. The first negative deposit means −1 and the first excess over the limit means −2. Return −3 if allocation fails. Otherwise return the final balance, including 0 for an empty ledger. The limit is non-negative and the ledger must be released."),
        "ulozeno", funkce(podpis, "(void)vklady;\n(void)n;\n(void)limit;\nreturn 0;", STDLIB),
        funkce(podpis, """
            if (n == 0) return 0;
            int *kniha = malloc(n * sizeof(int));
            if (kniha == NULL) return -3;
            for (int i = 0; i < n; i++) kniha[i] = vklady[i];
            int vysledek = 0;
            for (int i = 0; i < n; i++) {
                if (kniha[i] < 0) {
                    vysledek = -1;
                    break;
                }
                if (kniha[i] > limit - vysledek) {
                    vysledek = -2;
                    break;
                }
                vysledek += kniha[i];
            }
            free(kniha);
            return vysledek;
        """, STDLIB), pripady(([[2, 5, 3], 3, 10], 10), ([[5, 6, -1], 3, 10], -2),
            ([[5, -1, 7], 3, 10], -1), ([[], 0, 0], 0), ([[2147483647, 1], 2, 2147483647], -2)),
        hints=[("První chyba zastaví zpracování vkladů. Co se při tom stane s knihou?", "The first error stops deposit processing. What happens to the ledger then?"),
               ("Porovnej vklad se zbývajícím místem, aby součet nepřetekl.", "Compare a deposit with the remaining allowance to avoid overflowing the sum.")])

    pole(c, 14, ("Vrať horní mez pro čísla nad ní. Rovnost je platný vstup a vrací 0.",
                 "Return the upper bound when a number exceeds it. Equality is valid and returns 0."),
        "int strop(int x, int mez)", "return x >= mez ? mez : 0;", "return x > mez ? mez : 0;",
        pripady(([8, 4], 4), ([4, 4], 0), ([3, 4], 0)))
    pole(c, 14, ("Když dělitel chybí (je 0), vrať −1. Jinak vrať celočíselný podíl.",
                 "If the divisor is missing (zero), return −1. Otherwise return the integer quotient."),
        "int podil(int a, int b)", "if (a == 0) return -1;\nreturn a / b;",
        "if (b == 0) return -1;\nreturn a / b;", pripady(([8, 0], -1), ([9, 2], 4), ([0, 2], 0)))
    pole(c, 14, ("Záporné číslo odmítni kódem −1. Číslo nad 9 odmítni kódem −2, jinak vrať 0.",
                 "Reject negative numbers with code −1 and numbers above 9 with code −2. Otherwise return 0."),
        "int kontrola(int x)", "if (x < 0) return -2;\nif (x > 9) return -2;\nreturn 0;",
        "if (x < 0) return -1;\nif (x > 9) return -2;\nreturn 0;", pripady(([-1], -1), ([10], -2), ([9], 0)))
    pole(c, 14, ("Vrať poslední z n položek, prázdné pole označ −1.",
                 "Return the last of n entries, or −1 for an empty array."),
        "int konec(const int *a, int n)", "if (n == 0) return -1;\nreturn a[n];",
        "if (n == 0) return -1;\nreturn a[n - 1];", pripady(([[3, 7], 2], 7), ([[], 0], -1), ([[4], 1], 4)))
    pole(c, 14, ("Při selhání alokace vrať −1. Jinak vyhrazenou paměť vždy uvolni a vrať stav.",
                 "Return −1 if allocation fails. Otherwise always release the storage and return the status."),
        "int zavri(int stav)", "int *p = malloc(sizeof(int));\nif (!p) return -1;\nif (stav == 0) free(p);\nreturn stav;",
        "int *p = malloc(sizeof(int));\nif (!p) return -1;\nfree(p);\nreturn stav;", pripady(([0], 0), ([-3], -3), ([7], 7)), STDLIB)

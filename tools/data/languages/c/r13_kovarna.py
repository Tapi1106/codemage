"""Kovárna Paměti: životnost a vlastnictví pracovních polí."""
from kit import code
from c._ulohy import funkce, pole, pripady

STDLIB = "#include <stdlib.h>\n\n"


def fill(c):
    c.predict("r13_q01", "assayer", ("Dva otisky razidla", "Two die impressions"),
        ("Zkoušeč porovnává hmotnost původní destičky s pracovní kopií. Co ukážou obě váhy na jednom řádku?",
         "The assayer compares the weight of the original plate with that of a working copy. What do the two readings show on one line?"),
        code(r"""
            #include <stdlib.h>
            #include <stdio.h>

            int main(void) {
                int otisk = 7;
                int *kopie = malloc(sizeof(int));
                if (kopie == NULL) return 1;
                *kopie = otisk;
                *kopie += 3;
                printf("%d %d\n", otisk, *kopie);
                free(kopie);
                return 0;
            }
        """), "7 10", hints=[("Kde je uložený původní otisk?", "Where is the original impression stored?")])

    podpis = "int zhasnute(int n, int rozsvitit)"
    oprava = """
        if (n == 0) return 0;
        int *diody = calloc(n, sizeof(int));
        if (diody == NULL) return -1;
        for (int i = 0; i < rozsvitit; i++) diody[i] = 1;
        int zhasnute = 0;
        for (int i = 0; i < n; i++) {
            if (diody[i] == 0) zhasnute++;
        }
        free(diody);
        return zhasnute;
    """
    c.fix("r13_q02", "memsmith", ("Zhasnuté kontrolky", "Unlit indicators"),
        ("Na zkušební desce je n kontrolek. Rozsvítí se prvních rozsvitit (od 0 do n). Vrať počet zhasnutých, pro prázdnou desku 0 a při selhání alokace −1. Nově vyhrazená paměť musí začít nulami.",
         "The test panel has n lights. The first rozsvitit lights turn on (from 0 to n). Return the unlit count, 0 for an empty panel and −1 if allocation fails. Newly allocated storage must start with zeroes."),
        "zhasnute", funkce(podpis, oprava.replace("calloc(n,", "malloc(n *"), STDLIB),
        funkce(podpis, oprava, STDLIB), pripady(([5, 2], 3), ([4, 4], 0), ([0, 0], 0), ([3, 0], 3)),
        hints=[("Jakou hodnotu mají kontrolky, které nikdo nezapnul?", "What value do lights have if nobody turns them on?")])

    podpis = "int soucet_odlitku(const int *vahy, int n)"
    uvod = STDLIB + funkce("static int *otisk(const int *vahy, int n)", """
        int *kopie = malloc(n * sizeof(int));
        if (kopie == NULL) return NULL;
        for (int i = 0; i < n; i++) kopie[i] = vahy[i];
        return kopie;
    """) + "\n"
    oprava = """
        if (n == 0) return 0;
        int *kopie = otisk(vahy, n);
        if (kopie == NULL) return -1;
        int celkem = 0;
        for (int i = 0; i < n; i++) celkem += kopie[i];
        free(kopie);
        return celkem;
    """
    c.fix("r13_q03", "melter", ("Odlitek bez majitele", "An unclaimed casting"),
        ("Tavič váží kopie odlitků. Vrať součet n vah, pro prázdný seznam 0 a při selhání kopie −1. Pomocná funkce přenechá vyhrazenou paměť volajícímu. Při zkoušce zůstává jedna kopie v paměti.",
         "The melter weighs copies of castings. Return the sum of n weights, 0 for an empty list and −1 if copying fails. The helper hands ownership of the allocated storage to its caller. One copy remains allocated after the trial."),
        "soucet_odlitku", funkce(podpis, oprava.replace("        free(kopie);\n", ""), uvod),
        funkce(podpis, oprava, uvod), pripady(([[2, 8, 1], 3], 11), ([[5], 1], 5), ([[], 0], 0)),
        hints=[("Najdi místo, kde se kopie používá naposledy.", "Find the last use of the copy.")])

    podpis = "int velikost_rytiny(int n)"
    puvodni = """
        if (n <= 0) return 0;
        int *rytiny = malloc(n * sizeof(int));
        if (rytiny == NULL) return -1;
        for (int i = 0; i < n; i++) rytiny[i] = i + 1;
        int posledni = rytiny[n - 1];
        free(rytiny);
        return posledni;
    """
    c.modify("r13_q04", "assayer", ("Párová razidla", "Paired dies"),
        ("Zkoušeč dřív značil destičky čísly 1 až n. Teď potřebuje n sudých značek od 2 dál. Vrať poslední značku, pro n nejvýš 0 vrať 0 a při selhání alokace vrať −1.",
         "The assayer used to mark plates from 1 to n. He now wants n even marks starting at 2. Return the last mark, 0 if n is at most 0, or −1 if allocation fails."),
        "velikost_rytiny", funkce(podpis, puvodni, STDLIB),
        funkce(podpis, puvodni.replace("= i + 1;", "= 2 * (i + 1);"), STDLIB),
        pripady(([4], 8), ([7], 14), ([1], 2), ([0], 0)),
        hints=[("Rozdíl mezi dvěma značkami už není jedna.", "Successive marks are no longer one apart.")])

    podpis = "int brus(const int *kameny, int n, int o_kolik)"
    c.write("r13_q05", "jeweler", ("Brusná zkouška", "A polishing trial"),
        ("Klenotnice nechce poškodit vzorové kameny. Zkopíruj n hmotností do pracovní paměti. Od každé odečti o_kolik, výsledek má být nejméně 0. Vrať součet upravených hmotností a pracovní paměť po použití uvolni. Pro prázdnou sadu vrať 0, při selhání alokace −1.",
         "The jeweller wants to preserve the reference stones. Copy the n weights into working storage. Subtract o_kolik from each, stopping at zero. Return the new total and release the working storage once finished. Return 0 for an empty set or −1 if allocation fails."),
        "brus", funkce(podpis, "(void)kameny;\n(void)n;\n(void)o_kolik;\nreturn 0;", STDLIB),
        funkce(podpis, """
            if (n == 0) return 0;
            int *kopie = malloc(n * sizeof(int));
            if (kopie == NULL) return -1;
            for (int i = 0; i < n; i++) kopie[i] = kameny[i];
            int soucet = 0;
            for (int i = 0; i < n; i++) {
                kopie[i] -= o_kolik;
                if (kopie[i] < 0) kopie[i] = 0;
                soucet += kopie[i];
            }
            free(kopie);
            return soucet;
        """, STDLIB), pripady(([[10, 4, 8], 3, 5], 8), ([[1, 2], 2, 5], 0), ([[], 0, 1], 0), ([[4], 1, 0], 4)),
        hints=[("Vstupní pole patří klenotnici. Se svou kopií můžeš pracovat volně.", "The input belongs to the jeweller. You can work freely on your own copy.")])

    podpis = "int buben(const int *davky, int n, int mist)"
    c.write("r13_boss", "memsmith", ("Zkouška: licí buben", "Trial: the casting drum"),
        ("Buben má mist prázdných komor. Nejdřív ověř, že má aspoň jednu, jinak vrať −1. Nezáporné dávky přičítej k obsahu komor po řadě. Po poslední komoře pokračuj zase v první. Vrať největší konečnou hmotnost komory, nebo 0, pokud nepřišla žádná dávka. Při selhání alokace vrať −1 a pracovní paměť po použití uvolni.",
         "The drum has mist empty chambers. First check there is at least one, or return −1. Add the non-negative batches to the chambers in order, wrapping to the first after the last. Return the heaviest final chamber weight, or 0 if there were no batches. Return −1 if allocation fails and release working storage after use."),
        "buben", funkce(podpis, "(void)davky;\n(void)n;\n(void)mist;\nreturn 0;", STDLIB),
        funkce(podpis, """
            if (mist < 1) return -1;
            if (n == 0) return 0;
            int *komory = calloc(mist, sizeof(int));
            if (komory == NULL) return -1;
            for (int i = 0; i < n; i++) komory[i % mist] += davky[i];
            int nejvic = 0;
            for (int i = 0; i < mist; i++) {
                if (komory[i] > nejvic) nejvic = komory[i];
            }
            free(komory);
            return nejvic;
        """, STDLIB), pripady(([[3, 2, 7, 9], 4, 3], 12), ([[4, 9, 3, 8], 4, 2], 17),
            ([[], 0, 2], 0), ([[9], 1, 0], -1), ([[], 0, 0], -1), ([[4, 2], 2, 1], 6)),
        hints=[("Po poslední komoře se číslování opakuje.", "Chamber numbers repeat after the final chamber."),
               ("Rozliš, kdo dodal vstupní data, a kdo vlastní komory.", "Distinguish who supplied the inputs from who owns the chambers.")])

    pole(c, 13, ("Zkoušeč potřebuje číslo razidla. Funkce má přečíst číslo z pomocného otisku, paměť uvolnit právě jednou a vrátit přečtenou hodnotu. Při selhání alokace vrať −1.",
                 "The assayer needs the die number. Read the number from the working impression, release its storage exactly once and return the value read. Return −1 if allocation fails."),
        "int razidlo(int cislo)", "int *otisk = malloc(sizeof(int));\nif (!otisk) return -1;\n*otisk = cislo;\nint vysledek = *otisk;\nfree(otisk);\nfree(otisk);\nreturn vysledek;",
        "int *otisk = malloc(sizeof(int));\nif (!otisk) return -1;\n*otisk = cislo;\nint vysledek = *otisk;\nfree(otisk);\nreturn vysledek;",
        pripady(([6], 6), ([2], 2), ([0], 0)), STDLIB)
    pole(c, 13, ("Zkušební deska potřebuje n nulovaných hodnot typu int, kde n je kladné. Vrať hodnotu poslední kontrolky a paměť uvolni. Při selhání alokace vrať −1. Program teď vyhradí příliš málo bajtů.",
                 "The test panel needs n zero-initialised int values, where n is positive. Return the last reading and release the storage. Return −1 if allocation fails. At present the program allocates too few bytes."),
        "int nula(int n)", "int *p = calloc(n, sizeof(char));\nif (!p) return -1;\nint x = p[n - 1];\nfree(p);\nreturn x;",
        "int *p = calloc(n, sizeof(int));\nif (!p) return -1;\nint x = p[n - 1];\nfree(p);\nreturn x;",
        pripady(([2], 0), ([5], 0), ([1], 0)), STDLIB)
    pole(c, 13, ("Po uložení značky ji přečti ještě před uvolněním paměti. Při selhání vrať −1.",
                 "Read the stored mark before releasing the storage. Return −1 on failure."),
        "int znacka(int x)", "int *p = malloc(sizeof(int));\nif (!p) return -1;\n*p = x; free(p);\nreturn *p;",
        "int *p = malloc(sizeof(int));\nif (!p) return -1;\n*p = x; int znacka = *p;\nfree(p); return znacka;",
        pripady(([3], 3), ([9], 9), ([-6], -6)), STDLIB)
    pole(c, 13, ("Vrať rozdíl hodnot původního čísla a kopie zvětšené o 1.",
                 "Return the difference between the original number and the copy increased by 1."),
        "int rozdil(int x)", "int *kopie = &x;\n(*kopie)++;\nreturn x - *kopie;",
        "int kopie = x;\nkopie++;\nreturn x - kopie;", pripady(([5], -1), ([0], -1), ([-5], -1)))
    pole(c, 13, ("Vrať počet bajtů pro n prvků typu double.",
                 "Return how many bytes n values of type double need."),
        "int bajty(int n)", "return n * sizeof(char);", "return n * sizeof(double);",
        pripady(([2], 16), ([5], 40), ([0], 0)))

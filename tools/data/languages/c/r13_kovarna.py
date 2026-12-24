"""Kovárna Paměti: životnost a vlastnictví pracovních polí."""
from kit import code
from c._ulohy import funkce, pole, pripady

STDLIB = "#include <stdlib.h>\n\n"


def fill(c):
    c.predict("r13_q01", "assayer", ("Dva otisky razidla", "Two die impressions"),
        ("Puncíř porovnává otisk z původní destičky s pracovní kopií. Co ukážou obě váhy na jednom řádku?",
         "The assayer compares the mark on the original plate with a working copy. What do the two readings show on one line?"),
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
        ("Puncíř dřív značil destičky čísly 1 až n a vracel poslední značku. Teď potřebuje jen sudé značky od 2 dál. Vrať poslední značku, pro n nejvýš 0 vrať 0 a při selhání alokace −1.",
         "The assayer used to mark plates from 1 to n and return the last mark. Now he wants even marks starting at 2. Return the last mark, 0 for n at most 0 and −1 if allocation fails."),
        "velikost_rytiny", funkce(podpis, puvodni, STDLIB),
        funkce(podpis, puvodni.replace("= i + 1;", "= 2 * (i + 1);"), STDLIB),
        pripady(([4], 8), ([7], 14), ([1], 2), ([0], 0)),
        hints=[("Rozdíl mezi dvěma značkami už není jedna.", "Successive marks are no longer one apart.")])

    podpis = "int brus(const int *kameny, int n, int o_kolik)"
    c.write("r13_q05", "jeweler", ("Brusná zkouška", "A polishing trial"),
        ("Klenotnice nechce poškodit vzorové kameny. Zkopíruj n hmotností do vlastní paměti, od každé odečti o_kolik, nejméně však na 0. Vrať součet upravených hmotností. Prázdná sada dá 0, selhání alokace −1.",
         "The jeweller wants to preserve the reference stones. Copy n weights into your own storage and subtract o_kolik from each, down to a minimum of 0. Return their new total. An empty set gives 0 and allocation failure gives −1."),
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
        ("Buben má mist prázdných komor. Dávky přidávej postupně do komor, po poslední pokračuj zase v první. Dávka se přičte k obsahu komory. Vrať největší konečnou hmotnost komory. Dávky jsou nezáporné, prázdný vstup dá 0, pro mist menší než 1 nebo selhání alokace vrať −1.",
         "The drum has mist empty chambers. Add each batch to the next chamber, wrapping to the first after the last. Each batch adds to the chamber's contents. Return the heaviest final chamber weight. Batches are non-negative, empty input gives 0, and a chamber count below 1 or allocation failure gives −1."),
        "buben", funkce(podpis, "(void)davky;\n(void)n;\n(void)mist;\nreturn 0;", STDLIB),
        funkce(podpis, """
            if (mist < 1) return -1;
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
            ([[], 0, 2], 0), ([[9], 1, 0], -1), ([[4, 2], 2, 1], 6)),
        hints=[("Po poslední komoře se číslování opakuje.", "Chamber numbers repeat after the final chamber."),
               ("Rozliš, kdo dodal vstupní data, a kdo vlastní komory.", "Distinguish who supplied the inputs from who owns the chambers.")])

    pole(c, 13, ("Uvolni pomocný otisk dřív, než vrátíš číslo razidla.", "Release the scratch impression before returning the die number."),
        "int razidlo(int cislo)", "int *otisk = malloc(sizeof(int));\nif (!otisk) return -1;\n*otisk = cislo;\nreturn *otisk;",
        "int *otisk = malloc(sizeof(int));\nif (!otisk) return -1;\nfree(otisk);\nreturn cislo;",
        pripady(([6], 6), ([2], 2), ([0], 0)), STDLIB)
    pole(c, 13, ("Vrať první hodnotu nulovaného pracovního pole o n prvcích, n je kladné. Při selhání vrať −1.",
                 "Return the first value in a zeroed scratch array of positive length n. Return −1 on failure."),
        "int nula(int n)", "int *p = malloc(n * sizeof(int));\nif (!p) return -1;\nint x = p[0]; free(p);\nreturn x;",
        "int *p = calloc(n, sizeof(int));\nif (!p) return -1;\nint x = p[0]; free(p);\nreturn x;",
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

"""Evidence Rady: příjem, slučování a úplný přehled zakázek."""
from kit import changed, code, io
from c._ulohy import funkce, pole, pripady

ZAKAZKA = """
typedef struct {
    int cislo;
    int kusy;
} Zakazka;

"""
PRIJEM_START = """
    if (cislo < 1) return -1;
    cil->cislo = cislo;
    cil->kusy = kusy;
    return 0;
"""
PRIJEM = PRIJEM_START.replace("    cil->cislo", "    if (kusy < 1 || kusy > 100) return -2;\n    cil->cislo")
SLOUCENI = """
    for (int i = 0; i < pocet; i++) {
        if (kniha[i].cislo == nova.cislo) {
            kniha[i].kusy += nova.kusy;
            return pocet;
        }
    }
    if (pocet == kapacita) return -1;
    kniha[pocet] = nova;
    return pocet + 1;
"""


def fill(c):
    prijem = "int prijem(Zakazka *cil, int cislo, int kusy)"
    uvod = ZAKAZKA + funkce(prijem, PRIJEM)
    podpis = "Zakazka opis(int cislo, int kusy)"
    kontrola = """
        Zakazka zaznam = {0, 0};
        int stav = prijem(&zaznam, cislo, kusy);
        if (stav != 0) zaznam.cislo = stav;
        return zaznam;
    """
    c.fix("r17_q01", "grandmaster", ("Evidence Rady I: příjem zakázky", "Council ledger I: receiving an order"),
        ("Příjem zapisuje kladné číslo zakázky a 1 až 100 kusů. Pro neplatné číslo vrátí −1, pro neplatný počet −2. Při chybě nesmí přepsat záznam. Oprav prijem. Zkušební funkce opis z platného příjmu vrací záznam, při chybě místo čísla zakázky uvede její kód.",
         "Intake records a positive order number and 1 to 100 units. It returns −1 for an invalid number and −2 for an invalid quantity. It must leave the record alone on error. Fix prijem. The trial function opis returns a record on success and puts the error code in the order number field on failure."),
        "opis", funkce(podpis, kontrola, ZAKAZKA + funkce(prijem, PRIJEM_START)),
        funkce(podpis, kontrola, uvod),
        pripady(([12, 8], {"cislo": 12, "kusy": 8}), ([12, 101], {"cislo": -2, "kusy": 0}),
                ([0, 0], {"cislo": -1, "kusy": 0}), ([4, 100], {"cislo": 4, "kusy": 100}),
                ([4, 0], {"cislo": -2, "kusy": 0})),
        hints=[("Které kontroly musí proběhnout před prvním zápisem do cíle?", "Which checks must happen before the first write to the destination?")])

    slouceni = "int pridej(Zakazka *kniha, int pocet, int kapacita, Zakazka nova)"
    podpis = "int prijmi_do_knihy(Zakazka *kniha, int kapacita, int pocet, int cislo, int kusy)"
    kontrola = """
        Zakazka nova = {0, 0};
        if (prijem(&nova, cislo, kusy) != 0) return -2;
        return pridej(kniha, pocet, kapacita, nova);
    """
    puvodni = """
        if (pocet == kapacita) return -1;
        kniha[pocet] = nova;
        return pocet + 1;
    """
    c.modify("r17_q02", "artisan", ("Evidence Rady II: přídavek k zakázce", "Council ledger II: adding to an order"),
        ("Kniha už přijímá nové zakázky. Pokud v ní stejné číslo už je, přičti kusy ke stávající položce a vrať stejný počet záznamů, i když je plno. Při úspěšném vložení nové zakázky vrať vyšší počet, při plné knize −1 a při neplatné zakázce −2. Uprav pridej. V knize je prvních pocet záznamů obsazených.",
         "The ledger already takes new orders. If an order number already exists, add the units to that entry and return the same record count, even when full. On a successful new order return the increased count, on a full ledger −1 and on invalid input −2. Change pridej. The first pocet entries in the ledger are occupied."),
        "prijmi_do_knihy", funkce(podpis, kontrola, uvod + funkce(slouceni, puvodni)),
        funkce(podpis, kontrola, uvod + funkce(slouceni, SLOUCENI)),
        pripady(([[{"cislo": 7, "kusy": 12}], 1, 1, 7, 3], 1),
                ([[{"cislo": 7, "kusy": 12}, {"cislo": 0, "kusy": 0}], 2, 1, 8, 3], 2),
                ([[{"cislo": 7, "kusy": 12}], 1, 1, 8, 3], -1),
                ([[{"cislo": 7, "kusy": 12}], 1, 1, 7, 0], -2))
        + [changed([[{"cislo": 7, "kusy": 12}], 1, 1, 7, 5],
                   [[{"cislo": 7, "kusy": 17}], 1, 1, 7, 5], False)],
        hints=[("Plná kniha pořád dovoluje dopsat kusy do existujícího řádku.", "A full ledger still has room to amend an existing entry.")])

    uvod = "#include <stdio.h>\n#include <stdlib.h>\n" + uvod + funkce(slouceni, SLOUCENI)
    c.program("r17_boss", "grandmaster", ("Evidence Rady III: uzávěrka knihy", "Council ledger III: closing the books"),
        ("Načti kapacitu knihy od 0 do 30 a počet podání od 0 do 100. Pak načti dvojice číslo zakázky a kusy. Platné podání má kladné číslo a 1 až 100 kusů. Neplatné podání nebo novou zakázku bez místa započítej mezi odmítnuté. Už přijaté zakázky vždy slučuj. Vypiš po řádcích číslo, mezeru a počet kusů v pořadí prvního přijetí. Na poslední řádek vypiš 'odmitnuto ' a počet odmítnutých. Při selhání alokace vypiš 'chyba'.",
         "Read the ledger capacity (0 to 30) and submission count (0 to 100). Then read order number and quantity pairs. A valid submission has a positive number and 1 to 100 units. Count invalid submissions and new orders without space as rejected. Always merge entries for orders already accepted. Print the order number, space and unit count in first-accepted order, one per line. End with 'odmitnuto ' and the rejected count. Print 'chyba' if allocation fails."),
        uvod + funkce("int main(void)", "return 0;"),
        uvod + code(r"""
            int main(void) {
                int kapacita, podani;
                if (scanf("%d %d", &kapacita, &podani) != 2) return 1;
                Zakazka *kniha = NULL;
                if (kapacita > 0) {
                    kniha = malloc(kapacita * sizeof(Zakazka));
                    if (kniha == NULL) {
                        puts("chyba");
                        return 1;
                    }
                }
                int pocet = 0;
                int odmitnuto = 0;
                for (int i = 0; i < podani; i++) {
                    int cislo, kusy;
                    if (scanf("%d %d", &cislo, &kusy) != 2) break;
                    Zakazka nova = {0, 0};
                    if (prijem(&nova, cislo, kusy) != 0) {
                        odmitnuto++;
                        continue;
                    }
                    int novy_pocet = pridej(kniha, pocet, kapacita, nova);
                    if (novy_pocet < 0) odmitnuto++;
                    else pocet = novy_pocet;
                }
                for (int i = 0; i < pocet; i++) {
                    printf("%d %d\n", kniha[i].cislo, kniha[i].kusy);
                }
                printf("odmitnuto %d\n", odmitnuto);
                free(kniha);
                return 0;
            }
        """),
        [io("2 5\n9 8\n3 2\n9 4\n8 1\n3 5\n", "9 12\n3 7\nodmitnuto 1\n"),
         io("2 3\n3 101\n1 2\n3 5\n", "1 2\n3 5\nodmitnuto 1\n"),
         io("0 2\n4 1\n7 2\n", "odmitnuto 2\n", False),
         io("3 0\n", "odmitnuto 0\n", False),
         io("1 3\n0 10\n7 100\n7 1\n", "7 101\nodmitnuto 1\n", False)],
        after=["r17_q01", "r17_q02"],
        hints=[("Jeden průchod vstupem rozhoduje o přijetí. Další průchod knihou až nakonec tiskne.", "One pass through the input decides acceptance. A final pass through the ledger prints the report."),
               ("Pomocné funkce už rozlišují neplatný vstup a plnou knihu. Nový počet platí jen při úspěchu.", "The helpers already distinguish invalid input from a full ledger. Keep the new count only on success.")])

    pole(c, 17, ("Prázdný záznam má číslo 0. Vrať 1 pro obsazený záznam.",
                 "An empty entry has number 0. Return 1 for an occupied entry."),
        "int obsazeno(Zakazka z)", "return z.kusy != 0;", "return z.cislo != 0;",
        pripady(([{"cislo": 7, "kusy": 0}], 1), ([{"cislo": 0, "kusy": 0}], 0), ([{"cislo": 1, "kusy": 2}], 1)), ZAKAZKA)
    pole(c, 17, ("Přidej počet kusů ke správnému poli zakázky a vrať změněný záznam.",
                 "Add the unit count to the correct order field and return the amended record."),
        "Zakazka dopis(Zakazka z, int kusy)", "z.cislo += kusy;\nreturn z;", "z.kusy += kusy;\nreturn z;",
        pripady(([{"cislo": 8, "kusy": 2}, 3], {"cislo": 8, "kusy": 5}),
                ([{"cislo": 4, "kusy": 10}, 6], {"cislo": 4, "kusy": 16}),
                ([{"cislo": 1, "kusy": 1}, 0], {"cislo": 1, "kusy": 1})), ZAKAZKA)
    pole(c, 17, ("Vrať počet volných míst, nejméně však 0.", "Return the number of available slots, with a minimum of 0."),
        "int volno(int kapacita, int pocet)", "return kapacita - pocet;",
        "return pocet < kapacita ? kapacita - pocet : 0;", pripady(([5, 2], 3), ([2, 3], 0), ([1, 1], 0)))
    pole(c, 17, ("Pro číslo zakázky menší než 1 vrať −1, jinak 0.",
                 "Return −1 for an order number below 1, otherwise 0."),
        "int over_cislo(int x)", "return x < 0 ? -1 : 0;", "return x < 1 ? -1 : 0;",
        pripady(([0], -1), ([1], 0), ([-3], -1)))
    pole(c, 17, ("Sečti kusy prvních n záznamů. Prázdná kniha dává 0.",
                 "Sum the unit counts of the first n records. An empty ledger gives 0."),
        "int kusu(const Zakazka *kniha, int n)", "int s = 0;\nfor (int i = 0; i < n; i++) s += kniha[i].cislo;\nreturn s;",
        "int s = 0;\nfor (int i = 0; i < n; i++) s += kniha[i].kusy;\nreturn s;",
        pripady(([[{"cislo": 9, "kusy": 3}, {"cislo": 8, "kusy": 2}], 2], 5), ([[], 0], 0),
                ([[{"cislo": 1, "kusy": 7}], 1], 7)), ZAKAZKA)

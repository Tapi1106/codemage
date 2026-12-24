"""Dílna: opravy, kroky výpočtu a testy proti chybným verzím."""
from kit import code
from c._ulohy import funkce, pole, pripady


def zkouska(c, id, giver, title, story, verze, hint):
    """Prověř stejná měření správné součástky a jejích vadných variant."""
    podpis = "int testy(const int *mereni, int n)"
    spravne, *vadne = verze
    podminky = [f"mereni[{i}] == {x}" for i, x in enumerate(spravne)]
    solution = f"assert(n == {len(spravne)});\nreturn " + " && ".join(podminky) + ";"
    tests = pripady(([spravne, len(spravne)], 1), *[([v, len(v)], 0) for v in vadne])
    c.write(id, giver, title, story, "testy",
        funkce(podpis, "(void)mereni;\n(void)n;\nreturn 1;", "#include <assert.h>\n\n"),
        funkce(podpis, solution, "#include <assert.h>\n\n"), tests, hints=[hint])


def fill(c):
    c.predict("r15_q01", "tester", ("Stopy po leštidle", "Traces of polish"),
        ("Zkušebnice přidala do programu kontrolní výpisy. Na kolika řádcích se objeví číslo a v jakém pořadí?",
         "The tester added diagnostic prints. How many lines contain a number, and in which order?"),
        code(r"""
            #include <stdio.h>
            int main(void) {
                int zasoba = 10;
                for (int i = 1; i < 4; i++) {
                    if (i == 2) continue;
                    zasoba -= i;
                    printf("%d\n", zasoba);
                }
                return 0;
            }
        """), "9\n6", hints=[("Příkaz continue přeskočí zbytek právě probíhajícího průchodu.", "continue skips the rest of the current iteration.")])

    podpis = "int zarez(const int *zarezy, int n, int pozice)"
    oprava = """
        if (pozice < 0 || pozice >= n) return -1;
        return zarezy[pozice];
    """
    c.fix("r15_q02", "inspector", ("Vedle posledního zářezu", "Beyond the last notch"),
        ("Inspektor čte hodnoty zářezů podle pozice od 0. Pro pozici před prvním nebo za posledním vrať −1. Při zkoušce s jedním zářezem a pozicí 1 program čte mimo pole.",
         "The inspector reads notches by position starting at 0. Return −1 before the first or after the last notch. With one notch and position 1 the program reads out of bounds."),
        "zarez", funkce(podpis, oprava.replace(">= n", "> n")), funkce(podpis, oprava),
        pripady(([[8], 1, 1], -1), ([[4, 6], 2, 1], 6), ([[], 0, 0], -1), ([[3], 1, -1], -1)),
        hints=[("Nakresli dva zářezy a napiš jejich platné indexy.", "Draw two notches and label their valid indices.")])

    podpis = "int beh(const int *tlaky, int n, int mez)"
    oprava = """
        int bezpecne = 0;
        for (int i = 0; i < n; i++) {
            if (tlaky[i] > mez) break;
            bezpecne++;
        }
        return bezpecne;
    """
    c.fix("r15_q03", "mechanic", ("Tlak po poruše", "Pressure after a fault"),
        ("Mechanik u první hodnoty nad mezí stroj vypne. Vrať počet odečtů před vypnutím. Odečet rovný mezi ještě projde. Prázdný záznam dá 0. Program teď započítává i některé odečty ze stroje, který už měl stát.",
         "The mechanic switches the machine off at the first reading above the limit. Return the number of readings before shut-off. A reading equal to the limit is safe. An empty log gives 0. The program currently counts some readings after the machine should have stopped."),
        "beh", funkce(podpis, oprava.replace("break;", "continue;")), funkce(podpis, oprava),
        pripady(([[3, 5, 6, 2], 4, 5], 2), ([[4, 5], 2, 5], 2), ([[], 0, 5], 0), ([[6, 1], 2, 5], 0)),
        hints=[("Co se má stát se zbytkem cyklu, když se stroj vypne?", "What should happen to the remaining loop once the machine shuts down?")])

    zkouska(c, "r15_q04", "tester", ("Zkoušečka spojky", "Testing the clutch"),
        ("Spojka sepne (vrátí 1), když páka dosáhne aspoň 3 dílků a pojistka je zavřená. Jinak vrací 0. Dostaneš tři výstupy: páka 3 a zavřeno, páka 4 a otevřeno, páka 2 a zavřeno. Vrať 1, pokud sedí všechny výstupy, jinak 0.",
         "The clutch engages (returns 1) when the lever reaches at least 3 marks and the latch is closed. Otherwise it returns 0. You get three outputs: lever 3 and closed, lever 4 and open, lever 2 and closed. Return 1 if every output matches, otherwise 0."),
        [[1, 0, 0], [0, 0, 0], [1, 1, 0]],
        ("Hledej dvojici vstupů, která odliší správný stroj od každého rozbitého.", "Find inputs that distinguish the good machine from each faulty one."))

    podpis = "int kalibrace(const int *mereni, int n)"
    puvodni = """
        if (n == 0) return 0;
        int soucet = 0;
        for (int i = 0; i < n; i++) soucet += mereni[i];
        return soucet / n;
    """
    c.modify("r15_q05", "inspector", ("Průměr bez značek výpadku", "An average without dropout markers"),
        ("Při kalibraci jsou měření nezáporná, značka −1 znamená výpadek. Starý výpočet bere i výpadky. Uprav ho, aby vracel celočíselný průměr jen provedených měření, včetně nul. Pokud žádné neproběhlo, vrať 0.",
         "Calibration readings are non-negative, and −1 marks a dropout. The old calculation includes dropouts. Make it return the integer mean of actual readings, including zeroes. If there are no readings, return 0."),
        "kalibrace", funkce(podpis, puvodni),
        funkce(podpis, """
            int soucet = 0;
            int platnych = 0;
            for (int i = 0; i < n; i++) {
                if (mereni[i] >= 0) {
                    soucet += mereni[i];
                    platnych++;
                }
            }
            return platnych == 0 ? 0 : soucet / platnych;
        """), pripady(([[6, -1, 9], 3], 7), ([[0, -1, 8], 3], 4), ([[-1, -1], 2], 0), ([[], 0], 0)),
        hints=[("Počet provedených měření už není vždy n.", "The actual reading count is no longer always n.")])

    podpis = "int otacky(int n)"
    c.fix("r15_q06", "toolmaster", ("První úplná otáčka", "The first full revolution"),
        ("Na stupnici je 24 rysek. Vrať číslo rysky po n krocích vpřed, indexy jsou 0 až 23. Když se nástroj vrátí na začátek stupnice, očekáváme opět 0.",
         "The dial has 24 marks. Return the mark reached after n forward steps. Indices run from 0 to 23. When the tool returns to the start, expect 0 again."),
        "otacky", funkce(podpis, "return n / 24;"), funkce(podpis, "return n % 24;"),
        pripady(([24], 0), ([26], 2), ([23], 23), ([0], 0), ([72], 0)),
        hints=[("Kolik kroků zbývá po odečtení celých otáček?", "How many steps remain after all full revolutions?")])

    zkouska(c, "r15_q07", "mechanic", ("Testy vozíku u dorazu", "Testing a cart at the stop"),
        ("Vozík má pozice 0 až 12. Při přejetí některého dorazu na něm zůstane. Dostaneš tři zapsané pozice: ze 4 o 3 vpřed, z 1 o 3 zpět a z 11 o 5 vpřed. Vrať 1, pokud sedí všechny tři pozice, jinak 0.",
         "The cart has positions 0 to 12 and remains at a stop if it would otherwise overrun. You receive three recorded positions: from 4 moving 3 forward, from 1 moving 3 back and from 11 moving 5 forward. Return 1 if all three match, otherwise 0."),
        [[7, 0, 12], [7, -2, 12], [7, 0, 16]],
        ("Vstup před dorazem a vstup za dorazem nejsou stejná větev.", "An input just before a stop and one beyond it do not exercise the same branch."))

    zkouska(c, "r15_boss", "toolmaster", ("Zkouška: tři režimy zdvihu", "Trial: three lift modes"),
        ("Prázdná dávka potřebuje 0 zdvihů, záporná hmotnost nebo hmotnost přes 12 dává kód −1. Platná dávka potřebuje jeden zdvih na každé započaté 4 jednotky. Dostaneš výstupy váhy pro dávky 0, 12, 13, −1 a 5, v tomto pořadí. Vrať 1, jen pokud sedí všechny výstupy. Jinak vrať 0.",
         "An empty batch needs 0 lifts. A negative weight or a weight over 12 gives code −1. A valid batch needs one lift per started group of 4 units. You get the scale outputs for 0, 12, 13, −1 and 5, in that order. Return 1 only if all outputs match. Otherwise return 0."),
        [[0, 3, -1, -1, 2], [0, -1, -1, -1, 2], [0, 3, -1, -1, 1], [0, 3, 4, -1, 2]],
        ("Kdy vyjde zaokrouhlení dolů stejně jako zaokrouhlení nahoru?", "When does rounding down agree with rounding up?"))

    pole(c, 15, ("Přečti první prvek, jen pokud pole není prázdné. Jinak vrať −1.",
                 "Read the first value only if the array is non-empty. Otherwise return −1."),
        "int prvni(const int *a, int n)", "if (n < 0) return -1;\nreturn a[0];", "if (n <= 0) return -1;\nreturn a[0];",
        pripady(([[3], 1], 3), ([[], 0], -1), ([[0, 4], 2], 0)))
    pole(c, 15, ("Sečti právě n hodnot. Prázdné pole má součet 0.",
                 "Sum exactly n values. An empty array sums to 0."),
        "int soucet(const int *a, int n)", "int s = 0;\nfor (int i = 1; i < n; i++) s += a[i];\nreturn s;",
        "int s = 0;\nfor (int i = 0; i < n; i++) s += a[i];\nreturn s;",
        pripady(([[3, 4], 2], 7), ([[6], 1], 6), ([[], 0], 0)))
    pole(c, 15, ("Vrať 1 právě pro ručičku uvnitř rozsahu 2 až 8 včetně.",
                 "Return 1 only for a needle reading in the inclusive range 2 to 8."),
        "int rozsah(int x)", "return x >= 2 || x <= 8;", "return x >= 2 && x <= 8;",
        pripady(([1], 0), ([2], 1), ([8], 1), ([9], 0)))
    pole(c, 15, ("Najdi první výskyt čísla 0 mezi n hodnotami, pokud chybí, vrať −1.",
                 "Find the first occurrence of 0 among n values, or return −1 if absent."),
        "int zavada(const int *a, int n)", "for (int i = 0; i < n; i++) if (a[i] != 0) return i;\nreturn -1;",
        "for (int i = 0; i < n; i++) if (a[i] == 0) return i;\nreturn -1;",
        pripady(([[4, 0, 0], 3], 1), ([[2, 4], 2], -1), ([[], 0], -1)))
    pole(c, 15, ("Vrať menší ze dvou odečtů. Stejné odečty vrať beze změny.",
                 "Return the smaller of two readings. Return equal readings unchanged."),
        "int mensi(int a, int b)", "return a < b ? b : a;", "return a < b ? a : b;",
        pripady(([3, 6], 3), ([9, -3], -3), ([4, 4], 4)))

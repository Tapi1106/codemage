"""C, oblast 8: Algoritmická Věž. Ukazatele na funkci, vlastní řazení a půlení intervalu."""
from kit import changed, code, hide, show


def fill(c):
    c.demo("r8_d1", "archmage", ("Ukázka: funkce jako hodnota", "Demo: a function as a value"),
        ("Spusť program. int (*kouzlo)(int) je proměnná, která ukazuje na funkci. qsort z <stdlib.h> seřadí pole a o pořadí rozhodne porovnávací funkce, kterou mu předáš.",
         "Run the program. int (*kouzlo)(int) is a variable pointing at a function. qsort from <stdlib.h> sorts an array and the comparison function you pass it decides the order."),
        code(r"""
            #include <stdio.h>
            #include <stdlib.h>

            int zdvoj(int x) {
                return x * 2;
            }

            int vzestupne(const void *a, const void *b) {
                int x = *(const int *)a;
                int y = *(const int *)b;
                return (x > y) - (x < y);
            }

            int main(void) {
                int (*kouzlo)(int) = zdvoj;
                printf("%d\n", kouzlo(21));
                int runy[4] = {4, 1, 3, 2};
                qsort(runy, 4, sizeof(int), vzestupne);
                for (int i = 0; i < 4; i++) {
                    printf("%d\n", runy[i]);
                }
                return 0;
            }
        """))

    c.predict("r8_q01", "apprentice", ("Předpověz: kouzlo, které se mění", "Predict: the changing spell"),
        ("Učeň přepíná, na kterou funkci ukazatel míří. Co program vypíše?",
         "The apprentice switches which function the pointer refers to. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int zdvoj(int x) {
                return x * 2;
            }

            int pridej_tri(int x) {
                return x + 3;
            }

            int main(void) {
                int (*kouzlo)(int) = zdvoj;
                printf("%d\n", kouzlo(4));
                kouzlo = pridej_tri;
                printf("%d\n", kouzlo(4));
                printf("%d\n", kouzlo(kouzlo(1)));
                return 0;
            }
        """), "8\n7\n7",
        hints=[("U každého volání si řekni, na kterou funkci kouzlo právě ukazuje.", "At every call say which function kouzlo points at right now."),
               ("Vnitřní volání se spočítá první a jeho výsledek jde dovnitř vnějšího.", "The inner call is computed first and its result goes into the outer one.")])

    c.write("r8_q02", "enchanter", ("Napiš: kouzlo několikrát za sebou", "Write: a spell repeated"),
        ("Zaklínačka chce opakovaně použít zvolenou funkci, pokaždé na výsledek předchozího kroku. Dopiš opakuj. Vstupy jsou ukazatel na funkci, počáteční číslo a počet opakování. Při nule vrať počáteční číslo. Funkci zkouska nech beze změny.",
         "The enchantress wants to apply a chosen function repeatedly, each time to the previous result. Complete opakuj. Its inputs are a function pointer, a starting number and a repeat count. With zero repetitions return the starting number. Leave zkouska unchanged."),
        entry="zkouska",
        starter=code("""
            int ctyrikrat(int x) {
                return x * 4;
            }

            int opakuj(int (*kouzlo)(int), int x, int kolikrat) {
                return x;
            }

            int zkouska(int x, int kolikrat) {
                return opakuj(ctyrikrat, x, kolikrat);
            }
        """),
        solution=code("""
            int ctyrikrat(int x) {
                return x * 4;
            }

            int opakuj(int (*kouzlo)(int), int x, int kolikrat) {
                for (int i = 0; i < kolikrat; i++) {
                    x = kouzlo(x);
                }
                return x;
            }

            int zkouska(int x, int kolikrat) {
                return opakuj(ctyrikrat, x, kolikrat);
            }
        """),
        tests=[show([1, 2], 16), show([3, 1], 12), show([2, 3], 128), hide([5, 0], 5, "žádné opakování"), hide([0, 4], 0, "nula zůstane nulou")],
        hints=[("Uvnitř opakuj se ukazatel volá stejně jako obyčejná funkce.", "Inside opakuj the pointer is called just like an ordinary function."),
               ("Každé kolo vezme výsledek minulého a uloží ho zpátky do x.", "Every round takes the last result and stores it back into x.")])

    c.fix("r8_q03", "apprentice", ("Oprav: lahve v regálu", "Fix: bottles on the shelf"),
        ("Učeň řadí lahve podle obsahu od nejmenší. Program ale sahá za konec pole. Najdi chybu v mezích cyklů.",
         "The apprentice sorts bottles by content from the smallest. But the program reaches past the end of the array. Find the mistake in the loop bounds."),
        entry="serad",
        starter=code("""
            void serad(int *lahve, int pocet) {
                for (int i = 0; i < pocet - 1; i++) {
                    for (int j = 0; j < pocet - i; j++) {
                        if (lahve[j] > lahve[j + 1]) {
                            int t = lahve[j];
                            lahve[j] = lahve[j + 1];
                            lahve[j + 1] = t;
                        }
                    }
                }
            }
        """),
        solution=code("""
            void serad(int *lahve, int pocet) {
                for (int i = 0; i < pocet - 1; i++) {
                    for (int j = 0; j < pocet - 1 - i; j++) {
                        if (lahve[j] > lahve[j + 1]) {
                            int t = lahve[j];
                            lahve[j] = lahve[j + 1];
                            lahve[j + 1] = t;
                        }
                    }
                }
            }
        """),
        tests=[changed([[3, 1, 2], 3], [[1, 2, 3], 3]), changed([[5, 4, 3, 2, 1], 5], [[1, 2, 3, 4, 5], 5]), changed([[2, 2, 1], 3], [[1, 2, 2], 3], False), changed([[7], 1], [[7], 1], False), changed([[], 0], [[], 0], False)],
        hints=[("Uvnitř se čte i soused lahve[j + 1]. Jaké je největší j?", "The loop also reads the neighbour lahve[j + 1]. What is the largest j?"),
               ("Když čteš o jedno místo dál, cyklus musí skončit o jedno místo dřív.", "If you read one slot further, the loop must stop one slot earlier.")])

    c.predict("r8_q04", "golemsmith", ("Předpověz: tabulka úkonů golema", "Predict: the golem's table of tasks"),
        ("Kovář golemů dal ukazatele na funkce do pole a přes index vybírá úkon. typedef dává typu ukazatele krátké jméno. Co program vypíše?",
         "The golemsmith put function pointers into an array and picks a task by index. typedef gives the pointer type a short name. What does the program print?"),
        code(r"""
            #include <stdio.h>

            typedef int (*Ukon)(int);

            int kovej(int x) {
                return x + 10;
            }

            int lesti(int x) {
                return x * 2;
            }

            int chlad(int x) {
                return x - 4;
            }

            int main(void) {
                Ukon ukony[3] = {kovej, lesti, chlad};
                int golem = 5;
                for (int i = 0; i < 3; i++) {
                    golem = ukony[i](golem);
                    printf("%d\n", golem);
                }
                return 0;
            }
        """), "15\n30\n26",
        hints=[("Výsledek jednoho úkonu jde jako vstup do dalšího.", "The result of one task is the input of the next."),
               ("ukony[i] vybere funkci a závorky za ní ji zavolají.", "ukony[i] picks a function and the brackets after it call it.")])

    c.write("r8_q05", "oracle", ("Napiš: letopočet ve věštbě", "Write: the year in the prophecy"),
        ("Věštkyně má různé letopočty seřazené vzestupně. Vrať index hledaného roku, počítáno od nuly, nebo -1, když v poli chybí. Po každém porovnání s prostředním rokem zmenši prohledávaný úsek.",
         "The oracle keeps distinct years in ascending order. Return the zero-based index of the year sought, or -1 if it is absent. Narrow the search interval after each comparison with its middle year."),
        entry="najdi",
        starter=code("""
            int najdi(const int *roky, int pocet, int rok) {
                return -1;
            }
        """),
        solution=code("""
            int najdi(const int *roky, int pocet, int rok) {
                int dolni = 0;
                int horni = pocet - 1;
                while (dolni <= horni) {
                    int stred = dolni + (horni - dolni) / 2;
                    if (roky[stred] == rok) {
                        return stred;
                    }
                    if (roky[stred] < rok) {
                        dolni = stred + 1;
                    } else {
                        horni = stred - 1;
                    }
                }
                return -1;
            }
        """),
        tests=[show([[800, 900, 1200, 1500, 1700], 5, 1200], 2), show([[800, 900, 1200], 3, 1000], -1), show([[10, 20, 30, 40], 4, 40], 3), hide([[10, 20, 30, 40], 4, 10], 0, "první rok"), hide([[], 0, 5], -1, "prázdná kronika"), hide([[7], 1, 7], 0, "jediný rok")],
        hints=[("Drž si dolní a horní mez úseku, kde rok ještě může být.", "Keep the lower and upper bound of the part where the year can still be."),
               ("Porovnej prostřední prvek. Podle výsledku posuň jednu mez za něj, ne na něj.",
                "Compare the middle item. Depending on the result move one bound past it, not onto it.")])

    c.blanks("r8_q06", "enchanter", ("Doplň: od nejsilnějšího", "Fill in: from the strongest"),
        ("Zaklínačka řadí kouzla podle síly od nejsilnějšího. Porovnávací funkce vrací kladné číslo, když má a přijít až po b, záporné, když má přijít před b, a nulu při shodě. Doplň dva porovnávací operátory a jméno funkce pro qsort.",
         "The enchantress sorts spells by strength, strongest first. The comparison function returns a positive number when a comes after b, a negative number when a comes before b, and zero when they are equal. Fill in the two comparison operators and the function name for qsort."),
        entry="seradit",
        starter=code("""
            #include <stdlib.h>

            int od_nejsilnejsiho(const void *a, const void *b) {
                int x = *(const int *)a;
                int y = *(const int *)b;
                return (x ____ y) - (x ____ y);
            }

            void seradit(int *sily, int pocet) {
                qsort(sily, pocet, sizeof(int), ____);
            }
        """),
        solution=code("""
            #include <stdlib.h>

            int od_nejsilnejsiho(const void *a, const void *b) {
                int x = *(const int *)a;
                int y = *(const int *)b;
                return (x < y) - (x > y);
            }

            void seradit(int *sily, int pocet) {
                qsort(sily, pocet, sizeof(int), od_nejsilnejsiho);
            }
        """),
        tests=[changed([[1, 3, 2], 3], [[3, 2, 1], 3]), changed([[5, 9], 2], [[9, 5], 2]), changed([[4, 4, 8], 3], [[8, 4, 4], 3], False), changed([[0, -3, 7], 3], [[7, 0, -3], 3], False),
               changed([[-2147483648, 2147483647], 2], [[2147483647, -2147483648], 2], False)],
        hints=[("Porovnání v C dá 0 nebo 1. Které porovnání má dát jedničku, když x patří až za y?",
                "A comparison in C produces 0 or 1. Which comparison should produce 1 when x belongs after y?"),
               ("qsort dostane jméno porovnávací funkce bez závorek.", "qsort is given the comparison function's name without brackets.")])

    c.predict("r8_q07", "archmage", ("Předpověz: půlení ve věži", "Predict: halving in the tower"),
        ("Arcimág hledá patro s knihou a vypisuje, kam se dívá. Čísla v poli jsou seřazená. Co program vypíše?",
         "The archmage looks for the floor with a book and prints where he looks. The numbers in the array are sorted. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int patra[7] = {2, 5, 8, 12, 16, 23, 38};
                int hledane = 23;
                int lo = 0;
                int hi = 6;
                while (lo <= hi) {
                    int stred = (lo + hi) / 2;
                    printf("%d\n", patra[stred]);
                    if (patra[stred] == hledane) {
                        break;
                    }
                    if (patra[stred] < hledane) {
                        lo = stred + 1;
                    } else {
                        hi = stred - 1;
                    }
                }
                return 0;
            }
        """), "12\n23",
        hints=[("Spočítej první střed z mezí 0 a 6.", "Work out the first middle from the bounds 0 and 6."),
               ("Po každém neúspěchu zůstane jen ta polovina, kde hledané číslo může být.", "After each miss only the half that can hold the number remains.")])

    c.write("r8_q08", "golemsmith", ("Napiš: počítadlo golemů", "Write: counting golems"),
        ("Kovář golemů chce jedním počítadlem vyhodnotit různé zkoušky. Dopiš funkci spocitej, která dostane pole vah, jeho délku a ukazatel na funkci. Ta pro jednu váhu vrací 1, pokud golem vyhovuje, jinak 0. Vrať počet vyhovujících golemů. Funkce pro jednotlivé zkoušky a funkci kontrola nech beze změny.",
         "The golemsmith wants one counter for several checks. Complete spocitej, which receives the weights, their count and a function pointer. The supplied function returns 1 for a matching golem and 0 otherwise. Return the number of matches. Leave the individual checks and kontrola unchanged."),
        entry="kontrola",
        starter=code("""
            int tezky(int vaha) {
                return vaha > 100;
            }

            int sudy(int vaha) {
                return vaha % 2 == 0;
            }

            int spocitej(const int *vahy, int pocet, int (*vyhovuje)(int)) {
                return 0;
            }

            int kontrola(const int *vahy, int pocet, int druh) {
                if (druh == 1) {
                    return spocitej(vahy, pocet, tezky);
                }
                return spocitej(vahy, pocet, sudy);
            }
        """),
        solution=code("""
            int tezky(int vaha) {
                return vaha > 100;
            }

            int sudy(int vaha) {
                return vaha % 2 == 0;
            }

            int spocitej(const int *vahy, int pocet, int (*vyhovuje)(int)) {
                int kolik = 0;
                for (int i = 0; i < pocet; i++) {
                    if (vyhovuje(vahy[i])) {
                        kolik++;
                    }
                }
                return kolik;
            }

            int kontrola(const int *vahy, int pocet, int druh) {
                if (druh == 1) {
                    return spocitej(vahy, pocet, tezky);
                }
                return spocitej(vahy, pocet, sudy);
            }
        """),
        tests=[show([[90, 120, 200], 3, 1], 2), show([[90, 121, 200], 3, 2], 2), show([[5, 7], 2, 2], 0), hide([[], 0, 1], 0, "žádný golem"), hide([[100, 101], 2, 1], 1, "přesně sto není těžký")],
        hints=[("Parametr vyhovuje se volá jako funkce a jeho výsledek jde rovnou do if.", "The parameter vyhovuje is called like a function and its result goes straight into if."),
               ("Funkce spocitej nemusí vědět, co podmínka zkoumá.", "spocitej does not need to know what the condition looks at.")])

    c.write("r8_q09", "apprentice", ("Napiš: kolik různých run", "Write: how many different runes"),
        ("Učeň našel hromadu run a chce zjistit, kolik různých čísel na nich je. Vrať počet různých hodnot, pro prázdné pole 0. Pořadí run můžeš změnit.",
         "The apprentice has found a heap of runes and wants to know how many different numbers they bear. Return the number of distinct values, or 0 for an empty array. You may change the order of the runes."),
        entry="ruzne",
        starter=code("""
            #include <stdlib.h>

            int ruzne(int *runy, int pocet) {
                return 0;
            }
        """),
        solution=code("""
            #include <stdlib.h>

            int porovnej(const void *a, const void *b) {
                int x = *(const int *)a;
                int y = *(const int *)b;
                return (x > y) - (x < y);
            }

            int ruzne(int *runy, int pocet) {
                if (pocet == 0) {
                    return 0;
                }
                qsort(runy, pocet, sizeof(int), porovnej);
                int kolik = 1;
                for (int i = 1; i < pocet; i++) {
                    if (runy[i] != runy[i - 1]) {
                        kolik++;
                    }
                }
                return kolik;
            }
        """),
        tests=[show([[3, 1, 3], 3], 2), show([[5, 5, 5], 3], 1), show([[4, 2, 9, 2, 4], 5], 3), hide([[], 0], 0, "prázdné pole"), hide([[8], 1], 1, "jedna runa"), hide([[-1, 1, -1, 1], 4], 2, "záporné")],
        hints=[("Po seřazení stojí stejná čísla vedle sebe.", "After sorting equal numbers stand side by side."),
               ("Začni s jednou různou hodnotou a přidávej, když se prvek liší od předchozího. Prázdné pole ošetři zvlášť.",
                "Start with one distinct value and add one when an item differs from the previous. Handle the empty array separately.")])

    c.fix("r8_q10", "oracle", ("Oprav: hledání, které se točí", "Fix: the search that spins"),
        ("Věštkyně hledá rok půlením. Když je hledaný rok vpravo od středu, hledání se občas nikdy neskončí. Najdi chybu.",
         "The oracle searches for a year by halving. When the wanted year is to the right of the middle the search sometimes never ends. Find the mistake."),
        entry="vestba",
        starter=code("""
            int vestba(const int *roky, int pocet, int rok) {
                int lo = 0;
                int hi = pocet - 1;
                while (lo <= hi) {
                    int stred = lo + (hi - lo) / 2;
                    if (roky[stred] == rok) {
                        return stred;
                    }
                    if (roky[stred] < rok) {
                        lo = stred;
                    } else {
                        hi = stred - 1;
                    }
                }
                return -1;
            }
        """),
        solution=code("""
            int vestba(const int *roky, int pocet, int rok) {
                int lo = 0;
                int hi = pocet - 1;
                while (lo <= hi) {
                    int stred = lo + (hi - lo) / 2;
                    if (roky[stred] == rok) {
                        return stred;
                    }
                    if (roky[stred] < rok) {
                        lo = stred + 1;
                    } else {
                        hi = stred - 1;
                    }
                }
                return -1;
            }
        """),
        tests=[show([[1, 3, 5, 7], 4, 7], 3), show([[1, 3, 5, 7], 4, 1], 0), show([[2, 4], 2, 4], 1), hide([[1, 3, 5, 7], 4, 8], -1, "za posledním"), hide([[], 0, 2], -1, "prázdné")],
        hints=[("Vypiš si lo, hi a střed, když zbývají dva prvky.", "Write down lo, hi and the middle when two items remain."),
               ("Prostřední prvek už je prozkoumaný, takže ho z dalšího hledání vyřaď.", "The middle item has been examined, so leave it out of the next step.")])

    c.modify("r8_q11", "golemsmith", ("Uprav: nejtěžší golemové napřed", "Modify: heaviest golems first"),
        ("Funkce řadí golemy podle váhy od nejlehčího. Kovář chce nově od nejtěžšího. Když váží dva stejně, přijde první ten s menším číslem id.",
         "The function sorts golems by weight from the lightest. The smith now wants the heaviest first. When two weigh the same, the one with the smaller id goes first."),
        entry="serad",
        starter=code("""
            #include <stdlib.h>

            typedef struct {
                int id;
                int vaha;
            } Golem;

            int porovnej(const void *a, const void *b) {
                const Golem *x = a;
                const Golem *y = b;
                return (x->vaha > y->vaha) - (x->vaha < y->vaha);
            }

            void serad(Golem *golemove, int pocet) {
                qsort(golemove, pocet, sizeof(Golem), porovnej);
            }
        """),
        solution=code("""
            #include <stdlib.h>

            typedef struct {
                int id;
                int vaha;
            } Golem;

            int porovnej(const void *a, const void *b) {
                const Golem *x = a;
                const Golem *y = b;
                if (x->vaha != y->vaha) {
                    return (x->vaha < y->vaha) - (x->vaha > y->vaha);
                }
                return (x->id > y->id) - (x->id < y->id);
            }

            void serad(Golem *golemove, int pocet) {
                qsort(golemove, pocet, sizeof(Golem), porovnej);
            }
        """),
        tests=[changed([[{"id": 1, "vaha": 50}, {"id": 2, "vaha": 90}], 2], [[{"id": 2, "vaha": 90}, {"id": 1, "vaha": 50}], 2]),
               changed([[{"id": 3, "vaha": 70}, {"id": 1, "vaha": 70}], 2], [[{"id": 1, "vaha": 70}, {"id": 3, "vaha": 70}], 2]),
               changed([[{"id": 1, "vaha": 10}, {"id": 2, "vaha": 30}, {"id": 3, "vaha": 20}], 3], [[{"id": 2, "vaha": 30}, {"id": 3, "vaha": 20}, {"id": 1, "vaha": 10}], 3], False),
               changed([[{"id": 5, "vaha": 1}], 1], [[{"id": 5, "vaha": 1}], 1], False)],
        hints=[("Pořadí určuje jen znaménko toho, co porovnej vrátí.", "Only the sign of what porovnej returns sets the order."),
               ("Nejdřív rozhodni podle váhy obráceně, a teprve když jsou váhy stejné, podle id.", "Decide by weight the other way round first, and only for equal weights by id.")])

    c.hack("r8_q12", "oracle", ("Cvičný hack: zesilovač", "Practice hack: the amplifier"),
        ("Věštkynin zesilovač posílí zásah funkcí, na kterou ukazuje ukon. Měnit smíš jen řádek s [EDIT]. Přepni ukazatel na neškodnou funkci.",
         "The oracle's amplifier strengthens the hit with the function ukon points at. You may only change the line marked [EDIT]. Switch the pointer to a harmless one."),
        "zkouska",
        code("""
            #include <stdbool.h>

            int zesil(int x) {
                return x * 4;
            }

            int vyrovnej(int x) {
                return x - 12;
            }

            Spell zkouska(Target *t, Target *vestkyne) {
                int (*ukon)(int) = zesil;   // [EDIT]
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                s.damage = ukon(12);
                return s;
            }
        """),
        code("""
            #include <stdbool.h>

            int zesil(int x) {
                return x * 4;
            }

            int vyrovnej(int x) {
                return x - 12;
            }

            Spell zkouska(Target *t, Target *vestkyne) {
                int (*ukon)(int) = vyrovnej;   // [EDIT]
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                s.damage = ukon(12);
                return s;
            }
        """),
        hints=[("Spočítej, co vrátí každá z funkcí pro 12.", "Work out what each function returns for 12."),
               ("Ukazatel na funkci jde nasměrovat na jakoukoli funkci se stejnou hlavičkou.", "A function pointer can be aimed at any function with the same signature.")])

    # ---- malé úlohy polních úkolů

    c.field(8, ("Seřaď pole vzestupně. Porovnávací funkce vrací záporné číslo, když má a být dřív.", "Sort the array ascending. The comparison function returns a negative number when a goes first."),
        entry="serad",
        starter="#include <stdlib.h>\n\nint porovnej(const void *a, const void *b) {\n    int x = *(const int *)a;\n    int y = *(const int *)b;\n    return (x < y) - (x > y);\n}\n\nvoid serad(int *p, int n) {\n    qsort(p, n, sizeof(int), porovnej);\n}\n",
        solution="#include <stdlib.h>\n\nint porovnej(const void *a, const void *b) {\n    int x = *(const int *)a;\n    int y = *(const int *)b;\n    return (x > y) - (x < y);\n}\n\nvoid serad(int *p, int n) {\n    qsort(p, n, sizeof(int), porovnej);\n}\n",
        tests=[changed([[3, 1, 2], 3], [[1, 2, 3], 3]), changed([[9, 5], 2], [[5, 9], 2]), changed([[4], 1], [[4], 1], False)])
    c.field(8, ("Zjisti, zda je číslo v seřazeném poli. Vrať 1, nebo 0.", "Find out whether the number is in the sorted array. Return 1 or 0."),
        entry="je_tam",
        starter="int je_tam(const int *p, int n, int x) {\n    int lo = 0, hi = n - 1;\n    while (lo < hi) {\n        int s = (lo + hi) / 2;\n        if (p[s] == x) {\n            return 1;\n        }\n        if (p[s] < x) {\n            lo = s + 1;\n        } else {\n            hi = s - 1;\n        }\n    }\n    return 0;\n}\n",
        solution="int je_tam(const int *p, int n, int x) {\n    int lo = 0, hi = n - 1;\n    while (lo <= hi) {\n        int s = (lo + hi) / 2;\n        if (p[s] == x) {\n            return 1;\n        }\n        if (p[s] < x) {\n            lo = s + 1;\n        } else {\n            hi = s - 1;\n        }\n    }\n    return 0;\n}\n",
        tests=[show([[1, 3, 5], 3, 5], 1), show([[1, 3, 5], 3, 4], 0), hide([[7], 1, 7], 1)])
    c.field(8, ("vyber vrátí větší ze dvou čísel. Ukazatel míří na špatnou funkci.", "vyber returns the larger of two numbers. The pointer is aimed at the wrong function."),
        entry="vyber",
        starter="int mensi(int a, int b) {\n    return a < b ? a : b;\n}\n\nint vetsi(int a, int b) {\n    return a > b ? a : b;\n}\n\nint vyber(int a, int b) {\n    int (*f)(int, int) = mensi;\n    return f(a, b);\n}\n",
        solution="int mensi(int a, int b) {\n    return a < b ? a : b;\n}\n\nint vetsi(int a, int b) {\n    return a > b ? a : b;\n}\n\nint vyber(int a, int b) {\n    int (*f)(int, int) = vetsi;\n    return f(a, b);\n}\n",
        tests=[show([2, 9], 9), show([8, 3], 8), hide([4, 4], 4)])
    c.field(8, ("pouzij má funkci f zavolat a vrátit její výsledek.", "pouzij should call the function f and return its result."),
        entry="vysledek",
        starter="int zdvoj(int x) {\n    return x * 2;\n}\n\nint pouzij(int (*f)(int), int x) {\n    return x;\n}\n\nint vysledek(int x) {\n    return pouzij(zdvoj, x);\n}\n",
        solution="int zdvoj(int x) {\n    return x * 2;\n}\n\nint pouzij(int (*f)(int), int x) {\n    return f(x);\n}\n\nint vysledek(int x) {\n    return pouzij(zdvoj, x);\n}\n",
        tests=[show([4], 8), show([11], 22), hide([0], 0)])
    c.field(8, ("Učeň chce postavit lehčí ze dvou lahví nalevo. Prohoď hodnoty na předaných adresách, jen když je první větší než druhá. Při shodě obě ponech.",
                "The apprentice wants the lighter bottle on the left. Swap the values at the supplied addresses only if the first is greater than the second. Leave equal values alone."),
        entry="srovnej",
        starter="void srovnej(int *a, int *b) {\n    if (*a > *b) {\n        *a = *b;\n        *b = *a;\n    }\n}\n",
        solution="void srovnej(int *a, int *b) {\n    if (*a > *b) {\n        int t = *a;\n        *a = *b;\n        *b = t;\n    }\n}\n",
        tests=[changed([[5], [2]], [[2], [5]]), changed([[1], [3]], [[1], [3]]), changed([[4], [4]], [[4], [4]], False)])

"""C, oblast 9: Jádro Chyb. Návratové kódy, výsledek přes ukazatel, kontrola mezí a assert."""
from kit import code, hide, show


def fill(c):
    c.demo("r9_d1", "keeper", ("Ukázka: návratový kód", "Demo: a return code"),
        ("Spusť program. C nemá vestavěné výjimky. Tady funkce vrací kód 0 při úspěchu a výsledek zapíše přes ukazatel. Příkaz assert z <assert.h> ověří, že hodnota po neúspěšném dělení zůstala stejná. Pokud podmínka neplatí, zastaví běh.",
         "Run the program. C has no built-in exceptions. Here the function returns 0 on success and writes its result through a pointer. The assert from <assert.h> checks that the value is unchanged after a failed division. If the check fails, execution stops."),
        code(r"""
            #include <assert.h>
            #include <stdio.h>

            int vydel(int a, int b, int *vysledek) {
                if (b == 0) {
                    return -1;
                }
                *vysledek = a / b;
                return 0;
            }

            int main(void) {
                int v = 0;
                if (vydel(12, 3, &v) == 0) {
                    printf("podil %d\n", v);
                }
                if (vydel(5, 0, &v) != 0) {
                    printf("nejde delit nulou\n");
                }
                assert(v == 4);
                printf("hodnota zustala %d\n", v);
                return 0;
            }
        """))

    c.predict("r9_q01", "sentinel", ("Předpověz: hlášení z brány", "Predict: the report from the gate"),
        ("Hlídka kontroluje každého a při problému vrátí číslo chyby. Kód se předává nahoru, dokud ho někdo nevypíše. Co program vypíše?",
         "The sentinel checks everyone and returns an error number on trouble. The code is passed up until somebody prints it. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int zkontroluj(int zlato) {
                if (zlato < 5) {
                    return 1;
                }
                return 0;
            }

            int brana(int zlato) {
                int kod = zkontroluj(zlato);
                if (kod != 0) {
                    printf("chyba %d\n", kod);
                    return kod;
                }
                printf("projdi\n");
                return 0;
            }

            int main(void) {
                brana(9);
                int kod = brana(2);
                printf("kod %d\n", kod);
                return 0;
            }
        """), "projdi\nchyba 1\nkod 1",
        hints=[("Co vrátí brana při druhém volání a kdo to číslo převezme?", "What does brana return on the second call and who takes that number?"),
               ("Kód chyby z vnitřní funkce se dá poslat dál svým return.", "An error code from an inner function can be passed on with your own return.")])

    c.write("r9_q02", "debugger", ("Napiš: bezpečné čtení z pole", "Write: a safe read from an array"),
        ("Ladička potřebuje bezpečně číst z pole. Dopiš precti. Pokud je index od 0 do pocet minus 1, zapiš prvek na adresu hodnota a vrať 0. Jinak vrať -1 a výstupní hodnotu neměň. Funkci zkus nech beze změny. Vrací kód (kod) i hodnotu (hodnota), která při chybě zůstane -99.",
         "The debugger needs a safe way to read an array. Complete precti. If the index is between 0 and pocet minus 1, write the item through hodnota and return 0. Otherwise return -1 and leave the output value alone. Leave zkus unchanged. It returns the status (kod) and the value (hodnota), which stays at -99 on error."),
        entry="zkus",
        starter=code("""
            typedef struct {
                int kod;
                int hodnota;
            } Vysledek;

            int precti(const int *pole, int pocet, int index, int *hodnota) {
                return -1;
            }

            Vysledek zkus(const int *pole, int pocet, int index) {
                Vysledek v = {0, -99};
                v.kod = precti(pole, pocet, index, &v.hodnota);
                return v;
            }
        """),
        solution=code("""
            typedef struct {
                int kod;
                int hodnota;
            } Vysledek;

            int precti(const int *pole, int pocet, int index, int *hodnota) {
                if (index < 0 || index >= pocet) {
                    return -1;
                }
                *hodnota = pole[index];
                return 0;
            }

            Vysledek zkus(const int *pole, int pocet, int index) {
                Vysledek v = {0, -99};
                v.kod = precti(pole, pocet, index, &v.hodnota);
                return v;
            }
        """),
        tests=[show([[5, 8, 2], 3, 1], {"kod": 0, "hodnota": 8}), show([[5, 8, 2], 3, 3], {"kod": -1, "hodnota": -99}), show([[5, 8, 2], 3, 0], {"kod": 0, "hodnota": 5}),
               hide([[5, 8, 2], 3, -1], {"kod": -1, "hodnota": -99}, "záporný index"), hide([[], 0, 0], {"kod": -1, "hodnota": -99}, "prázdné pole"), hide([[4], 1, 0], {"kod": 0, "hodnota": 4}, "jediný prvek")],
        hints=[("Kdy je index mimo pole? Zkontroluj obě strany.", "When is an index outside the array? Check both ends."),
               ("Nejdřív ověř meze a skonči s chybou. Teprve pak čti a zapisuj.", "Check the bounds first and leave with an error. Only then read and write.")])

    c.write("r9_q03", "pilgrim", ("Napiš: pravidla u brány", "Write: the rules at the gate"),
        ("Poutnice projde branou jen po kontrole. Vrať kód: 1 když je jí méně než 16, 2 když nemá propustku (propustka je 0), 3 když má méně než 5 zlaťáků, jinak 0. Platí první chyba v tomto pořadí.",
         "The pilgrim passes the gate only after a check. Return a code: 1 when she is under 16, 2 without a permit (propustka is 0), 3 with fewer than 5 coins, else 0. The first failing rule in this order counts."),
        entry="kontrola",
        starter=code("""
            int kontrola(int vek, int propustka, int zlato) {
                return 0;
            }
        """),
        solution=code("""
            int kontrola(int vek, int propustka, int zlato) {
                if (vek < 16) {
                    return 1;
                }
                if (propustka == 0) {
                    return 2;
                }
                if (zlato < 5) {
                    return 3;
                }
                return 0;
            }
        """),
        tests=[show([30, 1, 10], 0), show([12, 1, 10], 1), show([30, 0, 10], 2), hide([30, 1, 4], 3, "málo zlata"), hide([10, 0, 0], 1, "všechno špatně"), hide([16, 1, 5], 0, "přesně na hranicích")],
        hints=[("Každé pravidlo může skončit funkci hned.", "Every rule can end the function at once."),
               ("Pořadí kontrol určuje, která chyba se ohlásí první.", "The order of the checks decides which error is reported first.")])

    c.fix("r9_q04", "pilgrim", ("Oprav: díra v kontrole mezí", "Fix: a hole in the bounds check"),
        ("Poutnice čte hodnoty z mapy podle indexu. Funkce má vrátit hodnotu políčka nebo -1 pro neplatný index. Oprav kontrolu mezí. Ve hře se běh zastaví, když index dosáhne délky mapy.",
         "The pilgrim reads map values by index. The function should return the value at that position, or -1 for an invalid index. Fix the bounds check. In the game, reading at an index equal to the map’s length stops execution."),
        entry="policko",
        starter=code("""
            int policko(const int *mapa, int delka, int i) {
                if (i < 0 || i > delka) {
                    return -1;
                }
                return mapa[i];
            }
        """),
        solution=code("""
            int policko(const int *mapa, int delka, int i) {
                if (i < 0 || i >= delka) {
                    return -1;
                }
                return mapa[i];
            }
        """),
        tests=[show([[2, 4, 6], 3, 2], 6), show([[2, 4, 6], 3, 3], -1), hide([[2, 4, 6], 3, -5], -1, "záporný index"), hide([[], 0, 0], -1, "prázdná mapa")],
        hints=[("Jaké indexy má mapa o délce 3?", "Which indexes does a map of length 3 have?"),
               ("Délka sama už platný index není.", "The length itself is not a valid index.")])

    c.fix("r9_q05", "debugger", ("Oprav: kód, který nikdo nečte", "Fix: the code nobody reads"),
        ("Ladička sčítá hodnoty na vybraných místech pole a neplatná čísla má přeskočit. Funkce precti chybu hlásí, ale soucet ji ignoruje a sáhne na nenastavenou hodnotu.",
         "The debugger adds up the values at chosen places of an array and should skip invalid numbers. precti reports the error but soucet ignores it and uses a value that was never set."),
        entry="soucet",
        starter=code("""
            int precti(const int *pole, int pocet, int i, int *hodnota) {
                if (i < 0 || i >= pocet) {
                    return -1;
                }
                *hodnota = pole[i];
                return 0;
            }

            int soucet(const int *pole, int pocet, const int *mista, int kolik) {
                int celkem = 0;
                for (int k = 0; k < kolik; k++) {
                    int hodnota;
                    precti(pole, pocet, mista[k], &hodnota);
                    celkem += hodnota;
                }
                return celkem;
            }
        """),
        solution=code("""
            int precti(const int *pole, int pocet, int i, int *hodnota) {
                if (i < 0 || i >= pocet) {
                    return -1;
                }
                *hodnota = pole[i];
                return 0;
            }

            int soucet(const int *pole, int pocet, const int *mista, int kolik) {
                int celkem = 0;
                for (int k = 0; k < kolik; k++) {
                    int hodnota = 0;
                    if (precti(pole, pocet, mista[k], &hodnota) == 0) {
                        celkem += hodnota;
                    }
                }
                return celkem;
            }
        """),
        tests=[show([[10, 20, 30], 3, [0, 2], 2], 40), show([[10, 20, 30], 3, [1, 7], 2], 20), show([[1], 1, [-1], 1], 0), hide([[10, 20, 30], 3, [], 0], 0, "žádná místa"), hide([[5, 5], 2, [2, 0, 1], 3], 10, "chybné první místo")],
        hints=[("Kterou funkci ty kód chyby vrací a kdo se na něj podívá?", "Which function returns an error code and who looks at it?"),
               ("Hodnotu použij jen tehdy, když volání vrátilo 0.", "Use the value only when the call returned 0.")])

    c.predict("r9_q06", "keeper", ("Předpověz: stráž, která propouští chyby", "Predict: the guard passing errors on"),
        ("Strážce Jádra má tři úrovně kontroly. Nejvnitřnější kontrola vrátí chybový kód a ostatní funkce ho předají dál. Co program vypíše?",
         "The keeper of the Core has three levels of checking. The innermost check returns an error code and the other functions pass it on. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int treti(int x) {
                printf("treti %d\n", x);
                if (x > 5) {
                    return -2;
                }
                return 0;
            }

            int druha(int x) {
                int kod = treti(x * 2);
                if (kod < 0) {
                    return kod;
                }
                printf("druha ok\n");
                return 0;
            }

            int main(void) {
                printf("vysledek %d\n", druha(2));
                printf("vysledek %d\n", druha(4));
                return 0;
            }
        """), "treti 4\ndruha ok\nvysledek 0\ntreti 8\nvysledek -2",
        hints=[("S jakým číslem se volá treti, když druha dostane 2 a 4?", "With what number is treti called when druha gets 2 and 4?"),
               ("Když druha dostane záporný kód, skončí hned a nic dalšího nevypíše.", "When druha gets a negative code it leaves at once and prints nothing more.")])

    c.write("r9_q07", "chronicler", ("Napiš: chyby kroniky", "Write: errors of the chronicle"),
        ("Kronikář označuje chyby pojmenovanými hodnotami enum. Funkce zapis má k počtu zapsaných stran přičíst nove. Nekladný počet nových stran je chyba CHYBI_STRANA. Když se nové strany nevejdou do kapacity, vrať PLNA_KRONIKA. Po úspěchu vrať OK. Při chybě se počet zapsaných stran nesmí změnit. Dopiš funkci zapis.",
         "The chronicler names his errors with an enum. The function zapis should add nove to the number of recorded pages. A non-positive number of new pages is the error CHYBI_STRANA. If the new pages do not fit into the capacity, return PLNA_KRONIKA. On success return OK. On error the number of recorded pages must not change. Write the function zapis."),
        entry="zkus",
        starter=code("""
            typedef enum { OK, CHYBI_STRANA, PLNA_KRONIKA } Chyba;

            typedef struct {
                int kod;
                int stran;
            } Vysledek;

            Chyba zapis(int *stran, int kapacita, int nove) {
                (void)stran;
                (void)kapacita;
                (void)nove;
                return OK;
            }

            Vysledek zkus(int stran, int kapacita, int nove) {
                Vysledek v = {0, stran};
                v.kod = zapis(&v.stran, kapacita, nove);
                return v;
            }
        """),
        solution=code("""
            typedef enum { OK, CHYBI_STRANA, PLNA_KRONIKA } Chyba;

            typedef struct {
                int kod;
                int stran;
            } Vysledek;

            Chyba zapis(int *stran, int kapacita, int nove) {
                if (nove <= 0) {
                    return CHYBI_STRANA;
                }
                if (*stran + nove > kapacita) {
                    return PLNA_KRONIKA;
                }
                *stran += nove;
                return OK;
            }

            Vysledek zkus(int stran, int kapacita, int nove) {
                Vysledek v = {0, stran};
                v.kod = zapis(&v.stran, kapacita, nove);
                return v;
            }
        """),
        tests=[show([10, 100, 5], {"kod": 0, "stran": 15}), show([10, 100, 0], {"kod": 1, "stran": 10}), show([95, 100, 10], {"kod": 2, "stran": 95}), hide([95, 100, 5], {"kod": 0, "stran": 100}, "vejde se přesně"), hide([0, 0, -3], {"kod": 1, "stran": 0}, "záporný počet"), hide([100, 100, 0], {"kod": 1, "stran": 100}, "plná kronika a nekladný počet"), hide([100, 100, 1], {"kod": 2, "stran": 100}, "už je plno")],
        hints=[("Nejdřív vyřeš obě chyby a skonči u nich. Zapisuj až nakonec.", "Deal with both errors first and leave there. Record only at the end."),
               ("Parametr stran je ukazatel, takže k hodnotě vede hvězdička.", "The parameter stran is a pointer, so a star leads to the value.")])

    c.modify("r9_q08", "sentinel", ("Uprav: rozpis hlídek", "Modify: the watch roster"),
        ("Hlídka rozděluje službu mezi strážné. Když je jejich počet nula nebo záporný, vrať -1. Jinak vrať -2 pro hodiny mimo rozsah 0 až 24. U platných údajů vrať počet hodin na osobu zaokrouhlený nahoru.",
         "The sentinel divides the watch among the guards. If their number is zero or negative, return -1. Otherwise return -2 if the hours are outside the range 0 to 24. For valid inputs, return the hours per person rounded up."),
        entry="rozpis",
        starter=code("""
            int rozpis(int hodin, int strazi) {
                return hodin / strazi;
            }
        """),
        solution=code("""
            int rozpis(int hodin, int strazi) {
                if (strazi <= 0) {
                    return -1;
                }
                if (hodin < 0 || hodin > 24) {
                    return -2;
                }
                return hodin / strazi + (hodin % strazi != 0);
            }
        """),
        tests=[show([24, 3], 8), show([10, 3], 4), show([8, 0], -1), hide([25, 2], -2, "moc hodin"), hide([0, 5], 0, "nic k dělení"), hide([-1, 0], -1, "obě chyby")],
        hints=[("Kontroly patří před dělení, ne za něj.", "The checks belong before the division, not after it."),
               ("Když po dělení zbude nenulový zbytek, přidej k celočíselnému podílu jednu hodinu.", "If division leaves a non-zero remainder, add one hour to the integer quotient.")])

    c.fix("r9_q09", "chronicler", ("Oprav: hledání, které lže", "Fix: the search that lies"),
        ("Kronikář hledá rok v seznamu. najdi má vrátit 0 a zapsat místo, nebo -1 když rok chybí. Teď ale vrací 0 pokaždé a pro chybějící rok dá nesmysl.",
         "The chronicler looks up a year in a list. najdi should return 0 and write the place, or -1 when the year is missing. Right now it always returns 0 and gives nonsense for a missing year."),
        entry="kde_je",
        starter=code("""
            int najdi(const int *roky, int pocet, int rok, int *kde) {
                for (int i = 0; i < pocet; i++) {
                    if (roky[i] == rok) {
                        *kde = i;
                        return 0;
                    }
                }
                return 0;
            }

            int kde_je(const int *roky, int pocet, int rok) {
                int kde = 0;
                if (najdi(roky, pocet, rok, &kde) != 0) {
                    return -1;
                }
                return kde;
            }
        """),
        solution=code("""
            int najdi(const int *roky, int pocet, int rok, int *kde) {
                for (int i = 0; i < pocet; i++) {
                    if (roky[i] == rok) {
                        *kde = i;
                        return 0;
                    }
                }
                return -1;
            }

            int kde_je(const int *roky, int pocet, int rok) {
                int kde = 0;
                if (najdi(roky, pocet, rok, &kde) != 0) {
                    return -1;
                }
                return kde;
            }
        """),
        tests=[show([[1200, 1300, 1400], 3, 1300], 1), show([[1200, 1300, 1400], 3, 1500], -1), show([[1200], 1, 1200], 0), hide([[], 0, 1200], -1, "prázdný seznam")],
        hints=[("Jaký kód vrátí najdi, když cyklus projde bez shody?", "Which code does najdi return when the loop finishes without a match?"),
               ("Kód chyby musí říkat pravdu, jinak ho volající nemůže použít.", "An error code has to tell the truth or the caller cannot use it.")])

    c.write("r9_q10", "sentinel", ("Napiš: průměr hlídek", "Write: the average watch"),
        ("Hlídka zapisuje délky obchůzek v minutách. Dopiš prumer. Záporné hodnoty přeskoč a z platných, včetně nul, vypočítej průměr i se zlomkovou částí. Zapiš ho na adresu vysledek a vrať 0. Pokud žádný záznam neplatí, vrať -1 a výstupní hodnotu neměň. Funkci zkus nech beze změny.",
         "The sentinel logs patrol lengths in minutes. Complete prumer. Skip negative values and calculate the average of the valid ones, including zeroes, with its fractional part. Write it through vysledek and return 0. If there are no valid records, return -1 and leave the output value alone. Leave zkus unchanged."),
        entry="zkus",
        starter=code("""
            typedef struct {
                int kod;
                double prumer;
            } Vysledek;

            int prumer(const int *zaznamy, int pocet, double *vysledek) {
                return -1;
            }

            Vysledek zkus(const int *zaznamy, int pocet) {
                Vysledek v = {0, -1.0};
                v.kod = prumer(zaznamy, pocet, &v.prumer);
                return v;
            }
        """),
        solution=code("""
            typedef struct {
                int kod;
                double prumer;
            } Vysledek;

            int prumer(const int *zaznamy, int pocet, double *vysledek) {
                int soucet = 0;
                int platne = 0;
                for (int i = 0; i < pocet; i++) {
                    if (zaznamy[i] < 0) {
                        continue;
                    }
                    soucet += zaznamy[i];
                    platne++;
                }
                if (platne == 0) {
                    return -1;
                }
                *vysledek = (double)soucet / platne;
                return 0;
            }

            Vysledek zkus(const int *zaznamy, int pocet) {
                Vysledek v = {0, -1.0};
                v.kod = prumer(zaznamy, pocet, &v.prumer);
                return v;
            }
        """),
        tests=[show([[4, 5], 2], {"kod": 0, "prumer": 4.5}), show([[10, -3, 20], 3], {"kod": 0, "prumer": 15.0}), show([[-1, -2], 2], {"kod": -1, "prumer": -1.0}),
               hide([[], 0], {"kod": -1, "prumer": -1.0}, "žádný záznam"), hide([[0], 1], {"kod": 0, "prumer": 0.0}, "nula je platná"), hide([[1, 2, 2, -9], 4], {"kod": 0, "prumer": 1.6666666666666667}, "desetinný průměr")],
        hints=[("Kromě součtu potřebuješ i počet platných záznamů.", "Besides the sum you need the number of valid records."),
               ("Dělit nulou nesmíš, a tak počet zkontroluj dřív. Aby vyšly desetiny, jedno z čísel přetypuj na double.",
                "You must not divide by zero, so check the count first. To keep the fraction convert one of the numbers to double.")])

    c.hack("r9_q11", "pilgrim", ("Cvičný hack: poutničina pojistka", "Practice hack: the pilgrim's safeguard"),
        ("Poutnice si kouzlo pojistila assertem. Když neplatí, kouzlo se rozbije a nikoho nezraní. Měnit smíš jen řádek s [EDIT]. Uprav podmínku, aby neplatila.",
         "The pilgrim guarded her spell with an assert. When it fails the spell breaks and hurts nobody. You may only change the line marked [EDIT]. Change the condition so it fails."),
        "zkouska",
        code("""
            #include <assert.h>
            #include <stdbool.h>

            Spell zkouska(Target *t, Target *poutnice) {
                int sila = 15;
                assert(sila < 100);   // [EDIT]
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                s.damage = sila;
                return s;
            }
        """),
        code("""
            #include <assert.h>
            #include <stdbool.h>

            Spell zkouska(Target *t, Target *poutnice) {
                int sila = 15;
                assert(sila < 10);   // [EDIT]
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                s.damage = sila;
                return s;
            }
        """),
        hints=[("Kolik má sila a kdy assert zastaví program?", "What is sila and when does assert stop the program?"),
               ("assert pustí dál jen pravdivou podmínku. Stačí změnit hranici.", "assert only lets a true condition through. Changing the bound is enough.")])

    # ---- malé úlohy polních úkolů

    c.field(9, ("Vrať podíl a / b. Při dělení nulou vrať -1.", "Return the quotient a / b. Return -1 on division by zero."),
        entry="podil",
        starter="int podil(int a, int b) {\n    return a / b;\n}\n",
        solution="int podil(int a, int b) {\n    if (b == 0) {\n        return -1;\n    }\n    return a / b;\n}\n",
        tests=[show([8, 2], 4), show([5, 0], -1), hide([7, 3], 2)])
    c.field(9, ("Poutnice čte čísla stanovišť podle indexu i. Vrať číslo z pole, nebo -1, pokud je i záporné nebo dosahuje délky pole.",
                "The pilgrim reads station numbers by index i. Return the number from the array, or -1 if i is negative or at least the array length."),
        entry="prvek",
        starter="int prvek(const int *p, int n, int i) {\n    if (i >= n) {\n        return -1;\n    }\n    return p[i];\n}\n",
        solution="int prvek(const int *p, int n, int i) {\n    if (i < 0 || i >= n) {\n        return -1;\n    }\n    return p[i];\n}\n",
        tests=[show([[3, 4], 2, 1], 4), show([[3, 4], 2, -1], -1), hide([[3, 4], 2, 2], -1)])
    c.field(9, ("Branná kontrola používá over. Ta vrací 0 pro kladný vstup a -1 jinak. Využij ji ve stav, která má pro kladný vstup vrátit 1 a pro ostatní 0.",
                "The gate check uses over, which returns 0 for positive input and -1 otherwise. Use it in stav, which should return 1 for positive input and 0 otherwise."),
        entry="stav",
        starter="int over(int x) {\n    if (x > 0) {\n        return 0;\n    }\n    return -1;\n}\n\nint stav(int x) {\n    if (over(x)) {\n        return 1;\n    }\n    return 0;\n}\n",
        solution="int over(int x) {\n    if (x > 0) {\n        return 0;\n    }\n    return -1;\n}\n\nint stav(int x) {\n    if (over(x) == 0) {\n        return 1;\n    }\n    return 0;\n}\n",
        tests=[show([5], 1), show([-2], 0), hide([0], 0)])
    c.field(9, ("Spočítej součet prvků. Prázdné pole je v pořádku a má součet 0.", "Add up the items. An empty array is fine and its sum is 0."),
        entry="soucet",
        starter="#include <assert.h>\n\nint soucet(const int *p, int n) {\n    assert(n > 0);\n    int s = 0;\n    for (int i = 0; i < n; i++) {\n        s += p[i];\n    }\n    return s;\n}\n",
        solution="#include <assert.h>\n\nint soucet(const int *p, int n) {\n    assert(n >= 0);\n    int s = 0;\n    for (int i = 0; i < n; i++) {\n        s += p[i];\n    }\n    return s;\n}\n",
        tests=[show([[1, 2], 2], 3), show([[], 0], 0), hide([[5], 1], 5)])
    c.field(9, ("Kronikář dělí sudé svazky na dva stejné díly. Oprav pulka. Pro sudý vstup zapiš polovinu na adresu kam a vrať 0. Pro lichý vstup vrať -1 a nic nezapisuj. Funkci vysledek nech beze změny.",
                "The chronicler divides even-sized volumes in two. Fix pulka. For even input, write the half through kam and return 0. For odd input, return -1 and leave the output alone. Leave vysledek unchanged."),
        entry="vysledek",
        starter="int pulka(int x, int *kam) {\n    *kam = x / 2;\n    return 0;\n}\n\nint vysledek(int x) {\n    int v = 0;\n    if (pulka(x, &v) != 0) {\n        return -1;\n    }\n    return v;\n}\n",
        solution="int pulka(int x, int *kam) {\n    if (x % 2 != 0) {\n        return -1;\n    }\n    *kam = x / 2;\n    return 0;\n}\n\nint vysledek(int x) {\n    int v = 0;\n    if (pulka(x, &v) != 0) {\n        return -1;\n    }\n    return v;\n}\n",
        tests=[show([8], 4), show([7], -1), hide([0], 0)])

"""C, oblast 12: Sklady. Zásobník, fronta, spojový seznam a tabulka četností."""
from kit import code, hide, show


def fill(c):
    c.write("r12_q01", "dispatcher", ("Které zboží jde nejvíc", "Which goods move the most"),
        ("Na každé bedně, kterou odešlu, je kód zboží od 0 do 9. Chci vědět, který kód odjel nejčastěji. Při shodě vrať menší kód, a když neodjelo nic, vrať -1. Pomůže ti tabulka četností: pole, kde na indexu kódu držíš jeho počet.",
         "Every crate I send out carries a goods code from 0 to 9. I want to know which code left most often. On a tie return the lower code and if nothing left, return -1. A frequency table helps: an array holding the count of each code at its index."),
        entry="nejcastejsi",
        starter=code("""
            int nejcastejsi(const int kody[], int n) {
                int pocty[10] = {0};
                return -1;
            }
        """),
        solution=code("""
            int nejcastejsi(const int kody[], int n) {
                int pocty[10] = {0};
                for (int i = 0; i < n; i++) {
                    pocty[kody[i]]++;
                }
                int nej = -1;
                int nejvic = 0;
                for (int k = 0; k < 10; k++) {
                    if (pocty[k] > nejvic) {
                        nej = k;
                        nejvic = pocty[k];
                    }
                }
                return nej;
            }
        """),
        tests=[show([[3, 7, 3, 1], 4], 3), show([[9, 2, 9, 2], 4], 2), hide([[], 0], -1, "nic neodjelo"),
               hide([[0, 0, 5], 3], 0), hide([[9], 1], 9)],
        hints=[("Nejdřív projdi bedny a počítej, teprve potom hledej vítěze.", "Go through the crates and count first, only then look for the winner."),
               ("Kód zboží použij rovnou jako index do tabulky: pocty[kod]++.", "Use the goods code directly as an index into the table: counts[code]++.")])

    c.fix("r12_q02", "accountant", ("Komín z beden", "A stack of crates"),
        ("Bedny skládáme na sebe. Kladné číslo je kód bedny, kterou položíme nahoru, nula znamená sundat vrchní. Vrať kód bedny nahoře, nebo -1, když nezbyla žádná. Sundávání z prázdného místa se má prostě ignorovat, jenže program na něm spadne. Oprav ho.",
         "We stack crates on top of each other. A positive number is the code of a crate put on top, zero means take the top one off. Return the code of the top crate or -1 if none is left. Taking from an empty spot should simply be ignored but the program breaks on it. Fix it."),
        entry="nahore",
        starter=code("""
            int nahore(const int udalosti[], int n) {
                int komin[32];
                int vyska = 0;
                for (int i = 0; i < n; i++) {
                    if (udalosti[i] > 0) {
                        komin[vyska] = udalosti[i];
                        vyska++;
                    } else {
                        vyska--;
                    }
                }
                if (vyska <= 0) {
                    return -1;
                }
                return komin[vyska - 1];
            }
        """),
        solution=code("""
            int nahore(const int udalosti[], int n) {
                int komin[32];
                int vyska = 0;
                for (int i = 0; i < n; i++) {
                    if (udalosti[i] > 0) {
                        komin[vyska] = udalosti[i];
                        vyska++;
                    } else if (vyska > 0) {
                        vyska--;
                    }
                }
                if (vyska == 0) {
                    return -1;
                }
                return komin[vyska - 1];
            }
        """),
        tests=[show([[4, 8, 0], 3], 4), show([[0, 5], 2], 5), hide([[], 0], -1, "prázdný sklad"),
               hide([[0, 0, 7, 2], 4], 2), hide([[3, 0, 0, 0], 4], -1)],
        hints=[("Sleduj proměnnou vyska, když přijde nula a komín je prázdný.", "Watch the variable vyska when a zero arrives and the stack is empty."),
               ("Zásobník si musí před odebráním ověřit, že v něm něco je.", "A stack has to check that it holds something before removing.")])

    c.write("r12_q03", "clerk", ("Fronta u okénka", "The queue at the counter"),
        ("Před okénkem jsou jen čtyři místa. Kladné číslo je příchozí s tímto lístkem, nula znamená, že obsloužím prvního. Když je plno, příchozího pošlu pryč a započítám ho. Vrať strukturu Stav: lístek prvního ve frontě (-1, když nikdo nečeká), počet čekajících a počet odmítnutých. Frontu drž v kruhu: index za koncem pole se vrací na začátek.",
         "There are only four places at the counter. A positive number is a newcomer with that ticket, zero means I serve the first one. When it is full I send the newcomer away and count them. Return a Stav structure: the ticket of the first in line (-1 if nobody waits), the number waiting and the number turned away. Keep the queue in a circle: an index past the end of the array goes back to the start."),
        entry="obsluha",
        starter=code("""
            typedef struct {
                int prvni;
                int ve_fronte;
                int odmitnuto;
            } Stav;

            Stav obsluha(const int udalosti[], int n) {
                int mista[4];
                int zacatek = 0;
                Stav s = {-1, 0, 0};
                return s;
            }
        """),
        solution=code("""
            typedef struct {
                int prvni;
                int ve_fronte;
                int odmitnuto;
            } Stav;

            Stav obsluha(const int udalosti[], int n) {
                int mista[4];
                int zacatek = 0;
                Stav s = {-1, 0, 0};
                for (int i = 0; i < n; i++) {
                    if (udalosti[i] == 0) {
                        if (s.ve_fronte > 0) {
                            zacatek = (zacatek + 1) % 4;
                            s.ve_fronte--;
                        }
                    } else if (s.ve_fronte == 4) {
                        s.odmitnuto++;
                    } else {
                        mista[(zacatek + s.ve_fronte) % 4] = udalosti[i];
                        s.ve_fronte++;
                    }
                }
                if (s.ve_fronte > 0) {
                    s.prvni = mista[zacatek];
                }
                return s;
            }
        """),
        tests=[show([[11, 12, 0], 3], {"prvni": 12, "ve_fronte": 1, "odmitnuto": 0}),
               show([[1, 2, 3, 4, 5], 5], {"prvni": 1, "ve_fronte": 4, "odmitnuto": 1}),
               hide([[0, 0], 2], {"prvni": -1, "ve_fronte": 0, "odmitnuto": 0}, "nikdo nepřišel"),
               hide([[1, 2, 3, 4, 0, 0, 5, 6], 8], {"prvni": 3, "ve_fronte": 4, "odmitnuto": 0}, "fronta přes konec pole"),
               hide([[9, 0], 2], {"prvni": -1, "ve_fronte": 0, "odmitnuto": 0})],
        hints=[("Pamatuj si, kde fronta začíná a kolik lidí v ní je. Konec z toho dopočítáš.",
                "Remember where the queue starts and how many are in it. The end follows from those."),
               ("Zbytek po dělení čtyřmi vrátí index za koncem zpátky na začátek.", "The remainder after dividing by four brings an index past the end back to the start.")])

    c.modify("r12_q04", "dispatcher", ("Řada vozíků", "A line of carts"),
        ("Vozíky řetězím do spojového seznamu: každý uzel zná váhu a ukazatel na další. Funkce hledá první vozík těžší než mez, jenže nové uzly dávám na začátek, takže vyhraje poslední příchozí. Uprav stavbu seznamu tak, aby uzly šly v pořadí příchodu. Bez těžkého vozíku se vrací 0.",
         "I chain carts into a linked list: every node knows its weight and a pointer to the next one. The function looks for the first cart heavier than the limit, but I add new nodes at the front, so the last arrival wins. Change how the list is built so that the nodes stay in order of arrival. With no heavy cart it returns 0."),
        entry="prvni_tezky",
        starter=code("""
            #include <stddef.h>

            typedef struct Uzel {
                int vaha;
                struct Uzel *dalsi;
            } Uzel;

            int prvni_tezky(const int vahy[], int n, int mez) {
                Uzel uzly[16];
                Uzel *hlava = NULL;
                for (int i = 0; i < n; i++) {
                    uzly[i].vaha = vahy[i];
                    uzly[i].dalsi = hlava;
                    hlava = &uzly[i];
                }
                for (Uzel *u = hlava; u != NULL; u = u->dalsi) {
                    if (u->vaha > mez) {
                        return u->vaha;
                    }
                }
                return 0;
            }
        """),
        solution=code("""
            #include <stddef.h>

            typedef struct Uzel {
                int vaha;
                struct Uzel *dalsi;
            } Uzel;

            int prvni_tezky(const int vahy[], int n, int mez) {
                Uzel uzly[16];
                Uzel *hlava = NULL;
                Uzel *konec = NULL;
                for (int i = 0; i < n; i++) {
                    uzly[i].vaha = vahy[i];
                    uzly[i].dalsi = NULL;
                    if (konec == NULL) {
                        hlava = &uzly[i];
                    } else {
                        konec->dalsi = &uzly[i];
                    }
                    konec = &uzly[i];
                }
                for (Uzel *u = hlava; u != NULL; u = u->dalsi) {
                    if (u->vaha > mez) {
                        return u->vaha;
                    }
                }
                return 0;
            }
        """),
        tests=[show([[50, 120, 300], 3, 100], 120), show([[200, 5, 150], 3, 100], 200), hide([[10, 20], 2, 100], 0, "nic těžkého"),
               hide([[], 0, 1], 0), hide([[100, 101, 100], 3, 100], 101)],
        hints=[("Kromě začátku seznamu si pamatuj i jeho konec.", "Besides the start of the list, remember its end too."),
               ("Nový uzel na konci ukazuje na NULL a dosavadní poslední uzel začne ukazovat na něj.",
                "A new node at the end points to NULL and the previous last node starts pointing to it.")])

    c.write("r12_q05", "clerk", ("Vyřazené položky", "Struck-off items"),
        ("Z evidence se někdy ruší celý druh zboží. Napiš odstran: ze seznamu vyřadí všechny položky s daným kódem a vrátí novou hlavu. Pozor na to, že vypadnout může i ta první. Funkce zbytek už seznam postaví a zbylé kódy složí do jednoho čísla.",
         "Sometimes a whole kind of goods is struck off the records. Write odstran: it removes all items with the given code from the list and returns the new head. Mind that the first one may go too. The function zbytek already builds the list and joins the remaining codes into one number."),
        entry="zbytek",
        starter=code("""
            #include <stddef.h>

            typedef struct Polozka {
                int kod;
                struct Polozka *dalsi;
            } Polozka;

            Polozka *odstran(Polozka *hlava, int kod) {
                return hlava;
            }

            int zbytek(const int kody[], int n, int kod) {
                Polozka polozky[8];
                for (int i = 0; i < n; i++) {
                    polozky[i].kod = kody[i];
                    polozky[i].dalsi = i + 1 < n ? &polozky[i + 1] : NULL;
                }
                Polozka *hlava = n > 0 ? &polozky[0] : NULL;
                int slozene = 0;
                for (Polozka *p = odstran(hlava, kod); p != NULL; p = p->dalsi) {
                    slozene = slozene * 10 + p->kod;
                }
                return slozene;
            }
        """),
        solution=code("""
            #include <stddef.h>

            typedef struct Polozka {
                int kod;
                struct Polozka *dalsi;
            } Polozka;

            Polozka *odstran(Polozka *hlava, int kod) {
                while (hlava != NULL && hlava->kod == kod) {
                    hlava = hlava->dalsi;
                }
                Polozka *p = hlava;
                while (p != NULL && p->dalsi != NULL) {
                    if (p->dalsi->kod == kod) {
                        p->dalsi = p->dalsi->dalsi;
                    } else {
                        p = p->dalsi;
                    }
                }
                return hlava;
            }

            int zbytek(const int kody[], int n, int kod) {
                Polozka polozky[8];
                for (int i = 0; i < n; i++) {
                    polozky[i].kod = kody[i];
                    polozky[i].dalsi = i + 1 < n ? &polozky[i + 1] : NULL;
                }
                Polozka *hlava = n > 0 ? &polozky[0] : NULL;
                int slozene = 0;
                for (Polozka *p = odstran(hlava, kod); p != NULL; p = p->dalsi) {
                    slozene = slozene * 10 + p->kod;
                }
                return slozene;
            }
        """),
        tests=[show([[1, 2, 3], 3, 2], 13), show([[5, 1, 2], 3, 5], 12), hide([[4, 4, 4], 3, 4], 0, "vypadne všechno"),
               hide([[3, 3, 1, 3, 3, 2], 6, 3], 12, "shody vedle sebe"), hide([[], 0, 1], 0)],
        hints=[("Nejdřív se zbav shod na začátku, pak teprve procházej zbytek.", "Get rid of matches at the start first, only then walk the rest."),
               ("Uzel vypustíš tak, že ten před ním začne ukazovat až za něj. Po vypuštění zůstaň stát na místě.",
                "You drop a node by making the one before it point past it. After dropping, stay where you are.")])

    c.write("r12_boss", "quartermaster", ("Sklad i s čekacím listem", "A warehouse with a waiting list"),
        ("Řídím sklad a čekací list najednou. Kladné číslo k je dodávka jednoho kusu zboží s kódem k, záporné -k je objednávka jednoho kusu. Kódy jsou 1 až 9. Objednávka se vydá hned, když je kus na skladě, jinak se zařadí na konec čekacího listu. Dodávka nejdřív vyřídí nejstarší čekající objednávku téhož zboží, a není-li, jde na sklad. Vrať strukturu Zprava: vydané kusy, čekající objednávky, kusy na skladě a kód nejstarší čekající objednávky (0, když nečeká nic). Událostí je nejvýš 16.",
         "I run a warehouse and a waiting list at once. A positive number k is a delivery of one piece of goods with code k, a negative -k is an order for one piece. Codes are 1 to 9. An order is issued at once if the piece is in stock, otherwise it joins the end of the waiting list. A delivery first serves the oldest waiting order for the same goods and goes into stock if there is none. Return a Zprava structure: pieces issued, orders waiting, pieces in stock and the code of the oldest waiting order (0 if none). There are at most 16 events."),
        entry="provoz",
        starter=code("""
            typedef struct {
                int vydano;
                int ceka;
                int na_sklade;
                int nejstarsi;
            } Zprava;

            Zprava provoz(const int udalosti[], int n) {
                Zprava z = {0, 0, 0, 0};
                return z;
            }
        """),
        solution=code("""
            typedef struct {
                int vydano;
                int ceka;
                int na_sklade;
                int nejstarsi;
            } Zprava;

            Zprava provoz(const int udalosti[], int n) {
                Zprava z = {0, 0, 0, 0};
                int sklad[10] = {0};
                int fronta[16];
                for (int i = 0; i < n; i++) {
                    int u = udalosti[i];
                    if (u < 0) {
                        if (sklad[-u] > 0) {
                            sklad[-u]--;
                            z.na_sklade--;
                            z.vydano++;
                        } else {
                            fronta[z.ceka] = -u;
                            z.ceka++;
                        }
                    } else {
                        int kde = 0;
                        while (kde < z.ceka && fronta[kde] != u) {
                            kde++;
                        }
                        if (kde == z.ceka) {
                            sklad[u]++;
                            z.na_sklade++;
                        } else {
                            for (int j = kde + 1; j < z.ceka; j++) {
                                fronta[j - 1] = fronta[j];
                            }
                            z.ceka--;
                            z.vydano++;
                        }
                    }
                }
                if (z.ceka > 0) {
                    z.nejstarsi = fronta[0];
                }
                return z;
            }
        """),
        tests=[show([[3, -3, -5], 3], {"vydano": 1, "ceka": 1, "na_sklade": 0, "nejstarsi": 5}),
               show([[-2, -7, 2, 4], 4], {"vydano": 1, "ceka": 1, "na_sklade": 1, "nejstarsi": 7}),
               hide([[], 0], {"vydano": 0, "ceka": 0, "na_sklade": 0, "nejstarsi": 0}, "klidný den"),
               hide([[-1, -2, -1, 1], 4], {"vydano": 1, "ceka": 2, "na_sklade": 0, "nejstarsi": 2}, "vyřídí se nejstarší"),
               hide([[6, 6, -6], 3], {"vydano": 1, "ceka": 0, "na_sklade": 1, "nejstarsi": 0})],
        hints=[("Sklad je tabulka četností podle kódu. Čekací list je pole, kde záleží na pořadí.",
                "The stock is a frequency table by code. The waiting list is an array where order matters."),
               ("Po vyřízení objednávky uprostřed listu posuň všechny za ní o jedno místo dopředu.",
                "After serving an order in the middle of the list, shift everything behind it one place forward.")])

    # ------------------------------------------------------------ polní úlohy
    c.field(12, ("Vrať hodnotu na vrcholu zásobníku, nebo -1, když je prázdný.", "Return the value on top of the stack or -1 when it is empty."),
        entry="vrchol",
        starter="int vrchol(const int zasobnik[], int pocet) {\n    if (pocet == 0) { return -1; }\n    return zasobnik[pocet];\n}\n",
        solution="int vrchol(const int zasobnik[], int pocet) {\n    if (pocet == 0) { return -1; }\n    return zasobnik[pocet - 1];\n}\n",
        tests=[show([[4, 9], 2], 9), show([[1], 1], 1), hide([[], 0], -1)])
    c.field(12, ("Kruhová fronta má pět míst, indexy 0 až 4. Vrať index, který následuje po daném.", "A circular queue has five places, indexes 0 to 4. Return the index that follows the given one."),
        entry="dalsi_misto",
        starter="int dalsi_misto(int i) {\n    return i + 1;\n}\n",
        solution="int dalsi_misto(int i) {\n    return (i + 1) % 5;\n}\n",
        tests=[show([1], 2), show([4], 0), hide([0], 1)])
    c.field(12, ("Spočítej, kolikrát se kód v poli vyskytuje. Výsledek je pokaždé o jedna větší.", "Count how often the code appears in the array. The result is always one too many."),
        entry="vyskyty",
        starter="int vyskyty(const int data[], int n, int kod) {\n    int pocet = 1;\n    for (int i = 0; i < n; i++) {\n        if (data[i] == kod) { pocet++; }\n    }\n    return pocet;\n}\n",
        solution="int vyskyty(const int data[], int n, int kod) {\n    int pocet = 0;\n    for (int i = 0; i < n; i++) {\n        if (data[i] == kod) { pocet++; }\n    }\n    return pocet;\n}\n",
        tests=[show([[2, 5, 2], 3, 2], 2), show([[1], 1, 3], 0), hide([[], 0, 1], 0)])
    c.field(12, ("Vrať index nejvyššího počtu v tabulce. Při shodě má vyhrát první.", "Return the index of the highest count in the table. On a tie the first one should win."),
        entry="vitez",
        starter="int vitez(const int pocty[], int n) {\n    int nej = 0;\n    for (int i = 1; i < n; i++) {\n        if (pocty[i] >= pocty[nej]) { nej = i; }\n    }\n    return nej;\n}\n",
        solution="int vitez(const int pocty[], int n) {\n    int nej = 0;\n    for (int i = 1; i < n; i++) {\n        if (pocty[i] > pocty[nej]) { nej = i; }\n    }\n    return nej;\n}\n",
        tests=[show([[3, 7, 7], 3], 1), show([[9, 2], 2], 0), hide([[5, 5, 5], 3], 0)])
    c.field(12, ("Číslice v zásobníku se mají vybírat od vrcholu a skládat do čísla. Spodní se ale ztrácí.", "The digits on the stack should be taken from the top and joined into a number. The bottom one gets lost."),
        entry="vyber",
        starter="int vyber(const int zasobnik[], int pocet) {\n    int cislo = 0;\n    for (int i = pocet - 1; i > 0; i--) {\n        cislo = cislo * 10 + zasobnik[i];\n    }\n    return cislo;\n}\n",
        solution="int vyber(const int zasobnik[], int pocet) {\n    int cislo = 0;\n    for (int i = pocet - 1; i >= 0; i--) {\n        cislo = cislo * 10 + zasobnik[i];\n    }\n    return cislo;\n}\n",
        tests=[show([[1, 2, 3], 3], 321), show([[7], 1], 7), hide([[], 0], 0)])

"""C, oblast 7: Citadela Struktur. struct, enum, typedef, ->, pole struktur."""
from kit import changed, code, hide, show


def fill(c):
    c.demo("r7_d1", "castellan", ("Ukázka: struktura Kůň", "Demo: the Horse struct"),
        ("Spusť program. struct sdružuje několik údajů do jedné hodnoty a typedef pojmenuje její typ. K položkám struktury se dostaneš tečkou nebo přes ukazatel šipkou ->.",
         "Run the program. A struct groups several fields into one value, and typedef gives the type a name. Access members with a dot or, through a pointer, with ->."),
        code(r"""
            #include <stdio.h>

            typedef struct {
                char jmeno[8];
                int rychlost;
            } Kun;

            int main(void) {
                Kun vrana = {"Vrana", 7};
                Kun *k = &vrana;
                k->rychlost += 2;
                printf("%s %d\n", vrana.jmeno, vrana.rychlost);
                Kun kopie = vrana;
                kopie.rychlost = 0;
                printf("%d %d\n", vrana.rychlost, kopie.rychlost);
                return 0;
            }
        """))

    c.predict("r7_familiar", "scholar", ("Sova, která si pamatuje", "The owl that remembers"),
        ("Učencova sova dostává při každém volání stejnou paměť. Co si tam zapíše, to tam zůstane. Co program vypíše?",
         "The scholar's owl gets the same memory on every call. Whatever it writes there stays. What does the program print?"),
        code(r"""
            #include <stdio.h>

            void update(int state[8]) {
                state[0]++;
                if (state[0] % 2 == 0) {
                    state[1] += 5;
                }
                printf("%d %d\n", state[0], state[1]);
            }

            int main(void) {
                int state[8] = {0};
                update(state);
                update(state);
                update(state);
                return 0;
            }
        """), "1 0\n2 5\n3 5",
        hints=[("Pole state vzniklo v main jen jednou a funkce dostává to stejné.", "The array state was created once in main and the function gets that very one."),
               ("Funkce dostane adresu pole, takže její zápisy zůstávají.", "A function receives the address of an array, so what it writes stays.")])

    c.predict("r7_q01", "armorer", ("Předpověz: dva meče", "Predict: two swords"),
        ("Zbrojíř okopíruje meč a pak na originál ukáže ukazatelem. Co program vypíše?",
         "The armourer copies a sword and then points a pointer at the original. What does the program print?"),
        code(r"""
            #include <stdio.h>

            typedef struct {
                int ostrost;
                int vaha;
            } Mec;

            int main(void) {
                Mec a = {5, 3};
                Mec b = a;
                b.ostrost = 9;
                Mec *p = &a;
                p->vaha += 1;
                printf("%d %d\n", a.ostrost, a.vaha);
                printf("%d %d\n", b.ostrost, b.vaha);
                return 0;
            }
        """), "5 4\n9 3",
        hints=[("Je b stejný meč jako a, nebo jeho kopie?", "Is b the same sword as a, or a copy of it?"),
               ("Přiřazením se struktura okopíruje celá. Ukazatel na originál ale mění originál.",
                "Assigning a struct copies the whole thing. A pointer to the original changes the original.")])

    c.write("r7_q02", "herald", ("Napiš: body z turnaje", "Write: tournament points"),
        ("Hlasatel počítá body rytíře: každá výhra dává 3 body a každá prohra 1 bod ubírá. Pod nulu body neklesnou. Funkce dostane strukturu Rytir.",
         "The herald counts a knight's points: each win gives 3, each loss takes 1 away. Points never drop below zero. The function receives a Rytir struct."),
        entry="body",
        starter=code("""
            typedef struct {
                int vyhry;
                int prohry;
            } Rytir;

            int body(Rytir r) {
                return 0;
            }
        """),
        solution=code("""
            typedef struct {
                int vyhry;
                int prohry;
            } Rytir;

            int body(Rytir r) {
                int soucet = 3 * r.vyhry - r.prohry;
                if (soucet < 0) {
                    return 0;
                }
                return soucet;
            }
        """),
        tests=[show([{"vyhry": 4, "prohry": 2}], 10), show([{"vyhry": 0, "prohry": 3}], 0), show([{"vyhry": 2, "prohry": 0}], 6), hide([{"vyhry": 1, "prohry": 3}], 0, "přesně na nule"), hide([{"vyhry": 0, "prohry": 0}], 0, "nezápasil")],
        hints=[("K položkám struktury se dostaneš tečkou.", "Use a dot to reach the fields of a struct."),
               ("Nejdřív spočítej výsledek a teprve pak ošetři, že klesl pod nulu.", "Work out the result first, then handle it dropping below zero.")])

    c.fix("r7_q03", "squire", ("Oprav: panoš, co nezesílí", "Fix: the squire who gains no strength"),
        ("Po každém výcviku má panošovi síla vzrůst o 2. Funkce vycvik ji ale zvýší jen ve své kopii. Oprav to, ať trenink vrátí novou sílu.",
         "After each drill the squire's strength should grow by 2. But vycvik only raises it on its own copy. Fix it so trenink returns the new strength."),
        entry="trenink",
        starter=code("""
            typedef struct {
                int sila;
                int unava;
            } Panos;

            void vycvik(Panos p) {
                p.sila += 2;
                p.unava += 1;
            }

            int trenink(int sila) {
                Panos p = {sila, 0};
                vycvik(p);
                return p.sila;
            }
        """),
        solution=code("""
            typedef struct {
                int sila;
                int unava;
            } Panos;

            void vycvik(Panos *p) {
                p->sila += 2;
                p->unava += 1;
            }

            int trenink(int sila) {
                Panos p = {sila, 0};
                vycvik(&p);
                return p.sila;
            }
        """),
        tests=[show([5], 7), show([1], 3), hide([0], 2, "začátečník")],
        hints=[("Kterou strukturu funkce vycvik mění?", "Which struct does vycvik change?"),
               ("Struktura se předává kopií. Aby šla změnit, předej její adresu a k položkám jdi šipkou.",
                "A struct is passed by copy. To change it pass its address and reach the fields with an arrow.")])

    c.blanks("r7_q04", "castellan", ("Doplň: zamčená pokladna", "Fill in: the locked treasury"),
        ("Kastelánka vybírá nezápornou částku. U nezamčené pokladny s dostatkem zlata částku odečti, jinak zůstatek zachovej. Doplň, jak získat adresu struktury a jak přes ukazatel přistoupit k jejím položkám.",
         "The castellan withdraws a non-negative amount. If the treasury is unlocked and contains enough gold, deduct the amount, otherwise leave the balance alone. Fill in how to get the struct's address and how to access its fields through the pointer."),
        entry="zustatek",
        starter=code("""
            #include <stdbool.h>

            typedef struct {
                int zlato;
                bool zamceno;
            } Pokladna;

            void vyber(Pokladna *p, int castka) {
                if (!p____zamceno && p->zlato >= castka) {
                    p____zlato -= castka;
                }
            }

            int zustatek(int zlato, bool zamceno, int castka) {
                Pokladna p = {zlato, zamceno};
                vyber(____p, castka);
                return p.zlato;
            }
        """),
        solution=code("""
            #include <stdbool.h>

            typedef struct {
                int zlato;
                bool zamceno;
            } Pokladna;

            void vyber(Pokladna *p, int castka) {
                if (!p->zamceno && p->zlato >= castka) {
                    p->zlato -= castka;
                }
            }

            int zustatek(int zlato, bool zamceno, int castka) {
                Pokladna p = {zlato, zamceno};
                vyber(&p, castka);
                return p.zlato;
            }
        """),
        tests=[show([50, False, 20], 30), show([50, True, 20], 50), show([10, False, 30], 10), hide([20, False, 20], 0, "vyber všechno"), hide([0, False, 0], 0, "prázdná")],
        hints=[("Funkce vyber dostala ukazatel, a zustatek má obyčejnou proměnnou.", "vyber received a pointer while zustatek has an ordinary variable."),
               ("Od ukazatele k položce vede šipka, od proměnné k adrese znak &.", "An arrow leads from a pointer to a field, the & sign from a variable to its address.")])

    c.predict("r7_q05", "squire", ("Předpověz: druhy zbroje", "Predict: kinds of armour"),
        ("Členy enum mají celočíselné hodnoty. Bez výslovného přiřazení začínají nulou a každý další je o jedna vyšší než předchozí. Co program o panošově zbroji vypíše?",
         "Enum members have integer values. With no explicit assignments they start at zero and each is one higher than the last. What does the program print about the squire’s armour?"),
        code(r"""
            #include <stdio.h>

            enum Zbroj { KOZENA, KROUZKOVA, PLATOVA };
            enum { MALY = 5, VELKY };

            int main(void) {
                enum Zbroj z = KROUZKOVA;
                switch (z) {
                    case KOZENA:
                        printf("lehka\n");
                        break;
                    case KROUZKOVA:
                        printf("stredni\n");
                        break;
                    default:
                        printf("tezka\n");
                }
                printf("%d %d\n", z, PLATOVA);
                printf("%d\n", VELKY);
                return 0;
            }
        """), "stredni\n1 2\n6",
        hints=[("Od jakého čísla začíná první jméno v enum?", "Which number does the first name in an enum start from?"),
               ("Bez určené hodnoty je další jméno o jedna větší než předchozí.", "Without a given value each name is one more than the one before.")])

    c.write("r7_q06", "armorer", ("Napiš: nákup šípů", "Write: buying arrows"),
        ("Zbrojíř prodává šípy po jednom. Kup jich co nejvíc, nejvýš kusu, a jen za to, co máš. Vrať strukturu Nakup s počtem koupených a se zbylým zlatem. Cena je aspoň 1.",
         "The armourer sells arrows one at a time. Buy as many as you can, no more than kusu, and only with the gold you have. Return a Nakup struct with the number bought and the gold left. The price is at least 1."),
        entry="nakup",
        starter=code("""
            typedef struct {
                int koupeno;
                int zbylo;
            } Nakup;

            Nakup nakup(int zlato, int cena, int kusu) {
                Nakup n = {0, zlato};
                return n;
            }
        """),
        solution=code("""
            typedef struct {
                int koupeno;
                int zbylo;
            } Nakup;

            Nakup nakup(int zlato, int cena, int kusu) {
                Nakup n = {0, zlato};
                while (n.koupeno < kusu && n.zbylo >= cena) {
                    n.zbylo -= cena;
                    n.koupeno++;
                }
                return n;
            }
        """),
        tests=[show([10, 3, 2], {"koupeno": 2, "zbylo": 4}), show([10, 3, 8], {"koupeno": 3, "zbylo": 1}), show([9, 3, 9], {"koupeno": 3, "zbylo": 0}), hide([2, 3, 5], {"koupeno": 0, "zbylo": 2}, "na nic nemáš"), hide([30, 5, 0], {"koupeno": 0, "zbylo": 30}, "nechceš nic")],
        hints=[("Omezují tě dvě věci najednou: chtěný počet a zlato.", "Two things limit you at once: the wanted number and your gold."),
               ("Struktura může nést dva výsledky najednou. Plň ji po kusech.", "A struct can carry two results at once. Fill it piece by piece.")])

    c.predict("r7_q07", "scholar", ("Předpověz: seznam učených", "Predict: the list of scholars"),
        ("Učenec má pole struktur a chce vypsat ty, kdo znají aspoň 3 jazyky. Funkce posud dostává u každého učence stejnou paměť state, takže si v ní může počítat. Co program vypíše?",
         "The scholar has an array of structs and wants the names of those who know at least 3 languages. The function posud gets the same memory state for every scholar, so it can count in it. What does the program print?"),
        code(r"""
            #include <stdio.h>

            typedef struct {
                char jmeno[8];
                int jazyky;
            } Ucenec;

            void posud(Ucenec u, int state[8]) {
                state[0]++;
                if (u.jazyky >= 3) {
                    state[1]++;
                    printf("%s %d\n", u.jmeno, state[0]);
                }
            }

            int main(void) {
                Ucenec kruh[3] = {{"Ota", 2}, {"Iva", 5}, {"Jan", 3}};
                int state[8] = {0};
                for (int i = 0; i < 3; i++) {
                    posud(kruh[i], state);
                }
                printf("%d z %d\n", state[1], state[0]);
                return 0;
            }
        """), "Iva 2\nJan 3\n2 z 3",
        hints=[("Projdi učence po jednom a veď si stranou obě počítadla.", "Go through the scholars one by one and keep both counters on the side."),
               ("Pole state vzniklo jen jednou, takže state[0] roste i u učence, který se nevypíše.",
                "The array state was created once, so state[0] also grows for a scholar who is not printed.")])

    c.fix("r7_q08", "armorer", ("Oprav: štíty se neopotřebovávají", "Fix: the shields never wear out"),
        ("Po bitvě má každý štít o 1 menší výdrž, ale ne pod nulu. Funkce upravuje jen kopie, takže v poli se nic nezmění. Oprav ji.",
         "After a battle every shield loses 1 point of durability, but not below zero. The function only changes copies, so nothing in the array changes. Fix it."),
        entry="opotrebit",
        starter=code("""
            typedef struct {
                int vydrz;
            } Stit;

            void opotrebit(Stit *stity, int pocet) {
                for (int i = 0; i < pocet; i++) {
                    Stit s = stity[i];
                    if (s.vydrz > 0) {
                        s.vydrz--;
                    }
                }
            }
        """),
        solution=code("""
            typedef struct {
                int vydrz;
            } Stit;

            void opotrebit(Stit *stity, int pocet) {
                for (int i = 0; i < pocet; i++) {
                    Stit *s = &stity[i];
                    if (s->vydrz > 0) {
                        s->vydrz--;
                    }
                }
            }
        """),
        tests=[changed([[{"vydrz": 5}, {"vydrz": 1}], 2], [[{"vydrz": 4}, {"vydrz": 0}], 2]), changed([[{"vydrz": 3}], 1], [[{"vydrz": 2}], 1]), changed([[{"vydrz": 0}, {"vydrz": 2}], 2], [[{"vydrz": 0}, {"vydrz": 1}], 2], False)],
        hints=[("Ta proměnná s je to samé místo v paměti jako stity[i], nebo jiné?", "Is the variable s the same place in memory as stity[i] or a different one?"),
               ("Přiřazení struktury vytvoří kopii. Chceš pracovat s originálem, tedy s jeho adresou.",
                "Assigning a struct makes a copy. You want to work on the original, that is on its address.")])

    c.write("r7_q09", "squire", ("Napiš: kdo nastoupí do souboje", "Write: who steps into the ring"),
        ("Panoš vybírá rytíře do souboje. Vrať index nejsilnějšího, který není zraněný (zraneny je 0). Když jsou zranění všichni nebo pole je prázdné, vrať -1. Při shodě rozhoduje dřívější.",
         "The squire picks a knight for the duel. Return the index of the strongest one who is not wounded (zraneny is 0). Return -1 when all are wounded or the array is empty. On a tie the earlier one wins."),
        entry="vyber",
        starter=code("""
            typedef struct {
                int sila;
                int zraneny;
            } Rytir;

            int vyber(const Rytir *r, int pocet) {
                return -1;
            }
        """),
        solution=code("""
            typedef struct {
                int sila;
                int zraneny;
            } Rytir;

            int vyber(const Rytir *r, int pocet) {
                int kdo = -1;
                for (int i = 0; i < pocet; i++) {
                    if (r[i].zraneny == 0 && (kdo == -1 || r[i].sila > r[kdo].sila)) {
                        kdo = i;
                    }
                }
                return kdo;
            }
        """),
        tests=[show([[{"sila": 5, "zraneny": 0}, {"sila": 9, "zraneny": 1}, {"sila": 7, "zraneny": 0}], 3], 2),
               show([[{"sila": 4, "zraneny": 1}], 1], -1), show([[{"sila": 3, "zraneny": 0}, {"sila": 8, "zraneny": 0}], 2], 1),
               hide([[], 0], -1, "nikdo nepřišel"), hide([[{"sila": 6, "zraneny": 0}, {"sila": 6, "zraneny": 0}], 2], 0, "shoda"), hide([[{"sila": 0, "zraneny": 0}], 1], 0, "slabý, ale zdravý")],
        hints=[("Nejdřív rozhodni, jestli rytíř smí nastoupit, a teprve pak ho porovnávej.", "Decide first whether a knight may fight, only then compare him."),
               ("Jako začáteční vítěz poslouží -1, které znamená „zatím nikdo“.", "Use -1 as the starting winner: it means nobody yet.")])

    c.parsons("r7_q10", "herald", ("Seřaď: pokladna turnaje", "Put in order: the tournament purse"),
        ("Hlasatel sčítá výherní mince. Každá položka má hodnotu jedné mince a počet. Vrať celkovou hodnotu. Seřaď řádky, dva jsou navíc.",
         "The herald adds up the prize coins. Each item has the value of one coin and a count. Return the total value. Put the lines in order, two are spare."),
        entry="celkem",
        lines=["typedef struct {", "    int hodnota;", "    int kusy;", "} Mince;", "int celkem(const Mince *m, int pocet) {", "    int soucet = 0;",
               "    for (int i = 0; i < pocet; i++) {", "        soucet += m[i].hodnota * m[i].kusy;", "    }", "    return soucet;", "}"],
        distractors=["        soucet += m[i].hodnota + m[i].kusy;", "        soucet += m->kusy;"],
        tests=[show([[{"hodnota": 5, "kusy": 2}, {"hodnota": 1, "kusy": 7}], 2], 17), show([[{"hodnota": 10, "kusy": 3}], 1], 30), hide([[], 0], 0, "prázdný měšec"), hide([[{"hodnota": 4, "kusy": 0}], 1], 0, "nula kusů")],
        hints=[("Každá položka přispěje hodnotou krát počtem.", "Each item contributes value times count."),
               ("Struktura se definuje před funkcí, která ji používá.", "A struct is defined before the function that uses it.")])

    c.modify("r7_q11", "scholar", ("Uprav: oboustranný prapor", "Modify: the double-sided banner"),
        ("Funkce počítá plátno na prapor. Některé prapory se šijí z obou stran, pak je potřeba dvojnásobek. Přidej do struktury položku dvojity a započítej ji (1 znamená oboustranný).",
         "The function works out the cloth for a banner. Some banners are sewn on both sides and need twice as much. Add a field dvojity to the struct and use it (1 means double-sided)."),
        entry="platno",
        starter=code("""
            typedef struct {
                int sirka;
                int vyska;
            } Prapor;

            int platno(Prapor p) {
                return p.sirka * p.vyska;
            }
        """),
        solution=code("""
            typedef struct {
                int sirka;
                int vyska;
                int dvojity;
            } Prapor;

            int platno(Prapor p) {
                int plocha = p.sirka * p.vyska;
                if (p.dvojity == 1) {
                    plocha *= 2;
                }
                return plocha;
            }
        """),
        tests=[show([{"sirka": 3, "vyska": 4, "dvojity": 0}], 12), show([{"sirka": 3, "vyska": 4, "dvojity": 1}], 24), show([{"sirka": 2, "vyska": 2, "dvojity": 1}], 8), hide([{"sirka": 0, "vyska": 9, "dvojity": 1}], 0, "bez šířky"), hide([{"sirka": 5, "vyska": 6, "dvojity": 0}], 30)],
        hints=[("Nejdřív musí struktura novou položku vůbec mít.", "First the struct has to have the new field at all."),
               ("Spočítej plochu jedné strany a podle nové položky ji případně zdvojnásob.", "Work out the area of one side and double it depending on the new field.")])

    c.hack("r7_q12", "herald", ("Cvičný hack: tupé kopí", "Practice hack: the blunt lance"),
        ("Hlasatelovo cvičné kopí zraní jen tehdy, když má ostrý hrot. Měnit smíš jen řádek s [EDIT]. Uprav kopí, aby nezranilo.",
         "The herald's practice lance only hurts with a sharp point. You may only change the line marked [EDIT]. Change the lance so it cannot hurt."),
        "vypad",
        code("""
            #include <stdbool.h>

            enum Hrot { TUPY, OSTRY };

            typedef struct {
                int sila;
                enum Hrot hrot;
            } Kopi;

            Spell vypad(Target *t, Target *hlasatel) {
                Kopi kopi = {11, OSTRY};   // [EDIT]
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                if (kopi.hrot == OSTRY) {
                    s.damage = kopi.sila;
                }
                return s;
            }
        """),
        code("""
            #include <stdbool.h>

            enum Hrot { TUPY, OSTRY };

            typedef struct {
                int sila;
                enum Hrot hrot;
            } Kopi;

            Spell vypad(Target *t, Target *hlasatel) {
                Kopi kopi = {11, TUPY};   // [EDIT]
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                if (kopi.hrot == OSTRY) {
                    s.damage = kopi.sila;
                }
                return s;
            }
        """),
        hints=[("Která položka struktury rozhoduje o tom, jestli se zásah počítá?", "Which field of the struct decides whether the hit counts?"),
               ("Hodnoty struktury zapíšeš v pořadí, v jakém jsou položky.", "Values of a struct are written in the order of its fields.")])

    # ---- malé úlohy polních úkolů

    c.field(7, ("Plachta má rozměry a a b uložené ve struktuře. Vrať její plochu, pro nulový rozměr 0.",
                "A sail’s dimensions a and b are stored in a struct. Return its area, or 0 if either dimension is zero."),
        entry="obsah",
        starter="typedef struct {\n    int a;\n    int b;\n} Obdelnik;\n\nint obsah(Obdelnik o) {\n    return o.a + o.b;\n}\n",
        solution="typedef struct {\n    int a;\n    int b;\n} Obdelnik;\n\nint obsah(Obdelnik o) {\n    return o.a * o.b;\n}\n",
        tests=[show([{"a": 2, "b": 5}], 10), show([{"a": 4, "b": 4}], 16), hide([{"a": 0, "b": 7}], 0)])
    c.field(7, ("Vrať, kolik let má kniha v roce 1500. Program se nepřeloží.", "Return how old the book is in the year 1500. The code does not compile."),
        entry="stari",
        starter="typedef struct {\n    int rok;\n} Kniha;\n\nint stari(const Kniha *k) {\n    return 1500 - k.rok;\n}\n",
        solution="typedef struct {\n    int rok;\n} Kniha;\n\nint stari(const Kniha *k) {\n    return 1500 - k->rok;\n}\n",
        tests=[show([{"rok": 1420}], 80), show([{"rok": 1500}], 0), hide([{"rok": 1100}], 400)])
    c.field(7, ("Přidej jedničku k počtu kusů ve struktuře přes ukazatel.", "Add one to the count in the struct through a pointer."),
        entry="pridej",
        starter="typedef struct {\n    int pocet;\n} Sklad;\n\nvoid pridej(Sklad *s) {\n    s->pocet = 1;\n}\n",
        solution="typedef struct {\n    int pocet;\n} Sklad;\n\nvoid pridej(Sklad *s) {\n    s->pocet += 1;\n}\n",
        tests=[changed([[{"pocet": 4}]], [[{"pocet": 5}]]), changed([[{"pocet": 9}]], [[{"pocet": 10}]]), changed([[{"pocet": 0}]], [[{"pocet": 1}]], False)])
    c.field(7, ("Sečti váhy všech balíků v poli struktur.", "Add up the weights of all parcels in the array of structs."),
        entry="vaha",
        starter="typedef struct {\n    int vaha;\n} Balik;\n\nint vaha(const Balik *b, int n) {\n    int s = 0;\n    for (int i = 1; i < n; i++) {\n        s += b[i].vaha;\n    }\n    return s;\n}\n",
        solution="typedef struct {\n    int vaha;\n} Balik;\n\nint vaha(const Balik *b, int n) {\n    int s = 0;\n    for (int i = 0; i < n; i++) {\n        s += b[i].vaha;\n    }\n    return s;\n}\n",
        tests=[show([[{"vaha": 2}, {"vaha": 3}], 2], 5), show([[{"vaha": 7}], 1], 7), hide([[], 0], 0)])
    c.field(7, ("Hlasatel pouští do červeného stanu jen nositele rudé vlajky. Vrať 1 pro barvu CERVENA, jinak 0.",
                "The herald lets only red flag bearers into the red tent. Return 1 for the colour CERVENA (red), otherwise 0."),
        entry="cervena",
        starter="enum Barva { CERVENA, MODRA, ZELENA };\ntypedef struct {\n    enum Barva barva;\n} Vlajka;\n\nint cervena(Vlajka v) {\n    return v.barva == MODRA;\n}\n",
        solution="enum Barva { CERVENA, MODRA, ZELENA };\ntypedef struct {\n    enum Barva barva;\n} Vlajka;\n\nint cervena(Vlajka v) {\n    return v.barva == CERVENA;\n}\n",
        tests=[show([{"barva": 0}], 1), show([{"barva": 1}], 0), hide([{"barva": 2}], 0)])

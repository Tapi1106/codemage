"""C, oblast 6: Propast Ukazatelů. &, *, NULL, změna přes ukazatel a posun ukazatele."""
from kit import changed, code, hide, show

TARGETS = ("V testech vidíš u ukazatele v hranatých závorkách hodnotu, na kterou ukazuje.",
           "In the tests the value a pointer points to is shown in square brackets.")


def fill(c):
    c.demo("r6_d1", "warden", ("Ukázka: lano přes propast", "Demo: a rope across the chasm"),
        ("Spusť program. Znak & vrátí adresu proměnné a ukazatel ji uchová. Hvězdička před ukazatelem znamená hodnotu na té adrese, ke čtení i k zápisu.",
         "Run the program. The & sign gives the address of a variable and a pointer keeps it. A star in front of a pointer means the value at that address, for reading and writing."),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int lano = 12;
                int *p = &lano;
                printf("delka %d\n", *p);
                *p = 20;
                printf("nova delka %d\n", lano);
                int rada[3] = {4, 5, 6};
                int *q = rada;
                q++;
                printf("druhy uzel %d\n", *q);
                return 0;
            }
        """))

    c.predict("r6_q01", "cartographer", ("Předpověz: kam ukazuje mapa", "Predict: where the map points"),
        ("Kartograf má ukazatel, který přepíná mezi dvěma mapami. Co program vypíše?",
         "The cartographer has a pointer that switches between two maps. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int sever = 3;
                int jih = 8;
                int *cil = &sever;
                *cil = 10;
                cil = &jih;
                *cil += 1;
                printf("%d %d\n", sever, jih);
                printf("%d\n", *cil);
                return 0;
            }
        """), "10 9\n9",
        hints=[("Sleduj, na kterou proměnnou cil ukazuje po každém řádku.", "Follow which variable cil points at after each line."),
               ("Přiřazení do cil mění, kam ukazuje. Přiřazení do *cil mění samotnou proměnnou.",
                "Assigning to cil changes where it points. Assigning to *cil changes the variable itself.")])

    c.write("r6_q02", "collector", ("Napiš: prohoď dvě relikvie", "Write: swap two relics"),
        ("Sběratel má na dvou podstavcích čísla relikvií a chce je prohodit. Funkce dostane adresy obou a upraví je. Nic nevrací. " + TARGETS[0],
         "The collector has relic numbers on two pedestals and wants them swapped. The function gets the addresses of both and changes them. It returns nothing. " + TARGETS[1]),
        entry="prohod",
        starter=code("""
            void prohod(int *a, int *b) {
                // prohoď hodnoty na obou adresách
            }
        """),
        solution=code("""
            void prohod(int *a, int *b) {
                int docasne = *a;
                *a = *b;
                *b = docasne;
            }
        """),
        tests=[changed([[3], [7]], [[7], [3]]), changed([[-1], [5]], [[5], [-1]]), changed([[4], [4]], [[4], [4]], False), changed([[0], [9]], [[9], [0]], False)],
        hints=[("Když přepíšeš první hodnotu, kde zůstane její původní podoba?", "Once you overwrite the first value, where does the original live on?"),
               ("Jednu hodnotu si odlož do obyčejné proměnné, pak teprve přepisuj.", "Put one value aside in an ordinary variable first, only then overwrite.")])

    c.blanks("r6_q03", "cartographer", ("Doplň: kotva v mapě", "Fill in: an anchor on the map"),
        ("Kartograf posouvá kotvu přes ukazatel o 5 polí. Doplň, jak získat adresu a jak se dostat k hodnotě.",
         "The cartographer moves an anchor 5 squares through a pointer. Fill in how to get the address and how to reach the value."),
        entry="kotva",
        starter=code("""
            int kotva(int poloha) {
                int *p = ____poloha;
                ____p = ____p + 5;
                return poloha;
            }
        """),
        solution=code("""
            int kotva(int poloha) {
                int *p = &poloha;
                *p = *p + 5;
                return poloha;
            }
        """),
        tests=[show([1], 6), show([10], 15), hide([0], 5, "od začátku"), hide([-5], 0, "záporná poloha")],
        hints=[("Jeden znak bere adresu, jiný jde po adrese.", "One sign takes an address, another follows it."),
               ("& je adresa proměnné, * je hodnota na adrese.", "& is the address of a variable, * is the value at an address.")])

    c.fix("r6_q04", "warden", ("Oprav: stráž bez lampy", "Fix: the guard without a lamp"),
        ("Strážkyně Vesna čte sílu plamene přes ukazatel. Když lampa chybí, předá se NULL. Oprav funkci, aby v takovém případě vrátila -1. U zhasnuté lampy vrať její hodnotu 0.",
         "Warden Vesna reads the strength of the flame through a pointer. A missing lamp is passed as NULL. Fix the function so it returns -1 in that case. An unlit lamp still has a reading of 0."),
        entry="plamen",
        starter=code("""
            #include <stddef.h>

            int plamen(const int *lampa) {
                return *lampa;
            }
        """),
        solution=code("""
            #include <stddef.h>

            int plamen(const int *lampa) {
                if (lampa == NULL) {
                    return -1;
                }
                return *lampa;
            }
        """),
        tests=[show([[4]], 4), show([None], -1), hide([[0]], 0, "lampa vyhasla")],
        hints=[("Než za ukazatelem něco přečteš, zjisti, jestli vůbec někam ukazuje.", "Before you read through a pointer, find out whether it points anywhere."),
               ("Prázdný ukazatel se porovnává s NULL. Je to jiný případ než lampa s nulovým plamenem.",
                "An empty pointer is compared with NULL. That differs from a lamp with a zero flame.")],
        similar=(("Dopis v prázdné schránce", "A letter in an empty box"), "#include <stddef.h>\n\nint strany(const int *dopis) {\n    if (dopis == NULL) {\n        return 0;\n    }\n    return *dopis;\n}",
                 ("Nejdřív kontrola NULL, čtení až potom.", "Check for NULL first, read only afterwards.")))

    c.write("r6_q05", "lamplighter", ("Napiš: obchůzka s lampami", "Write: the lamp round"),
        ("Lampář má jas lamp v poli. Spočítej, kolik lamp svítí (jas větší než 0), a najdi nejvyšší jas. Obě čísla zapiš přes ukazatele sviti a nejvic. Když nesvítí nic, obě jsou 0. Jas není záporný. " + TARGETS[0],
         "The lamplighter keeps lamp brightness in an array. Count the lamps that are lit (brightness above 0) and find the highest brightness. Write both numbers through the pointers sviti and nejvic. If nothing is lit both are 0. Brightness is never negative. " + TARGETS[1]),
        entry="obchuzka",
        starter=code("""
            void obchuzka(const int *lampy, int pocet, int *sviti, int *nejvic) {
                *sviti = 0;
                *nejvic = 0;
            }
        """),
        solution=code("""
            void obchuzka(const int *lampy, int pocet, int *sviti, int *nejvic) {
                *sviti = 0;
                *nejvic = 0;
                for (int i = 0; i < pocet; i++) {
                    if (lampy[i] > 0) {
                        (*sviti)++;
                    }
                    if (lampy[i] > *nejvic) {
                        *nejvic = lampy[i];
                    }
                }
            }
        """),
        tests=[changed([[3, 0, 5], 3, [0], [0]], [[3, 0, 5], 3, [2], [5]]), changed([[1, 1], 2, [9], [9]], [[1, 1], 2, [2], [1]]),
               changed([[0, 0], 2, [7], [7]], [[0, 0], 2, [0], [0]], False), changed([[], 0, [1], [1]], [[], 0, [0], [0]], False), changed([[8, 2, 4], 3, [0], [0]], [[8, 2, 4], 3, [3], [8]], False)],
        hints=[("Funkce nic nevrací, výsledky nechává na adresách, které dostala.", "The function returns nothing: it leaves the results at the addresses it got."),
               ("Na začátku obě hodnoty vynuluj. Pozor, *sviti++ posune ukazatel, ne hodnotu. Pomohou závorky.",
                "Zero both values at the start. Careful: *sviti++ moves the pointer, not the value. Brackets help.")])

    c.predict("r6_q06", "lamplighter", ("Předpověz: kroky po lampách", "Predict: stepping along the lamps"),
        ("Lampář jde ukazatelem po řadě lamp. p++ posune o jednu lampu, *(p + 2) se podívá o dvě dál. Co program vypíše?",
         "The lamplighter walks a pointer along a row of lamps. p++ moves on by one lamp and *(p + 2) looks two further. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int jas[4] = {10, 20, 30, 40};
                int *p = jas;
                printf("%d\n", *p);
                p++;
                printf("%d\n", *p);
                printf("%d\n", *(p + 2));
                printf("%d\n", (int)(p - jas));
                return 0;
            }
        """), "10\n20\n40\n1",
        hints=[("Které lampě patří p po jednom posunu?", "Which lamp does p belong to after one step?"),
               ("Rozdíl dvou ukazatelů do téhož pole je počet prvků mezi nimi.", "The difference of two pointers into one array is the number of elements between them.")])

    c.fix("r6_q07", "forger", ("Oprav: výheň, co už vyhasla", "Fix: the furnace that is already gone"),
        ("Kovářka haldy chce dvojnásobek žáru. Pomocná funkce vrací adresu proměnné, která po návratu přestane existovat. Oprav to, ať kovani vrátí správné číslo.",
         "The heap smith wants twice the heat. The helper returns the address of a variable that stops existing after the return. Fix it so kovani returns the right number."),
        entry="kovani",
        starter=code("""
            int *zdvojeny(int zar) {
                int vysledek = zar * 2;
                return &vysledek;
            }

            int kovani(int zar) {
                int *p = zdvojeny(zar);
                return *p;
            }
        """),
        solution=code("""
            void zdvojeny(int zar, int *vysledek) {
                *vysledek = zar * 2;
            }

            int kovani(int zar) {
                int vysledek = 0;
                zdvojeny(zar, &vysledek);
                return vysledek;
            }
        """),
        tests=[show([5], 10), show([300], 600), hide([0], 0, "studená pec")],
        hints=[("Kde proměnná vysledek bydlí a co se s tím místem stane po return?", "Where does the variable vysledek live and what happens to that place after return?"),
               ("Místní proměnná zaniká s koncem funkce. Ať volající připraví místo a funkce do něj zapíše, nebo vrať rovnou hodnotu.",
                "A local variable dies when the function ends. Let the caller provide the place and have the function write into it, or just return the value.")])

    c.write("r6_q08", "cartographer", ("Napiš: stezka do nuly", "Write: the trail up to zero"),
        ("Kartograf má délky úseků stezky v poli, které končí nulou. Vrať celkovou délku. Projdi pole posouváním ukazatele, dokud nenarazíš na nulu. Délky jsou kladné.",
         "The cartographer keeps trail sections in an array that ends with a zero. Return the total length. Walk the array by moving a pointer until you hit the zero. Sections are positive."),
        entry="stezka",
        starter=code("""
            int stezka(const int *useky) {
                return 0;
            }
        """),
        solution=code("""
            int stezka(const int *useky) {
                int celkem = 0;
                while (*useky != 0) {
                    celkem += *useky;
                    useky++;
                }
                return celkem;
            }
        """),
        tests=[show([[3, 4, 0]], 7), show([[5, 5, 5, 0]], 15), show([[9, 0]], 9), hide([[0]], 0, "žádný úsek"), hide([[1, 2, 3, 4, 5, 0]], 15)],
        hints=[("Délku pole nedostaneš. Zarážkou je poslední hodnota.", "You are not given the length. The last value marks the end."),
               ("Dokud hodnota na adrese není nula, přičti ji a posuň ukazatel o jeden prvek.",
                "While the value at the address is not zero, add it and move the pointer by one element.")])

    c.modify("r6_q09", "forger", ("Uprav: přesun z výhně do skladu", "Modify: moving ingots from the forge"),
        ("Funkce jen přidá ingoty do skladu, jako by se braly ze vzduchu. Uprav ji, aby je z výhně opravdu odnesla. Víc, než ve výhni leží, se přesunout nedá. " + TARGETS[0],
         "The function just adds ingots to the store as if they came from nowhere. Change it so they really leave the forge. You cannot move more than the forge holds. " + TARGETS[1]),
        entry="presun",
        starter=code("""
            void presun(int *vyhen, int *sklad, int kusy) {
                *sklad += kusy;
            }
        """),
        solution=code("""
            void presun(int *vyhen, int *sklad, int kusy) {
                if (kusy > *vyhen) {
                    kusy = *vyhen;
                }
                *vyhen -= kusy;
                *sklad += kusy;
            }
        """),
        tests=[changed([[10], [2], 3], [[7], [5], 3]), changed([[2], [0], 5], [[0], [2], 5]), changed([[4], [4], 4], [[0], [8], 4], False), changed([[0], [6], 2], [[0], [6], 2], False)],
        hints=[("Co z jednoho místa zmizí, to na druhém přibude.", "What leaves one place arrives at the other."),
               ("Nejdřív omez počet tím, co ve výhni je, a teprve pak měň obě hodnoty.", "Limit the amount by what the forge holds first, then change both values.")])

    c.predict("r6_q10", "collector", ("Předpověz: dva klíče, jedna truhla", "Predict: two keys, one chest"),
        ("Sběratel dal dva ukazatele na stejnou truhlu a jeden z nich pak přesměroval. Co program vypíše?",
         "The collector made two pointers to one chest and later turned one of them elsewhere. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int truhla = 100;
                int *a = &truhla;
                int *b = a;
                *a -= 30;
                *b -= 30;
                printf("%d\n", truhla);
                int krabice = 5;
                b = &krabice;
                *b = *a + *b;
                printf("%d %d %d\n", krabice, *a, truhla);
                return 0;
            }
        """), "40\n45 40 40",
        hints=[("Kolik různých čísel v paměti jsou a a b na začátku?", "How many different numbers in memory do a and b stand for at the start?"),
               ("Kopie ukazatele ukazuje na tutéž věc. Přiřazení do b samotného mění jen b.",
                "A copy of a pointer points at the same thing. Assigning to b itself only changes b.")])

    c.blanks("r6_q11", "lamplighter", ("Doplň: dolít olej", "Fill in: top up the oil"),
        ("Lampář dolévá olej do lampy přes funkci dolij, která mění proměnnou volajícího. Doplň tři mezery.",
         "The lamplighter tops up a lamp through the function dolij, which changes the caller's variable. Fill in the three gaps."),
        entry="vecer",
        starter=code("""
            void dolij(____ olej, int kolik) {
                ____ += kolik;
            }

            int vecer(int zbytek) {
                dolij(____zbytek, 5);
                return zbytek;
            }
        """),
        solution=code("""
            void dolij(int *olej, int kolik) {
                *olej += kolik;
            }

            int vecer(int zbytek) {
                dolij(&zbytek, 5);
                return zbytek;
            }
        """),
        tests=[show([2], 7), show([0], 5), hide([95], 100, "skoro plná")],
        hints=[("Funkce musí dostat adresu, ne kopii čísla.", "The function needs an address, not a copy of the number."),
               ("Typ parametru má hvězdičku, uvnitř se jde po adrese a volající ji bere znakem &.",
                "The parameter type has a star, inside you follow the address and the caller takes it with &.")])

    c.hack("r6_q12", "collector", ("Cvičný hack: propad", "Practice hack: the sinkhole"),
        ("Sběratelova past zasáhne tak silně, jak říká číslo, na které ukazuje p. Měnit smíš jen řádek s [EDIT]. Přesměruj ukazatel na neškodné místo.",
         "The collector's trap hits as hard as the number p points at. You may only change the line marked [EDIT]. Turn the pointer to a harmless place."),
        "propad",
        code("""
            #include <stdbool.h>

            Spell propad(Target *t, Target *sberatel) {
                int pasti[3] = {0, 7, 13};
                const int *p = pasti + 2;   // [EDIT]
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                s.damage = *p;
                return s;
            }
        """),
        code("""
            #include <stdbool.h>

            Spell propad(Target *t, Target *sberatel) {
                int pasti[3] = {0, 7, 13};
                const int *p = pasti;   // [EDIT]
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                s.damage = *p;
                return s;
            }
        """),
        hints=[("Na kterém místě pole leží nula?", "Which place in the array holds zero?"),
               ("Jméno pole samotné ukazuje na první prvek.", "The array name on its own points at the first element.")])

    # ---- malé úlohy polních úkolů

    c.field(6, ("Lampář uložil jas lampy. Nastav hodnotu na předané adrese na nulu, ať lampa zhasne.",
                "The lamplighter has stored the brightness of a lamp. Set the value at the supplied address to zero to put it out."),
        entry="vynuluj",
        starter="void vynuluj(int *x) {\n    x = 0;\n}\n",
        solution="void vynuluj(int *x) {\n    *x = 0;\n}\n",
        tests=[changed([[5]], [[0]]), changed([[-3]], [[0]]), changed([[0]], [[0]], False)])
    c.field(6, ("Vrať hodnotu za ukazatelem, nebo 0, když je ukazatel NULL.", "Return the value behind the pointer, or 0 when the pointer is NULL."),
        entry="hodnota",
        starter="#include <stddef.h>\n\nint hodnota(const int *p) {\n    return *p;\n}\n",
        solution="#include <stddef.h>\n\nint hodnota(const int *p) {\n    if (p == NULL) {\n        return 0;\n    }\n    return *p;\n}\n",
        tests=[show([[9]], 9), show([None], 0), hide([[-2]], -2)])
    c.field(6, ("Prohoď hodnoty na adresách a a b.", "Swap the values at addresses a and b."),
        entry="vymen",
        starter="void vymen(int *a, int *b) {\n    *a = *b;\n    *b = *a;\n}\n",
        solution="void vymen(int *a, int *b) {\n    int t = *a;\n    *a = *b;\n    *b = t;\n}\n",
        tests=[changed([[1], [2]], [[2], [1]]), changed([[8], [3]], [[3], [8]]), changed([[5], [5]], [[5], [5]], False)])
    c.field(6, ("Kartograf má neprázdné pole délek úseků. Vrať délku posledního úseku a dostaň se k němu posunem ukazatele.",
                "The cartographer has a non-empty array of section lengths. Return the last length, using pointer arithmetic to reach it."),
        entry="konec",
        starter="int konec(const int *p, int n) {\n    return *p + n - 1;\n}\n",
        solution="int konec(const int *p, int n) {\n    return *(p + n - 1);\n}\n",
        tests=[show([[4, 8, 6], 3], 6), show([[7, 1], 2], 1), hide([[5], 1], 5)])
    c.field(6, ("vysledek má vrátit dvojnásobek. Pomocná funkce mění hodnotu přes adresu.", "vysledek should return twice the number. The helper changes the value through its address."),
        entry="vysledek",
        starter="void zdvoj(int *v) {\n    *v *= 2;\n}\n\nint vysledek(int x) {\n    zdvoj(x);\n    return x;\n}\n",
        solution="void zdvoj(int *v) {\n    *v *= 2;\n}\n\nint vysledek(int x) {\n    zdvoj(&x);\n    return x;\n}\n",
        tests=[show([4], 8), show([-1], -2), hide([0], 0)])
    c.field(6, ("Přičti krok k hodnotě, na kterou ukazuje parametr.", "Add the step to the value the parameter points at."),
        entry="pricti",
        starter="void pricti(int *p, int krok) {\n    *p = krok;\n}\n",
        solution="void pricti(int *p, int krok) {\n    *p += krok;\n}\n",
        tests=[changed([[10], 3], [[13], 3]), changed([[1], 1], [[2], 1]), changed([[4], 0], [[4], 0], False)])

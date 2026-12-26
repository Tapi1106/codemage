"""C, oblast 11: Město Hlaviček. Prototypy, static funkce a stav, rozhraní modulu."""
from kit import code, hide, rule, show


def fill(c):
    c.fix("r11_q01", "watchman", ("Směny na hradbách", "Shifts on the walls"),
        ("Jedna směna na hradbách trvá tři hodiny a i započatá se počítá celá. V každé stojí dva strážní. Funkce straze má vrátit, kolik strážních za noc vystřídám. Překladač ji ale odmítá, protože funkci smeny potká dřív, než o ní ví. Prototyp je hlavička funkce ukončená středníkem, napsaná před prvním použitím. Doplň ho.",
         "One shift on the walls lasts three hours and a started one counts in full. Two guards stand in each. The function straze should return how many guards rotate through a night. The compiler rejects it because it meets the function smeny before it knows about it. A prototype is the function header ending with a semicolon, written before the first use. Add it."),
        entry="straze",
        starter=code("""
            int straze(int hodin) {
                return 2 * smeny(hodin);
            }

            int smeny(int hodin) {
                return (hodin + 2) / 3;
            }
        """),
        solution=code("""
            int smeny(int hodin);

            int straze(int hodin) {
                return 2 * smeny(hodin);
            }

            int smeny(int hodin) {
                return (hodin + 2) / 3;
            }
        """),
        tests=[show([9], 6), show([10], 8), hide([0], 0, "žádná noc"), hide([1], 2)],
        hints=[("Čti program shora dolů jako překladač. Které jméno v tu chvíli ještě nezná?",
                "Read the program from the top like the compiler. Which name does it not know yet?"),
               ("Prototyp slibuje, že funkce existuje: typ, jméno a parametry, za nimi středník.",
                "A prototype promises the function exists: type, name and parameters followed by a semicolon.")])

    c.write("r11_q02", "surveyor", ("Čísla nových parcel", "Numbers for new plots"),
        ("Parcely číslujeme od 101 po pěti: 101, 106, 111 a tak dál. Dopiš dalsi_parcela tak, aby při každém zavolání vrátila další číslo. Potřebuje si mezi voláními něco pamatovat, k tomu slouží static před proměnnou uvnitř funkce. Funkci parcela neměň, ta vrací číslo přidělené jako poslední z daného počtu a při nule vrací 0.",
         "We number plots from 101 in steps of five: 101, 106, 111 and so on. Finish dalsi_parcela so that every call returns the next number. It has to remember something between calls, which is what static in front of a variable inside a function does. Leave the function parcela alone: it returns the last number handed out for the given count and 0 for zero."),
        entry="parcela",
        starter=code("""
            int dalsi_parcela(void) {
                int cislo = 101;
                return cislo;
            }

            int parcela(int kolik) {
                int posledni = 0;
                for (int i = 0; i < kolik; i++) {
                    posledni = dalsi_parcela();
                }
                return posledni;
            }
        """),
        solution=code("""
            int dalsi_parcela(void) {
                static int dalsi = 101;
                int cislo = dalsi;
                dalsi += 5;
                return cislo;
            }

            int parcela(int kolik) {
                int posledni = 0;
                for (int i = 0; i < kolik; i++) {
                    posledni = dalsi_parcela();
                }
                return posledni;
            }
        """),
        tests=[show([1], 101), show([3], 111), hide([0], 0, "nic se nepřiděluje"), hide([10], 146)],
        uses=[rule(r"\bstatic\b", "Poslední číslo si má pamatovat static proměnná.", "A static variable has to remember the last number.")],
        hints=[("Obyčejná proměnná ve funkci začíná při každém volání znovu.", "An ordinary variable in a function starts over on every call."),
               ("static proměnná dostane počáteční hodnotu jen jednou a mezi voláními si ji drží.",
                "A static variable is initialised only once and keeps its value between calls.")])

    c.modify("r11_q03", "bridgekeeper", ("Nosnost mostu", "The load limit of the bridge"),
        ("Hlídám, kolik centů je zrovna na mostě. Kladná událost je vůz, který chce vjet, záporná je vůz odjíždějící s tou vahou. Teď pouštím všechny a odjezdy nepočítám. Uprav to: vůz, se kterým by váha přesáhla 500, na most nesmí, a odjezd váhu odečte. Funkce provoz vrátí, kolik na mostě zůstalo. Odjíždějí jen vozy, které na mostě jsou.",
         "I watch how many hundredweights are on the bridge. A positive event is a wagon that wants to drive on, a negative one is a wagon of that weight leaving. Right now I let everybody on and ignore departures. Change it: a wagon that would push the weight over 500 may not enter, and a departure subtracts its weight. The function provoz returns what is left on the bridge. Only wagons that are on the bridge ever leave."),
        entry="provoz",
        starter=code("""
            #include <stdbool.h>

            static int na_mostu = 0;

            static bool vpust(int vaha) {
                na_mostu += vaha;
                return true;
            }

            int provoz(const int udalosti[], int n) {
                for (int i = 0; i < n; i++) {
                    if (udalosti[i] > 0) {
                        vpust(udalosti[i]);
                    }
                }
                return na_mostu;
            }
        """),
        solution=code("""
            #include <stdbool.h>

            static int na_mostu = 0;

            static bool vpust(int vaha) {
                if (na_mostu + vaha > 500) {
                    return false;
                }
                na_mostu += vaha;
                return true;
            }

            int provoz(const int udalosti[], int n) {
                for (int i = 0; i < n; i++) {
                    if (udalosti[i] > 0) {
                        vpust(udalosti[i]);
                    } else {
                        na_mostu += udalosti[i];
                    }
                }
                return na_mostu;
            }
        """),
        tests=[show([[200, 100, -200], 3], 100), show([[300, 300], 2], 300), hide([[500], 1], 500, "přesně nosnost"),
               hide([[400, 200, -400, 200], 4], 200), hide([[501], 1], 0)],
        hints=[("Rozhodnutí o vjezdu patří na jedno místo, do funkce vpust.", "The decision about entering belongs in one place, the function vpust."),
               ("Než váhu přičteš, zeptej se, jaký by byl součet po vjezdu.", "Before adding the weight, ask what the total would be after the wagon enters.")])

    c.write("r11_q04", "notary", ("Smlouva mezi funkcemi", "A contract between functions"),
        ("Zápis listiny stojí 2.5 groše za stranu a 1 groš za pečeť. Funkce zaplatit účtuje dva opisy. Cenu jednoho opisu počítej ve vlastní funkci cena_zapisu a tu napiš až pod funkci zaplatit. Aby o ní zaplatit vědělo, patří nad něj její prototyp.",
         "Writing a deed costs 2.5 groats per page plus 1 groat for the seal. The function zaplatit charges for two copies. Work out the price of one copy in your own function cena_zapisu and write it below zaplatit. For zaplatit to know about it, its prototype goes above."),
        entry="zaplatit",
        starter=code("""
            double zaplatit(int stran) {
                (void)stran;
                return 0.0;
            }
        """),
        solution=code("""
            double cena_zapisu(int stran);

            double zaplatit(int stran) {
                return cena_zapisu(stran) * 2;
            }

            double cena_zapisu(int stran) {
                return stran * 2.5 + 1.0;
            }
        """),
        tests=[show([2], 12.0), show([3], 17.0), hide([0], 2.0, "jen pečeť"), hide([1], 7.0)],
        uses=[rule(r"\bdouble\s+cena_zapisu\s*\(\s*int(\s+\w+)?\s*\)\s*;", "Nad funkci zaplatit napiš prototyp funkce cena_zapisu.",
                   "Write a prototype of cena_zapisu above zaplatit.")],
        hints=[("Prototyp je hlavička funkce zakončená středníkem.", "A prototype is the header of the function ended by a semicolon."),
               ("Prototyp a definice se musí shodnout v typu výsledku i v typech parametrů.",
                "A prototype and its definition must agree on the result type and the parameter types.")])

    c.predict("r11_q05", "watchman", ("Předpověz: dvoje čárky na zdi", "Predict: two tallies on the wall"),
        ("Po každé obchůzce si dělám čárku dvakrát: jednu na tabulku, kterou pokaždé smažu, a druhou na zeď. Zeď je static proměnná. Co program vypíše?",
         "After every round I make a mark twice: one on a slate that I wipe every time and one on the wall. The wall is a static variable. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int obchuzka(void) {
                int tabulka = 0;
                static int zed = 0;
                tabulka++;
                zed++;
                return zed * 10 + tabulka;
            }

            int main(void) {
                for (int i = 0; i < 3; i++) {
                    printf("%d\n", obchuzka());
                }
                return 0;
            }
        """), "11\n21\n31",
        hints=[("Projdi tři volání a u každého si zapiš obě proměnné.", "Walk through the three calls and note both variables for each."),
               ("Jedna proměnná vzniká při každém volání znovu, druhá si hodnotu drží.", "One variable is created anew on every call, the other keeps its value.")])

    c.write("r11_q06", "surveyor", ("Výměra celé ulice", "The area of a whole street"),
        ("Dostaneš šířky a délky parcel v jedné ulici. Vrať jejich celkovou výměru. Parcela s nulovým nebo záporným rozměrem je chyba v knize a nepočítá se. Plochu jedné parcely počítej ve funkci plocha. Slovo static před funkcí znamená, že je jen pro vnitřní potřebu tohoto souboru.",
         "You get the widths and lengths of the plots in one street. Return their total area. A plot with a zero or negative side is a mistake in the book and does not count. Compute the area of one plot in the function plocha. The word static in front of a function means it is for internal use in this file only."),
        entry="vymera",
        starter=code("""
            static int plocha(int sirka, int delka);

            int vymera(const int sirky[], const int delky[], int n) {
                return 0;
            }

            static int plocha(int sirka, int delka) {
                return 0;
            }
        """),
        solution=code("""
            static int plocha(int sirka, int delka);

            int vymera(const int sirky[], const int delky[], int n) {
                int celkem = 0;
                for (int i = 0; i < n; i++) {
                    celkem += plocha(sirky[i], delky[i]);
                }
                return celkem;
            }

            static int plocha(int sirka, int delka) {
                if (sirka <= 0 || delka <= 0) {
                    return 0;
                }
                return sirka * delka;
            }
        """),
        tests=[show([[2, 3], [5, 4], 2], 22), show([[10], [10], 1], 100), hide([[-2, 3], [-5, 4], 2], 12, "dva záporné rozměry"),
               hide([[0, 7], [9, 0], 2], 0), hide([[], [], 0], 0, "prázdná ulice")],
        hints=[("Kontrolu rozměrů dej do funkce pro jednu parcelu. Součet pak bude jednoduchý.",
                "Put the check of the sides into the function for one plot. The sum then stays simple."),
               ("Dvě záporná čísla dají kladný součin, proto se dívej na rozměry, ne na výsledek.",
                "Two negatives give a positive product, so look at the sides, not at the result.")])

    c.write("r11_q07", "notary", ("Ve které čtvrti je nejvíc lidí", "The most crowded quarter"),
        ("Do matriky mi chodí čísla čtvrtí nových obyvatel, čtvrti jsou 1 až 4. Jiné číslo je překlep a přeskoč ho. Vrať číslo čtvrti s nejvíc přírůstky, při shodě tu s menším číslem a bez platných zápisů 0. Stav drží pole pocty, pracují s ním funkce zapis a nejplnejsi. Dopiš je i nejlidnatejsi.",
         "Quarter numbers of new residents come into my register, the quarters are 1 to 4. Any other number is a typo, skip it. Return the quarter with the most newcomers, on a tie the lower number, and 0 with no valid entries. The array pocty holds the state and the functions zapis and nejplnejsi work with it. Finish them and nejlidnatejsi."),
        entry="nejlidnatejsi",
        starter=code("""
            static int pocty[5];

            static void zapis(int ctvrt) {
            }

            static int nejplnejsi(void) {
                return 0;
            }

            int nejlidnatejsi(const int ctvrti[], int n) {
                return 0;
            }
        """),
        solution=code("""
            static int pocty[5];

            static void zapis(int ctvrt) {
                if (ctvrt >= 1 && ctvrt <= 4) {
                    pocty[ctvrt]++;
                }
            }

            static int nejplnejsi(void) {
                int nej = 0;
                int nejvic = 0;
                for (int i = 1; i <= 4; i++) {
                    if (pocty[i] > nejvic) {
                        nej = i;
                        nejvic = pocty[i];
                    }
                }
                return nej;
            }

            int nejlidnatejsi(const int ctvrti[], int n) {
                for (int i = 0; i < n; i++) {
                    zapis(ctvrti[i]);
                }
                return nejplnejsi();
            }
        """),
        tests=[show([[1, 2, 2, 3], 4], 2), show([[4, 4, 1, 1], 4], 1), hide([[0, 5, 9], 3], 0, "samé překlepy"),
               hide([[], 0], 0), hide([[3, 7, 7, 7], 4], 3)],
        hints=[("Nejdřív napiš zapis a hlídej v něm rozsah. Pole má pět míst, ať index odpovídá číslu čtvrti.",
                "Write zapis first and guard the range in it. The array has five slots so the index matches the quarter number."),
               ("Při hledání největšího přepisuj vítěze jen tehdy, když je nový počet opravdu větší. Tím shodu vyhraje nižší číslo.",
                "When looking for the largest, replace the winner only when the new count is strictly bigger. The lower number then wins a tie.")])

    c.write("r11_boss", "mayor", ("Městská pokladna", "The city treasury"),
        ("Ráno má městská pokladna zůstatek 0. V poli druhy je pro každou operaci „v“ pro vklad nebo „y“ pro výdaj a v poli castky je její částka. Výdaj nad zůstatek, nekladnou částku nebo neznámé písmeno jen započítej mezi odmítnuté. Vrať strukturu Pokladna s konečným zůstatkem, počtem odmítnutých a nejvyšším dosaženým zůstatkem. Použij připravenou static proměnnou pokladna. V den ji na začátku vynuluj a jednotlivé operace prováděj funkcí proved.",
         "The city treasury opens with a zero balance each morning. The array druhy stores each operation, with “v” for a deposit or “y” for an expense, and castky holds its amount. Count expenses above the balance, non-positive amounts and unknown letters as rejected operations. Return a Pokladna struct with the closing balance, rejected count and highest balance reached. Use the supplied static variable pokladna. Reset it at the start of den and handle each operation in proved."),
        entry="den",
        starter=code("""
            typedef struct {
                int stav;
                int odmitnuto;
                int nejvyssi;
            } Pokladna;

            static Pokladna pokladna;

            static void proved(char druh, int castka);

            Pokladna den(const char *druhy, const int castky[], int n) {
                return pokladna;
            }

            static void proved(char druh, int castka) {
            }
        """),
        solution=code("""
            typedef struct {
                int stav;
                int odmitnuto;
                int nejvyssi;
            } Pokladna;

            static Pokladna pokladna;

            static void proved(char druh, int castka);

            Pokladna den(const char *druhy, const int castky[], int n) {
                pokladna = (Pokladna){0, 0, 0};
                for (int i = 0; i < n; i++) {
                    proved(druhy[i], castky[i]);
                }
                return pokladna;
            }

            static void proved(char druh, int castka) {
                if (castka > 0 && druh == 'v') {
                    pokladna.stav += castka;
                } else if (castka > 0 && druh == 'y' && castka <= pokladna.stav) {
                    pokladna.stav -= castka;
                } else {
                    pokladna.odmitnuto++;
                }
                if (pokladna.stav > pokladna.nejvyssi) {
                    pokladna.nejvyssi = pokladna.stav;
                }
            }
        """),
        tests=[show(["vvy", [100, 50, 30], 3], {"stav": 120, "odmitnuto": 0, "nejvyssi": 150}),
               show(["yv", [10, 40], 2], {"stav": 40, "odmitnuto": 1, "nejvyssi": 40}),
               hide(["vzv", [5, 5, -1], 3], {"stav": 5, "odmitnuto": 2, "nejvyssi": 5}, "neznámé písmeno a záporná částka"),
               hide(["vyv", [200, 200, 60], 3], {"stav": 60, "odmitnuto": 0, "nejvyssi": 200}, "výdaj celého zůstatku"),
               hide(["", [], 0], {"stav": 0, "odmitnuto": 0, "nejvyssi": 0})],
        hints=[("Nejdřív napiš proved pro jednu operaci. Funkce den ji pak jen zavolá pro každou.",
                "Write proved for a single operation first. The function den then just calls it for each one."),
               ("Přijaté případy vyjmenuj v podmínkách a všechno ostatní skončí v jedné větvi else.",
                "List the accepted cases in conditions and let everything else fall into a single else branch.")])

    # ------------------------------------------------------------ polní úlohy
    c.field(11, ("Funkce soucet je napsaná až za místem, kde se volá. Doplň, co překladači chybí.", "The function soucet is written after the place that calls it. Add what the compiler is missing."),
        entry="obvod",
        starter="int obvod(int a, int b) {\n    return 2 * soucet(a, b);\n}\n\nint soucet(int a, int b) {\n    return a + b;\n}\n",
        solution="int soucet(int a, int b);\n\nint obvod(int a, int b) {\n    return 2 * soucet(a, b);\n}\n\nint soucet(int a, int b) {\n    return a + b;\n}\n",
        tests=[show([2, 3], 10), show([1, 1], 4), hide([0, 0], 0)])
    c.field(11, ("Zeměměřička čísluje listy od 1. Počítadlo má každým zavoláním vydat následující číslo, ale vydává pořád jedničku. Oprav počítadlo.",
                 "The surveyor numbers sheets from 1. Each call to the counter should issue the next number, but it keeps issuing 1. Fix the counter."),
        entry="po_volanich",
        starter="static int dalsi(void) {\n    int n = 0;\n    n++;\n    return n;\n}\n\nint po_volanich(int kolik) {\n    int posledni = 0;\n    for (int i = 0; i < kolik; i++) { posledni = dalsi(); }\n    return posledni;\n}\n",
        solution="static int dalsi(void) {\n    static int n = 0;\n    n++;\n    return n;\n}\n\nint po_volanich(int kolik) {\n    int posledni = 0;\n    for (int i = 0; i < kolik; i++) { posledni = dalsi(); }\n    return posledni;\n}\n",
        tests=[show([3], 3), show([1], 1), hide([0], 0), hide([7], 7)])
    c.field(11, ("Polovina lichého čísla má mít desetinnou část. Uprav obě hlavičky.", "Half of an odd number should keep its fraction. Fix both headers."),
        entry="polovina",
        starter="int polovina(int x);\n\nint polovina(int x) {\n    return x / 2.0;\n}\n",
        solution="double polovina(int x);\n\ndouble polovina(int x) {\n    return x / 2.0;\n}\n",
        tests=[show([5], 2.5), show([8], 4.0), hide([1], 0.5)])
    c.field(11, ("Funkce zbyva má vrátit, kolik ti zůstane po nákupu. Výsledek vychází s opačným znaménkem.", "The function zbyva should return what you have left after shopping. The result comes out with the wrong sign."),
        entry="zbyva",
        starter="static int rozdil(int od, int kolik) {\n    return od - kolik;\n}\n\nint zbyva(int mam, int cena) {\n    return rozdil(cena, mam);\n}\n",
        solution="static int rozdil(int od, int kolik) {\n    return od - kolik;\n}\n\nint zbyva(int mam, int cena) {\n    return rozdil(mam, cena);\n}\n",
        tests=[show([10, 4], 6), show([5, 5], 0), hide([3, 8], -5)])
    c.field(11, ("Pomocná funkce omez má vrátit nejvýš horní mez. Doplň, co v ní chybí.", "The helper omez should return at most the upper limit. Add what is missing."),
        entry="nalozeno",
        starter="static int omez(int x, int mez) {\n    return x;\n}\n\nint nalozeno(int pytlu) {\n    return omez(pytlu, 12);\n}\n",
        solution="static int omez(int x, int mez) {\n    return x > mez ? mez : x;\n}\n\nint nalozeno(int pytlu) {\n    return omez(pytlu, 12);\n}\n",
        tests=[show([20], 12), show([7], 7), hide([12], 12), hide([13], 12)])
